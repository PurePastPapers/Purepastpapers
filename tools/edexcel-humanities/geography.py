#!/usr/bin/env python3
"""Create *review candidates* from public 9GE0 question papers and mark schemes.

Example: python3 tools/edexcel-humanities/geography.py PAPER.pdf SCHEME.pdf > candidate.json

No runtime packs are generated. Pearson's figures can follow a tariff, shared stems
can precede a subpart, a later subpart can depend on an earlier answer, and the
Resource Booklet can be appended to the PDF. A human/model reviewer must establish
all those boundaries, exact scheme scope and route choices before any publication.
Coordinates are normalized CropBox-relative page coordinates, not verified crops.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import pdfplumber

PART = re.compile(r'^\(([a-h])\)$')
ROMAN = re.compile(r'^\((i{1,3}|iv|v)\)$')
TARIFF = re.compile(r'^\((\d{1,2})\)$')
SCHEME = re.compile(r'^(\d{1,2})(?:\s*\(([a-h])\)(?:\s*\((i{1,3}|iv|v)\))?)?$')
STOP = re.compile(r'\b(?:TOTAL FOR PAPER|TOTAL FOR SECTION|END OF QUESTIONS)\b', re.I)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(page):
    words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    out = []
    for w in sorted(words, key=lambda w: (round(w['top'] / 3), w['x0'])):
        if not (35 <= w['top'] < page.height - 32):
            continue
        row = next((r for r in reversed(out[-5:]) if abs(r['top'] - w['top']) < 2.5), None)
        if row is None:
            row = {'top': w['top'], 'bottom': w['bottom'], 'words': []}
            out.append(row)
        row['words'].append(w)
        row['bottom'] = max(row['bottom'], w['bottom'])
    for row in out:
        row['words'].sort(key=lambda w: w['x0'])
        row['text'] = ' '.join(w['text'] for w in row['words'])
    return sorted(out, key=lambda r: (r['top'], r['words'][0]['x0']))


def question_candidates(path):
    starts, tariffs, pages = [], [], []
    qno = part = None
    in_resources = False
    with pdfplumber.open(path) as pdf:
        cover = pdf.pages[0].extract_text() or ''
        for ix, page in enumerate(pdf.pages[1:], 2):
            rr = rows(page)
            text = '\n'.join(r['text'] for r in rr)
            # Resource booklets are appended after the end of the paper.
            if re.search(r'Do not return this Resource Booklet', text, re.I) or (re.search(r'Pearson Edexcel', text, re.I) and re.search(r'^Resource Booklet$', text, re.I | re.M)):
                in_resources = True
            if in_resources:
                pages.append(ix)
                continue
            for row in rr:
                if STOP.search(row['text']):
                    continue
                words = [w for w in row['words'] if 55 <= w['x0'] <= page.width - 55]
                if not words:
                    continue
                first = words[0]
                n = None
                if 55 <= first['x0'] <= 85 and re.fullmatch(r'\d{1,2}', first['text']) and len(words) > 1 and (qno is None or int(first['text']) == qno + 1):
                    n = int(first['text'])
                    qno, part = n, None
                    if not PART.match(words[1]['text']):
                        starts.append({'question': qno, 'part': None, 'subpart': None, 'page': ix, 'top': round(row['top'], 2), 'text': row['text']})
                labels = [w for w in words[:3] if PART.match(w['text']) and 80 <= w['x0'] <= 112]
                for w in labels:
                    part = PART.match(w['text']).group(1)
                    starts.append({'question': qno, 'part': part, 'subpart': None, 'page': ix, 'top': round(row['top'], 2), 'text': row['text']})
                roman = next((w for w in words[:3] if ROMAN.match(w['text']) and 98 <= w['x0'] <= 132), None)
                if roman and qno and part:
                    starts.append({'question': qno, 'part': part, 'subpart': ROMAN.match(roman['text']).group(1), 'page': ix, 'top': round(row['top'], 2), 'text': row['text']})
                for w in words:
                    m = TARIFF.match(w['text'])
                    if m and w['x0'] >= page.width * .78:
                        tariffs.append({'page': ix, 'top': round(w['top'], 2), 'marks': int(m.group(1))})
        dims = [(p.width, p.height, p.cropbox) for p in pdf.pages]
    # Assign only the first subsequent tariff before another start, never infer it.
    for i, start in enumerate(starts):
        here = (start['page'], start['top'])
        end = (starts[i + 1]['page'], starts[i + 1]['top']) if i + 1 < len(starts) else (10**6, 0)
        matched = [t for t in tariffs if here <= (t['page'], t['top']) < end]
        start['tariffs'] = matched
        start['candidate_label'] = f"{start['question']}" + (f"({start['part']})" if start['part'] else '') + (f"({start['subpart']})" if start['subpart'] else '')
        # These rough boundaries include subsequent figures and answer lines. Context,
        # continuation pages, and unscored shared stems require manual adjudication.
        end_page = min(end[0], start['page'] + 1) if end[0] != 10**6 else start['page']
        if end_page == start['page']:
            bottom = min(dims[start['page'] - 1][1] - 35, end[1] - 3) if end[0] == start['page'] else dims[start['page'] - 1][1] - 35
        else:
            bottom = dims[start['page'] - 1][1] - 35
        w, h, crop = dims[start['page'] - 1]
        # pdfplumber coordinates are MediaBox-relative; PDFium renders CropBox.
        x0, y0, x1, y1 = crop
        start['candidate_region'] = {'page': start['page'], 'bbox': [round(max(0, 55 - x0) / (x1 - x0), 6), round(max(0, start['top'] - 5 - y0) / (y1 - y0), 6), round(min(x1, w - 35) - x0, 6) / (x1 - x0), round((min(y1, bottom) - y0) / (y1 - y0), 6)]}
    return {'cover_text': cover, 'question_page_count': len(dims), 'possible_resource_pages': pages, 'starts': starts, 'tariffs': tariffs}


def scheme_candidates(path):
    hits = []
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages, 1):
            for row in rows(page):
                w = row['words'][0]
                # The scheme table prints identifiers in its left-hand column.
                if not 35 <= w['x0'] <= 110:
                    continue
                for count in (3, 2, 1):
                    text = ''.join(x['text'] for x in row['words'][:count])
                    m = SCHEME.fullmatch(text)
                    if m:
                        label = f'{m.group(1)}' + (f'({m.group(2)})' if m.group(2) else '') + (f'({m.group(3)})' if m.group(3) else '')
                        hits.append({'label': label, 'page': pi, 'top': round(row['top'], 2), 'line': row['text']})
                        break
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('question_paper', type=Path)
    ap.add_argument('mark_scheme', type=Path)
    args = ap.parse_args()
    q = question_candidates(args.question_paper)
    scheme = scheme_candidates(args.mark_scheme)
    anchors = {h['label'] for h in scheme}
    for unit in q['starts']:
        unit['scheme_anchor_found'] = unit['candidate_label'] in anchors
    print(json.dumps({'status': 'unreviewed_candidates_do_not_publish',
                      'source_sha256': sha(args.question_paper), 'scheme_sha256': sha(args.mark_scheme),
                      'limitations': ['tariff and label detection require reconciliation', 'figures and appended resource booklet need review',
                                      'subpart dependencies and choice groups not resolved', 'scheme anchors are not scoped crops',
                                      'specification tags and feedback not reviewed'],
                      'question_paper': q, 'scheme_anchors': scheme}, indent=2, ensure_ascii=False))



# Hand-checked layout for the public June 2018 9GE0/02 paper. The PDF is a
# historical assessment; Issue 6 was first assessed in 2026. Extending this
# table requires source-specific question, resource and scheme review.
P2_2018 = [
 # label, page, top, bottom (MediaBox points), marks, route, optional figure
 ('1(a)',2,133,185,4,'T3',None), ('1(b)',2,410,450,12,'T3',None),
 ('2(a)(i)',4,85,739,4,'T7',None), ('2(a)(ii)',5,85,137,12,'T7',1),
 ('3(a)(i)',7,253,329,3,'T4A',2), ('3(a)(ii)',8,85,137,6,'T4A',2),
 ('3(b)',9,85,161,6,'T4A',None), ('3(c)',10,85,185,20,'T4A',None),
 ('4(a)(i)',13,181,257,3,'T4B',3), ('4(a)(ii)',14,85,137,6,'T4B',3),
 ('4(b)',15,85,161,6,'T4B',None), ('4(c)',16,85,199,20,'T4B',None),
 ('5(a)',19,205,263,4,'T8A',None), ('5(b)',20,85,161,6,'T8A',4),
 ('5(c)',21,85,123,8,'T8A',None), ('5(d)',22,85,137,20,'T8A',None),
 ('6(a)',25,181,222,4,'T8B',None), ('6(b)',26,85,161,6,'T8B',5),
 ('6(c)',27,85,123,8,'T8B',None), ('6(d)',28,85,137,20,'T8B',None),
]


def box(page, top, bottom, left=55, right=610):
    """Convert pdfplumber's MediaBox coordinates to SourceRenderer CropBox fractions."""
    x0, y0, x1, y1 = page.cropbox
    return [round(max(0, left-x0)/(x1-x0), 6), round(max(0, top-y0)/(y1-y0), 6),
            round((min(right,x1)-x0)/(x1-x0), 6), round((min(bottom,y1)-y0)/(y1-y0), 6)]


def build_2018_p2(qp, ms):
    import io
    import sys
    import tempfile
    from collections import defaultdict
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'physics'))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'boards' / 'common'))
    from render import SourceRenderer
    from packs import write_pack

    root = Path(__file__).resolve().parents[2]
    sid, pid = 'EDX_ALEVEL_GEOG_9GE0', 'EDX_9GE0_2018_JUNE_02'
    paper = next(x for x in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if x['paper_id'] == pid)
    if sha(qp) != paper['source_provenance']['question_sha256']:
        raise ValueError('Source question paper checksum mismatch')
    labels = [x[0] for x in P2_2018]
    tag_path = root/'data/imports/edexcel-geography/2018-june-02-tags.json'
    mapping = json.loads(tag_path.read_text())['units']
    if set(mapping) != set(labels):
        raise ValueError('Detailed tag review must cover exactly the paper units')
    spec = json.loads((root/'data/specs'/f'{sid}.json').read_text())
    valid_points = set(spec['point_order'])
    anchors = [x for x in scheme_candidates(ms) if x['label'] in labels]
    if [x['label'] for x in anchors] != labels:
        raise ValueError('Scheme labels do not match the reviewed paper')
    assets, records, by_question = {}, [], defaultdict(list)
    qr, sr = SourceRenderer(qp), SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp, pdfplumber.open(qp) as qdoc, pdfplumber.open(ms) as sdoc:
        def render(renderer, regions, name):
            path = Path(tmp)/name
            renderer.render(regions,path)
            assets[name] = path.read_bytes()
            return f'assets/edexcelgeography/{pid}/{name}'
        # Identify each scheme row's header by its left-column 'Question' line,
        # including the question text in the header and every continuation page.
        headers=[]
        for anchor in anchors:
            page=sdoc.pages[anchor['page']-1]
            candidates=[r for r in rows(page) if 45 <= r['words'][0]['x0'] <= 110
                        and r['text'].startswith('Question') and 0 < anchor['top']-r['top'] < 70]
            if not candidates:
                raise ValueError(f"Missing scheme header {anchor['label']}")
            headers.append((anchor['page'], max(r['top'] for r in candidates)-9))
        def scheme_regions(i):
            p, start = headers[i]
            endp, end = headers[i+1] if i+1 < len(headers) else (len(sdoc.pages),sdoc.pages[-1].height-5)
            out=[]
            for n in range(p,endp+1):
                pg=sdoc.pages[n-1]
                top=start if n == p else pg.cropbox[1]
                bottom=end if n == endp else pg.cropbox[3]
                if bottom-top > 3:
                    out.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
            return out
        def fig(n):
            # Figure 1 occupies the full table on the question page; the others
            # are complete, labelled pages of Pearson's appended Resource Booklet.
            if n == 1:
                p, top, bottom = 4, 85, 739
            else:
                p, top, bottom = {2:34,3:35,4:36,5:37}[n], 40, 805
            pg=qdoc.pages[p-1]
            reg=[{'page':p,'bbox':box(pg,top,bottom,left=35,right=620)}]
            name=f'FIG{n}.webp'
            if name not in assets: render(qr,reg,name)
            return {'label': f'Figure {n} (unscored source context)',
                    'image_url':f'assets/edexcelgeography/{pid}/{name}', 'source':'question_paper', 'source_regions':reg}
        for i,(label,p,top,bottom,marks,route,figure) in enumerate(P2_2018):
            qno=int(label.split('(')[0]); sub=re.findall(r'\(([^)]+)\)',label)
            suffix=''.join('_'+x.upper() for x in sub)
            qid=f'{pid}_Q{qno:02}{suffix}'
            name=f'Q{qno:02}{suffix}'
            qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],top,bottom)}]
            sreg=scheme_regions(i)
            context={}
            whole_name=f'Q{qno:02}_FULL_CONTEXT.webp'
            whole_regs=[{'page':pp,'bbox':box(qdoc.pages[pp-1],aa,bb)} for ll,pp,aa,bb,mm,rr,ff in P2_2018 if int(ll.split('(')[0])==qno]
            if whole_name not in assets: render(qr,whole_regs,whole_name)
            context['full_question_image_url']=f'assets/edexcelgeography/{pid}/{whole_name}'
            if figure: context['figures']=[fig(figure)]
            review = mapping[label]
            refs = [f'EDX_GEOG_9GE0_{code}' for code in review['primary']]
            if not refs or not set(refs) <= valid_points:
                raise ValueError(f'{label}: invalid reviewed specification points {refs}')
            record={'question_id':qid,'parent_question_id':f'{pid}_Q{qno:02}',
                    'paper_id':pid,'subject_id':sid,'source_type':'real_past_paper','is_sample':False,
                    'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0',
                    'is_as':False,'is_official_sample':False,'year':2018,'series':'June','component':'02',
                    'question_number':str(qno),'part_label':label,'marks':marks,
                    'estimated_minutes':max(1,round(marks*135/105)),
                    'difficulty':'hard' if marks >= 12 else ('medium' if marks >= 6 else 'easy'),
                    'section':'A' if qno <= 2 else ('B' if qno <= 4 else 'C'),
                    'route':route,'primary_spec_points':refs,'crossover_spec_points':[],
                    'preview_text':review['summary'],'include_in_custom_pool':True,'extended_response':marks >= 12,
                    'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
                               'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
                    'scheme_scope':'part','scheme_question_number':label,'context':context,
                    'provenance':{'review_status':'model_reviewed','reviewer_type':'model',
                      'question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
                      'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],
                      'original_tariff_indices':[0], 'specification_scope':'historical_issue',
                      'tag_precision':'model-mapped official specification points', 'official_codes':review['primary'],
                      'difficulty_basis':'provisional band based on task tariff',
                      'context_basis':'printed figure supplied as unscored context' if figure else 'source question crop'}}
            if label == '2(a)(ii)':
                record['depends_on_question_ids']=[f'{pid}_Q02_A_I']
            if review.get('case_study'): record['provenance']['case_study_basis']=review['case_study']
            if label in ('3(c)','4(c)'):
                record['case_study_note']='Use your own local and contrasting places as instructed in the source.'
            if qno in (3,4): record['choice_group']=['3','4']
            if qno in (5,6): record['choice_group']=['5','6']
            records.append(record);by_question[qno].append(qid)
        totals={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in by_question}
        if totals != {1:16,2:16,3:35,4:35,5:38,6:38} or totals[1]+totals[2]+totals[3]+totals[5] != 105:
            raise ValueError(f'Printed and choice totals do not reconcile: {totals}')
        paper.update(question_ids=[r['question_id'] for r in records],
                     choice_groups=[[by_question[3],by_question[4]],[by_question[5],by_question[6]]],
                     choice_note='Answer one option in Section B and one in Section C.',
                     source_question_count=6)
        result=write_pack('edexcelgeography',paper,records,assets,repo=root)
        print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(totals.values()),
                          'question_totals':totals,'scheme_rows':len(anchors),'resource_figures':len([k for k in assets if k.startswith('FIG')])}))


def build_2025_p3(qp, ms):
    """Build the source-reviewed 2025 synoptic paper, preserving source dependencies."""
    import sys
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'physics'))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'boards' / 'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2]
    sid,pid='EDX_ALEVEL_GEOG_9GE0','EDX_9GE0_2025_JUNE_03'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    if sha(qp)!=paper['source_provenance']['question_sha256']:
        raise ValueError('Question source checksum mismatch')
    # q label, printed marks, q source coordinates, exact scheme page ranges,
    # reference pages, assessed official point leaves, direct dependency label.
    book=list(range(22,27))+list(range(28,37))
    units=[
      ('1',4,[(2,171,209),(2,490,516)],[(4,75,792),(5,0,792)],book,['6.9c'],None),
      ('2(a)(i)',1,[(4,85,680)],[(6,80,372)],[],['A1_STAT'],None),
      ('2(a)(ii)',1,[(5,82,125)],[(6,372,792)],['table'],['A1_STAT'],'2(a)(i)'),
      ('2(a)(iii)',2,[(5,249,387)],[(7,68,792)],['table','prior_ii'],['A1_STAT'],'2(a)(ii)'),
      ('2(b)',4,[(6,85,137)],[(8,68,792)],['table','prior_ii','prior_iii'],['A1_STAT'],'2(a)(iii)'),
      ('3',8,[(8,85,147)],[(9,68,792),(10,0,792)],[22,23,24],['7.1c','7.2b'],None),
      ('4',8,[(10,85,158)],[(11,68,792),(12,0,792)],[25,26],['7.4a','7.5c'],None),
      ('5',18,[(12,85,158)],[(13,80,792),(14,0,792),(15,0,792),(16,0,792)],list(range(28,34)),['7.3b','7.8b'],None),
      ('6',24,[(16,85,175)],[(17,68,792),(18,0,792),(19,0,792),(20,0,792),(21,0,792)],book,['7.9c','7.1a'],None),
    ]
    def ident(label):
        q=int(label.split('(')[0]);subs=re.findall(r'\(([^)]+)\)',label)
        return f'{pid}_Q{q:02}'+(''.join('_'+s.upper() for s in subs) if subs else '_FULL')
    if sum(u[1] for u in units)!=70: raise ValueError('Printed marks do not reconcile')
    assets,records={},[]
    qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regions,name):
        path=Path(tmp)/name;renderer.render(regions,path);assets[name]=path.read_bytes()
        return f'assets/edexcelgeography/{pid}/{name}'
      def contexts(refs):
        out=[]
        for ref in refs:
          if ref=='table': p,top,bottom=4,85,680;label='Table 1 and part (i), unscored context'; name='TABLE1.webp'
          elif ref=='prior_ii': p,top,bottom=5,82,125;label='Earlier part (ii), unscored context';name='PRIOR_II.webp'
          elif ref=='prior_iii': p,top,bottom=5,249,387;label='Earlier part (iii), unscored context';name='PRIOR_III.webp'
          else: p,top,bottom=ref,32,840;label=f'Resource Booklet, source page {p-20} (unscored)';name=f'RES{p:02}.webp'
          r=[{'page':p,'bbox':box(qdoc.pages[p-1],top,bottom,left=32,right=622)}]
          if name not in assets: render(qr,r,name)
          out.append({'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':r})
        return {'figures':out} if out else {}
      for label,marks,coords,sc,refs,tags,dep in units:
        qno=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)} for p,a,b in coords]
        sreg=[{'page':p,'bbox':box(sdoc.pages[p-1],a,b,left=0,right=sdoc.pages[p-1].width)} for p,a,b in sc]
        primary=['EDX_GEOG_9GE0_'+x for x in tags]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{qno:02}','paper_id':pid,'subject_id':sid,
          'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
          'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,
          'year':2025,'series':'June','component':'03','question_number':str(qno),'part_label':label,'marks':marks,
          'estimated_minutes':max(1,round(marks*135/70)), 'difficulty':'hard' if marks>=8 else ('medium' if marks>=4 else 'easy'),
          'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,
          'extended_response':marks>=8,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
          'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
          'scheme_scope':'part','scheme_question_number':label,'context':contexts(refs),
          'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),
          'scheme_source_sha256':sha(ms),'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],
          'original_tariff_indices':[0],'specification_scope':'historical_issue','official_codes':tags,
          'context_basis':'source booklet or table supplied unscored' if refs else 'source question crop',
          'difficulty_basis':'provisional band based on task tariff'}}
        if qno==2:
          full_name='Q02_FULL_CONTEXT.webp'
          full_regs=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)} for ll,mm,coords2,sc2,refs2,tags2,dep2 in units if ll.startswith('2(') for p,a,b in coords2]
          if full_name not in assets: render(qr,full_regs,full_name)
          record['context']['full_question_image_url']=f'assets/edexcelgeography/{pid}/{full_name}'
        if dep:record['depends_on_question_ids']=[ident(dep)]
        records.append(record)
      paper.update(question_ids=[r['question_id'] for r in records],source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':sum(u[1] for u in units),
                        'scheme_rows':len(units),'resource_pages':len(book)}))


def build_2025_p2(qp,ms):
    """Build 2025 paper 2 from explicitly reviewed part and scheme boundaries."""
    import sys,tempfile
    from collections import defaultdict
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2025_JUNE_02'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    # label, q page/top/bottom, marks, scheme start page/top, exact topics, figure, dependency
    U=[
      ('1(a)(i)',3,82,145,1,4,75,['A1_GRAPH'],1,None),
      ('1(a)(ii)',3,144,182,1,4,164,['A1_GRAPH'],1,'1(a)(i)'),
      ('1(a)(iii)',3,182,220,1,4,488,['A1_GRAPH'],1,'1(a)(ii)'),
      ('1(a)(iv)',3,319,356,1,4,510,['A1_GRAPH'],1,'1(a)(ii)'),
      ('1(b)',4,82,135,12,4,545,['3.7c'],None,None),
      ('2(a)',6,82,135,4,8,75,['7.3c'],None,None),
      ('2(b)',7,82,135,12,9,75,['7.5b'],None,None),
      ('3(a)(i)',9,262,338,3,12,87,['4A.6b'],2,None),
      ('3(a)(ii)',10,82,135,6,13,75,['4A.11c'],2,None),
      ('3(b)',11,82,120,6,15,74,['4A.2c'],None,None),
      ('3(c)',12,82,135,20,17,74,['4A.11c'],None,None),
      ('4(a)(i)',16,178,254,3,20,74,['4B.6b'],3,None),
      ('4(a)(ii)',17,82,135,6,20,488,['4B.4b'],3,None),
      ('4(b)',18,82,120,6,22,429,['4B.5'],None,None),
      ('4(c)',19,82,135,20,24,74,['4B.4c'],None,None),
      ('5(a)',23,262,315,4,27,74,['8A.8a'],None,None),
      ('5(b)',24,82,158,6,27,526,['8A.7a'],4,None),
      ('5(c)',25,82,135,8,30,70,['8A.3'],None,None),
      ('5(d)',27,82,120,20,32,74,['8A.4a'],None,None),
      ('6(a)',31,178,231,4,35,74,['8B.4b'],None,None),
      ('6(b)',32,82,158,6,35,541,['8B.9c'],5,None),
      ('6(c)',33,82,135,8,38,74,['8B.2c'],None,None),
      ('6(d)',35,82,135,20,39,287,['8B.10'],None,None),
    ]
    points=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);return f'{pid}_Q{q:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
    assets={};records=[];byq=defaultdict(list);qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def resource(n):
        if n==1:p,top,bottom=2,150,815;label='Figures 1a and 1b (unscored)'
        else:p,top,bottom={2:42,3:43,4:44,5:45}[n],35,835;label=f'Figure {n} (unscored)'
        name=f'FIG{n}.webp';reg=[{'page':p,'bbox':box(qdoc.pages[p-1],top,bottom,left=32,right=622)}]
        if name not in assets:render(qr,reg,name)
        return {'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg}
      for i,(label,p,a,b,marks,sp,st,tags,figure,dep) in enumerate(U):
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)}]
        ep,et=(U[i+1][5],U[i+1][6]) if i+1<len(U) else (42,sdoc.pages[41].height)
        sreg=[]
        for n in range(sp,ep+1):
          pg=sdoc.pages[n-1];top=st if n==sp else pg.cropbox[1];bottom=et if n==ep else pg.cropbox[3]
          if bottom-top>3:sreg.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=points:raise ValueError(f'Invalid spec point {label}: {primary}')
        full=f'Q{q:02}_FULL_CONTEXT.webp'
        fullregs=[{'page':r[1],'bbox':box(qdoc.pages[r[1]-1],r[2],r[3])} for r in U if int(r[0].split('(')[0])==q]
        if full not in assets:render(qr,fullregs,full)
        context={'full_question_image_url':f'assets/edexcelgeography/{pid}/{full}'}
        if figure:context['figures']=[resource(figure)]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,'source_type':'real_past_paper',
         'is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0',
         'is_as':False,'is_official_sample':False,'year':2025,'series':'June','component':'02','question_number':str(q),'part_label':label,
         'marks':marks,'estimated_minutes':max(1,round(marks*135/105)), 'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=12,
         'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':context,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
         'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],'specification_scope':'historical_issue',
         'official_codes':tags,'tag_precision':'provisional model mapping pending lead review','context_basis':'whole question and referenced figures unscored',
         'difficulty_basis':'provisional band based on task tariff'}}
        if dep:record['depends_on_question_ids']=[ident(dep)]
        if q in (3,4):record['choice_group']=['3','4']
        if q in (5,6):record['choice_group']=['5','6']
        records.append(record);byq[q].append(qid)
      sums={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in byq}
      if sums!={1:16,2:16,3:35,4:35,5:38,6:38}:raise ValueError(f'Question totals mismatch {sums}')
      paper.update(question_ids=[r['question_id'] for r in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],
                   choice_note='Answer one option in Section B and one in Section C.',source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(sums.values()),'question_totals':sums}))


def build_2018_p3(qp,ms):
    """Build 2018 synoptic assessment with exact marks and complete source sections."""
    import sys,tempfile
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2018_JUNE_03'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    book=list(range(18,30))
    U=[
      ('1',4,[(3,145,185),(3,410,436)],[(4,125,842)],book,['3.2b']),
      ('2(a)',4,[(4,83,620)],[(5,125,373)],[],['A1_NUM']),
      ('2(b)',4,[(5,83,135)],[(5,373,842)],['table'],['A1_STAT']),
      ('3',8,[(6,83,148),(6,795,820)],[(6,100,842),(7,0,842)],['table',20],['3.7a']),
      ('4',8,[(7,83,134),(7,790,815)],[(8,100,842),(9,0,842)],[21],['3.1a']),
      ('5',18,[(8,83,146)],[(10,100,842),(11,0,842),(12,0,842),(13,0,842)],list(range(22,28)),['7.8b','7.7c']),
      ('6',24,[(11,83,174)],[(14,100,842),(15,0,842),(16,0,842),(17,0,842)],book,['1.4c','6.8b']),
    ]
    if sum(x[1] for x in U)!=70:raise ValueError('Mark total mismatch')
    valid=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);parts=re.findall(r'\(([^)]+)\)',label)
      return f'{pid}_Q{q:02}'+(''.join('_'+x.upper() for x in parts) if parts else '_FULL')
    assets={};records=[];qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def context(refs):
        figures=[]
        for v in refs:
          if v=='table':n,top,bottom,label,name=4,83,620,'Table 1 and earlier part (unscored)','TABLE1.webp'
          else:n,top,bottom,label,name=v,32,835,f'Resource Booklet, source page {v-16} (unscored)',f'RES{v:02}.webp'
          reg=[{'page':n,'bbox':box(qdoc.pages[n-1],top,bottom,left=32,right=622)}]
          if name not in assets:render(qr,reg,name)
          figures.append({'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg})
        return {'figures':figures} if figures else {}
      for label,marks,qcoords,scoords,refs,tags in U:
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)} for p,a,b in qcoords]
        sreg=[{'page':p,'bbox':box(sdoc.pages[p-1],a,b,left=0,right=sdoc.pages[p-1].width)} for p,a,b in scoords]
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=valid:raise ValueError(f'Invalid official tag {tags}')
        c=context(refs)
        if q==2:
          full='Q02_FULL_CONTEXT.webp';regs=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)} for ll,mm,co,sc,re,ta in U if ll.startswith('2(') for p,a,b in co]
          if full not in assets:render(qr,regs,full)
          c['full_question_image_url']=f'assets/edexcelgeography/{pid}/{full}'
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,
         'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
         'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,
         'year':2018,'series':'June','component':'03','question_number':str(q),'part_label':label,'marks':marks,
         'estimated_minutes':max(1,round(marks*135/70)),'difficulty':'hard' if marks>=8 else 'medium',
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,
         'extended_response':marks>=8,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
         'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':c,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
         'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],
         'specification_scope':'historical_issue','official_codes':tags,'tag_precision':'provisional model mapping pending lead review',
         'context_basis':'source booklet and table supplied as unscored context' if refs else 'source crop',
         'difficulty_basis':'provisional band based on task tariff'}}
        if label == '3': record['depends_on_question_ids'] = [ident('2(a)')]
        records.append(record)
      paper.update(question_ids=[r['question_id'] for r in records],source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':70,'scheme_rows':len(records),'resource_pages':len(book)}))


def build_2023_p2(qp,ms):
    """Build June 2023 paper 2 from reviewed source and scheme coordinates."""
    import sys,tempfile
    from collections import defaultdict
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2023_JUNE_02'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    # Labels/tariffs and layout are from the original paper. Tags reproduce the
    # publisher's scheme-point citations except labelled skills and 6(b).
    # q label, page, MediaBox top/bottom, marks, scheme page/top, codes, figure
    U=[
     ('1(a)',2,153,194,4,4,65,['3.3c'],None),
     ('1(b)',3,82,122,12,5,65,['3.6a','3.6b','3.6c','3.8c'],None),
     ('2(a)',5,82,122,4,8,65,['7.5b'],None),
     ('2(b)',6,82,122,12,8,485,['7.1b','7.1c','7.2a','7.2b','7.2c'],None),
     ('3(a)(i)',8,262,324,3,12,65,['4A.5a','4A.5b'],1),
     ('3(a)(ii)',9,82,182,6,13,65,['4A.5b','4A.5c'],1),
     ('3(b)',10,82,200,6,15,65,['4A.2a','4A.2b'],None),
     ('3(c)',11,82,137,20,17,65,['4A.9c','4A.10a','4A.10b','4A.10c','4A.12a','4A.12b','4A.12c'],None),
     ('4(a)(i)',15,178,254,3,20,65,['4B.10c'],2),
     ('4(a)(ii)',16,82,160,6,20,459,['4B.2b','4B.8b'],2),
     ('4(b)',17,82,200,6,22,65,['4B.2b','4B.3a'],None),
     ('4(c)',18,82,137,20,24,65,['4B.10a','4B.10b','4B.10c','4B.12a','4B.12b','4B.12c'],None),
     ('5(a)(i)',22,238,685,2,27,65,['A1_NUM'],None),
     ('5(a)(ii)',23,82,145,2,27,163,['A1_NUM'],3),
     ('5(a)(iii)',23,270,335,6,27,210,['8A.2b'],3),
     ('5(b)',24,82,137,8,29,65,['8A.10a','8A.10b','8A.10c'],None),
     ('5(c)',26,82,137,20,31,65,['8A.3a','8A.3b','8A.3c','8A.8a','8A.8b','8A.8c'],None),
     ('6(a)(i)',30,155,615,2,34,65,['A1_NUM'],None),
     ('6(a)(ii)',31,82,145,2,34,163,['A1_NUM'],4),
     ('6(a)(iii)',31,268,345,6,34,203,['8B.3c'],4),
     ('6(b)',32,82,137,8,36,65,['8B.9b'],None),
     ('6(c)',34,82,137,20,37,195,['8B.10a','8B.10b','8B.10c','8B.11a','8B.11b','8B.11c'],None),
    ]
    points=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);return f'{pid}_Q{q:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
    assets={};records=[];byq=defaultdict(list);qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def resource(n):
        if n==1:p,top,bottom=42,40,810;label='Figures 1a and 1b (unscored)'
        elif n==2:p,top,bottom=43,40,810;label='Figures 2a, 2b and 2c (unscored)'
        elif n==3:p,top,bottom=22,238,585;label='Figure 3 (unscored)'
        else:p,top,bottom=30,155,515;label='Figure 4 (unscored)'
        name=f'FIG{n}.webp';reg=[{'page':p,'bbox':box(qdoc.pages[p-1],top,bottom,left=32,right=622)}]
        if name not in assets:render(qr,reg,name)
        return {'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg}
      for i,(label,p,a,b,marks,sp,st,tags,figure) in enumerate(U):
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)}]
        ep,et=(U[i+1][5],U[i+1][6]) if i+1<len(U) else (40,sdoc.pages[39].height)
        sreg=[]
        for n in range(sp,ep+1):
          pg=sdoc.pages[n-1];top=st if n==sp else pg.cropbox[1];bottom=et if n==ep else pg.cropbox[3]
          if bottom-top>3:sreg.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=points:raise ValueError(f'Invalid spec point {label}: {primary}')
        full=f'Q{q:02}_FULL_CONTEXT.webp'
        fullregs=[{'page':r[1],'bbox':box(qdoc.pages[r[1]-1],r[2],r[3])} for r in U if int(r[0].split('(')[0])==q]
        if full not in assets:render(qr,fullregs,full)
        context={'full_question_image_url':f'assets/edexcelgeography/{pid}/{full}'}
        if figure:context['figures']=[resource(figure)]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,
         'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
         'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,
         'year':2023,'series':'June','component':'02','question_number':str(q),'part_label':label,
         'marks':marks,'estimated_minutes':max(1,round(marks*135/105)),
         'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,
         'include_in_custom_pool':True,'extended_response':marks>=12,
         'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
                    'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':context,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),
         'scheme_source_sha256':sha(ms),'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],
         'original_tariff_indices':[0],'specification_scope':'historical_issue','official_codes':tags,
         'tag_precision':'publisher scheme point references except numerical skills and model-mapped 6(b)',
         'context_basis':'whole question and referenced figures supplied unscored',
         'difficulty_basis':'provisional band based on task tariff'}}
        if label in ('5(a)(i)','5(a)(ii)','6(a)(i)','6(a)(ii)'):
          record['scheme_source_note']='The board prints a shared four-mark header for parts (i) and (ii); this selected part is worth two marks.'
        if label in ('3(b)','4(b)'):
          record['provenance']['case_study_basis']='student_local_and_contrasting_places'
        if q in (3,4):record['choice_group']=['3','4']
        if q in (5,6):record['choice_group']=['5','6']
        records.append(record);byq[q].append(qid)
      sums={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in byq}
      if sums!={1:16,2:16,3:35,4:35,5:38,6:38}:raise ValueError(f'Question totals mismatch {sums}')
      paper.update(question_ids=[r['question_id'] for r in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],
                   choice_note='Answer one option in Section B and one in Section C.',source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(sums.values()),'question_totals':sums}))


def build_2019_p2(qp,ms):
    """Build June 2019 paper 2 with reviewed option, figure and scheme regions."""
    import sys,tempfile
    from collections import defaultdict
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2019_JUNE_02'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    inventory=json.loads((root/'data/imports/edexcel-geography/inventory.json').read_text())['records']
    for source,kind in [(qp,'question_paper'),(ms,'mark_scheme')]:
      found=[r for r in inventory if r.get('file_name')==source.name and r.get('kind')==kind and r.get('availability')=='verified_public_pdf']
      if len(found)!=1 or sha(source)!=found[0].get('sha256'):raise ValueError(f'{kind} source revision not verified in inventory')
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    # Label, question page and MediaBox vertical bounds, tariff, scheme page
    # and start, reviewed current-spec points, source figure pages.
    U=[
     ('1(a)',2,129,182,4,4,110,['3.4a'],[]),
     ('1(b)',3,83,135,12,5,65,['3.9a','3.9c'],[]),
     ('2(a)',5,81,120,4,8,65,['7.2b'],[]),
     ('2(b)',6,83,135,12,9,65,['7.6c','7.7a'],[]),
     ('3(a)(i)',8,250,327,3,12,65,['4A.4c'],[43]),
     ('3(a)(ii)',9,83,135,6,12,365,['4A.7a'],[43]),
     ('3(b)',10,83,120,6,14,65,['4A.10c'],[]),
     ('3(c)',11,83,158,20,15,75,['4A.4a','4A.4b'],[44,45]),
     ('4(a)(i)',15,190,267,3,18,65,['4B.7b'],[46]),
     ('4(a)(ii)',16,83,135,6,18,360,['4B.9b'],[46]),
     ('4(b)',17,81,135,6,19,475,['4B.8b'],[]),
     ('4(c)',18,83,158,20,20,402,['4B.4b'],[48,49]),
     ('5(a)(i)',23,83,497,2,23,65,['A1_GRAPH'],[22]),
     ('5(a)(ii)',23,499,627,2,24,65,['A1_NUM'],[]),
     ('5(a)(iii)',24,83,135,6,25,65,['8A.1c'],[22]),
     ('5(b)',25,83,120,8,27,65,['8A.5a'],[]),
     ('5(c)',27,83,135,20,29,65,['8A.8b','8A.11b'],[]),
     ('6(a)(i)',33,83,497,2,32,65,['A1_GRAPH'],[32]),
     ('6(a)(ii)',33,499,641,2,33,65,['A1_NUM'],[]),
     ('6(a)(iii)',34,83,135,6,34,65,['8B.1b','8B.2a'],[32]),
     ('6(b)',35,83,135,8,36,65,['8B.12a'],[]),
     ('6(c)',37,83,135,20,38,65,['8B.9a','8B.9b','8B.9c'],[]),
    ]
    valid=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);return f'{pid}_Q{q:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
    assets={};records=[];byq=defaultdict(list);qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def resource(n):
        if n==22:top,bottom,label=214,515,'Figure 5 and key (unscored)'
        elif n==32:top,bottom,label=154,455,'Figure 6 and key (unscored)'
        else:top,bottom,label=35,820,f'Resource Booklet page {n-40} (unscored)'
        name=f'RES{n}.webp';reg=[{'page':n,'bbox':box(qdoc.pages[n-1],top,bottom,left=32,right=622)}]
        if name not in assets:render(qr,reg,name)
        return {'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg}
      for i,(label,p,a,b,marks,sp,st,tags,refs) in enumerate(U):
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)}]
        ep,et=(U[i+1][5],U[i+1][6]) if i+1<len(U) else (40,sdoc.pages[39].height)
        sreg=[]
        for n in range(sp,ep+1):
          pg=sdoc.pages[n-1];top=st if n==sp else pg.cropbox[1];bottom=et if n==ep else pg.cropbox[3]
          if bottom-top>3:sreg.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=valid:raise ValueError(f'Invalid spec point {label}: {primary}')
        full=f'Q{q:02}_FULL_CONTEXT.webp'
        fullregs=[{'page':r[1],'bbox':box(qdoc.pages[r[1]-1],r[2],r[3])} for r in U if int(r[0].split('(')[0])==q]
        if full not in assets:render(qr,fullregs,full)
        context={'full_question_image_url':f'assets/edexcelgeography/{pid}/{full}'}
        if refs:context['figures']=[resource(ref) for ref in refs]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,
         'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
         'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,
         'year':2019,'series':'June','component':'02','question_number':str(q),'part_label':label,'marks':marks,
         'estimated_minutes':max(1,round(marks*135/105)),'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=12,
         'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
                    'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':context,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
         'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],
         'specification_scope':'historical_issue','official_codes':tags,'tag_precision':'model-mapped official specification points',
         'context_basis':'whole question and referenced figures supplied unscored',
         'difficulty_basis':'provisional band based on task tariff'}}
        if q in (3,4):record['choice_group']=['3','4']
        if q in (5,6):record['choice_group']=['5','6']
        records.append(record);byq[q].append(qid)
      sums={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in byq}
      if sums!={1:16,2:16,3:35,4:35,5:38,6:38}:raise ValueError(f'Question totals mismatch {sums}')
      paper.update(question_ids=[r['question_id'] for r in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],
                   choice_note='Answer one option in Section B and one in Section C.',source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(sums.values()),'question_totals':sums}))


def build_2020_p2(qp,ms):
    """Build October 2020 paper 2 with reviewed option, figure and scheme regions."""
    import sys,tempfile
    from collections import defaultdict
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2020_OCTOBER_02'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    inventory=json.loads((root/'data/imports/edexcel-geography/inventory.json').read_text())['records']
    for source,kind in [(qp,'question_paper'),(ms,'mark_scheme')]:
      found=[r for r in inventory if r.get('file_name')==source.name and r.get('kind')==kind and r.get('availability')=='verified_public_pdf']
      if len(found)!=1 or sha(source)!=found[0].get('sha256'):raise ValueError(f'{kind} source revision not verified in inventory')
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    # Label, question page and MediaBox vertical bounds, tariff, scheme page
    # and start, reviewed current-spec points, source figure pages.
    U=[
     ('1(a)(i)',3,83,287,2,4,50,['A1_GRAPH'],[2]),
     ('1(a)(ii)',3,289,329,1,4,145,['A1_NUM','A1_GRAPH'],[2]),
     ('1(a)(iii)',3,374,414,1,4,245,['A1_GRAPH'],[2]),
     ('1(b)',4,83,174,12,5,45,['3.7a'],[2]),
     ('2(a)',6,83,136,4,8,60,['7.6c'],[]),
     ('2(b)',7,83,122,12,9,45,['7.4b'],[]),
     ('3(a)(i)',9,260,323,3,12,45,['4A.4b'],[43]),
     ('3(a)(ii)',10,83,136,6,13,100,['4A.4b'],[43]),
     ('3(b)',11,83,160,6,15,45,['4A.3a'],[]),
     ('3(c)',12,83,136,20,17,45,['4A.9a','4A.11c'],[]),
     ('4(a)(i)',16,185,263,3,20,45,['4B.1b','4B.1c'],[44]),
     ('4(a)(ii)',17,83,136,6,21,45,['4B.2b','4B.7b'],[44]),
     ('4(b)',18,83,160,6,23,45,['4B.3a'],[]),
     ('4(c)',19,83,136,20,25,45,['4B.10a','4B.10b','4B.10c','4B.11c'],[]),
     ('5(a)',23,254,293,4,28,45,['8A.4c'],[]),
     ('5(b)',24,83,160,6,29,45,['8A.2a'],[45]),
     ('5(c)',25,83,136,8,31,45,['8A.3b'],[]),
     ('5(d)',27,83,136,20,33,45,['8A.9a','8A.12a','8A.12b'],[]),
     ('6(a)',31,181,220,4,36,45,['8B.5b','8B.4c'],[]),
     ('6(b)',32,83,160,6,37,62,['8B.1b','8B.2a'],[46]),
     ('6(c)',33,83,136,8,39,45,['8B.6a','8B.6b'],[]),
     ('6(d)',35,83,122,20,41,45,['8B.10a','8B.11b'],[]),
    ]
    valid=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);return f'{pid}_Q{q:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
    assets={};records=[];byq=defaultdict(list);qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def resource(n):
        if n==2:top,bottom,label=139,770,'Figure 1 (unscored source graph)'
        else:top,bottom,label=35,820,f'Resource Booklet page {n-40} (unscored)'
        name=f'RES{n}.webp';reg=[{'page':n,'bbox':box(qdoc.pages[n-1],top,bottom,left=32,right=622)}]
        if name not in assets:render(qr,reg,name)
        return {'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg}
      for i,(label,p,a,b,marks,sp,st,tags,refs) in enumerate(U):
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)}]
        ep,et=(U[i+1][5],U[i+1][6]) if i+1<len(U) else (44,sdoc.pages[43].height)
        sreg=[]
        for n in range(sp,ep+1):
          pg=sdoc.pages[n-1];top=st if n==sp else pg.cropbox[1];bottom=et if n==ep else pg.cropbox[3]
          if bottom-top>3:sreg.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=valid:raise ValueError(f'Invalid spec point {label}: {primary}')
        full=f'Q{q:02}_FULL_CONTEXT.webp'
        fullregs=[{'page':r[1],'bbox':box(qdoc.pages[r[1]-1],r[2],r[3])} for r in U if int(r[0].split('(')[0])==q]
        if full not in assets:render(qr,fullregs,full)
        context={'full_question_image_url':f'assets/edexcelgeography/{pid}/{full}'}
        if refs:context['figures']=[resource(ref) for ref in refs]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,
         'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
         'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,
         'year':2020,'series':'October','component':'02','question_number':str(q),'part_label':label,'marks':marks,
         'estimated_minutes':max(1,round(marks*135/105)),'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=12,
         'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),
                    'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':context,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
         'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],
         'specification_scope':'historical_issue','official_codes':tags,'tag_precision':'model-mapped official specification points',
         'context_basis':'whole question and referenced figures supplied unscored',
         'difficulty_basis':'provisional band based on task tariff'}}
        if label in ('1(a)(i)','1(a)(ii)','1(a)(iii)'):
          record['scheme_source_note']='The board uses one four-mark header for all three subparts; score only the marks printed for this selected part.'
        if label in ('3(b)','4(b)'):
          record['provenance']['case_study_basis']='student_local_place'
        if q in (3,4):record['choice_group']=['3','4']
        if q in (5,6):record['choice_group']=['5','6']
        records.append(record);byq[q].append(qid)
      sums={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in byq}
      if sums!={1:16,2:16,3:35,4:35,5:38,6:38}:raise ValueError(f'Question totals mismatch {sums}')
      paper.update(question_ids=[r['question_id'] for r in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],
                   choice_note='Answer one option in Section B and one in Section C.',source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(sums.values()),'question_totals':sums}))


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == '--build-2020-p2':
        build_2020_p2(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2019-p2':
        build_2019_p2(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2023-p2':
        build_2023_p2(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2018-p3':
        build_2018_p3(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2025-p2':
        build_2025_p2(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2025-p3':
        build_2025_p3(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == '--build-2018-p2':
        build_2018_p2(Path(sys.argv[2]),Path(sys.argv[3]))
    else:
        main()

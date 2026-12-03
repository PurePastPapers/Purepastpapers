#!/usr/bin/env python3
"""Compile public AQA 7262/W source candidates into native source-backed packs.

Run aqa_extract.py and aqa_scheme_index.py first. Source files must match the
SHA-256 values in the AQA catalogue register. Play extracts are linked, not
copied. The compiler refuses ambiguous scheme starts or missing source files.
Usage: python -m tools.drama.aqa_build /path/to/7262
"""
from collections import defaultdict
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path
import json, re, sys
import fitz
from PIL import Image
from tools.boards.common.packs import ROOT, write_pack, write_json

SID='AQA_ALEVEL_DRAMA_7262'; SLUG='aqadrama'
IMP=ROOT/'data/imports'/SLUG
A=[('ANTIGONE','Antigone'),('MUCH_ADO','Much Ado About Nothing'),('SERVANT','A Servant to Two Masters'),('HEDDA','Hedda Gabler'),('CAUCASIAN','The Caucasian Chalk Circle'),('ANARCHIST','Accidental Death of an Anarchist'),('JERUSALEM','Jerusalem')]
B=[('YERMA','Yerma'),('GLASS','The Glass Menagerie'),('METAMORPHOSIS','Metamorphosis'),('COUNTRY','Our Country’s Good'),('CLOUD_NINE','Cloud Nine'),('BRONTE','Brontë'),('THREE_SISTERS','Three Sisters'),('CONVERT','The Convert')]
# Public inserts expressly remove these extracts. Other extracts remain on AQA's
# official public PDF and are not copied into the asset catalogue.
REMOVED={'SAMPLE':set(range(15,21)),'NOV20':{18},'NOV21':{16,18},'JUN24':{18}}
# First pages of common section-specific level descriptors, verified against PDFs.
LEVELS={'SAMPLE':{'A':(4,5),'B':(28,30),'C':(44,46)},'NOV20':{'A':(6,8),'B':(25,27),'C':(41,42)},'NOV21':{'A':(6,8),'B':(33,35),'C':(49,50)},'JUN22':{'A':(6,8),'B':(31,33),'C':(49,50)},'JUN23':{'A':(6,8),'B':(34,36),'C':(56,57)},'JUN24':{'A':(6,8),'B':(33,35),'C':(59,60)},'JUN25':{'A':(6,8),'B':(33,35),'C':(57,58)}}

def source(register,name,root):
    hits=[r for r in register['records'] if r['file_name'].upper()==name.upper()]
    if len(hits)!=1: raise ValueError(f'{name}: {len(hits)} catalogue records')
    row=hits[0]; path=root/row['file_name']
    if sha256(path.read_bytes()).hexdigest()!=row['sha256']: raise ValueError(f'{name}: digest mismatch')
    return row,path

def png(pdf,page,rect):
    pix=pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=rect,alpha=False)
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples); out=BytesIO(); im.save(out,'WEBP',lossless=True,method=4); return out.getvalue()

def add(assets,prefix,name,pdf,page,rect):
    key=name+'.webp'
    if key not in assets: assets[key]=png(pdf,page,rect)
    return f'{prefix}/{key}'

def image(url,label): return f'<img data-math-image="{escape(url)}" alt="{escape(label)}">'

def insert_pages(doc,maximum):
    pages={}
    for i,p in enumerate(doc,1):
        t=p.get_text()
        for n in range(15,maximum+1):
            if re.search(r'Question\s+'+str(n)+r'\b',t,re.I): pages.setdefault(n,i)
    if set(pages)!=set(range(15,maximum+1)): raise ValueError(f'Insert headings missing: {pages}')
    return pages

def build(code,root,reg):
    sample=code=='SAMPLE'
    qrow,qpfile=source(reg,'AQA-72621-SQP.PDF' if sample else f'AQA-7262W-QP-{code}.PDF',root)
    msname='AQA-72621-SMS.PDF' if sample else (f'AQA-7262W-W-MS-{code}.PDF' if code=='NOV20' else f'AQA-7262W-MS-{code}.PDF')
    mrow,msfile=source(reg,msname,root)
    irec=next(r for r in reg['records'] if r['kind']=='insert' and (r['file_name']=='AQA-72621-SB-CR.PDF' if sample else f'-{code}' in r['file_name']))
    irow,ifile=source(reg,irec['file_name'],root)
    rrows=[r for r in reg['records'] if r['kind']=='examiner_report' and f'7262W-WRE-{code}' in r['file_name'].upper()]
    cand=json.loads((IMP/f'candidates-{code.lower()}.json').read_text())
    scheme=json.loads((IMP/f'scheme-candidates-{code.lower()}.json').read_text())
    if cand['source_sha256']!=qrow['sha256'] or scheme['source_sha256']!=mrow['sha256'] or cand['errors'] or scheme['errors']:
        raise ValueError(f'{code}: source or review queue mismatch')
    qs=cand['questions']; starts=scheme['starts']; nB=8 if code in ('JUN24','JUN25') else 6; maxB=14+nB
    expected=[str(n) for n in range(1,15)]+[f'{n}.{p}' for n in range(15,maxB+1) for p in range(1,4)]+[str(n) for n in range(maxB+1,maxB+5)]
    if [q['reference'] for q in qs]!=expected: raise ValueError(f'{code}: question ordering differs')
    year=None if sample else 2000+int(code[-2:]); series='Sample' if sample else ('June' if code.startswith('JUN') else 'November')
    pid='AQA_7262_SAMPLE_W' if sample else f'AQA_7262_{year}_{series.upper()}_W'; prefix=f'assets/{SLUG}/{pid}'
    assets={}; units=[]; groups={'A':[],'B':defaultdict(list),'C':[]}
    with fitz.open(qpfile) as qp,fitz.open(msfile) as ms,fitz.open(ifile) as ins:
        ipages=insert_pages(ins,maxB)
        # Some labels align with the second or third prompt line. Find the first
        # printed prompt line above the label so neither this unit nor its
        # predecessor loses or gains another question's text.
        for q in qs:
            hit=starts[q['reference']][0]; page=ms[hit['page']-1]
            prompt=re.sub(r'^\d\s+\d(?:\s*\.\s*\d)?\s*','',q['text']).split('\n')[0]
            phrase=' '.join(prompt.split()[:4])
            matches=[r for r in page.search_for(phrase) if hit['top']-65 <= r.y0 <= hit['top']+5]
            if matches: hit['top']=min(hit['top'],min(r.y0 for r in matches))
        ordered=[(ref,starts[ref][0]) for ref in expected]
        if any((a['page'],a['top']) >= (b['page'],b['top']) for (_,a),(_,b) in zip(ordered,ordered[1:])): raise ValueError(f'{code}: scheme start ordering')
        level_imgs={}
        for section,(first,last) in LEVELS[code].items():
            level_imgs[section]=[]
            for page in range(first,last+1):
                p=ms[page-1]; rect=fitz.Rect(25,48,p.rect.width-25,p.rect.height-55)
                u=add(assets,prefix,f'levels_{section}_{page}',ms,page,rect)
                level_imgs[section].append(image(u,f'Section {section} official levels, PDF page {page}'))
        for idx,q in enumerate(qs):
            ref=q['reference']; n=int(ref.split('.')[0]); section='A' if n<=14 else 'B' if '.' in ref else 'C'
            key,title=A[(n-1)//2] if section=='A' else B[n-15] if section=='B' else ('LIVE','Live theatre production')
            qid=f'{pid}_Q{n:02}'+(f'_P{ref.split(".")[1]}' if section=='B' else '')
            qimg=add(assets,prefix,'q_'+ref.replace('.','_'),qp,q['page'],fitz.Rect(q['bbox']))
            current=starts[ref][0]; nxt=ordered[idx+1][1] if idx+1<len(ordered) else None
            # At section changes, stop before the next section's common grid.
            if idx+1<len(ordered) and ((section=='A' and '.' in expected[idx+1]) or (section=='B' and '.' not in expected[idx+1])):
                nextsec='B' if section=='A' else 'C'; stop_page=LEVELS[code][nextsec][0]; end=(stop_page,45)
            elif nxt: end=(nxt['page'],nxt['top']-5)
            else: end=(len(ms),ms[-1].rect.height-55)
            scheme_imgs=[]
            for page in range(current['page'],end[0]+1):
                p=ms[page-1]; y0=max(48,current['top']-10) if page==current['page'] else 48
                y1=min(p.rect.height-55,end[1]) if page==end[0] else p.rect.height-55
                if y1-y0<12: continue
                u=add(assets,prefix,f'scheme_{ref.replace(".","_")}_{page}',ms,page,fitz.Rect(25,y0,p.rect.width-25,y1))
                scheme_imgs.append(image(u,f'Official question {ref} indicative guidance, PDF page {page}'))
            if not scheme_imgs: raise ValueError(f'{code} {ref}: empty scheme')
            tag=f'AQA_DRAMA_LIST_{section}_{key}' if section!='C' else 'AQA_DRAMA_LIVE_3_1_3'
            context={'official_scheme_required':True,'full_scheme_pdf_url':mrow['url'],
                     'full_question_pdf_url':qrow['url']+f'#page={q["page"]}'}
            if section=='B':
                # Original shared rubric and extract reference, without question parts.
                first=next(x for x in qs if x['reference']==f'{n}.1'); pg=qp[first['page']-1]
                intro=add(assets,prefix,f'intro_{n}',qp,first['page'],fitz.Rect(25,52,pg.rect.width-25,first['bbox'][1]-2))
                siblings = [item for item in qs if item['reference'].startswith(f'{n}.')]
                full_question = [image(intro, f'Official question {n} introduction')]
                for part in siblings:
                    ref_slug = part['reference'].replace('.', '_')
                    part_img = add(assets, prefix, f'q_{ref_slug}', qp, part['page'], fitz.Rect(part['bbox']))
                    full_question.append(image(part_img, f'Official question {part["reference"]}'))
                context.update({'stem_image_url':intro,
                                'full_question_pdf_url':qrow['url']+f'#page={first["page"]}',
                                'full_question_html':''.join(full_question),
                                'official_resources':[{'kind':'pdf','label':f'Official insert: {title} extract (PDF page {ipages[n]})','url':irow['url']+f'#page={ipages[n]}'}]})
                if n in REMOVED.get(code,set()): context['required_stimulus_unavailable']='The public AQA insert removes this extract for third-party copyright restrictions.'
            elif section=='C':
                first=next(x for x in qs if x['reference']==str(maxB+1));pg=qp[first['page']-1]
                intro=add(assets,prefix,'intro_C',qp,first['page'],fitz.Rect(25,52,pg.rect.width-25,first['bbox'][1]-2));context['stem_image_url']=intro
            plain=re.sub(r'^\d\s+\d(?:\s*\.\s*\d)?\s*','',q['text']);plain=re.sub(r'\s+',' ',plain).strip()
            unit={'question_id':qid,'source_type':'real_past_paper','paper_id':pid,'subject_id':SID,'board':'AQA','level':'A-Level','subject':'Drama and Theatre','spec_code':'7262','subject_category':'Humanities (Essay)','year':year,'series':series,'component':'W','qualification_code':'7262','section':section,'question_number':ref,'marks':q['marks'],'estimated_minutes':round(q['marks']*2.25),'difficulty':'medium','primary_spec_points':[tag],'crossover_spec_points':[],'preview_text':plain,'include_in_custom_pool':True,'extended_response':True,'work':{'id':key.lower().replace('_','-'),'title':title,'type':'production' if section=='C' else 'text'},'content':{'question_html':'','question_image_url':qimg,'mark_scheme_html':''.join(level_imgs[section]+scheme_imgs)},'context':context,'provenance':{'review_status':'model_review_required','reviewer_type':'model','question_source_url':qrow['url']+f'#page={q["page"]}','question_source_sha256':qrow['sha256'],'scheme_source_url':mrow['url']+f'#page={current["page"]}','scheme_source_sha256':mrow['sha256'],'scheme_scope_note':'Question-specific indicative content plus shared section level descriptors.'}}
            if rrows: unit['context']['official_resources']=unit['context'].get('official_resources',[])+[{'kind':'pdf','label':'Official examiner report (whole paper)','url':rrows[0]['url']}]
            units.append(unit); groups[section][n].append(qid) if section=='B' else groups[section].append(qid)
        pairs=[]
        forbidden={20,21,22} if code=='JUN25' else {20}
        for aid in groups['A']:
            a=int(aid.rsplit('Q',1)[1])
            for n,parts in groups['B'].items():
                if a in (13,14) and n in forbidden: continue
                pairs.append([aid,*parts])
        paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':SID,'board':'AQA','level':'A-Level','subject':'Drama and Theatre','spec_code':'7262','year':year,'series':series,'paper_code':'7262/W','qualification_code':'7262','tier':None,'title':('Official specimen Component 1: Drama and theatre' if sample else f'{series} {year} Component 1: Drama and theatre'),'total_marks':80,'available_marks':(50 if sample else 80),'duration_minutes':180,'question_ids':[u['question_id'] for u in units],'choice_groups':[pairs,groups['C']],'choice_choose':[1,1],
               'choice_group_labels':['Sections A and B · one permitted combination','Section C · one live theatre question'],
               'choice_option_labels':[[f'Q{int(option[0].rsplit(chr(81),1)[1])} {A[(int(option[0].rsplit(chr(81),1)[1])-1)//2][1]} + Q{int(option[1].rsplit(chr(81),1)[1].split(chr(95))[0])} {B[int(option[1].rsplit(chr(81),1)[1].split(chr(95))[0])-15][1]}' for option in pairs],[f'Question {maxB+1+i} · live theatre' for i in range(4)]],'choice_note':'Answer one Section A question, all three parts for one Section B text, and one Section C question. Follow the printed prohibited text pairings. Section C must use a different play from Sections A and B.','full_paper_pdf_url':qrow['url'],'full_mark_scheme_pdf_url':mrow['url'],'official_source_url':qrow['url'],'is_official_sample':sample,'coverage_status':('partial' if REMOVED.get(code) else 'complete'),'resource_booklet_pdf_url':irow['url'],'examiner_report_url':(rrows[0]['url'] if rrows else None),'source_note':('AQA catalogue labels this November; the source PDF itself carries a June identifier.' if code.startswith('NOV') else '')}
        fragment=write_pack(SLUG,paper,units,assets)
    return fragment

def main(root):
    reg=json.loads((IMP/'assessment-sources.json').read_text())
    fragments=[build(code,root,reg) for code in ('NOV20','NOV21','JUN22','JUN23','JUN24','JUN25','SAMPLE')]
    write_json(IMP/'pack-index-fragment.json',{'packs':fragments})
    print(f'Built {len(fragments)} packs')
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit(__doc__)
    main(Path(sys.argv[1]))

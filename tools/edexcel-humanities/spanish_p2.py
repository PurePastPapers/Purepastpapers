#!/usr/bin/env python3
"""Inventory exact Edexcel 9SP0/02 written-work prompts and scheme spans.

Uses locally acquired Pearson PDFs and the checked source inventory. Emits an
unaccepted review file: generated boundaries are proposals, not publication.
"""
import argparse, hashlib, json, re
from pathlib import Path
import fitz
import sys, tempfile
from html import escape
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/physics'))
sys.path.insert(0, str(ROOT / 'tools/boards/common'))
from render import SourceRenderer
from packs import write_pack

WORKS = ['Bodas de sangre','Como agua para chocolate','Crónica de una muerte anunciada','Eva Luna','El coronel no tiene quien le escriba','El túnel','Ficciones','La casa de Bernarda Alba','La casa de los espíritus','Modelos de mujer','Nada','Primera memoria','Réquiem por un campesino español','Diarios de motocicleta','El laberinto del fauno','La historia oficial','La lengua de las mariposas','La misma luna','Las 13 rosas','Machuca','Mar adentro','También la lluvia','Todo sobre mi madre','Voces inocentes','Volver']

def lines(page):
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            text = ''.join(span['text'] for span in line['spans']).strip()
            if text:
                yield text, line['bbox']

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def region(page, top, bottom):
    if not 0 <= top < bottom <= page.rect.height: raise ValueError('Invalid crop')
    return {'page':page.number+1, 'bbox':[0.055, round(top/page.rect.height,6), 0.94, round(bottom/page.rect.height,6)]}

def inspect(qpath, mpath):
    qdoc, mdoc = fitz.open(qpath), fitz.open(mpath)
    headings, prompts, current = {}, {}, None
    qlines = []
    for p in qdoc[:min(len(qdoc), 15)]:
        raw = list(lines(p)); merged = []
        for text, box in raw:
            if merged and re.fullmatch(r'\d{1,2}', merged[-1][0]) and abs(merged[-1][1][1] - box[1]) < 2:
                prior, rect = merged.pop(); merged.append((prior + ' ' + text, (rect[0], min(rect[1],box[1]), box[2], max(rect[3],box[3]))))
            else: merged.append((text,box))
        qlines.append(merged)
    for p in qdoc[:len(qlines)]:
        # The response pages repeat question numbers; stop at answer booklet.
        for text, box in qlines[p.number]:
            m = re.match(r'^(\d{1,2})\s+(.+)$', text)
            if m and 2 <= int(m[1]) <= 26:
                n=int(m[1])
                if (n == 2 and WORKS[0].casefold() in text.casefold()) or current is not None and n == current+1:
                    if WORKS[n-2].casefold() not in text.casefold():
                        raise ValueError(f'Unexpected work heading {p.number+1}: {text}')
                    headings[n] = text; current=n
            m = re.match(r'^\(([ab])\)\s*(.+)',text)
            if m and current is not None and current <= 26:
                key=f'{current}({m[1]})'
                if key in prompts: raise ValueError(f'Duplicate {key}')
                prompts[key]={'page':p.number+1, 'top':box[1], 'first':m[2]}
            if current == 26 and text.startswith('TOTAL FOR SECTION C'):
                current=None; break
    expected=[f'{i}({part})' for i in range(2,27) for part in 'ab']
    if list(prompts) != expected: raise ValueError(f'Unexpected prompts: {list(prompts)}')
    # Bound a prompt by the OR, the total, or the following heading. Include
    # wrapped prompt lines but no neighbouring option or answer space.
    for key, item in prompts.items():
        page=qdoc[item['page']-1]; candidates=[]
        for text, box in qlines[page.number]:
            if box[1] <= item['top']+1: continue
            if text == 'OR' or re.match(r'^\(?Total for Question\s+\d+',text,re.I) or re.match(r'^\d{1,2}\s+.+\(',text):
                candidates.append(box[1])
        if not candidates: raise ValueError(f'No end for {key}')
        item['region']=region(page,max(0,item['top']-3), min(candidates)-2)
    # Scheme markers are left-column labels. Use line position, not a page
    # search alone, so the next alternative is never included in a crop.
    markers=[]
    for p in mdoc:
        for text, box in lines(p):
            m=re.fullmatch(r'(\d{1,2})\s*\(([ab])\)',text)
            if m and 2 <= int(m[1]) <= 26 and box[0] < p.rect.width*0.25:
                key=f'{int(m[1])}({m[2]})'
                if markers and markers[-1][0] == key and 'continued' in p.get_text().lower(): continue
                markers.append((key,p.number,box[1]))
    if [x[0] for x in markers] != expected: raise ValueError(f'Unexpected scheme markers: {[x[0] for x in markers]}')
    for index,(key,start,top) in enumerate(markers):
        end,stop=(markers[index+1][1],markers[index+1][2]) if index+1 < len(markers) else (len(mdoc)-1,mdoc[-1].rect.height-40)
        spans=[]
        for i in range(start,end+1):
            p=mdoc[i]; a=max(0,top-3) if i==start else 25; b=min(p.rect.height-25,stop-3) if i==end else p.rect.height-35
            if b>a:
                content=[box for text,box in lines(p) if box[1]>=a and box[3]<=b and not re.fullmatch(r'\d+',text) and not re.match(r'Pearson (Education|Edexcel Level)',text,re.I) and not text.startswith('with its registered office') and text.lower() not in ('question', 'number', 'question number', 'indicative content') and not re.match(r'issue \d+ –',text,re.I)]
                if content:
                    b=min(b,max(box[3] for box in content)+5)
                    spans.append(region(p,a,b))
        prompts[key]['scheme_regions']=spans
    # Translation's 20 point grid and its marking principles end before essay
    # criteria. The pages are inventoried, not asserted as exact crops here.
    trans=[]
    for p in mdoc:
        if 'Section A' in p.get_text() and 'translation' in p.get_text().lower(): trans.append(p.number+1)
    if not trans: raise ValueError('Missing translation marking guidance')
    first_marker=markers[0]
    criteria_start=next((p.number for p in mdoc if re.search(r'Sections B and C, Questions 2 to 26',p.get_text(),re.I)),None)
    if criteria_start is None or not trans[0]-1 < criteria_start < first_marker[1]+1: raise ValueError('Missing essay criteria')
    return {'headings':headings,'prompts':prompts,'translation_scheme_start':trans[0], 'criteria_start':criteria_start+1, 'criteria_end':first_marker[1]+1, 'criteria_end_y':first_marker[2]}

def build(candidate, source_dir, repo):
    papers=json.loads((repo/'data/papers/EDX_ALEVEL_SPAN_9SP0.json').read_text())
    for series, data in candidate.items():
        if series == 'Sample': pid='EDX_9SP0_SAMPLE_02'
        else:
            label, year = series.split('-'); pid=f'EDX_9SP0_{year}_{label.upper()}_02'
        paper=next(p.copy() for p in papers if p['paper_id']==pid)
        base=repo if series == 'Sample' else source_dir
        qpath=base/data['question_source']['file_name']; mpath=base/data['scheme_source']['file_name']
        qdoc,mdoc=fitz.open(qpath),fitz.open(mpath)
        qr,mr=SourceRenderer(qpath),SourceRenderer(mpath)
        assets={}; questions=[]
        def render(renderer, regions, name):
            with tempfile.TemporaryDirectory() as temp:
                path=Path(temp)/name; renderer.render(regions,path); assets[name]=path.read_bytes()
            return f'assets/edexcelspanish/{pid}/{name}'
        # Translation starts at question 1 and ends before dotted answer lines.
        p=qdoc[1]; ls=list(lines(p)); start=next(b[1] for t,b in ls if re.match(r'^1\s+Traduce',t))
        ends=[b[1] for t,b in ls if b[1]>start and re.fullmatch(r'[.\s·]+',t) and len(t)>15]
        if not ends: raise ValueError(f'{pid}: translation end not found')
        qrgn=[region(p,start-3,min(ends)-3)]
        trans_scheme=[region(mdoc[i],25,mdoc[i].rect.height-35) for i in range(data['translation_scheme_start']-1,data['criteria_start']-1)]
        criteria=[]
        for i in range(data['criteria_start']-1,data['criteria_end']):
            page=mdoc[i]; bottom=data['criteria_end_y']-6 if i==data['criteria_end']-1 else page.rect.height-35
            criteria.append(region(page,25,bottom))
        criteria_image=render(mr,criteria,'criteria.webp')
        common={k:paper[k] for k in ('paper_id','subject_id','board','level','subject','spec_code','qualification_code','year','series','is_official_sample')}
        q_url=data['question_source']['url']; ms_url=data['scheme_source']['url']
        def record(number,marks,work,qregions,mregions,tag):
            safe=number.replace('(','_').replace(')','')
            qimage=render(qr,qregions,f'Q{safe}.webp')
            simage=render(mr,mregions,f'Q{safe}_scheme.webp')
            title=work['title'] if work else 'Translation into Spanish'
            scheme_html=('<p>Apply the three official assessment grids to the essay; the question-specific indicative content follows.</p>'
                         + f'<img data-math-image="{criteria_image}" alt="Pearson essay assessment grids">') if work else '<p>Apply the official translation guidance and point-by-point mark scheme.</p>'
            item={**common,'question_id':f'{pid}_Q{safe}','source_type':'real_past_paper','section':'B' if work and work['type']=='text' else 'C' if work else 'A',
                'subject_category':'Languages','question_number':number,'marks':marks,'estimated_minutes':65 if work else 30,'difficulty':'hard',
                'primary_spec_points':[tag],'crossover_spec_points':[],'include_in_custom_pool':True,'preview_text':f'{title} · Question {number}',
                'content':{'question_html':f'<p><b>{escape(title)}</b></p>' + ('<p>Answer in Spanish in 300–350 words.</p>' if work else '') + '<p><small>Source: Pearson and its licensors.</small></p>',
                           'question_image_url':qimage,'mark_scheme_html':scheme_html,'mark_scheme_image_url':simage},
                'scheme_scope':'full_question','scheme_question_number':number,
                'context':{'full_question_pdf_url':f'{q_url}#page={qregions[0]["page"]}','full_scheme_pdf_url':f'{ms_url}#page={mregions[0]["page"]}'},
                'provenance':{'review_status':'automated_candidate','reviewer_type':'model','qualification_code':'9SP0',
                    'question_source_sha256':data['question_source']['sha256'],'scheme_source_sha256':data['scheme_source']['sha256'],
                    'question_source_url':q_url,'scheme_source_url':ms_url,'source_regions':qregions,'scheme_regions':mregions,
                    'credit':'Pearson and its licensors.'}}
            if work:
                parent, part = number.split('(', 1)
                item.update(
                    work=work,
                    question_number=parent,
                    parent_question_id=f'{pid}_Q{parent}',
                    part_label=f'({part}',
                    scheme_scope='part',
                )
                item['provenance']['original_parts'] = [number]
            return item
        questions.append(record('1',20,None,qrgn,trans_scheme,'EDX_SPAN_9SP0_SPANISH'))
        for label, unit in data['prompts'].items():
            n=int(label.split('(')[0]); work={'id':f'EDX_SPAN_9SP0_WORK_{n:02}','title':WORKS[n-2], 'type':'text' if n<=14 else 'film'}
            questions.append(record(label,50,work,[unit['region']],unit['scheme_regions'],work['id']))
        paper['question_ids']=[q['question_id'] for q in questions]
        paper['choice_note']='Question 1 is compulsory. Answer two essays on different works: two texts, or one text and one film. Choose either (a) or (b) for each work.'
        paper['practice_coverage_note']='Full paper sittings use the original source; individual essay choices are available for practice.'
        write_pack('edexcelspanish',paper,questions,assets,repo=repo)
        print(pid,len(questions),'units, automated candidate')


def main():
    a=argparse.ArgumentParser(); a.add_argument('inventory',type=Path); a.add_argument('source_dir',type=Path); a.add_argument('output',type=Path); a.add_argument('--build',action='store_true'); args=a.parse_args()
    inventory=json.loads(args.inventory.read_text()); sources=inventory['records']; output={}
    for series in sorted({r.get('series') for r in sources if r.get('component')=='02' and r.get('availability')=='verified_public_pdf'}):
        records=[r for r in sources if r.get('component')=='02' and r.get('series')==series and r.get('availability')=='verified_public_pdf']
        qp=next((r for r in records if r['kind']=='question_paper'),None)
        schemes=[r for r in records if r['kind']=='mark_scheme' and ('rms' in r['file_name'].lower() or 'msc' in r['file_name'].lower())]
        if not qp or len(schemes)!=1: print('SKIP',series,'missing/ambiguous source'); continue
        ms=schemes[0]
        for r in (qp,ms):
            if sha(args.source_dir/r['file_name'])!=r['sha256']: raise ValueError('Source checksum mismatch: '+r['file_name'])
        try:
            result=inspect(args.source_dir/qp['file_name'],args.source_dir/ms['file_name'])
            output[series]={'question_source':qp,'scheme_source':ms,'review_status':'unreviewed_candidate',**result}
            print(series,len(result['prompts']),'essay alternatives; unreviewed')
        except ValueError as exc: print('SKIP',series,str(exc))
    sample_q=Path('assets/pdf/edexcel-spanish/EDX_9SP0_SAMPLE_02_question.pdf')
    sample_m=Path('assets/pdf/edexcel-spanish/EDX_9SP0_SAMPLE_02_scheme.pdf')
    if (ROOT/sample_q).exists() and (ROOT/sample_m).exists():
        try:
            result=inspect(ROOT/sample_q, ROOT/sample_m)
            output['Sample']={'question_source':{'file_name':str(sample_q),'url':str(sample_q),'sha256':sha(ROOT/sample_q)},
                'scheme_source':{'file_name':str(sample_m),'url':str(sample_m),'sha256':sha(ROOT/sample_m)},'review_status':'unreviewed_candidate',**result}
            print('Sample',len(result['prompts']),'essay alternatives; unreviewed')
        except ValueError as exc: print('SKIP Sample',str(exc))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    if args.build: build(output,args.source_dir,ROOT)

if __name__=='__main__': main()

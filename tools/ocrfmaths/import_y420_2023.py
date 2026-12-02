"""Build June 2023 Y420 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y420_2023.py /path/to/downloads
Requires the structural-audit.json emitted by audit_structure.py.
"""
import base64, hashlib, io, json, re, sys
from collections import defaultdict
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/boards/common'))
from packs import write_pack
PID='OCR_H645_2023_JUNE_Y420'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
def read(path): return json.loads((ROOT/path).read_text())
entry=next(p for p in read('data/imports/ocrfmaths/inventory.json')['papers'] if p['paper_id']==PID)
audit=next(p for p in read('data/imports/ocrfmaths/structural-audit.json')['papers'] if p['paper_id']==PID)
assert audit['status']=='scheme_references_unmatched'
files={k:source/v['file_name'] for k,v in entry['documents'].items()}
for k in ('question_paper','answer_booklet','mark_scheme','examiner_report'):
    assert hashlib.sha256(files[k].read_bytes()).hexdigest()==entry['documents'][k]['sha256']
docs={k:fitz.open(path) for k,path in files.items()}
assets={}
def render(regions,name,kind='question_paper'):
    pages=[]
    for region in regions:
        page=docs[kind][region['page']-1]
        pix=page.get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(region['bbox']),alpha=False)
        pages.append(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
    if not pages: raise ValueError(name)
    image=Image.new('RGB',(max(p.width for p in pages),sum(p.height for p in pages)),'white')
    top=0
    for page in pages: image.paste(page,(0,top));top+=page.height
    b=io.BytesIO();image.save(b,format='WEBP',lossless=True,method=4)
    assets[name+'.webp']=b.getvalue()
    return f'assets/ocrfmaths/{PID}/{name}.webp'
def region(page,y0,y1): return {'page':page,'bbox':[32,y0,docs['question_paper'][page-1].rect.width-32,y1]}
def normalized(regions, kind):
    result=[]
    for r in regions:
        page=docs[kind][r['page']-1]
        w,h=page.rect.width,page.rect.height
        result.append({'page':r['page'],'bbox':[r['bbox'][0]/w,r['bbox'][1]/h,r['bbox'][2]/w,r['bbox'][3]/h]})
    return result
def common(regions):
    # Merge overlapping slices, including the parser's nested-parent/bridge duplicate.
    out=[]
    for r in sorted(regions,key=lambda r:(r['page'],r['bbox'][1])):
        r={'page':r['page'],'bbox':list(r['bbox'])}
        if out and out[-1]['page']==r['page'] and r['bbox'][1]<=out[-1]['bbox'][3]+1:
            out[-1]['bbox'][3]=max(out[-1]['bbox'][3],r['bbox'][3])
        else: out.append(r)
    return out
units=audit['units']; byq=defaultdict(list)
for u in units: byq[u['question']].append(u)
# Include the tops of the matrices printed above the Q6 baseline.
for u in byq['6']:
    u['context_regions'][0]['bbox'][1]=183
# OCR's nested references were missed and some preceding crops absorbed
# subsequent questions; these source-reviewed bands restore exact part scopes.
bands={('1','(a)(i)'):[(10,95,121)],('1','(a)(ii)'):[(10,121,160)],('1','(b)(i)'):[(10,160,259)],('1','(b)(ii)'):[(10,259,331)],('3','(b)'):[(12,266,310)],('4','(a)(i)'):[(13,81,139)],('4','(a)(ii)'):[(13,139,241)],('6','(a)'):[(15,81,164)],('6','(b)(i)'):[(15,164,190)],('6','(b)(ii)'):[(15,190,228)],('12',''):[(21,80,527)],('13','(a)(i)'):[(22,89,283)],('13','(a)(ii)'):[(22,283,490)],('16',''):[(26,80,547),(27,76,510)],('17','(a)(i)'):[(28,76,359)],('17','(a)(ii)'):[(28,359,411)],('17','(b)(i)'):[(29,76,307)],('17','(b)(ii)'):[(29,307,369)],('17','(c)(i)'):[(29,369,450)],('17','(c)(ii)'):[(30,76,171)],('17','(c)(iii)'):[(30,171,275)],('17','(d)(i)'):[(30,275,301)],('17','(d)(ii)'):[(30,301,365)]}
for u in units:
    key=(u['question'],u['part'])
    if key in bands:u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]} for page,lo,hi in bands[key]]
    if not u['scheme_regions']:raise ValueError(f'Missing scheme {key}')
for number,source_part,targets in [('1','(b)(i)',['(b)(ii)']),('17','(b)(i)',['(b)(ii)','(c)(i)','(c)(ii)','(c)(iii)','(d)(i)','(d)(ii)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    if not u['scheme_regions']:raise ValueError(f"Missing scheme Q{u['question']}{u['part']}")
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if sum(Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').histogram()[:160])>=14:kept.append(r)
    u['context_regions']=kept

tags={('1','(a)(i)'):['Pj1'],('1','(a)(ii)'):['Pj4'],('1','(b)(i)'):['Pj4'],('1','(b)(ii)'):['Pj7'],('2',''):['Pv15'],('3','(a)'):['Ps2'],('3','(b)'):['Ps2'],('4','(a)(i)'):['Ps3'],('4','(a)(ii)'):['Ps3'],('4','(b)'):['Ps3'],('5','(a)'):['Pj15'],('5','(b)'):['Pj15'],('6','(a)'):['Pm3'],('6','(b)(i)'):['Pm4'],('6','(b)(ii)'):['Pm4'],('6','(c)'):['Pm5'],('6','(d)'):['Pm6'],('7','(a)'):['PP1'],('7','(b)'):['PP2'],('8',''):['Pp4'],('9',''):['Pc3'],('10','(a)'):['Pa1'],('10','(b)'):['Pa1'],('11',''):['Pc9','Pc10'],('12',''):['Pj12'],('13','(a)(i)'):['Pj11'],('13','(a)(ii)'):['Pj11'],('13','(b)'):['Pj11'],('14','(a)'):['Pm7','Pv4'],('14','(b)'):['Pm13','Pv5'],('15',''):['Pc6'],('16',''):['Pv16','Pv17'],('17','(a)(i)'):['Pc13','Pc18'],('17','(a)(ii)'):['Pc18'],('17','(b)(i)'):['Pc18'],('17','(b)(ii)'):['Pc18'],('17','(c)(i)'):['Pc18'],('17','(c)(ii)'):['Pc18'],('17','(c)(iii)'):['Pc18'],('17','(d)(i)'):['Pc18'],('17','(d)(ii)'):['Pc18']}
deps={('1','(b)(ii)'):['(b)(i)'],('3','(b)'):['(a)'],('4','(a)(ii)'):['(a)(i)'],('4','(b)'):['(a)(ii)'],('5','(b)'):['(a)'],('6','(b)(i)'):['(a)'],('6','(b)(ii)'):['(a)'],('6','(c)'):['(a)','(b)(i)','(b)(ii)'],('13','(b)'):['(a)(i)','(a)(ii)'],('14','(b)'):['(a)'],('17','(a)(ii)'):['(a)(i)'],('17','(b)(i)'):['(a)(i)','(a)(ii)'],('17','(b)(ii)'):['(b)(i)'],('17','(c)(i)'):['(b)(i)','(b)(ii)'],('17','(c)(ii)'):['(b)(i)','(b)(ii)'],('17','(c)(iii)'):['(b)(i)','(b)(ii)'],('17','(d)(i)'):['(b)(i)','(b)(ii)'],('17','(d)(ii)'):['(d)(i)']}
sys.path.insert(0,str(ROOT))
from tools.boards.ocr.fmaths import repair_prompt_geometry
repair_prompt_geometry(units, docs['question_paper'])
lookup={(u['question'],u['part']):u for u in units}
indices={(n,u['part']):i for n,group in byq.items() for i,u in enumerate(group,1)}
def qid(n,label):return f'{PID}_Q{int(n):02}_U{indices[(n,label)]:02}'
fulls={};prompts={}
for n,group in byq.items():
    regions=common([r for u in group for r in u['question_regions']+u['context_regions']])
    # Fill gaps inside the same question so its contextual view is complete.
    full=[]
    for page in sorted(set(r['page'] for r in regions)):
      selected=[r for r in regions if r['page']==page]
      full.append(region(page,min(r['bbox'][1] for r in selected),max(r['bbox'][3] for r in selected)))
    fulls[n]=render(full,f'Q{int(n):02}_full')
    for u in group:
      label=u['part'];idx=indices[(n,label)]
      prompts[(n,label)]=render(u['question_regions'],f'Q{int(n):02}_U{idx:02}')
questions=[]
for u in units:
    n,label=u['question'],u['part'];idx=indices[(n,label)]; question_id=qid(n,label)
    q={'question_id':question_id,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,
       'subject_id':SID,'board':'OCR','level':'A-Level','subject':'Further Mathematics','spec_code':'H645',
       'qualification_code':'H645','module_id':'Y420','component':'Y420','is_as':False,'subject_category':'STEM',
       'year':2023,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*160/144)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y420_{t}' for t in tags[(n,label)]],
       'crossover_spec_points':[],'include_in_custom_pool':True,
       'content':{'question_html':'','question_image_url':prompts[(n,label)],'mark_scheme_html':'',
                  'mark_scheme_image_url':render(u['scheme_regions'],f'Q{int(n):02}_U{idx:02}_scheme','mark_scheme')},
       'context':{'full_question_image_url':fulls[n]},'scheme_scope':'part' if label else 'question',
       'scheme_question_number':n+label,
       'provenance':{'review_status':'model_reviewed','reviewer_type':'model',
          'question_source_sha256':entry['documents']['question_paper']['sha256'],
          'scheme_source_sha256':entry['documents']['mark_scheme']['sha256'],
          'question_source_url':entry['documents']['question_paper']['url'],
          'scheme_source_url':entry['documents']['mark_scheme']['url'],
          'source_regions':normalized(u['question_regions'],'question_paper'),'context_regions':normalized(common(u['context_regions']),'question_paper'),
          'part_scheme_regions':normalized(u['scheme_regions'],'mark_scheme'),'original_parts':[label] if label else []}}
    if label: q.update(parent_question_id=f'{PID}_Q{int(n):02}',part_label=label)
    if u['context_regions']:
      q['context']['stem_image_url']=render(common(u['context_regions']),f'Q{int(n):02}_U{idx:02}_context')
    dependencies=deps.get((n,label),[])
    if dependencies:
      q['depends_on_question_ids']=[qid(n,x) for x in dependencies]
      q['context']['intros']=[{'label':f'Earlier part {x}', 'image_url':prompts[(n,x)]} for x in dependencies]
    questions.append(q)
paper={'paper_id':PID,'paper_type':'real_past_paper','subject_id':SID,'board':'OCR','level':'A-Level',
 'subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645','year':2023,'series':'June',
 'paper_code':'Y420','official_paper_code':'Y420/01','module_ids':['Y420'],'is_as':False,
 'title':'June 2023 · Core Pure','total_marks':144,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':160,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==41 and paper['available_marks']==144
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

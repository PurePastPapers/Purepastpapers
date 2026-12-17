"""Build June 2023 Y421 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y421_2023.py /path/to/downloads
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
PID='OCR_H645_2023_JUNE_Y421'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
# Carry forward statements and diagrams introduced between printed parts.
# Split omitted part labels and prevent later questions leaking into prior schemes.
overrides={('3','(a)'):[(10,77,212)],('3','(b)'):[(10,212,390)],('4','(b)'):[(11,273,438)],('5','(b)'):[(12,193,429)],('6','(b)'):[(13,123,310)],('6','(c)'):[(13,310,382)],('9','(b)'):[(18,77,210)],('10','(b)'):[(19,365,529)],('12','(a)(i)'):[(23,77,123)],('12','(a)(ii)'):[(23,123,487)],('12','(b)'):[(24,77,492)],('13','(b)'):[(25,177,273)],('13','(c)'):[(25,273,305)],('13','(d)'):[(25,305,455)],('13','(f)'):[(27,77,219)]}
# The totals are followed by shaded alternative methods in the same tables.
overrides[('10', '(c)')] = [(20, 77, 539)]
overrides[('13', '(e)')] = [(26, 77, 478)]
for u in units:
    key=(u['question'],u['part'])
    if key in overrides:u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]} for page,lo,hi in overrides[key]]
    if not u['scheme_regions']:raise ValueError(f'Missing scheme {key}')
for number,source_part,targets in [('10','(b)',['(c)']),('13','(b)',['(c)','(d)','(e)','(f)']),('13','(c)',['(d)','(e)','(f)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if sum(Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').histogram()[:160]) >= 14: kept.append(r)
    u['context_regions']=kept
tags={('1',''):['Mw7'],('2',''):['Mi10'],('3','(a)'):['Mr4'],('3','(b)'):['Mr4'],('4','(a)'):['Md7'],('4','(b)'):['Md14','Md15'],('5','(a)'):['Mq1'],('5','(b)'):['Mq6'],('6','(a)'):['Mv1'],('6','(b)'):['Mv1'],('6','(c)'):['Mv1'],('7','(a)'):['Md3','Mw2'],('7','(b)'):['Mw7'],('7','(c)'):['Mw7'],('8','(a)'):['MG9'],('8','(b)'):['MG9'],('9','(a)'):['Mi15'],('9','(b)'):['Mi15'],('10','(a)'):['Mr7'],('10','(b)'):['Mr7'],('10','(c)'):['Mr8'],('11','(a)'):['Md14','Md15'],('11','(b)'):['Md14','Md15'],('12','(a)(i)'):['Mi13'],('12','(a)(ii)'):['Mi16'],('12','(b)'):['Mi17'],('13','(a)'):['Mh5'],('13','(b)'):['Mv2'],('13','(c)'):['Mv2'],('13','(d)'):['Mv11'],('13','(e)'):['Mv12'],('13','(f)'):['Mv12']}
deps={('3','(b)'):['(a)'],('4','(b)'):['(a)'],('5','(b)'):['(a)'],('6','(b)'):['(a)'],('6','(c)'):['(a)'],('7','(b)'):['(a)'],('8','(b)'):['(a)'],('9','(b)'):['(a)'],('10','(b)'):['(a)'],('10','(c)'):['(a)','(b)'],('11','(b)'):['(a)'],('12','(a)(ii)'):['(a)(i)'],('12','(b)'):['(a)(ii)'],('13','(b)'):['(a)'],('13','(c)'):['(b)'],('13','(d)'):['(b)','(c)'],('13','(e)'):['(d)'],('13','(f)'):['(e)']}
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
       'qualification_code':'H645','module_id':'Y421','component':'Y421','is_as':False,'subject_category':'STEM',
       'year':2023,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*135/120)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y421_{t}' for t in tags[(n,label)]],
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
 'paper_code':'Y421','official_paper_code':'Y421/01','module_ids':['Y421'],'is_as':False,
 'title':'June 2023 · Mechanics Major','total_marks':120,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':135,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==32 and paper['available_marks']==120
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

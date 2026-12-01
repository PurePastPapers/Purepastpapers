"""Build June 2025 Y435 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y421_2025.py /path/to/downloads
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
PID='OCR_H645_2025_JUNE_Y435'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
# Source-reviewed schemes: many question numbers are omitted after the first part.
bands={('1','(a)'):(12,90,421),('1','(b)'):(12,421,525),('1','(c)'):(13,47,385),('1','(d)'):(14,47,462),('2','(a)'):(15,62,342),('2','(b)(i)'):(15,342,525),('2','(b)(ii)'):(16,47,331),('2','(b)(iii)'):(17,62,203),('2','(c)'):(17,203,390),('3','(a)'):(18,75,230),('3','(b)'):(18,230,514),('3','(c)'):(19,47,138),('3','(d)(i)'):(19,138,228),('3','(d)(ii)'):(19,228,500),('4','(a)'):(20,61,430),('4','(b)'):(21,47,397),('4','(c)'):(22,61,465),('4','(d)'):(23,62,432),('5','(a)(i)'):(24,62,440),('5','(a)(ii)'):(25,47,395),('5','(b)'):(26,62,525),('5','(c)(i)'):(27,230,424),('5','(c)(ii)'):(28,62,217),('5','(c)(iii)'):(28,217,455)}
for u in units:
    key=(u['question'],u['part']);page,lo,hi=bands[key]
    u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]}]
    if key==('5','(b)'):u['scheme_regions'].append({'page':27,'bbox':[40,47,800,230]})
for number, source_part, targets in [('2','(b)(i)',['(b)(ii)','(b)(iii)','(c)']),('3','(c)',['(d)(i)','(d)(ii)']),('3','(d)(i)',['(d)(ii)']),('5','(c)(i)',['(c)(ii)','(c)(iii)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').getextrema()[0] <= 225: kept.append(r)
    u['context_regions']=kept
tags={('1','(a)'):['Xa1'],('1','(b)'):['Xa1'],('1','(c)'):['Xa1'],('1','(d)'):['Xa1'],('2','(a)'):['Xs8'],('2','(b)(i)'):['Xs8'],('2','(b)(ii)'):['Xs1','Xs9'],('2','(b)(iii)'):['Xs1','Xs9'],('2','(c)'):['Xs3'],('3','(a)'):['Xa1'],('3','(b)'):['Xa6'],('3','(c)'):['Xa3'],('3','(d)(i)'):['Xa5'],('3','(d)(ii)'):['Xa6'],('4','(a)'):['Xc3','Xc4'],('4','(b)'):['Xc2','Xc4'],('4','(c)'):['Xc6','Xc7'],('4','(d)'):['Xc2'],('5','(a)(i)'):['Xm2'],('5','(a)(ii)'):['Xm2'],('5','(b)'):['Xm1','Xm2'],('5','(c)(i)'):['Xm6'],('5','(c)(ii)'):['Xm6'],('5','(c)(iii)'):['Xm1','Xm6']}
deps={('1','(d)'):['(b)'],('2','(b)(i)'):['(a)'],('2','(b)(ii)'):['(b)(i)'],('2','(b)(iii)'):['(b)(i)'],('2','(c)'):['(a)'],('3','(d)(ii)'):['(d)(i)'],('5','(a)(ii)'):['(a)(i)'],('5','(b)'):['(a)(ii)'],('5','(c)(ii)'):['(c)(i)'],('5','(c)(iii)'):['(c)(i)']}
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
       'qualification_code':'H645','module_id':'Y435','component':'Y435','is_as':False,'subject_category':'STEM',
       'year':2025,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*75/60)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y435_{t}' for t in tags[(n,label)]],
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
 'subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645','year':2025,'series':'June',
 'paper_code':'Y435','official_paper_code':'Y435/01','module_ids':['Y435'],'is_as':False,
 'title':'June 2025 · Extra Pure','total_marks':60,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':75,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==24 and paper['available_marks']==60
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

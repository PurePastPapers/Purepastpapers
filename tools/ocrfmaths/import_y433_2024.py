"""Build June 2024 Y433 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y421_2024.py /path/to/downloads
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
PID='OCR_H645_2024_JUNE_Y433'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
# Both methods printed after the final answer are headed 'Question 6c'.
next(u for u in byq['6'] if u['part'] == '(c)')['scheme_regions'].append(
    {'page': 19, 'bbox': [34, 54, 812, 492]})
# Carry forward statements and diagrams introduced between printed parts.
# Split nested references whose automatic anchors were missing, and remove
# later answers incorrectly absorbed into the preceding part's crop.
overrides={('2','(a)'):[(11,78,377)],('2','(b)(i)'):[(12,78,274)],('2','(b)(ii)'):[(12,274,391)],('5','(a)'):[(16,78,298)],('5','(b)(i)'):[(16,298,328)],('5','(b)(ii)'):[(16,328,359)],('5','(c)'):[(17,78,290)],('5','(d)(i)'):[(17,290,320)],('5','(d)(ii)'):[(17,320,352)],('6','(d)'):[(18,273,438)],('6','(e)(i)'):[(18,438,468)],('6','(e)(ii)'):[(18,468,529)]}
for u in units:
    key=(u['question'],u['part'])
    if key in overrides:u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]} for page,lo,hi in overrides[key]]
    if not u['scheme_regions']:raise ValueError(f'Missing scheme {key}')
for number, source_part, targets in [('5','(b)(i)',['(b)(ii)']),('5','(d)(i)',['(d)(ii)']),('6','(e)(i)',['(e)(ii)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if sum(Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').histogram()[:160]) >= 14: kept.append(r)
    u['context_regions']=kept
tags={('1','(a)'):['AA10'],('1','(b)'):['AA10'],('1','(c)'):['AA10'],('2','(a)'):['AN6'],('2','(b)(i)'):['AN5'],('2','(b)(ii)'):['AN5'],('2','(c)'):['AN5'],('2','(d)'):['AN7'],('3','(a)'):['AN10','AL6'],('3','(b)'):['AN11'],('3','(c)'):['AN12'],('3','(d)'):['AN12'],('3','(e)'):['AN12'],('3','(f)'):['AL6'],('4',''):['AL7','AL8'],('5','(a)'):['AN8'],('5','(b)(i)'):['AN9'],('5','(b)(ii)'):['AN9'],('5','(c)'):['AN9'],('5','(d)(i)'):['AN9'],('5','(d)(ii)'):['AN9'],('6','(a)'):['AL12'],('6','(b)'):['AL12'],('6','(c)'):['AL12'],('6','(d)'):['AL12'],('6','(e)(i)'):['AL12'],('6','(e)(ii)'):['AL12']}
deps={('1','(c)'):['(b)'],('2','(b)(ii)'):['(b)(i)'],('2','(c)'):['(b)(i)'],('3','(c)'):['(b)'],('3','(e)'):['(d)'],('5','(b)(ii)'):['(b)(i)'],('5','(c)'):['(b)(i)'],('5','(d)(ii)'):['(d)(i)'],('6','(b)'):['(a)'],('6','(c)'):['(a)'],('6','(d)'):['(a)'],('6','(e)(ii)'):['(e)(i)']}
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
       'qualification_code':'H645','module_id':'Y433','component':'Y433','is_as':False,'subject_category':'STEM',
       'year':2024,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*75/60)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y433_{t}' for t in tags[(n,label)]],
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
 'subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645','year':2024,'series':'June',
 'paper_code':'Y433','official_paper_code':'Y433/01','module_ids':['Y433'],'is_as':False,
 'title':'June 2024 · Modelling with Algorithms','total_marks':60,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':75,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==27 and paper['available_marks']==60
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

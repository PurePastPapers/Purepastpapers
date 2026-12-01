"""Build June 2025 Y432 from source-reviewed regions and the OCR PDFs.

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
PID='OCR_H645_2025_JUNE_Y432'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
# Source-checked scheme bands replace incorrectly cross-assigned parser results.
bands={('1','(a)'):(13,75,114),('1','(b)'):(13,114,177),('1','(c)'):(13,177,279),('1','(d)'):(13,279,373),('2','(a)'):(14,87,256),('2','(b)'):(14,256,370),('2','(c)'):(14,370,438),('3','(a)'):(15,75,240),('3','(b)'):(15,240,303),('3','(c)'):(15,303,423),('3','(d)'):(15,423,468),('4','(a)(i)'):(16,87,264),('4','(a)(ii)'):(16,264,405),('4','(a)(iii)'):(17,60,77),('4','(b)'):(17,60,258),('5','(a)(i)'):(18,75,189),('5','(a)(ii)'):(18,189,468),('5','(a)(iii)'):(18,468,500),('5','(b)'):(19,75,127),('5','(c)'):(19,127,218),('5','(d)'):(19,218,515),('6','(a)'):(20,87,164),('6','(b)'):(20,164,512),('7','(a)'):(21,74,101),('7','(b)'):(21,101,178),('7','(c)'):(21,178,400),('7','(d)'):(22,74,294),('7','(e)'):(22,294,338)}
for u in units:
    key=(u['question'],u['part']);page,lo,hi=bands[key]
    u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]}]
# 4(a)(iii) begins at the foot of page 16 and continues onto page 17.
next(u for u in byq['4'] if u['part']=='(a)(iii)')['scheme_regions']=[{'page':16,'bbox':[40,405,800,478]}]
for number, source_part, targets in [('3','(c)',['(d)']),('5','(b)',['(c)','(d)']),('5','(c)',['(d)']),('7','(c)',['(d)','(e)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').getextrema()[0] <= 225: kept.append(r)
    u['context_regions']=kept
tags={('1','(a)'):['SR14'],('1','(b)'):['SR13'],('1','(c)'):['SR13'],('1','(d)'):['SR15'],('2','(a)'):['Sb11','Sb12'],('2','(b)'):['Sb12'],('2','(c)'):['Sb1'],('3','(a)'):['SR16'],('3','(b)'):['Sx2'],('3','(c)'):['SR18'],('3','(d)'):['SR18'],('4','(a)(i)'):['SR9'],('4','(a)(ii)'):['SR9'],('4','(a)(iii)'):['SR8'],('4','(b)'):['SR8'],('5','(a)(i)'):['SR10'],('5','(a)(ii)'):['SR10'],('5','(a)(iii)'):['SR10'],('5','(b)'):['Sx1'],('5','(c)'):['SH3'],('5','(d)'):['SH3','SH4'],('6','(a)'):['Sb9','Sb5'],('6','(b)'):['Sb9'],('7','(a)'):['SR2'],('7','(b)'):['SR3'],('7','(c)'):['SR1'],('7','(d)'):['SR2'],('7','(e)'):['SR1']}
deps={('2','(b)'):['(a)'],('3','(d)'):['(c)'],('4','(a)(iii)'):['(a)(i)'],('4','(b)'):['(a)(iii)'],('5','(b)'):['(a)(iii)'],('5','(c)'):['(a)(iii)'],('5','(d)'):['(a)(iii)','(c)'],('7','(b)'):['(a)'],('7','(d)'):['(a)','(c)'],('7','(e)'):['(c)']}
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
       'qualification_code':'H645','module_id':'Y432','component':'Y432','is_as':False,'subject_category':'STEM',
       'year':2025,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*75/60)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y432_{t}' for t in tags[(n,label)]],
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
 'paper_code':'Y432','official_paper_code':'Y432/01','module_ids':['Y432'],'is_as':False,
 'title':'June 2025 · Statistics Minor','total_marks':60,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':75,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==28 and paper['available_marks']==60
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

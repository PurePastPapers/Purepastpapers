"""Build June 2024 Y436 from source-reviewed regions and the OCR PDFs.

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
PID='OCR_H645_2024_JUNE_Y436'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
def read(path): return json.loads((ROOT/path).read_text())
entry=next(p for p in read('data/imports/ocrfmaths/inventory.json')['papers'] if p['paper_id']==PID)
audit=next(p for p in read('data/imports/ocrfmaths/structural-audit.json')['papers'] if p['paper_id']==PID)
assert audit['status']=='scheme_references_unmatched'
files={k:source/v['file_name'] for k,v in entry['documents'].items()}
for k in ('question_paper','answer_booklet','mark_scheme'):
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
# Unnumbered continuation tables on pages 15–22 defeat the automatic matcher.
bands={('1','(b)(ii)'):[(14,94,305)],('2','(a)(i)'):[(15,78,110)],('2','(a)(ii)'):[(15,110,158)],('2','(b)(i)'):[(15,158,413)],('2','(b)(ii)'):[(15,413,446)],('2','(c)(i)'):[(15,446,478)],('2','(c)(ii)'):[(15,478,525)],('2','(c)(iii)'):[(16,62,94)],('2','(c)(iv)'):[(16,94,143)],('2','(c)(v)'):[(16,143,175)],('2','(d)(i)'):[(16,175,207)],('2','(d)(ii)'):[(16,207,320)],('2','(d)(iii)'):[(16,320,515)],('2','(d)(iv)'):[(17,78,302)],('3','(a)(i)'):[(18,78,111)],('3','(a)(ii)'):[(18,111,166)],('3','(a)(iii)'):[(18,166,316)],('3','(b)(i)'):[(19,78,325)],('3','(b)(ii)'):[(19,325,438)],('3','(b)(iii)'):[(19,438,472)],('3','(c)(i)'):[(20,78,270)],('3','(c)(ii)'):[(20,270,318)],('3','(c)(iii)'):[(20,318,397)],('3','(c)(iv)'):[(20,397,432)],('3','(d)(i)'):[(21,78,381)],('3','(d)(ii)'):[(21,381,429)],('3','(d)(iii)'):[(21,429,525),(22,60,77)],('3','(d)(iv)'):[(22,77,145)]}
for u in units:
    key=(u['question'],u['part'])
    if key in bands:u['scheme_regions']=[{'page':page,'bbox':[40,lo,800,hi]} for page,lo,hi in bands[key]]
    if not u['scheme_regions']:raise ValueError(f'Missing scheme {key}')
for number, source_part, targets in [('1','(a)(v)',['(a)(vi)','(a)(vii)']),('2','(c)(iv)',['(c)(v)']),('3','(d)(iii)',['(d)(iv)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets:next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if sum(Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').histogram()[:160]) >= 14: kept.append(r)
    u['context_regions']=kept
tags={('1','(a)(i)'):['TC1'],('1','(a)(ii)'):['TC4'],('1','(a)(iii)'):['TC4'],('1','(a)(iv)'):['TC4'],('1','(a)(v)'):['TC4'],('1','(a)(vi)'):['TC4'],('1','(a)(vii)'):['TC4'],('1','(b)(i)'):['TC2','TC4'],('1','(b)(ii)'):['TC2','TC4'],('2','(a)(i)'):['TT7'],('2','(a)(ii)'):['TT7'],('2','(b)(i)'):['TT1','TT7'],('2','(b)(ii)'):['TT1','TT7'],('2','(c)(i)'):['TT4'],('2','(c)(ii)'):['TT4'],('2','(c)(iii)'):['TT4'],('2','(c)(iv)'):['TT4'],('2','(c)(v)'):['TT4'],('2','(d)(i)'):['TT4'],('2','(d)(ii)'):['TT3'],('2','(d)(iii)'):['TT3','TT4'],('2','(d)(iv)'):['TT3','TT4'],('3','(a)(i)'):['Tc1'],('3','(a)(ii)'):['Tc6'],('3','(a)(iii)'):['Tc6'],('3','(b)(i)'):['Tc6'],('3','(b)(ii)'):['Tc6'],('3','(b)(iii)'):['Tc2'],('3','(c)(i)'):['Tc3','Tc7'],('3','(c)(ii)'):['Tc7'],('3','(c)(iii)'):['Tc8'],('3','(c)(iv)'):['Tc8'],('3','(d)(i)'):['Tc3','Tc7'],('3','(d)(ii)'):['Tc7'],('3','(d)(iii)'):['Tc7'],('3','(d)(iv)'):['Tc7']}
deps={('1','(a)(ii)'):['(a)(i)'],('1','(a)(vi)'):['(a)(v)'],('1','(a)(vii)'):['(a)(vi)'],('1','(b)(ii)'):['(b)(i)'],('2','(a)(ii)'):['(a)(i)'],('2','(b)(ii)'):['(b)(i)'],('2','(c)(iii)'):['(b)(ii)'],('2','(c)(v)'):['(c)(iv)'],('2','(d)(iv)'):['(c)(iv)','(c)(v)','(d)(iii)'],('3','(a)(iii)'):['(a)(ii)'],('3','(b)(ii)'):['(b)(i)'],('3','(c)(ii)'):['(c)(i)'],('3','(c)(iii)'):['(a)(i)','(c)(ii)'],('3','(c)(iv)'):['(c)(ii)'],('3','(d)(i)'):['(c)(i)'],('3','(d)(ii)'):['(d)(i)'],('3','(d)(iii)'):['(d)(i)'],('3','(d)(iv)'):['(d)(i)','(d)(iii)']}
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
       'qualification_code':'H645','module_id':'Y436','component':'Y436','is_as':False,'subject_category':'STEM',
       'year':2024,'series':'June','question_number':n,'marks':u['marks'],
       'estimated_minutes':max(1,round(u['marks']*105/60)),'difficulty':'medium',
       'primary_spec_points':[f'OCR_FMATH_H645_Y436_{t}' for t in tags[(n,label)]],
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
 'paper_code':'Y436','official_paper_code':'Y436/01','module_ids':['Y436'],'is_as':False,
 'title':'June 2024 · Further Pure with Technology','total_marks':60,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':105,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url']}
assert len(questions)==36 and paper['available_marks']==60
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

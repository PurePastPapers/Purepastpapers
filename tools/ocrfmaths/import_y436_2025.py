"""Build June 2025 Y436 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y436_2025.py /path/to/downloads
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
PID='OCR_H645_2025_JUNE_Y436'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
        page=docs[region.get('document', kind)][region['page']-1]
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
# Q1(a)(i) extends over two pages, and Q1(a)(ii) follows on page 13.
for u in units:
    key=(u['question'],u['part'])
    if key==('1','(a)(i)'):
        u['scheme_regions']=[{'page':12,'bbox':[40,90,800,525]},{'page':13,'bbox':[40,75,800,225]}]
    if key==('1','(a)(ii)'):
        u['scheme_regions']=[{'page':13,'bbox':[40,226,800,262]}]
    if not u['scheme_regions']: raise ValueError(f'Missing scheme {key}')
# Preserve statements introduced between parts and needed later.
for number, source_part, targets in [('1','(b)',['(c)','(d)','(e)','(f)','(g)']),('2','(a)(ii)',['(a)(iii)']),('2','(b)(ii)',['(b)(iii)','(b)(iv)','(b)(v)']),('2','(b)(iv)',['(b)(v)'])]:
    extra=next(u for u in byq[number] if u['part']==source_part)['context_regions']
    for target in targets: next(u for u in byq[number] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').getextrema()[0] <= 225: kept.append(r)
    u['context_regions']=kept
tags={
('1','(a)(i)'):['TC1','TC4'],('1','(a)(ii)'):['TC4'],('1','(b)'):['TC5'],('1','(c)'):['TC6'],('1','(d)'):['TC7'],('1','(e)'):['TC4'],('1','(f)'):['TC1','TC4'],('1','(g)'):['TC5','TC4'],
('2','(a)(i)'):['TT4'],('2','(a)(ii)'):['TT5'],('2','(a)(iii)'):['TT4','TT5'],('2','(b)(i)'):['TT3'],('2','(b)(ii)'):['TT1','TT6'],('2','(b)(iii)'):['TT1','TT6'],('2','(b)(iv)'):['TT4','TT6'],('2','(b)(v)'):['TT4'],('2','(c)'):['TT4','TT10'],
('3','(a)(i)'):['Tc4','Tc5'],('3','(a)(ii)'):['Tc5'],('3','(a)(iii)'):['Tc5'],('3','(b)'):['Tc6'],('3','(c)(i)'):['Tc3','Tc9'],('3','(c)(ii)'):['Tc10'],('3','(c)(iii)'):['Tc10'],('3','(c)(iv)'):['Tc10']}
deps={('1','(a)(ii)'):['(a)(i)'],('1','(c)'):['(b)'],('1','(d)'):['(b)','(c)'],('1','(e)'):['(d)'],('1','(f)'):['(e)'],('1','(g)'):['(e)'],('2','(a)(iii)'):['(a)(ii)'],('2','(b)(iii)'):['(b)(ii)'],('2','(b)(iv)'):['(b)(iii)'],('2','(b)(v)'):['(b)(iv)'],('3','(a)(ii)'):['(a)(i)'],('3','(a)(iii)'):['(a)(i)'],('3','(c)(ii)'):['(c)(i)'],('3','(c)(iii)'):['(c)(i)'],('3','(c)(iv)'):['(c)(i)']}
sys.path.insert(0,str(ROOT))
from tools.boards.ocr.fmaths import repair_prompt_geometry
repair_prompt_geometry(units, docs['question_paper'])
lookup={(u['question'],u['part']):u for u in units}
indices={(n,u['part']):i for n,group in byq.items() for i,u in enumerate(group,1)}
def qid(n,label):return f'{PID}_Q{int(n):02}_U{indices[(n,label)]:02}'
# Blank axes supplied in the answer booklet are part of the printable prompt.
booklet_axes = {
    ('1', '(a)(i)'): [{'page': 2, 'bbox': [53, 65, 449, 745], 'document': 'answer_booklet'}],
    ('1', '(f)'): [{'page': 6, 'bbox': [67, 65, 449, 289], 'document': 'answer_booklet'}],
    ('3', '(a)(iii)'): [{'page': 12, 'bbox': [49, 65, 494, 307], 'document': 'answer_booklet'}],
    ('3', '(b)'): [{'page': 12, 'bbox': [65, 314, 462, 516], 'document': 'answer_booklet'}],
}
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
      regions = u['question_regions'] + booklet_axes.get((n, label), [])
      prompts[(n,label)]=render(regions,f'Q{int(n):02}_U{idx:02}')
questions=[]
for u in units:
    n,label=u['question'],u['part'];idx=indices[(n,label)]; question_id=qid(n,label)
    q={'question_id':question_id,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,
       'subject_id':SID,'board':'OCR','level':'A-Level','subject':'Further Mathematics','spec_code':'H645',
       'qualification_code':'H645','module_id':'Y436','component':'Y436','is_as':False,'subject_category':'STEM',
       'year':2025,'series':'June','question_number':n,'marks':u['marks'],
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
    if axes := booklet_axes.get((n, label)):
      q['provenance'].update(
          answer_booklet_source_sha256=entry['documents']['answer_booklet']['sha256'],
          answer_booklet_source_url=entry['documents']['answer_booklet']['url'],
          answer_booklet_regions=normalized(axes, 'answer_booklet'),
      )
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
 'paper_code':'Y436','official_paper_code':'Y436/01','module_ids':['Y436'],'is_as':False,
 'title':'June 2025 · Further Pure with Technology','total_marks':60,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':105,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url']}
assert len(questions)==25 and paper['available_marks']==60
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

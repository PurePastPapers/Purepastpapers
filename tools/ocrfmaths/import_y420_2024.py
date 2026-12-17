"""Build June 2024 Y420 from source-reviewed regions and the OCR PDFs.

Usage: python tools/ocrfmaths/import_y420_2024.py /path/to/downloads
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
PID='OCR_H645_2024_JUNE_Y420'; SID='OCR_ALEVEL_FMATH_H645'; source=Path(sys.argv[1])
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
# OCR gives examples of B1 (7a) and A1 (10c) at the back of the scheme.
# The printed condition for the method mark is on the first page of 10c.
for number, part, pages in [('7', '(a)', [(36, 63, 508)]),
                           ('10', '(c)', [(37, 63, 529), (38, 62, 142)])]:
    unit = next(u for u in byq[number] if u['part'] == part)
    unit['scheme_regions'].extend({'page': n, 'bbox': [34, top, 808, end]}
                                  for n, top, end in pages)
# Q5(a) contains three-column vectors extending above and below its baseline.
# Keep the full vector symbols with the question and remove the redundant sliver.
byq['5'][0]['question_regions']=[region(2,555,615)]
byq['5'][1]['context_regions']=[]
# The OCR scheme misprints the second Q17(a) anchor with a leading backtick.
# Split both source rows at the verified printed boundary.
for u in byq['17']:
    if u['part']=='(a)(i)':u['scheme_regions']=[{'page':34,'bbox':[40,84,800,150]}]
    if u['part']=='(a)(ii)':u['scheme_regions']=[{'page':34,'bbox':[40,150,800,237]}]
# The line L is introduced after 11(a) and reused in all later parts.
extra=next(u for u in byq['11'] if u['part']=='(b)')['context_regions']
for target in ('(c)','(d)','(e)'):
    next(u for u in byq['11'] if u['part']==target)['context_regions'].extend(extra)
for u in units:
    if not u['scheme_regions']:raise ValueError(f"Missing scheme Q{u['question']}{u['part']}")
    kept=[]
    for r in u['context_regions']:
        pix=docs['question_paper'][r['page']-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(r['bbox']),alpha=False)
        if sum(Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').histogram()[:160])>=14:kept.append(r)
    u['context_regions']=kept

tags={('1',''):['Ps2'],('2','(a)(i)'):['Pj4'],('2','(a)(ii)'):['Pj4'],('2','(b)'):['Pj7'],('3',''):['Pa1'],('4',''):['Pc2'],('5','(a)'):['Pv7'],('5','(b)'):['Pv8'],('6','(a)'):['Pj11'],('6','(b)'):['Pj11'],('7','(a)'):['Pc1'],('7','(b)'):['Pc1'],('8','(a)'):['Pm4'],('8','(b)(i)'):['Pm7'],('8','(b)(ii)'):['Pm8'],('8','(c)'):['Pp5'],('8','(d)'):['Pm5'],('9','(a)'):['PP2'],('9','(b)'):['PP3'],('10','(a)'):['Ps5'],('10','(b)'):['Ps5'],('10','(c)'):['Ps4'],('11','(a)'):['Pv17'],('11','(b)'):['Pv9'],('11','(c)'):['Pv14'],('11','(d)'):['Pv15'],('11','(e)'):['Pv17'],('12','(a)(i)'):['Pa3','Pa7'],('12','(a)(ii)'):['Pa3'],('12','(b)'):['Pa5'],('13','(a)(i)'):['Pj14','Pj18'],('13','(a)(ii)'):['Pj14','Pj18'],('13','(b)(i)'):['Pj14'],('13','(b)(ii)'):['Pj14'],('14','(a)'):['Pc13','Pc14'],('14','(b)'):['Pc13'],('15','(a)'):['Pv4','Pv5'],('15','(b)'):['Pv5'],('16',''):['Pc4','Pc6'],('17','(a)(i)'):['Pp19'],('17','(a)(ii)'):['Pp19','Pp20'],('17','(b)'):['Pc9','Pc10'],('17','(c)(i)'):['Pp22'],('17','(c)(ii)'):['Pc10'],('17','(d)'):['Pp22']}
deps={('5','(b)'):['(a)'],('7','(b)'):['(a)'],('8','(b)(i)'):['(a)'],('8','(b)(ii)'):['(a)','(b)(i)'],('8','(c)'):['(a)'],('8','(d)'):['(a)','(c)'],('10','(b)'):['(a)'],('10','(c)'):['(a)'],('11','(e)'):['(a)','(b)','(c)','(d)'],('12','(a)(ii)'):['(a)(i)'],('13','(b)(ii)'):['(b)(i)'],('14','(b)'):['(a)'],('15','(b)'):['(a)'],('17','(a)(ii)'):['(a)(i)'],('17','(b)'):['(a)(ii)'],('17','(c)(i)'):['(b)'],('17','(c)(ii)'):['(b)']}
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
       'year':2024,'series':'June','question_number':n,'marks':u['marks'],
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
 'subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645','year':2024,'series':'June',
 'paper_code':'Y420','official_paper_code':'Y420/01','module_ids':['Y420'],'is_as':False,
 'title':'June 2024 · Core Pure','total_marks':144,'available_marks':sum(q['marks'] for q in questions),
 'duration_minutes':160,'question_ids':[q['question_id'] for q in questions], 'coverage_status':'complete',
 'full_paper_pdf_url':entry['documents']['question_paper']['url'],
 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],
 'examiner_report_url':entry['documents']['examiner_report']['url']}
assert len(questions)==45 and paper['available_marks']==144
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
paper['data_sheet_url']=entry['data_sheet']['url']
write_pack('ocrfmaths',paper,questions,assets,repo=ROOT)
for doc in docs.values():doc.close()

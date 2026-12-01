"""Rebuild the source-image-based scored units for June 2019 Y434 Q1.

Supply the directory containing the three OCR PDFs; coordinates are PDF points.
"""
import hashlib
import io
import shutil
import json
import sys
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
source = Path(sys.argv[1])
files = {'question_paper':'621190-question-paper-numerical-methods.pdf', 'mark_scheme':'621384-mark-scheme-numerical-methods.pdf', 'examiner_report':'622827-examiners-report-numerical-methods.pdf', 'answer_booklet':'621189-question-paper-numerical-methods-pab.pdf'}
paper_id = 'OCR_H645_2019_JUNE_Y434'
subject_id = 'OCR_ALEVEL_FMATH_H645'
inventory = json.loads((ROOT/'data/imports/ocrfmaths/inventory.json').read_text())
entry = next(p for p in inventory['papers'] if p['paper_id'] == paper_id)
for kind, name in files.items():
    digest = hashlib.sha256((source/name).read_bytes()).hexdigest()
    if digest != entry['documents'][kind]['sha256']:
        raise ValueError(f'Source hash mismatch: {name}')
assets = ROOT/'assets/ocrfmaths'/paper_id
assets.mkdir(parents=True, exist_ok=True)
def crop(kind, page, rect, name):
    with fitz.open(source/files[kind]) as pdf:
        p = pdf[page-1]
        pix = p.get_pixmap(matrix=fitz.Matrix(2,2), clip=fitz.Rect(rect), alpha=False)
        pix.save(assets/name)
    return f'assets/ocrfmaths/{paper_id}/{name}'

stem = crop('question_paper',3,(45,83,553,416),'Q01_context.png')
full = crop('question_paper',3,(45,83,553,613),'Q01_full.png')
full_scheme = crop('mark_scheme',6,(57,61,784,337),'Q01_scheme.png')
rows = [
 ('a',2,(45,420,553,445),(57,61,784,166),['OCR_FMATH_H645_Y434_NQ1']),
 ('b',2,(45,448,553,473),(57,165,784,241),['OCR_FMATH_H645_Y434_NU4','OCR_FMATH_H645_Y434_NU6']),
 ('c',1,(45,477,553,543),(57,241,784,286),['OCR_FMATH_H645_Y434_NU1','OCR_FMATH_H645_Y434_NU6']),
 ('d',1,(45,547,553,613),(57,287,784,337),['OCR_FMATH_H645_Y434_NU1','OCR_FMATH_H645_Y434_NU6']),
]
questions=[]
for i,(part, marks, qrect, srect, points) in enumerate(rows,1):
    qid=f'{paper_id}_Q01_U{i:02}'
    questions.append({'question_id':qid,'parent_question_id':f'{paper_id}_Q01','part_label':f'({part})',
      'source_type':'real_past_paper','is_sample':False,'paper_id':paper_id,'subject_id':subject_id,
      'board':'OCR','level':'A-Level','subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645',
      'module_id':'Y434','component':'Y434','is_as':False,'subject_category':'STEM','year':2019,'series':'June',
      'question_number':'1','marks':marks,'estimated_minutes':max(2,marks*2),'difficulty':'medium',
      'primary_spec_points':points,'crossover_spec_points':[],'include_in_custom_pool':True,
      'content':{'question_html':'','question_image_url':crop('question_paper',3,qrect,f'Q01_U{i:02}.png'),
                 'mark_scheme_html':'','mark_scheme_image_url':crop('mark_scheme',6,srect,f'Q01_U{i:02}_scheme.png')},
      'context':{'stem_image_url':stem,'full_question_image_url':full,'full_scheme_image_url':full_scheme},
      'scheme_scope':'part','scheme_question_number':f'1({part})',
      'provenance':{'review_status':'model_reviewed','reviewer_type':'model',
        'question_source_sha256':entry['documents']['question_paper']['sha256'],
        'scheme_source_sha256':entry['documents']['mark_scheme']['sha256'],
        'question_source_url':entry['documents']['question_paper']['url'],'scheme_source_url':entry['documents']['mark_scheme']['url'],
        'source_regions':[{'page':3,'bbox_points':list(qrect)}], 'context_regions':[{'page':3,'bbox_points':[45,83,553,416]}],
        'part_scheme_regions':[{'page':6,'bbox_points':list(srect)}], 'original_parts':[f'({part})']}})
# Question 3 includes the official answer-booklet difference table; parts (b)
# and (c) depend on it, while (d) and (e) use the polynomial from (c).
q3stem = crop('question_paper',5,(45,270,553,413),'Q03_context.png')
q3full = crop('question_paper',5,(45,270,553,595),'Q03_full.png')
q3scheme1 = crop('mark_scheme',8,(57,61,784,525),'Q03_scheme_page8.png')
q3scheme2 = crop('mark_scheme',9,(57,61,784,165),'Q03_scheme_page9.png')
rows3 = [
 ('a',3,(45,416,553,441),8,(57,78,784,267)),
 ('b',1,(45,444,553,469),8,(57,268,784,310)),
 ('c',4,(45,472,553,497),8,(57,310,784,459)),
 ('d',2,(45,500,553,566),8,(57,460,784,524)),
 ('e',1,(45,570,553,595),9,(57,78,784,165)),
]
for i,(part, marks, qrect, spage, srect) in enumerate(rows3,1):
    qid=f'{paper_id}_Q03_U{i:02}'
    image_url=crop('question_paper',5,qrect,f'Q03_U{i:02}.png')
    context={'stem_image_url':q3stem,'full_question_image_url':q3full}
    if part == 'a':
        # Keep the printed answer table directly below the instruction.
        table_url = crop('answer_booklet',4,(60,65,480,360),'Q03_answer_table.png')
        path=ROOT/image_url
        with Image.open(path) as qimage, Image.open(ROOT/table_url) as table:
            combined=Image.new('RGB',(max(qimage.width,table.width),qimage.height+table.height),'white')
            combined.paste(qimage,(0,0));combined.paste(table,(0,qimage.height));combined.save(path)
    question={'question_id':qid,'parent_question_id':f'{paper_id}_Q03','part_label':f'({part})',
      'source_type':'real_past_paper','is_sample':False,'paper_id':paper_id,'subject_id':subject_id,
      'board':'OCR','level':'A-Level','subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645',
      'module_id':'Y434','component':'Y434','is_as':False,'subject_category':'STEM','year':2019,'series':'June',
      'question_number':'3','marks':marks,'estimated_minutes':max(2,marks*2),'difficulty':'medium',
      'primary_spec_points':['OCR_FMATH_H645_Y434_Nf1','OCR_FMATH_H645_Y434_Nf2'],
      'crossover_spec_points':[],'include_in_custom_pool':True,
      'content':{'question_html':'','question_image_url':image_url,'mark_scheme_html':'',
                 'mark_scheme_image_url':crop('mark_scheme',spage,srect,f'Q03_U{i:02}_scheme.png')},
      'context':context,'scheme_scope':'part','scheme_question_number':f'3({part})',
      'provenance':{'review_status':'model_reviewed','reviewer_type':'model',
        'question_source_sha256':entry['documents']['question_paper']['sha256'],
        'answer_booklet_source_sha256':entry['documents']['answer_booklet']['sha256'],
        'scheme_source_sha256':entry['documents']['mark_scheme']['sha256'],
        'question_source_url':entry['documents']['question_paper']['url'],'scheme_source_url':entry['documents']['mark_scheme']['url'],
        'source_regions':[{'page':5,'bbox_points':list(qrect)}],
        'context_regions':[{'page':5,'bbox_points':[45,270,553,413]}],
        'part_scheme_regions':[{'page':spage,'bbox_points':list(srect)}], 'original_parts':[f'({part})']}}
    if part == 'a': question['provenance']['answer_booklet_regions']=[{'page':4,'bbox_points':[60,65,480,360]}]
    if part in ('b','c'): question['depends_on_question_ids']=[f'{paper_id}_Q03_U01']
    if part in ('d','e'):
        question['depends_on_question_ids']=[f'{paper_id}_Q03_U03']
        question['context']['intros']=[{'label':'Earlier part (c)', 'image_url':questions[-1]['content']['question_image_url'] if part == 'd' else questions[-2]['content']['question_image_url']}]
    questions.append(question)
from y434_remaining import add_questions
add_questions(questions, crop, ROOT, paper_id, subject_id, entry)
paper={'paper_id' :paper_id,'paper_type':'real_past_paper','subject_id':subject_id,'board':'OCR','level':'A-Level',
 'subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645','year':2019,'series':'June',
 'paper_code':'Y434','official_paper_code':'Y434/01','module_ids':['Y434'],'is_as':False,
 'title':'June 2019 · Numerical Methods','total_marks':60,'duration_minutes':75,'question_ids':[q['question_id'] for q in questions],
 'full_paper_pdf_url':entry['documents']['question_paper']['url'], 'full_mark_scheme_pdf_url':entry['documents']['mark_scheme']['url'],
 'official_source_url':entry['documents']['question_paper']['url'],'examiner_report_url':entry['documents']['examiner_report']['url'],
 'available_marks':sum(q['marks'] for q in questions),'coverage_status':'complete','incomplete':False,
 'import_note':'Complete paper: all 60 marks.'}
# Use the native lossless source-image catalogue consumed by practice, export and AI marking.
sys.path.insert(0, str(ROOT/'tools/boards/common'))
from packs import write_pack
asset_bytes={}
def convert(value):
    if isinstance(value,dict): return {k:convert(v) for k,v in value.items()}
    if isinstance(value,list): return [convert(v) for v in value]
    if isinstance(value,str) and value.startswith(f'assets/ocrfmaths/{paper_id}/') and value.endswith('.png'):
        target=value[:-4]+'.webp'
        if target not in asset_bytes:
            with Image.open(ROOT/value) as im:
                buf=io.BytesIO(); im.save(buf,format='WEBP',lossless=True,method=6);asset_bytes[target]=buf.getvalue()
        return target
    return value
questions=convert(questions)
paper['assessment_resources']=[{'label':'Official printed answer booklet (PDF)','url':entry['documents']['answer_booklet']['url'],'kind':'answer_booklet'}]
write_pack('ocrfmaths',paper,questions,asset_bytes,repo=ROOT)
shutil.rmtree(assets)

paras=[
'Candidates who did well in Question 1 were familiar with spreadsheet notation and recognised that the exponential function was involved. They gave concise explanations in part (b) and referred to the magnitude of the value in cell B6 in conjunction with the accuracy displayed in cells C5 and C6. They understood how to find relative error and supported their explanation in part (d) with a suitable calculation.',
'Candidates who did less well gave an incomplete answer in part (a), or thought that the sum in cell C5 was of 5 values, not 4. In part (b) they often displayed some understanding of what was going on, but were unable to articulate their reasoning clearly. Sometimes in part (c) they made an arithmetical slip, and in part (d) a circular argument was sometimes presented.',
'Candidates who did not do well were either unable to use sigma notation or did not recognise the exponential function in part (a). In part (b) sometimes they wrote things that were correct, but irrelevant and in part (c) they sometimes made slips in the arithmetic or calculated the absolute error instead. In part (d) the explanation was often incomplete or a circular argument was presented.' ]
report={'format':'examiner-report-text-v1','paper_id':paper_id,'subject_id':subject_id,'coverage_status':'partial',
 'source_url':entry['documents']['examiner_report']['url'],'source_sha256':entry['documents']['examiner_report']['sha256'],
 'source_pages':17,'extracted_on':'2026-12-01','review_status':'model_reviewed',
 'sections':[{'id':'s1','heading':'Question 1','targets':[{'q':'1','part':''}], 'pages':[5],
              'paras':[{'k':'p','t':p} for p in paras], 'figures':[]}]}
report['sections'].append({'id':'s2','heading':'Question 3','targets':[{'q':'3','part':''}], 'pages':[9], 'paras':[{'k':'p','t':t} for t in [
'Candidates who did well in this question produced accurate working through parts (a) and (c) and articulated the reason why a cubic model was appropriate in part (b). In part (d) they generally used their model correctly and commented accordingly. In part (e) they understood that the command word ‘determine’ indicated the need to provide supporting calculations and considered when y would be negative.',
'Candidates who did less well worked in x instead of n and simply stated an answer to part (e). Some made slips in generating the polynomial in part (b).',
'Candidates who did not do well made slips in the difference table and/or went astray in finding the polynomial in part (b). In part (d) they often added the two values together before making a comparison and rarely understood what was required in part (e).']], 'figures':[]})
from y434_remaining import add_report_sections
add_report_sections(report, source/files['examiner_report'])
(ROOT/f'data/imports/ocrfmaths/reports/{paper_id}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')

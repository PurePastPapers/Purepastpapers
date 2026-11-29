"""Build source-linked, manually mapped June 2024 Food paper units."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PID = 'EDUQAS_C560P1_2024_JUNE_C1'
SUBJECT = 'EDUQAS_GCSE_FOOD_C560P1'
QP = 'https://pastpapers.download.wjec.co.uk/S24/S24-C560UA0-1.pdf'
MS = 'https://pastpapers.download.wjec.co.uk/S24/S24-C560UA0-1-ms.pdf'
QHASH = '699fa3d81220f1206979a2bcd2e460ddbb35cd769415a9811193bbaca9ca31ae'
MHASH = 'bf0b3bc641efe6e2c8dc835094d92271ad8576aa15c460c87dee7510610f5a2c'
# number, part, marks, question page, first and last scheme page, spec points, prompt
rows = [
(1,'a',3,3,5,5,['A6_6.2'],'Making a Swiss roll: true or false'),
(1,'b',2,3,5,5,['A6_6.2'],'Preparation tasks for a Swiss roll'),
(1,'c',5,3,6,6,['A4_4.1'],'Whisking eggs and sugar'),
(1,'d',1,4,7,7,['A4_4.1'],'Baking a Swiss roll immediately'),
(1,'e',4,4,7,8,['A4_4.1'],'Scientific changes during baking'),
(2,'a',3,5,9,9,['A3_3.2'],'Healthy eating guidelines'),
(2,'b',4,5,10,11,['A2_2.2'],'Importance of water in the diet'),
(2,'c',7,6,11,12,['A2_2.2'],'Vitamin D: sources, functions and deficiency'),
(3,'a',7,7,13,14,['A4_4.2'],'Food contamination and spoilage'),
(3,'b',8,8,14,17,['A4_4.2','A5_5.2'],'Food preservation methods'),
(4,'',10,9,18,20,['A6_6.1','A6_6.3'],'Saving money when buying and cooking food'),
(5,'a',4,11,21,21,['A1_1.3','A4_4.2'],'Types and storage of milk'),
(5,'b',4,12,22,22,['A5_5.2'],'Pasteurisation of milk'),
(5,'c',6,12,22,23,['A3_3.2','A6_6.3'],'Lactose intolerance and recipe modification'),
(6,'a',12,14,24,27,['A6_6.2','A4_4.2'],'Coating, shallow frying and storage of chicken'),
(7,'a',2,16,28,28,['A5_5.2'],'Meaning of fortification'),
(7,'b',2,16,28,28,['A5_5.2'],'Examples of fortified foods'),
(7,'c',4,16,29,29,['A5_5.2'],'Uses of additives in strawberry yoghurt'),
(8,'',12,18,30,33,['A3_3.2','A2_2.1'],'Health issues associated with saturated fat'),
]
questions=[]
for number,part,marks,qp,sp,send,points,preview in rows:
    qid = f'{PID}_Q{number}{part.upper()}'
    resources=[{'kind':'question_pdf','label':f'Official question paper: question {number}{"("+part+")" if part else ""} (PDF page {qp})','url':f'{QP}#page={qp}'}]
    if number == 1:
        resources.append({'kind':'question_pdf','label':'Official visual stimulus for Question 1 (PDF page 2)','url':f'{QP}#page=2'})
    context={'official_resources':resources,'official_scheme_required':True}
    q={'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,'subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','subject_category':'Applied / Mixed','spec_code':'C560P1','qualification_code':'C560P1','year':2024,'series':'June','component':'C560UA0-1','question_number':str(number),'section':'Section A' if number==1 else 'Section B','marks':marks,'estimated_minutes':max(1,round(marks*1.05)),'difficulty':'hard' if marks>=6 else 'medium' if marks>=3 else 'easy','include_in_custom_pool':True,'extended_response':marks>=6,'primary_spec_points':['EDUQAS_GCSE_FOOD_'+x for x in points],'crossover_spec_points':[],'preview_text':preview,'scheme_scope':'part' if part else 'full_question','scheme_question_number':f'{number}{"("+part+")" if part else ""}','content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':context,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':QHASH,'scheme_source_sha256':MHASH,'question_source_url':f'{QP}#page={qp}','scheme_source_url':f'{MS}#page={sp}','scheme_pdf_pages_1_based':[sp,send],'question_pdf_page_1_based':qp,'source_note':'Official PDF sources; read the full labelled unit and its complete scheme, including any continuation pages.'}}
    if part:q.update(parent_question_id=f'{PID}_Q{number}',part_label=f'({part})')
    questions.append(q)
assert sum(q['marks'] for q in questions)==100
paper={'paper_id':PID,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','spec_code':'C560P1','qualification_code':'C560P1','year':2024,'series':'June','paper_code':'C1','official_paper_code':'C560UA0-1','tier':None,'title':'June 2024 Component 1: Principles of food preparation and nutrition','total_marks':100,'duration_minutes':105,'question_ids':[q['question_id'] for q in questions],'is_sample':False,'is_official_sample':False,'catalogue_verified':True,'catalogue_generated':False,'full_paper_pdf_url':QP,'full_mark_scheme_pdf_url':MS,'official_source_url':QP,'excluded_questions':[], 'practice_coverage_note':'Online practice links to official PDFs for all 100 marks. Some units and mark schemes continue on the next PDF page.'}
output=ROOT/'data/packs/gcsefood'/f'{PID}.json'
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps({'pack_id':'eduqas_c560p1_2024_june_c1','papers':[paper],'questions':questions},ensure_ascii=False,separators=(',',':'))+'\n')

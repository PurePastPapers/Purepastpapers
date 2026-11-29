"""Build source-linked, manually mapped June 2025 Food paper units."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PID = 'EDUQAS_C560P1_2025_JUNE_C1'
SUBJECT = 'EDUQAS_GCSE_FOOD_C560P1'
QP = 'https://pastpapers.download.wjec.co.uk/S25/S25-C560UA0-1.pdf'
MS = 'https://pastpapers.download.wjec.co.uk/S25/S25-C560UA0-1-ms.pdf'
QHASH = 'dfc9ca4e79021cde8445364b35645871cb131c8a252e0352d99811b2b3803af5'
MHASH = '6dd154d1e53a75063249b6ddc58bc94cbe07b0d916f1c48d1510ec0eaf621552'
# number, part, marks, question page, first and last scheme page, spec points, prompt
rows = [
(1,'a',3,3,5,5,['A4_4.2','A2_2.2','A6_6.2'],'Chicken stir fry: food safety, vitamin C and cooking method'),
(1,'b',1,3,5,5,['A1_1.3'],'Vegetarian substitute for chicken'),
(1,'c',2,3,6,6,['A6_6.2'],'A rule for a quality stir fry'),
(1,'d',4,3,7,7,['A4_4.1','A2_2.1'],'Marinade and high biological value protein'),
(1,'e',1,4,8,8,['A6_6.2'],'A benefit of stir frying'),
(1,'f',4,4,8,9,['A4_4.1'],'Changes to chicken and vegetables during cooking'),
(2,'a',1,5,10,10,['A2_2.2'],'Name a micronutrient'),
(2,'b',4,5,10,10,['A1_1.3','A2_2.1','A2_2.2'],'Oily fish and nutritional benefits'),
(2,'c',1,5,11,11,['A4_4.1','A1_1.3'],'Why fish cooks quickly'),
(3,'',6,6,12,13,['A3_3.2'],'Ways to reduce salt in the diet'),
(4,'b',3,7,15,15,['A4_4.2','A1_1.3'],'Correct storage of eggs'),
(4,'c',2,8,16,16,['A6_6.1','A5_5.1'],'Reasons for choosing free-range eggs'),
(4,'d',3,8,17,17,['A4_4.1','A1_1.3'],'Emulsification and eggs'),
(5,'a',8,9,18,19,['A4_4.1'],'Raising agents in cakes and Yorkshire pudding'),
(5,'b',4,10,20,20,['A6_6.2'],'Reasons for cake faults'),
(5,'c',6,11,21,22,['A5_5.2'],'Sensory analysis and tasting panels'),
(6,'a',3,12,23,23,['A4_4.2','A6_6.2'],'Safety rules for raw meat'),
(6,'b',2,12,23,24,['A3_3.2','A6_6.3'],'Making meatballs healthier'),
(6,'c',3,13,24,24,['A5_5.2'],'Reasons for packaging minced beef'),
(6,'e',4,15,26,26,['A4_4.1','A6_6.2'],'Heat transfer in shallow frying'),
(7,'a',3,16,27,27,['A3_3.1'],'Ways the body uses energy'),
(7,'b',2,16,27,27,['A3_3.1'],'Physical activity level'),
(7,'c',6,16,28,29,['A3_3.1'],'Energy needs at different life stages'),
(8,'',9,18,30,31,['A3_3.2','A6_6.1'],'Encouraging healthy eating in toddlers'),
(9,'',10,20,32,33,['A5_5.1','A6_6.3'],'Reducing family food waste'),
]
questions=[]
for number,part,marks,qp,sp,send,points,preview in rows:
    qid = f'{PID}_Q{number}{part.upper()}'
    resources=[{'kind':'question_pdf','label':f'Official question paper: question {number}{"("+part+")" if part else ""} (PDF page {qp})','url':f'{QP}#page={qp}'}]
    if number == 1:
        resources.append({'kind':'question_pdf','label':'Official visual stimulus for Question 1 (PDF page 2)','url':f'{QP}#page=2'})
    context={'official_resources':resources,'official_scheme_required':True}
    q={'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,'subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','subject_category':'Applied / Mixed','spec_code':'C560P1','qualification_code':'C560P1','year':2025,'series':'June','component':'C560UA0-1','question_number':str(number),'section':'Section A' if number==1 else 'Section B','marks':marks,'estimated_minutes':max(1,round(marks*1.05)),'difficulty':'hard' if marks>=6 else 'medium' if marks>=3 else 'easy','include_in_custom_pool':True,'extended_response':marks>=6,'primary_spec_points':['EDUQAS_GCSE_FOOD_'+x for x in points],'crossover_spec_points':[],'preview_text':preview,'scheme_scope':'part' if part else 'full_question','scheme_question_number':f'{number}{"("+part+")" if part else ""}','content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':context,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':QHASH,'scheme_source_sha256':MHASH,'question_source_url':f'{QP}#page={qp}','scheme_source_url':f'{MS}#page={sp}','scheme_pdf_pages_1_based':[sp,send],'question_pdf_page_1_based':qp,'source_note':'Official PDF sources; read the full labelled unit and its complete scheme, including any continuation pages.'}}
    if part:q.update(parent_question_id=f'{PID}_Q{number}',part_label=f'({part})')
    questions.append(q)
assert sum(q['marks'] for q in questions)==95
paper={'paper_id':PID,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','spec_code':'C560P1','qualification_code':'C560P1','year':2025,'series':'June','paper_code':'C1','official_paper_code':'C560UA0-1','tier':None,'title':'June 2025 Component 1: Principles of food preparation and nutrition','total_marks':100,'duration_minutes':105,'question_ids':[q['question_id'] for q in questions],'is_sample':False,'is_official_sample':False,'catalogue_verified':True,'catalogue_generated':False,'full_paper_pdf_url':QP,'full_mark_scheme_pdf_url':MS,'official_source_url':QP,'excluded_questions':[{'question_number':'4(a)','marks':2,'reason':'The egg stamp contains a separately owned quality mark.'},{'question_number':'6(d)','marks':3,'reason':'The Red Tractor logo is separately owned.'}],'practice_coverage_note':'Online practice links to official PDFs for 95 of 100 marks. Questions 4(a) and 6(d) are excluded pending separate image clearance. Some units and mark schemes continue on the next PDF page.'}
output=ROOT/'data/packs/gcsefood'/f'{PID}.json'
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps({'pack_id':'eduqas_c560p1_2025_june_c1','papers':[paper],'questions':questions},ensure_ascii=False,separators=(',',':'))+'\n')

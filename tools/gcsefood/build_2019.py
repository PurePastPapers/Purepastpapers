"""Build source-linked, manually mapped June 2019 Food paper units."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PID = 'EDUQAS_C560P1_2019_JUNE_C1'
SUBJECT = 'EDUQAS_GCSE_FOOD_C560P1'
QP = 'https://pastpapers.download.wjec.co.uk/s19-5560-01.pdf'
MS = 'https://pastpapers.download.wjec.co.uk/s19-C560UA0-1%20EDUQAS%20GCSE%20FPN%20Comp%201%20MS%20S19.pdf'
QHASH = '7546a5eff106d34a0cbfa0c9409f34a65c98547e3469da3a09990290b97a1069'
MHASH = 'eae5cd019254e701becffae9102a94f98d5155d47e31d741c9931d92a28abf52'
# number, part, marks, question page, first and last scheme page, spec points, prompt
rows = [(1, 'a', 4, 3, 5, 5, ['A6_6.2'], 'Methods of cooking: true or false'), (1, 'b', 3, 3, 5, 5, ['A6_6.2'], 'Safety when shallow frying fish'), (1, 'c', 2, 3, 6, 6, ['A4_4.1'], 'Heat transfer methods'), (1, 'd', 2, 4, 6, 6, ['A6_6.2'], 'Improving palatability of meat'), (1, 'e', 2, 4, 7, 7, ['A6_6.2'], 'Microwave cooking'), (1, 'f', 2, 4, 8, 8, ['A4_4.1'], 'Cooking and nutritional value'), (2, 'b', 3, 5, 9, 9, ['A2_2.2'], 'Functions of water'), (2, 'c', 2, 6, 10, 10, ['A1_1.3', 'A2_2.1', 'A2_2.2'], 'Nutritional benefits of fish'), (2, 'd', 4, 6, 11, 11, ['A2_2.1', 'A3_3.2'], 'Starchy carbohydrates in the diet'), (2, 'e', 7, 7, 12, 13, ['A2_2.1', 'A3_3.2'], 'Consequences of a high-fat diet'), (3, 'a', 2, 8, 14, 14, ['A1_1.3', 'A2_2.1', 'A2_2.2'], 'Nutrients in eggs'), (3, 'b', 2, 8, 14, 14, ['A5_5.1', 'A6_6.1'], 'Choosing free-range eggs'), (3, 'c', 6, 8, 15, 16, ['A4_4.1'], 'Functions of eggs in baking'), (4, 'a', 2, 9, 17, 17, ['A5_5.2'], 'Safety standards for genetically modified food'), (4, 'b', 2, 9, 18, 18, ['A5_5.2'], 'Food packaging safety features'), (4, 'c', 10, 10, 18, 20, ['A5_5.2'], 'Role of packaging in food condition'), (5, 'a', 3, 11, 21, 21, ['A6_6.1'], 'Senses and food choice'), (5, 'b', 6, 11, 21, 21, ['A6_6.1'], 'Factors affecting food choice'), (5, 'c', 6, 12, 22, 23, ['A5_5.2'], 'Sensory evaluation in food production'), (6, 'a', 3, 13, 24, 24, ['A5_5.1'], 'Provenance, security and sustainability'), (6, 'b', 5, 13, 24, 25, ['A6_6.3', 'A5_5.1'], 'Reducing food waste'), (7, '', 9, 14, 26, 27, ['A4_4.2'], 'Using a refrigerator for food storage'), (8, '', 12, 15, 28, 30, ['A3_3.2', 'A3_3.1'], 'Nutritional needs at different life stages')]
questions=[]
for number,part,marks,qp,sp,send,points,preview in rows:
    qid = f'{PID}_Q{number}{part.upper()}'
    resources=[{'kind':'question_pdf','label':f'Official question paper: question {number}{"("+part+")" if part else ""} (PDF page {qp})','url':f'{QP}#page={qp}'}]
    if number == 1:
        resources.append({'kind':'question_pdf','label':'Official visual stimulus for Question 1 (PDF page 2)','url':f'{QP}#page=2'})
    context={'official_resources':resources,'official_scheme_required':True}
    q={'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,'subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','subject_category':'Applied / Mixed','spec_code':'C560P1','qualification_code':'C560P1','year':2019,'series':'June','component':'C560UA0-1','question_number':str(number),'section':'Section A' if number==1 else 'Section B','marks':marks,'estimated_minutes':max(1,round(marks*1.05)),'difficulty':'hard' if marks>=6 else 'medium' if marks>=3 else 'easy','include_in_custom_pool':True,'extended_response':marks>=6,'primary_spec_points':['EDUQAS_GCSE_FOOD_'+x for x in points],'crossover_spec_points':[],'preview_text':preview,'scheme_scope':'part' if part else 'full_question','scheme_question_number':f'{number}{"("+part+")" if part else ""}','content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':context,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':QHASH,'scheme_source_sha256':MHASH,'question_source_url':f'{QP}#page={qp}','scheme_source_url':f'{MS}#page={sp}','scheme_pdf_pages_1_based':[sp,send],'question_pdf_page_1_based':qp,'source_note':'Official PDF sources; read the full labelled unit and its complete scheme, including any continuation pages.'}}
    if part:q.update(parent_question_id=f'{PID}_Q{number}',part_label=f'({part})')
    questions.append(q)
assert sum(q['marks'] for q in questions)==99
paper={'paper_id':PID,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','spec_code':'C560P1','qualification_code':'C560P1','year':2019,'series':'June','paper_code':'C1','official_paper_code':'C560UA0-1','tier':None,'title':'June 2019 Component 1: Principles of food preparation and nutrition','total_marks':100,'duration_minutes':105,'question_ids':[q['question_id'] for q in questions],'is_sample':False,'is_official_sample':False,'catalogue_verified':True,'catalogue_generated':False,'full_paper_pdf_url':QP,'full_mark_scheme_pdf_url':MS,'official_source_url':QP,'excluded_questions':[{'question_number':'2(a)','marks':1,'reason':'The Eatwell Guide is separately sourced.'}], 'practice_coverage_note':'Online practice links to official PDFs for 99 of 100 marks. Question 2(a) is excluded pending separate image clearance. Some units and schemes continue on the next PDF page.'}
output=ROOT/'data/packs/gcsefood'/f'{PID}.json'
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps({'pack_id':'eduqas_c560p1_2019_june_c1','papers':[paper],'questions':questions},ensure_ascii=False,separators=(',',':'))+'\n')

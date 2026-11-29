"""Build source-linked, manually mapped June 2022 Food paper units."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PID = 'EDUQAS_C560P1_2022_JUNE_C1'
SUBJECT = 'EDUQAS_GCSE_FOOD_C560P1'
QP = 'https://pastpapers.download.wjec.co.uk/Z22/z22-5560-01.pdf'
MS = 'https://pastpapers.download.wjec.co.uk/S22/s22-C560UA0-1-ms.pdf'
QHASH = '3e907180aeb0fedc4c1896c102cfbc1aa670ca599463174a736e5574bdb532dc'
MHASH = '2b2f0cb1e564c1c8b8f63333f034e69390b72ad952d2ea20c7684f15d41bbddd'
# number, part, marks, question page, first and last scheme page, spec points, prompt
rows = [(1, 'a', 3, 3, 5, 5, ['A6_6.2'], 'Making pasta: true or false'), (1, 'b', 2, 3, 5, 5, ['A6_6.3'], 'Changing the colour of pasta'), (1, 'c', 3, 3, 6, 6, ['A4_4.1'], 'Functions of pasta ingredients'), (1, 'd', 4, 4, 6, 6, ['A6_6.2'], 'Cooking fresh pasta'), (1, 'e', 3, 4, 7, 7, ['A6_6.3'], 'Adding flavour to fresh pasta'), (2, 'a', 6, 5, 8, 8, ['A1_1.1', 'A2_2.1', 'A2_2.2'], 'Comparing nutrients in bread'), (2, 'b', 2, 6, 9, 9, ['A6_6.1'], 'Bread as a popular commodity'), (2, 'c', 4, 6, 10, 10, ['A6_6.2'], 'Heavy and small bread rolls'), (2, 'd', 2, 6, 11, 11, ['A5_5.2'], 'Mass production of bread'), (3, 'a', 2, 7, 12, 12, ['A3_3.2'], 'Definition of obesity'), (3, 'b', 4, 7, 13, 13, ['A3_3.2'], 'Consequences of obesity'), (3, 'c', 4, 8, 14, 14, ['A2_2.1', 'A3_3.2'], 'Types of cholesterol'), (4, 'a', 2, 8, 15, 15, ['A2_2.1'], 'Functions of protein'), (4, 'b', 6, 8, 15, 16, ['A2_2.1', 'A3_3.2'], 'Protein quality and vegan diets'), (4, 'c', 4, 9, 16, 16, ['A2_2.1'], 'Protein deficiency'), (5, '', 8, 10, 17, 18, ['A5_5.1', 'A6_6.1'], 'Food imports and the environment'), (6, '', 8, 12, 19, 22, ['A3_3.2'], 'Evaluate a food diary'), (7, 'a', 3, 14, 23, 23, ['A4_4.1'], 'Reasons for cooking food'), (7, 'b', 6, 14, 23, 23, ['A4_4.1', 'A6_6.2'], 'Heat transfer in grilling and soup'), (7, 'c', 2, 15, 24, 24, ['A6_6.2'], 'Process of blanching'), (7, 'd', 4, 15, 24, 25, ['A4_4.1'], 'Effect of cooking on meat'), (8, '', 8, 16, 26, 27, ['A4_4.2'], 'Cross-contamination and food safety'), (9, '', 10, 17, 28, 29, ['A6_6.1'], 'Cultural and lifestyle influences on food choice')]
questions=[]
for number,part,marks,qp,sp,send,points,preview in rows:
    qid = f'{PID}_Q{number}{part.upper()}'
    resources=[{'kind':'question_pdf','label':f'Official question paper: question {number}{"("+part+")" if part else ""} (PDF page {qp})','url':f'{QP}#page={qp}'}]
    if number == 1:
        resources.append({'kind':'question_pdf','label':'Official visual stimulus for Question 1 (PDF page 2)','url':f'{QP}#page=2'})
    context={'official_resources':resources,'official_scheme_required':True}
    q={'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':PID,'subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','subject_category':'Applied / Mixed','spec_code':'C560P1','qualification_code':'C560P1','year':2022,'series':'June','component':'C560UA0-1','question_number':str(number),'section':'Section A' if number==1 else 'Section B','marks':marks,'estimated_minutes':max(1,round(marks*1.05)),'difficulty':'hard' if marks>=6 else 'medium' if marks>=3 else 'easy','include_in_custom_pool':True,'extended_response':marks>=6,'primary_spec_points':['EDUQAS_GCSE_FOOD_'+x for x in points],'crossover_spec_points':[],'preview_text':preview,'scheme_scope':'part' if part else 'full_question','scheme_question_number':f'{number}{"("+part+")" if part else ""}','content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':context,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':QHASH,'scheme_source_sha256':MHASH,'question_source_url':f'{QP}#page={qp}','scheme_source_url':f'{MS}#page={sp}','scheme_pdf_pages_1_based':[sp,send],'question_pdf_page_1_based':qp,'source_note':'Official PDF sources; read the full labelled unit and its complete scheme, including any continuation pages.'}}
    if part:q.update(parent_question_id=f'{PID}_Q{number}',part_label=f'({part})')
    questions.append(q)
assert sum(q['marks'] for q in questions)==100
paper={'paper_id':PID,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'WJEC Eduqas','level':'GCSE','subject':'Food Preparation & Nutrition','spec_code':'C560P1','qualification_code':'C560P1','year':2022,'series':'June','paper_code':'C1','official_paper_code':'C560UA0-1','tier':None,'title':'June 2022 Component 1: Principles of food preparation and nutrition','total_marks':100,'duration_minutes':105,'question_ids':[q['question_id'] for q in questions],'is_sample':False,'is_official_sample':False,'catalogue_verified':True,'catalogue_generated':False,'full_paper_pdf_url':QP,'full_mark_scheme_pdf_url':MS,'official_source_url':QP,'excluded_questions':[], 'practice_coverage_note':'Online practice links to official PDFs for all 100 marks. Some units and mark schemes continue on the next PDF page.'}
output=ROOT/'data/packs/gcsefood'/f'{PID}.json'
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps({'pack_id':'eduqas_c560p1_2022_june_c1','papers':[paper],'questions':questions},ensure_ascii=False,separators=(',',':'))+'\n')

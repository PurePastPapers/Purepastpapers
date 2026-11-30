#!/usr/bin/env python3
"""Append source-linked 2025 Paper 1 questions, retaining the first three asset-backed records."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2]; pid='AQA_8182_2025_JUNE_P1';sid='AQA_GCSE_PSYCH_8182';file=R/'data/packs/gcsepsych'/f'{pid}.json'; pack=json.loads(file.read_text());paper=pack['papers'][0];old={q['question_number']:q for q in pack['questions']}; originals=[old[str(i)] for i in (1,2,3)]
qp=paper['full_paper_pdf_url']; ms=paper['full_mark_scheme_pdf_url']
rows=[
('4.1',2,4,5,'A',['RM_4.1'],'Identify independent and dependent variables in a memory study.'),
('4.2',1,4,6,'A',['MEMORY_1.2'],'Identify the factor affecting memory in the study.'),
('4.3',2,4,6,'A',['RM_4.1'],'Identify and control an extraneous variable; the prompt continues on page 5.'),
('4.4',2,6,7,'A',['RM_4.2'],'Calculate a ratio from the memory study results.'),
('5',4,7,8,'A',['MEMORY_1.1'],'Outline and identify a type of long-term memory in a conversation.'),
('6',9,8,9,'A',['MEMORY_1.1'],'Describe and evaluate Murdock’s serial position curve study.'),
('7',1,10,11,'B',['PERCEPT_2.2'],'Identify why a visual illusion can be interpreted in different ways.'),
('8.1',2,10,11,'B',['PERCEPT_2.3'],'Identify features of Bruner and Minturn’s study.'),
('8.2',3,11,12,'B',['PERCEPT_2.3'],'Evaluate Bruner and Minturn’s study.'),
('9.1',2,12,12,'B',['RM_4.2'],'Calculate a percentage from Figure 1.'),
('9.2–9.3',6,12,13,'B',['PERCEPT_2.1'],'Name two monocular depth cues and explain both using Figure 1; the prompts are on page 13.'),
('10',6,14,15,'B',['PERCEPT_2.2'],'Describe Gibson’s direct theory with reference to Hani.'),
('11',5,15,17,'B',['PERCEPT_2.2'],'Evaluate Gibson’s direct theory.'),
('12.1',1,16,18,'C',['DEVELOP_3.1'],'Identify Piaget’s stage for children in the described study; question is on page 17.'),
('12.2',4,16,18,'C',['DEVELOP_3.1'],'Use the study and Table 2 to evaluate Piaget’s stage theory; question is on page 17.'),
('13',2,18,19,'C',['DEVELOP_3.2'],'Explain self-efficacy.'),
('14',4,18,19,'C',['DEVELOP_3.1'],'Describe Hughes’s study of egocentricity.'),
('15',4,19,20,'C',['DEVELOP_3.2'],'Describe Dweck’s mindset theory.'),
('16',4,19,21,'C',['DEVELOP_3.1'],'Identify nature or nurture in early brain development statements.'),
('17',6,20,22,'C',['DEVELOP_3.2','RM_4.1'],'Analyse the design, ethics and predicted findings of a praise experiment.'),
('18',1,21,24,'D',['RM_4.1'],'Identify the sampling method with equal selection chance.'),
('19',2,21,24,'D',['RM_4.4'],'Explain the meaning of a case study.'),
('20.1',2,22,24,'D',['RM_4.2'],'Calculate a fraction using Table 3.'),
('20.2',4,22,25,'D',['RM_4.2'],'Sketch a scatter diagram using Table 3; graph paper is on page 23.'),
('20.3',1,22,26,'D',['RM_4.2'],'Identify the correlation in the study; question is on page 23.'),
('20.4',6,22,27,'D',['RM_4.2'],'Evaluate correlations with reference to the social-media study; question is on page 24.'),
('21',9,25,29,'D',['RM_4.3','RM_4.4'],'Outline laboratory and field experiments and evaluate one using a published study.')]
qs=[]
for n,marks,page,mp,section,tags,preview in rows:
 qid=pid+'_Q'+n.replace('.','_').replace('–','_TO_');qurl=qp+'#page='+str(page);surl=ms+'#page='+str(mp)
 q={'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':pid,'subject_id':sid,'board':'AQA','level':'GCSE','subject':'Psychology','spec_code':'8182','year':2025,'series':'June','component':'P1','question_number':n,'marks':marks,'estimated_minutes':max(2,round(marks*1.05)),'difficulty':'medium','section':section,'primary_spec_points':['AQA_GCSE_PSYCH_'+t for t in tags],'crossover_spec_points':[],'preview_text':preview,'include_in_custom_pool':True,'extended_response':marks>=6,'content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'scheme_scope':'part','scheme_question_number':n,'context':{'official_resources':[{'kind':'question_pdf','label':f'Open the official question paper at page {page} for question {n} and its required context','url':qurl}],'official_scheme_required':True},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':'db805eae88ee269b4531b74c71e83b2af7588caa390e8447c754f4445b36801a','scheme_source_sha256':'78305d896476b81d58e43ffc646172b1b9d645147dca2358476da540e0aaaf28','source_page':page,'scheme_page':mp,'scheme_source_url':surl,'original_parts':['9.2','9.3'] if n=='9.2–9.3' else [n],'context_basis':'official question paper PDF; following pages may be required'}}
 qs.append(q)
pack['questions']=originals+qs;paper['question_ids']=[q['question_id'] for q in pack['questions']];paper['available_marks']=100;paper['coverage_note']='Complete paper: 100 marks. Questions 9.2 and 9.3 are grouped because 9.3 depends on the cues selected in 9.2. Later questions use the official PDF for printed prompts and figures.'
assert len(pack['questions'])==30 and sum(q['marks'] for q in pack['questions'])==100
file.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')

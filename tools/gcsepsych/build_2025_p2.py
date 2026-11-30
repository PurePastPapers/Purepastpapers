#!/usr/bin/env python3
"""Build 2025 P2 official-PDF-linked records from the reviewed page manifest."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2]; pid='AQA_8182_2025_JUNE_P2'; sid='AQA_GCSE_PSYCH_8182'
QP='https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9Ihf2z/0f5bbf629947b47268126f114b18b8b9a3300168.pdf'; MS='https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvPjuvy/2b1f3d9b1ce7f3a6f49a36297f0d61eec5c6295d.pdf'
# number, marks, question PDF start page, mark scheme PDF start page, section, topic suffix(es), short discovery label
rows=[
('1',1,3,4,'A',['SOCIAL_5.1'],'Identify a dispositional factor affecting conformity.'),
('2.1',2,4,4,'A',['RM_4.1'],'Write a null hypothesis for the described conformity study.'),
('2.2',3,4,5,'A',['SOCIAL_5.1'],'Draw and explain a conclusion using the described conformity study results.'),
('2.3',3,4,6,'A',['SOCIAL_5.1'],'Evaluate Asch’s conformity study; the question is on page 5 after the study description.'),
('3',4,6,7,'A',['SOCIAL_5.2'],'Explain social loafing using a conversation.'),
('4.1',2,7,8,'A',['SOCIAL_5.2'],'Identify and explain a factor in Piliavin’s subway study.'),
('4.2',4,7,9,'A',['RM_4.4','SOCIAL_5.2'],'Explain strengths of field experiments with reference to Piliavin’s study.'),
('5',6,8,10,'A',['SOCIAL_5.1'],'Apply Milgram’s agency theory to the article.'),
('6.1',1,10,12,'B',['RM_4.2'],'Identify the type of graph in Figure 1.'),
('6.2',2,10,12,'B',['RM_4.2'],'Calculate the range using Figure 1; the question continues on page 11.'),
('7.1',4,12,13,'B',['LANG_6.2'],'Explain neonates and the sensory deprived in non-verbal behaviour research.'),
('7.2',2,12,14,'B',['RM_4.4'],'Explain suitability of a case study for sensory-deprivation research.'),
('8',4,13,15,'B',['LANG_6.2'],'Outline Darwin’s theory of non-verbal communication.'),
('9',3,13,16,'B',['LANG_6.2','RM_4.1'],'Design a study of postural echo and name the type of data.'),
('10',9,14,17,'B',['LANG_6.2'],'Describe and evaluate Yuki’s study of emoticons.'),
('11.1',1,16,19,'C',['RM_4.2'],'Use Figure 2 to identify the ratio; question and options are on page 17.'),
('11.2',1,17,19,'C',['RM_4.2'],'Convert a percentage to a fraction.'),
('11.3',2,16,19,'C',['RM_4.2'],'Calculate the mean using Figure 2; question is on page 17.'),
('11.4',1,16,20,'C',['RM_4.1'],'Name the experimental design; the question is on page 18.'),
('11.5',3,16,20,'C',['BRAIN_7.2'],'Discuss the scan results using knowledge of CT and PET; question is on page 18.'),
('12.1',4,19,21,'C',['BRAIN_7.1'],'Complete and label the sensory neuron diagram.'),
('12.2',1,19,22,'C',['BRAIN_7.1'],'Explain the function of a sensory neuron.'),
('13',6,20,23,'C',['BRAIN_7.2'],'Describe the four brain lobes and their functions.'),
('14',6,21,24,'C',['BRAIN_7.2','RM_4.1'],'Design an experiment to investigate Hebb’s theory.'),
('15.1',2,22,25,'D',['PROBLEMS_8.2'],'Identify symptoms not associated with unipolar depression.'),
('15.2',1,22,25,'D',['PROBLEMS_8.2'],'Complete a sentence about diagnosing unipolar depression.'),
('16',3,23,26,'D',['PROBLEMS_8.1'],'Give social effects of significant mental health problems.'),
('17.1',3,23,26,'D',['PROBLEMS_8.3'],'Outline Kaij’s twin study of alcohol abuse.'),
('17.2',4,24,27,'D',['RM_4.4'],'Explain a strength and weakness of questionnaires in psychological research.'),
('18',3,24,28,'D',['PROBLEMS_8.3'],'Evaluate aversion therapy as an addiction intervention.'),
('19',9,25,29,'D',['BRAIN_7.1','PROBLEMS_8.2'],'Describe synaptic transmission and discuss neurotransmitters in depression.')]
qs=[]
for n,marks,page,mp,section,tags,preview in rows:
 qid=pid+'_Q'+n.replace('.','_').zfill(2); qurl=QP+'#page='+str(page); surl=MS+'#page='+str(mp)
 qs.append({'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':pid,'subject_id':sid,'board':'AQA','level':'GCSE','subject':'Psychology','spec_code':'8182','year':2025,'series':'June','component':'P2','question_number':n,'marks':marks,'estimated_minutes':max(2,round(marks*1.05)),'difficulty':'medium','section':section,'primary_spec_points':['AQA_GCSE_PSYCH_'+t for t in tags],'crossover_spec_points':[],'preview_text':preview,'include_in_custom_pool':True,'extended_response':marks>=6,'content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'scheme_scope':'part','scheme_question_number':n,'context':{'official_resources':[{'kind':'question_pdf','label':f'Open the official question paper at page {page} for question {n} and its required context','url':qurl}],'official_scheme_required':True},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':'69a26e984a14d5ea163c5af37ea1a2f6feb067cee79b1da026cf95714281c381','scheme_source_sha256':'be7c523ca3192b82b4c3dbbc139fbeeb1d9fe4d602171f603f22c7c077210f00','source_page':page,'scheme_page':mp,'scheme_source_url':surl,'original_parts':[n],'context_basis':'official question paper PDF; following pages may be required'}})
assert len(qs)==31 and sum(q['marks'] for q in qs)==100
paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':sid,'board':'AQA','level':'GCSE','subject':'Psychology','spec_code':'8182','year':2025,'series':'June','paper_code':'P2','title':'June 2025 Paper 2: Social context and behaviour','total_marks':100,'available_marks':100,'duration_minutes':105,'question_ids':[q['question_id'] for q in qs],'full_paper_pdf_url':QP,'full_mark_scheme_pdf_url':MS,'official_source_url':'https://www.aqa.org.uk/subjects/psychology/gcse/psychology-8182/assessment-resources','coverage_note':'All 31 scored questions/parts, 100 marks. Each uses the official source PDF for its printed prompt and any required figure.'}
out=R/'data/packs/gcsepsych'/f'{pid}.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps({'pack_id':pid.lower(),'papers':[paper],'questions':qs},ensure_ascii=False,indent=2)+'\n')

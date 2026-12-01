#!/usr/bin/env python3
"""Build 2017 SAMs and the revised component 1 additional SAM from public board PDFs."""
import fitz,re,json,hashlib,html
from pathlib import Path
from film_sources import set_film_pages, set_film_resource
from scheme_pages import scheme_pdf_pages
from reviewed_rebuild import prepare_reviewed_rebuild, retain_reviewed
reviewed = prepare_reviewed_rebuild('sample')
R=Path(__file__).resolve().parents[2]; S=Path('/tmp/film-src'); subject='EDUQAS_ALEVEL_FILM_A670QS'
configs=[('sam2017','SAM2017','1','https://www.eduqas.co.uk/media/yrkflgcu/eduqas-a-level-film-studies-sams-from-2017.pdf',[11,13,15,17,19,21],['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.2']),('sam2017','SAM2017','2','https://www.eduqas.co.uk/media/yrkflgcu/eduqas-a-level-film-studies-sams-from-2017.pdf',[27,29,31,33,35,37,39,41],['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_DOC_B.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_D.1','EDUQAS_FILM_EXP_CORE']),('sample1','SAM2023','1','https://www.eduqas.co.uk/media/jawfr2fx/sam2-component-1-v2-updated-1.pdf',[7,9,11,13,15,17],['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_BRIT_C.1','EDUQAS_FILM_BRIT_CORE']),('sample2','SAM2023','2','https://www.eduqas.co.uk/media/z4sdmh1c/al-component-2-sams-v2-updated-1.pdf',[6,8,10,12,14,16,18,20],['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_DOC_B.1','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_D.1','EDUQAS_FILM_EXP_D.1'])]
rules={('1',1):'Compare one Classical Hollywood film from group 1 with one New Hollywood film from group 2.',('1',2):'Answer on one mainstream film from group 1 and one contemporary independent film from group 2.',('1',3):'Answer on two British films from the list.',('2',1):'Answer on one European film from group 1 and one global film outside Europe from group 2.',('2',2):'Answer on one documentary film from the list.',('2',3):'Answer on one silent cinema film option from the list. Some options comprise more than one film.',('2',4):'Answer on one experimental film option from the list. Some options comprise more than one film.'}
for filename,sam,c,url,pages,tags in configs:
 file=S/(filename+'.pdf'); doc=fitz.open(file); checksum=hashlib.sha256(file.read_bytes()).hexdigest(); pid=f'EDUQAS_A670QS_{sam}_C{c}'; qs=[]
 first_page = ({'1': 8, '2': 24}[c] if filename == 'sam2017' else 3)
 film_pages = set_film_pages(file, first_page=first_page, last_page=pages[0]-1, section_count=3 if c == '1' else 4)
 for i,page in enumerate(pages):
  t=' '.join(doc[page-1].get_text().split()); pattern=r'(?:\d\.\s*)?\([ab]\)\s*(.*?)\s*\[(20|40)\]' if filename=='sam2017' else r'\b[1-4]\s+[12]\s+(.*?)\s*\[(20|40)\]'; match=re.search(pattern,t); assert match,(filename,page)
  prompt,marks=match.groups(); marks=int(marks); sec=i//2+1; choice=i%2+1; number=f'{sec}({"ab"[choice-1]})' if sam=='SAM2017' else f'{sec}.{choice}'
  qid=f'{pid}_Q{sec}{choice}'; context=rules[c,sec]
  tag=[tags[i]]
  if filename=='sam2017' and c=='1' and sec==3:tag.append('EDUQAS_FILM_BRIT_C.1')
  if filename=='sample1' and sec==2 and choice==2:tag.append('EDUQAS_FILM_USFILM_B.1')
  scheme=url+'#page='+str(page)
  qs.append({'question_id':qid,'source_type':'real_past_paper','is_sample':False,'is_official_sample':True,'paper_id':pid,'include_in_custom_pool':True,'subject_id':subject,'board':'WJEC Eduqas','level':'A-Level','subject':'Film Studies','spec_code':'A670QS','subject_category':'Humanities (Essay)','year':None,'series':'Sample','question_number':number,'marks':marks,'estimated_minutes':50 if c=='1' else (60 if sec==1 else 30),'difficulty':'hard','primary_spec_points':tag,'crossover_spec_points':[],'choice_group':f'{pid}_SECTION_{sec}','context':{'shared_stem_html':'<p>'+html.escape(context)+'</p>','full_question_pdf_url':url,'full_scheme_pdf_url':scheme,'official_resources':[set_film_resource(url,sec,film_pages[sec])]},'content':{'question_html':'<p>'+html.escape(prompt)+' <strong>['+str(marks)+']</strong></p>','question_image_url':None,'mark_scheme_html':f'<p><a href="{scheme}" target="_blank" rel="noopener">Open the official marking grid and indicative content for question {number}.</a></p>','mark_scheme_image_url':None},'scheme_question_number':number,'provenance':{'question_source_sha256':checksum,'scheme_source_sha256':checksum,'scheme_source_url':scheme,'reviewer_type':'model','source_question_number':number,'scheme_page':page}})
 for index, question in enumerate(qs):
  question["scheme_pdf_pages"] = scheme_pdf_pages(pid, index)
 qs=retain_reviewed(pid,qs,reviewed)
 paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':subject,'board':'WJEC Eduqas','level':'A-Level','subject':'Film Studies','spec_code':'A670QS','year':None,'series':'Sample','is_official_sample':True,'paper_code':'C'+c,'tier':None,'title':('2017 official sample' if sam=='SAM2017' else 'Updated 2023 official sample')+f' · Component {c}: '+('Varieties of film and filmmaking' if c=='1' else 'Global filmmaking perspectives'),'total_marks':120 if c=='1' else 100,'duration_minutes':150,'question_ids':[q['question_id'] for q in qs],'full_paper_pdf_url':url,'full_mark_scheme_pdf_url':url+'#page='+str(pages[0]),'official_source_url':url,'choice_note':'Answer one question from each section. Set-film lists are those printed in this sample.','choice_groups':[[q['question_id'] for q in qs if q['choice_group'].endswith('_'+str(section))] for section in range(1,4 if c=='1' else 5)]}
 (R/'data/packs/film'/f'{pid}.json').write_text(json.dumps({'pack_id':pid.lower(),'papers':[paper],'questions':qs},ensure_ascii=False,indent=2)+'\n')
 print(pid,len(qs),checksum)

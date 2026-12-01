#!/usr/bin/env python3
"""Build reviewed public A670 question packs from board PDFs in /tmp/film-src."""
import json,re,subprocess,hashlib,html
from pathlib import Path
from film_sources import set_film_pages, set_film_resource
from scheme_pages import scheme_pdf_pages
from reviewed_rebuild import prepare_reviewed_rebuild, retain_reviewed
reviewed = prepare_reviewed_rebuild('exam')
R=Path(__file__).resolve().parents[2]; S=Path('/tmp/film-src'); subject='EDUQAS_ALEVEL_FILM_A670QS'
specpath=R/'data/specs'/f'{subject}.json'; spec=json.loads(specpath.read_text())
# Core film study applies to every section, even where a question does not invoke a specialist approach.
for sec in spec['sections']:
 for topic in sec['topics']:
  if topic['id'] in ['EDUQAS_FILM_USFILM','EDUQAS_FILM_BRIT','EDUQAS_FILM_DOC','EDUQAS_FILM_SILENT','EDUQAS_FILM_EXP']:
   ident=topic['id']+'_CORE'
   if not any(p['id']==ident for p in topic['points']): topic['points'].insert(0,{'id':ident,'code':'Core','title':'Film form, meaning and response, and contexts'})
specpath.write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
base='https://pastpapers.download.wjec.co.uk/'
rules={('1','1'):'Compare one Classical Hollywood film from group 1 with one New Hollywood film from group 2.',('1','2'):'Answer on one mainstream film from group 1 and one contemporary independent film from group 2.',('1','3'):'Answer on two British films from the list.',('2','1'):'Answer on one European film from group 1 and one global film outside Europe from group 2.',('2','2'):'Answer on one documentary film from the list.',('2','3'):'Answer on one silent cinema film option from the list. Some options comprise more than one film.',('2','4'):'Answer on one experimental film option from the list. Some options comprise more than one film.'}
# Explicit editorial tagging by question, retaining independent film-form/core points.
tags={

'191':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.2'],
'192':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_DOC_B.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_EXP_D.1','EDUQAS_FILM_EXP_D.2'],
'201':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.2'],
'202':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_CORE','EDUQAS_FILM_EXP_D.1'],
'211':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.2'],
'212':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_DOC_B.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_D.2','EDUQAS_FILM_EXP_D.1'],
'221':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_BRIT_C.1','EDUQAS_FILM_BRIT_CORE'],
'222':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_D.2','EDUQAS_FILM_EXP_CORE'],
'231':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.1'],
'232':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_DOC_B.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_EXP_CORE','EDUQAS_FILM_EXP_D.2'],
'241':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.1','EDUQAS_FILM_USFILM_B.1','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_BRIT_C.2','EDUQAS_FILM_BRIT_C.2'],
'242':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_EXP_D.2','EDUQAS_FILM_EXP_D.1'],
'251':['EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_HOLLY_A.2','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_USFILM_B.2','EDUQAS_FILM_BRIT_CORE','EDUQAS_FILM_BRIT_C.2'],
'252':['EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_GLOBAL_A.1','EDUQAS_FILM_DOC_B.2','EDUQAS_FILM_DOC_CORE','EDUQAS_FILM_SILENT_CORE','EDUQAS_FILM_SILENT_C.1','EDUQAS_FILM_EXP_CORE','EDUQAS_FILM_EXP_D.1']}
inv=[]
for y in ['19','20','21','22','23','24','25']:
 for c in ['1','2']:

  if y=='19': qp=f's19-8671-0{c}.pdf'; ms=f's19-A670U{c}0-1 EDUQAS A Level Film Studies - Comp {c} MS S19.pdf'
  elif y in ('20','21'): qp=f'O{y}/o{y}-8671-0{c}.pdf'; ms=f'A{y}/a{y}-A670U{c}0-1-ms.pdf'
  elif y=='22': qp=f'Z22/z22-8671-0{c}.pdf'; ms=f'S22/s22-A670U{c}0-1-ms.pdf'
  else: qp=f'S{y}/'+(f's{y}-a670u{c}0-1.pdf' if y=='23' else f'S{y}-A670U{c}0-1.pdf'); ms=qp[:-4]+'-ms.pdf'
  series='Autumn' if y in ('20','21') else 'June'
  file=S/qp.replace('/','_'); mf=S/ms.replace('/','_'); assert file.exists() and mf.exists()
  text=subprocess.check_output(['pdftotext','-layout',str(file),'-']).decode().replace('\b','')
  found=re.findall(r'(?m)^\s*([1-4])\s+([12])\s+(.+?\[(?:20|40)\])',text,re.S)
  assert len(found)==(6 if c=='1' else 8)
  film_pages = set_film_pages(file, section_count=3 if c == '1' else 4)
  pid=f'EDUQAS_A670QS_20{y}_{series.upper()}_C{c}'; qurl=base+qp; murl=base+ms.replace(' ','%20'); qs=[]
  for i,(section,choice,prompt) in enumerate(found):
   prompt=' '.join(prompt.split()); mark=int(re.search(r'\[(\d+)\]$',prompt).group(1)); prompt=re.sub(r'\s*\[\d+\]$','',prompt)
   assert mark==(40 if c=='1' or section=='1' else 20)
   qid=f'{pid}_Q{section}{choice}'; qno=f'{section}.{choice}'
   context=rules[(c,section)]
   tag=tags[y+c][i]; extra=[]
   if y+c=='241' and i==5: extra=['EDUQAS_FILM_BRIT_C.1']
   if y+c in ('231','221') and i==(2 if y=='23' else 3): extra=['EDUQAS_FILM_USFILM_B.1']
   if y+c=='191' and i==4: extra=['EDUQAS_FILM_BRIT_C.1']
   qs.append({'question_id':qid,'source_type':'real_past_paper','is_sample':False,'paper_id':pid,'include_in_custom_pool':True,'subject_id':subject,'board':'WJEC Eduqas','level':'A-Level','subject':'Film Studies','spec_code':'A670QS','subject_category':'Humanities (Essay)','year':int('20'+y),'series':series,'question_number':qno,'marks':mark,'estimated_minutes':50 if c=='1' else (60 if section=='1' else 30),'difficulty':'hard','primary_spec_points':[tag]+extra,'crossover_spec_points':[],'choice_group':f'{pid}_SECTION_{section}','context':{'shared_stem_html':'<p>'+html.escape(context)+'</p>','full_question_pdf_url':qurl,'full_scheme_pdf_url':murl,'official_resources':[set_film_resource(qurl,int(section),film_pages[int(section)])]},'content':{'question_html':'<p>'+html.escape(prompt)+' <strong>['+str(mark)+']</strong></p>','question_image_url':None,'mark_scheme_html':f'<p><a href="{murl}" target="_blank" rel="noopener">Open the official mark scheme for question {qno}, including its assessment grids and indicative content.</a></p>','mark_scheme_image_url':None},'scheme_question_number':qno,'provenance':{'question_source_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'scheme_source_sha256':hashlib.sha256(mf.read_bytes()).hexdigest(),'scheme_source_url':murl,'reviewer_type':'model','source_question_number':qno}})
  for index, question in enumerate(qs):
   question["scheme_pdf_pages"] = scheme_pdf_pages(pid, index)
  qs=retain_reviewed(pid,qs,reviewed)
  paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':subject,'board':'WJEC Eduqas','level':'A-Level','subject':'Film Studies','spec_code':'A670QS','year':int('20'+y),'series':series,'paper_code':'C'+c,'tier':None,'title':f'{series} 20{y} Component {c}: '+('Varieties of film and filmmaking' if c=='1' else 'Global filmmaking perspectives'),'total_marks':120 if c=='1' else 100,'duration_minutes':150,'question_ids':[q['question_id'] for q in qs],'full_paper_pdf_url':qurl,'full_mark_scheme_pdf_url':murl,'official_source_url':qurl,'choice_note':'Answer one question from each section. Set-film lists differ by series; consult the original paper.','choice_groups':[[q['question_id'] for q in qs if q['question_number'].startswith(str(section)+'.')] for section in range(1,4 if c=='1' else 5)]}
  p=R/'data/packs/film'/f'{pid}.json'; p.write_text(json.dumps({'pack_id':pid.lower(),'papers':[paper],'questions':qs},ensure_ascii=False,indent=2)+'\n')
  inv.append({'paper_id':pid,'question_paper_url':qurl,'question_paper_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'mark_scheme_url':murl,'mark_scheme_sha256':hashlib.sha256(mf.read_bytes()).hexdigest(),'printed_questions':len(qs),'maximum_marks':paper['total_marks']})
invpath=R/'data/imports/film/inventory.json'
existing=json.loads(invpath.read_text()) if invpath.exists() else {}
existing.update({'checked_at':'2026-11-29','qualification':'Eduqas A level Film Studies A670QS','papers':inv})
invpath.write_text(json.dumps(existing,indent=2)+'\n')

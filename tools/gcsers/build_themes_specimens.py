#!/usr/bin/env python3
"""Build 2A content-only practice papers; the one paper-wide SPaG award is omitted."""
import hashlib,json,re,sys,subprocess
from pathlib import Path
from difflib import SequenceMatcher
import fitz
ROOT=Path(__file__).resolve().parents[2]; SUBJECT='AQA_GCSE_RS_8062'
series=sys.argv[1]; assert series in ('SAM1','SAM2','SAM2026')
year=None; session={'SAM1':'Specimen set 1','SAM2':'Specimen set 2','SAM2026':'Specimen from 2026'}[series]
inv=json.loads((ROOT/'data/imports/gcsers/source-discovery.json').read_text()); audit=json.loads((ROOT/'data/imports/gcsers/source-audit.json').read_text())
source=next(x for x in inv['papers'] if x['series']==series and x['component']=='2A'); check=next(x for x in audit['pairs'] if x['series']==series and x['component']=='2A')
docs={}; loc={}
for kind in ('QP','MS'):
 p=Path('/tmp/gcsers')/f'{series}-2A-{kind}.pdf'; assert hashlib.sha256(p.read_bytes()).hexdigest()==check['documents'][kind]['sha256']; docs[kind]=fitz.open(p); loc[kind]={}
 for page in docs[kind]:
  text=page.get_text('text') if kind=='QP' else subprocess.check_output(['pdftotext','-f',str(page.number+1),'-l',str(page.number+1),'-layout',str(p),'-']).decode()
  pattern=r'(?m)^\s*0\s*([1-6])\s*\.\s*([1-5])\s*(.+)' if kind=='QP' else r'(?m)^\s*0([1-6])\s+([1-5])\s+(.+)'
  for m in re.finditer(pattern,text):
   key=(int(m.group(1)),int(m.group(2))); assert key not in loc[kind]; loc[kind][key]=(page.number+1,re.sub(r'\s{2,}\d+\s*$','',m.group(3)).strip())
 assert len(loc[kind])==30
pid=f'AQA_8062_{series}_2A'; qs=[]; options=[]
for group in range(1,7):
 ids=[]; letter='ABCDEF'[group-1]
 for part in range(1,6):
  key=(group,part); qpage,prompt=loc['QP'][key]; mpage,scheme=loc['MS'][key]
  norm=lambda s:s.lower().replace('’',"'").replace('‘',"'")
  assert SequenceMatcher(None,norm(prompt),norm(scheme)).ratio()>.8,(series,key,prompt,scheme)
  text=docs['QP'][qpage-1].get_text('text'); m=re.search(rf'(?m)^\s*0\s*{group}\s*\.\s*{part}\s*(.+)',text); printed=re.search(r'\[(\d+) marks?\]',text[m.end():]); marks=([1,1,4,6,12] if series=='SAM2026' else [1,2,4,5,12])[part-1]; assert printed and int(printed.group(1))==marks
  qid=f'{pid}_Q{group:02}_P{part:02}';ids.append(qid)
  qs.append({'question_id':qid,'parent_question_id':f'{pid}_Q{group:02}','source_type':'real_past_paper','is_sample':False,'is_official_sample':True,'paper_id':pid,'subject_id':SUBJECT,'board':'AQA','level':'GCSE','subject':'Religious Studies (RE)','spec_code':'8062','year':year,'series':session,'component':'2A','question_number':str(group),'part_label':f'{group}.{part}','marks':marks,'estimated_minutes':marks,'difficulty':'hard' if part==5 else 'medium' if part>=3 else 'easy','primary_spec_points':[f'AQA_GCSE_RS_THEMES_{letter}'],'crossover_spec_points':[],'preview_text':prompt,'include_in_custom_pool':True,'extended_response':part==5,'multiple_choice':part==1,'content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':{'official_resources':[{'kind':'question_pdf','label':f'Open official question {group}.{part} on page {qpage} (PDF)','url':source['documents']['QP']['url']+f'#page={qpage}'}],'official_scheme_required':True},'scheme_scope':'part','scheme_question_number':f'{group}.{part}','provenance':{'review_status':'source_linked','reviewer_type':'model','question_source_sha256':check['documents']['QP']['sha256'],'scheme_source_sha256':check['documents']['MS']['sha256'],'scheme_source_url':source['documents']['MS']['url']+f'#page={mpage}','source_page':qpage,'scheme_page':mpage,'difficulty_basis':'tariff and response type'}})
 options.append(ids)
paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'AQA','level':'GCSE','subject':'Religious Studies (RE)','spec_code':'8062','year':year,'series':session,'paper_code':'2A','title':f'{session} · Paper 2A themes (96 content marks; SPaG excluded)','total_marks':96,'duration_minutes':105,'question_ids':[q['question_id'] for q in qs],'choice_groups':[options],'choice_choose':[4],'choice_note':'Choose four themes and answer all five parts of each. This practice paper scores 96 content marks only. AQA awards up to 3 additional SPaG marks once, based on the best eligible selected theme response; these marks are not scored here.','official_maximum_marks':99,'omitted_paper_spag_marks':3,'full_paper_pdf_url':source['documents']['QP']['url'],'full_mark_scheme_pdf_url':source['documents']['MS']['url'],'official_source_url':source['documents']['QP']['url'],'is_official_sample':True}
out={'pack_id':pid.lower(),'papers':[paper],'questions':qs}; dest=ROOT/'data/packs/gcsers'/f'{pid}.json';dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')

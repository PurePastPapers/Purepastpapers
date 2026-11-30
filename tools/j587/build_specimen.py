#!/usr/bin/env python3
"""Build OCR J587 official specimen questions as linked whole-question units."""
import argparse,copy,json,re
from pathlib import Path
import fitz
from check_sources import check_source, ROOT, INVENTORY
from build_2025 import extract_question,emit,SUBJECT
TAGS={'01':['1.1.b','1.2.b','1.1.a 1.1.b','1.2.b','1.1.d','1.1.d','1.1.c','1.1.b 1.1.c','1.1.e','1.2.c','1.1.d 1.1.c','1.1.c','1.1.a','1.2.c','1.1.c','1.2.a','1.1.a','1.2.b','1.2.c','1.2.a','1.1.d 1.1.e','1.1.d 1.1.e','1.2.b 1.2.c 2.3.a'], '02':['2.2.a','2.2.a','2.2.a','2.2.b','2.2.b','2.2.b','2.2.a 2.2.b','2.1.b','2.1.a','2.1.b','2.1.c','2.1.c','2.1.c','2.1.a 2.1.b','2.3.a','2.3.a','2.3.a','2.3.b','2.3.a','2.3.b','2.2.b','2.1.a 2.3.a','2.3.a 2.3.b 2.2.b']}
SCHEMES={'01':[23,23,23,24,24,24,24,24,24,25,25,25,25,26,27,27,27,27,28,28,28,31,33],'02':[21,21,21,21,22,22,22,22,23,23,23,23,23,24,24,25,25,25,25,26,27,28,33]}

def build(row,cache):
 comp=row['component'][-2:];pid='OCR_J587_SPECIMEN_'+comp;source=check_source(cache,pid,row['component'],'combined_source',row['combined_source']);limit=row['combined_source']['question_paper_pdf_pages'][1]; questions=[]
 with fitz.open(cache/source['cache_file']) as d:
  starts=[]
  for page in list(d)[1:limit]:
   for x,y,_,_,word,*_ in page.get_text('words',sort=True):
    if 43<=x<=59 and 55<y<770 and word==str(len(starts)+1):starts.append((page.number,y))
  if len(starts)!=23:raise ValueError(f'{pid}: {len(starts)} numbered starts')
  for i,(start,codes,sp) in enumerate(zip(starts,TAGS[comp],SCHEMES[comp],strict=True)):
   n=i+1;pieces,tariffs=extract_question(d,start,starts[i+1] if i+1<23 else (limit-3,760)); words=d[sp-1].get_text('words')
   if not any(re.fullmatch(fr'{n}(?:[a-z]\*?)?',w) and 20<=x<=130 and 35<y<770 for x,y,_,_,w,*_ in words):raise ValueError(f'{pid} question {n} missing scheme anchor {sp}')
   src=source['url']+f'#page={start[0]+1}';preview=' '.join(pieces[0][0].get_text(clip=pieces[0][1],sort=True).split());preview=re.sub(r'\.{2,}.*','',preview);preview=re.sub(r'^\d+\s+','',preview)[:175].strip()
   questions.append({'question_id':f'{pid}_Q{n:02d}','paper_id':pid,'subject_id':SUBJECT,'source_type':'real_past_paper','board':'OCR','level':'GCSE','subject':'Physical Education (PE)','spec_code':'J587','qualification_code':'J587','year':None,'series':'Sample','is_official_sample':True,'component':comp,'question_number':str(n),'marks':sum(tariffs),'estimated_minutes':sum(tariffs),'difficulty':'hard' if n>=21 else ('medium' if sum(tariffs)>=2 else 'easy'),'primary_spec_points':['OCR_GCSE_PE_'+v for v in codes.split()],'crossover_spec_points':[],'include_in_custom_pool':True,'preview_text':preview,'content':{},'scheme_scope':'full_question','scheme_question_number':str(n),'context':{'official_resources':[{'kind':'question_pdf','label':f'Open OCR specimen Question {n} (PDF)','url':src}],'official_scheme_required':True},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','qualification_code':'J587','question_source_url':src,'question_source_sha256':source['sha256'],'scheme_source_url':source['url']+f'#page={sp}','scheme_source_sha256':source['sha256'],'printed_tariffs':tariffs,'context_basis':'Complete numbered question with all parts in OCR specimen PDF'}})
 if sum(q['marks'] for q in questions)!=60:raise ValueError(f'{pid} does not reconcile to 60')
 paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'OCR','level':'GCSE','subject':'Physical Education (PE)','spec_code':'J587','qualification_code':'J587','year':None,'series':'Sample','paper_code':comp,'title':f'Official specimen J587/{comp}: '+('Physical factors affecting performance' if comp=='01' else 'Socio-cultural issues and sports psychology'),'total_marks':60,'duration_minutes':60,'is_official_sample':True,'question_ids':[q['question_id'] for q in questions],'full_paper_pdf_url':source['url'],'full_mark_scheme_pdf_url':source['url']+f"#page={row['combined_source']['mark_scheme_pdf_pages'][0]}",'official_source_url':source['url']}
 emit(ROOT/f'data/packs/jpe/{pid}.json',{'pack_id':pid,'title':paper['title'],'papers':[paper],'questions':questions})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('cache',type=Path);args=p.parse_args()
 for row in json.loads(INVENTORY.read_text())['specimens']:build(row,args.cache)

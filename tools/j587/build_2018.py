#!/usr/bin/env python3
"""Build the J587 June 2018 numbered-question bank from verified OCR PDFs."""
import argparse
import json
from pathlib import Path
import re
import fitz
from check_sources import check_source, ROOT, INVENTORY
from build_2025 import question_starts, emit, SUBJECT

def extract_question(document, start, following):
 page_number, top = start; last, bottom = following or (len(document)-1,770); pieces=[]; marks=[]
 for i in range(page_number,last+1):
  page=document[i]; y0=top-2 if i==page_number else 54; y1=bottom-4 if i==last and following else 770
  if y1<=y0: continue
  rect=fitz.Rect(46,y0,553,y1); tariffs=[]
  for x,y,x1,end,word,*_ in page.get_text("words",clip=rect,sort=True):
   m=re.search(r"\[(\d+)\]$",word)
   if x1>=480 and m: tariffs.append((int(m[1]),end))
  marks.extend(t for t,_ in tariffs);pieces.append((page,rect,tariffs))
 while pieces and not pieces[-1][2]: pieces.pop()
 if not pieces or not marks: raise ValueError(f"No printed tariff on page {page_number+1}")
 for _,rect,tariffs in pieces:
  if tariffs: rect.y1=min(rect.y1,tariffs[-1][1]+4)
 return [(page,rect) for page,rect,_ in pieces],marks

TAGS = {'01': ['1.1.d', '1.1.d', '1.1.a', '1.1.a', '1.2.b', '1.2.a', '1.1.a 1.1.b', '1.2.c', '1.1.c', '1.2.a', '1.2.b', '1.1.a', '1.1.c', '1.1.c', '1.1.b 1.1.c 1.2.b 1.2.c', '1.1.c', '1.2.c', '1.2.c', '1.1.c', '1.1.d', '1.1.e', '1.2.a 1.2.c 2.2.b', '1.1.d 1.1.e'], '02': ['2.1.c', '2.1.a', '2.1.c', '2.1.a', '2.1.b', '2.1.b', '2.1.a', '2.2.b', '2.2.a', '2.2.a', '2.2.b', '2.2.a', '2.2.b', '2.2.b', '2.3.b', '2.3.a', '2.3.b', '2.3.b', '2.3.a', '2.3.b', '2.3.a', '2.2.b 1.2.c', '2.1.a']}
SCHEMES = {'01': [4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 8, 9, 13], '02': [4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 10, 12, 16]}

def build(row, paper, cache):
 pid=row['paper_id']; comp=row['component'][-2:]
 sources={role:check_source(cache,pid,row['component'],role,row[role]) for role in ('question_paper','mark_scheme')}; report=row.get('examiner_report'); sources['examiner_report']=check_source(cache,pid,row['component'],'examiner_report',report) if report and report.get('url') else None
 qsrc=sources['question_paper']; msrc=sources['mark_scheme']; questions=[]
 with fitz.open(cache/qsrc['cache_file']) as qp, fitz.open(cache/msrc['cache_file']) as ms:
  starts=question_starts(qp)
  for i,(start,codes,scheme_page) in enumerate(zip(starts,TAGS[comp],SCHEMES[comp],strict=True)):
   number=i+1
   pieces,tariffs=extract_question(qp,start,starts[i+1] if i+1<len(starts) else None)
   words=ms[scheme_page-1].get_text('words')
   if not any(re.fullmatch(fr'{number}(?:a\*?)?',word) and 20<=x<=120 and 35<y<570 for x,y,_,_,word,*_ in words):
    raise ValueError(f'No scheme anchor: {pid} Q{number}, page {scheme_page}')
   source_url=qsrc['url']+f'#page={start[0]+1}'
   preview=' '.join(pieces[0][0].get_text(clip=pieces[0][1],sort=True).split())
   preview=re.sub(r'[�\.]{2,}.*','',preview); preview=re.sub(r'^\d+\s+','',preview)[:175].strip()
   questions.append({'question_id':f'{pid}_Q{number:02d}','paper_id':pid,'subject_id':SUBJECT,'source_type':'real_past_paper','board':'OCR','level':'GCSE','subject':paper['subject'],'spec_code':'J587','qualification_code':'J587','year':2018,'series':'June','component':comp,'question_number':str(number),'marks':sum(tariffs),'estimated_minutes':sum(tariffs),'difficulty':'hard' if number>=21 else ('medium' if sum(tariffs)>=2 else 'easy'),'primary_spec_points':['OCR_GCSE_PE_'+code for code in codes.split()],'crossover_spec_points':[],'include_in_custom_pool':True,'preview_text':preview,'content':{},'scheme_scope':'full_question','scheme_question_number':str(number),'context':{'official_resources':[{'kind':'question_pdf','label':f'Open OCR-authored Question {number} (archived PDF)','url':source_url}],'official_scheme_required':True},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','qualification_code':'J587','question_source_url':source_url,'question_source_sha256':qsrc['sha256'],'scheme_source_url':msrc['url']+f'#page={scheme_page}','scheme_source_sha256':msrc['sha256'],'printed_tariffs':tariffs,'source_regions':[{'page':page.number+1,'bbox':[round(rect.x0/page.rect.width,6),round(rect.y0/page.rect.height,6),round(rect.x1/page.rect.width,6),round(rect.y1/page.rect.height,6)]} for page,rect in pieces],'context_basis':'Complete numbered question, all printed parts in public archived PDF','source_host_note':'Public archive of OCR-authored paper and scheme; not an OCR-operated host'}})
 if sum(q['marks'] for q in questions)!=60:raise ValueError(f'{pid} does not reconcile to 60 marks')
 paper={**paper,'catalogue_generated':False,'catalogue_verified':True,'qualification_code':'J587','question_ids':[q['question_id'] for q in questions],'full_paper_pdf_url':qsrc['url'],'official_source_url':qsrc['url'],'full_mark_scheme_pdf_url':msrc['url'],'examiner_report_url':sources['examiner_report']['url'] if sources['examiner_report'] else None}
 emit(ROOT/f'data/packs/jpe/{pid}.json',{'pack_id':pid,'title':paper['title'],'papers':[paper],'questions':questions})

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('cache',type=Path); args=parser.parse_args()
 inventory=json.loads(INVENTORY.read_text()); catalogue={p['paper_id']:p for p in json.loads((ROOT/f'data/papers/{SUBJECT}.json').read_text())}
 sitting=next(s for s in inventory['sittings'] if s['year']==2018 and s['series']=='June')
 for row in sitting['components']:build(row,catalogue[row['paper_id']],args.cache)

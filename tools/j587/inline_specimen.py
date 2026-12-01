#!/usr/bin/env python3
"""Inline OCR specimen prompts, leaving separately credited figures at source."""
import hashlib,json,re
from pathlib import Path
import fitz
from html import escape
from build_2025 import extract_question,crop_asset,emit
ROOT=Path(__file__).resolve().parents[2]
for comp,limit in [('01',18),('02',16)]:
 pid='OCR_J587_SPECIMEN_'+comp;path=ROOT/f'data/packs/jpe/{pid}.json';pack=json.loads(path.read_text());raw=Path(f'/tmp/inline-pe-pdfs/{pid}.pdf').read_bytes();digest=hashlib.sha256(raw).hexdigest();cat={'format':'lossless-webp-catalogue-v1','paper_id':pid,'assets':{}}
 with fitz.open(stream=raw,filetype='pdf') as doc:
  starts=[]
  for pg in list(doc)[1:limit]:
   for x,y,_,_,word,*_ in pg.get_text('words',sort=True):
    if 43<=x<=59 and 55<y<770 and word==str(len(starts)+1):starts.append((pg.number,y))
  if len(starts)!=23:raise ValueError(f'{pid}: expected 23 starts')
  for i,q in enumerate(pack['questions']):
   if q['provenance']['question_source_sha256']!=digest:raise ValueError(f'{pid} digest mismatch')
   pieces,tariffs=extract_question(doc,starts[i],starts[i+1] if i+1<len(starts) else (limit-3,760))
   if sum(tariffs)!=q['marks']:raise ValueError(f'{pid} Q{i+1} mark mismatch')
   for _,rect in pieces[:-1]:rect.y1=770
   if comp=='01' and i+1 in {1,3,5,7,11}:
    lines=[]
    for pg,r in pieces:
     for line in pg.get_text(clip=r,sort=True).splitlines():
      line=re.sub(r'[.�]{3,}',' ',line).strip()
      if line and not re.fullmatch(r'\d+',line):lines.append('<p>'+escape(line)+'</p>')
    q.setdefault('content',{})['question_html']=''.join(lines)+'<p>Refer to the linked source for the figure.</p>'
    q['provenance']['inline_rights_note']='Illustration kept in original source pending separate image-credit review.'
   else:
    name=f'Q{i+1:02}.webp';cat['assets'][name]=crop_asset(pieces);q.setdefault('content',{})['question_image_url']=f'assets/jpe/{pid}/{name}'
   q['provenance']['inline_source_regions']=[{'page':pg.number+1,'bbox':[round(r.x0/pg.rect.width,6),round(r.y0/pg.rect.height,6),round(r.x1/pg.rect.width,6),round(r.y1/pg.rect.height,6)]} for pg,r in pieces]
 emit(path,pack);emit(ROOT/f'data/jpe-assets/{pid}.json',cat,compact=True)

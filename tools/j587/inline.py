#!/usr/bin/env python3
"""Add lossless inline OCR question crops from SHA-verified source PDFs."""
import base64,hashlib,json,sys,re
from pathlib import Path
import fitz
from build_2025 import question_starts,extract_question,crop_asset,emit
from build_2018 import extract_question as extract_2018
from html import escape

EXTERNAL={"OCR_J587_2022_JUNE_P1":{14},"OCR_J587_2018_JUNE_P1":{19},"OCR_J587_2023_JUNE_P1":{2,4},"OCR_J587_2019_JUNE_P1":{21},"OCR_J587_2019_JUNE_P2":{23},"OCR_J587_2018_JUNE_P2":{23},"OCR_J587_2025_JUNE_P2":{7}}
ROOT=Path(__file__).resolve().parents[2]

def build(pid,source):
 packpath=ROOT/f'data/packs/jpe/{pid}.json'; pack=json.loads(packpath.read_text()); catpath=ROOT/f'data/jpe-assets/{pid}.json';cat=json.loads(catpath.read_text()) if catpath.exists() else {'format':'lossless-webp-catalogue-v1','paper_id':pid,'assets':{}}
 raw=Path(source).read_bytes();digest=hashlib.sha256(raw).hexdigest()
 with fitz.open(stream=raw,filetype='pdf') as doc:
  starts=question_starts(doc)
  for i,q in enumerate(pack['questions']):
   if q.get('content',{}).get('question_image_url'):continue
   if q['provenance']['question_source_sha256']!=digest:raise ValueError(f'{pid}: source hash mismatch')
   extract = extract_2018 if "_2018_" in pid else extract_question
   pieces,tariffs=extract(doc,starts[i],starts[i+1] if i+1<len(starts) else None)
   if sum(tariffs)!=q['marks']:raise ValueError(f'{pid} Q{i+1}: tariff mismatch')
   for _,rect in pieces[:-1]:rect.y1=770
   if i+1 in EXTERNAL.get(pid,set()):
    lines=[]
    for page,rect in pieces:
     text=page.get_text(clip=rect,sort=True)
     for line in text.splitlines():
      line=re.sub(r'[.�]{3,}',' ',line).strip()
      if line and not re.fullmatch(r'\d+',line):lines.append('<p>'+escape(line)+'</p>')
    q.setdefault('content',{})['question_html']=''.join(lines)+'<p>Refer to the linked source for the figure.</p>'
    if (pid,i+1) in {('OCR_J587_2019_JUNE_P2',23),('OCR_J587_2025_JUNE_P2',7)}:
     h=q['content']['question_html']; left='<p>Young people suffering with mental disorders</p>' if pid.endswith('2019_JUNE_P2') else '<p>Percentage</p>'; a=h.find(left); b=h.find('<p>(a)',a)
     if a>=0 and b>a:q['content']['question_html']=h[:a]+h[b:]
    q['provenance']['inline_rights_note']='Separately credited figure excluded; refer to the linked source.'
   else:
    name=f'Q{i+1:02}.webp'; cat['assets'][name]=crop_asset(pieces);q.setdefault('content',{})['question_image_url']=f'assets/jpe/{pid}/{name}'
   q['provenance']['inline_source_regions']=[{'page':p.number+1,'bbox':[round(r.x0/p.rect.width,6),round(r.y0/p.rect.height,6),round(r.x1/p.rect.width,6),round(r.y1/p.rect.height,6)]} for p,r in pieces]
 emit(packpath,pack);emit(catpath,cat,compact=True)
if __name__=='__main__':
 for pid in sys.argv[1:]:build(pid,f'/tmp/inline-pe-pdfs/{pid}.pdf')

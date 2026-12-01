#!/usr/bin/env python3
"""Attach source-rendered crops to 2025 AQA GCSE Psychology questions.

Inputs: /tmp/psychinline/p1.pdf and p2.pdf. Crop coordinates are PDF points (top-left origin).
Old IDs and existing asset-backed questions remain untouched. Run after the pack builders.
"""
import base64,hashlib,io,json
from pathlib import Path
import fitz
from PIL import Image
R=Path(__file__).resolve().parents[2]
# Each tuple is (PDF page, top, bottom); ranges include printed prompts, source context,
# response options and diagrams, with answer lines omitted where feasible.
P1={
'4.1':[(4,65,265),(4,285,320)],'4.2':[(4,65,265),(4,442,655)],'4.3':[(4,65,265),(5,60,135)],'4.4':[(6,60,505)],
'5':[(7,60,280)],'6':[(8,60,100)],'7':[(10,150,365)],'8.1':[(10,383,645)],'8.2':[(11,60,100)],
'9.1':[(12,60,485)],'9.2–9.3':[(12,60,305),(13,60,100),(13,269,320)],
'10':[(14,60,220)],'11':[(15,60,100)],'12.1':[(16,150,735),(17,60,260)],'12.2':[(16,150,735),(17,280,500)],
'13':[(18,60,100)],'14':[(18,218,295)],'15':[(19,60,100)],'16':[(19,373,690)],'17':[(20,60,335)],
'18':[(21,150,350)],'19':[(21,369,405)],'20.1':[(22,60,590)],'20.2':[(22,60,530),(23,60,530)],
'20.3':[(22,60,530),(23,540,740)],'20.4':[(22,60,530),(24,60,150)],'21':[(25,60,180)]}
P2={
'1':[(3,325,570)],'2.1':[(4,60,275),(4,283,320)],'2.2':[(4,60,275),(4,495,635)],'2.3':[(4,60,275),(5,175,240)],
'3':[(6,60,230)],'4.1':[(7,60,190)],'4.2':[(7,360,425)],'5':[(8,60,345)],
'6.1':[(10,150,530),(10,535,745)],'6.2':[(10,150,530),(11,60,140)],'7.1':[(12,60,140)],'7.2':[(12,410,465)],
'8':[(13,60,100)],'9':[(13,370,505)],'10':[(14,60,100)],
'11.1':[(16,150,740),(17,60,295)],'11.2':[(17,318,380)],'11.3':[(16,150,740),(17,423,500)],
'11.4':[(16,150,295),(18,60,110)],'11.5':[(16,150,740),(18,153,215)],'12.1':[(19,60,580)],'12.2':[(19,590,630)],
'13':[(20,60,125)],'14':[(21,60,230)],'15.1':[(22,150,390)],'15.2':[(22,410,530)],
'16':[(23,60,100)],'17.1':[(23,345,385)],'17.2':[(24,60,140)],'18':[(24,410,450)],'19':[(25,60,140)]}
for comp,manifest,expect in [('P1',P1,'db805eae88ee269b4531b74c71e83b2af7588caa390e8447c754f4445b36801a'),('P2',P2,'69a26e984a14d5ea163c5af37ea1a2f6feb067cee79b1da026cf95714281c381')]:
 pid=f'AQA_8182_2025_JUNE_{comp}'; source=Path('/tmp/psychinline')/(comp.lower()+'.pdf'); assert hashlib.sha256(source.read_bytes()).hexdigest()==expect
 doc=fitz.open(source); pack_path=R/'data/packs/gcsepsych'/f'{pid}.json';pack=json.loads(pack_path.read_text());bundle_path=R/'data/gcsepsych-assets'/f'{pid}.json'
 bundle=json.loads(bundle_path.read_text()) if bundle_path.exists() else {'format':'lossless-webp-catalogue-v1','paper_id':pid,'assets':{}}
 found=set()
 for q in pack['questions']:
  n=q['question_number']
  if n not in manifest:continue
  found.add(n); pieces=[]
  for page,top,bottom in manifest[n]:
   pix=doc[page-1].get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=fitz.Rect(32,top,560,bottom),alpha=False)
   pieces.append(Image.frombytes('RGB',[pix.width,pix.height],pix.samples))
  canvas=Image.new('RGB',(max(p.width for p in pieces),sum(p.height for p in pieces)+12*(len(pieces)-1)),'white');y=0
  for p in pieces:canvas.paste(p,(0,y));y+=p.height+12
  buf=io.BytesIO();canvas.save(buf,format='WEBP',lossless=True);data=buf.getvalue();name='INLINE_'+n.replace('.','_').replace('–','_TO_')+'.webp'
  bundle['assets'][name]={'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}
  q['content']['question_image_url']=f'assets/gcsepsych/{pid}/{name}';q['provenance']['inline_question_regions']=[{'page':page,'bbox_points':[32,top,560,bottom]} for page,top,bottom in manifest[n]]
 assert found==set(manifest),(comp,set(manifest)-found)
 pack['papers'][0]['coverage_note']='Complete paper: 100 marks. Questions are shown from source-rendered crops with the original PDF and paired mark scheme linked.'+(' Questions 9.2 and 9.3 are grouped because 9.3 uses the cues selected in 9.2.' if comp=='P1' else '')
 pack_path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n');bundle_path.parent.mkdir(parents=True,exist_ok=True);bundle_path.write_text(json.dumps(bundle,separators=(',',':'))+'\n')
 print(pid,len(found),sum(len(a['base64']) for a in bundle['assets'].values()))

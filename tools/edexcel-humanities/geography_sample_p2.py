#!/usr/bin/env python3
"""Build reviewed 9GE0/02 SAM crops from Pearson's public sample booklet.

The source PDF and derived split pages are verified against the catalogue's
original SHA and the exact page range. Coordinates below are source page points.
Figures and whole-question context are unscored; route totals are checked.
"""
import argparse, hashlib, json, re, sys, tempfile
from collections import defaultdict
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/physics'),str(ROOT/'tools/boards/common')]
from render import SourceRenderer
from packs import write_pack
SID='EDX_ALEVEL_GEOG_9GE0'; PID='EDX_9GE0_SAMPLE_02'
# label, marks, question regions, scheme regions, figures, spec codes, title
U=[
('1(a)',4,[(2,127,164)],[(1,75,325)],[],['3.6b'],'Cultural erosion and globalisation'),
('1(b)',12,[(3,55,106)],[(1,330,780),(2,60,780),(3,60,780)],[],['3.3b','3.4b'],'TNC winners and losers'),
('2(a)',4,[(4,195,246)],[(4,70,260)],[],['7.1b'],'Defence spending and superpower status'),
('2(b)',12,[(4,473,524)],[(5,60,780),(6,60,780),(7,60,780)],[],['7.6a','7.7a'],'Resource demands and conflicts'),
('3(a)(i)',3,[(6,175,236)],[(8,70,275)],['1'],['4A.4b'],'Vacant land in Detroit'),
('3(a)(ii)',6,[(6,407,457)],[(8,279,780),(9,60,780)],['1'],['4A.4b'],'Vacant land and distance from the CBD'),
('3(b)',6,[(7,132,182)],[(10,60,780),(11,60,780)],[],['4A.5c'],'Views on regenerating vacant land'),
('3(c)',20,[(8,55,92)],[(12,60,780),(13,60,780),(14,60,780),(15,60,780)],[],['4A.9c','4A.12b'],'Rural rebranding and regeneration'),
('4(a)(i)',3,[(10,145,218)],[(16,70,270)],['2'],['4B.8a'],'Recently arrived Asians in Chicago'),
('4(a)(ii)',6,[(11,55,106)],[(16,274,780),(17,60,780)],['2'],['4B.8a'],'Ethnic segregation in Chicago'),
('4(b)',6,[(12,55,106)],[(18,60,780),(19,60,780)],[],['4B.4a','4B.4b','4B.4c'],'Perceptions of urban living space'),
('4(c)',20,[(13,55,106)],[(20,60,780),(21,60,780),(22,60,780),(23,60,780)],[],['4B.9a','4B.10b'],'Uneven outcomes of urban management'),
('5(a)(i)',3,[(15,374,411)],[(24,70,425)],['A','B'],['A1_GRAPH'],'Plot development and inequality data'),
('5(a)(ii)',1,[(15,412,449)],[(24,428,780)],['A','B'],['A1_GRAPH'],'Draw a regression line'),
('5(b)',6,[(16,463,513)],[(25,60,780),(26,60,780)],['A','B'],['3.7b'],'Development and income inequality'),
('5(c)',8,[(17,188,225)],[(27,60,780),(28,60,780)],[],['8A.2a','8A.2c'],'Differences in life expectancy'),
('5(d)',20,[(18,55,116)],[(29,60,780),(30,60,780),(31,60,780)],[],['8A.7a','8A.12a'],'Interventions and human rights'),
('6(a)(i)',3,[(20,370,407)],[(32,70,431)],['C','D'],['A1_GRAPH'],'Plot development and migration data'),
('6(a)(ii)',1,[(20,409,445)],[(32,434,780)],['C','D'],['A1_GRAPH'],'Draw a regression line'),
('6(b)',6,[(21,467,517)],[(33,60,780),(34,60,780)],['C','D'],['8B.1b'],'Development and foreign-born residents'),
('6(c)',8,[(22,188,225)],[(35,60,780),(36,60,780)],[],['8B.8a'],'Global organisations and the economy'),
('6(d)',20,[(23,55,116)],[(37,60,780),(38,60,780),(39,60,780),(40,60,780)],[],['8B.2b','8B.8b'],'Globalisation and national sovereignty'),
]
F={'1':(26,42,490),'2':(27,42,745),'A':(15,150,350),'B':(16,50,461),'C':(20,150,346),'D':(21,50,465)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_split(original,split,first,last):
 if len(split)!=last-first+1:raise ValueError('split page count mismatch')
 for i,p in enumerate(split):
  src=original[first+i-1]
  if p.rect!=src.rect or p.get_text()!=src.get_text():raise ValueError(f'split/source page {i+1} mismatch')
  # Verify diagrams as well as extracted text.
  if hashlib.sha256(p.get_pixmap(matrix=fitz.Matrix(.35,.35),alpha=False).samples).digest()!=hashlib.sha256(src.get_pixmap(matrix=fitz.Matrix(.35,.35),alpha=False).samples).digest():
   raise ValueError(f'split/source page {i+1} pixels differ')
def region(doc,p,t,b):
 r=doc[p-1].rect
 if not 0<=t<b<=r.height:raise ValueError('invalid crop')
 return {'page':p,'bbox':[round(30/r.width,6),round(t/r.height,6),round(min(555,r.width)/r.width,6),round(b/r.height,6)]}
def ident(label):
 n=int(label.split('(')[0]);return f'{PID}_Q{n:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
def run(original_path):
 paper=next(p for p in json.loads((ROOT/'data/papers'/f'{SID}.json').read_text()) if p['paper_id']==PID)
 src=paper['source_provenance']; inv=json.loads((ROOT/'data/imports/edexcel-geography/inventory.json').read_text())['records']
 if sha(original_path)!=src['sha256'] or not any(r.get('sha256')==src['sha256'] and r.get('availability')=='verified_public_pdf' and r.get('url')==src['sample_document'] for r in inv):raise ValueError('original source mismatch')
 qp=ROOT/paper['full_paper_pdf_url'];ms=ROOT/paper['full_mark_scheme_pdf_url'];orig=fitz.open(original_path);qd=fitz.open(qp);md=fitz.open(ms)
 verify_split(orig,qd,*src['source_pages']['question']);verify_split(orig,md,*src['source_pages']['scheme'])
 specs=set(json.loads((ROOT/'data/specs'/f'{SID}.json').read_text())['point_order']);qr=SourceRenderer(qp);sr=SourceRenderer(ms)
 assets={};records=[];byq=defaultdict(list)
 with tempfile.TemporaryDirectory() as td:
  def render(renderer,regs,name):
   out=Path(td)/name;renderer.render(regs,out);assets[name]=out.read_bytes();return f'assets/edexcelgeography/{PID}/{name}'
  def fig(k):
   regs=[region(qd,*F[k])]; name=f'FIG{k}.webp'
   if name not in assets:render(qr,regs,name)
   return {'label':f'Figure {k} (unscored source context)','image_url':f'assets/edexcelgeography/{PID}/{name}','source':'question_paper','source_regions':regs,'credit':'Pearson and credited source rights holders; see original acknowledgements'}
  for label,marks,qc,sc,figs,codes,title in U:
   n=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(PID+'_');qreg=[region(qd,*v) for v in qc];sreg=[region(md,*v) for v in sc];tags=['EDX_GEOG_9GE0_'+v for v in codes]
   if not set(tags)<=specs:raise ValueError(f'{label}: invalid specification tags')
   context={'figures':[fig(k) for k in figs]} if figs else {}
   full=f'Q{n:02}_FULL_CONTEXT.webp';whole=[region(qd,*v) for l,_,coords,_,_,_,_ in U if int(l.split('(')[0])==n for v in coords]
   if full not in assets:render(qr,whole,full)
   context['full_question_image_url']=f'assets/edexcelgeography/{PID}/{full}'
   if label in ('5(a)(i)','5(a)(ii)','6(a)(i)','6(a)(ii)'):
    pg,top,bottom=(15,350,374) if n==5 else (20,346,371)
    lead=f'Q{n:02}_A_STEM.webp';rg=[region(qd,pg,top,bottom)]
    if lead not in assets:render(qr,rg,lead)
    context['stem_image_url']=f'assets/edexcelgeography/{PID}/{lead}'
   rec={'question_id':qid,'parent_question_id':f'{PID}_Q{n:02}','paper_id':PID,'subject_id':SID,'source_type':'real_past_paper','is_sample':False,'is_official_sample':True,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'year':None,'series':'Sample','component':'02','question_number':str(n),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/105)),'difficulty':'hard' if marks>=12 else 'medium' if marks>=6 else 'easy','section':'A' if n<=2 else 'B' if n<=4 else 'C','route':{1:'T3',2:'T7',3:'T4A',4:'T4B',5:'T8A',6:'T8B'}[n],'primary_spec_points':tags,'crossover_spec_points':[],'preview_text':title,'include_in_custom_pool':True,'extended_response':marks>=12,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},'scheme_scope':'part','scheme_question_number':label,'context':context,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),'original_source_sha256':src['sha256'],'original_source_url':src['sample_document'],'original_source_page_ranges':src['source_pages'],'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'specification_scope':'historical_issue','tag_precision':'model-mapped official specification points','official_codes':codes,'context_basis':'unscored source figures' if figs else 'source question crop','difficulty_basis':'provisional tariff band'}}
   if n in (3,4):rec['choice_group']=['3','4']
   if n in (5,6):rec['choice_group']=['5','6']
   if label in ('5(a)(ii)','6(a)(ii)'):rec['depends_on_question_ids']=[ident(f'{n}(a)(i)')]
   records.append(rec);byq[n].append(qid)
  totals={n:sum(q['marks'] for q in records if int(q['question_number'])==n) for n in byq}
  if totals!={1:16,2:16,3:35,4:35,5:38,6:38} or totals[1]+totals[2]+totals[3]+totals[5]!=105:raise ValueError(f'route total mismatch: {totals}')
  paper.update(question_ids=[q['question_id'] for q in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],choice_choose=[1,1],choice_note='Choose one option in Section B and one option in Section C.',source_question_count=6)
  print(json.dumps({'pack':write_pack('edexcelgeography',paper,records,assets,repo=ROOT),'units':len(records),'totals':totals,'figures':list(F)}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('original',type=Path);a=p.parse_args();run(a.original)

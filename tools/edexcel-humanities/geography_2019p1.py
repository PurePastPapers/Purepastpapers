#!/usr/bin/env python3
"""Build source-reviewed June 2019 9GE0/01 packs from Pearson PDFs."""
import argparse,hashlib,json,re,sys,tempfile
from collections import defaultdict
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]; SID='EDX_ALEVEL_GEOG_9GE0'
sys.path[:0]=[str(ROOT/'tools/physics'),str(ROOT/'tools/boards/common')]
from render import SourceRenderer
from packs import write_pack
P1=[
('1(a)(i)',1,[(2,129,212)],[(4,169,265)],['1'],['A1_STAT'],'Mean tsunami deaths'),
('1(a)(ii)',1,[(2,270,307)],[(4,276,318)],['1'],['A1_STAT'],'Median tsunami deaths'),
('1(a)(iii)',2,[(2,365,428)],[(4,324,450)],['1'],['A1_STAT'],'Interquartile range of tsunami deaths'),
('1(b)',12,[(3,55,110)],[(4,480,790),(5,65,790),(6,65,790),(7,65,790)],[],['1.8b','1.9b'],'Effectiveness of managing tectonic impacts'),
('2(a)',6,[(5,212,291)],[(8,65,790),(9,65,790)],['2a'],['2A.7a','2A.7b'],'Glacial erosion and landforms'),
('2(b)',6,[(6,55,134)],[(10,65,790),(11,65,790)],['2b'],['2A.8a'],'Glacial deposition and landforms'),
('2(c)',8,[(7,55,96)],[(12,65,790),(13,65,790)],[],['2A.12a'],'Managing glaciated landscapes'),
('2(d)',20,[(8,55,110)],[(14,65,790),(15,65,790),(16,65,790)],[],['2A.5c','2A.4a'],'Glacier movement and mass balance'),
('3(a)',6,[(11,188,267)],[(17,65,790),(18,65,790)],['3a'],['2B.4b','2B.4c'],'Marine erosion and landforms'),
('3(b)',6,[(12,55,134)],[(19,65,790),(20,65,790)],['3b'],['2B.5b'],'Coastal deposition and landforms'),
('3(c)',8,[(13,55,96)],[(21,65,790),(22,65,790)],[],['2B.11a','2B.11b'],'Managing coastal landscapes'),
('3(d)',20,[(14,55,110)],[(23,65,790),(24,65,790),(25,65,790)],[],['2B.9c','2B.7c'],'Coastal flood risk and sea-level rise'),
('4(a)',3,[(17,129,207)],[(26,65,790)],['4a'],['6.6b'],'Brazil biofuels and the carbon cycle'),
('4(b)',6,[(18,55,110)],[(27,65,790),(28,65,790)],[],['6.4b'],'Development and energy mix'),
('4(c)',8,[(19,55,110)],[(29,65,790),(30,65,790)],[],['6.9a'],'Uncertain carbon release from peat and permafrost'),
('4(d)',12,[(20,55,120)],[(31,65,790),(32,65,790),(33,65,790)],['4b'],['5.7b','5.8a'],'Physical factors and future water stress'),
('4(e)',20,[(22,55,110)],[(34,65,790),(35,65,790),(36,65,790)],[],['5.9a'],'Large-scale water management projects'),
]
P2=[]
FIGS={'01':{'1':(26,65,640),'2a':(27,65,515),'2b':(28,35,420),'3a':(29,45,390),'3b':(29,390,680),'4a':(30,65,500),'4b':(31,35,785)}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def region(doc,p,t,b):
 r=doc[p-1].rect
 if not 0<=t<b<=r.height:raise ValueError('crop bounds')
 return {'page':p,'bbox':[round(20/r.width,6),round(t/r.height,6),round(min(575,r.width)/r.width,6),round(b/r.height,6)]}
def run(component,qp,ms):
 pid=f'EDX_9GE0_2019_JUNE_{component}'; paper=next(p for p in json.loads((ROOT/'data/papers'/f'{SID}.json').read_text()) if p['paper_id']==pid)
 inv=json.loads((ROOT/'data/imports/edexcel-geography/inventory.json').read_text())['records']
 for p in (qp,ms):
  r=next(x for x in inv if x.get('file_name')==p.name and x.get('availability')=='verified_public_pdf')
  if sha(p)!=r['sha256']:raise ValueError('Source checksum mismatch')
 specs=set(json.loads((ROOT/'data/specs'/f'{SID}.json').read_text())['point_order']);qd=fitz.open(qp);md=fitz.open(ms);qr=SourceRenderer(qp);mr=SourceRenderer(ms)
 assets={}; records=[];byq=defaultdict(list)
 def ident(label):
  n=int(label.split('(')[0]); sub=re.findall(r'\(([^)]+)\)',label)
  return f'{pid}_Q{n:02}'+''.join('_'+s.upper().replace('-','_TO_') for s in sub)
 with tempfile.TemporaryDirectory() as td:
  def render(renderer,regs,name):
   p=Path(td)/name;renderer.render(regs,p);assets[name]=p.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
  def figure(k):
   regions=[region(qd,*FIGS[component][k])];name=f'FIG{k.upper()}.webp'
   if name not in assets:
    render(qr,regions,name)
    if k=='4b':
     import io
     from PIL import Image
     image=Image.open(io.BytesIO(assets[name]));out=io.BytesIO();image.rotate(-90,expand=True).save(out,format='WEBP',lossless=True);assets[name]=out.getvalue()
   return {'label':f'Figure {k} (unscored source context)','image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':regions,**({'rotation_clockwise_degrees':90} if k=='4b' else {}),'credit':'Pearson and credited source rights holders; see original acknowledgements'}
  for label,marks,qc,sc,figs,codes,summary in (P1 if component=='01' else P2):
   n=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_');qreg=[region(qd,*x) for x in qc];sreg=[region(md,*x) for x in sc]; tags=[f'EDX_GEOG_9GE0_{x}' for x in codes]
   if not set(tags)<=specs:raise ValueError(f'Invalid spec tags {label}: {set(tags)-specs}')
   rec={'question_id':qid,'parent_question_id':f'{pid}_Q{n:02}','paper_id':pid,'subject_id':SID,'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,'year':2019,'series':'June','component':component,'question_number':str(n),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/105)),'difficulty':'hard' if marks>=12 else 'medium' if marks>=6 else 'easy','section':('A' if n==1 else 'B' if n in (2,3) else 'C') if component=='01' else ('A' if n<=2 else 'B' if n<=4 else 'C'),'primary_spec_points':tags,'crossover_spec_points':[],'preview_text':summary,'include_in_custom_pool':True,'extended_response':marks>=12,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(mr,sreg,name+'_scheme.webp')},'scheme_scope':'part','scheme_question_number':label,'context':{'figures':[figure(k) for k in figs]} if figs else {},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'specification_scope':'historical_issue','tag_precision':'model-mapped official specification points','official_codes':codes,'context_basis':'printed figure supplied as unscored context' if figs else 'source question crop','difficulty_basis':'provisional tariff band'}}
   if component=='02' and label=='5(a)(i-iii)':
    rec['content']['mark_scheme_html']='<p>The printed question asks for two decimal places. The scheme heading mentions one decimal place, but its credited answer is specified to two decimal places.</p>'
   if component=='02' and label=='6(a)(i-iii)':
    rec['content']['mark_scheme_html']='<p>Pearson labels the calculation row 6(aiv) in the scheme; it corresponds to printed question 6(a)(iii). The row also contains an apparent reference typo.</p>'
   if component=='02' and n in (3,4):rec['choice_group']=['3','4']
   if component=='02' and n in (5,6):rec['choice_group']=['5','6']
   if component=='01' and n in (2,3):rec['choice_group']=['2','3']
   if label in ('3(c)','4(c)') and component=='02':rec['case_study_note']='Use your chosen place as instructed in the source.'
   records.append(rec);byq[n].append(qid)
 totals={n:sum(x['marks'] for x in records if int(x['question_number'])==n) for n in byq}
 expected={1:16,2:40,3:40,4:49} if component=='01' else {1:16,2:16,3:35,4:35,5:38,6:38}
 if totals!=expected:raise ValueError(f'Tariffs do not reconcile: {totals}')
 groups=[[byq[2],byq[3]]] if component=='01' else [[byq[3],byq[4]],[byq[5],byq[6]]]
 paper.update(question_ids=[q['question_id'] for q in records],choice_groups=groups,choice_choose=[1]*len(groups),choice_note='Choose one option in Section B.' if component=='01' else 'Choose one option in Section B and one option in Section C.',source_question_count=len(byq))
 print(json.dumps({'pack':write_pack('edexcelgeography',paper,records,assets,repo=ROOT),'units':len(records),'totals':totals,'assets':len(assets)}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('component',choices=['01','02']);p.add_argument('question',type=Path);p.add_argument('scheme',type=Path);a=p.parse_args();run(a.component,a.question,a.scheme)

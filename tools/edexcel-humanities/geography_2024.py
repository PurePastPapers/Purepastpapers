#!/usr/bin/env python3
"""Build source-reviewed June 2024 9GE0/01 and /02 packs from Pearson PDFs."""
import argparse,hashlib,json,re,sys,tempfile
from collections import defaultdict
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]; SID='EDX_ALEVEL_GEOG_9GE0'
sys.path[:0]=[str(ROOT/'tools/physics'),str(ROOT/'tools/boards/common')]
from render import SourceRenderer
from packs import write_pack
# label, marks, question rectangles, exact scheme rectangles, figure keys,
# specification leaves and description. Coordinates are CropBox points.
P1=[
('1(a)(i)',2,[(3,55,168)],[(4,68,210)],['1'],['A1_STAT'],'Mean number of earthquake deaths'),
('1(a)(ii)',2,[(3,350,416)],[(4,213,305)],['1'],['A1_STAT'],'Median number of earthquake deaths'),
('1(b)',12,[(4,55,110)],[(5,65,790),(6,65,790),(7,65,790)],[],['1.6c'],'Development and tectonic hazard impacts'),
('2(a)',6,[(6,235,314)],[(8,65,790),(9,65,790)],['2a'],['2A.8b'],'Lodgement and ablation in a till plain'),
('2(b)',6,[(7,55,120)],[(10,65,790),(11,65,790),(12,65,790)],['2b'],['2A.7b'],'Erosion and glaciated landscape'),
('2(c)',8,[(8,55,96)],[(13,65,790),(14,65,790)],[],['2A.10b'],'Economic value of glacial landscapes'),
('2(d)',20,[(10,55,110)],[(15,65,790),(16,65,790),(17,65,790)],[],['2A.11a','2A.11b'],'Fragility of glacial landscapes'),
('3(a)',6,[(14,211,276)],[(18,65,790),(19,65,790)],['3a'],['2B.7a','2B.7b'],'Sea level and emergent coastlines'),
('3(b)',6,[(15,55,134)],[(20,65,790),(21,65,790)],['3b'],['2B.5a','2B.5b'],'Coastal transport and deposition'),
('3(c)',8,[(16,55,96)],[(22,65,790),(23,65,790)],[],['2B.6b','2B.6c'],'Mass movement and coastal landforms'),
('3(d)',20,[(18,55,110)],[(24,65,790),(25,65,790),(26,65,790)],[],['2B.10b'],'Development and coastal flooding consequences'),
('4(a)',3,[(22,150,216)],[(27,65,790)],['4'],['6.7c'],'Changes affecting forest ecosystems'),
('4(b)',6,[(23,55,110)],[(28,65,790),(29,65,790)],[],['5.5b'],'Hard engineering and flood risk'),
('4(c)',8,[(24,55,96)],[(30,65,790),(31,65,790)],[],['6.2a'],'Ocean photosynthesis and carbon cycle'),
('4(d)',12,[(26,55,110)],[(32,65,790),(33,65,790),(34,65,790)],[],['6.7b','6.8c'],'Ocean acidification and ecosystems'),
('4(e)',20,[(28,55,110)],[(35,65,790),(36,65,790),(37,65,790),(38,65,600)],[],['5.8c','5.9c'],'Transboundary water conflicts'),
]
P2=[
('1(a)',4,[(2,125,168)],[(4,65,790)],[],['3.1a'],'Globalisation and flows'),
('1(b)',12,[(3,55,148)],[(5,65,790),(6,65,790),(7,65,790)],[],['3.2a'],'International organisations and globalisation'),
('2(a)',4,[(5,55,96)],[(8,65,790)],[],['7.6a'],'Superpower resource demands and environment'),
('2(b)',12,[(6,55,110)],[(9,65,790),(10,65,790),(11,65,790),(12,65,790)],[],['7.3b'],'Emerging powers and superpower status'),
('3(a)(i)',3,[(8,235,314)],[(13,65,500)],['1ab'],['4A.10c'],'Regeneration in Lee Bank'),
('3(a)(ii)',6,[(9,55,110)],[(13,510,790),(14,65,790)],[],['4A.11c'],'Stakeholder views on regeneration'),
('3(b)',6,[(10,55,110)],[(15,65,790)],[],['4A.8a'],'Local government and inward investment'),
('3(c)',20,[(11,55,140)],[(16,65,790),(17,65,790),(18,65,790)],[],['4A.3a','4A.3c'],'Connections shaping a chosen place'),
('4(a)(i)',3,[(15,150,230)],[(19,65,410)],['2ab'],['4B.2c'],'Population change in Brick Lane'),
('4(a)(ii)',6,[(16,55,110)],[(19,415,790),(20,65,790)],[],['4B.11c'],'Stakeholder views of urban change'),
('4(b)',6,[(17,55,96)],[(21,65,790)],[],['4B.4b'],'Perceptions of urban locations'),
('4(c)',20,[(18,55,140)],[(22,65,790),(23,65,790),(24,65,790)],[],['4B.3a','4B.3c'],'Connections shaping a chosen place'),
('5(a)(i-iii)',4,[(23,55,118),(23,210,255),(23,350,500)],[(25,65,650)],['3'],['A1_STAT'],'Spearman calculation for health and life expectancy'),
('5(a)(iv)',6,[(24,55,188)],[(26,65,790),(27,65,475)],['3'],['8A.2a','8A.2b'],'Health expenditure and life expectancy'),
('5(b)',8,[(25,55,96)],[(27,480,790),(28,65,790)],[],['8A.10b'],'Freedom of speech'),
('5(c)',20,[(27,55,96)],[(29,65,790),(30,65,790),(31,65,790)],[],['8A.7a','8A.7b'],'Controversy of geopolitical intervention'),
('6(a)(i-iii)',4,[(33,55,118),(33,210,255),(33,353,504)],[(32,65,650)],['4'],['A1_STAT'],'Spearman calculation for migration and diversity'),
('6(a)(iv)',6,[(34,55,188)],[(33,65,790),(34,65,790)],['4'],['8B.3a'],'Foreign-born population and cultural diversity'),
('6(b)',8,[(35,55,110)],[(35,65,790),(36,65,175)],[],['8B.1c'],'Political and economic events and migration'),
('6(c)',20,[(37,55,110)],[(36,180,790),(37,65,790),(38,65,790)],[],['8B.11b'],'Westernisation and national identity'),
]
FIGS={
'01':{'1':(2,125,705),'2a':(34,65,350),'2b':(35,30,710),'3a':(36,65,340),'3b':(37,30,792),'4':(38,65,440)},
'02':{'1ab':(42,65,745),'2ab':(43,45,785),'3':(22,210,750),'4':(32,125,710)}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def region(doc,p,t,b):
 r=doc[p-1].rect
 if not 0<=t<b<=r.height:raise ValueError('crop bounds')
 return {'page':p,'bbox':[round(20/r.width,6),round(t/r.height,6),round(min(575,r.width)/r.width,6),round(b/r.height,6)]}
def run(component,qp,ms):
 pid=f'EDX_9GE0_2024_JUNE_{component}'; paper=next(p for p in json.loads((ROOT/'data/papers'/f'{SID}.json').read_text()) if p['paper_id']==pid)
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
   if name not in assets:render(qr,regions,name)
   return {'label':f'Figure {k} (unscored source context)','image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':regions,'credit':'Pearson and credited source rights holders; see original acknowledgements'}
  for label,marks,qc,sc,figs,codes,summary in (P1 if component=='01' else P2):
   n=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_');qreg=[region(qd,*x) for x in qc];sreg=[region(md,*x) for x in sc]; tags=[f'EDX_GEOG_9GE0_{x}' for x in codes]
   if not set(tags)<=specs:raise ValueError(f'Invalid spec tags {label}: {set(tags)-specs}')
   rec={'question_id':qid,'parent_question_id':f'{pid}_Q{n:02}','paper_id':pid,'subject_id':SID,'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,'year':2024,'series':'June','component':component,'question_number':str(n),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/105)),'difficulty':'hard' if marks>=12 else 'medium' if marks>=6 else 'easy','section':('A' if n==1 else 'B' if n in (2,3) else 'C') if component=='01' else ('A' if n<=2 else 'B' if n<=4 else 'C'),'primary_spec_points':tags,'crossover_spec_points':[],'preview_text':summary,'include_in_custom_pool':True,'extended_response':marks>=12,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(mr,sreg,name+'_scheme.webp')},'scheme_scope':'part','scheme_question_number':label,'context':{'figures':[figure(k) for k in figs]} if figs else {},'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'specification_scope':'historical_issue','tag_precision':'model-mapped official specification points','official_codes':codes,'context_basis':'printed figure supplied as unscored context' if figs else 'source question crop','difficulty_basis':'provisional tariff band'}}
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

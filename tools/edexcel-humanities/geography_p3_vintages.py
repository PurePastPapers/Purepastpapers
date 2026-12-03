#!/usr/bin/env python3
"""Build reviewed 2019–21 9GE0/03 synoptic units from Pearson public PDFs.

Resource booklet pages are unscored context. Historical material is not updated
for later changes. 2020 2(a)(i) is 2 marks on the paper and its AO3 scheme,
although two scheme headings mistakenly say 4.
"""
import argparse,json,re,sys,tempfile
from pathlib import Path
import pdfplumber
from geography import box,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
from render import SourceRenderer
from packs import write_pack
ROOT=Path(__file__).resolve().parents[2]; SID='EDX_ALEVEL_GEOG_9GE0'
# label, tariff, source question crops, scheme crops, booklet pages, issue-6 points, dependency
U={
2019:[
 ('1',4,[(2,146,195)],[(4,94,835)],list(range(19,31)),['7.3c'],None),
 ('2(a)',4,[(2,460,570),(3,85,640)],[(5,128,835),(6,35,280)],[],['A1_STAT'],None),
 ('2(b)',4,[(4,85,148)],[(6,280,835),(7,35,160)],['table'],['A1_STAT'],None),
 ('3',8,[(5,85,145)],[(8,48,835),(9,35,520)],[19,20,21],['1.1a','1.2c'],None),
 ('4',8,[(7,85,160)],[(10,48,835),(11,35,490)],[19,22,23],['1.4a','1.6b'],None),
 ('5',18,[(9,85,160)],[(12,60,835),(13,35,835),(14,35,835),(15,35,635)],list(range(24,28)),['3.1a','7.4b'],None),
 ('6',24,[(13,85,160)],[(16,48,835),(17,35,835),(18,35,835),(19,35,835),(20,35,650)],list(range(19,31)),['7.1a','7.9c'],None)],
2020:[
 ('1',4,[(2,146,180),(2,410,435)],[(4,70,425)],list(range(19,30)),['7.2a','7.2b'],None),
 ('2(a)(i)',2,[(3,85,345),(3,490,700)],[(4,425,835),(5,35,610)],[],['A1_STAT'],None),
 ('2(a)(ii)',2,[(4,85,240)],[(6,70,620)],['table'],['A1_STAT'],'2(a)(i)'),
 ('2(b)',4,[(4,355,420)],[(7,70,520)],['table','prior'],['A1_STAT'],'2(a)(ii)'),
 ('3',8,[(5,85,160)],[(8,70,835),(9,35,590)],[19,20,21],['3.1a','7.4b'],None),
 ('4',8,[(7,85,160)],[(10,70,835),(11,35,590)],[22],['3.7a'],None),
 ('5',18,[(9,85,160)],[(12,70,835),(13,35,835),(14,35,835),(15,35,835),(16,35,835)],[23,24],['3.4b','6.7a'],None),
 ('6',24,[(13,85,175)],[(17,70,835),(18,35,835),(19,35,835),(20,35,835),(21,35,835),(22,35,835),(23,35,835),(24,35,455)],list(range(19,30)),['7.2b','7.3c'],None)],
2021:[
 ('1',4,[(2,146,170),(2,395,420)],[(4,80,835)],list(range(14,27)),['6.3a','6.9a'],None),
 ('2(a)',4,[(3,85,725)],[(5,80,360)],[],['A1_STAT'],None),
 ('2(b)',4,[(4,85,135)],[(5,365,655)],['table'],['A1_STAT'],None),
 ('3',8,[(5,85,135),(5,580,605)],[(6,70,835),(7,35,360)],[14,15,16],['6.3a','6.8b'],None),
 ('4',8,[(6,85,135),(6,580,605)],[(8,70,835),(9,35,360)],[17,18,19],['6.8b'],None),
 ('5',18,[(7,85,160)],[(10,80,835),(11,35,835),(12,35,835),(13,35,835)],[20,21,22],['6.7a','7.7a'],None),
 ('6',24,[(9,85,175)],[(14,70,835),(15,35,835),(16,35,835),(17,35,665)],list(range(14,27)),['7.7a','7.7c'],None)]}

U.update({
2022:[
 ('1',4,[(2,146,175),(2,450,475)],[(4,80,835)],list(range(22,34)),['1.4a'],None),
 ('2(a)(i)',2,[(4,85,640),(5,85,185)],[(5,80,220)],[],['A1_STAT'],None),
 ('2(a)(ii)',2,[(5,295,455)],[(5,225,550)],['table'],['A1_STAT'],'2(a)(i)'),
 ('2(b)',4,[(6,85,235)],[(6,80,525)],['table'],['A1_STAT'],None),
 ('3',8,[(7,85,145)],[(7,80,835),(8,35,835),(9,35,345)],[22,23],['3.7a'],None),
 ('4',8,[(9,85,160)],[(10,70,835),(11,35,835),(12,35,445)],[24,25,26],['3.5b','3.7a'],None),
 ('5',18,[(11,85,160)],[(13,80,835),(14,35,835),(15,35,835),(16,35,330)],list(range(27,31)),['3.7a','3.4b'],None),
 ('6',24,[(14,85,175)],[(17,70,835),(18,35,835),(19,35,835),(20,35,835),(21,35,640)],list(range(22,34)),['6.8b','6.9a'],None)],
2023:[
 ('1',4,[(2,146,182)],[(4,110,835)],list(range(22,32)),['6.4a','6.4b'],None),
 ('2(a)(i)',2,[(4,85,650)],[(5,70,305)],[],['A1_STAT'],None),
 ('2(a)(ii)',2,[(5,85,160)],[(5,310,610)],['table'],['A1_STAT'],None),
 ('2(b)',4,[(5,255,310)],[(6,80,485)],['table'],['A1_STAT'],None),
 ('3',8,[(6,85,145)],[(7,70,835),(8,35,580)],[22,23],['6.7a'],None),
 ('4',8,[(8,85,145)],[(9,70,835),(10,35,445)],[24,25],['6.7a','6.8a'],None),
 ('5',18,[(10,85,155)],[(11,80,835),(12,35,835),(13,35,835),(14,35,650)],[26,27,28],['6.9c'],None),
 ('6',24,[(14,85,175)],[(15,70,835),(16,35,835),(17,35,835),(18,35,835),(19,35,660)],list(range(22,32)),['6.8a','6.9c'],None)],
2024:[
 ('1',4,[(2,146,170),(2,450,475)],[(4,80,835)],list(range(22,33)),['3.2c','7.4b'],None),
 ('2(a)(i)',2,[(4,85,790),(5,85,145)],[(5,70,265)],[],['A1_STAT'],None),
 ('2(a)(ii)',2,[(5,215,350)],[(5,275,545)],['table'],['A1_STAT'],'2(a)(i)'),
 ('2(b)',4,[(6,85,160)],[(6,70,630)],['table'],['A1_STAT'],None),
 ('3',8,[(7,85,155)],[(7,70,835),(8,35,435)],[22,23,24],['3.7a'],None),
 ('4',8,[(9,85,155)],[(9,70,835),(10,35,670)],[25,26,27],['1.4c','1.6b'],None),
 ('5',18,[(11,85,155)],[(11,80,835),(12,35,835),(13,35,835),(14,35,835),(15,35,175)],[28,29,30],['7.2a','7.3c'],None),
 ('6',24,[(15,85,175)],[(16,70,835),(17,35,835),(18,35,835),(19,35,835),(20,35,660)],list(range(22,33)),['3.2a','7.3c'],None)]})

FILES={2019:('JUNE','que_20190614','rms_20190815'),2020:('OCTOBER','que_20201021','msc_20201217'),2021:('NOVEMBER','que_20211020','rms_20211216'),2022:('JUNE','que-20220618','rms-20220818'),2023:('JUNE','que-20230613','rms-20230817'),2024:('JUNE','que-20240611','rms-20240815')}
def run(year,qp,ms):
 series=FILES[year][0];pid=f'EDX_9GE0_{year}_{series}_03';units=U[year]
 paper=next(x for x in json.loads((ROOT/'data/papers'/f'{SID}.json').read_text()) if x['paper_id']==pid)
 if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question PDF SHA mismatch')
 if sum(u[1] for u in units)!=70:raise ValueError('paper marks mismatch')
 valid=set(json.loads((ROOT/'data/specs'/f'{SID}.json').read_text())['point_order'])
 def ident(label):
  n=int(label.split('(')[0]);return f'{pid}_Q{n:02}'+(''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label)) or '_FULL')
 assets={};records=[];qr=SourceRenderer(qp);sr=SourceRenderer(ms)
 with tempfile.TemporaryDirectory() as td,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
  def render(renderer,regs,name):
   p=Path(td)/name;renderer.render(regs,p);assets[name]=p.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
  def qregs(coords):return [{'page':p,'bbox':box(qdoc.pages[p-1],a,b)} for p,a,b in coords]
  def context(refs):
   out=[]
   for ref in refs:
    if ref=='table':
     coords={2019:[(2,460,570),(3,85,640)],2020:[(3,85,345),(3,490,700)],2021:[(3,85,725)],2022:[(4,85,640)],2023:[(4,85,545)],2024:[(4,85,790)]}[year];name='TABLE1.webp';label='Table 1 and preceding source context (unscored)'
    elif ref=='prior':coords=[(4,85,240)];name='PRIOR_II.webp';label='Earlier part (ii), unscored context'
    else:coords=[(ref,32,835)];name=f'RES{ref:02}.webp';label=f'Resource Booklet, source page {ref-(16 if year<2021 else 12 if year==2021 else 20)} (unscored)'
    regs=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b,left=32,right=622)} for p,a,b in coords]
    if name not in assets:render(qr,regs,name)
    out.append({'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':regs})
   return {'figures':out} if out else {}
  for label,marks,coords,sc,refs,tags,dep in units:
   q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_');qreg=qregs(coords)
   sreg=[{'page':p,'bbox':box(sdoc.pages[p-1],a,b,left=0,right=sdoc.pages[p-1].width)} for p,a,b in sc]
   primary=['EDX_GEOG_9GE0_'+t for t in tags]
   if not set(primary)<=valid:raise ValueError(f'Invalid point for {label}: {primary}')
   c=context(refs)
   if q==2:
    full='Q02_FULL_CONTEXT.webp';regs=qregs([coord for x in units if x[0].startswith('2(') for coord in x[2]])
    if full not in assets:render(qr,regs,full)
    c['full_question_image_url']=f'assets/edexcelgeography/{pid}/{full}'
   rec={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':SID,'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,'year':year,'series':series.title(),'component':'03','question_number':str(q),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/70)),'difficulty':'hard' if marks>=8 else 'medium','primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=8,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},'scheme_scope':'part','scheme_question_number':label,'context':c,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],'specification_scope':'historical_issue','official_codes':tags,'tag_precision':'provisional model mapping pending lead review','context_basis':'source booklet and table supplied as unscored context' if refs else 'source crop','difficulty_basis':'provisional band based on task tariff'}}
   if year==2020 and label=='2(a)(i)':rec['provenance']['scheme_tariff_note']='Paper and AO3 rubric give 2 marks; the scheme table headings say 4 in error.'
   if dep:rec['depends_on_question_ids']=[ident(dep)]
   records.append(rec)
  paper.update(question_ids=[r['question_id'] for r in records],source_question_count=6)
  print(json.dumps({'year':year,'pack':write_pack('edexcelgeography',paper,records,assets,repo=ROOT),'units':len(records),'marks':sum(u[1] for u in units),'booklet_pages':len([x for x in assets if x.startswith('RES')])}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('year',type=int,choices=U);p.add_argument('question_pdf',type=Path);p.add_argument('scheme_pdf',type=Path);a=p.parse_args();run(a.year,a.question_pdf,a.scheme_pdf)

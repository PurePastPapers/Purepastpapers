#!/usr/bin/env python3
"""Build 9GE0/03 official sample after checking split pages against Pearson's SAM."""
import json,re,sys,tempfile
from pathlib import Path
import pdfplumber,pypdfium2
from geography import box,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
from render import SourceRenderer
from packs import write_pack
root=Path(__file__).resolve().parents[2];pid='EDX_9GE0_SAMPLE_03';sid='EDX_ALEVEL_GEOG_9GE0'
qp=root/'assets/pdf/edexcel-geography'/f'{pid}_question.pdf';ms=root/'assets/pdf/edexcel-geography'/f'{pid}_scheme.pdf'
parent=Path(sys.argv[1])
paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
if sha(parent)!=paper['source_provenance']['sha256']:raise ValueError('Original SAM checksum mismatch')
# Prove every split page is the rendered original page, including booklets.
original=pypdfium2.PdfDocument(parent)
for path,start,count in [(qp,139,24),(ms,163,15)]:
 d=pypdfium2.PdfDocument(path)
 if len(d)!=count:raise ValueError('Unexpected split length')
 for i in range(count):
  a=original[start+i-1].render(scale=1).to_pil();b=d[i].render(scale=1).to_pil()
  if a.size!=b.size or a.tobytes()!=b.tobytes():raise ValueError(f'{path} page {i+1} differs from parent')
# Source page/top/bottom; scheme spans are precisely bounded before next row.
U=[('1',4,[(2,140,165),(2,390,415)],[(1,45,410)],list(range(14,25)),['6.3b','6.7a']),
 ('2(a)',4,[(3,55,650)],[(1,410,740)],[],['A1_STAT']),
 ('2(b)',4,[(4,55,105)],[(2,55,740)],['table'],['A1_STAT']),
 ('3',8,[(5,55,115),(5,615,640)],[(3,55,740),(4,55,740)],[16],['3.7a']),
 ('4',8,[(6,55,120),(6,625,650)],[(5,55,740),(6,55,740)],[20],['3.7a','7.4b']),
 ('5',18,[(7,55,105),(8,495,525)],[(7,55,740),(8,55,740),(9,55,740),(10,55,740)],[17,18,19,20],['7.4b','3.4b']),
 ('6',24,[(9,55,130)],[(11,55,740),(12,55,740),(13,55,740),(14,55,740),(15,55,740)],list(range(14,25)),['7.6a','3.4b'])]
assert sum(x[1] for x in U)==70
valid=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
def ident(label):
 n=int(label.split('(')[0]);return f'{pid}_Q{n:02}'+(''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label)) or '_FULL')
assets={};records=[];qr=SourceRenderer(qp);sr=SourceRenderer(ms)
with tempfile.TemporaryDirectory() as td,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
 def render(renderer,regions,name):
  f=Path(td)/name;renderer.render(regions,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
 def qregs(coords):return [{'page':p,'bbox':box(qdoc.pages[p-1],a,b,left=35,right=565)} for p,a,b in coords]
 def context(refs):
  out=[]
  for ref in refs:
   if ref=='table': coords=[(3,55,650)];name='TABLE1.webp';label='Table and preceding part (unscored)'
   else:coords=[(ref,35,810)];name=f'RES{ref:02}.webp';label=f'Sample Resource Booklet page {ref-12} (unscored)'
   regs=qregs(coords)
   if name not in assets:render(qr,regs,name)
   out.append({'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':regs})
  return {'figures':out} if out else {}
 for label,marks,coords,sc,refs,tags in U:
  q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_');qreg=qregs(coords)
  sreg=[{'page':p,'bbox':box(sdoc.pages[p-1],a,b,left=30,right=565)} for p,a,b in sc]
  primary=['EDX_GEOG_9GE0_'+t for t in tags]
  if not set(primary)<=valid:raise ValueError(f'Invalid tag {tags}')
  c=context(refs)
  if q==2:
   full='Q02_FULL_CONTEXT.webp';regs=qregs([coord for x in U if x[0].startswith('2(') for coord in x[2]])
   if full not in assets:render(qr,regs,full)
   c['full_question_image_url']=f'assets/edexcelgeography/{pid}/{full}'
  records.append({'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':True,'year':None,'series':'Sample','component':'03','question_number':str(q),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/70)),'difficulty':'hard' if marks>=8 else 'medium','primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=8,'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},'scheme_scope':'part','scheme_question_number':label,'context':c,'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),'parent_sam_sha256':sha(parent),'question_parent_page_offset':138,'scheme_parent_page_offset':162,'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],'specification_scope':'historical_issue','official_codes':tags,'tag_precision':'provisional model mapping pending lead review','context_basis':'sample resource booklet and table supplied as unscored context' if refs else 'source crop','difficulty_basis':'provisional band based on task tariff'}})
 paper.update(question_ids=[r['question_id'] for r in records],source_question_count=6)
 print(json.dumps({'pack':write_pack('edexcelgeography',paper,records,assets,repo=root),'units':len(records),'marks':sum(x['marks'] for x in records),'assets':len(assets),'split_pages_pixel_verified':39}))

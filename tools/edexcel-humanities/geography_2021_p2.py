#!/usr/bin/env python3
"""Build the reviewed November 2021 9GE0/02 source pack."""
import json,re,sys
from pathlib import Path
import pdfplumber
from geography import sha,box
def build_2021_p2(qp,ms):
    """Build 2022 paper 2 from explicitly reviewed part and scheme boundaries."""
    import sys,tempfile
    from collections import defaultdict
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physics'))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boards'/'common'))
    from render import SourceRenderer
    from packs import write_pack
    root=Path(__file__).resolve().parents[2];sid='EDX_ALEVEL_GEOG_9GE0';pid='EDX_9GE0_2021_NOVEMBER_02'
    paper=next(p for p in json.loads((root/'data/papers'/f'{sid}.json').read_text()) if p['paper_id']==pid)
    if sha(qp)!=paper['source_provenance']['question_sha256']:raise ValueError('Question source checksum mismatch')
    if sha(ms)!='8e57eb48f206e8ae89a14579401a263e4ae4751a2ba307c4d60f34f03e31ea37':raise ValueError('Scheme source checksum mismatch')
    # label, q page/top/bottom, marks, scheme start page/top, exact topics, figure, dependency
    U=[
 ('1(a)',2,157,212,4,4,133,['3.2a'],None,None),
 ('1(b)',3,85,140,12,5,109,['3.4a','3.4c'],None,None),
 ('2(a)(i)',5,450,556,2,8,109,['A1_GRAPH'],1,None),
 ('2(a)(ii)',5,667,710,1,8,362,['A1_GRAPH'],1,None),
 ('2(a)(iii)',6,85,140,1,8,491,['A1_GRAPH'],1,None),
 ('2(a)(iv)',6,253,294,12,8,574,['7.1b'],None,None),
 ('3(a)(i)',9,230,295,3,11,109,['4A.1c'],2,None),
 ('3(a)(ii)',10,85,164,6,11,415,['4A.2c'],2,None),
 ('3(b)',11,85,150,6,13,109,['4A.3a'],None,None),
 ('3(c)',12,85,125,20,14,109,['4A.5c','4A.11c'],None,None),
 ('4(a)(i)',16,182,260,3,16,345,['4B.2c'],3,None),
 ('4(a)(ii)',17,85,150,6,17,109,['4B.2c'],3,None),
 ('4(b)',18,85,150,6,18,112,['4B.3a'],None,None),
 ('4(c)',19,85,140,20,20,134,['4B.9a','4B.9b'],None,None),
 ('5(a)',23,230,270,4,22,218,['8A.2c'],None,None),
 ('5(b)',24,85,164,6,22,526,['8A.1a'],4,None),
 ('5(c)',25,85,140,8,23,556,['8A.8c'],None,None),
 ('5(d)',27,85,140,20,25,107,['8A.7a'],None,None),
 ('6(a)',31,182,222,4,27,122,['8B.4c'],None,None),
 ('6(b)',32,85,164,6,27,405,['8B.6a'],5,None),
 ('6(c)',33,85,125,8,28,481,['8B.12b'],None,None),
 ('6(d)',35,85,140,20,30,109,['8B.1a','8B.2a'],None,None),
    ]
    U=[(label,p,a,b,marks,sp,st-32,tags,figure,dep) for label,p,a,b,marks,sp,st,tags,figure,dep in U]
    points=set(json.loads((root/'data/specs'/f'{sid}.json').read_text())['point_order'])
    def ident(label):
      q=int(label.split('(')[0]);return f'{pid}_Q{q:02}'+''.join('_'+v.upper() for v in re.findall(r'\(([^)]+)\)',label))
    assets={};records=[];byq=defaultdict(list);qr,sr=SourceRenderer(qp),SourceRenderer(ms)
    with tempfile.TemporaryDirectory() as tmp,pdfplumber.open(qp) as qdoc,pdfplumber.open(ms) as sdoc:
      def render(renderer,regs,name):
        f=Path(tmp)/name;renderer.render(regs,f);assets[name]=f.read_bytes();return f'assets/edexcelgeography/{pid}/{name}'
      def resource(n):
        if n==1:p,top,bottom=5,85,455;label='Figure 1 (unscored)'
        else:p,top,bottom={2:42,3:43,4:44,5:45}[n],35,835;label=f'Figure {n} (unscored)'
        name=f'FIG{n}.webp';reg=[{'page':p,'bbox':box(qdoc.pages[p-1],top,bottom,left=32,right=622)}]
        if name not in assets:render(qr,reg,name)
        return {'label':label,'image_url':f'assets/edexcelgeography/{pid}/{name}','source':'question_paper','source_regions':reg}
      for i,(label,p,a,b,marks,sp,st,tags,figure,dep) in enumerate(U):
        q=int(label.split('(')[0]);qid=ident(label);name=qid.removeprefix(pid+'_')
        qreg=[{'page':p,'bbox':box(qdoc.pages[p-1],a,b)}]
        ep,et=(U[i+1][5],U[i+1][6]-13) if i+1<len(U) else (32,sdoc.pages[31].height)
        sreg=[]
        for n in range(sp,ep+1):
          pg=sdoc.pages[n-1];top=st if n==sp else pg.cropbox[1];bottom=et if n==ep else pg.cropbox[3]
          if bottom-top>3:sreg.append({'page':n,'bbox':box(pg,top,bottom,left=0,right=pg.width)})
        primary=['EDX_GEOG_9GE0_'+t for t in tags]
        if not set(primary)<=points:raise ValueError(f'Invalid spec point {label}: {primary}')
        full=f'Q{q:02}_FULL_CONTEXT.webp'
        fullregs=[{'page':r[1],'bbox':box(qdoc.pages[r[1]-1],r[2],r[3])} for r in U if int(r[0].split('(')[0])==q]
        if full not in assets:render(qr,fullregs,full)
        context={'full_question_image_url':f'assets/edexcelgeography/{pid}/{full}'}
        if figure:context['figures']=[resource(figure)]
        record={'question_id':qid,'parent_question_id':f'{pid}_Q{q:02}','paper_id':pid,'subject_id':sid,'source_type':'real_past_paper',
         'is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography','qualification_code':'9GE0','spec_code':'9GE0',
         'is_as':False,'is_official_sample':False,'year':2021,'series':'November','component':'02','question_number':str(q),'part_label':label,
         'marks':marks,'estimated_minutes':max(1,round(marks*135/105)), 'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),
         'primary_spec_points':primary,'crossover_spec_points':[],'preview_text':label,'include_in_custom_pool':True,'extended_response':marks>=12,
         'content':{'question_html':'','question_image_url':render(qr,qreg,name+'.webp'),'mark_scheme_html':'','mark_scheme_image_url':render(sr,sreg,name+'_scheme.webp')},
         'scheme_scope':'part','scheme_question_number':label,'context':context,
         'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':sha(qp),'scheme_source_sha256':sha(ms),
         'source_regions':qreg,'scheme_regions':sreg,'original_parts':[label],'original_tariff_indices':[0],'specification_scope':'historical_issue',
         'official_codes':tags,'tag_precision':'provisional model mapping pending lead review','context_basis':'whole question and referenced figures unscored',
         'difficulty_basis':'provisional band based on task tariff'}}
        if dep:record['depends_on_question_ids']=[ident(dep)]
        if q in (3,4):record['choice_group']=['3','4']
        if q in (5,6):record['choice_group']=['5','6']
        records.append(record);byq[q].append(qid)
      sums={q:sum(r['marks'] for r in records if int(r['question_number'])==q) for q in byq}
      if sums!={1:16,2:16,3:35,4:35,5:38,6:38}:raise ValueError(f'Question totals mismatch {sums}')
      paper.update(question_ids=[r['question_id'] for r in records],choice_groups=[[byq[3],byq[4]],[byq[5],byq[6]]],
                   choice_note='Answer one option in Section B and one in Section C.',source_question_count=6)
      result=write_pack('edexcelgeography',paper,records,assets,repo=root)
      print(json.dumps({'pack':result,'questions':len(records),'paper_marks':105,'printed_marks':sum(sums.values()),'question_totals':sums}))


if __name__ == '__main__':
    build_2021_p2(Path(sys.argv[1]),Path(sys.argv[2]))

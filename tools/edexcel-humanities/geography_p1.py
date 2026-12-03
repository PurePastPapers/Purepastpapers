#!/usr/bin/env python3
"""Build the source-reviewed June 2025 9GE0/01 pack.

Coordinates use the actual PDF CropBox (PyMuPDF/PDFium), not MediaBox.
Run with paths to Pearson's public question and scheme PDFs.
"""
import argparse, hashlib, json, re, sys, tempfile
from collections import defaultdict
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/physics'))
sys.path.insert(0,str(ROOT/'tools/boards/common'))
from render import SourceRenderer
from packs import write_pack
SID='EDX_ALEVEL_GEOG_9GE0'; PID='EDX_9GE0_2025_JUNE_01'
# label, marks, question CropBox regions (page,top,bottom), complete scheme
# page range, printed figure, specific official content, synopsis
UNITS=[
 ('1(a)',4,[(3,55,115),(3,230,268),(3,382,558)],(4,4),'1',['A1_STAT'],'Calculate standard deviation from earthquake magnitudes'),
 ('1(b)',12,[(4,55,110)],(5,7),None,['1.9b'],'Community preparedness and tectonic vulnerability'),
 ('2(a)',6,[(6,235,300)],(8,9),'2a',['2A.7b'],'Valley glaciers and upland landscape'),
 ('2(b)',6,[(7,55,134)],(10,11),'2b',['2A.7c'],'Geology and knock and lochan landscape'),
 ('2(c)',8,[(8,55,96)],(12,13),None,['2A.9c'],'Fluvio-glacial depositional landforms'),
 ('2(d)',20,[(10,55,110)],(14,16),None,['2A.12a','2A.10b'],'Glaciated landscape preservation and economic use'),
 ('3(a)',6,[(14,175,240)],(17,18),'3a',['2B.4b','2B.4c'],'Destructive waves and coastal erosion'),
 ('3(b)',6,[(15,55,120)],(19,20),'3b',['2B.4a','2B.5b'],'Constructive waves and coastal deposition'),
 ('3(c)',8,[(16,55,96)],(21,22),None,['2B.8b'],'Subaerial processes and coastal recession'),
 ('3(d)',20,[(18,55,110)],(23,25),None,['2B.12b'],'Coastal management and environmental priorities'),
 ('4(a)',3,[(22,150,230)],(26,26),'4',['5.1c'],'Global water budget and human use'),
 ('4(b)',6,[(23,55,96)],(27,28),None,['5.6b'],'Climate change and river discharge'),
 ('4(c)',8,[(24,55,148)],(29,30),None,['6.5c'],'Costs and benefits of unconventional fossil fuels'),
 ('4(d)',12,[(26,55,110)],(31,33),None,['5.9b'],'Sustainable approaches to future water demand'),
 ('4(e)',20,[(28,55,110)],(34,37),None,['6.9c'],'Global agreements and planetary warming'),
]
FIGURES={'1':(2,150,640),'2a':(34,65,490),'2b':(35,65,440),'3a':(36,45,440),'3b':(37,45,330),'4':(38,68,430)}
CREDITS={'2a':'Howard Litherland/Alamy Stock Photo','2b':'Vincent Lowe/Alamy Stock Photo','3a':'Simon Turner/Alamy Stock Photo','3b':'www.discoverhelston.co.uk/discover/loepool'}
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def region(doc,p,top,bottom,left=35,right=560):
    pg=doc[p-1]; r=pg.rect
    if not 0<=top<bottom<=r.height: raise ValueError('invalid region')
    return {'page':p,'bbox':[round(left/r.width,6),round(top/r.height,6),round(min(right,r.width)/r.width,6),round(bottom/r.height,6)]}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('question',type=Path);ap.add_argument('scheme',type=Path); a=ap.parse_args()
    paper=next(p for p in json.loads((ROOT/'data/papers'/f'{SID}.json').read_text()) if p['paper_id']==PID)
    if digest(a.question)!=paper['source_provenance']['question_sha256']:raise ValueError('Question paper checksum mismatch')
    inventory=json.loads((ROOT/'data/imports/edexcel-geography/inventory.json').read_text())['records']
    scheme_source=next(r for r in inventory if r.get('file_name')==a.scheme.name and r.get('availability')=='verified_public_pdf')
    if digest(a.scheme)!=scheme_source['sha256']:raise ValueError('Scheme checksum mismatch')
    tags=set(json.loads((ROOT/'data/specs'/f'{SID}.json').read_text())['point_order'])
    qdoc=fitz.open(a.question);mdoc=fitz.open(a.scheme);qr=SourceRenderer(a.question);mr=SourceRenderer(a.scheme)
    assets={};records=[];by_question=defaultdict(list)
    whole_regions=defaultdict(list)
    for label, _, coords, *_ in UNITS:
        whole_regions[int(label.split('(')[0])].extend(region(qdoc, *item) for item in coords)
    def ident(label):
        n=int(label.split('(')[0]);sub=re.findall(r'\(([^)]+)\)',label)
        return f'{PID}_Q{n:02}'+''.join('_'+s.upper() for s in sub)
    with tempfile.TemporaryDirectory() as td:
        def render(renderer,regions,name):
            path=Path(td)/name;renderer.render(regions,path);assets[name]=path.read_bytes()
            return f'assets/edexcelgeography/{PID}/{name}'
        def figure(key):
            p,top,bottom=FIGURES[key];regs=[region(qdoc,p,top,bottom)];name=f'FIG{key.upper()}.webp'
            if name not in assets:render(qr,regs,name)
            return {'label':f'Figure {key} (unscored source context)','image_url':f'assets/edexcelgeography/{PID}/{name}',
                    'source':'question_paper','source_regions':regs,'credit':CREDITS.get(key,'Pearson')}
        for label,marks,qcoords,(first,last),fig,codes,summary in UNITS:
            num=int(label.split('(')[0]); qid=ident(label); key=qid.removeprefix(PID+'_')
            qregs=[region(qdoc,*z) for z in qcoords]
            # Last page includes publisher information immediately after the
            # levels grid; preserve the complete grid and exclude the footer.
            sregs=[region(mdoc,p,65,600 if p==37 else 790,left=20,right=570) for p in range(first,last+1)]
            spec=[f'EDX_GEOG_9GE0_{x}' for x in codes]
            if not set(spec)<=tags:raise ValueError(f'Invalid specification mapping: {label} {spec}')
            whole_name=f'Q{num:02}_whole.webp'
            if whole_name not in assets:
                render(qr, whole_regions[num], whole_name)
            context={'full_question_image_url':f'assets/edexcelgeography/{PID}/{whole_name}',
                     'full_question_pdf_url':f"{paper['full_paper_pdf_url']}#page={whole_regions[num][0]['page']}"}
            if fig:
                context['figures']=[figure(fig)]
            record={'question_id':qid,'parent_question_id':f'{PID}_Q{num:02}','paper_id':PID,'subject_id':SID,
                'source_type':'real_past_paper','is_sample':False,'board':'Edexcel','level':'A-Level','subject':'Geography',
                'qualification_code':'9GE0','spec_code':'9GE0','is_as':False,'is_official_sample':False,'year':2025,'series':'June',
                'component':'01','question_number':str(num),'part_label':label,'marks':marks,'estimated_minutes':max(1,round(marks*135/105)),
                'difficulty':'hard' if marks>=12 else ('medium' if marks>=6 else 'easy'),'section':'A' if num==1 else 'B' if num in (2,3) else 'C',
                'route':'2A' if num==2 else '2B' if num==3 else None,'primary_spec_points':spec,'crossover_spec_points':[],
                'preview_text':summary,'include_in_custom_pool':True,'extended_response':marks>=12,
                'content':{'question_html':'','question_image_url':render(qr,qregs,key+'.webp'),
                           'mark_scheme_html':'','mark_scheme_image_url':render(mr,sregs,key+'_scheme.webp')},
                'scheme_scope':'part','scheme_question_number':label,'context':context,
                'provenance':{'review_status':'model_reviewed','reviewer_type':'model','question_source_sha256':digest(a.question),
                   'scheme_source_sha256':digest(a.scheme),'source_regions':qregs,'scheme_regions':sregs,
                   'original_parts':['1(a)(i)','1(a)(ii)','1(a)(iii)'] if label=='1(a)' else [label],
                   'specification_scope':'historical_issue','tag_precision':'model-mapped official specification points',
                   'official_codes':codes,'context_basis':'printed figure supplied as unscored context' if fig else 'source question crop',
                   'difficulty_basis':'provisional tariff band'}}
            if num in (2,3): record['choice_group']=['2','3']
            records.append(record);by_question[num].append(qid)
    totals={n:sum(x['marks'] for x in records if int(x['question_number'])==n) for n in by_question}
    if totals!={1:16,2:40,3:40,4:49} or totals[1]+totals[2]+totals[4]!=105:raise ValueError(f'Wrong paper/choice totals: {totals}')
    paper.update(question_ids=[x['question_id'] for x in records],choice_groups=[[by_question[2],by_question[3]]],choice_choose=[1],
                 choice_note='Answer Question 2 or Question 3 in Section B; answer all questions in Sections A and C.',source_question_count=4)
    print(json.dumps({'pack':write_pack('edexcelgeography',paper,records,assets,repo=ROOT),'units':len(records),'totals':totals,'max_marks':105,'figures':len(FIGURES)}))
if __name__=='__main__':main()

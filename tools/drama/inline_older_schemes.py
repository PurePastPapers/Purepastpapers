#!/usr/bin/env python3
"""Render verified Drama scheme pages once per PDF; assemble labelled item scopes.

Requires /tmp/drama-schemes/PAPER.pdf, the hashes in each pack, Poppler and Pillow.
Separate *_SCHEMES catalogues avoid changing the existing question/rubric assets.
"""
import base64,hashlib,html,io,json,re,subprocess,tempfile
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];SRC=Path('/tmp/drama-schemes')
grid_b={'2018_JUNE':13,'2019_JUNE':18,'2020_AUTUMN':22,'2021_AUTUMN':19,'2022_JUNE':16,'2023_JUNE':20,'2024_JUNE':16,'SAM':42,'2027_AEMS':73}
count=0
for subject in ['drama','gcsedrama']:
 for path in sorted((ROOT/'data/packs'/subject).glob('*.json')):
  pack=json.loads(path.read_text());paper=pack['papers'][0];pid=paper['paper_id']
  if paper.get('year')==2025 and paper.get('series')=='June':continue
  pdf=SRC/(pid+'.pdf'); digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
  assert all(q['provenance'].get('scheme_source_sha256')==digest for q in pack['questions']),pid
  npages=int(re.search(r'^Pages:\s*(\d+)',subprocess.check_output(['pdfinfo',str(pdf)]).decode(),re.M)[1])
  qs=pack['questions'];ranges={}
  if subject=='gcsedrama':
   starts=[int(re.search(r'#page=(\d+)',q['provenance']['scheme_source_url'])[1]) for q in qs]
   for i,q in enumerate(qs):
    start=starts[i];end=(starts[i+1]-1 if i+1<len(qs) else npages)
    if pid.endswith('_SAM_C3') and q['question_number']=='6': end=starts[i+1]  # Q6 continues where Q7 begins.
    pages=list(range(start,end+1))
    if 'AEMS_2025' in pid: pages=list(range(48,51))+pages
    ranges[q['question_id']]=pages
  else:
   key=pid.removeprefix('EDUQAS_A690QS_').removesuffix('_C3');gb=grid_b[key]
   groups={'a':[], 'b':[], 'B':[], 'C':[]}
   for q in qs:
    s=q['question_number'];m=re.fullmatch(r'(\d+)\(([ab])\)',s)
    group=m[2] if m else ('B' if s.isdigit() and int(s)<(13 if key=='2027_AEMS' else 11) else 'C')
    start=int(re.search(r'#page=(\d+)',q['provenance']['scheme_source_url'])[1]);groups[group].append((q,start))
   live=int(re.search(r'#page=(\d+)',groups['B'][0][0]['context']['mark_scheme_resources'][1]['url'])[1])
   for group,entries in groups.items():
    limit={'a':groups['b'][0][1]-2,'b':gb-1,'B':groups['C'][0][1]-1,'C':npages}[group]
    for i,(q,start) in enumerate(entries):
     end=max(start,entries[i+1][1] if i+1<len(entries) else limit)
     # Shared rubric is already displayed inline. Section B also needs the
     # common live-theatre guidance, before each individual set-text section.
     pages=list(range(start,end+1))
     if group=='B': pages=list(dict.fromkeys(list(range(live,entries[0][1]+1))+pages))
     ranges[q['question_id']]=pages
  needed=sorted({n for pages in ranges.values() for n in pages if 1<=n<=npages});assets={};catalogue=pid+'_SCHEMES'
  with tempfile.TemporaryDirectory() as td:
   for page in needed:
    stem=str(Path(td)/'page');subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-singlefile','-r','120','-gray','-png',str(pdf),stem],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    im=Image.open(stem+'.png');out=io.BytesIO();im.save(out,format='WEBP',lossless=True,method=4);b=out.getvalue();name=f'page_{page:02}.webp';assets[name]={'base64':base64.b64encode(b).decode(),'sha256':hashlib.sha256(b).hexdigest(),'width':im.width,'height':im.height}
  dest=ROOT/'data'/f'{subject}-assets'/(catalogue+'.json');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps({'paper_id':catalogue,'format':'lossless-webp-catalogue-v1','assets':assets},separators=(',',':'))+'\n')
  # Re-read before editing so concurrent changes to non-scheme fields survive.
  pack=json.loads(path.read_text())
  for q in pack['questions']:
   pages=ranges[q['question_id']];markup=['<p>Official marking-scheme pages for this route or question. Some pages are shared with neighbouring options; mark only the selected question. Use the source links for any continuation.</p>']
   for page in pages:
    if page not in needed:continue
    url=f'assets/{subject}/{catalogue}/page_{page:02}.webp';markup.append(f'<p>Official scheme, PDF page {page}</p><img data-math-image="{html.escape(url)}" alt="Official marking scheme PDF page {page}">')
   q['content']['mark_scheme_html']=''.join(markup)
   q['provenance']['inline_scheme_pages']=pages
  path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n');count+=1
  print(pid,len(needed),'pages',flush=True)
print('Completed',count,'papers')

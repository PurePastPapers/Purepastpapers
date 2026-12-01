#!/usr/bin/env python3
"""Crop OCR PE scheme rows bounded by adjacent question headings on one page.

Inputs /tmp/jpe-schemes/<paper_id>.pdf must match the recorded source digest.
Ambiguous or page-spanning rows remain linked to the official scheme.
"""
import base64,hashlib,io,json,re
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
for path in sorted((ROOT/'data/packs/jpe').glob('*.json')):
    pack=json.loads(path.read_text()); pid=pack['papers'][0]['paper_id']; raw=(Path('/tmp/jpe-schemes')/(pid+'.pdf')).read_bytes(); digest=hashlib.sha256(raw).hexdigest(); doc=fitz.open(stream=raw,filetype='pdf'); assets={}
    old_path=ROOT/'data/jpescheme-assets'/f'{pid}.json'
    old_assets=json.loads(old_path.read_text())['assets'] if old_path.exists() else {}
    for q in pack['questions']:
        if q['provenance'].get('inline_scheme_source_pages'):
            name=q['content']['mark_scheme_image_url'].split('/')[-1]
            assets[name]=old_assets[name]
    for q in pack['questions']:
        if q['content'].get('mark_scheme_image_url','').startswith('assets/jpescheme/') and not q['provenance'].get('inline_scheme_source_pages'):
            q['content'].pop('mark_scheme_image_url'); q['provenance'].pop('inline_scheme_source_page', None)
    for q,nxt in zip(pack['questions'],pack['questions'][1:]):
        assert digest==q['provenance']['scheme_source_sha256']
        if q['content'].get('mark_scheme_html') or q['provenance'].get('inline_scheme_source_pages'): continue
        a=int(q['provenance']['scheme_source_url'].split('#page=')[-1]); b=int(nxt['provenance']['scheme_source_url'].split('#page=')[-1])
        if a!=b: continue
        page=doc[a-1]; words=page.get_text('words'); num=q['question_number']; nextnum=nxt['question_number']
        def hits(n): return [y for x,y,x1,y1,t,*_ in words if t==n and x<page.rect.width*.10 and 65<y<page.rect.height-40]
        starts=hits(num); ends=hits(nextnum)
        if not starts or not ends: continue
        top=min(starts); bottom=min(ends)
        if bottom-top<25 or bottom<=max(starts): continue
        row_ends=[y1 for x,y,x1,y1,t,*_ in words if top-1 <= y < bottom-1 and t.strip()]; last=max(row_ends, default=top)
        if last > bottom+2: continue
        rect=fitz.Rect(0,max(0,top-1),page.rect.width,last+1)
        pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),clip=rect,alpha=False); im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples); out=io.BytesIO(); im.save(out,'WEBP',lossless=True,method=4); data=out.getvalue(); name=f'scheme_{int(num):02}.webp'
        assets[name]={'width':im.width,'height':im.height,'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}
        q['content']['mark_scheme_image_url']=f'assets/jpescheme/{pid}/{name}'; q['provenance']['inline_scheme_source_page']=a
    if assets:
        (ROOT/'data/jpescheme-assets'/f'{pid}.json').write_text(json.dumps({'paper_id':pid,'assets':assets},separators=(',',':'))+'\n');path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')
    print(pid,len(assets))

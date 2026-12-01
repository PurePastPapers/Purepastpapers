#!/usr/bin/env python3
"""Add unambiguous, single-page Eduqas Food scheme crops from verified PDFs.

PDFs are read from /tmp/food-schemes/<paper_id>.pdf. A page is eligible only
when one included unit claims it, it has no other part labels, and the requested
part label occurs on that page. The official source remains linked.
"""
import base64, collections, hashlib, io, json, re
from pathlib import Path
import fitz
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
for path in sorted((ROOT/'data/packs/gcsefood').glob('*.json')):
    pack = json.loads(path.read_text()); pid = pack['papers'][0]['paper_id']
    raw = (Path('/tmp/food-schemes')/(pid+'.pdf')).read_bytes()
    digest = hashlib.sha256(raw).hexdigest(); doc = fitz.open(stream=raw, filetype='pdf')
    counts = collections.Counter(n for q in pack['questions'] for n in range(q['provenance']['scheme_pdf_pages_1_based'][0], q['provenance']['scheme_pdf_pages_1_based'][1]+1))
    old_path=ROOT/'data/foodscheme-assets'/f'{pid}.json'
    old_assets=json.loads(old_path.read_text())['assets'] if old_path.exists() else {}
    assets={name: value for name, value in old_assets.items() if name.startswith('page_')}
    for q in pack['questions']:
        if q['provenance'].get('inline_scheme_source_pages'):
            name=q['content']['mark_scheme_image_url'].split('/')[-1]
            assets[name]=old_assets[name]
    for q in pack['questions']:
        assert digest == q['provenance']['scheme_source_sha256']
        start,end=q['provenance']['scheme_pdf_pages_1_based']
        if start != end or counts[start] != 1 or q['content'].get('mark_scheme_html') or q['provenance'].get('inline_scheme_source_pages'): continue
        match=re.fullmatch(r'\d+\(([a-z])\)',q['scheme_question_number'])
        if not match: continue
        page=doc[start-1]; words=page.get_text('words'); labels=set()
        for x,y,x1,y1,text,*_ in words:
            if x < page.rect.width*.19 and 65 < y < page.rect.height-60:
                m=re.fullmatch(r'\(([a-h])\)',text)
                if m: labels.add(m.group(1))
        if labels != {match.group(1)}: continue
        # Whole table width preserves marking bands, columns, diagrams and footnotes.
        rect=fitz.Rect(0,45,page.rect.width,page.rect.height-40)
        pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),clip=rect,alpha=False)
        im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples); output=io.BytesIO(); im.save(output,format='WEBP',lossless=True,method=4); data=output.getvalue()
        name='scheme_'+re.sub('[^A-Za-z0-9]','',q['scheme_question_number'])+'.webp'
        assets[name]={'width':im.width,'height':im.height,'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}
        q['content']['mark_scheme_image_url']=f'assets/foodscheme/{pid}/{name}'
        q['provenance']['inline_scheme_source_page']=start
    if assets:
        out=ROOT/'data/foodscheme-assets'/f'{pid}.json'; out.write_text(json.dumps({'paper_id':pid,'assets':assets},separators=(',',':'))+'\n')
        path.write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':'))+'\n')
    print(pid,len(assets))

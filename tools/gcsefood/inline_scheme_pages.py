#!/usr/bin/env python3
"""Embed source-page images for Food units without a narrower inline scheme.

Reuses one lossless image per PDF page. Existing question-scoped crops are
preserved; page images explicitly disclose that adjacent parts may appear.
"""
import base64,hashlib,html,io,json
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
for path in sorted((ROOT/'data/packs/gcsefood').glob('*.json')):
    pack=json.loads(path.read_text()); pid=pack['papers'][0]['paper_id']; raw=(Path('/tmp/food-schemes')/(pid+'.pdf')).read_bytes();digest=hashlib.sha256(raw).hexdigest(); doc=fitz.open(stream=raw,filetype='pdf')
    catpath=ROOT/'data/foodscheme-assets'/f'{pid}.json'; cat=json.loads(catpath.read_text()) if catpath.exists() else {'paper_id':pid,'assets':{}}; assets=cat['assets']; count=0
    for q in pack['questions']:
        assert digest==q['provenance']['scheme_source_sha256']
        if q['content'].get('mark_scheme_html') or q['content'].get('mark_scheme_image_url'):continue
        start,end=q['provenance']['scheme_pdf_pages_1_based']; assert 1<=start<=end<=len(doc)
        pieces=[f'<p>Official scheme for question {html.escape(q["scheme_question_number"])}. These pages may also show other questions or parts; mark only this unit.</p>']
        for n in range(start,end+1):
            name=f'page_{n}.webp'
            if name not in assets:
                page=doc[n-1]; pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False); im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples); buf=io.BytesIO(); im.save(buf,'WEBP',lossless=True,method=4); data=buf.getvalue(); assets[name]={'width':im.width,'height':im.height,'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}
            ref=f'assets/foodscheme/{pid}/{name}';pieces.append(f'<p>Scheme PDF page {n}</p><img data-math-image="{ref}" alt="Official marking scheme PDF page {n}" />')
        q['content']['mark_scheme_html']=''.join(pieces);q['provenance']['inline_scheme_page_images']=list(range(start,end+1));count+=1
    if count:catpath.write_text(json.dumps(cat,separators=(',',':'))+'\n');path.write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':'))+'\n')
    print(pid,count)

#!/usr/bin/env python3
"""Add remaining OCR J587 scheme crops from hash-verified PDFs in /tmp/jpe-schemes.

Question boundaries are OCR's printed question numbers. Continuation pages are
included up to the next question; final-question material stops at back matter.
"""
import base64, hashlib, io, json, re
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]

def heading(page, number):
    n=re.escape(str(number)); result=[]
    for x,y,x1,y1,t,*_ in page.get_text('words'):
        if x < page.rect.width*.15 and 40 < y < page.rect.height-35 and re.fullmatch(n+r'(?:[a-z](?:\*)?)?',t,re.I): result.append(y)
    return min(result) if result else None

def image(parts):
    ims=[]
    for p,box in parts:
        pix=p.get_pixmap(matrix=fitz.Matrix(1.4,1.4),clip=box,alpha=False,annots=False)
        ims.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
    out=Image.new('RGB',(max(i.width for i in ims),sum(i.height for i in ims)+14*(len(ims)-1)),'white')
    y=0
    for im in ims:out.paste(im,(0,y));y+=im.height+14
    buf=io.BytesIO();out.save(buf,'WEBP',lossless=True,method=4);data=buf.getvalue()
    return {'width':out.width,'height':out.height,'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode('ascii')}

for path in sorted((ROOT/'data/packs/jpe').glob('*.json')):
    pack=json.loads(path.read_text());qs=pack['questions'];pid=pack['papers'][0]['paper_id'];raw=(Path('/tmp/jpe-schemes')/(pid+'.pdf')).read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    assert all(q['provenance']['scheme_source_sha256']==digest for q in qs)
    doc=fitz.open(stream=raw,filetype='pdf'); ap=ROOT/'data/jpescheme-assets'/f'{pid}.json';assets=json.loads(ap.read_text());added=0
    for idx,q in enumerate(qs):
        if q['content'].get('mark_scheme_html') or q['content'].get('mark_scheme_image_url'):continue
        first=int(q['provenance']['scheme_source_url'].split('#page=')[-1]);start=heading(doc[first-1],q['question_number'])
        if start is None:print('SKIP no start',pid,q['question_number']);continue
        if idx+1<len(qs):
            nq=qs[idx+1];last=int(nq['provenance']['scheme_source_url'].split('#page=')[-1]);end=heading(doc[last-1],nq['question_number'])
            if end is None:print('SKIP no next',pid,q['question_number']);continue
        else:
            last=first
            while last < len(doc):
                text=' '.join(doc[last].get_text().split())
                if not text or re.fullmatch(r'J587/0[12] Mark Scheme \S+ \S+ \d+', text, re.I) or re.search(r'^(?:Need to get in touch|Oxford Cambridge and RSA Examinations|OCR \(Oxford Cambridge)|Assessment Objectives \(AO\) grid|J587/0[12] Mark Scheme \S+ \S+ \d+ (?:Assessment Objectives \(AO\) grid|BLANK PAGE)',text,re.I):break
                last+=1
            end=doc[last-1].rect.height-28
        parts=[]
        for pnum in range(first,last+1):
            p=doc[pnum-1];top=max(40,start-2) if pnum==first else 40;bottom=min(p.rect.height-28,end-2) if pnum==last and idx+1<len(qs) else p.rect.height-28
            if bottom-top>12:parts.append((p,fitz.Rect(0,top,p.rect.width,bottom)))
        if not parts:print('SKIP empty',pid,q['question_number']);continue
        name=f'scheme_{int(q["question_number"]):02}.webp';assets['assets'][name]=image(parts)
        q['content']['mark_scheme_image_url']=f'assets/jpescheme/{pid}/{name}'
        q['provenance']['inline_scheme_source_pages']=[p.number+1 for p,_ in parts]
        added+=1
    ap.write_text(json.dumps(assets,separators=(',',':'))+'\n');path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n');print(pid,added,flush=True)

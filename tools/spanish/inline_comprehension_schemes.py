"""Render verified Pearson 1SP1 listening and reading mark schemes.

Run with directory of 2F, 2H, 3F and 3H PDFs; existing prompt assets required.
"""
import base64, hashlib, io, json, re, sys
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CONFIG = {
 '2F': ('20ed3477dcfe8e2534a975ecb9aeed1e2211e6e8874134fe1d5196f9230ba0bb', 31, 33, 12, [34,35]),
 '2H': ('d6cce95a4aaf26889b7c589dabfe9b77081f27aa6f76653c316ab9ac901d85dd', 27, 30, 10, [31,32]),
 '3F': ('ef282d4f188a0d78b444354e87183202d123be872f28ff7ec2aba77861cd6279', 19, 22, 10, [22,23]),
 '3H': ('4d57c2f206e029361647972b83944e2ce08ef971813e421f0fc66c8f41ff6f31', 23, 26, 9, [26,27]),
}

def render(pieces):
    images=[]
    for page, rect in pieces:
        pix=page.get_pixmap(matrix=fitz.Matrix(1.8,1.8),clip=rect,alpha=False,annots=False)
        images.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
    img=Image.new('RGB',(max(p.width for p in images),sum(p.height for p in images)+14*(len(images)-1)),'white')
    y=0
    for p in images:
        img.paste(p,(0,y)); y+=p.height+14
    buf=io.BytesIO();img.save(buf,'WEBP',lossless=True,method=4);data=buf.getvalue()
    return {'width':img.width,'height':img.height,'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}

for code,(digest,first,last,final,finalpages) in CONFIG.items():
    source=Path(sys.argv[1])/(code+'.pdf')
    if hashlib.sha256(source.read_bytes()).hexdigest()!=digest: raise ValueError('Unexpected source '+str(source))
    paper='EDX_1SP1_SAMPLE_1_'+code
    ap=ROOT/'data/gcsespanish-assets'/(paper+'.json'); pp=ROOT/'data/packs/spanish'/(paper+'.json')
    assets=json.loads(ap.read_text());pack=json.loads(pp.read_text())
    with fitz.open(source) as doc:
        pieces={n:[] for n in range(1,final)}
        for pageno in range(first,last+1):
            page=doc[pageno-1]; words=page.get_text('words')
            headers=[w[1] for w in words if w[4]=='Question' and w[0]<150 and w[1]>130] if pageno==first else [w[1] for w in words if w[4]=='Question' and w[0]<150]
            top=min(headers)-3
            rows=[]
            for x0,y0,x1,y1,text,*_ in words:
                match=re.fullmatch(r'(\d{1,2})(?:\([a-ziv]+\))*',text)
                if match and 60<x0<140 and top<y0<790 and 1<=int(match.group(1))<=final:
                    rows.append((y0,int(match.group(1))))
            rows.sort()
            for n in range(1,final):
                ys=[y for y,num in rows if num==n]
                if not ys:continue
                start=max(top,min(ys)-28)
                following=[y for y,num in rows if y>max(ys) and num!=n]
                stop=min(following)-28 if following else 790
                pieces[n].append((page,fitz.Rect(40,start,560,stop)))
        for n in range(1,final):
            if not pieces[n]:raise ValueError(f'Missing question {code} {n}')
        final_pieces=[]
        for i,p in enumerate(finalpages):
            page=doc[p-1]
            if code.startswith('3') and i==0:
                hits=page.search_for('SECTION B: TRANSLATION')
                if not hits: raise ValueError('Missing translation header '+code)
                rect=fitz.Rect(40,hits[0].y0-8,560,790)
            else: rect=fitz.Rect(40,60,560,790)
            final_pieces.append((page,rect))
        pieces[final]=final_pieces
        for q in pack['questions']:
            n=int(q['question_number']); name=f'Q{n}_scheme.webp'
            assets['assets'][name]=render(pieces[n]);q['content']['mark_scheme_image_url']=f'assets/gcsespanish/{paper}/{name}'
            q['provenance']['inline_scheme_pdf_pages']=list(dict.fromkeys(page.number+1 for page,_ in pieces[n]))
    ap.write_text(json.dumps(assets,separators=(',',':'))+'\n');pp.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')
    print(code,len(pack['questions']),flush=True)

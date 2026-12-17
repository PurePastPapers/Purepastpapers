"""Detect marks above the first table border in published History schemes."""
from base64 import b64decode
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from math import ceil
from pathlib import Path
import json
import subprocess
import sys
import pypdfium2 as pdfium
from PIL import Image
from draw import PIN, file_hash, save_json
from ledger import sample


def scan(work, output):
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==PIN
    manifest=sample()
    flags, sources, counts = [], {}, defaultdict(Counter)
    for pack in sorted(Path('data/packs/history').glob('EDX_9HI0_*.json')):
        pid=pack.stem
        path=work/'sources'/(pid+'-mark_scheme.pdf')
        source=file_hash(path)
        sources[pid]=source
        assets=json.loads((Path('data/history-assets')/pack.name).read_bytes())['assets']
        pdf=pdfium.PdfDocument(path)
        for q in json.loads(pack.read_bytes())['questions']:
            pv=q['provenance']
            key=q['question_id']
            assert source==pv['scheme_source_sha256'], key
            item=assets[Path(q['content']['mark_scheme_image_url']).name]
            raw=b64decode(item['base64'])
            assert sha256(raw).hexdigest()==item['sha256']
            image=Image.open(BytesIO(raw)).convert('L')
            height=0
            first=len(pv['scheme_levels_regions'])
            for i,region in enumerate(pv['scheme_regions']):
                size=ceil(pdf[region['page']-1].get_height()*1.6)
                top,bottom=[round(region['bbox'][index]*size) for index in (1,3)]
                if i==first:
                    start=height
                height+=bottom-top+12
            assert height-12==image.height,(key,height-12,image.height)
            scope='sampled' if key in manifest else 'outside'
            stats=counts[scope]
            stats['checked']+=1
            ink=[sum(image.crop((0,y,image.width,y+1)).histogram()[:128]) for y in range(start,start+18)]
            border=next((n for n,x in enumerate(ink) if x>.65*image.width),None)
            if border is None:
                stats['noClearBorder']+=1
            elif not any(ink[:border]):
                stats['noDarkPixelsAboveBorder']+=1
            else:
                # Straight table rules can legitimately cross the crop boundary.
                def columns(y):
                    line=image.crop((0,y,image.width,y+1)).tobytes()
                    return {x for x,pixel in enumerate(line) if pixel<128}
                above=set().union(*(columns(y) for y in range(start,start+border)))
                below=columns(start+border+2) & columns(start+border+3)
                extra=sorted(above-below)
                if not extra:
                    stats['verticalRulesOnly']+=1
                    continue
                stats['flagged']+=1
                flags.append(dict(question_id=key,scope=scope,asset=item['sha256'],page=pv['scheme_regions'][first]['page'],
                                  start=start,border=border,ink=ink[:border+1],extraColumns=len(extra)))
        pdf.close()
    save_json(output,dict(baseline=PIN,scope='Automated image check only. Dark pixels before a border require source inspection. No pass credit.',counts=counts,sources=sources,flags=flags))
    print(len(sources),dict(counts))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    scan(Path(sys.argv[1]),Path(sys.argv[2]))

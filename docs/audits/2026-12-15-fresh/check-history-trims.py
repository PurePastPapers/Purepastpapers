"""Recheck the History edits against the pin and the publisher PDFs."""
import argparse
from base64 import b64decode
from collections import defaultdict, Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
from ledger import DOC, data, sample
from draw import PIN, file_hash

sys.path.insert(0, str(Path('tools/history').resolve()))
from schemes import indicative_borders, scheme_regions


def pinned(path):
    return json.loads(subprocess.check_output(['git','show',PIN+':'+str(path)]))


def decode(record, expected):
    raw=b64decode(record['base64'])
    assert expected==record['sha256']==sha256(raw).hexdigest()
    assert raw[12:16]==b'VP8L'
    return Image.open(BytesIO(raw)).convert('RGB')


def verify_source(path, units, flags, updated):
    import fitz
    import pypdfium2 as pdfium
    source=file_hash(path)
    layout=fitz.open(path)
    pdf=pdfium.PdfDocument(path)
    for unit in units:
        key=unit['question_id']
        pv=unit['provenance']
        assert pv['scheme_source_sha256']==source
        region=pv['scheme_indicative_regions'][0]
        page=region['page']-1
        y=region['bbox'][1]*layout[page].rect.height
        words=layout[page].get_text('words')
        header=' '.join(w[4] for w in words if y-22<w[1]<y-2 and w[0]<250)
        body=' '.join(w[4] for w in words if y-2<w[1]<y+15 and w[0]<120)
        assert header=='Question Indicative content' and body.startswith(str(unit['question_number'])), key
        im=pdf[page].render(scale=1.6).to_pil().convert('L')
        x,top,x2,_=[round(v*n) for v,n in zip(region['bbox'],im.size*2)]
        above=top-flags[key]['border']
        ink=[sum(im.crop((x,n,x2,n+1)).histogram()[:128]) for n in range(above,top+1)]
        assert all(count<(x2-x)*.65 for count in ink[:-1]) and ink[-1]>(x2-x)*.65, key
    layout.close()
    pdf.close()
    # Exercise the production extractor against the same official source.
    wanted={str(q['question_number']):q['section'][-1] for q in units}
    regions=scheme_regions(path,wanted)
    for q in units:
        item=regions[str(q['question_number'])]['indicative'][0]
        expected=updated[q['question_id']]
        assert item['page']==expected['page']
        assert abs(item['bbox'][1]-expected['bbox'][1])<1e-7, q['question_id']


def check(sources):
    manifest=sample()
    flags={x['question_id']:x for x in data('history-edges.json')['flags']}
    rows=data('history-trims.json')
    assert len(rows)==len(flags)==66
    grouped=defaultdict(dict)
    for row in rows:
        key=row['question_id']
        assert (key in manifest)==(row['scope']=='sampled')
        grouped[key.rsplit('_Q',1)[0]][key]=row
    rules=indicative_borders()
    assert len(rules)==len(grouped)==17 and sum(map(len,rules.values()))==len(rows)
    pixels=0
    for paper,changes in grouped.items():
        pack=Path('data/packs/history')/(paper+'.json')
        assets=Path('data/history-assets')/(paper+'.json')
        original=pinned(pack)
        new=json.loads(pack.read_bytes())
        before=pinned(assets)
        after=json.loads(assets.read_bytes())
        units=[]
        updated={}
        for unit in original['questions']:
            key=unit['question_id']
            if key not in changes:
                continue
            units.append(unit)
            row=changes[key]
            flag=flags[key]
            prov=unit['provenance']
            index=len(prov['scheme_levels_regions'])
            rule=rules[prov['scheme_source_sha256']][str(unit['question_number'])]
            revised=next(q for q in new['questions'] if q['question_id']==key)
            new_region=revised['provenance']['scheme_indicative_regions'][0]
            assert rule['page']==new_region['page']==row['source_page']==flag['page']
            for region in (prov['scheme_indicative_regions'][0],prov['scheme_regions'][index]):
                assert region['bbox'][1]<new_region['bbox'][1]
                region['bbox'][1]=new_region['bbox'][1]
            updated[key]=new_region
            name=Path(unit['content']['mark_scheme_image_url']).name
            old=decode(before['assets'][name],row['before'])
            result=decode(after['assets'][name],row['after'])
            start=flag['start']
            delta=row['removed_rows']
            assert delta==flag['border'] and 0<delta<=7 and flag['extraColumns']>0
            assert result.size==(old.width,old.height-delta)
            assert result.tobytes()==(old.crop((0,0,old.width,start)).tobytes()+
                                      old.crop((0,start+delta,old.width,old.height)).tobytes())
            pixels+=result.width*result.height
            before['assets'][name]=after['assets'][name]
        assert set(updated)==set(changes) and before==after and original==new, paper
        if sources:
            verify_source(sources/(paper+'-mark_scheme.pdf'),units,flags,updated)
        print(paper,len(changes),flush=True)
    print('Retained RGB pixels',pixels,'IDs by scope',dict(Counter(row['scope'] for row in rows)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path)
    if not __debug__:
        parser.error('Enable assertions')
    check(parser.parse_args().sources)

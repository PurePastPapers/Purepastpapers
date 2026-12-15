"""Recheck each Biology boundary, every retained RGB pixel and the published IDs."""
from argparse import ArgumentParser
from base64 import b64decode
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
from draw import PIN, file_hash
from ledger import data, sample


def original(path):
    return json.loads(subprocess.check_output(['git','show',PIN+':'+str(path)]))


def pixels(asset, expected):
    raw=b64decode(asset['base64'])
    assert asset['sha256']==expected==sha256(raw).hexdigest()
    assert raw[12:16]==b'VP8L'
    return Image.open(BytesIO(raw)).convert('RGB')


def compare(sources=None):
    recorded=data('biology-trims.json')
    manifest=sample()
    headings={(r['paper'],str(r['number'])):r for r in data('biology-headings.json')['schemes'] if not r['part']}
    indexed=defaultdict(dict)
    for r in recorded['schemes']:
        assert r['number'] not in indexed[r['paper']]
        indexed[r['paper']][r['number']]=r
    assert len(recorded['schemes'])==recorded['images']==273
    counts=Counter()
    kept=0
    if sources:
        sys.path.insert(0,str(Path('tools/biology').resolve()))
        from schemes import scheme_regions
    for paper, changes in indexed.items():
        counts['packs']+=1
        pp=Path('data/packs/biology')/(paper+'.json')
        aa=Path('data/biology-assets')/(paper+'.json')
        old=original(pp)
        current=json.loads(pp.read_bytes())
        before=original(aa)['assets']
        after=json.loads(aa.read_bytes())['assets']
        groups=defaultdict(list)
        for q in old['questions']:
            groups[str(q['question_number'])].append(q)
        updated={q['question_id']:q for q in current['questions']}
        assert list(updated)==[q['question_id'] for q in old['questions']]
        if sources:
            pdf=sources/(paper+'-mark_scheme.pdf')
            assert {q['provenance']['scheme_source_sha256'] for q in old['questions']}=={file_hash(pdf)}
            imported=scheme_regions(pdf,len(groups))
        for n, row in changes.items():
            asset=f'Q{int(n):02}_scheme.webp'
            img=pixels(before[asset],row['prior'])
            head=headings.get((paper,n))
            if head:
                assert row['after']==head['prior']
                revised=pixels(after[asset],head['after'])
                new=revised.crop((0,head['added'],revised.width,revised.height))
            else:
                new=pixels(after[asset],row['after'])
            assert new.size==(img.width,row['top'])
            assert new.height+12 < img.height
            assert img.crop((0,0,*new.size)).tobytes()==new.tobytes(), (paper,n)
            assert img.crop((0,new.height,img.width,new.height+12)).getextrema()==((255,255),)*3
            kept+=new.height*new.width
            next_region=groups[str(int(n)+1)][0]['provenance']['scheme_regions'][0]
            assert next_region['page']==row['excluded_page']
            direct=[]
            for q in groups[n]:
                key=q['question_id']
                revised=updated[key]
                scope='sampled' if key in manifest else 'outside'
                counts[scope]+=1
                if q['scheme_scope']=='full_question':
                    direct.append(key)
                    counts['direct_'+scope]+=1
                    ref=q['content']['mark_scheme_image_url']
                else:
                    ref=q['context']['full_scheme_image_url']
                assert ref==f'assets/biology/{paper}/{asset}'
                assert revised['question_number']==n and q['marks']==revised['marks']
                regions=q['provenance']['scheme_regions']
                assert regions[-1]['page']==row['excluded_page']
                assert regions[-2]['page']<row['excluded_page']
                if head:
                    assert regions[0]['bbox'][1]==head['start']
                    regions[0]['bbox'][1]=head['top']
                assert regions[:-1]==revised['provenance']['scheme_regions']
                if sources:
                    assert imported[n]==regions[:-1], (paper,n)
            assert direct==row['direct']
    assert counts==recorded['counts']
    print('Matched',dict(counts),'and',kept,'retained pixels')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,help='Also replay the importer from the 43 official mark schemes.')
    if not __debug__:
        parser.error('Python assertions must be enabled')
    compare(parser.parse_args().sources)

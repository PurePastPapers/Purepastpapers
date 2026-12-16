"""Check the exact retained pixels, scope and tariffs of the out-of-sample scheme trims."""
import base64
import hashlib
import io
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageChops
from ledger import DOC, PIN, data, sample


def before(path):
    return json.loads(subprocess.check_output(['git', 'show', PIN+':'+str(path)]))


def asset_image(entry, digest):
    buf = base64.b64decode(entry['base64'], validate=True)
    assert entry['sha256'] == digest == hashlib.sha256(buf).hexdigest()
    return Image.open(io.BytesIO(buf)).convert('RGB')


def check(row, overrides):
    key, paper, asset = row['question_id'], row['paper_id'], row['asset']
    location = Path('data/packs/maths')/(paper+'.json')
    pack = before(location)
    question = next(q for q in pack['questions'] if q['question_id']==key)
    assert question['marks']==row['tariff'] and question['scheme_scope']=='part'
    assert question['content']['mark_scheme_image_url'].endswith('/'+asset)
    pv = question['provenance']
    assert pv['scheme_source_sha256']==row['sha256']==overrides[key]['scheme_source_sha256']
    assert pv['part_scheme_regions'].pop()['page']==row['page']
    assert pv['part_scheme_regions']==overrides[key]['scheme_regions']
    pv.update(part_display_review=overrides[key]['review'],part_display_review_source=overrides[key]['source_sha256'])
    assert pack==json.loads(location.read_bytes())
    location = Path('data/maths-assets')/(paper+'.json')
    prior, current = before(location), json.loads(location.read_bytes())
    old = asset_image(prior['assets'].pop(asset),row['oldSha256'])
    new = asset_image(current['assets'].pop(asset),row['newSha256'])
    assert prior==current
    assert old.width==new.width and old.height==row['initialHeight']>row['retainedHeight']==new.height
    assert ImageChops.difference(old.crop((0,0,*new.size)),new).getbbox() is None
    tail = old.crop((0,new.height,old.width,old.height))
    bbox = ImageChops.invert(tail).getbbox()
    assert bbox and bbox[1]>.9*tail.height and bbox[3]-bbox[1]<=60


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    manifest = sample()
    corrections = data('scheme-footers.json')
    flagged = {r['question_id'] for r in data('statistics-patterns.json')['flags']
               if r['scope']=='outside' and r['pattern']=='sparseSchemeTail'}
    overrides = json.loads(Path('data/imports/maths/part-display-overrides.json').read_bytes())
    assert len(corrections)==len({r['paper_id'] for r in corrections})==11
    for row in corrections:
        assert row['scope']=='outside' and row['question_id'] not in manifest
        flagged.remove(row['question_id'])
        check(row, overrides)
    assert flagged=={'EDX_9MA0_2020_OCTOBER_02_Q07_U03'}
    print('Verified eleven scheme trims. The worked examples on October 2020 paper 2 remain unchanged.')

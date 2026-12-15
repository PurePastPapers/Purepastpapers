"""Triage similar context gaps and long scheme tails across all eligible Edexcel AS/A-level Maths IDs."""
from collections import Counter, defaultdict
from pathlib import Path
import base64
import hashlib
import io
import json
import sys
import subprocess

from PIL import Image
from draw import PIN, INVENTORY, file_hash, save_json
from ledger import sample


def regions(q):
    pv = q['provenance']
    return pv.get('context_regions_refined', pv.get('context_regions', []))


def missing(previous, later):
    # A large graphic may be relevant only to the first part. These are leads.
    for region in regions(previous):
        _, y, _, bottom = region['bbox']
        if bottom-y < .17:
            continue
        for other in regions(later):
            _, y2, _, bottom2 = other['bbox']
            overlap = min(bottom,bottom2)-max(y,y2)
            if other['page']==region['page'] and overlap>.8*(bottom-y):
                break
        else:
            return region


def check(inventory, out):
    if file_hash(inventory)!=INVENTORY or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()!=PIN:
        raise ValueError('Run in the pinned checkout using the pinned inventory')
    drawn = sample()
    eligible = {r['question_id'] for r in map(json.loads,inventory.open()) if r['subject_id']=='EDX_ALEVEL_MATH_9MA0'}
    counts = defaultdict(Counter)
    flags, found = [], set()
    for path in sorted(Path('data/packs/maths').glob('*.json')):
        last = {}
        assets = None
        for q in json.loads(path.read_text())['questions']:
            key = q['question_id']
            if key not in eligible:
                continue
            assert key not in found
            found.add(key)
            scope = 'sampled' if key in drawn else 'outside'
            tally = counts[scope]
            tally['eligible'] += 1
            parent = q['parent_question_id']
            prev = last.get(parent)
            last[parent] = q
            def flag(kind, **values):
                flags.append(dict(question_id=key,scope=scope,pattern=kind,**values))
                tally[kind] += 1
            if prev and not q.get('depends_on_question_ids'):
                tally['followingUnits'] += 1
                gap = missing(prev, q)
                if gap:
                    flag('largeContextOmitted',previous=prev['question_id'],region=gap)
            pv = q['provenance']
            rows = pv.get('part_scheme_regions') or []
            if rows:
                tally['partSchemes'] += 1
            if len(rows)>1 and rows[-1]['page']>rows[-2]['page']:
                tally['multiPageTails'] += 1
                if assets is None:
                    assets = json.loads((Path('data/maths-assets')/path.name).read_text())['assets']
                asset = assets[q['content']['mark_scheme_image_url'].split('/')[-1]]
                data = base64.b64decode(asset['base64'],validate=True)
                assert hashlib.sha256(data).hexdigest()==asset['sha256']
                with Image.open(io.BytesIO(data)) as im:
                    grey = im.convert('L')
                    ink = grey.crop((0,grey.height//2,grey.width,grey.height)).histogram()
                    dark = sum(ink[:160])/sum(ink)
                    if dark < .006:
                        flag('sparseSchemeTail',lastPage=rows[-1]['page'],lowerHalfDarkFraction=round(dark,6))
    assert found==eligible
    save_json(out,dict(baseline=PIN,scope='Automated triage only. The two patterns overlap. No review credit.',
                       counts=counts,flags=flags))
    print(dict(counts))


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))

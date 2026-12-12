"""Apply reviewed display-only row omissions to Biology A lossless source crops.

The input is an asset-specific review ledger. Old hashes must match, and every
retained pixel is verified after lossless encoding. Preserve the unedited source
region, paper and scheme records so the precise PDF origin can be reproduced.
"""
import argparse
import base64
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image


def read(path):
    return json.loads(path.read_text())


def write(path, value, *, compact=False):
    formatted = (json.dumps(value, ensure_ascii=False, separators=(',', ':')) if compact
                 else json.dumps(value, ensure_ascii=False, indent=2))
    path.write_text(formatted + '\n')


def recut(asset, change):
    original = base64.b64decode(asset['base64'], validate=True)
    if asset['sha256'] != change['before'] or sha256(original).hexdigest() != change['before']:
        raise ValueError(f'{change["asset"]}: wrong original asset revision')
    with Image.open(BytesIO(original)) as decoded:
        image = decoded.convert('RGB')
    if list(image.size) != change['size']:
        raise ValueError(f'{change["asset"]}: wrong original crop dimensions')
    pixels = np.asarray(image)
    keep = np.ones(image.height, dtype=bool)
    last = 0
    for band in change['bands']:
        top, bottom = band['remove_rows']
        if not last <= top < bottom <= image.height:
            raise ValueError(f'{change["asset"]}: overlapping or out-of-bounds row omission')
        keep[top:bottom] = False
        last = bottom
    remaining = pixels[keep]
    with BytesIO() as output:
        Image.fromarray(remaining).save(output, format='WEBP', lossless=True, method=4)
        crop = output.getvalue()
    with Image.open(BytesIO(crop)) as result:
        if not np.array_equal(remaining, np.asarray(result.convert('RGB'))):
            raise ValueError(f'{change["asset"]}: retained pixels differ')
    return {**asset, 'sha256': sha256(crop).hexdigest(), 'base64': base64.b64encode(crop).decode('ascii')}


def apply(repo, plan):
    touched = []
    for paper, changes in plan['papers'].items():
        if not re.fullmatch(r'EDX_[89]BN0_[A-Z0-9_]+', paper):
            raise ValueError(f'Unexpected paper: {paper}')
        bundle_path = repo / 'data' / 'biology-assets' / f'{paper}.json'
        pack_path = repo / 'data' / 'packs' / 'biology' / f'{paper}.json'
        bundle, pack = read(bundle_path), read(pack_path)
        if [p['paper_id'] for p in pack['papers']] != [paper]:
            raise ValueError(f'{paper}: pack identity mismatch')
        units = {q['question_id']: q for q in pack['questions']}
        provenance = defaultdict(list)
        for change in changes:
            name = change['asset']
            if re.search(r'(?:scheme|ARTICLE|errat)', name, re.I) or not re.fullmatch(r'[A-Za-z0-9_-]+\.webp', name):
                raise ValueError(f'{paper}/{name}: protected asset path')
            bundle['assets'][name] = recut(bundle['assets'][name], change)
            change['after'] = bundle['assets'][name]['sha256']
            for question_id, role in change['references']:
                question = units[question_id]
                if role == 'whole':
                    continue  # Full-question disclosures are not part of the saved scored prompt.
                if not any(f'/{paper}/{name}' in json.dumps(q) for q in (question.get('content'), question.get('context'))):
                    raise ValueError(f'{question_id}: source asset reference changed')
                provenance[question_id].append({'asset': name, 'original_sha256': change['before'],
                                                'removed_rows': [band['remove_rows'] for band in change['bands']]})
        for question_id, display_changes in provenance.items():
            units[question_id]['provenance']['display_response_space_omissions'] = display_changes
        write(bundle_path, bundle, compact=True)
        if provenance:
            write(pack_path, pack)
        touched.extend(provenance)
    return sorted(touched)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plan', type=Path)
    cli.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    args = cli.parse_args()
    plan = read(args.plan)
    plan['snapshot_question_ids'] = apply(args.repo, plan)
    write(args.plan, plan)

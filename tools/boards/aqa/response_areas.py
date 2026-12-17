"""Replay source-checked AQA science answer areas.

python -m tools.boards.aqa.response_areas DIR [--write]
DIR contains SHA-256-named official papers. The same corrections run at the
end of the four importers while the original PDF is open. Never infer that
everything between two tariffs belongs to the first question. In particular
a list can be followed by new setup on the same page.

bottom = [PDF page, old lower edge, new lower edge].
field = [PDF page, previous lower edge, field top, field bottom]. Keep the
printed answer label and unit without duplicating a long block of ruled
paper immediately above the input area.
cut = [PDF page, old upper edge, old lower edge, retained upper edge or null]
for response content incorrectly carried into a subsequent introduction.
The source figure in a later part can still be necessary even if its bounds
overlap part of a restored prompt. Only named transfers are removed.
"""
import argparse
import base64
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json

REVIEW = json.loads(Path(__file__).with_name('response-areas.json').read_bytes())


def extend(uid, update, original):
    regions = deepcopy(original)
    if 'field' in update:
        page, old, start, end = update['field']
        if (regions[-1]['page'] == page and regions[-1]['bbox'][1::2] == [start, end]
                and len(regions) > 1):
            regions.pop()
        last = regions[-1]
        if (last['page'] != page or last['bbox'][3] not in (old, update.get('archiveBottom', old))
                or not last['bbox'][3] < start < end <= 1):
            raise ValueError(f'{uid}: changed response field')
        left, _, right, _ = last['bbox']
        regions.append({'page': page, 'bbox': [left, start, right, end]})
        return regions
    page, old, new = update['bottom']
    last = regions[-1]
    if (last['page'] != page or last['bbox'][3] not in (old, new, update.get('archiveBottom', old))
            or not last['bbox'][1] < old < new <= 1):
        raise ValueError(f'{uid}: changed prompt bounds')
    if 'archiveTop' in update:
        top, retained = update['archiveTop']
        if last['bbox'][1] not in (top, retained) or not 0 <= retained < old:
            raise ValueError(f'{uid}: changed prompt start')
        last['bbox'][1] = retained
    last['bbox'][3] = new
    return regions


def reviewed_context(uid, update, original, already=False):
    # The archive extractor can return different edges to the other
    # importers or to a pack with an earlier, hand-reviewed diagram.
    # Only reconcile the exact extraction from this edition.
    archive = update.get('archiveContext')
    if archive and original == archive['before']:
        return deepcopy(archive['after'])
    regions = deepcopy(original)
    for page, old, end, new in update['cut']:
        matches = [r for r in regions if r['page'] == page and r['bbox'][1::2] == [old, end]]
        if not matches and already:
            continue
        if len(matches) != 1:
            raise ValueError(f'{uid}: shared material changed')
        if new is None:
            regions.remove(matches[0])
        elif old < new < end:
            matches[0]['bbox'][1] = new
        else:
            raise ValueError(f'{uid}: invalid retained bounds')
    if 'archiveBlank' in update:
        # Four ruled answer lines from the preceding part. Only the
        # fresh archive parser includes these in the next introduction.
        regions = [r for r in regions if
                   [r['page'], *r['bbox'][1::2]] != update['archiveBlank']]
    # The archive parser can drop an earlier diagram when a list of
    # options follows. Retain the exact source-backed shared material.
    for index, region in update.get('retain', []):
        if region not in regions:
            regions.insert(index, region)
    return regions


def extend_archive_prompts(pid, digest, units):
    """Give the independent marking evidence checker the same prompt geometry."""
    review = REVIEW.get(pid)
    if not review or digest != review['qp']:
        return
    for unit in units:
        key = 'Q' + unit['label'].replace('.', '_')
        update = review['units'].get(key, {})
        if ('bottom' in update or 'field' in update) and unit['marks'] == update['marks']:
            unit['regions'] = extend(pid + '_' + key, update, unit['regions'])
        if 'cut' in update and unit['marks'] == update['marks']:
            unit['context_regions'] = reviewed_context(pid + '_' + key, update, unit['context_regions'])


def apply(pid, questions, assets, doc):
    review = REVIEW.get(pid)
    if not review:
        return
    by_id = {q['question_id']: q for q in questions}
    prefix = 'assets/' + review['bank'] + '/' + pid + '/'
    for key, update in review['units'].items():
        uid = pid + '_' + key
        q = by_id[uid]
        prov = q['provenance']
        if (q['marks'], prov['question_source_sha256'], q['paper_id']) != (update['marks'], review['qp'], pid):
            raise ValueError(f'{uid}: changed tariff or source')
        if 'bottom' in update or 'field' in update:
            regions = extend(uid, update, prov['source_regions'])
            prov['source_regions'] = regions
            url = q['content']['question_image_url']
            if not url.startswith(prefix):
                raise ValueError(f'{uid}: wrong image folder')
            assets[url[len(prefix):]] = render(doc, regions)
        if 'cut' in update:
            regions = reviewed_context(uid, update, prov['context_regions'],
                                       prov.get('response_context_reviewed') == review['qp'])
            prov['context_regions'] = regions
            prov['response_context_reviewed'] = review['qp']
            if regions:
                digest = sha256(json.dumps(regions).encode()).hexdigest()[:16]
                name = 'CTX_' + digest + '.webp'
                if name not in assets:
                    assets[name] = render(doc, regions)
                q['context']['stem_image_url'] = prefix + name
            else:
                q['context'].pop('stem_image_url', None)


def replay(sources, write=False):
    for pid, review in REVIEW.items():
        bank = review['bank']
        path = ROOT / 'data/packs' / bank / (pid + '.json')
        atlas = ROOT / 'data' / (bank + '-assets') / (pid + '.json')
        pack = json.loads(path.read_bytes())
        previous = deepcopy(pack)
        original = {q.get('context', {}).get('stem_image_url') for q in pack['questions']}
        source = sources / (review['qp'] + '.pdf')
        if sha256(source.read_bytes()).hexdigest() != review['qp']:
            raise ValueError(f'{pid}: wrong paper')
        assets = {}
        with fitz.open(source) as doc:
            apply(pid, pack['questions'], assets, doc)
        stored = json.loads(atlas.read_bytes())
        new = deepcopy(stored['assets'])
        for name, data in assets.items():
            # A CTX filename identifies its complete region sequence on this
            # paper. Reuse a stem already referenced by an unchanged sibling.
            if name.startswith('CTX_') and name in new:
                if sha256(base64.b64decode(new[name]['base64'])).hexdigest() != new[name]['sha256']:
                    raise ValueError(f'{pid}: corrupt shared stem {name}')
                continue
            new[name] = {'sha256': sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
        # Drop an old shared stem only once its final reference has moved.
        active = json.dumps(pack)
        for url in original:
            if url and url not in active and Path(url).name.startswith('CTX_'):
                new.pop(Path(url).name, None)
        changed = new != stored['assets'] or previous != pack
        if changed:
            if not write:
                raise ValueError(f'{pid}: stale answer areas')
            stored['assets'] = new
            write_json(atlas, stored, compact=True)
            write_json(path, pack)
        print(pid, len(review['units']), 'updated' if changed else 'verified', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    replay(args.sources, args.write)

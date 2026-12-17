"""Replay the row starts and optional tariffs for the reviewed Pearson booklets."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from tools.boards.common import reviewed_regions
from tools.boards.common.packs import ROOT

ROWS = json.loads(Path(__file__).with_name('pearson-rows.json').read_bytes())
SPLIT = 'EDX_1GB0_2018_JUNE_02'


def verified_asset(table, name):
    entry = table[name]
    raw = b64decode(entry['base64'], validate=True)
    if sha256(raw).hexdigest() != entry['sha256']:
        raise ValueError(f'unverified asset {name}')
    return raw


def restore_split(previous, questions, assets, table):
    """Do not replace the reviewed map, its three subparts or the historic 4-mark ID."""
    uid = SPLIT + '_Q02A'
    expected = [uid + suffix for suffix in ('_I', '_II', '_III', '')]
    parts = [previous[k] for k in expected]
    if [p['marks'] for p in parts] != [1, 1, 2, 4] or not parts[-1].get('historical_only'):
        raise ValueError(f'{uid}: reviewed split changed')
    idx = next(i for i, q in enumerate(questions) if q['question_id'] == uid)
    for name in table:
        if name.startswith('Q02A_'):
            assets[name] = verified_asset(table, name)
    questions[idx:idx + 1] = parts[:-1]
    questions.append(parts[-1])


def apply(paper, questions, assets, qp, ms, render):
    pid = paper['paper_id']
    review = ROWS.get(pid)
    if not review:
        return
    by_id = {q['question_id']: q for q in questions}
    # The printed "choose two" and "either/or" tariffs must not be
    # added together. In 1GB0 June 2018 Q7, population data in brackets
    # are not marks. Never apply these limits to a changed layout.
    for key, (before, after) in review.get('tariffs', {}).items():
        q = by_id[pid + '_' + key]
        if q['marks'] != before:
            raise ValueError(f'{pid} {key}: raw tariff changed')
        q['marks'] = after
        q['estimated_minutes'] = max(1, round(after * paper['duration_minutes'] / paper['total_marks']))
        q['difficulty'] = 'medium' if after <= 8 else 'hard'
    reviewed_regions.apply(ROWS, pid, questions, assets, qp, ms, render)

    # Previous source-checked prompts and topic assignments are independent
    # of scheme layout. Keep these only for an identical publisher pair.
    bank = review['bank']
    path = ROOT / 'data/packs' / bank / (pid + '.json')
    if not path.exists():
        if pid == SPLIT:
            raise ValueError(f'{pid}: need the published map split for a stable rebuild')
        return
    previous = {q['question_id']: q for q in json.loads(path.read_bytes())['questions']}
    catalogue = ROOT / 'data' / (bank + '-assets') / (pid + '.json')
    table = json.loads(catalogue.read_bytes())['assets']
    if any(reviewed_regions.source_hashes(q) != (review['qp'], review['ms']) for q in previous.values()):
        raise ValueError(f'{pid}: published source changed')
    for uid, q in by_id.items():
        old = previous.get(uid)
        if not old or (pid == SPLIT and old.get('historical_only')):
            continue
        if q['marks'] != old['marks']:
            raise ValueError(f'{uid}: published limit changed')
        for field in ('primary_spec_points', 'crossover_spec_points', 'preview_text', 'difficulty', 'estimated_minutes'):
            q[field] = old[field]
        for field in ('tag_confidence', 'tag_review', 'tag_basis'):
            if field in old['provenance']:
                q['provenance'][field] = old['provenance'][field]
        # Historic prompt bytes have been palette-compacted since first
        # import. A fresh encoder pass invalidates saved crop fingerprints.
        # Explicit figure repairs run afterwards and take precedence.
        q['provenance']['source_regions'] = old['provenance']['source_regions']
        for section, field in (('content', 'question_image_url'), ('context', 'stem_image_url')):
            url = old[section].get(field)
            if url and q[section].get(field) == url:
                name = Path(url).name
                assets[name] = verified_asset(table, name)
    if pid == SPLIT:
        restore_split(previous, questions, assets, table)

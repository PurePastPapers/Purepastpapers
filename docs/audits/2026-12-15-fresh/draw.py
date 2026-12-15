"""Reproduce the NEW stratified draw from the frozen 2261aef5 catalogue.

Requires Python 3.10+. Writes to a new directory only. No previous sample IDs,
findings, review costs or evidence availability enter the selection.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import json
import sys

PIN = '2261aef5153f4a1741d1eac4a62526f9ad67f8d1'
INDEX = 'fd253c5b42f8a0c56cc23ba9ffd8e89a31ff231a5305a524744f5af4d1013e9d'
INVENTORY = '47a0633f07a347f16de56d5685b7ca93372306c595585d8211125bba6fd3320f'
SEED = 'PPP-stratified-fresh-2026-12-15-v1'
SIZE = 11400
STRATA = 'subject_id subject board level qualification component tier format mark_band'.split()
COLUMNS = ('question_id parent_question_id card_id paper_id question_number part_label marks '
           'year series official_sample').split() + STRATA


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def priority(label, *parts):
    message = json.dumps([SEED, label, *parts], ensure_ascii=False, separators=(',', ':'))
    return int.from_bytes(hashlib.sha256(message.encode('utf8')).digest(), 'big')


def save_csv(path, fields, rows):
    with path.open('x', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def draw(source, output):
    meta = json.loads((source / 'summary.json').read_bytes())
    inventory = source / 'inventory.jsonl'
    if (meta['sha'], meta['packIndex'], file_hash(inventory)) != (PIN, INDEX, INVENTORY):
        raise ValueError('Wrong revision, pack index or eligible inventory')
    rows = [json.loads(line) for line in inventory.open(encoding='utf8')]
    n = len(rows)
    if n != 118523 or len({r['question_id'] for r in rows}) != n:
        raise ValueError('Invalid eligible IDs')
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in STRATA)].append(row)
    # Minimum one seat per populated cell. Allocate the remaining seats by
    # largest deficit from the exact proportional quota, breaking ties by hash.
    budgets = {key: max(1, len(group) * SIZE // n) for key, group in groups.items()}
    deficit = SIZE - sum(budgets.values())
    rank = sorted((k for k in groups if budgets[k] < len(groups[k])),
                  key=lambda k: (budgets[k] * n - len(groups[k]) * SIZE, priority('seat', k), k))
    if not 0 <= deficit <= len(rank):
        raise ValueError('Frozen allocation infeasible')
    for key in rank[:deficit]:
        budgets[key] += 1
    selected, strata = [], []
    for number, key in enumerate(sorted(groups), 1):
        # Randomly order paper blocks and printed questions, then take a circular
        # interval. The shared start fraction across mark bands favours reusing
        # papers. Each ID in a cell has the same first-order inclusion probability.
        group = sorted(groups[key], key=lambda r: (
            priority('paper', r['paper_id']), r['paper_id'],
            priority('parent', r['parent_question_id'] or r['question_id']),
            r['question_id']))
        size = budgets[key]
        start = (priority('start', key[:-1]) * len(group)) >> 256
        code = f'S{number:04d}'
        strata.append(dict(stratum=code, **dict(zip(STRATA, key)), population=len(group),
                           drawn=size, circular_start=start))
        for i in range(size):
            r = group[(start + i) % len(group)]
            selected.append(dict(stratum=code, **{k: r.get(k) for k in COLUMNS}))
    selected.sort(key=lambda r: (r['subject_id'], r['paper_id'], r['question_id']))
    if len(selected) != SIZE or len({r['question_id'] for r in selected}) != SIZE:
        raise ValueError('Wrong sample cardinality')
    output.mkdir(parents=True, exist_ok=False)
    manifest = output / 'manifest.csv'
    save_csv(manifest, ['stratum', *COLUMNS], selected)
    save_csv(output / 'strata.csv', list(strata[0]), strata)
    def counts(items, field):
        return dict(sorted(Counter(str(r[field]) for r in items).items()))
    dimensions = [*STRATA, 'paper_id', 'series', 'year', 'official_sample']
    save_json(output / 'counts.json', {k: counts(selected, k) for k in dimensions})
    save_json(output / 'draw.json', dict(
        label='NEW DRAW, 15 December 2026. Supersedes the earlier sample request.',
        seed=SEED, repository='PurePastPapers/Purepastpapers', catalogueCommit=PIN,
        inventorySha256=INVENTORY, packIndexSha256=INDEX, eligible=n, drawn=len(selected),
        distinctPapers=len(counts(selected, 'paper_id')), eligibleBanks=len(counts(rows, 'subject_id')),
        sampledBanks=len(counts(selected, 'subject_id')), strata=len(groups),
        distinctPrintedQuestions=len({r['parent_question_id'] or r['question_id'] for r in selected}),
        stratifyBy=STRATA, manifestSha256=file_hash(manifest),
        strataSha256=file_hash(output/'strata.csv'), countsSha256=file_hash(output/'counts.json')))
    print((output / 'draw.json').read_text())


if __name__ == '__main__':
    draw(Path(sys.argv[1]), Path(sys.argv[2]))

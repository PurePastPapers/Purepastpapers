"""Summarise structural checks over the expanded Geography and Maths banks.

Run from the repository root. JSON output gives coverage and candidates for source review.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

BANKS = ('ocrgcsegeoga', 'ocrgcsegeogb', 'eqgeoga', 'eqgeogb', 'maths', 'fmaths', 'edxigfpm')
CROP = re.compile(r'^assets/([a-z]+)/([A-Z0-9_]+)/([A-Za-z0-9_-]+\.webp)$')


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def scan(bank):
    counts, defects, overlaps, inserts = Counter(), [], [], []
    assets = {}
    for file in sorted(Path('data/packs', bank).glob('*.json')):
        pack = json.loads(file.read_bytes())
        questions = pack['questions']
        order = {q['question_id']: i for i, q in enumerate(questions)}
        paper = next(p for p in pack['papers'] if p['paper_id'] == file.stem)
        counts['papers'] += 1
        counts['ids'] += len(questions)
        regions = defaultdict(set)
        for q in questions:
            key = q['question_id']
            provenance = q.get('provenance', {})
            context = q.get('context', {})
            for source in strings([q['content'], context]):
                hit = CROP.fullmatch(source)
                if not hit:
                    continue
                owner, pid, name = hit.groups()
                if (owner, pid) not in assets:
                    path = Path('data', owner + '-assets', pid + '.json')
                    assets[owner, pid] = set(json.loads(path.read_bytes())['assets']) if path.is_file() else set()
                counts['cropReferences'] += 1
                if name not in assets[owner, pid]:
                    defects.append([key, 'missing-crop', source])
            for previous in q.get('depends_on_question_ids') or []:
                counts['dependencyEdges'] += 1
                if previous not in order or order[previous] >= order[key]:
                    defects.append([key, 'missing-or-later-dependency', previous])
            boxes = provenance.get('source_regions') or []
            counts['questionRegions'] += len(boxes)
            for region in boxes:
                x, y, right, bottom = region['bbox']
                if x >= right or y >= bottom or min(x, y) < 0 or region['page'] < 1:
                    defects.append([key, 'invalid-source-region', region])
            for region in provenance.get('part_scheme_regions') or []:
                _, top, _, bottom = region['bbox']
                parent = q.get('parent_question_id') or q['question_number']
                regions[parent, region['page']].add((round(top, 6), round(bottom, 6), key))
            for res in paper.get('assessment_resources') or []:
                if res.get('kind') == 'insert' and not any(
                    link.get('url', '').split('#')[0] == res['url'].split('#')[0]
                    for link in context.get('official_resources') or []
                ):
                    inserts.append([key, res['url']])
        for (parent, page), rows in sorted(regions.items()):
            ordered = sorted(rows)
            for left, middle, right in zip(ordered, ordered[1:], ordered[2:]):
                if left[2] == right[2] != middle[2] and middle[1] - middle[0] <= .1:
                    overlaps.append([parent, page, left[2], middle[2]])
    return dict(counts=counts, structuralErrors=defects, interleavedSchemeCandidates=overlaps,
                paperOnlyInsertReferences=inserts)


print(json.dumps({bank: scan(bank) for bank in BANKS}, indent=2, sort_keys=True))

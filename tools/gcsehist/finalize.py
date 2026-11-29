#!/usr/bin/env python3
"""Check built OCR GCSE History J411 packs, package their crops as lossless catalogues,
record exact coverage and identities, and list them in the live pack index.

Rights: on 29 November 2026 the owner asked for all OCR subjects' questions to be built from
the papers on the site, which covers republishing OCR's J411 papers and mark schemes
(OCR rights are confirmed per subject). --no-activate verifies and records coverage only.
Published identities are immutable: a changed mark meaning needs a new question id.
"""
import argparse
import base64
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SLUG = 'gcsehist'


def read(path):
    return json.loads(path.read_text())


def write(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text((json.dumps(value, separators=(',', ':')) if compact else json.dumps(value, ensure_ascii=False, indent=2)) + '\n')


def package(pack_path, pid):
    names = sorted(set(re.findall(rf'assets/{SLUG}/{pid}/([A-Za-z0-9_]+\.webp)', pack_path.read_text())))
    assets = {}
    for name in names:
        data = (REPO / 'assets' / SLUG / pid / name).read_bytes()
        assert len(data) > 200, (pid, name)
        assets[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
    write(REPO / f'data/{SLUG}-assets' / f'{pid}.json', {'format': 'lossless-webp-catalogue-v1', 'paper_id': pid, 'assets': assets}, compact=True)
    return len(assets)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--no-activate', dest='activate', action='store_false')
    a = p.parse_args()
    research = a.research.resolve()
    target = REPO / 'data/imports' / SLUG
    registry_path = target / 'identities.json'
    previous = read(registry_path)['units'] if registry_path.exists() else {}
    inventory = read(target / 'inventory/j411-inventory.json')
    identities, packs, queue, excluded = {}, [], [], []
    groups, difficulty, points = defaultdict(Counter), Counter(), Counter()
    for paper in inventory['papers']:
        pid = paper['paper_id']
        pack_path = REPO / 'data/packs' / SLUG / f'{pid}.json'
        cand_path, review_path = research / 'candidates' / f'{pid}.json', research / 'reviews' / f'{pid}.json'
        if not (pack_path.exists() and review_path.exists() and cand_path.exists()):
            queue.append({'paper_id': pid, 'reason': 'awaiting model review' if cand_path.exists() else 'awaiting extraction'})
            continue
        cand, review, pack = read(cand_path), read(review_path), read(pack_path)
        assert review['source_sha256'] == cand['source_sha256'] == paper['documents']['question_paper']['sha256'], pid
        assert cand['total_marks'] == paper['max_marks'] and not cand['exceptions'], pid
        [runtime] = pack['papers']
        removed = [q for q in cand['questions'] if q.get('copyright_removed_content')]
        published = {u.get('part_label') or u['question_number']: u for u in pack['questions']}
        assert set(published) == {q['label'] for q in cand['questions']} - {q['label'] for q in removed}, pid
        for q in removed:
            excluded.append({'paper_id': pid, 'question_number': q['label'], 'marks': q['marks'],
                             'reason': 'interpretation or source removed for copyright in the public paper'})
        key = f"J411/{paper['component']} · {'Official samples' if paper['is_sample'] else 'Exams'}"
        g = groups[key]
        g.update(booklets=1, source_questions=len({q['number'] for q in cand['questions']}), printed_units=len(cand['questions']),
                 scored_units=len(pack['questions']), excluded_units=len(removed), marks_available=paper['max_marks'],
                 examiner_reports=int('examiner_report' in paper['documents']))
        for q in cand['questions']:
            unit = published.get(q['label'])
            if not unit:
                continue
            assert unit['marks'] == q['marks'], unit['question_id']
            identity = {'parent_question_id': unit['parent_question_id'], 'source_sha256': cand['source_sha256'],
                        'original_parts': [q['label']], 'marks': unit['marks']}
            qid = unit['question_id']
            assert qid not in identities and (qid not in previous or previous[qid] == identity), f'Identity changed: {qid}'
            identities[qid] = identity
            difficulty[unit['difficulty']] += 1
            for s in unit['primary_spec_points']:
                points[s] += 1
        write(target / 'reviews' / f'{pid}.json', review)
        if a.activate:
            g.update(image_assets=package(pack_path, pid))
            packs.append({'file': f'{SLUG}/{pid}.json', 'subject_id': runtime['subject_id']})
    assert previous.keys() <= identities.keys(), 'Published J411 identities removed'
    if a.activate:
        index_path = REPO / 'data/packs/index.json'
        other = [x for x in read(index_path)['packs'] if not x['file'].startswith(f'{SLUG}/')]
        write(index_path, {'packs': other + sorted(packs, key=lambda x: x['file'])})
    spec = read(REPO / 'data/specs/OCR_GCSE_HIST_J411.json')
    codes = [pt['id'] for s in spec['sections'] for t in s['topics'] for pt in t['points']]
    write(registry_path, {'format': 'gcsehist-assessment-identity-v1', 'units': identities})
    coverage = {'checked_at': '2026-11-29', 'reviewer_type': 'model', 'subject_id': 'OCR_GCSE_HIST_J411',
                'status': ('complete' if a.activate else 'verified_not_published') if not queue else 'partial',
                'published': bool(a.activate),
                'groups': {k: dict(v) for k, v in sorted(groups.items())}, 'totals': dict(sum(groups.values(), Counter())),
                'difficulty': dict(difficulty),
                'units_per_point': {c: points.get(c, 0) for c in codes},
                'points_without_questions': [c for c in codes if not points.get(c)],
                'excluded_copyright_removed': excluded,
                'queued_public_booklets': queue, 'not_publicly_available': inventory.get('unavailable', []),
                'scope': 'Route: Crime and Punishment + The Norman Conquest (J411/14), History Around Us (J411/21), Viking Expansion + '
                         'Living under Nazi Rule (J411/33); November 2021 and June 2022 as separate components 41, 52, 61, 71, 83. '
                         'Other J411 options are not imported.',
                'source_question_count_basis': 'One scored unit per printed tariff; lettered parts are separate units; '
                                               'SPaG marks are added to the question they follow.'}
    write(target / 'coverage.json', coverage)
    print(json.dumps({k: coverage[k] for k in ('status', 'totals', 'difficulty', 'points_without_questions')}, indent=1),
          len(queue), 'queued', len(excluded), 'excluded')


if __name__ == '__main__':
    main()

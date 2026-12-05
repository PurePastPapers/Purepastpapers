#!/usr/bin/env python3
"""Verify built AQA GCSE Business 8132 packs, record coverage and identities, and (with
--activate) package their crops as lazy lossless catalogues and list them in the live pack index.

Usage: finalize.py --research DIR [--activate]
Published identities are immutable: a changed mark meaning needs a new question id.
Rights: the owner confirmed AQA publication rights on 16 November 2026 (recorded board-wide, as for AQA
GCSE Geography 8035), and asked for this AQA GCSE Business 8132 import on 5 December 2026.
"""
import argparse
import base64
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reviews import NOT_IMPORTED  # noqa: E402


def read(path):
    return json.loads(path.read_text())


def write(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text((json.dumps(value, separators=(',', ':')) if compact else json.dumps(value, ensure_ascii=False, indent=2)) + '\n')


def package(pack_path, pid):
    names = sorted(set(re.findall(r'assets/aqabus/' + pid + r'/([A-Za-z0-9_]+\.webp)', pack_path.read_text())))
    assets = {}
    for name in names:
        data = (REPO / 'assets/aqabus' / pid / name).read_bytes()
        assert len(data) > 200, (pid, name)
        assets[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
    write(REPO / 'data/aqabus-assets' / f'{pid}.json', {'format': 'lossless-webp-catalogue-v1', 'paper_id': pid, 'assets': assets}, compact=True)
    return len(assets)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--research', type=Path, required=True)
    ap.add_argument('--activate', action='store_true')
    a = ap.parse_args()
    research = a.research.resolve()
    target = REPO / 'data/imports/aqabus'
    registry_path = target / 'identities.json'
    previous = read(registry_path)['units'] if registry_path.exists() else {}
    identities, packs, queue, excluded = {}, [], [], []
    groups, difficulty, sections = defaultdict(Counter), Counter(), Counter()
    inv = read(target / 'inventory' / '8132-inventory.json')
    not_public = inv.get('not_public', [])
    for paper in inv['papers']:
        pid = paper['paper_id']
        if pid in NOT_IMPORTED:
            continue
        pack_path = REPO / 'data/packs/aqabus' / f'{pid}.json'
        cand_path, review_path = research / 'candidates' / f'{pid}.json', research / 'reviews' / f'{pid}.json'
        if not (pack_path.exists() and review_path.exists() and cand_path.exists()):
            queue.append({'paper_id': pid, 'reason': 'awaiting model review' if cand_path.exists() else 'awaiting extraction'})
            continue
        cand, review, pack = read(cand_path), read(review_path), read(pack_path)
        assert review['source_sha256'] == cand['source_sha256'] == paper['documents']['question_paper']['sha256'], pid
        assert cand['total_marks'] == paper['max_marks'] and not cand['exceptions'], pid
        [runtime] = pack['papers']
        ex = runtime.get('excluded_questions', [])
        published = {u.get('part_label') or u['question_number']: u for u in pack['questions']}
        assert set(published) | {e['question_number'] for e in ex} == {u['label'] for u in cand['units']}, pid
        assert sum(u['marks'] for u in pack['questions']) + sum(e['marks'] for e in ex) == cand['printed_tariff_sum'], pid
        for e in ex:
            excluded.append({'paper_id': pid, **e})
        key = f"GCSE 8132 · {'Official samples' if paper['is_sample'] else 'Exams'} · Paper {paper['assessment_paper']}"
        g = groups[key]
        g.update(booklets=1, source_questions=len(cand['question_totals']), printed_parts=len(cand['units']),
                 scored_units=len(pack['questions']), excluded_parts=len(ex),
                 marks_available=paper['max_marks'], printed_tariff_marks=cand['printed_tariff_sum'],
                 published_marks=sum(u['marks'] for u in pack['questions']),
                 spag_marks_included=sum(u.get('spag_marks', 0) for u in pack['questions']),
                 with_examiner_report=int(bool(runtime.get('examiner_report_url'))))
        for u in pack['questions']:
            qid = u['question_id']
            ident = {'parent_question_id': u['parent_question_id'], 'source_sha256': u['provenance']['question_source_sha256'],
                     'original_parts': u['provenance']['original_parts'], 'marks': u['marks']}
            assert qid not in identities and (qid not in previous or previous[qid] == ident), f'Identity changed: {qid}'
            assert u['provenance']['reviewer_type'] == 'model'
            identities[qid] = ident
            difficulty[u['difficulty']] += 1
            for s in u['primary_spec_points']:
                sections[s] += 1
        write(target / 'reviews' / f'{pid}.json', review)
        if a.activate:
            g.update(image_assets=package(pack_path, pid))
            packs.append({'file': f'aqabus/{pid}.json', 'subject_id': runtime['subject_id']})
    assert previous.keys() <= identities.keys(), 'Published GCSE Business identities removed'
    if a.activate:
        index_path = REPO / 'data/packs/index.json'
        other = [x for x in read(index_path)['packs'] if not x['file'].startswith('aqabus/')]
        write(index_path, {'packs': other + sorted(packs, key=lambda x: x['file'])})
    spec = read(REPO / 'data/specs/AQA_GCSE_BUS_8132.json')
    ids = [p['id'] for sec in spec['sections'] for t in sec['topics'] for p in t['points']]
    write(registry_path, {'format': 'aqabus-assessment-identity-v1', 'units': identities})
    coverage = {'checked_at': '2026-12-05', 'reviewer_type': 'model', 'subject_id': 'AQA_GCSE_BUS_8132',
                'status': ('complete' if a.activate else 'built_not_published') if not queue else 'partial',
                'published': bool(a.activate),
                'rights_basis': 'AQA publication rights confirmed by the owner on 16 November 2026 (board-wide); the owner asked for this AQA GCSE Business 8132 import on 5 December 2026.',
                'groups': {k: dict(v) for k, v in sorted(groups.items())}, 'totals': dict(sum(groups.values(), Counter())),
                'difficulty': dict(difficulty),
                'units_per_leaf': {i: sections.get(i, 0) for i in ids},
                'leaves_without_primary_units': [i for i in ids if not sections.get(i)],
                'excluded_copyright_removed': excluded, 'not_on_aqa_public_pages': 'June 2018 and June 2019 (listed in the site catalogue) and June 2026 are not on AQA public assessment-resources pages, so they are not imported.', 'queued_public_booklets': queue, 'not_publicly_available': not_public,
                'not_imported': [{'paper_id': k, 'reason': v} for k, v in NOT_IMPORTED.items()],
                'not_used': 'June 2026 papers are not yet listed by AQA. Modified (MQP) papers repeat the same questions and are not used. Secure or teacher-only routes were not used.',
                'source_question_count_basis': 'One scored unit per printed AQA part (e.g. 01.2). Case studies (Item A/C) are shared stems; later case items (Item B, D, E) are attached to every later part of their question as unscored context. No optional questions.'}
    write(target / 'coverage.json', coverage)
    print(json.dumps({k: coverage[k] for k in ('status', 'totals', 'difficulty', 'leaves_without_primary_units')}, indent=1),
          len(queue), 'queued', len(excluded), 'excluded')


if __name__ == '__main__':
    main()

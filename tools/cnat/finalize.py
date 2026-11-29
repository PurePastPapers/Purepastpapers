#!/usr/bin/env python3
"""Verify built OCR Cambridge Nationals Sport packs (Sport Studies R184, Sport Science R180), record
coverage and identities, and (with --activate) package their crops as lossless catalogues
and list them in the live pack index.

Usage: finalize.py --research DIR [--activate]
Published identities are immutable: a changed mark meaning needs a new question id.
The owner asked on 29 November 2026 for all OCR subjects' questions to be added, which is
taken as covering republication of these OCR papers and mark schemes.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets'))
from package_catalogue import package_catalogue

REPO = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


SLUGS = {'OCR_GCSE_SPORT_J829': 'cnatsportst', 'OCR_GCSE_SPORT_J828': 'cnatsportsci'}


def package(pack_path, slug, pid):
    return package_catalogue(REPO, pack_path, slug, pid, minimum_local_bytes=200)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--research', type=Path, required=True)
    ap.add_argument('--activate', action='store_true')
    a = ap.parse_args()
    research = a.research.resolve()
    target = REPO / 'data/imports/cnat'
    registry_path = target / 'identities.json'
    previous = read(registry_path)['units'] if registry_path.exists() else {}
    identities, packs, queue, excluded, parent_scope = {}, [], [], [], []
    groups, difficulty, years = defaultdict(Counter), Counter(), Counter()
    not_public = []
    inv = read(target / 'inventory.json')
    not_public += inv.get('not_public', [])
    sections = {s: Counter() for s in SLUGS}
    if True:
        for paper in inv['papers']:
            pid, slug = paper['paper_id'], SLUGS[paper['subject_id']]
            pack_path = REPO / 'data/packs' / slug / f'{pid}.json'
            cand_path, review_path = research / 'candidates' / f'{pid}.json', research / 'reviews' / f'{pid}.json'
            if not (pack_path.exists() and review_path.exists() and cand_path.exists()):
                queue.append({'paper_id': pid, 'reason': 'awaiting model review' if cand_path.exists() else 'awaiting extraction'})
                continue
            cand, review, pack = read(cand_path), read(review_path), read(pack_path)
            assert review['source_sha256'] == cand['source_sha256'] == paper['documents']['question_paper']['sha256'], pid
            assert cand['total_marks'] == paper['max_marks'] and not cand['exceptions'], pid
            [runtime] = pack['papers']
            ex = runtime.get('excluded_questions', [])
            published = {u['question_number'] + u.get('part_label', ''): u for u in pack['questions']}
            assert all(u['question_number'] + u.get('part_label', '') == u['scheme_question_number'] for u in pack['questions']), pid
            assert set(published) | {e['question_number'] for e in ex} == {u['label'] for u in cand['units']}, pid
            assert sum(u['marks'] for u in pack['questions']) + sum(e['marks'] for e in ex) == cand['total_marks'] == paper['max_marks'], pid
            for e in ex:
                excluded.append({'paper_id': pid, **e})
            key = f"{'Sport Studies' if slug == 'cnatsportst' else 'Sport Science'} · {paper['unit']}: {paper['unit_title']}"
            g = groups[key]
            g.update(booklets=1, source_questions=len({u['question'] for u in cand['units']}), printed_parts=len(cand['units']),
                     scored_units=len(pack['questions']), excluded_parts=len(ex),
                     marks_available=paper['max_marks'], printed_tariff_marks=cand['total_marks'],
                     published_marks=sum(u['marks'] for u in pack['questions']),
                     with_examiner_report=int(bool(runtime.get('examiner_report_url'))))
            for u in pack['questions']:
                qid = u['question_id']
                if u['scheme_scope'] == 'parent_part':
                    parent_scope.append({'paper_id': pid, 'unit': u['scheme_question_number'], 'scheme_part': u.get('scheme_part')})
                ident = {'parent_question_id': u['parent_question_id'], 'source_sha256': u['provenance']['question_source_sha256'],
                         'original_parts': u['provenance']['original_parts'], 'marks': u['marks']}
                assert qid not in identities and (qid not in previous or previous[qid] == ident), f'Identity changed: {qid}'
                assert u['provenance']['reviewer_type'] == 'model'
                identities[qid] = ident
                difficulty[u['difficulty']] += 1
                years[u['introduced_year']] += 1
                for s in u['primary_spec_points']:
                    sections[paper['subject_id']][s] += 1
            write(target / 'reviews' / f'{pid}.json', review)
            if a.activate:
                g.update(image_assets=package(pack_path, slug, pid))
                packs.append({'file': f'{slug}/{pid}.json', 'subject_id': runtime['subject_id']})
    assert previous.keys() <= identities.keys(), 'Published identities removed'
    if a.activate:
        index_path = REPO / 'data/packs/index.json'
        other = [x for x in read(index_path)['packs'] if x['file'].split('/')[0] not in SLUGS.values()]
        write(index_path, {'packs': other + sorted(packs, key=lambda x: x['file'])})
    write(registry_path, {'format': 'cnat-assessment-identity-v1', 'units': identities})
    per_leaf, without = {}, []
    for subject_id in SLUGS:
        spec = read(REPO / 'data/specs' / f'{subject_id}.json')
        ids = [p['id'] for sec in spec['sections'] for t in sec['topics'] for p in t['points']]
        per_leaf[subject_id] = {i: sections[subject_id].get(i, 0) for i in ids}
        without += [i for i in ids if not sections[subject_id].get(i)]
    coverage = {'checked_at': '2026-11-29', 'reviewer_type': 'model', 'subject_ids': list(SLUGS),
                'status': ('complete' if a.activate else 'built_not_activated') if not queue else 'partial',
                'published': bool(a.activate),
                'rights_basis': 'Owner asked on 29 November 2026 for all OCR subjects\' questions to be added (OCR Cambridge Nationals papers, mark schemes and sample assessment material, public OCR assessment pages only).',
                'groups': {k: dict(v) for k, v in sorted(groups.items())}, 'totals': dict(sum(groups.values(), Counter())),
                'difficulty': dict(difficulty), 'units_per_leaf': per_leaf,
                'leaves_without_primary_units': without,
                'excluded_copyright_removed': excluded, 'queued_public_booklets': queue, 'not_publicly_available': not_public,
                'not_used': inv.get('not_used', []),
                'parent_scope_schemes': parent_scope,
                'source_question_count_basis': 'One scored unit per printed OCR tariff [n] (lowest labelled part, e.g. 1(a)(i)); a part printed with two tariffs is one unit. No optional questions.'}
    write(target / 'coverage.json', coverage)
    print(json.dumps({k: coverage[k] for k in ('status', 'totals', 'difficulty', 'leaves_without_primary_units')}, indent=1),
          len(queue), 'queued', len(excluded), 'excluded')


if __name__ == '__main__':
    main()

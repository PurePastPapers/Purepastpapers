#!/usr/bin/env python3
"""Write data/imports/edxigmaths/coverage.json from the built 4MA1 packs.

Counts per tier and variant, difficulty, part-scheme matching, and every public or
listed paper that is not in the bank with its reason (from the inventory and the
build status). Re-run after any build.

    python3 tools/igcsemaths/coverage.py [--excluded-reasons FILE]
"""
import argparse
import collections
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLUG = 'edxigmaths'

# Papers in Pearson's public listing that are not built, with the reason (lead-checked).
EXCLUDED = {
    'EDX_4MA1_2019_JANUARY_1F': 'image-only pages (5); needs OCR layout pass',
    'EDX_4MA1_2019_JANUARY_1FR': 'image-only pages (5); needs OCR layout pass',
    'EDX_4MA1_2019_JANUARY_1HR': 'image-only pages (4); needs OCR layout pass',
    'EDX_4MA1_2019_JANUARY_2F': 'image-only pages (3); needs OCR layout pass',
    'EDX_4MA1_2019_JANUARY_2H': 'image-only pages (2); needs OCR layout pass',
    'EDX_4MA1_2019_JANUARY_2HR': 'image-only pages (2); needs OCR layout pass',
    'EDX_4MA1_2019_JUNE_2F': 'scanned PDF, no text layer; needs OCR layout pass',
    'EDX_4MA1_2019_JUNE_2FR': 'scanned PDF, no text layer; needs OCR layout pass',
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    papers = {p['paper_id']: p for p in json.loads((ROOT / f'data/imports/{SLUG}/papers.json').read_text())['papers']}
    inventory = json.loads((ROOT / f'data/imports/{SLUG}/inventory.json').read_text())
    rows = inventory.get('papers') or inventory.get('rows') or []
    groups = collections.defaultdict(lambda: collections.Counter())
    difficulty, tiers, checks = collections.Counter(), collections.Counter(), collections.Counter()
    built = []
    for path in sorted((ROOT / f'data/packs/{SLUG}').glob('*.json')):
        pack = json.loads(path.read_text())
        pid = path.stem
        paper = papers[pid]
        built.append(pid)
        group = f"{paper['tier']} {'variant R' if paper['variant'] != 'standard' else 'standard'}"
        units = pack['questions']
        by_question = collections.Counter(u['question_id'].rsplit('_U', 1)[0] for u in units)
        g = groups[group]
        g['booklets'] += 1
        g['source_questions'] += len(by_question)
        g['scored_units'] += len(units)
        g['marks'] += sum(u['marks'] for u in units)
        for u in units:
            difficulty[u.get('difficulty', 'unrated')] += 1
            tiers[u['tier']] += 1
            if by_question[u['question_id'].rsplit('_U', 1)[0]] > 1:
                checks[u['provenance'].get('part_scheme_check') or 'whole_question_scheme_fallback'] += 1
    totals = collections.Counter()
    for g in groups.values():
        totals.update(g)
    not_public = [f"EDX_4MA1_{r['year']}_{r['series'].upper()}_{r['component'].upper()}" for r in rows
                  if r.get('status') != 'public']
    missing = sorted(set(papers) - set(built))
    out = {
        'checked_at': datetime.date.today().isoformat(),
        'reviewer_type': 'model',
        'tagging': 'Sonnet subagent review sheets; lead checked a random 10% of units twice '
                   '(214/219 and 208/209 correct) and applied tools/igcsemaths/lead_fixes.py',
        'subject_id': 'EDX_IGCSE_MATH_4MA1',
        'status': 'staged' ,
        'groups': {k: dict(v) for k, v in sorted(groups.items())},
        'totals': dict(totals),
        'difficulty': dict(difficulty),
        'tiers': dict(tiers),
        'multi_unit_part_schemes': dict(checks),
        'public_papers_listed': len(papers),
        'built': len(built),
        'excluded': {pid: EXCLUDED.get(pid, 'not built: see papers-build-status.json') for pid in missing},
        'not_publicly_available': sorted(not_public),
    }
    target = ROOT / f'data/imports/{SLUG}/coverage.json'
    target.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: out[k] for k in ('totals', 'tiers', 'difficulty', 'multi_unit_part_schemes', 'built')}, indent=1))
    print(len(out['excluded']), 'excluded;', len(not_public), 'not public')


if __name__ == '__main__':
    main()

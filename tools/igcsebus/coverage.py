#!/usr/bin/env python3
"""Write data/imports/edxigbus/coverage.json from the built 4BS1 packs.

Counts per paper and variant, difficulty, part-scheme matching, and every public or
listed paper that is not in the bank with its reason (from the inventory and the
build status). Re-run after any build.

    python3 tools/igcsebus/coverage.py [--excluded-reasons FILE]
"""
import argparse
import collections
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLUG = 'edxigbus'

# Papers in Pearson's public listing that are not built, with the reason (lead-checked).
EXCLUDED = {}
TAGGING = ('Sonnet subagent review sheets. Lead check: the pilot (2025 November Paper 2) in full, 26/26; '
           'a random 10% of the other 832 units (86), 85/86 content tags correct. '
           'tools/igcsebus/lead_fixes.py adds Appendix 3 quantitative skill Q.1 to every calculation unit '
           'and applies the one retag.')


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
        group = f"{paper['component_title'].split(':')[0]} {'variant R' if paper['variant'] != 'standard' else 'standard'}"
        units = pack['questions']
        by_question = collections.Counter(u['question_id'].rsplit('_U', 1)[0] for u in units)
        g = groups[group]
        g['booklets'] += 1
        g['source_questions'] += len(by_question)
        g['scored_units'] += len(units)
        g['marks'] += sum(u['marks'] for u in units)
        for u in units:
            difficulty[u.get('difficulty', 'unrated')] += 1
            checks[u['scheme_scope']] += 1  # 'part': the unit's own boxed scheme table(s)
    totals = collections.Counter()
    for g in groups.values():
        totals.update(g)
    not_public = [f"EDX_4BS1_{r['year']}_{r['series'].upper()}_{r['component'].upper()}" for r in rows
                  if r.get('status') != 'public']
    missing = sorted(set(papers) - set(built))
    out = {
        'checked_at': datetime.date.today().isoformat(),
        'reviewer_type': 'model',
        'tagging': TAGGING,
        'subject_id': 'EDX_IGCSE_BUS_4BS1',
        'status': 'staged' ,
        'groups': {k: dict(v) for k, v in sorted(groups.items())},
        'totals': dict(totals),
        'difficulty': dict(difficulty),
        'scheme_scope': dict(checks),
        'public_papers_listed': len(papers),
        'built': len(built),
        'excluded': {pid: EXCLUDED.get(pid, 'not built: see papers-build-status.json') for pid in missing},
        'not_publicly_available': sorted(not_public),
    }
    target = ROOT / f'data/imports/{SLUG}/coverage.json'
    target.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: out[k] for k in ('totals', 'difficulty', 'scheme_scope', 'built')}, indent=1))
    print(len(out['excluded']), 'excluded;', len(not_public), 'not public')


if __name__ == '__main__':
    main()

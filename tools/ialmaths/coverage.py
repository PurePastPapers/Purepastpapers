#!/usr/bin/env python3
"""Write data/imports/edxialmaths/coverage.json from the built IAL Mathematics unit packs.

Counts per unit, difficulty and part-scheme matching, and every listed paper not in the bank
with its reason. Re-run after any build.

    python3 tools/ialmaths/coverage.py
"""
import collections
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLUG = 'edxialmaths'
D1 = ('D1 deferred: every D1 question paper has its answer booklet appended and D1 questions use '
      'diagrams printed only there; needs an answer-booklet mapping before D1 can be shown correctly')
NOT_BUILT = {
    'extract': 'candidate extraction does not reconcile to 75 marks (layout exception); needs review',
    'scheme': 'mark-scheme question starts not found (layout); needs review',
}


def main():
    papers = {p['paper_id']: p for p in json.loads((ROOT / f'data/imports/{SLUG}/papers.json').read_text())['papers']}
    units, groups = collections.defaultdict(collections.Counter), {}
    difficulty, checks = collections.Counter(), collections.Counter()
    built = []
    for path in sorted((ROOT / f'data/packs/{SLUG}').glob('*.json')):
        pack = json.loads(path.read_text())
        paper = papers[path.stem]
        built.append(path.stem)
        g = units[paper['unit']]
        by_question = collections.Counter(u['question_id'].rsplit('_U', 1)[0] for u in pack['questions'])
        g['booklets'] += 1
        g['source_questions'] += len(by_question)
        g['scored_units'] += len(pack['questions'])
        g['marks'] += sum(u['marks'] for u in pack['questions'])
        for u in pack['questions']:
            difficulty[u['difficulty']] += 1
            if by_question[u['question_id'].rsplit('_U', 1)[0]] > 1:
                checks[u['provenance'].get('part_scheme_check') or 'whole_question_scheme_fallback'] += 1
    notready = {}
    research = ROOT / f'data/imports/{SLUG}/not-built.json'
    if research.exists():
        for kind, rows in json.loads(research.read_text()).items():
            for row in rows:
                notready[row[0] if isinstance(row, list) else row] = NOT_BUILT[kind]
    excluded = {pid: (D1 if papers[pid]['unit'] == 'D1' else notready.get(pid, 'not built'))
                for pid in sorted(set(papers) - set(built))}
    totals = collections.Counter()
    for g in units.values():
        totals.update(g)
    out = {'checked_at': datetime.date.today().isoformat(), 'reviewer_type': 'model',
           'tagging': 'Sonnet subagent review sheets; pilot P1 June 2024 lead-checked line by line (26/27); '
                      'lead checked a random 10% of units (201/204 correct) and fixed the errors found',
           'subject_id': 'EDX_IAL_MATH_YMA01', 'status': 'staged',
           'units': {k: dict(v) for k, v in sorted(units.items())}, 'totals': dict(totals),
           'difficulty': dict(difficulty), 'multi_unit_part_schemes': dict(checks),
           'papers_listed': len(papers), 'built': len(built), 'excluded': excluded}
    (ROOT / f'data/imports/{SLUG}/coverage.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: out[k] for k in ('units', 'totals', 'difficulty', 'multi_unit_part_schemes', 'built')}, indent=1))
    print(len(excluded), 'excluded')


if __name__ == '__main__':
    main()

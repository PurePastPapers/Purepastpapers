#!/usr/bin/env python3
"""Practice coverage: every paper listed on the site vs questions available in practice.

Re-runnable. Reads data/subjects.json, data/papers/<ID>.json, data/questions/<ID>.json and
data/packs (index.json + pack files). A paper counts as covered when at least one practice
question (any source) carries its paper_id.

  python3 tools/reports/practice_coverage.py            # subject table (markdown)
  python3 tools/reports/practice_coverage.py --papers   # also list uncovered papers
  python3 tools/reports/practice_coverage.py --json out.json
"""
import argparse, collections, json, os, re, sys

# Components with nothing to answer on screen: speaking tests, NEA and coursework briefs.
NOT_WRITTEN = re.compile(r'\bspeaking\b|\boral (?:exam|test)\b|independent investigation|non-exam|\bNEA\b|coursework|portfolio', re.I)
OWNERS = 'docs/audits/practice-coverage/owners.json'

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'data')


def load(path, default=None):
    try:
        with open(path) as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default


def question_list(doc):
    if isinstance(doc, dict):
        doc = doc.get('questions', [])
    return doc or []


def visible(sid, packs, samples):
    """Mirror js/data/content-repository.js loadBundle: the papers a student sees, and
    question counts per paper (samples and historical_only questions excluded)."""
    base = load(os.path.join(DATA, 'papers', f'{sid}.json'), []) or []
    papers = {p['paper_id']: dict(p) for p in base}
    questions = {q['question_id']: q for q in question_list(load(os.path.join(DATA, 'questions', f'{sid}.json'), []))}
    for pack in packs:
        for p in pack.get('papers', []):
            if p.get('subject_id') == sid:
                papers[p['paper_id']] = {**papers.get(p['paper_id'], {}), **p}
        for q in pack.get('questions', []):
            if q.get('subject_id') == sid:
                questions[q['question_id']] = q
    live = [q for q in questions.values() if not q.get('historical_only') and (samples or not q.get('is_sample'))]
    counts = collections.Counter(q.get('paper_id') for q in live)
    reviewed = lambda q: (q.get('provenance') or {}).get('review_status') == 'model_reviewed'
    has_reviewed = any(reviewed(q) for q in live)
    generated = {p['paper_id'] for p in base}
    shown = [p for p in papers.values() if (samples or not p.get('is_sample')) and (
        not has_reviewed or p['paper_id'] not in generated or p.get('catalogue_verified') is True
        or p.get('resources_only') or any(reviewed(questions.get(i, {})) for i in p.get('question_ids') or []))]
    return shown, counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--papers', action='store_true', help='list uncovered papers per subject')
    ap.add_argument('--json', help='write full results to this file')
    ap.add_argument('--owners', default=OWNERS, help='spec code -> who is building it (JSON)')
    ap.add_argument('--include-samples', action='store_true', help='count sample/specimen papers too')
    args = ap.parse_args()

    subjects = load(os.path.join(DATA, 'subjects.json'))
    packs = collections.defaultdict(list)
    for entry in load(os.path.join(DATA, 'packs', 'index.json'), {'packs': []})['packs']:
        packs[entry['subject_id']].append(load(os.path.join(DATA, 'packs', entry['file']), {}))

    owners = load(os.path.join(ROOT, args.owners), {}) or {}
    rows, total, covered_total = [], 0, 0
    for s in subjects:
        sid = s['subject_id']
        papers, counts = visible(sid, packs[sid], args.include_samples)
        papers = [p for p in papers if args.include_samples or p.get('paper_type', 'real_past_paper') == 'real_past_paper']
        na = [p for p in papers if not counts.get(p['paper_id']) and NOT_WRITTEN.search(p.get('title') or '')]
        # Seeded year placeholders with no official paper: the board no longer publishes them, so the
        # page offers only "Find official source" and score logging. Nothing to chop.
        nosrc = [p for p in papers if not counts.get(p['paper_id']) and p.get('catalogue_generated') and not p.get('full_paper_pdf_url')]
        papers = [p for p in papers if p not in na and p not in nosrc]
        missing = [p for p in papers if not counts.get(p['paper_id'])]
        n, c = len(papers), len(papers) - len(missing)
        total += n; covered_total += c
        rows.append({
            'subject_id': sid, 'board': s.get('board'), 'level': s.get('level'), 'subject': s.get('subject'),
            'spec_code': s.get('spec_code'), 'has_written_exam': s.get('has_written_exam', True),
            'papers': n, 'covered': c, 'not_written': len(na), 'no_public_paper': len(nosrc), 'owner': owners.get(s.get('spec_code'), ''), 'questions': sum(counts.values()),
            'missing': [{'paper_id': p['paper_id'], 'title': p.get('title'), 'year': p.get('year'),
                         'resources_only': p.get('resources_only', False)} for p in missing],
        })

    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'papers': total, 'covered': covered_total, 'subjects': rows}, fh, indent=1)

    print(f'Papers listed: {total}; with practice questions: {covered_total}; missing: {total - covered_total}\n')
    print('| Subject | Board | Level | Spec | Papers | In practice | Missing | Questions | Being built by |')
    print('|---|---|---|---|---:|---:|---:|---:|---|')
    for r in sorted(rows, key=lambda r: (-len(r['missing']), r['subject_id'])):
        if not r['papers']:
            continue
        print(f"| {r['subject']} | {r['board']} | {r['level']} | {r['spec_code']} | {r['papers']} | {r['covered']} | {len(r['missing'])} | {r['questions']} | {r['owner']} |")
    skipped = sum(r['not_written'] for r in rows)
    if skipped:
        print(f"\nNot counted: {skipped} speaking or NEA components with no written paper.")
    nosrc = sum(r['no_public_paper'] for r in rows)
    if nosrc:
        print(f"Not counted: {nosrc} year placeholders whose paper the board no longer publishes "
              f"({', '.join(sorted(r['subject_id'] for r in rows if r['no_public_paper']))}).")
    none = [r['subject_id'] for r in rows if not r['papers']]
    if none:
        print(f"\nSubjects with no papers listed ({len(none)}): {', '.join(none)}")
    if args.papers:
        for r in rows:
            if r['missing']:
                print(f"\n{r['subject_id']}: " + ', '.join(m['paper_id'] for m in r['missing']))


if __name__ == '__main__':
    sys.exit(main())

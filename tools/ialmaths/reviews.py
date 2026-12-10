#!/usr/bin/env python3
"""IAL Mathematics copy of tools/igcsemaths/reviews.py. Compile a reviewer's compact line sheet into the JSON review consumed by build.py.

One line per scored unit (lines starting with # are comments):

    Q | parts | statements [; prerequisite statements] | e/m/h | summary | difficulty basis [| i/s/g]

parts are the candidate's original part labels joined by "+" (written without
brackets, e.g. a, b(i)+b(ii), or "-" for an unlabelled multiple-choice tariff).
Where the printed label was misread (e.g. "*( a)" read as unlabelled, or "*(c)"
read as a second "(b)"), append "@printed" to the parts cell: "-@a", "b@c".
Topics are IAL specification statement codes of the paper's own unit ("1.4", "4.2"),
or another unit's statement written "P1:2.1" (typically a prerequisite), e.g. "4.2 1.5; P1:1.5".
They compile to statement ids (EDX_IAL_MATH_<UNIT>_<n>_<m>). Context defaults to independent for a
question's first unit and shared_stem afterwards; g = grouped_dependency.
Every candidate tariff must be used exactly once (checked here and in build.py).
"""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SPEC = json.loads((ROOT / 'data/specs/EDX_IAL_MATH_YMA01.json').read_text())
IDS = {p['id'] for s in _SPEC['sections'] for t in s['topics'] for p in t['points']}
PAPERS = {p['paper_id']: p for p in json.loads((ROOT / 'data/imports/edxialmaths/papers.json').read_text())['papers']}
TAG = re.compile(r'(?:\b(P[1-4]|M1|S1|D1):)?\b(\d{1,2})\.(\d{1,2})\b')


def ids(text, unit):
    return [f'EDX_IAL_MATH_{u or unit}_{a}_{b}' for u, a, b in TAG.findall(text)]
DIFF = {'e': 'easy', 'm': 'medium', 'h': 'hard'}
CTX = {'i': 'independent', 's': 'shared_stem', 'g': 'grouped_dependency'}


def label(token):
    token = token.strip()
    if token in ('-', ''):
        return ''
    return ''.join(f'({p})' for p in re.findall(r'[a-h]|[ivx]+', token.replace('(', ' ').replace(')', ' ')))


def parse_label(token):
    # "b(ii)" / "bii" / "(b)(ii)" -> "(b)(ii)" ; letters first then roman
    token = token.strip().replace('(', '').replace(')', '')
    if token in ('-', ''):
        return ''
    m = re.fullmatch(r'([a-h]?)((?:i|ii|iii|iv|v|vi|vii|viii|ix|x)?)', token)
    if not m:
        raise ValueError(f'Bad part label {token!r}')
    return ''.join(f'({x})' for x in m.groups() if x)


def compile_sheet(sheet, candidate, unit_code):
    questions = {}
    for n, raw in enumerate(sheet.read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        cells = [c.strip() for c in line.split('|')]
        if len(cells) not in (6, 7):
            raise ValueError(f'{sheet.name}:{n}: expected 6 or 7 fields, got {len(cells)}')
        q, parts, tags, diff, summary, basis = cells[:6]
        stmts, _, pre = tags.partition(';')
        nums = lambda s: ids(s, unit_code)
        parts, _, printed = parts.partition('@')
        unit = {'parts': [parse_label(p) for p in parts.split('+')], 'statements': nums(stmts),
                'prerequisites': nums(pre), 'difficulty': DIFF[diff], 'summary': summary,
                'difficulty_basis': basis, 'review_status': 'model_reviewed'}
        if printed:
            unit['display_part_label'] = parse_label(printed)
        bucket = questions.setdefault(q, [])
        unit['context_basis'] = CTX[cells[6]] if len(cells) == 7 and cells[6] else ('independent' if not bucket else 'shared_stem')
        if not unit['statements'] or any(x not in IDS for x in unit['statements'] + unit['prerequisites']):
            raise ValueError(f'{sheet.name}:{n}: unknown statement code in {tags!r}')
        bucket.append(unit)
    out = []
    for q in candidate['questions']:
        units = questions.get(q['number'])
        if not units:
            raise ValueError(f'{sheet.name}: Q{q["number"]} has no review')
        expected = Counter(p['part_label'] for p in q['parts'])
        actual = Counter(l for u in units for l in u['parts'])
        if expected != actual:
            raise ValueError(f'{sheet.name}: Q{q["number"]} parts {dict(actual)} != source {dict(expected)}')
        out.append({'number': q['number'], 'units': units, 'exceptions': []})
    extra = set(questions) - {q['number'] for q in candidate['questions']}
    if extra:
        raise ValueError(f'{sheet.name}: unknown questions {extra}')
    return out


def main():
    research = Path(sys.argv[1])
    for sheet in sorted((research / 'review-src').glob(sys.argv[2] if len(sys.argv) > 2 else '*.txt')):
        pid = sheet.stem
        candidate = json.loads((research / 'candidates' / f'{pid}.json').read_text())
        review = {'paper_id': pid, 'reviewer_type': 'model', 'review_status': 'model_reviewed',
                  'source_sha256': candidate['source_sha256'],
                  'tagging_basis': 'Pearson IAL Mathematics specification Issue 3 statement codes',
                  'questions': compile_sheet(sheet, candidate, PAPERS[pid]['unit'])}
        target = research / 'reviews' / f'{pid}.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(review, ensure_ascii=False, indent=1) + '\n')
        print(pid, sum(len(q['units']) for q in review['questions']), 'units')


if __name__ == '__main__':
    main()

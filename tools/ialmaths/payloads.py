#!/usr/bin/env python3
"""Write one tagging payload per IAL Mathematics paper for the review-sheet tagger.

A payload holds the paper's unit, that unit's specification statements (code, topic
heading, statement text), the statements of the units it builds on (usable only as
prerequisites, written "P1:2.1"), and every candidate question with its printed parts
and extracted text.

    python3 tools/ialmaths/payloads.py RESEARCH_DIR [--only PAPER_ID ...]

Reads RESEARCH_DIR/candidates/<PAPER>.json, writes RESEARCH_DIR/payloads/<PAPER>.json.
"""
import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
# Prior knowledge each unit assumes (IAL specification "Unit description" prerequisites).
BUILDS_ON = {'P1': [], 'P2': ['P1'], 'P3': ['P1', 'P2'], 'P4': ['P1', 'P2', 'P3'],
             'M1': ['P1'], 'S1': ['P1'], 'D1': []}


def statements(spec, unit):
    section = next(s for s in spec['sections'] if s['code'] == unit)
    return [{'code': p['official_reference']['code'], 'topic': t['title'], 'statement': p['official_reference']['statement']}
            for t in section['topics'] for p in t['points']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research', type=pathlib.Path)
    parser.add_argument('--only', action='extend', nargs='+')
    args = parser.parse_args()
    spec = json.loads((ROOT / 'data/specs/EDX_IAL_MATH_YMA01.json').read_text())
    papers = {p['paper_id']: p for p in json.loads((ROOT / 'data/imports/edxialmaths/papers.json').read_text())['papers']}
    out_dir = args.research / 'payloads'
    out_dir.mkdir(exist_ok=True)
    written = 0
    for path in sorted((args.research / 'candidates').glob('*.json')):
        pid = path.stem
        if args.only and pid not in args.only:
            continue
        candidate = json.loads(path.read_text())
        unit = papers[pid]['unit']
        questions = [{'q': q['number'],
                      'parts': [{'label': p['part_label'] or '-', 'marks': p['marks']} for p in q['parts']],
                      'text': ' '.join(q['text'].split())[:1800]} for q in candidate['questions']]
        payload = {'paper': pid, 'unit': unit, 'unit_statements': statements(spec, unit),
                   'earlier_units': {u: statements(spec, u) for u in BUILDS_ON[unit]}, 'questions': questions}
        (out_dir / f'{pid}.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n')
        written += 1
    print(written, 'payloads in', out_dir)


if __name__ == '__main__':
    main()

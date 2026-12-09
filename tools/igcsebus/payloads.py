#!/usr/bin/env python3
"""Write one tagging payload per 4BS1 paper for the review-sheet tagger.

Each payload holds the official 4BS1 content points (code, title and the specification's own
statement with its bullets) and every candidate question with its printed parts and extracted
text (the case-study extracts included).

    python3 tools/igcsebus/payloads.py RESEARCH_DIR [--only PAPER_ID ...]

Reads RESEARCH_DIR/candidates/<PAPER>.json, writes RESEARCH_DIR/payloads/<PAPER>.json.
"""
import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def points():
    spec = json.loads((ROOT / 'data/specs/EDX_IGCSE_BUS_4BS1.json').read_text())
    return [{'code': p['code'], 'topic': f"{t['code']} {t['title']}", 'statement': p['official_reference']['statement']}
            for s in spec['sections'] for t in s['topics'] for p in t['points']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research', type=pathlib.Path)
    parser.add_argument('--only', action='append')
    args = parser.parse_args()
    papers = {p['paper_id']: p for p in json.loads((ROOT / 'data/imports/edxigbus/papers.json').read_text())['papers']}
    out_dir = args.research / 'payloads'
    out_dir.mkdir(exist_ok=True)
    written = 0
    for path in sorted((args.research / 'candidates').glob('*.json')):
        pid = path.stem
        if args.only and pid not in args.only:
            continue
        candidate = json.loads(path.read_text())
        questions = [{'q': q['number'],
                      'parts': [{'label': p['part_label'] or '-', 'marks': p['marks']} for p in q['parts']],
                      'text': ' '.join(q['text'].split())[:6000]} for q in candidate['questions']]
        payload = {'paper': pid, 'component': papers[pid]['component_title'], 'points': points(), 'questions': questions}
        (out_dir / f'{pid}.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n')
        written += 1
    print(written, 'payloads in', out_dir)


if __name__ == '__main__':
    main()

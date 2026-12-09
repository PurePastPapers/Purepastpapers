#!/usr/bin/env python3
"""Write one tagging payload per 4MA1 paper for the review-sheet tagger.

Each payload holds the paper's tier, the official 4MA1 topic list with the tier's
statement texts (the pilot tagger missed 3.3 graph transformations and put completing
the square under 2.7 when it only had titles), and every candidate question with its
printed parts and extracted text.

    python3 tools/igcsemaths/payloads.py RESEARCH_DIR [--only PAPER_ID ...]

Reads RESEARCH_DIR/candidates/<PAPER>.json, writes RESEARCH_DIR/payloads/<PAPER>.json.
"""
import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def topics(tier):
    spec = json.loads((ROOT / 'data/specs/EDX_IGCSE_MATH_4MA1.json').read_text())
    out = []
    for section in spec['sections']:
        for topic in section['topics']:
            for point in topic['points']:
                ref = point.get('official_reference') or {}
                foundation = ref.get('foundation_statements') or []
                if tier == 'Foundation' and not foundation:
                    continue  # Higher-only topic
                # The spec's Higher column lists only what Higher adds: Higher tier
                # assesses the Foundation statements too.
                statements = foundation if tier == 'Foundation' else \
                    [f'(F) {s}' for s in foundation] + [f'(H) {s}' for s in ref.get('higher_statements') or []]
                out.append({'code': point['code'], 'title': point['title'], 'statements': statements})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research', type=pathlib.Path)
    parser.add_argument('--only', action='append')
    args = parser.parse_args()
    papers = {p['paper_id']: p for p in json.loads((ROOT / 'data/imports/edxigmaths/papers.json').read_text())['papers']}
    out_dir = args.research / 'payloads'
    out_dir.mkdir(exist_ok=True)
    written = 0
    for path in sorted((args.research / 'candidates').glob('*.json')):
        pid = path.stem
        if args.only and pid not in args.only:
            continue
        candidate = json.loads(path.read_text())
        tier = papers[pid]['tier']
        questions = [{'q': q['number'],
                      'parts': [{'label': p['part_label'] or '-', 'marks': p['marks']} for p in q['parts']],
                      'text': ' '.join(q['text'].split())[:1500]} for q in candidate['questions']]
        payload = {'paper': pid, 'tier': tier, 'topics': topics(tier), 'questions': questions}
        (out_dir / f'{pid}.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n')
        written += 1
    print(written, 'payloads in', out_dir)


if __name__ == '__main__':
    main()

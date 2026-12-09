#!/usr/bin/env python3
"""Finish the AQA GCSE Citizenship Studies 8100 bank after tools/boards/aqa/written_bank.py.

python3 tools/aqacitiz/finalize.py --sources DIR

1. Parts whose own crop holds "This source has been removed due to third-party copyright
   restrictions" are taken out and listed under the paper's excluded_questions.
2. A later part that names a source printed inside an earlier part's crop (Paper 2 Q08:
   Source F sits above 08.1, 08.2 asks "Which one ... in Source F") gets that source box as
   its context.stem_image_url, cropped from the "Source F" heading down to the earlier label.
Idempotent: run it after every written_bank.py --write.
"""
import argparse, base64, hashlib, io, json, re, sys
from pathlib import Path
import pdfplumber
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'boards/aqa'))
from written_bank import render  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SLUG, SID = 'aqagcsecitiz', 'AQA_GCSE_CITIZ_8100'
REMOVED = re.compile(r'removed due to third.party copyright', re.I)
LABEL = re.compile(r'^\s*(\d) ?(\d) ?\. ?(\d)')


def region_text(pdf, regions):
    out = []
    for r in regions:
        p = pdf.pages[r['page'] - 1]
        l, t, rr, b = r['bbox']
        out.append(p.crop((l * p.width, t * p.height, rr * p.width, b * p.height)).extract_text() or '')
    return '\n'.join(out)


def source_box(pdf, regions, letter):
    """Region from the 'Source X' heading to the first part label below it, inside the owner's crop."""
    for r in regions:
        p = pdf.pages[r['page'] - 1]
        l, t, rr, b = r['bbox']
        words = p.crop((l * p.width, t * p.height, rr * p.width, b * p.height)).extract_words()
        lines = {}
        for w in words:
            lines.setdefault(round(w['top']), []).append(w)
        rows = [(top, ' '.join(w['text'] for w in sorted(ws, key=lambda w: w['x0']))) for top, ws in sorted(lines.items())]
        head = next((top for top, txt in rows if re.search(rf'\bSource {letter}\b', txt)), None)
        if head is None:
            continue
        stop = next((top for top, txt in rows if top > head + 5 and LABEL.match(txt)), b * p.height)
        return [{'page': r['page'], 'bbox': [l, round((head - 6) / p.height, 5), rr, round((stop - 9) / p.height, 5)]}]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sources', type=Path, required=True)
    a = ap.parse_args()
    by_sha = {hashlib.sha256(f.read_bytes()).hexdigest(): f for f in a.sources.glob('*.pdf')}
    removed = stems = 0
    for pk_path in sorted((REPO / 'data/packs' / SLUG).glob('*.json')):
        pack = json.loads(pk_path.read_text())
        paper = pack['papers'][0]
        cat_path = REPO / 'data' / f'{SLUG}-assets' / f"{paper['paper_id']}.json"
        cat = json.loads(cat_path.read_text())
        qs = pack['questions']
        src = by_sha[qs[0]['provenance']['question_paper_sha256']]
        with pdfplumber.open(src) as pdf:
            texts = {q['question_id']: region_text(pdf, q['provenance']['question_regions']) for q in qs}
            excluded = paper.get('excluded_questions', [])
            keep = []
            for q in qs:
                if REMOVED.search(texts[q['question_id']]):
                    excluded.append({'question_number': q['part_label'], 'marks': q['marks'],
                                     'reason': 'AQA removed the third-party copyright source this part is about from the public paper, so it cannot be answered.'})
                    for suffix in ('.webp', '_scheme.webp'):
                        cat['assets'].pop(q['question_id'][len(paper['paper_id']) + 1:] + suffix, None)
                    removed += 1
                else:
                    keep.append(q)
            owner = {}
            for q in keep:
                for letter in re.findall(r'Sources? ([A-H])\b', texts[q['question_id']]):
                    if letter not in owner:
                        owner[letter] = q
                    elif owner[letter] is not q and owner[letter]['parent_question_id'] == q['parent_question_id']:
                        o = owner[letter]
                        region = source_box(pdf, o['provenance']['question_regions'], letter)
                        if not region:
                            sys.exit(f"{q['question_id']}: Source {letter} not found in {o['question_id']}")
                        name = f"{q['parent_question_id'][len(paper['paper_id']) + 1:]}_source_{letter}.webp"
                        img = render(src, region)
                        cat['assets'][name] = {'sha256': hashlib.sha256(img).hexdigest(), 'base64': base64.b64encode(img).decode()}
                        q['context'] = {**q.get('context', {}), 'stem_image_url': f"assets/{SLUG}/{paper['paper_id']}/{name}"}
                        q['provenance']['context_regions'] = region
                        stems += 1
        if excluded:
            paper['excluded_questions'] = excluded
        pack['questions'] = keep
        paper['question_ids'] = [q['question_id'] for q in keep]
        paper['available_marks'] = sum(q['marks'] for q in keep)
        paper['choice_groups'] = [[[i for i in opt if i in paper['question_ids']] for opt in g] for g in paper.get('choice_groups', [])]
        pk_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + '\n')
        cat_path.write_text(json.dumps(cat, ensure_ascii=False, separators=(',', ':')))
    print(f'excluded {removed} parts, added {stems} source contexts')


if __name__ == '__main__':
    main()

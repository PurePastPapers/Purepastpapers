"""Index Pearson International GCSE Further Pure Mathematics (4PM1) mark-scheme regions per question (copy of tools/igcsemaths/schemes.py; also reads the portrait "Question number | Scheme | Marks" tables of some 4PM1 schemes).

Adapted from tools/gcsemaths/schemes.py. 4MA1 schemes are landscape tables headed
"Q | Working | Answer | Mark | Notes", repeated on every page. The question number sits alone at
the left (x < 110pt); parts ("(a)", "(b)(i)") sit just right of it. Each question ends with a
"Total N marks" row, which is kept. General marking guidance before the first table is excluded.
A question's region runs from its number (with the header row above it on its first page) to
the next question's number, across pages; continuation pages start below their repeated header.
Coordinates are page fractions, like tools/gcsemaths/extract.py.
"""
import re

import pdfplumber

MARK = re.compile(r'(B|M|A|P|SC)\d')
NUM = re.compile(r'(\d{1,2})\*?(?:\(?[a-z]{1,4}\))*')  # 4PM1 also prints "4a)"  # "2*" marks a quality-of-written-communication question


def merge_digits(words):
    """Join digits a PDF split into separate words ("2" "4" -> "24"; 2023 November 1F)."""
    out = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        prev = out[-1] if out else None
        if prev and prev['text'].isdigit() and w['text'][:1].isdigit() and len(prev['text']) == 1 \
                and abs(prev['top'] - w['top']) < 1 and 0 <= w['x0'] - prev['x1'] < 2.5:
            out[-1] = {**prev, 'text': prev['text'] + w['text'], 'x1': w['x1']}
        else:
            out.append(w)
    return out


def reviewed_tables(tables, overrides, paper_id, question_hash, scheme_hash):
    """Use the same reviewed full solution during initial render and part splitting.

    In 4PM1 the total can precede several further pages of worked methods,
    diagrams and guidance. The override belongs to the entire numbered
    question even when stored on just one of its units.
    """
    seen = {}
    for uid, record in overrides.items():
        if not uid.startswith(paper_id + '_Q') or 'full_scheme_regions' not in record:
            continue
        if (record['source_sha256'], record['scheme_source_sha256']) != (question_hash, scheme_hash):
            raise ValueError(f'{uid}: reviewed table belongs to another edition')
        key = str(int(uid[len(paper_id) + 2:].split('_', 1)[0]))
        regions = record['full_scheme_regions']
        if key not in tables or not regions or seen.setdefault(key, regions) != regions:
            raise ValueError(f'{uid}: inconsistent full scheme review')
    return {**tables, **seen}


def header_rows(words):
    """Tops of header rows: a 'Q' at the left with 'Working'/'Answer' and 'Mark' on the same line."""
    out = []
    for w in words:
        # 4PM1: "Question" may be split ("Questio" "n") and its row a few points off the others.
        if w['text'] in ('Q', 'Question', 'Questio') and w['x0'] < 135:
            row = [o for o in words if abs(o['top'] - w['top']) < (15 if w['text'] == 'Questio' else 8)]
            line = ' '.join(o['text'] for o in row)
            if re.search(r'Answer|Scheme|Working', line) and re.search(r'Mark', line):
                out.append((w['top'], max(o['bottom'] for o in row)))
    return out


def scheme_regions(path, question_count, strict=False):
    # strict: question starts only on pages with a header row (retried when the plain pass miscounts).
    with pdfplumber.open(path) as doc:
        pages = doc.pages
        words = [merge_digits([w for w in p.extract_words() if w.get('upright', True) and 15 < w['top'] < p.height - 20]) for p in pages]
        heads = [header_rows(ws) for ws in words]
        starts, expected = [], 1
        table_start = next((i for i, h in enumerate(heads) if h), None)
        if table_start is None:
            # Some schemes print the table header as an image: start at the first page whose
            # left column holds "1" on a row with a mark code.
            table_start = next((i for i, ws in enumerate(words) if any(
                NUM.fullmatch(w['text']) and NUM.fullmatch(w['text']).group(1) == '1' and w['x0'] <= 110 and any(
                    MARK.fullmatch(o['text']) and abs(o['top'] - w['top']) < 3 for o in ws) for w in ws)), None)
        if table_start is None:
            raise ValueError(f'No "Q Working Answer Mark" table header: {path}')
        for pi, ws in enumerate(words):
            if pi < table_start:
                continue
            for w in sorted(ws, key=lambda w: (w['top'], w['x0'])):
                # A page can hold several tables, each under its own header row.
                qx = min((o['x0'] for o in ws if o['text'] in ('Q', 'Question', 'Questio')), default=90)
                # 4PM1 starts each question under a header row; a bare number on a page without one
                # is a note or an ALT method ("ALT 1"), not a question start.
                if (strict and pi != table_start and not heads[pi]) or w['x0'] > max(116, qx + 25) or any(top - 2 <= w['top'] <= bottom for top, bottom in heads[pi]):
                    continue
                m = NUM.fullmatch(w['text'])
                # 2023 June 2HR p28: the "2" of "24" is not in the text layer, only "4".
                lost_tens = expected >= 10 and w['text'] == str(expected)[-1] and 88 <= w['x0'] <= 100
                if not lost_tens and (not m or int(m.group(1)) != expected):
                    continue
                starts.append((pi, w['top'] - 4, expected))
                expected += 1
        if len(starts) != question_count and not strict:
            return scheme_regions(path, question_count, strict=True)
        if len(starts) != question_count:
            raise ValueError(f'Scheme has {len(starts)} indexed questions; expected {question_count}: {path}')
        totals = [i for i, ws in enumerate(words) if any(w['text'] == 'Total' and any(
            o['text'].startswith('mark') and abs(o['top'] - w['top']) < 3 for o in ws) for w in ws)]
        last_table = max(totals) if totals else len(pages) - 1
        last_table = max(last_table, starts[-1][0])  # 2019 schemes print no per-question totals
        out = {}
        for i, (pi, top, number) in enumerate(starts):
            ep, ey = (starts[i + 1][0], starts[i + 1][1] - 2) if i + 1 < len(starts) else (last_table, 10_000)
            regions = []
            for index in range(pi, ep + 1):
                page = pages[index]
                if index == pi:
                    above = [h for h in heads[index] if h[1] <= top + 6 and top - h[1] < 30]
                    lo = above[-1][0] - 3 if above else top
                else:
                    lo = heads[index][0][1] + 2 if heads[index] else 20
                hi = ey if index == ep else page.height - 25
                inside = [w for w in words[index] if lo <= w['top'] < hi]
                if not inside or hi - lo < 10:
                    continue
                bottom = min(page.height - 20, max(w['bottom'] for w in inside) + 6)
                regions.append({'page': index + 1, 'bbox': [20 / page.width, lo / page.height,
                                                            (page.width - 20) / page.width, bottom / page.height]})
            if not regions:
                raise ValueError(f'No scheme region for question {number}: {path}')
            out[str(number)] = regions
        return out


if __name__ == '__main__':
    import sys, json
    r = scheme_regions(sys.argv[1], int(sys.argv[2]))
    print(json.dumps({k: [(x['page'], round(x['bbox'][1], 3), round(x['bbox'][3], 3)) for x in v] for k, v in r.items()}))

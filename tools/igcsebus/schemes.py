"""Index Pearson International GCSE Business (4BS1) mark-scheme regions per question.

4BS1 schemes are portrait. After the general marking guidance, every question part sits in its
own boxed table whose first row is headed "Q. No." or "Question / Number" (the question text
sits beside it). The part
reference ("1 (a) (iv)") is printed below that header in the left column (x < 120pt), as
separate words. Levels-based parts continue onto following pages with "Level" tables and no
new header. A question's region runs from the header above its first reference to the header
above the next question's first reference, across pages; the last question runs to the end of
the document, less Pearson's back page. Coordinates are page fractions, like tools/gcsemaths/extract.py.
"""
import re

import pdfplumber

LEFT = 120


def headers(words):
    """Tops of part header rows: "Q. No." on one line, or "Question" over "Number" (2019-2025)."""
    return sorted(w['top'] for w in words if w['x0'] < LEFT and (
        (w['text'] == 'Q.' and any(o['text'].startswith('No') and abs(o['top'] - w['top']) < 3
                                   and 0 <= o['x0'] - w['x1'] < 8 for o in words)) or
        (w['text'] == 'Question' and any(o['text'] == 'Number' and 8 < o['top'] - w['top'] < 22
                                         and abs(o['x0'] - w['x0']) < 3 for o in words))))


def scheme_index(path, question_count):
    with pdfplumber.open(path) as doc:
        pages = doc.pages
        words = [[w for w in p.extract_words() if w.get('upright', True) and 15 < w['top'] < p.height - 20] for p in pages]
        heads = [headers(ws) for ws in words]
        first = next((i for i, h in enumerate(heads) if h), None)
        if first is None:
            raise ValueError(f'No "Q. No." table header: {path}')
        # Walk headers in reading order; each owns the left-column reference below it.
        boxes = []  # (page, header_top, question number, printed part label)
        def refs(pi, lo, hi):
            return [w for w in words[pi] if w['x0'] < LEFT and lo < w['top'] < hi
                    and re.fullmatch(r'\d{1,2}', w['text']) and any(
                        re.fullmatch(r'\([a-z]{1,4}\)(\([ivx]{1,4}\))?', o['text']) and abs(o['top'] - w['top']) < 3
                        and o['x0'] - w['x1'] < 15 for o in words[pi])]
        for pi in range(first, len(pages)):
            for hi, top in enumerate(heads[pi]):
                line = ' '.join(o['text'] for o in words[pi] if abs(o['top'] - top) < 3)
                if 'Summary of change' in line:
                    continue  # 2021 June: the "changes from provisional scheme" table
                nxt = heads[pi][hi + 1] if hi + 1 < len(heads[pi]) else pages[pi].height
                ref = refs(pi, top + 3, nxt - 2)
                if not ref and hi + 1 == len(heads[pi]) and pi + 1 < len(pages):
                    # 2021 November 02 p6: a header orphaned at the page foot; its reference
                    # opens the next page.
                    ref = refs(pi + 1, 0, (heads[pi + 1] or [pages[pi + 1].height])[0] - 2)
                if not ref:
                    raise ValueError(f'No part reference below header on page {pi + 1} at {top:.0f}: {path}')
                number = min(ref, key=lambda w: w['top'])
                where = pi if any(w is number for w in words[pi]) else pi + 1
                label = ''.join(w['text'] for w in sorted(words[where], key=lambda w: w['x0'])
                                if abs(w['top'] - number['top']) < 3 and number['x1'] <= w['x0'] < LEFT + 30
                                and re.fullmatch(r'(\([a-z]{1,4}\))+', w['text']))
                if not re.search(r'\([ivx]+\)$', label):
                    # 2024 June 02: the numeral wraps under the letter ("1 (a)" / "(iv)").
                    wrap = [w for w in words[where] if 6 < w['top'] - number['top'] < 22 and w['x0'] < LEFT
                            and re.fullmatch(r'\([ivx]{1,4}\)', w['text'])]
                    label += wrap[0]['text'] if wrap else ''
                boxes.append((pi, top, int(number['text']), label))
        starts, expected = [], 1
        for pi, top, number, _ in boxes:
            if number == expected:
                starts.append((pi, top - 4, number))
                expected += 1
            elif number > expected or number < expected - 1:
                raise ValueError(f'Question {number} out of order on page {pi + 1}: {path}')
        if len(starts) != question_count:
            raise ValueError(f'Scheme has {len(starts)} indexed questions; expected {question_count}: {path}')
        last = len(pages) - 1
        while last > starts[-1][0] and 'Registered company number' in ' '.join(w['text'] for w in words[last]) \
                and len(words[last]) < 80:
            last -= 1  # Pearson's back page
        def span(pi, top, ep, ey):
            regions = []
            for index in range(pi, ep + 1):
                page = pages[index]
                lo = top if index == pi else 20
                hi = min(ey if index == ep else 10_000, page.height - 25)
                inside = [w for w in words[index] if lo <= w['top'] < hi
                          and not (w['top'] > page.height - 70 and re.fullmatch(r'\d{1,2}', w['text']))  # page number
                          and not w['top'] > page.height - 55]  # running footer "4BS1 02 November 2021"
                if not inside or hi - lo < 10:
                    continue
                bottom = min(page.height - 20, max(w['bottom'] for w in inside) + 6)
                regions.append({'page': index + 1, 'bbox': [20 / page.width, lo / page.height,
                                                            (page.width - 20) / page.width, bottom / page.height]})
            return regions
        out = {}
        for i, (pi, top, number) in enumerate(starts):
            ep, ey = (starts[i + 1][0], starts[i + 1][1] - 2) if i + 1 < len(starts) else (last, 10_000)
            out[str(number)] = span(pi, top, ep, ey)
            if not out[str(number)]:
                raise ValueError(f'No scheme region for question {number}: {path}')
        # One region list per printed part box ("1", "(a)(iv)"), from its header to the next
        # header (levels tables on following pages included). A label printed twice is dropped.
        parts, seen = {}, set()
        for i, (pi, top, number, label) in enumerate(boxes):
            ep, ey = (boxes[i + 1][0], boxes[i + 1][1] - 6) if i + 1 < len(boxes) else (last, 10_000)
            key = (str(number), label)
            parts[key] = None if key in seen else span(pi, top - 4, ep, ey)
            seen.add(key)
        return out, {k: v for k, v in parts.items() if v}


def scheme_regions(path, question_count):
    return scheme_index(path, question_count)[0]


def part_scheme_regions(path, question_count):
    """{(question number, printed part label): regions} for each part's own boxed table."""
    return scheme_index(path, question_count)[1]

if __name__ == '__main__':
    import sys, json
    r, parts = scheme_index(sys.argv[1], int(sys.argv[2]))
    print(json.dumps({k: [(x['page'], round(x['bbox'][1], 3), round(x['bbox'][3], 3)) for x in v] for k, v in r.items()}))
    print({f'{q}{l}': [x['page'] for x in v] for (q, l), v in parts.items()})

#!/usr/bin/env python3
"""Index Pearson 9HI0 mark-scheme regions per question.

A 9HI0 scheme prints generic level descriptors per section ("Generic Level Descriptors:
Section A", "Sections B and C", "Section C" ...) and then a "Question | Indicative
content" table per question. A question's scheme is its section's level descriptors
followed by its own indicative content, both kept as source pixels.
"""
import hashlib
import json
import re
import sys

LEVELS = re.compile(r'^(?:Generic Level Descriptors:?\s*)?Sections? ([A-C])(?: and ([A-C]))?\s*$', re.I)
INDICATIVE = re.compile(r'^Section ([A-C]):? [Ii]ndicative content', re.I)
FOOTER = re.compile(r'^PMT$')

JUNE_2025_1H_SCHEME_SHA256 = 'd0d9ae833ef7e1551b0927686897dc185637b5d063f792fdb70b655f79d1b0a5'


def corrected_indicative_top(source_sha256, question_number, page_number, frame):
    """Return the clean Q3 row-border crop for the checksum-verified June 2025 1H scheme.

    That PDF has a repeated "Question / Indicative content" table header directly
    above Q3. The default six-point text margin begins inside that header's bottom
    edge, leaving three rendered pixels above Q3. Starting at the row's top border
    (87.5pt from the page top) removes only the clipped header remnant.
    """
    if source_sha256 != JUNE_2025_1H_SCHEME_SHA256 or str(question_number) != '3':
        return None
    if page_number != 8:
        raise ValueError('June 2025 1H Q3 indicative crop moved from official page 8')
    _, oy, _, height = frame
    if height <= 0 or 87.5 < oy or 87.5 > oy + height:
        raise ValueError('June 2025 1H Q3 crop boundary is outside its CropBox')
    return (87.5 - oy) / height


def rows_of(pdf):
    out = []
    for pi, page in enumerate(pdf.pages):
        words = [w for w in page.extract_words() if 15 < w['x0'] < page.width - 15 and 25 < w['top'] < page.height - 25]
        rows = []
        for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
            if rows and abs(rows[-1]['top'] - w['top']) < 3:
                rows[-1]['w'].append(w)
            else:
                rows.append({'top': w['top'], 'w': [w]})
        for r in rows:
            r['w'].sort(key=lambda w: w['x0'])
            text = ' '.join(w['text'] for w in r['w'])
            if FOOTER.match(text):
                continue
            mx0, my0, mx1, my1 = page.mediabox
            cx0, cy0, cx1, cy1 = page.cropbox
            out.append({'page': pi, 'top': r['top'], 'bottom': max(w['bottom'] for w in r['w']), 'x0': r['w'][0]['x0'],
                        'text': text, 'frame': (cx0 - mx0, my1 - cy1, cx1 - cx0, cy1 - cy0), 'width': page.width})
    return out


def regions(rows):
    """CropBox-relative fractions (the renderer crops the CropBox view)."""
    by_page = {}
    for r in rows:
        box = by_page.setdefault(r['page'], [r['top'], r['bottom'], r['frame'], r['width']])
        box[0], box[1] = min(box[0], r['top']), max(box[1], r['bottom'])
    out = []
    for p, (t, b, (ox, oy, w, h), width) in sorted(by_page.items()):
        fx = lambda x: min(1, max(0, (x - ox) / w))
        fy = lambda y: min(1, max(0, (y - oy) / h))
        out.append({'page': p + 1, 'bbox': [fx(15), fy(max(oy + 4, t - 6)), fx(width - 15), fy(min(oy + h - 4, b + 6))]})
    return out


def scheme_regions(path, wanted):
    """wanted: {question number: section letter}. Returns {n: {'levels': [...], 'indicative': [...]}}."""
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        rows = rows_of(pdf)
    level_heads = [(i, {m.group(1), m.group(2)} - {None}) for i, r in enumerate(rows) if (m := LEVELS.match(r['text']))]
    first_indicative = next(i for i, r in enumerate(rows) if INDICATIVE.match(r['text']) or r['text'].startswith('Question Indicative content'))
    level_heads = [(i, s) for i, s in level_heads if i < first_indicative]
    levels = {}
    for k, (i, letters) in enumerate(level_heads):
        end = level_heads[k + 1][0] if k + 1 < len(level_heads) else first_indicative
        for letter in letters:
            levels[letter] = regions(rows[i:end])
    # Question blocks: a row starting with the question number in the left "Question" column.
    heads, column = [], None
    for i in range(first_indicative, len(rows)):
        if rows[i]['text'].startswith('Question Indicative content'):
            column = rows[i]['x0']   # the "Question" column of this table
            continue
        # The 2025 Paper 3 scheme prints its "2" cell twice, extracted as "22".
        m = re.match(r'^(\d)\1?(?:\s+\S|$)', rows[i]['text'])
        if m and column is not None and rows[i]['x0'] < column + 15 and not any(h[1] == m.group(1) for h in heads) and \
                (not heads or int(m.group(1)) > int(heads[-1][1])):
            heads.append((i, m.group(1)))
    headers = [i for i, r in enumerate(rows) if INDICATIVE.match(r['text']) or r['text'].startswith('Question Indicative content')]
    out = {}
    for k, (i, n) in enumerate(heads):
        # A repeated table header can introduce a continuation on a new page.
        # Only stop at one immediately before the next numbered question.
        if k + 1 < len(heads):
            nxt = heads[k + 1][0]
            end = min((s for s in headers if i < s < nxt and nxt - s <= 3), default=nxt)
        else:
            end = next((j for j in range(i + 1, len(rows))
                        if rows[j]['text'].startswith('Pearson Education Limited')), len(rows))
        if n in wanted:
            letter = wanted[n]
            if letter not in levels:
                raise ValueError(f'No level descriptors for Section {letter}: {path}')
            out[n] = {'levels': levels[letter], 'indicative': regions(rows[i:end])}
    with open(path, 'rb') as source:
        source_sha256 = hashlib.sha256(source.read()).hexdigest()
    for n, scheme in out.items():
        for region in scheme['indicative']:
            frame = next(r['frame'] for r in rows if r['page'] == region['page'] - 1)
            top = corrected_indicative_top(source_sha256, n, region['page'], frame)
            if top is not None:
                region['bbox'][1] = top
    missing = [n for n in wanted if n not in out]
    if missing:
        raise ValueError(f'Scheme regions missing for questions {missing}: {path}')
    return out


if __name__ == '__main__':
    wanted = dict(x.split(':') for x in sys.argv[2].split(','))
    r = scheme_regions(sys.argv[1], wanted)
    print(json.dumps({k: {'levels': [x['page'] for x in v['levels']], 'indicative': [x['page'] for x in v['indicative']]} for k, v in r.items()}))

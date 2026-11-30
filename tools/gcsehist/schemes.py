#!/usr/bin/env python3
"""Index OCR J411 mark-scheme regions per question and part.

Every J411 scheme prints each question under a heading "Question N – X marks" (parts:
"Question 6a – 3 marks", "Question 1b – 5 marks"); long questions repeat the heading on a
second page for their indicative content. A unit's scheme runs from the first heading with
its key to the next heading with a different key, a section title, or the back matter
(assessment objective grid, blank pages, contact page).

Question 1(a)-(c) (three 1-mark recall items) has one shared block: each part gets it as
`includes_sibling_rows`. 6(a)/6(b) and 1(a)/1(b) (Norman Conquest 41) have their own blocks
(`part`). SPaG-assessed questions also get OCR's SPaG grid ("High performance ... 0 marks").
"""
import re
import sys

HEAD = re.compile(r'^Question\s+(\d+)\s*([a-c])?\s*\*?\s*[–-]')
STOP = re.compile(r'^(Need to get in touch|Spelling, punctuation and grammar.*\(SPaG\) mark scheme|BLANK PAGE|APPENDIX|Question AO1|Assessment Objectives?\b|Section [AB]:|Mark scheme$|'
                  r'Summary of updates|Copyright Information)', re.I)
HEADER = re.compile(r'^(J411\s*/\s*\d\d\s+Mark Scheme.*|\d{1,2}$)')


def rows_of(pdf):
    out = []
    for pi, page in enumerate(pdf.pages):
        clean = page.filter(lambda o: not (o.get('object_type') == 'char' and o.get('size', 0) > 30))
        words = [w for w in clean.extract_words(x_tolerance=1.5) if 10 < w['top'] < page.height - 10]
        rows = []
        for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
            if rows and abs(rows[-1]['top'] - w['top']) < 3:
                rows[-1]['w'].append(w)
            else:
                rows.append({'top': w['top'], 'w': [w]})
        for r in rows:
            r['w'].sort(key=lambda w: w['x0'])
            text = ' '.join(w['text'] for w in r['w']).strip()
            if HEADER.match(text) and (r['top'] < 60 or r['top'] > page.height - 60):
                continue
            out.append({'page': pi, 'top': r['top'], 'bottom': max(w['bottom'] for w in r['w']), 'text': text,
                        'width': float(page.width), 'height': float(page.height)})
    return out


def regions(rows, pdf=None):
    by_page = {}
    for r in rows:
        b = by_page.setdefault(r['page'], [r['top'], r['bottom'], r['width'], r['height']])
        b[0], b[1] = min(b[0], r['top']), max(b[1], r['bottom'])
    out = []
    for p, (t, b, w, h) in sorted(by_page.items()):
        if pdf is not None:   # tables and boxes drawn below the last text line on the page
            for o in pdf.pages[p].rects + pdf.pages[p].lines:
                if t <= o['top'] <= b + 20 and o['bottom'] < h - 50:
                    b = max(b, min(o['bottom'], b + 20))
        out.append({'page': p + 1, 'bbox': [round(18 / w, 6), round(max(0, t - 6) / h, 6), round((w - 18) / w, 6), round(min(h, b + 6) / h, 6)]})
    return out


def spag_rows(rows, pdf):
    start = next((i for i, r in enumerate(rows) if r['text'].startswith('High performance')), None)
    if start is None:
        # June 2022 J411/41 prints the SPaG grid as a picture on its own page, before the scribe instructions.
        awarding = next((r['page'] for r in rows if r['text'].startswith('Awarding Spelling')), None)
        if awarding is None:
            return None
        page = pdf.pages[awarding - 1]
        if page.images and not any(r['page'] == awarding - 1 for r in rows):
            img = max(page.images, key=lambda i: (i['x1'] - i['x0']) * (i['bottom'] - i['top']))
            return [{'page': awarding - 1, 'top': img['top'], 'bottom': img['bottom'], 'width': float(page.width), 'height': float(page.height)}]
        return None
    if start and 'SPaG' in rows[start - 1]['text'] and rows[start - 1]['page'] == rows[start]['page']:
        start -= 1
    end = start + 1
    while end < len(rows) and rows[end]['page'] == rows[start]['page'] and not re.match(r'^(N\.B\.|Awarding|Question AO1)', rows[end]['text']):
        end += 1
    return rows[start:end]


def scheme_regions(path, wanted, spag=False):
    """wanted: unit keys like '1', '6a', '7'. Returns {key: {'regions': [...], 'scope': ...}} plus '_spag'."""
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        rows = rows_of(pdf)
        # A sample PDF holds the question paper first: start at the scheme itself.
        first = next((i for i, r in enumerate(rows) if HEAD.match(r['text']) and re.search(r'marks', r['text'])), None)
        if first is None:
            raise ValueError(f'No question headings: {path}')
        heads = []
        for i in range(first, len(rows)):
            m = HEAD.match(rows[i]['text'])
            if m:
                heads.append((i, m.group(1) + (m.group(2) or '')))
        blocks = {}
        for k, (i, key) in enumerate(heads):
            if key in blocks:
                continue
            j = k + 1
            while j < len(heads) and heads[j][1] == key:
                j += 1
            nxt = heads[j][0] if j < len(heads) else len(rows)
            end = next((x for x in range(i + 1, nxt) if STOP.match(rows[x]['text'])), nxt)
            blocks[key] = regions(rows[i:end], pdf)
        out = {}
        for key in wanted:
            if key in blocks:
                out[key] = {'regions': blocks[key], 'scope': 'part' if re.search(r'[a-c]$', key) else 'full_question'}
            elif re.search(r'[a-c]$', key) and key[:-1] in blocks:
                out[key] = {'regions': blocks[key[:-1]], 'scope': 'includes_sibling_rows'}
        missing = [k for k in wanted if k not in out]
        if missing:
            raise ValueError(f'Scheme regions missing for {missing}: {path}')
        if spag:
            s = spag_rows(rows[:first] if first else rows, pdf) or spag_rows(rows, pdf)
            if not s:
                raise ValueError(f'SPaG grid not found: {path}')
            out['_spag'] = {'regions': regions(s)}
        return out


if __name__ == '__main__':
    import json
    r = scheme_regions(sys.argv[1], sys.argv[2].split(','), spag=len(sys.argv) > 3)
    print(json.dumps({k: [x['page'] for x in v['regions']] for k, v in r.items()}))

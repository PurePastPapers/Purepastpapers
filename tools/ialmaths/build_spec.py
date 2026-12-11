#!/usr/bin/env python3
"""Build data/specs/EDX_IAL_MATH_YMA01.json from Pearson's IAL Mathematics specification.

Source: Pearson Edexcel International Advanced Subsidiary/Advanced Level in Mathematics,
Further Mathematics and Pure Mathematics specification, Issue 3 (April 2019), public at
qualifications.pearson.com. The build refuses any other file (SHA256 prefix check).

Each unit's "Unit content" table has two columns: "What students need to learn" (a
numbered statement, e.g. "1.4 The discriminant of a quadratic function.", code at the
left margin and wrapped text indented) and "Guidance" (x >= GUIDE_X, left out).
Numbered headings ("1. Algebra and functions") are the topics.

Tree: section = unit (P1 ... D1), topic = numbered heading, point = statement.
Point ids: EDX_IAL_MATH_<UNIT>_<topic>_<n>, e.g. EDX_IAL_MATH_P1_1_4.

    python3 tools/ialmaths/build_spec.py SPEC.pdf
"""
import hashlib
import json
import pathlib
import re
import sys

import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parents[2]
SID = 'EDX_IAL_MATH_YMA01'
SHA = '71351e66d8434cc8'
UNITS = {'P1': ('WMA11', 'Pure Mathematics 1'), 'P2': ('WMA12', 'Pure Mathematics 2'),
         'P3': ('WMA13', 'Pure Mathematics 3'), 'P4': ('WMA14', 'Pure Mathematics 4'),
         'M1': ('WME01', 'Mechanics 1'), 'S1': ('WST01', 'Statistics 1'),
         'D1': ('WDM11', 'Decision Mathematics 1')}
CODE = re.compile(r'^(\d{1,2})\.(\d{1,2})$')
HEADING = re.compile(r'^(\d{1,2})\.$')

# Formulae verified against the source table. PDF extraction can reorder or omit glyphs.
POINT_TEXT_OVERRIDES = {
    ('P3', '2.2'): "Use the trigonometric identities sec² θ = 1 + tan² θ and cosec² θ = 1 + cot² θ.",
    ('P3', '2.3'): "Use double-angle and addition/subtraction formulae for sine, cosine and tangent. Rewrite a cos θ + b sin θ in the form r cos(θ ± α) or r sin(θ ± α).",
    ('P3', '3.1'): "The exponential function e^x and its graph.",
    ('P3', '3.2'): "The natural logarithm ln x, its graph and its inverse relationship to e^x.",
    ('P3', '3.3'): "Estimate the parameters of y = ax^n and y = kb^x using logarithmic graphs.",
    ('P3', '4.1'): "Differentiate e^(kx), ln(kx), sin(kx), cos(kx) and tan(kx), and their sums and differences.",
    ('P3', '4.3'): "Find an inverse derivative using dy/dx = 1/(dx/dy).",
    ('P3', '5.1'): "Integrate e^(kx), 1/x^n, sin(kx) and cos(kx), and their sums and differences.",
    ('P3', '5.2'): "Recognise derivatives when integrating: ∫ f′(x)/f(x) dx = ln(f(x)) + c and ∫ f′(x)[f(x)]^n dx = [f(x)]^(n+1)/(n+1) + c.",
    ('P3', '6.2'): "Approximate solutions of equations by iteration, including recurrence relations of the form xₙ₊₁ = f(xₙ).",
}


def unit_pages(doc):
    """PDF page indices of each unit's content table, from its "<U>.3 Unit content" page
    up to the page before the next unit's first page."""
    starts, firsts = {}, []
    for i, page in enumerate(doc.pages):
        text = page.extract_text() or ''
        m = re.match(r'\s*Unit ([A-Z]{1,2}\d):', text)
        if m and 'Unit description' in text:
            firsts.append((i, m.group(1)))
        for unit in UNITS:
            if re.search(rf'\b{unit}\.3 Unit content', text):
                starts.setdefault(unit, i)
    ends = [i for i, page in enumerate(doc.pages) if (page.extract_text() or '').strip().startswith('Assessment information')]
    out = {}
    for unit, start in starts.items():
        nxt = min([i for i, _ in firsts if i > start] + [i for i in ends if i > start] + [len(doc.pages)])
        out[unit] = range(start, nxt)
    return out


def rows(page, guide_x):
    lines = {}
    for w in page.extract_words():
        if w['top'] > page.height - 60:
            continue
        lines.setdefault(round(w['top'] / 3), []).append(w)
    return [sorted(ws, key=lambda w: w['x0']) for _, ws in sorted(lines.items())]


def parse(doc, pages):
    topics, current, heading, done = [], None, None, False
    for i in pages:
        if done:
            break
        page = doc.pages[i]
        guide = [w['x0'] for w in page.extract_words() if w['text'] == 'Guidance']
        guide_x = min(guide) - 2 if guide else 270
        for full in rows(page, guide_x):
            ws = [w for w in full if w['x0'] < guide_x]
            if not ws:
                continue
            text = ' '.join(w['text'] for w in ws)
            if re.match(r'What students need to learn|.*\.3 Unit content|Pearson Edexcel|and Pure Mathematics', text):
                continue
            first = ws[0]
            if HEADING.match(first['text']) and first['x0'] < 80:
                # Headings span both columns ("... in probability and statistics").
                title = re.sub(r'\s+continued$', '', ' '.join(w['text'] for w in full[1:])).strip()
                if heading and heading['code'] == first['text'][:-1]:
                    continue  # "1. Algebra and functions continued" on the next page
                if heading and int(first['text'][:-1]) < int(heading['code']):
                    done = True
                    break  # numbering restarts: D1's glossary of terms follows its content
                heading = {'code': first['text'][:-1], 'title': title, 'points': [], 'open': True}
                topics.append(heading)
                current = None
                continue
            if CODE.match(first['text']) and first['x0'] < 80 and heading:
                heading['open'] = False
                printed = first['text']
                code = printed if printed.split('.')[0] == heading['code'] else f"{heading['code']}.{len(heading['points']) + 1}"
                current = {'code': code, 'text': ' '.join(w['text'] for w in ws[1:]), 'page': i + 1}
                if code != printed:
                    current['printed_code'] = printed  # S1 prints "5.1" under "6. The Normal distribution"
                heading['points'].append(current)
                continue
            if heading and heading['open'] and current is None and first['x0'] < 100:
                heading['title'] += ' ' + text  # a heading that wraps onto a second line
                continue
            if current and first['x0'] >= 90:
                current['text'] += ' ' + text
    for t in topics:
        for p in t['points']:
            p['text'] = re.sub(r'\s+', ' ', p['text']).strip()
    return topics


def main():
    path = pathlib.Path(sys.argv[1])
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not digest.startswith(SHA):
        raise SystemExit(f'Not the Issue 3 specification ({digest[:16]})')
    sections = []
    with pdfplumber.open(path) as doc:
        for unit, pages in sorted(unit_pages(doc).items(), key=lambda kv: list(UNITS).index(kv[0]) if kv[0] in UNITS else 99):
            if unit not in UNITS:
                continue
            code, name = UNITS[unit]
            topics = []
            for t in parse(doc, pages):
                for p in t['points']:
                    p['text'] = POINT_TEXT_OVERRIDES.get((unit, p['code']), p['text'])
                points = [{'id': f'EDX_IAL_MATH_{unit}_{p["code"].replace(".", "_")}', 'code': f'{unit} {p["code"]}',
                           'title': p['text'].rstrip('.'),
                           'official_reference': {'reference_id': f'IAL-MATHS-ISSUE3-{unit}-{p["code"]}',
                                                  'unit': unit, 'unit_code': code, 'code': p['code'],
                                                  'content_heading': f'{t["code"]}. {t["title"]}',
                                                  'statement': p['text'], 'source_pages': [p['page']],
                                                  **({'printed_code': p['printed_code']} if 'printed_code' in p else {})}}
                          for p in t['points']]
                topics.append({'id': f'EDX_IAL_MATH_{unit}_{t["code"]}', 'code': f'{unit} {t["code"]}',
                               'title': t['title'], 'points': points})
            sections.append({'id': f'EDX_IAL_MATH_{unit}', 'code': unit, 'unit_code': code,
                             'title': f'{unit}: {name}', 'topics': topics})
    spec = {'subject_id': SID, 'specification_version': 'pearson-ial-maths-issue3-2019-04',
            'official_source_url': 'https://qualifications.pearson.com/content/dam/pdf/International%20Advanced%20Level/'
                                   'Mathematics/2018/Specification-and-Sample-Assessment/international-a-level-maths-spec.pdf',
            'order_status': 'verified',
            'official_source': {'title': 'Pearson Edexcel International Advanced Subsidiary/Advanced Level in Mathematics, '
                                         'Further Mathematics and Pure Mathematics specification',
                                'issue': 'Issue 3, April 2019', 'sha256_prefix': SHA,
                                'units': [(u, c, n) for u, (c, n) in UNITS.items()]},
            'point_order': [p['id'] for s in sections for t in s['topics'] for p in t['points']],
            'sections': sections}
    target = ROOT / 'data/specs' / f'{SID}.json'
    target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    for s in sections:
        print(s['code'], len(s['topics']), 'topics', sum(len(t['points']) for t in s['topics']), 'statements')


if __name__ == '__main__':
    main()

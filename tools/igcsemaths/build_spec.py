#!/usr/bin/env python3
"""Build data/specs/EDX_IGCSE_MATH_4MA1.json from Pearson's official 4MA1 specification.

Source: Pearson Edexcel International GCSE in Mathematics (Specification A) (4MA1),
Specification Issue 2, November 2017 (SHA256 d58830e570d58aec...; any other file is refused).
https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/Mathematics%20A/2016/
Specification%20and%20sample%20assessments/international-gcse-in-mathematics-spec-a.pdf

The content is printed twice, once per tier, under the same six sections and the same topic
numbers (1.1 Integers ... 6.3 Probability). The runtime leaves are those 40 topics
(EDX_IGCSE_MATH_1_1 ...), each with its Foundation and Higher statements kept as official text.
A topic with no Foundation content (printed "Higher Tier only") is `tier: "Higher"`; the build
refuses such a tag on a Foundation unit.

    python3 tools/igcsemaths/build_spec.py SPEC.pdf
"""
import hashlib, json, re, sys
from collections import OrderedDict
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
SHA = 'd58830e570d58aec'
SID = 'EDX_IGCSE_MATH_4MA1'
SECTIONS = {'1': 'Numbers and the number system', '2': 'Equations, formulae and identities',
            '3': 'Sequences, functions and graphs', '4': 'Geometry and trigonometry',
            '5': 'Vectors and transformation geometry', '6': 'Statistics and probability'}
SECTION_IDS = {'1': 'NUM', '2': 'EQN', '3': 'FUNC', '4': 'GEOM', '5': 'VECT', '6': 'STAT'}
TOPIC = re.compile(r'([1-6])\.(\d{1,2})')
STATEMENT = re.compile(r'^([A-Z])\s+(.*)$')


def parse(doc, pages):
    topics = OrderedDict()
    current = None  # a topic's statements can continue onto the next page
    for i in pages:
        page = doc[i]
        if 'Students should be taught to' not in page.get_text():
            continue
        notes_x = next((w[0] for w in page.get_text('words') if w[4] == 'Notes'), page.rect.width * 0.62)
        rows = []
        for blk in page.get_text('dict')['blocks']:
            for ln in blk.get('lines', []):
                text = ''.join(s['text'] for s in ln['spans']).strip()
                if text and ln['bbox'][0] < notes_x - 4:
                    rows.append((round(ln['bbox'][1]), ln['bbox'][0], text))
        rows.sort()
        stmt_x = min((x for _, x, s in rows if STATEMENT.match(s) and len(s) > 8), default=page.rect.width * 0.25)
        for y, x, line in rows:
            m = TOPIC.fullmatch(line)
            if m and int(m.group(2)) <= 11 and x < stmt_x - 5:
                current = topics.setdefault(line, {'title': [], 'statements': [], 'see_foundation': False,
                                                   'higher_only_note': False, 'page': i + 1})
                continue
            if current is None:
                continue
            if x < stmt_x - 5:  # topic title column
                if 'Higher Tier only' in line:
                    current['higher_only_note'] = True
                    line = line.replace('Higher Tier only', '').strip()
                if line and not TOPIC.fullmatch(line) and not re.fullmatch(r'\d+', line) \
                        and not line.startswith(('Pearson Edexcel', 'Specification', 'AO')):
                    current['title'].append(line)
                continue
            if line.startswith('See Foundation Tier'):
                current['see_foundation'] = True
                continue
            s = STATEMENT.match(line)
            if s and len(s.group(2)) > 6:
                current['statements'].append(f'{s.group(1)} {s.group(2)}')
            elif current['statements'] and line and line[0].islower():  # wrapped statement line
                current['statements'][-1] += ' ' + line
    for v in topics.values():
        v['title'] = ' '.join(v['title']).strip()
        # A section's heading prints in the title column under its last topic.
        for heading in SECTIONS.values():
            if v['title'].endswith(' ' + heading):
                v['title'] = v['title'][:-len(heading) - 1]
    return topics


def main():
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest()[:16] != SHA:
        raise SystemExit('not the verified 4MA1 specification (Issue 2, November 2017)')
    doc = fitz.open(str(path))
    found = {tier: parse(doc, range(lo, hi)) for tier, (lo, hi) in (('Foundation', (15, 34)), ('Higher', (34, 50)))}
    codes = sorted(set(found['Foundation']) | set(found['Higher']), key=lambda c: tuple(int(x) for x in c.split('.')))
    sections = []
    for sec, title in SECTIONS.items():
        topics = []
        for code in [c for c in codes if c.split('.')[0] == sec]:
            f, h = found['Foundation'].get(code), found['Higher'].get(code)
            higher_only = not f or not f['statements']  # printed 'Higher Tier only' in the Foundation content
            point = {'id': f'{SID[:-5]}_{code.replace(".", "_")}', 'code': code, 'title': (h or f)['title'],
                     'official_reference': {'reference_id': f'4MA1-ISSUE2-{code}', 'code': code,
                                            'content_heading': f'{sec}: {title}',
                                            'foundation_statements': [] if higher_only else f['statements'],
                                            'higher_statements': (f['statements'] if h and h['see_foundation'] else []) + (h['statements'] if h else []),
                                            'source_pages': sorted({x['page'] for x in (f, h) if x})}}
            if higher_only:
                point['tier'] = 'Higher'
            topics.append(point)
        sections.append({'id': f'{SID[:-5]}_{SECTION_IDS[sec]}', 'code': sec, 'title': title,
                         'topics': [{'id': f'{SID[:-5]}_{SECTION_IDS[sec]}_ALL', 'code': sec, 'title': title, 'points': topics}]})
    spec = {'subject_id': SID, 'specification_version': 'pearson-4ma1-issue2-2017-11',
            'official_source_url': 'https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/Mathematics%20A/2016/'
                                   'Specification%20and%20sample%20assessments/international-gcse-in-mathematics-spec-a.pdf',
            'order_status': 'verified',
            'official_source': {'title': 'Pearson Edexcel International GCSE in Mathematics (Specification A) (4MA1) specification',
                                'issue': 'Issue 2, November 2017', 'sha256_prefix': SHA,
                                'papers': [('1F', 'Paper 1 Foundation'), ('2F', 'Paper 2 Foundation'),
                                           ('1H', 'Paper 1 Higher'), ('2H', 'Paper 2 Higher')]},
            'point_order': [p['id'] for s in sections for t in s['topics'] for p in t['points']],
            'sections': sections}
    target = ROOT / 'data/specs' / f'{SID}.json'
    target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    pts = spec['point_order']
    print(target.relative_to(ROOT), len(pts), 'topics;', 'Higher only:',
          [p['code'] for s in sections for t in s['topics'] for p in t['points'] if p.get('tier') == 'Higher'])


if __name__ == '__main__':
    main()

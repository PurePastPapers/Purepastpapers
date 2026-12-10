#!/usr/bin/env python3
"""Build data/specs/EDX_IGCSE_HIST_4HI1.json from the Pearson International GCSE History specification.

Options: Paper 1 depth studies 1-8 (codes D1-D8), Paper 2 historical investigations A1-A5 and
breadth studies in change B1-B8. Each option's numbered key topics (left column) become the
spec points, with the right-column content as the statement: ids EDX_IGCSE_HIST_<option>_<n>,
codes like "D3.4" or "B2.5". The layout text (pdftotext -layout) is two columns; the content
column starts where the first key-topic line has a run of 3+ spaces.

    python3 tools/igcsehist/build_spec.py SPEC_PDF
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SID = 'EDX_IGCSE_HIST_4HI1'
URL = ('https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/History/2017/'
       'specification-and-sample-assessments/int-gcse-history-specification.pdf')
FOOT = re.compile(r'Pearson Edexcel International GCSE in History|Issue \d+ – |^\s*\d{1,2}\s*$')
SECTIONS = [('P1', 'Paper 1: Depth Studies', 'D'), ('P2A', 'Paper 2 Section A: Historical Investigation', 'A'),
            ('P2B', 'Paper 2 Section B: Breadth Studies in Change', 'B')]


def parse(text):
    lines = text.replace('\f', '').splitlines()
    start = next(i for i, l in enumerate(lines) if 'What students need to study' in l) - 3
    known = {}  # the option lists in the content overviews ("1   The French Revolution, c1780–99")
    for i, l in enumerate(lines):
        if re.match(r'^Students must study', l.strip()):
            for l2 in lines[i + 1:i + 12]:
                m = re.match(r'^\s*(\d|[AB]\d)\s+(\S.*?)\.?\s*$', l2)
                if m:
                    known.setdefault(m.group(1), m.group(2))
    options, cur, topic, col = [], None, None, None
    i = start
    while i < len(lines):
        line = lines[i]
        if re.match(r'^\s*3\s+Assessment information', line) or re.match(r'^Assessment information', line.strip()):
            break
        if re.match(r'^Paper 2: Investigation', line.strip()):
            cur, topic = None, None
        if FOOT.search(line) or not line.strip():
            i += 1
            continue
        m = re.match(r'^\s{0,6}(\d|[AB]\d)\s+(\S.*?)\s*$', line)
        if m:
            # option heading: followed (within 3 lines, title may wrap) by "What students need to study"
            look = [l for l in lines[i + 1:i + 20] if l.strip()]
            j = next((k for k, l in enumerate(look[:14]) if 'What students need to study' in l), None)
            if j is not None and known.get(m.group(1), '#')[:20] == m.group(2)[:20] and not any(re.match(r'^\s{0,8}(\d|[AB]\d)\s+\S', l) for l in look[:j]):
                title = ' '.join([m.group(2)] + ([l.strip() for l in look[:j]] if j <= 2 else []))
                code = m.group(1)
                code = code if code[0] in 'AB' else 'D' + code
                cur = {'code': code, 'title': known[m.group(1)].replace('league', 'League').replace(',1900', ', 1900'), 'topics': []}
                options.append(cur)
                topic, col = None, None
                i += 1 + lines[i + 1:].index(next(l for l in lines[i + 1:] if 'What students need to study' in l)) + 1
                continue
        if cur is not None:
            m = re.match(r'^(\s{0,8}(\d)\s{2,})(\S.*?)(\s{3,})(\S.*)$', line)
            if m and (not cur['topics'] or int(m.group(2)) == len(cur['topics']) + 1):
                col = len(m.group(1)) + len(m.group(3)) + len(m.group(4))
                topic = {'n': int(m.group(2)), 'left': [m.group(3).strip()], 'right': [m.group(5).strip()]}
                cur['topics'].append(topic)
            elif topic:
                left, right = line[:col].strip(), line[col:].strip()
                if left:
                    topic['left'].append(left)
                if right:
                    topic['right'].append(right)
        i += 1
    return options


def main():
    pdf = Path(sys.argv[1])
    data = pdf.read_bytes()
    text = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], capture_output=True, text=True).stdout
    issue = re.search(r'Issue (\d+) – (\w+ \d{4})', text)
    options = parse(text)
    codes = [o['code'] for o in options]
    expect = [f'D{n}' for n in range(1, 9)] + [f'A{n}' for n in range(1, 6)] + [f'B{n}' for n in range(1, 9)]
    if codes != expect:
        raise SystemExit(f'unexpected options {codes}')
    sections, order = [], []
    for scode, stitle, prefix in SECTIONS:
        topics = []
        for o in options:
            if o['code'][0] != prefix:
                continue
            if len(o['topics']) < 4:
                raise SystemExit(f"{o['code']}: only {len(o['topics'])} key topics")
            points = []
            for t in o['topics']:
                name = re.sub(r'\s+', ' ', ' '.join(t['left'])).strip()
                body = re.sub(r'\s+', ' ', ' '.join(t['right'])).strip()
                body = re.sub(r'(\w)- (\w)', r'\1-\2', body)
                code = f"{o['code']}.{t['n']}"
                pid = f"EDX_IGCSE_HIST_{o['code']}_{t['n']}"
                points.append({'id': pid, 'code': code, 'title': name,
                               'official_reference': {'reference_id': f'EDX_IGCSE_HIST-{code}', 'code': code,
                                                      'content_heading': f"{o['code']} {o['title']}: {name}",
                                                      'statement': body}})
                order.append(pid)
            topics.append({'code': o['code'], 'title': f"{o['code']} {o['title']}", 'id': f"EDX_IGCSE_HIST_T{o['code']}",
                           'points': points})
        sections.append({'code': scode, 'title': stitle, 'id': f'EDX_IGCSE_HIST_S{scode}', 'topics': topics})
    spec = {'subject_id': SID, 'specification_version': f"pearson-4hi1-issue{issue.group(1)}",
            'official_source_url': URL, 'order_status': 'verified',
            'official_source': {'title': 'Pearson Edexcel International GCSE in History (4HI1)',
                                'issue': f'Issue {issue.group(1)}, {issue.group(2)}',
                                'sha256_prefix': hashlib.sha256(data).hexdigest()[:16]},
            'point_order': order, 'sections': sections}
    out = ROOT / 'data/specs' / f'{SID}.json'
    out.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    print(out, len(order), 'points')


if __name__ == '__main__':
    main()

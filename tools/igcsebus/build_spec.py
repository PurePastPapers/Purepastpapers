#!/usr/bin/env python3
"""Build data/specs/EDX_IGCSE_BUS_4BS1.json from Pearson's International GCSE Business specification.

Source: Pearson Edexcel International GCSE in Business (4BS1) specification, Issue 2
(February 2026), public at qualifications.pearson.com; other files are refused (SHA256
prefix). The subject content tables have three columns: the subject-content topic
("1.1 Business objectives", left), the numbered point ("1.1.1 Businesses can have several
objectives:") and its bullets (what learners need to study).

Tree: section = the five content sections, topic = x.y, point = x.y.z (the tagging leaf), plus
Appendix 3 quantitative skills as leaves Q.1 (calculation) and Q.2 (interpretation).
Point ids: EDX_IGCSE_BUS_1_1_1.

    python3 tools/igcsebus/build_spec.py SPEC.pdf
"""
import hashlib
import json
import pathlib
import re
import sys

import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parents[2]
SID = 'EDX_IGCSE_BUS_4BS1'
SHA = 'fe492c90db0c52a3'
SECTIONS = {'1': 'Business activity and influences on business', '2': 'People in business',
            '3': 'Business finance', '4': 'Marketing', '5': 'Business operations'}
TOPIC = re.compile(r'^(\d)\.(\d{1,2})$')
POINT = re.compile(r'^(\d)\.(\d{1,2})\.(\d{1,2})$')


def rows(page):
    lines = {}
    for w in page.extract_words():
        if w['top'] > page.height - 70:
            continue  # running footer
        lines.setdefault(round(w['top'] / 3), []).append(w)
    return [sorted(ws, key=lambda w: w['x0']) for _, ws in sorted(lines.items())]


def parse(doc):
    topics, topic, point, started = {}, None, None, False
    for page in doc.pages:
        text = page.extract_text() or ''
        if re.search(r'^\s*\d – (Business activity|People in business|Business finance|Marketing|Business operations)', text, re.M | re.I) \
                and 'Subject content' in text:
            started = True
        elif started and not text.lstrip().startswith('Subject content'):
            break  # content tables have ended (continuation pages repeat the table header)
        if not started:
            continue
        for ws in rows(page):
            first = ws[0]
            line = ' '.join(w['text'] for w in ws)
            if re.match(r'^(Subject content|\d – )', line):
                continue
            title_words = [w for w in ws if w['x0'] < 210]
            body = [w for w in ws if w['x0'] >= 210]
            if title_words and TOPIC.match(title_words[0]['text']):
                code = title_words[0]['text']
                topic = topics.setdefault(code, {'code': code, 'title': ' '.join(w['text'] for w in title_words[1:]), 'points': []})
            elif title_words and topic and not TOPIC.match(title_words[0]['text']) and not point_starts(body):
                topic['title'] += ' ' + ' '.join(w['text'] for w in title_words)  # wrapped topic title
            elif title_words and topic and point_starts(body) and title_words[0]['x0'] > 80:
                topic['title'] += ' ' + ' '.join(w['text'] for w in title_words)
            if body and POINT.match(body[0]['text']):
                point = {'code': body[0]['text'], 'text': ' '.join(w['text'] for w in body[1:]), 'page': doc.pages.index(page) + 1}
                topic['points'].append(point)
            elif body and point:
                point['text'] += ' ' + ' '.join(w['text'] for w in body)
    for t in topics.values():
        t['title'] = re.sub(r'\s+', ' ', t['title']).strip()
        for p in t['points']:
            p['text'] = re.sub(r'\s+', ' ', p['text']).strip()
            # sub-bullets ("o" glyph) land after their item: "advertising o sponsorship o • next"
            p['text'] = re.sub(r' o(?= •|$)', '', p['text'])
            p['text'] = re.sub(r' o (?=\S)', ', ', p['text']).replace(': ,', ':')
    return topics


def point_starts(body):
    return bool(body) and bool(POINT.match(body[0]['text']))


def main():
    path = pathlib.Path(sys.argv[1])
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not digest.startswith(SHA):
        raise SystemExit(f'Not the Issue 2 specification ({digest[:16]})')
    with pdfplumber.open(path) as doc:
        topics = parse(doc)
        doc_pages = [(pg.extract_text() or '').lstrip() for pg in doc.pages]
    sections = []
    for sec, title in SECTIONS.items():
        ts = []
        for code, t in topics.items():
            if code.split('.')[0] != sec:
                continue
            points = [{'id': f'EDX_IGCSE_BUS_{p["code"].replace(".", "_")}', 'code': p['code'],
                       'title': p['text'].split(':')[0].strip().rstrip('.'),
                       'official_reference': {'reference_id': f'4BS1-ISSUE2-{p["code"]}', 'code': p['code'],
                                              'content_heading': f'{t["code"]} {t["title"]}',
                                              'statement': p['text'], 'source_pages': [p['page']]}}
                      for p in t['points']]
            ts.append({'id': f'EDX_IGCSE_BUS_{code.replace(".", "_")}', 'code': code, 'title': t['title'], 'points': points})
        sections.append({'id': f'EDX_IGCSE_BUS_S{sec}', 'code': sec, 'title': title, 'topics': ts})
    # Appendix 3 lists the quantitative skills assessed in both papers (10% of the marks); a
    # percentage change or an average has no content point of its own, so it is tagged here.
    page = next(i for i, pg in enumerate(doc_pages) if pg.startswith('Appendix 3: Quantitative skills')) + 1
    quant = [('Q.1', 'Calculation', 'Calculations in a business context, including: • percentages and percentage changes '
              '• averages • revenue, costs and profit • gross profit margin and net profit margin ratios • average rate of '
              'return • cash-flow forecasts, including total costs, total revenue and net cash flow.'),
             ('Q.2', 'Interpretation', 'Interpretation and use of quantitative data in business contexts to support, inform '
              'and justify business decisions, including: • information from graphs and charts • profitability ratios (gross '
              'profit margin and net profit margin) • financial data, including profit and loss, average rate of return and '
              'cash-flow forecasts • marketing data, including market research data • market data, including market share, '
              'changes in costs and changes in prices.')]
    sections.append({'id': 'EDX_IGCSE_BUS_SQ', 'code': 'Q', 'title': 'Quantitative skills (Appendix 3)', 'topics': [
        {'id': 'EDX_IGCSE_BUS_Q', 'code': 'Q', 'title': 'Quantitative skills', 'points': [
            {'id': f'EDX_IGCSE_BUS_{code.replace(".", "_")}', 'code': code, 'title': title,
             'official_reference': {'reference_id': f'4BS1-ISSUE2-APPENDIX3-{code}', 'code': code,
                                    'content_heading': 'Appendix 3: Quantitative skills', 'statement': text,
                                    'source_pages': [page]}} for code, title, text in quant]}]})
    spec = {'subject_id': SID, 'specification_version': 'pearson-4bs1-issue2-2026-02',
            'official_source_url': 'https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/Business%20Studies/2017/'
                                   'specification-and-sample-assessment/9781446942765-international-gcse-business-specification.pdf',
            'order_status': 'verified',
            'official_source': {'title': 'Pearson Edexcel International GCSE in Business (4BS1) specification',
                                'issue': 'Issue 2, February 2026', 'sha256_prefix': SHA,
                                'papers': [('01', 'Paper 1: Investigating small businesses'), ('02', 'Paper 2: Investigating large businesses')]},
            'point_order': [p['id'] for s in sections for t in s['topics'] for p in t['points']],
            'sections': sections}
    (ROOT / 'data/specs' / f'{SID}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    for s in sections:
        print(s['code'], s['title'], [(t['code'], t['title'], len(t['points'])) for t in s['topics']])
    print(len(spec['point_order']), 'points')


if __name__ == '__main__':
    main()

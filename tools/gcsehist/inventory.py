#!/usr/bin/env python3
"""Inventory and cache OCR's public GCSE History B (SHP) J411 assessment materials for the
owner's route: Crime and Punishment + The Norman Conquest, History Around Us, Viking Expansion
+ Living under Nazi Rule.

Usage: inventory.py PAGE_HTML --sources DIR
  PAGE_HTML: https://www.ocr.org.uk/qualifications/gcse/history-b-schools-history-project-j411-from-2016/assessment/

June 2023 onwards prints the route as the combined components J411/14, /21 and /33. In
November 2021 and June 2022 OCR examined each study as its own shorter component: The Norman
Conquest J411/41, Crime and Punishment J411/52, History Around Us J411/61, Viking Expansion
J411/71 and Living under Nazi Rule J411/83; those are imported under their real codes.
June 2018, June 2019 and November 2020 papers are not on OCR's public page (Teach Cambridge
only) and are recorded as unavailable. Modified-paper ZIPs repeat the same questions and are
not used. Each PDF is fetched once into a cache, checked for a PDF header and recorded with
its SHA-256, size and Last-Modified date (OCR publishes no checksums).
"""
import argparse
import hashlib
import html
import json
import re
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = 'https://www.ocr.org.uk'
TODAY = '2026-11-29'
ROUTE = {'14': 'Crime and Punishment, c.1250 to present with The Norman Conquest, 1065–1087',
         '21': 'History Around Us',
         '33': 'Viking Expansion, c.750–c.1050 with Living under Nazi Rule, 1933–1945',
         '41': 'The Norman Conquest, 1065–1087', '52': 'Crime and Punishment, c.1250 to present',
         '61': 'History Around Us', '71': 'Viking Expansion, c.750–c.1050', '83': 'Living under Nazi Rule, 1933–1945'}
# Examiners' reports for 2025 are shared across components ("J411/14/15/16").
REPORT = re.compile(r'J411/(\d\d)(?:/\d\d)*')


def entries(page):
    h = open(page, encoding='utf-8', errors='replace').read()
    out, series = [], None
    for m in re.finditer(r'<h[34][^>]*>(.*?)</h[34]>|<li[^>]*>(.*?)</li>', h, re.S):
        head, li = m.groups()
        if head:
            text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', head))).strip()
            s = re.match(r'(\d{4}) - (June|November) series', text)
            series = (int(s.group(1)), s.group(2)) if s else ('SAMPLE' if 'Sample assessment' in text else None)
            continue
        a = re.search(r'href=["\'](/Images/[^"\']+)["\']', li or '')
        if not a or series is None:
            continue
        label = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', li))).strip()
        out.append({'series': series, 'label': label, 'url': BASE + a.group(1), 'file_name': a.group(1).rsplit('/', 1)[1]})
    return out


def kind_of(lab, sample):
    if sample:
        return 'sample_paper_and_scheme' if 'Sample' in lab else None
    for prefix, kind in (('Question paper', 'question_paper'), ('Mark scheme', 'mark_scheme'), ("Examiners' report", 'examiner_report')):
        if lab.startswith(prefix):
            return kind
    return None


def fetch(url, target):
    if not target.exists():
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=180) as r:
            data, modified = r.read(), r.headers.get('Last-Modified')
        if data[:5] != b'%PDF-':
            raise SystemExit(f'Not a PDF: {url}')
        target.write_bytes(data)
        target.with_suffix('.meta.json').write_text(json.dumps({'url': url, 'last_modified': modified}))
    data = target.read_bytes()
    meta = json.loads(target.with_suffix('.meta.json').read_text())
    return hashlib.sha256(data).hexdigest(), len(data), meta.get('last_modified')


def cover(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        text = ' '.join((pdf.pages[i].extract_text() or '') for i in range(min(2, len(pdf.pages))))
    marks = re.search(r'(?:total|maximum) mark for this (?:paper|section) is (\d+)', text, re.I)
    hours = re.search(r'(\d) hours? (?:and )?(\d+) minutes|(\d+) hours?\b|(\d+) minutes', text)
    minutes = None
    if hours:
        g = hours.groups()
        minutes = int(g[0]) * 60 + int(g[1]) if g[0] else int(g[2]) * 60 if g[2] else int(g[3])
    return (int(marks.group(1)) if marks else None), minutes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('page', type=Path)
    ap.add_argument('--sources', type=Path, required=True)
    a = ap.parse_args()
    a.sources.mkdir(parents=True, exist_ok=True)
    booklets, skipped = {}, []
    for e in entries(a.page):
        lab, sample = e['label'], e['series'] == 'SAMPLE'
        if e['file_name'].endswith('.zip'):
            skipped.append(lab)
            continue
        kind = kind_of(lab, sample)
        codes = REPORT.search(lab)
        if not kind or not codes:
            skipped.append(lab)
            continue
        comps = [codes.group(1)] + re.findall(r'/(\d\d)', codes.group(0)[8:])
        comp = next((c for c in comps if c in ROUTE), None)
        if comp is None or (sample and comp not in ('14', '21', '33')):
            continue
        sha, size, modified = fetch(e['url'], a.sources / e['file_name'])
        doc = {'availability': 'verified_public_pdf', 'verified_at': TODAY, 'label': lab, 'file_name': e['file_name'],
               'url': e['url'], 'sha256': sha, 'bytes': size, 'last_modified': modified}
        booklets.setdefault((comp, e['series']), {})[kind] = doc
    papers = []
    for (comp, series), docs in sorted(booklets.items(), key=lambda kv: (kv[0][1] == 'SAMPLE', str(kv[0][1]), kv[0][0])):
        sample = series == 'SAMPLE'
        if sample:
            d = docs['sample_paper_and_scheme']
            docs = {'question_paper': {**d, 'contains': 'question paper and mark scheme'},
                    'mark_scheme': {**d, 'contains': 'question paper and mark scheme'}}
            pid = f'OCR_J411_SAMPLE_{comp}'
        else:
            pid = f'OCR_J411_{series[0]}_{series[1].upper()}_{comp}'
        marks, minutes = cover(a.sources / docs['question_paper']['file_name'])
        paper = {'paper_id': pid, 'component': comp, 'component_title': ROUTE[comp], 'year': None if sample else series[0],
                 'series': 'Sample' if sample else series[1], 'is_sample': sample, 'max_marks': marks,
                 'duration_minutes': minutes, 'documents': docs}
        missing = [k for k in ('question_paper', 'mark_scheme', 'examiner_report') if k not in docs and not (sample and k == 'examiner_report')]
        if missing:
            paper['unavailable'] = missing
        papers.append(paper)
    out = {'qualification': 'J411', 'checked_at': TODAY,
           'evidence_method': "OCR's public GCSE History B (SHP) J411 assessment page; PDFs from www.ocr.org.uk/Images/, checked for a PDF header and recorded with SHA-256, size and Last-Modified.",
           'route': 'Crime and Punishment + The Norman Conquest (14), History Around Us (21), Viking Expansion + Living under Nazi Rule (33); Nov 2021 and June 2022 as 41, 52, 61, 71, 83.',
           'unavailable': [{'paper_id': f'OCR_J411_{y}_{s}_{c}', 'reason': "not on OCR's public assessment page (Teach Cambridge login only); never fetched from elsewhere"}
                           for y, s in ((2018, 'JUNE'), (2019, 'JUNE'), (2020, 'AUTUMN')) for c in ('14', '21', '33')],
           'papers': papers, 'skipped_labels': sorted(set(skipped))}
    target = REPO / 'data/imports/gcsehist/inventory/j411-inventory.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    for p in papers:
        print(p['paper_id'], p['max_marks'], p['duration_minutes'], sorted(p['documents']), p.get('unavailable', ''))


if __name__ == '__main__':
    main()

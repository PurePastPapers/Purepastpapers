#!/usr/bin/env python3
"""Build the source inventory for OCR Cambridge Nationals Sport Studies (J829) and
Sport Science (J828), examined units R184 and R180.

Usage: inventory.py SOURCES_DIR
  SOURCES_DIR holds OCR's two public assessment pages, saved as
  sport-studies-level-1-2-j829.html and sport-science-level-1-2-j828.html, and every PDF
  they link under its OCR file name. Writes data/imports/cnat/inventory.json.

Scope (owner, 29 November 2026: "Both"): the one externally examined unit of each
qualification. The NEA units (R185-R187, R181-R183) are moderated coursework and are
not practice questions. Every public live series of the 2022 specification (first exams
January 2024) plus OCR's sample assessment material (one PDF holding paper and scheme).
OCR's January 2024 series also lists the last paper of the legacy specification
(R051, J803/J813); it is not current specification and is not used.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import pdfplumber

REPO = Path(__file__).resolve().parents[2]
BASE = 'https://www.ocr.org.uk'
PAGES = {
    'sport-studies-level-1-2-j829': {
        'subject_id': 'OCR_GCSE_SPORT_J829', 'stem': 'OCR_J829', 'unit': 'R184', 'unit_title': 'Contemporary issues in sport',
        'key': 'contemporary-issues-in-sport', 'report_key': 'sport-studies', 'sample': '610867-contemporary-issues-in-sport.pdf',
        'official': 'https://www.ocr.org.uk/qualifications/cambridge-nationals/sport-studies-level-1-2-j829/assessment/'},
    'sport-science-level-1-2-j828': {
        'subject_id': 'OCR_GCSE_SPORT_J828', 'stem': 'OCR_J828', 'unit': 'R180',
        'unit_title': 'Reducing the risk of sports injuries and dealing with common medical conditions',
        'key': 'reducing-the-risk-of-sports-injuries', 'report_key': 'sport-science',
        'sample': '610866-reducing-the-risk-of-sports-injuries-and-dealing-with-common-medical-conditions.pdf',
        'official': 'https://www.ocr.org.uk/qualifications/cambridge-nationals/sport-science-level-1-2-j828/assessment/'},
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def series_links(html):
    """{'2025 - June series': [(href, label), ...]} in page order."""
    out, current = {}, None
    for m in re.finditer(r'<h[2-5][^>]*>(.*?)</h[2-5]>|href="(/Images/[^"]+\.pdf)"[^>]*>(.*?)</a>', html, re.S):
        if m.group(1) is not None:
            heading = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            current = heading if re.fullmatch(r'\d{4} - \w+ series|Sample assessment materials', heading) else None
            if current:
                out[current] = []
        elif current:
            out[current].append((m.group(2), re.sub(r'<[^>]+>|\s+', ' ', m.group(3)).strip()))
    return out


def cover(path):
    with pdfplumber.open(path) as pdf:
        text = ' '.join((pdf.pages[i].extract_text() or '') for i in range(2))
        pages = len(pdf.pages)
    if not re.search(r'\bR\d{3}\b', text):
        # The legacy R051 paper's cover text is interleaved with its barcode watermark in
        # pdfplumber; poppler reads it in order.
        import subprocess
        text += ' ' + subprocess.run(['pdftotext', '-l', '2', str(path), '-'], capture_output=True, text=True).stdout
    total = re.search(r'total mark for this paper is (\d+)', text)
    hours = re.search(r'Time allowed:\s*(?:(\d) hours?)?\s*(?:(\d+) minutes)?', text)
    minutes = (int(hours.group(1) or 0) * 60 + int(hours.group(2) or 0)) if hours else None
    date = re.search(r'(Monday|Tuesday|Wednesday|Thursday|Friday) (\d{1,2} \w+ \d{4})', text)
    unit = re.search(r'\b(R\d{3})(?:/01)?\b', text)
    return {'max_marks': int(total.group(1)) if total else None, 'duration_minutes': minutes,
            'exam_date': date.group(2) if date else None, 'page_count': pages, 'printed_unit': unit.group(1) if unit else None}


def scheme_start(path):
    """First page of the mark scheme in a sample PDF that holds paper then scheme."""
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            if re.search(r'MARK SCHEME|Mark Scheme SAM', page.extract_text() or ''):
                return i + 1
    raise ValueError('No mark scheme in sample PDF')


def doc(sources, href, label):
    name = href.rsplit('/', 1)[1]
    return {'url': BASE + href, 'file_name': name, 'sha256': sha(sources / name), 'label': label}


def main():
    sources = Path(sys.argv[1])
    papers, not_used = [], []
    for page, meta in PAGES.items():
        links = series_links((sources / f'{page}.html').read_text())
        for heading, items in links.items():
            if heading == 'Sample assessment materials':
                href = next(h for h, _ in items if h.endswith(meta['sample']))
                d = doc(sources, href, 'Sample assessment material')
                info = cover(sources / d['file_name'])
                assert info['printed_unit'] == meta['unit'], page
                papers.append({'paper_id': f"{meta['stem']}_SAMPLE_{meta['unit']}", 'subject_id': meta['subject_id'],
                               'unit': meta['unit'], 'unit_title': meta['unit_title'], 'year': None, 'series': 'Sample',
                               'is_official_sample': True, **info,
                               'scheme_start_page': scheme_start(sources / d['file_name']),
                               'documents': {'question_paper': d, 'mark_scheme': d}, 'official_page': meta['official']})
                continue
            m = re.fullmatch(r'(\d{4}) - (January|June) series', heading)
            year, series = int(m.group(1)), m.group(2)
            qps = [(h, l) for h, l in items if re.search(rf'question-paper-{meta["key"]}', h)]
            mss = [(h, l) for h, l in items if re.search(rf'mark-scheme-{meta["key"]}', h)]
            reports = [(h, l) for h, l in items if re.search(rf'examiners-report-{meta["report_key"]}', h)]
            current = []
            for h, l in qps:
                d = doc(sources, h, l)
                info = cover(sources / d['file_name'])
                if info['printed_unit'] != meta['unit']:
                    not_used.append(f"{series} {year} {info['printed_unit']} ({d['url']}): legacy specification paper, not the 2022 specification.")
                    continue
                current.append((d, info))
            if not current:
                continue
            [(qp, info)] = current
            # The scheme for this unit is the one whose cover names the same unit.
            ms = None
            for h, l in mss:
                d = doc(sources, h, l)
                with pdfplumber.open(sources / d['file_name']) as pdf:
                    if meta['unit'] in (pdf.pages[0].extract_text() or ''):
                        ms = d
            docs = {'question_paper': qp, 'mark_scheme': ms}
            if reports:
                docs['examiner_report'] = doc(sources, *reports[0])
            pid = f"{meta['stem']}_{year}_{series.upper()}_{meta['unit']}"
            papers.append({'paper_id': pid, 'subject_id': meta['subject_id'], 'unit': meta['unit'], 'unit_title': meta['unit_title'],
                           'year': year, 'series': series, 'is_official_sample': False, **info,
                           'documents': docs, 'official_page': meta['official']})
    for p in papers:
        print(p['paper_id'], p['max_marks'], p['duration_minutes'], sorted(p['documents']))
    papers.sort(key=lambda p: p['paper_id'])
    out = {'format': 'cnat-inventory-v1', 'checked_at': '2026-11-29', 'papers': papers,
           'not_public': [
               'January 2026 and June 2026 papers are not yet on OCR\'s public assessment pages.',
               'The 2022 specification was first examined in January 2024; there are no earlier live papers.',
           ],
           'not_used': not_used + [
               'NEA units (Sport Studies R185, R186, R187; Sport Science R181, R182, R183) are moderated coursework, not exam questions.',
               'Modified-paper versions and Teach Cambridge (login) resources were not used.',
           ]}
    target = REPO / 'data/imports/cnat/inventory.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(len(papers), 'papers')


if __name__ == '__main__':
    main()

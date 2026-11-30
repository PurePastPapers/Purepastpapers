#!/usr/bin/env python3
"""Build the source inventory for OCR Cambridge Technical Level 3 Business and Sport.

Usage: inventory.py SERIES_JSON SOURCES_DIR
  SERIES_JSON: {page: {"2025 - June series": [[href, label], ...]}} scraped from OCR's
  public Level 3 assessment pages (tools/ctec/scrape.py). SOURCES_DIR holds the PDFs
  under their OCR file names. Writes data/imports/ctec/inventory.json.

Scope (owner's school route, Extended Certificate): Business Units 1, 2 and 3; Sport
Units 1 and 3. Every public live series from January 2021 (the earliest OCR lists)
to June 2025. Modified-paper ZIPs repeat the same questions and are not used.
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
    'business': ('OCR_L3_BUS_CTEC', 'OCR_CTECBUS', 'https://www.ocr.org.uk/qualifications/cambridge-technicals/business/assessment/',
                 [('U1', 'the-business-environment', 'The business environment', 1),
                  ('U2', 'working-in-business', 'Working in business', 2)]),
    'sport-and-physical-activity': ('OCR_L3_SPORT_CTEC', 'OCR_CTECSPORT',
                 'https://www.ocr.org.uk/qualifications/cambridge-technicals/sport-and-physical-activity/assessment/',
                 [('U1', 'body-systems-and-the-effects-of-physical-activity', 'Body systems and the effects of physical activity', 1),
                  ('U3', 'sports-organisation-and-development', 'Sports organisation and development', 3)]),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def kind(href):
    name = href.rsplit('/', 1)[1]
    if 'question-paper' in name:
        if re.search(r'insert|resource-booklet', name):
            return 'insert'
        if 'pre-release' in name:
            return 'pre_release'
        return 'question_paper'
    if 'mark-scheme' in name:
        return 'mark_scheme'
    if 'examiners-report' in name:
        return 'examiner_report'
    return None


def cover(path):
    with pdfplumber.open(path) as pdf:
        text = ' '.join((pdf.pages[i].extract_text() or '') for i in range(min(2, len(pdf.pages))))
        pages = len(pdf.pages)
    total = re.search(r'total mark for this paper is (\d+)', text)
    hours = re.search(r'Time allowed:\s*(?:(\d) hours?)?\s*(?:(\d+) minutes)?', text)
    minutes = (int(hours.group(1) or 0) * 60 + int(hours.group(2) or 0)) if hours else None
    date = re.search(r'(Monday|Tuesday|Wednesday|Thursday|Friday) (\d{1,2} \w+ \d{4})', text)
    return {'max_marks': int(total.group(1)) if total else None, 'duration_minutes': minutes,
            'exam_date': date.group(2) if date else None, 'page_count': pages}


def main():
    series_json, sources = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    papers = []
    for page, (subject, stem, official, units) in PAGES.items():
        for heading, items in series_json[page].items():
            m = re.fullmatch(r'(\d{4}) - (January|June) series', heading)
            if not m or int(m.group(1)) < 2021:
                continue
            year, series = int(m.group(1)), m.group(2)
            for code, key, title, number in units:
                docs = {}
                for href, label in items:
                    name = href.rsplit('/', 1)[1]
                    if not name.endswith('.pdf') or not re.search(rf'-(question-paper|mark-scheme|examiners-report)-{key}', name):
                        continue
                    k = kind(href)
                    path = sources / name
                    entry = {'url': BASE + href, 'file_name': name, 'sha256': sha(path), 'label': label}
                    if k in docs:
                        if docs[k]['sha256'] == entry['sha256']:
                            docs[k].setdefault('duplicate_urls', []).append(entry['url'])   # OCR lists one file twice (June 2025 Unit 1)
                            continue
                        raise SystemExit(f'Two different {k} files for {heading} {code}')
                    docs[k] = entry
                if 'question_paper' not in docs:
                    continue
                info = cover(sources / docs['question_paper']['file_name'])
                pid = f'{stem}_{year}_{series.upper()}_{code}'
                papers.append({'paper_id': pid, 'subject_id': subject, 'unit': code, 'unit_number': number,
                               'unit_title': title, 'year': year, 'series': series, **info,
                               'documents': docs, 'official_page': official})
                missing = [k for k in ('mark_scheme', 'examiner_report') if k not in docs]
                print(pid, info['max_marks'], info['duration_minutes'], sorted(docs), ('MISSING ' + ','.join(missing)) if missing else '')
    papers.sort(key=lambda p: p['paper_id'])
    out = {'format': 'ctec-inventory-v1', 'checked_at': '2026-11-29', 'papers': papers,
           'not_public': [
               'June 2021: OCR lists no Level 3 question papers for this series.',
               'Series before January 2021 are not on OCR\'s public assessment pages; login routes were not used.',
               'January 2026 and June 2026 papers are not yet published (OCR past paper schedule: early March and early August 2027).',
               'Sport Unit 3 January 2021: OCR lists no examiners\' report.',
           ],
           'not_used': ['Modified-paper ZIPs (same questions, accessibility formats).',
                        'Business Unit 3 Business decisions is an optional exam the school does not sit (owner, 29 November 2026).',
                        'Business Units 4 and above and Sport Unit 2 and above are internally assessed (moderated) or outside the school route.']}
    target = REPO / 'data/imports/ctec/inventory.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(len(papers), 'papers')


if __name__ == '__main__':
    main()

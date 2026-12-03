#!/usr/bin/env python3
"""Build scoped feedback using the maintained Pearson report extraction engine."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re

import fitz
from PIL import Image

from inventory import discover, write_json
from extract import CHOOSE, GROUPS
from spec import SUBJECT

ROOT = Path(__file__).resolve().parents[2]
ENGINE = spec_from_file_location('ppp_report_extract', ROOT / 'tools/reports/extract.py')
reports = module_from_spec(ENGINE)
ENGINE.loader.exec_module(reports)

# These layouts use bare option labels or run headings into the full essay text.
# An allowlist of exact printed page/part boundaries avoids picking up references
# to another question inside a paragraph.
SPECIAL = {
    'EDX_9PL0_2020_OCTOBER_3A': {'1a': 3, '1b': 3, '2': 5, '3a': 7, '3b': 15, '3c': 20},
    'EDX_9PL0_2020_OCTOBER_3B': {'1a': 3, '1b': 5, '2': 7, '3a': 9, '3b': 11, '3c': 13},
    'EDX_9PL0_2021_NOVEMBER_3A': {'1a': 3, '1b': 3, '2': 4, '3a': 7, '3b': 10, '3c': 13},
}


# Visually verified heading pages in two Type 3 font PDFs. In the Global
# report, x/y labels are commentary on paired example scripts, not printed
# assessment subparts. Both example sections target the original essay.
RASTER_SECTIONS = {
    'EDX_9PL0_2024_JUNE_01': [
        ('1a', 'Question 1(a)', 4), ('1b', 'Question 1(b)', 16),
        ('2a', 'Question 2(a)', 31), ('2b', 'Question 2(b)', 40),
        ('3a', 'Question 3(a)', 53), ('3b', 'Question 3(b)', 63),
    ],
    'EDX_9PL0_2024_JUNE_3B': [
        ('1a', 'Question 1(a)', 4), ('1b', 'Question 1(b)', 11), ('2', 'Question 2', 18),
        ('3a', 'Question 3(a)(x)', 25), ('3a', 'Question 3(a)(y)', 33),
        ('3b', 'Question 3(b)(x)', 38), ('3b', 'Question 3(b)(y)', 39),
        ('3c', 'Question 3(c)(x)', 54), ('3c', 'Question 3(c)(y)', 62),
    ],
}


def raster_report(path, paper_id, expected):
    sections = []
    seen = set()
    with fitz.open(path) as document:
        for key, heading, number in RASTER_SECTIONS[paper_id]:
            source = document[number - 1]
            pixmap = source.get_pixmap(matrix=fitz.Matrix(1.65, 1.65), colorspace=fitz.csRGB)
            image = Image.frombytes('RGB', (pixmap.width, pixmap.height), pixmap.samples)
            image_path = f'edexcelpolitics/img/{paper_id}_P{number:02}.webp'
            target = ROOT / 'data/reports' / image_path
            target.parent.mkdir(parents=True, exist_ok=True)
            image.save(target, lossless=True)
            sections.append({
                'id': f'p{number}', 'heading': heading, 'pages': [number],
                'targets': [{'q': key[0], 'part': f'({key[1]})' if len(key) > 1 else ''}],
                'img': [{'src': image_path, 'w': image.width, 'h': image.height}],
                'paras': [{'k': 'p', 't': f'Original Pearson examiner feedback on PDF page {number}.'}],
            })
            seen.add(key)
        if seen != expected:
            raise ValueError(f'{paper_id}: incomplete reviewed report scope {seen ^ expected}')
        return len(document), sections, seen


def scope_headings(pages, paper_id, expected):
    allowed = SPECIAL.get(paper_id)
    for page in pages:
        extra = []
        number = page['number']
        for line in page['lines']:
            raw = line['text'].strip()
            m = re.match(r'^(?:Q(?:uestion)?\s*)?(\d)\s*\(?([abc])?\)?\s*[.:]?\s*(.*)$', raw, re.I)
            if not m:
                continue
            q, suffix, tail = m.groups()
            key = q + (suffix or '').lower()
            if key not in expected:
                continue
            explicit = raw.lower().startswith('q')
            if allowed:
                if allowed.get(key) != number or (tail and not explicit):
                    continue
                if tail and not re.match(r'^(?:was|prompted)\b', tail, re.I):
                    continue
            elif paper_id == 'EDX_9PL0_2022_JUNE_01':
                if not re.match(r'^(?:Using|Evaluate|To what)\b', tail, re.I):
                    continue
            else:
                continue
            suffix_label = f'({suffix.lower()})' if suffix else ''
            if allowed and tail:
                # Preserve the report's opening prose following the run-in label.
                position = line.copy()
                position['text'] = f'Question {q}{suffix_label}'
                position['bold'] = True
                position['top'] -= .5
                extra.append(position)
                continue
            line['text'] = f'Question {q}{suffix_label}'
            line['bold'] = True
        page['lines'].extend(extra)


def recover_plain_headings(pages, path, expected):
    # Some PDF text blocks place a plain question label next to previous
    # prose. Read the unmerged line bounding boxes and mark genuine headings.
    with fitz.open(path) as document:
        for pdf_page, page in zip(document, pages, strict=True):
            for block in pdf_page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
                for line in block.get('lines', []):
                    text = ''.join(span['text'] for span in line['spans']).strip()
                    target = reports.parse_heading(text)
                    if not target or not text.startswith('Question '):
                        continue
                    if not all(t['q'] + t['part'].strip('()') in expected for t in target):
                        continue
                    x0, y0, x1, y1 = line['bbox']
                    converted_top = y0 * page['height'] / pdf_page.rect.height
                    # Skip an existing exact heading. Entire XML lines are often
                    # merged only for centred headings printed on a shared page.
                    existing = next((row for row in page['lines'] if row['text'] == text
                                     and abs(row['top'] - converted_top) < 12), None)
                    if existing:
                        existing['bold'] = True
                        continue
                    page['lines'].append({'text': text, 'bold': True, 'size': 16,
                                          'left': x0 * page['width'] / pdf_page.rect.width,
                                          'top': converted_top, 'width': x1 - x0, 'height': y1 - y0})


def extract_one(cache, paper):
    pid, component = paper['paper_id'], paper['component']
    source = paper['documents'].get('examiner_report', {})
    if source.get('status') != 'verified_public':
        return pid, None, {'status': 'restricted' if source.get('catalogue_status') == 'restricted' else 'not_published'}
    expected = {key for group in GROUPS[component] for key in group}
    if CHOOSE[component] == [1, 2]:
        expected.add('2')
    path = cache / source['file_name']
    mode = 'text'
    if pid in RASTER_SECTIONS:
        page_count, sections, seen = raster_report(path, pid, expected)
        split = {'sections': sections}
        mode = 'page_image'
    else:
        pages = reports.read_layout(path)
        page_count = len(pages)
        if reports.garbled(pages):
            return pid, None, {'status': 'official_pdf_only', 'reason': 'Publisher PDF lacks reliable searchable text.'}
        scope_headings(pages, pid, expected)
        if pid in ('EDX_9PL0_2020_OCTOBER_01', 'EDX_9PL0_2021_NOVEMBER_02'):
            recover_plain_headings(pages, path, expected)
        split = reports.split_report(pages)
        seen = set()
        clean = []
        for section in split['sections']:
            keys = [target['q'] + target['part'].strip('()') for target in section['targets']]
            if not all(k in expected or k in {e[0] for e in expected} for k in keys):
                continue
            clean.append(section)
            seen.update(keys)
        split['sections'] = clean
    status = 'integrated' if seen == expected else 'partially_integrated'
    if not split['sections']:
        return pid, None, {'status': 'official_pdf_only', 'reason': 'No unambiguous question headings extracted.'}
    record = {
        'format': reports.FORMAT, 'extractor_version': reports.EXTRACTOR_VERSION,
        'paper_id': pid, 'subject_id': SUBJECT, 'source_url': source['url'], 'source_sha256': source['sha256'],
        'source_pages': page_count, 'source_kind': 'examiner_report', 'coverage_status': status,
        'note': ('Lossless image of the opening page for each verified essay or example section. Follow the original PDF for continuation.'
                 if mode == 'page_image' else
                 'Official examiner report text, split on question headings. Follow the original page link for candidate responses.'),
        **split,
    }
    return pid, record, {'status': status, 'mode': mode, 'scoped_options': sorted(seen & expected), 'unresolved_options': sorted(expected - seen)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=ROOT / '.import-cache/edexcel-politics')
    parser.add_argument('--only', nargs='*', help='Refresh specified papers in the existing report fragments')
    args = parser.parse_args()
    papers = [row for row in discover(args.cache)['papers'] if row['year'] and row['year'] <= 2025 and (not args.only or row['paper_id'] in args.only)]
    import_root = ROOT / 'data/imports/edexcelpolitics'
    index_path = import_root / 'reports-index-fragment.json'
    coverage_path = import_root / 'reports-coverage.json'
    fragment = json.loads(index_path.read_text())['papers'] if args.only else {}
    coverage = json.loads(coverage_path.read_text()) if args.only else {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for pid, record, audit in pool.map(lambda row: extract_one(args.cache, row), papers):
            coverage[pid] = audit
            fragment.pop(pid, None)
            if record:
                location = f'edexcelpolitics/{pid}.json'
                write_json(ROOT / 'data/reports' / location, record)
                fragment[pid] = {'file': location, 'sections': len(record['sections']), 'source_url': record['source_url'],
                                 'source_kind': 'examiner_report'}
            print(pid, audit, flush=True)
    write_json(index_path, {'papers': dict(sorted(fragment.items()))})
    write_json(coverage_path, dict(sorted(coverage.items())))


if __name__ == '__main__':
    main()

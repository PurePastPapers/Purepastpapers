#!/usr/bin/env python3
"""Split OCR H410 examiner reports at their printed question and section headings."""

import argparse
import json
from pathlib import Path
import re

import fitz

from build import IMPORTS, ROOT, SID, QUESTION_TARIFFS, Position, dump, load_source


QUESTION = re.compile(r'Question\s+(\d{1,2})\s*\*?')
SECTION = re.compile(r'Section ([ABC]) overview', re.I)
END = re.compile(r'(?:Paper summary|Summary|Feedback on this resource|Supporting you|Need to get in touch\?)', re.I)
BULLET = re.compile(r'^[•●▪\uf0b7]\s*')


def text_blocks(page):
    return page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']


def get_line(line):
    return re.sub(r'\s+', ' ', ''.join(span['text'] for span in line['spans'])).strip()


def headings(pdf, numbers):
    scoped = []
    exact = []
    for page in pdf:
        for block in text_blocks(page):
            for line in block['lines']:
                title = get_line(line)
                x, y, _, _ = line['bbox']
                if x > 120 or y < 40:
                    continue
                pos = Position(page.number + 1, y)
                section = SECTION.fullmatch(title)
                question = QUESTION.fullmatch(title)
                if section:
                    scoped.append((pos, title, {'section': section[1].upper()}))
                elif question and scoped:
                    exact.append(question[1])
                    scoped.append((pos, title, {'q': question[1]}))
                elif END.fullmatch(title) and exact == numbers:
                    return sorted(scoped), pos
    if exact != numbers:
        raise ValueError(f'{pdf.name}: printed report headings {exact} differ from {numbers}')
    return sorted(scoped), Position(len(pdf), 42)


def slice_report(pdf, start, end):
    pages = []
    paras = []
    figures = []
    exemplar_started = False
    for num in range(start.page, end.page + 1):
        page = pdf[num - 1]
        top = start.top + 9 if num == start.page else 43
        bottom = min(end.top if num == end.page else page.rect.height - 58, page.rect.height - 58)
        if bottom < top:
            continue
        blocks = sorted(text_blocks(page), key=lambda block: block['bbox'][1])
        has_text = False
        exemplar_top = top if exemplar_started else None
        for block in blocks:
            lines = [line for line in block['lines'] if top <= line['bbox'][1] < bottom]
            if not lines:
                continue
            pending = []
            for line in lines:
                value = get_line(line)
                if not value or re.fullmatch(r'\d+|©.*OCR.*|Advance[du] GCE.*', value):
                    continue
                if BULLET.match(value):
                    if pending:
                        paras.append({'k': 'li' if pending[0][0] else 'p', 't': ' '.join(text for _, text in pending)})
                    pending = [(True, BULLET.sub('', value))]
                else:
                    pending.append((False, value))
            if pending:
                paragraph = ' '.join(text for _, text in pending)
                is_example = re.fullmatch(r'Exemplar\s+\d+(?:\s+.*)?', paragraph, re.I)
                if is_example and not exemplar_started:
                    exemplar_top = lines[0]['bbox'][1]
                    exemplar_started = True
                paras.append({'k': 'h' if is_example else 'li' if pending[0][0] else 'p', 't': paragraph})
                has_text = True
        for image in page.get_image_info():
            x0, y0, x1, y1 = image['bbox']
            if exemplar_top is not None and exemplar_top <= y0 < bottom and x1 - x0 > 190 and y1 - y0 > 45:
                if not figures or figures[-1]['page'] != num:
                    figures.append({'kind': 'candidate_response', 'page': num})
        if has_text or figures and figures[-1]['page'] == num:
            pages.append(num)
    return pages, paras, figures


def build_report(record, cache, fetch):
    source = record['documents']['examiner_report']
    pdf_path = load_source(cache, source, fetch)
    numbers = [str(index + 1) for index in range(len(QUESTION_TARIFFS[record['component']]))]
    with fitz.open(pdf_path) as pdf:
        anchors, end = headings(pdf, numbers)
        sections = []
        for index, (position, title, target) in enumerate(anchors):
            stop = anchors[index + 1][0] if index + 1 < len(anchors) else end
            pages, paras, figures = slice_report(pdf, position, stop)
            if not paras:
                raise ValueError(f'{pdf_path.name}: empty commentary for {title}')
            sections.append({'id': f's{index + 1:02}', 'heading': title, 'targets': [target],
                             'pages': sorted({position.page, *pages}), 'paras': paras, 'figures': figures})
        count = len(pdf)
    return {'format': 'examiner-report-text-v1', 'extractor_version': 1, 'paper_id': record['paper_id'],
            'subject_id': SID, 'source_url': source['url'], 'source_sha256': source['sha256'], 'source_pages': count,
            'source_kind': 'examiner_report', 'coverage_status': 'integrated', 'review_status': 'source_scope_checked',
            'note': 'Printed OCR section and question headings define the scope. Candidate-script images link to the source PDF.',
            'sections': sections}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT)
    args = parser.parse_args()
    inventory = json.loads((IMPORTS / 'inventory.json').read_text())
    index = {}
    for record in inventory['papers']:
        if record['documents']['examiner_report']['availability'] != 'public':
            continue
        report = build_report(record, args.cache, args.fetch)
        pid = report['paper_id']
        file = f'ocrfilm/{pid}.json'
        dump(args.output / 'data/reports' / file, report)
        index[pid] = {'file': file, 'sections': len(report['sections']), 'source_url': report['source_url'], 'source_kind': report['source_kind']}
        print(f'{pid}: {len(report["sections"])} scoped sections')
    dump(args.output / 'data/imports/ocrfilm/report-index-fragment.json', index)


if __name__ == '__main__':
    main()

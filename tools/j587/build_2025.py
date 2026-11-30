#!/usr/bin/env python3
"""Build the OCR J587 June 2025 paper groups using the verified PDF cache."""

import argparse
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

import fitz
from PIL import Image

from check_sources import check_source, ROOT


SUBJECT = 'OCR_GCSE_PE_J587'
# One entry per numbered question in booklet order. Multipart questions stay
# together so the student's attempt retains the original instructions and data.
TAGS = {
    '01': [
        '1.1.c', '1.1.a', '1.1.e', '1.1.d', '1.2.a', '1.2.c', '1.1.d',
        '1.1.a 1.1.b', '1.2.a', '1.2.c', '1.1.e', '1.1.d', '1.1.d',
        '1.1.d', '1.1.d 1.1.e', '1.2.b', '1.2.b', '1.2.c', '1.2.c',
        '1.2.b', '1.1.a 1.1.b', '1.2.b 1.1.d 1.1.e', '1.2.c 2.2.a',
    ],
    '02': [
        '2.2.a', '2.2.b', '2.1.a', '2.1.b', '2.1.a', '2.3.a', '2.1.a',
        '2.1.c', '2.1.b', '2.2.b', '2.2.a', '2.2.a', '2.2.a', '2.1.c',
        '2.2.b', '2.3.a', '2.3.a', '2.3.a', '2.1.c', '2.3.b',
        '2.1.b 2.2.b', '2.2.a 2.2.b', '2.3.b 1.2.c',
    ],
}
SCHEMES = {
    '01': [8, 8, 8, 9, 9, 10, 11, 11, 11, 12, 12, 12, 13, 13, 13, 13, 13, 14, 14, 14, 15, 16, 19],
    '02': [8, 8, 8, 8, 8, 9, 9, 10, 10, 10, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 13, 14, 15],
}
# The official source remains visible alongside the crop. The diagram in /02 Q7
# is derived from sports participation data and stays at its official location.
LINK_ONLY = {('02', 7)}


def question_starts(document):
    starts = []
    for page in list(document)[1:]:
        for x, y, _, _, word, *_ in page.get_text('words', sort=True):
            if 49 <= x <= 52 and 55 < y < 770 and word == str(len(starts) + 1):
                starts.append((page.number, y))
    if len(starts) != 23:
        raise ValueError(f'Expected 23 numbered questions, found {len(starts)}')
    return starts


def extract_question(document, start, following):
    page_number, top = start
    last, bottom = following or (len(document) - 1, 770)
    pieces = []
    marks = []
    for i in range(page_number, last + 1):
        page = document[i]
        y0 = top - 2 if i == page_number else 54
        y1 = bottom - 4 if i == last and following else 770
        if y1 <= y0:
            continue
        rect = fitz.Rect(46, y0, 553, y1)
        tariffs = [
            (int(match[1]), end) for x, _, _, end, word, *_ in page.get_text('words', clip=rect, sort=True)
            if x >= 480 and (match := re.fullmatch(r'\[(\d+)\]', word))
        ]
        marks.extend(tariff for tariff, _ in tariffs)
        pieces.append((page, rect, tariffs))
    while pieces and not pieces[-1][2]:
        pieces.pop()
    if not pieces or not marks:
        raise ValueError(f'No printed tariff for question at page {page_number + 1}')
    for _, rect, tariffs in pieces:
        if tariffs:
            rect.y1 = min(rect.y1, tariffs[-1][1] + 4)
    return [(page, rect) for page, rect, _ in pieces], marks


def crop_asset(pieces):
    images = []
    for page, rect in pieces:
        pix = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8), clip=rect, alpha=False)
        images.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
    output = Image.new('RGB', (max(img.width for img in images), sum(img.height for img in images)), 'white')
    offset = 0
    for image in images:
        output.paste(image, (0, offset))
        offset += image.height
    stream = BytesIO()
    output.save(stream, 'WEBP', lossless=True, method=4)
    data = stream.getvalue()
    return {'width': output.width, 'height': output.height, 'sha256': sha256(data).hexdigest(), 'base64': b64encode(data).decode()}


def emit(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=None if compact else 2,
                               separators=(',', ':') if compact else None) + '\n', encoding='utf-8')


def build_paper(inventory_row, catalogue_paper, cache):
    paper_id = inventory_row['paper_id']
    component = inventory_row['component'][-2:]
    sources = {}
    for role in ('question_paper', 'mark_scheme', 'examiner_report'):
        sources[role] = check_source(cache, paper_id, inventory_row['component'], role, inventory_row[role])
    question_source = sources['question_paper']
    scheme_source = sources['mark_scheme']
    assets = {}
    questions = []
    with fitz.open(cache / question_source['cache_file']) as document, fitz.open(cache / scheme_source['cache_file']) as scheme:
        starts = question_starts(document)
        for index, (start, codes, scheme_page) in enumerate(zip(starts, TAGS[component], SCHEMES[component], strict=True)):
            number = index + 1
            pieces, printed_tariffs = extract_question(document, start, starts[number] if number < len(starts) else None)
            marks = sum(printed_tariffs)
            url = question_source['url'] + f'#page={start[0] + 1}'
            official_resources = [{'kind': 'question_pdf', 'label': f'Open OCR Question {number} (PDF)', 'url': url}]
            scheme_words = scheme[scheme_page - 1].get_text('words')
            if not any(word == str(number) and 45 <= x <= 60 and 55 < y < 570 for x, y, _, _, word, *_ in scheme_words):
                raise ValueError(f'{paper_id} Q{number} not found in scheme page {scheme_page}')
            source_image = None
            if (component, number) not in LINK_ONLY:
                name = f'Q{number:02d}.webp'
                assets[name] = crop_asset(pieces)
                source_image = f'assets/jpe/{paper_id}/{name}'
            intro = ' '.join(pieces[0][0].get_text(clip=pieces[0][1], sort=True).split())
            preview = re.sub(r'\.{2,}.*', '', intro).strip()
            preview = re.sub(r'^\d+\s+', '', preview)[:175].strip()
            questions.append({
                'question_id': f'{paper_id}_Q{number:02d}', 'paper_id': paper_id, 'subject_id': SUBJECT,
                'source_type': 'real_past_paper', 'board': 'OCR', 'level': 'GCSE', 'subject': catalogue_paper['subject'],
                'spec_code': 'J587', 'qualification_code': 'J587', 'year': 2025, 'series': 'June',
                'component': component, 'question_number': str(number), 'marks': marks,
                'estimated_minutes': marks, 'difficulty': 'hard' if number >= 21 else ('medium' if marks >= 2 else 'easy'),
                'primary_spec_points': ['OCR_GCSE_PE_' + code for code in codes.split()], 'crossover_spec_points': [],
                'include_in_custom_pool': True, 'preview_text': preview,
                'content': {'question_image_url': source_image}, 'scheme_scope': 'full_question',
                'scheme_question_number': str(number),
                'context': {'official_resources': official_resources, 'official_scheme_required': True},
                'provenance': {
                    'review_status': 'model_reviewed', 'reviewer_type': 'model', 'qualification_code': 'J587',
                    'question_source_url': url, 'question_source_sha256': question_source['sha256'],
                    'scheme_source_url': scheme_source['url'] + f'#page={scheme_page}',
                    'scheme_source_sha256': scheme_source['sha256'], 'printed_tariffs': printed_tariffs,
                    'source_regions': [{'page': page.number + 1, 'bbox': [
                        round(rect.x0 / page.rect.width, 6), round(rect.y0 / page.rect.height, 6),
                        round(rect.x1 / page.rect.width, 6), round(rect.y1 / page.rect.height, 6),
                    ]} for page, rect in pieces],
                    'context_basis': 'Original numbered question with all its printed parts',
                },
            })
    if sum(question['marks'] for question in questions) != 60:
        raise ValueError(f'{paper_id} does not reconcile to 60 printed marks')
    paper = {**catalogue_paper,
             'catalogue_generated': False, 'catalogue_verified': True, 'qualification_code': 'J587',
             'question_ids': [q['question_id'] for q in questions], 'full_paper_pdf_url': question_source['url'],
             'official_source_url': question_source['url'], 'full_mark_scheme_pdf_url': scheme_source['url'],
             'examiner_report_url': sources['examiner_report']['url']}
    emit(ROOT / f'data/packs/jpe/{paper_id}.json',
         {'pack_id': paper_id, 'title': paper['title'], 'papers': [paper], 'questions': questions})
    emit(ROOT / f'data/jpe-assets/{paper_id}.json', {'paper_id': paper_id, 'assets': assets}, compact=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path, help='Verified source cache outside the repository')
    args = parser.parse_args()
    from check_sources import INVENTORY
    inventory = json.loads(INVENTORY.read_text(encoding='utf-8'))
    catalogue = {paper['paper_id']: paper for paper in json.loads((ROOT / f'data/papers/{SUBJECT}.json').read_text(encoding='utf-8'))}
    for row in inventory['sittings'][0]['components']:
        build_paper(row, catalogue[row['paper_id']], args.cache)


if __name__ == '__main__':
    main()

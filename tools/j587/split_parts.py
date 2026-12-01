#!/usr/bin/env python3
"""Apply reviewed OCR PE part splits, then run inline_part_schemes.py.

The overlay retains the published numbered records for saved sessions.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

import fitz

from build_2025 import crop_asset, emit

ROOT = Path(__file__).resolve().parents[2]
REVIEW = Path(__file__).with_name('split-parts-review.json')
PART = re.compile(r'^\*?\(([a-h]|i{1,3}|iv|v|vi)\)\*?$')
TARIFF = re.compile(r'\[(\d+)\]$')


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'{path}: official source revision differs')
    return fitz.open(stream=raw, filetype='pdf')


def source_regions(question, document):
    evidence = question['provenance']
    for item in evidence.get('inline_source_regions') or evidence['source_regions']:
        page = document[item['page'] - 1]
        yield page, fitz.Rect([v * size for v, size in zip(item['bbox'], [page.rect.width, page.rect.height] * 2)])


def recorded_places(regions, question, expected):
    locations = []
    stem_bounds = {}
    markers = []
    printed_tariffs = []
    section = None
    first = None
    for page, rect in regions:
        for x, y, x1, y1, word, *_ in page.get_text('words', clip=rect, sort=True):
            part = PART.fullmatch(word)
            tariff = TARIFF.search(word)
            if x <= 115 and part:
                marker = (page.number, y, part[1])
                markers.append(marker)
                first = first or marker
            elif x1 >= 450 and tariff:
                marks = int(tariff[1])
                printed_tariffs.append(marks)
                if len(markers) == 2:
                    opening, leaf = markers
                    section = opening[2]
                    if section not in 'abcdefgh' or leaf[2] not in ('i', 'ii', 'iii', 'iv', 'v', 'vi'):
                        raise ValueError(f'{question["question_id"]}: unexpected nesting')
                    stem_bounds[section] = ((opening[0], opening[1] - 3), (leaf[0], leaf[1] - 3))
                elif len(markers) > 2:
                    raise ValueError(f'{question["question_id"]}: unexpected part labels')
                if markers:
                    pn, top, label = markers[-1]
                    if label in 'abcdefgh':
                        section = None
                    elif section:
                        label = f'{section}.{label}'
                    locations.append([(pn, top, label), (page.number, y1, marks)])
                elif locations:
                    previous_marks = locations[-1][1][2]
                    locations[-1][1] = (page.number, y1, previous_marks + marks)
                else:
                    raise ValueError(f'{question["question_id"]}: unlabelled printed tariff')
                markers.clear()
    if ([begin[2] for begin, _ in locations] != expected
            or printed_tariffs != question['provenance']['printed_tariffs']):
        raise ValueError(f'{question["question_id"]}: printed labels or tariffs have changed')
    return locations, stem_bounds, first


def part_label(path):
    return ''.join(f'({label})' for label in path.split('.'))


def part_id(parent, label):
    return f'{parent}_{label.replace(".", "_")}'


def window(regions, start, end):
    result = []
    for page, rect in regions:
        if start[0] <= page.number <= end[0]:
            top = max(rect.y0, start[1]) if page.number == start[0] else rect.y0
            bottom = min(rect.y1, end[1]) if page.number == end[0] else rect.y1
            if bottom - top > 3:
                result.append((page, fitz.Rect(rect.x0, top, rect.x1, bottom)))
    return result


def record_regions(pieces):
    return [
        {'page': page.number + 1,
         'bbox': [round(n / d, 6) for n, d in zip(rect, [page.rect.width, page.rect.height] * 2)]}
        for page, rect in pieces
    ]


def url_at(url, page):
    return f'{url.split("#")[0]}#page={page}'


def split(question, review, qp, ms, assets):
    regions = list(source_regions(question, qp))
    labels = review['labels']
    locations, stem_bounds, first = recorded_places(regions, question, labels)
    original_image = question['content'].get('question_image_url')
    previous = (regions[0][0].number, regions[0][1].y0)
    stem = window(regions, previous, (first[0], first[1] - 3))
    if reviewed_stem := review.get('stem_rect'):
        stem = [(qp[reviewed_stem[0] - 1], fitz.Rect(reviewed_stem[1:]))]
    parent = question['question_id']
    paper = question['paper_id']
    root = f'assets/jpe/{paper}/'
    shared_name = f'{parent}_stem.webp'
    if stem and original_image:
        assets[shared_name] = crop_asset(stem)

    scoped_intro = {}
    for scope, (start, end) in stem_bounds.items():
        if original_image and (intro := window(regions, start, end)):
            name = f'{parent}_{scope}_stem.webp'
            assets[name] = crop_asset(intro)
            scoped_intro[scope] = {'label': f'Part ({scope}) introduction', 'image_url': root + name}

    common_intros = []
    for index, extra in enumerate(review.get('extra_context', []), 1):
        name = f'{parent}_material_{index}.webp'
        assets[name] = crop_asset([(qp[extra['page'] - 1], fitz.Rect(extra['rect']))])
        common_intros.append({'label': extra['label'], 'image_url': root + name})

    yield {**question, 'historical_only': True}
    previous = None
    for (begin, end), scheme_page in zip(locations, review['scheme_pages'], strict=True):
        page, y, label = begin
        end_page, bottom, marks = end
        # Retain any short printed introduction between scored parts. When a
        # previous part ends on this page, avoid rows already allocated to it.
        top = (page, y - 3)
        scope = label.split('.')[0] if '.' in label else None
        starts_scope = scope in stem_bounds and top == stem_bounds[scope][1]
        if not starts_scope and previous and previous[0] == page and previous[1] < y:
            candidate = window(regions, previous, top)
            if any(re.search(r'[A-Za-z]{3,}', pg.get_text(clip=r)) for pg, r in candidate):
                top = previous
        pieces = window(regions, top, (end_page, bottom + 4))
        previous = (end_page, bottom + 4)
        if not pieces:
            raise ValueError(f'{parent}: no crop for {label}')
        question_id = part_id(parent, label)
        printed_label = part_label(label)
        image = question_id + '.webp'
        if link_only_prompt := review.get('link_only_prompts', {}).get(label):
            content = {'question_html': f'<p>{escape(link_only_prompt)}</p>'}
        else:
            assets[image] = crop_asset(pieces)
            content = {'question_image_url': root + image}
        q = deepcopy(question)
        q.update(question_id=question_id, parent_question_id=parent, part_label=printed_label,
                 marks=marks, estimated_minutes=marks, scheme_scope='part',
                 scheme_question_number=question['question_number'] + printed_label,
                 content=content)
        text = ' '.join(page.get_text(clip=rect, sort=True) for page, rect in pieces)
        q['preview_text'] = ' '.join(re.sub(r'[.�…\x08]{3,}|\x08', '', text).split())[:160]
        if points := review.get('spec_points', {}).get(label):
            q['primary_spec_points'] = [f'OCR_GCSE_PE_{point}' for point in points]
        q.pop('scheme_source_note', None)
        q.pop('scheme_part', None)
        q.pop('depends_on_question_ids', None)
        depends = review.get('prerequisites', {}).get(label)
        if depends:
            q['depends_on_question_ids'] = [part_id(parent, depends)]
        leaf = label.split('.')[-1]
        extended = bool(re.search(r'\*\s*\(?'+leaf+r'\)|\('+leaf+r'\)\s*\*',
                                  pieces[0][0].get_text(clip=pieces[0][1])))
        q['extended_response'] = extended
        source_url = url_at(question['provenance']['question_source_url'], pieces[0][0].number + 1)
        q['context'] = {
            'official_resources': [{'kind': 'question_pdf', 'label': f'Open question {q["scheme_question_number"]} in the source PDF', 'url': source_url}],
            'official_scheme_required': True,
        }
        if original_image:
            q['context']['full_question_image_url'] = original_image
        if label in review.get('source_material_parts', []):
            source_page = review.get('source_material_page', regions[0][0].number + 1)
            q['context']['official_resources'].append({
                'kind': 'insert_pdf',
                'label': f'{review["source_material_label"]} (original PDF page {source_page})',
                'url': url_at(source_url, source_page),
            })
        if original_image and stem and label not in review.get('omit_shared_stem', []):
            q['context']['stem_image_url'] = root + shared_name
        intros = [*common_intros]
        intro_scope = review.get('use_scope_for', {}).get(label, scope)
        if intro_scope in scoped_intro:
            intros.append(scoped_intro[intro_scope])
        if intros:
            q['context']['intros'] = intros
        if review.get('whole_question_scheme'):
            q['scheme_scope'] = 'full_question'
        scheme = q['provenance']
        if not 1 <= scheme_page <= len(ms):
            raise ValueError(f'{parent} ({label}): mark scheme page out of range')
        for key in ['inline_source_regions', 'scheme_pdf_pages_1_based',
                    'inline_scheme_source_page', 'inline_scheme_source_pages']:
            scheme.pop(key, None)
        scheme.update(
            question_source_url=source_url,
            scheme_source_url=url_at(scheme['scheme_source_url'], scheme_page),
            source_regions=record_regions(pieces),
            printed_tariffs=[marks],
            context_basis='Reviewed separately scored part of the numbered question',
        )
        yield q


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--question-papers', required=True, type=Path)
    parser.add_argument('--schemes', required=True, type=Path)
    parser.add_argument('--original-packs', default=ROOT / 'data/packs/jpe', type=Path)
    args = parser.parse_args()
    reviews = json.loads(REVIEW.read_text())
    paper_ids = sorted({id.rsplit('_Q', 1)[0] for id in reviews})
    overlay_path = ROOT / 'data/packs/jpe-scored-parts.json'
    output = {'pack_id': 'ocr_j587_scored_parts', 'papers': [], 'questions': []}
    for pid in paper_ids:
        pack = json.loads((args.original_packs / f'{pid}.json').read_text())
        paper = pack['papers'][0]
        manifest_path = ROOT / f'data/jpe-assets/{pid}.json'
        manifest = json.loads(manifest_path.read_text())
        pinned = pack['questions'][0]['provenance']
        with checked(args.question_papers / f'{pid}.pdf', pinned['question_source_sha256']) as qp:
            with checked(args.schemes / f'{pid}.pdf', pinned['scheme_source_sha256']) as ms:
                for question in pack['questions']:
                    if review := reviews.get(question['question_id']):
                        new_records = list(split(question, review, qp, ms, manifest['assets']))
                        original_id = question['question_id']
                        replacement = [part['question_id'] for part in new_records[1:]]
                        paper['question_ids'] = [child for id in paper['question_ids']
                                                for child in (replacement if id == original_id else [id])]
                        output['questions'].extend(new_records)
        output['papers'].append({'paper_id': pid, 'subject_id': paper['subject_id'], 'question_ids': paper['question_ids']})
        emit(manifest_path, manifest, compact=True)
    emit(overlay_path, output, compact=True)
    print(f'{len(paper_ids)} papers, {len(reviews)} numbered records, {len(output["questions"]) - len(reviews)} scored parts')


if __name__ == '__main__':
    main()

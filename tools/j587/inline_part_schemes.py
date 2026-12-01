#!/usr/bin/env python3
"""Attach source-verified scheme rows to the individually scored OCR PE parts.

Use whole-question schemes when the printed row is ambiguous or its continuation
cannot be isolated reliably. The exact original page link remains on each part.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

import fitz

from build_2025 import crop_asset, emit
from split_parts import checked, ROOT

EXACT_WINDOWS = {
    'OCR_J587_2018_JUNE_P1_Q22_a': [(9, 333, 561), (10, 93.5, 169)],
    'OCR_J587_2018_JUNE_P1_Q22_b': [(10, 169, 561), (11, 93.5, 561), (12, 93.5, 541)],
    'OCR_J587_2024_JUNE_P1_Q23_a': [(20, 266, 561)],
    'OCR_J587_2024_JUNE_P1_Q23_b': [(21, 65, 561)],
}


def page_number(question):
    return int(question['provenance']['scheme_source_url'].rsplit('=', 1)[1])


def heading(page, number):
    pattern = re.compile(rf'{re.escape(number)}(?:[a-h](?:\*)?)?$')
    return min((y for x, y, _, _, word, *_ in page.get_text('words')
                if x < page.rect.width * .14 and 45 < y < page.rect.height - 30
                and pattern.fullmatch(word)), default=None)


def row_labels(part):
    return re.findall(r'\(([a-z]+)\)', part['part_label'])


def answer_column(page, before):
    words = page.get_text('words')
    row = [(x, y) for x, y, _, _, text, *_ in words if text == 'Question' and x < page.rect.width * .16 and 40 <= y < before]
    if not row:
        return None
    _, title_y = min(row, key=lambda point: point[1])
    return min((x for x, y, _, _, text, *_ in words if text == 'Answer' and abs(y - title_y) < 4), default=None)


def anchors(document, group, parent, following):
    parent_page = page_number(parent)
    parent_top = heading(document[parent_page - 1], parent['question_number'])
    next_page = page_number(following) if following else None
    next_top = heading(document[next_page - 1], following['question_number']) if following else None
    if parent_top is None:
        return {}, None
    cursor = (parent_page, parent_top - 3)
    starts = {}
    # Long-form schemes can start with an unlabelled levels grid. Keep the
    # whole-question crop unless the checked window explicitly includes it.
    for part in group:
        reference = row_labels(part)
        if not reference:
            continue
        leaf = reference[-1]
        page_no = page_number(part)
        page = document[page_no - 1]
        begin = max(cursor[1], parent_top - 3) if page_no == parent_page == cursor[0] else (
            cursor[1] if page_no == cursor[0] else parent_top - 3 if page_no == parent_page else 50)
        end = next_top - 2 if page_no == next_page and next_top is not None else page.rect.height - 32
        pattern = re.compile(rf'^[*]?(?:\({leaf}\)|{leaf}|{parent["question_number"]}{leaf})[*]?$')
        column = answer_column(page, end)
        if column is None:
            continue
        # Answer wording can itself contain a parenthesised part reference.
        # Only accept text within the printed question-number columns.
        rows = [y for x, y, _, _, word, *_ in page.get_text('words')
                if x < column - 2 and begin <= y < end and pattern.fullmatch(word)]
        if not rows:
            continue
        y = min(rows)
        starts[part['question_id']] = (page_no, y)
        cursor = (page_no, y + 4)
    return starts, (next_page, next_top) if next_top is not None else None


def header(page, before):
    words = page.get_text('words')
    starts = [y for x, y, _, _, word, *_ in words if x < page.rect.width * .16 and word == 'Question' and 40 <= y < before - 4]
    for top in sorted(starts, reverse=True):
        labels = [word for _, y, _, _, word, *_ in words if abs(y - top) < 4]
        if 'Answer' in labels and ('Marks' in labels or 'Mark' in labels or 'Guidance' in labels):
            bottom = max(y1 for _, y, _, y1, _, *_ in words if abs(y - top) < 4)
            return (page.number + 1, top - 3, bottom + 3)
    return None


def exact_window(document, group, index, starts, boundary):
    item = group[index]
    id = item['question_id']
    if id in EXACT_WINDOWS:
        return EXACT_WINDOWS[id]
    if re.search(r'\*\s*\(|\)\s*\*', item['preview_text']):
        return None
    if start := starts.get(id):
        next_start = starts.get(group[index + 1]['question_id']) if index + 1 < len(group) else boundary
        if next_start and 0 <= next_start[0] - start[0] <= 2:
            if index + 1 < len(group) and re.search(r'\*\s*\(|\)\s*\*', group[index + 1]['preview_text']):
                return None
            if start[0] == next_start[0]:
                return [(start[0], start[1] - 2, next_start[1] - 2)] if next_start[1] - start[1] > 12 else None
            windows = []
            for page_no in range(start[0], next_start[0] + 1):
                page = document[page_no - 1]
                table = header(page, next_start[1] if page_no == next_start[0] else 132)
                top = start[1] - 2 if page_no == start[0] else table[2] if table else 46
                bottom = next_start[1] - 2 if page_no == next_start[0] else page.rect.height - 30
                if bottom - top > 12:
                    windows.append((page_no, top, bottom))
            return windows or None
    return None


def render(document, windows):
    row_parts = []
    first = document[windows[0][0] - 1]
    if table := header(first, windows[0][1]):
        windows = [table, *windows]
    for page_no, top, bottom in windows:
        p = document[page_no - 1]
        row_parts.append((p, fitz.Rect(0, top, p.rect.width, min(bottom, p.rect.height))))
    return crop_asset(row_parts)


def attach_parts(parts, parent, following, document, assets):
    starts, boundary = anchors(document, parts, parent, following)
    for index, item in enumerate(parts):
        item['context'].pop('mark_scheme_resources', None)
        name = f'{item["question_id"]}_scheme.webp'
        if windows := exact_window(document, parts, index, starts, boundary):
            assets[name] = render(document, windows)
            item['content']['mark_scheme_image_url'] = f'assets/jpepartscheme/{item["paper_id"]}/{name}'
            item['scheme_scope'] = 'part'
            pages = [p for p, _, _ in windows]
            item['provenance']['inline_scheme_source_pages'] = pages
            if len(pages) > 1:
                source = item['provenance']['scheme_source_url'].split('#')[0]
                item['context']['mark_scheme_resources'] = [
                    {'label': f'Scheme continuation (PDF page {page})', 'url': f'{source}#page={page}'}
                    for page in pages[1:]
                ]
        else:
            item['content']['mark_scheme_image_url'] = parent['content']['mark_scheme_image_url']
            item['scheme_scope'] = 'full_question'
            item['provenance']['inline_scheme_source_pages'] = (
                parent['provenance'].get('inline_scheme_source_pages')
                or [parent['provenance'].get('inline_scheme_source_page', page_number(parent))]
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schemes', required=True, type=Path)
    parser.add_argument('--original-packs', default=ROOT / 'data/packs/jpe', type=Path)
    args = parser.parse_args()
    overlay_path = ROOT / 'data/packs/jpe-scored-parts.json'
    overlay = json.loads(overlay_path.read_text())
    by_paper = defaultdict(lambda: defaultdict(list))
    for item in overlay['questions']:
        if not item.get('historical_only'):
            by_paper[item['paper_id']][item['parent_question_id']].append(item)
    for paper_id, by_parent in by_paper.items():
        parents = json.loads((args.original_packs / f'{paper_id}.json').read_text())['questions']
        assets = {}
        with checked(args.schemes / f'{paper_id}.pdf', parents[0]['provenance']['scheme_source_sha256']) as doc:
            for index, parent in enumerate(parents):
                if parts := by_parent.get(parent['question_id']):
                    following = parents[index + 1] if index + 1 < len(parents) else None
                    attach_parts(parts, parent, following, doc, assets)
        emit(ROOT / f'data/jpepartscheme-assets/{paper_id}.json', {'paper_id': paper_id, 'assets': assets}, compact=True)
    emit(overlay_path, overlay, compact=True)
    scopes = defaultdict(int)
    for item in overlay['questions']:
        if not item.get('historical_only'):
            scopes[item['scheme_scope']] += 1
    print(dict(scopes))


if __name__ == '__main__':
    main()

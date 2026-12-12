#!/usr/bin/env python3
"""Draft source-checked row recipes for Pearson GCSE prompt images.

Pass a candidate ledger, an audited repo checkout and local official PDFs named
<PAPER>__question_paper.pdf and <PAPER>__mark_scheme.pdf. The command writes only
a review report and optional PNG previews. It makes no changes to packs.
"""

import argparse
import base64
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import re

import fitz
import numpy as np
from PIL import Image, ImageFilter
import pypdfium2


# These are the importer families whose current regions are PDFium CropBox
# coordinates at 1.6x and whose Pearson tariffs normally precede blank rules.
ELIGIBLE = re.compile(r'^(gcsebio/EDX_1(?:BI0|SC0)_[A-Z0-9_]+_[12]B?[FH]|gcsechem/EDX_1(?:CH0|SC0)_[A-Z0-9_]+_[12]C?[FH])$')
DOT_RULE = re.compile(r'\.{30,}')
TARIFF = re.compile(r'\((\d{1,2})\)')
WORKSHEET = re.compile(
    r'\b(?:draw|plot|sketch|annotate|shade|label|complete|circle|construct)\b'
    r'|\b(?:square|grid) (?:provided|below)\b', re.I
)
SCALE = 1.6
REGISTRATION_TOLERANCE = 2
MIN_GLYPH_MATCH = .94
SOURCE_REGION_GAP = 12


class Hold(ValueError):
    """The evidence is insufficient for a repeatable crop."""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def candidate_ledger(path):
    raw = path.read_bytes()
    if path.suffix == '.gz':
        raw = gzip.decompress(raw)
    return json.loads(raw)['candidates']


def official_file(sources, paper_id, kind, expected):
    path = sources / f'{paper_id}__{kind}.pdf'
    if not path.is_file() or not expected or sha256(path.read_bytes()) != expected:
        raise Hold(f'official {kind} does not match the catalogue checksum')
    return path


def native_lines(page, rect):
    lines = []
    for block in page.get_text('dict', clip=rect)['blocks']:
        for line in block.get('lines', []):
            value = ''.join(span['text'] for span in line['spans']).strip()
            if value:
                lines.append((fitz.Rect(line['bbox']), value))
    return sorted(lines, key=lambda item: (item[0].y0, item[0].x0))


def grow(mask):
    image = Image.fromarray(mask.astype('uint8') * 255)
    return np.asarray(image.filter(ImageFilter.MaxFilter(3))) > 0


def register(source, published):
    """Reject a differently laid-out crop before projecting PDF coordinates."""
    if source.width != published.width or abs(source.height - published.height) > REGISTRATION_TOLERANCE:
        raise Hold('PDF crop and published image have different dimensions')
    height = min(source.height, published.height)
    expected = np.asarray(source.convert('L'))[:height] < 135
    actual = np.asarray(published.convert('L'))[:height] < 135
    near_actual, near_source = grow(actual), grow(expected)
    matches = []
    offsets = range(-REGISTRATION_TOLERANCE, REGISTRATION_TOLERANCE + 1)
    for dy in offsets:
        for dx in offsets:
            offset = dy, dx
            shifted = np.roll(expected, offset, axis=(0, 1))
            near_shifted = np.roll(near_source, offset, axis=(0, 1))
            source_match = np.count_nonzero(actual & near_shifted) / max(1, np.count_nonzero(actual))
            published_match = np.count_nonzero(near_actual & shifted) / max(1, np.count_nonzero(shifted))
            exact = np.count_nonzero(actual & shifted) / max(1, np.count_nonzero(actual | shifted))
            matches.append((min(source_match, published_match), exact, -abs(dx) - abs(dy), dx, dy))
    match, _, _, dx, dy = max(matches)
    if match < MIN_GLYPH_MATCH:
        raise Hold('published prompt could not be registered to the official source')
    return (dx, dy), round(match, 4)


def has_graphics(page, band):
    """Strip checks ignore only Pearson's light full-page outline and side rails."""
    for drawing in page.get_drawings():
        rect = drawing['rect']
        outline = (drawing['type'] == 's' and len(drawing['items']) <= 10
                   and rect.x0 < 40 and rect.x1 > page.rect.width - 40
                   and rect.y0 < 44 and rect.y1 > page.rect.height - 54
                   and drawing.get('color') and min(drawing['color']) > .6)
        # A horizontal or vertical stroke can have a zero-area path box.
        padding = max(.1, (drawing.get('width') or 0) / 2)
        stroke = fitz.Rect(rect.x0 - padding, rect.y0 - padding, rect.x1 + padding, rect.y1 + padding)
        if not outline and stroke.intersects(band):
            return True
    return any(fitz.Rect(item['bbox']).intersects(band) for item in page.get_image_info())


def writing_groups(rules, other):
    groups = []
    for row in rules:
        separate = not groups
        if groups:
            prior = groups[-1][-1]
            gap = fitz.Rect(0, prior.y1, 1000, row.y0)
            separate = row.y0 - prior.y1 > 32 or any(rect.intersects(gap) for rect, _ in other)
        if separate:
            groups.append([])
        groups[-1].append(row)
    return groups


def trim_rows(original, removed):
    retained = []
    start = 0
    for top, bottom in removed:
        if start < top:
            retained.append([start, top])
        start = bottom
    if start < original.height:
        retained.append([start, original.height])
    if not retained:
        raise Hold('proposed result contains no question pixels')
    height = sum(last - first for first, last in retained) + SOURCE_REGION_GAP * (len(retained) - 1)
    result = Image.new('RGB', (original.width, height), 'white')
    y = 0
    for first, last in retained:
        result.paste(original.crop((0, first, original.width, last)), (0, y))
        y += last - first + SOURCE_REGION_GAP
    output = io.BytesIO()
    result.save(output, format='WEBP', lossless=True)
    data = output.getvalue()
    with Image.open(io.BytesIO(data)) as decoded:
        if not np.array_equal(np.asarray(decoded), np.asarray(result)):
            raise Hold('lossless WebP did not retain the exact question pixels')
    return retained, data, result


def check_crop(question, asset, detected, page, raster):
    raw = base64.b64decode(asset['base64'], validate=True)
    digest = sha256(raw)
    if digest != detected['sha256'] or digest != asset['sha256']:
        raise Hold('published image changed since detection')
    with Image.open(io.BytesIO(raw)) as decoded:
        original = decoded.convert('RGB')
    (region,) = question['provenance']['source_regions']
    x0, y0, x1, y1 = [round(v * n) for v, n in zip(region['bbox'], (raster.width, raster.height) * 2)]
    rect = fitz.Rect(*(a * b for a, b in zip(region['bbox'], (page.rect.width, page.rect.height) * 2)))
    rows = native_lines(page, rect)
    rules, other = [], []
    for bounds, value in rows:
        if DOT_RULE.fullmatch(value.replace(' ', '')):
            rules.append(bounds)
        else:
            if DOT_RULE.search(value):
                raise Hold('a printed label or unit shares an answer row')
            other.append((bounds, value))
    if len(rules) < 3 or len(rules) != sum(item['line_count'] for item in detected['bands']):
        raise Hold('the official dotted rows do not reconcile to the detected raster bands')
    matches = [(bounds, TARIFF.fullmatch(value)) for bounds, value in other
               if bounds.x0 >= page.rect.width * .78 and TARIFF.fullmatch(value)]
    if len(matches) != 1 or int(matches[0][1][1]) != question['marks']:
        raise Hold('the exact printed part tariff could not be isolated')
    tariff = matches[0][0]
    if tariff.y1 + 2 > rules[0].y0:
        raise Hold('writing rows are adjacent to the printed tariff')
    if WORKSHEET.search(' '.join(value for bounds, value in other if bounds.y0 <= tariff.y0)):
        raise Hold('the instruction may require a worksheet, a drawing or annotation')
    (dx, dy), match = register(raster.crop((x0, y0, x1, y1)), original)
    sx, sy = raster.width / page.rect.width, raster.height / page.rect.height

    def x_pixel(x):
        return round(x * sx) - x0 + dx

    def y_pixel(y):
        return round(y * sy) - y0 + dy

    dark = np.asarray(original.convert('L')) < 235
    mark_rows = [max(0, y_pixel(tariff.y0) - 2), min(original.height, y_pixel(tariff.y1) + 2)]
    mark_cols = [max(0, x_pixel(tariff.x0) - 2), min(original.width, x_pixel(tariff.x1) + 2)]
    if np.count_nonzero(dark[mark_rows[0]:mark_rows[1], mark_cols[0]:mark_cols[1]]) < 12:
        raise Hold('the tariff glyph is not visible in the published raster')

    left = max(0, x_pixel(page.rect.width * .065))
    right = min(original.width, x_pixel(page.rect.width * .935))
    removed = []
    for group in writing_groups(rules, other):
        top, bottom = group[0].y0 - 2, group[-1].y1 + 2
        band = fitz.Rect(rect.x0, top, rect.x1, bottom)
        inside = fitz.Rect(max(band.x0, page.rect.width * .065), top,
                           min(band.x1, page.rect.width * .935), bottom)
        if any(bounds.intersects(band) for bounds, _ in other) or has_graphics(page, inside):
            raise Hold('printed text or graphics cross an answer-space cut')
        a, b = y_pixel(top), y_pixel(bottom)
        if not mark_rows[1] <= a < b <= original.height or (removed and a < removed[-1][1]):
            raise Hold('the cut would cross a tariff, image edge or previous region')
        observed = dark[a:b, left:right]
        allowed = np.zeros_like(observed)
        for stroke in group:
            u, v = max(0, y_pixel(stroke.y0) - a - 2), min(b - a, y_pixel(stroke.y1) - a + 2)
            l, r = max(0, x_pixel(stroke.x0) - left - 2), min(right - left, x_pixel(stroke.x1) - left + 2)
            allowed[u:v, l:r] = True
        if not np.any(observed) or np.any(observed & ~allowed):
            raise Hold('pixels beyond the official dotted strokes would be removed')
        removed.append([a, b])
    for band in detected['bands']:
        if not any(a - 2 <= band['top'] and band['bottom'] <= b + 2 for a, b in removed):
            raise Hold('the detected raster band falls outside the verified cuts')
    slices, replacement, preview = trim_rows(original, removed)
    left, top = x0 - dx, y0 - dy
    w, h = raster.size
    if left < 0 or left + original.width > w or top < 0 or top + original.height > h:
        raise Hold('registered image bounds exceed the source page')
    regions = [
        {'page': region['page'], 'bbox': [round(left / w, 8), round((top + a) / h, 8),
                                        round((left + original.width) / w, 8), round((top + b) / h, 8)]}
        for a, b in slices
    ]
    receipt = {
        'marks': question['marks'], 'original_sha256': digest,
        'result_sha256': sha256(replacement), 'rows': slices,
        'original_source_regions': [region], 'source_regions': regions,
        'source_region_page_pixels': [[w, h] for _ in slices],
        'source_page': region['page'], 'detected_lines': len(rules),
        'original_height': original.height, 'result_height': preview.height,
        'tariff_pixel_bounds': [mark_cols[0], mark_rows[0], mark_cols[1], mark_rows[1]],
        'registered_ink_share': match,
    }
    if 'own_rows_from_full' in question['provenance']:
        receipt['original_own_rows_from_full'] = question['provenance']['own_rows_from_full']
    return receipt, preview


def prove_paper(root, sources, pack_name, candidates, previous_holds, previews):
    slug, paper = pack_name.split('/')
    pack = read_json(root / 'data/packs' / f'{pack_name}.json')
    assets = read_json(root / f'data/{slug}-assets/{paper}.json')['assets']
    questions = {unit['question_id']: unit for unit in pack['questions']}
    asset_counts = Counter(unit['content'].get('question_image_url') for unit in questions.values())
    contexts = json.dumps([unit.get('context', {}) for unit in questions.values()])
    context_assets = set(re.findall(r'assets/[a-z]+/[A-Z0-9_]+/[A-Za-z0-9_-]+\.webp', contexts))
    selected = {candidate['image']: candidate for candidate in candidates
                if candidate['image'].startswith(f'assets/{slug}/{paper}/')}
    proof = {'paper': paper, 'candidate_count': len(selected), 'ready': {}, 'held': {}}
    if not selected:
        return proof
    first = next(iter(questions.values()))['provenance']
    question_hash, scheme_hash = first.get('question_source_sha256'), first.get('scheme_source_sha256')
    try:
        question_pdf = official_file(sources, paper, 'question_paper', question_hash)
        official_file(sources, paper, 'mark_scheme', scheme_hash)
    except Hold as error:
        proof['held'] = {image.rsplit('/', 1)[-1].removesuffix('.webp'): str(error) for image in selected}
        return proof
    proof['question_source_sha256'] = question_hash
    proof['scheme_source_sha256'] = scheme_hash
    with pypdfium2.PdfDocument(question_pdf) as source, fitz.open(question_pdf) as doc:
        for image, candidate in selected.items():
            name = image.rsplit('/', 1)[-1].removesuffix('.webp')
            try:
                ids = candidate['question_ids']
                if len(ids) != 1 or ids[0] in previous_holds:
                    raise Hold('previously held or shared by more than one unit')
                unit = questions.get(ids[0])
                if not unit or unit['content']['question_image_url'] != image or asset_counts[image] != 1 or image in context_assets:
                    raise Hold('the published path is shared, reused as context or changed')
                provenance = unit['provenance']
                if provenance.get('question_source_sha256') != question_hash or provenance.get('scheme_source_sha256') != scheme_hash:
                    raise Hold('the question or scheme source checksum differs')
                regions = provenance.get('source_regions', [])
                if len(regions) != 1:
                    raise Hold('multiple PDF fragments need individual review')
                page_index = regions[0]['page'] - 1
                raster = source[page_index].render(scale=SCALE).to_pil().convert('RGB')
                result, preview = check_crop(unit, assets[image.rsplit('/', 1)[-1]], candidate, doc[page_index], raster)
            except Hold as error:
                proof['held'][name] = str(error)
                continue
            proof['ready'][name] = result
            if previews:
                preview.save(previews / f'{ids[0]}.png')
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packs', nargs='+', help='pack slug and paper ID, with no JSON extension')
    parser.add_argument('--repo', type=Path, default=Path.cwd())
    parser.add_argument('--ledger', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--previews', type=Path)
    parser.add_argument('--prior-ledger', type=Path, action='append', default=[],
                        help='a TSV with question_id and disposition columns')
    args = parser.parse_args()
    invalid = [pack for pack in args.packs if not ELIGIBLE.fullmatch(pack)]
    if invalid:
        parser.error(f'unsupported pack family: {", ".join(invalid)}')
    if args.previews:
        args.previews.mkdir(parents=True, exist_ok=True)
    prior = set()
    for ledger in args.prior_ledger:
        with ledger.open(newline='', encoding='utf-8') as file:
            prior.update(row['question_id'] for row in csv.DictReader(file, delimiter='\t')
                         if row['disposition'] == 'held')
    candidates = candidate_ledger(args.ledger)
    reports = [prove_paper(args.repo, args.sources, pack, candidates, prior, args.previews) for pack in args.packs]
    args.report.write_text(json.dumps(reports, indent=2) + '\n')
    for report in reports:
        print(report['paper'], len(report['ready']), 'eligible,', len(report['held']), 'held',
              'of', report['candidate_count'], 'candidate images')
        print(dict(Counter(report['held'].values())))


if __name__ == '__main__':
    main()

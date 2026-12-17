"""Read the outlined numerals of the 8462 June 2018 Paper 2F edition.

The PDF has no selectable question text. Its boxed labels and the digits
between the mark brackets use the same set of glyphs. The shape tests here
are specific to that edition. The normal text extractor handles other PDFs.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import fitz

EDITION = '3438bf2df8e9b0cb2348411bb3033097828a70163460aed3690dc9e5e1567f5a'


def digit(path):
    # Number of strokes in the outline, with one additional discriminant
    # for 2 vs 5 (width) and 6 vs 9 (orientation of the initial segment).
    strokes = len(path['items'])
    bounds = path['rect']
    if strokes == 24:
        return '6' if path['items'][0][1].y - bounds.y0 < 4 else '9'
    if strokes == 21:
        return {5.31: '2', 5.32: '5'}[round(bounds.width, 2)]
    return {20: '0', 8: '1', 28: '3', 14: '4', 10: '7', 32: '8'}[strokes]


def row_bounds(paths):
    return (min(g['rect'].x0 for g in paths), min(g['rect'].y0 for g in paths),
            max(g['rect'].x1 for g in paths), max(g['rect'].y1 for g in paths))


@lru_cache(maxsize=1)
def catalogue(filename, digest):
    if digest != EDITION or sha256(Path(filename).read_bytes()).hexdigest() != EDITION:
        raise ValueError('Unsupported outlined edition')
    rows = {}
    with fitz.open(filename) as doc:
        for page in list(doc)[1:]:
            paths = [d for d in page.get_drawings() if d['type'] == 'f' and 50 < d['rect'].y0 < 761]
            numbers = [d for d in paths if 7.1 < d['rect'].height < 8.4 and d['rect'].width > 2.9]
            first = sorted((d for d in numbers if 51 < d['rect'].x0 < 55), key=lambda d: d['rect'].y0)
            labels = []
            for zero in first:
                y = zero['rect'].y0
                digits = [zero] + sorted((d for d in numbers if 67 < d['rect'].x0 < 100
                                          and abs(d['rect'].y0 - y) < 3), key=lambda d: d['rect'].x0)
                if len(digits) == 2:
                    continue  # group introduction
                if len(digits) != 3:
                    raise ValueError(f'Partial label on page {page.number + 1}')
                text = ''.join(map(digit, digits))
                labels.append((text[:2] + '.' + text[2], row_bounds(digits)))
            marks = []
            for bracket in paths:
                rect = bracket['rect']
                if not (rect.x0 > 466 and 10.09 < rect.height < 10.2 and 2.58 < rect.width < 2.78):
                    continue
                group = [d for d in numbers if 3 < d['rect'].x0 - rect.x0 < 5.5
                         and abs(d['rect'].y0 - rect.y0) < 1.2]
                if len(group) != 1:
                    continue  # closing bracket
                close = [d for d in paths if 34 < d['rect'].x0 - rect.x0 < 48
                         and abs(d['rect'].y0 - rect.y0) < 1.2 and 10.09 < d['rect'].height < 10.2
                         and 2.58 < d['rect'].width < 2.78]
                if len(close) != 1:
                    raise ValueError(f'Unclosed tariff on page {page.number + 1}')
                marks.append((int(digit(group[0])), row_bounds([bracket, *close])))
            marks.sort(key=lambda pair: pair[1][1])
            for (label, box), (cap, mark) in zip(labels, marks, strict=True):
                if label in rows or box[1] >= mark[1]:
                    raise ValueError(f'Bad printed order at {label}')
                rows[label] = (page.number + 1, cap, box, mark)
    if len(rows) != 58 or sum(row[1] for row in rows.values()) != 100:
        raise ValueError('Outlined paper does not reconcile')
    return rows


def verify(qp, digest, parts):
    rows = catalogue(qp.name, digest)
    if list(rows) != list(parts):
        raise ValueError('Check the printed part order')
    for label, (n, cap, box, mark) in rows.items():
        part = parts[label]
        if part['marks'] != cap or len(part['q']) != 1 or part['q'][0]['page'] != n:
            raise ValueError(f'{label}: wrong tariff or page')
        page = qp[n - 1]
        x, y, right, bottom = part['q'][0]['bbox']
        rect = fitz.Rect(x * page.rect.width, y * page.rect.height,
                         right * page.rect.width, bottom * page.rect.height)
        if not rect.contains(fitz.Rect(box)) or not rect.contains(fitz.Rect(mark)):
            raise ValueError(f'{label}: clipped label or mark')
        for key, (other, _, number, tariff) in rows.items():
            if key != label and other == n and (rect.intersects(number) or rect.intersects(tariff)):
                raise ValueError(f'{label}: overlaps {key}')

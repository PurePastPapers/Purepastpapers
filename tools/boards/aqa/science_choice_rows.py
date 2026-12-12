"""Verify complete same-page, single-selection AQA response boxes from the official PDF."""

from html import unescape
import re
from unicodedata import normalize

import fitz


TICK_ONE_BOX = re.compile(r'^tick(?:\s*\([^)]*\))?\s+one box\.?$', re.I)
SCHEME_REFERENCE = re.compile(r'(?:AO[1-3][a-z]?(?:\.\d+)*|RPA\s*\d+|\d+(?:\.\d+)+[a-z]?)', re.I)


def _response_boxes(page, top, bottom):
    """Accept stroked squares and the filled four-rule boxes used by some booklets."""
    rectangles = {
        tuple(item[1])
        for drawing in page.get_drawings()
        for item in drawing['items']
        if item[0] == 're' and top <= item[1].y0 and item[1].y1 <= bottom
    }
    rectangles = [fitz.Rect(coords) for coords in rectangles]
    boxes = [r for r in rectangles if 24 <= r.width <= 32 and abs(r.width - r.height) <= 2]
    horizontal = [r for r in rectangles if 24 <= r.width <= 32 and 0 < r.height <= 1.2]
    vertical = [r for r in rectangles if 24 <= r.height <= 32 and 0 < r.width <= 1.2]
    for upper in horizontal:
        for lower in horizontal:
            if not (24 <= lower.y1 - upper.y0 <= 32 and abs(upper.x0 - lower.x0) <= 1
                    and abs(upper.x1 - lower.x1) <= 1):
                continue
            sides = [r for r in vertical if abs(r.y0 - upper.y1) <= 1 and abs(r.y1 - lower.y0) <= 1]
            if (any(abs(r.x1 - upper.x0) <= 1 for r in sides)
                    and any(abs(r.x0 - upper.x1) <= 1 for r in sides)):
                boxes.append(fitz.Rect(upper.x0, upper.y0, upper.x1, lower.y1))
    return sorted(boxes, key=lambda r: (r.y0, r.x0))


def _standard_text(value):
    return ' '.join(normalize('NFKC', value).casefold().rstrip('.').split())


def _accepted_answer(scheme):
    lines = (unescape(re.sub(r'<[^>]+>', '', line)).strip()
             for line in re.split(r'<br\s*/?>', scheme['html']))
    return _standard_text(' '.join(line for line in lines if line and not SCHEME_REFERENCE.fullmatch(line)))


def complete_single_choice(unit, scheme, doc, positions, page_lines, reviewed_end=None):
    """Return true only when all printed options and the matching answer fit the pinned crop."""
    label = unit['label']
    if unit['marks'] != 1 or len(unit['regions']) != 1 or label not in positions:
        return False
    region, = unit['regions']
    page_number, y = positions[label]
    if region['page'] != page_number:
        return False
    later = [top for page, top in positions.values() if page == page_number and top > y + 5]
    if reviewed_end is not None:
        if reviewed_end <= y + 5 or reviewed_end >= doc[page_number - 1].rect.height:
            return False
        later.append(reviewed_end)
    if not later:
        return False
    end = min(later)
    page = doc[page_number - 1]
    w, h = page.rect.width, page.rect.height
    left, top, right, bottom = region['bbox']
    crop = fitz.Rect(left * w, top * h, right * w, bottom * h)
    body = [line for line in page_lines(page)
            if y - 2 <= line.box.y0 < end and .16 * w <= line.box.x0 < .88 * w]
    instructions = [line for line in body if TICK_ONE_BOX.fullmatch(line.text.strip())]
    if len(instructions) != 1:
        return False
    instruction, = instructions
    boxes = _response_boxes(page, instruction.box.y1, end)
    if (len(boxes) not in (3, 4) or any(abs(r.x0 - boxes[0].x0) > 2 or not crop.contains(r) for r in boxes)
            or any(b.y0 - a.y1 < 2 for a, b in zip(boxes, boxes[1:]))):
        return False
    options = []
    trailing_lines = [line for line in body if line.box.y0 > instruction.box.y1]
    for box in boxes:
        lines = [line for line in trailing_lines
                 if box.y0 - 1 <= line.box.y0 and line.box.y1 <= box.y1 + 1 and line.box.x1 < box.x0]
        if len(lines) != 1:
            return False
        options.append(lines[0])
    if len(options) != len(trailing_lines) or any(not crop.contains(line.box) for line in body):
        return False
    texts = {_standard_text(line.text) for line in options}
    return len(texts) == len(options) and _accepted_answer(scheme) in texts

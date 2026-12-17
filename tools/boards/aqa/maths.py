#!/usr/bin/env python3
"""Identify AQA Maths booklet units and matching official scheme rows in PDF coordinates."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from io import BytesIO
import json
from pathlib import Path
import re

import fitz
from PIL import Image, ImageOps

PART = r"(?:\s*\([a-z]{1,3}\))"
LABEL = re.compile(rf"^(\d{{1,2}})({PART}*)(?=\s|$)", re.I)
SCHEME_LABEL = re.compile(rf"^(\d{{1,2}})({PART}*)(?:\s*(?:continued|cont\.?))?$", re.I)
TARIFF = re.compile(r"\[\s*(\d{1,2})\s*marks?\s*\]", re.I)
MAX_MARKS = re.compile(r"(?:maximum mark(?: available)?|total mark) for this paper is (\d+)", re.I)
LOST = re.compile(r"(?:not reproduced|cannot be reproduced|has been removed|due to copyright)", re.I)
MC = re.compile(r"\b(?:circle|tick|shade|select|choose)\s+(?:\([^)]*\)\s*)?(?:one |the correct |your )?(?:answer|option|box)\b", re.I)
STOP = re.compile(r"^END OF QUESTIONS|^Additional (?:answer )?(?:page|space)", re.I)
RUBRIC = re.compile(r"^(?:Answer all questions|Do not write\b|outside the\b|box$|Turn over\b|"
                    r"Question \d+ continues|There (?:are no questions|is no question)|"
                    r"ANSWER IN THE SPACES PROVIDED|BLANK PAGE|DO NOT WRITE ON THIS PAGE|"
                    r"Copyright information|(?:End of )?Section [AB](?:\b|$)|"
                    r"Answer (?:all of |all )?questions?\b|[_\.]{8,})", re.I)
# Newer editions encode an answer-space rule as a control glyph and replacement characters.
ANSWER_RULE = re.compile(r"\x08\ufffd{85}")
# Some older PDFs extract the top stroke of a radical as repeated ligatures.
RADICAL_BAR = re.compile(r"ﬃ{8,}")
SCHEME_TOTAL = re.compile(r"^Question\s+(\d{1,2})\s+Total\b", re.I)
SUBTOTAL = re.compile(r"^Sub[- ]?total\b", re.I)
PAPER_TOTAL = re.compile(r"^(?:Question Paper Total|Total for Paper)\b", re.I)


@dataclass(frozen=True)
class Line:
    text: str
    box: tuple
    font: str
    bold: bool


@dataclass
class Segment:
    number: str
    part: str
    marks: int | None
    regions: list
    text: str
    bridge: list
    multiple_choice: bool = False

    @property
    def label(self):
        return self.number + self.part


def pdf_lines(page):
    """Read physical text lines without altering the source used for rendering."""
    lines = []
    for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
        for row in block.get('lines', []):
            spans = [span for span in row['spans'] if span['text'].strip()]
            text = ' '.join(''.join(span['text'] for span in row['spans']).split())
            if spans and text and row['dir'][0] > .98:
                lines.append(Line(text, tuple(row['bbox']), spans[0]['font'],
                                  bool(spans[0]['flags'] & fitz.TEXT_FONT_BOLD)))
    return sorted(lines, key=lambda line: (line.box[1], line.box[0]))


def geom(page):
    return {'cropbox': list(page.cropbox), 'mediabox': list(page.mediabox), 'rotation': page.rotation}


def region(page, box):
    rect = page.rect
    return {'page': page.number + 1, 'bbox': [
        round(box[0] / rect.width, 7), round(box[1] / rect.height, 7),
        round(box[2] / rect.width, 7), round(box[3] / rect.height, 7)]}


def question_margins(page):
    # Asymmetric official page furniture (old styles alternate left/right).
    sidebar_x = next((x for x, _, x1, _, t, *_ in page.get_text('blocks')
                      if x1 - x < 60 and 'Do not write\noutside' in t), None)
    if sidebar_x is not None and sidebar_x < page.rect.width / 2:
        return 50, page.rect.width - 43
    return 45, page.rect.width - 54


def question_graphics(page, left, right):
    boxes = []
    for drawing in page.get_drawings():
        x0, y0, x1, y1 = drawing['rect']
        w, h = x1 - x0, y1 - y0
        if min(right, x1) < max(left, x0) or y0 < 62 or y1 > page.rect.height - 62:
            continue
        if h > page.rect.height * .76 or (w > .83 * (right-left) and h < 1.6):
            continue                 # Page border and printed writing guides.
        if (h >= 3 or w >= 5) and any(min(c) < .99 for c in (drawing['fill'], drawing['color']) if c):
            boxes.append((x0, y0, x1, y1))
    boxes.extend(tuple(item['bbox']) for item in page.get_image_info()
                 if 55 < item['bbox'][1] and item['bbox'][3] < page.rect.height - 55)
    return boxes


def question_pages(doc):
    anchors, pages = [], {}
    stopped = False
    for page in list(doc)[1:]:
        if stopped:
            break
        left, right = question_margins(page)
        lines = pdf_lines(page)
        body = []
        for line in lines:
            x, y, x1, _ = line.box
            if x1 < left or x >= right or not 44 < y < page.rect.height - 70:
                continue
            # Some booklet editions place a centered folio just inside the text scan's top edge.
            if y < 52 and abs(x + x1 - page.rect.width) < 20 and line.text == str(page.number + 1):
                continue
            if STOP.match(line.text):
                anchors.append((page.number, y, '', ''))
                stopped = True
                break
            if RUBRIC.match(line.text):
                continue
            # Graph and multiple-choice option labels may share the left margin.
            label = LABEL.match(line.text) if (left <= x <= left + 31 and
                                              (line.bold or line.font.endswith('-b'))) else None
            if label:
                # MuPDF may combine a separate (iii) label with the first sentence.
                number, part = str(int(label.group(1))), re.sub(r'\s+', '', label.group(2))
                has_prompt = bool(line.text[label.end():].strip())
                nearby = [other for other in lines if min(101, left + 50) <= other.box[0] < right and
                          other.box[1] <= y + 8 and
                          (other.box[3] >= y - 2 or
                           (other.box[3] >= y - 5 and RADICAL_BAR.fullmatch(other.text))) and
                          not RUBRIC.match(other.text)]
                if has_prompt or part or nearby:
                    # Large integrals and radicals can extend above the printed question number.
                    low = min([y] + [other.box[1] for other in nearby if other.box[1] >= 44])
                    anchors.append((page.number, low, number, part))
            body.append(line)
        pages[page.number] = (left, right, body, question_graphics(page, left, right))
    if not stopped:
        anchors.append((len(doc)-1, doc[-1].rect.height-70, '', ''))
    return sorted(set(anchors)), pages


def bounded_content(doc, pages, start, end):
    for pi in range(start[0], end[0]+1):
        left, right, lines, graphics = pages[pi]
        low = start[1] - 1 if pi == start[0] else 44
        high = end[1] - 1 if pi == end[0] else doc[pi].rect.height - 70
        relevant = [line for line in lines if low <= line.box[1] < high]
        images = [box for box in graphics if low <= box[1] < high and box[3] <= high + 3]
        yield pi, left, right, low, high, relevant, images


def make_band(doc, pi, left, right, items, padding=5):
    return region(doc[pi], (left, min(item[1] for item in items) - padding,
                            right, max(item[3] for item in items) + padding))


def extract_questions(doc):
    cover = MAX_MARKS.search(' '.join(doc[0].get_text().split()))
    if not cover:
        raise ValueError('Question paper has no printed maximum')
    expected = int(cover.group(1))
    anchors, pages = question_pages(doc)
    segments = []
    printed_tariffs = sum(len(TARIFF.findall(line.text)) for _, _, lines, _ in pages.values() for line in lines)
    for start, end in zip(anchors, anchors[1:]):
        pi, top, number, part = start
        if not number:
            continue
        bands, bridge, texts = [], [], []
        mark, found_mc = None, False
        for pi, left, right, low, high, lines, images in bounded_content(doc, pages, start, end):
            found_mc = found_mc or any(MC.search(line.text) for line in lines)
            tariffs = [(line, TARIFF.search(line.text)) for line in lines if TARIFF.search(line.text)]
            if len(tariffs) > 1 or (tariffs and mark is not None):
                raise ValueError(f'Multiple tariffs in {number}{part} at PDF page {pi+1}: '
                                 f'{[line.text for line, _ in tariffs]}')
            if tariffs:
                line, match = tariffs[0]
                mark = int(match.group(1))
                limit = line.box[3] + 1
                if found_mc:
                    limit = high
            elif mark is not None:
                limit = high if found_mc else low
            else:
                limit = high
            own = [line for line in lines if line.box[1] <= limit and limit > low]
            tail = [line for line in lines if line not in own]
            # Some printed answer grids/plots sit after the tariff. Include a real
            # graphic there when the question instructs students to use that area.
            if tariffs and not found_mc and re.search(r'\b(?:sketch(?:ing)?|plot(?:ting)?|complet(?:e|ing)|draw(?:ing)?|shad(?:e|ing)|labell?(?:ing)?)\b',
                                                       ' '.join(item.text for item in own), re.I):
                after_graphics = [box for box in images if limit - 4 < box[1] < limit + 72
                                  and box[3] - box[1] > 14]
                if after_graphics:
                    limit = max(box[3] for box in after_graphics) + 18
                    own += [item for item in tail if item.box[1] <= limit]
                    tail = [item for item in tail if item not in own]
            own_boxes = [item.box for item in own] + [box for box in images if box[1] <= limit and limit > low]
            if own_boxes:
                bands.append(make_band(doc, pi, left, right, own_boxes))
                texts.extend(item.text for item in own)
            if tail:
                tail_graphics = [box for box in images if box[1] > limit]
                if tail_graphics or any(not ANSWER_RULE.fullmatch(line.text) for line in tail):
                    band = make_band(doc, pi, left, right, [line.box for line in tail] + tail_graphics)
                    # In 7367 Mechanics, the two reason fields complete (a).
                    # They do not introduce (b) or replace the original diagram.
                    if (not tail_graphics and re.fullmatch(r'Reason 1 _+ Reason 2 _+', ' '.join(
                            line.text for line in tail)) and re.search(r'\btwo reasons\b', ' '.join(texts), re.I)):
                        bands.append(band)
                    else:
                        bridge.append(band)
        if bands:
            segments.append(Segment(number, part, mark, bands, ' '.join(texts), bridge, found_mc))
    units = [s for s in segments if s.marks is not None]
    if len(units) != printed_tariffs or sum(s.marks for s in units) != expected:
        raise ValueError(f'Tariff reconciliation failed: {len(units)}/{printed_tariffs} printed tariffs, '
                         f'{sum(s.marks for s in units)}/{expected} printed marks')
    numbers = [int(s.number) for s in units]
    if numbers != sorted(numbers) or set(numbers) != set(range(1, numbers[-1]+1)):
        raise ValueError(f'Question labels out of order or incomplete: {numbers}')
    if len({s.label for s in units}) != len(units):
        raise ValueError('Duplicate printed question labels')
    return segments, expected


def assign_workspaces(pid, digest, segments):
    """Reunite a task with its post-tariff diagram or response fields.

    The first line of a new matrix or exponent can start *above* the next
    question number. Other material really does introduce the next part.
    Only move the reviewed source bands, checking both ends of the move.
    """
    review = json.loads(Path(__file__).with_name('maths-workspaces.json').read_bytes()).get(pid)
    if not review:
        return
    if review['qp'] != digest:
        raise ValueError(f'{pid}: changed question paper, check printed workspaces')
    for label, rule in review['units'].items():
        unit, = (s for s in segments if s.label == label and s.marks == rule['marks'])
        if unit.bridge != rule['tail']:
            raise ValueError(f'{pid} {label}: changed post-tariff material')
        if 'network' in rule:
            # The page for Figure 3 is printed after 8(b). Keep it here in
            # the booklet. Its two named uses are handled by the prompt review.
            unit.bridge = rule['network']
            continue
        target = unit
        if 'to' in rule:
            target = segments[segments.index(unit) + 1]
            if target.label != rule['to'] or target.marks is not None:
                raise ValueError(f'{pid} {label}: changed introduction')
        if target.regions != rule['before']:
            raise ValueError(f'{pid} {target.label}: changed prompt')
        target.regions = rule['regions']
        unit.bridge = []


def scheme_page(page):
    lines = pdf_lines(page)
    headings = [line for line in lines if line.text == 'Q' and line.box[0] < 95 and
                any('marking instruction' in match.text.lower() and
                    abs(match.box[1] - line.box[1]) < 5 for match in lines)]
    rules = [(dr['rect'][0], dr['rect'][1], dr['rect'][2], dr['rect'][3])
             for dr in page.get_drawings() if dr['rect'].width > 32 and dr['rect'].height < 1.4]
    return lines, headings, rules


def nearest_rule(rules, y, before=True):
    candidate = [r for r in rules if (-15 <= r[1] - y <= 1 if before else -1 <= r[3] - y <= 15)]
    if not candidate:
        return y + (-4 if before else 4)
    return (max(r[1] for r in candidate) - .45 if before else min(r[3] for r in candidate) + .45)


def exact_mark(lines, line):
    inline = re.search(r'\b(\d{1,2})$', line.text)
    if inline:
        return int(inline.group(1))
    digits = [int(other.text) for other in lines if re.fullmatch(r'\d{1,3}', other.text)
              and other.box[0] > line.box[2] and abs(other.box[1] - line.box[1]) <= 2]
    if not digits or len(set(digits)) != 1:
        raise ValueError(f'Scheme marks not legible at {line.text!r} {line.box}: {digits}')
    return digits[0]


def extract_schemes(doc, units):
    expected = {unit.label: unit.marks for unit in units}
    locations, totals, subtotals, paper_totals, pages = defaultdict(list), defaultdict(list), [], [], {}
    for page in doc:
        lines, headings, rules = scheme_page(page)
        pages[page.number] = (lines, headings, rules)
        for line in lines:
            x, y, x1, _ = line.box
            if not 64 < y < page.rect.height - 53:
                continue
            if (match := SCHEME_TOTAL.match(line.text)):
                q = str(int(match.group(1)))
                # A bare "Question n Total" does not end with the number n.
                totals[q].append((page.number, line, exact_mark(lines, line)))
            elif SUBTOTAL.match(line.text):
                subtotals.append((page.number, line, exact_mark(lines, line)))
            elif PAPER_TOTAL.match(line.text):
                paper_totals.append(exact_mark(lines, line))
            elif x < 90:
                # Use the printed question column to exclude coefficients in the
                # marking instructions. MuPDF can join a part label and its first
                # instruction when they share a line immediately below the heading.
                header = next((h for h in reversed(headings) if h.box[1] < y), None)
                match = SCHEME_LABEL.fullmatch(line.text) if x1 < 105 else None
                if match:
                    if header and abs((x + x1 - header.box[0] - header.box[2]) / 2) >= 18:
                        continue
                elif header and line.bold and y - header.box[1] < 48 and abs(x - header.box[0]) < 18:
                    match = LABEL.match(line.text)
                    if not match or not match.group(2):
                        continue
                if match:
                    label = str(int(match.group(1))) + re.sub(r'\s+', '', match.group(2))
                    if label in expected:
                        locations[label].append((page.number, y, line))
    if set(locations) != set(expected):
        raise ValueError(f'Scheme labels absent: {set(expected) - set(locations)}')
    by_question = Counter()
    for u in units:
        by_question[u.number] += u.marks
    for number, n in by_question.items():
        if n not in [t[2] for t in totals[number]]:
            raise ValueError(f'Question {number}: expected official scheme total {n}, '
                             f'found {[t[2] for t in totals[number]]}')
    if paper_totals and sum(expected.values()) not in paper_totals:
        raise ValueError(f'Scheme paper total {paper_totals}; questions give {sum(expected.values())}')

    flat = sorted((pi, y, label, line) for label, anchors in locations.items() for pi, y, line in anchors)
    result = defaultdict(list)
    verified = set()
    for index, (pi, y, label, line) in enumerate(flat):
        lines, headings, rules = pages[pi]
        prev = flat[index-1] if index else (-1, 0, '', None)
        following = flat[index+1] if index+1 < len(flat) else (len(doc), 0, '', None)
        if prev[:2] == (pi, y):
            raise ValueError(f'Ambiguous duplicated scheme label {label} at {pi+1}:{y}')
        safe_headers = [h for h in headings if 0 < y-h.box[1] < 55 and (pi, h.box[1]) > prev[:2]]
        # A tall first cell may centre the label below the first mark
        # (e.g. 7357/3 June 2022 Q18a). Require an actual award above it.
        if not safe_headers and prev[0] != pi and len(headings) == 1:
            header = headings[0]
            above = [l for l in lines if header.box[1] < l.box[1] < y]
            if (any(295 < l.box[0] < 385 and re.fullmatch(r'[MAB]\d', l.text) for l in above)
                    and not any('total' in l.text.lower() for l in above)):
                safe_headers.append(header)
        start_line = safe_headers[-1] if safe_headers else line
        top = nearest_rule(rules, start_line.box[1])
        number = re.match(r'\d+', label).group(0)
        boundaries = [item for item in subtotals if (pi, y) < (item[0], item[1].box[1]) < following[:2]]
        question_ends = [item for item in totals[number] if (pi, y) < (item[0], item[1].box[1]) < following[:2]]
        printed_end = boundaries[-1] if boundaries else question_ends[0] if question_ends else None
        if printed_end:
            end_page, finish_line, tariff = printed_end
            if tariff != expected[label]:
                raise ValueError(f'Scheme tariff {tariff} for {label}, expected {expected[label]}')
            bottom = nearest_rule(pages[end_page][2], finish_line.box[3], before=False)
            verified.add(label)
        elif following[2] == label:
            # An explicitly repeated continuation label can start on a new page.
            end_page, bottom = following[0], nearest_rule(pages[following[0]][2], following[1])
        else:
            raise ValueError(f'Missing subtotal or total for {label} at PDF page {pi+1}')
        for hp in range(pi, end_page + 1):
            page = doc[hp]
            hlines, _, hrules = pages[hp]
            content = [item for item in hlines if 65 < item.box[1] < page.rect.height - 60]
            if not content:
                continue
            y0 = top if hp == pi else nearest_rule(hrules, min(item.box[1] for item in content))
            y1 = bottom if hp == end_page else nearest_rule(hrules, max(item.box[3] for item in content), before=False)
            x0 = min([r[0] for r in hrules if y0-1 <= r[1] <= y1+1] or [32]) - .5
            x1 = max([r[2] for r in hrules if y0-1 <= r[1] <= y1+1] or [page.rect.width - 32]) + .5
            if y1 > y0 + 4:
                band = region(page, (max(28, x0), y0, min(page.rect.width-25, x1), y1))
                # A repeated label can re-include a whole continuation header.
                # Keep it once, without discarding any distinct marking row.
                if result[label] and result[label][-1]['page'] == band['page']:
                    left, start, right, end = result[label][-1]['bbox']
                    l, t, r, b = band['bbox']
                    if l <= left and t <= start and r >= right and b >= end:
                        result[label].pop()
                result[label].append(band)
    if verified != set(expected):
        raise ValueError(f'Missing verified scheme tariffs: {set(expected) - verified}')
    return dict(result)


def render(doc, regions, *, zoom=1.55, gap=9, align="left"):
    """Render losslessly with the PDF CropBox, the same geometry as text extraction."""
    images, starts = [], []
    for band in regions:
        page = doc[band['page']-1]
        x0, y0, x1, y1 = band['bbox']
        rect = fitz.Rect(x0*page.rect.width, y0*page.rect.height, x1*page.rect.width, y1*page.rect.height)
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=rect, alpha=False)
        image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        histogram = ImageOps.grayscale(image).histogram()
        if sum(histogram[:155]) < 14:
            raise ValueError(f'Inkless crop from page {band["page"]}: {band["bbox"]}')
        images.append(image)
        starts.append(pix.x)
    if not images:
        raise ValueError('No crop regions')
    result = images[0]
    if len(images) > 1:
        width = max(i.width for i in images)
        offsets = {
            'left': [0] * len(images),
            'center': [(width - image.width) // 2 for image in images],
            'page': [x - min(starts) for x in starts],
        }[align]
        width = max(x + i.width for x, i in zip(offsets, images))
        height = sum(i.height for i in images) + gap * (len(images)-1)
        result = Image.new('RGB', (width, height), 'white')
        y = 0
        for x, image in zip(offsets, images):
            result.paste(image, (x, y))
            y += image.height + gap
    sink = BytesIO()
    result.save(sink, 'WEBP', lossless=True, method=4)
    return sink.getvalue(), result.size


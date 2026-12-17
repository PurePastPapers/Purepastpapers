"""OCR Further Mathematics question tariffs and landscape mark-scheme rows."""
from dataclasses import dataclass
from collections import defaultdict
import re

import fitz

LABEL = re.compile(r'\(([a-zA-Z]{1,4})\)')
MARK = re.compile(r'\[\s*(\d{1,2})\s*\]')
REFERENCE = re.compile(r'^(\d{1,2})\s*((?:\([a-zA-Z]{1,4}\)\s*)*)$')
QUESTION_END = re.compile(r'END OF QUESTION PAPER|BLANK PAGE|Copyright Information', re.I)
REMOVED = re.compile(r'(?:material|content|extract|image|figure|question|text|source).{0,65}(?:removed|redacted|omitted|not reproduced).{0,55}(?:copyright|permission)|(?:removed|omitted|redacted) due to (?:third.party )?copyright|content unavailable for copyright', re.I | re.S)
ROMAN = frozenset(('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'))


@dataclass(frozen=True, order=True)
class Location:
    page: int
    y: float


@dataclass(frozen=True)
class Row:
    y: float
    end: float
    words: tuple

    @property
    def text(self):
        return ' '.join(word[4] for word in self.words)


@dataclass
class Unit:
    number: str
    label: str
    marks: int
    regions: list
    context: list
    text: str


@dataclass
class Question:
    number: str
    regions: list
    units: list
    excluded: str | None = None


def rows(page, tolerance=2):
    groups = []
    for word in sorted(page.get_text('words'), key=lambda item: (item[1], item[0])):
        if groups and abs(word[1] - groups[-1][0][1]) < tolerance:
            groups[-1].append(word)
        else:
            groups.append([word])
    for group in groups:
        yield Row(min(w[1] for w in group), max(w[3] for w in group), tuple(sorted(group)))


def region(page_number, left, top, right, bottom):
    return {'page': page_number + 1, 'bbox': [left, top, right, bottom]}


def content_bounds(page, sample=False):
    body = [word for word in page.get_text('words') if 38 < word[1] < page.rect.height - 45
            and 32 < word[0] < page.rect.width - 33]
    if not body:
        return None
    cutoff = next((row.y for row in rows(page) if QUESTION_END.search(row.text)), page.rect.height-49)
    body = [word for word in body if word[1] < cutoff]
    if not body:
        return None
    y0, y1 = min(word[1] for word in body), max(word[3] for word in body)
    for rect in (drawing['rect'] for drawing in page.get_drawings()):
        if 37 < rect.y0 < cutoff and 32 < rect.x0 and rect.x1 < page.rect.width-30:
            y0, y1 = min(y0, rect.y0), max(y1, rect.y1)
    for image in page.get_image_info():
        rect = fitz.Rect(image['bbox'])
        if 37 < rect.y0 < cutoff and 32 < rect.x0 and rect.x1 < page.rect.width-30:
            y0, y1 = min(y0, rect.y0), max(y1, rect.y1)
    return max(36, y0 - 4), min(cutoff, y1+4)


def content_regions(document, bounds, start, end, tight=False):
    result = []
    for index in range(start.page, end.page+1):
        if index not in bounds:
            continue
        page = document[index]
        lo, hi = bounds[index]
        start_y = max(lo, start.y) if index == start.page else lo
        end_y = min(hi, end.y) if index == end.page else hi
        if tight:
            ink = [word for word in page.get_text('words')
                   if start_y <= word[1] < end_y and 32 < word[0] < page.rect.width-32]
            if not ink:
                continue
            end_y = min(end_y, max(word[3] for word in ink)+4)
        if end_y > start_y+3:
            result.append(region(index, 37, start_y, page.rect.width-37, end_y))
    return result


def region_text(pdf, regions):
    return ' '.join(' '.join(pdf[item['page']-1].get_text(clip=fitz.Rect(item['bbox']), sort=True).split())
                    for item in regions).strip()


def prompt_events(document, pages):
    next_question = 1
    previous_x = None
    bounds = {}
    events = []
    for index in pages:
        page = document[index]
        if (bounds_on_page := content_bounds(page)) is None:
            continue
        bounds[index] = bounds_on_page
        for row in rows(page):
            if not bounds_on_page[0] <= row.y < bounds_on_page[1]:
                continue
            words = row.words
            first = words[0]
            if first[4] == str(next_question) and 29 < first[0] < 64:
                if previous_x is None or abs(previous_x - first[0]) < 9:
                    x = first[0]
                    if len(words) > 1 or abs(x - (previous_x or x)) < 2:
                        previous_x = x
                        events.append((Location(index, first[1]), 'q', str(next_question), first[3]))
                        next_question += 1
                        words = words[1:]
            if previous_x is not None and words:
                for i, word in enumerate(words[:4]):
                    labels = LABEL.findall(word[4])
                    if not labels or ''.join(f'({label})' for label in labels) != word[4] or word[0] > previous_x + 91:
                        break
                    if word[0] >= previous_x + 13:
                        events.append((Location(index, word[1]), 'label', (labels, word[0]-previous_x, i), word[3]))
            for word in words:
                if word[2] >= page.rect.width * 0.852 and (match := MARK.fullmatch(word[4])):
                    events.append((Location(index, word[1]), 'marks', int(match[1]), word[3]))
    return events, bounds


def part_path(labels, x, i, active):
    if len(labels) > 1 or i:
        return (*active, *labels)
    token = labels[0]
    if token.isupper():
        return (*tuple(s for s in active if not s.isupper()), token)
    if token in ROMAN and (len(token) > 1 or x > 35 or not active
                           or active[-1] in ROMAN and not any(s == 'h' for s in active)):
        parent = active[:1] if x > 35 and active and active[0] not in ROMAN else ()
        return (*parent, token)
    return (token,)


def extract_questions(document, pages, expected):
    events, bounds = prompt_events(document, pages)
    questions = []
    total = 0
    question_number = None
    last_tariff = None
    for pos, kind, value, line_end in events:
        edge = Location(pos.page, max(38, pos.y-5))
        if kind == 'q':
            if question_number is not None:
                questions.append(finish_question(document, bounds, question_number, opening, last_tariff, units))
            question_number, opening = value, edge
            active, labels, units, shared = (), {}, [], []
            last_tariff = None
        elif kind == 'label' and question_number is not None:
            tokens, offset, i = value
            active = part_path(tokens, offset, i, active)
            labels[active] = edge
        elif kind == 'marks':
            if question_number is None:
                raise ValueError(f'Printed tariff on page {pos.page + 1} before question 1')
            ending = Location(pos.page, line_end + 4)
            start = labels.get(active, opening)
            label = ''.join(f'({token})' for token in active)
            if any(unit.label == label for unit in units):
                raise ValueError(f'Q{question_number}{label}: repeated tariff on page {pos.page+1}')
            if active and not units:
                shared = content_regions(document, bounds, opening, labels[(active[0],)], tight=True)
            context = list(shared)
            for depth in range(1, len(active)):
                prefix = active[:depth]
                if prefix not in labels or any(unit.label == ''.join(f'({v})' for v in prefix) for unit in units):
                    continue
                prefix_end = min(where for context_key, where in labels.items()
                                 if context_key[:depth] == prefix and len(context_key) > depth)
                if labels[prefix] < prefix_end:
                    context.extend(content_regions(document, bounds, labels[prefix], prefix_end, tight=True))
            if last_tariff is not None and last_tariff < start:
                bridge = content_regions(document, bounds, last_tariff, start, tight=True)
                for item in bridge:
                    if item not in context:
                        context.append(item)
            own = content_regions(document, bounds, start, ending)
            if not own:
                raise ValueError(f'Q{question_number}{label}: missing crop')
            text = region_text(document, own)
            units.append(Unit(question_number, label, value, own, context, text))
            total += value
            last_tariff = ending
    if question_number is None:
        raise ValueError('No question anchors found')
    questions.append(finish_question(document, bounds, question_number, opening, last_tariff, units))
    if total != expected:
        raise ValueError(f'Printed tariffs total {total}, expected {expected}')
    return questions


def finish_question(document, bounds, number, opening, end, units):
    if not units:
        raise ValueError(f'Q{number}: no printed tariff found')
    full = content_regions(document, bounds, opening, end)
    excluded = 'Copyright-removed information in the official question' if REMOVED.search(region_text(document, full)) else None
    return Question(number, full, units, excluded)


def scheme_tables(pdf, pages, known):
    """Locate contiguous table bands by their printed question and part references."""
    scheme = defaultdict(list)
    previous = None
    for index in pages:
        page = pdf[index]
        if page.rect.width < page.rect.height:
            continue
        layout = list(rows(page))
        headers = [row for row in layout if re.search(r'\bQuestion\b', row.text)
                   and re.search(r'\b(?:Answer|Expected response)\b', row.text)
                   and re.search(r'\bMarks?\b', row.text)]
        header = headers[0] if headers else None
        alternative = next((row for row in layout if 45 < row.y < 110 and
                            re.search(r'Alternative (?:method|solution)', row.text, re.I)), None)
        if header is None and (previous is None or alternative is None):
            continue
        heading = header or alternative
        table_top = heading.y - 2
        table_body = header.end-3 if header else table_top
        verticals = []
        for drawing in page.get_drawings():
            box = drawing['rect']
            if box.width < 2 and box.height > 5:
                verticals.append(box)
            for item in drawing['items']:
                if item[0] == 'l':
                    box = fitz.Rect(item[1], item[2]).normalize()
                    if box.width < 2 and box.height > 5:
                        verticals.append(box)
        crossing = [rect for rect in verticals if rect.y0 < heading.end+3 and rect.y1 > heading.y+1]
        left = min((rect.x0 for rect in crossing if 20 < rect.x0 < 125), default=32)
        right = max((rect.x1 for rect in crossing if page.rect.width * 0.82 < rect.x1 < page.rect.width-20),
                    default=page.rect.width-32)
        if header:
            question = next(word for word in header.words if word[4] == 'Question')
            answer = next(word for word in header.words if word[4] in ('Answer', 'Expected'))
            x_limit = min((rect.x0 for rect in crossing if question[2]+2 < rect.x0 < answer[0]),
                          default=min(answer[0]-8, page.rect.width*0.151))
        else:
            x_limit = left + 2
        candidates = [
            rect.y1 for rect in verticals if (abs(rect.x0-left) < 2 or abs(rect.x1-right) < 2)
            and rect.y0 > table_top-3 and rect.y1 < page.rect.height-23
        ]
        table_rows = [row for row in layout if table_body <= row.y < page.rect.height-33
                      and any(left < word[0] < right for word in row.words)]
        if not table_rows:
            continue
        end = max(candidates, default=max(row.end for row in table_rows))
        anchors = []
        for row in table_rows:
            text = ''.join(word[4] for word in row.words if left-1 < word[0] < x_limit)
            match = REFERENCE.fullmatch(text)
            if match:
                ref = (match[1], match[2])
                if ref not in known:
                    nested = [k for k in known if k[0] == ref[0] and k[1].startswith(ref[1])]
                    if len(nested) != 1:
                        continue
                    ref = nested[0]
            elif previous and text and re.fullmatch(r'(?:\([A-Za-z]{1,4}\))+', text) and (previous[0], text) in known:
                ref = previous[0], text
            else:
                continue
            if not anchors or anchors[-1][1] != ref:
                before = [rect.y0 for rect in verticals if abs(rect.x0-left) < 2 and row.y-6 < rect.y0 < row.y+2]
                anchors.append((max(before, default=row.y-2)-0.7, ref))
        if not anchors and previous:
            anchors = [(table_body, previous)]
        elif anchors and previous and anchors[0][0] > table_body+15:
            if any(row.y < anchors[0][0]-4 for row in table_rows):
                anchors.insert(0, (table_body, previous))
        for i, (start, ref) in enumerate(anchors):
            bottom = anchors[i+1][0] if i+1 < len(anchors) else end
            if bottom > start+3:
                scheme[ref].append(region(index, left-1, start, right+1, bottom+1))
                previous = ref
    return dict(scheme)


def repair_prompt_geometry(units, pdf):
    """Expand printed prompt crops to include characters crossing their edges.

    Tall mathematical expressions extend outside the line containing a tariff
    or part label. Expansion is limited to 26 points, the body of the page and
    neighbouring scored units. Context crops may not absorb a scored part.
    """
    from copy import deepcopy

    originals = {id(u): deepcopy(u['question_regions']) for u in units}

    def fix(item, low, high):
        page = pdf[item['page']-1]
        box = item['bbox']
        # OCR tables can extend a few points beyond the body-text margin.
        box[0] = min(box[0], 27)
        box[2] = max(box[2], page.rect.width-27)
        start, end = box[1], box[3]
        low, high = max(36, low, start-26), min(page.rect.height-35, high, end+26)
        start, end = max(start, low), min(end, high)
        words = [w for w in page.get_text('words') if box[0] < w[0] < box[2]]
        top, bottom = start, end
        # PDF word rectangles join vertically stacked glyphs in tall formulae.
        for _ in range(8):
            above = [w[1] for w in words if w[1] < top < w[3] and w[1] >= low]
            below = [w[3] for w in words if w[1] < bottom < w[3] and w[3] <= high]
            new_top = max(low, min(above, default=top)-1) if above else top
            new_bottom = min(high, max(below, default=bottom)+1) if below else bottom
            if new_top == top and new_bottom == bottom:
                break
            top, bottom = new_top, new_bottom
        box[1], box[3] = top, bottom

    # Parser bridges can consist solely of fragments of the adjacent
    # formulae. They are not standalone stimulus and must not pin a part edge.
    for unit in units:
        keep = []
        for r in unit['context_regions']:
            pg = pdf[r['page']-1]
            left, lo, right, hi = r['bbox']
            complete = any(left < w[0] < right and lo <= w[1] and w[3] <= hi
                           for w in pg.get_text('words'))
            if hi-lo < 26 and not complete:
                continue
            keep.append(r)
        unit['context_regions'] = keep

    # Work in page order so the preceding corrected part is a hard boundary.
    by_page = defaultdict(list)
    for unit in units:
        for r in unit['question_regions']:
            by_page[r['page']].append((unit, r))
    for page_number, regions in by_page.items():
        regions.sort(key=lambda pair: pair[1]['bbox'][1])
        previous_end = 36
        page = pdf[page_number-1]
        for index, (unit, r) in enumerate(regions):
            upper = page.rect.height-35
            if index+1 < len(regions):
                next_unit, following = regions[index+1]
                next_start = following['bbox'][1]
                # The parser leaves padding before the next label. Use the
                # printed label as the boundary, so a tall fraction can extend
                # into that blank padding without exposing the next part.
                labels = [w[1] for w in page.get_text('words')
                          if 30 < w[0] < 145 and next_start <= w[1] < next_start+25
                          and (LABEL.fullmatch(w[4]) or w[4] == next_unit['question'])]
                upper = min(labels, default=next_start)-0.5
            lower = previous_end
            for context in unit['context_regions']:
                if context['page'] != page_number:
                    continue
                c0, c1 = context['bbox'][1], context['bbox'][3]
                if c0 < r['bbox'][1]-10 and c1 <= r['bbox'][1]+1:
                    lower = max(lower, c1)
                elif c0 < r['bbox'][1] < c1:
                    lower = max(lower, r['bbox'][1])
            fix(r, lower, upper)
            previous_end = r['bbox'][3]

    scored = [s for unit in units for s in unit['question_regions']]
    for unit in units:
        revised = []
        for r in unit['context_regions']:
            lo, hi = r['bbox'][1], r['bbox'][3]
            same_page = [s for s in scored if s['page'] == r['page']]
            for s in same_page:
                if s['bbox'][1] <= lo < s['bbox'][3] < hi:
                    lo = s['bbox'][3]
            r['bbox'][1] = lo
            lower = max((s['bbox'][3] for s in same_page if s['bbox'][3] <= lo), default=36)
            upper = min((s['bbox'][1] for s in same_page if s['bbox'][1] >= hi), default=pdf[r['page']-1].rect.height-35)
            # If an expanded scored part overlaps a context edge, clip context.
            original_own = originals[id(unit)]
            for s in same_page:
                intentional = any(o['page'] == r['page'] and lo < o['bbox'][1] < hi for o in original_own)
                if intentional:
                    upper = min(upper, hi)
                elif lo < s['bbox'][1] < hi and s['bbox'][3] >= hi:
                    hi = s['bbox'][1]
            clipped = hi < r['bbox'][3]
            r['bbox'][3] = hi
            if clipped:
                upper = min(upper, hi)
            if hi > lo+3:
                fix(r, lower, upper)
                # Remove any scored region that the original bridge or edge
                # expansion overlapped. Preserve the deliberately overlapping
                # stem only when its own original prompt starts inside it.
                intentional_own = any(o['page'] == r['page'] and r['bbox'][1] < o['bbox'][1] < r['bbox'][3]
                                      for o in original_own)
                segments = [(r['bbox'][1], r['bbox'][3])]
                for s in same_page:
                    if intentional_own and any(s is own for own in unit['question_regions']):
                        continue
                    a, b = s['bbox'][1], s['bbox'][3]
                    segments = [(lo2, hi2) for lo, hi in segments
                                for lo2, hi2 in ((lo, min(hi, a)), (max(lo, b), hi)) if hi2 > lo2+3]
                for lo2, hi2 in segments:
                    fragment = {'page': r['page'], 'bbox': [r['bbox'][0], lo2, r['bbox'][2], hi2]}
                    if hi2-lo2 < 26:
                        pg = pdf[r['page']-1]
                        if not any(fragment['bbox'][0] < w[0] < fragment['bbox'][2] and lo2 <= w[1] and w[3] <= hi2
                                   for w in pg.get_text('words')):
                            continue
                    revised.append(fragment)
        # Both the parent prefix and a bridge to the first roman numeral
        # can capture the same lines. Preserve the wider vertical range,
        # including a diagram above the final line, just once.
        distinct = []
        for area in revised:
            if distinct and area['page'] == distinct[-1]['page']:
                previous = distinct[-1]['bbox']
                left, top, right, bottom = area['bbox']
                if (left, right, bottom) == (previous[0], previous[2], previous[3]):
                    previous[1] = min(previous[1], top)
                    continue
            distinct.append(area)
        unit['context_regions'] = distinct

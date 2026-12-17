"""Scope Pearson's indicative content and official levels to one 9PL0 essay."""
import re

from extract import lines, region

REF = re.compile(r'^([1-7])\s*(?:\(([abc])\)|([abc]))?\s*\.?\)?(?:\s+((?:Using|Evaluate|Examine|Analyse|Analyze|To what|With reference|Assess)\b.*))?$', re.I)
GUIDE = re.compile(r'^Guidelines\s+for\s+', re.I)
GRID = re.compile(r'^Level\s*(?:Mark|$)', re.I)
PUBLISHER = re.compile(r'^(?:Pearson Education Limited\. Registered|with its registered office at 80 Strand, London|'
                       r'Pearson Edexcel Level 3 Advanced GCE in Politics|August 2022 ©|'
                       r'For information about Pearson Qualifications|Registered Office:|VAT Reg No)', re.I)


def label(line):
    match = REF.fullmatch(line)
    if not match:
        return None
    return match[1] + (match[2] or match[3] or '').lower()


def scheme_lines(doc, start, stop):
    pages = []
    for i in range(start, stop):
        page = doc[i]
        pages.append([l for l in lines(page)
                      if -1 < l.box[1] < page.rect.height - 12 and l.text and not PUBLISHER.search(l.text)])
    return {i: ls for i, ls in enumerate(pages, start)}


def candidates(doc, pages):
    anchors, guides, grids = [], [], []
    for i, ls in pages.items():
        w, h = doc[i].rect.width, doc[i].rect.height
        for j, line in enumerate(ls):
            text, box = line.text, line.box
            if GUIDE.match(text):
                guides.append((i, box[1], text))
            if GRID.match(text) and box[0] < .2 * w:
                row = [l for l in ls[j:j + 7] if abs(l.box[1] - box[1]) < 3]
                if any(re.search(r'\bMark\b', l.text) for l in row):
                    grids.append((i, box[1]))
            key = label(text)
            if not key:
                continue
            intersect = [l for l in ls[max(0, j - 8):j + 8] if abs(l.box[1] - box[1]) < 24]
            # Whole Q2 is the only unlettered anchor; in the older layout the left
            # table cell literally says "2" and requires a nearby question header.
            previous = [
                header for header in ls
                if header.text.lower() == 'question' and header.box[0] < .25 * w
                and -2 < box[1] - header.box[1] < 155
                and (abs(header.box[0] - box[0]) < 16 or any(
                    (other.text == 'Indicative content' or other.text.startswith('AO1'))
                    and abs(other.box[1] - header.box[1]) < 4 for other in ls))
            ]
            previous = previous[-1:]
            command = REF.fullmatch(text)[4]
            if key == '2' and not command and not previous and not (
                    box[0] < .2 * w and any('AO1' in l.text for l in intersect)):
                continue
            if key == '2' and box[1] > h - 55:
                continue
            if key != '2' and not key[1:]:
                continue
            top = min([l.box[1] for l in previous] + [box[1]])
            anchors.append((key, i, top, box[1], text))
    return anchors, guides, grids


def positions_to_regions(doc, pages, start, end):
    out = []
    for i in range(start[0], min(end[0] + 1, max(pages) + 1)):
        page = doc[i]
        lo = start[1] if i == start[0] else 0
        hi = end[1] if i == end[0] else page.rect.height - 10
        rows = [l for l in pages[i] if lo - .2 <= l.box[1] < hi - .2 and not re.fullmatch(r'\d{1,3}', l.text)]
        # A new indicative-content table sometimes starts just above the
        # boundary. Its column headings alone do not belong to the prior grid.
        if all(l.text.lower() in {'question number', 'question', 'number', 'indicative content'} for l in rows):
            continue
        boxes = [l.box for l in rows]
        x0, x1 = min(b[0] for b in boxes), max(b[2] for b in boxes)
        y0, y1 = min(b[1] for b in boxes), max(b[3] for b in boxes)
        # Use the actual next-row boundary even on pages split across two items.
        out.append(region(page, max(0, y0 - 3), min(page.rect.height, hi - .3, y1 + 3),
                          max(0, x0 - 6), min(page.rect.width, x1 + 8)))
    return out


def original_levels(doc, pages, first, last):
    return [l.text for i, ls in pages.items() for l in ls if first <= (i, l.box[1]) < last]


def guides_for(component, guides, starts):
    mapped = {key: [] for key in starts}
    essay = [g for g in guides if 'essay question' in g[2].lower()]
    for i, y, text in guides:
        lower = text.lower()
        match = re.search(r'questions?\s+(\d)\s*\(?([abc])?', lower)
        if component in ('01', '02'):
            number = (match[1] if match else '1' if 'source question' in lower
                      else '2' if 'essay question' in lower else '')
            keys = [key for key in starts if key.startswith(number)] if number else [
                key for key in starts if key[0] in '34567']
        elif 'essay question' in lower:
            if len(essay) > 1:
                keys = [next(key for key, pos in starts.items() if key.startswith('3') and pos >= (i, y))]
            else:
                keys = [key for key in starts if key.startswith('3')]
        elif match:
            if '+' in lower or 'and' in lower or re.search(r'[–—-]\d', lower):
                keys = [key for key in starts if key.startswith(match[1])]
            else:
                keys = [match[1] + (match[2] or '')]
        else:
            continue
        for key in keys:
            if key in mapped:
                mapped[key].append((i, y))
    return mapped


def scoped_schemes(doc, component, expected, first, stop, paper_id):
    pages = scheme_lines(doc, first, stop)
    anchors, guides, grids = candidates(doc, pages)
    starts = {}
    for key, i, top, _, text in anchors:
        if key not in expected or key in starts:
            continue
        if key == '2' and not any((i, top) >= (gp, gy) for gp, gy, gt in guides
                                  if re.fullmatch(r'Guidelines for Question 2', gt, re.I)) and 'SAMPLE' not in paper_id:
            continue
        starts[key] = (i, top)
    # October 2020 Paper 2 labels this question across two lines of a narrow
    # table column. Its "4(b) To" cell is still a genuine question start.
    for i, ls in pages.items():
        for l in ls:
            if l.text == '4(b) To' and '4b' in expected:
                starts.setdefault('4b', (i, min(x.box[1] for x in ls if x.text == 'Question')))
    if set(starts) != set(expected) or sorted(starts, key=starts.get) != list(expected):
        raise ValueError(f'Scheme heading inventory mismatch. Expected {list(expected)}, found {starts}')
    mapped = guides_for(component, guides, starts)
    section_headers = {(i, l.box[1]) for i, ls in pages.items() for l in ls
                       if re.match(r'^Section [ABC](?::|$)', l.text)
                       and any(i == page and 0 < y - l.box[1] < 65 for page, y, _ in guides)}
    boundaries = sorted(set(starts.values()) | {(i, y) for i, y, _ in guides} | section_headers | {(stop, 0)})
    misplaced_grid = None
    if paper_id == 'EDX_9PL0_2024_JUNE_01':
        # The official scheme prints Q2's essay grid after the Q1(b)
        # indicative content and immediately before the Q2 AO guidance.
        grid_page = 10
        mark_title = next(l for l in pages[grid_page] if l.text == 'Mark')
        misplaced_grid = ((grid_page, mark_title.box[1]), mapped['2a'][0])
        boundaries = sorted(set(boundaries) | {misplaced_grid[0]})
    output = {}
    for key, start in starts.items():
        next_boundary = next(b for b in boundaries if b > start)
        # A guide on the same page can spell out both question references,
        # but a new item always starts at its distinct indicative-content row.
        own = positions_to_regions(doc, pages, start, next_boundary)
        own_text = original_levels(doc, pages, start, next_boundary)
        guidance = []
        guide_text = []
        for g in mapped[key]:
            stop_guide = next(b for b in boundaries if b > g)
            guidance.extend(positions_to_regions(doc, pages, g, stop_guide))
            guide_text.extend(original_levels(doc, pages, g, stop_guide))
        if misplaced_grid and key.startswith('2'):
            guidance.extend(positions_to_regions(doc, pages, *misplaced_grid))
            guide_text.extend(original_levels(doc, pages, *misplaced_grid))
        if paper_id == 'EDX_9PL0_2019_JUNE_3A' and key in ('3a', '3b'):
            # The shared essay grid follows 3(c), the final option.
            last_start = next(grid for grid in grids if grid > starts['3c'])
            last_end = (stop - 1, 0)
            guidance.extend(positions_to_regions(doc, pages, last_start, last_end))
            guide_text.extend(original_levels(doc, pages, last_start, last_end))
        if paper_id == 'EDX_9PL0_2021_NOVEMBER_3B' and key == '1b':
            # Both 12-mark Section A questions use the one grid on pages
            # 3–4. The separate Q1(a) indicative content begins after it.
            shared_start = next(grid for grid in grids if grid < starts['1a'])
            guidance.extend(positions_to_regions(doc, pages, shared_start, starts['1a']))
            guide_text.extend(original_levels(doc, pages, shared_start, starts['1a']))
        text = ' '.join(guide_text + own_text)
        if 'No rewardable material' not in text:
            # A shared grid follows the specific indicative content in some
            # older Paper 3 layouts. Limit this fallback to Q1's same rubric.
            if component.startswith('3') and key == '1a':
                sibling_start = starts['1b']
                sibling_end = next(b for b in boundaries if b > sibling_start)
                same_grid = next((grid for grid in grids if sibling_start < grid < sibling_end), None)
                if same_grid:
                    guidance.extend(positions_to_regions(doc, pages, same_grid, sibling_end))
                    text += ' ' + ' '.join(original_levels(doc, pages, same_grid, sibling_end))
            # October 2020 3A borrowed a common short-answer grid, but the
            # printed Q1(b) guide is still distinct and must not be included.
            if 'No rewardable material' not in text:
                raise ValueError(f'No verified levels grid for {key}')
        if not own:
            raise ValueError(f'No indicative content for {key}')
        output[key] = {'guidance_regions': guidance, 'indicative_regions': own}
    return output

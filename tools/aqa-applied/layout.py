"""AQA GCSE written-paper geometry for Business, PE and Food."""
from collections import defaultdict
import re

import fitz

from tools.boards.aqa import science_layout as board
from tools.boards.aqa.science_schemes import horizontal_rules

CASE = re.compile(r'^Item ([A-E])(?:[:.–—]|$)', re.I)
CASE_REF = re.compile(r'\bItem ([A-E])\b', re.I)
SECTION = re.compile(r'^Section ([A-C])\b', re.I)
SCHEME_MARK = re.compile(r'^\[\s*(\d{1,2}) marks?\s*\]$', re.I)
# Printed wording or table rows between the relevant question labels, inspected against the PDFs.
LEAD_IN_PARTS = {
    'AQA_8132_2022_JUNE_01': '02.2',
    'AQA_8132_2022_JUNE_02': '01.11',
}
CONTINUED_TABLE_PARTS = {
    'AQA_8585_2022_JUNE_W': '04.5',
    'AQA_8585_2025_JUNE_W': '02.1',
}
CREDIT = re.compile(r'item .*not (?:be )?reproduced|item .*cannot be reproduced|not reproduced here|copyright restrictions', re.I)


def label_of(row, rail):
    text = re.sub(r'\s+', '', row.text)
    if row.box.x0 > rail.x0+40 or row.box.x1 > rail.x0+84 or row.size < 8:
        return None
    if re.fullmatch(r'\d{2}(?:\.\d{1,2})?', text) and 'bold' in row.font.lower():
        return board.canonical_label(text)
    return None


def segments(doc, stream, start, end, specs, *, exact_limit=True):
    rows = stream[start:end]
    regions = board.source_regions(doc, specs, rows)
    if exact_limit and end < len(stream) and regions and rows[-1].page == stream[end].page:
        ymax = (stream[end].box.y0 - 1) / doc[stream[end].page].rect.height
        if ymax - regions[-1]['bbox'][1] > .012:
            regions[-1]['bbox'][3] = min(regions[-1]['bbox'][3], ymax)
    return regions


def paper_rows(doc, cover, last):
    stream, specs = [], {}
    for index in range(cover, last):
        page = doc[index]
        shapes = board.table_rectangles(page)
        rail = board.page_edges(page, shapes)
        specs[index] = (rail, shapes)
        rows = board.assemble_question_labels(
            sorted(board.lines(page, split_question_digits=True), key=lambda r: (round(r.box.y0, 1), r.box.x0)),
            rail)
        # A PDF can place the command baseline a fraction before the left-hand number.
        order = sorted(rows, key=lambda r: (round(r.box.y0, 1), r.box.x0))
        for i, row in enumerate(order):
            if not label_of(row, rail):
                continue
            k = i
            while k and row.box.y0 - order[k-1].box.y0 < 6 and order[k-1].box.x0 > row.box.x1:
                k -= 1
            if k != i:
                order.insert(k, order.pop(i))
        for row in order:
            if board.STOP.match(row.text):
                break
            if (not (rail.x0 - 2 < row.box.x0 < rail.x1 - 5 and rail.y0 - 4 < row.box.y0 < rail.y1)
                    or board.FURNITURE.fullmatch(row.text) and not SECTION.match(row.text)
                    or re.fullmatch(r'\d{1,2}', row.text) and row.box.x0 > rail.x1 - 30):
                continue
            stream.append(row)
    return stream, specs


def extract_questions(path, document, kind, paper_id):
    with fitz.open(path) as doc:
        cover = document['cover_page']
        stream, specs = paper_rows(doc, cover, document.get('last_page', len(doc)))
        markers = []
        for i, row in enumerate(stream):
            rail = specs[row.page][0]
            if label := label_of(row, rail):
                markers.append((i, 'label', label))
            elif kind == '8132' and (case := CASE.match(row.text)) and 'bold' in row.font.lower():
                markers.append((i, 'case', case[1]))
            elif section := SECTION.fullmatch(row.text):
                markers.append((i, 'section', section[1]))
        units, issues, cases, stems, item, section = [], [], {}, {}, None, 'A'
        figures = {}
        for cursor, (start, marker, label) in enumerate(markers):
            end = markers[cursor+1][0] if cursor+1 < len(markers) else len(stream)
            raw = stream[start:end]
            if marker == 'section':
                section = label
                continue
            if marker == 'case':
                item = label.upper()
                cases[item] = (segments(doc, stream, start, end, specs), any(CREDIT.search(r.text) for r in raw))
                continue
            parent = label.partition('.')[0]
            marks = [(idx, mark) for idx, row in enumerate(raw)
                     if (mark := SCHEME_MARK.fullmatch(row.text))
                     and row.box.x1 > specs[row.page][0].x1 - 90]
            if not marks and '.' not in label:
                if len(raw) == 1:
                    continue
                stems[parent] = (segments(doc, stream, start, end, specs), any(CREDIT.search(r.text) for r in raw))
                continue
            if len(marks) != 1:
                issues.append(f'{label}: {len(marks)} printed tariffs')
                continue
            at, mark = marks[0]
            after, pending = board.post_tariff(raw[:at+1], raw[at+1:], stream[end] if end<len(stream) else None,
                                              specs[raw[0].page][0])
            if label == CONTINUED_TABLE_PARTS.get(paper_id):
                if not pending:
                    issues.append(f'{label}: expected continuation table rows')
                after, pending = after + pending, []
            content = raw[:at+1]+after
            text = ' '.join(row.text for row in content[1:] if not SCHEME_MARK.fullmatch(row.text))
            stem, removed = stems.get(parent, ([], False))
            found = set(CASE_REF.findall(text))
            if item and kind == '8132':
                found.add(item)
            sources = sorted(letter for letter in found if letter in cases)
            if kind == '8132' and any(letter not in cases for letter in found):
                issues.append(f'{label}: referenced Item is not available in the source')
            for letter in sources:
                removed |= cases[letter][1]
            case_regions = [r for letter in sources for r in cases[letter][0]]
            context = stem + case_regions
            previous_gap = units[-1]['gap'] if units else []
            if label == LEAD_IN_PARTS.get(paper_id):
                if not previous_gap or previous_gap[-1]['page'] != raw[0].page+1:
                    issues.append(f'{label}: expected an adjacent printed lead-in')
                context += previous_gap
            elif previous_gap and kind != '8132':
                same_page = previous_gap[-1]['page'] == raw[0].page+1
                if same_page and (units[-1]['parent'] == parent or raw[0].page+1 != units[-1]['page']):
                    context += previous_gap
            removed |= any(CREDIT.search(row.text) for row in content)
            local_figures = board.figure_bands(doc, specs, content)
            for figure, num in board.FIGURE.findall(text):
                key = f'{figure.lower()} {num.lower()}'
                if key not in local_figures and key in figures:
                    status, regions = figures[key]
                    context += regions
                    removed |= status == 'removed'
            figures.update(local_figures)
            refs = [board.canonical_label(value) for value in board.NUM_REF.findall(text)]
            uses_answer = board.DEPENDENCY.search(text) or re.search(
                r'\b(?:identified|calculated|named|stated|given) (?:by you )?in Question \d', text, re.I)
            dependency = refs if uses_answer else []
            dependency = [u['label'] for u in units if u['label'] in dependency]
            own = segments(doc, stream, start, start+len(content), specs, exact_limit=(not pending))
            gap = board.source_regions(doc, specs, pending) if pending else []
            units.append({'label':label,'parent':parent,'text':text,'marks':int(mark[1]),'section':section,
                          'page':raw[0].page+1,'regions':own,'context_regions':board.merge_regions(context),
                          'case_regions':{letter: cases[letter][0] for letter in sources},'removed':removed,
                          'dependencies':dependency,'gap':gap,
                          'multiple_choice': {r.text[0] for r in content if board.CHOICE.match(r.text)} >= set('ABCD')})
        return units, issues


def scheme_labels(rows, code, expected, page):
    if code == '8582':
        rail = fitz.Rect(36, 55, page.rect.width-30, page.rect.height-47)
        for row in board.assemble_question_labels(rows, rail):
            if label := label_of(row, rail):
                if label in expected:
                    yield label, row.box.y0, None
        return
    for row in rows:
        is_key = code == '8132' and row.text in {f'1.{i}' for i in range(1,7)}
        if not (38 < row.box.x0 < (190 if is_key else 105) and ('bold' in row.font.lower() or is_key)):
            continue
        if not re.fullmatch(r'\d{1,2}(?:\.\d{1,2})?', row.text):
            continue
        label = board.canonical_label(row.text)
        nearby = [other for other in rows if abs(other.box.y0-row.box.y0) < 3 and other.box.x0 > row.box.x1]
        if code == '8585' and '.' not in label:
            part = next((r for r in nearby if 100 < r.box.x0 < 150 and r.text.isdecimal()), None)
            if part:
                label += '.'+str(int(part.text))
        marks = next((int(r.text) for r in nearby if r.box.x0 > page.rect.width*.83 and r.text.isdecimal()), None)
        if label in expected:
            yield label, row.box.y0, marks


def extract_schemes(path, document, code, units):
    expected = {u['label']:u for u in units}
    with fitz.open(path) as doc:
        rows = {p.number: sorted((r for r in board.lines(p, split_marking_labels=True)
                                if 52 < r.box.y0 < p.rect.height-52),
                                key=lambda r: (round(r.box.y0,1),r.box.x0))
                for p in list(doc)[document['cover_page']:]}
        markers = [(page, y, label, marks) for page, page_rows in rows.items()
                   for label, y, marks in scheme_labels(page_rows, code, expected, doc[page])]
        if [m[2] for m in markers] != list(expected):
            from collections import Counter
            counts = Counter(m[2] for m in markers)
            raise ValueError(f'Scheme labels do not reconcile: missing {sorted(set(expected)-counts.keys())}, '
                             f'non-unique {[k for k,v in counts.items() if v!=1]}')
        rules = {p.number: horizontal_rules(p) for p in doc}
        schemes = {}
        for index, (page, y, label, value) in enumerate(markers):
            stop_page, stop_y, *_ = (markers[index+1] if index+1 < len(markers) else (len(doc), 0))
            key = code == '8132' and label.startswith('01.') and expected[label]['multiple_choice']
            if key:
                next_label = markers[index+1] if index+1 < len(markers) else None
                if next_label and next_label[0] == page and next_label[2] in {f'01.{i}' for i in range(2,7)}:
                    key_bottom = (stop_y + y)/2 if stop_y-y < 13 else stop_y-2
                else:
                    cap = next((r.box.y0 for r in rows[page] if r.box.y0 > y and 'mark for each correct answer' in r.text.lower()), y+34)
                    key_bottom = cap-1
                stop_page, stop_y = page, key_bottom+3
                value = 1
            regions = []
            found = value
            for number in range(page, min(stop_page+1, len(doc))):
                p = doc[number]
                table_rules = rules[number]
                start = y-2 if number == page else 54
                end = stop_y-3 if number == stop_page else p.rect.height-54
                if number == page:
                    rule = max((r[0] for r in table_rules if y-12 < r[0] < y), default=start)
                    start = rule-.75
                if number == stop_page and not key:
                    rule = max((r[0] for r in table_rules if stop_y-14 < r[0] < stop_y-2), default=end)
                    end = rule-.75
                if number==stop_page and code=='8585':
                    next_heading = [r.box.y0 for r in rows[number] if r.text in ('Question','Qu')
                                    and r.box.x0 < 105 and stop_y-48 < r.box.y0 < stop_y-6]
                    if next_heading:
                        end = min(end,min(next_heading)-2)
                body = [r for r in rows[number] if start-1 <= r.box.y0 < end
                        and not re.match(r'^(?:Copyright|Assessment objective grid|Question Number|Total for this section)', r.text, re.I)]
                if not body:
                    continue
                if found is None:
                    found = next((int(printed[1]) for r in body if (printed := SCHEME_MARK.fullmatch(r.text))), None)
                if key:
                    heading = next((r for r in rows[number] if r.text == 'Question' and r.box.x0 < 180), None)
                    if heading:
                        regions.append(board.source_region(doc,number,fitz.Rect(41,heading.box.y0-2,p.rect.width-40,heading.box.y1+12)))
                if code == '8585':
                    heading = [r for r in rows[number] if r.text in ('Question','Qu') and r.box.x0 < 105 and r.box.y1 < start]
                    if heading and number==page:
                        row = heading[-1]
                        regions.append(board.source_region(doc,number,fitz.Rect(41,row.box.y0-2,p.rect.width-40,min(start,row.box.y1+11))))
                low = min(end,max(r.box.y1 for r in body)+4)
                if low > start + 2:
                    regions.append(board.source_region(doc,number,fitz.Rect(41,start,p.rect.width-38,low)))
            if found != expected[label]['marks'] or not regions:
                raise ValueError(f"{label}: printed scheme cap {found!r} != {expected[label]['marks']} or no regions")
            schemes[label] = {'regions':regions,'marks':found}
        return schemes

"""Read the official AQA science marking tables and retain complete part rows."""
from collections import defaultdict
import html
import re

import fitz

try:
    from .science_biology_archive import reviewed_rows
    from .science_layout import canonical_label, lines, source_region
except ImportError:
    from science_biology_archive import reviewed_rows
    from science_layout import canonical_label, lines, source_region

REF = re.compile(r'^\s*(\d{1,2}(?:\s*\.\s*\d{1,2})?)(?:\s*\(continued\))?\s*$', re.I)
QUESTION = re.compile(r'^Question(?:\s+number|\s+Marking Guidance)?$',re.I)
MARKS = re.compile(r'^Marks?(?:\s*/\s*AO|\s+Comments)?$',re.I)
VALUE = re.compile(r'^(?:max\s+)?\[?(\d{1,2})(?:\s*(?:max\b|\(.*|marks?\b))?\]?$', re.I)
NUMBERED_AWARD = re.compile(r'^M([1-9]\d?)$')
AO = re.compile(r'\bAO[1-4]\b',re.I)
OPTION = re.compile(r'^([A-D])(?:\s*\(AO[1-4]\))?$')
OBJECTIVE_KEY = re.compile(r'Keys to Objective Test Questions.*each correct answer is worth 1 mark', re.I)


def horizontal_rules(page, width_ratio=.72, footer_margin=49):
    pieces = []
    for path in page.get_drawings():
        for item in path['items']:
            if item[0] == 'l' and abs(item[1].y-item[2].y)<.65:
                x0,x1 = sorted((item[1].x,item[2].x))
                rect = fitz.Rect(x0,item[1].y,x1,item[2].y)
            elif item[0] == 're':
                rect = item[1]
            else:
                continue
            if rect.width >= 8 and rect.height <= .8 and 52 < rect.y0 < page.rect.height-footer_margin:
                pieces.append((rect.y0,rect.x0,rect.x1))
    ruled = []
    for y,x0,x1 in sorted(pieces):
        if ruled and abs(ruled[-1][0]-y) < .8:
            ruled[-1][1].append((x0,x1))
        else:
            ruled.append((y,[(x0,x1)]))
    complete = []
    for y,segments in ruled:
        joined = []
        for x0,x1 in sorted(segments):
            if joined and x0 < joined[-1][1] + 10:
                joined[-1][1] = max(joined[-1][1],x1)
            else:
                joined.append([x0,x1])
        for x0,x1 in joined:
            if x1-x0 > page.rect.width*width_ratio and 18 < x0 < page.rect.width*.17:
                complete.append((y,x0,x1))
    return complete


def center(line):
    return (line.box.y0+line.box.y1)/2


def column_headings(rows, heading):
    return [row for row in rows if abs(center(row)-center(heading)) < 11]


def column_position(page, heading, value):
    center_x = min(value.box.x0+14, (value.box.x0+value.box.x1)/2)
    borders = set()
    for drawing in page.get_drawings():
        box = drawing['rect']
        if box.width < 1.5 and box.height > 11 and box.y0 < center(heading) < box.y1:
            borders.add(box.x0)
    left = max((x for x in borders if x < center_x-2), default=center_x-23)
    right = min((x for x in borders if x > center_x+2), default=center_x+29)
    return (left, right)


def marks_before_ao(page, reference, rows_right):
    borders = set()
    for drawing in page.get_drawings():
        box = drawing['rect']
        if box.width < 1.5 and box.height > 11 and box.y0 < center(reference) < box.y1 and box.x0 <= rows_right + 2:
            borders.add(round(box.x0, 1))
    aligned = []
    for edge in sorted(borders):
        if not aligned or edge - aligned[-1] > 2:
            aligned.append(edge)
    if len(aligned) >= 5 and abs(aligned[-1] - rows_right) < 3:
        return tuple(aligned[-3:-1])
    return (-1, -1)


def answer_key_rows(doc, page, rows, labels, columns):
    question, key = columns
    refs = []
    for row in rows:
        match = REF.fullmatch(row.text)
        if not match or not (question-15 < (row.box.x0+row.box.x1)/2 < question+15):
            continue
        label = canonical_label(match[1])
        option = next((r for r in rows if OPTION.fullmatch(r.text)
                       and key-13 < (r.box.x0+r.box.x1)/2 < key+13 and abs(center(r)-center(row)) < 2), None)
        if labels.get(label) == 1 and option:
            refs.append((row, label, OPTION.fullmatch(option.text)[1]))
    rules = horizontal_rules(page, width_ratio=.60)
    data = {}
    for i, (row, label, key) in enumerate(refs):
        above = [rule for rule in rules if rule[0] < center(row)]
        below = [rule for rule in rules if rule[0] > center(row)]
        if above and below and center(row)-above[-1][0] < 90 and below[0][0]-center(row) < 90:
            start, x0, x1 = above[-1]
            end = below[0][0]
        else:
            start = (center(refs[i-1][0])+center(row))/2 if i else row.box.y0-5
            end = (center(refs[i+1][0])+center(row))/2 if i+1 < len(refs) else row.box.y1+5
            x0 = question-34
            x1 = page.rect.width*.91
        data[label] = {
            'regions': [source_region(doc,page.number,fitz.Rect(x0-1,start-1,x1+1,end+1))],
            'html': f'<p>Official answer: {key}</p>', 'marks': 1, 'answer_key': key,
        }
    return data


def unheaded_key_columns(rows, labels, width):
    # Legacy key tables pair an option with a separately printed tariff. Some
    # options also name the assessment objective in their cell.
    positions = []
    for row in rows:
        if (not row.text.isdecimal() or canonical_label(row.text) not in labels
                or not 29 < row.box.x0 < width*.18):
            continue
        aligned = [r for r in rows if abs(center(r)-center(row)) < 2 and r.box.x0 > row.box.x1]
        option = next((r for r in aligned if r.box.x0 < width*.4 and OPTION.fullmatch(r.text)),None)
        if option and any(r.text == '1' and r.box.x0 > option.box.x1+12 for r in aligned):
            positions.append(((row.box.x0+row.box.x1)/2, (option.box.x0+option.box.x1)/2))
    if len(positions) < 3 or any(abs(value-first) > 3 for row in positions for value,first in zip(row,positions[0])):
        return None
    return positions[0]


def grid_key_rows(doc,page,rows,labels,header):
    result = {}
    for question_row in (r for r in rows if r.text=='Q' and r.box.x0 < 110 and r.box.y0 > header.box.y0):
        answers = next((r for r in rows if r.text=='A' and abs(r.box.x0-question_row.box.x0)<3
                        and 12 < center(r)-center(question_row) < 28),None)
        if not answers:
            continue
        cells = [r for r in rows if abs(center(r)-center(question_row))<2
                 and r.box.x0>question_row.box.x1 and r.text.isdecimal()]
        for cell in cells:
            label = canonical_label(cell.text)
            if labels.get(label)!=1:
                continue
            x = (cell.box.x0+cell.box.x1)/2
            key = next((v for v in rows if abs(center(v)-center(answers))<2
                        and abs((v.box.x0+v.box.x1)/2-x)<7 and OPTION.fullmatch(v.text)),None)
            if not key:
                continue
            bounds = fitz.Rect(x-15,question_row.box.y0-3,x+15,key.box.y1+3)
            result[label] = {'regions':[source_region(doc,page.number,bounds)],
                             'html':f'<p>Official answer: {key.text}</p>', 'marks':1, 'answer_key':key.text}
    return result


def objective_number_bands(rows, labels):
    question_bands = defaultdict(list)
    for row in rows:
        if row.text.isdecimal() and canonical_label(row.text) in labels:
            question_bands[round(center(row))].append(row)
    for band in question_bands.values():
        if len(band) < 5:
            continue
        band.sort(key=lambda row: row.box.x0)
        xs = [(row.box.x0 + row.box.x1) / 2 for row in band]
        spacing = (xs[-1] - xs[0]) / (len(xs) - 1)
        if spacing >= 20 and all(abs(x - (xs[0] + i * spacing)) <= 2 for i, x in enumerate(xs)):
            yield band, xs


def unheaded_grid_key_rows(doc, page, rows, labels):
    if not labels:
        return {}
    candidates = []
    split_grid = False
    for band, xs in objective_number_bands(rows, labels):
        y = center(band[0])
        answers = [row for row in rows if 13 < center(row) - y < 28]
        candidates.append((page.number, band, xs, answers))
    if page.number:
        previous = doc[page.number - 1]
        prior_rows = list(lines(previous))
        for band, xs in objective_number_bands(prior_rows, labels):
            if not any(OBJECTIVE_KEY.search(row.text) and row.box.y0 < band[0].box.y0
                       for row in prior_rows) or previous.rect.height - band[0].box.y1 >= 90:
                continue
            # The question-number row can sit at the foot of the preceding page.
            answers = [row for row in rows if 53 < row.box.y0 < 81]
            split_grid = True
            candidates.append((previous.number, band, xs, answers))
    result = {}
    for question_page, band, xs, answers in candidates:
        for question, x in zip(band, xs):
            matches = [row for row in answers if abs((row.box.x0 + row.box.x1) / 2 - x) < 3
                       and OPTION.fullmatch(row.text) and (split_grid or 'Bold' in row.font)]
            label = canonical_label(question.text)
            if len(matches) != 1 or label in result:
                return {}
            answer = matches[0]
            key = OPTION.fullmatch(answer.text)[1]
            if question_page == page.number:
                bounds = fitz.Rect(x-15, question.box.y0-3, x+15, answer.box.y1+3)
                regions = [source_region(doc, page.number, bounds)]
            else:
                number_bounds = fitz.Rect(x-15, question.box.y0-3, x+15, question.box.y1+3)
                answer_bounds = fitz.Rect(x-15, answer.box.y0-3, x+15, answer.box.y1+3)
                regions = [source_region(doc, question_page, number_bounds),
                           source_region(doc, page.number, answer_bounds)]
            result[label] = {'regions': regions, 'html': f'<p>Official answer: {key}</p>',
                             'marks': 1, 'answer_key': key}
    return result if result.keys() == labels.keys() else {}


def terminal_answer_key_rows(doc, objective):
    """Read a complete legacy answer key from the final two ruled pages."""
    if len(objective) < 20:
        return {}
    result = {}
    option_text = re.compile(r'^[A-D](?:\s*&\s*[A-D])?$')
    for page in list(doc)[-2:]:
        width = page.rect.width
        rows = list(lines(page))
        rules = [rule for rule in horizontal_rules(page, width_ratio=.4, footer_margin=35)
                 if rule[2] - rule[1] < width*.58]
        found = 0
        for row in rows:
            if not (row.text.isdecimal() and 48 < row.box.x0 < width*.13):
                continue
            label = canonical_label(row.text)
            if label not in objective or label in result:
                continue
            options = [r for r in rows if row.box.x1+12 < r.box.x0 < width*.4
                       and abs(center(r)-center(row)) < 2 and option_text.fullmatch(r.text)]
            above = next((rule for rule in reversed(rules) if 0 < center(row)-rule[0] < 24), None)
            below = next((rule for rule in rules if 0 < rule[0]-center(row) < 24), None)
            if (len(options) != 1 or not above or not below or
                    not above[1] < row.box.x0 < options[0].box.x1 <= above[2] or
                    any(abs(x-y) > 2 for x,y in zip(above[1:],below[1:]))):
                continue
            key = options[0].text
            box = fitz.Rect(above[1]-1, above[0]-1, above[2]+1, below[0]+1)
            result[label] = {'regions': [source_region(doc,page.number,box)],
                             'html': f'<p>Official answer: {key}</p>', 'marks': 1, 'answer_key': key}
            found += 1
        if found < 10:
            return {}
    return result if result.keys() == objective.keys() else {}


def html_cells(rows, header, mark_column, rows_left, rows_right):
    # Keep independent columns in reading order. The original image carries visual equations and diagrams.
    primary, notes, mark = [], [], []
    for row in sorted(rows,key=lambda r: (r.box.y0,r.box.x0)):
        if row.box.x0 < rows_left+4 or (row.box.x1 <= rows_left+62 and REF.fullmatch(row.text)):
            continue
        if mark_column[0] <= row.box.x0 and row.box.x1 <= mark_column[1]:
            mark.append(row.text)
        elif row.box.x0>=rows_right:
            notes.append(row.text)
        else:
            primary.append(row.text)
    def lines_html(parts):
        return '<br>'.join(html.escape(text) for text in parts)
    result = f'<p>{lines_html(primary)}</p>'
    if notes:
        result += f'<p><strong>Official guidance</strong><br>{lines_html(notes)}</p>'
    return result,mark


def extract(path, units, *, aliases=None, alternative_rows=(), pinned_rows=None, automatic_credits=None, inherited_question_rail_pages=()):
    labels = {u['label']: u['marks'] for u in units}
    objective = {u['label']:1 for u in units if u['marks']==1 and u['multiple_choice'] and '.' not in u['label']}
    aliases = aliases or {}
    reviewed_labels = set(alternative_rows) | set(pinned_rows or {}) | set(automatic_credits or {})
    if set(aliases) & labels.keys() or not (set(aliases.values()) | reviewed_labels) <= labels.keys():
        raise ValueError('Scheme review does not match the question labels')
    found = defaultdict(lambda: {'entries':[],'values':[],'continuation_values':[],'numbered':[],'totals':[],'html':[]})
    previous_label = None
    previous_page = None
    essay_guidance = defaultdict(list)
    essay = None
    keys = {}
    key_columns = None
    with fitz.open(path) as doc:
        reviewed = reviewed_rows(path, doc, labels, pinned_rows, automatic_credits)
        mark_location = None
        last_question_rail = None
        for page in doc:
            page_lines = sorted(lines(page, split_marking_labels=True),key=lambda line: (line.box.y0,line.box.x0))
            width = page.rect.width
            headings = [r for r in page_lines if QUESTION.fullmatch(r.text) and
                        26 < r.box.x0 < width*.18 and 53 < r.box.y0 < page.rect.height-55]
            if grid := next((r for r in page_lines if OBJECTIVE_KEY.search(r.text)),None):
                keys.update(grid_key_rows(doc,page,page_lines,labels,grid))
            if heading := next((r for r in headings if any(v.text == 'Key' for v in column_headings(page_lines,r))),None):
                key_header = next(v for v in column_headings(page_lines,heading) if v.text == 'Key')
                key_columns = tuple((r.box.x0+r.box.x1)/2 for r in (heading,key_header))
            if key_columns:
                keys.update(answer_key_rows(doc,page,page_lines,labels,key_columns))
                continue
            if not headings and page.number == len(doc)-1:
                missing_keys = {label: tariff for label, tariff in objective.items() if label not in keys}
                if grid_keys := unheaded_grid_key_rows(doc,page,page_lines,missing_keys):
                    keys.update(grid_keys)
                    continue
            if not headings and (columns := unheaded_key_columns(page_lines,objective,width)):
                keys.update(answer_key_rows(doc,page,page_lines,objective,columns))
                continue
            if guidance_heading := next((r for r in page_lines if re.fullmatch(r'Question \d{1,2} Level of response marking guidance',r.text,re.I)),None):
                essay = canonical_label(re.search(r'\d+',guidance_heading.text)[0])
            if essay and not headings:
                # A written marking row can precede the essay guidance on its opening page.
                top = guidance_heading.box.y0 if guidance_heading else 53
                body = [r for r in page_lines if top <= r.box.y0 < page.rect.height-45]
                if body:
                    box = fitz.Rect(30,body[0].box.y0-4,width-25,max(r.box.y1 for r in body)+4)
                    essay_guidance[essay].append(source_region(doc,page.number,box))
                continue
            if headings:
                essay = None
            rules = horizontal_rules(page)
            if not rules:
                continue
            # The leftmost table-column title fixes the question rail. Numbers in
            # equations and numbered descriptors can equal real question labels.
            if headings:
                last_question_rail = headings[0].box.x0
            rail = last_question_rail if headings or page.number + 1 in inherited_question_rail_pages else 46
            if rail is None:
                raise ValueError(f'Page {page.number+1}: continuation has no preceding question rail')
            refs = [(r,canonical_label(REF.fullmatch(r.text)[1])) for r in page_lines
                    if rail-7 <= r.box.x0 < rail+28 and
                       55 < r.box.y0 < page.rect.height-49 and REF.fullmatch(r.text)]
            refs = [(r, aliases.get(label,label)) for r,label in refs if label in labels or label in aliases]
            if not refs and not headings:
                continue
            if previous_label and previous_page == page.number-1 and refs:
                first_ref = min(center(r) for r,_ in refs)
                first_header = min((center(r) for r in headings), default=first_ref)
                for low, high in zip(rules,rules[1:]):
                    start,x0,x1=low
                    end=high[0]
                    if end>=first_header or end-start<14 or x1-x0 >= width*.9:
                        continue
                    continuation = [r for r in page_lines if start < center(r) < end and
                                    x0+50 < r.box.x0 < x1-3]
                    if not continuation or any(QUESTION.fullmatch(r.text) or MARKS.fullmatch(r.text) for r in continuation):
                        continue
                    if any(r for r in page_lines if start < center(r) < end and
                           x0+7 < r.box.x0 < x0+48 and REF.fullmatch(r.text)):
                        continue
                    crops = found[previous_label]['entries']
                    crops.append(source_region(doc,page.number,fitz.Rect(x0-2,start-1,x1+2,end+1)))
                    text, marks = html_cells(continuation,None,mark_location or (-1,-1),x0,x1)
                    # A section total can share the mark column with a continued row.
                    if not any(start < center(r) < end and x0 <= r.box.x0 < x0+48
                               and r.text.casefold() == 'total' for r in page_lines):
                        found[previous_label]['continuation_values'].extend(
                            int(m[1]) for val in marks if (m:=VALUE.fullmatch(val))
                        )
                    found[previous_label]['html'].append(text)
            for r,label in refs:
                above_rules = [rule for rule in rules if rule[0] < center(r) and rule[1] <= r.box.x0]
                below_rules = [rule for rule in rules if rule[0] > center(r)]
                if not above_rules:
                    continue
                start, x0, x1 = above_rules[-1]
                if below_rules:
                    end = next((rule[0] for rule in below_rules if abs(rule[1]-x0) < 4), below_rules[0][0])
                elif headings and len(refs) == 1 and any(
                    y > center(r) and abs(left-x0) < 3 and abs(right-x1) < 3
                    for y,left,right in horizontal_rules(page, footer_margin=20)
                ):
                    # An overlong table may close below the running footer.
                    # The matching borders establish the row; keep the footer outside the crop.
                    end = page.rect.height-51
                else:
                    continue
                if end-start < 13:
                    continue
                header = next((head for head in reversed(headings) if center(head) < center(r)),None)
                start_header = None
                if header:
                    same_heading = column_headings(page_lines,header)
                    mark_header = next((v for v in reversed(same_heading) if MARKS.fullmatch(v.text)),None)
                    if mark_header:
                        mark_location = column_position(page,header,mark_header)
                    notes_header = next((v for v in same_heading if re.search(r'Comments?|Guidelines?|Additional',v.text,re.I)),None)
                    right = (notes_header.box.x0-25) if notes_header else x1+1
                    h_above = [rule for rule in rules if rule[0] < center(header)]
                    h_below = [rule for rule in rules if rule[0] > center(header)]
                    if h_above and h_below:
                        start_header = (h_above[-1][0],h_below[0][0])
                else:
                    right=x1+1
                if not mark_location:
                    continue
                totals = [v for v in page_lines if re.fullmatch(r'Total',v.text,re.I) and
                          x0 <= v.box.x0 < rail+50 and center(r) < center(v) < end]
                if totals:
                    end = min(v.box.y0 for v in totals)-1
                row_lines = [line for line in page_lines
                             if start < center(line) < end and x0-1 < line.box.x0 < x1+1 and line is not r]
                row_ref_labels = {canonical_label(REF.fullmatch(other.text)[1]) for other in row_lines
                                  if other in {ref for ref,_ in refs}}
                if row_ref_labels:
                    continue
                candidate_regions = list(essay_guidance[label.partition('.')[0]]) if labels[label] == 25 else []
                if start_header and abs(start-start_header[1]) < 10:
                    start = start_header[0]
                elif start_header:
                    candidate_regions.append(source_region(doc,page.number,fitz.Rect(x0-2,start_header[0]-1,x1+2,start_header[1]+1)))
                candidate_regions.append(source_region(doc,page.number,fitz.Rect(x0-2,start-1,x1+2,end+1)))
                text, marks = html_cells(row_lines,header,mark_location,x0,right)
                values = [int(m[1]) for val in marks if (m:=VALUE.fullmatch(val))]
                if not values and header and any(v.text == 'AO' for v in same_heading):
                    shifted = marks_before_ao(page,r,x1)
                    fallback_text, shifted_marks = html_cells(row_lines,header,shifted,x0,right)
                    if shifted_values := [int(m[1]) for val in shifted_marks if (m:=VALUE.fullmatch(val))]:
                        text, marks, values = fallback_text, shifted_marks, shifted_values
                if labels[label] == 25 and values == [25]:
                    # Keep the explanations below the indicative-content table.
                    tail = [v for v in page_lines if end < v.box.y0 < page.rect.height-49]
                    if tail:
                        candidate_regions.append(source_region(doc,page.number,fitz.Rect(
                            x0-2,end+1,x1+2,max(v.box.y1 for v in tail)+4)))
                found[label]['entries'].extend(candidate_regions)
                found[label]['values'].extend(values)
                found[label]['numbered'].extend(int(m[1]) for val in marks if (m:=NUMBERED_AWARD.fullmatch(val)))
                found[label]['totals'].append(sum(values))
                found[label]['html'].append(text)
                previous_label,previous_page = label,page.number
        if objective and not keys:
            keys.update(terminal_answer_key_rows(doc, objective))
    output, errors = {}, []
    for label,mark in labels.items():
        if label in reviewed:
            output[label] = reviewed[label]
            continue
        if label in keys:
            output[label] = keys[label]
            continue
        entry = found.get(label)
        if not entry:
            errors.append(f'{label}: marking row missing')
            continue
        actual = sum(entry['values'])
        numbered = entry['numbered']
        if (actual != mark and numbered and len(numbered)==len(set(numbered))
                and all(1 <= number <= mark for number in numbered)):
            actual += len(numbered)
        if label in alternative_rows and len(entry['totals']) > 1 and set(entry['totals']) == {mark}:
            actual = mark
        # Some older schemes divide a part's numerical awards across two pages.
        if actual != mark and actual + sum(entry['continuation_values']) == mark:
            actual = mark
        if actual != mark:
            errors.append(f'{label}: scheme marks {entry["values"]} differ from {mark} printed')
            continue
        output[label]={'regions':entry['entries'],'html':''.join(entry['html']),'marks':actual}
    return output, errors

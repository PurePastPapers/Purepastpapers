"""Read older 7357 and 7367 schemes with bare totals and printed marks columns."""
from collections import Counter, defaultdict
import re

from .maths import PART, exact_mark, nearest_rule, pdf_lines, region

ROW_START = re.compile(rf'^(?:(\d{{1,2}})([a-z])?|(?=\())({PART}*)(?=\s|$)', re.I)
ROW_TOTAL = re.compile(r'^(?:Sub[- ]?total|(?:Question(?: \d{1,2})? )?Total)(?:\s+\d{1,3})?$', re.I)
MARK_CODE = re.compile(r'[MBARDE](\d)[A-Z]{0,2}')

# Physical PDF pages and the top edge of the source table row, in points.
# These editions place some first instructions above the printed part label.
REVIEWED_ROW_TOPS = {
    # 7367 June 2019 Discrete. The label is centred against several lines
    # of reasoning, including the mapping and resource histogram on new pages.
    '1e72a715f0384c28d66f0db8da1fb1affdd35ae09800f1f3616cda1e6cb97934': {
        '4(c)': (7, 418.1), '5(a)(ii)': (9, 86.9), '5(b)(ii)': (10, 203.5),
        '6(b)': (11, 471.4), '7(a)(ii)': (12, 161.9), '7(b)(i)': (12, 238.2),
        '7(b)(ii)': (13, 86.9), '8(c)(i)': (15, 86.9), '8(c)(ii)': (15, 496),
    },
    # 7367 November 2020 Paper 1. Keep the first B1 on p9 in 6(d)
    # and retain the final notes on complex roots and integration constants.
    '72f96d31dc5d9fcae99227dc90eea249786e6ef78bd567494223fd17750a9673': {
        '4(b)': (7, 345.2), '6(d)': (9, 509.3), '10(b)': (14, 604.4),
        '14(b)': (20, 168.3),
    },
    # June 2018, Paper 1
    '623e4e0d8d4dc22cd6ef57fdb522d8fcc0f41cd0aebc590309b4827057329655': {
        '13': (16, 98), '15(a)': (18, 84),
    },
    # June 2019, Paper 1
    'f4944ae20299b9c5b9cc206674dac617da9d1b506704de919e103bd9f9982c3a': {
        '6(a)': (9, 97), '6(b)(i)': (9, 198.5), '6(b)(ii)': (9, 356),
        '6(c)': (9, 400), '6(d)': (9, 414.3), '9': (12, 297), '11': (14, 87),
        '12(b)': (15, 220.7), '13': (16, 87), '14(a)(ii)': (17, 164.9),
        '15(b)': (18, 363.9), '16(a)': (19, 109),
    },
    # June 2019, Paper 2
    '249ba6f263e889677addf1f640f763049cc71484febb9e70bd0367c098cf6d89': {
        '13(a)': (14, 84), '17(b)': (20, 411.3),
    },
    # November 2020 Paper 1. The Newton-Raphson method is above the centred label.
    'fd488d2d0e3f4eb6d7a616eab15f55462fdd2a1004299cca6f603f93b4f54520': {
        '14(b)(ii)': (18, 420),
    },
    # November 2021 Paper 3. Probability rules and the first binomial calculation.
    'f00e3227886af96c1a012dfda23ec11cdad639fcfedc81ac00c9091d47c81e48': {
        '14(a)': (17, 84.7), '17(c)': (20, 413.4),
    },
}
# June 2018 Paper 3 prints a complete alternative method for 17(a).
REVIEWED_ALTERNATIVES = {
    '94b6218cae1228db7197414a01fe240b4c4b2fa97bc31812beca9c7bf5bc312a': {
        '17(a)': 17,
    },
}


def scheme_tables(page):
    lines = pdf_lines(page)
    headings = [line for line in lines if re.fullmatch(r'Q(?:[123])?', line.text) and line.box[0] < 95 and any(
        re.fullmatch(r'Marking(?: instructions)?', other.text, re.I)
        and abs(other.box[1] - line.box[1]) < 5 for other in lines)]
    rules = [tuple(draw['rect']) for draw in page.get_drawings()
             if draw['rect'].width > 32 and draw['rect'].height < 1.4]
    return lines, headings, rules


def row_label(line, header, active):
    if line.box[0] >= 91:
        return ''
    match = ROW_START.match(line.text)
    if not match:
        only_part = re.fullmatch(r'[a-z]', line.text, re.I)
        if only_part and active and line.bold and abs(line.box[0]-header.box[0]) < 18:
            return active + f'({only_part[0].lower()})'
        return ''
    left, _, right, _ = line.box
    h_left, _, h_right, _ = header.box
    # For joined labels use the start of the label. For standalone labels use
    # the midpoint of the printed question column.
    if (len(line.text) > match.end() and abs(left - h_left) >= 24 or
        len(line.text) == match.end() and abs((left + right - h_left - h_right) / 2) >= 25):
        return ''
    number, bare, part = match.groups()
    return ((str(int(number)) if number else active) + (f'({bare.lower()})' if bare else '') +
            re.sub(r'\s+', '', part).lower())


def archive_entries(doc, expected):
    starts, totals, awards, tables = [], [], [], {}
    active = ''
    header = marks_header = None
    pending_label = None
    for page in doc:
        lines, headings, rules = scheme_tables(page)
        tables[page.number] = lines, headings, rules
        # Continuation pages may resume inside the table, ahead of any new header.
        for line in lines:
            x, y, x1, _ = line.box
            position = page.number, y
            if line in headings:
                header = line
                marks_header = next((other for other in lines if other.text in {'Mark', 'Marks'} and
                                     abs(other.box[1] - y) <= 6), None)
                continue
            if not 68 < y < page.rect.height - 45:
                continue
            if ROW_TOTAL.fullmatch(line.text) and active:
                totals.append((position, line, exact_mark(lines, line)))
            if marks_header and abs((x + x1 - marks_header.box[0] - marks_header.box[2]) / 2) < 16:
                codes = MARK_CODE.findall(line.text)
                separator = re.sub(r'[\s,;/+]+', '', MARK_CODE.sub('', line.text))
                if codes and not separator:
                    awards.extend((position, int(code)) for code in codes)
            if not header:
                continue
            label = row_label(line, header, active)
            if not label:
                continue
            if label.isdecimal() and label not in expected and any(key.startswith(label + '(') for key in expected):
                active, pending_label = label, (position, line)
                continue
            if label not in expected:
                continue
            if (pending_label and pending_label[0][0] == position[0] and
                0 < position[1] - pending_label[0][1] <= 18):
                position, line = pending_label
            pending_label = None
            if starts and starts[-1][1] == label and (
                'alternative' in line.text.lower() or
                any('alternative' in other.text.lower() and abs(other.box[1]-line.box[1]) < 5
                    for other in lines)
            ):
                continue
            if not line.bold and (label.isdecimal() or len(line.text) > len(label)):
                continue
            active = re.match(r'\d+', label).group()
            starts.append((position, label, line))
    return starts, totals, awards, tables


def include_solution_diagrams(doc, digest, expected, rows):
    """Some archived solutions sit outside the text or even after the total."""
    def edge(label, page, marks, *, top=None, bottom=None):
        row = rows[label][-1]
        if expected[label] != marks or row['page'] != page:
            raise ValueError(f'{label}: recheck the diagram and mark row')
        height = doc[page - 1].rect.height
        if top is not None:
            row['bbox'][1] = min(row['bbox'][1], round(top / height, 7))
        if bottom is not None:
            row['bbox'][3] = max(row['bbox'][3], round(bottom / height, 7))

    if digest == 'f4944ae20299b9c5b9cc206674dac617da9d1b506704de919e103bd9f9982c3a':
        # 7357 June 2019 Paper 1. The cobweb diagram is wider than the row.
        if expected['7(d)(ii)'] != 2 or rows['7(d)(ii)'][-1]['page'] != 11:
            raise ValueError('Check the cobweb solution')
        rows['7(d)(ii)'].append(region(doc[10], (34, 401, 566, 767)))
    elif digest == '1e72a715f0384c28d66f0db8da1fb1affdd35ae09800f1f3616cda1e6cb97934':
        # 7367 June 2019 Discrete. Graph and labelled residual network.
        edge('4(a)', 7, 1, top=78)
        edge('7(b)(i)', 12, 2, bottom=694)
    elif digest == 'fa0f34b58f73bd104c5905593f8fbb0bb27f61352bc19644f0d858a7f5163dce':
        # November 2020. The feasible region starts the next page, above (b).
        if expected['7(a)'] != 8 or rows['7(a)'][-1]['page'] != 12:
            raise ValueError('Check the linear programming solution')
        rows['7(a)'].append(region(doc[12], (42, 98, 565, 415)))
    elif digest == 'e22d642a2beaaba0d9e7cb54d5d8e13ffa771ef111913de11281c4b2b6a746c9':
        # June 2023. Scheduling chart above the subtotal.
        edge('7(b)', 13, 3, top=71)


def extract_archived_schemes(doc, units, *, source_sha256=None):
    """Reconcile exact unit marks with printed row totals or individual awards."""
    expected = {unit.label: unit.marks for unit in units}
    starts, totals, awards, tables = archive_entries(doc, expected)
    labels = [row[1] for row in starts]
    if labels != list(expected):
        missing = sorted(expected.keys() - set(labels))
        repeated = sorted(label for label, count in Counter(labels).items() if count > 1)
        raise ValueError(f'Archived scheme labels missing {missing}, repeated {repeated}. '
                         'Source row sequence differs from the question booklet.')
    row_tops = REVIEWED_ROW_TOPS.get(source_sha256, {})
    alternatives = REVIEWED_ALTERNATIVES.get(source_sha256, {})
    start_positions = {label: position for position, label, _ in starts}
    if (row_tops.keys() | alternatives.keys()) - expected.keys():
        raise ValueError('Reviewed scheme geometry names an absent unit')
    for label, (page_number, top) in row_tops.items():
        page, label_top = start_positions[label]
        if page_number != page + 1 or not 64 < top < label_top:
            raise ValueError(f'{label}: reviewed scheme row geometry differs')
    award_starts = {
        label: (row_tops[label][0] - 1, row_tops[label][1]) if label in row_tops else (page, y - 2)
        for (page, y), label, _ in starts
    }
    question_marks = Counter()
    for unit in units:
        question_marks[unit.number] += unit.marks

    result = defaultdict(list)
    for index, (position, label, line) in enumerate(starts):
        pi, y = position
        previous = starts[index-1][0] if index else (-1, 0)
        following = starts[index+1][0] if index + 1 < len(starts) else (len(doc), 0)
        number = re.match(r'\d+', label).group()
        next_label = labels[index + 1] if index + 1 < len(starts) else ''
        award_start = award_starts[label]
        award_end = award_starts.get(next_label, (len(doc), -2))
        inside = [(pos, row, mark) for pos, row, mark in totals
                  if position < pos < (award_end if next_label in row_tops else following)]
        printed = [mark for _, row, mark in inside if label == number or
                   (not row.text.lower().startswith('question') and
                    (not row.text.lower().startswith('total') or mark != question_marks[number]))]
        delimiters = [award_start]
        if alt_page := alternatives.get(label):
            alt_rows = [(alt_page-1, row.box[1]) for row in tables[alt_page-1][0]
                        if 'ALTERNATIVE using critical region' in row.text and
                        award_start < (alt_page-1, row.box[1]) < award_end]
            if len(alt_rows) != 1:
                raise ValueError(f'{label}: reviewed alternate marking route differs')
            delimiters.extend(alt_rows)
        delimiters.append(award_end)
        marks = [sum(mark for pos, mark in awards if first <= pos < last)
                 for first, last in zip(delimiters, delimiters[1:])]
        if expected[label] not in printed and marks != [expected[label]] * len(marks):
            raise ValueError(f'{label}: expected {expected[label]} marks, found row totals {printed} and awards {marks}')

        _, headings, rules = tables[pi]
        heading = next((h for h in reversed(headings) if previous < (pi, h.box[1]) and
                        0 < y - h.box[1] < 55), None)
        top = row_tops[label][1] if label in row_tops else nearest_rule(rules, (heading or line).box[1])
        if inside:
            (end_page, _), last, _ = inside[0]
            bottom = nearest_rule(tables[end_page][2], last.box[3], before=False)
            # A subtotal's font box can extend past the rule. Constrain its
            # fallback padding to the printed start of the next question cell.
            if end_page == award_end[0]:
                stops = [r[3] for r in tables[end_page][2] if r[0] < 50
                         and last.box[1] + 5 < r[1] < bottom - 2 and -4 < award_end[1] - r[1] < 15]
                if stops:
                    bottom = min(stops) + .45
        elif next_label in row_tops:
            end_page, bottom = award_end
        elif following[0] < len(doc):
            end_page, next_y = following
            next_heading = next((h for h in reversed(tables[end_page][1])
                                 if position < (end_page, h.box[1]) and 0 < next_y - h.box[1] < 55), None)
            bottom = nearest_rule(tables[end_page][2], next_heading.box[1] if next_heading else next_y)
        else:
            end_page = pi
            bottom = nearest_rule(rules, max(row.box[3] for row in tables[pi][0]
                                            if y <= row.box[1] < doc[pi].rect.height-45), before=False)
        for page_index in range(pi, end_page+1):
            page = doc[page_index]
            page_lines, _, page_rules = tables[page_index]
            content = [row for row in page_lines if 65 < row.box[1] < page.rect.height-45]
            if not content:
                continue
            y0 = top if page_index == pi else nearest_rule(page_rules, min(row.box[1] for row in content))
            y1 = bottom if page_index == end_page else nearest_rule(
                page_rules, max(row.box[3] for row in content), before=False)
            within = [rule for rule in page_rules if y0 - 1 <= rule[1] <= y1 + 1]
            x0 = min((rule[0] for rule in within), default=32) - .5
            x1 = max((rule[2] for rule in within), default=page.rect.width - 32) + .5
            if page_index == pi and label in row_tops:
                x0 = min(x0, line.box[0] - 2)
            if y1 > y0 + 4:
                result[label].append(region(page, (max(28, x0), y0, min(page.rect.width - 25, x1), y1)))
    if result.keys() != expected.keys():
        raise ValueError(f'No crop for {expected.keys() - result.keys()}')
    include_solution_diagrams(doc, source_sha256, expected, result)
    return dict(result)

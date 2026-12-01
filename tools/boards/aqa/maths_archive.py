"""Read older 7357 mark schemes with bare totals and printed marks columns."""
from collections import Counter, defaultdict
import re

from .maths import PART, exact_mark, nearest_rule, pdf_lines, region

ROW_START = re.compile(rf'^(?:(\d{{1,2}})([a-z])?|(?=\())({PART}*)(?=\s|$)', re.I)
ROW_TOTAL = re.compile(r'^(?:Sub[- ]?total|(?:Question(?: \d{1,2})? )?Total)(?:\s+\d{1,3})?$', re.I)
MARK_CODE = re.compile(r'[MBARDE](\d)[A-Z]{0,2}')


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


def extract_archived_schemes(doc, units):
    """Reconcile exact unit marks with printed row totals or individual awards."""
    expected = {unit.label: unit.marks for unit in units}
    starts, totals, awards, tables = archive_entries(doc, expected)
    labels = [row[1] for row in starts]
    if labels != list(expected):
        missing = sorted(expected.keys() - set(labels))
        repeated = sorted(label for label, count in Counter(labels).items() if count > 1)
        raise ValueError(f'Archived scheme labels missing {missing}, repeated {repeated}. '
                         'Source row sequence differs from the question booklet.')
    question_marks = Counter()
    for unit in units:
        question_marks[unit.number] += unit.marks

    result = defaultdict(list)
    for index, (position, label, line) in enumerate(starts):
        pi, y = position
        previous = starts[index-1][0] if index else (-1, 0)
        following = starts[index+1][0] if index + 1 < len(starts) else (len(doc), 0)
        number = re.match(r'\d+', label).group()
        inside = [(pos, row, mark) for pos, row, mark in totals if position < pos < following]
        printed = [mark for _, row, mark in inside if label == number or
                   (not row.text.lower().startswith('question') and
                    (not row.text.lower().startswith('total') or mark != question_marks[number]))]
        points = [mark for pos, mark in awards if (pi, y-2) <= pos < (following[0], following[1]-2)]
        if expected[label] not in printed and sum(points) != expected[label]:
            raise ValueError(f'{label}: expected {expected[label]} marks, found row totals {printed} and awards {points}')

        _, headings, rules = tables[pi]
        heading = next((h for h in reversed(headings) if previous < (pi, h.box[1]) and
                        0 < y - h.box[1] < 55), None)
        top = nearest_rule(rules, (heading or line).box[1])
        if inside:
            (end_page, _), last, _ = inside[0]
            bottom = nearest_rule(tables[end_page][2], last.box[3], before=False)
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
            if y1 > y0 + 4:
                result[label].append(region(page, (max(28, x0), y0, min(page.rect.width - 25, x1), y1)))
    if result.keys() != expected.keys():
        raise ValueError(f'No crop for {expected.keys() - result.keys()}')
    return dict(result)

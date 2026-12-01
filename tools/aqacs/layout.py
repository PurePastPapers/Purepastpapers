"""Extract a marked 7517 written booklet using its tariff and scheme tables."""
from collections import defaultdict
import re

import fitz

from tools.aqacs.paper_one import REVIEWED_PAPER_ONE
from tools.boards.aqa.maths import pdf_lines, region
from tools.boards.aqa.science_layout import extract

NUMBER = re.compile(r'\d{1,2}')
QUESTION_COLUMN = re.compile(r'\d{2}')
MERGED_SCHEME_ROW = re.compile(r'(\d{2}) (\d{1,2}) (?:All marks|Mark is) for AO\d\b.*')


def scheme_regions(doc, expected, *, paper_one=False, early_written=False):
    """Find each part in the repeated Qu/Pt/Guidance/Total marks tables."""
    rules, rows, starts = {}, {}, []
    for page in doc:
        rows[page.number] = body = [line for line in pdf_lines(page) if 72 < line.box[1] < 785]
        if paper_one and any(line.text.casefold() == 'vb.net' and line.box[1] < 110 for line in body):
            break
        rules[page.number] = borders = sorted({round(shape['rect'].y0, 2) for shape in page.get_drawings()
                                               if 42 < shape['rect'].x0 < 47 and
                                               20 < shape['rect'].width < 34 and shape['rect'].height < 1.25})
        if not borders:
            continue
        for line in body:
            x, y, _, _ = line.box
            if not 45 < x < 58:
                continue
            if paper_one and (merged := MERGED_SCHEME_ROW.fullmatch(line.text)):
                label = f'{merged[1]}.{merged[2]}'
            elif QUESTION_COLUMN.fullmatch(line.text):
                same_row = [item for item in body if abs(item.box[1] - y) < 3]
                part = [item.text for item in same_row if 76 < item.box[0] < 96 and NUMBER.fullmatch(item.text)]
                label = line.text + (f'.{int(part[0])}' if len(part) == 1 else '')
                guidance_left = 95 if early_written else 100
                if not any(guidance_left <= item.box[0] < 119 for item in same_row):
                    continue
            else:
                continue
            if label not in expected:
                continue
            # Word's table lines can lie just below the top of a text span.
            boundary_slack = 3 if early_written or paper_one else 0
            top = max((y0 for y0 in borders if y0 < y + boundary_slack), default=0)
            bottom = min((y1 for y1 in borders if y1 > y + boundary_slack), default=785)
            marks = [int(item.text) for item in body if 525 < item.box[0] < (552 if early_written or paper_one else 545)
                     and y - 3 <= item.box[1] < min(y + 37, bottom) and NUMBER.fullmatch(item.text)]
            if marks != [expected[label]]:
                raise ValueError(f'{label}: publisher scheme marks {marks} differ from printed tariff {expected[label]}')
            headers = [item.box[1] for item in body if 45 < item.box[0] < 58 and item.text in {'Qu', 'Question'}
                       and 0 < top-item.box[1] < 35]
            if headers:
                top = max((y0 for y0 in borders if y0 < headers[-1]), default=top)
            starts.append((page.number, top, label))
    if [label for _, _, label in starts] != list(expected):
        raise ValueError(f'Scheme label mismatch: found {[row[2] for row in starts]}, expected {list(expected)}')

    result = defaultdict(list)
    last_page = max(rules)
    for i, (start, top, label) in enumerate(starts):
        end, stop, _ = starts[i+1] if i+1 < len(starts) else (last_page, 785, '')
        for j in range(start, end + 1):
            borders = [y for y in rules[j] if (j != start or y >= top) and (j != end or y <= stop)]
            if len(borders) < 2:
                continue
            low, high = borders[0], borders[-1]
            if any((83 if paper_one else 94 if early_written else 100) < line.box[0] < 520
                   and low-1 < line.box[1] < high for line in rows[j]):
                result[label].append(region(doc[j], (42.5, low-.2, 565 if paper_one or early_written else 559.4, high+.5)))
    if result.keys() != expected.keys():
        raise ValueError(f'Scheme rows missing for {expected.keys()-result.keys()}')
    return dict(result)


def questions(path, key):
    result = extract(path)
    by_label = {unit['label']: unit for unit in result['units']}
    if review := REVIEWED_PAPER_ONE.get(key):
        with fitz.open(path) as doc:
            section_starts = review(doc, by_label)
        section = 'A'
        result['units'] = sorted(by_label.values(), key=lambda unit: (int(unit['parent']),
                                 int(unit['label'].split('.')[-1]) if '.' in unit['label'] else 0))
        for unit in result['units']:
            section = section_starts.get(unit['parent'], section)
            unit['section'] = section
        # A reviewed repair may replace a split label with a verified part.
        result['issues'] = [issue for issue in result['issues'] if not any(
            issue.split(':')[0] in {label, label.split('.')[0]} and unit.get('recovered_part')
            for label, unit in by_label.items())]
    if sum(unit['marks'] for unit in by_label.values()) != result['expected_marks']:
        raise ValueError(f'{key}: printed tariff total could not be reconciled: {result["issues"]}')
    if result['issues']:
        raise ValueError(f'{key}: unexpected source labels: {result["issues"]}')
    if key == 'AQA_7517_2025_JUNE_02':
        with fitz.open(path) as doc:
            fix_2025_written(doc, by_label)
    elif key == 'AQA_7517_2024_JUNE_02':
        with fitz.open(path) as doc:
            fix_2024_written(doc, by_label)
    elif key == 'AQA_7517_2023_JUNE_02':
        with fitz.open(path) as doc:
            fix_2023_written(doc, by_label)
    elif key == 'AQA_7517_2022_JUNE_02':
        with fitz.open(path) as doc:
            fix_2022_written(doc, by_label)
    elif key == 'AQA_7517_2021_NOVEMBER_02':
        with fitz.open(path) as doc:
            fix_2021_written(doc, by_label)
    elif key == 'AQA_7517_2020_NOVEMBER_02':
        with fitz.open(path) as doc:
            fix_2020_written(doc, by_label)
    return result


def fix_2025_written(doc, units):
    """Retain answer tables and printed resources explicitly continued across pages."""
    def band(page, top, bottom, left=42, right=539):
        return region(doc[page-1], (left, top, right, bottom))

    # Figure 2 is repeated on page 14 for the SQL questions. Keep that actual
    # copy for both parts. The concurrency question states its own scenario.
    repeat = units['06.3']['lead_in_regions']
    for label in ('06.3', '06.4'):
        units[label]['stem_regions'] = []
        units[label]['lead_in_regions'] = []
        units[label]['context_regions'] = repeat
    for label in ('06.5', '11.4', '12.3', '12.6'):
        units[label]['stem_regions'] = []
        units[label]['lead_in_regions'] = []
        units[label]['context_regions'] = []
    # The entity relationship answer scaffold is an image after the tariff.
    units['06.2']['regions'] = [band(13, 284, 375), band(13, 429, 595)]
    # Q7.3–7.4 share the same ADD instruction and operand layout.
    shared_add = units['07.3']['lead_in_regions']
    units['07.4']['context_regions'] = shared_add
    units['07.4']['stem_regions'] = shared_add
    # Page 24 repeats the circuit from the introduction for Q9.2 and Q9.3.
    # The Q9.1 truth table ends on page 23.
    units['09.2']['lead_in_regions'] = []
    units['09.2']['context_regions'] = units['09.2']['stem_regions']
    # The main Q12 introduction gives the floating-point format. The later
    # layout contains repeated instructions and Q12.4's given bit pattern.
    units['12.4']['lead_in_regions'] = []
    units['12.4']['context_regions'] = [band(32, 62, 103)]
    units['12.5']['lead_in_regions'] = []
    units['12.5']['context_regions'] = [band(32, 62, 103)]
    units['12.5']['regions'].append(band(32, 469, 523))
    units['12.6']['dependencies'] = ['12.5']
    # Table 2 is the program to analyse. Table 3 is the printed instruction set.
    units['14']['regions'] = [source for source in units['14']['regions'] if source['page'] != 35]
    units['14']['regions'].append(band(35, 60, 737))
    units['14']['context_regions'] = [band(36, 60, 727)]


def fix_2024_written(doc, units):
    def band(page, top, bottom):
        return region(doc[page-1], (42, top, 539, bottom))

    def context(label, bands):
        unit = units[label]
        unit['context_regions'] = bands
        unit['stem_regions'] = []
        unit['lead_in_regions'] = []

    # The floating-point format is a lead-in for 4.2–4.4, after the multiple-choice answers.
    units['04.1']['regions'] = [band(10, 62, 285)]
    for label in ('04.2', '04.3', '04.4'):
        context(label, [band(10, 286, 327)])
    units['04.3']['regions'] = [band(11, 100, 236), band(11, 533, 590)]
    # Figure 7 points back to the standard instruction set from the previous page.
    for label in ('10.1', '10.2'):
        context(label, [band(33, 84, 746), band(34, 60, 607)])
    units['10.1']['regions'] = [band(35, 61, 708)]
    for label in ('10.3', '10.4'):
        context(label, [])


def fix_2023_written(doc, units):
    def band(page, top, bottom):
        return region(doc[page-1], (42, top, 539, bottom))

    # These three tasks use the instruction set referenced by the Q7 rubric.
    instructions = band(23, 81, 741)
    for label in ('07.1', '07.2', '07.3'):
        units[label]['context_regions'] = units[label]['stem_regions'] + [instructions]
    # Q8.2 also needs the supplied graph. Its preceding answer space is not
    # part of the source graph and the assembly sheet belongs to Q7.
    units['08.2']['context_regions'] = [band(24, 61, 131), band(24, 401, 752)]
    for label in ('02.3', '08.1', '08.3', '09.3'):
        units[label]['context_regions'] = []
    units['11.5']['context_regions'] = units['11.5']['stem_regions']


def fix_2022_written(doc, units):
    def band(page, top, bottom):
        return region(doc[page-1], (42, top, 539, bottom))

    # 7.4 already carries the reproduced relational schema. Q9.2–9.3 use the
    # instruction set above the program. The rest of Q9 can stand on its own.
    for label in ('07.1', '07.4', '08.1', '09.1', '09.4', '09.5'):
        units[label]['context_regions'] = []
    for label in ('09.2', '09.3'):
        units[label]['context_regions'] = [band(20, 76, 742), band(21, 60, 372)]


def fix_2021_written(doc, units):
    def band(page, top, bottom):
        return region(doc[page-1], (42, top, 539, bottom))

    # Use the copies provided by AQA next to these parts.
    units['04.4']['context_regions'] = [band(8, 60, 686)]
    units['05.4']['context_regions'] = [band(12, 61, 208)]
    # The blank rows continue well past the last textual entry in the table.
    units['06.1']['regions'] = [band(17, 62, 603)]
    # Figure 7's caption and decimal value are a shared printed lead-in.
    for label in ('10.3', '10.4'):
        units[label]['context_regions'] = [band(25, 402, 560)]
    for label in ('03.3', '10.5', '11.3', '11.5'):
        units[label]['context_regions'] = []
    # Figure 8 is an image separated from its label by white space.
    for label in ('11.1', '11.2', '11.4'):
        units[label]['context_regions'] = [band(27, 62, 459)]


def fix_2020_written(doc, units):
    def band(page, top, bottom):
        return region(doc[page-1], (42, top, 539, bottom))

    for label in ('02.1', '04.1', '04.3', '04.4', '09.2', '09.4', '11.3'):
        units[label]['context_regions'] = []
    for label in ('02.2', '02.3', '02.4', '02.5'):
        page = units[label]['page']
        units[label]['context_regions'] = [band(page, 61, 101)]
    units['04.2']['context_regions'] = [band(11, 60, 425)]
    units['04.4']['regions'] = [band(12, 63, 148)]
    units['04.5']['context_regions'] = [band(12, 242, 429)]
    units['09.3']['context_regions'] = [band(28, 60, 748)]

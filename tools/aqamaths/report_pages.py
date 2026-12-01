"""Reviewed AQA examiner report links for scored 7357 question parts."""
from collections import defaultdict
import re

from tools.boards.aqa.maths import pdf_lines

HEADING = re.compile(r'^Question\s+(\d{1,2})(?:\s*\(multiple[- ]choice\))?$', re.I)
OVERVIEW = re.compile(r'^(?:General(?: comments| introduction to the autumn series)?|Overall)$', re.I)
GRADE_BOUNDARIES = re.compile(r'^Mark Ranges and Award of Grades$', re.I)

# Most discussion stays on the page with the printed question heading.
# Overrides record the physical PDF pages for the parts that start later or
# run across a page boundary. An empty tuple records a verified omission.
PAGES = {
    'AQA_7357_2021_NOVEMBER_01': {
        '5(b)': (3, 4), '9(a)': (4, 5), '9(b)(i)': (5,), '9(b)(ii)': (5,),
        '9(c)(i)': (5,), '9(c)(ii)': (5,), '9(d)': (5,), '9(e)': (5,), '9(f)': (5,),
        '11': (5, 6), '14(b)(i)': (7,), '14(b)(ii)': (7,), '14(b)(iii)': (7,),
        '15(c)(ii)': (),
    },
    'AQA_7357_2021_NOVEMBER_02': {
        '17(c)': (7,),
    },
    'AQA_7357_2021_NOVEMBER_03': {
        '7(e)': (5,), '18(b)(i)': (6, 7), '18(b)(ii)': (7,),
    },
    'AQA_7357_2022_JUNE_01': {
        '6(b)': (4, 5), '9(a)': (5, 6), '9(b)(i)': (6,), '9(b)(ii)': (6,),
        '9(c)': (6,), '13(a)': (7, 8), '13(b)': (8,), '13(c)': (8,),
        '15(b)(ii)': (9, 10),
    },
    'AQA_7357_2022_JUNE_02': {
        '7(b)': (4, 5), '10(b)(i)': (6,), '10(b)(ii)': (6,), '10(b)(iii)': (6,),
        '13(c)': (7,), '16(b)(i)': (8,), '16(b)(ii)': (8,),
        # The report calls the final modelling assumption (c). The booklet and
        # scheme identify that same question as 19(b)(ii), on the same source page.
    },
    'AQA_7357_2022_JUNE_03': {
        '6(b)(i)': (5,), '6(b)(ii)': (5,), '8(b)': (5, 6), '10(b)': (6, 7),
        '10(c)(i)': (7,), '10(c)(ii)': (7,), '10(d)': (7,), '10(e)': (7,),
        '14(a)': (7, 8), '14(b)(i)': (8,), '14(b)(ii)': (8,), '14(b)(iii)': (8,),
        '14(c)': (8,), '19': (9, 10),
    },
    'AQA_7357_2023_JUNE_02': {
        '8(c)': (5, 6), '10(c)': (6, 7), '19(a)': (8, 9), '19(b)(i)': (9,),
        '19(b)(ii)': (9,), '19(c)': (9,),
    },
    'AQA_7357_2023_JUNE_03': {
        '7(b)(ii)': (6,), '7(c)': (6,),
    },
    'AQA_7357_2024_JUNE_01': {
        '10(b)': (5,), '16': (6, 7), '19': (7, 8),
    },
    'AQA_7357_2024_JUNE_02': {
        '4': (3, 4), '7(b)(ii)': (5,), '9(b)': (6,), '9(c)(i)': (6,), '9(c)(ii)': (6,),
        '11(b)(ii)': (7,), '16': (7, 8),
    },
    'AQA_7357_2024_JUNE_03': {
        '8(c)(ii)': (5,), '14(c)': (6, 7), '16': (7, 8), '18(b)': (8, 9),
    },
    'AQA_7357_2025_JUNE_01': {
        '9(a)': (4, 5), '9(b)(i)': (5,), '9(b)(ii)': (5,), '9(b)(iii)': (5,),
        '15(b)': (8,), '15(c)': (8,), '15(d)': (8,),
    },
    'AQA_7357_2025_JUNE_02': {
        '6(a)(ii)': (4, 5), '6(b)': (5,), '8(b)': (5, 6), '8(c)': (6,),
        '9(d)(i)': (), '9(d)(ii)': (), '10(b)': (6, 7), '10(c)': (7,), '10(d)': (7,),
        '13(a)': (7, 8), '13(b)': (8,), '15(b)': (9,), '15(c)(i)': (9,),
        # The report labels the bearing question (d). The booklet and scheme call it 15(c)(ii).
        '15(c)(ii)': (9,), '18(a)': (10, 11), '18(b)(i)': (11,), '18(b)(ii)': (11,),
        '19(b)': (11, 12),
    },
    'AQA_7357_2025_JUNE_03': {
        '4(b)': (4,), '9(c)': (5, 6), '11(a)': (6, 7), '11(b)': (7,),
        '11(c)(i)': (7,), '11(c)(ii)': (7,), '12': (7, 8),
        '17(d)(ii)': (9, 10), '19(d)': (10, 11), '19(e)': (11,),
    },
}


def report_page_links(doc, paper, source, units, unit_ids):
    """Resolve reviewed parts against the source headings and original unit labels."""
    cover = ' '.join(doc[0].get_text().split()).lower()
    release = f'{paper["series"]} {paper["year"]}'.lower()
    if paper["series"] == "November" and f'autumn {paper["year"]}' in cover:
        release = f'autumn {paper["year"]}'
    if any(word not in cover for word in ('report on the examination', 'mathematics',
                                          f'7357/{int(paper["paper_code"])}',
                                          release)):
        raise ValueError(f'{paper["paper_id"]}: wrong examiner report cover')
    result = {
        'format': 'examiner-report-text-v1', 'extractor_version': 2,
        'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'],
        'source_url': source['url'], 'source_sha256': source['sha256'], 'source_pages': len(doc),
        'source_kind': 'examiner_report', 'review_status': 'model_reviewed',
        'coverage_status': 'pdf_only', 'general': {'pages': [], 'paras': []}, 'sections': [],
    }
    overrides = PAGES.get(paper['paper_id'])
    if overrides is None:
        return result

    starts = {}
    overview = []
    end = len(doc)
    for page in doc:
        for line in pdf_lines(page):
            if line.box[0] > 110 or not (line.bold or line.font.endswith('-Medium')):
                continue
            if match := HEADING.fullmatch(line.text):
                number = match.group(1)
                if number in starts:
                    raise ValueError(f'{paper["paper_id"]}: ambiguous report heading {number}')
                starts[number] = page.number + 1
            elif OVERVIEW.fullmatch(line.text):
                overview.append(page.number + 1)
            elif GRADE_BOUNDARIES.fullmatch(line.text):
                end = page.number + 1
    numbers = list(dict.fromkeys(unit.number for unit in units))
    if list(starts) != numbers or len(overview) != 1 or sorted(starts.values()) != list(starts.values()):
        raise ValueError(f'{paper["paper_id"]}: report headings or overview differ from reviewed source')
    if overrides.keys() - unit_ids.keys():
        raise ValueError(f'{paper["paper_id"]}: invalid reviewed labels {overrides.keys() - unit_ids.keys()}')

    following = dict(zip(numbers, [starts[q] for q in numbers[1:]] + [end - 1]))
    grouped = defaultdict(list)
    omitted = []
    for unit in units:
        pages = overrides.get(unit.label, (starts[unit.number],))
        if not pages:
            omitted.append(unit_ids[unit.label])
            continue
        if min(pages) < starts[unit.number] or max(pages) > following[unit.number]:
            raise ValueError(f'{paper["paper_id"]}: invalid page assignment for {unit.label}: {pages}')
        grouped[unit.number, pages].append(unit.part)

    sections = []
    for i, ((number, pages), parts) in enumerate(grouped.items(), 1):
        sections.append({
            'id': f's{i}',
            'heading': 'Question ' + ', '.join(number + part for part in parts),
            'targets': [{'q': number, **({'part': part} if part else {})} for part in parts],
            'pages': list(pages), 'paras': [],
        })
    result.update(coverage_status='page_only', general={'pages': overview, 'paras': []}, sections=sections)
    if omitted:
        result['verified_undiscussed_question_ids'] = omitted
    return result

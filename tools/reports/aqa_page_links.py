#!/usr/bin/env python3
"""Rebuild the AQA examiner report page links from verified publisher PDFs.

Use --sources DIR with report/ and qp/ subdirectories containing PDFs named
after the Practice paper IDs. Source URLs and identity evidence come from the
AQA source audit. Requires Poppler's pdftotext. No report text is written.
"""
import argparse
from collections import defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess

REPO = Path(__file__).resolve().parents[2]
AUDIT = REPO / 'data/imports/reports/aqa-gap-source-audit.json'
SUBJECTS = {
    '7181': 'psychology', '7182': 'psychology', '7191': 'sociology',
    '7192': 'sociology', '7692': 'spanish', '8035': 'gcsegeog',
    '8062': 'gcsers', '8182': 'gcsepsych', '8700': 'gcseenglang',
}
NUMBER = r'\d{1,2}(?:\.\d{1,2})?'
CONJUNCTION = r'\s*(?:,\s*(?:and\s+)?|and\s+|or\s+|/\s*|&\s*)'
REPORT_LABELS = re.compile(
    rf'^\s*questions?\s*({NUMBER}(?:{CONJUNCTION}{NUMBER})*)'
    r'(?![\d.]\d)(?!\d)(?=$|\s|[:);.–—-])',
    re.I,
)
SHORT_LABEL = re.compile(rf'^\s*Q\s*({NUMBER})(?![\d.]\d)(?!\d)(?=$|\s|[:);.–—-])', re.I)
DECIMAL_START = re.compile(r'^\s*(\d{1,2}\.\d{1,2})(?=$|\s|[:);–—-])')
NUMBERED_PARAGRAPH = re.compile(r'^\s*(\d{1,2}\.\d{1,2})\.?\s+(?=[A-Z])')
QUESTION_PAPER_LABEL = re.compile(
    r'^ {0,22}(\d[ \t]+\d|\d{1,2})(?:[ \t]*\.[ \t]*(\d(?:[ \t]*\d)?)(?:[ \t]+|$)|[ \t]{2,}|$)',
    re.M,
)
SECTION = re.compile(r'^\s*Section\s+([A-D])(?:[ :–—-]|$)', re.I)
GENERAL = re.compile(
    r'^\s*(?:General(?: Comments| Introduction to the November Series)?|'
    r'Introduction|Overview(?: of Entry)?|Summary)\s*$', re.I,
)
FOOTER = re.compile(
    r'^\s*(?:©|\d+ of \d+\s*$|Report on the Exam(?:ination)?\s*[–—-]|Further copies|'
    r'The below table is interactive|Further support)', re.I,
)
COMMENTARY = re.compile(r'\b(?:commentary|examiner comment(?:ary)?|student response|candidate response)', re.I)
REVIEWED_NARRATIVE = {
    # These headings and paragraphs identify particular questions by topic
    # or by label inside the prose. The page assignments were checked against
    # the printed question and the examination report on these exact papers.
    'AQA_7181_2024_JUNE_02': {3: '3 5 7', 4: '9', 5: '11 13 16 18.1', 14: '2 3 5 7 9'},
    'AQA_7182_2020_NOVEMBER_03': {3: '1 2 3 4', 4: '29 36'},
    'AQA_7182_2021_NOVEMBER_03': {3: '1 2 3 4 5 6 7 8 9 11 12 14', 4: '15 17 18 20 21 23 24 31'},
    'AQA_7182_2022_JUNE_03': {3: '4 5 6', 4: '11 12 13', 5: '15', 7: '34'},
    'AQA_7182_2024_JUNE_01': {4: '6', 5: '5', 6: '3 5', 7: '3'},
    'AQA_7182_2024_JUNE_03': {3: '3 4 5', 4: '6 7 8 9 10 11 12 13 14 15 16 17',
                            5: '18 19 20 21 22 23 24 25 26 27 28',
                            6: '29 30 31 32 33 34 35 36 37 39 40 41',
                            7: '42 43 44 45 46 47 48 49 50'},
    'AQA_7182_2025_JUNE_03': {3: '1 2 3 4', 4: '4 5 6 7 8 9', 5: '9 10 11 12 13 14 15',
                            6: '16 17 18 19 20 21', 7: '22 23 24 25 26 27 28 29 30 31',
                            8: '31 32 33 34 35'},
    # The skills summaries name the median item, the flow-line map and the
    # rounding instruction. Those descriptions uniquely match the booklet parts.
    'AQA_8035_2020_NOVEMBER_02': {3: '1.9 1.10 1.11 2.8'},
    'AQA_8035_2021_NOVEMBER_02': {3: '1.2 1.5 1.6 1.7 2.1 2.2', 4: '1.11 2.3 2.6 2.9 2.10 3.1 3.3 3.4'},
    'AQA_8035_2023_JUNE_01': {5: '1.8'},
    'AQA_8035_2024_JUNE_01': {4: '2.5 2.7', 6: '1.2 2.5 3.1 4.1', 8: '5.3', 11: '4.4 5.4', 12: '3.5', 17: '1.5'},
    'AQA_8035_2024_JUNE_02': {3: '2.5', 5: '1.2 1.6 1.7 1.8 2.2', 6: '1.1 1.9 2.1 2.3 2.8',
                            7: '2.8 6.4', 8: '1.3 1.9 2.1 2.6 2.8 3.1', 9: '2.8',
                            10: '1.10 2.7', 11: '2.7', 12: '2.7', 13: '1.10 2.7',
                            14: '2.4', 15: '4.5', 16: '6.5', 17: '3.4', 18: '2.4',
                            19: '1.5 3.4', 20: '1.11 2.9', 21: '1.11', 23: '2.9',
                            25: '1.11', 27: '2.9'},
    'AQA_8035_2024_JUNE_03': {6: '1.2 1.4 2.4', 7: '1.2', 9: '1.2 1.4 2.4', 24: '3',
                            31: '4.3', 32: '4.1 4.4 4.5'},
    'AQA_8035_2025_JUNE_01': {3: '3.2 4.2', 4: '3.1 3.2 3.4 4.2',
                            6: '1.1 1.2 1.3 1.7 2.8 4.1 4.3 5.1', 7: '1.5 1.6'},
    'AQA_8035_2025_JUNE_02': {3: '1.1 1.3', 4: '1.9 1.10', 5: '1.2 1.3 1.8', 6: '1.6 1.7 2.3', 7: '3.3 4.4 5.4',
                            9: '2.3 1.7 3.1', 10: '1.4 2.4', 11: '2.4', 12: '1.4', 13: '2.4',
                            14: '1.10', 16: '2.8', 18: '3.4',
                            24: '1.11', 27: '2.10'},
    'AQA_8035_2025_JUNE_03': {4: '1.3 4.3', 5: '1.5 4.2 4.4 4.5 4.8 5.1', 7: '1.5 1.6 1.7',
                            30: '4.1 4.3 4.6', 31: '4.4 4.8', 32: '4.4 4.5', 33: '4.4 4.5', 34: '4.5',
                            36: '4.9', 37: '4.9', 38: '4.9', 39: '4.9',
                            45: '5.4', 47: '5.4', 48: '5.4', 49: '5.4', 51: '5.4'},
    'AQA_8182_2025_JUNE_P1': {4: '4.4 8.2 9.1'},
    'AQA_8182_2025_JUNE_P2': {4: '1 6.2 11.3 11.4 15.1', 5: '2.1'},
    'AQA_8700_2024_NOV_P1': {4: '1 4'},
}
REVIEWED_GROUPS = {
    'AQA_7181_2024_JUNE_02': {3: ['8.1 8.2'], 5: ['8.1 8.2']},
    'AQA_7182_2024_JUNE_03': {3: ['1 2']},
    'AQA_8035_2020_NOVEMBER_02': {
        3: ['1.2 1.6', '4.1 5.1 6.1'],
        4: ['4.2 5.2 6.2', '4.5 5.5 6.5'],
    },
    'AQA_8035_2020_NOVEMBER_03': {3: ['1.1 1.2']},
    'AQA_8035_2021_NOVEMBER_02': {3: ['4.1 5.1 6.1'], 4: ['4.2 5.2 6.2', '4.5 5.5 6.5']},
    'AQA_8035_2024_JUNE_01': {4: ['3.2 4.2 5.2']},
    'AQA_8035_2024_JUNE_02': {
        6: ['4.1 5.1 6.1', '4.3 5.3 6.3', '4.4 5.4 6.4'], 14: ['1.5 2.4 3.4'],
        19: ['4.5 5.5 6.5'],
    },
    'AQA_8035_2025_JUNE_02': {
        5: ['1.5 2.1 2.5 4.1 5.1 6.1', '2.2 2.6 2.7 4.2 5.2 6.2', '4.3 5.3 6.3'],
        8: ['1.6 1.7 3.3 4.4 6.4'], 18: ['4.5 5.5 6.5'],
    },
    'AQA_8062_2020_NOVEMBER_13': {3: ['1.2 2.2']},
    'AQA_8182_2025_JUNE_P1': {4: ['1 2 20.3', '7 12.1 18']},
    'AQA_8182_2025_JUNE_P2': {4: ['6.1 11.1', '11.1 11.2']},
}
NUMBERED_PARAGRAPH_PAPERS = {'AQA_8035_2020_NOVEMBER_01', 'AQA_8035_2021_NOVEMBER_01'}
MISPRINTS = {
    # "01.10" discusses the multi-mark urban regeneration/growth question,
    # printed as 01.11 in both actual booklets. 01.10 is unrelated.
    'AQA_8035_2020_NOVEMBER_02': {(3, '1.10')},
    'AQA_8035_2021_NOVEMBER_02': {(4, '1.10')},
    # Page 11's 2-mark OS-map and valley responses belong to printed parts
    # 4.4 and 5.4. The 4-mark prose on pages 13 and 15 covers 4.5 and 5.5.
    'AQA_8035_2024_JUNE_01': {(11, '4.5'), (11, '5.5')},
}
REVIEWED_SECTIONS = {
    'AQA_7182_2020_NOVEMBER_03': {'A': [3], 'B': [3, 4], 'C': [4], 'D': [4]},
    'AQA_7182_2021_NOVEMBER_03': {'B': [3, 4], 'C': [4], 'D': [4]},
    'AQA_8035_2024_JUNE_01': {'C': [4]},
    'AQA_8035_2024_JUNE_03': {'A': [3], 'B': [3]},
    # The report discusses the aggregate performance on Questions 3–5,
    # which comprise the printed section on UK physical landscapes.
    'AQA_8035_2025_JUNE_01': {'C': [4]},
    'AQA_8035_2025_JUNE_03': {'A': [3], 'B': [3, 4]},
}
REVIEWED_RESPONSES = {
    'AQA_8035_2024_JUNE_02': {7: '1.9 2.8 6.4', 9: '2.8', 10: '1.10', 11: '2.7', 12: '2.7', 13: '2.7',
                            15: '4.5', 16: '6.5', 17: '3.4', 18: '2.4',
                            21: '1.11', 23: '2.9', 25: '1.11', 27: '2.9'},
    'AQA_8035_2025_JUNE_02': {6: '1.6 1.7 2.3', 7: '3.3 4.4 5.4', 9: '1.7 2.3',
                            11: '2.4', 12: '1.4', 13: '2.4'},
    'AQA_8035_2025_JUNE_03': {31: '4.4', 32: '4.5', 33: '4.4 4.5', 34: '4.5',
                            36: '4.9', 37: '4.9', 38: '4.9', 39: '4.9',
                            47: '5.4', 48: '5.4', 49: '5.4', 51: '5.4'},
    'AQA_8035_2024_JUNE_01': {11: '4.4 5.4'},
    'AQA_7182_2024_JUNE_01': {4: '6', 5: '6 5', 6: '5'},
}
SAMPLE_PAGES = {
    'AQA_7182_SAMPLE_01': {
        2: '2', 3: '3', 6: '4.1 4.2', 8: '4.3', 9: '5', 10: '8',
        12: '9', 13: '10', 14: '11', 16: '13', 17: '14',
        18: '15.1', 19: '15.2', 20: '15.3', 21: '16',
    },
    'AQA_7182_SAMPLE_02': {
        2: '2', 3: '3', 4: '4', 6: '6', 8: '9', 9: '11', 10: '12',
        11: '13', 12: '14', 13: '15', 14: '16', 15: '17', 16: '18',
        17: '19', 18: '20', 19: '21', 20: '22', 21: '23 24',
    },
    'AQA_7182_SAMPLE_03': {
        2: '2', 3: '3', 5: '4', 6: '5 6.1', 7: '6.2',
        12: '21', 14: '22', 16: '23', 17: '24',
    },
    'AQA_7182_SAMPLE2_01': {
        2: '1', 3: '2', 4: '3', 8: '7', 9: '8', 13: '11',
        16: '12', 17: '13', 18: '14', 19: '15', 20: '16', 22: '17', 23: '18',
    },
    'AQA_7182_SAMPLE2_02': {
        2: '2', 4: '4', 5: '5', 7: '6', 9: '7', 11: '8', 12: '9', 13: '10',
        14: '11', 15: '12', 16: '13', 17: '14', 18: '15', 19: '16',
        20: '17', 21: '18', 22: '19', 23: '20', 24: '21',
    },
    'AQA_7182_SAMPLE2_03': {
        2: '2.1', 4: '2.2', 5: '3.1', 6: '3.2 3.3', 7: '4', 9: '11',
        10: '12', 12: '13', 15: '14', 17: '15', 18: '16', 19: '17',
        22: '35', 23: '36',
    },
    'AQA_7692_SAMPLE_1_P2': {8: '7.1', 12: '8.2', 16: '14.2'},
    'AQA_8700_SPEC2026_P1': {4: '1', 8: '3', 15: '4', 21: '5'},
    'AQA_8700_SPEC2026_P2': {3: '2', 9: '4', 14: '5'},
}
VARIANT_COVER_NOTES = {
    # The official copyright-removed booklet has a blank cover. Subsequent
    # pages print the board's component and series in the booklet footer.
    'AQA_8700_2022_NOV_P1', 'AQA_8700_2023_JUNE_P1',
}


def canonical(label):
    return '.'.join(str(int(piece)) for piece in str(label).split('.'))


def pdf_pages(file):
    result = subprocess.run(['pdftotext', '-layout', str(file), '-'], capture_output=True, check=True)
    return result.stdout.decode('utf-8').rstrip('\x0c').split('\x0c')


def label_targets(question):
    question_key = str(question['question_number'])
    original = question.get('provenance', {}).get('original_parts') or []
    constraints = {key: question[key] for key in ('route', 'option') if question.get(key)}
    parts = [canonical(part) for part in [question.get('part_label'), *original]
             if re.fullmatch(NUMBER, str(part or '')) and '.' in str(part)]
    if not re.fullmatch(NUMBER, question_key):
        return [(part, {'q': question_key, 'part': part, **constraints}) for part in dict.fromkeys(parts)]
    number = canonical(question_key)
    if '.' in number:
        # Some banks put the whole decimal label in question_number.
        return [(number, {'q': question_key, **({'part': number} if number in parts else {}), **constraints})]
    if parts:
        return [(part, {'q': number, 'part': part, **constraints}) for part in dict.fromkeys(parts)]
    return [(number, {'q': number, **constraints})]


def active_papers():
    index = json.loads((REPO / 'data/packs/index.json').read_text())['packs']
    for entry in index:
        if entry['subject_id'].split('_')[-1] not in SUBJECTS:
            continue
        pack = json.loads((REPO / 'data/packs' / entry['file']).read_text())
        for paper in pack['papers']:
            units = [unit for unit in pack['questions'] if unit['paper_id'] == paper['paper_id']
                     and unit.get('include_in_custom_pool', True) and unit['marks'] > 0]
            yield paper, units


def paper_component(paper):
    if paper['paper_id'] == 'AQA_7182_2020_NOVEMBER_03':
        return '7182/3R'
    return paper.get('official_paper_code') or f"{paper['spec_code']}/{paper['paper_code'].lstrip('P0')}"


def verify_identity(paper, pages, question_pages, source):
    component = paper_component(paper)
    year = paper['year']
    report_text = ' '.join(pages[:3])
    cover = ' '.join(question_pages[:3] if paper['paper_id'] in VARIANT_COVER_NOTES else question_pages[:1])
    component_match = re.compile(r'(?<!\d)' + re.escape(component) + r'(?![A-Z\d])', re.I)
    if not component_match.search(cover):
        raise ValueError(f'Wrong original question-paper component {component}')
    if source.get('source_kind') == 'sample_commentary':
        if not COMMENTARY.search(report_text) or paper['paper_id'] not in SAMPLE_PAGES:
            raise ValueError('Source is not AQA answers and commentary')
        return
    if not re.search(r'Report on the exam', report_text, re.I):
        raise ValueError('Source is not an AQA report on the examination')
    if not component_match.search(report_text) and paper['paper_id'] != 'AQA_8700_2022_NOV_P2':
        raise ValueError(f'Wrong examiner-report component {component}')
    months = 'June|Summer|August' if paper['series'] == 'June' else 'November|Autumn'
    if not re.search(rf'\b(?:{months})\s+{year}\b', report_text, re.I):
        raise ValueError('Examiner report has no matching series/year on the cover or running header')


def printed_labels(pages):
    result = set()
    for page in pages[1:]:
        for whole, part in QUESTION_PAPER_LABEL.findall(page):
            number = ''.join(whole.split())
            result.add(canonical(f'{number}.{"".join(part.split())}' if part else number))
    return result


def section_targets(units, section):
    return sorted({target['q'] for unit in units
                   if re.match(rf'^(?:section\s+)?{section}\b', unit.get('section') or '', re.I)
                   for _, target in label_targets(unit)}, key=lambda text: [int(x) for x in text.split('.')])


def heading_labels(line, slug, at_start, paper_id):
    """Read printed labels at editorial headings or dedicated question paragraphs."""
    match = REPORT_LABELS.match(line)
    if match and (at_start or not line[match.end():].strip()
                  or slug == 'gcsers' and re.match(r'^\s*asked\b', line[match.end():])):
        return re.findall(NUMBER, match.group(1))
    match = SHORT_LABEL.match(line)
    if match and at_start:
        return [match.group(1)]
    if slug in ('gcsegeog', 'gcsers', 'spanish', 'gcsepsych', 'psychology'):
        match = DECIMAL_START.match(line)
        if match and (at_start or slug == 'gcsers' and re.match(r'^\s{2,}\S', line[match.end():])):
            return [match.group(1)]
    if paper_id in NUMBERED_PARAGRAPH_PAPERS:
        match = NUMBERED_PARAGRAPH.match(line)
        if match:
            return [match.group(1)]
    if slug == 'psychology':
        # Older issues-and-options reports put the bare whole-question label in bold.
        match = re.match(r'^\s*(\d{2})\s*[:.–—-]?\s*$', line)
        if match:
            return [match.group(1)]
    return []


def append_target(index, labels, page, figures=False):
    pages, response_pages = index[labels]
    pages.add(page)
    if figures:
        response_pages.add(page)


def parse_report(pages, slug, paper_id, units, available):
    # Convert original printed labels to runtime targets. In the essay bank
    # each option has a decimal question_number instead of a separate part.
    by_label = defaultdict(list)
    for unit in units:
        for label, target in label_targets(unit):
            if label not in available:
                continue
            if target not in by_label[label]:
                by_label[label].append(target)
            if '.' in label:
                whole = label.split('.')[0]
                if not re.fullmatch(NUMBER, target['q']):
                    continue
                whole_target = {key: value for key, value in target.items() if key != 'part'}
                if whole_target not in by_label[whole]:
                    by_label[whole].append(whole_target)

    mapped = defaultdict(lambda: (set(), set()))
    printed_labels = {}
    general_pages = set()
    for page, body in enumerate(pages, start=1):
        if page < 3 and 'Contents' in body:
            continue
        at_start = True
        for line in body.splitlines():
            content = line.strip()
            if not content:
                at_start = True
                continue
            if FOOTER.match(content):
                continue
            if SECTION.match(line):
                at_start = True
                continue
            if GENERAL.match(line):
                general_pages.add(page)
                at_start = True
                continue
            if slug == 'gcsegeog' and re.match(r'^(?:Q(?:uestion)?\s*\d{1,2}\s*:|[A-Z]\d?[.)]\s)', content, re.I):
                # The topic title alone is a routing header. Only map prose that
                # names a question or follows a reviewed topic heading.
                at_start = True
                continue
            labels = heading_labels(line, slug, at_start, paper_id)
            if labels:
                current = tuple(dict.fromkeys(canonical(label) for label in labels))
                if any((page, label) in MISPRINTS.get(paper_id, set()) for label in current):
                    continue
                if all(label in available or any(other.startswith(label + '.') for other in available)
                       for label in current):
                    append_target(mapped, current, page)
                    printed_labels.setdefault(current, list(dict.fromkeys(labels)))
                at_start = True  # The next line can itself be a subpart heading.
                continue
            at_start = False

    for page, labels in REVIEWED_NARRATIVE.get(paper_id, {}).items():
        for label in labels.split():
            if label in by_label:
                append_target(mapped, (label,), page)
    for page, groups in REVIEWED_GROUPS.get(paper_id, {}).items():
        for group in groups:
            labels = tuple(group.split())
            if all(label in available for label in labels):
                append_target(mapped, labels, page)
    for page, labels in REVIEWED_RESPONSES.get(paper_id, {}).items():
        for label in labels.split():
            if label in by_label:
                append_target(mapped, (label,), page, figures=True)

    output = []
    for labels, (page_numbers, response_pages) in sorted(mapped.items(), key=lambda entry: (min(entry[1][0]), list(map(float, entry[0])))):
        targets = []
        for label in labels:
            for target in by_label[label]:
                if target not in targets:
                    targets.append(target)
        if not targets:
            continue
        printed = printed_labels.get(labels, labels)
        section = {'id': f"q-{'-'.join(labels)}", 'heading': ('Question ' if len(labels) == 1 else 'Questions ') + ' and '.join(printed),
                   'targets': targets, 'pages': sorted(page_numbers), 'paras': []}
        if response_pages:
            section['figures'] = [{'kind': 'candidate_response', 'pages': sorted(response_pages)}]
        output.append(section)
    for letter, links in REVIEWED_SECTIONS.get(paper_id, {}).items():
        questions = section_targets(units, letter)
        if questions:
            output.append({'id': f'section-{letter.lower()}', 'heading': f'Section {letter}',
                           'targets': [{'section': letter, 'questions': questions}], 'pages': sorted(links), 'paras': []})
    return output, sorted(general_pages)


def sample_sections(paper_id, units, available, total_pages):
    by_label = {label: target for unit in units for label, target in label_targets(unit)}
    sections = []
    for page, printed in SAMPLE_PAGES[paper_id].items():
        if page > total_pages:
            raise ValueError('Sample commentary page is outside the PDF')
        for label in printed.split():
            if label not in available or label not in by_label:
                raise ValueError(f'Sample commentary question {label} is absent from the active booklet')
            sections.append({'id': f'q-{label}', 'heading': f'Question {label}', 'targets': [by_label[label]],
                             'pages': [page], 'paras': []})
    return sections


def build(paper, units, source, source_dir):
    paper_id = paper['paper_id']
    report_path = source_dir / 'report' / f'{paper_id}.pdf'
    question_path = source_dir / 'qp' / f'{paper_id}.pdf'
    report_bytes = report_path.read_bytes()
    checksum = sha256(report_bytes).hexdigest()
    expected_sha1 = re.search(r'/([a-f0-9]{40})\.pdf$', source['source_url'], re.I)
    if expected_sha1 and sha1(report_bytes).hexdigest() != expected_sha1.group(1).lower():
        raise ValueError('Report checksum differs from the publisher asset URL')
    if source.get('source_sha256') and source['source_sha256'] != checksum:
        raise ValueError('Report checksum differs from the reviewed source')
    if source.get('question_sha256') and sha256(question_path.read_bytes()).hexdigest() != source['question_sha256']:
        raise ValueError('Question paper differs from the booklet reviewed against the commentary')
    pages = pdf_pages(report_path)
    questions = pdf_pages(question_path)
    verify_identity(paper, pages, questions, source)
    labels = printed_labels(questions)
    missing = sorted({label for unit in units for label, _ in label_targets(unit)} - labels)
    if missing:
        print(f'{paper_id}: Practice labels absent from printed labels: {", ".join(missing)}')
    slug = SUBJECTS[paper['spec_code']]
    if source.get('source_kind') == 'sample_commentary':
        sections = sample_sections(paper_id, units, labels, len(pages))
        general = []
    else:
        sections, general = parse_report(pages, slug, paper_id, units, labels)
    report = {
        'format': 'examiner-report-text-v1', 'extractor_version': 'aqa-page-links-v1',
        'paper_id': paper_id, 'subject_id': paper['subject_id'], 'source_url': source['source_url'],
        'source_sha256': checksum, 'source_pages': len(pages), 'extracted_on': source['checked_at'],
        'review_status': 'unreviewed', 'coverage_status': 'page_only' if sections else 'pdf_only',
        'note': 'Official AQA source. Verified page links use question labels in the original paper.',
        'general': {'pages': general[:1], 'paras': []}, 'sections': sections,
    }
    if source.get('source_kind') == 'sample_commentary':
        report['source_kind'] = source['source_kind']
    if source.get('verified_undiscussed_question_ids'):
        report['verified_undiscussed_question_ids'] = source['verified_undiscussed_question_ids']
    return slug, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=REPO / 'data/reports')
    parser.add_argument('--paper', action='append', default=[])
    args = parser.parse_args()
    audit = json.loads(AUDIT.read_text())
    for paper, units in active_papers():
        paper_id = paper['paper_id']
        if args.paper and paper_id not in args.paper:
            continue
        source = audit['papers'].get(paper_id, {})
        if source.get('status') != 'verified_published':
            continue
        try:
            slug, result = build(paper, units, source, args.sources)
        except (OSError, ValueError) as error:
            raise SystemExit(f'{paper_id}: {error}') from error
        path = args.output / slug / f'{paper_id}.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main()

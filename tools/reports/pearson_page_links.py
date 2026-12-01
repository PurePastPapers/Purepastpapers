#!/usr/bin/env python3
"""Build link-only examiner report records from locally acquired Pearson PDFs.

Expected layout is <source-dir>/<paper_id>/{report,paper}.pdf. The production
pack supplies identity and published question labels. The original question paper
independently corroborates its cover code and the report's question numbers.
"""
import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re

import fitz

from extract import EXTRACTOR_VERSION, FORMAT, REPO, ROMAN, norm_part, parse_heading

SUBJECTS = {
    'EDX_ALEVEL_FMATH_9FM0', 'EDX_ALEVEL_ENGLIT_9ET0', 'EDX_GCSE_MATH_1MA1',
    'EDX_GCSE_COMBSCI_1SC0', 'EDX_GCSE_BIOL_1BI0', 'EDX_GCSE_CHEM_1CH0',
    'EDX_GCSE_PHYS_1PH0', 'EDX_GCSE_SPAN_1SP1', 'EDX_GCSE_BUS_1BS0',
}
NOTICE = re.compile(r'will not publish an examiner[’\']s report|no examiner[’\']s report (?:has been|will be) published', re.I)
PARTS = r'(?:\(\s*[a-z]{1,4}\s*\)\s*)+'
PART_LEAD = re.compile(rf'^(?P<prefix>(?:In |For |Turning to )?[Pp]art\s+)?(?P<part>{PARTS})(?=[ ,:]|\s*$)')
SECTION = re.compile(r'^Section\s+([A-C])\b(?:\s*[:\-–—]\s*|\s+)?', re.I)
SUMMARY = re.compile(r'^(?:Paper Summary|Summary|Grade Boundaries|Grade Boundaries for .{1,50}|Pearson Education Limited\.? Registered.*)$', re.I)
INTRODUCTION = re.compile(r'^(?:Introduction|General(?: Comments)?|Overview)$', re.I)
QUESTION_LEAD = re.compile(rf'^(?:Question|Q\.?|Qu\.?)\s*(\d{{1,2}})(\s*{PARTS}|[a-z](?:i{{1,3}}|iv)?)?(?:\s*[.*]\s*)?(?=[\s:]|$)', re.I)
NUMBERED_PROSE = re.compile(r'^Question\s+\d{1,2}\.\s+[A-Z]')
TITLE_CODE = re.compile(r'\b([189][A-Z]{2}[01])\s*[_/–-]?\s*(\d[A-Z]{1,2}|\d{2})(?![A-Z\d])')
REPORT_TITLE = re.compile(r'examiners?[’\']? report|principal examiner feedback', re.I)
PAPER_TOTAL = re.compile(r'Total (?:for|question)\s*(?:Question\s*)?(\d{1,2})\b', re.I)
WORD_NUMBERS = {word: value for value, word in enumerate(
    'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
for start, word in [(20, 'twenty'), (30, 'thirty'), (40, 'forty'), (50, 'fifty')]:
    WORD_NUMBERS[word] = start
    WORD_NUMBERS.update({f'{word}-{unit}': start + WORD_NUMBERS[unit] for unit in list(WORD_NUMBERS)[1:10]})
WORD_QUESTION = re.compile(r'^Questions?\s+[a-z-]+(?:\s+(?:and|to)\s+[a-z-]+)?$', re.I)
EXEMPLARS_2019 = 'EDX_8FM0_2019_JUNE_01'
EXEMPLAR_SOURCE = 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Mathematics/2017/Teaching%20and%20learning%20materials/as-a-level-fmaths-june-2019-exemplars-with-examiner-comments-core-pure.pdf'
REVIEW_PATH = REPO / 'data/imports/reports/pearson-heading-review.json'
SOURCE_OVERRIDES = {
    f'EDX_9ET0_2020_OCTOBER_0{part}':
        f'https://qualifications.pearson.com/content/dam/pdf/A-Level/English-Literature/2015/Exam-materials/9ET0_0{part}_pef_201001217.pdf'
    for part in (2, 3)
}
SOURCE_OVERRIDES[EXEMPLARS_2019] = EXEMPLAR_SOURCE
SPANISH_EXEMPLARS = 'https://qualifications.pearson.com/content/dam/pdf/GCSE/Spanish/2024/teaching-and-learning-materials/'
SPANISH_SUPPLEMENT = {
    '4F': {
        '1': ('spanish-q1f', 'spanish-paper-4-q1f-exemplars.pdf', range(8, 16)),
        '2(b)': ('spanish-writing', 'spanish-writing-exemplar-final-october-2024.pdf', (8, 10)),
        '3(a)': ('spanish-writing', 'spanish-writing-exemplar-final-october-2024.pdf', (13, 15, 17)),
    },
    '4H': {
        '1(a)': ('spanish-writing', 'spanish-writing-exemplar-final-october-2024.pdf', (13, 15, 17)),
        '2(b)': ('spanish-writing', 'spanish-writing-exemplar-final-october-2024.pdf', (21, 24, 26)),
    },
}
SPANISH_SAMPLES = {
    '2F': [('12', (37, 38, 39), 'Example student answer')],
    '2H': [('10', (34, 35, 36), 'Example student answer')],
    '3F': [('10', (23,), 'Translation example responses')],
    '3H': [('9', (27,), 'Translation example responses')],
    '4F': [('1', (18,), 'Guidance on application of mark grid for Question 1'),
           ('3(a)', (22, 23), 'Example response'), ('4', (25,), 'Example Response')],
    '4H': [('1(a)', (20, 21), 'Example response'), ('3', (24,), 'Example response')],
}


def clean(text):
    return ' '.join(text.replace('\u00ad', '').replace('‑', '-').split())


def number_of(label):
    return str(int(re.match(r'^\d+', str(label))[0]))


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + '\n')


def code_parts(paper):
    if paper.get('official_paper_code'):
        return tuple(paper['official_paper_code'].upper().split('/'))
    return paper['spec_code'].upper(), paper['paper_code'].upper()


def series_pattern(paper):
    year = paper['year']
    series = paper['series'].lower()
    if series == 'june':
        return rf'\b(?:summer|june)\s+{year}\b'
    if series in {'october', 'november', 'autumn'}:
        return rf'\b(?:autumn|october|november)\s+{year}\b'
    return rf'\b{re.escape(series)}\s+{year}\b'


def cover_errors(report, original, paper, report_cover=None, question_cover=None):
    spec, component = code_parts(paper)
    printed = clean(report_cover or report[0].get_text())
    original_cover = clean(question_cover or original[0].get_text())
    inside = clean(report[1].get_text()) if len(report) > 1 else ''
    errors = []
    # Several older covers omit the qualification code; the copyright page states
    # its publication code. It is also how Pearson resolves two confirmed cover typos.
    inside_code = re.search(rf'Publications Code\s+{spec}[_/-]{component}[_/-]{str(paper["year"])[-2:]}\d{{2}}', inside, re.I)
    correct_qual = re.search(rf'\b{spec}\b|\b{spec}_', printed, re.I) or inside_code
    if not REPORT_TITLE.search(printed) or not correct_qual:
        errors.append('report cover lacks matching report title or qualification code')
    if not re.search(series_pattern(paper), printed, re.I) and not (inside_code and re.search(series_pattern(paper), inside, re.I)):
        errors.append('report cover lacks matching series')
    codes = TITLE_CODE.findall(printed.upper())
    paper_number = component.lstrip('0')
    paper_title = re.search(rf'\bPaper\s+0?{paper_number}\b', printed, re.I)
    if (spec, component) not in codes and not (not codes and paper_title):
        # Maths, English literature and Business use zero-padded catalogue codes.
        equivalent = (spec, paper_number) in codes or inside_code
        if not equivalent:
            errors.append(f'report cover lacks matching component {spec}/{component}; found {codes}')
    if not re.search(rf'\b{spec}\s*[/_-]\s*{component}\b', original_cover, re.I):
        errors.append(f'question paper cover lacks matching component {spec}/{component}')
    # The question paper copyright year can predate the sitting. Its publisher
    # event date and cover code establish the pack identity together.
    original_url = paper.get('full_paper_pdf_url') or ''
    if str(paper['year']) not in original_cover and str(paper['year']) not in original_url:
        errors.append('question paper lacks matching year on the cover or Pearson URL')
    return errors


def printed_numbers(original):
    # Pearson labels the end of every question explicitly. An isolated bold number at
    # the question column also works for options whose total appears only on a separate insert.
    numbers = set()
    for page in list(original)[1:]:
        numbers.update(PAPER_TOTAL.findall(clean(page.get_text())))
        for block in text_blocks(page):
            for line in block['lines']:
                for span in line['spans']:
                    text = span['text'].strip()
                    if re.fullmatch(r'\d{1,2}\.?', text) and span['flags'] & fitz.TEXT_FONT_BOLD and 33 <= span['bbox'][0] <= 125 and span['bbox'][1] < page.rect.height - 50:
                        numbers.add(text.rstrip('.'))
    return {str(int(number)) for number in numbers}


def text_blocks(page):
    return page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']


def text_lines(page):
    for block in text_blocks(page):
        for index, line in enumerate(block['lines']):
            spans = line['spans']
            x, y, _, bottom = line['bbox']
            if x < 10 or y < 18 or bottom > page.rect.height - 22:
                continue
            yield {
                'text': clean(''.join(span['text'] for span in spans)),
                'x': x, 'y': y,
                'bold': bool(spans) and all(span['flags'] & fitz.TEXT_FONT_BOLD for span in spans if span['text'].strip()),
                'paragraph_start': index == 0,
            }


def target_parts(questions):
    by_question = defaultdict(set)
    for question in questions:
        provenance = question.get('provenance') or {}
        parts = provenance.get('original_parts') or re.split(r'\s*(?:–|—|\+|,)\s*', question.get('part_label') or '')
        printed = norm_part(question.get('part_label')) if re.fullmatch(PARTS, question.get('part_label') or '') else ''
        tariff = norm_part(parts[0]) if len(parts) == 1 else ''
        if (provenance.get('context_reviewed') and printed and tariff and printed != tariff
                and not printed.startswith(tariff + '(') and not tariff.startswith(printed + '(')):
            parts = [printed]
        normalized = []
        for part in parts:
            component = norm_part(part)
            if normalized and re.fullmatch(r'\((?:i{1,3}|iv)\)', component) and normalized[-1].count('(') > 1:
                component = normalized[-1].split(')')[0] + ')' + component
            normalized.append(component)
        by_question[number_of(question['question_number'])].update(normalized)
    return by_question


def valid_target(target, original, available):
    number, part = target['q'], target['part']
    if number not in original:
        return False
    original_units = available.get(number, set())
    return not part or not original_units or any(
        not unit or part == unit or part.startswith(unit + '(') or unit.startswith(part + '(')
        for unit in original_units
    )


def heading_text(targets):
    return ('Question ' if len(targets) == 1 else 'Questions ') + ' and '.join(target['q'] + target['part'] for target in targets)


def parse_targets(heading):
    # Pearson prints sibling ranges with both bracketed and unbracketed numerals.
    romans = list('i ii iii iv v vi vii viii ix x'.split())
    heading = re.sub(rf'\(({ROMAN})\s*[-––—]\s*({ROMAN})\)$', r'(\1)–(\2)', heading, flags=re.I)
    roman_range = re.fullmatch(rf'((?:Question|Q\.?|Qu\.?)\s*\d{{1,2}}\s*\([a-z]\))\s*\(?({ROMAN})\)?\s*[-–—]\s*\(?({ROMAN})\)?', heading, re.I)
    if roman_range:
        prefix, first, last = roman_range.groups()
        start, stop = romans.index(first.lower()), romans.index(last.lower())
        if start < stop:
            heading = prefix + '(' + ') and ('.join(romans[start:stop + 1]) + ')'
    heading = re.sub(r'(?<=\d)\s*[-–—]\s*(?=\d)', ' to ', heading)
    letter_range = re.fullmatch(r'(.*?\d)\s*\(([a-z])\)\s*[-–—]\s*\(([a-z])\)', heading, re.I)
    if letter_range:
        prefix, first, last = letter_range.groups()
        if first < last:
            heading = prefix + '(' + ') and ('.join(chr(value) for value in range(ord(first), ord(last) + 1)) + ')'
    return parse_heading(heading)


def explicit_heading(line):
    printed = line['text']
    if WORD_QUESTION.fullmatch(printed):
        printed = ' '.join(str(WORD_NUMBERS.get(word.lower(), word)) for word in printed.split())
    if re.match(r'^(?:Questions?|Q\.?|Qu\.?)\s*\d', printed, re.I):
        heading = re.sub(r'[\s*:]+$', '', printed)
        targets = parse_targets(heading)
        if targets:
            return heading_text(targets), targets, False
        # Some reports put a part label, a title or a full sentence on the same line.
        lead = QUESTION_LEAD.match(printed)
        if lead and (line['paragraph_start'] or NUMBERED_PROSE.match(printed)):
            number = lead[1]
            part = lead[2] or ''
            rest = printed[lead.end():].lstrip()
            if re.match(r'(?:and\b|or\b|to\b|[\d(])', rest, re.I):
                return None
            if part or line['bold'] or not rest.startswith(('is ', 'was ', 'were ')):
                heading = f'Question {number}{norm_part(part)}'
                return heading, parse_targets(heading), True
    if line['bold'] and line['paragraph_start'] and re.fullmatch(rf'\d{{1,2}}\s*{PARTS}', printed):
        heading = 'Question ' + printed
        targets = parse_targets(heading)
        return heading_text(targets), targets, False
    return None


def part_target(current, label):
    number, parent = current['q'], current['part']
    part = norm_part(label)
    if re.fullmatch(r'\((?:ii|iii|iv)\)', part) and parent.count('(') >= 2:
        part = parent.split(')')[0] + ')' + part
    return {'q': number, 'part': part}


def find_sections(report, paper, questions, printed_questions, review):
    available = target_parts(questions)
    # Excluded literature choices still delimit source ranges, even though the site
    # offers no card for them. Preserve this boundary rather than assigning their pages.
    original = printed_questions | {number_of(item['question_number']) for item in paper.get('excluded_questions', [])}
    sections = []
    general = None
    summary = None
    current = None
    known_question = None
    failed = []
    opened = False
    section_questions = defaultdict(set)
    for question in questions:
        label = SECTION.match(question.get('section') or '')
        if label:
            section_questions[label[1].upper()].add(number_of(question['question_number']))
    maths = code_parts(paper)[0] in {'8FM0', '9FM0', '1MA1'}

    def begin(heading, targets, page, body=False):
        block = {'heading': heading, 'targets': targets, 'pages': [page], 'has_body': body}
        sections.append(block)
        return block

    for offset, page in enumerate(report):
        page_number = offset + 1
        if page_number <= 2:
            continue
        lines = sorted(text_lines(page), key=lambda line: (line['y'], line['x']))
        # Preserve the report's alternating margins. Candidate-response text and captions
        # generally begin farther to the right than the examiner's heading column.
        long_lines = [line['x'] for line in lines if line['paragraph_start'] and len(line['text']) >= 45 and line['x'] < 125]
        left_margin = min(long_lines, default=90)
        for line in lines:
            text = line['text']
            if not text or line['x'] > left_margin + 28:
                continue
            if SUMMARY.fullmatch(text) and opened:
                summary = page_number
                current = None
                known_question = None
                break
            if review.get('stop_at') == [page_number, text]:
                return finish_sections(sections, available), general, None, failed
            if INTRODUCTION.fullmatch(text) and not opened:
                general = page_number
                continue
            heading = explicit_heading(line)
            replacement = next((replacement for page, prefix, replacement in review.get('aliases', [])
                                if page == page_number and (text == prefix or text.startswith(prefix + ' '))), None)
            if replacement:
                heading = explicit_heading({**line, 'text': replacement})
            if heading:
                title, targets, run_in = heading
                invalid = [target for target in targets if not valid_target(target, original, available)]
                if invalid:
                    failed.append({'page': page_number, 'heading': title, 'targets': invalid})
                    current = None
                    known_question = None
                    continue
                opened = True
                known_question = targets[0] if len(targets) == 1 else None
                current = begin(title, targets, page_number, body=run_in)
                continue
            section = SECTION.match(text)
            if section and len(text) <= 80 and (line['bold'] or SECTION.fullmatch(text)):
                key = section[1].upper()
                numbers = sorted(section_questions[key], key=int)
                current = begin('Section ' + key, [{'section': key, 'questions': numbers}], page_number) if numbers else None
                known_question = None
                continue
            part = PART_LEAD.match(text)
            if maths and known_question and part and (part['prefix'] or line['paragraph_start']):
                target = part_target(known_question, part['part'])
                if valid_target(target, original, available):
                    known_question = target
                    current = begin('Question ' + target['q'] + target['part'], [target], page_number, body=True)
                    continue
            if current and len(text) > 8:
                current['has_body'] = True
                if current['pages'][-1] != page_number:
                    current['pages'].append(page_number)
        if summary:
            break

    return finish_sections(sections, available), general, summary, failed


def finish_sections(sections, available):
    relevant = []
    for block in sections:
        if not block.pop('has_body') and all(not target.get('part') for target in block['targets']):
            continue
        targets = [target for target in block['targets'] if target.get('section') or target['q'] in available]
        if not targets:
            continue
        if relevant and targets == relevant[-1]['targets']:
            previous = relevant[-1]
            previous['pages'] = sorted(set(previous['pages'] + block['pages']))
            continue
        block['targets'] = targets
        relevant.append({'id': f's{len(relevant) + 1}', **block, 'paras': [], 'figures': []})
    return relevant


def bank_packs(codes):
    for entry in json.loads((REPO / 'data/packs/index.json').read_text())['packs']:
        subject_id = entry['subject_id']
        if subject_id not in SUBJECTS or codes and not any(subject_id.endswith(code) for code in codes):
            continue
        pack = json.loads((REPO / 'data/packs' / entry['file']).read_text())
        paper, = pack['papers']
        yield entry['file'].split('/')[0], paper, pack['questions']


def sample(paper):
    return paper.get('is_official_sample') or paper.get('is_sample') or not paper['year']


def reviewed_sections(review, report, printed, questions):
    available = target_parts(questions)
    sections = []
    rejected = []
    for page, title in review['headings']:
        targets = parse_targets(title)
        assert targets and 1 <= page <= len(report)
        if not all(valid_target(target, printed, available) for target in targets):
            rejected.append({'page': page, 'heading': title, 'targets': targets})
            continue
        if any(target['q'] in available for target in targets):
            sections.append({'id': f's{len(sections) + 1}', 'heading': heading_text(targets),
                             'targets': targets, 'pages': [page], 'paras': [], 'figures': []})
    return sections, review.get('general_page'), None, rejected


def maths_exemplars(report, original, questions, review):
    """The combined booklet covers AS 8FM0/01 and A-level 9FM0/01–02."""
    cover = clean(report[0].get_text())
    assert 'June 2019' in cover and 'Student answers with examiner comments' in cover
    assert '8FM0/01' in (review.get('question_cover') or original[0].get_text())
    question_pages = defaultdict(list)
    response_pages = defaultdict(list)
    label = re.compile(r'AS Further Mathematics \(Core Pure\) [–-] 8FM0 01 Exemplar Question (\d+)')
    for index, page in enumerate(report, 1):
        text = clean(page.get_text())
        match = label.match(text)
        if match:
            question_pages[match[1]].append(index)
            if re.search(r'\bStudent Response [A-Z]\b', text) and page.get_images():
                response_pages[match[1]].append(index)
    printed = printed_numbers(original) | set(review.get('question_numbers', []))
    assert set(question_pages) == set(target_parts(questions)) <= printed
    return [{'id': f's{number}', 'heading': f'Question {number}', 'targets': [{'q': number, 'part': ''}],
             'pages': pages, 'paras': [], 'figures': [{'kind': 'candidate_response', 'page': page} for page in response_pages[number]]}
            for number, pages in question_pages.items()]


def spanish_sample(source_dir, paper, questions):
    """The collated SAM PDF contains exemplification of the exact printed tasks."""
    component = paper['paper_code']
    path = source_dir / paper['paper_id'] / 'paper.pdf'
    sections = []
    supplements = []
    sources = {}
    with fitz.open(path) as doc:
        for number, pages, anchor in SPANISH_SAMPLES[component]:
            assert any(question['question_number'] == number for question in questions)
            assert all(anchor in clean(doc[page - 1].get_text()) for page in pages)
            sections.append({
                'id': f's{len(sections) + 1}', 'heading': f'Question {number}',
                'targets': [{'q': number, 'part': ''}], 'pages': list(pages), 'paras': [], 'figures': [],
            })
        for number, (folder, file, pages) in SPANISH_SUPPLEMENT.get(component, {}).items():
            supplement_path = source_dir / folder / 'report.pdf'
            if not supplement_path.exists():
                continue
            url = SPANISH_EXEMPLARS + file
            with fitz.open(supplement_path) as exemplars:
                assert all('Examiner commentary' in clean(exemplars[page - 1].get_text()) for page in pages)
                sources[url] = {'source_url': url, 'source_sha256': hashlib.sha256(supplement_path.read_bytes()).hexdigest(),
                                'source_pages': len(exemplars)}
                supplements.append({'question_number': number, 'pages': list(pages), **sources[url]})
            pair = next((section for section in sections if section['targets'][0]['q'] == number), None)
            if pair is None:
                pair = {'id': f's{len(sections) + 1}', 'heading': f'Question {number}',
                        'targets': [{'q': number, 'part': ''}], 'pages': list(pages), 'source_url': url,
                        'paras': [], 'figures': []}
                sections.append(pair)
            else:
                pair['exemplar_links'] = [{'source_url': url, 'page': page} for page in pages]
        return {
            'source_url': paper['full_paper_pdf_url'].split('#')[0], 'source_kind': 'sample_commentary',
            'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'source_pages': len(doc),
            'coverage_status': 'page_only', 'sections': sections, **({'sources': list(sources.values())} if sources else {}),
        }, supplements


STATUS_REASONS = {
    'page_only': ('verified_published', 'Official PDF identity and scoped page links verified against the original question paper.'),
    'pdf_only': ('verified_published', 'Official PDF identity verified. Scoped question-to-page mapping was unresolved.'),
    'publisher_no_report': ('not_published', 'Pearson issued a notice stating that insufficient entries prevented an examiner report.'),
    'report_not_found': ('not_found', 'No public report found in the Pearson archive and subject source inventory.'),
    'report_download_failed': ('unverified', 'The recorded publisher URL did not provide an accessible PDF.'),
    'question_paper_download_failed': ('unverified', 'The original question paper could not be accessed for comparison.'),
    'identity_unverified': ('unverified', 'The report or question paper cover could not be confirmed.'),
    'sample': ('not_found', 'Official sample materials checked separately for question-matched examiner commentary.'),
}


def build(source_dir, output_dir, codes, checked, overrides, selected=()):
    audit = {}
    reviews = json.loads(REVIEW_PATH.read_text()) if REVIEW_PATH.is_file() else {}
    for bank, paper, questions in bank_packs(codes):
        paper_id = paper['paper_id']
        if selected and paper_id not in selected:
            continue
        source_path = source_dir / paper_id
        source_url = overrides.get(paper_id) or paper.get('examiner_report_url')
        report_path = source_path / 'report.pdf'
        entry = {'subject_id': paper['subject_id'], 'units': len(questions), 'source_url': source_url}
        audit[paper_id] = entry
        metadata = {'format': FORMAT, 'extractor_version': EXTRACTOR_VERSION, 'paper_id': paper_id,
                    'subject_id': paper['subject_id'], 'extracted_on': checked, 'review_status': 'unreviewed'}
        if sample(paper):
            entry.update(status='sample', source_kind='sample_assessment', sample_source_url=paper.get('official_source_url'))
            if paper['subject_id'] == 'EDX_GCSE_SPAN_1SP1' and (source_path / 'paper.pdf').exists():
                report_fields, supplements = spanish_sample(source_dir, paper, questions)
                entry.update({key: value for key, value in report_fields.items() if key != 'sections'})
                entry.update(status='page_only', reason='Question-matched exemplification in the official sample materials.',
                             sections=len(report_fields['sections']), supplementary_sources=supplements)
                dump(output_dir / bank / f'{paper_id}.json', {**metadata, **report_fields, 'review_status': 'model_reviewed'})
            continue
        if not source_url or not report_path.exists():
            entry['status'] = 'report_not_found' if not source_url else 'report_download_failed'
            continue
        with fitz.open(report_path) as report:
            digest = hashlib.sha256(report_path.read_bytes()).hexdigest()
            entry.update(source_sha256=digest, source_pages=len(report))
            if len(report) <= 2 and NOTICE.search(clean(report[0].get_text())):
                entry['status'] = 'publisher_no_report'
                continue
            question_path = source_path / 'paper.pdf'
            if not question_path.exists():
                entry['status'] = 'question_paper_download_failed'
                continue
            with fitz.open(question_path) as original:
                review = reviews.get(paper_id, {})
                if review.get('source_sha256') and review['source_sha256'] != digest:
                    raise ValueError(f'{paper_id}: reviewed report checksum changed')
                if 'question_sha256' in review and review['question_sha256'] != hashlib.sha256(question_path.read_bytes()).hexdigest():
                    raise ValueError(f'{paper_id}: reviewed question paper checksum changed')
                if paper_id == EXEMPLARS_2019 and source_url == EXEMPLAR_SOURCE:
                    sections = maths_exemplars(report, original, questions, review)
                    general = summary = None
                    failed = []
                    metadata.update(source_kind='sample_commentary', review_status='model_reviewed')
                    entry.update(source_kind='sample_commentary', reason='No conventional report was found. Pearson published exact examiner commentary on worked candidate exemplars for all ten questions in this administered component.')
                else:
                    errors = cover_errors(report, original, paper, review.get('cover'), review.get('question_cover'))
                    if errors:
                        entry.update(status='identity_unverified', errors=errors)
                        continue
                    printed = printed_numbers(original) | set(review.get('question_numbers', []))
                    entry['printed_question_numbers'] = sorted(printed, key=int)
                    if 'headings' in review:
                        sections, general, summary, failed = reviewed_sections(review, report, printed, questions)
                        entry['verification_method'] = review['method']
                    else:
                        sections, general, summary, failed = find_sections(report, paper, questions, printed, review)
            for heading, scripts in review.get('candidate_responses', {}).items():
                matching = [section for section in sections if section['heading'] == heading]
                if len(matching) != 1 or any(not pages or not all(1 <= page <= len(report) for page in pages) for pages in scripts):
                    raise ValueError(f'{paper_id}: cannot attach verified candidate responses for {heading}')
                matching[0]['figures'] = [
                    {**({'page': pages[0]} if len(pages) == 1 else {'pages': pages}), 'kind': 'candidate_response'}
                    for pages in scripts
                ]
            status = 'page_only' if sections else 'pdf_only'
            entry.update(status=status, sections=len(sections))
            if failed:
                entry['unresolved_headings'] = failed
            metadata.update(source_url=source_url, source_sha256=digest, source_pages=len(report),
                            coverage_status=status, sections=sections)
            if general:
                metadata['general'] = {'pages': [general], 'paras': []}
            if summary:
                metadata['summary'] = {'pages': [summary], 'paras': []}
            dump(output_dir / bank / f'{paper_id}.json', metadata)
    for paper_id, entry in audit.items():
        status, reason = STATUS_REASONS[entry['status']]
        if status != entry['status'] and entry['status'] != 'sample':
            entry['coverage_status'] = entry.get('coverage_status', entry['status'])
        entry['status'] = status
        entry.setdefault('reason', reason)
        if not entry['source_url']:
            del entry['source_url']
    return {'checked_on': checked, 'papers': audit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, default=REPO / 'data/reports')
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--code', action='append', default=[])
    parser.add_argument('--paper', action='append', default=[])
    parser.add_argument('--checked', default=date.today().isoformat())
    parser.add_argument('--source-overrides', type=Path)
    args = parser.parse_args()
    overrides = {**SOURCE_OVERRIDES, **(json.loads(args.source_overrides.read_text()) if args.source_overrides else {})}
    dump(args.audit, build(args.source_dir, args.output_dir, args.code, args.checked, overrides, args.paper))


if __name__ == '__main__':
    main()

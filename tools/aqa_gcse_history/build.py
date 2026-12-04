#!/usr/bin/env python3
"""Build only self-contained AQA 8145 questions from verified public sources."""
import argparse
from collections import defaultdict
import csv
from contextlib import ExitStack
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import sys
import unicodedata

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.aqa_history.layout import rows
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack

SUBJECT = 'AQA_GCSE_HIST_8145'
SLUG = 'aqagcsehistory'
SPEC = 'https://www.aqa.org.uk/subjects/history/gcse/history-8145/specification'
CATALOGUE = 'https://www.aqa.org.uk/subjects/history/gcse/history-8145/assessment-resources'
OPTIONS = {
    '1AA': 'America, 1840–1895: Expansion and consolidation',
    '1AB': 'Germany, 1890–1945: Democracy and dictatorship',
    '1AC': 'Russia, 1894–1945: Tsardom and communism',
    '1AD': 'America, 1920–1973: Opportunity and inequality',
    '1BA': 'Conflict and tension: The First World War, 1894–1918',
    '1BB': 'Conflict and tension: The inter-war years, 1918–1939',
    '1BC': 'Conflict and tension between East and West, 1945–1972',
    '1BD': 'Conflict and tension in Asia, 1950–1975',
    '1BE': 'Conflict and tension in the Gulf and Afghanistan, 1990–2009',
    '2AA': 'Britain: Health and the people, c1000 to the present day',
    '2AB': 'Britain: Power and the people, c1170 to the present day',
    '2AC': 'Britain: Migration, empires and the people, c790 to the present day',
    '2BA': 'Norman England, c1066–c1100',
    '2BB': 'Medieval England: the reign of Edward I, 1272–1307',
    '2BC': 'Elizabethan England, c1568–1603',
    '2BD': 'Restoration England, 1660–1685',
}
GROUPS = {'1A': 'Period study', '1B': 'Wider world depth study',
          '2A': 'Thematic study', '2B': 'British depth study'}
SKILLS = {
    '1A': ('Comparing interpretations', 'Explaining contrasting interpretations', 'Evaluating interpretations',
           'Key features', 'Explaining change', 'Extended argument'),
    '1B': ('Analysing sources', 'Evaluating source utility', 'Historical accounts', 'Extended argument'),
    '2A': ('Evaluating source utility', 'Historical significance', 'Similarity and difference', 'Extended argument'),
    '2B': ('Evaluating an interpretation', 'Explaining developments', 'Historical accounts', 'Historic environment'),
}
DEPENDENT = {'1A': {1, 2, 3}, '1B': {1, 2}, '2A': {1}, '2B': {1}}
MARKS = {'1A': [4, 4, 8, 4, 8, 12], '1B': [4, 12, 8, 20],
         '2A': [8, 8, 8, 20], '2B': [8, 8, 8, 16]}
REAL_SERIES = {'NOV20', 'NOV21', 'JUN22', 'JUN23', 'JUN24', 'JUN25'}
FILE = re.compile(r'^AQA-8145(\d[AB][A-E]?)-(?:W-)?(QP|MS|INS|WRE)-([A-Z]+\d+)(?:-CR)?\.PDF$', re.I)
MARK = re.compile(r'\[\s*(?:(SPaG)\s+)?(\d+)\s+marks?\s*\]', re.I)
FOOTER = re.compile(
    r'^(?:\d+|[AQA0-9]*/?8145[/A-Z0-9]+|IB[/\\].*|[*]\w+[*]|'
    r'\(?Turn over.*|Do not write.*|outside the|box|blank page)$', re.I,
)
STOP = re.compile(r'^(?:END OF QUESTIONS|Copyright information|There are no questions printed on this page)', re.I)
SOURCE_REFERENCE = re.compile(
    r'\b(?:source|interpretation|extract|figure|photograph|diagram)s?\s+[A-D]\b|'
    r'\b(?:source|interpretation|extract|figure|photograph|diagram)\s+(?:in|above|below|opposite)\b|'
    r'\b(?:as reproduced|copyright restrictions|not reproduced|has been removed)\b', re.I,
)
STEM_CREDIT = re.compile(r'\b(?:adapted from|taken from|reproduced (?:with|by)|copyright)\b|©', re.I)


def normal(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum())


def records_for(records):
    groups = defaultdict(list)
    for record in records:
        match = FILE.fullmatch(record['file_name'])
        if match:
            option, kind, sitting = match.groups()
            groups[sitting.upper(), option.upper(), kind.upper()].append(record)
    return groups


def one(groups, sitting, option, kind):
    choices = groups[sitting, option, kind]
    return choices[0] if len(choices) == 1 else None


def open_verified(record, fetched):
    local = fetched.get(record['publisher_sha1'], {})
    if 'local_path' not in local:
        raise ValueError(f"{record['file_name']}: public file has not been checksum-verified")
    content = Path(local['local_path']).read_bytes()
    sha256 = hashlib.sha256(content).hexdigest()
    if (len(content) != record['bytes'] or hashlib.sha1(content).hexdigest() != record['publisher_sha1']
            or sha256 != local.get('sha256')):
        raise ValueError(f"{record['file_name']}: source bytes changed")
    return fitz.open(stream=content, filetype='pdf'), {**record, 'sha256': sha256}


def check_identity(doc, source, sitting, option, kind):
    year = '20' + sitting[-2:]
    cover = ' '.join(doc[0].get_text().split())
    section = option[1] + (r'\s*/\s*' + option[2] if len(option) == 3 else '')
    published = 'June' if sitting.startswith('JUN') else 'November'
    printed = (
        re.search(rf'\b(?:May|June|November)\s+{year}\b', cover, re.I)
        or re.search(rf'(?:IB/M/|[*])(?:Jun|Nov){sitting[-2:]}', cover, re.I)
    )
    cover_has_date = re.search(r'\b(?:May|June|November)\s+20\d{2}\b|IB/M/(?:Jun|Nov)\d{2}', cover, re.I)
    if not (re.search(r'\bGCSE\b.*\bHISTORY\b', cover, re.I)
            and re.search(rf'\bPaper\s*{option[0]}\s*Section\s*{section}\b', cover, re.I)
            and re.search(rf'\b8145\s*/\s*{option[0]}{section}\b', cover, re.I)
            and re.search(rf'\b{published}\s+{year}\b', source['title'], re.I)
            and (printed or not cover_has_date)):
        raise ValueError(f'{kind} cover or catalogue does not establish {sitting} 8145/{option}')
    if kind == 'MS' and not re.search(r'\bMark scheme\b', cover, re.I):
        raise ValueError('Scheme cover lacks a mark-scheme heading')


def page_body(doc):
    return [row for row in rows(doc) if not FOOTER.fullmatch(row.text) or
            (row.box.x0 < 100 and re.fullmatch(r'[0-8]', row.text)) or
            (row.box.x0 > 470 and re.fullmatch(r'\d{1,2}', row.text))]


def numeric_heads(body):
    found = []
    for row in body:
        if row.box.x0 > 97:
            continue
        if row.text.strip() == '0':
            digit = next((d for d in body if d.page == row.page and
                          abs(d.box.y0 - row.box.y0) < 2 and row.box.x1 - 2 <= d.box.x0 <= row.box.x1 + 22 and
                          re.fullmatch('[1-8]', d.text)), None)
            if digit:
                found.append((int(digit.text), row))
        elif match := re.match(r'^0\s*([1-8])(?:\s+|$)', row.text):
            found.append((int(match[1]), row))
    return found


def between(body, start, end):
    return [row for row in body if start <= row.position < end]


def start_at(row):
    return row.page, row.box.y0 - 4


def clean_prompt(scoped, start):
    parts = []
    for row in scoped:
        text = row.text
        if row is start:
            text = re.sub(r'^0\s*[1-8]?\s*', '', text)
        if row.page == start.page and row.box.x0 < 108 and re.fullmatch('[1-8]', text):
            continue
        if re.match(r'^(?:Target\s*:?$|AO[1-4]\s*:)', text, re.I):
            break
        text = MARK.sub('', text).strip()
        if text:
            parts.append(text)
    return ' '.join(parts)


def source_boxes(doc, scoped):
    regions = []
    for index in sorted({row.page for row in scoped}):
        page = doc[index]
        boxes = [row.box for row in scoped if row.page == index]
        clip = fitz.Rect(min(box.x0 for box in boxes) - 3, min(box.y0 for box in boxes) - 2,
                         max(box.x1 for box in boxes) + 4, max(box.y1 for box in boxes) + 2) & page.rect
        if any((clip & fitz.Rect(i['bbox'])).get_area() > 10
                                      for i in page.get_image_info()):
            raise ValueError(f'Unexpected image intersects the source crop on page {index + 1}')
        regions.append({'page': index + 1, 'bbox': [clip.x0/page.rect.width, clip.y0/page.rect.height,
                                                   clip.x1/page.rect.width, clip.y1/page.rect.height]})
    return regions


def question_rows(doc, count):
    body = page_body(doc)
    heads = numeric_heads(body)
    if [number for number, _ in heads] != list(range(1, count + 1)):
        raise ValueError(f'Expected {count} printed Q labels, found {[n for n, _ in heads]}')
    output = []
    for index, (number, head) in enumerate(heads):
        end = start_at(heads[index + 1][1]) if index + 1 < len(heads) else (len(doc), 0)
        block = between(body, start_at(head), end)
        boundary = next((row.position for row in block if STOP.search(row.text)), end)
        block = [row for row in block if row.position < boundary]
        marks = [(row, bool(match[1]), int(match[2])) for row in block for match in MARK.finditer(row.text)]
        if not marks or len(marks) > 2 or (len(marks) == 2 and not marks[1][1]) or marks[0][1]:
            raise ValueError(f'Q{number:02} printed mark and SPaG labels are ambiguous')
        prompt_rows = [row for row in block if row.position <= marks[0][0].position]
        render_rows = [row for row in block if row.position <= marks[-1][0].position]
        output.append((clean_prompt(prompt_rows, head), marks[0][2], sum(value for _, spag, value in marks if spag), render_rows))
    return output


def scheme_rows(doc, count, *, omitted_tariff=False):
    body = page_body(doc)
    heads = numeric_heads(body)
    if [number for number, _ in heads] != list(range(1, count + 1)):
        raise ValueError(f'Expected {count} scheme Q labels, found {[n for n, _ in heads]}')
    output = []
    for index, (number, head) in enumerate(heads):
        end = start_at(heads[index + 1][1]) if index + 1 < len(heads) else (len(doc), 0)
        block = between(body, start_at(head), end)
        boundary = next((row.position for row in block if STOP.search(row.text) or
                         re.match(r'^(?:Copyright|©|Further copies|Question\s+0?[1-6]\s+requires students)', row.text, re.I)), end)
        block = [row for row in block if row.position < boundary]
        marks = [(row, bool(match[1]), int(match[2])) for row in block for match in MARK.finditer(row.text)]
        marks_column = [row for row in block if row.box.x0 > 470]
        caps = []
        for i, row in enumerate(marks_column):
            value = row.text
            if value.endswith(('–', '—', '-')) and i + 1 < len(marks_column):
                following = marks_column[i + 1]
                if row.page == following.page and 0 < following.box.y0 - row.box.y0 < 18:
                    value += following.text
            if match := re.fullmatch(r'(\d{1,2})\s*[–—-]\s*(\d{1,2})', value):
                caps.append(int(match[2]))
        if not marks and omitted_tariff and number == 3 and max(caps, default=0) == 8:
            base, spag = 8, 0
        elif not marks or len(marks) > 2 or (len(marks) == 2 and not marks[1][1]) or marks[0][1]:
            raise ValueError(f'Q{number:02} scheme mark and SPaG labels are ambiguous')
        else:
            base = marks[0][2]
            spag = sum(value for _, is_spag, value in marks if is_spag)
        prompt_end = next((row.position for row in block if re.match(
            r'^(?:The indicative content|Target\s*:?$|AO[1-4]\s*:)', row.text, re.I)), end)
        if marks:
            prompt_end = min(prompt_end, marks[0][0].position)
        prompt_rows = [row for row in block if row.position < prompt_end]
        text = ' '.join(row.text for row in block)
        rubric = bool(re.search(r'\b(?:Level\s+[1-4]|L[1-4])\b', text, re.I))
        performance_column = ' '.join(row.text for row in block if row.box.x0 < 110)
        if not rubric or (caps and max(caps) != base) or (spag and not all(
                re.search(rf'\b{band}\s+performance\b', performance_column, re.I)
                for band in ('High', 'Intermediate', 'Threshold'))):
            raise ValueError(f'Q{number:02} scheme is missing a matching levels or SPaG rubric')
        output.append((clean_prompt(prompt_rows, head), base, spag, block))
    return output


def scope_id(option):
    return f'AQA_HIST_8145_{option}'


def topic_reviews():
    base = Path(__file__).parent
    taxonomy = json.loads((base / 'content-parts.json').read_text())
    with (base / 'topic-review.tsv').open(newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    reviews = {row['question_id']: row for row in rows}
    if len(reviews) != len(rows) or set(taxonomy['options']) != set(OPTIONS):
        raise RuntimeError('Topic review has duplicate IDs or missing options')
    return taxonomy, reviews


def apply_topic_review(question, taxonomy, reviews):
    question_id = question['question_id']
    option = question['option']
    provenance = question['provenance']
    source = [question_id, question['preview_text'], question['marks'],
              provenance['question_source_sha256'], provenance['scheme_source_sha256']]
    fingerprint = hashlib.sha256(json.dumps(source, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    review = reviews.get(question_id)
    if not review or fingerprint != review['source_fingerprint']:
        raise RuntimeError(f'{question_id}: missing or stale content-topic review')
    parts = [int(part) for part in review['parts'].split('+')]
    if parts != sorted(set(parts)) or any(part < 1 or part > len(taxonomy['options'][option]) for part in parts):
        raise RuntimeError(f'{question_id}: content topics are not in the reviewed option')
    question['primary_spec_points'] = [f'{scope_id(option)}_PART_{part}' for part in parts]
    provenance.update(reviewer_type='model', topic_review_status='reviewed', topic_review_fingerprint=fingerprint,
                      tag_scope='official content parts',
                      assessment_skill=SKILLS[option[:2]][int(question['question_number']) - 1])


def report_pages(doc, option, *, option_specific):
    scope = option if option_specific else None
    found = {}
    pattern = re.compile(r'^(?:Paper\s+)?(?:(?:([12][AB])\s*/\s*([A-E]))|([12]?[AB][A-E]))[:\s]+(.+)', re.I)
    aliases = {
        '1AA': 'America, 1840–1895: Expansion and Democracy',
        '1BE': 'Conflict and tension in the Gulf and Afghanistant, 1990–2009',
        '2AC': 'Migration Empires and People',
        '2BA': 'Norman England, 1066–c.1100',
    }
    def normal_title(value):
        return normal(re.sub(r'\bthe\b', '', value, flags=re.I))

    for row in rows(doc):
        if row.box.x0 > 105:
            continue
        font = row.font.casefold()
        # Older reports print each exact option code as a separate heading.
        code = re.fullmatch(r'8145\s*/\s*([12][AB])\s*/\s*([A-E])', row.text, re.I)
        if code and 'bold' in font:
            scope = (code[1] + code[2]).upper()
        heading = pattern.match(row.text)
        if heading and ('bold' in font or 'medium' in font):
            candidate = (heading[1] + heading[2]) if heading[1] else heading[3]
            if len(candidate) == 2:
                candidate = option[0] + candidate
            candidate = candidate.upper()
            printed_title = normal_title(heading[4])
            titles = [normal_title(value) for value in (OPTIONS.get(candidate, ''), aliases.get(candidate, ''))]
            if len(printed_title) >= 14 and any(title.startswith(printed_title) for title in titles):
                scope = candidate
            elif scope != candidate:
                scope = None
        if scope != option:
            continue
        question = re.fullmatch(r'Question\s+0?([1-6])[.:]?', row.text, re.I)
        if question:
            number = int(question[1])
            found.setdefault(number, row.page + 1)
    return found


def add_pack(sitting, option, pair, fetched, repo, taxonomy, reviews, *, write):
    title = OPTIONS[option]
    group = option[:2]
    by_question = []
    excluded = []
    assets = {}
    year = int('20' + sitting[-2:])
    month = 'June' if sitting.startswith('JUN') else 'November'
    paper_id = f'AQA_8145_{year}_{month.upper()}_{option}'
    prefix = f'assets/{SLUG}/{paper_id}/'
    with ExitStack() as stack:
        qp, qp_source = open_verified(pair['question_paper'], fetched)
        stack.enter_context(qp)
        ms, ms_source = open_verified(pair['mark_scheme'], fetched)
        stack.enter_context(ms)
        check_identity(qp, qp_source, sitting, option, 'QP')
        check_identity(ms, ms_source, sitting, option, 'MS')
        expected = printed_marks(sitting, group)
        questions = question_rows(qp, len(expected))
        schemes = scheme_rows(ms, len(expected), omitted_tariff=option == '2AB' and sitting in ('JUN23', 'JUN24'))
        tariff = [base + spag for _, base, spag, _ in questions]
        if tariff != expected or [base + spag for _, base, spag, _ in schemes] != expected:
            raise ValueError(f'Unexpected option tariffs QP {tariff}; verify adaptation before import')
        evidence = {'question_source_url': qp_source['url'], 'scheme_source_url': ms_source['url'],
                    'question_source_sha256': qp_source['sha256'], 'scheme_source_sha256': ms_source['sha256']}
        for number, (question, scheme) in enumerate(zip(questions, schemes, strict=True), 1):
            prompt, base, spag, question_lines = question
            scheme_prompt, scheme_base, scheme_spag, scheme_lines = scheme
            label = f'{number:02}'
            if number in DEPENDENT[group]:
                excluded.append({'question_number': label, 'marks': base + spag,
                                 'reason': 'Requires the official source or interpretation; outside extracts are link-only.'})
                continue
            if (base, spag) != (scheme_base, scheme_spag) or len(normal(prompt)) < 18 or normal(prompt) != normal(scheme_prompt):
                excluded.append({'question_number': label, 'marks': base + spag,
                                 'reason': 'Printed question wording or separate SPaG tariff did not match exactly.'})
                continue
            scheme_text = ' '.join(row.text for row in scheme_lines)
            if SOURCE_REFERENCE.search(prompt) or STEM_CREDIT.search(prompt + ' ' + scheme_text):
                excluded.append({'question_number': label, 'marks': base + spag,
                                 'reason': 'Possible separate source or acknowledgement requires visual review.'})
                continue
            try:
                q_regions, ms_regions = source_boxes(qp, question_lines), source_boxes(ms, scheme_lines)
            except ValueError as exc:
                excluded.append({'question_number': label, 'marks': base + spag, 'reason': str(exc)})
                continue
            qname, sname = f'Q{label}_prompt.webp', f'Q{label}_scheme.webp'
            if write:
                assets[qname] = render(qp, q_regions, scale=1.65)
                assets[sname] = render(ms, ms_regions, scale=1.45)
            parent = f'{paper_id}_Q{label}'
            by_question.append({
                'question_id': parent + '_U01', 'parent_question_id': parent, 'paper_id': paper_id,
                'subject_id': SUBJECT, 'qualifications': ['8145'], 'source_type': 'real_past_paper',
                'is_sample': False, 'board': 'AQA', 'level': 'GCSE', 'subject': 'History',
                'subject_category': 'Humanities (Essay)', 'spec_code': '8145', 'qualification_code': '8145',
                'component': option, 'module_id': option, 'option': option, 'year': year, 'series': month,
                'question_number': label, 'marks': base + spag, 'section': f'Section {option[1]}',
                'estimated_minutes': max(5, round(60 * (base + spag) / sum(tariff))),
                'difficulty': 'hard' if base >= 12 else 'medium', 'include_in_custom_pool': True,
                'crossover_spec_points': [],
                'preview_text': prompt, 'scheme_scope': 'full_question', 'scheme_question_number': label,
                'context': {'full_question_pdf_url': f"{qp_source['url']}#page={q_regions[0]['page']}"},
                'content': {'question_image_url': prefix + qname, 'mark_scheme_image_url': prefix + sname},
                'scheme_pdf_pages': {'grid': ms_regions[0]['page'], 'end': ms_regions[-1]['page']},
                'provenance': {**evidence, 'base_marks': base, 'spag_marks': spag,
                               'source_regions': q_regions, 'scheme_regions': ms_regions,
                               'assessment_identity_status': 'publisher_verified',
                               'review_status': 'automated_source_checks'},
            })
            apply_topic_review(by_question[-1], taxonomy, reviews)
    if not by_question:
        return {'paper_id': paper_id, 'status': 'held', 'total_marks': sum(tariff), 'available_marks': 0,
                'excluded_questions': excluded, 'reason': 'No self-contained questions matched the exact scheme and tariff'}
    if len(by_question) + len(excluded) != len(tariff):
        raise ValueError('Question coverage does not account for every printed label')
    paper = {
        'paper_id': paper_id, 'subject_id': SUBJECT, 'board': 'AQA', 'level': 'GCSE', 'subject': 'History',
        'spec_code': '8145', 'qualification_code': '8145', 'paper_type': 'real_past_paper', 'paper_code': option,
        'official_paper_code': f'8145/{option[:2]}/{option[2]}', 'module_ids': [option],
        'year': year, 'series': month, 'title': f'{month} {year} · {option} {title}',
        'total_marks': sum(tariff), 'duration_minutes': 60,
        'full_paper_pdf_url': qp_source['url'], 'full_mark_scheme_pdf_url': ms_source['url'],
        'official_source_url': qp_source['url'],
        'question_ids': [q['question_id'] for q in by_question],
        'coverage_status': 'partial', 'available_marks': sum(q['marks'] for q in by_question),
        'excluded_questions': excluded, 'practice_coverage_note': 'Selected questions from the option booklet.',
    }
    if insert := pair.get('insert'):
        paper['resource_booklet_pdf_url'] = insert['url']
    report_entry = None
    if report := pair.get('examiner_report'):
        paper['examiner_report_url'] = report['url']
        try:
            doc, report_source = open_verified(report, fetched)
            with doc:
                header = normal(doc[0].get_text())
                if '8145' not in header or str(year) not in header or not any(marker in header for marker in (f'paper{option[0]}section{option[1].lower()}', '8145' + option[:2].lower())):
                    raise ValueError('Report qualification, year or section could not be verified')
                is_exact_report = bool(re.search(rf'\b8145/{option[:2]}/{option[2]}(?:\s|$)', doc[0].get_text(), re.I))
                pages = report_pages(doc, option, option_specific=is_exact_report)
                sections = [{'id': f'q-{n:02}', 'heading': f'Question {n:02}',
                             'targets': [{'q': str(n), 'option': option}], 'pages': [pages[n]], 'paras': []}
                            for q in by_question if (n := int(q['question_number'])) in pages]
                report_entry = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                                'subject_id': SUBJECT, 'source_url': report_source['url'],
                                'source_sha256': report_source['sha256'], 'source_pages': len(doc),
                                'review_status': 'unreviewed', 'coverage_status': 'page_only' if sections else 'pdf_only',
                                'general': {'pages': [], 'paras': []}, 'sections': sections}
        except ValueError:
            pass  # Keep the public paper-level link if option headings cannot be confirmed.
    if write:
        write_pack(SLUG, paper, by_question, assets, repo=repo)
        if report_entry:
            write_json(repo / 'data/imports' / SLUG / 'reports' / f'{paper_id}.json', report_entry)
    return {'paper_id': paper_id, 'status': 'partial', 'total_marks': sum(tariff),
            'available_marks': paper['available_marks'], 'questions': paper['question_ids'],
            'excluded_questions': excluded, 'question_report_links': len((report_entry or {}).get('sections', [])),
            'paper_report_url': paper.get('examiner_report_url'), 'report_indexed': bool(report_entry)}


def registry():
    option_groups = [{'label': label, 'modules': [option for option in OPTIONS if option.startswith(group)]}
                     for group, label in GROUPS.items()]
    modules = [{'id': option, 'title': title, 'papers': {'8145': [option]},
                'sections': {'8145': scope_id(option)}} for option, title in OPTIONS.items()]
    routes = [{'code': '+'.join(route), 'label': ' + '.join(route), 'modules': list(route)}
              for route in product(*(group['modules'] for group in option_groups))]
    return {'subject_id': SUBJECT, 'level': 'GCSE', 'subject': 'History', 'board': 'AQA', 'spec_code': '8145',
            'spec_notes': 'One period, wider world depth, thematic and British depth study. Selected questions.',
            'subject_category': 'Humanities (Essay)', 'sp_prefix': 'AQA_HIST_8145', 'id_stem': 'AQA_8145',
            'official_url': CATALOGUE, 'category_group': 'humanities', 'grade_scheme': 'gcse',
            'practice_modes': ['picker', 'timed_test'], 'has_written_exam': True, 'extra_hard': False,
            'has_catalogue': True, 'qualifications': [{'code': '8145', 'label': 'GCSE'}],
            'module_routes': {'source': SPEC + '/specification-at-a-glance',
                              'rules': 'Choose one option in each of the four sections.',
                              'option_groups': option_groups, 'modules': modules, 'routes': {'8145': routes}}}


def spec_tree(taxonomy):
    sections = []
    for option, title in OPTIONS.items():
        source = taxonomy['sources'][option[0]]['url']
        topic = {'id': scope_id(option) + '_CONTENT', 'code': option, 'title': 'Specification topics', 'points': [
            {'id': f'{scope_id(option)}_PART_{part}', 'code': f'{option}.{part}', 'title': name,
             'official_reference': {'url': source, 'qualifications': ['8145']}, 'qualifications': ['8145']}
            for part, name in enumerate(taxonomy['options'][option], 1)
        ]}
        sections.append({'id': scope_id(option), 'code': option, 'title': title, 'topics': [topic]})
    return {'subject_id': SUBJECT, 'spec_code': '8145', 'title': 'AQA GCSE History',
            'source_url': SPEC, 'source_documents': list(taxonomy['sources'].values()), 'sections': sections}


def linked_paper(item):
    sitting, option = item['sitting'], item['option']
    qp, ms = item['question_paper'], item['mark_scheme']
    if not qp or not ms:
        return None
    month = 'June' if sitting.startswith('JUN') else 'November'
    year = int('20' + sitting[-2:])
    paper = {
        'paper_id': f'AQA_8145_{year}_{month.upper()}_{option}', 'subject_id': SUBJECT,
        'board': 'AQA', 'level': 'GCSE', 'subject': 'History', 'spec_code': '8145',
        'qualification_code': '8145', 'paper_type': 'real_past_paper', 'paper_code': option,
        'official_paper_code': f'8145/{option[:2]}/{option[2]}', 'module_ids': [option],
        'year': year, 'series': month, 'title': f'{month} {year} · {option} {OPTIONS[option]}',
        'total_marks': sum(printed_marks(sitting, option[:2])), 'duration_minutes': 60,
        'question_ids': [], 'resources_only': True, 'catalogue_verified': True,
        'official_source_url': qp['url'], 'full_paper_pdf_url': qp['url'],
        'full_mark_scheme_pdf_url': ms['url'], 'assessment_note': 'Use the official AQA PDFs to practise on paper.',
    }
    for key, field in [('insert', 'resource_booklet_pdf_url'), ('examiner_report', 'examiner_report_url')]:
        if item[key]:
            paper[field] = item[key]['url']
    return paper


def printed_marks(sitting, group):
    # AQA's publicly listed November 2021 and June 2022 2A covers and paired schemes
    # show a 16-mark essay with no additional SPaG tariff.
    return [8, 8, 8, 16] if group == '2A' and sitting in ('NOV21', 'JUN22') else MARKS[group]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--sitting', action='append', choices=sorted(REAL_SERIES))
    parser.add_argument('--option', action='append', choices=list(OPTIONS))
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    groups = records_for(manifest['records'])
    fetched = {record['publisher_sha1']: record for record in manifest['fetched']}
    taxonomy, reviews = topic_reviews()
    inventory, coverage = [], []
    for sitting in sorted(REAL_SERIES, key=lambda name: (name[-2:], name)):
        for option in OPTIONS:
            qp = one(groups, sitting, option, 'QP')
            ms = one(groups, sitting, option, 'MS')
            general_qp = one(groups, sitting, option[:2], 'QP')
            linked_from_section = False
            if not qp and ms and general_qp:
                try:
                    doc, source = open_verified(general_qp, fetched)
                    with doc:
                        check_identity(doc, source, sitting, option, 'QP')
                    qp = general_qp
                    linked_from_section = True
                except ValueError:
                    pass  # The section-level link does not establish this option.
            insert = one(groups, sitting, option, 'INS')
            report = one(groups, sitting, option, 'WRE') or one(groups, sitting, option[:2], 'WRE')
            pair = {'question_paper': qp, 'mark_scheme': ms, 'insert': insert, 'examiner_report': report}
            inventory.append({'sitting': sitting, 'option': option, **pair, 'section_question_paper': general_qp, 'confirmed_by_printed_option': linked_from_section})
            item = {'sitting': sitting, 'option': option}
            if not qp or not ms:
                reason = 'No unique exact option QP and mark scheme. Any section-wide paper is link-only.'
            elif ((args.sitting and sitting not in args.sitting) or (args.option and option not in args.option)):
                reason = 'Outside this checked release slice.'
            else:
                try:
                    coverage.append({**item, **add_pack(sitting, option, pair, fetched, args.repo, taxonomy, reviews, write=args.write)})
                    continue
                except ValueError as exc:
                    reason = str(exc)
            coverage.append({**item, 'status': 'held', 'reason': reason})
    if args.write:
        location = args.repo / 'data/imports' / SLUG
        write_json(location / 'source-inventory.json', {'official_catalogue': CATALOGUE, 'series': inventory})
        write_json(location / 'coverage.json', {'spec_code': '8145', 'options': OPTIONS, 'series': coverage})
        write_json(location / 'subject-registry-fragment.json', registry())
        write_json(location / 'pack-index-fragment.json', [
            {'file': f"{SLUG}/{item['paper_id']}.json", 'subject_id': SUBJECT}
            for item in coverage if item['status'] == 'partial'])
        write_json(location / 'report-index-fragment.json', {
            item['paper_id']: {'file': f"{SLUG}/{item['paper_id']}.json", 'source_url': item['paper_report_url']}
            for item in coverage if item.get('report_indexed')})
        write_json(args.repo / 'data/specs' / f'{SUBJECT}.json', spec_tree(taxonomy))
        write_json(args.repo / 'data/questions' / f'{SUBJECT}.json', [])
        linked = [linked_paper(item) for item, result in zip(inventory, coverage, strict=True)
                  if result['status'] == 'held']
        write_json(args.repo / 'data/papers' / f'{SUBJECT}.json', [paper for paper in linked if paper])

    print(json.dumps(coverage, indent=2))


if __name__ == '__main__':
    main()

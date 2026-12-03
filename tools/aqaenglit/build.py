#!/usr/bin/env python3
"""Build 7712 and 7717 packs from the public AQA assessment manifests.

Use tools/boards/aqa/discover.py first, then run this script with its --sources
directory. Raw PDFs stay in the source cache. Global indexes are integration
inputs, so this writes fragments and does not modify shared registries.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/physics'))
from render import SourceRenderer
sys.path.insert(0, str(ROOT / 'tools/boards'))
from common.packs import write_json, write_pack

COMPONENTS = {
    '7712': {'1': ('Love through the ages', 180, '3.1'),
             '2A': ('WW1 and its aftermath', 150, '3.2.1'),
             '2B': ('Modern times: literature from 1945 to the present day', 150, '3.2.1')},
    '7717': {'1A': ('Aspects of tragedy', 150, '3.1.1'),
             '1B': ('Aspects of comedy', 150, '3.1.2'),
             '2A': ('Elements of crime writing', 180, '3.2.1'),
             '2B': ('Elements of political and social protest writing', 180, '3.2.2')},
}
NAMED_TEXTS = {
    ('7712', '1'): ('Othello', 'The Taming of the Shrew', 'Measure for Measure', 'The Winter’s Tale'),
    ('7712', '2A'): ('Up the Line to Death', 'Scars Upon My Heart', 'Oh! What a Lovely War',
                     'Journey’s End', 'Regeneration', 'Birdsong'),
    ('7712', '2B'): ('Feminine Gospels', 'Skirrid Hill', 'A Streetcar Named Desire', 'Top Girls',
                     'Waterland', 'The Handmaid’s Tale'),
    ('7717', '1A'): ('Othello', 'King Lear'),
    ('7717', '1B'): ('The Taming of the Shrew', 'Twelfth Night'),
    ('7717', '2A'): ('Selected Poems – Crabbe, Browning and Wilde', 'The Rime of the Ancient Mariner',
                     'Atonement', 'When Will There Be Good News?', 'Oliver Twist',
                     'The Murder of Roger Ackroyd', 'Brighton Rock', 'Hamlet'),
    ('7717', '2B'): ('Songs of Innocence and of Experience', 'Selected Poems – Tony Harrison',
                     'The Kite Runner', 'Harvest', 'Hard Times', 'Henry IV Part I',
                     'A Doll’s House', 'The Handmaid’s Tale'),
}
NEW_TEXTS = {
    '7712': {'1': 'The Island of Missing Trees', '2A': 'Wake', '2B': 'Mr Loverman'},
    '7717': {'2A': 'Kala', '2B': 'Brotherless Night'},
}
SUBJECT_TYPE = 'Humanities (Essay)'
BASE = 'https://www.aqa.org.uk/subjects/english/a-level/english-'
TARIFF = re.compile(r'\[\s*25\s+marks?\s*\]$', re.I)
OMISSION = re.compile(r'not reproduced|cannot be reproduced|(?:has been|have been) removed|not available to download|copyright restrictions', re.I)
REPORT_HEAD = re.compile(r'^Questions?\s+0?(\d+)(?:\s*(?:,|and|/|&|–|-)\s*0?(\d+))?[.:]?$', re.I)
REPORT_PROSE = re.compile(r'^Question\s+0?(\d+)\s+(?:asked|was|on|about|focused|invited|required|proved|had|attracted|elicited|again|is|considered|explored|encouraged)\b', re.I)


def write(path, document):
    write_json(path, document)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def subject_id(code):
    return f'AQA_ALEVEL_ENGLIT_{code}'


def mode(code, component, number):
    if (code, component) == ('7712', '1'):
        if number < 5:
            return 'A', 'Shakespeare'
        return ('B', 'Unseen poetry') if number == 5 else ('C', 'Comparing texts')
    if code == '7712':
        variant = (number - 1) % 6
        if variant == 4:
            return 'B', 'Unseen prose'
        return ('B', 'Contextual comparison') if variant == 5 else ('A', 'Set-text essay')
    if component.startswith('1'):
        if number <= 2:
            return 'A', 'Shakespeare passage'
        return ('B', 'Shakespeare essay') if number <= 6 else ('C', 'Comparing texts')
    if number == 1:
        return 'A', 'Unseen passage'
    return ('B', 'Set-text essay') if number <= 9 else ('C', 'Comparing texts')


def source_rows(page):
    """Group PDF spans on their printed baseline, including separate number boxes."""
    rows = []
    words = sorted(page.get_text('words'), key=lambda word: (word[1], word[0]))
    for word in words:
        x0, y0, x1, y1, value = word[:5]
        if rows and abs(rows[-1][0] - y0) <= 3:
            rows[-1][2].append((x0, x1, y1, value))
        else:
            rows.append((y0, x0, [(x0, x1, y1, value)]))
    return [(y, min(w[0] for w in row), max(w[2] for w in row), ' '.join(w[3] for w in sorted(row)), sorted(row))
            for y, _, row in rows]


def question_marker(row):
    y, x, bottom, text, words = row
    if not 40 <= x <= 64 or not 55 <= y <= 766:
        return None
    if len(words) < 2 or not (len(words[0][3]) == len(words[1][3]) == 1):
        return None
    if not all(w[3] in '0123456789' for w in words[:2]) or not 14 <= words[1][0] - x <= 27:
        return None
    return int(words[0][3] + words[1][3])


def qp_questions(document):
    pages = [source_rows(page) for page in document]
    questions = {}
    for p, rows in enumerate(pages[1:], 2):
        starts = [(i, number) for i, row in enumerate(rows) if (number := question_marker(row)) is not None]
        for (i, number), (stop, _) in itertools.pairwise([*starts, (len(rows), None)]):
            lower = next((j for j in range(i, stop) if TARIFF.search(rows[j][3])), None)
            if lower is None or number in questions:
                raise ValueError(f'Question {number}: missing tariff or duplicate question on page {p}')
            text_rows = rows[i:lower + 1]
            after_number = TARIFF.sub('', text_rows[0][3]).split(' ', 2)[2:]
            last_text = TARIFF.sub('', text_rows[-1][3]).strip() if lower > i else ''
            prompt = ' '.join(after_number + [row[3] for row in text_rows[1:-1]] + ([last_text] if last_text else []))
            prompt_top = rows[i][0]
            if not prompt and i > 0 and rows[i][0] - rows[i - 1][0] <= 6 and rows[i - 1][1] >= 90:
                prompt = rows[i - 1][3]
                prompt_top = rows[i - 1][0]
            if not prompt:
                raise ValueError(f'Question {number}: missing prompt')
            questions[number] = {'page': p, 'start': prompt_top, 'end': rows[lower][2],
                                 'text': prompt, 'following': rows[lower + 1:stop]}
    if list(questions) != list(range(1, len(questions) + 1)):
        raise ValueError(f'Misaligned question labels: {list(questions)}')
    return questions, pages


def scheme_questions(document):
    starts = {}
    grid_starts = []
    grid_ends = []
    for page_no, page in enumerate(document, 1):
        rows = source_rows(page)
        text = page.get_text()
        # The full grid uses an AO column. The early examiner guidance also
        # contains a short Band 1–5 glossary but no 'Typical features' table.
        if re.search(r'Band\s+5\b', text, re.I) and re.search(r'Typical features|How to arrive at mark', text, re.I):
            grid_starts.append(page_no)
        if re.search(r'^Band\s+1\s*$', text, re.I | re.M) and 'largely irrelevant' in text.casefold():
            grid_ends.append(page_no)
        headers = []
        for row in rows:
            named = re.fullmatch(r'Questions?\s+(\d+(?:\s*(?:,?\s+and\s+|,\s*)\d+)*)', row[3], re.I)
            marker = question_marker(row)
            if named:
                numbers = [int(value) for value in re.findall(r'\d+', named[1])]
            elif marker is not None:
                numbers = [marker]
            else:
                continue
            headers.append((numbers, row[0]))
        for index, (numbers, y) in enumerate(headers):
            next_y = headers[index + 1][1] if index + 1 < len(headers) else page.rect.height
            evidence = [row[3] for row in rows if y < row[0] < next_y]
            if not any(TARIFF.search(text) for text in evidence) and not (
                    len(numbers) > 1 and 'Possible content:' in evidence):
                continue
            starts.setdefault(tuple(numbers), []).append((page_no, y))
    if not starts:
        raise ValueError('Could not identify the indicative question boundaries')
    first = min(page for locations in starts.values() for page, _ in locations)
    grid_start = next((page for page in grid_starts if page < first), None)
    grid_end = max((page for page in grid_ends if grid_start and grid_start <= page < first), default=None)
    if not grid_start or not grid_end:
        raise ValueError(f'Could not identify the complete assessment grid before page {first} ({grid_starts}, {grid_ends})')
    # Each question must have an explicit anchor. If a second question starts on
    # the same page the end stays there and the PDF is labelled with both limits.
    output = {}
    boundaries = sorted({location for locations in starts.values() for location in locations})
    bounds = dict(itertools.pairwise([*boundaries, (len(document) + 1, 0)]))
    for numbers, locations in starts.items():
        if len(locations) not in {1, len(numbers)}:
            raise ValueError(f'Ambiguous repeated scheme rows for questions {numbers}: {locations}')
        for number, (page, y) in zip(numbers, locations if len(locations) > 1 else locations * len(numbers)):
            following, following_y = bounds[page, y]
            end = following if page == following else following - 1
            output[number] = {'grid': grid_start, 'grid_end': grid_end, 'start': page,
                              'end': end, 'y': round(y, 1), 'shared_numbers': list(numbers),
                              'next_y': round(following_y, 1) if end == following else None}
    return output


def report_pages(document):
    anchors = {}
    for page_no, page in enumerate(document, 1):
        if page_no < 3:
            continue
        for row in source_rows(page):
            text = row[3].strip()
            if match := REPORT_HEAD.fullmatch(text):
                is_pair = match[2] is not None
                for number in set(int(n) for n in match.groups() if n):
                    anchors.setdefault(number, (page_no, 'shared' if is_pair else 'question'))
            elif match := REPORT_PROSE.match(text):
                anchors.setdefault(int(match[1]), (page_no, 'question'))
    return anchors


def groups(code, component, questions):
    def section(letter):
        return [q['question_id'] for q in questions if q['section'] == f'Section {letter}']

    if code == '7712' and component.startswith('2'):
        ids = {int(q['question_number']): q['question_id'] for q in questions}
        return [[[ids[n], ids[base + 5], ids[base + 6]]
                 for base in (0, 6, 12) for n in range(base + 1, base + 5)]]
    return [member for letter in ('A', 'B', 'C') if len(member := section(letter)) > 1]


def crop_region(document, page, top, end):
    rectangle = document[page - 1].rect
    return {'page': page, 'bbox': [40 / rectangle.width, (top - 3) / rectangle.height,
                                  (rectangle.width - 38) / rectangle.width, (end + 3) / rectangle.height]}


def grade_rows(folder):
    records = {}
    if not folder:
        return records
    for pdf in sorted(folder.glob('*.pdf')):
        year, series = pdf.stem.split('-')
        url = pdf.with_suffix('.url').read_text().strip()
        rendered = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], check=True, capture_output=True, text=True).stdout
        for page_number, page in enumerate(rendered.split('\f'), 1):
            for line in page.splitlines():
                match = re.search(r'\b(771[27]/[12][AB]?)\b.*?\b75((?:\s+\d+){6})\s*$', line)
                if not match:
                    continue
                key = (int(year), {'JUN': 'June', 'NOV': 'November'}[series], match[1])
                marks = list(map(int, match[2].split()))
                if not 0 < marks[-1] < marks[0] < 75 or key in records:
                    raise ValueError(f'Invalid or duplicate notional component raw boundary: {key}')
                records[key] = {'marks': marks, 'page': page_number, 'url': url}
    return records


def apply_boundary(paper, boundaries):
    if bound := boundaries.get((paper['year'], paper['series'], paper['paper_code'])):
        paper['grade_boundaries'] = [{'grade': grade, 'min_percentage': (mark * 100_000_000 // 75) / 1_000_000}
                                    for grade, mark in zip(('A*', 'A', 'B', 'C', 'D', 'E'), bound['marks'])]
        paper['grade_boundary_source'] = bound['url'] + f'#page={bound["page"]}'


def load_verified(source, record):
    filename = record['file_name']
    if not re.fullmatch(r'[a-zA-Z0-9 ./_-]+', filename) or Path(filename).name != filename:
        raise ValueError('Invalid source filename')
    for path in (source / record['publisher_sha1'] / filename, source / filename):
        if not path.is_file():
            continue
        raw = path.read_bytes()
        if not raw.startswith(b'%PDF-') or hashlib.sha1(raw).hexdigest() != record['publisher_sha1']:
            raise ValueError(f'Publisher checksum mismatch: {filename}')
        host = record.get('source_host', 'publisher')
        digest_field = 'archive_sha1' if host == 'public_archive' else 'publisher_sha1'
        return path, {key: record[key] for key in ('file_name', 'url', 'title', 'kind')} | {
            digest_field: record['publisher_sha1'], 'sha256': digest(raw), 'bytes': len(raw), 'source_host': host}
    raise ValueError(f'Public source download unavailable: {filename}')


def parse_sources(source):
    resources = json.loads((source / 'manifest.json').read_text())['records']
    archive = source / 'archive-manifest.json'
    if archive.is_file():
        resources += json.loads(archive.read_text())['records']
    groups = {}
    extras = []
    for record in resources:
        match = re.fullmatch(rf'AQA-{source.name}([12][AB]?)-(.+)\.PDF', record['file_name'], re.I)
        if not match:
            extras.append(record)
            continue
        component, suffix = match[1].upper(), match[2].upper()
        session = re.search(r'-(JUN|NOV)(\d{2})(?:-|$)', suffix)
        if session:
            year, series = 2000 + int(session[2]), {'JUN': 'June', 'NOV': 'November'}[session[1]]
        elif re.match(r'S(?:QP|MS)', suffix):
            year, series = None, 'Sample'
        else:
            extras.append(record)
            continue
        key = (component, year, series)
        kinds = groups.setdefault(key, {})
        kind = record['kind']
        if kind in kinds:
            if record.get('source_host') == 'public_archive':
                continue
            raise ValueError(f'Ambiguous catalogue record: {key} / {kind}')
        kinds[kind] = record
    return groups, extras


def choice_note(code, component):
    if code == '7712' and component == '1':
        return 'Answer one Shakespeare question, the compulsory unseen-poetry question and one comparison. Use one poetry and one prose text in Section C, with at least one pre-1900 text.'
    if code == '7712':
        return 'Choose one complete option: one set-text essay and both contextual-linking questions from the same option. Use three studied texts (poetry, drama and prose), with at least one written after 2000.'
    if component == '1A':
        return 'Answer one essay from each section. For Section C, use a drama and one further text from the printed list, at least one pre-1900.'
    if component == '1B':
        return 'Answer one essay from each section. For Section C, use two texts from the printed list, including a pre-1900 drama.'
    text_rule = ('Include pre-1900 poetry.' if component == '2A' else 'At least one text must be pre-1900.')
    return ('Answer the compulsory unseen passage and one question from each of Sections B and C. Use three different texts '
            'over Sections B and C: poetry, post-2000 prose and a further text. ' + text_rule)


def full_stimulus(code, component, number, pages, question, docs, insert):
    section, skill = mode(code, component, number)
    qp = docs['question_paper']['url']
    page = question['page']
    if skill == 'Unseen prose':
        if insert is None:
            appendix = next((i for i, rows in enumerate(pages, 1) if i >= 8 and
                             any(re.fullmatch(r'Insert(?: for.*)?', row[3], re.I) for row in rows)), None)
            if appendix is None:
                return None, 'Required unseen-prose insert is absent from the public source register.'
            passage_pages = [' '.join(row[3] for row in rows) for rows in pages[appendix - 1:]]
            url = qp + f'#page={appendix}'
        else:
            with fitz.open(insert) as document:
                passage_pages = [p.get_text() for p in list(document)[1:]]
            url = docs['insert']['url'] + '#page=2'
        if any(OMISSION.search(text) for text in passage_pages):
            return None, 'AQA removed the unseen prose from the published insert.'
        return {'kind': 'insert', 'url': url,
                'label': 'Open the official unseen-prose insert (unscored context)'}, None
    if skill in {'Shakespeare', 'Shakespeare passage', 'Unseen poetry', 'Unseen passage'}:
        following = [row[3] for row in question['following']]
        for continuation in pages[page:]:
            if any(question_marker(row) is not None or re.match(r'^Section [ABC](?:\b|:)', row[3]) for row in continuation):
                break
            following.extend(row[3] for row in continuation)
        if any(OMISSION.search(line) for line in following):
            return None, 'AQA removed some or all of the required extract from the published question paper.'
        if len(' '.join(following).split()) < 25:
            return None, 'Required extract could not be verified in this public edition.'
        label = {'Unseen poetry': 'both unseen poems', 'Unseen passage': 'the unseen passage'}.get(skill, 'the Shakespeare passage')
        return {'kind': 'other', 'url': qp + f'#page={page}',
                'label': f'Open {label} in the official paper (unscored context)'}, None
    return None, None


def build_paper(code, key, sources, catalogue, output, inspect=False, bounds=None):
    component, year, series = key
    title, minutes, spec_code = COMPONENTS[code][component]
    identity = f'{year}_{series.upper()}' if year else 'SAMPLE_01'
    pid = f'AQA_{code}_{identity}_{component.zfill(2)}'
    files, docs = {}, {}
    for kind, record in catalogue.items():
        files[kind], docs[kind] = load_verified(sources, record)
    qp, ms = docs['question_paper'], docs['mark_scheme']
    with fitz.open(files['question_paper']) as question_pdf, fitz.open(files['mark_scheme']) as scheme_pdf:
        if not re.search(r'(?:maximum mark|maximum total mark) for this paper is\s+75', question_pdf[0].get_text(), re.I):
            raise ValueError('Question paper cover does not confirm 75 marks')
        questions, pages = qp_questions(question_pdf)
        scopes = scheme_questions(scheme_pdf)
        dimensions = [page.rect.height for page in scheme_pdf]
        qregions = {number: crop_region(question_pdf, q['page'], q['start'], q['end'])
                    for number, q in questions.items()}
    if set(questions) != set(scopes):
        raise ValueError(f'Question and scheme numbers do not match: paper {list(questions)} scheme {list(scopes)}')
    expected = 7 if (code, component) == ('7712', '1') else 18 if code == '7712' else 8 if component.startswith('1') else 11
    if len(questions) != expected:
        raise ValueError(f'Found {len(questions)} assessment units, expected {expected}')
    report = {}
    report_length = 0
    if 'examiner_report' in files:
        with fitz.open(files['examiner_report']) as doc:
            report = report_pages(doc)
            report_length = len(doc)
    paper = {'paper_id': pid, 'subject_id': subject_id(code), 'board': 'AQA', 'level': 'A-Level',
             'qualification_code': code, 'spec_code': code, 'paper_code': f'{code}/{component}',
             'year': year, 'series': series, 'is_official_sample': year is None, 'paper_type': 'real_past_paper',
             'title': f'{series + " " + str(year) if year else "Official Sample Set 1"} Paper {component}: {title}',
             'duration_minutes': minutes, 'total_marks': 75, 'official_source_url': qp['url'],
             'full_paper_pdf_url': qp['url'], 'full_mark_scheme_pdf_url': ms['url'],
             'choice_note': choice_note(code, component)}
    if 'insert' in docs:
        paper['assessment_resources'] = [{'kind': 'insert', 'label': 'Official insert (unseen prose)', 'url': docs['insert']['url']}]
    if 'examiner_report' in docs:
        paper['examiner_report_url'] = docs['examiner_report']['url']
    rows = []
    regions = {}
    assets = {}
    grid_name = 'essay_bands.webp'
    report_index = None
    for number, candidate in questions.items():
        label = f'{number:02}'
        qid = pid + '_Q' + label
        section, skill = mode(code, component, number)
        record = {'question_id': qid, 'paper_id': pid, 'subject_id': subject_id(code),
                  'board': 'AQA', 'level': 'A-Level', 'qualification_code': code, 'spec_code': code,
                  'source_type': 'real_past_paper', 'is_official_sample': year is None, 'subject_category': SUBJECT_TYPE,
                  'year': year, 'series': series, 'question_number': label,
                  'section': f'Section {section}', 'marks': 25, 'extended_response': True,
                  'estimated_minutes': minutes // 3, 'include_in_custom_pool': True,
                  'difficulty': 'hard' if skill.startswith('Unseen') or 'compar' in skill.lower() else 'medium',
                  'primary_spec_points': [leaf(code, component, skill)], 'crossover_spec_points': [],
                  'scheme_scope': 'full_question', 'scheme_question_number': label}
        context = {'official_resources': [],
                   'full_question_pdf_url': qp['url'] + f'#page={candidate["page"]}',
                   'official_scheme_required': True}
        source, missing = full_stimulus(code, component, number, pages, candidate, docs, files.get('insert'))
        if source:
            context['official_resources'].append(source)
        if missing:
            context['shared_stem_html'] = f'<p>{missing}</p>'
            context['required_stimulus_unavailable'] = True
            record['include_in_custom_pool'] = False
        if code == '7712' and component.startswith('2') and section == 'B':
            origin = (number - 1) // 6 * 6 + 5
            context['official_resources'].append({'kind': 'other', 'url': qp['url'] + f'#page={questions[origin]["page"]}',
                                                  'label': 'Open the printed option rubric and introduction (unscored context)'})
        if code == '7717' and section == 'C':
            context['official_resources'].append({'kind': 'other', 'url': qp['url'] + f'#page={candidate["page"]}',
                                                  'label': 'Open the prescribed-text and comparison instructions (unscored context)'})
        if code == '7717' and component.startswith('2') and section in {'B', 'C'}:
            context['official_resources'].append({'kind': 'other', 'url': qp['url'] + f'#page={questions[2]["page"]}',
                                                  'label': 'Open the list of texts and eligibility rules (unscored context)'})
        if code == '7712' and component == '1' and section == 'C':
            context['shared_stem_html'] = '<p>Compare your studied poetry and prose. At least one studied text must be pre-1900.</p>'
        context['official_resources'] = list({r['url']: r for r in reversed(context['official_resources'])}.values())
        record['context'] = context
        scope = scopes[number]
        record['scheme_pdf_pages'] = {'grid': scope['grid'], 'indicative': scope['start'], 'end': scope['end']}
        record['scheme_source_note'] = (f'Use the AQA essay bands (0, 1–5, 6–10, 11–15, 16–20 and 21–25). '
                                        f'The grid spans PDF pages {scope["grid"]}–{scope["grid_end"]}.')
        record['preview_text'] = candidate['text'][:215].rstrip()
        filename = f'{qid}.webp'
        named_unit = skill in {'Shakespeare', 'Shakespeare essay', 'Shakespeare passage', 'Set-text essay'}
        official_work = work_title(code, component, candidate['text']) if named_unit else None
        if not official_work and code == '7712' and component.startswith('2') and named_unit:
            official_work = next((work for row in reversed(pages[candidate['page'] - 1])
                                  if row[0] < candidate['start'] and (work := work_title(code, component, row[3]))), None)
        if named_unit and not official_work:
            raise ValueError(f'Unresolved printed set-text heading in question {label}')
        if official_work:
            record['work'] = {'type': 'text', 'title': official_work, 'id': slug(official_work)}
            record['primary_spec_points'] = [leaf(code, component, 'Text ' + official_work)]
        region = qregions[number]
        assets[filename] = region
        record['content'] = {'question_image_url': f'assets/aqaenglit/{pid}/{filename}',
                             'mark_scheme_image_url': f'assets/aqaenglit/{pid}/{grid_name}'}
        if official_work and code == '7712' and component.startswith('2'):
            record['content']['question_html'] = f'<p><strong>{official_work}</strong></p>'
        record['provenance'] = {
            'question_source_sha256': qp['sha256'], 'question_source_url': qp['url'],
            'scheme_source_sha256': ms['sha256'], 'scheme_source_url': ms['url'],
            'source_regions': [region], 'scheme_pdf_scope': scope,
            'original_parts': [label], 'original_tariff_indices': [0],
            'difficulty_basis': ('Unseen analysis or comparison across texts' if record['difficulty'] == 'hard'
                                 else 'Extended response on one studied work'),
        }
        if number in report:
            feedback_page, feedback_scope = report[number]
            regions[label] = {'page': feedback_page, 'scope': feedback_scope}

        rows.append(record)
    paper['question_ids'] = [q['question_id'] for q in rows]
    paper['choice_groups'] = groups(code, component, rows)
    if any(q['context'].get('required_stimulus_unavailable') for q in rows):
        # Every unavailable stimulus in the published layouts is compulsory or
        # repeated across every option. Keep the unaffected questions in Practice.
        paper['resources_only'] = True
    apply_boundary(paper, bounds or {})
    if not inspect:
        qr, sr = SourceRenderer(files['question_paper']), SourceRenderer(files['mark_scheme'])
        grid = min(scope['grid'] for scope in scopes.values())
        end = max(scope['grid_end'] for scope in scopes.values())
        grid_regions = [{'page': p, 'bbox': [0.045, 60 / dimensions[p - 1], 0.965, 1 - 41 / dimensions[p - 1]]}
                        for p in range(grid, end + 1)]
        with TemporaryDirectory() as directory:
            target = Path(directory)
            for filename, region in assets.items():
                qr.render([region], target / filename)
            sr.render(grid_regions, target / grid_name)
            path = write_pack('aqaenglit', paper, rows, {file.name: file.read_bytes() for file in target.iterdir()},
                              repo=output)['file']
        if 'examiner_report' in docs:
            report_path = f'aqaenglit/{pid}.json'
            sections = [{'id': f'q-{number}', 'heading': f'Question {number}' + (' (shared comments)' if entry['scope'] == 'shared' else ''),
                         'targets': [{'q': number}], 'pages': [entry['page']], 'paras': []}
                        for number, entry in regions.items()]
            write(output / 'data/reports' / report_path, {
                'format': 'examiner-report-text-v1', 'extractor_version': 'aqaenglit-page-links-v1',
                'paper_id': pid, 'subject_id': subject_id(code), 'source_url': paper['examiner_report_url'],
                'source_sha256': docs['examiner_report']['sha256'], 'source_pages': report_length,
                'coverage_status': 'page_only', 'general': {'pages': [3], 'paras': []}, 'sections': sections,
                'source_host': docs['examiner_report']['source_host'],
            })
            report_index = {'file': report_path, 'sections': len(sections), 'source_url': paper['examiner_report_url']}
            if docs['examiner_report']['source_host'] == 'public_archive':
                report_index.update(source_host='public_archive')
    else:
        path = f'aqaenglit/{pid}.json'
    return {'paper_id': pid, 'component': component, 'year': year, 'series': series, 'documents': docs,
            'option_count': len(rows), 'practice_count': sum(q['include_in_custom_pool'] for q in rows),
            'removed_stimuli': {q['question_number']: q['context'].get('shared_stem_html') for q in rows
                               if q['context'].get('required_stimulus_unavailable')},
            'feedback': regions, 'pack': {'file': path, 'subject_id': subject_id(code)},
            'report': report_index}


def slug(text):
    return re.sub(r'[^A-Z0-9]+', '_', text.upper()).strip('_')


def leaf(code, component, skill):
    return f'AQA_ENGLIT_{code}_{component}_{slug(skill)}'


def work_title(code, component, text):
    head = re.split(r'\s+[–—-]\s+', text, maxsplit=1)[0].strip()
    if head.casefold().startswith('selected poems'):
        if (code, component) == ('7717', '2A'):
            return NAMED_TEXTS[code, component][0]
        if (code, component) == ('7717', '2B'):
            return 'Selected Poems – Tony Harrison'
    normal = lambda title: re.sub(r'[^a-z0-9]', '', title.casefold())
    candidates = NAMED_TEXTS[code, component]
    return next((title for title in candidates if normal(title) == normal(head)), None)


def make_spec(code):
    possible = {'1': (1, 5, 6), '2A': (1, 5, 6), '2B': (1, 5, 6)}
    sections = []
    for component, (title, _, code_ref) in COMPONENTS[code].items():
        numbers = possible[component] if code == '7712' else (1, 3, 7) if component.startswith('1') else (1, 2, 10)
        names = [mode(code, component, q)[1] for q in numbers
                 if mode(code, component, q)[1] not in {'Shakespeare', 'Shakespeare essay', 'Shakespeare passage', 'Set-text essay'}]
        prefix = f'AQA_ENGLIT_{code}_{component}'
        points = [{'id': leaf(code, component, skill), 'code': code_ref, 'title': skill} for skill in names]
        set_points = [{'id': leaf(code, component, 'Text ' + work), 'code': code_ref, 'title': work}
                      for work in NAMED_TEXTS[code, component]]
        sections.append({'id': prefix, 'code': code_ref, 'title': f'Paper {component}: {title}',
                         'topics': [
                             {'id': prefix + '_TEXTS', 'code': code_ref, 'title': 'Named set-text questions',
                              'kind': 'set_text', 'points': set_points},
                             {'id': prefix + '_WRITTEN', 'code': code_ref, 'title': 'Unseen or comparative questions',
                              'points': points},
                         ]})
    return {'subject_id': subject_id(code), 'order_status': 'verified',
            'official_source_url': BASE + code + '/specification',
            'specification_version': 'First assessment 2017; optional additions first assessed in 2027',
            'new_optional_texts': [{'component': component, 'text': text, 'first_exam_year': 2027}
                                   for component, text in NEW_TEXTS[code].items()],
            'sections': sections}


def make_subject(code):
    route = 'A' if code == '7712' else 'B'
    return {'subject_id': subject_id(code), 'subject': f'English Literature {route}', 'level': 'A-Level',
            'board': 'AQA', 'spec_code': code, 'sp_prefix': f'AQA_ENGLIT_{code}', 'id_stem': f'AQA_{code}',
            'official_url': BASE + code + '/assessment-resources',
            'spec_notes': '; '.join(f'Paper {c}: {name}' for c, (name, _, _) in COMPONENTS[code].items()),
            'subject_category': SUBJECT_TYPE, 'category_group': 'humanities', 'practice_modes': ['picker', 'timed_test'],
            'grade_scheme': 'alevel', 'grade_policy': 'raw_marks_only', 'has_written_exam': True, 'has_catalogue': True, 'extra_hard': False}


def run(args):
    errors = []
    bounds = grade_rows(args.bounds)
    print(len(bounds), 'official component boundaries')
    pack_index = []
    report_index = {}
    subjects = []
    for code in COMPONENTS:
        sources = args.sources / code
        groups, extras = parse_sources(sources)
        passed = []
        subject = make_subject(code)
        subjects.append(subject)
        for key, records in sorted(groups.items(), key=lambda item: (item[0][1] or 0, item[0][2], item[0][0])):
            try:
                result = build_paper(code, key, sources, records, args.output, args.inspect, bounds)
            except (KeyError, ValueError, OSError) as exc:
                errors.append({'qualification': code, 'sitting': key, 'error': str(exc)})
                print(code, key, exc)
                continue
            passed.append(result)
            pack_index.append(result.pop('pack'))
            if report := result.pop('report'):
                report_index[result['paper_id']] = report
        print(code, len(passed), 'booklets', sum(p['option_count'] for p in passed), 'printed questions',
              sum(p['practice_count'] for p in passed), 'practice questions',
              sum(len(p['feedback']) for p in passed), 'report anchors')
        if not args.inspect:
            folder = args.output / 'data/imports/aqaenglit' / code
            write(folder / 'inventory.json', {'qualification': code, 'papers': passed,
                                             'other_catalogue_resources': [{k: r[k] for k in ('file_name', 'url', 'title', 'kind')}
                                                                           for r in extras]})
            write(args.output / 'data/specs' / (subject['subject_id'] + '.json'), make_spec(code))
            for kind in ('papers', 'questions'):
                write(args.output / 'data' / kind / (subject['subject_id'] + '.json'), [])
    if not args.inspect:
        folder = args.output / 'data/imports/aqaenglit'
        write(folder / 'coverage-gaps.json', errors)
        write(folder / 'catalogue-fragment.json', subjects)
        write(folder / 'pack-index-fragment.json', {'packs': pack_index})
        write(folder / 'report-index-fragment.json', {'papers': report_index})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=ROOT)
    parser.add_argument('--bounds', type=Path, help='Directory of AQA raw-boundary PDFs and same-stem URL files')
    parser.add_argument('--inspect', action='store_true')
    run(parser.parse_args())

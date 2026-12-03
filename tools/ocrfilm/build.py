#!/usr/bin/env python3
"""Build OCR H410 app packs from a checksummed cache of official PDFs."""

import argparse
import base64
from dataclasses import dataclass
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlparse

import fitz
from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parents[2]
IMPORTS = ROOT / 'data/imports/ocrfilm'
SID = 'OCR_ALEVEL_FILM_H410'
IDENTITY = dict(subject_id=SID, board='OCR', level='A-Level', subject='Film Studies',
                qualification_code='H410', spec_code='H410')
SCHEME_GROUPS = {1: [0, 1, 2, 2, 3, 4, 4], 2: [0, 0, 1, 1, 2, 2, 2, 2, 2, 2]}
QUESTION_TARIFFS = {1: [10, 10, 35, 35, 15, 35, 35], 2: [35] * 10}
SQ = r'(?:[1-9]|10)\*?'
SCHEME_TOP = 48
SCHEME_BOTTOM = 43
SCALE = 1.7


@dataclass(frozen=True, order=True)
class Position:
    page: int
    top: float


def dump(path, data, *, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=None if compact else 2,
                               separators=(',', ':') if compact else None) + '\n')


def normalize(text):
    return ' '.join(re.findall(r'\w+', text.lower().replace('’', "'")))


def load_source(cache, source, fetch):
    url = source['url']
    parts = urlparse(url)
    if parts.scheme != 'https' or parts.hostname != 'www.ocr.org.uk' or not parts.path.startswith('/Images/'):
        raise ValueError(f'Source is outside the verified OCR PDF path: {url}')
    path = cache / Path(parts.path).name
    if not path.exists() and fetch:
        cache.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '60', url])
        if not data.startswith(b'%PDF-') or sha256(data).hexdigest() != source['sha256']:
            raise ValueError(f'Revised or invalid source: {url}')
        path.write_bytes(data)
    data = path.read_bytes()
    if not data.startswith(b'%PDF-') or sha256(data).hexdigest() != source['sha256']:
        raise ValueError(f'Source checksum differs: {url}')
    return path


def body_text(page, box):
    return ' '.join(page.get_text(clip=fitz.Rect(box), sort=True).split())


def text_lines(page):
    blocks = page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']
    return sorted((line['bbox'], ''.join(span['text'] for span in line['spans']).strip())
                  for block in blocks for line in block['lines'] if line['spans'])


def question_text(page, bbox):
    # Older samples print a diagonal SPECIMEN watermark through the original prompt.
    # Keep it in the visual crop and omit its rotated glyphs from searchable text.
    blocks = page.get_text('dict', clip=fitz.Rect(bbox), flags=fitz.TEXTFLAGS_TEXT)['blocks']
    ordered = sorted((line for block in blocks for line in block['lines'] if line['dir'][0] > 0.99),
                     key=lambda line: (round(line['bbox'][1] / 3), line['bbox'][0]))
    return ' '.join(' '.join(''.join(span['text'] for span in line['spans']) for line in ordered).split())


def question_regions(pdf, component, first_page):
    expected = QUESTION_TARIFFS[component]
    found = []
    for page_number in range(first_page, first_page + (3 if component == 1 else 5)):
        if len(found) == len(expected):
            break
        page = pdf[page_number - 1]
        words = page.get_text('words', sort=True)
        starts = [word for word in words if re.fullmatch(SQ, word[4]) and 40 < word[0] < 54 and word[1] > 46]
        tariffs = [word for word in words if re.fullmatch(r'\[(10|15|35)\]', word[4]) and word[0] > 480]
        for tariff in tariffs:
            index = len(found)
            number = str(index + 1)
            marks = int(tariff[4][1:-1])
            before = [word for word in starts if word[1] < tariff[3] and word[4].rstrip('*') == number]
            if len(before) != 1 or marks != expected[index]:
                raise ValueError(f'Page {page_number}: expected Q{number}, {expected[index]} marks: {before}, {marks}')
            label = before[0]
            bbox = [42, round(label[1] - 4, 2), page.rect.width - 36, round(tariff[3] + 1, 2)]
            raw_prompt = question_text(page, bbox)
            prompt = raw_prompt.split(tariff[4], 1)[0].strip() + ' ' + tariff[4]
            if not prompt.startswith(label[4] + ' ') or tariff[4] not in raw_prompt:
                raise ValueError(f'Q{number} has inconsistent crop bounds: {prompt}')
            found.append(dict(number=number, label=label[4], marks=marks, page=page_number, bbox=bbox, prompt=prompt))
    if [question['marks'] for question in found] != expected:
        raise ValueError(f'Expected {expected}, found {found}')
    return found


def question_start(scheme, number, question):
    page = scheme[number - 1]
    lines = text_lines(page)
    needle = normalize(question['prompt']).split()[1:5]
    starts = []
    for word in page.get_text('words'):
        x, y, _, bottom, label, *_ = word
        if label != question['label'] or x > 80 or not 40 < y < page.rect.height - 36:
            continue
        candidate = normalize(body_text(page, [x - 2, y - 1, page.rect.width - 22, bottom + 28])).split()
        if candidate[:5] == [question['number'], *needle]:
            starts.append(y)
    if len(starts) != 1:
        raise ValueError(f'Q{question["number"]} not uniquely matched in mark scheme page {number}: {starts}')
    top = starts[0]
    # Retain its own rubric above the row, where present. A continuation or preceding answer ends above this point.
    headings = [box[1] for box, text in lines if top - 46 < box[1] < top and
                re.match(r'^(?:SECTION [ABC]|Question Specific Guidance)', text, re.I)]
    return Position(number, round(min([top, *headings]) - 6, 2))


def grid_start(scheme, number, shared):
    page = scheme[number - 1]
    candidates = []
    for box, text in text_lines(page):
        if shared and re.match(r'^(?:Question \d+ and \d+ )?Generic Marking Grid', text, re.I):
            candidates.append(box[1])
        elif not shared and re.fullmatch(r'(?:Level|Band|AO1|AO2|Mark(?:s)?)', text.strip(), re.I):
            candidates.append(box[1])
    if not candidates:
        raise ValueError(f'Missing grid header at PDF page {number} ({scheme.name})')
    return Position(number, round(min(candidates) - 7, 2))


def scheme_regions(scheme, record, questions):
    component = record['component']
    starts = [question_start(scheme, page, question)
              for page, question in zip(record['indicative_start'], questions, strict=True)]
    grids = [grid_start(scheme, interval[0], SCHEME_GROUPS[component].count(index) > 1)
             for index, interval in enumerate(record['grid_pages'])]
    boundaries = sorted([*starts, *grids])
    results = []
    for index, start in enumerate(starts):
        grid_index = SCHEME_GROUPS[component][index]
        grid = grids[grid_index]
        end_grid_page = record['grid_pages'][grid_index][1]
        next_boundary = boundaries[boundaries.index(start) + 1]
        # When the next header begins near the top of a fresh page, its header margins do not belong to this option.
        indicative = ranges(scheme, start, next_boundary)
        grid_regions = ranges(scheme, grid, Position(end_grid_page + 1, SCHEME_TOP))
        if not indicative or not grid_regions:
            raise ValueError(f'Missing indicative content or marking grid in {record["paper_id"]}: Q{index + 1}')
        results.append((indicative, grid_regions))
    return results


def ranges(document, start, end):
    result = []
    for number in range(start.page, min(len(document), end.page) + 1):
        page = document[number - 1]
        top = max(start.top, SCHEME_TOP) if number == start.page else SCHEME_TOP
        bottom = min(end.top, page.rect.height - SCHEME_BOTTOM) if number == end.page else page.rect.height - SCHEME_BOTTOM
        if bottom < top + 6:
            continue
        content = [box for box, text in text_lines(page) if text and text != 'SPECIMEN'
                   and top <= box[1] and box[3] <= bottom]
        if not content:
            continue
        top = max(top, min(box[1] for box in content) - 8)
        bottom = min(bottom, max(box[3] for box in content) + 8)
        left = max(0, min(34, min(box[0] for box in content) - 5))
        right = min(page.rect.width, max(page.rect.width - 34, max(box[2] for box in content) + 5))
        bbox = [round(left, 2), round(top, 2), round(right, 2), round(bottom, 2)]
        result.append(dict(page=number, bbox=bbox))
    return result


def capture(pdf, regions):
    images = []
    for region in regions:
        page = pdf[region['page'] - 1]
        clip = fitz.Rect(region['bbox'])
        pix = page.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), clip=clip, alpha=False)
        image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        ink = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
        if ink:
            images.append(image.crop((0, max(0, ink[1] - 7), image.width, min(image.height, ink[3] + 7))))
    if not images:
        raise ValueError(f'Crop is blank: {regions}')
    gap = 16
    result = Image.new('RGB', (max(image.width for image in images), sum(im.height + gap for im in images) - gap), 'white')
    y = 0
    for image in images:
        result.paste(image, (0, y))
        y += image.height + gap
    output = BytesIO()
    result.save(output, 'WEBP', lossless=True, method=4)
    return output.getvalue(), result.size


class Assets:
    def __init__(self, paper):
        self.paper = paper
        self.entries = {}

    def crop(self, name, pdf, regions):
        data, size = capture(pdf, regions)
        name += '.webp'
        self.entries[name] = {'base64': base64.b64encode(data).decode(), 'sha256': sha256(data).hexdigest(),
                              'width': size[0], 'height': size[1]}
        return f'assets/ocrfilm/{self.paper}/{name}'


def resource_groups(component, qset):
    if component == 1:
        return [('A', 'US cinema set-film periods', qset[0:4]),
                ('B', 'European cinema movements and set films', qset[4:7])]
    return [('A', 'Contemporary British and US set films', qset[0:2]),
            ('B', 'Documentary set films', qset[2:4]),
            ('C', 'Family and Home set-film options', qset[4:6]),
            ('C', 'Outsiders set-film options', qset[6:8]),
            ('C', 'Conflict set-film options', qset[8:10])]


def set_film_context(pdf, groups, assets, source_url):
    context = {}
    for section, title, questions in groups:
        first = questions[0]
        page = pdf[first['page'] - 1]
        lines = text_lines(page)
        content_start = [box[1] for box, text in lines if re.match(r'^(?:SECTION [ABC]|Theme:)', text, re.I)]
        if not content_start:
            raise ValueError(f'Missing set-film heading on page {first["page"]}')
        stop = min(box[1] for box, text in lines if re.fullmatch(r'EITHER|Answer Questions? \d+(?: and \d+)?\.?', text, re.I)
                   and first['bbox'][1] - 75 < box[1] < first['bbox'][1])
        bbox = [41, round(min(content_start) - 5, 2), round(page.rect.width - 38, 2), round(stop - 3, 2)]
        if not re.search(r'\(\d{4}\)', body_text(page, bbox)):
            raise ValueError(f'Set-film list missing dates on page {first["page"]}')
        region = {'page': first['page'], 'bbox': bbox}
        asset = assets.crop(f'list_{first["number"]}', pdf, [region])
        for question in questions:
            context[question['number']] = (section, title, region, asset, f'{source_url}#page={first["page"]}')
    return context


def build_paper(record, cache, fetch):
    pid = record['paper_id']
    component = record['component']
    docs = record['documents']
    qp = docs['question_paper']
    ms = docs['mark_scheme']
    question_path = load_source(cache, qp, fetch)
    scheme_path = load_source(cache, ms, fetch)
    sample = record['year'] is None
    # OCR's two redesigned sample wrappers start the actual question paper on PDF page 3.
    front = 3 if sample and record['source_scope'] != 'sample_assessed_through_2027' else 1
    assets = Assets(pid)
    with fitz.open(question_path) as pdf, fitz.open(scheme_path) as scheme:
        cover = ' '.join(pdf[front - 1].get_text().split())
        if f'H410/0{component}' not in cover or 'Time allowed: 2 hours' not in cover or '105' not in cover:
            raise ValueError(f'Incorrect source cover: {pid}')
        questions = question_regions(pdf, component, front + 1)
        resources = set_film_context(pdf, resource_groups(component, questions), assets, qp['url'])
        schemes = scheme_regions(scheme, record, questions)
        all_questions = [make_question(record, q, pdf, scheme, regions, resources[q['number']], assets)
                         for q, regions in zip(questions, schemes, strict=True)]
        scheme_front = next((page.number + 1 for page in scheme if 'SAMPLE MARK SCHEME' in page.get_text()), None) if sample else None
    paper = make_paper(record, all_questions, front, scheme_front)
    if sample and not scheme_front:
        raise ValueError(f'No separate mark scheme section in sample {pid}')
    pack = {'pack_id': pid.lower(), 'papers': [paper], 'questions': all_questions}
    return pack, assets.entries


def make_question(record, q, pdf, scheme, scheme_crops, resource, assets):
    pid = record['paper_id']
    component = record['component']
    number = int(q['number'])
    section, resource_title, resource_region, resource_asset, resource_url = resource
    question_region = {'page': q['page'], 'bbox': q['bbox']}
    question_image = assets.crop(f'q{number:02}', pdf, [question_region])
    indicative, grid = scheme_crops
    scheme_image = assets.crop(f'ms{number:02}', scheme, [*indicative, *grid])
    question_source = record['documents']['question_paper']
    scheme_source = record['documents']['mark_scheme']
    scheme_url = scheme_source['url']
    first = indicative[0]['page']
    last = indicative[-1]['page']
    grid_first = grid[0]['page']
    grid_last = grid[-1]['page']
    if component == 1:
        topic = 'US_FORM' if section == 'A' else 'EUROPEAN'
        rule = 'Use the prescribed US film period or periods named in the prompt.' if section == 'A' else 'Use the number of films and the European movement specified in the prompt.'
    else:
        topic = {1: 'BRIT_US', 2: 'BRIT_US', 3: 'DOC', 4: 'DOC', 5: 'FAMILY', 6: 'FAMILY', 7: 'OUTSIDERS', 8: 'OUTSIDERS', 9: 'CONFLICT', 10: 'CONFLICT'}[number]
        rule = {'A': 'Use one set British film and one set US film.', 'B': 'Use one set documentary.',
                'C': 'Use the films from your studied theme, following the categories and comparison instructions in the original paper.'}[section]
    scope_note = {
        'historical_silent_era_list': 'This sitting uses the historical silent-era list. Wings replaced Birth of a Nation for assessment from June 2023.',
        'sample_assessed_through_2027': 'This is the sample for the set-film lists assessed through June 2027.',
        'sample_first_assessed_2028': 'This sample uses the revised set-film lists first assessed in June 2028.',
    }.get(record['source_scope'])
    if scope_note and (component != 1 or section == 'A'):
        rule += f' {scope_note}'
    prompt = q['prompt'].removeprefix(q['label'] + ' ').rsplit('[', 1)[0].strip()
    marks = q['marks']
    difficulty = 'hard' if marks == 35 else 'medium'
    return {
        **IDENTITY, 'question_id': f'{pid}_Q{number:02}', 'paper_id': pid, 'source_type': 'real_past_paper',
        'is_sample': False, 'is_official_sample': record['year'] is None, 'include_in_custom_pool': True,
        'subject_category': 'Humanities (Essay)', 'year': record['year'], 'series': record['series'],
        'question_number': q['number'], 'scheme_question_number': q['number'], 'section': section,
        'option': resource_title, 'source_scope': record['source_scope'], 'marks': marks,
        'estimated_minutes': {10: 12, 15: 18, 35: 39}[marks], 'difficulty': difficulty,
        'primary_spec_points': [f'OCR_H410_{topic}'], 'crossover_spec_points': [],
        'preview_text': prompt,
        'context': {
            'shared_stem_html': f'<p>{escape(rule)}</p>', 'stem_image_url': resource_asset,
            'full_question_pdf_url': f'{question_source["url"]}#page={q["page"]}', 'full_scheme_pdf_url': scheme_url,
            'official_scheme_required': True,
            'official_resources': [{'kind': 'set_film_pdf', 'url': resource_url, 'label': f'{resource_title} and instructions (PDF page {resource_region["page"]})'}],
            'mark_scheme_resources': [
                {'url': f'{scheme_url}#page={first}', 'label': f'Question {number} indicative content (PDF {page_range(first, last)})'},
                {'url': f'{scheme_url}#page={grid_first}', 'label': f'Question {number} assessment grid (PDF {page_range(grid_first, grid_last)})'},
            ],
        },
        'content': {'question_image_url': question_image, 'mark_scheme_image_url': scheme_image},
        'scheme_scope': 'full_question',
        'provenance': {
            'question_source_url': question_source['url'], 'question_source_sha256': question_source['sha256'],
            'scheme_source_url': f'{scheme_url}#page={first}', 'scheme_source_sha256': scheme_source['sha256'],
            'source_question_number': q['label'], 'source_regions': [question_region], 'context_regions': [resource_region],
            'scheme_indicative_regions': indicative, 'scheme_grid_regions': grid, 'reviewer_type': 'model',
            'difficulty_basis': 'Comparative or evaluative extended response at the top paper tariff.' if marks == 35
                else 'Focused explanation or film analysis supported by examples.'
        },
    }


def page_range(start, end):
    return f'page {start}' if start == end else f'pages {start}–{end}'


def make_paper(record, questions, qp_front, ms_front):
    sample = record['year'] is None
    component = record['component']
    docs = record['documents']
    qp = docs['question_paper']['url']
    ms = docs['mark_scheme']['url']
    code = f'{component:02}'
    component_name = 'Film History' if component == 1 else 'Critical Approaches to Film'
    old_scope = record['source_scope'] == 'sample_assessed_through_2027'
    new_scope = record['source_scope'] == 'sample_first_assessed_2028'
    if sample:
        variant = ' (through June 2027)' if old_scope else ' (from June 2028)' if new_scope else ''
        title = f'Sample Paper {component} · {component_name}{variant}'
    else:
        title = f'{record["series"]} {record["year"]} Paper {component}: {component_name}'
    question_ids = [q['question_id'] for q in questions]
    groups = [[2, 3], [5, 6]] if component == 1 else [[0, 1], [2, 3], list(range(4, 10))]
    notice = ('Answer Q1, Q2 and Q5, plus either Q3 or Q4, and either Q6 or Q7.' if component == 1 else
              'Answer one from Q1–2, one from Q3–4, and one from the pair for your studied theme (Q5–6 Family and Home, Q7–8 Outsiders or Q9–10 Conflict).')
    if record['source_scope'] == 'historical_silent_era_list':
        notice += ' This sitting predates the replacement of Birth of a Nation with Wings in the silent-era list for assessment from 2023.'
    if old_scope or new_scope:
        notice += ' Use the set-film list printed in this version of the sample.'
    result = {
        **IDENTITY, 'paper_id': record['paper_id'], 'paper_type': 'real_past_paper',
        'year': record['year'], 'series': record['series'], 'paper_code': code, 'tier': None,
        'title': title, 'total_marks': record['maximum_marks'],
        'duration_minutes': record['duration_minutes'], 'is_sample': False,
        'is_official_sample': sample, 'source_scope': record['source_scope'],
        'question_ids': question_ids, 'choice_groups': [[question_ids[index] for index in group] for group in groups],
        'choice_note': notice, 'full_paper_pdf_url': f'{qp}#page={qp_front}' if sample else qp,
        'full_mark_scheme_pdf_url': f'{ms}#page={ms_front}' if sample else ms,
        'official_source_url': qp,
    }
    if record.get('modified_booklet_url'):
        result['assessment_resources'] = [{'kind': 'accessible_booklet_zip', 'url': record['modified_booklet_url'],
                                           'label': 'OCR modified-format question papers (18- and 24-point, ZIP)'}]
    if record.get('annotated_sample'):
        annotated = record['annotated_sample']
        result['assessment_resources'] = [{key: annotated[key] for key in ('kind', 'label', 'url')}]
    if docs['examiner_report']['availability'] == 'public':
        result['examiner_report_url'] = docs['examiner_report']['url']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--fetch', action='store_true', help='download any absent PDF from the pinned official URLs')
    parser.add_argument('--paper', help='rebuild one source for inspection')
    parser.add_argument('--output', type=Path, default=ROOT, help='directory receiving data/packs and data/ocrfilm-assets')
    args = parser.parse_args()
    inventory = json.loads((IMPORTS / 'inventory.json').read_text())
    rows = [row for row in inventory['papers'] if not args.paper or args.paper == row['paper_id']]
    if not rows:
        parser.error('paper is absent from the verified inventory')
    cache = args.cache.resolve()
    packs = []
    for record in rows:
        pack, assets = build_paper(record, cache, args.fetch)
        pid = record['paper_id']
        file = f'ocrfilm/{pid}.json'
        dump(args.output / 'data/packs' / file, pack)
        dump(args.output / 'data/ocrfilm-assets' / f'{pid}.json', {'assets': assets}, compact=True)
        packs.append({'file': file, 'subject_id': SID})
        print(f'{pid}: {len(pack["questions"])} scored alternatives', flush=True)
    if not args.paper:
        dump(args.output / 'data/imports/ocrfilm/pack-index-fragment.json', packs)


if __name__ == '__main__':
    main()

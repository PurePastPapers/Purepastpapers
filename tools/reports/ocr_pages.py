#!/usr/bin/env python3
"""Build official OCR page links from reviewed report PDFs and their active paper packs.

Supply the publisher files as PAPER_ID-report.pdf and the original question/mark
scheme PDFs as PAPER_ID-paper.pdf and PAPER_ID-scheme.pdf. J411's published topic
companions use PAPER_ID-secondary.pdf. Source PDFs remain outside the repository.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re

import fitz

from computing import page_lines, question_targets
from extract import norm_part


ROOT = Path(__file__).resolve().parents[2]
BANKS = ('ctecbus', 'ctecsport', 'gcsecs', 'gcsehist', 'jpe', 'cnatsportsci', 'cnatsportst')
SECONDARY = {
    'OCR_J411_2025_JUNE_14': '758823-examiners-report-the-norman-conquest-1065-1087.pdf',
    'OCR_J411_2025_JUNE_33': '758861-examiners-report-viking-expansion-c.750-c.1050.pdf',
}
# A repeated component can share identical questions in OCR's 2025 topic PDFs.
HISTORY_TOPICS = {
    ('OCR_J411_2025_JUNE_14', False): ('A', 'CRIME'),
    ('OCR_J411_2025_JUNE_14', True): ('B', 'NORMAN'),
    ('OCR_J411_2025_JUNE_33', False): ('B', 'NAZI'),
    ('OCR_J411_2025_JUNE_33', True): ('A', 'VIKING'),
}
# OCR lists Q4(b) on a support-information page. The report body ends after Q4(a).
TOC_MISSING_BODY = {
    'OCR_CTECBUS_2025_JANUARY_U2': {(15, 'Question 4 (b)')},
}
# These report sections exist, but no active pack card has the corresponding question.
NO_ACTIVE_QUESTION = {
    'OCR_J411_2024_JUNE_33': {'7'},
    'OCR_J411_2025_JUNE_33': {'6', '7'},
}
TOC_LINE = re.compile(r'(.+?)\s*\.{5,}\s*(\d+)')
QUESTION = re.compile(r'Questions?\s+\d')
SECTION = re.compile(r'Section ([A-D])(?:\s*$|[:\s])', re.I)
PART = re.compile(r'\([a-z]+\)')


def compact(text):
    return ' '.join(text.split())


def read_json(path):
    return json.loads(path.read_text())


def source_path(base, paper_id, kind):
    return base / f'{paper_id}-{kind}.pdf'


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def include_verified_omissions(report, questions):
    """Retain omissions from the manual source review for the same PDF bytes."""
    evidence = read_json(ROOT / 'data/imports/reports/ocr-source-audit.json')['papers'].get(report['paper_id'], {})
    ids = evidence.get('verified_undiscussed_question_ids', [])
    if not ids:
        return
    source_hashes = [source['source_sha256'] for source in report.get('sources', [])]
    audited_hashes = [source['source_sha256'] for source in evidence.get('additional_sources', [])]
    known = {q['question_id'] for q in questions}
    if report['paper_id'].startswith('OCR_J587_') and set(ids) - known:
        # Reviewed scored children are activated in a separate pack over the numbered records.
        packs = read_json(ROOT / 'data/packs/index.json')['packs']
        if any(entry['file'] == 'jpe-scored-parts.json' and entry.get('enabled') is not False for entry in packs):
            children = read_json(ROOT / 'data/packs/jpe-scored-parts.json')['questions']
            known.update(q['question_id'] for q in children if q['paper_id'] == report['paper_id'])
    if (report['source_sha256'] != evidence['source_sha256'] or source_hashes != audited_hashes
            or set(ids) - known):
        raise ValueError(f'{report["paper_id"]}: verified omissions require a new source review')
    report['verified_undiscussed_question_ids'] = ids


def section_letters(document):
    """Locate printed sections in the source question PDF, in reading order."""
    sections = []
    for page in document:
        for x0, y0, x1, _, text, *_ in page.get_text('blocks'):
            match = re.fullmatch(r'Section ([A-D])', compact(text), re.I)
            if match and abs((x0 + x1) / 2 - page.rect.width / 2) < 25:
                sections.append((page.number + 1, y0 / page.rect.height, match[1].upper()))
    return sections


def check_pack_sources(paper_id, questions, question_pdf, scheme_pdf):
    for path, key in [(question_pdf, 'question_source_sha256'), (scheme_pdf, 'scheme_source_sha256')]:
        known = {q['provenance'].get(key) for q in questions}
        if known != {checksum(path)}:
            raise ValueError(f'{paper_id}: publisher PDF differs from the active pack’s {key}')


def paper_sections(document, questions):
    boundaries = section_letters(document)
    result = defaultdict(set)
    for question in questions:
        region = question['provenance']['source_regions'][0]
        positions = [letter for page, top, letter in boundaries
                     if (page, top) <= (region['page'], region['bbox'][1] + 0.006)]
        if positions:
            result[positions[-1]].add(question['question_number'])
    return result


def read_markers(document):
    body = []
    toc = []
    page_text = {}
    for page in document:
        number = page.number + 1
        if number == 1:
            continue
        lines = page_lines(page)
        page_text[number] = lines
        if 2 <= number <= 3:
            for line in lines:
                match = TOC_LINE.fullmatch(compact(line.text))
                if match and is_report_heading(match[1]):
                    toc.append((int(match[2]), match[1]))
        if number <= 3:
            continue
        for line in lines:
            heading = compact(line.text)
            if line.size >= 30 and heading == 'Supporting you':
                return toc, body, page_text
            if line.x < 65 and line.size >= 12.5 and is_report_heading(heading):
                if not TOC_LINE.fullmatch(heading):
                    body.append((number, line.y, heading))
    return toc, body, page_text


def is_report_heading(text):
    return QUESTION.match(text) or SECTION.match(text) or text.endswith(' overview')


def validate_toc(paper_id, toc, body):
    ordered_body = [(page, title) for page, _, title in body]
    if paper_id == 'OCR_CTECBUS_2022_JANUARY_U1':
        # The publisher reused page numbers for the Section C appendix. The
        # labels still match, in order, and the physical PDF body is decisive.
        toc = [(page, title) for page, (_, title) in zip(
            (page for page, _ in ordered_body), toc, strict=True)]
    if paper_id == 'OCR_J828_2024_JANUARY_R180':
        # The recorded page numbers are all one ahead of physical PDF pages.
        toc = [(page - 1, title) for page, title in toc]
    toc = [entry for entry in toc if entry not in TOC_MISSING_BODY.get(paper_id, set())]
    if toc != ordered_body:
        raise ValueError(f'{paper_id}: contents and report body differ '
                         f'{Counter(toc) - Counter(ordered_body)}, {Counter(ordered_body) - Counter(toc)}')


def verify_identity(document, paper, bank, secondary):
    cover = compact(document[0].get_text())
    title = compact(document[1].get_text().splitlines()[0])
    year, series = paper['year'], paper['series']
    if bank.startswith('ctec'):
        qualification = 'Business' if bank == 'ctecbus' else 'Sport and Physical Activity'
        code = f"Unit {paper['paper_code'][1:]}"
        expected = ('Cambridge Technical', qualification, code)
    elif bank.startswith('cnat'):
        qualification = 'Sport Science' if bank == 'cnatsportsci' else 'Sport Studies'
        expected = ('Cambridge National', qualification, paper['paper_code'])
        if paper['spec_code'] not in cover:
            raise ValueError(f"{paper['paper_id']}: missing qualification code on cover")
    else:
        code = paper['paper_code'].removeprefix('P').zfill(2)
        expected = ('GCSE', f"{paper['spec_code']}/{code}")
    if series == 'June':
        season = rf'(?:Summer|June) {year}\b'
    else:
        season = rf'{series} {year}\b'
    if not all(value in title for value in expected) or not re.search(season, title):
        ordinal = 'secondary' if secondary else 'primary'
        raise ValueError(f"{paper['paper_id']}: unexpected {ordinal} report identity: {title}")


def corrected_heading(heading):
    if heading == 'Question 9 (e) (i) and e (ii)':
        return 'Question 9 (e) (i) and (e) (ii)'
    if heading == 'Question 3 (b':
        return 'Question 3 (b)'
    return heading.replace('Questions ', 'Question ', 1) if heading.startswith('Questions ') else heading


def printed_parts(question, document):
    provenance = question['provenance']
    labels = provenance.get('original_parts') or [question.get('part_label', '')]
    parts = {norm_part(label) for label in labels if label}
    if question['spec_code'] != 'J587':
        return parts
    # J587 cards show the full numbered question. The official question crop
    # verifies individual report subparts despite the whole-question card.
    text = []
    for region in provenance.get('inline_source_regions') or provenance['source_regions']:
        page = document[region['page'] - 1]
        x0, y0, x1, y1 = region['bbox']
        clip = fitz.Rect(x0 * page.rect.width, y0 * page.rect.height,
                         x1 * page.rect.width, y1 * page.rect.height)
        text.append(page.get_text(clip=clip, sort=True))
    prefix = ''
    for match in re.finditer(r'^\s*(?:\d+\s+)?(\([a-z]+\))(?:\s*(\([a-z]+\)))?', '\n'.join(text), re.M):
        part, nested = match.groups()
        if nested:
            prefix, part = part, part + nested
        elif re.fullmatch(r'\((?:ii|iii|iv|v|vi|vii)\)', part) and prefix:
            part = prefix + part
        else:
            prefix = part
        parts.add(part)
    return parts


def question_scopes(questions, document):
    result = defaultdict(list)
    for question in questions:
        result[question['question_number']].append((question, printed_parts(question, document)))
    return result


def matches_part(printed, target):
    return any(part == target or part.startswith(target + '(') or target.startswith(part + '(')
               for part in printed)


def scoped_targets(paper_id, heading, scopes, route):
    targets = []
    for target in question_targets(paper_id, corrected_heading(heading)):
        q, part = target['q'], target['part']
        if q in NO_ACTIVE_QUESTION.get(paper_id, set()):
            continue
        candidates = [(unit, parts) for unit, parts in scopes[q] if not route or unit.get('route') == route]
        if not candidates:
            raise ValueError(f'{paper_id}: {heading} has no active card in route {route}')
        if part and not any(matches_part(parts, part) for _, parts in candidates):
            raise ValueError(f'{paper_id}: {heading} has no printed part {part} ({[p for _, p in candidates]})')
        routes = {unit.get('route') for unit, _ in candidates}
        if len(routes) > 1:
            raise ValueError(f'{paper_id}: {heading} could match multiple routes')
        if print_route := next(iter(routes)):
            target['route'] = print_route
        targets.append(target)
    return targets


def section_scope(paper_id, letter, groups, scopes, route):
    numbers = sorted(groups.get(letter, set()), key=int)
    if route:
        numbers = [number for number in numbers if any(unit.get('route') == route for unit, _ in scopes[number])]
    if not numbers:
        raise ValueError(f'{paper_id}: could not verify the original Section {letter} question range')
    return [{'section': letter, 'questions': numbers, **({'route': route} if route else {})}]


def bounds_text(page_text, start, stop):
    """Yield body lines in the region under one official heading."""
    start_page, start_y, _ = start
    stop_page, stop_y, _ = stop
    for page in range(start_page, stop_page + 1):
        lines = [line for line in page_text.get(page, [])
                 if (page > start_page or line.y > start_y + 3)
                 and (page < stop_page or line.y < stop_y - 3)]
        if lines:
            yield page, lines


def section_record(heading, targets, start, stop, page_text, assets=False):
    start_page, _, _ = start
    pages = [start_page]
    exemplar_pages = set()
    for page, lines in bounds_text(page_text, start, stop):
        if any(line.text for line in lines) and page not in pages:
            pages.append(page)
        if assets and any(re.fullmatch(r'Exemplar \d+', line.text, re.I) for line in lines):
            exemplar_pages.add(page)
    result = {'heading': heading, 'targets': targets, 'pages': pages, 'paras': []}
    if exemplar_pages:
        result['figures'] = [{'page': page, 'kind': 'candidate_response'} for page in sorted(exemplar_pages)]
    return result


def extract_document(path, paper, bank, scopes, groups, secondary=False):
    paper_id = paper['paper_id']
    with fitz.open(path) as document:
        verify_identity(document, paper, bank, secondary)
        toc, body, page_text = read_markers(document)
        validate_toc(paper_id, toc, body)
        # The last heading cannot consume publisher support pages.
        last_page = max(page_text)
        stop_y = next((line.y for line in page_text[last_page] if line.text == 'Supporting you'), 0)
        end = (last_page, stop_y, '')
        topic = HISTORY_TOPICS.get((paper_id, secondary))
        general = None
        sections = []
        for start, stop in zip(body, body[1:] + [end]):
            page, _, heading = start
            if QUESTION.match(heading):
                targets = scoped_targets(paper_id, heading, scopes, topic[1] if topic else None)
                if targets:
                    sections.append(section_record(heading, targets, start, stop, page_text, assets=True))
            elif match := SECTION.match(heading):
                if heading.lower().endswith('overview'):
                    sections.append(section_record(
                        heading, section_scope(paper_id, match[1].upper(), groups, scopes, None),
                        start, stop, page_text))
            elif topic:
                sections.append(section_record(
                    heading, section_scope(paper_id, topic[0], groups, scopes, topic[1]),
                    start, stop, page_text))
            else:
                general = {'pages': [page], 'paras': []}
        if not sections:
            raise ValueError(f'{paper_id}: no verified report sections')
        return len(document), general, sections


def report_data(base, paper, bank, questions, extracted_on):
    paper_id = paper['paper_id']
    primary_path = source_path(base, paper_id, 'report')
    question_path = source_path(base, paper_id, 'paper')
    scheme_path = source_path(base, paper_id, 'scheme')
    check_pack_sources(paper_id, questions, question_path, scheme_path)
    with fitz.open(question_path) as question_pdf:
        scopes = question_scopes(questions, question_pdf)
        groups = paper_sections(question_pdf, questions)
    count, general, sections = extract_document(primary_path, paper, bank, scopes, groups)
    report = {
        'format': 'examiner-report-text-v1',
        'paper_id': paper_id,
        'subject_id': paper['subject_id'],
        'coverage_status': 'page_only',
        'source_url': paper['examiner_report_url'],
        'source_pages': count,
        'source_sha256': checksum(primary_path),
        'extracted_on': extracted_on,
        'review_status': 'model_reviewed',
        'general': general or {'pages': [], 'paras': []},
        'sections': sections,
    }
    if filename := SECONDARY.get(paper_id):
        url = f'https://www.ocr.org.uk/Images/{filename}'
        path = source_path(base, paper_id, 'secondary')
        count, _, extra_sections = extract_document(path, paper, bank, scopes, groups, secondary=True)
        report['sources'] = [{'source_url': url, 'source_pages': count, 'source_sha256': checksum(path)}]
        sections.extend(section | {'source_url': url} for section in extra_sections)
    for number, section in enumerate(sections, start=1):
        section['id'] = f's{number}'
    include_verified_omissions(report, questions)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--bank', choices=BANKS, action='append')
    parser.add_argument('--extracted-on', default=date.today().isoformat())
    args = parser.parse_args()
    failures = []
    for entry in read_json(ROOT / 'data/packs/index.json')['packs']:
        path = entry['file']
        bank = path.split('/')[0]
        if bank not in (args.bank or BANKS):
            continue
        pack = read_json(ROOT / 'data/packs' / path)
        for paper in pack['papers']:
            if not paper.get('examiner_report_url'):
                continue
            paper_id = paper['paper_id']
            questions = [q for q in pack['questions'] if q['paper_id'] == paper_id]
            try:
                report = report_data(args.pdf_dir, paper, bank, questions, args.extracted_on)
            except (ValueError, FileNotFoundError) as error:
                failures.append(str(error))
                continue
            dest = ROOT / 'data/reports' / bank / f'{paper_id}.json'
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
            print(f"{paper_id}: {len(report['sections'])} scoped sections")
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main()

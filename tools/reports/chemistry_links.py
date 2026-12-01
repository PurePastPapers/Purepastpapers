#!/usr/bin/env python3
"""Verify and map OCR Chemistry A reports to linked pages in the official PDFs.

Supply OCR documents under their paper IDs in --pdf-dir. Reproduction rights for
examiner commentary and candidate responses are not recorded, so this importer
publishes only headings and links. It does not rebuild the shared report index.
"""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess

import fitz

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / 'data/imports/chem/inventory'
ARCHIVE = 'https://www.ocr.org.uk/qualifications/as-and-a-level/chemistry-a-h032-h432-from-2015/assessment/'
SUMMARY_URL = 'https://www.ocr.org.uk/Images/514637-examiner-comment-summary.pdf'
SUMMARY_SHA = 'b67f76e5672005b3343bd847839252a066ad8d7b4405c984824b84634fd96a85'
PART = r'(?:\([a-z]+\))+'
HEADING = re.compile(r'^(Questions?\s+|Section [AB] overview$|Paper (?:H[04]32/)?\d+ series overview$)')
EXEMPLAR_CAPTION = re.compile(r'Exemplar \d+\.?', re.I)
TOC_ENTRY = re.compile(r'^\s*(.+?)\s*\.{5,}\s*(\d+)\s*$')
# Corrected from the original question papers and the matching material printed
# below OCR's heading. The report's own spelling is preserved in `heading`.
CORRECTIONS = {
    ('OCR_H032_2025_JUNE_01', 35, 'Question 25 (b'): '25(b)',
    ('OCR_H432_2018_JUNE_03', 28, 'Question 5b(v)'): '5(b)(v)',
    ('OCR_H432_2022_JUNE_03', 17, 'Question 3 (a*)'): '3(a)',
    ('OCR_H432_2022_JUNE_03', 33, 'Question 6 (c) (ii)'): '6(d)',
    ('OCR_H432_2023_JUNE_01', 32, 'Question 21 (iii)'): '21(a)(iii)',
    ('OCR_H432_2024_JUNE_01', 28, 'Question 18 (a) (ii)'): '18(b)(ii)',
}
WITHDRAWN = {('OCR_H432_2022_JUNE_01', 'Question 13')}
# The 2018 report discusses (a)(ii) in the final paragraph under the
# preceding heading. The original question identifies that part by its request
# for the systematic name of alcohol E.
PROSE_PARTS = {
    'OCR_H032_2018_JUNE_01': [('25(a)(ii)', 31, 'Question 25(a)(i)')],
}
# These passages continue before the next question heading on the following
# physical PDF page. The 2020 H432/01 printed footer is one page ahead.
CONTINUATIONS = {
    ('OCR_H032_2020_NOVEMBER_01', '21(b)', 5): [6],
    ('OCR_H032_2020_NOVEMBER_01', '22(c)', 6): [7],
    ('OCR_H432_2020_NOVEMBER_01', '20(b)', 5): [6],
}
# Scored-unit suffixes checked against the full public reports, including the
# references in overviews and misconception boxes. General paper feedback is
# still available. H432/01 Autumn 2020 Question 16(a) is kept as unresolved:
# OCR cites it as a level-of-response question, but the booklet gives it 1 mark.
UNDISCUSSED = {
    'OCR_H032_2020_NOVEMBER_02': 'Q02_a',
    'OCR_H432_2020_NOVEMBER_01': (
        'Q16_b_i Q17_a Q17_b Q18_a Q18_b Q18_c_i Q19_c Q21_b Q21_c Q22_b_i Q22_b_ii'
    ),
    'OCR_H432_2020_NOVEMBER_02': (
        'Q16_b_i Q16_b_ii Q16_d Q17_a_i Q17_a_iii Q17_b Q17_c_i Q17_c_ii '
        'Q18_b_i Q18_b_ii Q18_b_iii Q19_a_i Q19_a_ii Q19_c_i Q20_b Q21_a Q21_b_i Q21_b_ii Q21_b_iii'
    ),
    'OCR_H432_2021_NOVEMBER_01': (
        'Q16_b_i Q16_b_ii Q16_b_iii Q16_c_i Q16_c_ii Q19_c_i Q19_c_ii Q19_c_iii Q20_a'
    ),
    'OCR_H432_2021_NOVEMBER_02': (
        'Q16_a_ii Q16_b_iii Q16_c_i Q16_c_ii Q17_a Q17_b_i Q17_c Q18_a_i Q18_a_ii Q18_a_iii '
        'Q18_b Q18_c_i Q18_c_ii Q18_d_i Q18_d_ii Q19_a_i Q19_a_ii Q20_a_ii Q20_b_i Q20_b_ii'
    ),
}
# The body headings are on these physical pages. OCR's contents can number a
# page differently, skip a heading, or point to the preceding part.
CONTENTS_OFFSETS = {'OCR_H032_2024_JUNE_01': 1, 'OCR_H432_2024_JUNE_03': 1}
CONTENTS_EXCEPTIONS = {
    ('OCR_H032_2018_JUNE_01', 'Question 9', 9): None,
    ('OCR_H032_2022_JUNE_01', 'Question 21 (b) (i)', 22): 20,
}
# OCR printed reports occasionally mislabel the part in prose. The original
# paper identifies H032/01 2020's Q23(b)(i), (b)(ii) and (c), H432/01 2020's
# Q20(a)(i), and H432/01 2021's Q20(c)(i) and Q21(b)(iii).
# Autumn reports place much of their feedback in ordinary prose. Each entry
# identifies the printed labels at the start of a discussion or a specifically
# evidenced group. Unlabelled passages stay at their documented broader scope.
AUTUMN = {
    'OCR_H032_2020_NOVEMBER_01': {
        4: 'A 2 3,4,5,6,13 9,17 5 6 7 8 9 10',
        5: '11 12 14 15 17 19 20 B 21(a) 21(b)',
        6: '21(c)(ii) 22(a)(i) 22(a)(ii) 22(b) 22(c)',
        7: '23(a) 23(b)(i) 23(b)(ii) 23(c)',
        8: '24(a) 24(b) 25(a) 25(b)',
        9: '25(c)(i) 25(c)(ii) 25(c)(iii) 25(c)(iv) 25(c)(v)',
    },
    'OCR_H032_2020_NOVEMBER_02': {
        4: '2(c)',
        6: '1(a) 1(b)(i) 1(b)(ii) 1(b)(iii) 1(c) 2(b) 2(c)(i)',
        7: '2(c)(ii) 2(c)(iii) 3(a) 3(b)(i) 3(b)(ii) 3(c)(i) 3(c)(ii)',
        8: '3(d)(i) 3(d)(ii) 4(a) 4(b)(i) 4(b)(ii) 4(b)(iii) 4(b)(iv) 5(a) 5(b) 5(c) 5(d)(i) 5(d)(ii)',
        9: '5(d)(iii) 5(e) 5(f)',
    },
    'OCR_H432_2020_NOVEMBER_01': {
        4: 'A 16(c) 22(a)',
        5: '16(d)(ii),16(d)(iii) 17(d) 18(c)(ii) 20(b)',
        6: '22(c)',
        7: '20(a)(i) 20(a)(ii) 20(a)(iii) 19(a) 19(b) 16(d)(i) 21(a)',
        3: '16(b)(ii),16(d)(ii),17(c),17(d),18(c)(ii),20(b),22(c) 16(c),22(a) 19(b),21(a),22(a) 16(b)(ii),17(d) 20(a)(i),20(a)(ii),20(a)(iii) 17(c),20(a)(ii),20(a)(iii)',
    },
    'OCR_H432_2020_NOVEMBER_02': {
        4: 'A 10 20(a) 22(b) 16(c) 17(a)(ii) 18(a)(i) 18(a)(ii)',
        5: '19(b) 19(c)(ii) 16(a) 22(a)',
    },
    'OCR_H432_2020_NOVEMBER_03': {
        4: '1(a)(i) 1(a)(ii) 1(b)(i) 1(b)(ii)',
        5: '1(c) 2 3(a)(i) 3(a)(ii)',
        6: '3(b) 4(a)(i) 4(a)(ii) 4(a)(iii) 4(a)(iv)',
        7: '4(b)(i) 4(b)(ii) 4(c)(i) 4(c)(ii) 5',
        8: '5(a) 5(b) 5(c) 5(d) 6(a) 6(b)',
        9: '6(c)',
    },
    'OCR_H432_2021_NOVEMBER_01': {
        4: 'A 17(b)(ii) 22(c)',
        5: '17(a) 16(c)(iii) 18(d) 20(c)(i) 21(b)(i) 21(b)(iii) 22(b)(ii) 21(a)(i) 21(a)(ii)',
        6: '19(a)(i) 19(a)(ii),19(b)(i) 19(b)(ii) 16(c)(iv) 18(e),18(f),22(b)(ii) 16(a),16(c)(iv),19(b)(ii)',
        3: '18(d),20(b)(i),20(b)(ii),20(c),22(b)(i),22(b)(ii),22(c) 17(b)(ii),22(c) 16(c)(iv) 17(a),17(b) 18(d),20(b)(ii),20(c),21(b)(i) 18,21,22 20(b),21(b)',
    },
    'OCR_H432_2021_NOVEMBER_02': {
        4: 'A 19(b) 21 16(a)(i) 16(b)(i) 16(d)(i) 16(d)(ii) 20(a)(i) 20(a)(iii)',
        5: '16(b)(ii) 17(b)(ii)',
    },
    'OCR_H432_2021_NOVEMBER_03': {
        4: '1(a) 1(b) 1(c) 1(d)',
        5: '1(e) 1(f) 2(a) 2(b)',
        6: '2(c) 2(d) 3(a) 3(b) 4(a) 4(c)(i) 4(c)(ii)',
        7: '5(a)(i) 5(a)(ii) 5(b)(i) 5(b)(ii) 5(b)(iii) 4(b) 5(c)',
        8: '1(c) 5(b)(iii)',
    },
}


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def target_list(text):
    """Read listed question parts, inheriting siblings in OCR's grouped headings."""
    targets = []
    question = None
    parent = ''
    for label in re.split(r'\s*(?:,|\band\b)\s*', text.replace('*', '')):
        label = re.sub(r'\s+', '', label)
        match = re.fullmatch(rf'(\d+)({PART})?', label)
        if match:
            question, part = match[1], match[2] or ''
            parent = part[:part.index(')') + 1] if part.count('(') > 1 else ''
        elif question and parent and re.fullmatch(r'\([ivx]+\)', label):
            part = parent + label
        else:
            raise ValueError(f'Unsupported OCR Chemistry heading {text!r}')
        targets.append({'q': question, 'part': part})
    return targets


def targets_for(paper, heading, units):
    if heading.startswith('Section '):
        letter = heading.split()[1]
        # The original H432/01, H432/02 and H032/01 booklets number Section A
        # 1–15, 1–15 and 1–20 respectively. H432/03 and H032/02 have no A/B split.
        boundary = {'H432/01': 15, 'H432/02': 15, 'H032/01': 20}[paper]
        numbers = sorted({int(unit['question_number']) for unit in units})
        return [{'section': letter, 'questions': [str(q) for q in numbers if (q <= boundary) == (letter == 'A')]}]
    return target_list(heading)


def verify_targets(paper_id, units, sections):
    for section in sections:
        for target in section['targets']:
            if not target.get('q'):
                if not target['questions']:
                    raise ValueError(f'{paper_id}: empty section {section["heading"]}')
                continue
            q, part = target['q'], target['part']
            candidates = [unit.get('part_label') or '' for unit in units if unit['question_number'] == q]
            if not any(not part or candidate == part or candidate.startswith(part + '(')
                       or (candidate and part.startswith(candidate + '(')) for candidate in candidates):
                raise ValueError(f'{paper_id}: no active printed unit for {q}{part} on {section["pages"]}')


def modern_headings(pdf, doc, paper_id):
    body = []
    for n, page in enumerate(doc, 1):
        for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
            for line in block['lines']:
                first = line['spans'][0]
                # OCR body headings have a distinct size and ink. Its smaller
                # prose, tables and contents don't establish an excerpt start.
                if first['size'] < 11.5 or first['color'] not in {0, 0x20234E}:
                    continue
                heading = ''.join(span['text'] for span in line['spans']).strip()
                if HEADING.match(heading) and '...' not in heading and len(heading) < 110:
                    body.append((heading, n, line['bbox'][1]))
    text = subprocess.run(['pdftotext', '-layout', '-f', '2', '-l', '4', str(pdf), '-'],
                          check=True, capture_output=True, text=True).stdout
    advertised = Counter((match[1], int(match[2])) for line in text.splitlines()
                         if (match := TOC_ENTRY.fullmatch(line)) and HEADING.match(match[1]))
    expected = Counter((heading, page) for heading, n, _ in body
                       if (page := CONTENTS_EXCEPTIONS.get((paper_id, heading, n),
                                                           n + CONTENTS_OFFSETS.get(paper_id, 0))) is not None)
    if advertised != expected:
        raise ValueError(f'{paper_id}: contents and headings disagree. Contents only: {advertised - expected}; body only: {expected - advertised}')
    return body


def candidate_responses(doc, headings):
    """Find labelled candidate images inside a printed question's body."""
    positions = {}
    for page in doc:
        lines = (line for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']
                 for line in block['lines'])
        captions = [line['bbox'] for line in lines
                    if EXEMPLAR_CAPTION.fullmatch(''.join(span['text'] for span in line['spans']).strip())]
        if captions:
            images = [image['bbox'] for image in page.get_image_info()
                      if image['bbox'][2] - image['bbox'][0] >= 75]
            positions[page.number + 1] = [(caption, image) for caption in captions for image in images
                                          if image[1] >= caption[3] - 2]
    responses = {}
    ordered = sorted(headings, key=lambda heading: (heading[1], heading[2]))
    stops = ordered[1:] + [('', len(doc), float('inf'))]
    for (heading, first, first_y), (_, last, last_y) in zip(ordered, stops):
        if not heading.startswith(('Question ', 'Questions ')):
            continue
        pages = []
        for n in range(first, last + 1):
            top = first_y if n == first else 0
            bottom = last_y if n == last else float('inf')
            # Both caption and image must be inside the same question body.
            if any(top <= caption[1] < bottom and image[3] <= bottom + 2
                   for caption, image in positions.get(n, ())):
                pages.append(n)
        if pages:
            responses[heading, first] = pages
    return responses


def scope(paper_id, code, pdf, doc, units):
    sections = []
    general_page = None
    responses = {}
    if paper_id in AUTUMN:
        general_page = 3
        headings = ((label, page) for page, labels in AUTUMN[paper_id].items() for label in labels.split())
    else:
        body = modern_headings(pdf, doc, paper_id)
        headings = ((heading, page) for heading, page, _ in body)
        responses = candidate_responses(doc, body)
    for heading, page in headings:
        if heading.startswith('Paper '):
            general_page = page
            continue
        if (paper_id, heading) in WITHDRAWN:
            continue
        corrected = CORRECTIONS.get((paper_id, page, heading))
        label = corrected or re.sub(r'^Questions?\s+', '', heading)
        if label in ('A', 'B'):
            label = f'Section {label} overview'
        title = label
        if corrected or not HEADING.match(heading) and not label.startswith('Section '):
            title = f'Question {label.replace(",", ", ")}'
        elif HEADING.match(heading):
            title = heading
        section = {'id': f's{len(sections) + 1}', 'heading': title,
                   'targets': targets_for(code, label, units),
                   'pages': [page, *CONTINUATIONS.get((paper_id, heading, page), [])], 'paras': []}
        if corrected:
            section['source_heading'] = heading
        if pages := responses.get((heading, page)):
            section['figures'] = [{'page': figure_page, 'kind': 'candidate_response'}
                                  for figure_page in pages]
        sections.append(section)
    for label, page, source_heading in PROSE_PARTS.get(paper_id, []):
        source_index = next(i for i, section in enumerate(sections)
                            if section['heading'] == source_heading and section['pages'][0] == page)
        sections.insert(source_index + 1, {'heading': f'Question {label}',
                                          'targets': targets_for(code, label, units),
                                          'pages': [page], 'paras': [], 'source_heading': source_heading})
    for index, section in enumerate(sections, 1):
        section['id'] = f's{index}'
    if general_page is None:
        raise ValueError(f'{paper_id}: missing paper overview')
    verify_targets(paper_id, units, sections)
    return general_page, sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--date', default=date.today().isoformat())
    args = parser.parse_args()
    audit = {}
    results = []
    for qualification in ('H032', 'H432'):
        inventory = read_json(INVENTORY / f'{qualification}-inventory.json')
        for entry in inventory['papers']:
            paper_id = entry['paper_id']
            source = entry['documents'].get('examiner_report')
            if not source:
                # The archive lists the 2017 H432 summary across the written
                # components. It does not identify component or question labels.
                if paper_id.startswith('OCR_H432_2017_'):
                    pdf = args.pdf_dir / '2017-H432-comment.pdf'
                    url, sha = SUMMARY_URL, SUMMARY_SHA
                    code = f'{qualification}/{entry["component"]}'
                    kind = 'qualification_summary'
                else:
                    reason = ('OCR assessment archive has no specimen commentary for these sample assessment materials.'
                              if entry['is_sample'] else 'OCR public assessment archive has the question paper and mark scheme but no examiner report for this component.')
                    if paper_id.startswith(('OCR_H032_2016_', 'OCR_H032_2017_')):
                        year = entry['year']
                        filename = '324357-examiners-report.pdf' if year == 2016 else '508604-h032-examiners-report-june.pdf'
                        reason += f' A third-party mirror lists the OCR Report to Centres. OCR’s public PDF at /Images/{filename} returns 404.'
                    audit[paper_id] = {'status': 'not_found', 'reason': reason, 'search_url': ARCHIVE}
                    continue
            else:
                pdf = args.pdf_dir / f'{paper_id}.pdf'
                url, sha = source['url'], source['sha256']
                code = f'{qualification}/{entry["component"]}'
                kind = 'examiner_report'
            if hashlib.sha256(pdf.read_bytes()).hexdigest() != sha:
                raise ValueError(f'{paper_id}: SHA-256 differs from verified source inventory')
            pack = read_json(ROOT / f'data/packs/chem/{paper_id}.json')
            paper, = pack['papers']
            with fitz.open(pdf) as doc:
                cover = ' '.join(doc[0].get_text().split())
                if kind == 'qualification_summary':
                    if 'Examiner comment summary' not in cover or '(H432)' not in cover or 'OCR 2017' not in cover:
                        raise ValueError(f'{paper_id}: mismatched combined summary identity')
                    general_page, sections = None, []
                    reason = ('OCR lists a June 2017 H432 examiner comment summary across components. '
                              'Its entries lack printed components and question numbers. '
                              'The separately identified Report to Centres is not on the public OCR archive and its OCR URL returns 404.')
                else:
                    series = 'Summer' if entry['series'] == 'June' else 'Autumn'
                    if code not in cover or f'{series} {entry["year"]}' not in cover or 'CHEMISTRY A' not in cover:
                        raise ValueError(f'{paper_id}: mismatched OCR report cover: {cover}')
                    if paper.get('examiner_report_url') != url:
                        raise ValueError(f'{paper_id}: active source differs from verified inventory')
                    general_page, sections = scope(paper_id, code, pdf, doc, pack['questions'])
                    reason = 'Verified OCR report identity and the question or part links against the printed paper labels.'
                status = 'page_only' if sections else 'pdf_only'
                report = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                          'subject_id': paper['subject_id'], 'source_url': url, 'source_sha256': sha,
                          'source_pages': len(doc), 'extracted_on': args.date,
                          'review_status': 'model_reviewed', 'coverage_status': status,
                          'source_kind': kind, 'general': {'pages': [general_page] if general_page else [], 'paras': []},
                          'sections': sections}
                audit[paper_id] = {'status': 'verified_published', 'source_url': url, 'search_url': ARCHIVE,
                                   'source_kind': kind, 'source_pages': len(doc), 'source_sha256': sha,
                                   'coverage_status': status, 'reason': reason}
                if suffixes := UNDISCUSSED.get(paper_id):
                    ids = [f'{paper_id}_{suffix}' for suffix in suffixes.split()]
                    if set(ids) - {q['question_id'] for q in pack['questions']}:
                        raise ValueError(f'{paper_id}: reviewed omissions must identify active scored units')
                    report['verified_undiscussed_question_ids'] = ids
                    audit[paper_id]['verified_undiscussed_question_ids'] = ids
                if paper_id == 'OCR_H432_2020_NOVEMBER_01':
                    audit[paper_id]['unresolved_scope_notes'] = {
                        f'{paper_id}_Q16_a': 'OCR names 16(a) on PDF page 3 in a level-of-response bullet. '
                        'The booklet marks 16(a) as one mark, and the detailed report names 16(c) on page 4.'
                    }
                results.append((ROOT / f'data/reports/chem/{paper_id}.json', report))
    for path, report in results:
        write_json(path, report)
    write_json(ROOT / 'data/imports/reports/chemistry-source-audit.json', {'papers': audit})
    print(f'Wrote {len(results)} reports and {len(audit)} audited paper records')


if __name__ == '__main__':
    main()

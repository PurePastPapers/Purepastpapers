#!/usr/bin/env python3
"""Map verified Pearson sample-answer commentary to active 8MA0/9MA0 specimens.

The input directory contains the Pure and Applied commentary PDFs saved as
maths-sample-Pure.pdf and maths-sample-Applied.pdf, and the original specimen
PDFs from Pearson's SAM ZIP as maths-sam-8MA0-qp.pdf and maths-sam-9MA0-qp.pdf.
"""
import argparse
from collections import defaultdict
from datetime import date
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE_URL = 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Mathematics/2017/Teaching%20and%20learning%20materials/'
SOURCES = {
    'Pure': '7618fd07ed36c2efc0f8b7adec8156627e9063d0f59991ca0749c580750bf666',
    'Applied': '51c0fec2b1ef06970ccb8d671fc2015f136eb1a462f3ecdf3c9e9d72e2dc3b24',
}
# Physical page ranges of the labelled AS/A-level specimen components.
COMPONENTS = {
    '8MA0_SAMPLE_01': ('Pure', 7, 96),
    '8MA0_SAMPLE_02': ('Applied', 7, 55),
    '9MA0_SAMPLE_01': ('Pure', 97, 179),
    '9MA0_SAMPLE_02': ('Pure', 180, 259),
    '9MA0_SAMPLE_03': ('Applied', 56, 114),
}
EXEMPLAR_QUESTION = re.compile(r'^\s*Exemplar question (\d+)\s*$', re.M | re.I)
TOTAL = re.compile(r'\(?Total for Question\s+(\d+)\s+is\s+(\d+)\s+marks?\)?', re.I)
COMMENTS = re.compile(r'^\s*Examiner Comments?\s*:', re.M | re.I)
FURNITURE = re.compile(r'do not write in this area|question \d+ continued|turn over|'
                       r'[a-z]\d+[a-z]\d+|pearson edexcel level 3[^\n]+|issue 1[^\n]+')


def verified_pages(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f'{path.name}: unexpected source checksum')
    text = subprocess.run(['pdftotext', '-layout', str(path), '-'],
                          check=True, capture_output=True, text=True).stdout
    return text.rstrip('\f').split('\f')


def comparable(text):
    return re.sub(r'[^a-z0-9]+', '', FURNITURE.sub('', text.lower()))


def original_question(pages, units, number, marks):
    first, last = min(region['page'] + unit['provenance']['question_page_offset'] for unit in units
                      for region in unit['provenance']['source_regions']), max(
                          region['page'] + unit['provenance']['question_page_offset'] for unit in units
                          for region in unit['provenance']['source_regions'])
    # The source crop ledger can end before the printed total on the answer page.
    text = '\n'.join(pages[first - 1:last + 6])
    start = re.search(rf'^\s*{number}\.\s', text, re.M)
    end = TOTAL.search(text, start.end()) if start else None
    if not start or not end or end.groups() != (number, str(marks)):
        raise ValueError(f'Could not verify specimen question {number} with {marks} marks')
    return comparable(text[start.start():end.start()])


def scoped_links(exemplars, first, last, originals, units, paper_id):
    starts = [(number, match[1]) for number, page in enumerate(exemplars[first - 1:last], first)
              if (match := EXEMPLAR_QUESTION.search(page))]
    if [number for _, number in starts] != list(units):
        raise ValueError(f'{paper_id}: specimen question sequence differs')
    sections = []
    ends = [page for page, _ in starts[1:]] + [last + 1]
    for (start, number), stop in zip(starts, ends, strict=True):
        span = exemplars[start - 1:stop - 1]
        full_text = '\n'.join(span)
        heading = EXEMPLAR_QUESTION.search(full_text)
        end = TOTAL.search(full_text, heading.end())
        marks = sum(unit['marks'] for unit in units[number])
        if not end or end.groups() != (number, str(marks)):
            raise ValueError(f'{paper_id}: question {number} exemplar tariff differs')
        provided = comparable(full_text[heading.end():end.start()])
        expected = original_question(originals, units[number], number, marks)
        # Paper 2 Q6's table is laid out differently, but the worked example and
        # three statements are identical. Its prompts and marks were checked by eye.
        minimum = 0.79 if (paper_id, number) == ('EDX_9MA0_SAMPLE_02', '6') else 0.88
        if SequenceMatcher(None, provided, expected, autojunk=False).ratio() < minimum:
            raise ValueError(f'{paper_id}: question {number} exemplar text differs')
        pages = [page for page, text in enumerate(span, start) if COMMENTS.search(text)]
        if not pages:
            raise ValueError(f'{paper_id}: no examiner commentary for question {number}')
        sections.append({'id': f's{number}', 'heading': f'Question {number}',
                         'targets': [{'q': number, 'part': ''}], 'pages': pages, 'paras': []})
    return sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--date', default=date.today().isoformat())
    args = parser.parse_args()
    documents = {kind: verified_pages(args.pdf_dir / f'maths-sample-{kind}.pdf', sha) for kind, sha in SOURCES.items()}
    audits = {}
    reports = {}
    for component, (kind, first, last) in COMPONENTS.items():
        paper_id = 'EDX_' + component
        qualification = component[:4]
        pack = json.loads((ROOT / f'data/packs/maths/{paper_id}.json').read_text())
        originals = verified_pages(args.pdf_dir / f'maths-sam-{qualification}-qp.pdf',
                                   pack['questions'][0]['provenance']['original_question_source_sha256'])
        units = defaultdict(list)
        for unit in pack['questions']:
            units[unit['question_number']].append(unit)
        doc = documents[kind]
        sections = scoped_links(doc, first, last, originals, units, paper_id)
        url = f'{BASE_URL}AS_and_A_level_Maths_SAMs_Exemplar_answers_with_examiner_comments_{kind}.pdf'
        reports[paper_id] = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                             'subject_id': pack['papers'][0]['subject_id'], 'source_url': url,
                             'source_sha256': SOURCES[kind], 'source_pages': len(doc), 'extracted_on': args.date,
                             'review_status': 'model_reviewed', 'coverage_status': 'page_only',
                             'source_kind': 'sample_commentary', 'sections': sections}
        audits[paper_id] = {'status': 'verified_published', 'source_url': url, 'source_sha256': SOURCES[kind],
                            'source_pages': len(doc), 'source_kind': 'sample_commentary',
                            'reason': 'Pearson’s exemplar answer commentary on the 2017 SAM trial. Original component, question prompts and marks verified against the active specimen.'}
    for paper_id, report in reports.items():
        path = ROOT / f'data/reports/maths/{paper_id}.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    path = ROOT / 'data/imports/reports/maths-specimen-source-audit.json'
    path.write_text(json.dumps({'papers': audits}, ensure_ascii=False, indent=2) + '\n')
    print(f'Verified {sum(len(report["sections"]) for report in reports.values())} specimen questions across {len(reports)} components')


if __name__ == '__main__':
    main()

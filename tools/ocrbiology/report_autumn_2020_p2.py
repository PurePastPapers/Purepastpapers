"""Rebuild OCR H420/02 Autumn 2020 feedback for the active Practice cards.

Run from the repository root:
python -m tools.ocrbiology.report_autumn_2020_p2 /path/to/OCR-report.pdf
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import fitz

from tools.boards.common.packs import ROOT, write_json

PAPER = 'OCR_H420_2020_NOVEMBER_02'
SOURCE_SHA256 = '1c3ab4756ddb8be99a55447c2365c6c085fc44d72cb7db8fe4ad615f85e90448'
SCOPES = (
    ('4', '', {4: 'In question 4 many candidates thought C was a lymphocyte'}),
    ('17', '(b)(ii)', {5: 'Presenting results 17(b)(ii) Few candidates'}),
    ('22', '(c)(ii)', {
        10: '22(c)(ii) The mark scheme for this question',
        11: '22(c)(ii): Any named type of immunity',
    }),
)


def read_json(path):
    return json.loads(path.read_text())


def page_text(pdf, number):
    return ' '.join(pdf[number - 1].get_text(sort=True).split())


def rebuild(source):
    inventory = read_json(ROOT / 'data/imports/ocrbiology/inventory.json')
    document = next(row for row in inventory['papers'] if row['paper_id'] == PAPER)['documents']['examiner_report']
    if sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256 or document['sha256'] != SOURCE_SHA256:
        raise ValueError('OCR report PDF does not match the reviewed publisher revision')
    pack = read_json(ROOT / f'data/packs/ocrbiology/{PAPER}.json')
    available = {(q['question_number'], q.get('part_label', '')) for q in pack['questions']}
    with fitz.open(source) as pdf:
        if len(pdf) != 13 or 'H420/02 Autumn 2020 series' not in page_text(pdf, 1):
            raise ValueError('Expected the 13-page H420/02 Autumn 2020 report')
        if 'Paper 2 series overview' not in page_text(pdf, 3):
            raise ValueError('Paper overview boundary changed')
        sections = []
        for index, (number, part, evidence) in enumerate(SCOPES, start=1):
            if (number, part) not in available:
                raise ValueError(f'Unknown Practice card {number}{part}')
            for page, phrase in evidence.items():
                if phrase not in page_text(pdf, page):
                    raise ValueError(f'Could not verify {number}{part} on report page {page}')
            sections.append({
                'id': f's{index}', 'heading': f'Question {number}{part}',
                'targets': [{'q': number, 'part': part}], 'pages': list(evidence), 'paras': [],
            })
        report = {
            'format': 'examiner-report-text-v1', 'paper_id': PAPER,
            'subject_id': pack['papers'][0]['subject_id'], 'coverage_status': 'page_only',
            'source_url': document['url'], 'source_pages': len(pdf), 'source_sha256': SOURCE_SHA256,
            'extracted_on': '2026-12-03', 'source_host': 'publisher', 'review_status': 'model_reviewed',
            'general': {'pages': [3], 'paras': []}, 'sections': sections,
        }
    for directory in ('data/imports/ocrbiology/reports', 'data/reports/ocrbiology'):
        write_json(ROOT / directory / f'{PAPER}.json', report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    rebuild(parser.parse_args().source)

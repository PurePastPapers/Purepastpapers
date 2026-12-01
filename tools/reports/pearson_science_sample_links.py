#!/usr/bin/env python3
"""Add exact links to Pearson’s Biology A and Physics specimen commentaries."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE_URL = 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/'
SOURCES = {
    'biology': ('biology-a/2015/teaching-and-learning-materials/A-level-Biology-A-Salters-Nuffield_Exemplars-with-Commentaries.pdf',
                'd274d23fecffb6f262eb7e1393552b29e88387a2954b57dad6f74c3e59f31ccb'),
    'physics': ('Physics/2015/teaching-and-learning-materials/A-level-Physics_Exemplars-with-Commentaries.pdf',
                'faea92deed5d7959f842cfee4a36891026577e3da7556213a9484bf9ae021bd7'),
}
# The exemplar booklets renumber the sample questions within each paper. The
# table uses the original printed question numbers in the active specimen.
# Adjacent parts on the same candidate response page may share a page link.
PAGES = {
    'EDX_9BN0_SAMPLE_01': ('biology', {
        '9(a)': 7, '9(b)': 9, '10(a)(i)': 14, '10(a)(ii)': 15,
    }),
    'EDX_9BN0_SAMPLE_02': ('biology', {'8(b)': 22, '8(c)': 23}),
    'EDX_9BN0_SAMPLE_03': ('biology', {'5(a)': 30, '5(b)': 31, '5(d)': 33}),
    'EDX_9PH0_SAMPLE_01': ('physics', {
        '14(a),14(b)': 7, '15(a)': 14, '15(b)': 16, '15(c)': 18,
        '18(a)': 22, '18(b)': 23, '18(c)': 25,
    }),
    'EDX_9PH0_SAMPLE_02': ('physics', {
        '15': 30, '18(a)': 37, '18(b)': 40, '20(a)': 46, '20(b)': 49,
        '20(c)(i)': 51, '20(c)(ii)': 52,
    }),
    'EDX_9PH0_SAMPLE_03': ('physics', {
        '3(a)(i),3(a)(ii)': 57, '3(b)': 60, '7(a)(i),7(a)(ii)': 65,
        '7(b)(i),7(b)(ii)': 67, '7(c)': 70, '11(a)': 75, '11(b)': 76,
        '11(c)(i),11(c)(ii)': 80, '13(a)': 91, '13(b)(i),13(b)(ii)': 93,
    }),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True, help='contains biology-exemplar.pdf and physics-exemplar.pdf')
    parser.add_argument('--date', default=date.today().isoformat())
    args = parser.parse_args()
    sources = {}
    for subject, (path, sha) in SOURCES.items():
        pdf = args.pdf_dir / f'{subject}-exemplar.pdf'
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != sha:
            raise ValueError(f'{subject}: official exemplar PDF checksum changed')
        text = subprocess.run(['pdftotext', '-layout', str(pdf), '-'],
                              capture_output=True, text=True, check=True).stdout
        sources[subject] = BASE_URL + path, sha, text.rstrip('\f').split('\f')
    audit = {}
    for paper_id, (subject, sections_by_label) in PAGES.items():
        url, sha, pages = sources[subject]
        pack = json.loads((ROOT / 'data/packs' / subject / f'{paper_id}.json').read_text())
        units = {(unit['question_number'], unit.get('part_label', '')) for unit in pack['questions']}
        sections = []
        for index, (labels, page) in enumerate(sections_by_label.items(), 1):
            if not re.search(r'\bExaminer comments\b', pages[page - 1], re.I):
                raise ValueError(f'{paper_id}: page {page} has no examiner comments')
            targets = []
            for label in labels.split(','):
                question, part = re.fullmatch(r'(\d+)((?:\([a-z]+\))*)', label).groups()
                if (question, part) not in units:
                    raise ValueError(f'{paper_id}: unknown exact specimen target {label}')
                targets.append({'q': question, 'part': part})
            heading = 'Question ' + labels.replace(',', ' and ')
            sections.append({'id': f's{index}', 'heading': heading, 'targets': targets,
                             'pages': [page], 'paras': []})
        report = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                  'subject_id': pack['papers'][0]['subject_id'], 'source_url': url,
                  'source_sha256': sha, 'source_pages': len(pages), 'extracted_on': args.date,
                  'review_status': 'model_reviewed', 'coverage_status': 'page_only',
                  'source_kind': 'sample_commentary', 'sections': sections}
        path = ROOT / 'data/reports' / subject / f'{paper_id}.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        audit[paper_id] = {'status': 'verified_published', 'source_url': url, 'source_sha256': sha,
                           'source_pages': len(pages), 'source_kind': 'sample_commentary',
                           'reason': 'Publisher commentary on selected original specimen parts. Verified the exemplar prompt and precisely matched the active printed question before mapping the commentary pages.'}
    path = ROOT / 'data/imports/reports/pearson-science-specimen-source-audit.json'
    path.write_text(json.dumps({'papers': audit}, ensure_ascii=False, indent=2) + '\n')
    print(f'Verified commentary pages for {len(audit)} A-level science specimen components')


if __name__ == '__main__':
    main()

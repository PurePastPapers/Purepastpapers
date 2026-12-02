#!/usr/bin/env python3
"""Verify and link the archived AQA GCSE Psychology June 2019 reports."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from aqa_page_links import canonical, printed_labels

ROOT = Path(__file__).resolve().parents[2]
AUDIT = Path('data/imports/reports/aqa-gap-source-audit.json')
ARCHIVE_INDEX = 'https://www.papersdaddy.com/aqa/gcse/psychology-8182/2019-june'
HEAD = re.compile(r'(?im)^\s*Question\s+(\d+(?:\.\d+)?)\s*$')
UNDISCUSSED = {'1': set(), '2': {'1.1', '1.2', '1.3', '6'}}


def load(path):
    return json.loads(path.read_text())


def pages(path):
    text = subprocess.check_output(['pdftotext', '-layout', str(path), '-'], text=True)
    return text.rstrip('\f').split('\f')


def write(path, data, indent=1):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=indent) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', required=True, type=Path)
    parser.add_argument('--checked-at', default='2026-12-01')
    args = parser.parse_args()
    audit_path = ROOT / AUDIT
    audit = load(audit_path)
    for component in ('1', '2'):
        paper_id = f'AQA_8182_2019_JUNE_P{component}'
        pack = load(ROOT / f'data/packs/gcsepsych/{paper_id}.json')
        questions = pack['questions']
        evidence = audit['papers'][paper_id]
        archive = evidence['mirror_evidence']
        report_file = args.pdf_dir / f'AQA-8182{component}-WRE-JUN19.pdf'
        question_file = args.pdf_dir / f'AQA-8182{component}-QP-JUN19.pdf'
        report_checksum = hashlib.sha256(report_file.read_bytes()).hexdigest()
        question_checksum = hashlib.sha256(question_file.read_bytes()).hexdigest()
        if report_checksum != archive['source_sha256']:
            raise ValueError(f'{paper_id}: archived report PDF differs from the reviewed copy')
        if {unit['provenance']['question_source_sha256'] for unit in questions} != {question_checksum}:
            raise ValueError(f'{paper_id}: question PDF differs from the source used by the pack')
        report_pages = pages(report_file)
        cover = report_pages[0]
        if not all(text.lower() in cover.lower() for text in (
            f'8182/{component}', 'June 2019', 'GCSE', 'Psychology', 'Report on the Examination',
        )):
            raise ValueError(f'{paper_id}: wrong cover or examiner report identity')
        available_labels = printed_labels(pages(question_file))
        sections, excluded = [], []
        for unit in questions:
            label = unit['question_number']
            if canonical(label) not in available_labels:
                raise ValueError(f'{paper_id}: source question has no printed label for {label}')
            matches = [n for n, page in enumerate(report_pages, 1) if label in HEAD.findall(page)]
            if not matches and label in UNDISCUSSED[component]:
                excluded.append(unit['question_id'])
                continue
            if len(matches) != 1 or label in UNDISCUSSED[component]:
                raise ValueError(f'{paper_id}: expected one reviewed heading for {label}, found {matches}')
            # These decimal identifiers are the runtime question_number field on the active units.
            sections.append({
                'id': f'q{label.replace(".", "-")}', 'heading': f'Question {label}',
                'targets': [{'q': label}], 'pages': matches, 'paras': [], 'figures': [],
            })
        if len(excluded) != len(UNDISCUSSED[component]):
            raise ValueError(f'{paper_id}: verified omitted units differ from the active pack')
        report = {
            'format': 'examiner-report-text-v1', 'paper_id': paper_id,
            'subject_id': pack['papers'][0]['subject_id'], 'source_url': archive['url'],
            'source_sha256': report_checksum, 'source_pages': len(report_pages), 'extracted_on': args.checked_at,
            'review_status': 'model_reviewed', 'coverage_status': 'page_only',
            'source_kind': 'examiner_report', 'source_host': 'public_archive',
            'general': {'pages': [3], 'paras': []}, 'sections': sections,
        }
        if excluded:
            report['verified_undiscussed_question_ids'] = excluded
        write(ROOT / f'data/reports/gcsepsych/{paper_id}.json', report, indent=2)
        scope = {'full_question': len(sections), 'none': len(excluded)}
        evidence.update({
            'status': 'verified_published', 'checked_at': args.checked_at,
            'source_url': archive['url'], 'source_sha256': report_checksum, 'source_pages': len(report_pages),
            'source_kind': 'examiner_report', 'coverage_before': 'no_report', 'coverage_after': 'page_only',
            'scoped_cards': scope, 'scoped_units': scope, 'question_source_sha256': question_checksum,
            'verified_undiscussed_question_ids': excluded, 'independent_archive_index': ARCHIVE_INDEX,
            'reason': 'The AQA-authored report is available from a public archive. A separate public archive '
                      'lists the same component and WRE filename. No live AQA-hosted PDF was found. '
                      'Every linked question heading was checked against the checksum-matched booklet.',
        })
        print(f'{paper_id}: {len(sections)} exact page links, {len(excluded)} verified omissions')
    write(audit_path, audit)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Build page links to OCR's J411 specimen candidate-style answers.

Each entry is scoped against the prompt printed in the linked specimen question
paper, with the stimulus and study checked for source-dependent questions.
"""
import argparse
from datetime import date
import json
from pathlib import Path

import fitz

from ocr_pages import ROOT, checksum, read_json, source_path, check_pack_sources, include_verified_omissions


# Title, route, pinned publisher source and tuples of printed label, commentary
# pages and response start pages (zero response pages means the pages coincide).
SOURCES = {
    'OCR_J411_SAMPLE_14': [
        (
            'Crime and punishment', 'CRIME',
            '369862-crime-and-punishment-c.-1250-present-candidate-style-answers.pdf',
            '3774d717316001fe1c080b3f92a1433734bf80922eb345e4b64e2e629a3c61d3',
            [('1', [5], []), ('2', [6, 7], []), ('3', [8, 9], []),
             ('4', [10, 11], []), ('5', [12, 13], [])],
        ),
        (
            'The Norman conquest', 'NORMAN',
            '369894-the-norman-conquest-1065-1087-candidate-style-answers.pdf',
            '61223f5a53dfedaee6291f2bb378e861801b341e9cc2e53e46fae161322fa4f5',
            # Physical page 8 prints Question 8 and the golden-age prompt.
            # Its table of contents mistakenly calls that Question 9.
            [('6(a)', [4], []), ('6(b)', [5], []), ('7', [6, 7], []), ('8', [8, 9], [])],
        ),
    ],
    'OCR_J411_SAMPLE_21': [
        (
            'History Around Us', 'HAU',
            '386188-history-around-us-candidate-style-answers.pdf',
            'e24644bad71351bb59359f4e87ce4cada81c7a8248f931896345fc8defe497e4',
            [('1', [4, 5, 7], [4, 6]), ('2', [9, 11], [8, 10]), ('3', [13, 14, 15], [12, 14])],
        ),
    ],
    'OCR_J411_SAMPLE_33': [
        (
            'Viking Expansion', 'VIKING',
            '376306-viking-expansion-c.-750-c.-1050-candidate-style-answers.pdf',
            '65aca624701dc493e5f45b9dc8130ea46e91ce2d6e0a2084030e21d8e1365ffa',
            [('2', [4, 5], []), ('3', [6, 7], []), ('5', [9], [8, 9])],
        ),
        (
            'Living under Nazi rule', 'NAZI',
            '369893-living-under-nazi-rule-1933-1945-candidate-style-answers.pdf',
            '1b519936aa0ec06596477094d94833a9614408928a3e6aa6bf42281ed8d450e1',
            [('6', [4], []), ('7', [5, 6], []), ('9', [7, 8], [])],
        ),
    ],
}


def commentary_document(path, title, route, filename, expected_sha, entries, questions):
    if checksum(path) != expected_sha:
        raise ValueError(f'{filename}: publisher source differs from the reviewed version')
    with fitz.open(path) as document:
        cover = " ".join(document[0].get_text().split())
        if not all(marker.casefold() in cover.casefold() for marker in ('Candidate Style Answers', 'J411', title)):
            raise ValueError(f'{filename}: publisher cover does not match the reviewed study')
        source = {
            'source_url': f'https://www.ocr.org.uk/Images/{filename}',
            'source_pages': len(document),
            'source_sha256': expected_sha,
        }
        sections = []
        for label, pages, response_pages in entries:
            number, _, suffix = label.partition('(')
            part = '(' + suffix if suffix else ''
            if not any(q['question_number'] == number and q['route'] == route
                       and (not part or q.get('part_label') == label) for q in questions):
                raise ValueError(f'{filename}: no active specimen card for {label}')
            if 'Examiner commentary' not in document[pages[0] - 1].get_text():
                raise ValueError(f'{filename}: page {pages[0]} must start at the verified commentary')
            section = {
                'heading': f'Question {label}',
                'targets': [{'q': number, 'part': part, 'route': route}],
                'pages': pages,
                'paras': [],
            }
            if response_pages:
                section['figures'] = [{'page': page, 'kind': 'candidate_response'} for page in response_pages]
            sections.append(section)
    return source, sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--extracted-on', default=date.today().isoformat())
    args = parser.parse_args()
    for paper_id, documents in SOURCES.items():
        pack = read_json(ROOT / f'data/packs/gcsehist/{paper_id}.json')
        questions = pack['questions']
        check_pack_sources(paper_id, questions, source_path(args.pdf_dir, paper_id, 'paper'),
                           source_path(args.pdf_dir, paper_id, 'scheme'))
        report = {
            'format': 'examiner-report-text-v1',
            'paper_id': paper_id,
            'subject_id': pack['papers'][0]['subject_id'],
            'coverage_status': 'page_only',
            'source_kind': 'sample_commentary',
            'extracted_on': args.extracted_on,
            'review_status': 'model_reviewed',
            'general': {'pages': [], 'paras': []},
            'sections': [],
        }
        for index, details in enumerate(documents):
            kind = 'secondary-specimen' if index else 'specimen'
            source, sections = commentary_document(source_path(args.pdf_dir, paper_id, kind), *details, questions)
            if index:
                report.setdefault('sources', []).append(source)
                for section in sections:
                    section['source_url'] = source['source_url']
            else:
                report.update(source)
            report['sections'].extend(sections)
        for number, section in enumerate(report['sections'], start=1):
            section['id'] = f's{number}'
        include_verified_omissions(report, questions)
        path = ROOT / f'data/reports/gcsehist/{paper_id}.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(f"{paper_id}: {len(report['sections'])} scoped sections")


if __name__ == '__main__':
    main()

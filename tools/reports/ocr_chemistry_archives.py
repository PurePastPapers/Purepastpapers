#!/usr/bin/env python3
"""Apply verified question-page links from archived OCR Chemistry A reports."""

import argparse
import hashlib
from pathlib import Path

import fitz

from chemistry_links import ARCHIVE, ROOT, SUMMARY_URL, read_json, target_list, verify_targets, write_json

SOURCE = {
    (2016, 'H032'): ('H032_2016_PAPA.pdf',
                    'https://pastpapers.papacambridge.com/directories/OCR/OCR-pastpapers/upload/324357-examiners-report.pdf',
                    '406dde864ab8d3b2728e595ea16655a5f37868200e01aa1ed4958be053803ff4',
                    'https://xtrapapers.co/papers/ocr/as-and-a-level/chemistry-a-h032-h432-2015/as-level/2016-june-series/324357-examiners-report.pdf/raw',
                    '45ac6314f6d43cafe1f8e1ee6b11298444ea7953dc933148a820ec52cb3e1091'),
    (2017, 'H032'): ('AS_PAPA.pdf',
             'https://pastpapers.papacambridge.com/directories/OCR/OCR-pastpapers/upload/508604-h032-examiners-report-june.pdf',
             '770362f365c8f23493d7185e9fce90212d76704381768321a1206466803efc3b',
             'https://xtrapapers.co/papers/ocr/as-and-a-level/chemistry-a-h032-h432-2015/as-level/2017-june-series/508604-h032-examiners-report-june.pdf/raw',
             '42fe0018440b401570c5bef59559bcbba9b5ec08d2b2489c582a9eea268b361c'),
    (2017, 'H432'): ('OCR_2017_REPORT_TO_CENTRES.pdf',
             'https://acechemistry.co.uk/papers/gce/ocr/2017/507779-h432-examiners-report-june.pdf',
             '2d0f7e2835a376412ba5af8a69281462295a03c5672a53f8bdb03062860b3c97',
             'https://pastpapers.papacambridge.com/directories/OCR/OCR-pastpapers/upload/507779-h432-examiners-report-june.pdf',
             '2d0f7e2835a376412ba5af8a69281462295a03c5672a53f8bdb03062860b3c97'),
}

# Page ranges follow the component headings in the body, which differ from the H432 contents page.
# References split by a space have individual comments; comma-separated references share one.
PAGES = {
    (2016, 'H032/01'): {
        4: '1,5,7,10,12,13,14,17,18,19,20 3,4,6,9,11,15 2 3 4 6 8 9 11 15',
        5: '16 21(a) 21(b)(i) 21(b)(ii) 21(c)(i) 21(c)(ii) 22(a) 22(b)(i) 22(b)(ii) 22(b)(iii) 22(c) 22(d)',
        6: '23(a)(i) 23(a)(ii) 23(b) 23(c)(i) 23(c)(ii) 24(a) 24(b) 24(c)',
        7: '25(a) 25(b) 26(a)(i) 26(a)(ii) 26(b) 26(c)(i) 26(c)(ii)',
    },
    (2016, 'H032/02'): {
        8: '1(a)(i) 1(a)(ii) 1(b)(i) 1(b)(ii) 1(c)(i)',
        9: '1(c)(ii) 1(d) 2(a) 2(b) 2(c) 3(a)(i) 3(a)(ii) 3(a)(iii)',
        10: '3(b) 3(c) 4(a)(i) 4(a)(ii) 4(b) 4(c) 5(a)(i)',
        11: '5(a)(ii) 5(b)(i) 5(b)(ii) 5(c) 6(a) 6(b) 6(c)(i) 6(c)(ii)',
        12: '6(d) 7',
    },
    (2017, 'H032/01'): {
        6: '1 2 3 4',
        7: '5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20',
        8: '21(a)(i) 21(a)(ii) 21(b)(i) 21(b)(ii) 22(a)(i) 22(a)(ii) 22(b)',
        9: '22(c)(i) 22(c)(ii) 22(c)(iii) 22(c)(iv) 23(a) 23(b) 23(c)',
        10: '24(a) 24(b)(i) 24(b)(ii) 24(c)(i) 24(c)(ii) 25(a)(i)',
        11: '25(a)(ii) 25(b)',
    },
    (2017, 'H032/02'): {
        12: '1(a)(i) 1(a)(ii) 1(a)(iii)',
        13: '1(b)(i) 1(b)(ii) 1(b)(iii) 1(c)(i) 1(c)(ii) 2 3(a)(i)',
        14: '3(a)(ii) 3(b)(i) 3(b)(ii) 3(c) 4(a) 4(b)(i) 4(b)(ii) 4(c)',
        15: '5(a) 5(b)(i) 5(b)(ii) 5(c) 5(d)(i) 5(d)(ii) 5(d)(iii) 5(d)(iv) 5(d)(v) 5(d)(vi)',
        16: '6(a)(i) 6(a)(ii) 6(b)',
    },
    (2017, 'H432/01'): {
        6: '2,3,5 11 16(a) 16(b)',
        7: '16(c)(i) 16(c)(ii) 17(a) 17(b) 17(c)(i) 17(c)(ii) 17(d)(i) 17(d)(ii)',
        8: '18(a) 18(b)(i) 18(b)(ii) 18(b)(iii) 18(b)(iv) 19(a) 19(b)',
        9: '19(c) 20(a) 20(b)(i) 20(b)(ii) 21(a) 21(b) 21(c)(i) 21(c)(ii)',
        10: '22(a)(i) 22(a)(ii) 22(b) 22(c) 23(a)(i) 23(a)(ii) 23(b)',
    },
    (2017, 'H432/02'): {
        11: '1 2 3 4 5',
        12: '6 7 8 9 10 11 12 13 14 15',
        13: '16(a) 16(b)(i) 16(b)(ii) 16(b)(iii) 16(c) 16(d)(i)',
        # The report prints (d)(iii), (d)(iv), (d)(iv). The booklet shows
        # two structures in (ii), a mechanism in (iii), and the major product in (iv).
        14: '16(d)(ii) 16(d)(iii) 16(d)(iv) 16(e)(i) 16(e)(ii) 17(a)(i) 17(a)(ii)',
        15: '17(b)(i) 17(b)(ii) 17(c)(i) 17(c)(ii)',
        # The report prints 18(a)(vi) for the biodegradable polymer in (iv).
        16: '18(a)(i) 18(a)(ii) 18(a)(iii) 18(a)(iv) 18(b)(i) 18(b)(ii) 19(a)',
        17: '19(b)(i) 19(b)(ii) 19(c)(i) 19(c)(ii) 19(d) 20(a) 20(b)',
        18: '20(c) 21',
    },
    (2017, 'H432/03'): {
        19: '1(a) 1(b) 1(c)',
        20: '1(d) 1(e) 2(a)',
        21: '2(b) 2(c) 2(d)(i) 2(d)(ii) 2(d)(iii) 3(a)(i) 3(a)(ii)',
        22: '3(b) 3(c)(i) 3(c)(ii) 4(a)(i) 4(a)(ii)',
        23: '4(b)(i) 4(b)(ii) 4(c)(i) 4(c)(ii) 5(a)(i) 5(a)(ii)',
        24: '5(a)(iii) 5(a)(iv) 5(b)',
    },
}

CONTINUES = {
    (2016, 'H032/01'): {'22(d)'},
    (2017, 'H032/01'): {'22(b)', '23(c)'},
    (2017, 'H432/02'): {'17(a)(ii)', '17(c)(ii)'},
    (2017, 'H432/03'): {'3(a)(ii)', '4(a)(ii)', '5(a)(ii)'},
}

ALIGNMENT_NOTES = {
    (2016, 'H032/02'): (
        'PDF page 8 prints Q1(b) for the second ionisation energy equation in booklet Q1(b)(i). '
        'PDF page 9 prints Q3(a) for the comparison of sigma and pi bonds in booklet Q3(a)(i).'
    ),
    (2017, 'H432/02'): (
        'PDF page 14 references Q16(d)(ii), (iii) and (iv) in the written order. '
        'The first two printed paragraph labels are each one part ahead of the booklet. '
        'PDF page 16 prints Q18(a)(vi) for the biodegradable polymer in booklet Q18(a)(iv).'
    ),
}


def sections_for(year, code):
    sections = []
    for page, labels in PAGES[year, code].items():
        for label in labels.split():
            heading = f'Questions {label.replace(",", ", ")}' if ',' in label else f'Question {label}'
            sections.append({
                'id': f'p{page}-s{len(sections) + 1}', 'heading': heading,
                'targets': target_list(label), 'paras': [],
                'pages': [page, page + 1] if label in CONTINUES.get((year, code), ()) else [page],
                'figures': [],
            })
    if (year, code) == (2017, 'H432/01'):
        sections.insert(0, {
            'id': 'p6-overview-q20a', 'heading': 'Question 20(a) in the opening remarks',
            'targets': target_list('20(a)'), 'pages': [6], 'paras': [], 'figures': [],
        })
    return sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output-root', type=Path, default=ROOT)
    parser.add_argument('--date', default='2026-12-01')
    parser.add_argument('--year', type=int, choices=(2016, 2017))
    args = parser.parse_args()
    evidence_path = Path('data/imports/reports/chemistry-source-audit.json')
    audit = read_json(args.root / evidence_path)
    for (year, code), pages in PAGES.items():
        if args.year and year != args.year:
            continue
        qualification, component = code.split('/')
        paper_id = f'OCR_{qualification}_{year}_JUNE_{component}'
        filename, url, digest, reference, reference_digest = SOURCE[year, qualification]
        source = args.pdf_dir / filename
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f'{filename}: expected verified OCR document checksum')
        pack = read_json(args.root / f'data/packs/chem/{paper_id}.json')
        with fitz.open(source) as doc:
            if code not in doc[min(pages) - 1].get_text() or f'June {year}' not in doc[0].get_text():
                raise ValueError(f'{paper_id}: archived report does not identify this component')
            sections = sections_for(year, code)
            verify_targets(paper_id, pack['questions'], sections)
            report = {
                'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                'subject_id': pack['papers'][0]['subject_id'], 'source_url': url,
                'source_sha256': digest, 'source_pages': len(doc), 'extracted_on': args.date,
                'review_status': 'model_reviewed', 'coverage_status': 'page_only',
                'source_kind': 'examiner_report', 'source_host': 'public_archive',
                'general': {'pages': [min(pages)], 'paras': []},
                'sections': sections,
            }
            if (year, code) == (2017, 'H432/01'):
                omitted = {'1', '4', '6', '7', '8', '9', '10', '12', '13', '14', '15'}
                report['verified_undiscussed_question_ids'] = [
                    q['question_id'] for q in pack['questions'] if q['question_number'] in omitted
                ]
            if qualification == 'H432':
                report['publisher_summary_url'] = SUMMARY_URL
            audit['papers'][paper_id] = {
                'status': 'verified_published', 'source_url': url, 'search_url': ARCHIVE,
                'source_kind': 'examiner_report', 'source_pages': len(doc), 'source_sha256': digest,
                'coverage_status': 'page_only', 'component_pages': [min(pages), max(pages)],
                'verification_mirror_url': reference,
                'verification_mirror_sha256': reference_digest,
                'verification_method': ('Independent archive provides identical PDF bytes.' if reference_digest == digest
                                        else 'Independent archive provides identical page text after removing its watermark.'),
                'reason': f'OCR Report to Centres, June {year}, linked from a verified public archive. '
                          'The OCR archive does not list this full report. Component and part links '
                          'use the report body aligned against the original booklet.',
            }
            if 'verified_undiscussed_question_ids' in report:
                audit['papers'][paper_id]['verified_undiscussed_question_ids'] = report['verified_undiscussed_question_ids']
            if (year, code) in ALIGNMENT_NOTES:
                audit['papers'][paper_id]['mapping_note'] = ALIGNMENT_NOTES[year, code]
            write_json(args.output_root / f'data/reports/chem/{paper_id}.json', report)
            print(f'{paper_id}: {len(sections)} verified sections')
    write_json(args.output_root / evidence_path, audit)


if __name__ == '__main__':
    main()

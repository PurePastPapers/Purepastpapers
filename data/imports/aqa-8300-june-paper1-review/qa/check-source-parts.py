#!/usr/bin/env python3
"""Compare the June 2025 8300 Paper 1 pack against the official printed part census."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import fitz


QUESTION_LABEL = re.compile(r'^(\d{1,2}(?:\s*\([a-z]\))?|\([a-z]\))(?:\s|$)')
MARK_LABEL = re.compile(r'\[(\d+) marks?\]')
SCHEME_LABEL = re.compile(r'\d{1,2}(?:\s*\([a-z]\))?')
REPORT_LABEL = re.compile(r'^Question\s+(\d{1,2})(?!\d)')


def spans(page):
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                x, y, _, _ = span['bbox']
                yield x, round(y), span['text'].strip()


def printed_caps(document):
    pending = None
    rows = []
    for paper_page in list(document)[1:]:
        events = []
        for x, y, text in spans(paper_page):
            if 38 < x < 75 and y < 765 and (match := QUESTION_LABEL.match(text)):
                events.append((y, x, 'part', match[1].replace(' ', '')))
            if x > 440 and (match := MARK_LABEL.fullmatch(text)):
                events.append((y, x, 'marks', int(match[1])))
        for _, _, event, value in sorted(events):
            if event == 'part':
                pending = pending.split('(')[0] + value if value.startswith('(') else value
            else:
                assert pending is not None, f'Part label missing on {paper_page.number + 1}'
                rows.append((pending, value, paper_page.number + 1))
    return rows


def scheme_pages(document):
    rows = defaultdict(list)
    for scheme_page in list(document)[4:]:
        for x, y, text in spans(scheme_page):
            if 50 < x < 75 and 75 < y < 780 and SCHEME_LABEL.fullmatch(text):
                rows[text.replace(' ', '')].append((scheme_page.number + 1, x / scheme_page.rect.width, y / scheme_page.rect.height))
    return rows


def audit(tier, directory, packs, sources):
    prefix = f'AQA-83001{tier}'
    paper_id = f'AQA_8300_2025_JUNE_1{tier}'
    pack = json.loads((packs / f'{paper_id}.json').read_text())
    report_links = json.loads((packs.parents[1] / 'reports/aqagcsemaths' / f'{paper_id}.json').read_text())
    paper, = pack['papers']
    qname = prefix + '-QP-JUN25.PDF'
    sname = prefix + '-MS-JUN25.PDF'
    question, scheme, report, formulae = (
        sources[prefix + f'-{kind}-JUN25.PDF'] for kind in ('QP', 'MS', 'WRE', 'INS')
    )
    for record in (question, scheme, report, formulae):
        assert hashlib.sha256((directory / record['file_name']).read_bytes()).hexdigest() == record['sha256'], record['file_name']
    with fitz.open(directory / qname) as qdoc, fitz.open(directory / sname) as sdoc:
        printed = printed_caps(qdoc)
        scheme_rows = scheme_pages(sdoc)
    questions = pack['questions']
    assert len(printed) == len(questions) == {'F': 40, 'H': 32}[tier]
    assert paper['total_marks'] == sum(cap for _, cap, _ in printed) == 80
    assert paper['full_paper_pdf_url'] == question['url']
    assert paper['full_mark_scheme_pdf_url'] == scheme['url']
    assert paper['examiner_report_url'] == report['url']
    assert [resource['url'] for resource in paper['assessment_resources'] if resource['kind'] == 'formula_sheet'] == [formulae['url']]
    assert set(scheme_rows) == {label for label, _, _ in printed}
    assert report_links['source_sha256'] == report['sha256']
    assert report_links['source_url'] == report['url']
    assert not report_links['general'].get('paras')
    with fitz.open(directory / report['file_name']) as rdoc:
        report_pages = defaultdict(set)
        for page in list(rdoc)[2:]:
            for line in page.get_text().splitlines():
                if match := REPORT_LABEL.match(line.strip()):
                    report_pages[match[1]].add(page.number + 1)
    report_linked_questions = set()
    for section in report_links['sections']:
        assert not section.get('paras'), section['id']
        for target in section.get('targets') or []:
            question_number = str(target['q'])
            assert report_pages[question_number] & set(section['pages']), (question_number, section['pages'])
            report_linked_questions.add(question_number)
    assert report_linked_questions == {label.split('(')[0] for label, _, _ in printed}
    part_rows = []
    for (label, cap, cap_page), unit in zip(printed, questions, strict=True):
        assert str(unit['question_number']) + (unit.get('part_label') or '') == label, label
        assert str(unit['scheme_question_number']) + (unit.get('scheme_part') or '') == label, label
        assert unit['marks'] == cap, label
        provenance = unit['provenance']
        assert provenance['question_source_sha256'] == question['sha256'], label
        assert provenance['scheme_source_sha256'] == scheme['sha256'], label
        for page, x, y in scheme_rows[label]:
            assert any(region['page'] == page and region['bbox'][0] <= x <= region['bbox'][2]
                       and region['bbox'][1] <= y <= region['bbox'][3]
                       for region in provenance['scheme_regions']), (label, page)
        part_rows.append({'part': label, 'printed_cap': cap, 'cap_page': cap_page,
                          'scheme_label_pages': [page for page, _, _ in scheme_rows[label]]})
    return {'paper_id': paper_id, 'printed_marks': 80, 'printed_parts': part_rows, 'report_question_headings': len(report_linked_questions)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf_directory', type=Path)
    parser.add_argument('pack_directory', type=Path)
    parser.add_argument('source_manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.source_manifest.read_text())
    sources = {record['file_name']: record for record in manifest['records']}
    print(json.dumps({'papers': [audit(tier, args.pdf_directory, args.pack_directory, sources) for tier in 'FH']}, indent=2))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Link AQA Geography specimen commentary to the identical active questions."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE_URL = 'https://filestore.aqa.org.uk/resources/geography/'
# Each mapping gives the active part, printed exemplar part, marks, prompt
# page, and pages containing commentary or marked-up candidate responses.
COMPONENTS = {
    ('7036', '02'): (
        'AQA-70362-EX.PDF', '8bd5734cf649fbd809fb39672c4ef83208f389a0a5ede6a8d1691e333cf4624b',
        [('1.3', '1.3', 3, 3, [4]), ('1.4', '1.4', 6, 5, [6]), ('1.5', '1.5', 9, 7, [9]),
         ('1.6', '1.6', 20, 10, [14, 15]), ('2.5', '2.5', 9, 16, [18]),
         ('3.4', '3.4', 9, 19, [20, 21])],
    ),
    ('7037', '01'): (
        'AQA-70371-EX-HAZARDS.PDF', '341a083fc017293d66730b55305f44320db236974567cf1881cf943c870f8d3e',
        [('5.5', '5.8', 20, 2, [4, 5, 6, 7, 8, 9])],
    ),
    ('7037', '02'): (
        'AQA-70372-EX-S1-2.PDF', 'fc9d0939a94d471a7fe3e5cfce62eecded145ffc4eb0afe616d91213079851b8',
        [('1.4', '1.4', 20, 3, [8, 10]), ('2.2', '2.2', 6, 11, [12, 13, 14]),
         ('2.3', '2.3', 6, 15, [17, 18, 19]), ('2.4', '2.4', 20, 20, [23, 25])],
    ),
}


def pdf_pages(path, checksum):
    if sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f'{path}: unexpected source checksum')
    return subprocess.run(['pdftotext', '-layout', str(path), '-'], check=True,
                          capture_output=True, text=True).stdout.rstrip('\f').split('\f')


def part_label(label):
    question, part = label.split('.')
    return rf'^\s*0\s*{question}\s*\.\s*{part}\b'


def prompt(text, heading, marks):
    result = re.search(rf'{heading}[ \t]*([\s\S]+?)\[{marks} marks\]', text, re.M)
    if not result:
        raise ValueError(f'Could not read {heading} ({marks} marks)')
    return ' '.join(result[1].split())


def read_question_booklet(pdf_dir, qualification, component):
    paper_id = f'AQA_{qualification}_SAMPLE_{component}'
    pack = json.loads((ROOT / f'data/packs/geography/{paper_id}.json').read_text())
    digest = pack['questions'][0]['provenance']['question_source_sha256']
    official = pdf_pages(pdf_dir / f'{qualification}-{component}.pdf', digest)
    parts = {f'{int(question)}.{part}' for question, part in
             re.findall(r'^ *0\s*(\d)\s*\.\s*(\d+)\b', '\n'.join(official), re.M)}
    active_parts = {part for unit in pack['questions'] for part in unit['provenance']['original_parts']}
    if not active_parts <= parts:
        raise ValueError(f'{paper_id}: active parts missing in the official question booklet')
    evidence = {'question_source_url': pack['papers'][0]['full_paper_pdf_url'],
                'question_source_sha256': digest, 'active_scored_units': len(pack['questions'])}
    return paper_id, pack, official, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, required=True)
    parser.add_argument('--date', default=date.today().isoformat())
    args = parser.parse_args()
    evidence_path = ROOT / 'data/imports/reports/geography-specimen-source-audit.json'
    evidence = json.loads(evidence_path.read_text())
    evidence['checked_at'] = args.date
    reports = {}
    paper_id, _, _, question_evidence = read_question_booklet(args.pdf_dir, '7036', '01')
    evidence['papers'][paper_id].update(question_evidence)
    for (qualification, component), (filename, digest, links) in COMPONENTS.items():
        paper_id, pack, official, question_evidence = read_question_booklet(
            args.pdf_dir, qualification, component)
        source = pdf_pages(args.pdf_dir / filename, digest)
        if component == '01':
            printed_headings = {f'{int(question)}.{part}' for question, part in
                                re.findall(r'^\s*0\s*(\d)\s*\.\s*(\d+)\b', '\n'.join(source), re.M)}
        else:
            printed_headings = set(re.findall(r'^Question (\d+\.\d+)\s*$', '\n'.join(source), re.M))
        if printed_headings != {exemplar_part for _, exemplar_part, *_ in links}:
            raise ValueError(f'{paper_id}: mappings do not account for every printed specimen commentary heading')
        sections = []
        matched_ids = set()
        for part, exemplar_part, marks, prompt_page, pages in links:
            unit, = (unit for unit in pack['questions'] if unit['provenance']['original_parts'] == [part])
            if unit['marks'] != marks:
                raise ValueError(f'{paper_id} {part}: unexpected question tariff {unit["marks"]}')
            heading = (part_label(exemplar_part) if component == '01'
                       else rf'^Question {re.escape(exemplar_part)}\s+Question\s*')
            from_exemplar = prompt(source[prompt_page - 1], heading, marks)
            if (qualification, component, part) == ('7036', '02', '3.4'):
                # The commentary transcribes "extent" as "extend".
                from_exemplar = from_exemplar.replace('To what extend does', 'To what extent does')
            from_original = prompt('\n'.join(official), part_label(part), marks)
            if from_exemplar != from_original:
                raise ValueError(f'{paper_id} {part}: exemplar prompt differs from the active question')
            matched_ids.add(unit['question_id'])
            question = part.split('.')[0]
            sections.append({'id': f's{len(sections) + 1}', 'heading': f'Question 0{part}',
                             'targets': [{'q': question, 'part': f'0{part}'}], 'pages': pages, 'paras': []})
        undiscussed = [unit['question_id'] for unit in pack['questions']
                       if unit['question_id'] not in matched_ids]
        common = {'source_url': BASE_URL + filename, 'source_sha256': digest,
                  'source_pages': len(source), 'source_kind': 'sample_commentary'}
        reports[paper_id] = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                             'subject_id': pack['papers'][0]['subject_id'], **common,
                             'extracted_on': args.date, 'review_status': 'model_reviewed',
                             'coverage_status': 'page_only', 'sections': sections,
                             'verified_undiscussed_question_ids': undiscussed}
        reason = ('AQA’s marked specimen responses. The prompts and marks match the active specimen, '
                  'and the linked pages contain examiner annotations or commentary.')
        if qualification == '7036':
            reason += ' The commentary transcribes “extent” as “extend” in Question 03.4.'
        if component == '01':
            reason += ' The resource labels this question 05.8 and the active specimen prints 05.5.'
        evidence['papers'][paper_id] = {
            'status': 'verified_published', **common, **question_evidence, 'reason': reason,
            'commentary_scope_review': 'Compared the official question booklet with every question heading '
                                       'in the published commentary booklet.',
            'verified_undiscussed_question_ids': undiscussed,
        }
    for paper_id, report in reports.items():
        path = ROOT / f'data/reports/geography/{paper_id}.json'
        path.write_text(json.dumps(report, indent=2) + '\n')
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()

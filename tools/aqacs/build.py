#!/usr/bin/env python3
"""Build source-verified AQA 7517 papers with reviewed units, without indexing them."""
import argparse
from collections import Counter
from pathlib import Path
import re

import fitz

from tools.aqacs.layout import questions, scheme_regions
from tools.aqacs.paper_one import REVIEWED_PAPER_ONE, paper_resources, scheme_examples, verified_archive
from tools.aqacs.reports import extract_report
from tools.aqacs.spec import CODE, SLUG, SUBJECT, SUBJECT_ID, build_spec, spec_id
from tools.aqamaths.build import KIND, SERIES, read_review, source_records
from tools.boards.aqa.maths import render
from tools.boards.common.packs import ROOT, write_json, write_pack

EXAM = re.compile(r'^AQA-7517([12])(?:AE)?-(QP|(?:W-)?MS|WRE|PM|INS|SUPPLEMENTARY-FILES)-(JUN|NOV)(\d{2})(?:-CR)?\.(?:PDF|ZIP)$', re.I)
DOCUMENT_KIND = {**KIND, 'PM': 'preliminary_material', 'INS': 'preliminary_material', 'SUPPLEMENTARY-FILES': 'supplementary_archive'}
REVIEWS = Path(__file__).with_name('reviews')


def build_paper(key, documents, years, repo):
    _, _, year, series, component = key.split('_')
    qp, qp_path = documents['question_paper']
    ms, ms_path = documents['mark_scheme']
    paper_one = component == '01'
    sources = paper_resources(documents) if paper_one else []
    archive = verified_archive(documents) if paper_one else None
    reviews = read_review(REVIEWS / f'{key}.tsv')
    extraction = questions(qp_path, key)
    units = extraction['units']
    marks = {unit['label']: unit['marks'] for unit in units}
    if reviews.keys() != marks.keys() or (not paper_one and any(unit['removed'] for unit in units)):
        raise ValueError(f'{key}: unit review must match every scored printed label')
    assets, records, unit_ids = {}, [], {}
    sequence = Counter()

    def asset(name, doc, regions):
        filename = name + '.webp'
        if filename not in assets:
            assets[filename] = render(doc, regions)[0]
        return f'assets/{SLUG}/{key}/{filename}'

    with fitz.open(qp_path) as qdoc, fitz.open(ms_path) as mdoc:
        schemes = scheme_regions(mdoc, marks, paper_one=paper_one, early_written=series == 'NOVEMBER' and not paper_one)
        source_code_labels = {unit['label'] for unit in units if unit.get('response_type') == 'source_code'}
        examples = scheme_examples(mdoc, source_code_labels, ms['url']) if source_code_labels else {}
        for unit in units:
            label, question = unit['label'], unit['parent']
            index = sequence[question]
            sequence[question] += 1
            name = f'Q{question}_U{index + 1:02}'
            review = reviews[label]
            dependencies = [unit_ids[part] for part in dict.fromkeys(review['dependencies'] + unit.get('evidence_dependencies', []))]
            unit_ids[label] = f'{key}_{name}'
            all_tags = review['primary'] + review['crossover']
            record = {'question_id': unit_ids[label], 'parent_question_id': f'{key}_Q{question}',
                      'source_type': 'real_past_paper', 'paper_id': key, 'subject_id': SUBJECT_ID, 'board': 'AQA',
                      'level': 'A-Level', 'subject': 'Computer Science', 'spec_code': CODE, 'qualification_code': CODE,
                      'is_as': False, 'is_official_sample': False, 'subject_category': 'STEM', 'year': int(year),
                      'series': series.title(), 'component': component, 'question_number': str(int(question)),
                      'marks': marks[label], 'estimated_minutes': max(1, round(marks[label] * 1.5)),
                      'difficulty': review['difficulty'], 'introduced_year': max(years[tag] for tag in all_tags),
                      'primary_spec_points': [spec_id(tag) for tag in review['primary']],
                      'crossover_spec_points': [spec_id(tag) for tag in review['crossover']],
                      'preview_text': review['preview'], 'include_in_custom_pool': True,
                      'scheme_scope': 'part' if '.' in label else 'full_question', 'scheme_question_number': label,
                      'content': {'question_image_url': asset(name, qdoc, unit['regions']),
                                  'mark_scheme_image_url': asset(name + '_scheme', mdoc, schemes[label])},
                      'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                                     'question_source_sha256': qp['sha256'], 'scheme_source_sha256': ms['sha256'],
                                     'question_source_url': qp['url'], 'scheme_source_url': ms['url'],
                                     'source_regions': unit['regions'], 'scheme_regions': schemes[label],
                                     'context_regions': unit['context_regions'], 'original_parts': [label],
                                     'original_tariff_indices': [index], 'part_scheme_check': 'verified',
                                     'difficulty_basis': review['preview'], 'year_basis': 'Latest year among reviewed skills, using the AS overlap.'}}
            if '.' in label:
                record.update(part_label=label, scheme_part=label)
            if dependencies:
                record['depends_on_question_ids'] = dependencies
            if unit['context_regions']:
                context = unit['context_regions']
                if unit['stem_regions'] and context == unit['stem_regions']:
                    context_name = f'Q{question}_intro'
                else:
                    context_name = name + '_context'
                record['context'] = {'stem_image_url': asset(context_name, qdoc, context)}
            if paper_one:
                record['section'] = unit['section']
                if response_type := unit.get('response_type'):
                    record['response_type'] = response_type
                    if response_type == 'external_execution_evidence':
                        record['include_in_custom_pool'] = False
                        record['content']['question_html'] = ('<p>Run the specified test in your local programming environment. '
                                                               'Keep the screen capture and self-mark it using the official scheme.</p>')
                    elif response_type == 'automatic_credit':
                        record['include_in_custom_pool'] = False
                        record['content']['question_html'] = ('<p>AQA awarded this mark to every candidate. '
                                                               'Use the official mark scheme to record the credit.</p>')
                if unit.get('requires_skeleton_program'):
                    context = record.setdefault('context', {})
                    context['official_resources'] = sources
                    if not archive:
                        context['required_stimulus_unavailable'] = 'The official skeleton program and data files are unavailable.'
                        record['include_in_custom_pool'] = False
                if preliminary_pages := unit.get('preliminary_pages'):
                    context = record.setdefault('context', {})
                    preliminary = next((source for source in sources if source['kind'] == 'preliminary_material'), None)
                    if preliminary:
                        context['official_resources'] = [
                            {**preliminary, 'url': f'{preliminary["url"]}#page={page}',
                             'label': f'Official preliminary material (PDF page {page})'} for page in preliminary_pages]
                    else:
                        context['required_stimulus_unavailable'] = 'The official preliminary material is unavailable.'
                        record['include_in_custom_pool'] = False
                if unit['removed']:
                    record.setdefault('context', {})['required_stimulus_unavailable'] = 'AQA removed the coloured shapes from Figure 1 in its public question paper.'
                    record['include_in_custom_pool'] = False
                if label in examples:
                    record.setdefault('context', {})['mark_scheme_resources'] = [
                        {'url': example['url'], 'label': f'{example["language"]} example (PDF page {example["page"]})'}
                        for example in examples[label]]
            records.append(record)
    title = f'{series.title()} {year} · Paper {int(component)}'
    paper = {'paper_id': key, 'paper_type': 'real_past_paper', 'subject_id': SUBJECT_ID, 'board': 'AQA',
             'level': 'A-Level', 'subject': 'Computer Science', 'spec_code': CODE, 'qualification_code': CODE,
             'is_as': False, 'is_official_sample': False, 'year': int(year), 'series': series.title(),
             'paper_code': component, 'title': title, 'total_marks': extraction['expected_marks'],
             'duration_minutes': extraction['duration_minutes'], 'full_paper_pdf_url': qp['url'],
             'full_mark_scheme_pdf_url': ms['url'], 'official_source_url': qp['url']}
    if paper_one:
        paper['assessment_resources'] = sources
        paper['choice_note'] = ('Use one of the paper’s programming languages. Run the programming tasks in a local environment and '
                                'use the official mark scheme to assess the required screenshots.')
        if archive:
            paper['programming_materials'] = archive
    report_sections = 0
    if documents.get('examiner_report', (None, None))[1]:
        source, path = documents['examiner_report']
        paper['examiner_report_url'] = source['url']
        with fitz.open(path) as doc:
            report = extract_report(doc, paper, source, marks)
        report_sections = len(report['sections'])
        write_json(repo / 'data/imports' / SLUG / 'reports' / f'{key}.json', report)
    write_pack(SLUG, paper, records, assets, repo=repo)
    summary = {'paper_id': key, 'file': f'{SLUG}/{key}.json', 'subject_id': SUBJECT_ID,
            'original_questions': len(sequence), 'scored_units': len(records),
            'validated_marks': extraction['expected_marks'], 'scoped_report_sections': report_sections}
    if paper_one:
        summary['source_code_units'] = len(source_code_labels)
        summary['external_execution_units'] = sum(record.get('response_type') == 'external_execution_evidence' for record in records)
        summary['missing_stimulus_units'] = sum(bool(record.get('context', {}).get('required_stimulus_unavailable')) for record in records)
        summary['missing_stimulus_marks'] = sum(record['marks'] for record in records if record.get('context', {}).get('required_stimulus_unavailable'))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True, help='7517 directory with publisher manifest and PDFs')
    parser.add_argument('--spec', type=Path, required=True, help='Official AQA v1.6 combined specification PDF')
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args()
    groups = {}
    for source, path in source_records(args.sources):
        if match := EXAM.fullmatch(source['file_name']):
            component, kind, month, year = match.groups()
            key = f'AQA_{CODE}_{2000+int(year)}_{SERIES[month].upper()}_{int(component):02}'
            groups.setdefault(key, {})[DOCUMENT_KIND[kind]] = source, path
    spec, years = build_spec(args.spec)
    import_dir = args.repo / 'data/imports' / SLUG
    write_json(args.repo / 'data/specs' / f'{SUBJECT_ID}.json', spec)
    write_json(import_dir / 'subject.json', SUBJECT)
    accepted, pending = [], []
    for key, documents in sorted(groups.items()):
        missing = [kind for kind in ('question_paper', 'mark_scheme') if not documents.get(kind, (None, None))[1]]
        if missing:
            pending.append({'paper_id': key, 'reason': 'Publisher source pending', 'documents': missing})
        elif key.endswith('_01') and key not in REVIEWED_PAPER_ONE:
            pending.append({'paper_id': key, 'reason': 'On-screen question and programming materials need unit-level review.',
                            'available_materials': [kind for kind in ('preliminary_material', 'insert', 'supplementary_archive')
                                                    if documents.get(kind, (None, None))[1]]})
        elif not (REVIEWS / f'{key}.tsv').is_file():
            pending.append({'paper_id': key, 'reason': 'Unit-level review pending'})
        else:
            accepted.append(build_paper(key, documents, years, args.repo))
    write_json(import_dir / 'coverage.json', {'subject_id': SUBJECT_ID, 'status': 'partial', 'indexed': False,
               'accepted': accepted, 'pending': pending, 'reviewer_type': 'model',
               'notes': ['Official specimen assessment components remain pending.',
                         'Paper 1 language variants share the same printed questions and tariffs.',
                         'Paper 1 screen-capture parts require external execution and self-marking.',
                         'The non-exam assessment is excluded from past-paper practice.']})
    for booklet in accepted:
        print(booklet)


if __name__ == '__main__':
    main()

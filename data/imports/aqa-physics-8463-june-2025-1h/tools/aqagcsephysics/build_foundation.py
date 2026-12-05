#!/usr/bin/env python3
"""Expand the verified AQA 8463 June 2025 Paper 1 pilots to complete papers."""

import argparse
import base64
from collections import Counter
import json
from pathlib import Path
import re

import fitz

from build_pilot import (
    ROOT, SLUG, SUBJECT_ID, exact_documents, point_id, question_layout, render, scheme_layout,
    source_region, write_json, write_pack,
)

SOURCE_SUBJECT_CONTENT = 'https://www.aqa.org.uk/subjects/physics/gcse/physics-8463/specification/subject-content'
TOPICS = {
    '4.1': ('Energy', 'energy'),
    '4.2': ('Electricity', 'electricity'),
    '4.3': ('Particle model of matter', 'particle-model-of-matter'),
    '4.4': ('Atomic structure', 'atomic-structure'),
}
PILOT_PARTS = {'1F': {'02.4', '02.5'}, '1H': {'03.2', '03.3'}}
SPEC_REFERENCE = re.compile(r'\b4\.\d+(?:\.\d+)+\b')
PRACTICAL_REFERENCE = re.compile(r'\bRPA\d+\b')


def clip_regions(doc, bands, *, horizontal=(42, 539)):
    return [source_region(doc, page - 1, fitz.Rect(horizontal[0], top, horizontal[1], bottom))
            for page, top, bottom in bands]


def region_text(doc, regions, *, horizontal=None):
    out = []
    for region in regions:
        page = doc[region['page'] - 1]
        x0, y0, x1, y1 = region['bbox']
        left, right = horizontal or (x0 * page.rect.width, x1 * page.rect.width)
        clip = fitz.Rect(left, y0 * page.rect.height, right, y1 * page.rect.height)
        out.append(page.get_text(clip=clip))
    return '\n'.join(out)


def part_id(paper_id, label):
    return f"{paper_id}_Q{label.replace('.', '_')}"


def mark_scheme_regions(review, ms, rows, unit):
    label, tariff = unit['label'], unit['marks']
    if label in review['level_schemes']:
        regions = clip_regions(ms, [review['level_schemes'][label]], horizontal=(42, 554))
        limits = region_text(ms, regions, horizontal=(447, 483))
        upper = [int(value) for value in re.findall(r'\d+\s*[–-]\s*(\d+)', limits)]
        if not upper or max(upper) != tariff:
            raise ValueError(f'{label}: reviewed scheme band does not contain the maximum relevant level')
    else:
        row = rows[label]
        if row['marks'] != tariff:
            raise ValueError(f'{label}: scheme tariff differs from the printed question')
        regions = row['regions']
    text = region_text(ms, regions)
    if not re.search(r'(?m)^\s*' + re.escape(label) + r'\s*$', text):
        raise ValueError(f'{label}: matching scheme label missing from source crop')
    return regions


def report_sections(report, reviewed_labels):
    targets = {}
    for page in report:
        for line in page.get_text().splitlines():
            label = line.strip()
            if label in reviewed_labels:
                targets.setdefault(label, []).append(page.number + 1)
    if set(targets) != set(reviewed_labels) or any(len(pages) != 1 for pages in targets.values()):
        raise ValueError('Examiner report part anchors differ from the reviewed part inventory')
    return [
        {'id': f"Q{label.replace('.', '_')}", 'heading': f'Question {label}',
         'targets': [{'q': label.split('.')[0], 'part': label}], 'pages': targets[label], 'paras': []}
        for label in reviewed_labels
    ]


def verify_printed_totals(ms, review):
    for i, expected in enumerate(review['question_totals'], start=1):
        matched = []
        for page in ms:
            for box in page.search_for(f'Total Question {i}'):
                text = page.get_text(clip=fitz.Rect(447, box.y0 - 3, 485, box.y1 + 3)).strip()
                if text.isdigit() and text not in matched:
                    matched.append(text)
        if str(expected) not in matched:
            raise ValueError(f'Question {i}: official scheme total {expected} missing')


def specification(repo, review, used_codes):
    destination = repo / 'data/specs' / f'{SUBJECT_ID}.json'
    spec = json.loads(destination.read_text())
    section = spec['sections'][0]
    section['title'] = 'Paper 1 topics'
    preserved_topics = {topic['code']: topic for topic in section['topics']}
    available_codes = {
        code for points in review['source_spec_topics'].values() for code in points
    }
    if used_codes != available_codes:
        raise ValueError(f'Unmatched specification references: {used_codes ^ available_codes}')
    ordered_topics = []
    for code, (title, slug) in TOPICS.items():
        topic = preserved_topics.get(code, {'id': point_id(code), 'title': title, 'code': code})
        points = {point['code']: point for point in topic.get('points', [])}
        for reference, name in review['source_spec_topics'][code].items():
            points[reference] = {
                'id': point_id(reference), 'code': reference, 'title': name,
                'official_reference': {
                    'code': reference, 'papers': ['1'], 'tiers': ['Foundation', 'Higher'],
                    'source_url': f'{SOURCE_SUBJECT_CONTENT}/{slug}',
                },
            }
        topic['points'] = sorted(points.values(), key=lambda point: tuple(map(int, point['code'].split('.'))))
        ordered_topics.append(topic)
    section['topics'] = ordered_topics
    spec['point_order'] = [point['id'] for topic in ordered_topics for point in topic['points']]
    return destination, spec


def run(scratch, repo, component):
    paper_id = f'AQA_8463_2025_JUNE_{component}'
    tier = 'Foundation' if component == '1F' else 'Higher'
    bank_key = f'assets/{SLUG}/{paper_id}/'
    source = exact_documents(scratch)
    documents = {kind: source[f'AQA-8463{component}-{kind}-JUN25.PDF'] for kind in ('QP', 'MS', 'WRE', 'INS')}
    paths = {kind: scratch / document['file_name'] for kind, document in documents.items()}
    links = {kind: document['url'] for kind, document in documents.items()}
    hashes = {kind: document['sha256'] for kind, document in documents.items()}
    review_path = Path(__file__).parent / 'reviews' / f'{paper_id}.json'
    review = json.loads(review_path.read_text())
    for kind, field in [('QP', 'question_sha256'), ('MS', 'scheme_sha256'), ('WRE', 'report_sha256')]:
        if hashes[kind] != review[field]:
            raise ValueError(f'{kind} does not match reviewed source revision')

    layout = question_layout(paths['QP'])
    units = layout['units']
    rows, row_issues = scheme_layout(paths['MS'], units)
    if (layout['expected_marks'] != 100 or layout['issues']
            or [unit['label'] for unit in units] != list(review['question_bands'])
            or {issue.split(':')[0] for issue in row_issues} != set(review['level_schemes'])):
        raise ValueError('Observed source structure differs from the reviewed issue list')
    totals = Counter()
    for unit in units:
        totals[unit['parent']] += unit['marks']
    if list(totals.values()) != review['question_totals'] or sum(totals.values()) != 100:
        raise ValueError('The part tariffs do not reconcile to the printed cover and per-question totals')

    previous = json.loads((repo / 'data/packs' / SLUG / f'{paper_id}.json').read_text())
    paper = previous['papers'][0]
    pilot_units = {q['part_label']: q for q in previous['questions'] if q['part_label'] in PILOT_PARTS[component]}
    if set(pilot_units) != PILOT_PARTS[component] or paper['question_source_sha256'] != hashes['QP']:
        raise ValueError('The original pilot parts are missing or from a different edition')
    previous_assets = json.loads((repo / 'data' / f'{SLUG}-assets' / f'{paper_id}.json').read_text())['assets']
    assets, questions, used_codes = {}, [], set()
    for question in pilot_units.values():
        for name in re.findall(re.escape(bank_key) + r'([A-Za-z0-9_]+\.webp)', json.dumps(question)):
            raw = base64.b64decode(previous_assets[name]['base64'])
            assets[name] = raw

    refs = {key: paper[key] for key in (
        'subject_id', 'subject', 'board', 'level', 'spec_code', 'qualification_code', 'series', 'year',
        'tier', 'calculator', 'is_as', 'science',
    )}
    with fitz.open(paths['QP']) as qp, fitz.open(paths['MS']) as ms, fitz.open(paths['WRE']) as report:
        verify_printed_totals(ms, review)
        sections = report_sections(report, review['question_bands'])
        report_page_count = len(report)
        observed_direct_insert = set()

        def asset(doc, regions, name):
            if name not in assets:
                assets[name] = render(doc, regions, scale=2)
            return bank_key + name

        for unit in units:
            label = unit['label']
            marks, bands, preview, context_keys = review['question_bands'][label]
            crop = clip_regions(qp, bands)
            prompt_text = region_text(qp, crop)
            if 'Use the Physics Equations Sheet' in ' '.join(prompt_text.split()):
                observed_direct_insert.add(label)
            tariff = re.findall(r'\[(\d+)\s+marks?\]', prompt_text, re.I)
            if unit['removed'] or marks != unit['marks'] or tariff != [str(marks)] or unit['page'] != bands[0][0]:
                raise ValueError(f'{label}: printed part tariff or source page differs from the review')
            scheme = mark_scheme_regions(review, ms, rows, unit)
            scheme_ref_text = region_text(ms, scheme, horizontal=(489, 553))
            codes = list(dict.fromkeys(SPEC_REFERENCE.findall(scheme_ref_text)))
            if not codes:
                raise ValueError(f'{label}: official specification references missing')
            used_codes.update(codes)
            if label in pilot_units:
                pilot = pilot_units[label]
                if pilot['marks'] != marks or pilot['provenance']['official_codes'] != codes:
                    raise ValueError(f'{label}: tariff or tag changed for a previously published part')
                questions.append(pilot)
                continue

            parent, part = label.split('.')
            name = f'Q{parent}_{part}'
            stem_keys = [key for key in context_keys if not key.startswith('equation_')]
            lead_keys = [key for key in context_keys if key.startswith('equation_')]
            stem = clip_regions(qp, [band for key in stem_keys for band in review['context_bands'][key]])
            lead = clip_regions(qp, [band for key in lead_keys for band in review['context_bands'][key]])
            first_page = review['first_pages'][int(parent) - 1]
            context = {'full_question_pdf_url': f"{links['QP']}#page={first_page}",
                       'full_scheme_pdf_url': links['MS'], 'official_scheme_required': True}
            if stem:
                stem_name = 'CTX_' + '_'.join(stem_keys) + '.webp'
                context['stem_image_url'] = asset(qp, stem, stem_name)
            if lead:
                context['lead_in_image_url'] = asset(qp, lead, 'CTX_' + '_'.join(lead_keys) + '.webp')
            if lead or label in observed_direct_insert:
                context['official_resources'] = [{
                    'kind': 'data_sheet', 'label': 'June 2025 AQA 8463 Physics Equations Sheet (PDF)',
                    'url': links['INS'],
                }]
            dependencies = review['dependencies'].get(label, [])
            if dependencies and not all(f'ecf from question {ref}' in region_text(ms, scheme).lower()
                                        for ref in dependencies):
                raise ValueError(f'{label}: reviewed error-carried-forward reference missing')
            provenance = {
                'review_status': 'model_reviewed', 'reviewer_type': 'model',
                'qualification_code': '8463', 'tier': tier,
                'question_source_url': f"{links['QP']}#page={unit['page']}",
                'scheme_source_url': f"{links['MS']}#page={scheme[0]['page']}",
                'question_source_sha256': hashes['QP'], 'scheme_source_sha256': hashes['MS'],
                'source_regions': crop, 'context_regions': stem,
                'scheme_regions': scheme, 'part_scheme_check': 'printed_label_and_tariff_reconciled',
                'original_parts': [label], 'printed_tariffs': [marks], 'official_codes': codes,
                'difficulty_basis': 'Reviewed against task type and printed tariff',
            }
            if lead:
                provenance['source_lead_in_regions'] = lead
            if dependencies:
                provenance['dependency_basis'] = 'Official marking scheme allows error carried forward'
            practicals = list(dict.fromkeys(PRACTICAL_REFERENCE.findall(scheme_ref_text)))
            if practicals:
                provenance['required_practical_codes'] = practicals
            questions.append({
                **refs, 'paper_id': paper_id, 'question_id': part_id(paper_id, label),
                'parent_question_id': f'{paper_id}_Q{parent}', 'question_number': str(int(parent)),
                'part_label': label, 'component': component, 'source_type': 'real_past_paper', 'subject_category': 'STEM',
                'marks': marks, 'estimated_minutes': marks, 'difficulty': 'easy' if marks == 1 else 'medium' if marks <= 4 else 'hard',
                'primary_spec_points': list(map(point_id, codes)), 'crossover_spec_points': [], 'preview_text': preview,
                'include_in_custom_pool': True, 'depends_on_question_ids': [part_id(paper_id, reference) for reference in dependencies],
                'scheme_scope': 'part', 'scheme_question_number': label, 'context': context, 'provenance': provenance,
                'content': {
                    'question_html': '', 'mark_scheme_html': '',
                    'question_image_url': asset(qp, crop, name + '.webp'),
                    'mark_scheme_image_url': asset(ms, scheme, name + '_scheme.webp'),
                },
            })

    if observed_direct_insert != set(review.get('direct_insert_parts', [])):
        raise ValueError('Parts with printed equation sheet instructions differ from the manual review')
    spec_path, spec = specification(repo, review, used_codes)
    paper.update(title=f'June 2025 · Paper 1 ({tier})', coverage_status='complete',
                 available_marks=100, question_ids=[q['question_id'] for q in questions])
    paper.pop('practice_coverage_note', None)
    report_content = {
        'format': 'examiner-report-text-v1', 'source_kind': 'examiner_report', 'source_host': 'official',
        'paper_id': paper_id, 'subject_id': SUBJECT_ID, 'source_url': links['WRE'],
        'source_sha256': hashes['WRE'], 'source_pages': report_page_count,
        'coverage_status': 'page_only', 'sections': sections,
    }
    write_pack(SLUG, paper, questions, assets, repo=repo)
    write_json(repo / 'data/reports' / SLUG / f'{paper_id}.json', report_content)
    write_json(spec_path, spec)
    fragments = repo / 'data/imports' / SLUG
    subject_path = fragments / 'subject.json'
    subject = json.loads(subject_path.read_text())
    coverage_path = fragments / 'coverage.json'
    if coverage_path.exists():
        coverage = json.loads(coverage_path.read_text())
    else:
        coverage = {'subject_id': SUBJECT_ID, 'series': 'June', 'year': 2025, 'papers': [
            {'paper_id': 'AQA_8463_2025_JUNE_1F', 'status': 'partial', 'tier': 'Foundation', 'component': '1F',
             'published_parts': 2, 'available_marks': 4, 'printed_marks': 100, 'covered_parts': ['02.4', '02.5']},
            {'paper_id': 'AQA_8463_2025_JUNE_1H', 'status': 'partial', 'tier': 'Higher', 'component': '1H',
             'published_parts': 2, 'available_marks': 5, 'printed_marks': 100, 'covered_parts': ['03.2', '03.3']},
            {'paper_id': 'AQA_8463_2025_JUNE_2F', 'status': 'not_reviewed', 'tier': 'Foundation', 'component': '2F'},
            {'paper_id': 'AQA_8463_2025_JUNE_2H', 'status': 'not_reviewed', 'tier': 'Higher', 'component': '2H'},
        ]}
    completed = {'paper_id': paper_id, 'status': 'complete', 'tier': tier, 'component': component,
                 'published_parts': len(questions), 'available_marks': 100, 'printed_marks': 100,
                 'official_question_totals': list(totals.values()), 'lossless_crops': len(assets),
                 'source_sha256': hashes, 'report_linked_parts': len(sections),
                 'ordered_dependencies': review['dependencies']}
    coverage['papers'] = [completed if row['paper_id'] == paper_id else row for row in coverage['papers']]
    complete_tiers = [row['tier'] for row in coverage['papers'] if row['status'] == 'complete']
    status = ' and '.join(complete_tiers)
    subject['spec_notes'] = (
        'Paper 1 covers energy, electricity, the particle model and atomic structure. '
        f"June 2025 {status} {'are' if len(complete_tiers) > 1 else 'is'} complete."
    )
    write_json(subject_path, subject)
    write_json(coverage_path, coverage)
    print(f'{paper_id}: {len(questions)} parts, {paper["total_marks"]} marks and {len(assets)} lossless crops')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scratch', required=True, type=Path)
    parser.add_argument('--repo', default=ROOT, type=Path)
    parser.add_argument('--component', choices=PILOT_PARTS, default='1F')
    args = parser.parse_args()
    run(args.scratch, args.repo, args.component)

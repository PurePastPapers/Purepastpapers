#!/usr/bin/env python3
"""Build source-verified 7357 packs with question-level model review, without indexing them."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import fitz

from tools.aqamaths.report_pages import report_page_links
from tools.aqamaths.reports import extract_report
from tools.aqamaths.spec import COMPONENTS, POINT_YEARS, SLUG, SUBJECT, SUBJECT_ID, build_spec, spec_id
from tools.boards.aqa.maths import LOST, assign_workspaces, extract_questions, extract_schemes, render
from tools.boards.aqa.maths_archive import extract_archived_schemes
from tools.boards.aqa.science_layout import source_region
from tools.boards.common.packs import ROOT, write_json, write_pack

REVIEW_DIR = Path(__file__).with_name('reviews')
EXAM = re.compile(r'^AQA-7357([123])-(QP|(?:W-)?MS|WRE)-(JUN|NOV)(\d{2})\.PDF$', re.I)
SERIES = {'JUN': 'June', 'NOV': 'November'}
KIND = {'QP': 'question_paper', 'MS': 'mark_scheme', 'W-MS': 'mark_scheme', 'WRE': 'examiner_report'}


def split(value):
    return [item for item in value.split(',') if item]


def read_review(path):
    objects = {}
    for line in path.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        label, primary, crossover, difficulty, dependencies, preview = line.split('|')
        if label in objects or not primary or not preview or difficulty not in {'easy', 'medium', 'hard'}:
            raise ValueError(f'{path.name}: invalid or duplicated tag row {label}')
        objects[label] = {'primary': split(primary), 'crossover': split(crossover), 'difficulty': difficulty,
                          'dependencies': split(dependencies), 'preview': preview}
    return objects


def source_records(source):
    documents = json.loads((source / 'manifest.json').read_text())['records']
    for item in documents:
        path = source / item['file_name']
        if not path.is_file():
            yield {k: v for k, v in item.items() if k not in {'local_path', 'error', 'sha256'}}, None
            continue
        raw = path.read_bytes()
        if len(raw) != item['bytes'] or hashlib.sha1(raw).hexdigest() != item['publisher_sha1']:
            raise ValueError(f'{path.name}: publisher digest mismatch')
        sha256 = hashlib.sha256(raw).hexdigest()
        if item.get('sha256', sha256) != sha256:
            raise ValueError(f'{path.name}: SHA-256 mismatch')
        yield {**{k: v for k, v in item.items() if k not in {'local_path', 'error'}}, 'sha256': sha256}, path


def paper_key(component, month, year):
    return f'AQA_7357_{2000+int(year)}_{SERIES[month].upper()}_{int(component):02}'


def build_paper(key, documents, repo, resource_urls=None):
    _, _, year, series, component = key.split('_')
    component_title = COMPONENTS[str(int(component))]
    qp, qp_path = documents['question_paper']
    ms, ms_path = documents['mark_scheme']
    reviews = read_review(REVIEW_DIR / (key + '.tsv'))
    with fitz.open(qp_path) as qdoc, fitz.open(ms_path) as mdoc:
        segments, maximum = extract_questions(qdoc)
        assign_workspaces(key, qp['sha256'], segments)
        units = [s for s in segments if s.marks is not None]
        if set(reviews) != {s.label for s in units} or any(LOST.search(s.text) for s in segments):
            raise ValueError(f'{key}: review must match every available printed tariff')
        schemes = (extract_archived_schemes(mdoc, units, source_sha256=ms['sha256']) if int(year) < 2022
                   else extract_schemes(mdoc, units))
        assets, questions, stem_regions, full_regions, unit_ids = {}, [], {}, {}, {}
        prior, sequence = None, Counter()
        for unit in segments:
            # Some AQA writing guides are isolated underscore text objects.
            # Only the inter-part bridges may discard an inkless source band.
            usable = []
            for band in unit.bridge:
                try:
                    render(qdoc, [band])
                except ValueError as error:
                    if not str(error).startswith('Inkless crop'):
                        raise
                else:
                    usable.append(band)
            unit.bridge = usable
            full_regions.setdefault(unit.number, []).extend(unit.regions + unit.bridge)
            if unit.marks is None:
                stem_regions.setdefault(unit.number, []).append(unit)

        def asset(name, doc, regions):
            filename = f'{name}.webp'
            if filename not in assets:
                assets[filename] = render(doc, regions)[0]
            return f'assets/{SLUG}/{key}/{filename}'

        for unit in units:
            review = reviews[unit.label]
            index = sequence[unit.number]
            sequence[unit.number] += 1
            ident = f'Q{int(unit.number):02}_U{index + 1:02}'
            unit_ids[unit.label] = f'{key}_{ident}'
            all_tags = review['primary'] + review['crossover']
            dependencies = [unit_ids[label] for label in review['dependencies'] if label in unit_ids]
            if len(dependencies) != len(review['dependencies']) or unit_ids[unit.label] in dependencies:
                raise ValueError(f'{key}: dependency must name an earlier unit of {unit.label}')
            intros = [intro for intro in stem_regions.get(unit.number, []) if unit.part.startswith(intro.part)]
            context, context_regions = {}, [region for s in intros for region in s.regions]
            lead_in = prior.bridge if prior is not None and prior.number == unit.number else []
            if lead_in:
                context['lead_in_image_url'] = asset(f'{ident}_lead_in', qdoc, lead_in)
            for intro in intros:
                name = f'Q{int(unit.number):02}_intro' + ''.join(re.findall(r'\w+', intro.part))
                context.setdefault('intros', []).append({'label': 'Question introduction', 'image_url': asset(name, qdoc, intro.regions)})
            if sum(1 for s in units if s.number == unit.number) > 1:
                context['full_question_image_url'] = asset(f'Q{int(unit.number):02}_full', qdoc, full_regions[unit.number])
                context['full_scheme_pdf_url'] = ms['url']
            # Part (b)(iii) uses the formula explicitly given in (b)(i).
            # The (b)(ii) result remains a scored dependency.
            if key == 'AQA_7357_2025_JUNE_01' and unit.label == '9(b)(iii)':
                if qp['sha256'] != '1d3fa916c9d8c74c912f2a018758d92ef3018245372d254b8075ab39717fab70':
                    raise ValueError(f'{key}: recheck the given formula crop for this source revision')
                formula = [source_region(qdoc, 7, fitz.Rect(252, 569, 324, 610))]
                context_regions.extend(formula)
                context['figures'] = [{
                    'label': 'Formula given in part (b)(i)',
                    'source': 'question_paper',
                    'image_url': asset(f'{ident}_given_formula', qdoc, formula),
                }]
            if '3.21.1' in all_tags and (dataset := (resource_urls or {}).get('vehicle' if int(year) >= 2020 else 'food')):
                context['official_resources'] = [{'kind': 'data_set', 'label': 'AQA large data set for this series (XLSX)', 'url': dataset}]
            record = {
                'question_id': unit_ids[unit.label], 'parent_question_id': f'{key}_Q{int(unit.number):02}',
                'source_type': 'real_past_paper', 'paper_id': key, 'subject_id': SUBJECT_ID, 'board': 'AQA',
                'level': 'A-Level', 'subject': 'Mathematics', 'spec_code': '7357', 'qualification_code': '7357',
                'is_as': False, 'is_official_sample': False, 'subject_category': 'STEM', 'year': int(year),
                'series': series.title(), 'component': component, 'question_number': unit.number,
                'marks': unit.marks, 'estimated_minutes': max(1, round(unit.marks * 1.2)),
                'difficulty': review['difficulty'], 'introduced_year': max(POINT_YEARS[tag] for tag in all_tags),
                'primary_spec_points': [spec_id(tag) for tag in review['primary']],
                'crossover_spec_points': [spec_id(tag) for tag in review['crossover']], 'preview_text': review['preview'],
                'include_in_custom_pool': True, 'scheme_scope': 'part' if unit.part else 'full_question',
                'scheme_question_number': unit.number,
                'content': {'question_image_url': asset(ident, qdoc, unit.regions),
                            'mark_scheme_image_url': asset(f'{ident}_scheme', mdoc, schemes[unit.label])},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                               'question_source_sha256': qp['sha256'], 'scheme_source_sha256': ms['sha256'],
                               'question_source_url': qp['url'], 'scheme_source_url': ms['url'],
                               'source_regions': unit.regions, 'scheme_regions': schemes[unit.label],
                               'context_regions': context_regions, 'original_parts': [unit.part],
                               'original_tariff_indices': [index], 'part_scheme_check': 'verified',
                               'difficulty_basis': review['preview'], 'year_basis': 'Latest teaching year among reviewed skills.'},
            }
            if unit.part:
                record.update(part_label=unit.part, scheme_part=unit.part)
            if dependencies:
                record['depends_on_question_ids'] = dependencies
            if lead_in:
                record['provenance']['source_lead_in_regions'] = lead_in
            if context:
                record['context'] = context
            questions.append(record)
            prior = unit

    paper = {'paper_id': key, 'paper_type': 'real_past_paper', 'subject_id': SUBJECT_ID, 'board': 'AQA',
             'level': 'A-Level', 'subject': 'Mathematics', 'spec_code': '7357', 'qualification_code': '7357',
             'is_as': False, 'year': int(year), 'series': series.title(), 'paper_code': component,
             'title': f'{series.title()} {year} · Paper {int(component)}: {component_title}',
             'total_marks': maximum, 'duration_minutes': 120, 'is_official_sample': False,
             'full_paper_pdf_url': qp['url'], 'full_mark_scheme_pdf_url': ms['url'], 'official_source_url': qp['url']}
    report_sections = 0
    if 'examiner_report' in documents and documents['examiner_report'][1]:
        source, path = documents['examiner_report']
        paper['examiner_report_url'] = source['url']
        with fitz.open(path) as doc:
            if key == 'AQA_7357_2023_JUNE_01':
                report, crops = extract_report(doc, paper, source, units)
                report['review_status'] = 'model_reviewed'
            else:
                report = report_page_links(doc, paper, source, units, unit_ids)
                crops = {}
        report_sections = len(report['sections'])
        report_dir = repo / 'data/imports' / SLUG / 'reports'
        for name, raw in crops.items():
            path = report_dir / 'img' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        write_json(report_dir / f'{key}.json', report)
        for stale in (report_dir / 'img').glob(f'{key}_*.webp'):
            if stale.name not in crops:
                stale.unlink()
    write_pack(SLUG, paper, questions, assets, repo=repo)
    return {'paper_id': key, 'file': f'{SLUG}/{key}.json', 'subject_id': SUBJECT_ID,
            'original_questions': len(sequence), 'scored_units': len(questions), 'validated_marks': maximum,
            'scoped_report_sections': report_sections}


def pending_review(key, documents):
    result = {'paper_id': key, 'reason': 'Unit-level review pending'}
    try:
        with fitz.open(documents['question_paper'][1]) as qdoc:
            segments, maximum = extract_questions(qdoc)
            assign_workspaces(key, documents['question_paper'][0]['sha256'], segments)
    except ValueError as error:
        result['question_review_blocker'] = str(error)
        return result
    units = [unit for unit in segments if unit.marks is not None]
    result.update(printed_marks=maximum, printed_scored_units=len(units))
    source, path = documents['mark_scheme']
    try:
        with fitz.open(path) as mdoc:
            if int(key.split('_')[2]) < 2022:
                extract_archived_schemes(mdoc, units, source_sha256=source['sha256'])
            else:
                extract_schemes(mdoc, units)
    except ValueError as error:
        result['scheme_review_blocker'] = str(error)
    else:
        result['scheme_tariffs_reconciled'] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True, help='7357 directory with publisher manifest and PDFs')
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args()
    groups, resource_urls = {}, {}
    for source, path in source_records(args.sources):
        if path and source['file_name'] == 'AQA-AS-A-MATHS-LDS-2019-2020.XLSX':
            resource_urls['vehicle'] = source['url']
        elif path and source['file_name'] == '10024.xlsx':
            resource_urls['food'] = source['url']
        match = EXAM.fullmatch(source['file_name'])
        if match:
            component, kind, month, year = match.groups()
            groups.setdefault(paper_key(component, month, year), {})[KIND[kind]] = source, path
    import_dir = args.repo / 'data/imports' / SLUG
    write_json(args.repo / 'data/specs' / f'{SUBJECT_ID}.json', build_spec())
    write_json(import_dir / 'subject.json', SUBJECT)
    accepted, pending = [], []
    for key, documents in sorted(groups.items()):
        missing = [kind for kind in ('question_paper', 'mark_scheme') if not documents.get(kind, (None, None))[1]]
        if missing:
            pending.append({'paper_id': key, 'reason': 'Publisher source pending', 'documents': missing})
        elif not (REVIEW_DIR / f'{key}.tsv').is_file():
            pending.append(pending_review(key, documents))
        else:
            result = build_paper(key, documents, args.repo, resource_urls)
            accepted.append(result)
            print(result, flush=True)
    write_json(import_dir / 'coverage.json', {'subject_id': SUBJECT_ID, 'status': 'partial' if pending else 'complete', 'indexed': False,
               'accepted': accepted, 'pending': pending, 'reviewer_type': 'model',
               'notes': ['The assessment register includes sample and practice sets, historical ZIPs and alternative editions.',
                         'June 2026 releases are not included in the verified local cache.']})


if __name__ == '__main__':
    main()

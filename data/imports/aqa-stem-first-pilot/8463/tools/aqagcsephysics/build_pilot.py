#!/usr/bin/env python3
"""Build the locally reviewed June 2025 AQA 8463 question pilot from pinned PDFs."""

import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import sys

import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/boards'), str(ROOT / 'tools/boards/aqa')]
from common.packs import write_json, write_pack
from science_layout import extract as question_layout, source_region
from science_render import render
from science_schemes import extract as scheme_layout

SUBJECT_ID = 'AQA_GCSE_PHYS_8463'
SUBJECT = 'Physics (Triple / Separate Science)'
SLUG = 'aqagcsephysics'
SOURCE_PAGE = 'https://www.aqa.org.uk/subjects/physics/gcse/physics-8463/assessment-resources'
SPEC = 'https://www.aqa.org.uk/subjects/physics/gcse/physics-8463/specification'
ACK_URL = 'https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF'
ACK_SHA = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'
TOPICS = {
    '4.1': ('Energy', {'4.1.1.4': 'Power'}),
    '4.2': ('Electricity', {
        '4.2.1.3': 'Current, resistance and potential difference',
        '4.2.4.2': 'Power in electrical appliances',
    }),
}
REVIEW = {
    '1F': {
        '02.4': (1, 9, 4, ('4.2.4.2', '4.1.1.4'), 'Recall the relationship between energy, power and time'),
        '02.5': (3, 10, 4, ('4.2.4.2', '4.1.1.4'), 'Calculate time from energy transferred and power'),
    },
    '1H': {
        '03.2': (1, 12, 5, ('4.2.1.3',), 'Identify the relationship between current, potential difference and resistance'),
        '03.3': (4, 12, 5, ('4.2.1.3',), 'Determine resistance from a current–potential difference graph'),
    },
}
STEM_03_3 = (8, (42, 61, 538, 641))
# The printed answer rule underneath its tariff is outside the text-led crop.
PROMPT_02_4 = (9, (42, 105, 539, 170))


def point_id(code):
    return 'AQA_GCSE_PHYS_' + code


def exact_documents(scratch):
    manifest = json.loads((scratch / 'sources.json').read_text())
    files = {entry['file_name']: entry for entry in manifest}
    assert len(manifest) == len(files) == 8
    for name, entry in files.items():
        assert re.fullmatch(r'AQA-84631[FH]-(QP|MS|WRE|INS)-JUN25\.PDF', name)
        data = (scratch / name).read_bytes()
        assert data.startswith(b'%PDF-') and len(data) == entry['bytes']
        assert sha1(data).hexdigest() == entry['publisher_sha1']
        assert sha256(data).hexdigest() == entry['sha256']
        assert entry['url'] == f"https://cdn.sanity.io/files/p28bar15/green/{entry['publisher_sha1']}.pdf"
    with fitz.open(scratch / 'acknowledgements.pdf') as ack:
        assert sha256((scratch / 'acknowledgements.pdf').read_bytes()).hexdigest() == ACK_SHA
        text = ''.join(page.get_text() for page in ack)
        assert 'JUNE 2025' in text.upper() and not re.search(r'\b(?:8463|physics)\b', text, re.I)
    return files


def pilot_paper(scratch, sources, component, repo):
    tier = 'Foundation' if component.endswith('F') else 'Higher'
    pid = f'AQA_8463_2025_JUNE_{component}'
    docs = {kind: sources[f'AQA-8463{component}-{kind}-JUN25.PDF'] for kind in ('QP', 'MS', 'WRE', 'INS')}
    paths = {kind: scratch / entry['file_name'] for kind, entry in docs.items()}
    links = {kind: entry['url'] for kind, entry in docs.items()}
    hashes = {kind: entry['sha256'] for kind, entry in docs.items()}
    source = question_layout(paths['QP'])
    units = {unit['label']: unit for unit in source['units']}
    assert source['expected_marks'] == sum(unit['marks'] for unit in units.values()) == 100
    assert not source['issues']
    schemes, _ = scheme_layout(paths['MS'], source['units'])
    refs = {
        'subject_id': SUBJECT_ID, 'subject': SUBJECT, 'board': 'AQA', 'level': 'GCSE',
        'spec_code': '8463', 'qualification_code': '8463', 'series': 'June', 'year': 2025,
        'tier': tier, 'calculator': True, 'is_as': False, 'science': 'Physics',
    }
    questions, report_sections, assets = [], [], {}

    with fitz.open(paths['QP']) as qp, fitz.open(paths['MS']) as ms, fitz.open(paths['WRE']) as wre, fitz.open(paths['INS']) as ins:
        report_page_count = len(wre)
        for doc in (qp, ms, wre):
            assert f'8463/{component}' in doc[0].get_text()
        insert_cover = ' '.join(ins[0].get_text().split())
        assert 'GCSE Physics (8463)' in insert_cover and 'IN JUNE 2025 ONLY' in insert_cover
        shared_instruction = units[next(iter(REVIEW[component]))]['lead_in_regions']
        assert len(shared_instruction) == 1 and shared_instruction[0]['page'] == 9
        for label, (marks, scheme_page, report_page, codes, preview) in REVIEW[component].items():
            unit, scheme = units[label], schemes[label]
            assert unit['page'] == 9 and unit['marks'] == scheme['marks'] == marks and not unit['removed']
            assert not unit['dependencies'] and scheme['regions'][0]['page'] == scheme_page
            assert label in {line.strip() for line in wre[report_page - 1].get_text().splitlines()}
            parent, part = label.split('.')
            key = f'Q{parent}_{part}'
            name = f'{key}.webp'
            scheme_name = f'{key}_scheme.webp'
            lead_name = f'Q{parent}_equation_instruction.webp'
            prompt_regions = unit['regions']
            if component == '1F' and label == '02.4':
                prompt_page, prompt_box = PROMPT_02_4
                prompt_regions = [source_region(qp, prompt_page - 1, fitz.Rect(*prompt_box))]
            assets[name] = render(qp, prompt_regions, scale=2)
            assets[scheme_name] = render(ms, scheme['regions'], scale=2)
            if lead_name not in assets:
                assets[lead_name] = render(qp, shared_instruction, scale=2)
            asset_root = f'assets/{SLUG}/{pid}/'
            context = {
                'lead_in_image_url': asset_root + lead_name,
                'full_question_pdf_url': f"{links['QP']}#page={6 if component == '1F' else 8}",
                'full_scheme_pdf_url': links['MS'], 'official_scheme_required': True,
                'official_resources': [{
                    'kind': 'data_sheet', 'label': 'June 2025 AQA 8463 Physics Equations Sheet (PDF)',
                    'url': links['INS'],
                }],
            }
            stem = []
            if label == '03.3':
                stem_page, bbox = STEM_03_3
                stem = [source_region(qp, stem_page - 1, fitz.Rect(*bbox))]
                stem_name = f'{key}_context.webp'
                assets[stem_name] = render(qp, stem, scale=2)
                context['stem_image_url'] = asset_root + stem_name
            provenance = {
                'review_status': 'model_reviewed', 'reviewer_type': 'model',
                'qualification_code': '8463', 'tier': tier, 'original_parts': [label], 'printed_tariffs': [marks],
                'part_scheme_check': 'printed_label_and_tariff_reconciled',
                'question_source_sha256': hashes['QP'], 'scheme_source_sha256': hashes['MS'],
                'question_source_url': f"{links['QP']}#page=9",
                'scheme_source_url': f"{links['MS']}#page={scheme_page}",
                'source_regions': prompt_regions, 'source_lead_in_regions': shared_instruction,
                'context_regions': stem, 'scheme_regions': scheme['regions'], 'official_codes': list(codes),
                'difficulty_basis': 'Reviewed against task type and printed tariff',
            }
            if component == '1H':
                provenance['required_practical_codes'] = ['RPA4']
            questions.append({
                **refs, 'paper_id': pid, 'question_id': f'{pid}_{key}',
                'parent_question_id': f'{pid}_Q{parent}', 'question_number': str(int(parent)), 'part_label': label,
                'component': component, 'source_type': 'real_past_paper', 'subject_category': 'STEM',
                'marks': marks, 'estimated_minutes': marks, 'difficulty': 'easy' if marks == 1 else 'medium',
                'primary_spec_points': list(map(point_id, codes)), 'crossover_spec_points': [],
                'preview_text': preview, 'include_in_custom_pool': True, 'depends_on_question_ids': [],
                'scheme_scope': 'part', 'scheme_question_number': label, 'context': context, 'provenance': provenance,
                'content': {
                    'question_html': '', 'mark_scheme_html': '',
                    'question_image_url': asset_root + name, 'mark_scheme_image_url': asset_root + scheme_name,
                },
            })
            report_sections.append({
                'id': key, 'heading': f'Question {label}', 'targets': [{'q': parent, 'part': label}],
                'pages': [report_page], 'paras': [],
            })

    paper = {
        **refs, 'paper_id': pid, 'paper_type': 'real_past_paper', 'paper_code': component,
        'official_paper_code': f'8463/{component}', 'title': f'June 2025 · Paper 1 ({tier}) · Pilot parts',
        'total_marks': 100, 'duration_minutes': 105, 'coverage_status': 'partial',
        'available_marks': sum(q['marks'] for q in questions),
        'practice_coverage_note': 'Use the listed pilot parts for practice. Open the official PDF for the full paper.',
        'question_ids': [q['question_id'] for q in questions],
        'official_source_url': links['QP'], 'full_paper_pdf_url': links['QP'], 'full_mark_scheme_pdf_url': links['MS'],
        'examiner_report_url': links['WRE'], 'data_sheet_url': links['INS'],
        'question_source_sha256': hashes['QP'], 'scheme_source_sha256': hashes['MS'],
    }
    report = {
        'format': 'examiner-report-text-v1', 'source_kind': 'examiner_report', 'source_host': 'official',
        'paper_id': pid, 'subject_id': SUBJECT_ID, 'source_url': links['WRE'],
        'source_sha256': hashes['WRE'], 'source_pages': report_page_count,
        'coverage_status': 'page_only', 'sections': report_sections,
    }
    pack_index = write_pack(SLUG, paper, questions, assets, repo=repo)
    report_file = f'{SLUG}/{pid}.json'
    write_json(repo / 'data/reports' / report_file, report)
    return pack_index, (pid, {'file': report_file, 'source_url': links['WRE']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scratch', required=True, type=Path)
    parser.add_argument('--repo', default=ROOT, type=Path)
    args = parser.parse_args()
    files = exact_documents(args.scratch)
    fragments = args.repo / 'data/imports' / SLUG
    packs, reports = zip(*(pilot_paper(args.scratch, files, component, args.repo) for component in REVIEW))
    topics = [
        {'id': point_id(code), 'title': title, 'code': code,
         'points': [{'id': point_id(ref), 'code': ref, 'title': label, 'official_reference': {
             'code': ref, 'papers': ['1'], 'tiers': ['Foundation', 'Higher'],
         }} for ref, label in points.items()]}
        for code, (title, points) in TOPICS.items()
    ]
    subject = {
        'subject_id': SUBJECT_ID, 'level': 'GCSE', 'subject': SUBJECT, 'board': 'AQA', 'spec_code': '8463',
        'subject_category': 'STEM', 'category_group': 'stem', 'sp_prefix': 'AQA_GCSE_PHYS', 'id_stem': 'AQA_8463',
        'official_url': SOURCE_PAGE, 'practice_modes': ['individual'], 'grade_scheme': 'gcse',
        'has_written_exam': True, 'tiers': ['Foundation', 'Higher'], 'tier_required': True,
        'extra_hard': False, 'has_catalogue': True, 'spec_notes': 'June 2025 Paper 1 pilot parts',
    }
    for kind in ('papers', 'questions'):
        base_file = args.repo / 'data' / kind / f'{SUBJECT_ID}.json'
        if not base_file.exists():
            write_json(base_file, [])
    write_json(fragments / 'subject.json', subject)
    write_json(fragments / 'pack-index-fragment.json', list(packs))
    write_json(fragments / 'report-index-fragment.json', {'papers': dict(reports)})
    write_json(fragments / 'assessment-sources.json', {
        'catalogue_url': SOURCE_PAGE, 'records': list(files.values()),
        'acknowledgements': {'url': ACK_URL, 'sha256': ACK_SHA, 'match_for_8463': False},
    })
    write_json(args.repo / 'data/specs' / f'{SUBJECT_ID}.json', {
        'subject_id': SUBJECT_ID, 'specification_version': 'AQA 8463',
        'official_source_url': SPEC, 'order_status': 'verified',
        'point_order': [point['id'] for topic in topics for point in topic['points']],
        'sections': [{'id': point_id('PAPER_1'), 'title': 'Paper 1 pilot topics', 'topics': topics}],
    })


if __name__ == '__main__':
    main()

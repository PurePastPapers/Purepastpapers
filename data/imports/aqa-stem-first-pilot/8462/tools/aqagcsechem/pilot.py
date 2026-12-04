"""Build the June 2025 Question 1 pilot for all four AQA 8462 components."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
from hashlib import sha256
from pathlib import Path

import fitz

from tools.boards.aqa import science_layout, science_schemes
from tools.boards.aqa.discover import catalogue_records
from tools.boards.aqa.science_build import check_identity, documents_for, source_groups, unit_id
from tools.boards.aqa.science_render import render
from tools.boards.aqa.science_reports import report_sections
from tools.boards.common.cache import cache_resource, fetch_bytes
from tools.boards.common.packs import write_json, write_pack

SLUG = 'aqagcsechem'
SUBJECT = 'AQA_GCSE_CHEM_8462'
PREFIX = 'AQA_GCSE_CHEM'
SPEC_URL = 'https://cdn.sanity.io/files/p28bar15/green/4b1d5e819ad08a3b6d2ee6d8ed3514487c2255b4.pdf'
ASSESSMENT_URL = 'https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/assessment-resources'
ACK_URL = 'https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF'
SPEC_HASH = 'e73a5320c62b589c691823cd235a5790c106c246f12762b72b94e06b1bf6ca1c'
ACK_HASH = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'
REVIEWED_SOURCE_HASHES = {
    'AQA-84621F-INS-JUN25.PDF': 'b32786f7d7011eb692d8edb21773bad409ed8abb42ffef6ed42f558683ae5d3b',
    'AQA-84621F-MS-JUN25.PDF': 'bb08b5ebcf1c0494f013fd9abc71aeff171ae5f76269b721c05224127e4c6277',
    'AQA-84621F-QP-JUN25.PDF': '31b9031fd7d5240d553174a20fd8efd87b092a4c3a5135bc6aa52cb2c31d1007',
    'AQA-84621F-WRE-JUN25.PDF': '86884c0b56e70f1fc1f7e0a2269a95a011f0d660fa670a14a0b7a2153f39d696',
    'AQA-84621H-INS-JUN25.PDF': 'd16966dfd8025f783e9d62550d70e5026591125cd9536bb6c6185794c915e7c8',
    'AQA-84621H-MS-JUN25.PDF': '102467e5b26d98783cf992942711f7aa9524e17a7fcf07be8f4f960e06d037ec',
    'AQA-84621H-QP-JUN25.PDF': '0447fba372b8fe061f72d84924ae2eb5fa4acbaa38b130cac82d577e8c5763bd',
    'AQA-84621H-WRE-JUN25.PDF': '0dc7eeb01883783085fcbaa543d03b3bb6b5fc013c23a865e0e88d9b27475270',
    'AQA-84622F-INS-JUN25.PDF': 'fd2a4a36f1a0608d6b82c814bf06bcbd361eb7f4b2b9ebf32124512021381132',
    'AQA-84622F-MS-JUN25.PDF': '31ee44a7d8eec349370fb234f7b568d54cad65c5f5e4a910a8167958e67756ef',
    'AQA-84622F-QP-JUN25.PDF': 'c98cb8034fd95964ebcc65e80364da3b24ed1fcdd7e0f5ed267eff25e35d7060',
    'AQA-84622F-WRE-JUN25.PDF': '94f183fc5537d9d8a5b3ad28cedb1d32487b92866e0f70dceec690053f431739',
    'AQA-84622H-INS-JUN25.PDF': '8ecaf5aa5e5d829210abc67eba63df9d11b1b597c27a48524caed17be0bdb3e7',
    'AQA-84622H-MS-JUN25.PDF': '5c6f5f52d8b14e6fb3d44820a48711703f42de271b1744853e8c5ab07123a2b1',
    'AQA-84622H-QP-JUN25.PDF': 'f19ff74a8c4c84b26c831ac09c52bb4a16b94301a2b3a6947eb5a543bd3137ea',
    'AQA-84622H-WRE-JUN25.PDF': '682ea576c5cbb1c8c28d054624632d592405143e97d75dbca8695859a7602daf',
}
TOPICS = {
    '1F': ('4.1.1.1', '4.1.1.1', '4.1.1.1', '4.1.1.1'),
    '1H': ('4.1.2.3', '4.1.2.3', '4.1.1.7', '4.1.2.2', '4.1.2.4', '4.1.1.5', '4.1.1.6'),
    '2F': ('4.8.3.1', '4.8.3.1', '4.8.3.3', '4.8.3.5', '4.2.2.1', '4.8.3.2', '4.8.3.4'),
    '2H': ('4.10.1.2', '4.10.1.2', '4.10.1.2', '4.10.1.2', '4.3.2.5', '4.10.1.2'),
}
ADDITIONAL_TOPICS = {
    ('1H', '01.2'): ('4.2.2.7', '4.2.2.8'),
    ('2F', '01.5'): ('4.8.3.5',),
    ('2H', '01.5'): ('4.10.1.2',),
}
# Physically reviewed PDF-point crop bottoms for graphics and text that
# extend below the final extracted text baseline.
QUESTION_BOTTOM = {
    ('1F', '01.1'): 317,
    ('1H', '01.2'): 465, ('1H', '01.7'): 586,
    ('2F', '01.2'): 694, ('2F', '01.3'): 232, ('2F', '01.4'): 449,
    ('2F', '01.6'): 454, ('2F', '01.7'): 726,
}
PRACTICAL = {
    '2F': {'01.1': 7, '01.2': 7, '01.4': 7, '01.6': 7},
    '2H': {'01.1': 8, '01.2': 8, '01.3': 8, '01.4': 8, '01.5': 8},
}
PART_HOLDS = {
    '1F': {'scheme_layout': ['07.2', '09.3']},
    '1H': {'scheme_layout': ['02.3', '07.1', '09.1'], 'third_party_context': ['07']},
    '2F': {'scheme_layout': ['10.1'], 'third_party_context': ['09']},
    # The acknowledgements name Figure 8. The booklet labels its hydrocarbon
    # image Figure 2. Hold both affected parents until the ambiguity is resolved.
    '2H': {'scheme_layout': ['03.1'], 'third_party_context': ['02', '08']},
}
CONFIG = {'spec_code': '8462', 'subject': 'Chemistry', 'slug': SLUG, 'first_year': 2018,
          'components': TOPICS}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prepare_sources(cache):
    directory = cache / '8462'
    directory.mkdir(parents=True, exist_ok=True)
    catalogue = catalogue_records(fetch_bytes(ASSESSMENT_URL).decode(), '8462')
    matched = [row for row in catalogue if row['file_name'] in REVIEWED_SOURCE_HASHES]
    if len(matched) != len(REVIEWED_SOURCE_HASHES) or {r['file_name'] for r in matched} != REVIEWED_SOURCE_HASHES.keys():
        raise ValueError('An official pilot source has disappeared or has ambiguous editions')

    def get(row):
        return cache_resource(row, directory, cache/'sha256')

    with ThreadPoolExecutor(max_workers=5) as pool:
        records = list(pool.map(get, matched))
    write_json(directory/'manifest.json', {'spec_code': '8462', 'pages': [ASSESSMENT_URL], 'records': records})
    for name, url, expected in (
        ('8462-spec.pdf', SPEC_URL, SPEC_HASH),
        ('ack-jun25.pdf', ACK_URL, ACK_HASH),
    ):
        target = cache/name
        if not target.is_file() or digest(target) != expected:
            raw = fetch_bytes(url)
            if sha256(raw).hexdigest() != expected or not raw.startswith(b'%PDF-'):
                raise ValueError(f'{name}: the official source revision has changed')
            target.write_bytes(raw)


def specification(path):
    if digest(path) != SPEC_HASH:
        raise ValueError('Unexpected specification revision')
    tree = {'subject_id': SUBJECT, 'official_source_url': SPEC_URL, 'source_document_sha256': SPEC_HASH,
            'specification_version': 'AQA Chemistry 8462 v1.2, 16 January 2026',
            'review_status': 'source_extracted_official_pdf_outline', 'order_status': 'verified',
            'sections': [{'id': PREFIX + '_CONTENT', 'title': 'AQA Chemistry specification', 'topics': []}]}
    topics = tree['sections'][0]['topics']
    leaves = {}
    with fitz.open(path) as document:
        for _, heading, page in document.get_toc():
            match = re.fullmatch(r'(4\.\d+(?:\.\d+)*)\s+(.+)', ' '.join(heading.split()))
            if not match:
                continue
            code, title = match.groups()
            lengths = code.split('.')
            topic_number = int(lengths[1])
            if topic_number > 10:
                continue
            entry = {'id': f'{PREFIX}_{code}', 'code': code,
                     'title': re.sub(r'\s*\(HT only\)$', '', title)}
            if len(lengths) == 2:
                topics.append({**entry, 'kind': 'topic', 'points': []})
            elif len(lengths) == 4:
                scope = (1, 2) if topic_number <= 3 else (1,) if topic_number <= 5 else (2,)
                tiers = ('H',) if title.endswith('(HT only)') else ('F', 'H')
                entry['official_reference'] = {'code': code, 'source_pages': [page],
                                               'component_codes': [f'8462/{p}{t}' for p in scope for t in tiers]}
                if tiers == ('H',):
                    entry['tier'] = 'Higher'
                leaves[code] = entry
                topics[-1]['points'].append(entry)
    tree['point_order'] = [point['id'] for point in leaves.values()]
    return tree, leaves


def reviewed_units(component, documents):
    layout = science_layout.extract(documents['question_paper']['local_path'])
    units = layout['units']
    if (layout['issues'] or layout['expected_marks'] != 100 or layout['duration_minutes'] != 105
            or sum(unit['marks'] for unit in units) != 100):
        raise ValueError(f'{component}: question labels and tariffs do not reconcile to the official cap')
    schemes, errors = science_schemes.extract(documents['mark_scheme']['local_path'], units)
    blocked = PART_HOLDS[component]['scheme_layout']
    if sorted(error.partition(':')[0] for error in errors) != sorted(blocked):
        raise ValueError(f'{component}: unexpected mark scheme alignment errors')
    first = [unit for unit in units if unit['parent'] == '01']
    with fitz.open(documents['question_paper']['local_path']) as source:
        for unit in first:
            if bottom := QUESTION_BOTTOM.get((component, unit['label'])):
                region = unit['regions'][-1]
                region['bbox'][3] = round(bottom / source[region['page'] - 1].rect.height, 6)
    if component == '2H':
        # 01.5 supplies its own measured masses and equation. The question
        # refers back to the shared experiment, but needs no earlier answer.
        calculation, interpretation = first[4:]
        calculation['dependencies'] = []
        table = calculation['context_regions'][-1]
        table['bbox'][3] = round(191 / 841.92, 6)
        interpretation['context_regions'] = calculation['context_regions']
    ahead = set()
    for unit in first:
        label = unit['label']
        if (unit['removed'] or not unit['regions'] or label not in schemes
                or schemes[label]['marks'] != unit['marks'] or not set(unit['dependencies']) <= ahead):
            raise ValueError(f'{component}/{label}: source or dependency needs review')
        ahead.add(label)
    if [u['label'] for u in first] != [f'01.{i + 1}' for i in range(len(TOPICS[component]))]:
        raise ValueError(f'{component}: topic review must match the exact question labels')
    return first, schemes


def build_pack(group, documents, leaves, output):
    component, pid = group['component'], group['paper_id']
    tier = {'F': 'Foundation', 'H': 'Higher'}[component[1]]
    visible, schemes = reviewed_units(component, documents)
    question = documents['question_paper']
    scheme = documents['mark_scheme']
    insert = documents['insert']
    report = documents['examiner_report']
    refs = {'subject_id': SUBJECT, 'subject': 'Chemistry (Triple / Separate Science)', 'board': 'AQA',
            'level': 'GCSE', 'spec_code': '8462', 'qualification_code': '8462', 'series': 'June',
            'year': 2025, 'tier': tier}
    links = {'official_source_url': question['url'], 'full_paper_pdf_url': question['url'],
             'full_mark_scheme_pdf_url': scheme['url'], 'examiner_report_url': report['url'],
             'insert_pdf_url': insert['url']}
    paper = {**refs, **links, 'paper_id': pid, 'paper_code': component, 'official_paper_code': f'8462/{component}',
             'title': f'June 2025 · Paper {component[0]} ({tier})', 'paper_type': 'real_past_paper',
             'total_marks': 100, 'duration_minutes': 105, 'coverage_status': 'partial',
             'available_marks': sum(u['marks'] for u in visible),
             'practice_coverage_note': 'Question 1 is available in this pilot.',
             'question_ids': [unit_id(pid, u['label']) for u in visible],
             'question_source_sha256': question['sha256'], 'scheme_source_sha256': scheme['sha256']}
    assets, records = {}, []
    with fitz.open(question['local_path']) as qdoc, fitz.open(scheme['local_path']) as mdoc:
        def crop(doc, regions, name):
            if name not in assets:
                assets[name] = render(doc, regions)
            return f'assets/{SLUG}/{pid}/{name}'

        full_question = science_layout.merge_regions([r for u in visible for key in
                                                       ('context_regions', 'regions') for r in u[key]])
        full_scheme = science_layout.merge_regions([r for u in visible for r in schemes[u['label']]['regions']])
        common = {'official_scheme_required': True, 'full_question_pdf_url': f"{question['url']}#page=2",
                  'full_scheme_pdf_url': scheme['url'],
                  'full_question_image_url': crop(qdoc, full_question, 'Q01_full.webp'),
                  'full_scheme_image_url': crop(mdoc, full_scheme, 'Q01_full_scheme.webp'),
                  'official_resources': [{'kind': 'periodic_table', 'label': 'Official periodic table (PDF)',
                                           'url': insert['url']}]}
        for unit, topic in zip(visible, TOPICS[component], strict=True):
            label, marks = unit['label'], unit['marks']
            name = 'Q' + label.replace('.', '_')
            point = leaves[topic]
            codes = [topic, *ADDITIONAL_TOPICS.get((component, label), ())]
            if any(f'8462/{component}' not in leaves[code]['official_reference']['component_codes'] for code in codes):
                raise ValueError(f'{component}/{label}: topic outside the component scope')
            row = schemes[label]
            context = dict(common)
            regions = unit['context_regions']
            if regions:
                fingerprint = sha256(json.dumps(regions).encode()).hexdigest()[:16]
                context['stem_image_url'] = crop(qdoc, regions, f'CTX_{fingerprint}.webp')
            records.append({
                **refs, 'paper_id': pid, 'question_id': unit_id(pid, label),
                'parent_question_id': pid + '_Q01', 'question_number': '1', 'part_label': label,
                'scheme_question_number': label, 'scheme_scope': 'part', 'component': component,
                'marks': marks, 'estimated_minutes': max(1, round(marks * 1.05)),
                'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 4 else 'hard',
                'source_type': 'real_past_paper', 'subject_category': 'STEM', 'include_in_custom_pool': True,
                'primary_spec_points': [leaves[code]['id'] for code in codes], 'crossover_spec_points': [],
                'preview_text': point['title'], 'context': context,
                'depends_on_question_ids': [unit_id(pid, other) for other in unit['dependencies']],
                'content': {'question_html': '', 'mark_scheme_html': '',
                            'question_image_url': crop(qdoc, unit['regions'], name + '.webp'),
                            'mark_scheme_image_url': crop(mdoc, row['regions'], name + '_scheme.webp')},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                               'question_source_url': f"{question['url']}#page={unit['page']}",
                               'scheme_source_url': f"{scheme['url']}#page={row['regions'][0]['page']}",
                               'question_source_sha256': question['sha256'], 'scheme_source_sha256': scheme['sha256'],
                               'extraction_version': science_layout.VERSION, 'original_parts': [label],
                               'printed_tariffs': [marks], 'official_codes': codes,
                               **({'required_practical': practical} if (practical := PRACTICAL.get(component, {}).get(label)) else {}),
                               'source_regions': unit['regions'], 'scheme_regions': row['regions'],
                               'context_regions': regions, 'part_scheme_check': 'printed_label_and_tariff_reconciled'},
            })
    pack = write_pack(SLUG, paper, records, assets, repo=output)
    report_data = report_sections(report['local_path'], report, paper, visible)
    report_path = f'{SLUG}/{pid}.json'
    write_json(output/'data/reports'/report_path, report_data)
    return pack, {'file': report_path, 'subject_id': SUBJECT, 'source_url': report['url']}, {
        'paper_id': pid, 'tier': tier, 'parts': len(visible), 'marks': paper['available_marks'],
        'asset_count': len(assets), 'report_page_links': len(report_data['sections']),
        'remaining_question_parents': '02 and later',
        'known_holds': PART_HOLDS[component], 'documents': {
            k: {key: value for key, value in r.items() if key != 'local_path'} for k, r in documents.items()
        }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--fetch', action='store_true', help='cache only the official public June 2025 pilot sources')
    args = parser.parse_args()
    sources, output = args.sources.resolve(), args.output.resolve()
    if args.fetch:
        prepare_sources(sources)
    if digest(sources/'ack-jun25.pdf') != ACK_HASH:
        raise ValueError('Unexpected June 2025 copyright acknowledgement revision')
    spec, leaves = specification(sources/'8462-spec.pdf')
    groups = source_groups(sources/'8462', CONFIG)
    index, reports, coverage = [], {}, []
    for component in TOPICS:
        group = groups[f'AQA_8462_2025_JUNE_{component}']
        documents, blockers = documents_for(group)
        if blockers or set(documents) != {'question_paper', 'mark_scheme', 'examiner_report', 'insert'}:
            raise ValueError(f'{component}: incomplete public source set: {blockers}')
        if any(document['sha256'] != REVIEWED_SOURCE_HASHES.get(document['file_name']) for document in documents.values()):
            raise ValueError(f'{component}: source revision changed after visual review')
        check_identity(group, documents, CONFIG)
        with fitz.open(documents['insert']['local_path']) as insert:
            if len(insert) != 1 or '8462' not in insert[0].get_text() or 'papers v6' not in insert[0].get_text():
                raise ValueError(f'{component}: periodic table must be the issued version 6')
        pack, report, facts = build_pack(group, documents, leaves, output)
        index.append(pack)
        reports[facts['paper_id']] = report
        coverage.append(facts)
    subject = {'subject_id': SUBJECT, 'subject': 'Chemistry (Triple / Separate Science)',
               'level': 'GCSE', 'board': 'AQA', 'spec_code': '8462', 'sp_prefix': PREFIX,
               'spec_notes': 'Paper 1 (topics 1–5) and Paper 2 (topics 6–10 and principles from topics 1–3)',
               'subject_category': 'STEM', 'category_group': 'stem', 'id_stem': 'AQA_8462',
               'official_url': ASSESSMENT_URL, 'practice_modes': ['timed_test', 'individual'],
               'grade_scheme': 'gcse', 'has_written_exam': True, 'tiers': ['Foundation', 'Higher'],
               'tier_required': True, 'has_catalogue': True}
    for kind in ('papers', 'questions'):
        path = output/'data'/kind/f'{SUBJECT}.json'
        if not path.exists():
            write_json(path, [])
    write_json(output/'data/specs'/f'{SUBJECT}.json', spec)
    manifest = {'subject_id': SUBJECT, 'status': 'partial_june_2025_pilot', 'embedded_pdfs': 0,
                'scope': 'Standard print Question 1 only for 8462/1F, 1H, 2F and 2H',
                'assessment_source': ASSESSMENT_URL, 'acknowledgements_url': ACK_URL,
                'acknowledgements_sha256': ACK_HASH, 'papers': coverage}
    write_json(output/'data/imports'/SLUG/'pilot-coverage.json', manifest)
    write_json(output/'data/imports'/SLUG/'integration-fragments.json',
               {'subject': subject, 'packs': index, 'report_entries': reports})
    print([(row['paper_id'], row['parts'], row['marks'], row['report_page_links']) for row in coverage])


if __name__ == '__main__':
    main()

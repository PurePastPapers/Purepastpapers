"""Build June 2025 AQA Chemistry 8462 Paper 2 with reviewed source geometry."""

import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re

import fitz

from tools.boards.aqa import science_layout as layout, science_schemes
from tools.boards.aqa.science_render import render
from tools.boards.aqa.science_reports import report_sections
from tools.boards.common.packs import ROOT, write_json, write_pack

SLUG = 'aqagcsechem'
PILOT = ROOT / 'data/imports/aqa-stem-first-pilot/8462/data'
PACKAGE = ROOT / 'data/imports/aqa-chemistry-8462-june-2025-paper2'
SOURCE_KINDS = ('question_paper', 'mark_scheme', 'examiner_report', 'insert')
ACK_URL = 'https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF'
ACK_HASH = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'

FORMS = {
    '2F': {
        'printed_parts': 64, 'available_parts': 57, 'held_parent': '09',
        'held_question_pages': {28, 29, 30, 31}, 'held_scheme_pages': {23, 24},
        'level': ('10.1', 25, (42, 109, 552, 675)),
        # Printed text, graphics or box borders extending below the text-layer cut.
        'bottoms': {
            '02.1': 338, '02.2': 489, '02.3': 702, '02.7': 681, '02.8': 298,
            '03.4': 593, '03.6': 297, '04.1': 525, '04.2': 569, '04.6': 298,
            '04.7': 640, '05.4': 616, '05.5': 303, '06.3': 430, '06.4': 622,
            '06.5': 346, '06.6': 623, '07.2': 432, '07.3': 718, '10.3': 543,
        },
        'context': {
            **dict.fromkeys(('02.1', '02.2', '02.3', '02.4'), [(5, 63, 153)]),
            '02.5': [(7, 62, 86)], '02.6': [(7, 62, 86)],
            '02.8': [(8, 62, 86)], '02.9': [(8, 62, 86)],
            **dict.fromkeys(('03.1', '03.2', '03.3'), [(9, 63, 210)]),
            '03.4': [(10, 62, 256)], '03.5': [(10, 62, 86)],
            '04.1': [(12, 63, 143)], '04.2': [(13, 62, 359)], '04.3': [(13, 62, 359)],
            '04.4': [(14, 63, 257)], '04.5': [(14, 63, 257)],
            '04.6': [(14, 63, 257), (15, 62, 86)],
            '05.1': [(16, 63, 360)], '05.3': [(17, 62, 113)],
            **dict.fromkeys(('06.1', '06.2', '06.3'), [(20, 63, 549)]),
            '06.4': [(22, 62, 347)], '06.5': [(22, 62, 347)],
            **dict.fromkeys(('07.1', '07.2', '07.3', '07.4'), [(24, 63, 127)]),
            **dict.fromkeys(('08.1', '08.2', '08.3', '08.4'), [(26, 63, 248)]),
            **dict.fromkeys(('08.5', '08.6'), [(26, 63, 248), (27, 62, 192)]),
            '10.1': [(32, 63, 87)],
        },
    },
    '2H': {
        'printed_parts': 51, 'available_parts': 44, 'held_parent': '02',
        'held_question_pages': {4, 5, 6, 7}, 'held_scheme_pages': {10, 11},
        'level': ('03.1', 12, (42, 109, 552, 675)),
        'bottoms': {'03.3': 543, '05.4': 739, '07.6': 703, '07.7': 303, '09.3': 256},
        'context': {
            '03.1': [(8, 63, 87)], '04.1': [(10, 63, 87)],
            '04.2': [(10, 63, 87)], '04.3': [(10, 329, 529)],
            '05.1': [(13, 63, 87)], '05.3': [(14, 61, 86)], '05.4': [(14, 61, 86)],
            '06.1': [(16, 63, 220)], '06.2': [(16, 63, 220)],
            '06.3': [(17, 62, 87)], '06.4': [(17, 62, 87)],
            '06.5': [(18, 62, 113)], '06.6': [(18, 62, 113)],
            **dict.fromkeys(('07.1', '07.2', '07.3'), [(19, 63, 333)]),
            '07.4': [(20, 62, 113)], '07.5': [(20, 62, 113)],
            '07.7': [(21, 62, 100)],
            **dict.fromkeys(('08.1', '08.2', '08.3', '08.4'), [(22, 63, 580)]),
            **dict.fromkeys(('09.1', '09.2', '09.3'), [(26, 63, 231)]),
        },
    },
}


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def pdf_bounds(doc, region):
    page = doc[region['page'] - 1]
    return fitz.Rect([value * (page.rect.width if index % 2 == 0 else page.rect.height)
                      for index, value in enumerate(region['bbox'])])


def source_documents(source_cache, pilot, paper_id):
    manifest = read(pilot / 'imports/aqagcsechem/pilot-coverage.json')
    row = next(paper for paper in manifest['papers'] if paper['paper_id'] == paper_id)
    documents = row['documents']
    if tuple(documents) != SOURCE_KINDS or sha(source_cache / 'ack-jun25.pdf') != ACK_HASH:
        raise ValueError('Expected public source set or acknowledgements revision changed')
    for kind, document in documents.items():
        document['path'] = source_cache / '8462' / document['file_name']
        if sha(document['path']) != document['sha256']:
            raise ValueError(f'{kind}: source byte equality is required')
    return documents


def marking_rows(path, units, all_units, scheme, level):
    label, number, bounds = level
    rows, errors = science_schemes.extract(path, units)
    if [error.partition(':')[0] for error in errors] != [label]:
        raise ValueError(f'Unexpected scheme alignment gaps: {errors}')
    page = scheme[number - 1]
    area = fitz.Rect(bounds)
    lines = [row for row in layout.lines(page) if area.contains((row.box.tl + row.box.br) / 2)]
    found_labels = [row.text for row in lines if row.box.x0 < 100 and re.fullmatch(r'\d{2}\.\d', row.text)]
    bands = [row.text for row in sorted(lines, key=lambda row: row.box.y0)
             if 449 < row.box.x0 < row.box.x1 < 483 and re.fullmatch(r'\d(?:–\d)?', row.text)]
    if found_labels != [label] or bands != ['5–6', '3–4', '1–2', '0']:
        raise ValueError(f'{label}: expected official six-mark level bands')
    rows[label] = {'regions': [layout.source_region(scheme, number - 1, area)], 'marks': 6}
    for row in rows.values():
        row['regions'] = layout.merge_regions(row['regions'])

    totals = {}
    for page in scheme:
        lines = list(layout.lines(page))
        for line in lines:
            match = re.fullmatch(r'Total Question (\d+)', line.text, re.I)
            if not match:
                continue
            candidates = [r for r in lines if r.box.x0 > page.rect.width * .7 and r.text.isdecimal()
                          and abs((r.box.y0 + r.box.y1) - (line.box.y0 + line.box.y1)) < 3]
            if len(candidates) != 1:
                raise ValueError(f'Question {match[1]}: expected one official scheme total')
            totals[f'{int(match[1]):02d}'] = int(candidates[0].text)
    if totals != parent_totals(all_units):
        raise ValueError('Question totals do not match the official scheme')
    if any(rows.get(unit['label'], {}).get('marks') != unit['marks'] for unit in units):
        raise ValueError('A mark scheme row is missing or does not reconcile')
    return rows


def parent_totals(units):
    totals = {}
    for unit in units:
        parent = unit['parent']
        totals[parent] = totals.get(parent, 0) + unit['marks']
    return totals


def topic_codes(scheme, regions):
    refs = []
    for region in regions:
        page = scheme[region['page'] - 1]
        rect = pdf_bounds(scheme, region)
        col = fitz.Rect(page.rect.width * .83, rect.y0, rect.x1, rect.y1)
        refs.extend(re.findall(r'\b(?:4\.\d+(?:\.\d+){1,2}|RPA\s*\d+)\b', page.get_text(clip=col)))
    return list(dict.fromkeys(refs))


def reviewed_geometry(doc, unit, form):
    label = unit['label']
    prompt = unit['regions']
    if bottom := form['bottoms'].get(label):
        last = prompt[-1]
        bounds = pdf_bounds(doc, last)
        bounds.y1 = bottom
        prompt = prompt[:-1] + [layout.source_region(doc, last['page'] - 1, bounds)]
    context = [layout.source_region(doc, page - 1, fitz.Rect(41.7, top, 537.7, bottom))
               for page, top, bottom in form['context'].get(label, ())]
    return prompt, context


def build(source_cache, output, pilot, component, form):
    paper_id = f'AQA_8462_2025_JUNE_{component}'
    held_parent = form['held_parent']
    documents = source_documents(source_cache, pilot, paper_id)
    q, m, report, insert = (documents[kind] for kind in SOURCE_KINDS)
    original = read(pilot / 'packs' / SLUG / f'{paper_id}.json')
    original_assets = read(pilot / f'{SLUG}-assets' / f'{paper_id}.json')['assets']
    original_spec = read(pilot / 'specs/AQA_GCSE_CHEM_8462.json')
    points = {point['code']: point for section in original_spec['sections']
              for topic in section['topics'] for point in topic['points']}
    ids = {row['part_label']: row['question_id'] for row in original['questions']}
    assets = {name: base64.b64decode(asset['base64']) for name, asset in original_assets.items()}
    tag_review = {}
    paper = original['papers'][0]
    units_source = layout.extract(q['path'])
    units = units_source['units']
    if (units_source['issues'] or units_source['expected_marks'] != 100 or units_source['duration_minutes'] != 105
            or len(units) != form['printed_parts'] or sum(unit['marks'] for unit in units) != 100
            or any(unit['removed'] or not unit['regions'] for unit in units if unit['parent'] != held_parent)):
        raise ValueError('Question paper coverage or tariffs do not match the 100-mark paper')
    with fitz.open(q['path']) as qp, fitz.open(m['path']) as ms:
        eligible = [u for u in units if u['parent'] != held_parent]
        held = [u for u in units if u['parent'] == held_parent]
        held_marks = sum(u['marks'] for u in held)
        if len(eligible) != form['available_parts'] or len(held) != 7 or held_marks != 9:
            raise ValueError(f'Question {held_parent} printed cap no longer reconciles')
        schemes = marking_rows(m['path'], eligible, units, ms, form['level'])
        new = [unit for unit in eligible if unit['label'] not in ids]
        geometry = {unit['label']: reviewed_geometry(qp, unit, form) for unit in new}
        records = list(original['questions'])
        refs = {key: paper[key] for key in ('subject_id', 'subject', 'board', 'level', 'spec_code',
                                           'qualification_code', 'series', 'year', 'tier', 'paper_id')}
        def crop(document, regions, name):
            if name not in assets:
                assets[name] = render(document, regions)
            return f'assets/{SLUG}/{paper_id}/{name}'

        for unit in new:
            label, parent, marks = unit['label'], unit['parent'], unit['marks']
            part_id = f'{paper_id}_Q{label.replace(".", "_")}'
            name = 'Q' + label.replace('.', '_')
            own, context = geometry[label]
            siblings = [u for u in new if u['parent'] == parent]
            full_prompt = layout.merge_regions([region for u in siblings for group in geometry[u['label']] for region in group])
            full_scheme = layout.merge_regions([region for u in siblings for region in schemes[u['label']]['regions']])
            row = schemes[label]
            if any(region['page'] in form['held_question_pages'] for region in own + context + full_prompt):
                raise ValueError(f'{label}: question image intersects a held page')
            if any(region['page'] in form['held_scheme_pages'] for region in row['regions'] + full_scheme):
                raise ValueError(f'{label}: mark scheme image intersects a held page')
            evidence_codes = topic_codes(ms, row['regions'])
            practicals = [int(code[3:]) for code in evidence_codes if code.startswith('RPA')]
            printed_codes = [code for code in evidence_codes if not code.startswith('RPA')]
            codes = list(printed_codes)
            crossover_codes = []
            if component == '2H' and label == '05.7' and '4.3.5' in codes:
                codes.remove('4.3.5')
                tag_review[label] = 'The printed 4.3.5 gas-volume reference has no leaf in the staged specification tree. Retained in source provenance.'
            if component == '2H' and label == '06.6' and not codes:
                codes = ['4.6.1.3']
                crossover_codes = ['4.4.2.6']
                tag_review[label] = 'The marking table leaves its spec-reference cell blank. Tags follow the weak-acid and collision-theory marking points.'
            if (not codes or len(practicals) > 1 or any(code not in points or f'8462/{component}' not in points[code]['official_reference']['component_codes']
                                                       for code in codes)):
                raise ValueError(f'{label}: verify printed topic and practical references')
            first_page = full_prompt[0]['page']
            ctx = {
                'official_scheme_required': True, 'full_question_pdf_url': f"{q['url']}#page={first_page}",
                'full_scheme_pdf_url': m['url'],
                'full_question_image_url': crop(qp, full_prompt, f'Q{parent}_full.webp'),
                'full_scheme_image_url': crop(ms, full_scheme, f'Q{parent}_full_scheme.webp'),
                'official_resources': [{'kind': 'periodic_table', 'label': 'Official periodic table (PDF)',
                                        'url': insert['url']}],
            }
            if context:
                fingerprint = sha256(json.dumps(context).encode()).hexdigest()[:16]
                ctx['stem_image_url'] = crop(qp, context, f'CTX_{fingerprint}.webp')
            # The reviewed candidates need earlier official data/context only.
            # In particular the concentration, gas volume and rate calculations
            # supply the data themselves and do not require a preceding answer.
            question = {
                **refs, 'question_id': part_id, 'parent_question_id': f'{paper_id}_Q{parent}',
                'question_number': str(int(parent)), 'part_label': label,
                'scheme_question_number': label, 'scheme_scope': 'part', 'component': component,
                'marks': marks, 'estimated_minutes': max(1, round(marks * 1.05)),
                'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 4 else 'hard',
                'extended_response': marks >= 6, 'source_type': 'real_past_paper',
                'subject_category': 'STEM', 'include_in_custom_pool': True,
                'primary_spec_points': [points[code]['id'] for code in codes],
                'crossover_spec_points': [points[code]['id'] for code in crossover_codes],
                'preview_text': points[codes[0]]['title'],
                'context': ctx, 'depends_on_question_ids': [],
                'content': {'question_html': '', 'mark_scheme_html': '',
                            'question_image_url': crop(qp, own, f'{name}.webp'),
                            'mark_scheme_image_url': crop(ms, row['regions'], f'{name}_scheme.webp')},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                               'question_source_url': f"{q['url']}#page={unit['page']}",
                               'scheme_source_url': f"{m['url']}#page={row['regions'][0]['page']}",
                               'question_source_sha256': q['sha256'], 'scheme_source_sha256': m['sha256'],
                               'extraction_version': 'aqa-8462-paper2-june-2025-v1',
                               'original_parts': [label], 'printed_tariffs': [marks], 'official_codes': printed_codes,
                               **({'topic_review': tag_review[label]} if label in tag_review else {}),
                               **({'required_practical': practicals[0]} if practicals else {}),
                               'source_regions': own, 'scheme_regions': row['regions'], 'context_regions': context,
                               'part_scheme_check': 'printed_label_and_tariff_reconciled'},
            }
            records.append(question)

    paper.update(coverage_status='partial', available_marks=100 - held_marks,
                 practice_coverage_note=f"Question {int(held_parent)} ({held_marks} marks) is available in the official question paper.",
                 question_ids=[question['question_id'] for question in records])
    pack = write_pack(SLUG, paper, records, assets, repo=output)
    summary = report_sections(report['path'], report, paper, eligible)
    report_path = f'{SLUG}/{paper_id}.json'
    write_json(output / 'data/reports' / report_path, summary)
    sections = [section for section in summary['sections'] if section['id'] not in ('section-b',)]
    part_links = [section for section in sections if '.' in section['id']]
    evidence = {
        'paper_id': paper_id, 'subject_id': paper['subject_id'], 'coverage_status': 'partial_paper2',
        'parts': len(records), 'marks': sum(record['marks'] for record in records), 'asset_count': len(assets),
        'examiner_report_part_anchors': len(part_links), 'examiner_report_question_anchors': len(sections)-len(part_links),
        'preserved_pilot_parts': len(ids), 'verified_level_schemes': [form['level'][0]],
        'question_paper_pdf': paper['full_paper_pdf_url'], 'mark_scheme_pdf': paper['full_mark_scheme_pdf_url'],
        'periodic_table_pdf': paper['insert_pdf_url'], 'examiner_report_pdf': paper['examiner_report_url'],
        'question_parent_tariffs': parent_totals(units),
        'topic_tag_review': tag_review,
        'held': {'question_number': int(held_parent), 'marks': held_marks,
                 'printed_parts': [{'label': unit['label'], 'marks': unit['marks']} for unit in held],
                 'reason': 'The AQA acknowledgement credits a third-party image in the held question.',
                 'official_question_page': f"{q['url']}#page={min(form['held_question_pages'])}",
                 'official_mark_scheme_page': f"{m['url']}#page={min(form['held_scheme_pages'])}",
                 'official_acknowledgements': ACK_URL},
        'integration': {'pack': pack, 'report': {'file': report_path, 'subject_id': paper['subject_id'],
                                                'source_url': report['url']}},
        'source_inventory': {kind: {k: v for k, v in record.items() if k != 'path'} for kind, record in documents.items()},
    }
    write_json(output / 'coverage.json', evidence)
    paths = [output / 'coverage.json',
             output / 'data/packs' / pack['file'],
             output / f'data/{SLUG}-assets/{paper_id}.json',
             output / 'data/reports' / report_path]
    write_json(output / 'digests.json',
               {str(path.relative_to(output)): {'sha256': sha(path), 'bytes': path.stat().st_size} for path in paths})
    print(f"{paper_id}: {len(records)} parts, {evidence['marks']} marks, {len(assets)} verified crops; "
          f"{len(part_links)} report part anchors and {len(sections) - len(part_links)} whole-question anchors")


def verify_acknowledged_figures(source_cache, pilot):
    rows = []
    for component, figure, number, use in (
        ('2F', 8, 30, 'Credited butane figure in held Question 9'),
        ('2H', 2, 6, 'Same credited butane figure in held Question 2'),
        ('2H', 8, 24, 'Different catalyst-A results plot in eligible Question 8'),
    ):
        paper_id = f'AQA_8462_2025_JUNE_{component}'
        document = source_documents(source_cache, pilot, paper_id)['question_paper']
        with fitz.open(document['path']) as pdf:
            page = pdf[number - 1]
            captions = [row for row in layout.lines(page) if row.text == f'Figure {figure}']
            if len(captions) != 1:
                raise ValueError(f'{paper_id}: Diagram caption changed')
            images = [image for image in page.get_image_info(hashes=True) if image['bbox'][1] > captions[0].box.y0]
            if len(images) != 1:
                raise ValueError(f'{paper_id}: Diagram image inventory changed')
            image = images[0]
            rows.append({'paper_id': paper_id, 'figure': figure, 'page': number,
                         'source_url': f"{document['url']}#page={number}",
                         'raster_digest': image['digest'].hex(), 'dimensions': [image['width'], image['height']],
                         'scope': use})
    digests = [row['raster_digest'] for row in rows]
    if digests != ['1008087ef194681b06826f284edfa044'] * 2 + ['bdc6c1f94c2a3002846531a674b4b506']:
        raise ValueError('The credited butane image or distinct graph changed')
    return {'acknowledgements_url': ACK_URL, 'acknowledgements_sha256': ACK_HASH, 'figures': rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--output', default=PACKAGE, type=Path)
    parser.add_argument('--pilot', default=PILOT, type=Path, help='path to the #229 Chemistry staging data directory')
    args = parser.parse_args()
    source_cache, output, pilot = args.sources.resolve(), args.output.resolve(), args.pilot.resolve()
    rights_evidence = verify_acknowledged_figures(source_cache, pilot)
    for component, form in FORMS.items():
        build(source_cache, output/component, pilot, component, form)
    write_json(output/'acknowledgement-evidence.json', rights_evidence)
    write_json(output/'digests.json', {path: sha(output/path) for path in
               ('2F/digests.json', '2H/digests.json', 'acknowledgement-evidence.json')})

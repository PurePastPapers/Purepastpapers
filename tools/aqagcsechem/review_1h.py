"""Build June 2025 AQA Chemistry 8462/1H with reviewed source geometry."""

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

PAPER_ID = 'AQA_8462_2025_JUNE_1H'
SLUG = 'aqagcsechem'
PILOT = ROOT / 'data/imports/aqa-stem-first-pilot/8462/data'
PACKAGE = ROOT / 'data/imports/aqa-chemistry-8462-june-2025-1h'
SOURCE_KINDS = ('question_paper', 'mark_scheme', 'examiner_report', 'insert')
HELD_QUESTION = '07'
HELD_QP_PAGES = {20, 21, 22}
HELD_MS_PAGES = {21, 22, 23}
ACK_URL = 'https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF'
ACK_HASH = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'

# Physical question-page bottoms where a matching box, tick box, or prompt
# continues below the generic extractor's last text position.
BOTTOMS = {'02.5': 496, '05.4': 336, '08.5': 482, '09.2': 528}
# Each band supplies page-specific unscored text or graphics. No Question 7
# region is included in the context, prompt, schemes or full-question views.
CONTEXT = {
    '02.1': [(5, 63, 327)], '02.2': [(5, 63, 137)], '02.3': [(7, 62, 419)],
    '03.1': [(9, 63, 181)], '03.2': [(9, 63, 181)], '03.5': [(11, 62, 86)],
    '04.1': [(12, 63, 611)], '04.2': [(12, 63, 611)],
    '04.3': [(13, 349, 374)], '04.4': [(13, 349, 374)],
    '05.1': [(15, 63, 139)], '05.2': [(15, 63, 139)], '05.3': [(15, 63, 139)],
    '05.5': [(17, 62, 86)],
    **dict.fromkeys(('06.1', '06.2', '06.3'), [(18, 63, 113)]),
    **dict.fromkeys(('06.4', '06.5'), [(18, 63, 113), (19, 62, 86)]),
    '08.1': [(23, 63, 87)], '08.2': [(23, 206, 446)],
    '08.5': [(26, 62, 240)], '08.6': [(26, 62, 240)],
    '09.1': [(27, 63, 278)],
}
LEVEL_ROWS = {
    '02.3': (11, (43, 84, 553, 466), (449, 483), ['3–4', '1–2', '0']),
    '09.1': (28, (42, 109, 552, 628), (449, 483), ['5–6', '3–4', '1–2', '0']),
}


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def pdf_bounds(doc, region):
    page = doc[region['page'] - 1]
    return fitz.Rect([value * (page.rect.width if index % 2 == 0 else page.rect.height)
                      for index, value in enumerate(region['bbox'])])


def source_documents(source_cache, pilot):
    manifest = read(pilot / 'imports/aqagcsechem/pilot-coverage.json')
    row = next(paper for paper in manifest['papers'] if paper['paper_id'] == PAPER_ID)
    documents = row['documents']
    if tuple(documents) != SOURCE_KINDS or sha(source_cache / 'ack-jun25.pdf') != ACK_HASH:
        raise ValueError('Expected public source set or acknowledgements revision changed')
    for kind, document in documents.items():
        document['path'] = source_cache / '8462' / document['file_name']
        if sha(document['path']) != document['sha256']:
            raise ValueError(f'{kind}: source byte equality is required')
    return documents


def marking_rows(path, units, all_units, scheme):
    rows, errors = science_schemes.extract(path, units)
    if sorted(error.partition(':')[0] for error in errors) != sorted(LEVEL_ROWS):
        raise ValueError(f'Unexpected scheme alignment gaps: {errors}')
    marks = {unit['label']: unit['marks'] for unit in units}
    for label, (number, bounds, mark_column, expected) in LEVEL_ROWS.items():
        page = scheme[number - 1]
        area = fitz.Rect(bounds)
        lines = [row for row in layout.lines(page) if area.contains((row.box.tl + row.box.br) / 2)]
        found_labels = [row.text for row in lines if row.box.x0 < 100 and re.fullmatch(r'\d\d\.\d', row.text)]
        bands = [row.text for row in sorted(lines, key=lambda row: row.box.y0)
                 if mark_column[0] < row.box.x0 < row.box.x1 < mark_column[1]
                 and re.fullmatch(r'\d(?:–\d)?', row.text)]
        if found_labels != [label] or bands != expected or int(bands[0][-1]) != marks[label]:
            raise ValueError(f'{label}: level bands or printed cap changed')
        rows[label] = {'regions': [layout.source_region(scheme, number - 1, area)], 'marks': marks[label]}
    page = scheme[29]
    continuation = fitz.Rect(43, 84, 553, 467)
    continuation_text = page.get_text(clip=continuation)
    if 'alternative approach 2:' not in continuation_text or continuation_text.count('(1)') != 5:
        raise ValueError('09.2: page 30 alternative marking guidance changed')
    rows['09.2']['regions'].append(layout.source_region(scheme, page.number, continuation))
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


def reviewed_geometry(doc, unit):
    label = unit['label']
    prompt = unit['regions']
    if bottom := BOTTOMS.get(label):
        last = prompt[-1]
        bounds = pdf_bounds(doc, last)
        bounds.y1 = bottom
        prompt = prompt[:-1] + [layout.source_region(doc, last['page'] - 1, bounds)]
    context = [layout.source_region(doc, page - 1, fitz.Rect(41.7, top, 537.7, bottom))
               for page, top, bottom in CONTEXT.get(label, ())]
    return prompt, context


def build(source_cache, output, pilot):
    documents = source_documents(source_cache, pilot)
    q, m, report, insert = (documents[kind] for kind in SOURCE_KINDS)
    original = read(pilot / 'packs' / SLUG / f'{PAPER_ID}.json')
    original_assets = read(pilot / f'{SLUG}-assets' / f'{PAPER_ID}.json')['assets']
    original_spec = read(pilot / 'specs/AQA_GCSE_CHEM_8462.json')
    points = {point['code']: point for section in original_spec['sections']
              for topic in section['topics'] for point in topic['points']}
    ids = {row['part_label']: row['question_id'] for row in original['questions']}
    assets = {name: base64.b64decode(asset['base64']) for name, asset in original_assets.items()}
    paper = original['papers'][0]
    units_source = layout.extract(q['path'])
    units = units_source['units']
    if (units_source['issues'] or units_source['expected_marks'] != 100 or units_source['duration_minutes'] != 105
            or len(units) != 47 or sum(unit['marks'] for unit in units) != 100
            or any(unit['removed'] or not unit['regions'] for unit in units if unit['parent'] != HELD_QUESTION)):
        raise ValueError('Question paper coverage or tariffs do not match the 100-mark 1F paper')
    with fitz.open(q['path']) as qp, fitz.open(m['path']) as ms:
        eligible = [u for u in units if u['parent'] != HELD_QUESTION]
        held = [u for u in units if u['parent'] == HELD_QUESTION]
        held_marks = sum(u['marks'] for u in held)
        if len(eligible) != 43 or len(held) != 4 or held_marks != 11:
            raise ValueError('Question 7 printed cap no longer reconciles')
        schemes = marking_rows(m['path'], eligible, units, ms)
        new = [unit for unit in eligible if unit['label'] not in ids]
        geometry = {unit['label']: reviewed_geometry(qp, unit) for unit in new}
        records = list(original['questions'])
        refs = {key: paper[key] for key in ('subject_id', 'subject', 'board', 'level', 'spec_code',
                                           'qualification_code', 'series', 'year', 'tier', 'paper_id')}
        def crop(document, regions, name):
            if name not in assets:
                assets[name] = render(document, regions)
            return f'assets/{SLUG}/{PAPER_ID}/{name}'

        for unit in new:
            label, parent, marks = unit['label'], unit['parent'], unit['marks']
            part_id = f'{PAPER_ID}_Q{label.replace(".", "_")}'
            name = 'Q' + label.replace('.', '_')
            own, context = geometry[label]
            siblings = [u for u in new if u['parent'] == parent]
            full_prompt = layout.merge_regions([region for u in siblings for group in geometry[u['label']] for region in group])
            full_scheme = layout.merge_regions([region for u in siblings for region in schemes[u['label']]['regions']])
            row = schemes[label]
            if any(region['page'] in HELD_QP_PAGES for region in own + context + full_prompt):
                raise ValueError(f'{label}: question image intersects a held page')
            if any(region['page'] in HELD_MS_PAGES for region in row['regions'] + full_scheme):
                raise ValueError(f'{label}: mark scheme image intersects a held page')
            codes = topic_codes(ms, row['regions'])
            practicals = [int(code[3:]) for code in codes if code.startswith('RPA')]
            codes = [code for code in codes if not code.startswith('RPA')]
            if (not codes or len(practicals) > 1 or any(code not in points or f'8462/1H' not in points[code]['official_reference']['component_codes']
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
            # 09.2 supplies its own measurements and equation, so its marks
            # are independent of the practical method written for 09.1.
            question = {
                **refs, 'question_id': part_id, 'parent_question_id': f'{PAPER_ID}_Q{parent}',
                'question_number': str(int(parent)), 'part_label': label,
                'scheme_question_number': label, 'scheme_scope': 'part', 'component': '1H',
                'marks': marks, 'estimated_minutes': max(1, round(marks * 1.05)),
                'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 4 else 'hard',
                'extended_response': marks >= 6, 'source_type': 'real_past_paper',
                'subject_category': 'STEM', 'include_in_custom_pool': True,
                'primary_spec_points': [points[code]['id'] for code in codes],
                'crossover_spec_points': [], 'preview_text': points[codes[0]]['title'],
                'context': ctx, 'depends_on_question_ids': [],
                'content': {'question_html': '', 'mark_scheme_html': '',
                            'question_image_url': crop(qp, own, f'{name}.webp'),
                            'mark_scheme_image_url': crop(ms, row['regions'], f'{name}_scheme.webp')},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                               'question_source_url': f"{q['url']}#page={unit['page']}",
                               'scheme_source_url': f"{m['url']}#page={row['regions'][0]['page']}",
                               'question_source_sha256': q['sha256'], 'scheme_source_sha256': m['sha256'],
                               'extraction_version': 'aqa-8462-1h-june-2025-v1',
                               'original_parts': [label], 'printed_tariffs': [marks], 'official_codes': codes,
                               **({'required_practical': practicals[0]} if practicals else {}),
                               'source_regions': own, 'scheme_regions': row['regions'], 'context_regions': context,
                               'part_scheme_check': 'printed_label_and_tariff_reconciled'},
            }
            records.append(question)

    paper.update(coverage_status='partial', available_marks=100 - held_marks,
                 practice_coverage_note='Question 7 (11 marks) is available in the official question paper.',
                 question_ids=[question['question_id'] for question in records])
    pack = write_pack(SLUG, paper, records, assets, repo=output)
    summary = report_sections(report['path'], report, paper, eligible)
    report_path = f'{SLUG}/{PAPER_ID}.json'
    write_json(output / 'data/reports' / report_path, summary)
    sections = [section for section in summary['sections'] if section['id'] not in ('section-b',)]
    part_links = [section for section in sections if '.' in section['id']]
    evidence = {
        'paper_id': PAPER_ID, 'subject_id': paper['subject_id'], 'coverage_status': 'partial_1h_only',
        'parts': len(records), 'marks': sum(record['marks'] for record in records), 'asset_count': len(assets),
        'examiner_report_part_anchors': len(part_links), 'examiner_report_question_anchors': len(sections)-len(part_links),
        'preserved_pilot_parts': len(ids), 'verified_level_schemes': sorted(LEVEL_ROWS),
        'question_paper_pdf': paper['full_paper_pdf_url'], 'mark_scheme_pdf': paper['full_mark_scheme_pdf_url'],
        'periodic_table_pdf': paper['insert_pdf_url'], 'examiner_report_pdf': paper['examiner_report_url'],
        'question_parent_tariffs': parent_totals(units),
        'verified_scheme_continuations': {'09.2': [29, 30]},
        'held': {'question_number': 7, 'marks': held_marks,
                 'printed_parts': [{'label': unit['label'], 'marks': unit['marks']} for unit in held],
                 'reason': 'The AQA acknowledgement credits a third-party image in Question 7.',
                 'official_question_page': f"{q['url']}#page=20",
                 'official_mark_scheme_page': f"{m['url']}#page=21",
                 'official_acknowledgements': ACK_URL},
        'integration': {'pack': pack, 'report': {'file': report_path, 'subject_id': paper['subject_id'],
                                                'source_url': report['url']}},
        'source_inventory': {kind: {k: v for k, v in record.items() if k != 'path'} for kind, record in documents.items()},
    }
    write_json(output / 'coverage.json', evidence)
    paths = [output / 'coverage.json',
             output / 'data/packs' / pack['file'],
             output / f'data/{SLUG}-assets/{PAPER_ID}.json',
             output / 'data/reports' / report_path]
    write_json(output / 'digests.json',
               {str(path.relative_to(output)): {'sha256': sha(path), 'bytes': path.stat().st_size} for path in paths})
    print(f"{PAPER_ID}: {len(records)} parts, {evidence['marks']} marks, {len(assets)} verified crops; "
          f"{len(part_links)} report part anchors and {len(sections) - len(part_links)} whole-question anchors")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--output', default=PACKAGE, type=Path)
    parser.add_argument('--pilot', default=PILOT, type=Path, help='path to the #229 Chemistry staging data directory')
    args = parser.parse_args()
    build(args.sources.resolve(), args.output.resolve(), args.pilot.resolve())

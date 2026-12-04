"""Build June 2025 AQA Chemistry 8462/1F with reviewed source geometry."""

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

PAPER_ID = 'AQA_8462_2025_JUNE_1F'
SLUG = 'aqagcsechem'
PILOT = ROOT / 'data/imports/aqa-stem-first-pilot/8462/data'
PACKAGE = ROOT / 'data/imports/aqa-chemistry-8462-june-2025-1f'
SOURCE_KINDS = ('question_paper', 'mark_scheme', 'examiner_report', 'insert')
ACK_HASH = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'

# Physical question-page bottoms where a matching box, tick box, or prompt
# continues below the generic extractor's last text position.
BOTTOMS = {
    '02.1': 291, '02.2': 549, '02.3': 604, '02.4': 249, '02.5': 665,
    '02.6': 262, '02.7': 467, '02.8': 602, '02.9': 737,
    '03.1': 236, '03.5': 518,
    '04.1': 520, '04.3': 236, '04.6': 435,
    '05.1': 316, '05.2': 731, '05.5': 724, '05.6': 483, '05.7': 730,
    '06.1': 527, '06.2': 762, '06.3': 217,
    '07.1': 754, '08.2': 465, '08.7': 587, '09.5': 496,
}
# The bands are unscored introductions, figures, tables or methods. Set
# each explicitly so no preceding sibling's answer prompt is rendered.
CONTEXT = {
    '02.1': [(5, 63, 87)], '02.2': [(5, 63, 87)],
    **dict.fromkeys(('02.3', '02.4', '02.5', '02.6'), [(6, 64, 229)]),
    **dict.fromkeys(('02.7', '02.8', '02.9'), [(9, 63, 350)]),
    **dict.fromkeys(('03.1', '03.2', '03.3'), [(10, 63, 719)]),
    **dict.fromkeys(('04.1', '04.2', '04.3', '04.4', '04.5'), [(14, 63, 280)]),
    '05.1': [(18, 63, 87)],
    **dict.fromkeys(('05.2', '05.3', '05.4', '05.5'), [(18, 358, 619)]),
    **dict.fromkeys(('05.6', '05.7', '05.8', '05.9'), [(20, 63, 548)]),
    **dict.fromkeys(('06.1', '06.2'), [(24, 63, 323)]),
    '07.1': [(27, 63, 87)],
    **dict.fromkeys(('08.1', '08.2', '08.3', '08.4', '08.5'), [(30, 63, 87)]),
    '08.6': [(30, 63, 87), (32, 62, 87)], '08.7': [(30, 63, 87), (32, 62, 87)],
    '09.1': [(33, 63, 325)], '09.2': [(33, 63, 137)], '09.3': [(35, 62, 419)],
    '10.1': [(37, 63, 181)], '10.2': [(37, 63, 181)], '10.5': [(39, 62, 86)],
}
LEVEL_ROWS = {
    '07.2': (20, (42, 84, 552, 686), (449, 483), ['5–6', '3–4', '1–2', '0']),
    '09.3': (26, (43, 84, 553, 466), (449, 483), ['3–4', '1–2', '0']),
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


def marking_rows(path, units, scheme):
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
    if totals != parent_totals(units):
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
            or len(units) != 60 or sum(unit['marks'] for unit in units) != 100
            or any(unit['removed'] or not unit['regions'] for unit in units)):
        raise ValueError('Question paper coverage or tariffs do not match the 100-mark 1F paper')
    with fitz.open(q['path']) as qp, fitz.open(m['path']) as ms:
        schemes = marking_rows(m['path'], units, ms)
        new = [unit for unit in units if unit['label'] not in ids]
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
            codes = topic_codes(ms, row['regions'])
            practicals = [int(code[3:]) for code in codes if code.startswith('RPA')]
            codes = [code for code in codes if not code.startswith('RPA')]
            if (not codes or len(practicals) > 1 or any(code not in points or points[code].get('tier') == 'Higher'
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
            # No 1F part requires a previous scored answer. In particular 04.5
            # supplies all values, so telling how to change the method in 04.4
            # is independent of calculating the mean.
            question = {
                **refs, 'question_id': part_id, 'parent_question_id': f'{PAPER_ID}_Q{parent}',
                'question_number': str(int(parent)), 'part_label': label,
                'scheme_question_number': label, 'scheme_scope': 'part', 'component': '1F',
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
                               'extraction_version': 'aqa-8462-1f-june-2025-v1',
                               'original_parts': [label], 'printed_tariffs': [marks], 'official_codes': codes,
                               **({'required_practical': practicals[0]} if practicals else {}),
                               'source_regions': own, 'scheme_regions': row['regions'], 'context_regions': context,
                               'part_scheme_check': 'printed_label_and_tariff_reconciled'},
            }
            records.append(question)

    paper.update(coverage_status='complete', available_marks=100,
                 question_ids=[question['question_id'] for question in records])
    paper.pop('practice_coverage_note', None)
    pack = write_pack(SLUG, paper, records, assets, repo=output)
    summary = report_sections(report['path'], report, paper, units)
    report_path = f'{SLUG}/{PAPER_ID}.json'
    write_json(output / 'data/reports' / report_path, summary)
    sections = [section for section in summary['sections'] if section['id'] not in ('section-b',)]
    part_links = [section for section in sections if '.' in section['id']]
    evidence = {
        'paper_id': PAPER_ID, 'subject_id': paper['subject_id'], 'coverage_status': 'complete_1f_only',
        'parts': len(records), 'marks': sum(record['marks'] for record in records), 'asset_count': len(assets),
        'examiner_report_part_anchors': len(part_links), 'examiner_report_question_anchors': len(sections)-len(part_links),
        'preserved_pilot_parts': len(ids), 'verified_level_schemes': sorted(LEVEL_ROWS),
        'question_paper_pdf': paper['full_paper_pdf_url'], 'mark_scheme_pdf': paper['full_mark_scheme_pdf_url'],
        'periodic_table_pdf': paper['insert_pdf_url'], 'examiner_report_pdf': paper['examiner_report_url'],
        'question_parent_tariffs': parent_totals(units),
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

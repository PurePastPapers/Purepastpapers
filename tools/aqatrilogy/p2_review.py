"""Build the standard June 2025 Trilogy Physics Paper 2 review overlays."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
from subprocess import check_output

import fitz

from tools.boards.aqa import science_layout as layout, science_schemes
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json, write_pack

BASELINE = '1324ac562fc56cac66fb6d0a0d14e728ea9e1160'
SLUG = 'aqatrilogy'
PACKAGE = ROOT / 'data/imports/aqa-trilogy-8464-june-2025-p2'
INVENTORY = f'data/imports/{SLUG}/june-2025-sources.json'
SPEC = 'data/specs/AQA_GCSE_COMBSCI_8464.json'
ACK_URL = 'https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF'
ACK_HASH = '69870375324a519e3d2e980bd4953fc2b249124979872cab294a2b9f067ff5f1'
CREDITED_RASTER = '6d839b0999c3ab1a7ac463b80f73cee93f5b4942a257a5716022e485a1966b5f'
PART = re.compile(r'^(\d{1,2}\.\d{1,2})(?:\s|$)')
PARENT = re.compile(r'^Question (\d{1,2})(?:\s|$)', re.I)
TARIFF = re.compile(r'\[(\d+) marks?]')
FORMS = {
    'P2F': {
        'parts': 43, 'held': '06', 'held_qp': {26, 27, 28, 29}, 'held_ms': {16},
        'figure_page': 26, 'figure': 12, 'level': ('07.2', 18),
        'parents': {'01': (2, 5), '02': (6, 9), '03': (10, 15), '04': (16, 21),
                    '05': (23, 25), '07': (30, 32)},
        'bottoms': {'01.2': 588, '02.7': 435, '02.8': 677, '03.6': 237, '04.4': 683, '05.3': 240},
        'stem': {
            '02.5': [(6, 63, 552), (8, 61, 292)], '02.6': [(8, 61, 292)], '02.8': [],
            '03.1': [(10, 63, 124)],
            **dict.fromkeys(('03.2', '03.3', '03.4', '03.5', '03.6', '03.7'), [(10, 63, 124)]),
            '04.3': [(19, 60, 136)], '04.5': [(18, 61, 754), (19, 60, 136)],
            **dict.fromkeys(('07.1', '07.2', '07.3'), [(30, 63, 112)]),
        },
    },
    'P2H': {
        'parts': 27, 'held': '01', 'held_qp': {2, 3, 4, 5}, 'held_ms': {7},
        'figure_page': 2, 'figure': 1, 'level': ('02.2', 9),
        'parents': {'02': (6, 8), '03': (9, 12), '04': (14, 17), '05': (19, 23), '06': (24, 27)},
        'bottoms': {'03.3': 636, '06.1': 354},
        'stem': {
            **dict.fromkeys(('02.1', '02.2', '02.3'), [(6, 63, 112)]),
            '03.4': [(9, 63, 87)], '05.3': [(20, 61, 621)], '05.4': [(20, 61, 279)], '05.5': [(20, 61, 279)],
            '06.2': [(24, 63, 87), (24, 398, 754)], '06.4': [(24, 63, 87), (26, 61, 415)],
        },
    },
}

# Part-level review of the task, visible stimulus, marking requirement and native spec leaves.
BRAKING = [
    'Calculating constant deceleration from stopping distance and initial and final velocity.',
    'Explaining how speed, brake condition and tyre grip affect thinking and braking distance.',
    'Relating higher initial speed to work done by the brakes and overheating.',
]
TOPIC_REVIEW = {
    'P2F': {
        '01.1': 'Identifying the anomalous timing in the measurement of a dive, under the printed speed reference.',
        '01.2': 'Choosing the direction of air resistance for the diver in vertical motion.',
        '01.3': 'Distinguishing a contact force from the listed non-contact forces.',
        '01.4': 'Linking increasing speed to increasing air resistance on the diver.',
        '01.5': 'Calculating a velocity change from deceleration and time.',
        '01.6': 'Calculating resultant force from mass and deceleration using Newton’s second law.',
        '02.1': 'Identifying the independent variable in the cooling and colour practical.',
        '02.2': 'Identifying the control variable in the cooling and colour practical.',
        '02.3': 'Selecting apparatus to measure a controlled volume of water in the radiation practical.',
        '02.4': 'Calculating a cooling rate from temperature change and elapsed minutes.',
        '02.5': 'Completing the scale, axis label and bars for the cooling-rate results.',
        '02.6': 'Estimating the cooling rate for an intermediate colour from the results table.',
        '02.7': 'Identifying infrared radiation as the emission measured in the cooling practical.',
        '02.8': 'Identifying energy as what electromagnetic radiation transfers from the cooling water.',
        '03.1': 'Calculating the distance along the mapped road from its scale.',
        '03.2': 'Calculating weight from mass and gravitational field strength.',
        '03.3': 'Identifying constant acceleration from the straight velocity–time graph.',
        '03.4': 'Calculating distance from the work done and the forward force.',
        '03.5': 'Comparing distance travelled with the magnitude of displacement on the mapped route.',
        '03.6': 'Identifying magnitude without direction as the property of scalar distance.',
        '03.7': 'Reading and summing the daily distances shown on the graph.',
        '04.1': 'Identifying opposite magnetic poles using the attraction shown.',
        '04.2': 'Finding the range of measurements in the magnetic attraction investigation.',
        '04.3': 'Calculating a mean from the repeated distances in the magnetic attraction investigation.',
        '04.4': 'Identifying random errors as the effect reduced by repeating and averaging measurements.',
        '04.5': 'Relating increasing separation to decreasing magnetic force.',
        '04.6': 'Selecting a magnetic material for the pen’s permanent magnet.',
        '04.7': 'Showing compass needle directions in the field of a bar magnet.',
        '05.1': 'Identifying microwaves as the electromagnetic waves used for satellite communication.',
        '05.2': 'Ordering members of the electromagnetic spectrum by frequency.',
        '05.3': 'Identifying the meaning of wave period.',
        '05.4': 'Calculating the period from frequency in GHz and choosing its unit.',
        '05.5': 'Identifying a shared property of electromagnetic waves at different frequencies.',
        '05.6': 'Explaining a practical reason for satellite communication in remote areas.',
        **{f'07.{i}': note for i, note in enumerate(BRAKING, 1)},
    },
    'P2H': {
        **{f'02.{i}': note for i, note in enumerate(BRAKING, 1)},
        '03.1': 'Defining a transverse wave by the direction of oscillation relative to energy transfer.',
        '03.2': 'Identifying a health risk from exposure to ultraviolet radiation.',
        '03.3': 'Comparing the wavelengths of ultraviolet and visible light.',
        '03.4': 'Calculating visible-light wavelength from speed and frequency and converting to nanometres.',
        '03.5': 'Explaining refraction from the change in speed across wave fronts.',
        '03.6': 'Completing a refraction ray diagram using the specified angle and a normal.',
        '04.1': 'Drawing the field pattern around a current-carrying straight wire.',
        '04.2': 'Calculating magnetic flux density from force, current and wire length.',
        '04.3': 'Explaining how opposite magnetic forces on the two sides of a current-carrying loop produce rotation.',
        '05.1': 'Recognizing random error from repeated ice-temperature probe readings.',
        '05.2': 'Determining uncertainty as half the range of repeated probe readings.',
        '05.3': 'Plotting the radiation practical results and drawing a fitted line that excludes the anomaly.',
        '05.4': 'Calculating the rate of temperature change from the black cube’s supplied readings.',
        '05.5': 'Explaining how surface colour affects absorption and how absorption and emission balance at steady temperature.',
        '06.1': 'Comparing a measured swimming speed with a typical walking speed.',
        '06.2': 'Finding distance from a speed–time graph and combining it with work done to get mean forward force.',
        '06.3': 'Recognizing that direction can change at constant speed on a circular track.',
        '06.4': 'Using a changing speed–time gradient to explain increasing deceleration.',
    },
}
SPEC_REF = re.compile(r'(?:6\.\d+(?:\.\d+)*|RPA\s*\d+)')


def verified_spec_codes(scheme, regions):
    codes = []
    for box in regions:
        page = scheme[box['page'] - 1]
        area = rect(scheme, box)
        area.x0 = 480
        codes.extend(ref.replace(' ', '') for ref in SPEC_REF.findall(page.get_text(clip=area)))
    return list(dict.fromkeys(codes))


def baseline(path):
    return json.loads(check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT))


def rect(doc, region):
    page = doc[region['page'] - 1]
    return fitz.Rect([value * (page.rect.width if i % 2 == 0 else page.rect.height)
                      for i, value in enumerate(region['bbox'])])


def region(doc, page, y0, y1):
    return layout.source_region(doc, page - 1, fitz.Rect(41.7, y0, 537.7, y1))


def source_paths(cache, docs, form):
    paths = {}
    for key, spec in docs.items():
        path = cache / spec['file_name']
        raw = path.read_bytes()
        if (sha1(raw).hexdigest() != spec['publisher_sha1'] or len(raw) != spec['bytes']
                or sha256(raw).hexdigest() != spec['sha256']):
            raise ValueError(f'{form} {key}: official bytes changed')
        paths[key] = path
    return paths


def credit(cache, pairs):
    acknowledgement = cache / 'acknowledgements.pdf'
    if sha256(acknowledgement.read_bytes()).hexdigest() != ACK_HASH:
        raise ValueError('Acknowledgements revision changed')
    with fitz.open(acknowledgement) as doc:
        pages = [page.number + 1 for page in doc if all(code in page.get_text()
                 for code in ('8464/P/2F', '8464/P/2H', '155075376'))]
    if len(pages) != 1:
        raise ValueError('Expected both dog-sled credits on one AQA page')
    evidence = {}
    for form, (documents, paths) in pairs.items():
        cfg = FORMS[form]
        with fitz.open(paths['question_paper']) as qp:
            page = qp[cfg['figure_page'] - 1]
            image = next(info for info in page.get_image_info(xrefs=True)
                         if (info['width'], info['height']) == (1450, 817))
            pix = fitz.Pixmap(qp, image['xref'])
            rgb = fitz.Pixmap(fitz.csRGB, pix) if pix.colorspace.n != 3 else pix
            if sha256(rgb.samples).hexdigest() != CREDITED_RASTER or not re.search(
                    rf'Figure {cfg["figure"]}\b', page.get_text()):
                raise ValueError(f'{form}: credited figure identity changed')
            evidence[form] = {'printed_figure': cfg['figure'], 'acknowledged_figure': 12,
                              'held_question': int(cfg['held']), 'physical_page': page.number + 1,
                              'official_link': f'{documents["question_paper"]["url"]}#page={page.number + 1}'}
    return {'acknowledgements_pdf_url': f'{ACK_URL}#page={pages[0]}', 'acknowledgements_sha256': ACK_HASH,
            'credited_image': 'Dog sled 155075376', 'decoded_rgb_sha256': CREDITED_RASTER,
            'dimensions': [1450, 817], 'forms': evidence}


def marking_rows(ms, units, old, level):
    rows, problems = science_schemes.extract(ms.name, units)
    label, page = level
    if [problem.partition(':')[0] for problem in problems] != [label]:
        raise ValueError(f'Unexpected scheme row gaps: {problems}')
    refs = old[label]['provenance']['scheme_regions']
    text = ms[page - 1].get_text(clip=rect(ms, refs[0]))
    if refs[0]['page'] != page or not all(term in text for term in
                                         (label, '5–6', '3–4', '1–2', 'Indicative')):
        raise ValueError(f'{label}: official six-mark level bands changed')
    rows[label] = {'marks': 6, 'regions': refs}
    return rows


def report_bundle(path, meta, paper, units):
    parts = {unit['label'] for unit in units}
    parents = {int(label.split('.')[0]) for label in parts}
    anchors = defaultdict(set)
    with fitz.open(path) as pdf:
        if not all(text in pdf[0].get_text() for text in
                   ('Report on the exam', 'Published: August 2025', paper['official_paper_code'])):
            raise ValueError('Trilogy examiner report cover does not match')
        for page in list(pdf)[5:]:
            for row in layout.lines(page):
                if not 40 <= row.box.x0 <= 44 or not 140 < row.box.y0 < 680:
                    continue
                if hit := PART.match(row.text):
                    label = layout.canonical_label(hit[1])
                    # p18 carries a misplaced editorial placeholder, plus real Q05 commentary.
                    if label in parts and (label, page.number + 1) != ('06.1', 18):
                        anchors[label].add(page.number + 1)
                if (hit := PARENT.match(row.text)) and int(hit[1]) in parents:
                    anchors[f'{int(hit[1]):02}'].add(page.number + 1)
        count = len(pdf)
        if paper['paper_code'] == 'P2H':
            anchors['05.5'].add(19)
    if any(label not in anchors for label in parts):
        raise ValueError(f'{paper["paper_id"]}: missing exact report links for {sorted(parts - anchors.keys())}')
    sections = []
    for label, pages in sorted(anchors.items()):
        parent, _, part = label.partition('.')
        sections.append({'id': f'q-{label}', 'heading': f'Question {label}', 'pages': sorted(pages),
                         'targets': [{'q': str(int(parent)), **({'part': label} if part else {})}], 'paras': []})
    return {'format': 'examiner-report-text-v1', 'extractor_version': 'trilogy-2025-report-pages-v1',
            'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'], 'source_url': meta['url'],
            'source_sha256': meta['sha256'], 'source_pages': count, 'coverage_status': 'page_only',
            'general': {'pages': [], 'paras': []}, 'sections': sections}


def prompt_regions(doc, unit, cfg):
    regions = list(unit['regions'])
    tail = regions[-1]
    page = doc[tail['page'] - 1]
    box = rect(doc, tail)
    bottom = cfg['bottoms'].get(unit['label'], box.y1)
    if 'Tick' in unit['text']:
        # AQA also draws each checkbox edge as a separate narrow filled rectangle.
        shapes = [drawing['rect'] for drawing in page.get_drawings()]
        border_ends = [shape.y1 for shape in shapes if 24 <= shape.width <= 34
                       and shape.height <= 1.2 and 140 < shape.x0 < shape.x1 < box.x1
                       and bottom - 2 <= shape.y0 < bottom + 15]
        if border_ends:
            bottom = max(bottom, max(border_ends) + 2)
    regions[-1] = layout.source_region(doc, page.number, fitz.Rect(box.x0, box.y0, box.x1, bottom))
    printed = [mark for r in regions for mark in TARIFF.findall(doc[r['page'] - 1].get_text(clip=rect(doc, r)))]
    if printed != [str(unit['marks'])]:
        raise ValueError(f'{unit["label"]}: question image has unexpected printed marks {printed}')
    return regions


def verify_scheme_totals(ms, units):
    by_parent = Counter()
    for unit in units:
        by_parent[unit['parent']] += unit['marks']
    seen = {}
    for page in ms:
        lines = layout.lines(page)
        for row in lines:
            if hit := re.fullmatch(r'Total Question (\d+)', row.text, re.I):
                marks = [award.text for award in lines if award.box.x0 > page.rect.width * .7 and award.text.isdecimal()
                         and abs((award.box.y0 + award.box.y1) - (row.box.y0 + row.box.y1)) < 3]
                if len(marks) != 1:
                    raise ValueError(f'{hit[1]}: mark scheme total geometry changed')
                seen[f'{int(hit[1]):02}'] = int(marks[0])
    if seen != dict(by_parent):
        raise ValueError('Official question and scheme parent totals differ')
    return seen


def build_form(form, docs, paths, output, spec):
    cfg = FORMS[form]
    pid = f'AQA_8464_2025_JUNE_{form}'
    old_pack = baseline(f'data/packs/{SLUG}/{pid}.json')
    [paper] = old_pack['papers']
    source = layout.extract(paths['question_paper'])
    units = source['units']
    if (source['issues'] or source['expected_marks'] != 70 or source['duration_minutes'] != 75
            or len(units) != cfg['parts'] or sum(unit['marks'] for unit in units) != 70):
        raise ValueError(f'{form}: printed coverage changed')
    held = [unit for unit in units if unit['parent'] == cfg['held']]
    kept = [unit for unit in units if unit['parent'] != cfg['held']]
    if len(held) != 6 or sum(unit['marks'] for unit in held) != 9 or any(unit['removed'] for unit in kept):
        raise ValueError(f'{form}: expected six held parts totalling nine marks')
    questions = old_pack['questions']
    old = {record['part_label']: record for record in questions}
    if list(old) != [unit['label'] for unit in kept] or set(old) != TOPIC_REVIEW[form].keys():
        raise ValueError(f'{form}: eligible part identity or order changed')
    leaves = {point['id']: point for section in spec['sections'] for topic in section['topics']
              for point in topic['points']}
    assets = {}

    def crop(doc, regions, name):
        if name not in assets:
            assets[name] = render(doc, regions)
        return f'assets/{SLUG}/{pid}/{name}'

    with fitz.open(paths['question_paper']) as qp, fitz.open(paths['mark_scheme']) as ms:
        parent_tariffs = verify_scheme_totals(ms, units)
        schemes = marking_rows(ms, kept, old, cfg['level'])
        if form == 'P2H':
            # Both alternatives carry parenthesized mark awards in the Answers column.
            # The generic extractor recognizes the continuation headers but clips the methods.
            schemes['06.2']['regions'] = [
                layout.source_region(ms, page - 1, fitz.Rect(41.7, y0, 553.4, y1))
                for page, y0, y1 in ((17, 201, 638), (18, 83, 514), (19, 83, 570))
            ]
        full_schemes = {parent: layout.merge_regions([
            box for unit in kept if unit['parent'] == parent for box in schemes[unit['label']]['regions']
        ]) for parent in cfg['parents']}
        for unit, record in zip(kept, questions, strict=True):
            label, parent = unit['label'], unit['parent']
            row = schemes[label]
            proof, content, context = record['provenance'], record['content'], record['context']
            if (record['marks'] != unit['marks'] or row['marks'] != unit['marks']
                    or record['component'] != form or context['official_resources'][0]['url'] != docs['insert']['url']
                    or any(paper['official_paper_code'] not in leaves[point]['official_reference']['component_codes']
                           for point in record['primary_spec_points'])):
                raise ValueError(f'{form} {label}: existing tariff or attribution mismatch')
            prompt = prompt_regions(qp, unit, cfg)
            first, last = cfg['parents'][parent]
            stem = layout.merge_regions(unit['stem_regions'] + unit['lead_in_regions'])
            stem = [r for r in stem if first <= r['page'] <= last]
            if label in cfg['stem']:
                stem = [region(qp, page, y0, y1) for page, y0, y1 in cfg['stem'][label]]
            full = [region(qp, page, 60, 766) for page in range(first, last + 1)]
            scheme = layout.merge_regions(row['regions'])
            codes = verified_spec_codes(ms, scheme)
            expected_points = [
                f'{paper["subject_id"]}_' + ('10.2.' + code[3:] if code.startswith('RPA') else code)
                for code in codes
            ]
            if (codes != proof['official_codes'] or expected_points != record['primary_spec_points']
                    or any('HT only' in leaves[point]['title'] for point in expected_points if form == 'P2F')):
                raise ValueError(f'{form} {label}: scoped official specification references did not reconcile')
            full_scheme = full_schemes[parent]
            if (any(r['page'] in cfg['held_qp'] for r in prompt + stem + full)
                    or any(r['page'] in cfg['held_ms'] for r in scheme + full_scheme)):
                raise ValueError(f'{form} {label}: retained image touches held pages')
            name = 'Q' + label.replace('.', '_')
            content['question_image_url'] = crop(qp, prompt, name + '.webp')
            content['mark_scheme_image_url'] = crop(ms, scheme, name + '_scheme.webp')
            context['full_question_image_url'] = crop(qp, full, f'Q{parent}_full.webp')
            context['full_scheme_image_url'] = crop(ms, full_scheme, f'Q{parent}_full_scheme.webp')
            context['full_question_pdf_url'] = f'{docs["question_paper"]["url"]}#page={first}'
            if stem:
                context['stem_image_url'] = crop(qp, stem, 'CTX_' + sha256(json.dumps(stem).encode()).hexdigest()[:16] + '.webp')
            else:
                context.pop('stem_image_url', None)
            proof.update(source_regions=prompt, scheme_regions=scheme, context_regions=stem,
                         full_question_regions=full, full_scheme_regions=full_scheme,
                         question_source_url=f'{docs["question_paper"]["url"]}#page={prompt[0]["page"]}',
                         scheme_source_url=f'{docs["mark_scheme"]["url"]}#page={scheme[0]["page"]}',
                         review_status='model_reviewed', reviewer_type='model',
                         source_review='Checked the exact prompt, relevant stimulus, marking row and printed spec references.',
                         topic_review=TOPIC_REVIEW[form][label])
            # Both Higher calculations independently print all inputs and the required answer unit.
            if record['depends_on_question_ids']:
                if form != 'P2H' or label not in {'03.4', '05.4'}:
                    raise ValueError(f'{form} {label}: inspect unexpected scored dependency')
                record['depends_on_question_ids'] = []

    question_url = docs['question_paper']['url']
    scheme_url = docs['mark_scheme']['url']
    held_summary = {
        'question_number': int(cfg['held']), 'marks': 9,
        'reason': 'AQA credits a third-party dog-sled photograph in the shared question context.',
        'official_question_page': f'{question_url}#page={min(cfg["held_qp"])}',
        'official_mark_scheme_page': f'{scheme_url}#page={min(cfg["held_ms"])}',
        'official_examiner_report_page': f'{docs["examiner_report"]["url"]}#page={14 if form == "P2F" else 6}',
    }
    paper.update(coverage_status='partial', available_marks=61,
                 practice_coverage_note=f'Question {int(cfg["held"])} (9 marks) is available in the official question paper.',
                 question_ids=[record['question_id'] for record in questions])
    pack = write_pack(SLUG, paper, questions, assets, repo=output)
    report = report_bundle(paths['examiner_report'], docs['examiner_report'], paper, kept)
    write_json(output / 'data/reports' / pack['file'], report)
    scope = {
        'paper_id': pid, 'subject_id': paper['subject_id'], 'official_paper_code': paper['official_paper_code'],
        'series': 'June 2025', 'variant': 'standard', 'coverage_status': 'partial',
        'printed_parts': len(units), 'printed_marks': 70, 'eligible_parts': len(kept), 'available_marks': 61,
        'assets': len(assets), 'examiner_report_part_anchors': len(kept),
        'examiner_report_question_anchors': len(report['sections']) - len(kept),
        'source_inventory': docs, 'question_parent_tariffs': parent_tariffs,
        'held': {**held_summary, 'printed_parts': [{'label': u['label'], 'marks': u['marks']} for u in held],
                 'question_pages': sorted(cfg['held_qp']), 'scheme_pages': sorted(cfg['held_ms'])},
        'integration': {'pack': pack, 'report': {'file': pack['file'], 'source_url': report['source_url'],
                                                  'sections': len(report['sections'])}},
    }
    write_json(output / 'coverage.json', scope)
    files = [output / 'coverage.json', *sorted((output / 'data').rglob('*.json'))]
    write_json(output / 'digests.json', {str(file.relative_to(output)): {'bytes': file.stat().st_size,
               'sha256': sha256(file.read_bytes()).hexdigest()} for file in files})
    print(f'{form}: {len(kept)} of {len(units)} parts; 61 of 70 marks; {len(assets)} crops; {len(report["sections"])} report links')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=PACKAGE)
    opts = parser.parse_args()
    inventory = baseline(INVENTORY)['papers']
    pairs = {form: (inventory[form], source_paths(opts.sources, inventory[form], form)) for form in FORMS}
    evidence = credit(opts.sources, pairs)
    spec = baseline(SPEC)
    for form, (docs, paths) in pairs.items():
        build_form(form, docs, paths, opts.output / form, spec)
    write_json(opts.output / 'acknowledgement-evidence.json', evidence)
    files = [opts.output / form / 'digests.json' for form in FORMS] + [opts.output / 'acknowledgement-evidence.json']
    write_json(opts.output / 'digests.json', {str(file.relative_to(opts.output)): sha256(file.read_bytes()).hexdigest()
                                             for file in files})


if __name__ == '__main__':
    main()

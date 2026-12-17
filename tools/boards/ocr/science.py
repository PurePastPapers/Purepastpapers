#!/usr/bin/env python3
"""Build source-rendered A-level OCR Biology and Physics booklet packs for local review."""
import argparse
import concurrent.futures
import hashlib
import io
import json
import re
from pathlib import Path

import fitz
import pypdfium2 as pdfium
from PIL import Image

from tools.boards.common.packs import write_json, write_pack
from tools.boards.ocr.science_context import dependencies, earlier_figures
from tools.boards.ocr.science_layout import question_layout, digest, region
from tools.boards.ocr.science_reports import report_data, scope_signature
from tools.boards.ocr.science_schemes import align_rows, multiple_choice_rows, scheme_rows
from tools.boards.ocr.science_topics import sections_for
from tools.chem.extract import extract as legacy_question_layout
from tools.chem.schemes import scheme_regions as legacy_scheme_regions

ROOT = Path(__file__).resolve().parents[3]
VERSION = 'ocr-science-layout-v1'

INSERT_PAGES = {
    'OCR_H420_2017_JUNE_01': {'22': (2,)},
    'OCR_H420_2017_JUNE_03': {'3': (2,), '5': (3,)},
    'OCR_H420_2018_JUNE_01': {'23': (2,)},
    'OCR_H420_2018_JUNE_02': {'16': (2,)},
    'OCR_H420_2019_JUNE_01': {'17': (2,)},
    'OCR_H420_2021_NOVEMBER_01': {'17(a)': (2,), '18(a)(i)': (3,), '18(a)(ii)': (3,)},
    'OCR_H420_2022_JUNE_01': {'16(c)': (2,)},
}
ERRATA = {
    'OCR_H420_2017_JUNE_01': {'20(a)': (1,)},
    'OCR_H420_2017_JUNE_02': {'14': (1,)},
    'OCR_H420_2018_JUNE_02': {'22': (1,)},
    'OCR_H420_2019_JUNE_02': {'13': (1,)},
    'OCR_H420_2023_JUNE_01': {'19(a)': (1,)},
    'OCR_H556_2018_JUNE_01': {'5': (1,)},
    'OCR_H556_2018_JUNE_02': {'6': (1,)},
    'OCR_H556_2024_JUNE_01': {'18(a)': (1,)},
    'OCR_H556_2025_JUNE_01': {'23(b)': (1,)},
    'OCR_H556_2025_JUNE_02': {'4': (1,), '8': (2,)},
}


def asset_name(label):
    number = label.split('(')[0]
    return f'Q{int(number):02d}' + ''.join('_'+x for x in re.findall(r'\(([^)]+)\)', label))


def read_json(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def render(document, regions):
    crops = []
    for region in regions:
        page = document[region['page']-1]
        width, height = page.get_size()
        a, b, c, d = region['bbox']
        cropped = page.render(scale=1.5, crop=(a*width, (1-d)*height, (1-c)*width, b*height))
        image = cropped.to_pil().convert('RGB')
        # In some schemes the number, response, mark and guidance columns
        # change question at different heights. Exclude only the recorded
        # adjacent cells, in the same page coordinates as the parent crop.
        for left, top, right, bottom in region.get('exclude_rects', []):
            if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
                raise ValueError('Invalid scheme cell exclusion')
            x0 = max(0, round((left-a) * image.width / (c-a)))
            x1 = min(image.width, round((right-a) * image.width / (c-a)))
            y0 = max(0, round((top-b) * image.height / (d-b)))
            y1 = min(image.height, round((bottom-b) * image.height / (d-b)))
            if x1 > x0 and y1 > y0:
                image.paste('white', (x0, y0, x1, y1))
        crops.append(image)
        cropped.close()
        page.close()
    if not crops:
        raise ValueError('Cannot render an empty region')
    result = Image.new('RGB', (max(c.width for c in crops), sum(c.height for c in crops) + 10*(len(crops)-1)), 'white')
    y = 0
    for image in crops:
        result.paste(image, (0, y))
        y += image.height + 10
    buffer = io.BytesIO()
    result.save(buffer, format='WEBP', lossless=True, method=2)
    return buffer.getvalue()


def full_pages(document, pages):
    return [{'page': n, 'bbox': [.04, .045, .96, .955]} for n in pages if 0 < n <= len(document)]


def choose_layout(question_path, paper, mcq, adjustments):
    uses_numeric_parts = paper['qualification_code'] == 'H556'
    if paper['paper_id'] == 'OCR_H556_2022_JUNE_02':
        adjustments = {**adjustments, 'combine': [(10, 758)]}
    if paper['paper_id'] == 'OCR_H420_2020_NOVEMBER_02':
        layout = read_json(ROOT/'tools/ocrbiology/scanned-layout.json')
        if digest(question_path) != layout['question_sha256'] or layout['paper_id'] != paper['paper_id']:
            raise ValueError('Scanned question booklet differs from the source-reviewed layout')
        units, context = [], {}
        with fitz.open(question_path) as doc:
            if len(doc) != layout['page_count']:
                raise ValueError('Unexpected scanned question booklet page count')
            for page_number, label, top, bottom, marks in layout['rows']:
                page = doc[page_number - 1]
                areas = [region(page, top, bottom)]
                if marks:
                    number = re.match(r'\d+', label)[0]
                    parents = [k for k in context if label.startswith(k+'(') or number in k.split('+') and '+' in k]
                    units.append({'label': label, 'question': number, 'text': '', 'context': parents, 'marks': marks,
                                  'regions': areas, 'tariff': {'page': page_number, 'top': bottom},
                                  'extended_response': label in layout['extended_response']})
                else:
                    context[label] = {'text': '', 'regions': areas}
        return {'units': units, 'context': context, 'total_marks': sum(u['marks'] for u in units)}
    try:
        candidate = question_layout(question_path, mcq, adjustments=adjustments, numbered_parts=uses_numeric_parts)
    except ValueError:
        candidate = None
    if candidate and candidate['total_marks'] == paper['max_marks'] and all(u['regions'] for u in candidate['units']):
        return candidate
    alternative = legacy_question_layout(question_path)
    if alternative['total_marks'] != paper['max_marks'] or alternative['exceptions']:
        count = candidate['total_marks'] if candidate else 'ambiguous'
        raise ValueError(f"Printed question tariffs unresolved ({count} / {paper['max_marks']})")
    for u in alternative['units']:
        u.setdefault('context', [])
    return alternative


def scheme_evidence(scheme_path, candidate, sample, row_overrides, mcq):
    units = candidate['units']
    rows = scheme_rows(scheme_path)
    schemes, _ = align_rows(rows, units, overrides=row_overrides)
    for number in range(1, mcq + 1):
        schemes.pop(str(number), None)
    schemes.update(multiple_choice_rows(scheme_path, mcq))
    missing = [u['label'] for u in units if u['label'] not in schemes]
    if not missing:
        return schemes
    # Reuse the independently implemented OCR row locator for layouts with a narrower question column.
    legacy, _ = legacy_scheme_regions(scheme_path, [u['label'] for u in units],
                                      start_page=max(u['tariff']['page'] for u in units) if sample else 0)
    for label in missing:
        if label.isdecimal() and int(label) <= mcq:
            continue
        if label in legacy:
            scopes = legacy[label]
            schemes[label] = {**scopes, 'rows': [], 'locator': 'legacy_ocr_table'}
            continue
        parent = label.rsplit('(', 1)[0]
        while parent and parent != label:
            if parent in legacy:
                schemes[label] = {'regions': legacy[parent]['regions'], 'scope': 'parent',
                                  'rows': [], 'locator': 'legacy_ocr_table'}
                break
            parent = parent.rsplit('(', 1)[0] if '(' in parent else None
    return schemes


def captions_for(paper, config):
    name = f"{paper['qualification_code']}/{paper['component']} {paper['component_title']}"
    title = f"{paper['series']} {paper['year']} · A-Level {name}"
    return f'Official specimen · A-Level {name}' if paper['is_sample'] else title


def runtime_paper(paper, config, records):
    docs = paper['documents']
    return {'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper',
            'subject_id': config['subject_id'], 'board': 'OCR', 'level': 'A-Level', 'subject': config['subject'],
            'spec_code': paper['qualification_code'], 'qualification_code': paper['qualification_code'],
            'paper_code': paper['component'], 'year': paper['year'], 'series': paper['series'],
            'title': captions_for(paper, config), 'total_marks': paper['max_marks'],
            'duration_minutes': paper['duration_minutes'], 'is_as': False,
            'is_official_sample': bool(paper['is_sample']),
            'question_ids': [q['question_id'] for q in records],
            'full_paper_pdf_url': docs['question_paper']['url'], 'official_source_url': docs['question_paper']['url'],
            'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
            'examiner_report_url': docs.get('examiner_report', {}).get('url'),
            **({'data_sheet_url': paper['data_sheet']['url']} if paper.get('data_sheet') else {}),
            **({'insert_url': docs['insert']['url']} if docs.get('insert') else {}),
            **({'erratum_url': docs['erratum']['url']} if docs.get('erratum') else {}),
            **({'examiner_report_source_host': docs['examiner_report'].get('source_host', 'publisher')}
               if docs.get('examiner_report') else {})}


def content_signature(question_hash, scheme_hash, question_regions, scheme_regions, context_evidence, dependencies):
    evidence = [question_hash, scheme_hash, question_regions, scheme_regions, context_evidence, dependencies]
    return hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def build_one(config, paper, sources, *, review=None, output_repo=ROOT):
    review = review or {}
    pid, slug = paper['paper_id'], config['slug']
    documents = paper['documents']
    paths = {}
    for key in ('question_paper', 'mark_scheme', 'insert', 'erratum'):
        if doc := documents.get(key):
            path = sources / doc['file_name']
            if digest(path) != doc['sha256']:
                raise ValueError(f'{path.name}: source checksum differs from inventory')
            paths[key] = path
    mcq = config['components'][paper['component']]['mcq']
    adjustments = {'labels': {(n, y): label for n, y, label in review.get('labels', [])},
                   'marks': {(n, y): marks for n, y, marks in review.get('marks', [])}}
    candidate = choose_layout(paths['question_paper'], paper, mcq, adjustments)
    for u in candidate['units']:
        if explicit := review.get('question_regions', {}).get(u['label']):
            u['regions'] = explicit
    schemes = scheme_evidence(paths['mark_scheme'], candidate, paper['is_sample'],
                              {(n, y): label for n, y, label in review.get('scheme_labels', [])}, mcq)
    schemes.update(review.get('scheme_regions', {}))
    units = candidate['units']
    labels = [u['label'] for u in units]
    if len(set(labels)) != len(labels) or sum(u['marks'] for u in units) != paper['max_marks']:
        raise ValueError(f'{pid}: question identity/mark inconsistency')
    if missing := [u['label'] for u in units if u['label'] not in schemes]:
        raise ValueError(f'No verifiable scheme row for {missing}')
    ids = {u['label']: f"{pid}_{asset_name(u['label'])}" + ('_W' if '(' not in u['label'] else '') for u in units}
    # Keep saved answers linked when review corrects a printed part label.
    for label, existing_id in review.get('existing_unit_ids', {}).items():
        if label not in ids or not existing_id.startswith(pid + '_Q'):
            raise ValueError(f'{pid}: invalid retained unit ID for {label}')
        ids[label] = existing_id
    depends = dependencies(units, review.get('dependencies'))
    figures = earlier_figures(units, candidate['context'])
    spec = read_json(ROOT / 'data/specs' / f"{config['subject_id']}.json")
    point_ids = {point['code']: point for s in spec['sections'] for t in s['topics'] for point in t['points']}
    assets = {}
    prefix = f'assets/{slug}/{pid}/'
    by_label = {u['label']: u for u in units}
    records = []
    with fitz.open(paths['question_paper']) as source_pdf:
        removed_stimuli = [(page.number + 1, (b[1]+b[3])/(2*page.rect.height))
                           for page in source_pdf for b in page.get_text('blocks')
                           if re.search(r'(?:item|material|image|photograph|figure) (?:was |has been )?removed (?:due to|for).{0,85}copyright',
                                        ' '.join(b[4].split()), re.I)]
    pdfs = {key: pdfium.PdfDocument(path) for key, path in paths.items()}
    try:
        def image(resource, name, regions):
            name += '.webp'
            if name not in assets:
                assets[name] = render(pdfs[resource], regions)
            return prefix + name

        for u in units:
            label, q = u['label'], u['question']
            name = asset_name(label)
            scheme = schemes[label]
            intro_keys = list(dict.fromkeys([*review.get('additional_context', {}).get(label, []), *u['context']]))
            intros = []
            context_evidence = []

            def add_intro(heading, resource, name, regions):
                url = image(resource, name, regions)
                intros.append({'label': heading, 'image_url': url})
                context_evidence.append({'image_url': url, 'document': resource,
                                         'sha256': documents[resource]['sha256'], 'regions': regions})
            intro_text = '\n'.join(candidate['context'][key]['text'] for key in intro_keys)
            for key in intro_keys:
                src = review.get('context_regions', {}).get(key, candidate['context'][key]['regions'])
                if '+' in key:
                    heading = 'Questions ' + key.replace('+', ' and ')
                    context_asset = key.replace('+', '_')
                else:
                    heading = f'Question {key}' if '(' not in key else f'Part {key}'
                    context_asset = asset_name(key)
                if (candidate['context'][key]['text'].strip() in (key, key[len(q):]) and len(src) == 1
                        and src[0]['bbox'][3] - src[0]['bbox'][1] < .025):
                    continue
                add_intro(heading, 'question_paper', 'CTX_'+context_asset, src)
            for stimulus in review.get('stimuli', []):
                if label in stimulus['labels']:
                    add_intro(stimulus['heading'], 'question_paper', 'CTX_'+stimulus['name'], stimulus['regions'])
            for earlier in figures.get(label, []):
                if earlier in depends.get(label, []):
                    continue
                figure_regions = review.get('figure_regions', {}).get(earlier)
                add_intro(f'Source figure or table from {earlier}', 'question_paper',
                          ('FIG_' if figure_regions else '') + asset_name(earlier),
                          figure_regions or by_label[earlier]['regions'])
            if 'insert' in pdfs:
                insert_pages = review.get('insert_pages', INSERT_PAGES.get(pid, {}))
                for n in insert_pages.get(label, insert_pages.get(q, ())):
                    add_intro(f'Official insert, page {n}', 'insert', f'INSERT_{n}', full_pages(pdfs['insert'], (n,)))
            for corrected, pages in ERRATA.get(pid, {}).items():
                if 'erratum' in pdfs and (label == corrected or label.startswith(corrected+'(')):
                    for n in pages:
                        add_intro('OCR correction notice', 'erratum', f'ERRATUM_{n}', full_pages(pdfs['erratum'], (n,)))
            text = re.split(r'\bYour answer\b', u['text'], flags=re.I)[0]
            answer_text = ' '.join(row['answer'] for row in scheme.get('rows', []))
            primary, crossover = sections_for(config, paper, text, intro_text, answer_text)
            manual = review.get('topics', {}).get(label)
            if manual:
                primary, crossover = [manual[0]], manual[1:]
            if any(tag not in point_ids for tag in primary+crossover):
                raise ValueError(f'{pid} {label}: invalid specification tag')
            topics = [point_ids[tag]['title'] for tag in primary]
            a_level_only = review.get('a_level_only', {}).get(label)
            questions_scope = 'full_question' if '(' not in label or scheme['scope']=='question' else (
                              'parent_part' if scheme['scope'] == 'parent' else 'part')
            public_stimulus_missing = any(n == band['page'] and band['bbox'][1] < centre < band['bbox'][3]
                                          for n, centre in removed_stimuli
                                          for band in [*u['regions'], *(b for e in context_evidence if e['document']=='question_paper' for b in e['regions'])])
            checked = review.get('checked_units', {}).get(label)
            signature = content_signature(documents['question_paper']['sha256'], documents['mark_scheme']['sha256'],
                                          u['regions'], scheme['regions'], context_evidence, depends.get(label, []))
            reviewed = bool(checked and checked['signature'] == signature and not public_stimulus_missing)
            r = {'question_id': ids[label], 'parent_question_id': f'{pid}_Q{int(q):02}',
                 'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid, 'subject_id': config['subject_id'],
                 'board': 'OCR', 'level': 'A-Level', 'subject': config['subject'], 'spec_code': paper['qualification_code'],
                 'qualification_code': paper['qualification_code'], 'is_as': False, 'is_official_sample': paper['is_sample'],
                 'subject_category': 'STEM', 'year': paper['year'], 'series': paper['series'], 'component': paper['component'],
                 'question_number': q, **({'part_label': label[len(q):]} if '(' in label else {}),
                 'marks': u['marks'], 'estimated_minutes': max(1, round(u['marks'] * paper['duration_minutes'] / paper['max_marks'])),
                 'difficulty': 'hard' if u['extended_response'] or u['marks'] >= 5 else 'medium' if u['marks'] > 1 else 'easy',
                 'introduced_year': 13 if a_level_only or not primary or any(int(t[0]) > 4 for t in primary+crossover) else 12,
                 'primary_spec_points': [point_ids[tag]['id'] for tag in primary],
                 'crossover_spec_points': [point_ids[tag]['id'] for tag in crossover],
                 'preview_text': topics[0] if topics else f'Question {label}',
                 'include_in_custom_pool': bool(manual and reviewed),
                 'extended_response': u['extended_response'],
                 **({'question_type': 'multiple_choice'} if int(q) <= mcq else {}),
                 'content': {'question_html': '', 'question_image_url': image('question_paper', name, u['regions']),
                             'mark_scheme_html': '', 'mark_scheme_image_url': image('mark_scheme', 'MS_'+name, scheme['regions'])},
                 'scheme_scope': questions_scope, 'scheme_question_number': label,
                 **({'scheme_part': label.rsplit('(', 1)[0][len(q):]} if questions_scope == 'parent_part' else {}),
                 'context': {'intros': intros} if intros else {},
                 'provenance': {'review_status': 'model_reviewed' if reviewed else 'needs_review',
                                **({'reviewer_type': 'model'} if reviewed else {}), 'question_source_sha256': documents['question_paper']['sha256'],
                                'scheme_source_sha256': documents['mark_scheme']['sha256'], 'source_regions': u['regions'],
                                'scheme_regions': scheme['regions'], 'context_evidence': context_evidence, 'original_parts': [label],
                                'original_tariff_indices': [0], 'extraction_version': VERSION,
                                'content_year_basis': a_level_only or 'OCR AS co-teaching (Modules 1 to 4)',
                                'topic_review_status': 'model_reviewed' if manual else 'provisional',
                                'difficulty_basis': 'Printed mark tariff and extended-response designation',
                                'scheme_locator': scheme.get('locator', 'ruled_table_label')},
                 **({'depends_on_question_ids': [ids[l] for l in depends[label]]} if label in depends else {})}
            if page := review.get('print_scale_pages', {}).get(label):
                if not 1 <= page <= len(pdfs['question_paper']):
                    raise ValueError(f'{pid} {label}: invalid ruler measurement page {page}')
                r['context']['official_resources'] = [{
                    'kind': 'question_pdf', 'label': f'For the ruler measurement, print PDF page {page} at actual size (100%)',
                    'url': f"{documents['question_paper']['url']}#page={page}",
                }]
            if public_stimulus_missing:
                r['context']['required_stimulus_unavailable'] = 'OCR removed required material from the published question PDF.'
            if checked and reviewed:
                r['provenance']['content_review_note'] = checked['observation']
            records.append(r)
    finally:
        for pdf in pdfs.values():
            pdf.close()
    runtime = runtime_paper(paper, config, records)
    report_status = None
    if source := documents.get('examiner_report'):
        try:
            report, unresolved = report_data(sources / source['file_name'], source, runtime, records,
                                             source['verified_at'], mcq, review.get('report_pages'))
            if review.get('report_scope_signature') == scope_signature(report):
                report['scope_review'] = {
                    'status': 'model_reviewed',
                    'basis': review.get('report_scope_observation', 'Checked published contents, printed headings, start pages and scored targets'),
                }
            write_json(output_repo / 'data/imports' / slug / 'reports' / f'{pid}.json', report)
            report_status = {'scopes': len(report['sections']), 'unmapped_headings': unresolved}
        except (OSError, ValueError) as error:
            report_status = {'error': str(error)}
    entry = write_pack(slug, runtime, records, assets, repo=output_repo)
    return {'paper_id': pid, 'status': 'built', **entry, 'units': len(records),
            'marks': sum(q['marks'] for q in records), 'linked_units': len(depends),
            'reviewed_topics': len(review.get('topics', {})),
            'content_reviewed': sum(q['provenance']['review_status'] == 'model_reviewed' for q in records),
            'scheme_needs_review': [q['scheme_question_number'] for q in records if q['provenance']['scheme_locator'] == 'legacy_ocr_table'],
            'blocked_stimuli': [q['scheme_question_number'] for q in records if q['context'].get('required_stimulus_unavailable')],
            'report': report_status}


def run(job):
    config, paper, sources, review = job
    try:
        return build_one(config, paper, sources, review=review)
    except (OSError, ValueError, KeyError) as error:
        return {'paper_id': paper['paper_id'], 'status': 'needs_review', 'reason': str(error)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config', type=Path)
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--paper', action='append')
    cli.add_argument('--workers', type=int, default=1)
    args = cli.parse_args()
    config = read_json(args.config)
    data = ROOT / 'data/imports' / config['slug']
    papers = read_json(data / 'inventory.json')['papers']
    review = read_json(args.config.with_name('source-reviews.json'), {})
    jobs = [(config, p, args.sources, review.get(p['paper_id'], {})) for p in papers if not args.paper or p['paper_id'] in args.paper]
    statuses = []
    if args.workers == 1:
        for job in jobs:
            item = run(job)
            statuses.append(item)
            print(item, flush=True)
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
            for item in pool.map(run, jobs):
                statuses.append(item)
                print(item, flush=True)
    previous = {x['paper_id']: x for x in read_json(data/'build-status.json', {}).get('papers', [])} if args.paper else {}
    previous.update({row['paper_id']: row for row in statuses})
    write_json(data/'build-status.json', {'format': VERSION, 'papers': [previous[k] for k in sorted(previous)]})
    for directory in ('questions', 'papers'):
        target = ROOT / 'data' / directory / f"{config['subject_id']}.json"
        if not target.exists():
            write_json(target, [])
    print(f"{config['slug']}: {sum(p['status'] == 'built' for p in statuses)}/{len(statuses)} booklets built")


if __name__ == '__main__':
    main()

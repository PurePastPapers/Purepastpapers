"""Build reviewed June 2022 H645 packs from OCR PDFs and checked source maps.

Run python tools/ocrfmaths/import_june_2022.py /path/to/downloads [Y420 ...].
The activation fragment stages index entries for integration review.
"""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.boards.common.packs import write_json, write_pack
from tools.boards.ocr.science_reports import report_data

BANK = ROOT / 'data/imports/ocrfmaths'
SUBJECT = 'OCR_ALEVEL_FMATH_H645'
REVIEW = BANK / 'june-2022'


def read(path):
    return json.loads(path.read_text())


def covers(pdf, regions):
    for region in regions:
        page = pdf[region['page'] - 1]
        rect = fitz.Rect(region['bbox'])
        if not page.rect.contains(rect) or rect.is_empty:
            raise ValueError(f'Invalid page rectangle: {region}')
        yield page, rect


def normalized(pdf, regions):
    return [
        {'page': page.number + 1, 'bbox': [
            box.x0 / page.rect.width, box.y0 / page.rect.height,
            box.x1 / page.rect.width, box.y1 / page.rect.height,
        ]}
        for page, box in covers(pdf, regions)
    ]


def render(assets, pid, name, *sources):
    crops = []
    for pdf, regions in sources:
        for page, rect in covers(pdf, regions):
            crop = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect, alpha=False)
            crops.append(Image.frombytes('RGB', (crop.width, crop.height), crop.samples))
    image = Image.new('RGB', (max(piece.width for piece in crops), sum(piece.height for piece in crops)), 'white')
    y = 0
    for piece in crops:
        image.paste(piece, (0, y))
        y += piece.height
    output = io.BytesIO()
    image.save(output, format='WEBP', lossless=True, method=4)
    filename = f'{name}.webp'
    assets[filename] = output.getvalue()
    return f'assets/ocrfmaths/{pid}/{filename}'


def whole_question(units):
    pages = {}
    for unit in units:
        for region in unit['context_regions'] + unit['question_regions']:
            box = fitz.Rect(region['bbox'])
            page = region['page']
            pages[page] = pages.get(page, box) | box
    return [{'page': page, 'bbox': list(box)} for page, box in sorted(pages.items())]


def verify_file(directory, source):
    path = directory / source['file_name']
    if source['availability'] != 'verified_public_pdf' or sha256(path.read_bytes()).hexdigest() != source['sha256']:
        raise ValueError(f'{path.name}: publisher source fails inventory check')
    return path


def make_pack(entry, review, audit, catalogue_paper, source, valid_tags):
    module, pid = entry['component'], entry['paper_id']
    if review['paper_id'] != pid:
        raise ValueError(f'{module}: review belongs to another paper')
    units = review['units']
    expected = [(u['question'], u['part'], u['marks']) for u in audit['units']]
    observed = [(u['question'], u['part'], u['marks']) for u in units]
    if observed != expected or sum(u['marks'] for u in units) != entry['max_marks']:
        raise ValueError(f'{module}: reviewed units differ from the printed sequence or tariff')

    docs = entry['documents']
    qp, ms, ab, er = (docs[kind] for kind in ('question_paper', 'mark_scheme', 'answer_booklet', 'examiner_report'))
    paths = [verify_file(source, d) for d in (qp, ms, ab, er)]
    assets, questions = {}, []
    by_question = defaultdict(list)
    for unit in units:
        by_question[unit['question']].append(unit)
    paper = {
        **catalogue_paper, 'resources_only': False, 'coverage_status': 'complete',
        'available_marks': entry['max_marks'],
        'assessment_resources': [{'label': 'Official printed answer booklet (PDF)', 'url': ab['url'], 'kind': 'answer_booklet'}],
    }
    common = {
        'paper_id': pid, 'source_type': 'real_past_paper', 'is_sample': False,
        'subject_id': SUBJECT, 'board': 'OCR', 'level': 'A-Level', 'subject': 'Further Mathematics',
        'spec_code': 'H645', 'qualification_code': 'H645', 'module_id': module, 'component': module,
        'is_as': False, 'subject_category': 'STEM', 'year': 2022, 'series': 'June',
        'difficulty': 'medium', 'crossover_spec_points': [], 'include_in_custom_pool': True,
    }
    with ExitStack() as stack:
        qp_pdf, ms_pdf, ab_pdf = (stack.enter_context(fitz.open(path)) for path in paths[:3])
        for number, group in by_question.items():
            parent = f'{pid}_Q{int(number):02}'
            crop = f'Q{int(number):02}'
            full_regions = review.get('full_regions', {}).get(number) or whole_question(group)
            full = render(assets, pid, f'{crop}_full', (qp_pdf, full_regions))
            prefixes = {u['part']: f'{crop}_U{i:02}' for i, u in enumerate(group, 1)}
            prompts = {}
            for unit in group:
                part = unit['part']
                prompts[part] = render(assets, pid, prefixes[part], (qp_pdf, unit['question_regions']),
                                       (ab_pdf, unit.get('answer_booklet_regions', [])))
            seen_parts = set()
            for unit in group:
                part, marks = unit['part'], unit['marks']
                prefix = prefixes[part]
                tags = [f'OCR_FMATH_H645_{module}_{tag}' for tag in unit['tags']]
                if not tags or not set(tags) <= valid_tags:
                    raise ValueError(f'{pid} {number}{part}: invalid official point(s) {tags}')
                provenance = {
                    'review_status': 'model_reviewed', 'reviewer_type': 'model',
                    'question_source_sha256': qp['sha256'], 'scheme_source_sha256': ms['sha256'],
                    'question_source_url': qp['url'], 'scheme_source_url': ms['url'],
                    'source_regions': normalized(qp_pdf, unit['question_regions']),
                    'context_regions': normalized(qp_pdf, unit['context_regions']),
                    'part_scheme_regions': normalized(ms_pdf, unit['scheme_regions']),
                    'original_parts': [part] if part else [],
                }
                if booklet_regions := unit.get('answer_booklet_regions'):
                    provenance.update(
                        answer_booklet_source_sha256=ab['sha256'], answer_booklet_source_url=ab['url'],
                        answer_booklet_regions=normalized(ab_pdf, booklet_regions),
                    )
                context = {'full_question_image_url': full}
                if unit['context_regions']:
                    context['stem_image_url'] = render(assets, pid, f'{prefix}_context',
                                                       (qp_pdf, unit['context_regions']))
                question = {
                    **common, 'question_id': f'{pid}_{prefix}', 'question_number': number,
                    'marks': marks, 'estimated_minutes': max(1, round(marks * entry['duration_minutes'] / entry['max_marks'])),
                    'primary_spec_points': tags,
                    'content': {
                        'question_html': '', 'question_image_url': prompts[part],
                        'mark_scheme_html': '',
                        'mark_scheme_image_url': render(assets, pid, f'{prefix}_scheme', (ms_pdf, unit['scheme_regions'])),
                    },
                    'context': context, 'scheme_scope': 'part' if part else 'question',
                    'scheme_question_number': number + part, 'provenance': provenance,
                }
                if part:
                    question.update(parent_question_id=parent, part_label=part)
                if dependencies := unit.get('dependencies'):
                    if not set(dependencies) <= seen_parts:
                        raise ValueError(f'{pid} {number}{part}: dependency must be an earlier marked part')
                    question['depends_on_question_ids'] = [f'{pid}_{prefixes[earlier]}' for earlier in dependencies]
                    context['intros'] = [{'label': f'Earlier part {earlier}', 'image_url': prompts[earlier]}
                                         for earlier in dependencies]
                seen_parts.add(part)
                questions.append(question)
    paper['question_ids'] = [q['question_id'] for q in questions]
    report, rejected = report_data(paths[3], er, {**paper, 'spec_code': module, 'paper_code': '01'},
                                   questions, '2026-12-03', 0)
    report['sections'] = [s for s in report['sections'] if s['heading'].startswith('Question')]
    if rejected or not report['sections']:
        raise ValueError(f'{pid}: rejected report headings: {rejected}')
    for i, section in enumerate(report['sections'], 1):
        section['id'] = f's{i}'
    if page := review.get('report_overview_page'):
        if not 1 <= page <= report['source_pages']:
            raise ValueError(f'{pid}: report overview page is outside the source')
        report['general']['pages'] = [page]
    if undiscussed := review.get('verified_undiscussed_parts'):
        by_label = {q['scheme_question_number']: q['question_id'] for q in questions}
        report['verified_undiscussed_question_ids'] = [by_label[label] for label in undiscussed]
    report['review_status'] = 'model_reviewed'
    pack_registration = write_pack('ocrfmaths', paper, questions, assets, repo=ROOT)
    write_json(BANK / 'reports' / f'{pid}.json', report)
    report_registration = {
        'file': f'ocrfmaths/{pid}.json', 'sections': len(report['sections']), 'source_url': er['url'],
    }
    print(f'{pid}: {len(questions)} parts, {paper["available_marks"]} marks, {len(report["sections"])} report scopes')
    return pack_registration, report_registration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('modules', nargs='*')
    args = parser.parse_args()
    modules = args.modules or [path.stem for path in sorted(REVIEW.glob('Y*.json'))]
    if not modules:
        parser.error('No reviewed components selected')
    catalogue = {p['paper_id']: p for p in read(ROOT / 'data/papers' / f'{SUBJECT}.json')}
    inventory = {p['paper_id']: p for p in read(BANK / 'inventory.json')['papers']}
    audit = {p['paper_id']: p for p in read(BANK / 'structural-audit.json')['papers']}
    spec = read(ROOT / 'data/specs' / f'{SUBJECT}.json')
    tags = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
    activation = {'pack_index_add': [], 'report_index_add': {}, 'report_runtime_copy': {}}
    for module in modules:
        pid = f'OCR_H645_2022_JUNE_{module}'
        pack, report = make_pack(inventory[pid], read(REVIEW / f'{module}.json'), audit[pid],
                                 catalogue[pid], args.source, tags)
        activation['pack_index_add'].append(pack)
        activation['report_index_add'][pid] = report
        activation['report_runtime_copy'][f'data/reports/{report["file"]}'] = f'data/imports/ocrfmaths/reports/{pid}.json'
    write_json(REVIEW / 'activation.json', activation)


if __name__ == '__main__':
    main()

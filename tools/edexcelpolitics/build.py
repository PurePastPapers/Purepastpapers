#!/usr/bin/env python3
"""Build the reviewed Edexcel 9PL0 source bank and declarative integration fragments."""
import argparse
from itertools import combinations, product
from math import floor
from pathlib import Path
import re
import subprocess
import sys

import fitz

from extract import CHOOSE, GROUPS, IDEAS, extract_questions, marks_for
from inventory import COURSE, HOST, discover, download, sha, write_json
from review import tags
from schemes import scoped_schemes
from spec import SUBJECT, TITLES, build_spec, catalogue, point_id

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/physics'))
from render import SourceRenderer  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools/assets'))
from package_catalogue import package_catalogue  # noqa: E402

IMPORT = ROOT / 'data/imports/edexcelpolitics'
MAX_MARKS = 84
MINUTES = 120
GRADE_BASE = HOST + '/content/dam/pdf/Support/Grade-boundaries/A-level/'
GRADE_FILES = {
    2019: '1906-gce-notional-grade-boundaries-v1.pdf',
    2020: 'notional-component-grade-boundaries-october-2020-gce.pdf',
    2021: '2111_GCE_Notional_Grade_Boundaries_v3.pdf',
    2022: '2206-gce-notional-component-grade-boundaries.pdf',
    2023: '2306-gce-notional-component-grade-boundaries.pdf',
    2024: 'grade-boundaries-june-2024-notional-component-gce.pdf',
    2025: 'grade-boundaries-june-2025-notional-component-gce.pdf',
}


def page_frag(url, p):
    return f'{url}#page={p}'


def clip_pdf(doc, page_range, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open() as extracted:
        extracted.insert_pdf(doc, from_page=page_range[0] - 1, to_page=page_range[1] - 1)
        extracted.save(output, garbage=4, deflate=True)


def relative(path):
    return path.relative_to(ROOT).as_posix()


def descriptor(key, component):
    if component.startswith('3'):
        return ('A', None) if key.startswith('1') else ('B', None) if key == '2' else ('C', None)
    if key[0] in '12':
        return 'A', None
    return 'B', IDEAS[key[0]] if component == '02' else None


def grade_boundaries(cache, paper):
    filename = GRADE_FILES.get(paper['year'])
    if not filename:
        return [], None
    path = cache / filename
    if not path.exists() or path.open('rb').read(5) != b'%PDF-':
        return [], None
    text = subprocess.run(['pdftotext', '-layout', str(path), '-'], capture_output=True, text=True, check=True).stdout
    key = paper['component'].lstrip('0')
    table = re.findall(r'^9PL0\s+A Level Politics\s+Raw\s+84\s+'
                       r'(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+0'
                       r'\s+Paper\s+0?(1|2|3A|3B)\b', text, re.M)
    for *marks, component in table:
        if key == component:
            boundaries = [{'grade': grade, 'min_marks': int(raw),
                           'min_percentage': floor(int(raw) * 10**10 / MAX_MARKS) / 10**8}
                          for grade, raw in zip(('A*', 'A', 'B', 'C', 'D', 'E'), marks, strict=True)]
            return boundaries, {'url': GRADE_BASE + filename, 'sha256': sha(path), 'scope': 'notional_component'}
    return [], None


def load_questions(cache, paper):
    component, docs = paper['component'], paper['documents']
    q = docs['question_paper']
    path = cache / q['file_name']
    pdf = fitz.open(path)
    qp_pages = q.get('pdf_pages', [1, len(pdf)])
    cover = ' '.join(pdf[qp_pages[0] - 1].get_text().split())
    if not re.search(rf'9PL0\s*/\s*{component}\b', cover, re.I) or not re.search(r'\b2 hours\b', cover, re.I) or not re.search(r'(?:84 marks|total mark for this paper is 84)', cover, re.I):
        raise ValueError(f'Question-paper cover does not match {paper["paper_id"]}')
    source_pages = docs.get('source_booklet', {}).get('pdf_pages')
    if not source_pages and 'Source Booklet (enclosed)' in cover:
        source_pages = [len(pdf) - 3, len(pdf)]
        page_title = ' '.join(pdf[source_pages[0] - 1].get_text().split())
        if 'Source Booklet' not in page_title:
            raise ValueError('Embedded source booklet cover was not found')
        qp_pages = [1, source_pages[0] - 1]
    insert = (source_pages[0] - 1, source_pages[1]) if source_pages else None
    questions = extract_questions(pdf, component, qp_pages[0] - 1, qp_pages[1], insert)
    return pdf, path, qp_pages, source_pages, questions


def prepare(cache, paper, valid_points):
    component, pid, docs = paper['component'], paper['paper_id'], paper['documents']
    qp_doc, qp_file, qp_pages, source_pages, questions = load_questions(cache, paper)
    ms = docs['mark_scheme']
    ms_file = cache / ms['file_name']
    sample = paper['year'] is None
    root = ROOT / 'assets/edexcelpolitics' / pid
    with fitz.open(ms_file) as ms_doc:
        ms_pages = ms.get('pdf_pages', [3, len(ms_doc)])
        if not sample:
            title = ' '.join(ms_doc[0].get_text().split())
            if '9PL0' not in title or str(paper['year']) not in title:
                raise ValueError(f'Scheme cover does not match {pid}')
        scopes = scoped_schemes(ms_doc, component, sorted(questions), ms_pages[0] - 1, ms_pages[1], pid)
        if sample:
            clip_pdf(qp_doc, qp_pages, root / 'question-paper.pdf')
            clip_pdf(ms_doc, ms_pages, root / 'mark-scheme.pdf')
    if source_pages and sample:
        clip_pdf(qp_doc, source_pages, root / 'source-booklet.pdf')
    qp_doc.close()

    qp_render, ms_render = SourceRenderer(qp_file), SourceRenderer(ms_file)
    chosen_tags = tags(paper, sorted(questions))
    units, identities, coverage = {}, {}, {}
    for key in sorted(questions):
        question, scheme = questions[key], scopes[key]
        number, letter = key[0], key[1:]
        part = f'({letter})' if letter else ''
        parent_id = f'{pid}_Q{int(number):02}'
        uid = f'{parent_id}{letter.upper()}_U01'
        marks = marks_for(component, key)
        section, option = descriptor(key, component)
        route = {'3A': 'USA', '3B': 'Global Politics'}.get(component)
        primary, crossover = [[point_id(tag) for tag in items] for items in chosen_tags[key]]
        if not set(primary + crossover) <= valid_points:
            raise ValueError(f'{uid} has unknown specification points')
        question_image, scheme_image = root / f'Q{key}_question.webp', root / f'Q{key}_scheme.webp'
        question_regions = question['regions'] + question.get('source_regions', [])
        scheme_regions = scheme['guidance_regions'] + scheme['indicative_regions']
        qp_render.render(question_regions, question_image)
        ms_render.render(scheme_regions, scheme_image)
        ao_marks = [6, 6] if marks == 12 else [marks // 3] * 3
        difficulty = 'medium' if marks == 12 else 'hard'
        difficulty_basis = ('12-mark AO1/AO2 response requiring focused political comparison or comparative analysis.' if marks == 12
                            else '24-mark ideological evaluation requiring ideological strands and named thinkers.'
                            if marks == 24 else '30-mark response requiring balanced analysis, evaluation and a substantiated judgement.')
        stem = re.sub(r'^(?:[1-7]\s*)?\([abc]\)\s*|^2\s+(?=Analy)', '', question['text'])
        stem = re.sub(r'[\x00-\x1f]', '', stem)
        stem = re.split(r'\s+(?:In your answer you should|You must consider)\b', stem, maxsplit=1)[0]
        context = {
            'full_question_pdf_url': page_frag(docs['question_paper']['url'], question['regions'][-1]['page']),
            'mark_scheme_resources': [{
                'url': page_frag(ms['url'], scheme['indicative_regions'][0]['page']),
                'label': 'Open the official indicative content for this essay (PDF)',
            }],
        }
        unit = {
            'question_id': uid, 'parent_question_id': parent_id,
            'source_type': 'real_past_paper', 'is_sample': False, 'is_official_sample': sample,
            'paper_id': pid, 'subject_id': SUBJECT, 'level': 'A-Level', 'subject': 'Government & Politics',
            'board': 'Edexcel', 'spec_code': '9PL0', 'qualification_code': '9PL0', 'is_as': False,
            'subject_category': 'Humanities (Essay)', 'year': paper['year'], 'series': paper['series'],
            'component': component, 'question_number': number, 'marks': marks,
            'estimated_minutes': round(marks * MINUTES / MAX_MARKS), 'difficulty': difficulty,
            'section': section, 'preview_text': stem, 'include_in_custom_pool': True,
            'primary_spec_points': primary, 'crossover_spec_points': crossover,
            'content': {'question_html': '', 'question_image_url': relative(question_image),
                        'mark_scheme_html': '', 'mark_scheme_image_url': relative(scheme_image)},
            'scheme_scope': 'part' if part else 'full_question', 'scheme_question_number': number,
            'context': context,
            'provenance': {
                'review_status': 'model_reviewed', 'reviewer_type': 'model',
                'question_source_url': docs['question_paper']['url'], 'question_source_sha256': docs['question_paper']['sha256'],
                'scheme_source_url': ms['url'], 'scheme_source_sha256': ms['sha256'],
                'source_regions': question['regions'], 'source_booklet_regions': question.get('source_regions', []),
                'scheme_regions': scheme_regions, 'scheme_guidance_regions': scheme['guidance_regions'],
                'scheme_indicative_regions': scheme['indicative_regions'], 'assessment_objective_marks': ao_marks,
                'original_parts': [part], 'difficulty_basis': difficulty_basis, 'context_basis': 'independent_option',
                'question_image_sha256': sha(question_image), 'scheme_image_sha256': sha(scheme_image),
            },
        }
        if part:
            unit['part_label'] = part
            unit['scheme_part'] = part
        if option:
            unit['option'] = option
        if route:
            unit['route'] = route
        units[key] = unit
        identities[uid] = {'parent_question_id': parent_id, 'source_sha256': docs['question_paper']['sha256'],
                           'part': part, 'marks': marks}
        coverage[key] = {'id': uid, 'question_pages': [r['page'] for r in question_regions],
                         'scheme_pages': [r['page'] for r in scheme_regions]}
    choice_groups = [[units[key]['question_id'] for key in group] for group in GROUPS[component]]
    pick_counts = CHOOSE[component]
    compulsory = sum(unit['marks'] for key, unit in units.items() if not any(key in g for g in GROUPS[component]))
    totals = {compulsory + sum(units[key]['marks'] for choice in selections for key in choice)
              for selections in product(*(list(combinations(g, n)) for g, n in zip(GROUPS[component], pick_counts, strict=True)))}
    if totals != {MAX_MARKS}:
        raise ValueError(f'{pid} has invalid paper-choice totals {totals}')
    erm = docs.get('examiner_report', {})
    bounds, bound_source = grade_boundaries(cache, paper)
    note = ('Choose one source question, one essay on UK politics and one essay on core political ideas.'
            if component == '01' else
            'Choose one source question, one essay on UK government and one essay from the non-core political idea you studied.'
            if component == '02' else
            'Choose one Section A question, answer Question 2 and choose two Section C essays.')
    record = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': SUBJECT, 'board': 'Edexcel',
        'level': 'A-Level', 'subject': 'Government & Politics', 'spec_code': '9PL0', 'qualification_code': '9PL0',
        'year': paper['year'], 'series': paper['series'], 'paper_code': component, 'official_paper_code': '9PL0/' + component,
        'title': f'{paper["series"] + " " + str(paper["year"]) if not sample else "Official sample"} · {TITLES[component]}',
        'total_marks': MAX_MARKS, 'duration_minutes': MINUTES, 'is_as': False, 'is_official_sample': sample,
        'route': {'3A': 'USA', '3B': 'Global Politics'}.get(component),
        'question_ids': [row['question_id'] for row in units.values()], 'choice_groups': choice_groups,
        'choice_choose': pick_counts, 'choice_note': note, 'official_source_url': COURSE,
        'full_paper_pdf_url': relative(root / 'question-paper.pdf') if sample else docs['question_paper']['url'],
        'full_mark_scheme_pdf_url': relative(root / 'mark-scheme.pdf') if sample else ms['url'],
        'examiner_report_url': erm['url'] if erm.get('status') == 'verified_public' else None,
        'source_paper_url': page_frag(docs['question_paper']['url'], qp_pages[0]) if sample else docs['question_paper']['url'],
        'source_mark_scheme_url': page_frag(ms['url'], ms_pages[0]) if sample else ms['url'],
    }
    if source_pages:
        booklet_url = relative(root / 'source-booklet.pdf') if sample else page_frag(docs['question_paper']['url'], source_pages[0])
        record['resource_booklet_pdf_url'] = booklet_url
    if bound_source:
        record['grade_boundaries'] = bounds
        record['grade_boundaries_source'] = bound_source
    pack = {'pack_id': pid.lower(), 'papers': [record], 'questions': list(units.values())}
    return pack, identities, {'units': coverage, 'candidate_marks': MAX_MARKS, 'raw_option_marks': sum(u['marks'] for u in units.values()),
                               'source_booklet_pages': source_pages, 'grade_boundaries': bound_source}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cache', type=Path, default=ROOT / '.import-cache/edexcel-politics')
    cli.add_argument('--fetch', action='store_true', help='Fetch ungated official sources absent from the local cache')
    cli.add_argument('--only', nargs='*', help='Print summaries for selected components; do not regenerate integration fragments')
    args = cli.parse_args()
    source_inventory = discover(args.cache, args.fetch)
    if args.fetch:
        for filename in GRADE_FILES.values():
            if not (args.cache / filename).exists():
                download(GRADE_BASE + filename, args.cache / filename)
    spec = build_spec(source_inventory['specification'])
    valid = {p['id'] for sec in spec['sections'] for topic in sec['topics'] for p in topic['points']}
    existing = IMPORT / 'identities.json'
    if existing.exists():
        from json import loads
        previous = loads(existing.read_text())
    else:
        previous = {}
    packs, identities, coverage = [], {}, {}
    for paper in source_inventory['papers']:
        pid, docs = paper['paper_id'], paper['documents']
        if args.only and pid not in args.only:
            continue
        if not all(docs.get(k, {}).get('status') == 'verified_public' for k in ('question_paper', 'mark_scheme')):
            if all(docs.get(k, {}).get('catalogue_status') == 'restricted' for k in ('question_paper', 'mark_scheme')):
                coverage[pid] = {'status': 'restricted'}
                continue
            raise ValueError(f'{pid}: expected a verified public question paper and scheme')
        pack, lock, audit = prepare(args.cache, paper, valid)
        for uid, identity in lock.items():
            if uid in previous and identity != previous[uid]:
                raise ValueError(f'Published identity changed for {uid}')
        identities.update(lock)
        coverage[pid] = {'status': 'imported', **audit}
        path = ROOT / 'data/packs/edexcelpolitics' / f'{pid}.json'
        write_json(path, pack)
        package_catalogue(ROOT, path, 'edexcelpolitics', pid)
        packs.append({'file': f'edexcelpolitics/{path.name}', 'subject_id': SUBJECT})
        print(pid, len(lock), flush=True)
    if args.only:
        return
    write_json(ROOT / 'data/specs' / f'{SUBJECT}.json', spec)
    for folder in ('papers', 'questions'):
        base = ROOT / 'data' / folder / f'{SUBJECT}.json'
        if not base.exists():
            write_json(base, [])

    write_json(IMPORT / 'source-inventory.json', source_inventory)
    write_json(IMPORT / 'identities.json', identities)
    write_json(IMPORT / 'coverage.json', coverage)
    write_json(IMPORT / 'catalogue-fragment.json', catalogue())
    write_json(IMPORT / 'pack-index-fragment.json', {'packs': packs})
    print(f'Built {len(packs)} components and {len(identities)} scored options.')


if __name__ == '__main__':
    main()

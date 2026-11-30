#!/usr/bin/env python3
"""Build reviewed, reconciled source-rendered OCR GCSE History B (SHP) J411 packs.

One scored unit per printed tariff (lettered parts are their own units). Each unit's
crop is its own printed wording; the interpretations and sources it names are unscored
context figures; its scheme image is its own OCR scheme block (Question 1's shared
(a)-(c) block for each recall part, labelled as the original question's scheme), followed
by OCR's SPaG grid where the question carries SPaG marks. Optional questions keep their
choice groups (History Around Us: answer any two of three). Units whose printed
interpretation or source OCR removed for copyright are excluded and listed on the paper.
"""
import argparse
import concurrent.futures
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'physics'))
from render import SourceRenderer  # noqa: E402
sys.path.insert(0, str(HERE))
from schemes import scheme_regions  # noqa: E402

SUBJECT = 'OCR_GCSE_HIST_J411'
SIGNATURE = b'gcsehist-build-v1'
STUDY = {'1': ('CRIME', 'Crime and Punishment, c.1250 to present'), '2': ('NORMAN', 'The Norman Conquest, 1065–1087'),
         '3': ('HAU', 'History Around Us'), '4': ('VIKING', 'Viking Expansion, c.750–c.1050'),
         '5': ('NAZI', 'Living under Nazi Rule, 1933–1945')}
SECTION = {('14', 'A'): '1', ('14', 'B'): '2', ('33', 'A'): '4', ('33', 'B'): '5'}
SINGLE = {'21': '3', '41': '2', '52': '1', '61': '3', '71': '4', '83': '5'}
COMPONENT_TITLE = {'14': 'J411/14: Crime and Punishment with The Norman Conquest', '21': 'J411/21: History Around Us',
                   '33': 'J411/33: Viking Expansion with Living under Nazi Rule', '41': 'J411/41: The Norman Conquest, 1065–1087',
                   '52': 'J411/52: Crime and Punishment, c.1250 to present', '61': 'J411/61: History Around Us',
                   '71': 'J411/71: Viking Expansion, c.750–c.1050', '83': 'J411/83: Living under Nazi Rule, 1933–1945'}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def study_of(component, number):
    if component in SINGLE:
        return SINGLE[component]
    # Combined papers: Section A is questions 1-5, Section B questions 6-9.
    return SECTION[(component, 'A' if int(number) <= 5 else 'B')]


def unit_id(pid, q):
    n = int(q['number'])
    return f"{pid}_Q{n:02}_P{'abcde'.index(q['part']) + 1:02}" if q['part'] else f'{pid}_Q{n:02}_U01'


def effective(marks_of, groups, choose):
    grouped = {x for g in groups for x in g}
    total = sum(m for k, m in marks_of.items() if k not in grouped)
    for g, k in zip(groups, choose):
        total += sum(sorted((marks_of.get(x, 0) for x in g), reverse=True)[:k])
    return total


def build_paper(paper, candidate, review, sources, asset_dir, repo, valid_ids):
    pid, comp = paper['paper_id'], paper['component']
    docs = paper['documents']
    if review.get('reviewer_type') != 'model' or review.get('source_sha256') != candidate['source_sha256']:
        raise ValueError('Review identity/checksum mismatch')
    if candidate['exceptions'] or candidate['total_marks'] != paper['max_marks']:
        raise ValueError('Question-paper mark total mismatch or unresolved extraction exceptions')
    qp, ms = sources / docs['question_paper']['file_name'], sources / docs['mark_scheme']['file_name']
    if sha(qp) != candidate['source_sha256'] or sha(qp) != docs['question_paper']['sha256']:
        raise ValueError('Question source revision mismatch')
    ms_sha = sha(ms)
    if ms_sha != docs['mark_scheme']['sha256']:
        raise ValueError('Scheme source revision mismatch')
    reviewed = {q['label']: q for q in review['questions']}
    excluded = [q for q in candidate['questions'] if q.get('copyright_removed_content')]
    publishable = [q for q in candidate['questions'] if not q.get('copyright_removed_content')]
    if set(reviewed) != {q['label'] for q in publishable}:
        raise ValueError('Reviews must cover exactly the publishable units')
    spag = any(q['spag_marks'] for q in publishable)
    schemes = scheme_regions(ms, [q['number'] + q['part'] for q in publishable], spag=spag)
    renderer, scheme_renderer = SourceRenderer(qp), SourceRenderer(ms)
    root = asset_dir / pid
    rel = lambda path: path.relative_to(repo).as_posix()
    rendered = {}

    def once(name, render, regions):
        if name not in rendered:
            render.render(regions, root / name)
            rendered[name] = root / name
        return rel(rendered[name])

    records = []
    for q in publishable:
        unit = reviewed[q['label']]
        primary, crossover = list(unit['spec_ids']), list(unit['related_spec_ids'])
        if not primary or any(t not in valid_ids for t in primary + crossover):
            raise ValueError(f"{q['label']}: invalid tags {primary + crossover}")
        n = int(q['number'])
        qid = unit_id(pid, q)
        stem = f"Q{n:02}" + (f"_P{'abcde'.index(q['part']) + 1:02}" if q['part'] else '')
        image = once(f'{stem}.webp', renderer, q['regions'])
        key = q['number'] + q['part']
        scheme = schemes[key]
        scope = 'part' if scheme['scope'] == 'part' else 'full_question'
        scheme_name = (f'{stem}_scheme.webp' if scheme['scope'] == 'part' else f'Q{n:02}_scheme.webp')
        regions = scheme['regions'] + (schemes['_spag']['regions'] if q['spag_marks'] else [])
        if q['spag_marks']:
            scheme_name = scheme_name.replace('_scheme', '_scheme_spag')
        scheme_image = once(scheme_name, scheme_renderer, regions)
        figures = []
        for m in q.get('materials', []):
            name = 'QP_' + m['label'].replace('Interpretation ', 'INT').replace('Source ', 'SRC') + '.webp'
            figures.append({'label': m['label'], 'image_url': once(name, renderer, m['regions']), 'source': 'question_paper'})
        study = study_of(comp, q['number'])
        record = {
            'question_id': qid, 'parent_question_id': f'{pid}_Q{n:02}',
            'source_type': 'real_past_paper', 'is_sample': False,
            'paper_id': pid, 'subject_id': SUBJECT, 'board': 'OCR', 'level': 'GCSE', 'subject': 'History',
            'spec_code': 'J411', 'qualification_code': 'J411', 'is_as': False,
            'is_official_sample': bool(paper.get('is_sample')), 'subject_category': 'Humanities (Essay)',
            'year': paper['year'], 'series': paper['series'], 'component': comp,
            'question_number': q['number'], 'marks': q['marks'],
            'estimated_minutes': max(1, round(q['marks'] * paper['duration_minutes'] / paper['max_marks'])),
            'difficulty': unit['difficulty'], 'section': STUDY[study][1],
            'route': STUDY[study][0], 'route_title': STUDY[study][1],
            'primary_spec_points': primary, 'crossover_spec_points': crossover,
            'preview_text': unit['summary'], 'include_in_custom_pool': True,
            'extended_response': bool(q['extended_response']),
            'content': {'question_html': '', 'question_image_url': image, 'mark_scheme_html': '', 'mark_scheme_image_url': scheme_image},
            'scheme_scope': scope, 'scheme_question_number': q['label'],
            'context': {'figures': figures} if figures else {},
            'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                           'question_source_sha256': candidate['source_sha256'], 'scheme_source_sha256': ms_sha,
                           'source_regions': q['regions'], 'scheme_regions': regions,
                           'scheme_match': scheme['scope'], 'material_regions': {m['label']: m['regions'] for m in q.get('materials', [])},
                           'original_parts': [q['label']], 'original_tariff_indices': [0],
                           'difficulty_basis': unit['difficulty_basis'],
                           'context_basis': 'named interpretations and sources attached as unscored context' if figures else 'independent',
                           'official_codes': list(unit['codes']), 'related_codes': list(unit['related']),
                           'qualification_code': 'J411', 'extraction_version': candidate['extraction_version']},
        }
        if q['part']:
            record['part_label'] = q['label']
        if q['spag_marks']:
            record['spag_marks'] = q['spag_marks']
        records.append(record)
    by_number = {}
    for r in records:
        by_number.setdefault(r['question_number'], []).append(r['question_id'])
    groups, choose = [], []
    for g, k in zip(candidate['choice_groups'], candidate['choice_choose']):
        options = [by_number[x][0] if len(by_number[x]) == 1 else by_number[x] for x in g if x in by_number]
        if len(options) > 1:
            groups.append(options)
            choose.append(k)
    marks_of = {}
    for r in records:
        marks_of[r['question_number']] = marks_of.get(r['question_number'], 0) + r['marks']
    excluded_marks = sum(q['marks'] for q in excluded)
    if effective(marks_of, candidate['choice_groups'], candidate['choice_choose']) != paper['max_marks'] - excluded_marks:
        raise ValueError('Published unit marks do not reconcile to the component')
    sitting = 'Official sample' if paper.get('is_sample') else f"{paper['series']} {paper['year']}"
    runtime_paper = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': SUBJECT, 'board': 'OCR', 'level': 'GCSE',
        'subject': 'History', 'spec_code': 'J411', 'year': paper['year'], 'series': paper['series'], 'paper_code': comp,
        'tier': None, 'title': f'{sitting} · {COMPONENT_TITLE[comp]}', 'total_marks': paper['max_marks'],
        'duration_minutes': paper['duration_minutes'], 'qualification_code': 'J411', 'is_as': False,
        'question_ids': [r['question_id'] for r in records], 'choice_groups': groups,
        'is_official_sample': bool(paper.get('is_sample')),
        'full_paper_pdf_url': docs['question_paper']['url'], 'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
        'official_source_url': docs['question_paper']['url'],
        'examiner_report_url': docs.get('examiner_report', {}).get('url'),
    }
    if any(k != 1 for k in choose):
        runtime_paper['choice_choose'] = choose
    if groups:
        runtime_paper['choice_note'] = ('Answer any two of the three questions.' if comp in ('21', '61')
                                        else 'Answer one question from each choice group; the paper total counts one of them.')
    if excluded:
        runtime_paper['excluded_questions'] = [
            {'question_number': q['label'], 'marks': q['marks'],
             'reason': 'OCR removed the printed ' + ', '.join(m['label'] for m in q['materials'] if m['copyright_removed'])
                       + ' from the public paper for copyright reasons, so the question cannot be answered as set.'}
            for q in excluded]
    return {'pack_id': pid.lower(), 'papers': [runtime_paper], 'questions': records}


def build_job(job):
    paper, candidate, review, sources, repo, valid = job
    pid = paper['paper_id']
    if not review.exists() or not candidate.exists():
        return {'paper_id': pid, 'status': 'awaiting_review_or_source'}
    target = repo / 'data/packs/gcsehist' / f'{pid}.json'
    signature = hashlib.sha256(SIGNATURE + candidate.read_bytes() + review.read_bytes()).hexdigest()
    try:
        if target.exists() and json.loads(target.read_text()).get('build_signature') == signature \
                and (repo / 'assets/gcsehist' / pid).exists():
            return {'paper_id': pid, 'status': 'built', 'units': len(json.loads(target.read_text())['questions']), 'resumed': True}
        pack = build_paper(paper, json.loads(candidate.read_text()), json.loads(review.read_text()), sources,
                           repo / 'assets/gcsehist', repo, valid)
        pack['build_signature'] = signature
        write_json(target, pack)
        return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions'])}
    except Exception as e:
        return {'paper_id': pid, 'status': 'needs_review', 'error': f'{type(e).__name__}: {e}'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--candidates', type=Path, required=True)
    parser.add_argument('--reviews', type=Path, required=True)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--only', nargs='*')
    args = parser.parse_args()
    repo = args.repo.resolve()
    spec = json.loads((repo / 'data/specs' / f'{SUBJECT}.json').read_text())
    valid = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
    only = set(args.only or [])
    jobs = [(p, args.candidates / f"{p['paper_id']}.json", args.reviews / f"{p['paper_id']}.json", args.sources.resolve(), repo, valid)
            for p in json.loads(args.inventory.read_text())['papers'] if not only or p['paper_id'] in only]
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(build_job, jobs):
            status.append(result)
            print(result, flush=True)
    write_json(repo / 'data/imports/gcsehist' / f'{args.inventory.stem}-build-status.json', status)
    print('Built', sum(p['status'] == 'built' for p in status), 'papers.')


if __name__ == '__main__':
    main()

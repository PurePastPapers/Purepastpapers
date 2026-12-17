#!/usr/bin/env python3
"""Turn AQA A-level paper-link catalogues (PR 270) into interactive question banks.

  python3 tools/aqa-alevel/fetch.py CODE ...                 # official PDFs -> SOURCES/<code>/, sha1-checked
  python3 tools/aqa-alevel/build.py --sources DIR CODE ...   # packs, assets, papers, subject practice modes

For every catalogued paper with a public question paper and mark scheme, alayout.py cuts each printed
part (own crop), the shared extracts/items/sources it sits under (context crop) and its mark-scheme
section (scheme crop, or the key for multiple-choice). A paper is published only when every part has a
tariff, the parts plus the paper's optional routes reconcile with the printed total, and every part's
scheme is found in order; otherwise it stays a link-only catalogue paper and is listed in the ledger.
Parts whose source material AQA removed for copyright are held back and the paper is marked partial.
Parts are tagged to the paper's component in the specification tree (no topic-level tagging yet).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import alayout  # noqa: E402
from tools.boards.aqa import environmental_tasks, media_figures, product_design  # noqa: E402
from tools.boards.aqa.science_render import render  # noqa: E402
from tools.boards.common import table_rows  # noqa: E402
from tools.boards.common.packs import write_json, write_pack  # noqa: E402

QUALS = json.loads((ROOT / 'tools/boards/aqa/written_catalogue_quals.json').read_text())
INDEX = ROOT / 'docs/audits/gcse-board-expansion/aqa-written-resources.json'
LEDGER = ROOT / 'docs/audits/aqa-alevel-banks'


def slug_of(code):
    return 'aqaal' + QUALS[code]['sid'].split('_')[2].lower()


def page_url(url, page):
    return f'{url}#page={page}'


def difficulty(marks):
    return 'easy' if marks <= 3 else 'medium' if marks <= 9 else 'hard'


def build_paper(code, paper, docs, sources, subject):
    pid = paper['paper_id']
    qp, ms = docs['question_paper'], docs['mark_scheme']
    qpath, mpath = sources / code / qp['filename'], sources / code / ms['filename']
    units, sections, issues = alayout.extract_questions(qpath)
    if issues:
        raise ValueError(f'layout: {issues}')
    groups, choose, counted = alayout.choice_groups(units, sections, paper['total_marks'])
    if counted != paper['total_marks']:
        raise ValueError(f"marks {counted} != printed total {paper['total_marks']}")
    schemes = alayout.extract_schemes(mpath, units)
    shared = schemes.pop('__shared__', {})
    slug = slug_of(code)
    point = f"{subject['sp_prefix']}_{paper['paper_code']}"
    insert = docs.get('insert')
    crops, questions, held = {}, [], []
    qsha = hashlib.sha256(qpath.read_bytes()).hexdigest()
    msha = hashlib.sha256(mpath.read_bytes()).hexdigest()
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
        def crop(pdf, regions, name):
            if name not in crops:
                crops[name] = render(pdf, regions)
            return f'assets/{slug}/{pid}/{name}'
        for u in units:
            label, parent = u['label'], u['parent']
            if u['removed'] and not (code == '7572' and media_figures.has_reviewed_link(
                    pid, label, u['marks'], qsha, msha)):
                held.append({'label': label, 'marks': u['marks'], 'reason': 'AQA removed source material for copyright.'})
                continue
            name = 'Q' + label.replace('.', '_')
            qid = f'{pid}_{name}'
            resources = [{'kind': 'question_pdf', 'label': 'Official full question (PDF)',
                          'url': page_url(qp['url'], u['page'])}]
            if insert:
                resources.append({'kind': 'source_booklet', 'label': 'Official insert (PDF)', 'url': insert['url']})
            if u['section'] == 'A':  # language papers: Section A is listening
                for extra in paper.get('assessment_resources') or []:
                    if extra['kind'] == 'listening_audio':
                        resources.append({'kind': 'audio', 'label': 'Official listening recording (MP3)', 'url': extra['url']})
                    elif extra['kind'] == 'listening_transcript':
                        resources.append({'kind': 'transcript', 'label': 'Official transcript (PDF)', 'url': extra['url']})
            ctx = {'official_resources': resources, 'full_question_pdf_url': page_url(qp['url'], u['page']),
                   'full_scheme_pdf_url': ms['url'], 'official_scheme_required': True}
            if u['context_regions']:
                key = hashlib.sha256(json.dumps(u['context_regions']).encode()).hexdigest()[:12]
                ctx['stem_image_url'] = crop(qdoc, u['context_regions'], f'CTX_{key}.webp')
            scheme = schemes[label]
            if isinstance(scheme, dict):
                content = {'question_html': '', 'question_image_url': crop(qdoc, u['regions'], f'{name}.webp'),
                           'mark_scheme_html': f"<p>Correct answer: <strong>{scheme['key']}</strong></p>",
                           'mark_scheme_image_url': ''}
                scheme_regions, scheme_page = [], None
            else:
                content = {'question_html': '', 'question_image_url': crop(qdoc, u['regions'], f'{name}.webp'),
                           'mark_scheme_html': '', 'mark_scheme_image_url': ''}
                scheme_name = f"Q{shared[label].replace('.', '_')}_scheme.webp" if label in shared else f'{name}_scheme.webp'
                content['mark_scheme_image_url'] = crop(mdoc, scheme, scheme_name)
                scheme_regions, scheme_page = scheme, scheme[0]['page']
            identity = {k: paper[k] for k in ('subject_id', 'subject', 'board', 'level', 'spec_code', 'qualification_code',
                                              'year', 'series', 'is_as', 'is_official_sample')}
            record = {
                'question_id': qid, **identity, 'paper_id': pid, 'source_type': 'real_past_paper',
                'is_sample': False, 'subject_category': subject['subject_category'], 'component': paper['paper_code'],
                'question_number': str(int(parent)), 'scheme_question_number': label,
                'section': f"Section {u['section']}", 'marks': u['marks'],
                'estimated_minutes': max(1, round(u['marks'] * paper['duration_minutes'] / paper['total_marks'])),
                'difficulty': difficulty(u['marks']), 'extended_response': u['marks'] >= 9,
                'scheme_scope': 'part' if label != parent else 'full_question',
                'primary_spec_points': [point], 'crossover_spec_points': [],
                'preview_text': ' '.join(u['text'].split())[:160], 'include_in_custom_pool': True,
                'context': ctx, 'content': content,
                'provenance': {'review_status': 'source_verified', 'reviewer_type': 'model', 'tag_review': 'component_only',
                               'difficulty_basis': 'Printed tariff estimate',
                               'question_source_url': page_url(qp['url'], u['page']),
                               'scheme_source_url': page_url(ms['url'], scheme_page) if scheme_page else ms['url'],
                               'question_source_sha256': qsha, 'scheme_source_sha256': msha,
                               'printed_tariffs': [u['marks']], 'original_parts': [label], 'source_regions': u['regions'],
                               'context_regions': u['context_regions'], 'scheme_regions': scheme_regions,
                               'part_scheme_check': (f'shared_with_{shared[label]}' if label in shared
                                                     else 'printed_label_or_wording_in_order')}}
            if label != parent:
                record.update(part_label=label, parent_question_id=f'{pid}_Q{parent}')
            questions.append(record)
    ids = {q['scheme_question_number']: q['question_id'] for q in questions}
    pack_paper = {k: v for k, v in paper.items() if k not in ('resources_only', 'catalogue_verified')}
    pack_paper.update(resources_only=False, question_ids=[q['question_id'] for q in questions],
                      question_source_sha256=qsha, scheme_source_sha256=msha)
    if insert:
        pack_paper['insert_pdf_url'] = insert['url']
    pack_groups, pack_choose = [], []
    for g, k in zip(groups, choose):
        opts = [[ids[l] for l in o if l in ids] for o in g]
        opts = [o for o in opts if o]
        if len(opts) > k:
            pack_groups.append(opts)
            pack_choose.append(k)
    pack_paper['choice_groups'], pack_paper['choice_choose'] = pack_groups, pack_choose
    available = alayout._count([u for u in units if u['label'] in ids], groups, choose)
    if held:
        pack_paper.update(coverage_status='partial', available_marks=available)
    if code == '7552':
        with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
            product_design.apply(pack_paper, questions, crops, qdoc, mdoc)
    if pid == environmental_tasks.EDITION or pid in environmental_tasks.EXCLUSIONS:
        with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
            environmental_tasks.apply(pack_paper, questions, crops, qdoc, mdoc)
    if code == '7572':
        available = media_figures.apply(pack_paper, questions, crops, qpath, mpath)
        for q in questions:
            reason = q['context'].get('required_stimulus_unavailable')
            if reason:
                held.append({'label': q['scheme_question_number'], 'marks': q['marks'], 'reason': reason})
    table_rows.apply('aqa-alevel', pid, questions, crops, qpath, mpath)
    entry = write_pack(slug, pack_paper, questions, crops, repo=ROOT)
    return entry, pack_paper, {'paper_id': pid, 'status': 'published', 'units': len(pack_paper['question_ids']),
                               'marks': available, 'held': held, 'choice_groups': [len(g) for g in pack_groups]}


def run(sources, codes):
    resources = json.loads(INDEX.read_text())['qualifications']
    index = json.loads((ROOT / 'data/packs/index.json').read_text())
    subjects = json.loads((ROOT / 'data/subjects.json').read_text())
    by_sid = {s['subject_id']: s for s in subjects}
    for code in codes:
        sid = QUALS[code]['sid']
        subject = by_sid[sid]
        by_url = {r['url']: r for r in resources[code]['resources']}
        papers_path = ROOT / 'data/papers' / f'{sid}.json'
        papers = json.loads(papers_path.read_text())
        ledger, published = [], 0
        inserts = {(r['series'], r['component']): r for r in resources[code]['resources'] if r['kind'] == 'insert'}
        for paper in papers:
            pid = paper['paper_id']
            qp, ms = by_url.get(paper.get('full_paper_pdf_url')), by_url.get(paper.get('full_mark_scheme_pdf_url'))
            if not qp or not ms:
                ledger.append({'paper_id': pid, 'status': 'catalogue_only', 'reason': 'no public question paper and mark scheme pair'})
                continue
            docs = {'question_paper': qp, 'mark_scheme': ms}
            if ins := inserts.get((qp['series'], qp['component'])):
                docs['insert'] = ins
            try:
                entry, pack_paper, row = build_paper(code, paper, docs, sources, subject)
            except Exception as error:  # noqa: BLE001 - recorded in the ledger, paper stays link-only
                ledger.append({'paper_id': pid, 'status': 'catalogue_only', 'reason': str(error)[:300]})
                continue
            paper.update(resources_only=False, question_ids=[])
            for key in ('coverage_status', 'available_marks', 'insert_pdf_url', 'practice_coverage_note'):
                if key in pack_paper:
                    paper[key] = pack_paper[key]
            if entry not in index['packs']:
                index['packs'].append(entry)
            ledger.append(row)
            published += 1
        write_json(papers_path, papers)
        if published:
            subject['practice_modes'] = ['picker', 'timed_test']
        write_json(LEDGER / f'{code}.json', {'subject_id': sid, 'published': published, 'papers': ledger})
        print(code, sid, f'{published}/{len(papers)} papers published',
              sum(r.get('units', 0) for r in ledger), 'parts')
    write_json(ROOT / 'data/packs/index.json', index)
    write_json(ROOT / 'data/subjects.json', subjects)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('codes', nargs='+')
    a = ap.parse_args()
    run(a.sources, a.codes)

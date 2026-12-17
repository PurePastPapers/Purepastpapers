#!/usr/bin/env python3
"""Interactive banks for AQA A-level maths-style catalogues (Further Maths 7367) from PR 270.

  python3 tools/aqa-alevel/fetch.py --out DIR 7367
  python3 tools/aqa-alevel/maths.py --sources DIR 7367

Uses the AQA A-level Maths (7357) geometry in tools/boards/aqa/maths.py: unboxed labels "4 (a)(i)",
printed tariffs reconciled with the cover maximum, and mark-scheme rows found by label (modern and
archived layouts). Parts are tagged to the paper's component; papers that do not reconcile stay
link-only and are listed in docs/audits/aqa-alevel-banks/<code>.json.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.maths import LOST, assign_workspaces, extract_questions, extract_schemes, render  # noqa: E402
from tools.boards.aqa.maths_archive import extract_archived_schemes  # noqa: E402
from tools.boards.aqa import further_maths_prompts  # noqa: E402
from tools.boards.aqa.further_maths_review import apply_review  # noqa: E402
from tools.boards.common.packs import write_json, write_pack  # noqa: E402

QUALS = json.loads((ROOT / 'tools/boards/aqa/written_catalogue_quals.json').read_text())
INDEX = ROOT / 'docs/audits/gcse-board-expansion/aqa-written-resources.json'
LEDGER = ROOT / 'docs/audits/aqa-alevel-banks'


def slug_of(code):
    return 'aqaal' + QUALS[code]['sid'].split('_')[2].lower()


def difficulty(marks):
    return 'easy' if marks <= 2 else 'medium' if marks <= 5 else 'hard'


def schemes_for(mdoc, units, sha):
    errors = []
    for fn in (lambda: extract_schemes(mdoc, units), lambda: extract_archived_schemes(mdoc, units, source_sha256=sha)):
        try:
            return fn()
        except Exception as error:  # noqa: BLE001
            errors.append(str(error)[:140])
    raise ValueError('schemes: ' + ' | '.join(errors))


def build_paper(code, paper, qpath, mpath, qp, ms, subject):
    pid = paper['paper_id']
    slug = slug_of(code)
    qsha = hashlib.sha256(qpath.read_bytes()).hexdigest()
    msha = hashlib.sha256(mpath.read_bytes()).hexdigest()
    point = f"{subject['sp_prefix']}_{paper['paper_code']}"
    assets, questions = {}, []
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
        segments, maximum = extract_questions(qdoc)
        assign_workspaces(pid, qsha, segments)
        if maximum != paper['total_marks']:
            raise ValueError(f"cover maximum {maximum} != catalogue {paper['total_marks']}")
        units = [s for s in segments if s.marks is not None]
        if any(LOST.search(s.text) for s in segments):
            raise ValueError('copyright-removed material')
        schemes = schemes_for(mdoc, units, msha)
        stems, full = {}, {}
        for s in segments:
            usable = []
            for band in s.bridge:
                try:
                    render(qdoc, [band])
                    usable.append(band)
                except ValueError as error:
                    if not str(error).startswith('Inkless crop'):
                        raise
            s.bridge = usable
            full.setdefault(s.number, []).extend(s.regions + s.bridge)
            if s.marks is None:
                stems.setdefault(s.number, []).append(s)

        def asset(name, doc, regions):
            if f'{name}.webp' not in assets:
                assets[f'{name}.webp'] = render(doc, regions)[0]
            return f'assets/{slug}/{pid}/{name}.webp'

        seq, prior, ids = Counter(), None, {}
        for u in units:
            seq[u.number] += 1
            ident = f'Q{int(u.number):02}_U{seq[u.number]:02}'
            qid = f'{pid}_{ident}'
            ids[u.label] = qid
            intros = [s for s in stems.get(u.number, []) if u.part.startswith(s.part)]
            lead = prior.bridge if prior is not None and prior.number == u.number else []
            ctx_regions = [r for s in intros for r in s.regions] + lead
            context = {'official_resources': [{'kind': 'question_pdf', 'label': 'Official full question paper (PDF)',
                                               'url': qp['url']}],
                       'full_scheme_pdf_url': ms['url'], 'official_scheme_required': True}
            if ctx_regions:
                context['stem_image_url'] = asset(f'{ident}_context', qdoc, ctx_regions)
            if sum(1 for s in units if s.number == u.number) > 1:
                context['full_question_image_url'] = asset(f'Q{int(u.number):02}_full', qdoc, full[u.number])
            identity = {k: paper[k] for k in ('subject_id', 'subject', 'board', 'level', 'spec_code', 'qualification_code',
                                              'year', 'series', 'is_as', 'is_official_sample')}
            record = {
                'question_id': qid, **identity, 'paper_id': pid, 'source_type': 'real_past_paper', 'is_sample': False,
                'subject_category': subject['subject_category'], 'component': paper['paper_code'],
                'question_number': str(int(u.number)), 'scheme_question_number': u.number,
                'marks': u.marks, 'estimated_minutes': max(1, round(u.marks * paper['duration_minutes'] / paper['total_marks'])),
                'difficulty': difficulty(u.marks), 'scheme_scope': 'part' if u.part else 'full_question',
                'primary_spec_points': [point], 'crossover_spec_points': [],
                'preview_text': ' '.join(u.text.split())[:160], 'include_in_custom_pool': True,
                'context': context,
                'content': {'question_html': '', 'question_image_url': asset(ident, qdoc, u.regions),
                            'mark_scheme_html': '', 'mark_scheme_image_url': asset(f'{ident}_scheme', mdoc, schemes[u.label])},
                'provenance': {'review_status': 'source_verified', 'reviewer_type': 'model', 'tag_review': 'component_only',
                               'difficulty_basis': 'Printed tariff estimate',
                               'question_source_url': qp['url'], 'scheme_source_url': ms['url'],
                               'question_source_sha256': qsha, 'scheme_source_sha256': msha,
                               'printed_tariffs': [u.marks], 'original_parts': [u.label], 'source_regions': u.regions,
                               'context_regions': ctx_regions, 'scheme_regions': schemes[u.label],
                               'part_scheme_check': 'printed_label_in_order'}}
            if u.part:
                record.update(part_label=u.part, scheme_part=u.part, parent_question_id=f'{pid}_Q{int(u.number):02}')
            questions.append(record)
            prior = u
        further_maths_prompts.restore(pid, questions, assets, qdoc, mdoc)
    pack_paper = {k: v for k, v in paper.items() if k not in ('resources_only', 'catalogue_verified')}
    pack_paper.update(resources_only=False, question_ids=[q['question_id'] for q in questions],
                      question_source_sha256=qsha, scheme_source_sha256=msha)
    apply_review(pid, questions)
    entry = write_pack(slug, pack_paper, questions, assets, repo=ROOT)
    return entry, {'paper_id': pid, 'status': 'published', 'units': len(questions), 'marks': maximum}


def run(sources, codes):
    resources = json.loads(INDEX.read_text())['qualifications']
    index = json.loads((ROOT / 'data/packs/index.json').read_text())
    subjects = json.loads((ROOT / 'data/subjects.json').read_text())
    by_sid = {s['subject_id']: s for s in subjects}
    for code in codes:
        sid = QUALS[code]['sid']
        by_url = {r['url']: r for r in resources[code]['resources']}
        papers_path = ROOT / 'data/papers' / f'{sid}.json'
        papers = json.loads(papers_path.read_text())
        ledger, published = [], 0
        for paper in papers:
            pid = paper['paper_id']
            qp, ms = by_url.get(paper.get('full_paper_pdf_url')), by_url.get(paper.get('full_mark_scheme_pdf_url'))
            if not qp or not ms:
                ledger.append({'paper_id': pid, 'status': 'catalogue_only', 'reason': 'no public question paper and mark scheme pair'})
                continue
            try:
                entry, row = build_paper(code, paper, sources / code / qp['filename'], sources / code / ms['filename'],
                                         qp, ms, by_sid[sid])
            except Exception as error:  # noqa: BLE001 - recorded in the ledger, paper stays link-only
                ledger.append({'paper_id': pid, 'status': 'catalogue_only', 'reason': str(error)[:300]})
                continue
            paper.update(resources_only=False, question_ids=[])
            if entry not in index['packs']:
                index['packs'].append(entry)
            ledger.append(row)
            published += 1
        write_json(papers_path, papers)
        if published:
            by_sid[sid]['practice_modes'] = ['picker', 'timed_test']
        write_json(LEDGER / f'{code}.json', {'subject_id': sid, 'published': published, 'papers': ledger})
        print(code, sid, f'{published}/{len(papers)} papers published', sum(r.get('units', 0) for r in ledger), 'parts')
    write_json(ROOT / 'data/packs/index.json', index)
    write_json(ROOT / 'data/subjects.json', subjects)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('codes', nargs='+')
    a = ap.parse_args()
    run(a.sources, a.codes)

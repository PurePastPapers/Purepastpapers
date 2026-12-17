"""Preserve AQA 7447 public source exclusions and separate the 2023 page turn.

Replay published packs with python -m tools.boards.aqa.environmental_tasks DIR
[--write]. DIR contains the SHA-256-named public PDF pairs.
"""
import argparse
import base64
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common.packs import ROOT, write_json

BANK = 'aqaalenvsci'
EDITION = 'AQA_7447_2023_JUNE_01'
QP = 'bc3404e26abc4ea600be0ab252b8e1b6a7e8dd80a7ea0ff9814226f11a84bc5a'
MS = '9ee5f6a6b74b09793d937bb183910450272550e8ff7a6f38315cb0b0d8572eeb'

# Available marks after the essay choice, held labels and the pages of AQA's notices.
EXCLUSIONS = {
    'AQA_7447_2020_NOVEMBER_01': (110, '10.1–10.4', [32]),
    'AQA_7447_2021_NOVEMBER_01': (110, '8.1–8.4', [18]),
    'AQA_7447_2024_JUNE_01': (114, '5.3–5.4', [15]),
    'AQA_7447_2025_JUNE_01': (100, '2.1–2.3 and 4.1–4.6', [4, 9, 10, 11, 13]),
    'AQA_7447_2025_JUNE_02': (107, '8.1–8.4 and 10.2–10.3', [20, 30]),
}


def apply(paper, questions, assets, qp, ms):
    pid = paper['paper_id']
    if pid in EXCLUSIONS:
        marks, parts, pages = EXCLUSIONS[pid]
        if (paper.get('coverage_status') != 'partial' or paper.get('available_marks') != marks
                or not all('copyright' in qp[n-1].get_text().lower() for n in pages)):
            raise ValueError(f'{pid}: recheck the source exclusions')
        paper['practice_coverage_note'] = (
            f'AQA removed source material from the public paper for copyright reasons. '
            f'Questions {parts} are unavailable.')
        return
    if pid != EDITION:
        return
    if (paper['question_source_sha256'], paper['scheme_source_sha256']) != (QP, MS):
        raise ValueError(f'{pid}: different edition')
    previous = next(q for q in questions if q['question_id'] == pid + '_Q10_1')
    if previous['marks'] != 6 or previous['part_label'] != '10.1':
        raise ValueError(f'{pid}: recheck the 10.1–10.2 boundary')
    prefix = f'assets/{BANK}/{pid}/'
    # Preserve the previously published six-mark ID and both original images for old tests.
    # Both new tasks use the same introduction, without the misplaced first line of 10.2.
    new = []
    for key, part, marks, page, bounds, rubric in [
        ('Q10_1_PRINTED', '10.1', 4, 26, (.514544, .573437), (.100188, .313)),
        ('Q10_2', '10.2', 2, 27, (.056, .178673), (.326, .538044)),
    ]:
        q = deepcopy(previous)
        q.pop('historical_only', None)
        q.pop('depends_on_question_ids', None)
        pos = len(new)
        p1, p2 = bounds
        s1, s2 = rubric
        question = [{'page': page, 'bbox': [.07008, p1, .903079, p2]}]
        scheme = [{'page': 21, 'bbox': [.060472, s1, .946247, s2]}]
        text = [
            'Explain how the changes to ocean currents caused by El Niño affect anchovy catches off the coast of Peru.',
            'Suggest two ways, other than the impact on the anchovy catch, that El Niño events may affect Peru.',
        ][pos]
        if text not in ' '.join(qp[page-1].get_text().split()):
            raise ValueError(f'{pid} {part}: wording changed')
        q.update(question_id=pid + '_' + key, part_label=part, scheme_question_number=part,
                 marks=marks, estimated_minutes=round(marks * paper['duration_minutes'] / paper['total_marks']),
                 difficulty='easy' if marks <= 3 else 'medium', preview_text=text, include_in_custom_pool=True,
                 primary_spec_points=['AQA_7447_ENV_P2'])
        url = paper['full_paper_pdf_url'] + '#page=' + str(page)
        q['context'].pop('intros', None)
        q['context']['full_question_pdf_url'] = url
        for link in q['context'].get('official_resources', []):
            if link['kind'] == 'question_pdf':
                link['url'] = url
        v = q['provenance']
        v.pop('between_parts_regions', None)
        v.update(printed_tariffs=[marks], original_parts=[part], source_regions=question,
                 scheme_regions=scheme, question_source_url=url, tag_basis='El Niño and the hydrosphere',
                 scheme_source_url=paper['full_mark_scheme_pdf_url'] + '#page=21',
                 part_scheme_check='printed_label_and_tariff_reconciled')
        for field, name, doc, regions in [('question_image_url', key + '.webp', qp, question),
                                           ('mark_scheme_image_url', key + '_scheme.webp', ms, scheme)]:
            q['content'][field] = prefix + name
            assets[name] = render(doc, regions)
        new.append(q)
    if not previous.get('historical_only'):
        start = questions.index(previous)
        previous.update(historical_only=True, include_in_custom_pool=False)
        questions[start:start+1] = new
        questions.append(previous)
    else:
        for q in new:
            i = next(i for i, item in enumerate(questions) if item['question_id'] == q['question_id'])
            questions[i] = q
    paper['question_ids'] = [q['question_id'] for q in questions if not q.get('historical_only')]


def replay(sources, write=False):
    for pid in [EDITION, *EXCLUSIONS]:
        path = ROOT / 'data/packs' / BANK / (pid + '.json')
        bundle = ROOT / 'data' / (BANK + '-assets') / (pid + '.json')
        pack = json.loads(path.read_bytes())
        original = deepcopy(pack)
        paper, = pack['papers']
        table = json.loads(bundle.read_bytes())
        files = [sources / (paper[name + '_source_sha256'] + '.pdf') for name in ('question','scheme')]
        if any(sha256(f.read_bytes()).hexdigest() != f.stem for f in files):
            raise ValueError(f'{pid}: source digest mismatch')
        rendered = {}
        with fitz.open(files[0]) as qp, fitz.open(files[1]) as ms:
            apply(paper, pack['questions'], rendered, qp, ms)
        entries = {k: {'sha256': sha256(v).hexdigest(), 'base64': base64.b64encode(v).decode()}
                   for k, v in rendered.items()}
        changed = any(table['assets'].get(k) != v for k, v in entries.items())
        if not write and (pack != original or changed):
            raise ValueError(f'{pid}: stale task split or coverage')
        if write and changed:
            table['assets'].update(entries)
            write_json(bundle, table, compact=True)
        if write and pack != original:
            write_json(path, pack)
        print(pid, len(entries), 'images')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    replay(args.sources, args.write)

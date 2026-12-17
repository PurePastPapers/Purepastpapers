"""Reproduce reviewed Edexcel GCSE RS row boundaries.

Use python -m tools.boards.edexcel.gcse_rs PDF_DIR [--write] with the two
SHA-256-named publisher files for each paper. Fail on a changed edition.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from tools.boards.aqa.science_render import render
from tools.boards.common import reviewed_regions

ROWS = json.loads(Path(__file__).with_name('gcse-rs-rows.json').read_bytes())


def split_part(old, paper, spec, qp, ms, assets, render):
    """Keep the combined ID and both of its original images available for older tests."""
    q = deepcopy(old)
    q.pop('historical_only', None)
    label = spec['label']
    suffix = '_' + label[2].upper()
    marks = spec['marks']
    q.update(question_id=old['question_id'] + suffix, part_label=label, marks=marks,
             preview_text=spec['preview'], extended_response=marks >= 6,
             difficulty='medium' if marks <= 8 else 'hard', include_in_custom_pool=True,
             estimated_minutes=max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])))
    pv = q['provenance']
    pv.update(printed_tariffs=[marks], original_parts=[label])
    for field, areas, source in [('question_image_url', 'q', qp), ('mark_scheme_image_url', 's', ms)]:
        name = q['content'][field].rsplit('/', 1)[-1]
        if areas == 'q':
            name = name.removesuffix('.webp') + suffix + '.webp'
            pv['source_regions'] = spec['q']
            url = pv['question_source_url'].split('#')[0] + '#page=' + str(spec['q'][0]['page'])
            pv['question_source_url'] = q['context']['full_question_pdf_url'] = url
            for item in q['context']['official_resources']:
                if item['kind'] == 'question_pdf':
                    item['url'] = url
        else:
            name = name.removesuffix('_scheme.webp') + suffix + '_scheme.webp'
        q['content'][field] = q['content'][field].rsplit('/', 1)[0] + '/' + name
        assets[name] = render(source, spec[areas])
    set_scheme(q, spec)
    return q


def set_scheme(q, spec):
    pv = q['provenance']
    pv['scheme_regions'] = spec['s']
    pv['scheme_source_url'] = pv['scheme_source_url'].split('#')[0] + '#page=' + str(spec['s'][0]['page'])
    q['scheme_scope'] = 'part'
    if spec.get('note'):
        q['scheme_source_note'] = spec['note']


def finish(paper, questions, assets, qp, ms, render):
    pid = paper['paper_id']
    by_id = {q['question_id']: q for q in questions}
    for key, unit in ROWS[pid]['units'].items():
        q = by_id[pid + '_' + key]
        if 'split' not in unit:
            set_scheme(q, unit)
            continue
        parts = [split_part(q, paper, spec, qp, ms, assets, render) for spec in unit['split']]
        if sum(p['marks'] for p in parts) != q['marks']:
            raise ValueError(f'{pid}: split changed the printed total')
        if q.get('historical_only'):
            for part in parts:
                questions[questions.index(by_id[part['question_id']])] = part
        else:
            i = questions.index(q)
            questions[i:i+1] = parts
            q.update(historical_only=True, include_in_custom_pool=False)
            questions.append(q)
    active = [q for q in questions if not q.get('historical_only')]
    if sum(q['marks'] for q in active) != paper['total_marks']:
        raise ValueError(f'{pid}: recheck the paper total')
    for i, q in enumerate(active):
        expected = f"{i // 4 + 1}({'abcd'[i % 4]})"
        if q['part_label'] != expected or q['scheme_scope'] != 'part':
            raise ValueError(f'{pid}: expected a separate scheme for {expected}')
    paper['question_ids'] = [q['question_id'] for q in active]


def apply(paper, questions, assets, qp, ms):
    pid = paper['paper_id']
    if pid not in ROWS:
        return
    import fitz
    with fitz.open(qp) as paper_pdf, fitz.open(ms) as scheme_pdf:
        reviewed_regions.apply(ROWS, pid, questions, assets, paper_pdf, scheme_pdf, render)
        finish(paper, questions, assets, paper_pdf, scheme_pdf, render)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('pdfs', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    reviewed_regions.replay(ROWS, args.pdfs, render, args.write, amend=finish, indent=1)

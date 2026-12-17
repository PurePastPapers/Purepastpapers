"""Reproduce verified question and marking rows from the original editions.

python3 -m tools.boards.common.table_rows j560 /path/to/sha256-pdfs [--write]
"""
import argparse
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common import reviewed_regions


@lru_cache(None)
def review(code):
    return json.loads(Path(__file__).with_name(f'table-{code}.json').read_bytes())


def combine(paper, questions, assets, qp, ms, render):
    """Keep both old IDs and their original images when correcting a split tariff."""
    pid = paper['paper_id']
    if pid != 'EDX_1DT0_2021_NOVEMBER_1F':
        return
    # The fourth product was counted on a separate "Answer %" line in 1(c).
    # All four are marked together in the 1(a) table on scheme page 4.
    spec = review('1dt0')[pid]
    rule = spec['combine']
    by_id = {q['question_id']: q for q in questions}
    originals = []
    for key, marks in rule['supersedes'].items():
        q = by_id[pid + '_' + key]
        if q['marks'] != marks or reviewed_regions.source_hashes(q) != (spec['qp'], spec['ms']):
            raise ValueError(f'{pid}: recheck the original tariffs')
        originals.append(q)
    unit = rule['unit']
    if sum(q['marks'] for q in originals) != unit['marks']:
        raise ValueError(f'{pid}: changed total')
    uid = pid + '_' + rule['key']
    if uid not in by_id:
        card = deepcopy(originals[0])
        card.update(question_id=uid, marks=unit['marks'], difficulty='medium',
                    estimated_minutes=round(unit['marks'] * paper['duration_minutes'] / paper['total_marks']))
        card['provenance'].update(printed_tariffs=[1] * 4, original_parts=['1(a)(' + r + ')' for r in ('i', 'ii', 'iii', 'iv')])
        for key, suffix in [('question_image_url', '.webp'), ('mark_scheme_image_url', '_scheme.webp')]:
            card['content'][key] = f"assets/{spec['bank']}/{pid}/{rule['key']}{suffix}"
        questions.insert(questions.index(originals[0]), card)
        for old in originals:
            questions.remove(old)
            old.update(historical_only=True, include_in_custom_pool=False)
            questions.append(old)
    elif not all(q.get('historical_only') for q in originals):
        raise ValueError(f'{pid}: conflicting active table versions')
    reviewed_regions.apply({pid: dict(spec, units={rule['key']: unit})}, pid, questions, assets, qp, ms, render)
    active = [q for q in questions if not q.get('historical_only')]
    if sum(q['marks'] for q in active) != paper['total_marks']:
        raise ValueError(f'{pid}: paper total changed')
    paper['question_ids'] = [q['question_id'] for q in active]


def renderer_for(code):
    if code == 'ocr-specimens':
        from tools.boards.ocr.crop_regions import render as ocr_render
        return lambda doc, regions: ocr_render(doc.name, regions)
    if code == '8365':
        # This cohort's AI marking review replays the original PDFium renderer.
        from tools.boards.aqa.written_bank import render as written_render
        return lambda doc, regions: written_render(doc.name, regions)
    return render


def apply(code, pid, questions, assets, qpath, mpath, paper=None, resolve_insert=None):
    entries = review(code)
    if pid in entries:
        with fitz.open(qpath) as qp, fitz.open(mpath) as ms:
            reviewed_regions.apply(entries, pid, questions, assets, qp, ms, renderer_for(code), resolve_insert=resolve_insert)
            if 'combine' in entries[pid]:
                combine(paper, questions, assets, qp, ms, render)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code')
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    entries = review(args.code)
    slug = next(iter(entries.values()))['bank']
    indent = 1 if slug.startswith(('edx', 'btec', 'wjec')) else 2
    reviewed_regions.replay(entries, args.sources, renderer_for(args.code), args.write, amend=combine, indent=indent)

"""Carry the printed extract and the appropriate levels grid into standalone 8261 practice.

python -m tools.boards.aqa.drama_rows SHA_NAMED_PDF_DIR [--write]
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common import reviewed_regions

ROWS = json.loads(Path(__file__).with_name('drama-rows.json').read_bytes())


def attach_stems(paper, questions, assets, qp, ms, draw):
    pid = paper['paper_id']
    review = ROWS[pid]
    by_id = {q['question_id']: q for q in questions}
    for name, areas in review['stems'].items():
        # Where AQA withholds the text, this is its notice only. The title
        # and the availability of each individual tariff stay unchanged.
        assets[name + '.webp'] = draw(qp, areas)
    for key, spec in review['units'].items():
        q = by_id[pid + '_' + key]
        name = spec['stem']
        q['provenance']['context_regions'] = deepcopy(review['stems'][name])
        q['context']['stem_image_url'] = f"assets/{review['bank']}/{pid}/{name}.webp"
        if spec.get('note'):
            q['scheme_source_note'] = spec['note']


def apply(paper, questions, assets, qp, ms, write):
    pid = paper['paper_id']
    if pid not in ROWS:
        return
    output = assets if write else {}
    draw = render if write else lambda doc, areas: b''
    with fitz.open(qp) as prompt, fitz.open(ms) as scheme:
        reviewed_regions.apply(ROWS, pid, questions, output, prompt, scheme, draw)
        attach_stems(paper, questions, output, prompt, scheme, draw)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('pdfs', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    reviewed_regions.replay(ROWS, args.pdfs, render, args.write, amend=attach_stems, indent=1)

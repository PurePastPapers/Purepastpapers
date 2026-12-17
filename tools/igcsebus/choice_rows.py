"""Replay the November sets whose answer rows follow the printed tariff.

    python -m tools.igcsebus.choice_rows SHA256_PDF_DIRECTORY [--write]

The regional paper sets its choices at 97.8 pt. The graph question
prints only the four letters beside the boxes. Neither is a lead-in.
"""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
BANK = 'edxigbus'
PAPERS = {
    'EDX_4BS1_2019_JUNE_02': (
        '6f16b15b0907c16b764425263910db1276a07195778b5bd5c87dcc373ca80ac3',
        {5: (4, .239, .574)}),
    'EDX_4BS1_2020_NOVEMBER_02R': (
        '7e50a790a5ca2ebc364e7f1a801c27bdb30b5c4b059b8133b1a8490cbe51954c',
        {4: (4, .065, .278), 5: (4, .279, .466), 6: (4, .468, .895), 7: (5, .045137, .11327674237533544)}),
    'EDX_4BS1_2023_NOVEMBER_02': (
        '65e9bf8f6655142d7e56142e8a43a4e415963ebfb0eddfa53f6dacdfba2dfa4b',
        {6: (5, .061, .596), 7: (6, .045137, .11327674237533544)}),
}


def answer_rows(body):
    """Recognise a complete A–D run after a one-mark label, including bare letters."""
    result = set()
    for i, (page, _, _, text, _) in enumerate(body):
        if text != '(1)':
            continue
        group = body[i+1:i+5]
        if (len(group) == 4 and all(row[0] == page and row[4] > 92 and
                                    re.match(r'^' + key + r'(?:\s|$)', row[3])
                                    for key, row in zip('ABCD', group))):
            result.update(group)
    return result


def reviewed(pid, digest, number, index, parts, marks, regions):
    if pid not in PAPERS or str(number) != '1':
        return regions
    expected, spans = PAPERS[pid]
    if digest != expected:
        raise ValueError(pid + ': changed source for answer rows')
    if index not in spans:
        return regions
    part = {4: '(a)(iv)', 5: '(a)(v)', 6: '(a)(vi)', 7: '(b)'}[index]
    if parts != [part] or marks != 1:
        raise ValueError(pid + ': changed order or marks at ' + part)
    page, top, bottom = spans[index]
    return [{'page': page, 'bbox': [.041997, top, .958003, bottom]}]


def signature(pid, initial):
    if pid not in PAPERS:
        return initial
    return sha256((initial + json.dumps(PAPERS[pid])).encode()).hexdigest()


def replay(sources, write=False):
    from tools.gcsemaths.render import SourceRenderer
    from tools.boards.common.packs import write_json
    for pid, (digest, spans) in PAPERS.items():
        pack = ROOT / 'data/packs' / BANK / (pid + '.json')
        atlas = ROOT / 'data' / (BANK + '-assets') / (pid + '.json')
        paper = json.loads(pack.read_bytes())
        catalogue = json.loads(atlas.read_bytes())
        pdf = sources / (digest + '.pdf')
        if sha256(pdf.read_bytes()).hexdigest() != digest:
            raise ValueError(pid + ': wrong source edition')
        renderer = SourceRenderer(pdf)
        changed = False
        with TemporaryDirectory() as tmp:
            for index in spans:
                q = paper['questions'][index-1]
                pv = q['provenance']
                name = f'Q01_U{index:02}.webp'
                if (q['question_id'] != pid + '_' + name[:-5] or
                        q['content']['question_image_url'] != f'assets/{BANK}/{pid}/{name}'):
                    raise ValueError(pid + ': wrong Business asset')
                regions = reviewed(pid, pv['question_source_sha256'], q['question_number'],
                                   index, pv['original_parts'], q['marks'], pv['source_regions'])
                renderer.render(regions, Path(tmp) / name)
                image = (Path(tmp) / name).read_bytes()
                entry = {'sha256': sha256(image).hexdigest(), 'base64': base64.b64encode(image).decode()}
                if regions != pv['source_regions'] or catalogue['assets'][name] != entry:
                    changed = True
                    pv['source_regions'] = regions
                    catalogue['assets'][name] = entry
        if changed:
            if not write:
                raise ValueError(pid + ': stale choices')
            paper['build_signature'] = signature(pid, paper['build_signature'])
            write_json(pack, paper)
            write_json(atlas, catalogue, compact=True)
        print(pid, 'updated' if changed else 'verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    replay(args.sources, args.write)

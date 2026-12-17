"""Explain partial papers whose missing tasks have no live question record.

Run python -m tools.boards.common.coverage_notes [--write] after importing
legacy packs that bypass write_pack. Source and coverage changes need review.
"""
import argparse
import json
from pathlib import Path

NOTES = json.loads(Path(__file__).with_name('coverage-notes.json').read_bytes())


def apply(paper, questions):
    pid = paper['paper_id']
    if pid not in NOTES or paper.get('coverage_status') != 'partial':
        return
    entry = NOTES[pid]
    active = [q for q in questions if not q.get('historical_only')]
    sources = {p.get('question_source_sha256') or p.get('question_paper_sha256')
               for p in (q['provenance'] for q in active)}
    if (sources != {entry['qp']} or len(active) != entry['units']
            or paper.get('available_marks') != entry['available']):
        raise ValueError(f'{pid}: review the coverage explanation for this edition')
    paper['practice_coverage_note'] = entry['note']


if __name__ == '__main__':
    from tools.boards.common.packs import ROOT, write_json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    write = parser.parse_args().write
    root = ROOT / 'data/packs'
    paths = {Path(p['file']).stem: root / p['file']
             for p in json.loads((root / 'index.json').read_bytes())['packs'] if p.get('enabled', True)}
    changed = 0
    for pid, spec in NOTES.items():
        path = paths[pid]
        pack = json.loads(path.read_bytes())
        paper = next(p for p in pack['papers'] if p['paper_id'] == pid)
        if paper.get('coverage_status') != 'partial':
            raise ValueError(f'{pid}: retire the obsolete explanation')
        before = paper.get('practice_coverage_note')
        apply(paper, pack['questions'])
        if before != spec['note']:
            changed += 1
            if write:
                write_json(path, pack)
    print(f'{len(NOTES)} verified editions, {changed} changes')
    if changed and not write:
        raise SystemExit(1)

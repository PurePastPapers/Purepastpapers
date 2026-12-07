#!/usr/bin/env python3
"""Activate machine-built packs held in data/imports/<slug>/unreviewed-packs for papers whose
live pack has no questions, so every listed paper is in practice mode.

  python3 -m tools.ocralevel.promote_unreviewed ocrbiology ocrphysics [--dry-run]

Units keep their crops and scheme rows; they are marked auto_extracted (like tools/ocralevel)
and join the custom pool. Untagged parts inherit their question's spec points.
"""
import argparse
import json
from pathlib import Path

from tools.boards.common.packs import write_json

ROOT = Path(__file__).resolve().parents[2]


def promote(slug, dry_run=False):
    done = []
    for src in sorted((ROOT / 'data/imports' / slug / 'unreviewed-packs').glob('*.json')):
        live_path = ROOT / 'data/packs' / slug / src.name
        if not live_path.exists():
            continue
        live = json.loads(live_path.read_text())
        if live.get('questions'):
            continue
        pack = json.loads(src.read_text())
        questions = pack['questions']
        by_parent = {}
        for q in questions:
            if q.get('primary_spec_points'):
                by_parent.setdefault(q['parent_question_id'], q['primary_spec_points'][:1])
        untagged = 0
        for q in questions:
            if not q.get('primary_spec_points'):
                inherited = by_parent.get(q['parent_question_id'])
                if inherited:
                    q['primary_spec_points'] = list(inherited)
                    q['provenance']['tag_basis'] = 'inherited_from_question'
                else:
                    untagged += 1
            q['include_in_custom_pool'] = True
            q['provenance']['review_status'] = 'auto_extracted'
            q['provenance']['topic_review_status'] = 'provisional'
        paper = {**live['papers'][0], 'question_ids': [q['question_id'] for q in questions]}
        out = {'pack_id': live.get('pack_id', pack['pack_id']), 'papers': [paper], 'questions': questions}
        if not dry_run:
            write_json(live_path, out)
        done.append((src.stem, len(questions), untagged))
    return done


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('slugs', nargs='+')
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    for slug in args.slugs:
        for pid, n, untagged in promote(slug, args.dry_run):
            print(f'{slug} {pid}: {n} units, {untagged} untagged')


if __name__ == '__main__':
    main()

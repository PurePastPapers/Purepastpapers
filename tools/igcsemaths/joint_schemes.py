#!/usr/bin/env python3
"""Show the whole-question scheme for units whose one printed mark covers several leaves.

Pearson prints one tariff for, e.g., (a)(i) and (a)(ii) together ("(3)" after (ii)). The
candidate keeps that tariff under its last label with joint_labels ['a', 'i', 'ii'], so
refine.py matches only the "(ii)" scheme rows and the unit's part scheme misses (i)'s
marks (IAL P1 June 2024 Q7(a), 4MA1 Venn and graph-drawing parts). For such units the
part scheme is dropped and the whole question's scheme is shown, marked "full_question"
so the page says it includes other parts. Catalogue images no unit references any more
(the dropped part-scheme crops) are removed from the paper's asset catalogue. Re-runnable.

    python3 tools/igcsemaths/joint_schemes.py SLUG CANDIDATES_DIR [--dry-run]
"""
import argparse
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
ROMAN = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii'}


def joint(part):
    labels = part.get('joint_labels') or []
    return sum(1 for label in labels if label in ROMAN) > 1 or (
        len([l for l in labels if l not in ROMAN]) > 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('slug')
    ap.add_argument('candidates', type=pathlib.Path)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    changed = 0
    for path in sorted((ROOT / 'data/packs' / args.slug).glob('*.json')):
        candidate_path = args.candidates / path.name
        if not candidate_path.exists():
            continue
        candidate = {q['number']: q for q in json.loads(candidate_path.read_text())['questions']}
        pack = json.loads(path.read_text())
        dirty = False
        for unit in pack['questions']:
            prov = unit['provenance']
            parts = candidate[str(unit['question_number'])]['parts']
            chosen = [parts[i] for i in prov.get('original_tariff_indices', [])]
            if not any(joint(p) for p in chosen) or not prov.get('part_scheme_regions'):
                continue
            full = (unit.get('context') or {}).get('full_scheme_image_url')
            if not full:
                continue
            print(unit['question_id'], [p.get('joint_labels') for p in chosen])
            unit['content']['mark_scheme_image_url'] = full
            unit['scheme_scope'] = 'full_question'
            prov.pop('part_scheme_regions', None)
            prov['part_scheme_check'] = 'joint_tariff_whole_question'
            changed += 1
            dirty = True
        text = json.dumps(pack, ensure_ascii=False, indent=2) + '\n'
        if dirty and not args.dry_run:
            path.write_text(text)
        if not args.dry_run:
            cat_path = ROOT / 'data' / f'{args.slug}-assets' / path.name
            catalogue = json.loads(cat_path.read_text())
            used = set(re.findall(rf'assets/{args.slug}/{path.stem}/([A-Za-z0-9_]+\.webp)', text))
            gone = [name for name in catalogue['assets'] if name not in used]
            for name in gone:
                del catalogue['assets'][name]
            if gone:
                cat_path.write_text(json.dumps(catalogue, ensure_ascii=False, separators=(',', ':')))
                print('  removed unreferenced', gone)
    print(changed, 'joint-tariff units now show the whole-question scheme' + (' (dry run)' if args.dry_run else ''))


if __name__ == '__main__':
    main()

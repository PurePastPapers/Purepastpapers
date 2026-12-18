"""Print every shadow of the given units (text, figure spec, answer): python3 dump.py UNIT_PREFIX [...]"""
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
prefixes = sys.argv[1:]
for path in sorted(glob.glob(os.path.join(ROOT, 'data/examki/shadows/*.json'))):
    if '.blind-' in os.path.basename(path):
        continue
    for unit in json.load(open(path)):
        for sh in unit.get('shadows') or []:
            if any(sh['shadow_id'].startswith(p) for p in prefixes):
                print(f"\n======== {sh['shadow_id']}  ({sh.get('marks')} marks; variation: {sh.get('variation', '')[:120]})")
                print(sh['question_text'])
                if sh.get('figures'):
                    print('--- FIGURES SPEC:', json.dumps(sh['figures'], ensure_ascii=False))
                print('--- ANSWER:', json.dumps(sh.get('answer'), ensure_ascii=False)[:600])

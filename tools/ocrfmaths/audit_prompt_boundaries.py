"""Check source crops for overlapping scored parts and duplicated context.

Run after the pack builders: python tools/ocrfmaths/audit_prompt_boundaries.py
The one documented exception is a 2023 Q5 matrix bracket sharing four points
vertically with the next label; its rendered context masks that label.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
issues = []
checked = 0
for path in sorted((ROOT / 'data/packs/ocrfmaths').glob('*.json')):
    pack = json.loads(path.read_text())
    units = pack['questions']
    def box(r):
        if 'bbox' in r:
            return r['bbox']
        # 2019 source documents use point rectangles (A4 portrait).
        x0,y0,x1,y1 = r['bbox_points']
        return [x0/595.276,y0/841.89,x1/595.276,y1/841.89]
    def overlap(a, b):
        if a['page'] != b['page']:
            return 0
        ax0, ay0, ax1, ay1 = box(a)
        bx0, by0, bx1, by1 = box(b)
        return max(0, min(ay1, by1)-max(ay0, by0)) if min(ax1,bx1)-max(ax0,bx0) > .1 else 0
    for i, unit in enumerate(units):
        own = unit['provenance']['source_regions']
        for other in units[i+1:]:
            if any(overlap(a,b) > .0005 for a in own for b in other['provenance']['source_regions']):
                issues.append((path.stem,unit['question_id'],other['question_id'],'scored overlap'))
        for context in unit['provenance'].get('context_regions', []):
            for other in units:
                if other is unit:
                    continue
                for source in other['provenance']['source_regions']:
                    width = overlap(context, source)
                    matrix_exception = (path.stem == 'OCR_H645_2023_JUNE_Y435' and
                                        unit['question_number'] == '5' and other['question_number'] == '5' and
                                        width < .008)
                    if width > .003 and not matrix_exception:
                        issues.append((path.stem,unit['question_id'],other['question_id'],'context overlap'))
        checked += 1
if issues:
    for issue in issues:
        print('FAIL', *issue)
    raise SystemExit(1)
print(f'PASS {len(list((ROOT / "data/packs/ocrfmaths").glob("*.json")))} packs; {checked} prompt units')

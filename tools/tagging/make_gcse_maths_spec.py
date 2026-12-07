"""Write a DfE-content GCSE maths spec for a board, mirroring Edexcel 1MA1's leaf set.
Usage: python3 tools/tagging/make_gcse_maths_spec.py OCR_GCSE_MATHS_J560 OCR_J560"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'data/specs'
sid, stem = sys.argv[1:3]
src = json.loads((R / 'EDX_GCSE_MATH_1MA1.json').read_text())
dst_path = R / f'{sid}.json'
dst = json.loads(dst_path.read_text())
def point(p):
    o = p.get('official_reference') or {}
    out = {'id': ren(p['id']), 'code': p['code'], 'title': p['title']}
    if o.get('higher_text'): out['description'] = o['higher_text']
    if o.get('tiers'): out['tiers'] = o['tiers']
    return out
ren = lambda i: i.replace('EDX_GCSE_MATH_', stem + '_')
dst['content_basis'] = 'DfE GCSE mathematics subject content references (N, A, R, G, P, S), shared by all boards'
dst['sections'] = [{**s, 'id': ren(s['id']), 'topics': [{**t, 'id': ren(t['id']), 'points': [point(p) for p in t['points']]} for t in s['topics']]} for s in src['sections']]
dst['point_order'] = [ren(i) for i in src['point_order']]
dst_path.write_text(json.dumps(dst, ensure_ascii=False, indent=2) + '\n')

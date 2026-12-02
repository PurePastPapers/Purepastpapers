"""Check published Y434 assets, tariffs, report targets and dependency integrity."""
import base64
import hashlib
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PID='OCR_H645_2019_JUNE_Y434'
def load(name): return json.loads((ROOT/name).read_text())
pack=load(f'data/packs/ocrfmaths/{PID}.json')
paper=pack['papers'][0]; questions=pack['questions']
audit=load('data/imports/ocrfmaths/structural-audit.json')
source=next(row for row in audit['papers'] if row['paper_id']==PID)
printed={(u['question'],u['part']):u['marks'] for u in source['units']}
actual={(q['question_number'],q['part_label']):q['marks'] for q in questions}
assert source['status']=='anchors_matched_review_required' and actual==printed
assert len(actual)==31 and sum(actual.values())==paper['available_marks']==paper['total_marks']==60
ids={q['question_id'] for q in questions}
assert len(ids)==31 and ids==set(paper['question_ids'])
assets=load(f'data/ocrfmaths-assets/{PID}.json')['assets']
for name,record in assets.items():
    assert hashlib.sha256(base64.b64decode(record['base64'],validate=True)).hexdigest()==record['sha256'],name
refs=set(re.findall(r'assets/ocrfmaths/'+PID+r'/([\w]+\.webp)',json.dumps(pack)))
assert refs==set(assets)
for q in questions:
    assert q['content']['question_image_url'] and q['content']['mark_scheme_image_url']
    assert set(q.get('depends_on_question_ids',[]))<=ids
report=load(f'data/imports/ocrfmaths/reports/{PID}.json')
heads={s['heading'] for s in report['sections']}
assert heads=={'Question 1','Question 3','Question 4','Question 6 exemplars',
               *[f'Question 2({x})' for x in 'abcdef'],
               *[f'Question 5({x})' for x in 'abcdfg'],
               *[f'Question 6({x})' for x in 'ab']}
assert len(report['general']['paras'])==4
spec=load('data/specs/OCR_ALEVEL_FMATH_H645.json')
y=next(s for s in spec['sections'] if s['code']=='Y434')
points={p['code']:p['title'] for t in y['topics'] for p in t['points']}
assert len(points)==21 and 'f(x) when' in points['NU2'] and 'n + 1 data points' in points['Nf2']
print(f'{len(actual)} parts, 60 marks, {len(assets)} checksum-verified images, {len(heads)} report sections; Y434 points checked')

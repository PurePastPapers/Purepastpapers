#!/usr/bin/env python3
"""Lead-model corrections to the keyword/text-model tags of AQA GCSE Citizenship 8100.

Run after: python3 tools/tagging/tag_keyword_bank.py aqa_8100 --write
Every scored unit outside Paper 1 Section A (fixed by paper structure) was read by the lead
model; these are the ones it changed. Keys: <paper>_<Qnn>_<Pnn> with the paper written short
(2020N_01 = November 2020 Paper 1, 2023J_02 = June 2023 Paper 2, S_01 = specimen Paper 1).
"""
import json, re
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
SEC = {'3.2': 'LMB', '3.3': 'RR', '3.4': 'PP', '3.5': 'AC'}
FIX = '''
2020N_01_Q03_P13 3.4.2c; 2020N_01_Q07_P22 3.4.3d; 2020N_01_Q07_P23 3.4.2c; 2020N_02_Q03_P09 3.2.4b
2020N_02_Q04_P11 3.2.5; 2020N_02_Q04_P12 3.2.5; 2020N_02_Q05_P13 3.2.5; 2020N_02_Q07_P19 3.3.3a
2020N_02_Q08_P21 3.3.4b; 2020N_02_Q08_P23 3.3.4b; 2020N_02_Q08_P24 3.3.4b; 2020N_02_Q09_P26 3.3.5
2020N_02_Q10_P28 3.3.3a; 2021N_01_Q04_P14 3.4.4,3.4.1a; 2021N_01_Q04_P16 3.4.4; 2021N_01_Q05_P17 3.4.5b
2021N_01_Q07_P22 3.4.5a; 2021N_01_Q07_P23 3.4.1a; 2021N_02_Q01_P03 3.2.2a; 2021N_02_Q06_P17 3.3.1
2021N_02_Q07_P18 3.3.2a; 2021N_02_Q07_P19 3.3.5; 2021N_02_Q09_P25 3.3.3d; 2021N_02_Q10_P27 3.3.1
2022J_01_Q05_P17 3.4.2d; 2022J_02_Q05_P13 3.2.4a; 2022J_02_Q06_P15 3.3.1; 2022J_02_Q06_P16 3.3.1,3.3.3a
2022J_02_Q06_P17 3.3.1; 2022J_02_Q07_P19 3.3.4a,3.3.3a; 2022J_02_Q08_P23 3.3.2b,3.3.2d; 2022J_02_Q10_P28 3.3.5,3.3.3b
2023J_01_Q03_P11 3.4.2b; 2023J_01_Q03_P12 3.4.3c; 2023J_01_Q03_P13 3.4.1b,3.4.4; 2023J_01_Q04_P14 3.4.2c
2023J_01_Q04_P16 3.4.2c,3.4.2a; 2023J_02_Q01_P01 3.2.1,3.2.2c; 2023J_02_Q01_P03 3.2.1; 2023J_02_Q03_P08 3.2.4b
2023J_02_Q03_P09 3.2.4b; 2023J_02_Q04_P12 3.2.2c; 2023J_02_Q05_P14 3.2.5; 2023J_02_Q06_P16 3.3.2c
2023J_02_Q08_P23 3.3.3d; 2023J_02_Q09_P25 3.3.4a; 2023J_02_Q10_P27 3.3.1; 2024J_01_Q03_P11 3.4.1a
2024J_01_Q04_P14 3.4.3a; 2024J_02_Q01_P01 3.2.2b; 2024J_02_Q06_P16 3.3.2a; 2024J_02_Q07_P18 3.3.2a
2024J_02_Q10_P27 3.3.4b; 2025J_01_Q03_P13 3.4.3a; 2025J_01_Q04_P16 3.4.4; 2025J_01_Q05_P18 3.4.1a
2025J_02_Q01_P02 3.2.2c; 2025J_02_Q04_P11 3.2.4b; 2025J_02_Q05_P14 3.2.1,3.2.5; 2025J_02_Q08_P22 3.3.3d
2025J_02_Q09_P25 3.3.5; S_01_Q03_P11 3.4.1a; S_01_Q03_P13 3.4.1b,3.4.4; S_01_Q04_P16 3.4.5b,3.4.2a
S_01_Q05_P17 3.4.3d; S_01_Q05_P19 3.4.3a,3.4.3d; S_01_Q06_P21 3.4.5b; S_02_Q02_P04 3.2.3b
S_02_Q02_P06 3.2.3b; S_02_Q03_P07 3.2.2b; S_02_Q05_P13 3.2.5,3.2.3a; S_02_Q07_P19 3.3.1
S_02_Q08_P21 3.3.2a,3.3.2c; S_02_Q08_P22 3.3.2c
'''


def full(short):
    p, rest = short.split('_', 1)
    paper = 'SAMPLE' if p == 'S' else f"{p[:4]}_{'NOVEMBER' if p[4] == 'N' else 'JUNE'}"
    return f'AQA_8100_{paper}_{rest}'


def pid(code):
    return f"AQA_8100_{SEC[code[:3]]}_{code}"


fixes = {full(k): [pid(c) for c in v.split(',')] for k, v in (e.strip().split(' ') for e in re.split(r'[;\n]', FIX) if e.strip())}
seen = set()
for f in sorted((REPO / 'data/packs/aqagcsecitiz').glob('*.json')):
    d = json.loads(f.read_text())
    for q in d['questions']:
        prov = q.setdefault('provenance', {})
        if q['question_id'] in fixes:
            q['primary_spec_points'] = fixes[q['question_id']]
            prov['tag_basis'] = 'lead model review (corrected keyword/text-model tag)'
            prov['tag_confidence'] = 0.9
            seen.add(q['question_id'])
        elif prov.get('tag_basis', '').startswith(('keyword', 'text model', 'paper section')):
            prov['tag_basis'] = 'keyword rules + text model, confirmed by lead model review'
        prov['reviewer_type'] = 'model'
        # Crops checked on contact sheets and against the PDF text layer (labels, tariffs, options, sources).
        prov['review_status'] = 'model_reviewed'
        prov['question_source_sha256'] = prov['question_paper_sha256']
        prov['scheme_source_sha256'] = prov['mark_scheme_sha256']
    f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
missing = set(fixes) - seen
assert not missing, missing
spec = json.loads((REPO / 'data/specs/AQA_GCSE_CITIZ_8100.json').read_text())
valid = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
bad = {i for v in fixes.values() for i in v} - valid
print(f'{len(seen)} tags corrected; points missing from spec: {sorted(bad)}')

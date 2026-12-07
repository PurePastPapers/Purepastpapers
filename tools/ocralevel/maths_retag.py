#!/usr/bin/env python3
"""Reviewed topic tags for OCR A-level Maths A (H240) and MEI (H640) (7 Dec 2026 QA).

Keyword tagging put many units under P1 Proof ("show detailed reasoning", "f-1 exists") and
S1 Statistical sampling ("random variable", "population mean", the large data set). Every unit
whose primary tag was P1 or S1 on main after #327 was read (question text from
tools/tagging/ocr_cache, the crop where the text was too short) and given the topic it assesses.
P1 is kept only where the question asks for a proof, counterexample or disproof; S1 only for
sampling methods, samples versus populations and sampling bias. Large data set interpretation is
S2. Trigonometric identities to prove are P5.

The table maps question ids (or a question prefix ending in '_', covering every part) to topic
codes. Only units whose current primary tag differs are changed; the new primary is removed from
the crossover list. Re-running is harmless.

    python3 -m tools.ocralevel.maths_retag [--dry-run]
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANKS = {'ocrmatha': 'H240', 'ocrmei': 'H640'}
BASIS = 'reviewed 7 Dec 2026 from the question text and crop (model review, not teacher review)'

TAGS = {
    # H240 Maths A
    'OCR_H240_2019_JUNE_01_Q03_': 'P2', 'OCR_H240_2019_JUNE_01_Q04_': 'P4', 'OCR_H240_2019_JUNE_01_Q05_a': 'P7',
    'OCR_H240_2019_JUNE_02_Q09_a_iii': 'S4', 'OCR_H240_2019_JUNE_02_Q10_W': 'S5',
    'OCR_H240_2019_JUNE_02_Q11_a': 'S2', 'OCR_H240_2019_JUNE_02_Q11_b_i': 'S5', 'OCR_H240_2019_JUNE_02_Q11_b_ii': 'S2',
    'OCR_H240_2019_JUNE_02_Q11_c': 'S2', 'OCR_H240_2019_JUNE_02_Q11_d': 'S2',
    'OCR_H240_2019_JUNE_02_Q12_a': 'S4', 'OCR_H240_2019_JUNE_02_Q13_W': 'S4',
    'OCR_H240_2020_NOVEMBER_01_Q02_': 'P2', 'OCR_H240_2020_NOVEMBER_01_Q07_': 'P4', 'OCR_H240_2020_NOVEMBER_01_Q09_': 'P2',
    'OCR_H240_2020_NOVEMBER_01_Q12_W': 'P8',
    'OCR_H240_2020_NOVEMBER_02_Q05_a': 'P2', 'OCR_H240_2020_NOVEMBER_02_Q11_c': 'S4', 'OCR_H240_2020_NOVEMBER_02_Q14_': 'S2',
    'OCR_H240_2020_NOVEMBER_02_Q15_a': 'S4', 'OCR_H240_2020_NOVEMBER_03_Q06_': 'P7',
    'OCR_H240_2021_NOVEMBER_01_Q02_': 'P2', 'OCR_H240_2021_NOVEMBER_01_Q05_': 'P2',
    'OCR_H240_2021_NOVEMBER_02_Q08_a': 'P2', 'OCR_H240_2021_NOVEMBER_02_Q13_': 'S2', 'OCR_H240_2021_NOVEMBER_02_Q14_a': 'S4',
    'OCR_H240_2021_NOVEMBER_03_Q02_b': 'P4', 'OCR_H240_2021_NOVEMBER_03_Q04_a': 'P2',
    'OCR_H240_2022_JUNE_01_Q03_b': 'P2', 'OCR_H240_2022_JUNE_01_Q04_a': 'P2', 'OCR_H240_2022_JUNE_01_Q05_a_i': 'P2',
    'OCR_H240_2022_JUNE_02_Q07_b': 'S3', 'OCR_H240_2022_JUNE_02_Q09_': 'S4', 'OCR_H240_2022_JUNE_02_Q10_': 'S2',
    'OCR_H240_2022_JUNE_03_Q13_e': 'M2',
    'OCR_H240_2023_JUNE_01_Q02_': 'P2', 'OCR_H240_2023_JUNE_01_Q05_': 'P2',
    'OCR_H240_2023_JUNE_02_Q10_W': 'S5', 'OCR_H240_2023_JUNE_02_Q11_': 'S4', 'OCR_H240_2023_JUNE_02_Q13_': 'S2',
    'OCR_H240_2024_JUNE_01_Q08_a': 'P2', 'OCR_H240_2024_JUNE_02_Q08_': 'S4', 'OCR_H240_2024_JUNE_02_Q11_': 'S2',
    'OCR_H240_2025_JUNE_02_Q02_a': 'P2', 'OCR_H240_2025_JUNE_02_Q04_': 'P5', 'OCR_H240_2025_JUNE_02_Q06_a_i': 'P7',
    'OCR_H240_2025_JUNE_02_Q10_a': 'S4', 'OCR_H240_2025_JUNE_02_Q12_': 'S3', 'OCR_H240_2025_JUNE_02_Q13_': 'S2',
    'OCR_H240_2025_JUNE_02_Q14_a': 'S3',
    # spot check of 40 random units under other topics
    'OCR_H240_2019_JUNE_01_Q10_b': 'P9', 'OCR_H240_2025_JUNE_03_Q12_a': 'M3', 'OCR_H240_2022_JUNE_03_Q02_a': 'P2',
    'OCR_H240_2021_NOVEMBER_01_Q05_b_iii': 'P7', 'OCR_H240_2023_JUNE_02_Q09_d': 'S1',
    # H640 MEI
    'OCR_H640_2019_JUNE_02_Q02_': 'P8', 'OCR_H640_2019_JUNE_02_Q13_e': 'P4',
    'OCR_H640_2019_JUNE_03_Q04_W': 'P2', 'OCR_H640_2019_JUNE_03_Q12_W': 'P3',
    'OCR_H640_2020_NOVEMBER_01_Q02_W': 'P2', 'OCR_H640_2020_NOVEMBER_02_Q07_': 'S3',
    'OCR_H640_2020_NOVEMBER_02_Q08_b': 'S2', 'OCR_H640_2020_NOVEMBER_02_Q08_e': 'S4', 'OCR_H640_2020_NOVEMBER_02_Q08_f': 'S4',
    'OCR_H640_2020_NOVEMBER_03_Q02_W': 'P2', 'OCR_H640_2020_NOVEMBER_03_Q07_a': 'P2', 'OCR_H640_2020_NOVEMBER_03_Q08_a_i': 'P7',
    'OCR_H640_2021_NOVEMBER_02_Q03_W': 'P2', 'OCR_H640_2021_NOVEMBER_02_Q10_b': 'S2', 'OCR_H640_2021_NOVEMBER_02_Q10_c': 'S2',
    'OCR_H640_2021_NOVEMBER_02_Q10_d': 'S2', 'OCR_H640_2021_NOVEMBER_02_Q10_e': 'S2', 'OCR_H640_2021_NOVEMBER_02_Q10_f': 'S2',
    'OCR_H640_2021_NOVEMBER_02_Q12_a': 'S2', 'OCR_H640_2021_NOVEMBER_02_Q15_a': 'P4',
    'OCR_H640_2021_NOVEMBER_03_Q01_a': 'P2', 'OCR_H640_2021_NOVEMBER_03_Q02_W': 'P5', 'OCR_H640_2021_NOVEMBER_03_Q03_a': 'P3',
    'OCR_H640_2021_NOVEMBER_03_Q04_a': 'P7', 'OCR_H640_2021_NOVEMBER_03_Q05_a_': 'P6', 'OCR_H640_2021_NOVEMBER_03_Q06_W': 'P2',
    'OCR_H640_2021_NOVEMBER_03_Q07_W': 'P8', 'OCR_H640_2021_NOVEMBER_03_Q09_a': 'P8',
    'OCR_H640_2022_JUNE_01_Q04_W': 'P4', 'OCR_H640_2022_JUNE_02_Q13_a': 'S5', 'OCR_H640_2022_JUNE_02_Q14_': 'P8',
    'OCR_H640_2022_JUNE_03_Q08_a': 'P2', 'OCR_H640_2022_JUNE_03_Q08_b': 'P2',
    'OCR_H640_2023_JUNE_01_Q03_W': 'P8', 'OCR_H640_2023_JUNE_02_Q05_W': 'P10', 'OCR_H640_2023_JUNE_02_Q16_d': 'S3',
    'OCR_H640_2023_JUNE_02_Q18_b': 'S2', 'OCR_H640_2023_JUNE_02_Q18_d': 'S4', 'OCR_H640_2023_JUNE_02_Q18_e': 'S4',
    'OCR_H640_2023_JUNE_02_Q18_f': 'S4',
    'OCR_H640_2023_JUNE_03_Q03_W': 'P2', 'OCR_H640_2023_JUNE_03_Q06_b_i': 'P10', 'OCR_H640_2023_JUNE_03_Q11_a': 'P4',
    'OCR_H640_2023_JUNE_03_Q15_W': 'P4',
    'OCR_H640_2024_JUNE_02_Q01_W': 'P3', 'OCR_H640_2024_JUNE_02_Q03_b': 'S2', 'OCR_H640_2024_JUNE_02_Q05_': 'S3',
    'OCR_H640_2024_JUNE_02_Q11_a': 'S2', 'OCR_H640_2024_JUNE_02_Q11_b': 'S2', 'OCR_H640_2024_JUNE_02_Q11_c': 'S5',
    'OCR_H640_2024_JUNE_02_Q14_a': 'S2', 'OCR_H640_2024_JUNE_02_Q15_c': 'S4',
    'OCR_H640_2024_JUNE_03_Q04_W': 'P2', 'OCR_H640_2024_JUNE_03_Q07_W': 'P5', 'OCR_H640_2024_JUNE_03_Q16_W': 'P2',
    'OCR_H640_2025_JUNE_02_Q11_a': 'S2', 'OCR_H640_2025_JUNE_02_Q14_b_i': 'P7', 'OCR_H640_2025_JUNE_02_Q15_b': 'S2',
}


def code_for(qid):
    if qid in TAGS:
        return TAGS[qid]
    hits = [k for k in TAGS if k.endswith('_') and qid.startswith(k)]
    return TAGS[max(hits, key=len)] if hits else None


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    changed = 0
    for slug, spec in BANKS.items():
        valid = {t['id'] for s in json.loads((ROOT / f'data/specs/OCR_ALEVEL_MATH_{spec}.json').read_text())['sections']
                 for t in s['topics']}
        for path in sorted((ROOT / 'data/packs' / slug).glob('*.json')):
            raw = path.read_text()
            pack = json.loads(raw)
            dirty = False
            for q in pack['questions']:
                code = code_for(q['question_id'])
                if not code:
                    continue
                new = f'OCR_{spec}_T{code}'
                assert new in valid, new
                if (q.get('primary_spec_points') or [None])[0] == new:
                    continue
                q['primary_spec_points'] = [new]
                q['crossover_spec_points'] = [c for c in q.get('crossover_spec_points', []) if c != new]
                prov = q.setdefault('provenance', {})
                prov['tag_review'] = 'model_reviewed'
                prov['tag_basis'] = BASIS
                prov.pop('tag_confidence', None)
                dirty = True
                changed += 1
                print(q['question_id'], '->', new)
            if dirty and not args.dry_run:
                indent = 1 if raw.startswith('{\n "') else (2 if raw.startswith('{\n  ') else None)
                path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + ('\n' if raw.endswith('\n') else ''))
    print('changed', changed)


if __name__ == '__main__':
    sys.exit(main())

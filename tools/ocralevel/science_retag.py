#!/usr/bin/env python3
"""Reviewed topic tags for OCR A-level Biology B (H422) (7 Dec 2026 QA).

- CRISPR, Cas9, restriction endonuclease, RNA interference and gene-silencing questions move from
  2.1.4 Nucleic acids (and others) to 5.1.3 Gene technologies.
- Every unit tagged 1.1 Practical skills was read. Planning, variables, apparatus, uncertainty,
  statistics, graphs, data analysis and evaluation stay under 1.1. Content questions move to the
  topic they assess. Two lipid and polysaccharide multiple-choice items stay under 1.1 because the
  topic-level tree here does not show which H422 topic holds carbohydrates and lipids; they are
  reported rather than guessed.

Only units whose current primary tag differs are changed; the new primary is removed from the
crossover list. Model review, not teacher review. Re-running is harmless.

    python3 -m tools.ocralevel.science_retag [--dry-run]
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLUG, SPEC, PREFIX = 'ocrbiob', 'OCR_ALEVEL_BIO_H422', 'OCR_H422_'
BASIS = 'reviewed 7 Dec 2026 from the question text (model review, not teacher review)'

TAGS = {
    # gene technologies
    'OCR_H422_2019_JUNE_01_Q35_a': 'T5_1_3', 'OCR_H422_2019_JUNE_01_Q35_b_i': 'T5_1_3',
    'OCR_H422_2019_JUNE_01_Q35_b_ii': 'T5_1_3', 'OCR_H422_2019_JUNE_01_Q35_c': 'T5_1_3',
    'OCR_H422_2018_JUNE_03_Q01_c_i': 'T5_1_3', 'OCR_H422_2018_JUNE_03_Q01_c_ii': 'T5_1_3',
    'OCR_H422_2018_JUNE_03_Q01_c_iii': 'T5_1_3', 'OCR_H422_2023_JUNE_01_Q23_W': 'T5_1_3',
    'OCR_H422_2024_JUNE_01_Q35_b': 'T5_1_3', 'OCR_H422_2024_JUNE_03_Q02_e': 'T5_1_3',
    # content questions that were under 1.1 Practical skills
    'OCR_H422_2017_JUNE_01_Q02_W': 'T3_1_2', 'OCR_H422_2019_JUNE_01_Q17_W': 'T3_1_2',
    'OCR_H422_2017_JUNE_02_Q01_a_ii': 'T4_3_1',
    'OCR_H422_2018_JUNE_01_Q26_W': 'T4_4_1', 'OCR_H422_2023_JUNE_01_Q33_a_i': 'T4_4_1',
    'OCR_H422_2023_JUNE_01_Q33_a_ii': 'T4_4_1', 'OCR_H422_2023_JUNE_01_Q33_a_iii': 'T4_4_1',
    'OCR_H422_2018_JUNE_01_Q37_c': 'T2_2_3',
    'OCR_H422_2019_JUNE_01_Q01_W': 'T2_1_1', 'OCR_H422_2019_JUNE_01_Q02_W': 'T2_1_1',
    'OCR_H422_2019_JUNE_01_Q09_W': 'T2_2_4', 'OCR_H422_2019_JUNE_01_Q32_a_ii': 'T2_2_4',
    'OCR_H422_2020_NOVEMBER_01_Q35_a': 'T2_2_4', 'OCR_H422_2020_NOVEMBER_01_Q35_b_i': 'T2_2_4',
    'OCR_H422_2020_NOVEMBER_01_Q35_b_ii': 'T2_2_4', 'OCR_H422_2020_NOVEMBER_01_Q35_b_iii': 'T2_2_4',
    'OCR_H422_2020_NOVEMBER_01_Q35_b_iv': 'T2_2_4',
    'OCR_H422_2019_JUNE_01_Q10_W': 'T4_3_1', 'OCR_H422_2021_NOVEMBER_01_Q23_W': 'T4_3_1',
    'OCR_H422_2023_JUNE_01_Q31_b': 'T4_3_1', 'OCR_H422_2023_JUNE_01_Q31_c_i': 'T4_3_1',
    'OCR_H422_2023_JUNE_01_Q31_c_ii': 'T4_3_1',
    'OCR_H422_2019_JUNE_02_Q06_b': 'T5_1_2', 'OCR_H422_2022_JUNE_01_Q14_W': 'T5_1_2',
    'OCR_H422_2019_JUNE_03_Q04_a_ii': 'T3_1_1', 'OCR_H422_2020_NOVEMBER_01_Q36_c': 'T3_1_1',
    'OCR_H422_2019_JUNE_03_Q04_d_i': 'T3_1_3', 'OCR_H422_2023_JUNE_01_Q11_W': 'T3_1_3',
    'OCR_H422_2019_JUNE_03_Q04_d_ii': 'T2_1_1', 'OCR_H422_2020_NOVEMBER_01_Q07_W': 'T2_1_1',
    'OCR_H422_2020_NOVEMBER_01_Q24_W': 'T5_3_1',
    'OCR_H422_2020_NOVEMBER_01_Q32_a': 'T5_1_1',
    'OCR_H422_2022_JUNE_01_Q04_W': 'T4_3_2',
    'OCR_H422_2024_JUNE_01_Q28_W': 'T3_2_2',
    'OCR_H422_2024_JUNE_02_Q04_b': 'T3_3_1',
    'OCR_H422_2025_JUNE_01_Q17_W': 'T4_1_2',
}


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    valid = {t['id'] for s in json.loads((ROOT / f'data/specs/{SPEC}.json').read_text())['sections'] for t in s['topics']}
    seen, changed = set(), 0
    for path in sorted((ROOT / 'data/packs' / SLUG).glob('*.json')):
        raw = path.read_text()
        pack = json.loads(raw)
        dirty = False
        for q in pack['questions']:
            code = TAGS.get(q['question_id'])
            if not code:
                continue
            seen.add(q['question_id'])
            new = PREFIX + code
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
        if dirty and not args.dry_run:
            indent = 1 if raw.startswith('{\n "') else (2 if raw.startswith('{\n  ') else None)
            path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + ('\n' if raw.endswith('\n') else ''))
    missing = set(TAGS) - seen
    assert not missing, sorted(missing)
    print('changed', changed)


if __name__ == '__main__':
    sys.exit(main())

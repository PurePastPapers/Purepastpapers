#!/usr/bin/env python3
"""Compile a reviewer's line sheet into the JSON review consumed by build.py.

Usage: reviews.py RESEARCH_DIR [GLOB]   (sheets in RESEARCH_DIR/review-src/<PAPER_ID>.txt)

One line per imported unit (lines starting with # are comments):

    label | codes [; related codes] | e/m/h | summary | difficulty basis ('-' = from the task type)

Codes are the official J411 section codes of data/specs/OCR_GCSE_HIST_J411.json within the
booklet's studies (1.x Crime and Punishment, 2.x Norman Conquest, 3.x History Around Us,
4.x Viking Expansion, 5.x Living under Nazi Rule). Units whose interpretation or source was
removed for copyright are not reviewed.
"""
import json
import re
import sys
from pathlib import Path

DIFF = {'e': 'easy', 'm': 'medium', 'h': 'hard'}
STUDIES = {'14': 'CRIME NORMAN', '21': 'HAU', '33': 'VIKING NAZI', '41': 'NORMAN', '52': 'CRIME', '61': 'HAU', '71': 'VIKING', '83': 'NAZI'}


def leaves(spec, component):
    allowed = STUDIES[component].split()
    return {p['code']: p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']
            if any(t['id'].endswith('_' + a) for a in allowed)}


def basis(q):
    t, marks = q['text'], q['tariff']
    if marks == 1:
        return '1 mark: recall of one characteristic feature (AO1)'
    if 'Identify and explain' in t:
        return '3 marks: identify and explain one way an interpretation creates an impression (AO4)'
    if 'further research' in t:
        return '5 marks: choose a line of enquiry and explain how it would deepen understanding (AO4)'
    if 'clear and organised summary' in t:
        return '9 marks: organised summary using second-order concepts (AO1, AO2)'
    if re.search(r'What can (extract )?Source', t):
        return '7 marks: inference from one source with own knowledge (AO1, AO3)'
    if 'How useful' in t:
        return '15 marks: evaluate the usefulness of two sources and an interpretation (AO1, AO3, AO4)'
    if 'How far do they differ' in t:
        return '12 marks: compare two interpretations and explain the differences (AO1, AO4)'
    if 'physical features of the site' in t:
        return f'{marks} marks: extended site analysis using physical remains and context (AO1, AO2, AO3)' + (
            f' + {q["spag_marks"]} SPaG' if q['spag_marks'] else '')
    if marks == 10:
        return '10 marks: causal or consequential explanation (AO1, AO2)'
    if marks >= 18:
        return f'{marks} marks: sustained "how far do you agree" judgement (AO1, AO2' + (', AO4' if marks == 20 else '') + ')' + (
            f' + {q["spag_marks"]} SPaG' if q['spag_marks'] else '')
    return f'{marks} marks'


def compile_sheet(sheet, candidate, codes):
    by_label = {q['label']: q for q in candidate['questions']}
    out = {}
    for n, raw in enumerate(sheet.read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        cells = [c.strip() for c in line.split('|')]
        if len(cells) != 5:
            raise ValueError(f'{sheet.name}:{n}: expected 5 fields, got {len(cells)}')
        label, tags, diff, summary, why = cells
        if label not in by_label:
            raise ValueError(f'{sheet.name}:{n}: no unit {label}')
        main, _, rel = tags.partition(';')
        primary = [c.strip() for c in main.split(',') if c.strip()]
        related = [c.strip() for c in rel.split(',') if c.strip()]
        if not primary or any(c not in codes for c in primary + related):
            raise ValueError(f'{sheet.name}:{n}: unknown or missing codes {primary + related} (allowed {sorted(codes)})')
        if label in out:
            raise ValueError(f'{sheet.name}:{n}: {label} reviewed twice')
        out[label] = {'label': label, 'codes': primary, 'related': [c for c in related if c not in primary],
                      'spec_ids': [codes[c] for c in primary], 'related_spec_ids': [codes[c] for c in related if c not in primary],
                      'difficulty': DIFF[diff], 'summary': summary,
                      'difficulty_basis': basis(by_label[label]) if why == '-' else why, 'review_status': 'model_reviewed'}
    publishable = [q['label'] for q in candidate['questions'] if not q.get('copyright_removed_content')]
    if set(out) != set(publishable):
        raise ValueError(f'{sheet.name}: reviewed {sorted(out)} but publishable units are {publishable}')
    return [out[q] for q in publishable]


def main():
    research = Path(sys.argv[1])
    repo = Path(__file__).resolve().parents[2]
    spec = json.loads((repo / 'data/specs/OCR_GCSE_HIST_J411.json').read_text())
    for sheet in sorted((research / 'review-src').glob(sys.argv[2] if len(sys.argv) > 2 else '*.txt')):
        pid = sheet.stem
        candidate = json.loads((research / 'candidates' / f'{pid}.json').read_text())
        review = {'paper_id': pid, 'reviewer_type': 'model', 'review_status': 'model_reviewed',
                  'source_sha256': candidate['source_sha256'],
                  'tagging_basis': 'OCR J411 specification Version 2.0 (June 2026), section level, route studies only',
                  'questions': compile_sheet(sheet, candidate, leaves(spec, pid.rsplit('_', 1)[1]))}
        target = research / 'reviews' / f'{pid}.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(review, ensure_ascii=False, indent=1) + '\n')
        print(pid, len(review['questions']), 'units reviewed')


if __name__ == '__main__':
    main()

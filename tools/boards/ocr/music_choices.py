#!/usr/bin/env python3
"""OCR A-level Music H543/05 Section C: candidates answer two of the eight essays (from two different
Areas of Study). Writes one choice group of the eight essays with choice_choose [2], so the paper
reconciles to 120 (70 compulsory + 2 x 25). The "different Areas of Study" rule is shown in the printed
rubric; the sitter does not enforce it.

Usage: python3 -m tools.boards.ocr.music_choices   (run after gcse_written_bank.py and gcse_choices.py)
"""
import json

from tools.boards.common.packs import ROOT, write_json

for path in sorted((ROOT / 'data/packs/ocralmusic').glob('*.json')):
    pack = json.loads(path.read_text())
    paper = pack['papers'][0]
    essays = [q['question_id'] for q in pack['questions'] if q.get('section') == 'Section C']
    if len(essays) != 8 or any(q['marks'] != 25 for q in pack['questions'] if q['question_id'] in essays):
        raise SystemExit(f"{paper['paper_id']}: expected eight 25-mark Section C essays")
    compulsory = sum(q['marks'] for q in pack['questions'] if q['question_id'] not in essays)
    assert compulsory + 50 == paper['total_marks'], paper['paper_id']
    paper.pop('coverage_status', None)
    paper['choice_groups'] = [essays]
    paper['choice_choose'] = [2]
    write_json(path, pack)
    print(f"  {paper['paper_id']}: Section C choose 2 of 8")

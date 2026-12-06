#!/usr/bin/env python3
"""Register built OCR A-level banks: subjects.json, pack index and catalogue-only papers.

  python3 -m tools.ocralevel.register tools/ocralevel/<slug>.json [...]
Idempotent: re-running replaces this tool's own entries.
"""
import json
import sys
from pathlib import Path

from tools.boards.common.packs import write_json

ROOT = Path(__file__).resolve().parents[2]


def subject_record(config):
    q = config['qualification_code']
    return {'subject_id': config['subject_id'], 'level': 'A-Level', 'subject': config['subject'], 'board': 'OCR',
            'spec_code': q, 'spec_notes': config['spec_notes'], 'subject_category': config.get('category', 'STEM'),
            'sp_prefix': config['sp_prefix'], 'id_stem': f'OCR_{q}', 'official_url': config['assessment_url'],
            'category_group': config.get('category_group', 'stem'), 'practice_modes': ['timed_test', 'individual'],
            'grade_scheme': 'alevel', 'has_written_exam': True, 'extra_hard': False, 'has_catalogue': True,
            'qualifications': [{'code': q, 'label': 'A-Level'}], 'content_year_source': 'introduced_year',
            'catalogue_note': 'Official OCR question papers, mark schemes and examiner reports. Practice questions are '
                              'cropped from the official papers with their mark-scheme rows.'}


def catalogue_paper(config, paper):
    docs, q = paper['documents'], config['qualification_code']
    return {'subject_id': config['subject_id'], 'subject': config['subject'], 'board': 'OCR', 'level': 'A-Level',
            'spec_code': q, 'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper', 'is_sample': False,
            'is_official_sample': False, 'is_as': False, 'qualification_code': q, 'paper_code': paper['component'],
            'official_paper_code': f"{q}/{paper['component']}", 'tier': None,
            'title': f"{paper['series']} {paper['year']} · A-Level {q}/{paper['component']} {paper['component_title']}",
            'total_marks': paper['max_marks'], 'duration_minutes': paper['duration_minutes'], 'year': paper['year'],
            'series': paper['series'], 'resources_only': True, 'catalogue_verified': True, 'question_ids': [],
            **({'full_paper_pdf_url': docs['question_paper']['url'], 'official_source_url': docs['question_paper']['url']}
               if docs.get('question_paper') else {'official_source_url': config['assessment_url']}),
            **({'full_mark_scheme_pdf_url': docs['mark_scheme']['url']} if docs.get('mark_scheme') else {}),
            **({'examiner_report_url': docs['examiner_report']['url']} if docs.get('examiner_report') else {}),
            **({'insert_url': docs['insert']['url']} if docs.get('insert') else {})}


def main(paths):
    subjects_path, index_path = ROOT / 'data/subjects.json', ROOT / 'data/packs/index.json'
    subjects, index = json.loads(subjects_path.read_text()), json.loads(index_path.read_text())
    for path in paths:
        config = json.loads(Path(path).read_text())
        sid, slug = config['subject_id'], config['slug']
        record = subject_record(config)
        positions = [i for i, s in enumerate(subjects) if s['subject_id'] == sid]
        if positions:
            subjects[positions[0]] = record
        else:
            subjects.append(record)
        data = ROOT / 'data/imports' / slug
        status = {s['paper_id']: s for s in json.loads((data / 'build-status.json').read_text())['papers']}
        papers = json.loads((data / 'inventory.json').read_text())['papers']
        built = sorted(pid for pid, s in status.items() if s['status'] == 'built')
        index['packs'] = [e for e in index['packs'] if not e['file'].startswith(slug + '/')]
        index['packs'] += [{'file': f'{slug}/{pid}.json', 'subject_id': sid} for pid in built]
        catalogue = [catalogue_paper(config, p) for p in papers if not p['is_sample'] and p['paper_id'] not in built
                     and p['documents'].get('question_paper')]
        write_json(ROOT / 'data/papers' / f'{sid}.json', catalogue)
        write_json(ROOT / 'data/questions' / f'{sid}.json', [])
        print(sid, len(built), 'packs,', len(catalogue), 'catalogue-only papers')
    write_json(subjects_path, subjects)
    write_json(index_path, index)


if __name__ == '__main__':
    main(sys.argv[1:])

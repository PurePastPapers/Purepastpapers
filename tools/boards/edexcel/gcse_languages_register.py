#!/usr/bin/env python3
"""Register the Edexcel GCSE language subjects built by gcse_languages.py (idempotent)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/boards/common'))
sys.path.insert(0, str(Path(__file__).parent))
from packs import write_json  # noqa: E402
from gcse_languages import HOST, SKILLS, SPECS  # noqa: E402

# (2024 spec?, skill) -> tier -> (marks, minutes excluding preparation/reading time)
STANDARD = {
    (False, 'Listening'): {'F': (50, 35), 'H': (50, 45)}, (False, 'Speaking'): {'F': (70, 9), 'H': (70, 12)},
    (False, 'Reading'): {'F': (50, 45), 'H': (50, 60)}, (False, 'Writing'): {'F': (60, 70), 'H': (60, 80)},
    (True, 'Listening'): {'F': (50, 35), 'H': (50, 45)}, (True, 'Speaking'): {'F': (50, 9), 'H': (50, 12)},
    (True, 'Reading'): {'F': (50, 45), 'H': (50, 60)}, (True, 'Writing'): {'F': (50, 70), 'H': (50, 80)},
}

POINTS = [('LISTEN', 'Listening and understanding'), ('READ', 'Reading and understanding'),
          ('TRANS_EN', 'Translation into English'), ('WRITE', 'Writing'), ('TRANS_TL', 'Translation into {lang}')]


def main():
    subjects_path = ROOT / 'data/subjects.json'
    subjects = json.loads(subjects_path.read_text())
    ids = {s['subject_id'] for s in subjects}
    for code, spec in SPECS.items():
        sid, lang = spec['sid'], spec['lang']
        papers_path = ROOT / 'data/papers' / f'{sid}.json'
        papers = json.loads(papers_path.read_text())
        skills = SKILLS[spec['v2024']]
        for row in papers:  # Pearson's published tariffs and timings when the PDF could not supply them
            skill, tier = skills[int(row['paper_code'][0])], row['paper_code'][1]
            marks, minutes = STANDARD[(spec['v2024'], skill)][tier]
            row['total_marks'] = row.get('total_marks') or marks
            row['duration_minutes'] = row.get('duration_minutes') or minutes
        write_json(papers_path, papers)
        first = 'first exams June 2026' if spec['v2024'] else 'first exams June 2018'
        listening = 'Paper 2' if spec['v2024'] else 'Paper 1'
        speaking = 'Paper 1' if spec['v2024'] else 'Paper 2'
        series = 'sample assessment materials' if spec['v2024'] else 'past papers'
        entry = {
            'subject_id': sid, 'level': 'GCSE', 'subject': lang, 'board': 'Edexcel', 'spec_code': code,
            'spec_notes': f'Listening, Speaking, Reading and Writing ({"2024" if spec["v2024"] else "2017"} specification, {first})',
            'subject_category': 'Languages', 'category_group': 'languages', 'sp_prefix': f'EDX_{code}',
            'id_stem': f'EDX_{code}',
            'official_url': f'{HOST}/en/qualifications/edexcel-gcses/{spec["page"]}.coursematerials.html'
                            '#filterQuery=category:Pearson-UK:Category%2FExam-materials',
            'practice_modes': ['picker'], 'grade_scheme': 'gcse', 'has_written_exam': True, 'extra_hard': False,
            'has_catalogue': True, 'tiers': ['Foundation', 'Higher'],
            'catalogue_note': f'Official Pearson {series}. Listening ({listening}) questions play the official recording. '
                              f'Speaking ({speaking}) is for partner or teacher practice.',
        }
        if sid in ids:
            subjects = [entry if s['subject_id'] == sid else s for s in subjects]
        else:
            subjects.append(entry)
        topics = []
        for tier, tname in (('F', 'Foundation'), ('H', 'Higher')):
            topics.append({'id': f'EDX_{code}_{tier}', 'code': tier, 'title': f'{tname} tier', 'kind': 'topic',
                           'points': [{'id': f'EDX_{code}_{p}_{tier}', 'code': f'{p}_{tier}',
                                       'title': f'{t.format(lang=lang)} ({tname})'} for p, t in POINTS]})
        spec_doc = {'subject_id': sid, 'title': f'Edexcel GCSE {lang} ({code})', 'source_url': entry['official_url'],
                    'sections': [{'id': f'EDX_{code}_SKILLS', 'code': '', 'title': 'Skills', 'topics': topics}]}
        write_json(ROOT / 'data/specs' / f'{sid}.json', spec_doc)
        q = ROOT / 'data/questions' / f'{sid}.json'
        if not q.exists():
            q.write_text('[]\n')
        print(sid, len(papers), 'catalogue rows')
    subjects_path.write_text(json.dumps(subjects, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()

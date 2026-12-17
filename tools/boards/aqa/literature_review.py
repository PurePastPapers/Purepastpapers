"""AQA 8702 mark allocations and texts, by printed question in each edition.

Keep a separate cap for writing accuracy, but take only one response. A comparison
needs the two printed poems, not the student's response to the first poem.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REVIEW = json.loads(Path(__file__).with_name('reviewed_8702.json').read_text())
SPEC = json.loads((ROOT / 'data/specs/AQA_GCSE_ENGLIT_8702.json').read_text())
WORKS = {point['code']: point for section in SPEC['sections']
         for topic in section['topics'] for point in topic['points']}


def reviewed_schemes(pid, qp, ms, units):
    review = REVIEW[pid]
    for path, key in ((qp, 'qp'), (ms, 'ms')):
        if hashlib.sha256(path.read_bytes()).hexdigest() != review[key]:
            raise ValueError(f'{pid}: recheck literature {key} boundaries')
    rows = review['units']
    if len(units) != len(rows):
        raise ValueError(f'{pid}: changed number of mark allocations')
    schemes = {}
    for i, u in enumerate(units, 1):
        key = f"Q{u['q']:02d}_P{i:02d}"
        row = rows[key]
        if u['marks'] != row['marks'] or u['q'] != row['n'] or not row['qp'] or not row['ms']:
            raise ValueError(f'{pid}: changed question or tariff at {key}')
        u['regions'] = row['qp']
        schemes[u['label']] = ('part' if row['label'] == 'AO4' else 'question', row['ms'])
    return schemes


def apply(paper, questions):
    pid = paper['paper_id']
    for i, q in enumerate(questions):
        key = q['question_id'][len(pid) + 1:]
        row = REVIEW[pid]['units'][key]
        work = WORKS[row['point']]
        q['primary_spec_points'] = [work['id']]
        q['study_option'] = work['title']
        if 'poems' in row:
            q['named_poems'] = row['poems']
        q['provenance'].update(tag_review='source_reviewed',
                               tag_basis='Printed title and question-specific marking guidance',
                               extraction_version='8702-essay-grids-1')
        if row['label'] == 'AO4':
            essay = questions[i - 1]
            if (not i or essay['marks'] not in (24, 30) or q['marks'] != 4 or
                    q['parent_question_id'] != essay['parent_question_id'] or
                    q['primary_spec_points'] != essay['primary_spec_points']):
                raise ValueError(f'{pid}: AO4 has no matching essay at {key}')
            q['part_label'] = 'AO4'
            q['depends_on_question_ids'] = [essay['question_id']]
            q['context']['spag_for_question_id'] = essay['question_id']
        else:
            q['part_label'] = row['label']
        if row.get('missing'):
            q['include_in_custom_pool'] = False
            q['context']['required_stimulus_unavailable'] = (
                f"Question {q['part_label']} needs a poem omitted from AQA’s public paper for copyright reasons."
            )

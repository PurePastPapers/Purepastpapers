"""Question-level tags for the rows recovered from printed Pearson assessments."""
from copy import deepcopy
import json
from pathlib import Path

from _geog import GEOG

REVIEWS = Path(__file__).resolve().parents[2] / 'boards/written/pearson-tasks.json'
POINTS = {}
for pid, review in json.loads(REVIEWS.read_bytes()).items():
    for key, points in review.get('points', {}).items():
        POINTS[f'{pid}_{key}'] = points
    for key, item in review.get('add', {}).items():
        POINTS[f'{pid}_{key}'] = item['point']
    for key in review.get('spag', {}):
        POINTS[f'{pid}_{key}_SPAG'] = 'SKILL_SPAG'

GEOGRAPHY = deepcopy(GEOG)
GEOGRAPHY[-1]['topics'][0]['points'].append(
    ('SPAG', 'Spelling, punctuation, grammar and geographical terminology', r'(?!)'))
HISTORY_SKILLS = {'code': 'SKILL', 'title': 'Historical writing', 'components': None,
                  'topics': [{'code': 'SKILL', 'title': 'Historical writing', 'points': [
                      ('SPAG', 'Spelling, punctuation, grammar and historical terminology', r'(?!)')]}]}
FIXED_BASIS = 'Printed task and assessment grid'


def reviewed_point(question):
    return POINTS.get(question.get('question_id'))

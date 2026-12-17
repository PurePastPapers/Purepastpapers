"""Verified question and scheme boundaries for the published 9CH0, 9PS0 and 9ST0 papers.

Some tables have a bare '4' in the left column for Level 4, and continuation
pages can include part numbers without the question number. Neither is a new
question. These boundaries follow the numbered answer headings, including
level descriptors and alternative methods up to the next table. Source hashes,
the complete numbered sequence and the printed tariffs must all agree.
"""
import hashlib
import json
from pathlib import Path
import re

ASSESSMENTS = json.loads(Path(__file__).with_suffix('.json').read_text())


def reviewed_assessment(paper, questions, qp, ms):
    pid = paper['paper_id']
    review = ASSESSMENTS.get(pid)
    if not review:
        return None
    for key, path in (('qp', qp), ('ms', ms)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != review[key]:
            raise ValueError(f'{pid}: recheck {key} boundaries for this edition')
    expected = list(enumerate(review['marks'], 1))
    if [(q['number'], q['marks']) for q in questions] != expected:
        raise ValueError(f'{pid}: changed question order or tariff')

    sections = {'Clinical psychology': 'CLIN', 'Criminological psychology': 'CRIM',
                'Child psychology': 'CHILD', 'Health psychology': 'HEALTH'}
    for q in questions:
        entry = review['questions'][str(q['number'])]
        if not entry['qp'] or not entry['ms']:
            raise ValueError(f"{pid}: incomplete regions for question {q['number']}")
        q['regions'] = entry['qp']
        if 'section' in entry:
            if q['number'] == 1:
                # The six-page statistical booklet is a resource for the entire paper.
                q['text'] = q['text'][q['text'].index('SECTION A'):]
            else:
                q['text'] = re.sub(r'^(\s*\d+\s+)?TOTAL FOR SECTION [A-E](?: OPTION \d)? = \d+ MARKS',
                                   '', q['text'], flags=re.I)
                q['text'] = re.sub(r'^\s*(?:\d+\s+)?BLANK PAGE\s+', '', q['text'], flags=re.I)
            if paper['paper_code'] == '02':
                q['section'] = sections[entry['section'].split(' · ')[1]]
    return review


def label_assessment(unit, review):
    source = unit['provenance']
    source.update(question_source_sha256=review['qp'], scheme_source_sha256=review['ms'],
                  extraction_version='pearson-table-headings-1')
    entry = review['questions'][unit['question_number']]
    unit['primary_spec_points'] = [f"EDX_{unit['spec_code']}_{t}" for t in entry['points']]
    if 'section' in entry:
        # Keep the printed section separately from the skills assessed in it.
        unit['assessment_section'] = entry['section']
        unit['context']['official_resources'] = [{
            'kind': 'formulae', 'label': 'Formulae and statistical tables (PDF, pages 2–7)',
            'url': source['question_source_url'] + '#page=2',
        }]


def verify_assessment(paper, units, review):
    if len(units) != len(review['marks']):
        raise ValueError(f"{paper['paper_id']}: missing reviewed unit or scheme")
    caps = {q['question_id']: q['marks'] for q in units}
    options = paper.get('choice_groups', [[[]]])[0]
    common = set(caps).difference(*options)
    if any(sum(caps[k] for k in [*common, *ids]) != paper['total_marks'] for ids in options):
        raise ValueError(f"{paper['paper_id']}: inconsistent option totals")

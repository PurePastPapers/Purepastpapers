"""Reviewed rows whose printed OCR references defeated the automatic table reader."""
import json
from pathlib import Path

from tools.boards.common import stimulus_review

REVIEWS = json.loads(Path(__file__).with_suffix('.json').read_text())


def recover(pid, qsha, msha, units, schemes, full_regions, document):
    review = REVIEWS.get(pid)
    if not review:
        return
    if (qsha, msha) != (review['qp'], review['ms']):
        raise ValueError(f'{pid}: changed source for reviewed rows')
    seen = set()
    for unit in units:
        n = unit['question']
        label = n + unit['part']
        record = review['rows'].get(label)
        if not record:
            continue
        if label in seen or record['marks'] != unit['marks']:
            raise ValueError(f'{pid} {label}: check printed marks or duplicate label')
        seen.add(label)
        unit['review'] = record
        if record.get('independent'):
            # A general knowledge question next to a removed business case.
            unit['context_regions'] = []
        if record.get('combined'):
            # A single [3] follows the three graphs. OCR gives one mark per graph.
            unit.update(part='', context_regions=[], question_regions=full_regions[n])
        if 'context' in record:
            unit['context_regions'] = []
            for page, top, end in record['context']:
                width, height = document[page - 1].rect.width, document[page - 1].rect.height
                unit['context_regions'].append({'page': page, 'bbox': [27, height * top / 1000, width - 27, height * end / 1000]})
        schemes[n, unit['part']] = record['scheme']
    if seen != review['rows'].keys():
        raise ValueError(f'{pid}: a reviewed row is missing')


def finalise(paper, questions, held):
    pid = paper['paper_id']
    if pid not in REVIEWS:
        return
    stimulus_review.apply(paper, questions)
    available = sum(q['marks'] for q in questions if not q['context'].get('required_stimulus_unavailable'))
    total = paper['total_marks']
    if sum(q['marks'] for q in questions) + sum(q['marks'] for q in held) != total:
        raise ValueError(f'{pid}: recovered and withheld marks do not reconcile')
    paper.update(coverage_status='complete' if available == total else 'partial', available_marks=available)
    if held:
        if paper['spec_code'] != 'J204':
            raise ValueError(f'{pid}: unexpected withheld row')
        paper['practice_coverage_note'] = (
            'The public OCR paper omits material from the business case studies. '
            'You can practise the general questions that do not need those details.'
        )
        paper['excluded_questions'] = [
            {'question_number': row['label'], 'marks': row['marks'], 'compulsory': True,
             'reason': 'The public OCR paper omits material needed to apply this answer to the business.'}
            for row in held
        ]

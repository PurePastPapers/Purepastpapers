"""Handle externally linked AQA Media Studies stimuli without publishing the artwork."""
from tools.boards.common import stimulus_review, table_rows


def has_reviewed_link(pid, label, marks, question_hash, scheme_hash):
    # The PDF can say "cannot be reproduced" and still supply an authorised
    # link. Only these reviewed, source-pinned tasks use that link.
    row = table_rows.review('7572').get(pid, {})
    task = row.get('units', {}).get('Q' + label, {})
    if not task.get('figure_link'):
        return False
    if (question_hash, scheme_hash, marks) != (row['qp'], row['ms'], task['marks']):
        raise ValueError(f'{pid}: review the new edition before enabling the external figure')
    return True


def apply(paper, questions, assets, qpath, mpath):
    pid = paper['paper_id']
    table_rows.apply('7572', pid, questions, assets, qpath, mpath)
    stimulus_review.apply(paper, questions)
    available = sum(q['marks'] for q in questions if not q.get('context', {}).get('required_stimulus_unavailable'))
    if available < paper['total_marks']:
        paper.update(coverage_status='partial', available_marks=available)
        if questions[0]['question_number'] == '2':
            if questions[0]['context'].get('required_stimulus_unavailable'):
                note = 'Q1 and Q2 need the advertisement in Figure 1, which AQA omits from the public PDF.'
            elif pid in {'AQA_7572_2024_JUNE_02', 'AQA_7572_2025_JUNE_02'}:
                note = 'Q1 needs Figure 1. We could not verify that the external link on page 2 still opens the image.'
            else:
                note = 'Q1 needs Figure 1, which AQA omits from the public PDF.'
            paper['practice_coverage_note'] = note
    elif any('Figure 1' in link.get('label', '') for q in questions
             for link in q['context'].get('official_resources', [])):
        if available != paper['total_marks'] or questions[0]['question_number'] != '1':
            raise ValueError(f'{pid}: check the printed options and total')
        paper.update(coverage_status='complete', available_marks=available)
        paper['practice_coverage_note'] = (
            'For Figure 1, open page 2 of the official PDF and follow AQA’s external link to the image.'
        )
    return available

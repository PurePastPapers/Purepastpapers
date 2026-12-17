#!/usr/bin/env python3
"""Add "answer one of" choice groups to OCR GCSE packs whose printed tariffs exceed the paper total.

Usage: python3 -m tools.boards.ocr.gcse_choices SLUG [SLUG ...]

OCR prints every option of a choice paper ("Answer one question from this section"), so the chopped
units add up to more than the cover total. For each such pack this finds the reading of the paper's
sections that reconciles exactly with the total, trying, in order:
  * each section either compulsory, "answer one question" (only when its questions carry equal marks)
    or "answer one of the closing essays" (its last questions carry equal marks);
  * additionally one run of sections with equal totals offered as "answer one section".
The answer is written as choice_groups (options are lists of unit ids) on the pack's paper, which the
validator and the paper sitter already read. A pack with no exact reading is marked
coverage_status "partial" so it is practised question by question but never sat as a full paper.
"""
import itertools
import json
import sys
from collections import OrderedDict
from pathlib import Path

from tools.boards.common.packs import ROOT, write_json

CLASSICS = json.loads(Path(__file__).with_name('classics-choices.json').read_bytes())
STUDIES = {
    'greece': ('From Tyranny to Democracy', 'Athens in the Age of Pericles', 'Alexander the Great'),
    'rome': ('Hannibal and the Second Punic War', 'Cleopatra', 'Britannia'),
}


def classics(pack, review):
    """Use the instructions on the cover even when the PDF loses its section headings."""
    p = pack['papers'][0]
    pid = p['paper_id']
    by_id = {q['question_id']: q for q in pack['questions']}
    rows = [by_id[key] for key in p['question_ids']]
    if not rows or any(q['provenance']['question_paper_sha256'] != review['qp'] for q in rows):
        raise ValueError(f'{pid}: review the new cover before assigning options')

    def option(numbers, expected):
        selected = [q for q in rows if int(q['question_number']) in numbers]
        if ({int(q['question_number']) for q in selected} != set(numbers)
                or sum(q['marks'] for q in selected) != expected):
            raise ValueError(f'{pid}: incomplete printed option {numbers}')
        return [q['question_id'] for q in selected]

    if 'essay_pairs' in review:
        pairs = review['essay_pairs']
        groups = [[option([n], 15) for n in pair] for pair in pairs]
        p['choice_group_labels'] = ['Section A essay', 'Section B essay'] if len(pairs) == 2 else ['Essay']
    else:
        start = review['first_study']
        first_section = 'A' if start == 1 else 'B'
        groups = [[option(range(a, a+5), 45) for a in range(start, start+15, 5)]]
        p['choice_group_labels'] = ['Depth study']
        p['choice_option_labels'] = [[f'Section {chr(ord(first_section)+i)} · {name}'
                                      for i, name in enumerate(STUDIES[review['studies']])]]
    removed = sum(by_id[key]['marks'] for group in groups for opt in group[1:] for key in opt)
    if sum(q['marks'] for q in rows) - removed != p['total_marks']:
        raise ValueError(f'{pid}: route does not match the cover total')
    p.update(choice_groups=groups, choice_choose=[1] * len(groups))
    if (review.get('resolved') and p.get('coverage_status') == 'partial'
            and not p.get('excluded_questions') and p.get('available_marks') is None
            and not any(q.get('context', {}).get('required_stimulus_unavailable') for q in rows)):
        # Only the old section inference failed for these specific editions.
        p.pop('coverage_status')
    return f'{len(groups)} printed choice group(s)'


def structure(pack):
    paper = pack['papers'][0]
    by_id = {q['question_id']: q for q in pack['questions']}
    sections = OrderedDict()
    for qid in paper['question_ids']:
        q = by_id[qid]
        sec = sections.setdefault(q.get('section') or '', OrderedDict())
        sec.setdefault(q['parent_question_id'], []).append(qid)
    marks = {qid: by_id[qid]['marks'] for qid in paper['question_ids']}
    return paper, sections, marks


def solve(sections, marks, total):
    names = list(sections)
    msum = lambda ids: sum(marks[i] for i in ids)
    qtot = {s: [msum(ids) for ids in sections[s].values()] for s in names}
    stot = {s: sum(qtot[s]) for s in names}
    can_one = {s: len(qtot[s]) > 1 and len(set(qtot[s])) == 1 for s in names}
    # "Answer one of the essays": the section's last questions carry equal marks after compulsory ones.
    tail = {}
    for s in names:
        n = 1
        while n < len(qtot[s]) and qtot[s][-n - 1] == qtot[s][-1]:
            n += 1
        tail[s] = n if 1 < n < len(qtot[s]) else 0

    def modes(pool):
        options = [('all',) + (('one',) if can_one[s] else ()) + (('tail',) if tail[s] else ()) for s in pool]
        for combo in itertools.product(*options):
            yield dict(zip(pool, combo))

    def value(assign):
        return sum(stot[s] if m == 'all' else qtot[s][0] if m == 'one' else stot[s] - (tail[s] - 1) * qtot[s][-1]
                   for s, m in assign.items())

    for assign in modes(names):
        if value(assign) == total:
            return assign, None
    # One run of consecutive sections with equal totals, answer one of them.
    for a in range(len(names)):
        for b in range(a + 2, len(names) + 1):
            run = names[a:b]
            if len({stot[s] for s in run}) != 1:
                continue
            rest = [s for s in names if s not in run]
            for assign in modes(rest):
                if value(assign) + stot[run[0]] == total:
                    return assign, run
    return None, None


def tail_len(section, marks):
    totals = [sum(marks[i] for i in ids) for ids in section.values()]
    n = 1
    while n < len(totals) and totals[-n - 1] == totals[-1]:
        n += 1
    return n


def apply(pack):
    review = CLASSICS.get(pack['papers'][0]['paper_id'])
    if review:
        return classics(pack, review)
    paper, sections, marks = structure(pack)
    if sum(marks.values()) <= paper['total_marks']:
        return 'reconciles'
    assign, run = solve(sections, marks, paper['total_marks'])
    for key in ('choice_groups', 'choice_choose', 'coverage_status'):
        paper.pop(key, None)
    if assign is None:
        paper['coverage_status'] = 'partial'
        return 'no exact reading: partial'
    groups = [[ids for ids in sections[s].values()] for s, m in assign.items() if m == 'one']
    groups += [list(sections[s].values())[-tail_len(sections[s], marks):] for s, m in assign.items() if m == 'tail']
    if run:
        groups.append([[i for ids in sections[s].values() for i in ids] for s in run])
    paper['choice_groups'] = groups
    return f"{len(groups)} choice group(s)" + (f", sections {run[0]}..{run[-1]} as options" if run else '')


def main():
    for slug in sys.argv[1:]:
        for path in sorted((ROOT / 'data/packs' / slug).glob('*.json')):
            pack = json.loads(path.read_text())
            print(f'  {path.stem}: {apply(pack)}')
            write_json(path, pack)


if __name__ == '__main__':
    sys.exit(main())

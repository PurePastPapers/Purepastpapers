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

from tools.boards.common.packs import ROOT, write_json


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

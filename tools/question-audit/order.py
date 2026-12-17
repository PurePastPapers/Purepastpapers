"""Find out-of-sequence printed crops. This is a review queue, not a relabelling rule."""
import argparse
import json
from collections import Counter
from geometry import page_index, protected, published, regions


def spans(q, role):
    source = q.get('provenance') or {}
    digest = (source.get('question_source_sha256') or source.get('question_paper_sha256')
              if role == 'qp' else source.get('scheme_source_sha256') or source.get('mark_scheme_sha256'))
    rows = []
    for area in regions(source, role):
        box = area.get('bbox') or area.get('bbox_points') or area.get('rect')
        if not box:
            continue
        rows.append([page_index(area, 0) + 1, round(box[1], 4), round(box[3], 4)])
    return digest, rows


def scan(path):
    totals = Counter()
    with path.open('w') as fp:
        for paper, questions in published():
            for role in ('qp', 'ms'):
                previous = {}
                for q in questions:
                    sha, v = spans(q, role)
                    if not v or not sha:
                        continue
                    totals[role + ':located'] += 1
                    uid = q['question_id']
                    summary = lambda rows: [rows[0], rows[-1]] if len(rows)>1 else rows
                    if any(a[0] > b[0] for a, b in zip(v, v[1:])):
                        totals[role + ':internal'] += 1
                        print(json.dumps([role, 'internal', uid, uid, summary(v), summary(v)]), file=fp)
                    if sha in previous:
                        prev, z, number = previous[sha]
                        margin = .065 if max(v[0][-1], z[0][-1]) <= 1.1 else 50
                        jump = z[0][0] - v[0][0]
                        problem = None
                        if jump > 0:
                            problem = 'reverse'
                        elif jump == 0 and v[0][1] + margin < z[0][1]:
                            problem = 'earlier'
                        elif (q.get('question_number') != number and v == z):
                            problem = 'same'
                        if problem:
                            totals[role + ':' + problem] += 1
                            print(json.dumps([role, problem, prev, uid, summary(z), summary(v)]), file=fp)
                    previous[sha] = uid, v, q.get('question_number')
    print(json.dumps(totals, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=protected)
    scan(parser.parse_args().output)

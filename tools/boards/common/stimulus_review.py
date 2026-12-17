"""Apply the review of compulsory source omissions at import, preserving saved attempts.

Each entry identifies a particular question PDF. For insert-dependent tasks the
entry also records the insert hash, its URL and the PDF pages with the omission.
Do not apply a whole-page exclusion. A shared heading or a decorative image can
appear on the same page as an independently answerable question.
"""
import argparse
import json
from pathlib import Path

REVIEW = json.loads(Path(__file__).with_suffix('.json').read_text())


def apply(paper, questions):
    pid = paper['paper_id']
    if pid not in REVIEW:
        return 0
    by_id = {q['question_id']: q for q in questions}
    count = 0
    for group in REVIEW[pid]:
        if 'insert' in group and group['url'] not in json.dumps(paper, ensure_ascii=False):
            raise ValueError(f'{pid}: recheck the new source booklet')
        for suffix, (expected, marks) in group['tasks'].items():
            qid = f'{pid}_{suffix}'
            q = by_id[qid]
            meta = q['provenance']
            label = q.get('part_label') or q['question_number']
            if label.startswith('('):
                label = q['question_number'] + label
            source = meta.get('question_paper_sha256') or meta.get('question_source_sha256')
            if (q['paper_id'], label, q['marks'], source) != (pid, expected, marks, group['qp']):
                raise ValueError(f'{qid}: review source, numbering and marks before reapplying')
            insert = meta.get('insert_source_sha256')
            if 'insert' in group and insert and insert != group['insert']:
                raise ValueError(f'{qid}: changed insert')
            ctx = q.setdefault('context', {})
            if ctx.get('required_stimulus_unavailable', group['reason']) != group['reason']:
                raise ValueError(f'{qid}: changed resource requirements')
            q['include_in_custom_pool'] = False
            ctx['required_stimulus_unavailable'] = group['reason']
            count += 1
    return count


def replay(write=False):
    folder = Path(__file__).resolve().parents[3] / 'data/packs'
    index = json.loads((folder / 'index.json').read_text())['packs']
    paths = {Path(item['file']).stem: folder / item['file'] for item in index}
    total = changed = 0
    for pid in REVIEW:
        path = paths[pid]
        before = path.read_text()
        pack = json.loads(before)
        paper = next(p for p in pack['papers'] if p['paper_id'] == pid)
        total += apply(paper, pack['questions'])
        if pack == json.loads(before):
            continue
        changed += 1
        indent = len(before.splitlines()[1]) - len(before.splitlines()[1].lstrip())
        if not indent:
            raise ValueError(f'{pid}: unexpected JSON format')
        if write:
            path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + '\n')
    return len(REVIEW), total, changed


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true', help='apply verified edition-specific holds')
    print('Reviewed papers, units and files requiring changes', replay(cli.parse_args().write))

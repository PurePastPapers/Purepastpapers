"""Reapply publisher decisions on questions that received full credit.

Run python -m tools.boards.common.official_awards DIR [--write] after a
legacy import. DIR holds SHA-256-named schemes and examiner reports.
Only specifically registered labels, scores and editions are eligible.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

AWARDS = json.loads(Path(__file__).with_name('official-awards.json').read_bytes())
CORD = 'OCR_H556_2024_JUNE_01'


def apply(paper, questions):
    pid = paper['paper_id']
    if pid not in AWARDS:
        return
    spec = AWARDS[pid]
    source = 'full_mark_scheme_pdf_url' if spec['role'] == 'scheme' else 'examiner_report_url'
    authority = 'mark scheme' if spec['role'] == 'scheme' else 'examiner report'
    by_id = {q['question_id']: q for q in questions}
    for key, (label, marks) in spec['units'].items():
        uid = pid + '_' + key
        q = by_id[uid]
        v = q['provenance']
        if (q['marks'] != marks or q.get('historical_only') or q['paper_id'] != pid
                or (q.get('scheme_question_number') or q.get('part_label')) != label
                or (v.get('question_source_sha256') or v.get('question_paper_sha256')) != spec['qp']
                or (v.get('scheme_source_sha256') or v.get('mark_scheme_sha256')) != spec['ms']
                or q.get('response_type') not in (None, 'automatic_credit')):
            raise ValueError(f'{uid}: question, scoring or edition changed')
        url = paper[source].split('#')[0] + '#page=' + str(spec['page'])
        credit = f"{marks} mark" if marks == 1 else f"{marks} marks"
        note = f"{paper['board']} awarded every candidate full credit. Record {credit} even for a blank response."
        intro = '<p>' + note + '</p>'
        if q['content'].get('question_html') not in (None, '', intro):
            raise ValueError(f'{uid}: preserve existing introduction')
        q['content']['question_html'] = intro
        if not q['content'].get('mark_scheme_image_url'):
            # The original answer-key letter is not the scoring rule after a discount.
            q['content']['mark_scheme_html'] = '<p>Full credit for any response, including no response.</p>'
        q.update(include_in_custom_pool=False, response_type='automatic_credit',
                 official_credit={'source': spec['role'], 'sha256': spec['decision'],
                                  'page': spec['page'], 'url': url},
                 scheme_source_note=f"{note} See the {authority}, PDF page {spec['page']}.")
    if pid == CORD:
        # The erratum applies to the table. The plotted result is still
        # assessed and has its own complete table, graph and erratum.
        following = by_id[pid + '_Q18_a_ii']
        if following.get('depends_on_question_ids') not in ([], [pid + '_Q18_a_i']) or following['marks'] != 3:
            raise ValueError('Check the cord graph prerequisite')
        notice = '<p>For the graph use the value from 18(a)(i). At 6.0 N the extension is 0.99 m.</p>'
        if following['content'].get('question_html') not in (None, '', notice):
            raise ValueError('Check the cord graph introduction')
        following['depends_on_question_ids'] = []
        following['content']['question_html'] = notice
        meta = following['provenance']
        meta['content_review_note'] = meta['content_review_note'].replace(
            'The scored prerequisite is 18(a)(i).', 'Use the supplied extension from scheme page 14.')


def replay(cache, write):
    from tools.boards.common.packs import ROOT, write_json
    import fitz

    count = 0
    for pid, spec in AWARDS.items():
        source = cache / (spec['decision'] + '.pdf')
        if sha256(source.read_bytes()).hexdigest() != spec['decision']:
            raise ValueError(f'{pid}: decision PDF changed')
        with fitz.open(source) as doc:
            text = ' '.join(doc[spec['page'] - 1].get_text().split())
            if not re.search(r'\b(?:award(?:ed)?|discounted|crediting)\b', text, re.I):
                raise ValueError(f'{pid}: missing decision')
            if not re.search(r'\b(?:all|every) (?:students?|candidates?)\b', text, re.I):
                raise ValueError(f'{pid}: missing scope')
            if pid == CORD and ('0.99' not in text or 'erratum' not in text):
                raise ValueError('Check the supplied extension')
        target = ROOT / 'data/packs' / spec['bank'] / (pid + '.json')
        old = json.loads(target.read_bytes())
        pack = deepcopy(old)
        apply(pack['papers'][0], pack['questions'])
        if pack != old:
            if not write:
                raise ValueError(f'{pid}: awards missing')
            write_json(target, pack)
        count += len(spec['units'])
    return count


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    print('Full credit parts', replay(args.cache, args.write))

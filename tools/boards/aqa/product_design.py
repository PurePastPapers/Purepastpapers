"""Source-pinned AQA 7552 task and answer boundaries.

The original text layer separates the digits in e.g. 12.1. A parent with several
tariffs can therefore pass a total-marks check even when it absorbs another
question. Preserve those former IDs, labels, source images and tariffs for
saved attempts. Each new ID is one printed task. The _W suffix distinguishes
a complete replacement question from its former combined record.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from tools.boards.aqa.science_render import render

REVIEW = json.loads(Path(__file__).with_name('product-design.json').read_bytes())


def topics(question, codes):
    question['primary_spec_points'] = [
        'AQA_7552_' + ('TP' if code.startswith('T') else 'DM') + '_' + code for code in codes
    ]
    question['crossover_spec_points'] = []
    evidence = question['provenance']
    evidence.update(tag_review='source_reviewed', tag_basis='Printed task and mark scheme')
    evidence.pop('tag_confidence', None)


def replace_task(paper, original, row):
    task = deepcopy(original)
    number, dot, _ = row['label'].partition('.')
    pid = paper['paper_id']
    key = pid + '_Q' + row['label'].replace('.', '_') + ('' if dot else '_W')
    marks = row['marks']
    task.pop('historical_only', None)
    task.pop('depends_on_question_ids', None)
    task.update(question_id=key, question_number=str(int(number)), marks=marks,
                scheme_question_number=row['label'], scheme_scope='part' if dot else 'full_question',
                extended_response=marks >= 9, include_in_custom_pool=True, preview_text=row['preview'],
                estimated_minutes=max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])),
                difficulty='easy' if marks <= 3 else 'medium' if marks <= 9 else 'hard')
    if dot:
        task.update(parent_question_id=pid + '_Q' + number, part_label=row['label'])
    if 'after' in row:
        task['depends_on_question_ids'] = [pid + '_Q' + row['after'].replace('.', '_')]
    task['provenance'].update(original_parts=[row['label']], printed_tariffs=[marks],
                              part_scheme_check='printed_label_and_tariff_reconciled')
    topics(task, row['topics'])
    return task


def apply(paper, questions, assets, qp, ms):
    pid = paper['paper_id']
    review = REVIEW.get(pid)
    if not review:
        return
    if (paper.get('choice_groups') or paper.get('resources_only')
            or sha256(Path(qp.name).read_bytes()).hexdigest() != review['qp']
            or sha256(Path(ms.name).read_bytes()).hexdigest() != review['ms']):
        raise ValueError(f'{pid}: check source editions and structure')
    prefix = 'assets/aqaaldt/' + pid + '/'
    by_key = {q['question_id'].removeprefix(pid + '_Q'): q for q in questions}
    active, archived = [], []
    drawn = set()

    def image(doc, areas, name):
        for area in areas:
            left, top, right, bottom = area['bbox']
            if not (1 <= area['page'] <= len(doc) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1):
                raise ValueError(f'{pid}: invalid area for {name}')
        if name not in drawn:
            assets[name] = render(doc, areas)
            drawn.add(name)
        return prefix + name

    def display(task, rule):
        name = task['question_id'][len(pid) + 1:]
        prov, ctx = task['provenance'], task['context']
        # On these versions unassigned trailing rules belong to the preceding
        # answer. Keep actual answer labels and charts with that task.
        prov['context_regions'] = deepcopy(rule.get('c', []))
        ctx.pop('stem_image_url', None)
        if prov['context_regions']:
            digest = sha256(json.dumps(prov['context_regions']).encode()).hexdigest()[:12]
            ctx['stem_image_url'] = image(qp, prov['context_regions'], f'CTX_{digest}.webp')
        if 'q' in rule:
            areas = prov['source_regions'] = deepcopy(rule['q'])
            task['content']['question_image_url'] = image(qp, areas, name + '.webp')
            url = paper['full_paper_pdf_url'].split('#')[0] + '#page=' + str(areas[0]['page'])
            ctx['full_question_pdf_url'] = prov['question_source_url'] = url
            for link in ctx.get('official_resources', []):
                if link['kind'] == 'question_pdf':
                    link['url'] = url
        if 's' in rule:
            areas = prov['scheme_regions'] = deepcopy(rule['s'])
            task['content']['mark_scheme_image_url'] = image(ms, areas, name + '_scheme.webp')
            prov['scheme_source_url'] = paper['full_mark_scheme_pdf_url'].split('#')[0] + '#page=' + str(areas[0]['page'])
        active.append(task)

    for key, rule in review['units'].items():
        old = by_key[key]
        prov = old['provenance']
        if (old['paper_id'] != pid or old['scheme_question_number'] != key or old['marks'] != rule['marks']
                or prov['question_source_sha256'] != review['qp'] or prov['scheme_source_sha256'] != review['ms']):
            raise ValueError(f'{pid} Q{key}: source or tariff changed')
        if 'replace' in rule:
            if sum(row['marks'] for row in rule['replace']) != old['marks']:
                raise ValueError(f'{pid} Q{key}: combined marks changed')
            for row in rule['replace']:
                display(replace_task(paper, old, row), row)
            old.update(historical_only=True, include_in_custom_pool=False)
            archived.append(old)
        else:
            if 'topics' in rule:
                topics(old, rule['topics'])
            display(old, rule)
    ids = []
    for task in active:
        if any(required not in ids for required in task.get('depends_on_question_ids', [])):
            raise ValueError(f'{pid}: later or absent prerequisite')
        ids.append(task['question_id'])
    expected = set(ids) | {row['question_id'] for row in archived}
    if (len(expected) != len(active) + len(archived)
            or any(q['question_id'] not in expected for q in questions)
            or sum(q['marks'] for q in active) != paper['total_marks']):
        raise ValueError(f'{pid}: check printed sequence or total')
    questions[:] = active + archived
    paper['question_ids'] = ids

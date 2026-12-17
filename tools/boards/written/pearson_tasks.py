"""Restore omitted Pearson written rows and count printed choices and SPaG once."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from tools.boards.written.pearson_rows import ROWS

TASKS = json.loads(Path(__file__).with_name('pearson-tasks.json').read_bytes())
BOOKLET = 'EDX_1HI0_2020_NOVEMBER_B1'


def unit(paper, key, spec, source, assets, qp, ms, render, essay=None):
    pid = paper['paper_id']
    number, part = key[1:3], key[3:4].lower()
    uid = f'{pid}_{key}'
    label = f'({part})' if part else ''
    marks = spec.get('marks', 4)
    preview = spec.get('preview')
    points = spec.get('point', 'SKILL_SPAG')
    if isinstance(points, str):
        points = [points]
    prefix = f'assets/{source["bank"]}/{pid}/'
    context = {
        'full_question_pdf_url': paper['full_paper_pdf_url'].split('#')[0] + f'#page={spec["q"][0]["page"]}',
        'official_resources': [{'label': 'Official question paper', 'url': paper['full_paper_pdf_url']}],
    }
    if essay:
        # This is one answer with a separate printed four-mark scale.
        # Keep the essay ID, writing surface and old maximum unchanged.
        label = (essay.get('part_label', '') + ' SPaG').strip()
        preview = 'Mark spelling, punctuation, grammar and specialist terminology in the preceding answer.'
        context['spag_for_question_id'] = essay['question_id']
    q = {
        'question_id': uid,
        'parent_question_id': (essay['parent_question_id'] if essay else
                               f'{pid}_Q{number}' if part else uid + '_P'),
        'paper_id': pid, 'subject_id': paper['subject_id'], 'qualifications': [paper['spec_code']],
        'source_type': 'real_past_paper', 'is_sample': bool(paper.get('is_official_sample')),
        'board': paper['board'], 'level': paper['level'], 'subject': paper['subject'],
        'subject_category': 'Humanities (Essay)', 'spec_code': paper['spec_code'],
        'qualification_code': paper['spec_code'], 'component': paper['paper_code'],
        'module_id': paper['paper_code'], 'year': paper['year'], 'series': paper['series'],
        'question_number': number, 'marks': marks,
        'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])),
        'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 8 else 'hard',
        'include_in_custom_pool': True, 'crossover_spec_points': [], 'preview_text': preview,
        'scheme_scope': 'part' if label else 'full_question', 'context': context,
        'content': {'question_image_url': prefix + key + '_prompt.webp',
                    'mark_scheme_image_url': prefix + key + '_scheme.webp'},
        'provenance': {
            'question_source_url': paper['full_paper_pdf_url'], 'scheme_source_url': paper['full_mark_scheme_pdf_url'],
            'question_source_sha256': source['qp'], 'scheme_source_sha256': source['ms'],
            'source_regions': deepcopy(spec['q']), 'scheme_regions': deepcopy(spec['s']),
            'review_status': 'automated_source_checks', 'reviewer_type': 'model',
            'tag_review': 'model_inferred', 'tag_basis': 'Printed task and assessment grid',
            'tag_confidence': 0.95,
        },
        'primary_spec_points': [f'EDX_{paper["spec_code"]}_{code}' for code in points],
    }
    if label:
        q['part_label'] = label
    if essay:
        q['depends_on_question_ids'] = [essay['question_id']]
    if uid == 'EDX_1GA0_2020_NOVEMBER_03_Q05F':
        q['scheme_source_note'] = ('The printed scheme labels the final climate change assessment 5(g). '
                                   'The question paper labels it 5(f).')
    for name, role, doc in [('prompt', 'q', qp), ('scheme', 's', ms)]:
        for area in spec[role]:
            left, top, right, bottom = area['bbox']
            if not (1 <= area['page'] <= len(doc) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1):
                raise ValueError(f'{uid}: invalid {role} bounds')
        assets[f'{key}_{name}.webp'] = render(doc, spec[role])
    return q


def apply(paper, questions, assets, qp, ms, render):
    pid = paper['paper_id']
    changes = TASKS.get(pid)
    if not changes:
        return
    pinned = ROWS.get(pid, changes)
    for role, doc in [('qp', qp), ('ms', ms)]:
        if sha256(Path(doc.name).read_bytes()).hexdigest() != pinned[role]:
            raise ValueError(f'{pid}: changed {role} source')
    units = {q['question_id'][len(pid)+1:]: q for q in questions if not q.get('historical_only')}
    archive = [q for q in questions if q.get('historical_only')]
    for key, spec in changes.get('add', {}).items():
        if key in units:
            raise ValueError(f'{pid} {key}: unexpected duplicate of restored task')
        units[key] = unit(paper, key, spec, pinned, assets, qp, ms, render)
    for key, replacements in changes.get('replace', {}).items():
        # Saved tests may still refer to the combined card. Retain its
        # original paper, content, references and maximum for reopening.
        old = units.pop(key)
        if sum(units[k]['marks'] for k in replacements) != old['marks']:
            raise ValueError(f'{pid} {key}: component tariffs changed')
        old.update(historical_only=True, include_in_custom_pool=False)
        archive.append(old)
    for key, points in changes.get('points', {}).items():
        q = units[key]
        if isinstance(points, str):
            points = [points]
        q['primary_spec_points'] = [f'EDX_{paper["spec_code"]}_{point}' for point in points]
        q['provenance'].update(tag_basis='Printed task and assessment grid', tag_confidence=0.95)
    grids = changes.get('spag', {})
    if grids.keys() - units.keys():
        raise ValueError(f'{pid}: no essay for writing assessment')
    ordered = []
    for key, q in sorted(units.items()):
        ordered.append(q)
        if key in grids:
            ordered.append(unit(paper, key + '_SPAG', grids[key], pinned, assets, qp, ms, render, q))
    questions[:] = ordered + archive


def choices(paper, questions):
    """Choose whole numbered bundles, except 2025 Paper 3's two lettered alternatives."""
    pid = paper['paper_id']
    code = paper['paper_code']
    year = paper['year']
    spec = paper['spec_code']
    rules = []
    if spec == '1GA0':
        rules = {'01': [(2, [2, 3, 4])], '02': [(1, [4, 5])],
                 '03': [(1, [1, 2]), (1, [3, 4])]}[code]
    if spec == '1GB0':
        if code == '01' and year == 2022:
            rules = [(1, [2, 3])]
        if code == '02':
            rules = [(1, [8, 9]), (1, [10, 11])]
    if spec == '1HI0':
        if code.startswith('1') or code.startswith('2'):
            rules = [(1, [5, 6] if code.startswith('1') else [4, 5])]
        if year == 2025 and code.startswith('B'):
            rules = [(1, [3, 4])]
        if year == 2025 and code.startswith('3'):
            rules = [(1, ['Q02A', 'Q02B'])]
    groups, choose = [], []
    for count, options in rules:
        members = [[q for q in questions if (int(q['question_number']) == ref if isinstance(ref, int)
                    else q['question_id'] == pid + '_' + ref)] for ref in options]
        if not all(members) or len({sum(q['marks'] for q in option) for option in members}) != 1:
            raise ValueError(f'{pid}: incomplete or unequal alternatives')
        groups.append([[q['question_id'] for q in option] for option in members])
        choose.append(count)
    return groups, choose


def checked(paper):
    return paper['paper_id'] in ROWS or paper['paper_id'] == BOOKLET


def complete(paper, questions, report):
    active = [q for q in questions if not q.get('historical_only')]
    pid = paper['paper_id']
    groups, choose = choices(paper, active)
    marks = {q['question_id']: q['marks'] for q in active}
    if not marks or len(marks) != len(active):
        raise ValueError(f'{pid}: empty or duplicate task list')
    optional = [uid for group in groups for option in group for uid in option]
    if len(set(optional)) != len(optional):
        raise ValueError(f'{pid}: overlapping choices')
    total = sum(value for uid, value in marks.items() if uid not in optional)
    total += sum(count * sum(marks[uid] for uid in group[0]) for count, group in zip(choose, groups))
    if total != paper['total_marks']:
        raise ValueError(f'{pid}: total {total} does not match printed cover')
    for key in ('choice_groups', 'choice_choose', 'coverage_status', 'available_marks', 'practice_coverage_note'):
        paper.pop(key, None)
    paper.update(resources_only=False, question_ids=list(marks))
    if groups:
        paper.update(choice_groups=groups, choice_choose=choose)
    report[pid] = {'units': len(active), 'marks': sum(marks.values()), 'paper_marks': total,
                   'skipped': [], 'counted_marks': total}


SOURCES = json.loads(Path(__file__).with_name('pearson-sources.json').read_bytes())


def add_sources(paper, questions, assets, qp, render):
    """Attach the board's appendix as context, never as a prerequisite answer."""
    pid = paper['paper_id']
    if pid not in SOURCES:
        return
    review, source = SOURCES[pid], ROWS[pid]
    if sha256(Path(qp.name).read_bytes()).hexdigest() != source['qp']:
        raise ValueError(f'{pid}: wrong source edition')
    pdf = paper['full_paper_pdf_url'].split('#')[0]
    page = review['page']
    if 'figures' not in review:
        if not 1 < page <= len(qp) or 'resource booklet' not in ' '.join(qp[page-1].get_text().lower().split()):
            raise ValueError(f'{pid}: missing Resource Booklet heading')
        resource = {'kind': 'resource_booklet', 'label': f'Resource booklet (PDF page {page})',
                    'url': f'{pdf}#page={page}'}
        materials = paper.setdefault('assessment_resources', [])
        if resource not in materials:
            materials.append(resource)
        return
    by_id = {q['question_id']: q for q in questions}
    for code, area in review['figures'].items():
        name = f'Reference_{code}.webp'
        assets[name] = render(qp, [area])
    for key, codes in review['parts'].items():
        q = by_id[pid + '_' + key]
        figures, regions = [], []
        for code in codes:
            area = review['figures'][code]
            title = ('Interpretation ' if code.isdigit() else 'Source ') + code
            if key == 'Q03C' and code in 'BC':
                title += ' (optional)'
            figures.append({'label': title, 'source': 'question_paper',
                            'image_url': f'assets/{source["bank"]}/{pid}/Reference_{code}.webp',
                            'official_url': f'{pdf}#page={area["page"]}'})
            regions.append(deepcopy(area))
        q['context']['figures'] = figures
        q['provenance']['context_regions'] = regions

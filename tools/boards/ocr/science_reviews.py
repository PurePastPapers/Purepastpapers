"""Reapply checked GCSE science rows without renumbering stored question IDs.

The original OCR bank assigned its IDs before detecting several starred or
split question numbers. Use those keys for the lifetime of the bank. Only the
printed reference, shared parent and source extracts should change.

The layout table records normalized page regions for the published PDF pair.
A second scheme digest denotes a verified OCR reissue. The last digest is the
one to use when rendering the reviewed scheme.
"""
import hashlib
import json
from pathlib import Path

from tools.boards.ocr.crop_regions import render

LAYOUT = json.loads(Path(__file__).with_name('reviewed-science-layout.json').read_text(encoding='utf-8'))


def sequence_digest(questions):
    rows = ''.join(f"{q['question_id']} {q['part_label']} {q['marks']}\n" for q in questions)
    return hashlib.sha256(rows.encode()).hexdigest()


def apply_layout(result, qp=None, ms=None, *, write=False, draw=render):
    pid = result['paper']['paper_id']
    review = LAYOUT.get(pid)
    if not review:
        return
    questions = result['questions']
    if sequence_digest(questions) != review['sequence']:
        raise ValueError(f'{pid}: recheck the OCR question order, labels and tariffs')
    expected = review['question'], review['schemes'][-1]
    by_key = {}
    for question in questions:
        source = question['provenance']
        if (question['paper_id'] != pid or source['question_paper_sha256'] != expected[0]
                or source['mark_scheme_sha256'] not in review['schemes']):
            raise ValueError(f'{pid}: OCR source changed since review')
        by_key[question['question_id'].removeprefix(pid + '_')] = question
    for field in ('labels', 'prompts', 'grids', 'notes'):
        if review.get(field, {}).keys() - by_key.keys():
            raise ValueError(f'{pid}: unknown key in reviewed {field}')
    if write:
        for field, path, digest in zip(('prompts', 'grids'), (qp, ms), expected):
            if review.get(field) and (not path or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
                raise ValueError(f'{pid}: use the reviewed OCR document for {field}')

    def set_crop(key, source_field, content_field, path, regions, *, reissued=False):
        item = by_key[key]
        source = item['provenance']
        if source[source_field] == regions and not reissued:
            return
        source[source_field] = regions
        if write:
            name = Path(item['content'][content_field]).name
            result['assets'][name] = draw(path, regions)

    for key, label in review.get('labels', {}).items():
        number = label.partition('(')[0]
        by_key[key].update(question_number=number, part_label=label,
                           parent_question_id=f'{pid}_Q{int(number):02d}')
    for key, regions in review.get('prompts', {}).items():
        set_crop(key, 'question_regions', 'question_image_url', qp, regions)
    for key, (scope, regions) in review.get('grids', {}).items():
        source = by_key[key]['provenance']
        set_crop(key, 'scheme_regions', 'mark_scheme_image_url', ms, regions,
                 reissued=source['mark_scheme_sha256'] != expected[1])
        source['mark_scheme_sha256'] = expected[1]
        by_key[key]['scheme_scope'] = scope
    for key, note in review.get('notes', {}).items():
        by_key[key]['scheme_source_note'] = note

# Only earlier student work belongs here. Supplied data, alternate methods
# and optional error-carried-forward marks do not require an extra answer.
REQUIRES = json.loads(Path(__file__).with_name('reviewed-science-prerequisites.json').read_text(encoding='utf-8'))
POWER_NOTE = ('<p>The printed reference to (b)(ii) is a misprint. Use the power '
              'from 17(c)(ii), as specified in the mark scheme.</p>')


def apply_prerequisites(result):
    pid = result['paper']['paper_id']
    review = REQUIRES.get(pid)
    if not review:
        return
    questions = result['questions']
    by_label = {item['part_label']: item for item in questions}
    order = {item['question_id']: index for index, item in enumerate(questions)}
    if len(by_label) != len(questions):
        raise ValueError(f'{pid}: duplicate science part labels')
    for label, (key, marks) in review['parts'].items():
        item = by_label.get(label)
        if (not item or item['paper_id'] != pid or item['question_id'] != f'{pid}_{key}'
                or item['marks'] != marks or item['provenance']['question_paper_sha256'] != review['source']
                or item['provenance']['mark_scheme_sha256'] != review['scheme']):
            raise ValueError(f'{pid}: check the OCR prerequisite review for {label}')
    for label, inputs in review['requires'].items():
        item = by_label[label]
        earlier = [by_label[name] for name in inputs]
        ids = [q['question_id'] for q in earlier]
        if (not ids or any(q['parent_question_id'] != item['parent_question_id'] for q in earlier)
                or sorted(set(ids + [item['question_id']]), key=order.get) != ids + [item['question_id']]
                or item.get('depends_on_question_ids', ids) != ids):
            raise ValueError(f'{pid}: incompatible earlier work for {label}')
        item['depends_on_question_ids'] = ids
        if pid == 'OCR_J249_2022_JUNE_01' and label == '17(c)(iii)':
            if item['content']['question_html'] not in ('', POWER_NOTE):
                raise ValueError('Recheck the reference note for 17(c)(iii)')
            item['content']['question_html'] = POWER_NOTE

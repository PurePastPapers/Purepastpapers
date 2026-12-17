"""Edition checks for OCR's paired Literature tasks, shared marks and instructions."""
import json
from pathlib import Path

REVIEWS = json.loads(Path(__file__).with_name('reviewed_written.json').read_text())


def review_for(pid, source_sha, scheme_sha):
    edition = REVIEWS.get(pid)
    if not edition:
        return {}
    if (source_sha, scheme_sha) != (edition['qp'], edition['ms']):
        raise ValueError(f'{pid}: verify the new OCR edition before using these boundaries')
    return edition['units']


def apply(questions, rows, points, question_url):
    pending = set(rows)
    for i, q in enumerate(questions):
        stem = q['question_id'][len(q['paper_id']) + 1:]
        if stem not in rows:
            continue
        row = rows[stem]
        pending.remove(stem)
        if q['marks'] != row['marks'] or int(q['question_number']) != row['n']:
            raise ValueError(f'{stem}: unexpected question number or marks')
        q['part_label'] = row['label']
        q['primary_spec_points'] = [points[row['point']]]
        q['scheme_scope'] = 'full_question' if row.get('shared') else 'part'
        q['provenance'].update(extraction_version='ocr-paired-tasks-1',
                               tag_review='source_reviewed', tag_basis='Printed subtask and assessment grid')
        if 'title' in row:
            q['study_option'] = row['title']
            q['assessment_section'] = row['task']
            if 'poems' in row:
                q['named_poems'] = row['poems']
            if row['label'].endswith('(b)'):
                # 'Another' refers to the printed passage/poem, not a written response.
                url = question_url.split('#')[0] + '#page=' + str(row['qp'][0]['page'])
                q.setdefault('context', {})['full_question_pdf_url'] = url
        if row.get('missing'):
            q['include_in_custom_pool'] = False
            q.setdefault('context', {})['required_stimulus_unavailable'] = (
                f"OCR has removed required material from the {row['title']} extract question for copyright reasons."
            )
        if row.get('link'):
            previous = questions[i - 1]
            if not i or q['parent_question_id'] != previous['parent_question_id']:
                raise ValueError(f'{stem}: expected the corresponding earlier response')
            q['depends_on_question_ids'] = [previous['question_id']]
            if row['link'] == 'writing':
                q.setdefault('context', {})['spag_for_question_id'] = previous['question_id']
    if pending:
        raise ValueError(f'Missing reviewed OCR questions: {sorted(pending)}')


def complete_paper(paper, questions, assets, question_pdf, slug, render):
    """Restore verified options and attach the original passage to independent starting parts."""
    pid = paper['paper_id']
    review = REVIEWS[pid]
    if review.get('depth_studies'):
        # OCR J198 June 2023 has no section headings in the parsed question rows.
        # Common Section A (60), then one complete 45-mark depth study.
        options = []
        for lo, hi in review['depth_studies']:
            group = [q for q in questions if lo <= int(q['question_number']) <= hi]
            if sum(q['marks'] for q in group) != 45:
                raise ValueError(f'{pid}: incomplete depth study')
            options.append([q['question_id'] for q in group])
        paper.update(choice_groups=[options], choice_choose=[1])
    if review.get('source_booklet') and paper.get('insert_pdf_url') != review['source_booklet']:
        raise ValueError(f'{pid}: recheck the linked design insert')
    for n, passage in enumerate(review.get('passages', []), 1):
        name = f'Passage{n}.webp'
        if render:
            assets[name] = render(question_pdf, [passage['region']])
        for q in questions:
            # The opening task already has the full passage above it.
            if not passage['start'] < int(q['question_number']) <= passage['end']:
                continue
            q.setdefault('context', {}).setdefault('intros', []).append({
                'image_url': f'assets/{slug}/{pid}/{name}', 'label': f'Passage {n} and vocabulary'
            })
            q['provenance']['passage_regions'] = [passage['region']]


def reuse_unchanged_images(data, slug, pid, questions, assets):
    """Keep compacted WebP bytes of untouched neighbouring questions in a reviewed repair.

    A review can cover a single task in a large pack. Recompressing the other
    questions unnecessarily breaks the image checksums in existing saved tests.
    Require the same edition, precise source rectangles and stored digest.
    """
    import base64
    import hashlib
    pack = data / 'packs' / slug / f'{pid}.json'
    catalogue = data / f'{slug}-assets' / f'{pid}.json'
    if not pack.exists() or not catalogue.exists():
        return
    older = {q['question_id']: q for q in json.loads(pack.read_text())['questions']}
    stored = json.loads(catalogue.read_text())['assets']
    for q in questions:
        key = q['question_id'][len(pid) + 1:]
        if key in REVIEWS[pid]['units']:
            continue
        previous = older.get(q['question_id'], {}).get('provenance', {})
        for suffix, sha, field in (('.webp', 'question_paper_sha256', 'question_regions'),
                                   ('_scheme.webp', 'mark_scheme_sha256', 'scheme_regions')):
            name = key + suffix
            if name not in assets or name not in stored or not previous.get(field):
                continue
            if all(previous.get(k) == q['provenance'].get(k) for k in (sha, field)):
                raw = base64.b64decode(stored[name]['base64'], validate=True)
                if hashlib.sha256(raw).hexdigest() != stored[name]['sha256']:
                    raise ValueError(f'{pid}: invalid image checksum {name}')
                assets[name] = raw

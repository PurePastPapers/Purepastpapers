#!/usr/bin/env python3
"""Build Pearson 9SP0/01 packs only from an explicitly reviewed region manifest.

A manifest describes one complete paper, with independently scored units, shared
question context and exact scheme crops. Coordinates are PDF page fractions in
[top-left x, top-left y, bottom-right x, bottom-right y] order; pages are 1-based.
This tool never infers question boundaries, marks, audio cues or review status.
The source files must match SHA-256 values recorded in the publisher inventory.
"""
import argparse
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/boards/common'))
from packs import write_pack

SID = 'EDX_ALEVEL_SPAN_9SP0'
SKILLS = {'listening': 'EDX_SPAN_9SP0_LISTENING',
          'reading': 'EDX_SPAN_9SP0_READING',
          'translation': 'EDX_SPAN_9SP0_ENGLISH'}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_source(source, cache, inventory):
    name = source['file_name']
    if Path(name).name != name:
        raise ValueError('source filename must not contain directories')
    record = next((r for r in inventory['records'] if r.get('file_name') == name
                   and r.get('url') == source['url'] and r.get('sha256') == source['sha256']
                   and r.get('availability') == 'verified_public_pdf'), None)
    if not record:
        raise ValueError(f'{name}: no exact verified public source inventory match')
    path = cache / name
    if digest(path) != source['sha256']:
        raise ValueError(f'{name}: source hash mismatch')
    return fitz.open(path)


def crop(doc, regions):
    if not regions:
        raise ValueError('empty crop')
    pieces = []
    for r in regions:
        page_number, box = r['page'], r['bbox']
        if not isinstance(page_number, int) or not 1 <= page_number <= len(doc):
            raise ValueError('invalid source page')
        if len(box) != 4 or not all(isinstance(n, (int, float)) and 0 <= n <= 1 for n in box):
            raise ValueError('invalid normalized crop')
        x0, y0, x1, y1 = box
        if x0 >= x1 or y0 >= y1:
            raise ValueError('empty or inverted crop')
        p = doc[page_number - 1]
        rect = fitz.Rect(x0*p.rect.width, y0*p.rect.height, x1*p.rect.width, y1*p.rect.height)
        pix = p.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), clip=rect, alpha=False)
        pieces.append(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
    image = Image.new('RGB', (max(p.width for p in pieces), sum(p.height for p in pieces) + 12*(len(pieces)-1)), 'white')
    y = 0
    for piece in pieces:
        image.paste(piece, (0, y)); y += piece.height + 12
    stream = io.BytesIO(); image.save(stream, format='WEBP', lossless=True)
    return stream.getvalue()


def build(review, inventory, cache, repo):
    if (review.get('review_status') != 'visually_reviewed' or not review.get('reviewer')
            or review.get('reviewer_type') not in ('human', 'model')):
        raise ValueError('paper requires explicit visual review and reviewer')
    p = review['paper']
    pid = p['paper_id']
    if not re.fullmatch(r'EDX_9SP0_(?:\d{4}_(?:JUNE|OCTOBER|NOVEMBER)|SAMPLE)_01', pid):
        raise ValueError('invalid paper ID')
    if p['total_marks'] != 80 or p['duration_minutes'] != 120:
        raise ValueError('9SP0/01 must have 80 marks and 120 minutes')
    src, scheme = review['question_source'], review['scheme_source']
    for source in (src, scheme):
        if source.get('runtime_url'):
            runtime = Path(source['runtime_url'])
            if runtime.is_absolute() or '..' in runtime.parts or not str(runtime).startswith('assets/pdf/edexcel-spanish/'):
                raise ValueError('invalid derived sample PDF path')
            if digest(repo / runtime) != source.get('runtime_sha256'):
                raise ValueError('derived sample PDF hash mismatch')
    qp, ms = load_source(src, cache, inventory), load_source(scheme, cache, inventory)
    units = review['units']
    if not units or sum(u['marks'] for u in units) != p['verified_marks']:
        raise ValueError('units must match explicitly reviewed marks')
    if p['verified_marks'] > p['total_marks']:
        raise ValueError('reviewed marks exceed paper total')
    assets, questions = {}, []
    prefix = f'assets/edexcelspanish/{pid}/'

    def image(name, doc, regions):
        if name in assets:
            raise ValueError('duplicate crop name')
        assets[name] = crop(doc, regions)
        return prefix + name

    for u in units:
        suffix = u['id_suffix']
        if not re.fullmatch(r'Q\d{2}(?:_P[A-Z0-9]+)?', suffix):
            raise ValueError('invalid unit suffix')
        if u['skill'] not in SKILLS or u['marks'] <= 0:
            raise ValueError('invalid skill or marks')
        if u.get('review_status') != 'visually_reviewed' or not u.get('scheme_scope') in ('part', 'full_question'):
            raise ValueError(f'{suffix}: unit and exact scheme scope require visual review')
        resources = u.get('official_resources', [])
        if any(r.get('kind') == 'transcript' for r in resources):
            raise ValueError('listening transcript cannot be exposed as a test resource')
        for r in resources:
            if r.get('kind') == 'audio' and not any(
                entry.get('url') == r.get('url') and entry.get('kind') == 'listening_audio'
                and entry.get('availability') in ('verified_public_mp3', 'verified_public_wav')
                for entry in inventory['records']
            ):
                raise ValueError(f'{suffix}: audio is not verified public in inventory')
        for r in resources:
            if r.get('kind') == 'audio_archive' and not any(
                entry.get('url') == r.get('url') and entry.get('kind') == 'sample_audio'
                and entry.get('availability') == 'verified_public_zip' for entry in inventory['records']
            ):
                raise ValueError(f'{suffix}: audio archive is not verified public in inventory')
        if u['skill'] == 'listening' and not any(r.get('kind') in ('audio', 'audio_archive') and r.get('url') for r in resources):
            raise ValueError(f'{suffix}: listening audio or verified downloadable archive is required')
        for r in resources:
            if r.get('kind') == 'audio' and ((r.get('start_seconds') is None) != (r.get('end_seconds') is None)):
                raise ValueError('audio cue must have both bounds or neither')
            if r.get('start_seconds') is not None and not 0 <= r['start_seconds'] < r['end_seconds']:
                raise ValueError('invalid audio bounds')
        context = {'full_question_pdf_url': src.get('runtime_url', src['url']), 'full_scheme_pdf_url': scheme.get('runtime_url', scheme['url'])}
        if resources:
            context['official_resources'] = resources
        if u.get('stem_regions'):
            context['stem_image_url'] = image(suffix + '_stem.webp', qp, u['stem_regions'])
        content = {'question_html': '<p><small>Source: Pearson and its licensors.</small></p>',
                   'question_image_url': image(suffix + '.webp', qp, u['question_regions']),
                   'mark_scheme_image_url': image(suffix + '_scheme.webp', ms, u['scheme_regions'])}
        q = {'question_id': f'{pid}_{suffix}', 'paper_id': pid, 'subject_id': SID,
             'source_type': 'real_past_paper', 'is_sample': False,
             'is_official_sample': bool(p.get('is_official_sample')), 'board': 'Edexcel',
             'level': 'A-Level', 'subject': 'Spanish', 'spec_code': '9SP0', 'qualification_code': '9SP0',
             'is_as': False, 'subject_category': 'Languages', 'year': p.get('year'), 'series': p['series'],
             'component': '9SP0/01', 'question_number': u['question_number'], 'marks': u['marks'],
             'estimated_minutes': max(1, round(u['marks'] * 1.5)), 'difficulty': 'medium',
             'section': u['section'], 'primary_spec_points': [SKILLS[u['skill']]],
             'crossover_spec_points': u.get('themes', []), 'preview_text': u['title'],
             'include_in_custom_pool': True, 'content': content, 'context': context,
             'scheme_scope': u['scheme_scope'], 'scheme_question_number': u['scheme_question_number'],
             'provenance': {'reviewer_type': review['reviewer_type'], 'review_status': 'visually_reviewed',
                'reviewer': review['reviewer'], 'question_source_sha256': src['sha256'],
                'scheme_source_sha256': scheme['sha256'], 'question_source_url': src['url'],
                'scheme_source_url': scheme['url'], 'source_regions': u['question_regions'],
                'scheme_regions': u['scheme_regions'], 'credit': 'Pearson and its licensors.'}}
        if u.get('parent_suffix'):
            q['parent_question_id'] = f"{pid}_{u['parent_suffix']}"
            q['part_label'] = u['part_label']
        if u.get('scheme_source_note'):
            q['provenance']['scheme_source_note'] = u['scheme_source_note']
        if u.get('transcript_source_url'):
            q['provenance']['transcript_source_url'] = u['transcript_source_url']
        if u['skill'] == 'translation':
            q['translation_direction'] = 'es-en'; q['response_language'] = 'English'
        else:
            q['response_language'] = u.get('response_language', 'Spanish')
        questions.append(q)
    paper = {'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': SID,
             'board': 'Edexcel', 'level': 'A-Level', 'subject': 'Spanish', 'spec_code': '9SP0',
             'qualification_code': '9SP0', 'is_as': False, 'year': p.get('year'), 'series': p['series'],
             'paper_code': 'P1', 'component': '9SP0/01', 'official_paper_code': '9SP0/01', 'tier': None,
             'is_official_sample': bool(p.get('is_official_sample')), 'title': p['title'],
             'total_marks': 80, 'duration_minutes': 120, 'question_ids': [q['question_id'] for q in questions],
             'full_paper_pdf_url': src.get('runtime_url', src['url']), 'full_mark_scheme_pdf_url': scheme.get('runtime_url', scheme['url']),
             'official_source_url': inventory['publisher_catalogue'], 'catalogue_verified': True,
             'catalogue_generated': False, 'verified_question_marks': p['verified_marks'],
             'question_bank_scope': 'complete' if p['verified_marks'] == p['total_marks'] else 'partial'}
    return write_pack('edexcelspanish', paper, questions, assets, repo=repo)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--review', type=Path, required=True)
    ap.add_argument('--inventory', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--repo', type=Path, default=ROOT)
    args = ap.parse_args()
    print(json.dumps(build(json.loads(args.review.read_text()), json.loads(args.inventory.read_text()), args.cache, args.repo)))


if __name__ == '__main__':
    main()

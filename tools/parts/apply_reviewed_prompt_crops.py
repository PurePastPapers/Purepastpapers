#!/usr/bin/env python3
"""Replay a reviewed prompt and context crop ledger against packaged assets.

Run from the repository root with
python -m tools.parts.apply_reviewed_prompt_crops LEDGER [--check].
"""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

from tools.boards.common.answer_space import apply_answer_space, apply_answer_space_crop


def read(path):
    return json.loads(path.read_text())


def context_references(units, path):
    for unit in units.values():
        context = unit.get('context') or {}
        if context.get('full_question_image_url') == path:
            yield unit, 'full'
        embedded = re.findall(r'data-math-image=["\']([^"\']+)["\']', context.get('shared_stem_html') or '')
        if path == context.get('stem_image_url') or path in embedded:
            yield unit, 'stem'


def apply_context_assets(assets, units, review, slug, paper_id):
    for name, crop in review.get('context_assets', {}).items():
        if not re.fullmatch(r'[A-Za-z0-9_-]+\.webp', name):
            raise ValueError(f'Invalid context asset name {name}')
        path = f'assets/{slug}/{paper_id}/{name}'
        references = list(context_references(units, path))
        actual = sorted((unit['question_id'], role) for unit, role in references)
        expected = sorted((entry['question_id'], entry['role']) for entry in crop['references'])
        if not actual or actual != expected:
            raise ValueError(f'{path}: reviewed context references changed')
        if any(unit['provenance']['question_source_sha256'] != review['question_source_sha256']
               for unit, _ in references):
            raise ValueError(f'{path}: official question source changed')
        if any(path in (unit.get('content') or {}).values() for unit in units.values()):
            raise ValueError(f'{path}: context-only recipe targets a scored or scheme asset')
        assets[name] = apply_answer_space_crop(assets[name], crop)
        for unit, role in references:
            if role == 'stem':
                # Saved tests pin stems, while the optional whole-question view is supplemental.
                unit['provenance'].setdefault('reviewed_context_crops', {})[name] = crop['result_sha256']


def prepare(pack_path, review):
    _, _, slug, filename = pack_path.parts
    catalogue_path = Path('data', f'{slug}-assets', filename)
    pack = read(pack_path)
    catalogue = read(catalogue_path)
    units = {unit['question_id']: unit for unit in pack['questions']}
    assets = catalogue['assets']
    paper, = pack['papers']
    if pack_path.stem != paper['paper_id'] or catalogue['paper_id'] != paper['paper_id']:
        raise ValueError(f'{pack_path}: catalogue and paper do not match')
    if (paper['full_paper_pdf_url'], paper['full_mark_scheme_pdf_url']) != (
        review['question_source_url'], review['scheme_source_url']
    ):
        raise ValueError(f'{pack_path}: official source URLs changed')
    for identifier, crop in review['questions'].items():
        unit = units[identifier]
        provenance = unit['provenance']
        scheme = assets[Path(unit['content']['mark_scheme_image_url']).name]
        scheme_digest = hashlib.sha256(base64.b64decode(scheme['base64'], validate=True)).hexdigest()
        if (
            scheme_digest != scheme['sha256']
            or scheme_digest != crop['scheme_asset_sha256']
            or provenance['scheme_source_sha256'] != review['scheme_source_sha256']
            or provenance['scheme_regions'] != crop['scheme_regions']
        ):
            raise ValueError(f'{identifier}: scheme bytes or exact source regions changed')
    apply_answer_space(assets, units, review)
    apply_context_assets(assets, units, review, slug, paper['paper_id'])
    return (
        (pack_path, json.dumps(pack, indent=2, ensure_ascii=False) + '\n'),
        (catalogue_path, json.dumps(catalogue, separators=(',', ':')) + '\n'),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', type=Path)
    parser.add_argument('--check', action='store_true', help='Verify the reviewed result is already applied')
    args = parser.parse_args()
    reviews = read(args.ledger)['packs']
    updates = []
    for path, review in reviews.items():
        pack_path = Path(path)
        if (
            len(pack_path.parts) != 4
            or pack_path.parts[:2] != ('data', 'packs')
            or '..' in pack_path.parts
            or pack_path.suffix != '.json'
        ):
            raise ValueError(f'Invalid pack path {path}')
        updates.extend(prepare(pack_path, review))
    for path, content in updates:
        if path.read_text() == content:
            continue
        if args.check:
            raise ValueError(f'{path}: reviewed crop has not been applied')
        path.write_text(content)
    print(f"Verified {sum(len(r['questions']) + len(r.get('context_assets', {})) for r in reviews.values())} crops across {len(reviews)} papers")


if __name__ == '__main__':
    main()

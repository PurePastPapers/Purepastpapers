#!/usr/bin/env python3
"""Verify the reviewed Film packs without rewriting them.

Optional --sources points to <paper_id>_q.pdf and <paper_id>_ms.pdf files.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / 'data/imports/film/reviewed-pack-hashes.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(sources=None):
    manifest = json.loads(MANIFEST.read_text())
    expected = manifest['packs']
    paths = {p.name: p for p in (ROOT / 'data/packs/film').glob('*.json')}
    if set(paths) != set(expected):
        raise ValueError('Film pack filenames differ from reviewed manifest')
    count = 0
    for name, expected_hash in expected.items():
        path = paths[name]
        if digest(path) != expected_hash:
            raise ValueError(f'{name}: reviewed pack hash mismatch')
        pack = json.loads(path.read_text())
        paper_id = pack['papers'][0]['paper_id']
        for q in pack['questions']:
            count += 1
            if '<h4>Official indicative content</h4>' not in q['content']['mark_scheme_html']:
                raise ValueError(f"{q['question_id']}: missing indicative content")
            if sources:
                for kind, key in [('q', 'question_source_sha256'), ('ms', 'scheme_source_sha256')]:
                    file = sources / f'{paper_id}_{kind}.pdf'
                    if digest(file) != q['provenance'][key]:
                        raise ValueError(f'{file.name}: source hash mismatch')
    if count != 126:
        raise ValueError(f'Expected 126 questions, got {count}')
    return len(paths), count



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    try:
        packs, questions = verify(args.sources)
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f'Film verification failed: {exc}') from exc
    print(f'Verified {packs} Film packs and {questions} questions' + (' and their source PDFs' if args.sources else ''))

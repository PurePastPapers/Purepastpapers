"""Verify the pinned Eduqas GCSE Food written paper and scheme sources.

Downloads stay in a caller-supplied cache; this does not generate student assets.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlretrieve

import fitz

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / 'data/imports/gcsefood/sources.json'
ROLES = {'question_paper', 'question_paper_alias', 'mark_scheme'}


def check(source, paper, cache):
    url = source['url']
    path = cache / (sha256(url.encode()).hexdigest() + '.pdf')
    if not path.exists():
        urlretrieve(url, path)
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != source['sha256']:
        raise ValueError(f'{paper["series"]} {source["role"]}: source hash changed: {digest}')
    with fitz.open(path) as doc:
        if len(doc) != source['pdf_pages']:
            raise ValueError(f'{paper["series"]} {source["role"]}: page count changed')
        start, end = source.get('pdf_page_range_1_based', [1, len(doc)])
        if not 1 <= start <= end <= len(doc):
            raise ValueError(f'{paper["series"]} {source["role"]}: invalid page range')
        cover = ' '.join(doc[start - 1].get_text().upper().split())
        if 'FOOD PREPARATION' not in cover or 'NUTRITION' not in cover:
            raise ValueError(f'{paper["series"]} {source["role"]}: unexpected cover')
        if paper['series'] == 'specimen':
            if 'COMPONENT 1' not in cover or ('MARK SCHEME' not in cover and source['role'] == 'mark_scheme'):
                raise ValueError('Unexpected specimen boundary')
        else:
            year = paper['series'][:4]
            if year not in cover or 'C560UA0-1' not in cover.replace(' ', ''):
                raise ValueError(f'{paper["series"]} {source["role"]}: unexpected series or code')
            if source['role'] == 'mark_scheme':
                season = 'SUMMER' if paper['series'].endswith('june') else 'AUTUMN'
                if 'MARKING SCHEME' not in cover or season not in cover:
                    raise ValueError(f'{paper["series"]}: unexpected scheme cover')
    return {'series': paper['series'], 'role': source['role'], 'sha256': digest,
            'pages': source['pdf_pages'], 'page_range_1_based': [start, end]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-dir', required=True, type=Path)
    args = parser.parse_args()
    args.cache_dir.mkdir(parents=True, exist_ok=True)
    inventory = json.loads(INVENTORY.read_text())
    results = [check(source, paper, args.cache_dir)
               for paper in inventory['papers'] for source in paper['sources']
               if source['role'] in ROLES and source.get('sha256')]
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Turn the Pearson listing (data/imports/edxigfpm/inventory.json) into the 4PM1 paper inventory.

Each public booklet gets a stable paper id EDX_4PM1_<year>_<SERIES>_<component>, paper number, official marks (100) and duration (2 hours; both papers allow a calculator).
Variant "R" papers (01R and 02R) are separate sittings with their own scheme and keep
their own component code. With --cache the question paper and mark scheme are downloaded into
DIR as <paper_id>__question_paper.pdf / __mark_scheme.pdf and their SHA-256 recorded.

    python3 tools/igcsefpm/inventory.py --cache DIR [--only PAPER_ID]
"""
import argparse, hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTING = ROOT / 'data/imports/edxigfpm/inventory.json'
OUT = ROOT / 'data/imports/edxigfpm/papers.json'


def fetch(url, path):
    if not path.exists() or path.read_bytes()[:5] != b'%PDF-':
        subprocess.run(['curl', '-sS', '--fail', '--retry', '3', '-m', '180', '-o', str(path), url], check=True)
    data = path.read_bytes()
    if data[:5] != b'%PDF-':
        raise ValueError(f'not a PDF: {url}')
    return hashlib.sha256(data).hexdigest(), len(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--only', action='append')
    args = cli.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    old = {p['paper_id']: p for p in json.loads(OUT.read_text())['papers']} if OUT.exists() else {}
    papers = []
    for row in json.loads(LISTING.read_text())['papers']:
        if row['status'] != 'public' or row['year'] < 2018:
            continue
        comp = row['component']
        pid = f"EDX_4PM1_{row['year']}_{row['series'].upper()}_{comp}"
        variant = 'standard' if len(comp) == 2 else 'variant R'
        rec = old.get(pid) or {}
        docs = rec.get('documents') or {}
        if not args.only or pid in args.only:
            reviewed_report = docs.get('examiner_report')
            docs = {}
            for kind, urls in (('question_paper', row['question_paper']), ('mark_scheme', row['mark_scheme'])):
                sha, size = fetch(urls[0], args.cache / f'{pid}__{kind}.pdf')
                docs[kind] = {'availability': 'verified_public_pdf', 'url': urls[0], 'sha256': sha, 'bytes': size}
            # Pearson catalogues the combined 01R/02R report under 02R.
            # Retain the verified 01R mapping recorded in the paper manifest.
            if pid == 'EDX_4PM1_2019_JUNE_01R' and reviewed_report:
                docs['examiner_report'] = reviewed_report
            elif row['examiner_report']:
                docs['examiner_report'] = {'availability': 'verified_public_pdf', 'url': row['examiner_report'][0]}
        papers.append({'paper_id': pid, 'qualification_code': '4PM1', 'year': row['year'], 'series': row['series'],
                       'component': comp, 'assessment_paper': str(int(comp[:2])),
                       'component_title': f"Paper {int(comp[:2])}" + (' · variant R' if variant != 'standard' else ''),
                       'calculator': True, 'variant': variant, 'max_marks': 100, 'duration_minutes': 120,
                       'documents': docs})
    OUT.write_text(json.dumps({'qualification': 'Pearson Edexcel International GCSE Further Pure Mathematics (4PM1)',
                               'papers': papers}, indent=1) + '\n')
    print(len(papers), 'papers;', sum(bool(p['documents']) for p in papers), 'with verified sources')


if __name__ == '__main__':
    main()

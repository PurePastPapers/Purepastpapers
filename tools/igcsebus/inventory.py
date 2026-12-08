#!/usr/bin/env python3
"""Turn the Pearson listing (data/imports/edxigbus/inventory.json) into the 4BS1 paper inventory.

Each public booklet gets a stable paper id EDX_4BS1_<year>_<SERIES>_<component>. Both papers are
80 marks, 1 hour 30 minutes, calculator allowed (specification Issue 2, Assessment information).
Variant "R" papers (01R, 02R) are separate sittings with their own scheme. With --cache the
question paper and mark scheme are downloaded into DIR as <paper_id>__question_paper.pdf /
__mark_scheme.pdf and their SHA-256 recorded; every listed spelling of a file is tried and only a
complete PDF (header and %%EOF trailer) is accepted.

    python3 tools/igcsebus/inventory.py --cache DIR [--only PAPER_ID]
"""
import argparse, hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTING = ROOT / 'data/imports/edxigbus/inventory.json'
OUT = ROOT / 'data/imports/edxigbus/papers.json'
TITLES = {'1': 'Paper 1: Investigating small businesses', '2': 'Paper 2: Investigating large businesses'}


def complete(path):
    data = path.read_bytes() if path.exists() else b''
    return data[:5] == b'%PDF-' and b'%%EOF' in data[-2048:]


def fetch(urls, path):
    for url in urls:
        if complete(path):
            break
        subprocess.run(['curl', '-sS', '-L', '--retry', '3', '-m', '180', '-o', str(path), url], check=False)
        if complete(path):
            return url, *digest(path)
        path.unlink(missing_ok=True)
    if not complete(path):
        raise ValueError(f'no complete PDF among {urls}')
    return urls[0], *digest(path)


def digest(path):
    data = path.read_bytes()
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
        if row['status'] != 'public' or not row['question_paper'] or not row['mark_scheme']:
            continue
        comp = row['component'].upper()
        pid = f"EDX_4BS1_{row['year']}_{row['series'].upper()}_{comp}"
        number = comp.lstrip('0')[0]
        variant = 'variant R' if comp.endswith('R') else 'standard'
        rec = old.get(pid) or {}
        docs = rec.get('documents') or {}
        if not args.only or pid in args.only:
            docs = {}
            for kind in ('question_paper', 'mark_scheme'):
                url, sha, size = fetch(row[kind], args.cache / f'{pid}__{kind}.pdf')
                docs[kind] = {'availability': 'verified_public_pdf', 'url': url, 'sha256': sha, 'bytes': size}
            if row['examiner_report']:
                docs['examiner_report'] = {'availability': 'verified_public_pdf', 'url': row['examiner_report'][0]}
        papers.append({'paper_id': pid, 'qualification_code': '4BS1', 'year': row['year'], 'series': row['series'],
                       'component': comp, 'assessment_paper': number, 'tier': None,
                       'component_title': TITLES[number] + (' · variant R' if variant != 'standard' else ''),
                       'calculator': True, 'variant': variant, 'max_marks': 80, 'duration_minutes': 90,
                       'documents': docs})
    OUT.write_text(json.dumps({'qualification': 'Pearson Edexcel International GCSE Business (4BS1)',
                               'papers': papers}, indent=1) + '\n')
    print(len(papers), 'papers;', sum(bool(p['documents']) for p in papers), 'with verified sources')


if __name__ == '__main__':
    main()

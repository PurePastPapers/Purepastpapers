#!/usr/bin/env python3
"""Turn the Pearson listing (data/imports/edxialmaths/inventory.json) into the IAL Mathematics paper inventory.

One booklet per unit sitting: paper id EDX_IAL_<UNIT>_<year>_<SERIES>[_R], e.g.
EDX_IAL_P1_2024_JUNE (WMA11/01) and EDX_IAL_P1_2024_JUNE_R (WMA11/01R, a separate sitting
with its own scheme). Every unit paper is 75 marks, 1 hour 30 minutes, calculator allowed
(specification Issue 3, unit assessment information). With --cache the question paper and
mark scheme are downloaded into DIR as <paper_id>__question_paper.pdf / __mark_scheme.pdf
and their SHA-256 recorded.

    python3 tools/ialmaths/inventory.py --cache DIR [--only PAPER_ID ...] [--unit P1 ...]
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTING = ROOT / 'data/imports/edxialmaths/inventory.json'
OUT = ROOT / 'data/imports/edxialmaths/papers.json'
UNITS = {'WMA11': ('P1', 'Pure Mathematics 1'), 'WMA12': ('P2', 'Pure Mathematics 2'),
         'WMA13': ('P3', 'Pure Mathematics 3'), 'WMA14': ('P4', 'Pure Mathematics 4'),
         'WME01': ('M1', 'Mechanics 1'), 'WST01': ('S1', 'Statistics 1'),
         'WDM11': ('D1', 'Decision Mathematics 1')}


def complete(path):
    """A whole PDF: header present and an end-of-file marker near the end (a cut-off
    transfer still starts with %PDF- but has no trailer, "No /Root object")."""
    if not path.exists():
        return False
    data = path.read_bytes()
    return data[:5] == b'%PDF-' and b'%%EOF' in data[-2048:]


def fetch(url, path):
    for _ in range(4):  # Pearson's CDN now and then answers with an empty or cut-off body
        if complete(path):
            break
        path.unlink(missing_ok=True)
        subprocess.run(['curl', '-sS', '--fail', '--retry', '3', '-m', '180', '-o', str(path), url], check=False)
    data = path.read_bytes() if path.exists() else b''
    if not complete(path):
        raise ValueError(f'not a complete PDF: {url}')
    return hashlib.sha256(data).hexdigest(), len(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--only', action='extend', nargs='+')
    cli.add_argument('--unit', action='extend', nargs='+', help='download only these units (P1, M1 ...)')
    args = cli.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    old = {p['paper_id']: p for p in json.loads(OUT.read_text())['papers']} if OUT.exists() else {}
    papers = []
    for row in json.loads(LISTING.read_text())['papers']:
        if row['status'] != 'public':
            continue
        unit, name = UNITS[row['unit']]
        variant = 'variant R' if row['component'].endswith('R') else 'standard'
        pid = f"EDX_IAL_{unit}_{row['year']}_{row['series'].upper()}" + ('_R' if variant != 'standard' else '')
        rec = old.get(pid) or {}
        docs = rec.get('documents') or {}
        wanted = (not args.only or pid in args.only) and (not args.unit or unit in args.unit)
        if wanted and (args.only or args.unit):
            docs = {}
            try:
                for kind, urls in (('question_paper', row['question_paper']), ('mark_scheme', row['mark_scheme'])):
                    # The listing can hold two spellings of one file (WMA11_01_que_..., wma11-01-que-...);
                    # one of them may redirect to Pearson's 404 page.
                    for url in urls:
                        try:
                            sha, size = fetch(url, args.cache / f'{pid}__{kind}.pdf')
                            docs[kind] = {'availability': 'verified_public_pdf', 'url': url, 'sha256': sha, 'bytes': size}
                            break
                        except ValueError as error:
                            last = error
                    else:
                        raise last
                if row['examiner_report']:
                    docs['examiner_report'] = {'availability': 'listed', 'url': row['examiner_report'][0]}
            except ValueError as error:
                # Listed by Pearson but every spelling of the file redirects to its 404 page.
                print(pid, 'download failed:', error)
                docs = {}
                rec = {**rec, 'source_status': 'listed_but_not_served'}
        papers.append({'paper_id': pid, 'qualification_code': 'YMA01', 'unit': unit, 'unit_code': row['unit'],
                       'year': row['year'], 'series': row['series'], 'component': row['component'],
                       'component_title': f'{unit}: {name}' + (' · variant R' if variant != 'standard' else ''),
                       'calculator': True, 'variant': variant, 'max_marks': 75, 'duration_minutes': 90,
                       'documents': docs,
                       'source_status': 'verified_public_pdf' if docs else rec.get('source_status', 'not_downloaded')})
    papers.sort(key=lambda p: (list(UNITS.values()).index(next(v for v in UNITS.values() if v[0] == p['unit'])),
                               p['year'], p['series'], p['variant']))
    OUT.write_text(json.dumps({'qualification': 'Pearson Edexcel International Advanced Level Mathematics (YMA01)',
                               'papers': papers}, indent=1) + '\n')
    print(len(papers), 'papers;', sum(p['source_status'] == 'verified_public_pdf' for p in papers), 'with verified sources;',
          sum(p['source_status'] == 'listed_but_not_served' for p in papers), 'listed but not served')


if __name__ == '__main__':
    main()

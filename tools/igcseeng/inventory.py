#!/usr/bin/env python3
"""Turn Pearson listings (data/imports/<slug>/inventory.json) into English paper inventories.

International GCSE English Language A (4EA1, modular 4XEA1) and English Literature (4ET1,
modular 4XET1). Paper ids: EDX_<QUAL>_<year>_<SERIES>_<component>, where the linear component
is 01/02 (01R/02R variant sittings) and the modular component is its unit code (4WEA1, 4WET2;
R for variant sittings). Marks and durations are as printed on each paper ("TOTAL FOR PAPER", "Time:"), else from the
specifications (4EA1 Issue 7, 4ET1 Issue 3, 4XEA1 and 4XET1 Issue 2). With --cache the question paper and mark scheme are
downloaded into DIR/<slug>/ and their SHA-256 recorded; every listed spelling of a file is
tried and only a complete PDF (header and %%EOF trailer) is accepted.

    python3 tools/igcseeng/inventory.py --cache DIR [--qual 4EA1 ...] [--only PAPER_ID]
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANG = {'1': ('Paper 1: Non-fiction Texts and Transactional Writing', 90, 135),
        '2': ('Paper 2: Poetry and Prose Texts and Imaginative Writing', 60, 90)}
LIT = {'1': ('Paper 1: Poetry and Modern Prose', 90, 120),
       '2': ('Paper 2: Modern Drama and Literary Heritage Texts', 60, 90)}
QUALS = {
    '4EA1': dict(slug='edxigenglang', name='English Language A (4EA1)', papers=LANG, modular=False),
    '4ET1': dict(slug='edxigenglit', name='English Literature (4ET1)', papers=LIT, modular=False),
    '4XEA1': dict(slug='edxigenglangmod', name='English Language A (Modular) (4XEA1)', papers=LANG, modular=True),
    '4XET1': dict(slug='edxigenglitmod', name='English Literature (Modular) (4XET1)', papers=LIT, modular=True),
}


def complete(path):
    data = path.read_bytes() if path.exists() else b''
    return data[:5] == b'%PDF-' and b'%%EOF' in data[-2048:]


def fetch(urls, path):
    for url in urls:
        if complete(path):
            break
        subprocess.run(['curl', '-sS', '-L', '--retry', '3', '-m', '180', '-o', str(path), url], check=False)
        if complete(path):
            data = path.read_bytes()
            return url, hashlib.sha256(data).hexdigest(), len(data)
        path.unlink(missing_ok=True)
    if not complete(path):
        raise ValueError(f'no complete PDF among {urls}')
    data = path.read_bytes()
    return urls[0], hashlib.sha256(data).hexdigest(), len(data)


def printed(path):
    """(total marks, minutes) as printed on the paper, or (None, None). The 2021 and 2022
    Literature Paper 1 sittings were adapted: 60 marks, 1 hour 20 minutes, no anthology section."""
    text = subprocess.run(['pdftotext', str(path), '-'], capture_output=True, text=True).stdout
    total = re.search(r'TOTAL FOR PAPER (?:IS |= )?(\d+) MARKS', text)
    time = re.search(r'(\d) hours?(?: (\d+) minutes)?', text)
    minutes = int(time.group(1)) * 60 + int(time.group(2) or 0) if time else None
    return (int(total.group(1)) if total else None), minutes


def build(qual, cache, only):
    cfg = QUALS[qual]
    listing = json.loads((ROOT / 'data/imports' / cfg['slug'] / 'inventory.json').read_text())
    out = ROOT / 'data/imports' / cfg['slug'] / 'papers.json'
    old = {p['paper_id']: p for p in json.loads(out.read_text())['papers']} if out.exists() else {}
    folder = cache / cfg['slug']
    folder.mkdir(parents=True, exist_ok=True)
    papers = []
    for row in listing['papers']:
        if row['status'] != 'public' or not row['question_paper'] or not row['mark_scheme']:
            continue
        variant = 'variant R' if row['component'].upper().endswith('R') else 'standard'
        if cfg['modular']:
            unit = row['unit'].upper()          # 4WEA1, 4WET2
            number = unit[-1]
            comp = unit + ('R' if variant != 'standard' else '')
        else:
            comp = row['component'].upper()     # 01, 02R
            number = comp.lstrip('0')[0]
        title, marks, minutes = cfg['papers'][number]
        qp = folder / f"EDX_{qual}_{row['year']}_{row['series'].upper()}_{comp}__question_paper.pdf"
        if qp.exists():
            total, time = printed(qp)
            marks, minutes = total or marks, time or minutes
        if cfg['modular']:
            title = title.replace('Paper', 'Unit')
        pid = f"EDX_{qual}_{row['year']}_{row['series'].upper()}_{comp}"
        docs = (old.get(pid) or {}).get('documents') or {}
        status = (old.get(pid) or {}).get('source_status', 'complete')
        if not only or pid in only:
            docs, status = {}, 'complete'
            try:
                for kind in ('question_paper', 'mark_scheme'):
                    url, sha, size = fetch(row[kind], folder / f'{pid}__{kind}.pdf')
                    docs[kind] = {'availability': 'verified_public_pdf', 'url': url, 'sha256': sha, 'bytes': size}
            except ValueError as error:
                docs, status = {}, f'download_failed: {error}'
                print(pid, status)
            if row.get('examiner_report'):
                docs['examiner_report'] = {'availability': 'verified_public_pdf', 'url': row['examiner_report'][0]}
        papers.append({'paper_id': pid, 'qualification_code': qual, 'year': row['year'], 'series': row['series'],
                       'component': comp, 'assessment_paper': number, 'tier': None,
                       'component_title': title + (' · variant R' if variant != 'standard' else ''),
                       'calculator': None, 'variant': variant, 'max_marks': marks, 'duration_minutes': minutes,
                       'source_status': status, 'documents': docs})
    papers.sort(key=lambda p: p['paper_id'])
    out.write_text(json.dumps({'qualification': f"Pearson Edexcel International GCSE {cfg['name']}",
                               'papers': papers}, indent=1) + '\n')
    print(qual, len(papers), 'papers;', sum(bool(p['documents']) for p in papers), 'with verified sources')


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--qual', action='append', choices=sorted(QUALS))
    cli.add_argument('--only', action='append')
    args = cli.parse_args()
    for qual in args.qual or sorted(QUALS):
        build(qual, args.cache, set(args.only or []))


if __name__ == '__main__':
    main()

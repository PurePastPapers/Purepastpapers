#!/usr/bin/env python3
"""Discover public Pearson Edexcel A-level exam-material PDFs by their published names.
Generalises tools/physics/discover.py to several specifications. HEAD requests only on
qualifications.pearson.com (no redirects, nothing under /secure/). Mark schemes and
examiner reports appear on results day; question papers are probed across the exam
window, nearest the last hit first. Every miss is recorded so absence is evidence.
Usage: alevel_discover.py --output data/imports/edexcel-alevel/discovery.json [--only 9CH0] [--listing]
  --listing  also read Pearson's public exam-materials listing (the Algolia servlet the course page
             calls) and fill any paper, mark scheme or report the date probes missed (older schemes
             were published the day before results day, e.g. 9CH0_01_rms_20180815.pdf).
"""
import argparse, concurrent.futures, datetime as dt, json, subprocess, urllib.parse
from pathlib import Path

ROOT = 'https://qualifications.pearson.com/content/dam/pdf/A-Level/'
SPECS = {
    '9CH0': ('Chemistry/2015', ['01', '02', '03']),
    '9BI0': ('Biology/2015', ['01', '02', '03']),
    '9PS0': ('Psychology/2015', ['01', '02', '03']),
    '9ST0': ('Statistics/2017', ['01', '02', '03']),
    '9FR0': ('French/2016', ['01', '02']),
    '9GN0': ('German/2016', ['01', '02']),
    '9MU0': ('Music/2016', ['03']),
}
SERIES = {2017: 'June', 2018: 'June', 2019: 'June', 2020: 'October', 2021: 'October', 2022: 'June',
          2023: 'June', 2024: 'June', 2025: 'June'}
RESULTS = {2017: '2017-08-17', 2018: '2018-08-16', 2019: '2019-08-15', 2020: '2020-12-17', 2021: '2022-01-13',
           2022: '2022-08-18', 2023: '2023-08-17', 2024: '2024-08-15', 2025: '2025-08-14'}
ALT_RESULTS = {2021: ['2021-12-16', '2022-01-12', '2022-01-14', '2022-01-20'], 2020: ['2020-12-16', '2021-01-14', '2021-01-21']}
LISTING = {'9CH0': 'al15-chemistry', '9BI0': 'al15-biology-b', '9PS0': 'al15-psychology', '9ST0': 'al17-statistics',
           '9FR0': 'al16-french', '9GN0': 'al16-german', '9MU0': 'al16-music'}
SERVLET = 'https://qualifications.pearson.com/services/pearson/algolia/GET.servlet?fq=category%3A%22Pearson-UK%3ASpecification-Code%2F{}%22'
KINDS = {'question_paper': ['que'], 'mark_scheme': ['rms', 'msc'], 'examiner_report': ['pef']}


def head(url):
    r = subprocess.run(['curl', '-sS', '-I', '-m', '25', '-o', '/dev/null', '-w', '%{http_code} %{content_type}', url],
                       capture_output=True, text=True)
    return r.stdout.strip()


def names(code, comp, kind, d):
    return [f'{code.lower()}-{comp}-{kind}-{d}.pdf', f'{code}_{comp}_{kind}_{d}.pdf']


def probe(cands, workers):
    for i in range(0, len(cands), workers * 3):
        batch = cands[i:i + workers * 3]
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            res = list(pool.map(head, batch))
        for u, r in zip(batch, res):
            if r.startswith('200') and 'pdf' in r:
                return u
    return None


def window(year, centre):
    a, b = (dt.date(year, 10, 1), dt.date(year, 11, 15)) if SERIES[year] == 'October' else (dt.date(year, 5, 8), dt.date(year, 6, 30))
    days = [a + dt.timedelta(n) for n in range((b - a).days + 1)]
    days.sort(key=lambda d: abs((d - centre).days))
    return [d.strftime('%Y%m%d') for d in days]


def from_listing(out, code):
    import re
    r = subprocess.run(['curl', '-sS', '--fail', '-m', '120', SERVLET.format(LISTING[code])], capture_output=True, text=True)
    if r.returncode:
        print(code, 'listing unavailable')
        return
    pat = re.compile(rf'^{code}[-_](\d\d)[-_](que|rms|msc|pef)[-_](\d{{8}})(?:_new)?\.pdf$', re.I)
    found = {}
    for rec in json.loads(r.stdout)['searchResults']['algoliaRecords']:
        url = rec['url']
        m = pat.match(url.rsplit('/', 1)[-1])
        if not m or rec.get('gating') or '/secure/' in url:
            continue
        comp, kind, d = m[1], m[2].lower(), m[3]
        year = int(d[:4])
        if kind != 'que' and int(d[4:6]) < 4:
            year -= 1  # October series schemes published the following January
        key = {'que': 'question_paper', 'rms': 'mark_scheme', 'msc': 'mark_scheme', 'pef': 'examiner_report'}[kind]
        prev = found.get((comp, year, key))
        if prev is None or (key == 'mark_scheme' and kind == 'rms'):
            found[(comp, year, key)] = 'https://qualifications.pearson.com' + urllib.parse.quote(urllib.parse.unquote(url))
    for (comp, year, key), url in found.items():
        rec = out.get(f'{code}_{comp}_{year}')
        if rec and rec.get(key, {}).get('status') != 'verified_public_pdf':
            rec[key] = {'url': url, 'status': 'verified_public_pdf', 'via': 'pearson_listing'}
            print(code, comp, year, key, url, '(listing)')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--only', nargs='*')
    p.add_argument('--workers', type=int, default=12)
    p.add_argument('--listing', action='store_true')
    a = p.parse_args()
    out = json.loads(a.output.read_text()) if a.output.exists() else {}
    if a.listing:
        for code in SPECS:
            if not a.only or code in a.only:
                from_listing(out, code)
        a.output.write_text(json.dumps(out, indent=1) + '\n')
        return
    for code, (folder, comps) in SPECS.items():
        if a.only and code not in a.only:
            continue
        base = ROOT + folder + '/Exam-materials/'
        last_qp = {}
        for year in SERIES:
            for comp in comps:
                rec = out.setdefault(f'{code}_{comp}_{year}', {'spec': code, 'component': comp, 'year': year, 'series': SERIES[year]})
                for kind, pre in KINDS.items():
                    if kind in rec:
                        continue
                    if kind == 'question_paper':
                        centre = last_qp.get(comp, dt.date(year, 10, 10) if SERIES[year] == 'October' else dt.date(year, 6, 8))
                        centre = centre.replace(year=year) if centre.year != year else centre
                        dates = window(year, centre)
                    else:
                        dates = [d.replace('-', '') for d in [RESULTS[year]] + ALT_RESULTS.get(year, [])]
                    cands = [base + n for d in dates for px in pre for n in names(code, comp, px, d)]
                    url = probe(cands, a.workers)
                    rec[kind] = {'url': url, 'status': 'verified_public_pdf'} if url else {'status': 'not_found', 'probes': len(cands)}
                    if url and kind == 'question_paper':
                        d = url[-12:-4]; last_qp[comp] = dt.date(int(d[:4]), int(d[4:6]), int(d[6:]))
                    print(code, comp, year, kind, url or 'not_found', flush=True)
                    a.output.parent.mkdir(parents=True, exist_ok=True)
                    a.output.write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Inventory public Pearson Edexcel International GCSE and International A level exam materials.

Reads Pearson's public past-paper search endpoint (the one tools/boards/edexcel/gcse_bank.py uses),
filtered by specification code. The endpoint returns at most 1,000 records with no paging, so the
IAL Mathematics listing is fetched per unit code. Gated, secure, modified (braille, large print,
"modified-papers") and Welsh files are left out and the gated count is recorded, because a file
behind a login is not public. Variant papers (Pearson's "R" papers such as 1FR, sat in other time
zones) are separate papers with their own mark schemes.

    python3 tools/boards/edexcel/intl_inventory.py [--only 4MA1]

Writes data/imports/<slug>/inventory.json for each subject.
"""
import argparse, json, re, subprocess, urllib.parse
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HOST = 'https://qualifications.pearson.com'
SEARCH = HOST + '/services/pearson/algolia/GET.servlet?'
SERIES = re.compile(r'(January|May|June|October|November)\s*(20\d\d)', re.I)
MONTH = {'january': 'January', 'may': 'June', 'june': 'June', 'october': 'October', 'november': 'November'}
KIND = {'que': 'question_paper', 'rms': 'mark_scheme', 'msc': 'mark_scheme', 'ms': 'mark_scheme', 'pef': 'examiner_report'}

SUBJECTS = {
    '4MA1': dict(slug='edxigmaths', subject_id='EDX_IGCSE_MATH_4MA1', spec='igcse16-mathsA', queries=[None],
                 file=r'^(4ma1)[-_](1fr?|1hr?|2fr?|2hr?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    'IAL_MATHS': dict(slug='edxialmaths', subject_id='EDX_IAL_MATH_YMA01', spec='ial18-mathematics',
                      queries=['WMA11', 'WMA12', 'WMA13', 'WMA14', 'WME01', 'WST01', 'WDM11'],
                      file=r'^(wma1[1-4]|wme01|wst01|wdm11)[-_](01r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4EA1': dict(slug='edxigenglang', subject_id='EDX_IGCSE_ENGLANG_4EA1', spec='igcse16-eng-langa', queries=[None],
                 file=r'^(4ea1)[-_](01r?|02r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4ET1': dict(slug='edxigenglit', subject_id='EDX_IGCSE_ENGLIT_4ET1', spec='igcse16-eng-lit', queries=[None],
                 file=r'^(4et1)[-_](01r?|02r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    # Modular versions (first teaching September 2025); their papers are unit papers.
    '4XEA1': dict(slug='edxigenglangmod', subject_id='EDX_IGCSE_ENGLANG_4XEA1', spec='igcse23-eng-lang-a-mod', queries=[None],
                  file=r'^(4wea1|4wea2)[-_](01r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4XET1': dict(slug='edxigenglitmod', subject_id='EDX_IGCSE_ENGLIT_4XET1', spec='igcse23-eng-lit-mod', queries=[None],
                  file=r'^(4wet1|4wet2)[-_](01r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4PM1': dict(slug='edxigfpm', subject_id='EDX_IGCSE_FPM_4PM1', spec='igcse17-fpmaths', queries=[None],
                 file=r'^(4pm1)[-_](01r?|02r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4BS1': dict(slug='edxigbus', subject_id='EDX_IGCSE_BUS_4BS1', spec='igcse-business-2017', queries=[None],
                 file=r'^(4bs1)[-_](01r?|02r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
    '4HI1': dict(slug='edxighist', subject_id='EDX_IGCSE_HIST_4HI1', spec='igcse17-history', queries=[None],
                 file=r'^(4hi1)[-_](0[12]r?|[12][ab]r?)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$'),
}


def fetch(spec, query):
    params = [('fq', f'category:"Pearson-UK:Specification-Code/{spec}"')]
    if query:
        params.insert(0, ('q', query))
    body = subprocess.run(['curl', '-sS', '--fail', '--retry', '3', '-m', '180', SEARCH + urllib.parse.urlencode(params)],
                          capture_output=True, text=True, check=True).stdout
    records = json.loads(body)['searchResults']['algoliaRecords']
    if len(records) >= 1000:
        raise SystemExit(f'{spec} {query}: listing hit the 1,000-record cap; narrow the query')
    return records


def build(code, cfg):
    pat = re.compile(cfg['file'], re.I)
    papers = defaultdict(lambda: defaultdict(set))
    gated, seen = defaultdict(int), set()
    for q in cfg['queries']:
        for r in fetch(cfg['spec'], q):
            if r['url'] in seen:
                continue
            seen.add(r['url'])
            name = urllib.parse.unquote(r['url'].rsplit('/', 1)[-1])
            title = r.get('title', '').strip()
            m = pat.match(name)
            if not m or re.search(r'welsh|modified|braille|large', title + name, re.I):
                continue
            s = SERIES.search(title) or SERIES.search(name)
            if not s:
                continue
            unit, comp, kind, date = m.group(1).upper(), m.group(2).upper(), KIND[m.group(3).lower()], m.group(4)
            year, series = int(s.group(2)), MONTH[s.group(1).lower()]
            if code == '4HI1' and kind != 'question_paper':
                # 4HI1 lists the June 2024 Paper 1 scheme as "June 2023"; trust the file date
                # (schemes and reports come out in August for June, January/February for November)
                y, mo = int(date[:4]), int(date[4:6])
                year, series = (y, 'June') if 6 <= mo <= 10 else (y - 1, 'November') if mo <= 3 else (year, series)
            key = (unit, comp, year, series)
            if r.get('gating') or '/secure/' in r['url']:
                gated[key] += 1
                continue
            papers[key][kind].add(HOST + urllib.parse.quote(urllib.parse.unquote(r['url'])))
    rows = []
    for key in sorted(set(papers) | set(gated)):
        unit, comp, year, series = key
        p = papers.get(key, {})
        rows.append({'unit': unit, 'component': comp, 'year': year, 'series': series,
                     'question_paper': sorted(p.get('question_paper', [])),
                     'mark_scheme': sorted(p.get('mark_scheme', []), key=lambda u: ('rms' not in u.lower(), u)),
                     'examiner_report': sorted(p.get('examiner_report', [])),
                     'gated_files': gated.get(key, 0),
                     'status': 'public' if p.get('question_paper') and p.get('mark_scheme') else
                               ('not_public' if gated.get(key) else 'incomplete')})
    out = REPO / 'data/imports' / cfg['slug'] / 'inventory.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'subject_id': cfg['subject_id'], 'qualification_code': code,
                               'source': HOST + '/en/support/support-topics/exams/past-papers.html',
                               'method': 'Pearson public past-paper search endpoint by specification code '
                                         f'({cfg["spec"]}); gated, secure and modified files left out.',
                               'papers': rows}, indent=1) + '\n')
    counts = defaultdict(int)
    for r in rows:
        counts[r['status']] += 1
    print(code, dict(counts), 'series', sorted({f"{r['year']} {r['series']}" for r in rows if r['status'] == 'public'})[:3], '...')


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--only', action='append', choices=sorted(SUBJECTS))
    args = cli.parse_args()
    for code, cfg in SUBJECTS.items():
        if not args.only or code in args.only:
            build(code, cfg)


if __name__ == '__main__':
    main()

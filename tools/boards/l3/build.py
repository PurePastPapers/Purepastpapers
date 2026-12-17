#!/usr/bin/env python3
"""Build vocational Level 3 subjects: Pearson BTEC Nationals (2016) Applied Science, Business, Sport,
Information Technology (externally examined written units) and WJEC Level 3 Applied Criminology.

Usage: build.py [--refresh] [--cache DIR] [--write] [--only SUBJECT_ID ...]
  --refresh  re-read the public listings: Pearson's past-paper search (tools/boards/btec/inventory.py)
             and WJEC's qualification past-paper tab (served from eduqas.co.uk, same WJEC backend).
  --cache    where the official PDFs are kept (default /tmp/ppp-l3-sources), downloaded on demand.
  --write    write catalogues, specs, subjects, packs and crops; otherwise only the report.

Each public question paper with its mark scheme is chopped by tools/boards/l3/chop.py into one scored
unit per printed tariff. A paper becomes practice only when its tariffs reconcile (Pearson: every
"Total for Question" line; WJEC: the cover total) and every unit has a mark-scheme crop. Others stay
as official-link catalogue entries. Pearson withholds the latest series (2025 onwards) behind
sign-in; those are not listed. Report: docs/audits/level3-vocational/report.json.
"""
import argparse
import base64
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import chop  # noqa: E402

VERSION = 'l3-vocational-chop-v1'
AUDIT = REPO / 'docs/audits/level3-vocational'
PEARSON_INV = REPO / 'docs/audits/btec-nationals/inventory.json'
WJEC_LIST = AUDIT / 'wjec-criminology-listing.json'
WJEC_PAGE = 'https://www.eduqas.co.uk/qualifications/criminology-level-3/'
PEARSON_PAGE = 'https://qualifications.pearson.com/en/qualifications/btec-nationals/{}.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials'
SUBS = {'B': 'Biology', 'C': 'Chemistry', 'P': 'Physics'}

SUBJECTS = {
    'BTEC_L3_APPSCI': {
        'spec': 'nat16-appsci', 'slug': 'btecappsci', 'stem': 'BTEC_APPSCI', 'subject': 'Applied Science', 'board': 'Pearson',
        'spec_code': 'BTEC National (2016)', 'category': 'Applied / STEM', 'page': 'applied-science-2016',
        'notes': 'Pearson BTEC Level 3 National Extended Certificate in Applied Science (2016). Examined units: 1 Principles and '
                 'Applications of Science I (biology, chemistry and physics papers), 3 Science Investigation Skills; Diploma units 5 '
                 'and 7 included.',
        'units': {'1': 'Principles and Applications of Science I', '3': 'Science Investigation Skills',
                  '5': 'Principles and Applications of Science II', '7': 'Contemporary Issues in Science'},
        'paper_codes': {'1': '31617H', '3': '31619H', '5': '31627H', '7': '31629H'},
    },
    'BTEC_L3_BUS': {
        'spec': 'nat16-business', 'slug': 'btecbus', 'stem': 'BTEC_BUS', 'subject': 'Business', 'board': 'Pearson',
        'spec_code': 'BTEC National (2016)', 'category': 'Applied / Vocational', 'page': 'business-2016',
        'notes': 'Pearson BTEC Level 3 National Extended Certificate in Business (2016). Written exam: Unit 3 Personal and Business '
                 'Finance. Units 2 and 6 are set tasks.',
        'units': {'3': 'Personal and Business Finance'}, 'paper_codes': {'3': '31463H'},
    },
    'BTEC_L3_SPORT': {
        'spec': 'nat16-sport', 'slug': 'btecsport', 'stem': 'BTEC_SPORT', 'subject': 'Sport', 'board': 'Pearson',
        'spec_code': 'BTEC National (2016)', 'category': 'Applied / Vocational', 'page': 'sport-2016',
        'notes': 'Pearson BTEC Level 3 National Extended Certificate in Sport (2016). Written exam: Unit 1 Anatomy and Physiology. '
                 'Unit 2 Fitness Training and Programming is a set task.',
        'units': {'1': 'Anatomy and Physiology'}, 'paper_codes': {'1': '31524H'},
    },
    'BTEC_L3_IT': {
        'spec': 'nat16-it', 'slug': 'btecit', 'stem': 'BTEC_IT', 'subject': 'Information Technology', 'board': 'Pearson',
        'spec_code': 'BTEC National (2016)', 'category': 'Applied / STEM', 'page': 'information-technology-2016',
        'notes': 'Pearson BTEC Level 3 National Extended Certificate in Information Technology (2016). Written exam: Unit 1 '
                 'Information Technology Systems. Unit 2 Creating Systems to Manage Information is an onscreen set task.',
        'units': {'1': 'Information Technology Systems'}, 'paper_codes': {'1': '31760H'},
    },
    'WJEC_L3_CRIM': {
        'slug': 'wjeccrim', 'stem': 'WJEC_CRIM', 'subject': 'Criminology', 'board': 'WJEC', 'spec_code': '4543',
        'category': 'Humanities / Mixed', 'notes': 'WJEC Level 3 Applied Certificate and Diploma in Criminology. Examined units: '
        'Unit 2 Criminological Theories (Certificate) and Unit 4 Crime and Punishment (Diploma). Units 1 and 3 are controlled '
        'assessment.', 'units': {'2': 'Criminological Theories', '4': 'Crime and Punishment'},
        'paper_codes': {'2': '4543UB0-1', '4': '4543UD0-1'},
    },
}
MONTH = {'JANUARY': 'January', 'JUNE': 'June', 'MAY': 'May', 'NOVEMBER': 'November', 'SUMMER': 'Summer', 'AUTUMN': 'Autumn',
         'WINTER': 'Winter', 'SAMPLE': 'Sample'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


MISSING = set()


def fetch(url, cache):
    path = cache / unquote(url.rsplit('/', 1)[-1])
    if url in MISSING:
        return None
    if not path.exists():
        MISSING.add(url)
        cache.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(['curl', '-sS', '--fail', '-m', '120', '-o', str(path), url], capture_output=True)
        if r.returncode or not path.read_bytes()[:5] == b'%PDF-':
            path.unlink(missing_ok=True)
            return None
        MISSING.discard(url)
    return path


def wjec_refresh():
    def get(url):
        return subprocess.run(['curl', '-sS', '--fail', '-m', '60', url], capture_output=True, text=True, check=True).stdout
    qid = re.search(r'QualificationId"[^>]*value="(\d+)"', get(WJEC_PAGE)).group(1)
    text = get(f'https://www.eduqas.co.uk/umbraco/surface/TabSurface/GetpastpapersTab?qualificationId={qid}&cultureId=en-GB')
    items = [i for b in re.findall(r'(\{&quot;displayNameField.*?\})\s*["<]', text) for i in json.loads(html.unescape(b))['listItems']]
    keep = [{k: i[k] for k in ('ProductReference', 'FileName', 'Year', 'Series', 'Url')} for i in items]
    AUDIT.mkdir(parents=True, exist_ok=True)
    WJEC_LIST.write_text(json.dumps({'source': WJEC_PAGE, 'qualificationId': qid, 'items': keep}, indent=1) + '\n')


def candidates(sid, cfg):
    """[(paper_id, unit, sub, year, series_label, [qp urls], [ms urls])]"""
    out = []
    if cfg['board'] == 'Pearson':
        inv = json.loads(PEARSON_INV.read_text())['papers'][cfg['spec']]
        for r in inv:
            if not r['question_papers']:
                continue
            year, mon = r['series'].split('_')
            ms = r['mark_schemes']
            if r['sub']:
                own = [u for u in ms if re.search(rf"{cfg['paper_codes'][r['unit']][:5]}h-?1?{r['sub'].lower()}\b|1{r['sub'].lower()}[-_]",
                                                  u.rsplit('/', 1)[-1], re.I)]
                ms = own or (ms if len(ms) == 1 else [])
            pid = f"{cfg['stem']}_{year}_{mon}_U{r['unit']}{r['sub']}"
            out.append((pid, r['unit'], r['sub'], int(year), MONTH[mon], r['question_papers'], ms))
    else:
        items = json.loads(WJEC_LIST.read_text())['items']
        groups = {}
        for i in items:
            url = i['Url']
            if i['ProductReference'] not in ('Past Paper', 'Mark Scheme') or re.search(r'brl|mlp', url, re.I):
                continue
            m = re.search(r'Unit (\d)', i['FileName'])
            if not m or m.group(1) not in cfg['units'] or 'Onscreen' in i['FileName']:
                continue
            key = (i['Year'], i['Series'], m.group(1))
            g = groups.setdefault(key, {'qp': [], 'ms': []})
            g['qp' if i['ProductReference'] == 'Past Paper' else 'ms'].append(url)
        for (year, series, unit), g in sorted(groups.items()):
            if not g['qp']:
                continue
            # prefer the 4543U* paper over the older 1817/1819 reprint of the same paper
            g['qp'].sort(key=lambda u: '4543' not in u)
            g['ms'].sort(key=lambda u: ('4543u' + 'bd'[unit == '4']) not in u.lower())
            pid = f"{cfg['stem']}_{year}_{series.upper()}_U{unit}"
            out.append((pid, unit, '', int(year), series, g['qp'], g['ms']))
    return out


def spec_points(sid, cfg, papers):
    pts = []
    for unit, title in cfg['units'].items():
        subs = sorted({p[2] for p in papers if p[1] == unit and p[2]})
        if subs:
            for s in subs:
                pts.append({'id': f'{sid}_U{unit}{s}', 'code': f'{unit}{s}', 'title': f'Unit {unit}: {title} ({SUBS[s]})'})
        else:
            pts.append({'id': f'{sid}_U{unit}', 'code': unit, 'title': f'Unit {unit}: {title}'})
    return pts


def reconcile(style, units, info):
    total = sum(u['marks'] for u in units)
    if not units:
        return 'no tariffs found'
    if style == 'pearson':
        qt = info['qtotals']
        qs = sorted({u['q'] for u in units})
        if not qt:
            return 'no question totals printed'
        bad = [q for q in qs if sum(u['marks'] for u in units if u['q'] == q) != qt.get(q)]
        if bad or set(qt) != set(qs):
            return f'question totals do not reconcile (questions {bad or sorted(set(qt) ^ set(qs))})'
        if info.get('paper_total') and info['paper_total'] != total:
            return f"marks {total} do not reconcile to paper total {info['paper_total']}"
    elif info.get('total') != total:
        return f"marks {total} do not reconcile to cover total {info.get('total')}"
    return None


def difficulty(m):
    return 'easy' if m <= 2 else 'medium' if m <= 8 else 'hard'


def reviewed_layout(slug, paper, raw, write):
    """Preserve manual regrouping, history, topics and context on the same edition.

    Check the new extraction against the original parts, including those that
    now exist only for saved work. Reviewed crops are reapplied afterwards.
    """
    pid = paper['paper_id']
    path = REPO / 'data/packs' / slug / (pid + '.json')
    if not path.exists():
        return None
    pack = json.loads(path.read_bytes())
    previous, = pack['papers']
    cards = pack['questions']
    by_id = {q['question_id']: q for q in cards}
    active = [q for q in cards if not q.get('historical_only')]
    if (len(cards) != len(by_id) or [q['question_id'] for q in active] != previous['question_ids']
            or any(previous[k] != paper[k] for k in ('paper_id', 'subject_id', 'total_marks', 'paper_code'))
            or sum(q['marks'] for q in active) != paper['total_marks']):
        raise ValueError(f'{pid}: review the published layout')
    sources = {(q['provenance']['question_paper_sha256'], q['provenance']['mark_scheme_sha256'])
               for q in raw + cards}
    if len(sources) != 1 or any(q['paper_id'] != pid for q in cards):
        raise ValueError(f'{pid}: source changed')
    if any(by_id.get(q['question_id'], {}).get('marks') != q['marks'] for q in raw):
        raise ValueError(f'{pid}: raw part or tariff changed')
    assets = {}
    if write:
        path = REPO / 'data' / (slug + '-assets') / (pid + '.json')
        catalogue = json.loads(path.read_bytes())
        for name, entry in catalogue['assets'].items():
            data = base64.b64decode(entry['base64'], validate=True)
            if sha(data) != entry['sha256']:
                raise ValueError(f'{pid}: invalid asset {name}')
            assets[name] = data
        for q in cards:
            for key in ('question_image_url', 'mark_scheme_image_url'):
                if q['content'][key].removeprefix(f'assets/{slug}/{pid}/') not in assets:
                    raise ValueError(f"{q['question_id']}: missing {key}")
    return {'paper': previous, 'questions': cards, 'assets': assets}


def build_paper(sid, cfg, cand, cache, subject, write):
    pid, unit, sub, year, series, qps, mss = cand
    style = 'pearson' if cfg['board'] == 'Pearson' else 'wjec'
    qp = next((p for p in (fetch(u, cache) for u in qps) if p), None)
    ms = next((p for p in (fetch(u, cache) for u in mss) if p), None)
    qurl = qps[[fetch(u, cache) for u in qps].index(qp)] if qp else qps[0]
    murl = (mss[[fetch(u, cache) for u in mss].index(ms)] if ms else (mss[0] if mss else None))
    title = f"{series} {year} · Unit {unit}" + (f" {SUBS[sub]}" if sub else '') + f": {cfg['units'][unit]}"
    paper = {'subject_id': sid, 'subject': cfg['subject'], 'board': cfg['board'], 'level': 'Level 3', 'spec_code': cfg['spec_code'],
             'paper_id': pid, 'paper_type': 'real_past_paper', 'is_sample': False, 'is_official_sample': False, 'is_as': False,
             'qualification_code': cfg['spec_code'], 'paper_code': f'U{unit}{sub}',
             'official_paper_code': cfg['paper_codes'][unit] + (f'/1{sub}' if sub else ''), 'tier': None, 'title': title,
             'total_marks': None, 'duration_minutes': None, 'year': year, 'series': series, 'resources_only': True,
             'catalogue_verified': True, 'question_ids': [], 'full_paper_pdf_url': qurl}
    if murl:
        paper['full_mark_scheme_pdf_url'] = murl
    paper['official_source_url'] = WJEC_PAGE + '#tab_pastpapers' if style == 'wjec' else PEARSON_PAGE.format(cfg['page'])
    if not qp:
        return paper, None, 'question paper not public'
    try:
        units, info = chop.extract_paper(qp, style)
    except Exception as e:  # noqa: BLE001
        return paper, None, f'question paper unreadable: {e}'
    paper['duration_minutes'] = info['minutes']
    paper['total_marks'] = (sum(u['marks'] for u in units) if units and (style == 'pearson') else info.get('total'))
    if style == 'pearson' and info['qtotals']:
        paper['total_marks'] = sum(info['qtotals'].values())
    why = reconcile(style, units, info)
    if why:
        return paper, None, why
    if not ms:
        return paper, None, 'no public mark scheme'
    try:
        schemes = chop.extract_scheme(ms, units)
    except Exception as e:  # noqa: BLE001
        return paper, None, f'mark scheme unreadable: {e}'
    missing = [u['label'] for u in units if u['label'] not in schemes]
    if missing:
        return paper, None, f'mark scheme labels not found: {missing[:6]}'
    if not paper['duration_minutes']:
        return paper, None, 'no duration on cover'
    point = f'{sid}_U{unit}{sub}'
    slug = cfg['slug']
    existing = (REPO / 'data/packs' / slug / (pid + '.json')).exists()
    qhash, mhash = sha(qp.read_bytes()), sha(ms.read_bytes())
    per_min = paper['duration_minutes'] / paper['total_marks']
    questions, assets = [], {}
    for n, u in enumerate(units):
        qn = f"Q{u['q']:02d}"
        qid = f'{pid}_{qn}_P{n + 1:02d}'
        local = qid[len(pid) + 1:]
        scope, sregions = schemes[u['label']]
        if write and not existing:
            assets[f'{local}.webp'] = chop.render(qp, u['regions'])
            assets[f'{local}_scheme.webp'] = chop.render(ms, sregions)
        q = {'question_id': qid, 'parent_question_id': f'{pid}_{qn}', 'source_type': 'real_past_paper', 'is_sample': False,
             'paper_id': pid, 'subject_id': sid, 'board': cfg['board'], 'level': 'Level 3', 'subject': cfg['subject'],
             'spec_code': cfg['spec_code'], 'qualification_code': cfg['spec_code'], 'is_as': False, 'is_official_sample': False,
             'subject_category': cfg['category'], 'year': year, 'series': series, 'component': f'U{unit}{sub}',
             'question_number': str(u['q']), 'part_label': u['label'], 'marks': u['marks'],
             'estimated_minutes': max(1, round(u['marks'] * per_min)), 'difficulty': difficulty(u['marks']),
             'introduced_year': 12, 'primary_spec_points': [point], 'crossover_spec_points': [],
             'preview_text': re.sub(r'\(cid:\d+\)', '', u['text'])[:240], 'include_in_custom_pool': True,
             'extended_response': u['marks'] >= 6, 'multiple_choice': bool(u['mcq']),
             'content': {'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{local}.webp',
                         'mark_scheme_html': '', 'mark_scheme_image_url': f'assets/{slug}/{pid}/{local}_scheme.webp'},
             'scheme_scope': scope, 'context': {},
             'provenance': {'extractor': VERSION, 'review_status': 'auto_reconciled',
                            'question_paper_sha256': qhash, 'mark_scheme_sha256': mhash,
                            'question_regions': u['regions'], 'scheme_regions': sregions}}
        if u.get('section'):
            q['section'] = u['section']
        questions.append(q)
    pk = dict(paper)
    pk.update({'resources_only': False, 'question_ids': [q['question_id'] for q in questions]})
    pk.pop('catalogue_verified', None)
    if existing:
        saved = reviewed_layout(slug, pk, questions, write)
        pk, questions, assets = saved['paper'], saved['questions'], saved['assets']
    if sid in ('BTEC_L3_APPSCI', 'BTEC_L3_BUS', 'BTEC_L3_IT', 'BTEC_L3_SPORT'):
        if str(REPO) not in sys.path:
            sys.path.insert(0, str(REPO))
        from tools.boards.common import table_rows
        table_rows.apply(sid.split('_')[-1].lower(), pid, questions, assets, qp, ms)
    return paper, {'paper': pk, 'questions': questions, 'assets': assets}, 'ok'


def subject_entry(sid, cfg, n_practice):
    official = WJEC_PAGE if cfg['board'] == 'WJEC' else PEARSON_PAGE.format(cfg['page'])
    return {'subject_id': sid, 'level': 'Level 3', 'subject': cfg['subject'], 'board': cfg['board'], 'spec_code': cfg['spec_code'],
            'spec_notes': cfg['notes'], 'subject_category': cfg['category'], 'sp_prefix': sid, 'id_stem': cfg['stem'],
            'official_url': official,
            'catalogue_note': ('Official question papers and mark schemes from ' + ('WJEC' if cfg['board'] == 'WJEC' else 'Pearson')
                               + "'s public past-paper listings. " + ('Pearson keeps the latest series (2025 onwards) behind '
                                                                    'centre sign-in, so they are not listed.' if cfg['board'] == 'Pearson' else '')).strip(),
            'category_group': 'applied', 'practice_modes': ['picker', 'timed_test'] if n_practice else [],
            'grade_scheme': 'level3', 'grade_policy': 'raw_marks_only', 'has_written_exam': True, 'extra_hard': False,
            'has_catalogue': True, 'qualifications': [{'code': cfg['spec_code'], 'label': 'Level 3', 'is_as': False}]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--refresh', action='store_true')
    ap.add_argument('--cache', type=Path, default=Path('/tmp/ppp-l3-sources'))
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    if a.refresh:
        subprocess.run([sys.executable, str(REPO / 'tools/boards/btec/inventory.py')], check=True)
        wjec_refresh()
    subjects = json.loads((REPO / 'data/subjects.json').read_text())
    index_path = REPO / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report_path = AUDIT / 'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for sid, cfg in SUBJECTS.items():
        if a.only and sid not in a.only:
            continue
        cands = candidates(sid, cfg)
        catalogue, results, rows = [], [], {}
        for c in cands:
            paper, res, why = build_paper(sid, cfg, c, a.cache, None, a.write)
            catalogue.append(paper)
            rows[c[0]] = why if res is None else f"ok {len(res['questions'])} units"
            if res:
                results.append(res)
                paper['resources_only'] = False
                paper.pop('catalogue_verified', None)
        report[sid] = {'papers': len(cands), 'practice': len(results),
                       'units': sum(len(r['questions']) for r in results), 'detail': rows}
        print(f"{sid}: {len(results)}/{len(cands)} papers, {report[sid]['units']} units")
        if not a.write:
            continue
        slug = cfg['slug']
        packdir = REPO / 'data/packs' / slug
        packdir.mkdir(parents=True, exist_ok=True)
        missing = {p.stem for p in packdir.glob('*.json')} - {r['paper']['paper_id'] for r in results}
        if missing:
            raise ValueError(f'{sid}: refusing to drop published papers {sorted(missing)}')
        for old in packdir.glob('*.json'):
            old.unlink()
        for old in (REPO / f'data/{slug}-assets').glob('*.json'):
            old.unlink()
        index['packs'] = [e for e in index['packs'] if not e['file'].startswith(f'{slug}/')]
        for r in results:
            pid = r['paper']['paper_id']
            signature = sha(json.dumps([r['paper'], r['questions']], sort_keys=True).encode() + VERSION.encode())
            pack = {'pack_id': pid.lower(), 'papers': [r['paper']], 'questions': r['questions'], 'build_signature': signature}
            (packdir / f'{pid}.json').write_text(json.dumps(pack, ensure_ascii=False, indent=1) + '\n')
            cat = {'format': 'lossless-webp-catalogue-v1', 'paper_id': pid,
                   'assets': {k: {'sha256': sha(v), 'base64': base64.b64encode(v).decode()} for k, v in sorted(r['assets'].items())}}
            out = REPO / f'data/{slug}-assets/{pid}.json'
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(cat, separators=(',', ':')) + '\n')
            index['packs'].append({'file': f'{slug}/{pid}.json', 'subject_id': sid})
        # papers Pearson keeps behind sign-in are not listed; fill unprinted cover values from the same unit
        catalogue = [p for p in catalogue if rows[p['paper_id']] != 'question paper not public']
        for p in catalogue:
            for key in ('total_marks', 'duration_minutes'):
                if not p.get(key):
                    same = sorted(q[key] for q in catalogue if q['paper_code'] == p['paper_code'] and q.get(key))
                    p[key] = same[len(same) // 2] if same else None
        catalogue = [p for p in catalogue if p['total_marks'] and p['duration_minutes']]
        catalogue.sort(key=lambda p: (p['paper_code'], -p['year'], p['series']))
        for p in catalogue:
            p['question_ids'] = []
        (REPO / f'data/papers/{sid}.json').write_text(json.dumps(catalogue, ensure_ascii=False, indent=1) + '\n')
        spec = {'subject_id': sid, 'title': f"{cfg['board']} Level 3 {cfg['subject']}",
                'source_url': WJEC_PAGE if cfg['board'] == 'WJEC' else PEARSON_PAGE.format(cfg['page']),
                'sections': [{'id': f'{sid}_EXAMINED', 'code': '', 'title': 'Externally examined units',
                              'topics': [{'id': f'{sid}_UNITS', 'code': '', 'title': 'Examined units', 'points': spec_points(sid, cfg, cands)}]}]}
        (REPO / f'data/specs/{sid}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
        entry = subject_entry(sid, cfg, len(results))
        subjects = [s for s in subjects if s['subject_id'] != sid]
        at = max((n for n, s in enumerate(subjects) if s['level'] == 'Level 3'), default=len(subjects) - 1) + 1
        subjects.insert(at, entry)
    if a.write:
        index_path.write_text(json.dumps(index, indent=2) + '\n')
        (REPO / 'data/subjects.json').write_text(json.dumps(subjects, ensure_ascii=False, indent=2) + '\n')
    AUDIT.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()

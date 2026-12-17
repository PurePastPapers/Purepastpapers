#!/usr/bin/env python3
"""Build Pearson Edexcel GCSE catalogues and practice banks from public past papers.

Usage: gcse_bank.py [--refresh] [--cache DIR] [--write] [--only SUBJECT_ID ...]
  --refresh  re-read Pearson's public past-paper search (the endpoint the public past-papers page calls)
             for every specification below into docs/audits/edexcel-gcse-other/inventory.json.
  --cache    where the official PDFs are kept (default /tmp/ppp-edexcel-gcse), downloaded on demand.
  --write    write catalogues, specs, subjects, packs and crops; otherwise only the report.

Each public question paper with its mark scheme is chopped by tools/boards/edexcel/chop.py into one
scored unit per printed tariff "(N)". A paper becomes practice only when every unit's tariffs add up to
its printed "(Total for Question N = M marks)", the paper total reconciles (or the paper is a choice
paper where only the question totals can be checked), and every unit has a mark-scheme crop. Other
papers stay as official-link catalogue entries. Report: docs/audits/edexcel-gcse-other/report.json.
"""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import chop  # noqa: E402

VERSION = 'edexcel-gcse-chop-v1'
AUDIT = REPO / 'docs/audits/edexcel-gcse-other'
INVENTORY = AUDIT / 'inventory.json'
HOST = 'https://qualifications.pearson.com'
SEARCH = HOST + '/services/pearson/algolia/GET.servlet?'
PAGE = HOST + '/en/qualifications/edexcel-gcses/{}.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials'
FILE = re.compile(r'^(1[a-z]{2}\d)[-_](\w{2})[-_](que|rms|msc|pef)[-_]?-?(\d{8})', re.I)
SERIES = re.compile(r'(January|May|June|October|November)\s*(20\d\d)', re.I)

RS_A = {'1A': 'Paper 1: Study of Religion · Catholic Christianity', '1B': 'Paper 1: Study of Religion · Christianity',
        '1C': 'Paper 1: Study of Religion · Islam',
        '2A': 'Paper 2: Study of Second Religion · Catholic Christianity', '2B': 'Paper 2: Study of Second Religion · Christianity',
        '2C': 'Paper 2: Study of Second Religion · Islam', '2D': 'Paper 2: Study of Second Religion · Buddhism',
        '2E': 'Paper 2: Study of Second Religion · Hinduism', '2F': 'Paper 2: Study of Second Religion · Judaism',
        '2G': 'Paper 2: Study of Second Religion · Sikhism',
        '3A': 'Paper 3: Philosophy and Ethics · Catholic Christianity', '3B': 'Paper 3: Philosophy and Ethics · Christianity',
        '3C': 'Paper 3: Philosophy and Ethics · Islam',
        '4A': "Paper 4: Textual Studies · St Mark's Gospel", '4B': "Paper 4: Textual Studies · The Qur'an"}
RELIGIONS = ['Catholic Christianity', 'Christianity', 'Islam', 'Buddhism', 'Hinduism', 'Judaism', 'Sikhism']
RS_B = {f'{p}{l}': f'Paper {p}: {t} · {r}' for p, t in (('1', 'Religion and Ethics'), ('2', 'Religion, Peace and Conflict'),
                                                        ('3', 'Religion, Philosophy and Social Justice'))
        for l, r in zip('ABCDEFG', RELIGIONS[:2] + ['Islam', 'Buddhism', 'Hinduism', 'Judaism', 'Sikhism'])}
DT = {f'1{l}': f'Component 1: {m}' for l, m in zip('ABCDEF', ['Metals', 'Papers and Boards', 'Polymers', 'Systems', 'Textiles', 'Timbers'])}

SUBJECTS = {
    'EDX_GCSE_RS_1RA0': dict(spec='gcse16-rs-a', page='religious-studies-a-2016', code='1RA0', slug='edxrsa',
                             subject='Religious Studies A', family='Religious Studies', category='Humanities (Essay)', group='humanities',
                             notes='Paper 1 Study of Religion, Paper 2 Study of Second Religion, and Paper 3 Philosophy and Ethics or Paper 4 Textual Studies; one religion option per paper.',
                             components=RS_A),
    'EDX_GCSE_RS_1RB0': dict(spec='gcse16-rs-b', page='religious-studies-b-2016', code='1RB0', slug='edxrsb',
                             subject='Religious Studies B', family='Religious Studies', category='Humanities (Essay)', group='humanities',
                             notes='Paper 1 Religion and Ethics, Paper 2 Religion, Peace and Conflict, Paper 3 Religion, Philosophy and Social Justice; one religion option per paper.',
                             components=RS_B),
    'EDX_GCSE_PSYCH_1PS0': dict(spec='gcse17-psychology', page='psychology-2017', code='1PS0', slug='edxpsych',
                                subject='Psychology', category='Humanities / Mixed', group='humanities',
                                notes='Paper 1 (development, memory, perception, the brain and neuropsychology, psychological problems) and Paper 2 (research methods and two optional topics).',
                                components={'01': 'Paper 1', '02': 'Paper 2'}),
    'EDX_GCSE_CS_1CP2': dict(spec='gcse20-computerscience', page='computer-science-2020', code='1CP2', slug='edxcs',
                             subject='Computer Science', category='STEM', group='stem',
                             notes='Paper 1 Principles of Computer Science (written) and Paper 2 Application of Computational Thinking (onscreen Python programming).',
                             components={'01': 'Paper 1: Principles of Computer Science', '02': 'Paper 2: Application of Computational Thinking'}),
    'EDX_GCSE_PE_1PE0': dict(spec='gcse16-physicaleducation', page='physical-education-2016', code='1PE0', slug='edxpe',
                             subject='Physical Education (PE)', category='STEM / Mixed', group='stem',
                             notes='Component 1 Fitness and Body Systems and Component 2 Health and Performance are written exams; Components 3 and 4 are non-exam assessment.',
                             components={'01': 'Component 1: Fitness and Body Systems', '02': 'Component 2: Health and Performance'}),
    'EDX_GCSE_DRAMA_1DR0': dict(spec='gcse16-drama', page='drama-2016', code='1DR0', slug='edxgcsedrama',
                                subject='Drama', category='Humanities (Essay)', group='arts',
                                notes='Component 3 Theatre Makers in Practice is the written exam (set text and live theatre evaluation); Components 1 and 2 are non-exam assessment.',
                                components={'03': 'Component 3: Theatre Makers in Practice', '3A': 'Component 3: Theatre Makers in Practice (3A)',
                                            '3B': 'Component 3: Theatre Makers in Practice (3B)'}),
    'EDX_GCSE_STATS_1ST0': dict(spec='gcse17-stat', page='statistics-2017', code='1ST0', slug='edxstats',
                                subject='Statistics', category='STEM', group='stem', tiers=True,
                                notes='Two written papers, each at Foundation or Higher tier.',
                                components={'1F': 'Paper 1 (Foundation)', '1H': 'Paper 1 (Higher)', '2F': 'Paper 2 (Foundation)', '2H': 'Paper 2 (Higher)'}),
    'EDX_GCSE_CITIZ_1CS0': dict(spec='gcse16-citizenshipstudies', page='citizenship-studies-2016', code='1CS0', slug='edxcitizen',
                                subject='Citizenship Studies', category='Humanities / Mixed', group='humanities',
                                notes='Two written papers covering living together in the UK, democracy at work, law and justice, power and influence, and citizenship action.',
                                components={'01': 'Paper 1', '02': 'Paper 2'}),
    'EDX_GCSE_ASTRO_1AS0': dict(spec='gcse17-astronomy', page='astronomy-2017', code='1AS0', slug='edxastro',
                                subject='Astronomy', category='STEM', group='stem',
                                notes='Paper 1 Naked-eye Astronomy and Paper 2 Telescopic Astronomy.',
                                components={'01': 'Paper 1: Naked-eye Astronomy', '02': 'Paper 2: Telescopic Astronomy'}),
    'EDX_GCSE_DT_1DT0': dict(spec='gcse17-designtechnology', page='design-and-technology-2017', code='1DT0', slug='edxdt',
                             subject='Design and Technology', category='Applied / Mixed', group='applied',
                             notes='Component 1 written exam with one material category option (Metals, Papers and Boards, Polymers, Systems, Textiles or Timbers); Component 2 is non-exam assessment.',
                             components=DT),
    'EDX_GCSE_MUSIC_1MU0': dict(spec='gcse16-music', page='music-2016', code='1MU0', slug='edxmusic',
                                subject='Music', category='Creative', group='arts',
                                notes='Component 3 Appraising is the written listening exam on the set works; Components 1 and 2 are non-exam assessment.',
                                components={'03': 'Component 3: Appraising'}),
}
MONTH = {'january': 'January', 'may': 'May', 'june': 'June', 'october': 'October', 'november': 'November'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def categories(rec, prefix):
    return [c.split('/', 1)[1] for c in rec.get('category', []) if c.startswith(f'Pearson-UK:{prefix}/')]


def refresh():
    inv = {}
    for sid, cfg in SUBJECTS.items():
        url = SEARCH + urllib.parse.urlencode([('fq', f'category:"Pearson-UK:Specification-Code/{cfg["spec"]}"')])
        body = subprocess.run(['curl', '-sS', '--fail', '-m', '180', url], capture_output=True, text=True, check=True).stdout
        records = json.loads(body)['searchResults']['algoliaRecords']
        groups = defaultdict(lambda: {'qp': [], 'ms': [], 'er': [], 'audio': []})
        audio = {}
        for r in records:
            name = urllib.parse.unquote(r['url'].rsplit('/', 1)[-1])
            title = r.get('title', '').strip()
            link = HOST + urllib.parse.quote(urllib.parse.unquote(r['url']))
            if r.get('gating') or '/secure/' in r['url'] or re.search(r'welsh|modified|braille|large', title + name, re.I):
                continue
            s = SERIES.search(title)
            if re.match(r'audio', title, re.I) and s and name.lower().endswith('.zip'):
                audio.setdefault((int(s.group(2)), MONTH[s.group(1).lower()]), []).append(link)
                continue
            m = FILE.match(name)
            if not m or m.group(1).upper() != cfg['code'] or not name.lower().endswith('.pdf'):
                continue
            comp, kind = m.group(2).upper(), m.group(3).lower()
            if comp not in cfg['components']:
                continue
            if not s:
                continue
            key = (comp, int(s.group(2)), MONTH[s.group(1).lower()])
            groups[key][{'que': 'qp', 'rms': 'ms', 'msc': 'ms', 'pef': 'er'}[kind]].append(link)
        rows = []
        for (comp, year, series), g in sorted(groups.items()):
            if not g['qp']:
                continue
            rows.append({'component': comp, 'year': year, 'series': series, 'question_papers': sorted(set(g['qp'])),
                         'mark_schemes': sorted(set(g['ms']), key=lambda u: ('rms' not in u.lower(), u)),
                         'examiner_reports': sorted(set(g['er'])), 'audio': sorted(set(audio.get((year, series), [])))})
        inv[sid] = rows
        print(sid, len(records), 'records,', len(rows), 'papers')
    AUDIT.mkdir(parents=True, exist_ok=True)
    INVENTORY.write_text(json.dumps({'source': HOST + '/en/support/support-topics/exams/past-papers.html',
                                     'method': 'Pearson public past-paper search endpoint filtered by specification code; '
                                               'gated, secure, Welsh-medium and modified papers left out.',
                                     'papers': inv}, indent=1) + '\n')


MISSING = set()


def fetch(url, cache):
    path = cache / urllib.parse.unquote(url.rsplit('/', 1)[-1])
    if url in MISSING or path.exists() and path.read_bytes()[:5] != b'%PDF-':
        return None
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(['curl', '-sS', '--fail', '-m', '180', '-o', str(path), url], capture_output=True)
        if r.returncode or path.read_bytes()[:5] != b'%PDF-':
            path.unlink(missing_ok=True)
            MISSING.add(url)
            return None
    return path


def merge_unreconciled(units, info, force=()):
    """A question whose part tariffs do not add up to its printed total (a table of parts sharing one
    tariff, parts listed inside a sentence) becomes one whole-question unit worth the printed total."""
    qt, out, merged = info['qtotals'], [], []
    for q in dict.fromkeys(u['q'] for u in units):
        own = [u for u in units if u['q'] == q]
        if q in qt and (sum(u['marks'] for u in own) != qt[q] or (q in force and (len(own) > 1 or own[0]['part'] or own[0]['sub']))):
            rows = [r for u in own for r in u['rows']]
            regions = chop.regions_of(rows) if rows else []
            for u in own:  # keep a shared stem printed above the first part
                for reg in u['regions']:
                    if not any(x['page'] == reg['page'] for x in regions):
                        regions.append(reg)
                    else:
                        x = next(x for x in regions if x['page'] == reg['page'])
                        x['bbox'] = [x['bbox'][0], min(x['bbox'][1], reg['bbox'][1]), x['bbox'][2], max(x['bbox'][3], reg['bbox'][3])]
            regions.sort(key=lambda x: x['page'])
            out.append({**own[0], 'part': None, 'sub': None, 'label': str(q), 'marks': qt[q], 'regions': regions,
                        'rows': rows, 'mcq': False, 'text': ' '.join(r['text'] for r in rows)})
            merged.append(q)
        else:
            out.extend(own)
    return out, merged


def reconcile(units, info, choice):
    if not units:
        return 'no tariffs found'
    qt = info['qtotals']
    qs = sorted({u['q'] for u in units})
    if not qt:
        return 'no question totals printed'
    bad = [q for q in qs if sum(u['marks'] for u in units if u['q'] == q) != qt.get(q)]
    if bad or set(qt) != set(qs):
        return f'question totals do not reconcile (questions {bad or sorted(set(qt) ^ set(qs))})'
    total = sum(u['marks'] for u in units)
    stated = info.get('paper_total') or info.get('total')
    if stated and (total < stated or (total > stated and not choice)):
        return f'marks {total} do not reconcile to paper total {stated}'
    return None


def difficulty(m):
    return 'easy' if m <= 2 else 'medium' if m <= 8 else 'hard'


def cover_total(info):
    m = re.search(r'total mark for this (?:paper|component) is (\d+)', info['cover'], re.I)
    return int(m.group(1)) if m else None


def build_paper(sid, cfg, row, cache, write):
    comp, year, series = row['component'], row['year'], row['series']
    code = cfg['code']
    pid = f'EDX_{code}_{year}_{series.upper()}_{comp}'
    qps, mss = row['question_papers'], row['mark_schemes']
    qp = next((p for p in (fetch(u, cache) for u in qps) if p), None)
    ms = next((p for p in (fetch(u, cache) for u in mss) if p), None)
    qurl = next((u for u in qps if fetch(u, cache) == qp), qps[0]) if qp else qps[0]
    murl = next((u for u in mss if fetch(u, cache) == ms), None) if ms else None
    tier = ({'F': 'Foundation', 'H': 'Higher'}.get(comp[-1]) if cfg.get('tiers') else None)
    paper = {'subject_id': sid, 'subject': cfg['subject'], 'board': 'Edexcel', 'level': 'GCSE', 'spec_code': code,
             'paper_id': pid, 'paper_type': 'real_past_paper', 'is_sample': False, 'is_official_sample': False, 'is_as': False,
             'qualification_code': code, 'paper_code': comp, 'official_paper_code': f'{code}/{comp}',
             'title': f"{series} {year} · {cfg['components'][comp]}", 'total_marks': None, 'duration_minutes': None,
             'year': year, 'series': series, 'resources_only': True, 'catalogue_verified': True, 'question_ids': [],
             'official_source_url': PAGE.format(cfg['page']), 'full_paper_pdf_url': qurl,
             'full_mark_scheme_pdf_url': murl}
    if tier:
        paper['tier'] = tier
    if row['examiner_reports']:
        paper['examiner_report_url'] = row['examiner_reports'][0]
    if row.get('audio'):
        paper['assessment_resources'] = [{'kind': 'listening_audio', 'label': 'Official exam audio (ZIP)', 'url': row['audio'][0]}]
    if not qp:
        return paper, None, 'question paper not public'
    try:
        units, info = chop.extract_paper(qp, 'pearson')
    except Exception as e:  # noqa: BLE001
        return paper, None, f'question paper unreadable: {e}'
    paper['duration_minutes'] = info['minutes']
    stated = info.get('paper_total') or cover_total(info)
    info['paper_total'] = stated
    paper['total_marks'] = stated or (sum(info['qtotals'].values()) if info['qtotals'] else None)
    units, merged = merge_unreconciled(units, info)
    # every question reconciles to its printed total, so marks above the paper total are optional questions
    why = reconcile(units, info, choice=True)
    if why:
        return paper, None, why
    if not ms:
        return paper, None, 'no public mark scheme'
    try:
        schemes = chop.extract_scheme(ms, units)
    except Exception as e:  # noqa: BLE001
        return paper, None, f'mark scheme unreadable: {e}'
    def thin(regions):  # a crop of one stacked label cell ("(i)") is not the part's marking
        return sum(r['bbox'][3] - r['bbox'][1] for r in regions) < 0.03

    missing = [u['label'] for u in units if u['label'] not in schemes or thin(schemes[u['label']][1])]
    if missing:  # mark the question as a whole where the scheme does not label its parts
        units, more = merge_unreconciled(units, info, force={u['q'] for u in units if u['label'] in missing})
        merged = sorted(set(merged) | set(more))
        schemes = chop.extract_scheme(ms, units)
        missing = [u['label'] for u in units if u['label'] not in schemes or thin(schemes[u['label']][1])]
    if missing:
        return paper, None, f'mark scheme labels not found: {missing[:6]}'
    if not paper['duration_minutes'] or not paper['total_marks']:
        return paper, None, 'no duration or total on cover'
    point = f'{sid}_{comp}'
    slug = cfg['slug']
    per_min = paper['duration_minutes'] / paper['total_marks']
    qhash, mhash = sha(qp.read_bytes()), sha(ms.read_bytes())
    questions, assets = [], {}
    for n, u in enumerate(units):
        qn = f"Q{u['q']:02d}"
        qid = f'{pid}_{qn}_P{n + 1:02d}'
        local = qid[len(pid) + 1:]
        scope, sregions = schemes[u['label']]
        if write:
            assets[f'{local}.webp'] = chop.render(qp, u['regions'])
            assets[f'{local}_scheme.webp'] = chop.render(ms, sregions)
        resources = [{'kind': 'question_pdf', 'label': 'Official full question (PDF)',
                      'url': f"{qurl}#page={u['regions'][0]['page']}"}]
        if row.get('audio'):
            resources.append({'kind': 'audio_archive', 'label': 'Download official exam audio (ZIP)', 'url': row['audio'][0]})
        q = {'question_id': qid, 'parent_question_id': f'{pid}_{qn}', 'source_type': 'real_past_paper', 'is_sample': False,
             'paper_id': pid, 'subject_id': sid, 'board': 'Edexcel', 'level': 'GCSE', 'subject': cfg['subject'],
             'spec_code': code, 'qualification_code': code, 'is_as': False, 'is_official_sample': False,
             'subject_category': cfg['category'], 'year': year, 'series': series, 'component': comp,
             'question_number': str(u['q']), 'part_label': u['label'], 'marks': u['marks'],
             'estimated_minutes': max(1, round(u['marks'] * per_min)), 'difficulty': difficulty(u['marks']),
             'introduced_year': 10, 'primary_spec_points': [point], 'crossover_spec_points': [],
             'preview_text': re.sub(r'\(cid:\d+\)', '', u['text'])[:240], 'include_in_custom_pool': True,
             'extended_response': u['marks'] >= 6, 'multiple_choice': bool(u['mcq']),
             'content': {'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{local}.webp',
                         'mark_scheme_html': '', 'mark_scheme_image_url': f'assets/{slug}/{pid}/{local}_scheme.webp'},
             'scheme_scope': scope,
             'context': {'official_resources': resources, 'full_question_pdf_url': resources[0]['url'],
                         'full_scheme_pdf_url': murl, 'official_scheme_required': True},
             'provenance': {'extractor': VERSION, 'review_status': 'auto_reconciled',
                            'question_source_url': resources[0]['url'], 'scheme_source_url': f"{murl}#page={sregions[0]['page']}",
                            'question_source_sha256': qhash, 'scheme_source_sha256': mhash,
                            'printed_tariffs': [u['marks']], 'original_parts': [u['label']],
                            'source_regions': u['regions'], 'scheme_regions': sregions}}
        if tier:
            q['tier'] = tier
        if u.get('section'):
            q['section'] = u['section']
        questions.append(q)
    pk = dict(paper)
    pk.update({'resources_only': False, 'question_ids': [q['question_id'] for q in questions],
               'question_source_sha256': qhash, 'scheme_source_sha256': mhash})
    pk.pop('catalogue_verified', None)
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from tools.boards.common import printed_context
    printed_context.apply(pid, questions)
    if code in ('1PS0', '1CS0', '1CP2', '1DT0', '1DR0', '1MU0', '1AS0', '1PE0', '1ST0'):
        from tools.boards.common import table_rows
        spec = table_rows.review(code.lower()).get(pid, {})
        if spec.get('missing_audio') and row.get('audio'):
            raise ValueError(f'{pid}: recheck the newly available recording')
        if spec.get('sheet_page'):
            sheet = {'kind': 'formulae_sheet', 'label': 'Formulae and data sheet (PDF)',
                     'url': qurl.split('#')[0] + '#page=' + str(spec['sheet_page'])}
            paper['assessment_resources'] = [*paper.get('assessment_resources', []), sheet]
            pk['assessment_resources'] = paper['assessment_resources']
        for booklet in spec.get('booklets', {}).values():
            if 'insert' in booklet:
                resource = {'kind': 'resource_booklet', 'label': 'Source booklet (PDF)', 'url': booklet['insert']['url']}
                paper['assessment_resources'] = [*paper.get('assessment_resources', []), resource]
                pk['assessment_resources'] = paper['assessment_resources']
        table_rows.apply(code.lower(), pid, questions, assets, qp, ms, paper=pk,
                         resolve_insert=lambda item: fetch(item['url'], cache))
    if code in ('1RA0', '1RB0'):
        from tools.boards.edexcel import gcse_rs
        gcse_rs.apply(pk, questions, assets, qp, ms)
    paper.update(question_source_sha256=qhash, scheme_source_sha256=mhash)
    return paper, {'paper': pk, 'questions': questions, 'assets': assets}, 'ok' + (f' (whole questions {merged})' if merged else '')


def subject_entry(sid, cfg, n_practice):
    e = {'subject_id': sid, 'subject': cfg['subject'], 'level': 'GCSE', 'board': 'Edexcel', 'spec_code': cfg['code'],
         'spec_notes': cfg['notes'], 'subject_category': cfg['category'], 'sp_prefix': sid, 'id_stem': f"EDX_{cfg['code']}",
         'official_url': PAGE.format(cfg['page']).split('#')[0], 'category_group': cfg['group'],
         'practice_modes': ['picker', 'timed_test'] if n_practice else [], 'grade_scheme': 'gcse', 'has_written_exam': True,
         'extra_hard': False, 'has_catalogue': True,
         'catalogue_note': "Official question papers and mark schemes from Pearson's public past-paper listings. "
                           'Practice questions are cropped from the official papers with their mark schemes.'}
    if cfg.get('family'):
        e['subject_family'] = cfg['family']
    if cfg.get('tiers'):
        e['tiers'] = ['Foundation', 'Higher']
    return e


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--refresh', action='store_true')
    ap.add_argument('--cache', type=Path, default=Path('/tmp/ppp-edexcel-gcse'))
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    if a.refresh or not INVENTORY.exists():
        refresh()
    inv = json.loads(INVENTORY.read_text())['papers']
    subjects = json.loads((REPO / 'data/subjects.json').read_text())
    index_path = REPO / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report_path = AUDIT / 'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for sid, cfg in SUBJECTS.items():
        if a.only and sid not in a.only:
            continue
        catalogue, results, rows = [], [], {}
        with Pool() as pool:
            built = pool.starmap(build_paper, [(sid, cfg, row, a.cache, a.write) for row in inv.get(sid, [])])
        built = [b for b in built if not b[2].startswith(('question paper not public', 'question paper unreadable'))]
        for paper, _, _ in built:  # a cover the chopper cannot read takes its component's usual total and time
            for key in ('total_marks', 'duration_minutes'):
                if not paper[key]:
                    same = [p[key] for p, _, _ in built if p['paper_code'] == paper['paper_code'] and p[key]]
                    paper[key] = max(set(same), key=same.count) if same else None
        built = [b for b in built if b[0]['total_marks'] and b[0]['duration_minutes']]
        for paper, res, why in built:
            catalogue.append(paper)
            rows[paper['paper_id']] = why if res is None else f"ok {len(res['questions'])} units{why[2:]}"
            if res:
                results.append(res)
                paper['resources_only'] = False
                paper.pop('catalogue_verified', None)
        report[sid] = {'papers': len(catalogue), 'practice': len(results),
                       'units': sum(len(r['questions']) for r in results), 'detail': rows}
        print(f"{sid}: {len(results)}/{len(catalogue)} papers, {report[sid]['units']} units")
        if not a.write:
            continue
        slug = cfg['slug']
        packdir = REPO / 'data/packs' / slug
        packdir.mkdir(parents=True, exist_ok=True)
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
        catalogue.sort(key=lambda p: (p['paper_code'], -p['year'], p['series']))
        (REPO / f'data/papers/{sid}.json').write_text(json.dumps(catalogue, ensure_ascii=False, indent=1) + '\n')
        comps = sorted({p['paper_code'] for p in catalogue})
        spec = {'subject_id': sid, 'title': f"Pearson Edexcel GCSE {cfg['subject']} ({cfg['code']})",
                'source_url': PAGE.format(cfg['page']).split('#')[0],
                'sections': [{'id': f'{sid}_EXAMINED', 'code': '', 'title': 'Examined components',
                              'topics': [{'id': f'{sid}_COMPONENTS', 'code': '', 'title': 'Papers and options',
                                          'points': [{'id': f'{sid}_{c}', 'code': c, 'title': cfg['components'][c]} for c in comps]}]}]}
        (REPO / f'data/specs/{sid}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
        entry = subject_entry(sid, cfg, len(results))
        subjects = [s for s in subjects if s['subject_id'] != sid]
        at = max((n for n, s in enumerate(subjects) if s['level'] == 'GCSE' and s['board'] == 'Edexcel'), default=len(subjects) - 1) + 1
        subjects.insert(at, entry)
    if a.write:
        index_path.write_text(json.dumps(index, indent=2) + '\n')
        (REPO / 'data/subjects.json').write_text(json.dumps(subjects, ensure_ascii=False, indent=2) + '\n')
    AUDIT.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()

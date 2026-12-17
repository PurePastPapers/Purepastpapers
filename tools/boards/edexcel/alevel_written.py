#!/usr/bin/env python3
"""Build interactive practice banks for Pearson Edexcel A level written papers.

  python3 tools/boards/edexcel/alevel_written.py --cache ../edexcel-alevel-sources --fetch [--only 9EC0]

For each spec in SPECS: reads Pearson's public exam-materials catalogue (Algolia servlet),
downloads every A level question paper and mark scheme (--fetch), splits each paper into
mark-bearing units (tools/boards/edexcel/segment.py), crops each unit, its shared stimulus
and, where the scheme labels it, its mark scheme, then writes packs, the paper catalogue,
the component-level spec and the subject record. A paper is only split when its units add
up to the printed paper total (allowing for optional questions); otherwise it stays as
official links. Run tools/assets/compact.py --slug <slug> afterwards.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

warnings.filterwarnings('ignore')
import fitz  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from segment import units as split_units, cover_info, scored, lines  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools/physics'))
from render import SourceRenderer  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools/assets'))
from package_catalogue import package_catalogue  # noqa: E402
sys.path.insert(0, str(ROOT))
from tools.boards.common import reviewed_regions  # noqa: E402

# Some printed diagrams have no text layer, and several grids contain
# mark ranges that look like question numbers in the left column.
SCHEME_REVIEWS = json.loads(Path(__file__).with_name('alevel-written-schemes.json').read_bytes())

HOST = 'https://qualifications.pearson.com'
SERVLET = HOST + '/services/pearson/algolia/GET.servlet?fq=category%3A%22Pearson-UK%3ASpecification-Code%2F{}%22'
SPECS = {
    '9EC0': dict(subject_id='EDX_ALEVEL_ECON_9EC0', subject='Economics A', slug='edxalecona', algolia='al15-economics-a',
                 course='economics-a-2015', category=('Humanities / Mixed', 'humanities'),
                 notes='Markets and business behaviour; The national and global economy; Microeconomics and macroeconomics'),
    '9EB0': dict(subject_id='EDX_ALEVEL_ECON_9EB0', subject='Economics B', slug='edxaleconb', algolia='al15-economics-b',
                 course='economics-b-2015', category=('Humanities / Mixed', 'humanities'),
                 notes='Markets, consumers and firms; The wider economic environment; The economic environment and business'),
    '9BS0': dict(subject_id='EDX_ALEVEL_BUS_9BS0', subject='Business', slug='edxalbus', algolia='al15-business',
                 course='business-2015', category=('Humanities / Mixed', 'humanities'),
                 notes='Marketing, people and global businesses; Business activities, decisions and strategy; Investigating business in a competitive environment'),
    '9EN0': dict(subject_id='EDX_ALEVEL_ENGLANG_9EN0', subject='English Language', slug='edxalenglang', algolia='al15-eng-lang',
                 course='english-language-2015', category=('Humanities (Essay)', 'arts'),
                 notes='Language Variation; Child Language; Investigating Language (written papers; coursework not included)'),
    '9EL0': dict(subject_id='EDX_ALEVEL_ENGLANGLIT_9EL0', subject='English Language and Literature', slug='edxallanglit',
                 algolia='al15-eng-langlit', course='english-language-and-literature-2015', category=('Humanities (Essay)', 'arts'),
                 notes='Voices in Speech and Writing; Varieties in Language and Literature (written papers; coursework not included)'),
    '9RS0': dict(subject_id='EDX_ALEVEL_RS_9RS0', subject='Religious Studies', slug='edxalrs', algolia='al16-religiousstudies',
                 course='religious-studies-2016', category=('Humanities (Essay)', 'humanities'),
                 notes='Philosophy of Religion; Religion and Ethics; New Testament Studies or Study of Religion (one of six religions)'),
}
FILE = re.compile(r'(9[a-z]{2}0)[-_](\d[0-9a-f])[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$', re.I)
MONTH_SERIES = {'05': 'June', '06': 'June', '07': 'June', '10': 'October', '11': 'November', '01': 'January'}
X0, X1 = 0.055, 0.945


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(text + '\n')


def fetch(url, path):
    if path.exists() and path.stat().st_size > 1000:
        return
    subprocess.run(['curl', '-s', '--fail', '--max-time', '150', '--retry', '2', '-o', str(path), url], check=False)


def inventory(code, cache, do_fetch):
    spec = SPECS[code]
    index = cache / f"{spec['algolia']}.json"
    if do_fetch or not index.exists():
        fetch(SERVLET.format(spec['algolia']), index)
    records = json.loads(index.read_text())['searchResults']['algoliaRecords']
    docs = {}
    for item in records:
        url = item['url']
        name = url.rsplit('/', 1)[-1]
        m = FILE.fullmatch(name)
        if not m or m[1].upper() != code or '/secure/' in url:
            continue
        comp, kind, date = m[2].upper(), m[3].lower(), m[4]
        docs.setdefault(comp, []).append({'kind': 'que' if kind == 'que' else 'pef' if kind == 'pef' else 'ms',
                                          'date': date, 'file': name, 'url': HOST + quote(url, safe='/:()_-.')})
    papers = []
    for comp, items in sorted(docs.items()):
        for qp in sorted((d for d in items if d['kind'] == 'que'), key=lambda d: d['date']):
            year, month = int(qp['date'][:4]), qp['date'][4:6]
            series = MONTH_SERIES.get(month, 'June')

            def after(kind):
                later = sorted((d for d in items if d['kind'] == kind and qp['date'] < d['date'] <= f'{year + 1}0331'),
                               key=lambda d: d['date'])
                return later[0] if later else None
            papers.append({'code': code, 'component': comp, 'year': year, 'series': series,
                           'paper_id': f'EDX_{code}_{year}_{series.upper()}_{comp}',
                           'qp': qp, 'ms': after('ms'), 'er': after('pef')})
    if do_fetch:
        for p in papers:
            for key in ('qp', 'ms', 'er'):
                if p[key] and key != 'er':
                    fetch(p[key]['url'], cache / p[key]['file'])
    return papers


def label(u):
    return f"{u['q']}{'(' + u['part'] + ')' if u['part'] else ''}{'(' + u['sub'] + ')' if u['sub'] else ''}"


def uid(paper_id, u):
    return f"{paper_id}_Q{u['q']:02d}{(u['part'] or '').upper()}{('_' + u['sub'].upper()) if u['sub'] else ''}"


def page_extent(doc, pi):
    ys = [(l['y0'], l['y1']) for l in lines(doc[pi]) if l['y0'] < 0.94 and l['y1'] > 0.04
          and not re.fullmatch(r'[.\s]{8,}', l['text']) and 'DO NOT WRITE' not in l['text']
          and not re.search(r'\*[A-Z0-9]{8,}\*', l['text'])]
    if not ys:
        return None
    return min(y for y, _ in ys), max(y for _, y in ys)


def span_regions(doc, a, b, max_pages=6):
    """Regions from event a's top to event b's bottom (b may be on a later page)."""
    out = []
    for pi in range(a['page'], b['page'] + 1):
        ext = page_extent(doc, pi)
        if ext is None:
            continue
        top = a['y0'] - 0.006 if pi == a['page'] else ext[0] - 0.006
        bottom = b['y1'] + 0.006 if pi == b['page'] else ext[1] + 0.008
        if bottom - top > 0.01:
            out.append({'page': pi + 1, 'bbox': [X0, round(max(top, 0.02), 5), X1, round(min(bottom, 0.95), 5)]})
    return out[:max_pages]


def before(doc, a, b):
    """Regions from a's top down to just above b."""
    end = dict(b)
    if b['page'] == a['page']:
        end['y1'] = b['y0'] - 0.008
        return span_regions(doc, a, end) if end['y1'] - a['y0'] > 0.012 else []
    ext = page_extent(doc, b['page'])
    end['y1'] = b['y0'] - 0.008
    regs = span_regions(doc, a, {**end, 'page': b['page'] - 1, 'y1': 0.94}) if b['page'] - 1 >= a['page'] else []
    if ext and b['y0'] - ext[0] > 0.02:
        regs.append({'page': b['page'] + 1, 'bbox': [X0, round(ext[0] - 0.006, 5), X1, round(b['y0'] - 0.008, 5)]})
    return regs


LABEL = re.compile(r'^(?:Question\s+(?:Number\s+)?)?(\d{1,2})\s*(?:\(([a-h])\))?\s*(?:\((i{1,3}|iv|v|vi)\))?(?=\s|$)')


def scheme_marks(doc):
    """Ordered (key, page, y0) label hits in the scheme's left column."""
    hits = []
    for pi in range(1, len(doc)):
        for l in lines(doc[pi]):
            for text, x in l['spans']:
                if x > 0.26:
                    continue
                m = LABEL.match(text.strip())
                if m and not re.match(r'^\d{1,2}\s+(marks?|No |A |An |The |[a-z])', text.strip()):
                    hits.append(((int(m[1]), m[2], m[3]), pi, l['y0']))
                elif m and re.match(r'^\d{1,2}\s+\d{1,2}\s+marks', text.strip()):
                    hits.append(((int(m[1]), None, None), pi, l['y0']))
    return hits


def scheme_regions(doc, hits, keys):
    """Map unit keys to scheme regions: a part's own row block, else its question's block."""
    wanted = set(keys) | {(k[0], None, None) for k in keys} | {(k[0], k[1], None) for k in keys}
    seq, last = [], (0, '', '')
    for key, pi, y in hits:
        if key not in wanted:
            continue
        norm = (key[0], key[1] or '', key[2] or '')
        if norm <= last or any(s[0] == key for s in seq):
            continue
        seq.append((key, pi, y)); last = norm
    blocks = {}
    for i, (key, pi, y) in enumerate(seq):
        if i + 1 < len(seq):
            nk, npi, ny = seq[i + 1]
        else:
            nk, npi, ny = None, min(len(doc) - 1, pi + 3), 0.95
        if npi - pi > 4:
            npi, ny = pi + 4, 0.95
        else:
            heads = [l['y0'] for l in lines(doc[npi]) if re.match(r'^Question\b', l['text']) and 0 < ny - l['y0'] < 0.07]
            if heads:
                ny = min(heads)
        a = {'page': pi, 'y0': y}
        b = {'page': npi, 'y0': ny, 'y1': ny}
        regs = before(doc, a, b) if (npi, ny) != (pi, y) else []
        if regs:
            blocks[key] = regs
    out = {}
    for k in keys:
        for cand, scope in ((k, 'part'), ((k[0], k[1], None), 'parent_part'), ((k[0], None, None), 'full_question')):
            if cand in blocks:
                if scope == 'parent_part' and not k[2]:
                    continue
                out[k] = (blocks[cand], scope if k[1] else 'full_question', cand)
                break
    return out


def booklet_page(doc, ev):
    ends = [e for e in ev if e['kind'] == 'end']
    last = max((e['page'] for e in ends), default=None)
    if last is None:
        return None
    for pi in range(last + 1, len(doc)):
        if re.search(r'Source Booklet|Insert|Text [A-Z]\b|Extract', doc[pi].get_text(), re.I):
            return pi + 1
    return None


def build_paper(args):
    code, paper, cache = args
    spec = SPECS[code]
    out = {'paper_id': paper['paper_id'], 'status': 'links_only'}
    qp_path = cache / paper['qp']['file']
    if not qp_path.exists() or qp_path.read_bytes()[:5] != b'%PDF-':
        out['reason'] = 'question paper missing'
        return out
    doc = fitz.open(qp_path)
    cover = cover_info(doc)
    title = re.search(r'PAPER\s*\w+\s*:\s*([^\n]+)', doc[0].get_text(), re.I)
    out['component_title'] = ' '.join(title[1].split()).strip() if title else None
    out['total'], out['minutes'] = cover['total'], cover['minutes']
    out['qp_sha'] = sha(qp_path)
    if not paper['ms']:
        out['reason'] = 'mark scheme not yet published'
        return out
    ms_path = cache / paper['ms']['file']
    if not ms_path.exists() or ms_path.read_bytes()[:5] != b'%PDF-':
        out['reason'] = 'mark scheme missing'
        return out
    us, qtot, groups, ev = split_units(doc)
    if not us or not cover['total'] or not cover['minutes'] or scored(us, groups) != cover['total']:
        out['reason'] = f'units add up to {scored(us, groups) if us else 0}, paper total {cover["total"]}'
        return out
    inchoice = {id(x) for g in groups for m in g['members'] for x in m}
    for qn, total in qtot.items():
        mine = [x for x in us if x['q'] == qn]
        if not any(id(x) in inchoice for x in mine) and sum(x['marks'] for x in mine) != total:
            out['reason'] = f'question {qn} parts add up to {sum(x["marks"] for x in mine)} of {total}'
            return out
    ms = fitz.open(ms_path)
    keys = [(u['q'], u['part'], u['sub']) for u in us]
    schemes = scheme_regions(ms, scheme_marks(ms), keys)
    pid = paper['paper_id']
    slug = spec['slug']
    ms_sha = sha(ms_path)
    reviewed = SCHEME_REVIEWS.get(pid, {}).get('units', {})
    asset_dir = ROOT / 'assets' / slug / pid
    qp_r, ms_r = SourceRenderer(str(qp_path)), SourceRenderer(str(ms_path))
    booklet = booklet_page(doc, ev)
    events_only = [e for e in ev if e['kind'] != 'line']
    questions, stems = [], {}
    comp = paper['component']
    for u in us:
        qid = uid(pid, u)
        name = qid[len(pid) + 1:]
        own = span_regions(doc, u['part_start'], u['end']) if u['part_start'] and u['sub'] else []
        if own:
            first_sub = min((x for x in us if x['q'] == u['q'] and x['part'] == u['part'] and x['sub']),
                            key=lambda x: (x['start']['page'], x['start']['y0']))['start']
            own = before(doc, u['part_start'], first_sub) + span_regions(doc, u['start'], u['end'])
        else:
            own = span_regions(doc, u['start'], u['end'])
        if not own:
            out['reason'] = f'no crop for {label(u)}'
            return out
        qp_r.render(own, asset_dir / f'{name}.webp')
        # shared stimulus: from the question's start (or previous boundary) to its first unit
        if u['q'] not in stems:
            first = min((x for x in us if x['q'] == u['q']), key=lambda x: (x['start']['page'], x['start']['y0']))['start']
            start = u['q_start']
            prev = [e for e in events_only if e['kind'] in ('total', 'end', 'section')
                    and (e['page'], e['y0']) < (start['page'], start['y0'])]
            if prev and prev[-1]['page'] < start['page']:
                boundary = prev[-1]
                start = {**boundary, 'y0': boundary['y1'] + 0.004}
            stem = before(doc, start, first) if first is not start and (first['page'], first['y0']) > (start['page'], start['y0']) else []
            stem = [r for r in stem if r['bbox'][3] - r['bbox'][1] > 0.03][:6]
            stems[u['q']] = None
            if stem:
                qp_r.render(stem, asset_dir / f"Q{u['q']:02d}_stem.webp")
                stems[u['q']] = (f"assets/{slug}/{pid}/Q{u['q']:02d}_stem.webp", stem)
        key = (u['q'], u['part'], u['sub'])
        scheme = schemes.get(key)
        if name in reviewed:
            scheme = (reviewed[name]['s'], 'part' if u['part'] else 'full_question', key)
        scheme_url = ''
        if scheme:
            if name not in reviewed:
                ms_r.render(scheme[0], asset_dir / f'{name}_scheme.webp')
            scheme_url = f'assets/{slug}/{pid}/{name}_scheme.webp'
        page = u['start']['page'] + 1
        qp_url, ms_url = paper['qp']['url'], paper['ms']['url']
        resources = [{'kind': 'question_pdf', 'label': 'Official full question paper (PDF)', 'url': f'{qp_url}#page={page}'}]
        if booklet:
            resources.append({'kind': 'source_booklet', 'label': 'Source booklet in the official paper (PDF)', 'url': f'{qp_url}#page={booklet}'})
        marks = u['marks']
        text = ' '.join(e['text'] for e in ev if e['kind'] == 'line' and e['page'] == u['start']['page']
                        and u['start']['y0'] - 0.001 <= e['y0'] <= (u['end']['y1'] if u['end']['page'] == u['start']['page'] else 1))
        text = re.sub(r'\s+', ' ', re.sub(r'\.{4,}', ' ', text)).strip()[:300]
        context = {'official_resources': resources, 'full_question_pdf_url': f'{qp_url}#page={page}',
                   'full_scheme_pdf_url': ms_url, 'official_scheme_required': True}
        if stems.get(u['q']):
            context['stem_image_url'] = stems[u['q']][0]
        scope = scheme[1] if scheme else ('part' if u['part'] else 'full_question')
        rec = {
            'question_id': qid, 'subject_id': spec['subject_id'], 'subject': spec['subject'], 'board': 'Edexcel',
            'level': 'A-Level', 'spec_code': code, 'qualification_code': code, 'year': paper['year'],
            'series': paper['series'], 'is_as': False, 'is_official_sample': False, 'paper_id': pid,
            'source_type': 'real_past_paper', 'is_sample': False, 'subject_category': spec['category'][0],
            'component': comp, 'question_number': str(u['q']), 'scheme_question_number': label(u),
            'marks': marks, 'estimated_minutes': max(1, round(marks * cover['minutes'] / cover['total'])),
            'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 8 else 'hard',
            'extended_response': marks >= 8, 'scheme_scope': scope,
            'primary_spec_points': [f'EDX_{code}_COMPONENT_{comp}'], 'crossover_spec_points': [],
            'preview_text': text, 'include_in_custom_pool': True, 'context': context,
            'content': {'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{name}.webp',
                        'mark_scheme_html': '', 'mark_scheme_image_url': scheme_url},
            'provenance': {
                'review_status': 'source_verified', 'reviewer_type': 'model', 'tag_review': 'component_only',
                'difficulty_basis': 'Printed tariff estimate',
                'question_source_url': f'{qp_url}#page={page}',
                'scheme_source_url': f"{ms_url}#page={scheme[0][0]['page']}" if scheme else ms_url,
                'question_source_sha256': out['qp_sha'], 'scheme_source_sha256': ms_sha,
                'printed_tariffs': [marks], 'original_parts': [p for p in (f"({u['part']})" if u['part'] else None, f"({u['sub']})" if u['sub'] else None) if p],
                'source_regions': own, 'context_regions': stems[u['q']][1] if stems.get(u['q']) else [],
                'scheme_regions': scheme[0] if scheme else [],
                'segmentation': 'printed_labels_and_tariffs_match_paper_total',
            },
        }
        if u['part']:
            rec['parent_question_id'] = f"{pid}_Q{u['q']:02d}"
            rec['part_label'] = f"({u['part']})" + (f"({u['sub']})" if u['sub'] else '')
        if scheme and scope != 'part':
            rec['scheme_part'] = label({'q': scheme[2][0], 'part': scheme[2][1], 'sub': scheme[2][2]})
        questions.append(rec)
    if reviewed:
        # Use the same paper hash, tariff and asset checks as packed replays.
        images = {}
        with TemporaryDirectory() as temp:
            def render(source, regions):
                output = Path(temp) / 'scheme.webp'
                ms_r.render(regions, output)
                return output.read_bytes()

            reviewed_regions.apply(SCHEME_REVIEWS, pid, questions, images, doc, ms, render)
        for name, raw in images.items():
            (asset_dir / name).write_bytes(raw)
    ids = {id(u): q['question_id'] for u, q in zip(us, questions)}
    out.update(status='split', questions=questions,
               choice_groups=[[[ids[id(x)] for x in m] if len(m) > 1 else ids[id(m[0])] for m in g['members'] if m] for g in groups],
               choice_choose=[g['n'] for g in groups], booklet_page=booklet,
               scheme_matched=sum(1 for q in questions if q['content']['mark_scheme_image_url']))
    return out


def paper_record(code, paper, built):
    spec = SPECS[code]
    title = built.get('component_title') or f"Paper {paper['component']}"
    rec = {'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper', 'subject_id': spec['subject_id'],
           'board': 'Edexcel', 'level': 'A-Level', 'subject': spec['subject'], 'spec_code': code,
           'qualification_code': code, 'is_sample': False, 'is_official_sample': False, 'is_as': False,
           'year': paper['year'], 'series': paper['series'], 'paper_code': paper['component'],
           'official_paper_code': f"{code}/{paper['component']}", 'tier': None,
           'title': f"{paper['series']} {paper['year']} · {title}",
           'total_marks': built.get('total') or 0, 'duration_minutes': built.get('minutes') or 0,
           'resources_only': built['status'] != 'split', 'catalogue_verified': True, 'question_ids': [],
           'full_paper_pdf_url': paper['qp']['url'],
           'official_source_url': f"{HOST}/en/qualifications/edexcel-a-levels/{spec['course']}.coursematerials.html"}
    if paper['ms']:
        rec['full_mark_scheme_pdf_url'] = paper['ms']['url']
    if paper['er']:
        rec['examiner_report_url'] = paper['er']['url']
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--only', action='append')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    codes = a.only or list(SPECS)
    subjects, ledger = [], {}
    for code in codes:
        spec = SPECS[code]
        papers = inventory(code, a.cache, a.fetch)
        with ProcessPoolExecutor(a.jobs) as pool:
            built = list(pool.map(build_paper, [(code, p, a.cache) for p in papers]))
        sid, slug = spec['subject_id'], spec['slug']
        catalogue, pack_files, comps = [], [], {}
        for paper, b in zip(papers, built):
            rec = paper_record(code, paper, b)
            if not rec['total_marks'] or not rec['duration_minutes']:
                ledger[paper['paper_id']] = {'status': 'skipped', 'reason': 'cover unreadable'}
                continue
            comps.setdefault(paper['component'], b.get('component_title'))
            catalogue.append(rec)
            ledger[paper['paper_id']] = {k: b.get(k) for k in ('status', 'reason', 'scheme_matched', 'booklet_page') if b.get(k) is not None}
            if b['status'] != 'split':
                continue
            pack_paper = {**rec, 'question_ids': [q['question_id'] for q in b['questions']]}
            del pack_paper['resources_only'], pack_paper['catalogue_verified']
            if b['choice_groups']:
                pack_paper['choice_groups'] = b['choice_groups']
                pack_paper['choice_choose'] = b['choice_choose']
                pack_paper['choice_note'] = 'Some questions are optional: answer the number of options the paper asks for.'
            pack = {'pack_id': paper['paper_id'].lower(), 'papers': [pack_paper], 'questions': b['questions']}
            write_json(ROOT / 'data/packs' / slug / f"{paper['paper_id']}.json", pack)
            package_catalogue(ROOT, ROOT / 'data/packs' / slug / f"{paper['paper_id']}.json", slug, paper['paper_id'])
            pack_files.append(f"{slug}/{paper['paper_id']}.json")
        catalogue.sort(key=lambda r: (-r['year'], r['series'], r['paper_code']))
        write_json(ROOT / 'data/papers' / f'{sid}.json', catalogue)
        qfile = ROOT / 'data/questions' / f'{sid}.json'
        if not qfile.exists():
            qfile.write_text('[]\n')
        write_json(ROOT / 'data/specs' / f'{sid}.json', {
            'subject_id': sid, 'title': f"Pearson Edexcel A level {spec['subject']} ({code})",
            'source_url': f"{HOST}/en/qualifications/edexcel-a-levels/{spec['course']}.html",
            'sections': [{'id': f'EDX_{code}_WRITTEN', 'code': '', 'title': 'Written assessment', 'topics': [{
                'id': f'EDX_{code}_COMPONENTS', 'code': '', 'title': 'Paper components',
                'points': [{'id': f'EDX_{code}_COMPONENT_{c}', 'code': c, 'title': t or f'Paper {c}'}
                           for c, t in sorted(comps.items())]}]}]})
        split = sum(1 for b in built if b['status'] == 'split')
        subjects.append({
            'subject_id': sid, 'level': 'A-Level', 'subject': spec['subject'], 'board': 'Edexcel', 'spec_code': code,
            'spec_notes': spec['notes'], 'subject_category': spec['category'][0], 'category_group': spec['category'][1],
            'sp_prefix': f'EDX_{code}_COMPONENT', 'id_stem': f'EDX_{code}',
            'official_url': f"{HOST}/en/qualifications/edexcel-a-levels/{spec['course']}.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials",
            'practice_modes': ['picker', 'timed_test'] if split else [], 'grade_scheme': 'alevel',
            'has_written_exam': True, 'extra_hard': False, 'has_catalogue': True,
            'catalogue_note': f'Official Pearson question paper, mark scheme and examiner report links; {split} of {len(catalogue)} papers are split into interactive questions.',
        })
        imports = ROOT / 'data/imports' / slug
        write_json(imports / 'subject-registry-fragment.json', subjects[-1])
        write_json(imports / 'pack-index-fragment.json', {'packs': [{'file': f, 'subject_id': sid} for f in pack_files]})
        write_json(ROOT / 'docs/audits/edexcel-alevel-written' / f'{code}-ledger.json',
                   {k: v for k, v in ledger.items() if k.startswith(f'EDX_{code}_')})
        print(code, f'{split}/{len(catalogue)} split', sum(len(b.get('questions', [])) for b in built), 'questions',
              sum(b.get('scheme_matched', 0) for b in built), 'scheme crops')


if __name__ == '__main__':
    main()

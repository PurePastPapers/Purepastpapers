#!/usr/bin/env python3
"""Chop OCR written papers (catalogue entries) into interactive practice banks.

Usage: python3 -m tools.boards.ocr.written_bank CODE [CODE ...] --sources DIR [--report FILE] [--write] [--fetch]

CODE is a key of written_quals.json (e.g. J203). Each catalogue paper in data/papers/<SUBJECT>.json
is read with its official question paper and mark scheme (PDFs cached by file name in DIR; --fetch
downloads missing ones from the catalogue URLs). A specimen whose scheme is a later page of the same
PDF ("...pdf#page=21") is split at that page.

OCR prints each tariff in brackets at the right ("[2]"). Every tariff becomes one scored unit whose crop
runs from the first printed line after the previous unit to its own tariff, so stems, sources and
graphs above a part stay with it. Part labels ("3 (b) (ii)") come from the left margin. The unit's
mark scheme is cropped from the scheme table row carrying the same label, falling back to the whole
question. A paper is imported only when every unit has a scheme crop and the tariffs add up to the
cover total ("The total mark for this paper is 90"). Crops are source pixels, never re-typed.

Spec points: the section heading printed above a question (e.g. "Section A / Criminal Psychology")
selects a topic from the config; keyword rules pick the point within it.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr.crop_regions import render, reviewed_prompt_regions

QUALS = Path(__file__).resolve().parent / 'written_quals.json'
VERSION = 'ocr-written-bank-v1'

TARIFF = re.compile(r'\[(\d{1,2})\]\s*$')
QLABEL = re.compile(r'^(\d{1,2})\*?(?:\s*\(\s?([a-z])\s?\))?(?:\s*\(\s?([ivx]+)\s?\))?\*?(?=\s|$)')
PLABEL = re.compile(r'^\(\s?([a-z])\s?\)(?:\s*\(\s?([ivx]+)\s?\))?\*?(?=\s|$)')
RLABEL = re.compile(r'^\(\s?([ivx]+)\s?\)\*?(?=\s|$)')
SECTION = re.compile(r'^Section [A-D]\b')
STOP = re.compile(r'^(END OF QUESTION PAPER|ADDITIONAL ANSWER SPACE|Copyright Information)', re.I)
NOISE = re.compile(r'^(©\s?OCR.*|Turn over.*|\d{1,2}$|PLEASE DO NOT WRITE.*|DO NOT WRITE.*|\*\s*\S*\s*\*$|BLANK PAGE.*)', re.I)
TOTAL = re.compile(r'total mark for this paper is (\d+)', re.I)
MS_END = re.compile(r'^(Need to get in touch|Appendix|Assessment Objectives? grid|APPENDIX)', re.I)
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def split_url(url):
    base, _, frag = url.partition('#')
    m = re.search(r'page=(\d+)', frag)
    return Path(base).name, int(m.group(1)) if m else None


def fetch(url, dest):
    name, _ = split_url(url)
    path = dest / name
    if not path.exists():
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(['curl', '-sfL', '-m', '120', '-o', str(path), url.partition('#')[0]], check=False)
    return path if path.exists() and path.stat().st_size > 1000 else None


def rows_of(page):
    out = []
    for r in page.extract_text_lines():
        if 35 < r['top'] < page.height - 30 and 15 < r['x0']:
            out.append({'text': r['text'].strip(), 'top': r['top'], 'bottom': r['bottom'], 'x0': r['x0'], 'x1': r['x1']})
    return out


def graphics(page):
    out = []
    for obj in page.images + page.rects + page.curves:
        h, w = obj['bottom'] - obj['top'], obj['x1'] - obj['x0']
        if h > 0.7 * page.height or h < 12 or w < 30 or obj['top'] < 40 or obj['bottom'] > page.height - 40:
            continue
        out.append((obj['top'], obj['bottom']))
    return out


class Labeller:
    """Reads printed labels in paper order; a candidate must continue the sequence."""

    def __init__(self):
        self.q, self.p, self.r = 0, None, None

    def read(self, text, x0, qmargin):
        m = QLABEL.match(text)
        if m and x0 <= qmargin + 8:
            q = int(m.group(1))
            if q == self.q + 1 or (q == self.q and m.group(2) and m.group(2) != self.p):
                self.q, self.p, self.r = q, m.group(2), m.group(3)
                return self.label()
        m = PLABEL.match(text)
        if m and self.q and x0 <= qmargin + 45:
            p = m.group(1)
            if (self.p is None and p == 'a') or (self.p and ord(p) == ord(self.p) + 1):
                self.p, self.r = p, m.group(2)
                return self.label()
        m = RLABEL.match(text)
        if m and self.q and self.p and x0 <= qmargin + 70:
            r = m.group(1)
            if r in ROMAN and ((self.r is None and r == 'i') or (self.r in ROMAN and ROMAN.index(r) == ROMAN.index(self.r) + 1)):
                self.r = r
                return self.label()
        return None

    def label(self):
        return f'{self.q}' + (f'({self.p})' if self.p else '') + (f'({self.r})' if self.r else '')


def extract_paper(pdf, last_page=None):
    """Returns (units, total) where units are [{label, q, marks, regions, section}]."""
    dims = [(p.width, p.height) for p in pdf.pages]
    cover = ' '.join(r['text'] for r in rows_of(pdf.pages[0]))
    t = TOTAL.search(cover)
    total = int(t.group(1)) if t else None
    stream = []
    pages = pdf.pages[1:last_page] if last_page else pdf.pages[1:]
    for pi, page in enumerate(pages, start=1):
        rows = rows_of(page)
        if any(STOP.match(r['text']) for r in rows):
            stream += [(pi, r) for r in rows[:next(i for i, r in enumerate(rows) if STOP.match(r['text']))]]
            stream.append((pi, {'gfx': graphics(page)}))
            break
        stream += [(pi, r) for r in rows]
        stream.append((pi, {'gfx': graphics(page)}))
    starts = [r['x0'] for _, r in stream if 'text' in r and QLABEL.match(r['text'])]
    qmargin = min(starts) if starts else 50
    lab = Labeller()
    units, band, label, section, heading_next = [], None, None, None, False
    for pi, row in stream:
        if 'gfx' in row:
            continue
        text = row['text']
        if SECTION.match(text):
            rest = text.split(None, 2)[2:] if len(text.split()) > 2 else []
            section = {'name': ' '.join(text.split()[:2]), 'topic': ' '.join(rest).strip(' :–-')}
            heading_next = not section['topic']
            continue
        if heading_next and section is not None:
            if not QLABEL.match(text):
                section['topic'] = text
                heading_next = False
                continue
            heading_next = False
        got = lab.read(text, row['x0'], qmargin)
        if got:
            label = got
        if NOISE.match(text) and not TARIFF.search(text):
            continue
        if band is None:
            band = []
        band.append((pi, row))
        m = TARIFF.search(text)
        if m and label and row['x1'] > dims[pi][0] * 0.7 and not re.search(r'Total', text, re.I):
            units.append({'label': label, 'q': lab.q, 'marks': int(m.group(1)), 'rows': band,
                          'section': dict(section) if section else None,
                          'text': ' '.join(r['text'] for _, r in band)})
            band = None
    gfx_by_page = {pi: row['gfx'] for pi, row in stream if 'gfx' in row}
    prev_end = {}
    for u in units:
        bands = {}
        for pi, row in u['rows']:
            b = bands.setdefault(pi, [row['top'], row['bottom']])
            b[0], b[1] = min(b[0], row['top']), max(b[1], row['bottom'])
        regions = []
        for pi in sorted(bands):
            top, bottom = bands[pi]
            floor = prev_end.get(pi, 40)
            for gt, gb in gfx_by_page.get(pi, []):
                if gt >= floor - 1 and gb <= top + 2 and gt < top:
                    top = min(top, gt)
                if top < gt < bottom and gb > bottom and gb - bottom < 400:
                    bottom = gb
            w, h = dims[pi]
            regions.append({'page': pi + 1, 'bbox': [round(15 / w, 5), round(max(35, top - 5) / h, 5),
                                                     round((w - 15) / w, 5), round(min(h - 30, bottom + 5) / h, 5)]})
            prev_end[pi] = bottom
        u['regions'] = regions
        del u['rows']
    seen = {}
    for u in units:
        n = seen.get(u['label'], 0)
        seen[u['label']] = n + 1
        if n:
            u['label'] += f'#{n}'
    return units, total


def ms_pattern(label):
    """Scheme label: the full form ("4 (a) (ii)", "4 a ii"), or a short continuation row that
    prints only the new part ("ii", "(b)") in split label columns."""
    if '#' in label:
        return None
    m = re.match(r'(\d+)((?:\([a-z]+\))*)$', label)
    q, parts = m.group(1), re.findall(r'\(([a-z]+)\)', m.group(2))
    full = r'\s*'.join([re.escape(q)] + [rf'\(?\s?{p}\s?\)?' for p in parts])
    alts = [rf'(?:Q(?:uestion)?\.?\s*)?{full}']
    if parts:
        alts.append(r'\s*'.join(rf'\(?\s?{p}\s?\)?' for p in parts))
        if len(parts) == 2:
            alts.append(rf'\(?\s?{parts[1]}\s?\)?')
    return re.compile(rf'^(?:{"|".join(alts)})(?![\w(])')


def scheme_stream(pdf, first_page=0):
    stream, dims = [], [(p.width, p.height) for p in pdf.pages]
    started = False
    for pi, page in enumerate(pdf.pages):
        if pi < first_page:
            continue
        rows = rows_of(page)
        if not started:
            # The marking table starts on the first page with a "Question ... Mark" header.
            if any(re.match(r'^Question\b.*\b(Answer|Mark)', r['text']) for r in rows):
                started = True
            else:
                continue
        stream += [(pi, r) for r in rows if not NOISE.match(r['text']) and not re.match(r'^J\d{3}/\d{2} Mark Scheme', r['text'])]
    return stream, dims


def regions_between(stream, dims, a, b):
    """Scheme table rows a..b-1. A band ends where the next label's row starts (minus a little), so
    each crop holds the whole table row, borders included, and nothing of its neighbours."""
    bands = {}
    for pi, row in stream[a:b]:
        if MS_END.match(row['text']):
            break
        box = bands.setdefault(pi, [row['top'], row['bottom']])
        box[0], box[1] = min(box[0], row['top']), max(box[1], row['bottom'])
    nxt = stream[b] if b < len(stream) else None
    out = []
    for pi in sorted(bands):
        w, h = dims[pi]
        top, bottom = bands[pi]
        bottom = nxt[1]['top'] - 3 if nxt and nxt[0] == pi else bottom + 6
        out.append({'page': pi + 1, 'bbox': [round(15 / w, 5), round(max(30, top - 4) / h, 5), round((w - 15) / w, 5),
                                             round(min(h - 30, bottom) / h, 5)]})
    return out


def best_chain(stream, patterns, margin):
    cands = [[i for i, (_, row) in enumerate(stream) if pat and row['x0'] < margin and pat.match(row['text'])]
             for pat in patterns]
    best, top = {}, (0, ())
    for k, lines in enumerate(cands):
        new = {}
        for i in lines:
            prev = max(((n, c) for j, (n, c) in best.items() if j < i), default=(0, ()),
                       key=lambda x: (x[0], x[1][-1][1] if x[1] else -1))
            new[i] = (prev[0] + 1, prev[1] + ((k, i),))
        for i, v in new.items():
            if v[0] > best.get(i, (0,))[0]:
                best[i] = v
        for v in new.values():
            if v[0] > top[0] or (v[0] == top[0] and v[1][-1][1] > top[1][-1][1]):
                top = v
    return dict(top[1])


def extract_scheme(pdf, units, first_page=0):
    stream, dims = scheme_stream(pdf, first_page)
    if not stream:
        return None
    margin = min(r['x0'] for _, r in stream) + 40
    labels = [u['label'] for u in units]
    found = best_chain(stream, [ms_pattern(l) for l in labels], margin)
    if 0 not in found or len(found) < 0.6 * len(labels):
        # Question-level fallback.
        qs = list(dict.fromkeys(u['q'] for u in units))
        qfound = best_chain(stream, [re.compile(rf'^{q}(?!\d)') for q in qs], margin)
        if 0 not in qfound or len(qfound) < 0.8 * len(qs):
            return None
        starts = sorted(qfound.values())
        qreg = {}
        for k, q in enumerate(qs):
            a = qfound[max(i for i in qfound if i <= k)]
            nxt = [v for v in starts if v > a]
            qreg[q] = regions_between(stream, dims, a, nxt[0] if nxt else len(stream))
        return {u['label']: ('question', qreg[u['q']]) for u in units}
    starts = sorted(found.values())
    out = {}
    for k, label in enumerate(labels):
        j = max(i for i in found if i <= k)
        a = found[j]
        nxt = [v for v in starts if v > a]
        out[label] = ('part' if j == k else 'shared', regions_between(stream, dims, a, nxt[0] if nxt else len(stream)))
    return out


def apply_reviewed_question_regions(questions, assets, qp, slug, review, write):
    """Restore page-verified shared context and exact crop boundaries."""
    if sha(qp.read_bytes()) != review['question_source_sha256']:
        raise ValueError(f"{qp.name}: source PDF changed since the crop review")
    reviewed = {q['part_label']: q for q in questions}
    first, last = review['shared_questions']
    stem_regions = review['shared_stem_regions']
    stem = 'section_d_research_stem.webp'
    if write:
        assets[stem] = render(qp, stem_regions)
    for question in questions:
        if first <= int(question['question_number']) <= last:
            pid = question['paper_id']
            question.setdefault('context', {})['stem_image_url'] = f'assets/{slug}/{pid}/{stem}'
            question['provenance']['context_regions'] = stem_regions
    for label, regions in review['question_regions'].items():
        question = reviewed[label]
        question['provenance']['question_regions'] = regions
        if write:
            assets[Path(question['content']['question_image_url']).name] = render(qp, regions)
    for label, note in review['scheme_notes'].items():
        reviewed[label]['scheme_source_note'] = note


def apply_reviewed_resources(questions, paper, review):
    """Use official page links for shared sources and retain genuine answer dependencies."""
    url = paper['full_paper_pdf_url'].partition('#')[0]
    if not url.startswith('https://www.ocr.org.uk/'):
        raise ValueError(f"{paper['paper_id']}: the reviewed OCR source URL changed")
    by_label = {q['part_label']: q for q in questions}
    for entry in review['resources']:
        page = entry['page']
        resource = {'kind': 'question_pdf', 'label': f"{entry['label']} (PDF page {page})",
                    'url': f'{url}#page={page}'}
        for label in entry['questions']:
            official = by_label[label].setdefault('context', {}).setdefault('official_resources', [])
            if resource not in official:
                official.append(resource)
    for label, requirements in review.get('dependencies', {}).items():
        question = by_label[label]
        deps = question.setdefault('depends_on_question_ids', [])
        for required in requirements:
            qid = by_label[required]['question_id']
            if qid not in deps:
                deps.append(qid)

def spec_point(unit, cfg, points, sid_prefix):
    """Topic from the section heading (or question text), point from keyword rules."""
    hay = ((unit['section'] or {}).get('topic', '') + ' ').lower()
    text = unit['text'].lower()
    topic = None
    for key, prefix in cfg['topics'].items():
        if key in hay:
            topic = prefix
            break
    if topic is None:
        for key, prefix in cfg['topics'].items():
            if key in text:
                topic = prefix
                break
    topic = topic or cfg['default_topic']
    rules = cfg.get('point_rules', {}).get(topic) or cfg.get('point_rules', {}).get('*', [])
    code = f"{topic}.1"
    for pattern, suffix in rules:
        if re.search(pattern, text):
            code = f'{topic}.{suffix}'
            break
    if code not in points:
        code = f'{topic}.1'
    return points[code]


def difficulty(m):
    return 'easy' if m <= 2 else 'medium' if m <= 6 else 'hard'


def build_paper(paper, sources, cfg, points, subject, write, do_fetch):
    import pdfplumber
    qurl, msurl = paper.get('full_paper_pdf_url'), paper.get('full_mark_scheme_pdf_url')
    if not qurl or not msurl:
        return None, 'no paper or scheme link'
    qname, _ = split_url(qurl)
    msname, ms_page = split_url(msurl)
    qp = fetch(qurl, sources) if do_fetch else sources / qname
    ms = fetch(msurl, sources) if do_fetch else sources / msname
    if not qp or not qp.exists() or not ms or not ms.exists():
        return None, 'source PDF not available'
    try:
        with pdfplumber.open(qp) as pdf:
            units, total = extract_paper(pdf, (ms_page - 1) if ms_page and msname == qname else None)
    except Exception as e:  # noqa: BLE001
        return None, f'question paper unreadable: {e}'
    total = total or paper.get('total_marks')
    if not units:
        return None, 'no tariffs found'
    got = sum(u['marks'] for u in units)
    if got != total or total != paper.get('total_marks'):
        return None, f'marks {got} do not reconcile to {total} (catalogue {paper.get("total_marks")})'
    try:
        with pdfplumber.open(ms) as pdf:
            schemes = extract_scheme(pdf, units, (ms_page - 1) if ms_page else 0)
    except Exception as e:  # noqa: BLE001
        return None, f'mark scheme unreadable: {e}'
    if not schemes:
        return None, 'mark scheme labels not found'
    pid, slug, code = paper['paper_id'], cfg['slug'], paper['spec_code']
    per_min = paper['duration_minutes'] / paper['total_marks']
    questions, assets = [], {}
    counter = {}
    for u in units:
        qn = f"Q{u['q']:02d}"
        counter[qn] = counter.get(qn, 0) + 1
        qid = f"{pid}_{qn}_P{counter[qn]:02d}"
        scope, sregions = schemes[u['label']]
        stem = qid[len(pid) + 1:]
        if write:
            assets[f'{stem}.webp'] = render(qp, u['regions'])
            assets[f'{stem}_scheme.webp'] = render(ms, sregions)
        q = {
            'question_id': qid, 'parent_question_id': f'{pid}_{qn}', 'source_type': paper.get('paper_type', 'real_past_paper'),
            'is_sample': bool(paper.get('is_sample')), 'paper_id': pid, 'subject_id': subject['subject_id'],
            'board': subject['board'], 'level': subject['level'], 'subject': subject['subject'], 'spec_code': code,
            'qualification_code': paper.get('qualification_code', code), 'is_as': bool(paper.get('is_as')),
            'is_official_sample': bool(paper.get('is_official_sample')), 'subject_category': subject.get('subject_category'),
            'year': paper.get('year'), 'series': paper.get('series'), 'component': paper.get('paper_code'),
            'question_number': str(u['q']), 'part_label': u['label'], 'marks': u['marks'],
            'estimated_minutes': max(1, round(u['marks'] * per_min)), 'difficulty': difficulty(u['marks']),
            'primary_spec_points': [spec_point(u, cfg, points, subject.get('sp_prefix'))], 'crossover_spec_points': [],
            'include_in_custom_pool': True, 'extended_response': u['marks'] >= 6,
            'content': {'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{stem}.webp',
                        'mark_scheme_html': '', 'mark_scheme_image_url': f'assets/{slug}/{pid}/{stem}_scheme.webp'},
            'scheme_scope': scope,
            'provenance': {'extractor': VERSION, 'question_paper_sha256': sha(qp.read_bytes()),
                           'mark_scheme_sha256': sha(ms.read_bytes()), 'question_regions': u['regions'],
                           'scheme_regions': sregions},
        }
        if u['section']:
            q['section'] = u['section']['name']
        questions.append(q)
    review = cfg.get('reviewed_questions', {}).get(pid)
    if review:
        apply_reviewed_question_regions(questions, assets, qp, slug, review, write)
    answer_space = cfg.get('answer_space_crops', {}).get(pid, {})
    try:
        for question in questions:
            crop = answer_space.get(question['part_label'])
            if crop:
                provenance = question['provenance']
                regions = reviewed_prompt_regions(crop, provenance['question_paper_sha256'],
                                                  question['marks'], provenance['question_regions'])
                provenance['question_regions'] = regions
                if write:
                    assets[Path(question['content']['question_image_url']).name] = render(qp, regions)
    except ValueError as exc:
        return None, f"{question['question_id']}: {exc}"
    resources = cfg.get('reviewed_resources', {}).get(pid)
    if resources:
        apply_reviewed_resources(questions, paper, resources)
    pk = dict(paper)
    pk.update({'resources_only': False, 'question_ids': [q['question_id'] for q in questions]})
    pk.pop('catalogue_verified', None)
    return {'paper': pk, 'questions': questions, 'assets': assets}, 'ok'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('codes', nargs='+')
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--report', type=Path)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--fetch', action='store_true', help='download missing PDFs from the catalogue URLs')
    ap.add_argument('--only', nargs='*', help='paper ids to build')
    a = ap.parse_args()
    quals = json.loads(QUALS.read_text())
    subjects_path = ROOT / 'data/subjects.json'
    subjects = json.loads(subjects_path.read_text())
    index_path = ROOT / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report = json.loads(a.report.read_text()) if a.report and a.report.exists() else {}
    for code in a.codes:
        cfg = quals[code]
        sid = cfg['sid']
        subject = next(s for s in subjects if s['subject_id'] == sid)
        spec = json.loads((ROOT / f'data/specs/{sid}.json').read_text())
        points = {p['code']: p['id'] for sec in spec['sections'] for t in sec['topics'] for p in t['points']}
        papers_path = ROOT / f'data/papers/{sid}.json'
        papers = json.loads(papers_path.read_text())
        rows, results = {}, []
        for paper in papers:
            if a.only and paper['paper_id'] not in a.only:
                continue
            res, why = build_paper(paper, a.sources, cfg, points, subject, a.write, a.fetch)
            rows[paper['paper_id']] = why if res is None else f"ok {len(res['questions'])} units"
            print(f"  {paper['paper_id']}: {rows[paper['paper_id']]}")
            if res:
                results.append(res)
        report.setdefault(code, {'subject_id': sid, 'detail': {}})['detail'].update(rows)
        print(f"{code} {sid}: {len(results)}/{len(papers)} papers, {sum(len(r['questions']) for r in results)} units")
        if not a.write or not results:
            continue
        files = {e['file'] for e in index['packs']}
        done = set()
        for r in results:
            entry = write_pack(cfg['slug'], r['paper'], r['questions'], r['assets'])
            if entry['file'] not in files:
                index['packs'].append(entry)
            done.add(r['paper']['paper_id'])
        for p in papers:
            if p['paper_id'] in done:
                p['resources_only'] = False
                p['question_ids'] = []
        write_json(papers_path, papers)
        if not subject.get('practice_modes'):
            subject['practice_modes'] = ['timed_test', 'individual']
    if a.write:
        index_path.write_text(json.dumps(index, indent=2) + '\n')
        write_json(subjects_path, subjects)
    if a.report:
        write_json(a.report, report)


if __name__ == '__main__':
    sys.exit(main())

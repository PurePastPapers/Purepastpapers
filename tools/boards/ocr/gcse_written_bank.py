#!/usr/bin/env python3
"""Chop OCR GCSE written papers (catalogue entries) into interactive practice banks.

Usage: python3 -m tools.boards.ocr.gcse_written_bank CODE [CODE ...] --sources DIR [--report FILE] [--write] [--fetch]

Variant of the OCR written chopper for the GCSE specs in gcse_quals.json (built by gcse_catalogue.py).
Differences: the topic comes from the paper component, the section heading or keyword regexes, and
papers where candidates choose questions ("choice": true) reconcile when the printed tariffs cover at
least the cover total.

CODE is a key of gcse_quals.json (e.g. J309). Each catalogue paper in data/papers/<SUBJECT>.json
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
from tools.boards.ocr import gcse_choices, written_review
from tools.boards.ocr.crop_regions import render, reviewed_prompt_regions

QUALS = Path(__file__).resolve().parent / 'gcse_quals.json'
VERSION = 'ocr-gcse-written-bank-v1'

TARIFF = re.compile(r'\[(\d{1,2})\]\*?\s*$')
QLABEL = re.compile(r'^(\d{1,2})\*?(?:\s*\(\s?([a-z])\s?\))?(?:\s*\(\s?([ivx]+)\s?\))?\*?(?=\s|$)')
PLABEL = re.compile(r'^\(\s?([a-z])\s?\)(?:\s*\(\s?([ivx]+)\s?\))?\*?(?=\s|$)')
RLABEL = re.compile(r'^\(\s?([ivx]+)\s?\)\*?(?=\s|$)')
SECTION = re.compile(r'^Section [A-D]\b')
STOP = re.compile(r'^(END OF QUESTION PAPER|ADDITIONAL ANSWER SPACE|Copyright Information)', re.I)
NOISE = re.compile(r'^(©\s?OCR.*|Turn over.*|\d{1,2}$|PLEASE DO NOT WRITE.*|DO NOT WRITE.*|\*\s*\S*\s*\*$|BLANK PAGE.*)', re.I)
TOTAL = re.compile(r'total mark for this paper is (\d+)', re.I)
MS_END = re.compile(r'^(Track\s+Question\b|Need to get in touch|Appendix|Assessment Objectives? grid|APPENDIX)', re.I)
QHEAD = re.compile(r'^\*?Question\s+\d')
STRICT_NOISE = re.compile(r'^([A-Z]|You (may|can) use this page to make notes.*|This page will not be marked\.?|©.*OCR.*|Turn over)$')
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


def extract_paper(pdf, last_page=None, trailing=False, strict=False):
    """Returns (units, total) where units are [{label, q, marks, regions, section}].

    strict (config "strict_labels", Music): question numbers must sit in the usual margin (the most
    common one, so numbered lyric lines further left are not labels); single watermark letters and
    "make notes" pages are dropped; a tariff closing several roman items, as in a true/false list
    "(i) ... (vi) [6]", labels the unit by its part, not its last item."""
    dims = [(p.width, p.height) for p in pdf.pages]
    # Specimen PDFs can open with a title page or contents: the cover is the page printing the total.
    first, total = 0, None
    for i, page in enumerate(pdf.pages[:6]):
        t = TOTAL.search(' '.join(r['text'] for r in rows_of(page)))
        if t:
            first, total = i, int(t.group(1))
            break
    stream = []
    pages = pdf.pages[first + 1:last_page] if last_page else pdf.pages[first + 1:]
    for pi, page in enumerate(pages, start=first + 1):
        rows = rows_of(page)
        if strict and is_score_page(page, rows):
            # A full-page score "printed opposite" its question: a shared figure, not part of a crop.
            stream.append((pi, {'score': True}))
            continue
        if any(STOP.match(r['text']) for r in rows):
            stream += [(pi, r) for r in rows[:next(i for i, r in enumerate(rows) if STOP.match(r['text']))]]
            stream.append((pi, {'gfx': graphics(page)}))
            break
        stream += [(pi, r) for r in rows]
        stream.append((pi, {'gfx': graphics(page)}))
    starts = [r['x0'] for _, r in stream if 'text' in r and QLABEL.match(r['text'])]
    qmargin = min(starts) if starts else 50
    if strict:
        # Music questions open "1 This question is based on ...", "1 Track 1 is ..." or "3 Area of Study 1".
        opens = [r['x0'] for _, r in stream if 'text' in r and re.match(r'^\d{1,2}\*?\s+(This question|Track|Area of Study)', r['text'])]
        qmargin = min(opens) if opens else qmargin
    lab = Labeller()
    units, band, label, section, heading_next = [], None, None, None, False
    romans = []
    extra, intros = {}, {}
    scores = {}
    for pi, row in stream:
        if 'score' in row:
            if lab.q:
                scores.setdefault(lab.q, []).append(pi)
            continue
        if 'gfx' in row:
            continue
        text = row['text']
        if SECTION.match(text) or (strict and re.match(r'^SECTION [A-D]\b', text)):
            rest = text.split(None, 2)[2:] if len(text.split()) > 2 else []
            section = {'name': ' '.join(text.split()[:2]).title(), 'topic': ' '.join(rest).strip(' :–-')}
            heading_next = not section['topic']
            continue
        if heading_next and section is not None:
            if not QLABEL.match(text):
                section['topic'] = text
                heading_next = False
                continue
            heading_next = False
        if strict and (STRICT_NOISE.match(text) or (QLABEL.match(text) and row['x0'] < qmargin - 8)):
            if STRICT_NOISE.match(text):
                continue
            row = dict(row, x0=qmargin + 100)  # a numbered lyric line, not a question label
        prev_q = lab.q
        got = lab.read(text, row['x0'], qmargin)
        if got and strict:
            romans.append(lab.r)
        if got:
            label = got
            if trailing and lab.q != prev_q and band:
                # Extracts printed after a question's last part belong to that question, not the next.
                if units and units[-1]['q'] == prev_q:
                    extra.setdefault(prev_q, []).extend(band)
                band = None
        if NOISE.match(text) and not TARIFF.search(text):
            continue
        if band is None:
            band = []
        band.append((pi, row))
        if lab.q and lab.p is None and not TARIFF.search(text) and not (units and units[-1]['q'] == lab.q):
            # The question's own introduction, printed before its first part label.
            intros.setdefault(lab.q, []).append((pi, row))
        m = TARIFF.search(text)
        if m and label and row['x1'] > dims[pi][0] * 0.7 and not re.search(r'Total', text, re.I):
            if strict and len([r for r in romans if r]) > 1 and not (units and units[-1]['q'] == lab.q and units[-1]['label'].startswith(label.split('(')[0] + (f'({lab.p})' if lab.p else '') + '(')):
                label = re.sub(r'\([ivx]+\)$', '', label)
            romans = []
            units.append({'label': label, 'q': lab.q, 'marks': int(m.group(1)), 'rows': band,
                          'section': dict(section) if section else None,
                          'text': ' '.join(r['text'] for _, r in band)})
            band = None
    for u in units:
        u['rows'] = u['rows'] + extra.get(u['q'], [])
    first_of = {}
    for u in units:
        first_of.setdefault(u['q'], u)
    for q, rows in intros.items():
        u = first_of.get(q)
        if u and u['label'] != str(q) and rows:
            bands = {}
            for pi, row in rows:
                b = bands.setdefault(pi, [row['top'], row['bottom']])
                b[0], b[1] = min(b[0], row['top']), max(b[1], row['bottom'])
            for later in units:
                if later['q'] == q and later is not u:
                    later['intro'] = [{'page': pi + 1, 'bbox': [round(15 / dims[pi][0], 5), round(max(35, t - 5) / dims[pi][1], 5),
                                                                round((dims[pi][0] - 15) / dims[pi][0], 5), round(min(dims[pi][1] - 30, b + 5) / dims[pi][1], 5)]}
                                      for pi, (t, b) in sorted(bands.items())]
    gfx_by_page = {pi: row['gfx'] for pi, row in stream if 'gfx' in row}
    prev_end = {}
    for u in units:
        if u['q'] in scores:
            u['figures'] = [{'page': pi + 1, 'bbox': [round(15 / dims[pi][0], 5), round(40 / dims[pi][1], 5), round((dims[pi][0] - 15) / dims[pi][0], 5),
                                                       round((dims[pi][1] - 40) / dims[pi][1], 5)]} for pi in scores[u['q']]]
    starts_by_unit = []
    for k, u in enumerate(units):
        nxt = units[k + 1]['rows'][0] if k + 1 < len(units) else None
        starts_by_unit.append(nxt)
    for k, u in enumerate(units):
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
            nxt = starts_by_unit[k]
            if strict and pi == max(bands) and nxt and nxt[0] == pi:
                # Tick-box options (melodies, rhythms) printed under a prompt that carries its own tariff.
                for gt, gb in gfx_by_page.get(pi, []):
                    if gt >= bottom - 2 and gb < nxt[1]['top']:
                        bottom = max(bottom, gb)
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


def is_score_page(page, rows):
    text = ' '.join(r['text'] for r in rows)
    if TARIFF.search(text) or re.search(r'\[\d+\]', text) or re.search(r'BLANK PAGE|ANSWER SPACE|MANUSCRIPT|make notes', text, re.I):
        return False
    if any(QLABEL.match(r['text']) and re.search(r'This question|Track|Area of Study', r['text']) for r in rows):
        return False
    return bool(page.images) or len(page.curves) > 20


def ms_pattern(label, full_only=False):
    """Scheme label: the full form ("4 (a) (ii)", "4 a ii"), or a short continuation row that
    prints only the new part ("ii", "(b)") in split label columns."""
    if '#' in label:
        return None
    m = re.match(r'(\d+)((?:\([a-z]+\))*)$', label)
    q, parts = m.group(1), re.findall(r'\(([a-z]+)\)', m.group(2))
    full = r'\s*'.join([re.escape(q) + r'\.?'] + [rf'\(?\s?{p}\s?\)?' for p in parts])
    alts = [rf'\*?(?:Q(?:uestion)?\.?\s*)?\*?{full}']
    if parts and not full_only:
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
            if any(re.match(r'^(\*?Question\s*\d|Quest(?:ion)?\b.*\b(Answer|Mark|Indicative))', r['text']) for r in rows):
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
    cands = [[i for i, (_, row) in enumerate(stream) if pat and (row['x0'] < margin or QHEAD.match(row['text']))
              and pat.match(row['text'])]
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
    heads = sorted(r['x0'] for _, r in stream if re.match(r'^Question\b', r['text']))
    # The label column sits under the "Question" header; level grids further down can start further left.
    margin = (heads[len(heads) // 2] if heads else min(r['x0'] for _, r in stream)) + 40
    labels = [u['label'] for u in units]
    patterns = [ms_pattern(l) for l in labels]
    found = best_chain(stream, patterns, margin)
    if len(found) < sum(p is not None for p in patterns):
        # Some schemes print parts out of paper order (every (a) before every (b)): match each label's
        # full printed form wherever it first appears instead.
        used, loose = set(), {}
        for k, label in enumerate(labels):
            pat = ms_pattern(label, full_only=True)
            hit = next((i for i, (_, row) in enumerate(stream) if pat and i not in used
                        and (row['x0'] < margin or QHEAD.match(row['text'])) and pat.match(row['text'])), None)
            if hit is not None:
                loose[k] = hit
                used.add(hit)
        if len(loose) > len(found):
            found = loose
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
        if units[j]['q'] != units[k]['q']:
            return None  # never borrow another question's scheme
        a = found[j]
        nxt = [v for v in starts if v > a]
        out[label] = ('part' if j == k else 'shared', regions_between(stream, dims, a, nxt[0] if nxt else len(stream)))
    return out


def spec_point(unit, cfg, points, component):
    """Topic from the component, the section heading or keyword regexes; point from keyword rules."""
    heading = ((unit['section'] or {}).get('topic', '') + ' ' + (unit['section'] or {}).get('name', '')).lower()
    text = unit['text'].lower()
    topic = cfg.get('component_topics', {}).get(component)
    if topic is None:
        topic = next((t for key, t in cfg.get('section_topics', {}).items() if key in heading), None)
    if topic is None:
        topic = next((t for pat, t in cfg.get('keyword_topics', {}).items() if re.search(pat, text)), None)
    topic = topic or cfg['default_topic']
    code = f'{topic}.1'
    for pattern, suffix in cfg.get('point_rules', {}).get(topic, []):
        if re.search(pattern, text):
            code = f'{topic}.{suffix}'
            break
    return points.get(code) or points[f'{topic}.1']


def question_texts(units):
    out = {}
    for u in units:
        out[u['q']] = out.get(u['q'], '') + ' ' + u['text']
    return out


def difficulty(m):
    return 'easy' if m <= 2 else 'medium' if m <= 6 else 'hard'


def needs_audio(unit, cfg, over):
    """Listening papers (config "audio"): a unit needs the board's recording unless its section is
    outside "audio_sections" or the overrides mark it answerable without it ("audio": false)."""
    if not cfg.get('audio'):
        return False
    if 'audio' in over:
        return over['audio']
    sections = cfg.get('audio_sections')
    return sections is None or ((unit['section'] or {}).get('name') in sections)


def build_paper(paper, sources, cfg, points, subject, write, do_fetch):
    import pdfplumber
    from tools.boards.ocr import reviewed_sections
    qurl, msurl = paper.get('full_paper_pdf_url'), paper.get('full_mark_scheme_pdf_url')
    pid = paper['paper_id']
    if pid in reviewed_sections.SECTIONS:
        ms = fetch(msurl, sources) if do_fetch else sources / split_url(msurl)[0]
        if not ms or not ms.exists():
            return None, 'reviewed mark scheme not available'
        qp = None if not qurl else sources / split_url(qurl)[0]
        return reviewed_sections.rebuild(pid, cfg['slug'], ms, sources, fetch=do_fetch,
                                         qp=qp if qp and qp.exists() else None), 'ok'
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
            units, total = extract_paper(pdf, (ms_page - 1) if ms_page and msname == qname else None,
                                         trailing=cfg.get('extracts_follow', False), strict=cfg.get('strict_labels', False))
    except Exception as e:  # noqa: BLE001
        return None, f'question paper unreadable: {e}'
    total = total or paper.get('total_marks')
    if not units:
        return None, 'no tariffs found'
    got = sum(u['marks'] for u in units)
    choice_ok = cfg.get('choice') and got > total
    if (got != total and not choice_ok) or total != paper.get('total_marks'):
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
    qtext = question_texts(units)
    if cfg.get('question_topics'):
        # A heading such as "Area of Study 4: ..." covers the questions after it until the next one.
        last = ''
        for q in qtext:
            hit = [m.group(0) for pat in cfg.get('keyword_topics', {}) for m in [re.search(pat, qtext[q].lower())] if m]
            if hit:
                last = hit[0]
            else:
                qtext[q] += ' ' + last
    overrides = cfg.get('overrides', {}).get(pid, {})
    source_sha = sha(qp.read_bytes())
    scheme_sha = sha(ms.read_bytes())
    reviewed = written_review.review_for(pid, source_sha, scheme_sha)
    for u in units:
        qn = f"Q{u['q']:02d}"
        counter[qn] = counter.get(qn, 0) + 1
        qid = f"{pid}_{qn}_P{counter[qn]:02d}"
        scope, sregions = schemes[u['label']]
        stem = qid[len(pid) + 1:]
        over = {**overrides.get(f"Q{u['q']}", {}), **overrides.get(u['label'], {})}
        answer_space = over.get('answer_space_crop')
        scheme_review = over.get('official_scheme_pdf')
        if scheme_review and scheme_review['source_sha256'] != scheme_sha:
            return None, f'{qid}: reviewed official scheme does not match the source PDF'
        try:
            question_regions = reviewed_prompt_regions(answer_space, source_sha, u['marks'], u['regions'])
        except ValueError as e:
            return None, f'{qid}: {e}'
        if reviewed:
            question_regions = written_review.REVIEWS[pid].get('retained', {}).get(stem, question_regions)
        if stem in reviewed:
            # The verified rectangles already include the correct introduction.
            u.pop('intro', None)
            question_regions = reviewed[stem]['qp']
            sregions = reviewed[stem]['ms']
        if write:
            assets[f'{stem}.webp'] = render(qp, question_regions)
            assets[f'{stem}_scheme.webp'] = render(ms, sregions)
            if u.get('intro'):
                assets[f'{qn}_intro.webp'] = render(qp, u['intro'])
            if u.get('figures'):
                assets[f'{qn}_score.webp'] = render(qp, u['figures'])
        # Config "question_topics": every part of a question takes the topic its whole text names
        # (Music: "This question is based on Area of Study 2").
        tagged = dict(u, text=qtext[u['q']]) if cfg.get('question_topics') else u
        u_text = u['text']
        point = spec_point(tagged, cfg, points, paper.get('paper_code'))
        if over.get('point'):
            point = points[over['point']]
        q = {
            'question_id': qid, 'parent_question_id': f'{pid}_{qn}', 'source_type': paper.get('paper_type', 'real_past_paper'),
            'is_sample': bool(paper.get('is_sample')), 'paper_id': pid, 'subject_id': subject['subject_id'],
            'board': subject['board'], 'level': subject['level'], 'subject': subject['subject'], 'spec_code': code,
            'qualification_code': paper.get('qualification_code', code), 'is_as': bool(paper.get('is_as')),
            'is_official_sample': bool(paper.get('is_official_sample')), 'subject_category': subject.get('subject_category'),
            'year': paper.get('year'), 'series': paper.get('series'), 'component': paper.get('paper_code'),
            'question_number': str(u['q']), 'part_label': u['label'], 'marks': u['marks'],
            'estimated_minutes': max(1, round(u['marks'] * per_min)), 'difficulty': difficulty(u['marks']),
            'primary_spec_points': [point], 'crossover_spec_points': [],
            'include_in_custom_pool': True, 'extended_response': u['marks'] >= 6,
            'content': {'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{stem}.webp',
                        'mark_scheme_html': '', 'mark_scheme_image_url': f'assets/{slug}/{pid}/{stem}_scheme.webp'},
            'scheme_scope': scope,
            'provenance': {'extractor': VERSION, 'question_paper_sha256': source_sha,
                           'mark_scheme_sha256': scheme_sha, 'question_regions': question_regions,
                           'scheme_regions': sregions},
        }
        if u['section']:
            q['section'] = u['section']['name']
        context = {}
        if u.get('intro'):
            context['stem_image_url'] = f'assets/{slug}/{pid}/{qn}_intro.webp'
        if u.get('figures'):
            context['figures'] = [{'label': 'Score printed with this question', 'image_url': f'assets/{slug}/{pid}/{qn}_score.webp', 'source': 'question_paper'}]
        if scheme_review:
            document = msurl.split('#', 1)[0]
            links = [
                {'label': entry['label'], 'url': f"{document}#page={entry['page']}"}
                for entry in scheme_review['pages']
            ]
            q['provenance']['scheme_source_url'] = links[0]['url']
            q['provenance']['superseded_scheme_image_url'] = q['content'].pop('mark_scheme_image_url')
            q['provenance'].pop('scheme_regions', None)
            context.update({'official_scheme_required': True, 'mark_scheme_resources': links})
        if answer_space and answer_space.get('official_resources'):
            context['official_resources'] = answer_space['official_resources']
        elif paper.get('insert_pdf_url'):
            context['official_resources'] = [{'kind': 'source_booklet', 'label': 'Official insert (PDF)', 'url': paper['insert_pdf_url']}]
        if over.get('erratum'):
            context.setdefault('official_resources', []).append({'kind': 'erratum', 'label': over['erratum'][0], 'url': over['erratum'][1]})
        if needs_audio(u, cfg, over):
            context['required_stimulus_unavailable'] = cfg['audio_note']
        if context:
            q['context'] = context
        if not write:
            q['_text'] = u_text  # review sheets only; never written to a pack
        questions.append(q)
    pk = dict(paper)
    pk.update({'resources_only': False, 'question_ids': [q['question_id'] for q in questions]})
    pk.pop('catalogue_verified', None)
    if reviewed:
        written_review.apply(questions, reviewed, points, qurl)
    if reviewed or pid in gcse_choices.CLASSICS:
        gcse_choices.apply({'papers': [pk], 'questions': questions})
    if reviewed:
        written_review.complete_paper(pk, questions, assets, qp, slug, render if write else None)
        if write:
            written_review.reuse_unchanged_images(ROOT / 'data', slug, pid, questions, assets)
    if code in ('J198', 'J199', 'J309', 'J310'):
        from tools.boards.common import table_rows
        table_rows.apply(code.lower(), pid, questions, assets if write else {}, qp, ms)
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

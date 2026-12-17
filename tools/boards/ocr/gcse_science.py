#!/usr/bin/env python3
"""OCR GCSE Gateway (J247-J250) and Twenty First Century (J257-J260) sciences.

  python3 -m tools.boards.ocr.gcse_science catalogue [CODE ...] --sources DIR
      Reads each qualification's public OCR assessment page and specification PDF and writes
      data/papers/<SID>.json (2018 onwards: question paper, mark scheme, examiner report),
      data/specs/<SID>.json (chapters/topics and their numbered sub-topics, read from the
      specification's headings) and the subjects.json record.
  python3 -m tools.boards.ocr.gcse_science bank [CODE ...] --sources DIR [--write] [--report FILE]
      Chops every catalogue paper into practice units with tools/boards/ocr/written_bank.py
      (tariff-bounded source crops, mark-scheme row crops, totals reconciled to the cover).
      Each unit's spec point is the sub-topic whose specification wording best matches the
      unit's text, among the topics the component examines.

PDFs are cached by file name in DIR (downloaded from ocr.org.uk when missing).
"""
import argparse
import html
import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr import written_bank as wb
from tools.boards.ocr.science_materials import attach_science_materials
from tools.boards.ocr.science_reviews import apply_layout, apply_prerequisites

SITE = 'https://www.ocr.org.uk'
DATA = ROOT / 'data'
SEP = 'Biology|Chemistry|Physics'
QUALS = {
    'J247': dict(subject='Biology (Triple / Separate Science)', slug='ocrgcsebioa', short='BIOL', suite='Gateway', name='Biology A (Gateway Science)',
                 page='gateway-science-suite-biology-a-j247-from-2016', letters='B'),
    'J248': dict(subject='Chemistry (Triple / Separate Science)', slug='ocrgcsechema', short='CHEM', suite='Gateway', name='Chemistry A (Gateway Science)',
                 page='gateway-science-suite-chemistry-a-j248-from-2016', letters='C'),
    'J249': dict(subject='Physics (Triple / Separate Science)', slug='ocrgcsephysa', short='PHYS', suite='Gateway', name='Physics A (Gateway Science)',
                 page='gateway-science-suite-physics-a-j249-from-2016', letters='P'),
    'J250': dict(subject='Combined Science (Double Award)', slug='ocrgcsecomba', short='COMBSCI', suite='Gateway', name='Combined Science A (Gateway Science)',
                 page='gateway-science-suite-combined-science-a-j250-from-2016', letters='BCP'),
    'J257': dict(subject='Biology (Triple / Separate Science)', slug='ocrgcsebiob', short='BIOL', suite='21C', name='Biology B (Twenty First Century Science)',
                 page='twenty-first-century-science-suite-biology-b-j257-from-2016', letters='B'),
    'J258': dict(subject='Chemistry (Triple / Separate Science)', slug='ocrgcsechemb', short='CHEM', suite='21C', name='Chemistry B (Twenty First Century Science)',
                 page='twenty-first-century-science-suite-chemistry-b-j258-from-2016', letters='C'),
    'J259': dict(subject='Physics (Triple / Separate Science)', slug='ocrgcsephysb', short='PHYS', suite='21C', name='Physics B (Twenty First Century Science)',
                 page='twenty-first-century-science-suite-physics-b-j259-from-2016', letters='P'),
    'J260': dict(subject='Combined Science (Double Award)', slug='ocrgcsecombb', short='COMBSCI', suite='21C', name='Combined Science B (Twenty First Century Science)',
                 page='twenty-first-century-science-suite-combined-science-b-j260-from-2016', letters='BCP'),
}


def components(code):
    """{component: (title, tier, marks, minutes, topic letter, topic numbers or None for all)}."""
    q = QUALS[code]
    L = q['letters']
    if code in ('J247', 'J248', 'J249'):
        return _gateway_sep(L)
    if code == 'J250':
        out = {}
        for i, (subj, letter) in enumerate((('Biology', 'B'), ('Chemistry', 'C'), ('Physics', 'P'))):
            for k, (tier, base) in enumerate((('Foundation', 1), ('Higher', 7))):
                for half, rng in ((0, '1237'), (1, '4567')):
                    n = base + 2 * i + half
                    out[f'{n:02d}'] = (f'Paper {n}: {subj} {half + 1} ({tier})', tier, 60, 70, letter, rng)
        return out
    if code in ('J257', 'J258', 'J259'):
        return {f'0{n}': (f'Paper {n}: {"Breadth" if n % 2 else "Depth"} in {q["name"].split()[0].lower()} ({t})', t, 90, 105, L, None)
                for n, t in ((1, 'Foundation'), (2, 'Foundation'), (3, 'Higher'), (4, 'Higher'))}
    out = {}
    for base, tier in ((1, 'Foundation'), (5, 'Higher')):
        for i, (subj, letter) in enumerate((('Biology', 'B'), ('Chemistry', 'C'), ('Physics', 'P'), ('Combined science', 'BCP'))):
            n = base + i
            out[f'{n:02d}'] = (f'Paper {n}: {subj} ({tier})', tier, 75 if letter == 'BCP' else 95, 105, letter, None)
    return out


def _gateway_sep(L):
    # Paper 1/3 examine topics 1-3, paper 2/4 topics 4-6; both include practical skills (topic 7).
    return {'01': ('Paper 1 (Foundation)', 'Foundation', 90, 105, L, '1237'),
            '02': ('Paper 2 (Foundation)', 'Foundation', 90, 105, L, '4567'),
            '03': ('Paper 3 (Higher)', 'Higher', 90, 105, L, '1237'),
            '04': ('Paper 4 (Higher)', 'Higher', 90, 105, L, '4567')}


def sid_of(code):
    return f"OCR_GCSE_{QUALS[code]['short']}_{code}"


def curl(url, dest):
    if not dest.exists() or dest.stat().st_size < 1000:
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['curl', '-sfL', '-m', '180', '-A', 'Mozilla/5.0', '-o', str(dest), url], check=False)
    return dest


# ---------------------------------------------------------------- catalogue

LINK = re.compile(r'<h4 id="([^"]+)"|<li class="resource[^"]*">\s*<a href="(/Images/[^"]+\.pdf)"[^>]*>([^<]*)</a>\s*'
                  r'(?:<span class="unit-code">([^<]*)</span>)?', re.S)


def listing(code, sources):
    page = curl(f"{SITE}/qualifications/gcse/{QUALS[code]['page']}/assessment/", sources / f'{code}-assessment.html').read_text(errors='replace')
    series, out = None, {}
    for m in LINK.finditer(page):
        if m[1]:
            s = re.match(r'gcse-question-papers-mark-schemes-and-reports-(\d{4})-(june|november)-series', m[1])
            series = (int(s[1]), s[2].title()) if s else None
            continue
        if not series or not m[4]:
            continue
        unit = re.match(rf'{code}[/-](\d\d)$', m[4].strip())
        label = html.unescape(m[3]).strip().lower()
        kind = ('question_paper' if label.startswith('question paper') else 'mark_scheme' if label.startswith('mark scheme')
                else 'examiner_report' if label.startswith('examiners') else None)
        if unit and kind and 'modified' not in label:
            out.setdefault((series, unit[1]), {}).setdefault(kind, SITE + m[2])
    return out


def spec_outline(code, sources):
    """[(topic code, title, [(point code, title)])] from the specification headings."""
    import fitz
    page = curl(f"{SITE}/qualifications/gcse/{QUALS[code]['page']}/", sources / f'{code}-home.html').read_text(errors='replace')
    href = re.search(r'href="(/Images/[^"]*specification[^"]*\.pdf)"', page)[1]
    doc = fitz.open(curl(SITE + href, sources / Path(href).name))
    letters = QUALS[code]['letters']
    heads = []
    for pg in doc:
        for b in pg.get_text('dict')['blocks']:
            spans = [s for ln in b.get('lines', []) for s in ln['spans'] if s['text'].strip()]
            if not spans or spans[0]['size'] < 10.5:
                continue
            text = re.sub(r'[\x00-\x1f\u2002]', ' ', ' '.join(s['text'] for s in spans))
            text = ' '.join(text.split())
            text = re.sub(r'^2c\. ', '', text)
            m = (re.match(rf'^(?:Topic|Chapter) ([{letters}]\d):?\s*([A-Z].+)$', text)
                 or re.match(rf'^([{letters}]\d\.\d+):? ([A-Z][^.]+?)(?:\s+[{letters}]\d\.\d+[a-z]\b.*)?$', text))
            if m and 'sub-topic' not in m[2] and 'Topic title' not in m[2] and len(m[2]) < 120:
                title = re.sub(r'\s*\(separate science only\)|\s+(?:Topic|Chapter) [A-Z]\d.*$', '', m[2]).strip(' .:')
                heads.append((m[1], title))
    topics = {}
    for c, t in heads:
        if '.' not in c:
            topics.setdefault(c, [t, {}])
        else:
            top = c.split('.')[0]
            if top in topics and len(t) > len(topics[top][1].get(c, '')):
                topics[top][1][c] = t
    order = lambda c: (letters.index(c[0]), int(c[1:]))
    return [(c, t, sorted(pts.items(), key=lambda p: int(p[0].split('.')[1])) or [(f'{c}.0', t)])
            for c, (t, pts) in sorted(topics.items(), key=lambda kv: order(kv[0]))]


def spec_text(code, sources):
    """Specification wording per sub-topic, for matching units to points."""
    import fitz
    href = next(sources.glob(f'*specification*{code.lower()}.pdf'))
    doc = fitz.open(href)
    text, cur = {}, None
    letters = QUALS[code]['letters']
    for pg in doc:
        for b in pg.get_text('dict')['blocks']:
            for ln in b.get('lines', []):
                for s in ln['spans']:
                    t = s['text'].strip()
                    m = re.match(rf'^([{letters}]\d\.\d+)\s', t) if 'Bold' in s['font'] and s['size'] >= 11.5 else None
                    if m:
                        cur = m[1]
                    m2 = re.match(rf'^([{letters}]\d\.\d+)[a-z]?\b', t)
                    key = m2[1] if m2 else cur
                    if key and t:
                        text.setdefault(key, []).append(t)
    return {k: ' '.join(v) for k, v in text.items()}


def catalogue(code, sources):
    q, sid = QUALS[code], sid_of(code)
    comps = components(code)
    found = listing(code, sources)
    papers = []
    for ((year, series), comp), docs in sorted(found.items(), key=lambda kv: (kv[0][0][0], kv[0][0][1] == 'November', kv[0][1])):
        if comp not in comps or year < 2018 or 'question_paper' not in docs or 'mark_scheme' not in docs:
            continue
        title, tier, marks, minutes, _, _ = comps[comp]
        rec = {
            'subject_id': sid, 'subject': q['subject'], 'board': 'OCR', 'level': 'GCSE', 'spec_code': code,
            'paper_id': f'OCR_{code}_{year}_{series.upper()}_{comp}', 'is_as': False, 'paper_type': 'real_past_paper',
            'qualification_code': code, 'paper_code': comp, 'official_paper_code': f'{code}/{comp}', 'tier': tier,
            'title': f'{series} {year} · {title}', 'total_marks': marks, 'duration_minutes': minutes,
            'year': year, 'series': series, 'is_official_sample': False, 'is_sample': False, 'question_ids': [],
            'catalogue_verified': True, 'resources_only': True,
            'official_source_url': f"{SITE}/qualifications/gcse/{q['page']}/assessment/",
            'full_paper_pdf_url': docs['question_paper'], 'full_mark_scheme_pdf_url': docs['mark_scheme'],
        }
        if 'examiner_report' in docs:
            rec['examiner_report_url'] = docs['examiner_report']
        attach_science_materials(rec)
        # A misdirected board URL must neither replace nor hide an existing
        # verified bank. These crops survive without a downloadable paper.
        if rec['paper_id'] == 'OCR_J248_2023_JUNE_02' and not rec.get('full_paper_pdf_url'):
            saved = DATA / 'packs' / q['slug'] / f"{rec['paper_id']}.json"
            if saved.exists():
                old = json.loads(saved.read_text())['questions']
                if sum(item['marks'] for item in old) != marks or any(
                        item['paper_id'] != rec['paper_id'] or item['provenance']['question_paper_sha256']
                        != '4eeba44ecb95f686a2cff57ae79ff379d0a48dfdcc143f692c861c864bd5ad38'
                        for item in old):
                    raise ValueError('Review J248/02 before reusing its saved paper')
                rec['resources_only'] = False
        papers.append(rec)
    outline = spec_outline(code, sources)
    stem = f'OCR_GCSE_{q["short"]}_{code}'
    spec = {'subject_id': sid, 'title': f'OCR GCSE (9–1) {q["name"]} ({code})',
            'source_url': f"{SITE}/qualifications/gcse/{q['page']}/",
            'sections': [{'id': f'{stem}_CONTENT', 'code': '', 'title': f'{q["name"]} specification', 'topics': [
                {'id': f'{stem}_{tc}', 'code': tc, 'title': tt, 'kind': 'topic',
                 'points': [{'id': f'{stem}_{pc}', 'code': pc, 'title': pt} for pc, pt in pts]}
                for tc, tt, pts in outline]}]}
    suite = 'Gateway Science' if q['suite'] == 'Gateway' else 'Twenty First Century Science'
    papers_note = {'J250': 'Twelve papers: two each for biology, chemistry and physics at each tier (60 marks, 70 minutes)',
                   'J260': 'Eight papers: biology, chemistry and physics (95 marks) and combined science (75 marks) at each tier, 1 hour 45 minutes each'}
    record = {
        'subject_id': sid, 'level': 'GCSE', 'subject': q['subject'], 'board': 'OCR', 'spec_code': code,
        'spec_notes': f"{q['name']}. " + papers_note.get(code, 'Four papers, two at each tier (90 marks, 1 hour 45 minutes)'),
        'subject_category': 'STEM', 'category_group': 'stem', 'sp_prefix': stem, 'id_stem': f'OCR_{code}',
        'official_url': f"{SITE}/qualifications/gcse/{q['page']}/assessment/", 'practice_modes': [],
        'grade_scheme': 'gcse', 'has_written_exam': True, 'extra_hard': False, 'has_catalogue': True,
        'catalogue_note': f'OCR {suite}. Official question paper, mark scheme and examiner report links from OCR, 2018 onwards.',
        'tiers': ['Foundation', 'Higher'], 'tier_required': True,
    }
    write_json(DATA / 'papers' / f'{sid}.json', papers)
    write_json(DATA / 'specs' / f'{sid}.json', spec)
    qf = DATA / 'questions' / f'{sid}.json'
    if not qf.exists():
        qf.write_text('[]\n')
    print(f'{sid}: {len(papers)} papers, {sum(len(t[2]) for t in outline)} sub-topics in {len(outline)} topics')
    return record


# ---------------------------------------------------------------- bank

WORD = re.compile(r'[a-z][a-z\-]{2,}')
STOP = set('the and for are with that this from which what how why can does into their they them its use used using '
           'about between other than when where these those each also should will would could explain describe '
           'state give suggest calculate answer show your question marks mark table figure diagram student students '
           'some more most must only one two three four five not has have been was were there then here make made '
           'include including know understand recall apply learners ability able candidates both separate science'.split())


def words(text):
    return [w.strip('-') for w in WORD.findall(text.lower()) if w not in STOP]


class Matcher:
    def __init__(self, texts):
        self.docs = {k: Counter(words(v)) for k, v in texts.items()}
        df = Counter(w for c in self.docs.values() for w in c)
        n = len(self.docs)
        self.idf = {w: math.log((n + 1) / (d + 0.5)) for w, d in df.items()}
        self.norm = {k: math.sqrt(sum((c * self.idf[w]) ** 2 for w, c in d.items())) or 1 for k, d in self.docs.items()}

    def best(self, text, allowed):
        q = Counter(words(text))
        scores = []
        for k, d in self.docs.items():
            if not allowed(k):
                continue
            s = sum(min(c, 3) * d[w] * self.idf.get(w, 0) ** 2 for w, c in q.items() if w in d) / self.norm[k]
            scores.append((s, k))
        return max(scores)[1] if scores and max(scores)[0] > 0 else None


def _patched_extract_scheme():
    """written_bank.extract_scheme with a wider label column: science schemes indent continuation
    labels ("(ii)") up to ~50pt right of the question number."""
    import inspect
    src = inspect.getsource(wb.extract_scheme).replace(
        "margin = min(r['x0'] for _, r in stream) + 40", "margin = min(r['x0'] for _, r in stream) + 62")
    exec(compile(src, wb.__file__, 'exec'), vars(wb))  # globals stay live, so scheme_stream below applies
    return wb.extract_scheme


wb.extract_scheme = _patched_extract_scheme()


def _patched_extract_paper():
    """written_bank.extract_paper, but a tariff line is only skipped as a total when it reads like
    "Total [10]": science answer lines often start "Total magnification = ...... [2]"."""
    import inspect
    old = "not re.search(r'Total', text, re.I)"
    src = inspect.getsource(wb.extract_paper)
    assert old in src
    exec(compile(src.replace(old, "not re.match(r'^Total\\b[^.=]*\\[\\d+\\]$', text, re.I)"), wb.__file__, 'exec'), vars(wb))
    return wb.extract_paper


wb.extract_paper = _patched_extract_paper()
_orig_scheme_stream = wb.scheme_stream


def scheme_stream(pdf, first_page=0):
    """Drop rows left of the label column (contact footers), which would set the margin."""
    stream, dims = _orig_scheme_stream(pdf, first_page)
    labelled = [r['x0'] for _, r in stream if re.match(r'^(\d{1,2}|\([a-z]+\))(\s|$)', r['text'])]
    if labelled:
        stream = [(pi, r) for pi, r in stream if r['x0'] >= min(labelled) - 4]
    return stream, dims


wb.scheme_stream = scheme_stream


def bank(code, sources, write, report, index):
    import pdfplumber
    q, sid = QUALS[code], sid_of(code)
    comps = components(code)
    subjects = json.loads((DATA / 'subjects.json').read_text())
    subject = next(s for s in subjects if s['subject_id'] == sid)
    spec = json.loads((DATA / 'specs' / f'{sid}.json').read_text())
    points = {p['code']: p['id'] for sec in spec['sections'] for t in sec['topics'] for p in t['points']}
    matcher = Matcher({k: v for k, v in spec_text(code, sources).items() if k in points})
    papers_path = DATA / 'papers' / f'{sid}.json'
    papers = json.loads(papers_path.read_text())
    cfg = {'slug': q['slug']}
    rows, results = {}, []
    for paper in papers:
        attach_science_materials(paper)
        _, _, _, _, letters, rng = comps[paper['paper_code']]

        def allowed(k, letters=letters, rng=rng):
            return k[0] in letters and (rng is None or k[1] in rng)

        def classify(unit, cfg, pts, prefix, allowed=allowed):
            code_ = matcher.best(unit['text'], allowed) or next(k for k in points if allowed(k))
            return points[code_]

        orig = wb.spec_point
        wb.spec_point = classify
        try:
            res, why = wb.build_paper(paper, sources, cfg, points, subject, write, True)
        finally:
            wb.spec_point = orig
        rows[paper['paper_id']] = why if res is None else f"ok {len(res['questions'])} units"
        print(f"  {paper['paper_id']}: {rows[paper['paper_id']]}", flush=True)
        if res:
            apply_layout(res, sources / wb.split_url(paper['full_paper_pdf_url'])[0],
                         sources / wb.split_url(paper['full_mark_scheme_pdf_url'])[0], write=write)
            apply_prerequisites(res)
            for qq in res['questions']:
                qq['tier'] = paper.get('tier')
            results.append(res)
    report[code] = {'subject_id': sid, 'detail': rows}
    print(f"{code} {sid}: {len(results)}/{len(papers)} papers, {sum(len(r['questions']) for r in results)} units")
    if not write or not results:
        return
    files = {e['file'] for e in index['packs']}
    done = set()
    for r in results:
        entry = write_pack(q['slug'], r['paper'], r['questions'], r['assets'])
        if entry['file'] not in files:
            index['packs'].append(entry)
        done.add(r['paper']['paper_id'])
    for p in papers:
        if p['paper_id'] in done:
            p['resources_only'] = False
            p['question_ids'] = []
    write_json(papers_path, papers)
    subject['practice_modes'] = ['timed_test', 'individual']
    subject['catalogue_note'] = subject['catalogue_note'].rstrip('.') + '. Past papers can be practised here question by question.'
    write_json(DATA / 'subjects.json', subjects)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=['catalogue', 'bank'])
    ap.add_argument('codes', nargs='*')
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--report', type=Path)
    a = ap.parse_args()
    codes = a.codes or list(QUALS)
    if a.action == 'catalogue':
        registry = json.loads((DATA / 'subjects.json').read_text())
        at = {r['subject_id']: i for i, r in enumerate(registry)}
        for code in codes:
            rec = catalogue(code, a.sources)
            if rec['subject_id'] in at:
                old = registry[at[rec['subject_id']]]
                rec['practice_modes'] = old.get('practice_modes') or []
                if rec['practice_modes']:
                    rec['catalogue_note'] = old['catalogue_note']
                registry[at[rec['subject_id']]] = {**old, **rec}
            else:
                registry.append(rec)
        write_json(DATA / 'subjects.json', registry)
        return
    index_path = DATA / 'packs' / 'index.json'
    index = json.loads(index_path.read_text())
    report = json.loads(a.report.read_text()) if a.report and a.report.exists() else {}
    for code in codes:
        bank(code, a.sources, a.write, report, index)
        if a.write:
            index_path.write_text(json.dumps(index, indent=2) + '\n')
    if a.report:
        write_json(a.report, report)


if __name__ == '__main__':
    sys.exit(main())

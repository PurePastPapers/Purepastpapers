"""Publish the ExamKI shadow questions as AI practice papers.

    python3 tools/examki/publish/build.py [--check] [--lenient] [--allow-missing] [--jobs=N] [PAPER_ID ...]

For every paper in data/examki/shadows/ this writes
  data/packs/examki-ai/<PAPER>_AI.json   three AI papers (versions A, B, C from shadows S1, S2, S3)
                                         with their questions (source_type 'ai_past_paper')
  data/examki-assets/<PAPER>.json        the diagrams, as a lossless WebP catalogue
and registers each pack in data/packs/index.json.

Questions are typeset from the shadow's plain-text maths (typeset.py, layout.py) with diagrams
drawn by figures/*.py. A unit whose text needs a diagram that has not been drawn is left out
(unless --allow-missing), as are units the generator skipped; the paper's duration_note says so.
--check builds everything in memory and reports problems without writing. Papers build in
parallel worker processes (--jobs=N, default one fewer than the CPU count).
"""

from __future__ import annotations

import base64
import copy
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)

from figures import TEXT_FIXES, load_all  # noqa: E402
from layout import Row, context_for, mark_scheme_html, question_rows, rows_html  # noqa: E402
from render import figure_html, place_figures  # noqa: E402

SHADOWS = os.path.join(ROOT, 'data/examki/shadows')
PACK_DIR = 'examki-ai'
ASSET_SLUG = 'examki'
VERSIONS = 'ABC'
# Units whose figure spec or placeholder needs no drawing (the text already holds everything).
NO_FIGURE: set[str] = {
    'EDX_1MA1_2020_NOVEMBER_1H_Q07_U01',  # the table and stem-and-leaf diagram are already in the text
    'EDX_1MA1_2024_JUNE_2H_Q11_U01',      # both tables are printed from the text
    'EDX_1MA1_2024_NOVEMBER_2H_Q13_U01',  # the table is printed from the text
    'EDX_1MA1_2024_NOVEMBER_3H_Q06_U01',  # the stem-and-leaf diagram is in the text
    'EDX_1MA1_2024_NOVEMBER_3H_Q04_U02',  # the placeholder repeats the text
    'EDX_1MA1_2024_NOVEMBER_3H_Q18_U02',  # no drawing; its bracketed context line stays as text
    'EDX_1MA1_2025_JUNE_2H_Q15_U02',      # the grid belongs to part (a)
    'EDX_9MA0_2018_JUNE_01_Q14_U02',      # the candidate sketches the curve: a drawing would give it away
    'EDX_9MA0_2018_JUNE_02_Q03_U02',      # as above, sketch y = |x| + k
    'EDX_9MA0_2019_JUNE_01_Q05_U01',      # as above, sketch the quadratic
    'EDX_9MA0_2025_JUNE_32_Q03_U01', 'EDX_9MA0_2025_JUNE_32_Q03_U02', 'EDX_9MA0_2025_JUNE_32_Q03_U03',
    'EDX_9MA0_2025_JUNE_32_Q04_U01', 'EDX_9MA0_2025_JUNE_32_Q04_U02',  # vectors in i and j: nothing to draw
    # 2022-2024 and specimen batch: tables already printed from the text, or no diagram in the original
    'EDX_1MA1_2022_NOVEMBER_1H_Q05_U01', 'EDX_1MA1_2022_NOVEMBER_1H_Q09_U01', 'EDX_1MA1_2022_NOVEMBER_1H_Q10_U01',
    'EDX_1MA1_2022_NOVEMBER_1H_Q10_U02', 'EDX_1MA1_2022_NOVEMBER_1H_Q13_U01',  # tables printed from the text
    'EDX_1MA1_2022_NOVEMBER_2H_Q13_U01',  # the text gives both coordinates; the original has no diagram
    'EDX_1MA1_2022_NOVEMBER_3H_Q03_U01',  # a completed totals table would give the working away
    'EDX_1MA1_2023_JUNE_3H_Q23_U01',      # the original has no diagram; a circle and tangent would give the answer away
    'EDX_1MA1_2023_NOVEMBER_2H_Q12_U01',  # the three points are given in full; the original has no diagram
}
# Corrections to individual shadows, applied to every field (text, figure spec, mark scheme) before
# rendering. The generated data stays as it was; each fix says why it was needed.
SHADOW_FIXES: dict[str, list[tuple[str, str]]] = {
    'EDX_1MA1_2025_JUNE_1H_Q15_U01_S1': [('fishs', 'fish')],
    # Triangle D (40°, 70°, so 70° again) with 6 cm opposite a 70° angle is congruent to A as well as B to C:
    # the question would have two answers. Opposite the 40° angle, D is the intended non-congruent case.
    'EDX_1MA1_2020_NOVEMBER_1H_Q04_U01_S2': [('a side of 6 cm opposite the 70° angle', 'a side of 6 cm opposite the 40° angle')],
}
COPY_QUESTION_FIELDS = ('subject_id', 'board', 'level', 'subject', 'tier', 'spec_code', 'qualification_code', 'is_as',
                        'subject_category', 'year', 'series', 'component', 'question_number', 'part_label', 'calculator',
                        'official_statements', 'primary_spec_points', 'crossover_spec_points')
COPY_PAPER_FIELDS = ('subject_id', 'board', 'level', 'subject', 'tier', 'spec_code', 'year', 'series', 'paper_code',
                     'calculator', 'qualification_code', 'is_as')


def load_json(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def write_json(path, data, compact=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        if compact:
            json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write('\n')
    os.replace(tmp, path)


def unit_id(shadow_id):
    return re.sub(r'_S\d+$', '', shadow_id)


def qkey(uid):
    return re.sub(r'_U\d+$', '', uid)


# Shadows left out of the AI papers, with the reason (the build lists them in the paper's duration note).
SKIP_SHADOWS: dict[str, str] = {
    # BCXW is a square and CDX is right-angled at X, so CD = BC√2: BC and CD cannot both be sides of a regular polygon.
    'EDX_1MA1_2025_JUNE_1H_Q06_U01_S3': 'inconsistent diagram',
}


# A coefficient of 1 written out, as generated numbers sometimes are: "1b² − 10b", "(1i + 2j)", "AC = 1a".
# A paper writes "b² − 10b", "(i + 2j)", "AC = a". Only a lone 1 before a single variable letter, not an
# exponent ("x^−1y"), a unit ("1 m", "1s") or a word ("1st").
UNIT_COEFF = re.compile(r'(?<![^\s(+=−\-])(?<!\^−)(?<!\^-)1(?=[abijkpqxyz](?![A-Za-z]))')


def fixed(sh):
    """The shadow with any SHADOW_FIXES applied, written-out coefficients of 1 dropped from the
    question, and spec tables printed as tables."""
    if not sh:
        return sh
    if UNIT_COEFF.search(sh.get('question_text', '')):
        sh = {**sh, 'question_text': UNIT_COEFF.sub('', sh['question_text'])}
    text_fixes = TEXT_FIXES.get(re.sub(r'_S\d+$', '', sh.get('shadow_id', '')))
    if text_fixes:
        q = sh['question_text']
        for pattern, repl in text_fixes:
            q, n = re.subn(pattern, repl, q)
            assert n, (sh['shadow_id'], 'text fix did not match', pattern)
        sh = {**sh, 'question_text': re.sub(r'\n{3,}', '\n\n', q).strip('\n'),
              'question_text_before_fixes': sh['question_text']}  # for drawings that parse the full stem
    fixes = SHADOW_FIXES.get(sh.get('shadow_id'))
    if not fixes:
        return spec_tables(sh)
    text = json.dumps(sh, ensure_ascii=False)
    for old, new in fixes:
        assert old in text, (sh['shadow_id'], old)
        text = text.replace(json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1])
    return spec_tables(json.loads(text))


def spec_tables(sh):
    """Some shadows give a table only in the figure spec and write its rows in the text as
    "0 ≤ L < 4: 6" or "x: −1, 0, 1" lines. Print those lines as the table, as the paper would."""
    text = sh['question_text']

    def cell(c):
        c = str(c)
        return re.sub(r'^-(?=\d)', '−', c)

    def line(r):
        return f'{r[0]}: ' + ', '.join(c if c else '(blank)' for c in r[1:])

    for spec in sh.get('figures') or []:
        if spec.get('type') != 'table' or not spec.get('columns') or not spec.get('rows'):
            continue
        header = [cell(c) for c in spec['columns']]
        rows = [[cell(c) for c in r] for r in spec['rows']]
        if any(len(r) != len(header) for r in rows):
            continue
        table = '\n'.join(' | '.join(r) for r in [header, *rows])
        for block in ('\n'.join(line(r) for r in [header, *rows]), '\n'.join(line(r) for r in rows)):
            if block in text:
                text = text.replace(block, table, 1)
                break
    # "Graph A: ∪-shaped parabola …" lines name the answers; the drawing shows the graphs instead
    for spec in sh.get('figures') or []:
        if spec.get('type') == 'graph_set' and isinstance(spec.get('graphs'), dict):
            for letter, desc in spec['graphs'].items():
                text = re.sub(rf'^Graph {re.escape(letter)}: {re.escape(str(desc))}\n?', '', text, flags=re.M)
    if text != sh['question_text']:
        sh = dict(sh, question_text=text)
    return sh


def shadow_for(unit, k):
    for sh in unit.get('shadows') or []:
        if sh['shadow_id'].endswith(f'_S{k}'):
            return sh
    return None


def part_marks(rows):
    """[(label, marks)] for each marks line, labelled by the part it closes ('(c)(i)', '(b)' or '')."""
    out, current = [], []
    for row in rows:
        if row.labels:
            if row.level == len(row.labels):
                current = list(row.labels)
            else:  # a level-2 row with only its roman label
                current = current[:row.level - len(row.labels)] + list(row.labels)
        if row.kind == 'marks':
            out.append((''.join(current), row.data))
        if row.kind == 'total':
            pass
    return out


def preview_text(text, limit=110):
    for line in text.split('\n'):
        line = line.strip()
        if not line or line.startswith('[') or line.startswith('|') or re.fullmatch(r'\(\d+\)', line):
            continue
        line = re.sub(r'^\([a-h]\)\s*(\([ivx]+\)\s*)?', '', line)
        line = re.sub(r'\s+', ' ', line)
        return line if len(line) <= limit else line[:limit - 1].rsplit(' ', 1)[0] + '…'
    return ''


def _row_text(rows):
    lines = []
    for r in rows:
        if r.kind in ('text', 'disp', 'instr', 'bullet') and r.src:  # not answer lines ("____ km/h")
            line = re.sub(r'^\([a-h]\)\s*(\([ivx]+\)\s*)?|^\([ivx]+\)\s*', '', r.src.strip())
            line = re.sub(r'_{3,}|\.{6,}', '', line).strip()
            if line:
                lines.append(re.sub(r'\s+', ' ', re.sub(r'\s{3,}', ', ', line)))
    return lines


def _join(lines):
    """Lines of a question as one line of prose: "A = 2³ × 5, B = 2 × 5². Write down …"."""
    out = ''
    for line in lines:
        line = re.sub(r'\s{3,}', ', ', line.strip())
        if not line:
            continue
        # a new sentence, unless the line before runs on into it ("... using" / "Tomas' model")
        if out and not re.search(r'[.?!:,;]$', out) and line[0].isupper() and not re.search(
                r'\b(using|of|to|and|or|the|a|an|by|with|for|from|in|that|is|are|where|when|if|as|at|on|than)$', out):
            out += '.'
        out = f'{out} {line}' if out else line
    return out


def part_preview(own, stem, limit=140):
    """A one-line preview of a part in its own words (lists show one per part), with the end of the
    shared stem when the part alone is too short to recognise ("y = |f(x)|")."""
    text = _join(_row_text(own))
    if len(text) < 40 and stem:
        lead = _row_text(stem)
        if lead:
            text = _join([lead[-1], text])
    if len(text) > limit:
        text = text[:limit - 1].rsplit(' ', 1)[0] + '…'
    return text


def label_paths(rows):
    """Each row's part path: ('(a)',), ('(a)', '(ii)'), or None for an unlabelled row."""
    paths, top = [], None
    for r in rows:
        if not r.labels:
            paths.append(None)
            continue
        if re.fullmatch(r'\([a-h]\)', r.labels[0]):
            top = r.labels[0]
            paths.append(tuple(r.labels))
        else:
            paths.append(((top,) if top else ()) + tuple(r.labels))
    return paths


def printed_rows(own, owned):
    """A part's own rows as the paper prints them after the parts before it.

    Later units often repeat an earlier part's line for context, sometimes with its answer:
    "(a) Find an estimate ... (Answer: 27 cm)" before "(b) Is your answer to part (a) ...". On the
    paper that part is already printed, so the repeat (and its answer lines) goes; data lines such
    as tables stay, and "(a)(ii)" after "(a)(i)" is printed "(ii)". owned holds the paths that
    earlier parts printed and is extended with this part's."""
    paths = label_paths(own)
    if not any(p and p not in owned for p in paths):
        owned.update(p for p in paths if p)
        return own
    tops = {p[0] for p in owned if p}
    out, dropped = [], None
    for r, p in zip(own, paths):
        if p is not None and p in owned:
            dropped = p
            continue
        if p is None and dropped:
            if r.kind in ('answer', 'marks'):
                continue
            if r.kind == 'table':  # the table that part completed: say what it is
                note = Row('text', r.level, ())
                note.html = f'Here is the completed table from part {"".join(dropped)}.'
                out.append(note)
        dropped = None
        if p is not None and len(r.labels) > 1 and r.labels[0] in tops:
            r = copy.copy(r)
            r.labels = r.labels[1:]
        out.append(r)
    owned.update(p for p in paths if p)
    return out


def row_signature(row):
    if row.kind == 'figure' and not isinstance(row.data, str):
        f = row.data
        return ('figure', hashlib.sha256(f.img[0]).hexdigest() if f.img else f.html)
    return (row.kind, row.src, tuple(row.labels), row.level)


class Assets:
    def __init__(self, paper_id):
        self.paper_id = paper_id
        self.items = {}
        self.by_sha = {}

    def add(self, f, name):
        data = f.img[0]
        sha = hashlib.sha256(data).hexdigest()
        if sha in self.by_sha:
            name = self.by_sha[sha]
        else:
            self.by_sha[sha] = name
            self.items[name] = {'sha256': sha, 'base64': base64.b64encode(data).decode('ascii')}
        return f'assets/{ASSET_SLUG}/{self.paper_id}/{name}'

    def catalogue(self):
        return {'format': 'lossless-webp-catalogue-v1', 'paper_id': self.paper_id,
                'generated': 'AI practice diagrams (tools/examki/publish)', 'assets': dict(sorted(self.items.items()))}


def find_original_pack(paper_id, index):
    for entry in index['packs']:
        if entry['file'].endswith(f'/{paper_id}.json') and not entry['file'].startswith(PACK_DIR + '/'):
            return entry, load_json(os.path.join(ROOT, 'data/packs', entry['file']))
    raise FileNotFoundError(f'no official pack for {paper_id}')


def build_paper(paper_id, units, index, registry, allow_missing=False):
    entry, pack = find_original_pack(paper_id, index)
    original_paper = next(p for p in pack['papers'] if p['paper_id'] == paper_id)
    originals = {q['question_id']: q for q in pack['questions']}
    assets = Assets(paper_id)
    report = {'paper': paper_id, 'missing_figures': [], 'warnings': [], 'skipped': []}
    out_papers, out_questions = [], []
    for k, letter in enumerate(VERSIONS, 1):
        new_paper_id = f'{paper_id}_AI_{letter}'
        prepared = []  # (unit, shadow, original, rows, ctx, figs)
        left_out = []
        for unit in units:
            original = originals.get(unit['original_question_id'])
            sh = fixed(shadow_for(unit, k)) if unit.get('status') == 'ok' else None
            if sh and sh['shadow_id'] in SKIP_SHADOWS:
                left_out.append((unit, original, SKIP_SHADOWS[sh['shadow_id']]))
                continue
            if not sh or not original:
                left_out.append((unit, original, 'not generated' if original else 'no official record'))
                continue
            uid = unit_id(sh['shadow_id'])
            fn = registry.get(uid)
            figs = fn(sh, k) if fn else []
            ctx = context_for(sh['question_text'])
            rows = question_rows(sh['question_text'], ctx)
            rows, warnings = place_figures(rows, figs, ctx)
            dropped = [w for w in warnings if w.startswith('placeholder without a figure')]
            if (dropped or sh.get('figures')) and not fn and uid not in NO_FIGURE:
                report['missing_figures'].append(sh['shadow_id'])
                if not allow_missing:
                    left_out.append((unit, original, 'diagram not drawn yet'))
                    continue
            report['warnings'] += [f'{sh["shadow_id"]}: {w}' for w in warnings if not (fn and w.startswith('placeholder without'))]
            # name figures and give them their catalogue paths
            q_unit = re.search(r'_(Q\d+_U\d+)$', uid).group(1)
            n = 0
            for row in rows:
                if row.kind == 'figure' and not isinstance(row.data, str) and row.data.img:
                    n += 1
                    row.data.path = assets.add(row.data, f'{q_unit}_S{k}_{n}.webp')
            prepared.append((unit, sh, original, rows, ctx))

        # shared stems: the leading rows every unit of a question has in common
        by_question = {}
        for item in prepared:
            by_question.setdefault(qkey(unit_id(item[1]['shadow_id'])), []).append(item)
        question_ids = []
        for qid, items in by_question.items():
            stem_len = 0
            if len(items) > 1:
                sigs = [[row_signature(r) for r in item[3]] for item in items]
                shortest = min(len(s) for s in sigs)
                while stem_len < shortest and all(s[stem_len] == sigs[0][stem_len] for s in sigs) \
                        and items[0][3][stem_len].kind not in ('marks', 'total') and not items[0][3][stem_len].labels:
                    stem_len += 1
                # never leave a unit with nothing of its own
                if any(len(item[3]) - stem_len < 1 for item in items):
                    stem_len = 0
            qnum = items[0][2].get('question_number') or str(int(re.search(r'_Q(\d+)$', qid).group(1)))
            ctx0 = items[0][4]
            stem_html = rows_html(items[0][3][:stem_len], ctx0, _fig_html) if stem_len else ''
            unit_ids_here = [item[1]['shadow_id'] for item in items]
            owned = set()
            for item in items:
                unit, sh, original, rows, ctx = item
                own = printed_rows(rows[stem_len:], owned)
                body = rows_html(own, ctx, _fig_html)
                number = '' if stem_len else f'<span class="xq-num">{qnum}.</span>'
                question_html = f'<div class="xq xq--numbered">{number}{body}</div>'
                marks = part_marks(rows)
                record = {key: copy.deepcopy(original[key]) for key in COPY_QUESTION_FIELDS if key in original}
                deps = [d for d in original.get('depends_on_question_ids') or []]
                record.update({
                    'question_id': sh['shadow_id'],
                    'parent_question_id': f'{qid}_S{k}',
                    'source_type': 'ai_past_paper',
                    'is_sample': False,
                    'is_official_sample': False,
                    'paper_id': new_paper_id,
                    'marks': int(sh.get('marks') or unit['marks']),
                    'estimated_minutes': original.get('estimated_minutes') or max(1, round(int(sh.get('marks') or 1) * 1.2)),
                    'difficulty': unit.get('difficulty') or original.get('difficulty'),
                    'preview_text': part_preview(own, rows[:stem_len]) or preview_text(sh['question_text']),
                    'include_in_custom_pool': True,
                    'content': {
                        'question_html': question_html,
                        'question_image_url': None,
                        'mark_scheme_html': mark_scheme_html(sh, qnum, marks, ctx),
                        'mark_scheme_image_url': None,
                    },
                    'scheme_scope': 'part' if original.get('part_label') else 'whole_question',
                    'scheme_question_number': f'{qnum}{original.get("part_label") or ""}',
                    'context': {'shared_stem_html': f'<div class="xq xq--numbered xq--stem"><span class="xq-num">{qnum}.</span>{stem_html}</div>'} if stem_len else {},
                    'provenance': {
                        'review_status': 'ai_generated',
                        'reviewer_type': 'automated_checks',
                        'generator': 'ExamKI shadow questions',
                        'shadow_of': original['question_id'],
                        'modelled_on': f'{original_paper["title"]}, Q{qnum}{original.get("part_label") or ""}',
                        'shadow_of_paper': paper_id,
                        'version': letter,
                        'variation': sh.get('variation') or '',
                        'checks': _checks(sh.get('verification') or {}),
                    },
                })
                if not record.get('part_label'):
                    record.pop('part_label', None)
                mapped = [f'{d}_S{k}' for d in deps if f'{d}_S{k}' in {i[1]['shadow_id'] for i in prepared}]
                if mapped:
                    record['depends_on_question_ids'] = mapped
                if record['difficulty'] not in ('easy', 'medium', 'hard', 'extra_hard'):
                    record['difficulty'] = original.get('difficulty', 'medium')
                out_questions.append(record)
                question_ids.append(sh['shadow_id'])
        total = sum(q['marks'] for q in out_questions if q['paper_id'] == new_paper_id)
        original_total = original_paper['total_marks']
        missing = sorted({(_qlabel(o), reason) for u, o, reason in left_out if o}, key=lambda t: _natural(t[0]))
        if k == 1:
            report['skipped'] = [f'{label}: {reason}' for label, reason in missing]
        paper = {key: original_paper[key] for key in COPY_PAPER_FIELDS if key in original_paper}
        note = None
        if missing:
            labels = ', '.join(label for label, _ in missing)
            note = f'Shorter than the official paper: no AI version yet of question {labels}, so the time is scaled to {total} marks.'
        paper.update({
            'paper_id': new_paper_id,
            'paper_type': 'ai_past_paper',
            'title': f'AI version {letter} · {original_paper["title"]}',
            'total_marks': total,
            'duration_minutes': max(10, round(original_paper['duration_minutes'] * total / original_total / 5) * 5) if missing else original_paper['duration_minutes'],
            'duration_note': note,
            'question_ids': question_ids,
            'is_official_sample': False,
            'is_sample': False,
            'source_bundle_url': None,
            'full_paper_pdf_url': None,
            'full_mark_scheme_pdf_url': None,
            'ai_version': letter,
            'shadow_of_paper': paper_id,
            'shadow_of_title': original_paper['title'],
            'provenance': {'review_status': 'ai_generated', 'generator': 'ExamKI shadow questions'},
        })
        out_papers.append(paper)
    pack = {'pack_id': f'{paper_id}_AI', 'papers': out_papers, 'questions': out_questions}
    return entry, pack, assets, report


def _fig_html(data):
    if data is None or isinstance(data, str):
        return None
    if data.html:
        return figure_html(data, '')
    w, h = round(data.img[1] * data.scale), round(data.img[2] * data.scale)
    return figure_html(data, f'data-math-image="{data.path}" width="{w}" height="{h}"')


def _checks(v):
    out = []
    if v.get('code_result') not in (None, ''):
        out.append('answer recomputed in code')
    if v.get('blind_solve_match'):
        out.append('solved independently with the same answer')
    if v.get('blind_mark_score'):
        out.append(f'mark scheme applied to a model answer ({v["blind_mark_score"]})')
    return out


def _qlabel(original):
    return f'{original.get("question_number", "?")}{original.get("part_label") or ""}'


def _natural(label):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', label)]


_REGISTRY = None


def _build_one(job):
    """Build one paper in a worker process (figures are drawn there, so papers build in parallel)."""
    global _REGISTRY
    paper_id, strict, allow_missing = job
    if _REGISTRY is None:
        _REGISTRY = load_all(strict=strict)
    index = load_json(os.path.join(ROOT, 'data/packs/index.json'))
    entry, pack, assets, report = build_paper(paper_id, load_json(os.path.join(SHADOWS, f'{paper_id}.json')),
                                              index, _REGISTRY, allow_missing)
    return paper_id, entry['subject_id'], pack, assets.catalogue(), len(assets.items), report


def main(argv):
    check = '--check' in argv
    allow_missing = '--allow-missing' in argv
    jobs = next((int(a.split('=', 1)[1]) for a in argv if a.startswith('--jobs=')), max(1, (os.cpu_count() or 2) - 1))
    only = [a for a in argv if not a.startswith('--')]
    strict = not (check or '--lenient' in argv)
    load_all(strict=strict)  # fail early, in this process, on a broken figure module
    index_path = os.path.join(ROOT, 'data/packs/index.json')
    index = load_json(index_path)
    paper_ids = [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(SHADOWS, '*.json')))
                 if '.blind-' not in os.path.basename(p)]
    work = [(pid, strict, allow_missing) for pid in paper_ids if not only or pid in only]
    if jobs > 1 and len(work) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(jobs) as pool:
            results = list(pool.map(_build_one, work))
    else:
        results = [_build_one(job) for job in work]
    reports = []
    built_entries = []
    for paper_id, subject_id, pack, catalogue, n_assets, report in results:
        reports.append(report)
        if not check:
            write_json(os.path.join(ROOT, 'data/packs', PACK_DIR, f'{paper_id}_AI.json'), pack)
            write_json(os.path.join(ROOT, f'data/{ASSET_SLUG}-assets', f'{paper_id}.json'), catalogue, compact=True)
        built_entries.append({'file': f'{PACK_DIR}/{paper_id}_AI.json', 'subject_id': subject_id})
        q = len(pack['questions'])
        print(f'{paper_id}: {q} questions in 3 versions, {n_assets} diagrams'
              + (f', left out {len(report["skipped"])}' if report['skipped'] else '')
              + (f', {len(report["missing_figures"])} shadows waiting for diagrams' if report['missing_figures'] else ''))
    if not check:
        existing = {e['file'] for e in index['packs']}
        added = [e for e in built_entries if e['file'] not in existing]
        if added:
            index['packs'].extend(added)
            write_json(index_path, index)
    problems = [(r['paper'], w) for r in reports for w in r['warnings']]
    for paper, w in problems:
        print(f'  warning {w}')
    missing = sum(len(r['missing_figures']) for r in reports)
    print(f'{len(reports)} papers; {missing} shadows waiting for diagrams; {len(problems)} placement warnings')


if __name__ == '__main__':
    main(sys.argv[1:])

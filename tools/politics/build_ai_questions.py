#!/usr/bin/env python3
"""Build the AQA A-level Politics 7152 AI specification questions pack.

Inputs (reviewed text; edit them, not the pack), all in tools/politics/ai/:
  questions-v2.md, schemes-v2.md            set 1 of Papers 1-3 and the generic level grids
  p{1,2,3}-sets2-5-questions.md / -schemes.md   sets 2-5 of each paper

Output:
  data/packs/politics-ai/AQA_7152_AI_SPEC.json  (source_type ai_spec_question, no paper)

Usage: python3 tools/politics/build_ai_questions.py [--check]
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'tools/politics/ai'
OUT = ROOT / 'data/packs/politics-ai/AQA_7152_AI_SPEC.json'
SPEC = ROOT / 'data/specs/AQA_ALEVEL_POL_7152.json'
PACK_ID = 'aqa_7152_ai_spec'
FILES = [('questions-v2.md', 'schemes-v2.md')] + [(f'p{p}-sets2-5-questions.md', f'p{p}-sets2-5-schemes.md') for p in (1, 2, 3)]
EXPECTED = 105
AI_TAG = 'AI-written practice question. Not an official AQA question.'
PAPER_HEAD = re.compile(r'^# Practice Paper ([123])(?:, set (\d))?\b')
Q_HEAD = re.compile(r'^\*\*0(\d)\*\* ?(.*)$')
SPEC_LINE = re.compile(r'^\*Spec: ([\d.]+) [^(*]*(?:\(crossover ([^)]*)\))?\*$')
SCHEME_HEAD = re.compile(r'^## 0(\d) ')
WIDE = 'In your answer you should draw on material from across the whole range of your course of study in Politics.'


def fail(msg):
    raise SystemExit(f'build_ai_questions: {msg}')


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', out)
    out = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', out)
    out = re.sub(r'`(.+?)`', r'\1', out)
    return out


def spec_ids():
    ids = set()

    def walk(node):
        if isinstance(node, dict):
            if node.get('id'):
                ids.add(node['id'])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
    walk(json.loads(SPEC.read_text(encoding='utf-8'))['sections'])
    return ids


def split_papers(text):
    """{(paper, set): [lines]} from '# Practice Paper N[, set M]' headings."""
    papers, key = {}, None
    for line in text.split('\n'):
        m = PAPER_HEAD.match(line)
        if m:
            key = (int(m.group(1)), int(m.group(2) or 1))
            papers[key] = []
        elif line.startswith('# '):
            key = None
        elif key:
            papers[key].append(line)
    return papers


# ── questions ───────────────────────────────────────────────────────────────

def parse_extracts(lines):
    """Lines between '### topic' and the Q04 stem -> topic and extract boxes."""
    topic, boxes, cur = None, [], None
    for raw in lines:
        s = raw.strip()
        if s.startswith('### '):
            topic = s[4:].strip()
        elif re.match(r'^\*\*Extract \d\*\*$', s):
            cur = {'label': s.strip('*'), 'headline': None, 'paras': [], 'notes': []}
            boxes.append(cur)
        elif cur is None or not s:
            continue
        elif cur['headline'] is None and re.match(r'^\*\*[^*].*\*\*$', s):
            cur['headline'] = s[2:-2]
        elif s.startswith('*') and s.endswith('*'):
            cur['notes'].append(s[1:-1].strip())
        else:
            cur['paras'].append(s)
    if not topic or len(boxes) != 2 or any(not b['headline'] or not b['paras'] or len(b['notes']) < 2 for b in boxes):
        fail(f'bad extract block near {topic!r}')
    return topic, boxes


def extracts_html(topic, boxes):
    out = [f'<div class="xq xq--sources"><div class="xq-row xq-srctitle"><b>{inline(topic)}</b></div>'
           '<div class="xq-row xq-srcai">Read the extracts below and answer the question that follows. '
           'Each extract is labelled to show whether it is AI-written practice material.</div>']
    for b in boxes:
        paras = ''.join(f'<div class="xq-row xq-gap">{inline(p)}</div>' for p in b['paras'])
        notes = ''.join(f'<div class="xq-srcnote">{inline(n)}</div>' for n in b['notes'])
        out.append(f'<div class="xq-src"><div class="xq-srchead"><b>{html.escape(b["label"])}:</b> '
                   f'<b>{inline(b["headline"])}</b></div>{paras}{notes}</div>')
    return ''.join(out) + '</div>'


def parse_paper(paper, setno, lines):
    """Return question dicts in order."""
    questions, section, i = [], None, 0
    ext_start = None
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('## Section '):
            section = s[3:].strip()
            if section.startswith('Section B'):
                ext_start = i + 1
        m = Q_HEAD.match(s)
        if m:
            n, rest = int(m.group(1)), m.group(2).strip()
            label = None
            stem_lines = []
            j = i + 1
            if not rest.endswith('marks]**'):
                label = rest or None  # Paper 3 ideology label
                while j < len(lines) and not lines[j].strip():
                    j += 1
                rest = lines[j].strip()
                j += 1
            stem_lines.append(rest)
            mm = re.match(r'^(.*?)\s*\*\*\[(\d+) marks\]\*\*$', ' '.join(stem_lines))
            if not mm:
                fail(f'P{paper} set {setno} Q{n}: cannot read stem/marks: {rest[:60]}')
            stem, marks = mm.group(1).strip(), int(mm.group(2))
            while j < len(lines) and not lines[j].strip():
                j += 1
            sm = SPEC_LINE.match(lines[j].strip()) if j < len(lines) else None
            if not sm:
                fail(f'P{paper} set {setno} Q{n}: no spec line')
            codes = [sm.group(1)] + [c.strip() for c in (sm.group(2) or '').split(',') if c.strip()]
            q = {'paper': paper, 'set': setno, 'n': n, 'label': label, 'stem': stem, 'marks': marks,
                 'section': section, 'codes': codes, 'extract': None}
            if n == 4:
                q['extract'] = parse_extracts(lines[ext_start:i])
            questions.append(q)
            i = j
        i += 1
    want = 9 if paper == 3 else 6
    if [q['n'] for q in questions] != list(range(1, want + 1)):
        fail(f'P{paper} set {setno}: questions {[q["n"] for q in questions]}')
    for q in questions:
        if q['marks'] != (9 if q['n'] <= 3 else 25):
            fail(f'P{paper} set {setno} Q{q["n"]}: marks {q["marks"]}')
    return questions


def question_html(q):
    rows = []
    if q['label']:
        rows.append(f'<div class="xq-row"><b>{inline(q["label"])}</b></div>')
    if q['n'] == 4:
        rows.append(f'<div class="xq-row{" xq-gap" if rows else ""}">Read the extracts before you answer this question.</div>')
    if q['n'] >= 5:
        rows.append(f'<div class="xq-row{" xq-gap" if rows else ""}">{WIDE}</div>')
    rows.append(f'<div class="xq-row{" xq-gap" if rows else ""}"><b>{inline(q["stem"])}</b></div>')
    rows.append(f'<div class="xq-marks">[{q["marks"]} marks]</div>')
    return f'<div class="xq xq--numbered"><span class="xq-num">0{q["n"]}</span>' + ''.join(rows) + '</div>'


# ── schemes ─────────────────────────────────────────────────────────────────

def md_to_html(lines):
    out, para, items, table = [], [], [], []

    def flush():
        nonlocal para, items, table
        if para:
            out.append(f'<p>{inline(" ".join(para))}</p>')
            para = []
        if items:
            out.append('<ul>' + ''.join(f'<li>{inline(i)}</li>' for i in items) + '</ul>')
            items = []
        if table:
            head, *body = [r for r in table if not re.match(r'^\|\s*-', r)]
            cells = lambda r: [c.strip() for c in r.strip().strip('|').split('|')]
            out.append('<table class="xms-table xms-levels"><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in cells(head))
                       + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells(r)) + '</tr>' for r in body)
                       + '</tbody></table>')
            table = []

    for raw in lines:
        s = raw.strip()
        if not s or s == '---':
            flush()
        elif s.startswith('|'):
            if para or items:
                flush()
            table.append(s)
        elif s.startswith('- ') or s.startswith('* '):
            if para or table:
                flush()
            items.append(s[2:])
        elif s.startswith('#'):
            flush()
            out.append(f'<div class="xms-h">{inline(s.lstrip("#").strip())}</div>')
        else:
            if table:
                flush()
            if items and not para:
                flush()
            para.append(s)
    flush()
    return ''.join(out)


def generic_grids(text):
    grids = {}
    for key, head in (('nine', '## Generic levels: 9-mark'), ('extract', '## Generic levels: 25-mark extract'),
                      ('essay', '## Generic levels: 25-mark essays')):
        start = text.index(head)
        body = text[text.index('\n', start) + 1:]
        body = re.split(r'^(?:## |# |---)', body, maxsplit=1, flags=re.M)[0]
        grids[key] = md_to_html(body.split('\n'))
    return grids


def parse_schemes(lines):
    schemes, cur = {}, None
    for line in lines:
        m = SCHEME_HEAD.match(line)
        if m:
            cur = int(m.group(1))
            schemes[cur] = {'head': line[3:].strip(), 'lines': []}
        elif line.startswith('## ') or line.strip() == '---':
            cur = None if line.startswith('## ') else cur
        elif cur is not None:
            schemes[cur]['lines'].append(line)
    return schemes


def scheme_html(kind, marks, grids, body):
    title = {'nine': 'Levels (9 marks)', 'extract': 'Levels (25 marks): extract question', 'essay': 'Levels (25 marks): essay'}[kind]
    return (f'<div class="xms xms--essay"><div class="xms-h">{title}</div>'
            '<p class="xms-note">Level descriptors written in our own words to match the structure of AQA\'s published schemes. '
            'The indicative content is AI-written, not AQA\'s. Credit any valid point that is not listed.</p>'
            f'{grids[kind]}<div class="xms-h xms-ic">Indicative content</div><div class="xms-guide">{md_to_html(body)}</div></div>')


def preview(q):
    stem = re.sub(r'\s+', ' ', q['stem'])
    if q['n'] <= 3:
        m = re.match(r'^Explain and analyse three ways in which (\w+) thinkers view (.+)$', stem)
        if m:
            text = f'{m.group(1).capitalize()} thinkers on {m.group(2)}'
        else:
            text = re.sub(r'^Explain and analyse three (ways|factors|functions)(?: in which| that)? ', r'Three \1 ', stem)
    elif q['n'] == 4:
        text = f'Extract question: {q["extract"][0]}'
    else:
        statement = re.match(r"^'(.+?)'", stem)
        text = (f'{q["label"]} essay: ' if q['label'] else 'Essay: ') + (statement.group(1) if statement else stem)
    text = text.rstrip('?.')
    return text if len(text) <= 140 else text[:137].rstrip() + '…'


def build():
    ids = spec_ids()
    grids = generic_grids((SRC / 'schemes-v2.md').read_text(encoding='utf-8'))
    records, seen = [], set()
    for qfile, sfile in FILES:
        qpapers = split_papers((SRC / qfile).read_text(encoding='utf-8'))
        spapers = split_papers((SRC / sfile).read_text(encoding='utf-8'))
        if set(qpapers) != set(spapers):
            fail(f'{qfile}/{sfile}: paper sets differ {sorted(qpapers)} vs {sorted(spapers)}')
        for (paper, setno), lines in sorted(qpapers.items()):
            schemes = parse_schemes(spapers[(paper, setno)])
            for q in parse_paper(paper, setno, lines):
                qid = f'AQA_7152_AI_P{paper}_S{setno}_Q{q["n"]:02d}'
                if qid in seen:
                    fail(f'duplicate {qid}')
                seen.add(qid)
                sch = schemes.get(q['n'])
                if not sch:
                    fail(f'{qid}: no scheme')
                if f'[{q["marks"]} marks]' not in sch['head']:
                    fail(f'{qid}: scheme heading marks mismatch: {sch["head"][:80]}')
                points = [f'AQA_POL_{c}' for c in q['codes']]
                for p in points:
                    if p not in ids:
                        fail(f'{qid}: unknown spec id {p}')
                kind = 'nine' if q['n'] <= 3 else 'extract' if q['n'] == 4 else 'essay'
                rec = {
                    'question_id': qid, 'source_type': 'ai_spec_question', 'is_sample': False, 'paper_id': None,
                    'subject_id': 'AQA_ALEVEL_POL_7152', 'board': 'AQA', 'level': 'A-Level',
                    'subject': 'Government & Politics', 'spec_code': '7152', 'qualification_code': '7152',
                    'is_as': False, 'is_official_sample': False, 'subject_category': 'Humanities (Essay)',
                    'component': f'0{paper}', 'question_number': str(q['n']), 'marks': q['marks'],
                    'estimated_minutes': 14 if q['marks'] == 9 else 39,
                    'difficulty': 'medium' if q['marks'] == 9 else 'hard', 'section': q['section'],
                    'official_sections': q['codes'][:1], 'primary_spec_points': points[:1],
                    'crossover_spec_points': points[1:], 'preview_text': preview(q),
                    'include_in_custom_pool': True,
                    'content': {'question_html': question_html(q), 'question_image_url': None,
                                'mark_scheme_html': scheme_html(kind, q['marks'], grids, sch['lines']),
                                'mark_scheme_image_url': None},
                    'scheme_scope': 'full_question', 'scheme_question_number': str(q['n']),
                    'context': {'shared_stem_html': extracts_html(*q['extract'])} if q['extract'] else {},
                    'provenance': {'review_status': 'ai_generated', 'reviewer_type': 'automated_checks',
                                   'generator': 'AI-written Politics practice questions',
                                   'practice_set': f'Paper {paper}, set {setno}',
                                   'checks': 'Fact-checked and checked against the specification and past papers by a separate AI review pass; not reviewed by AQA or a teacher.',
                                   'ai_label': AI_TAG},
                }
                records.append(rec)
    if len(records) != EXPECTED:
        fail(f'expected {EXPECTED} questions, got {len(records)}')
    return {'pack_id': PACK_ID, 'papers': [], 'questions': records}


if __name__ == '__main__':
    pack = build()
    text = json.dumps(pack, ensure_ascii=False, indent=2) + '\n'
    if '--check' in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding='utf-8') != text:
            fail(f'{OUT.relative_to(ROOT)} is out of date; run without --check')
        print('ok')
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text, encoding='utf-8')
        print(f'wrote {OUT.relative_to(ROOT)}: {len(pack["questions"])} questions')

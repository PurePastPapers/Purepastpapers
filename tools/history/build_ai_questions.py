#!/usr/bin/env python3
"""Build the A-level History 9HI0 AI specification questions pack.

Inputs (finalised, reviewed text; edit them, not the pack):
  tools/history/ai/questions-v3.md          108 AI-written questions with sources/extracts
  tools/history/ai/schemes/{1H,2H2,33}-schemes.md   levels grids + indicative content

Output:
  data/packs/history-ai/EDX_9HI0_AI_SPEC.json  (source_type ai_spec_question, no paper)

Usage: python3 tools/history/build_ai_questions.py [--check]
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'tools/history/ai'
OUT = ROOT / 'data/packs/history-ai/EDX_9HI0_AI_SPEC.json'
SPEC = ROOT / 'data/specs/EDX_ALEVEL_HIST_9HI0.json'
PACK_ID = 'edx_9hi0_ai_spec'

OPTIONS = {  # markdown heading prefix -> (option, component, scheme file, scheme heading prefix)
    'Paper 1H': ('1H', '1H', '1H-schemes.md', '1H'),
    'Paper 2H.2': ('2H.2', '2H', '2H2-schemes.md', '2H.2'),
    'Paper 3, option 33': ('33', '33', '33-schemes.md', '33'),
}
# Pearson's printed question number for each section, so references read like the real paper.
NUMBERS = {('1H', 'A'): '1', ('1H', 'B'): '3', ('1H', 'C'): '5', ('2H.2', 'A'): '2', ('2H.2', 'B'): '5',
           ('33', 'A'): '1', ('33', 'B'): '2', ('33', 'C'): '4'}
MINUTES = {('1H', 'A'): 40, ('1H', 'B'): 40, ('1H', 'C'): 55, ('2H.2', 'A'): 45, ('2H.2', 'B'): 45,
           ('33', 'A'): 45, ('33', 'B'): 45, ('33', 'C'): 45}
DIFFICULTY = {('1H', 'A'): 'hard', ('1H', 'B'): 'hard', ('1H', 'C'): 'hard', ('2H.2', 'A'): 'medium',
              ('2H.2', 'B'): 'medium', ('33', 'A'): 'medium', ('33', 'B'): 'medium', ('33', 'C'): 'hard'}
GRID = {('1H', 'A'): 'essays', ('1H', 'B'): 'essays', ('1H', 'C'): 'interpretations', ('2H.2', 'A'): 'sources',
        ('2H.2', 'B'): 'essays', ('33', 'A'): 'sources', ('33', 'B'): 'essays', ('33', 'C'): 'essays'}
TOPIC_PREFIX = {'1H': 'EDX_HIST_1H', '2H.2': 'EDX_HIST_2H2', '33': 'EDX_HIST_33'}
AI_TAG = 'AI-written practice question. Not an official Pearson Edexcel question.'


def fail(msg):
    raise SystemExit(f'build_ai_questions: {msg}')


def inline(text):
    """Markdown inline (bold, italic, code) to escaped HTML."""
    out = html.escape(text, quote=False)
    out = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', out)
    out = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', out)
    out = re.sub(r'`(.+?)`', r'\1', out)
    return out


def spec_ids():
    spec = json.loads(SPEC.read_text(encoding='utf-8'))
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
    walk(spec['sections'])
    return ids


def spec_id(option, code):
    prefix = TOPIC_PREFIX[option]
    if code.startswith('INT.'):
        return f'{prefix}_INT_{code}'
    if option == '33':
        kind, topic = code.split('.')[:2]  # B.1.1 -> B1, D.3.2 -> D3
        return f'{prefix}_{kind}{topic}_{code}'
    topic = code.split('.')[0]
    return f'{prefix}_{"T" if option == "1H" else "K"}{topic}_{code}'


# ── questions ───────────────────────────────────────────────────────────────

Q_HEAD = re.compile(r'^(\d+)\. \*\*\(([^)]+)\)[^*]*\*\* \*\(Section ([ABC]) · [^`]*`([A-Z0-9_]+)`\)\*\s*$')


def parse_questions():
    lines = (SRC / 'questions-v3.md').read_text(encoding='utf-8').split('\n')
    option = None
    blocks = []
    for line in lines:
        if line.startswith('### '):
            option = next((v for k, v in OPTIONS.items() if line[4:].startswith(k)), None)
            continue
        m = Q_HEAD.match(line)
        if m:
            if option is None:
                fail(f'question outside an option section: {line[:60]}')
            codes = [c.strip().replace('also ', '') for c in m.group(2).split(';')]
            blocks.append({'option': option, 'n': int(m.group(1)), 'codes': codes, 'section': m.group(3),
                           'id': m.group(4), 'lines': []})
        elif blocks and (line.startswith('   ') or not line.strip()) and option:
            blocks[-1]['lines'].append(line)
        elif blocks and line.startswith('#'):
            option = None if not line.startswith('### ') else option
    return blocks


def stimulus_html(quote_lines):
    """Blockquote lines (Sources / Extracts) to HTML source boxes."""
    boxes, current = [], None
    for raw in quote_lines:
        text = raw.strip()[1:].strip()  # drop '>'
        label = re.match(r'^\*\*((?:Source|Extract)(?: \d)?):\*\* (.*)$', text)
        if label:
            current = {'label': label.group(1), 'provenance': label.group(2), 'paras': [], 'notes': []}
            boxes.append(current)
        elif current is None or not text:
            continue
        elif text.startswith('** ') or (text.startswith('*') and ' – ' in text and text.endswith('*') and len(text) < 220):
            current['notes'].append(text.strip('*').strip())
        else:
            current['paras'].append(text)
    out = []
    for box in boxes:
        notes = ''.join(f'<div class="xq-srcnote">* {inline(n)}</div>' for n in box['notes'])
        paras = ''.join(f'<div class="xq-row xq-gap">{inline(p)}</div>' for p in box['paras'])
        out.append(f'<div class="xq-src"><div class="xq-srchead"><b>{html.escape(box["label"])}:</b> '
                   f'{inline(box["provenance"])}</div>{paras}{notes}</div>')
    return boxes, ''.join(out)


def build_question(block):
    stem, study, explain, quotes = None, None, None, []
    for line in block['lines']:
        s = line.strip()
        if s.startswith('>'):
            quotes.append(line)
        elif s.startswith('- **') and stem is None:
            stem = s[4:].rstrip()
            if stem.endswith('**'):
                stem = stem[:-2]
        elif s.startswith('- *Study'):
            study = s[3:].strip('*').strip()
        elif re.match(r'- \*(Explain|To explain)', s):
            explain = s[3:].strip('*').strip()
    if not stem:
        fail(f'{block["id"]}: no stem')
    boxes, sources = stimulus_html(quotes)
    rows = []
    if study:
        rows.append(f'<div class="xq-row">{inline(study)}</div>')
    rows.append(f'<div class="xq-row{" xq-gap" if study else ""}"><b>{inline(stem)}</b></div>')
    if explain:
        rows.append(f'<div class="xq-row xq-gap">{inline(explain)}</div>')
    rows.append('<div class="xq-marks">(20)</div>')
    number = NUMBERS[(block['option'][0], block['section'])]
    question_html = (f'<div class="xq xq--numbered"><span class="xq-num">{number}</span>' + ''.join(rows) + '</div>')
    shared = ''
    if boxes:
        kind = 'extracts' if boxes[0]['label'].startswith('Extract') else 'sources'
        shared = (f'<div class="xq xq--sources"><div class="xq-row xq-srctitle"><b>'
                  f'{"Extracts" if kind == "extracts" else "Sources" if len(boxes) > 1 else "Source"} for use with this question</b></div>'
                  f'<div class="xq-row xq-srcai">{"These extracts are" if kind == "extracts" else "These sources are" if len(boxes) > 1 else "This source is"} '
                  f'AI-written practice material, not real documents or the words of real historians.</div>{sources}</div>')
    return stem, question_html, shared, boxes


# ── schemes ─────────────────────────────────────────────────────────────────

def md_blocks_to_html(lines):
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
        elif re.match(r'^\*\*[^*]+\*\*:?$', s):
            flush()
            out.append(f'<div class="xms-h">{inline(s.strip("*").rstrip(":").strip("*"))}</div>')
        else:
            if items or table:
                flush()
            para.append(s)
    flush()
    return ''.join(out)


def parse_schemes(option_key):
    _, _, fname, head = OPTIONS[option_key]
    text = (SRC / 'schemes' / fname).read_text(encoding='utf-8')
    grids = {}
    for m in re.finditer(r'^### Grid: (\w+)[^\n]*\n(.*?)(?=^### |^## )', text, flags=re.M | re.S):
        grids[m.group(1).lower()] = m.group(2)
    note = re.search(r'^\*(Own-words summary[^\n]*)\*$', text, flags=re.M)
    schemes = {}
    parts = re.split(rf'^### {re.escape(head)} Q(\d+) — `([A-Z0-9_]+)` \(([^)]*)\)\s*$', text, flags=re.M)
    for i in range(1, len(parts), 4):
        n, qid, tag, body = int(parts[i]), parts[i + 1], parts[i + 2], parts[i + 3]
        body = re.split(r'^## ', body, flags=re.M)[0]
        lines = [l for l in body.split('\n')
                 if not re.match(r'^\s*\*\*Question:\*\*', l) and not re.match(r'^\s*(\*\*)?Levels:', l)
                 and l.strip() not in ('**Indicative content**',)]
        schemes[qid] = {'n': n, 'tag': tag, 'html': md_blocks_to_html(lines)}
    return grids, (note.group(1) if note else ''), schemes


def scheme_html(grid_key, grids, note, body):
    grid_md = grids.get(grid_key)
    if not grid_md:
        fail(f'missing grid {grid_key}')
    grid = md_blocks_to_html(grid_md.split('\n'))
    return (f'<div class="xms xms--essay"><div class="xms-h">Levels (20 marks)</div>'
            f'<p class="xms-note">{inline(note)}</p>{grid}'
            f'<div class="xms-h xms-ic">Indicative content</div><div class="xms-guide">{body}</div></div>')


def preview(stem, section, boxes):
    text = re.sub(r'\s+', ' ', stem).strip()
    if boxes and boxes[0]['label'].startswith('Source'):
        text = re.sub(r'^How far could the historian make use of Sources 3 and 4 together to investigate ', 'Sources: ', text)
        text = re.sub(r'^Assess the value of the source for revealing ', 'Source: ', text)
    if boxes and boxes[0]['label'].startswith('Extract'):
        text = re.sub(r'^In the light of differing interpretations, how convincing do you find the view that ', 'Interpretations: ', text)
    text = text.rstrip('?.')
    return text[:1].upper() + text[1:]


def build():
    ids = spec_ids()
    blocks = parse_questions()
    schemes_by_option = {k: parse_schemes(k) for k in OPTIONS}
    questions, seen = [], set()
    for block in blocks:
        option, component, _, _ = block['option']
        key = next(k for k, v in OPTIONS.items() if v[0] == option)
        grids, note, schemes = schemes_by_option[key]
        qid = block['id']
        if qid in seen:
            fail(f'duplicate id {qid}')
        seen.add(qid)
        scheme = schemes.get(qid)
        if not scheme:
            fail(f'no scheme for {qid}')
        if scheme['n'] != block['n'] or f'Section {block["section"]}' not in scheme['tag']:
            fail(f'scheme heading mismatch for {qid}: {scheme["n"]} {scheme["tag"]} vs {block["n"]} {block["section"]}')
        points = [spec_id(option, c) for c in block['codes']]
        for p in points:
            if p not in ids:
                fail(f'{qid}: spec id {p} not in spec')
        stem, qhtml, shared, boxes = build_question(block)
        sec = (option, block['section'])
        record = {
            'question_id': qid,
            'source_type': 'ai_spec_question',
            'is_sample': False,
            'paper_id': None,
            'subject_id': 'EDX_ALEVEL_HIST_9HI0',
            'board': 'Edexcel', 'level': 'A-Level', 'subject': 'History', 'spec_code': '9HI0',
            'qualification_code': '9HI0', 'option': option, 'is_as': False, 'is_official_sample': False,
            'subject_category': 'Humanities (Essay)', 'component': component,
            'question_number': NUMBERS[sec], 'marks': 20, 'estimated_minutes': MINUTES[sec],
            'difficulty': DIFFICULTY[sec], 'section': f'Section {block["section"]}',
            'official_bullets': block['codes'][:1], 'primary_spec_points': points[:1],
            'crossover_spec_points': points[1:],
            'preview_text': preview(stem, block['section'], boxes),
            'include_in_custom_pool': True,
            'content': {'question_html': qhtml, 'question_image_url': None,
                        'mark_scheme_html': scheme_html(GRID[sec], grids, note, scheme['html']),
                        'mark_scheme_image_url': None},
            'scheme_scope': 'full_question', 'scheme_question_number': NUMBERS[sec],
            'context': {'shared_stem_html': shared} if shared else {},
            'provenance': {'review_status': 'ai_generated', 'reviewer_type': 'automated_checks',
                           'generator': 'AI-written History practice questions',
                           'checks': 'Fact-checked and checked against the specification and past papers by a separate AI review pass; not reviewed by Pearson or a teacher.',
                           'ai_label': AI_TAG},
        }
        questions.append(record)
    if len(questions) != 108:
        fail(f'expected 108 questions, got {len(questions)}')
    return {'pack_id': PACK_ID, 'papers': [], 'questions': questions}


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

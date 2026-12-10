"""AQA A-level written-paper geometry: printed parts, shared source material, optional routes, schemes.

Questions are cut at AQA's bold boxed labels (0 1, 0 1 . 2) and end after their printed [N marks]
tariff (plus answer scaffolding such as tables). Source material that is not inside a part (extracts,
items, sources, data, texts printed before or between questions) becomes the shared context of the
following parts until the next block or section. Optional routes ("Answer EITHER Context 1 OR
Context 2", "Answer one essay", "Answer two questions from this section") are read from the paper's
own instructions and reconciled with the printed total.
"""
from collections import OrderedDict
import re
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa import science_layout as board  # noqa: E402
from tools.boards.aqa.science_schemes import horizontal_rules  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location('aqa_applied_layout', ROOT / 'tools/aqa-applied/layout.py')
gcse = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gcse)

SECTION = re.compile(r'^Section ([A-E])\b', re.I)
SECTION_HEAD = re.compile(r'^Section ([A-E])\s*(?:$|[:–—-])', re.I)
TARIFF = re.compile(r'^\[\s*(?:(\d{1,2})\s*[x×]\s*)?(\d{1,2}) marks?\s*\]$', re.I)   # "[6 marks]", "[2 x 2 marks]"


def tariff_marks(m):
    return int(m[2]) * (int(m[1]) if m[1] else 1)


HEADING = re.compile(r'^(Context|Essay|Option|Topic|Area of study|Text|Source|Extract|Item|Part)\s+([0-9A-Z]{1,2})\b', re.I)
GROUP_HEADING = re.compile(r'^(Context|Essay|Option|Topic|Area of study|Part)\s+([0-9A-Z]{1,2})\s*[:.–—-]?', re.I)
INSTRUCTION = re.compile(
    r'^(?:Answer\b|Total for this|Each (?:essay|question|context)|Do not|You (?:should|must|are advised|may)|'
    r'Either\b|Or\b|EITHER\b|OR\b|Section [A-E]\b|In this section|Use (?:black|the)|There are|This (?:section|question)|'
    r'Context \d+\s*$|Essay \d+\s*$|Turn over|Spend about|It is recommended|Questions? \d|Extra space|'
    r'In Questions? \d+(?:\s*(?:and|to)\s*\d+)?,? you|CORRECT METHOD|WRONG METHODS?|If you want to|If you wish to|as shown)', re.I)
PERSIST = re.compile(r'\b(?:Extracts?|Sources?|Items?|Texts?|Scenario|Case study|Insert|Article|Passage)\b', re.I)
PART_CHOICE = re.compile(r'\bone of the following\b|\bAnswer either\b|\banswer (?:only )?one of\b', re.I)
TOTAL_FOR = re.compile(r'^Total for this (context|essay|option|topic|question|section|text)', re.I)
CHOOSE = re.compile(r'\bAnswer\s+(?:(EITHER)\b|(one|two|three|1|2|3)\s+(?:essay|question|context|topic|option)s?\b'
                    r'(?!\s+(?:on|about)\s+each))', re.I)
OTHER = re.compile(r'\ball (?:\w+ )?questions in (one|two|three) other\b', re.I)
SECTION_TARIFF = re.compile(r'\[\s*(\d{1,2}) marks?\s*\]', re.I)
REF = re.compile(r'\b(Figure|Source|Item|Extract|Text|Table|Insert|Article|Passage)\s+([0-9A-Z]{1,2})\b')
WORDS = {'one': 1, 'two': 2, 'three': 3, '1': 1, '2': 2, '3': 3, 'either': 1}
CREDIT = re.compile(r'not (?:be )?reproduced|cannot be reproduced|copyright restrictions|has been removed', re.I)


def rows_of(doc, cover, last):
    """Reading-order rows from the question pages, with page furniture removed (GCSE helper)."""
    stream, specs = gcse.paper_rows(doc, cover, last)
    return stream, specs


def substantial(rows):
    kept = [r for r in rows if not INSTRUCTION.match(r.text) and not board.FURNITURE.fullmatch(r.text)]
    return kept if len(kept) >= 3 or sum(len(r.text) for r in kept) > 120 else []


def persistent(rows):
    head = ' '.join(r.text for r in rows[:3])
    return len(rows) >= 15 or bool(PERSIST.search(head))


def extract_questions(path, cover=1, last=None):
    """Return (units, sections, issues). Units carry regions, context regions and their route keys."""
    with fitz.open(path) as doc:
        stream, specs = rows_of(doc, cover, last or len(doc))
        markers = []
        for i, row in enumerate(stream):
            rail = specs[row.page][0]
            if label := gcse.label_of(row, rail):
                markers.append((i, 'label', label))
            elif (sec := SECTION_HEAD.match(row.text)) and len(row.text) < 60:
                markers.append((i, 'section', sec[1].upper()))
        units, issues, stems = [], [], {}
        lead_text, lead_parent, choice_parents = '', None, {}
        sections = OrderedDict()
        section = 'A'
        section_tariff = {}
        group = None
        context_rows = []

        def note_rows(rows):
            nonlocal group
            for r in rows:
                if (m := OTHER.search(r.text)):
                    info = sections.setdefault(section, {'choose': None, 'by_heading': False})
                    info.update(choose=WORDS[m[1].lower()], by_heading=True, skip_first=True)
                elif (m := CHOOSE.search(r.text)):
                    info = sections.setdefault(section, {'choose': None, 'by_heading': False})
                    info['choose'] = WORDS[(m[1] or m[2]).lower()]
                    if m[1]:
                        info['by_heading'] = True
                h = GROUP_HEADING.match(r.text)
                h = h if h and ('bold' in r.font.lower() and len(r.text) < 90 or len(r.text) < 40) else None
                t = TOTAL_FOR.match(r.text)
                if h or t:
                    info = sections.setdefault(section, {'choose': None, 'by_heading': False})
                    info['headings'] = True
                    at = pos[id(r)]
                    if at - last_boundary[0] > 4:
                        info['groups'] = info.get('groups', 0) + 1
                        group = f"{section}{info['groups']}"
                    last_boundary[0] = at

        pos = {id(r): i for i, r in enumerate(stream)}
        last_boundary = [-99]
        first = markers[0][0] if markers else len(stream)
        lead = stream[:first]
        note_rows(lead)
        context_rows = substantial(lead)
        context_owner = [None, persistent(context_rows) if context_rows else False]  # first parent, persistent?
        for cursor, (start, kind, label) in enumerate(markers):
            end = markers[cursor+1][0] if cursor+1 < len(markers) else len(stream)
            raw = stream[start:end]
            if kind == 'section':
                section = label
                if (st := SECTION_TARIFF.search(raw[0].text)):
                    section_tariff[section] = int(st[1])
                sections.setdefault(section, {'choose': None, 'by_heading': False})
                group = None
                note_rows(raw)
                context_rows = substantial(raw[1:])
                context_owner = [None, persistent(context_rows) or group is not None]
                continue
            parent = label.partition('.')[0]
            rail = specs[raw[0].page][0]
            tariffs = [(i, m) for i, r in enumerate(raw) if (m := TARIFF.fullmatch(r.text))
                       and r.box.x1 > rail.x1 - 110]
            follows = markers[cursor+1][2] if cursor+1 < len(markers) else ''
            if (not tariffs and '.' not in label and section in section_tariff
                    and not str(follows).startswith(parent + '.')):
                # One tariff printed in the section heading ("Section C: Essay [30 marks]") for each essay.
                tariffs = [(len(raw) - 1, [None, str(section_tariff[section])])]
            if not tariffs and '.' not in label:
                if len(raw) > 1:
                    stems[parent] = raw
                continue
            if not tariffs:
                issues.append(f'{label}: no printed tariff')
                continue
            if len(tariffs) > 1:
                # Several tariffs inside one label: AQA sometimes prints (a)/(b) without sub-labels. Keep the sum.
                at = tariffs[-1][0]
                marks = sum(tariff_marks(m) for _, m in tariffs)
            else:
                at, marks = tariffs[0][0], tariff_marks(tariffs[0][1])
            nxt = stream[end] if end < len(stream) else None
            after, pending = board.post_tariff(raw[:at+1], raw[at+1:], nxt, rail)
            cut = next((i for i, r in enumerate(after) if GROUP_HEADING.match(r.text) or SECTION.match(r.text)
                        or r.text.strip() in ('EITHER', 'OR', 'Either', 'Or')
                        or re.match(r'(?i)extra space|Total for this|Do not answer|END OF', r.text)), len(after))
            after, pending = after[:cut], after[cut:] + pending
            content = raw[:at+1] + after
            text = ' '.join(r.text for r in content[1:] if not TARIFF.fullmatch(r.text))
            stem_rows = stems.get(parent, [])
            if context_rows and context_owner[0] is None:
                context_owner[0] = parent
            live = context_rows if (context_owner[1] or context_owner[0] == parent) else []
            if live and context_owner[0] != parent:
                # Persistent material named "Figure 1" / "Source A" only follows parts that cite it.
                head = ' '.join(r.text for r in live[:3])
                refs = {f'{a.lower()} {b}' for a, b in REF.findall(head)}
                own_text = (text + ' ' + ' '.join(r.text for r in stems.get(parent, []))).lower()
                if refs and not any(re.search(rf'\b{re.escape(ref)}s?\b', own_text) for ref in refs) \
                        and not re.search(r'\b(?:extracts?|sources?|items?|figures?|texts?)\b', own_text):
                    live = []
            stem_text = ' '.join(r.text for r in stem_rows) + ' ' + (lead_text if lead_parent == parent else '')
            context = list(live)
            if stem_rows:
                context += stem_rows
            removed = any(CREDIT.search(r.text) for r in content + context)
            own = gcse.segments(doc, stream, start, start+len(content), specs, exact_limit=not pending)
            ctx_regions = board.merge_regions(board.source_regions(doc, specs, context)) if context else []
            units.append({'label': label, 'parent': parent, 'text': text, 'marks': marks, 'section': section,
                          'group': group, 'page': raw[0].page+1, 'regions': own, 'context_regions': ctx_regions,
                          'removed': removed, 'part_choice': choice_parents.setdefault(parent, bool(PART_CHOICE.search(stem_text))), 'context_text': ' '.join(r.text for r in context)[:4000]})
            note_rows(pending)
            lead_text = ' '.join(r.text for r in pending)
            nxt_label = gcse.label_of(nxt, specs[nxt.page][0]) if nxt is not None else None
            lead_parent = nxt_label.partition('.')[0] if nxt_label else None
            if lead_parent == parent:
                lead_text = ''
            if block := substantial(pending):
                context_rows = block
                context_owner = [None, persistent(block) or group is not None]
        # Cover rubric per section ("Section A: Answer all questions in Area of study 1 and all questions in two
        # other Areas of study") when the section page itself does not repeat it.
        cover_text = ' '.join(doc[0].get_text().split()) if cover else ''
        for sec, rule in re.findall(r'Section ([A-E]):\s*(Answer[^•]*)', cover_text):
            info = sections.get(sec)
            if info is None or info.get('choose'):
                continue
            if (m := OTHER.search(rule)):
                info.update(choose=WORDS[m[1].lower()], by_heading=True, skip_first=True)
            elif (m := CHOOSE.search(rule)):
                info['choose'] = WORDS[(m[1] or m[2]).lower()]
        return units, sections, issues


def _count(units, groups, choose):
    marks = {u['label']: u['marks'] for u in units}
    optional = {l for g in groups for o in g for l in o}
    counted = sum(m for l, m in marks.items() if l not in optional)
    for g, k in zip(groups, choose):
        counted += sum(sorted((sum(marks.get(l, 0) for l in o) for o in g), reverse=True)[:k])
    return counted


def _chunks(parents, n):
    size = len(parents) // n
    return [sum(parents[i*size:(i+1)*size], []) for i in range(n)]


def choice_groups(units, sections, total=None):
    """Optional routes as (groups, choose, counted marks) of unit-label lists.

    Options are the context/essay groups the paper prints, else whole numbered questions. When those do
    not reconcile with the printed total, equal consecutive runs of questions are tried (unheaded essay
    pairs such as AQA Economics 15 + 25 mark essays)."""
    plan = []
    for sec, info in sections.items():
        k = info.get('choose')
        if not k:
            continue
        members = [u for u in units if u['section'] == sec]
        keyed = OrderedDict()
        for u in members:
            key = (u['group'] or '(first)') if info.get('headings') else u['parent']
            keyed.setdefault(key, []).append(u['label'])
        by_parent = OrderedDict()
        for u in members:
            by_parent.setdefault(u['parent'], []).append(u['label'])
        parents = list(by_parent.values())
        options = [list(keyed.values())[1:] if info.get('skip_first') else list(keyed.values())]
        options += [_chunks(parents, n) for n in range(2, len(parents)+1) if len(parents) % n == 0 and n > k]
        options = [o for o in options if len(o) > k]
        if options:
            plan.append((options, k))
    parts = OrderedDict()
    for u in units:
        if u.get('part_choice') and '.' in u['label']:
            parts.setdefault(u['parent'], []).append([u['label']])
    for options in parts.values():
        if len(options) > 1:
            plan.append(([options], 1))
    import itertools
    best = None
    for combo in itertools.product(*[opts for opts, _ in plan]) if plan else [()]:
        groups, choose = list(combo), [k for _, k in plan]
        counted = _count(units, groups, choose)
        if best is None:
            best = (groups, choose, counted)
        if total is not None and counted == total:
            return groups, choose, counted
    marks = {u['marks'] for u in units}
    if total and (best is None or best[2] != total) and len(marks) == 1 and len(units) > 1:
        m = marks.pop()
        k = total // m
        if k * m == total and k < len(units):
            return [[[u['label']] for u in units]], [k], total
    return best if best else ([], [], _count(units, [], []))


LEFT_LABEL = re.compile(r'^\s*(?:Q(?:uestion)?\s*)?(\d)\s*(\d)\s*(?:\.\s*(\d{1,2}))?(?=\s|$|[A-Z])')


def left_lines(page):
    """Left-margin text lines, joining fragments printed on one baseline ("0" + "1 . 1")."""
    spans = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                if span['text'].strip() and span['bbox'][0] < 175 and 40 < span['bbox'][1] < page.rect.height - 40:
                    spans.append(span)
    spans.sort(key=lambda s: s['bbox'][1])
    # Cluster spans on one baseline (a label can sit 2pt below its prompt), then read each left to right.
    clusters = []
    for span in spans:
        if clusters and abs(clusters[-1][0]['bbox'][1] - span['bbox'][1]) < 3:
            clusters[-1].append(span)
        else:
            clusters.append([span])
    spans = [s for c in clusters for s in sorted(c, key=lambda s: s['bbox'][0])]
    rows = []
    for span in spans:
        gap = span['bbox'][0] - rows[-1]['x1'] + 2 if rows else -1
        # a part digit boxed apart from its question number ("11" ... "1  Students must ...")
        boxed = rows and re.fullmatch(r'\s*\d{2}\s*', rows[-1]['text']) and re.match(r'\s*\d{1,2}\s', span['text'] + ' ')
        if rows and abs(rows[-1]['y'] - span['bbox'][1]) < 3 and 0 <= gap < (75 if boxed else 42):
            rows[-1]['text'] += ' ' + span['text']
            rows[-1]['x1'] = span['bbox'][2]
        else:
            rows.append({'x': span['bbox'][0], 'x1': span['bbox'][2], 'y': span['bbox'][1], 'text': span['text'],
                         'bold': 'bold' in span['font'].lower() or bool(span['flags'] & 16)})
    return rows


# "01  2", "07  10", "02 4 One from" (not "0  2  .  1", which LEFT_LABEL reads)
ACC_LABEL = re.compile(r'^\s*(?:(\d{1,2})\s{2,}|(\d{2})\s)(\d{1,2})(?:\s{2,}(?!\.)|\s(?=[A-Z•‘\'"(])|\s*$)')


QU_PART = re.compile(r'^\s*(\d{2})\s+(\d{2})\.(\d{1,2})(?=\s|$)')


def label_hits(doc, cover):
    hits = []
    for page in list(doc)[cover:]:
        for r in left_lines(page):
            if r['x'] > 130:
                continue
            bulleted = re.match(r'^[•\s]+(?=\d)', r['text'])
            if bulleted:
                r = {**r, 'text': r['text'][bulleted.end():], 'bold': True}
            if (m := QU_PART.match(r['text'])) and m[1] == m[2]:   # "Qu 11 | Part 11.1" columns
                label = f'{m[2]}.{int(m[3])}'
            elif m := ACC_LABEL.match(r['text']):
                label = f'{int(m[1] or m[2]):02}.{int(m[3])}'
            elif m := LEFT_LABEL.match(r['text']):
                label = f"{int(m[1] + m[2]):02}" + (f'.{int(m[3])}' if m[3] else '')
            elif r['bold'] and re.fullmatch(r'\s*\d{2}\s*', r['text']):
                label = f"{int(r['text']):02}"
            else:
                continue
            hits.append(((page.number, r['y']), label, r['bold']))
    return hits


def tokens_of(text):
    return re.findall(r'[a-z0-9]+', text.lower().replace('’', "'"))


def text_index(doc, cover):
    stream = []
    for page in list(doc)[cover:]:
        for w in page.get_text('words', sort=True):
            if 40 < w[1] < page.rect.height - 40:
                for t in tokens_of(w[4]):
                    stream.append((t, (page.number, w[1])))
    return stream


def find_text(stream, words, after):
    """First position after `after` where the unit's opening words appear."""
    for n in (8, 6, 4):
        if len(words) < n:
            continue
        probe = words[:n]
        for i in range(len(stream) - n + 1):
            if stream[i][1] <= after:
                continue
            if stream[i][0] == probe[0] and [t for t, _ in stream[i:i+n]] == probe:
                return stream[i][1]
    return None


def scheme_markers(doc, units, cover=1):
    """Locate each unit's scheme start, in paper order: its printed label, or its reprinted wording."""
    hits = label_hits(doc, cover)
    stream = text_index(doc, cover)
    found, missing, cursor = [], [], (cover - 1, 0)
    for u in units:
        label = u['label']
        bold = [h[0] for h in hits if h[1] == label and h[0] > cursor and h[2]]
        plain = [h[0] for h in hits if h[1] == label and h[0] > cursor]
        if not bold and not plain and '.' not in label:
            # a whole question whose scheme is printed in parts ("07.1", "07.2")
            plain = [h[0] for h in hits if h[1].startswith(label + '.') and h[0] > cursor][:1]
        words = [t for t in tokens_of(u['text']) if not re.fullmatch(r'\d{1,2}', t)][:10]
        text = find_text(stream, words, cursor)
        options = [p for p in (bold[0] if bold else None, text, plain[0] if plain else None) if p]
        if not options:
            missing.append(label)
            continue
        at = bold[0] if bold and (not text or bold[0] <= text or bold[0][0] <= text[0]) else (text or plain[0])
        if text and at == text:
            # include a label printed on the same line or just above the reprinted wording
            near = [h[0] for h in hits if h[1] == label and h[0][0] == text[0] and 0 <= text[1] - h[0][1] < 30]
            at = near[0] if near else (text[0], text[1] - 4)
        found.append((at[0], at[1], label))
        cursor = at
    return found, missing


def answer_keys(doc):
    """Multiple-choice key lists ("KEY LIST" / "Question Key" tables): {question number: letter}."""
    keys = {}
    for page in doc:
        text = page.get_text()
        if not re.search(r'KEY LIST|Keys?\b|Answer key|Multiple[- ]choice', text, re.I):
            continue
        for number, letter in re.findall(r'(?m)^\s*(\d{1,2})\s*\n\s*([A-D])\s*$', text):
            keys.setdefault(int(number), letter)
    return keys


GUIDANCE = re.compile(r'^(?:Levels? of response marking instructions|Level of response mark schemes)', re.I)
QUESTION_HEADING = re.compile(r'^\s*Question\s+(\d{1,2})\s*$')


def question_headings(doc, markers, cover):
    """Start a question's first part at its "Question 04" heading (with the instructions printed under it)."""
    heads = []
    for page in list(doc)[cover:]:
        for r in left_lines(page):
            if (m := QUESTION_HEADING.match(r['text'])) and r['bold']:
                heads.append(((page.number, r['y']), f'{int(m[1]):02}'))
    out = []
    for index, (page, y, label) in enumerate(markers):
        parent = label.partition('.')[0]
        before = (markers[index-1][0], markers[index-1][1]) if index else (-1, 0)
        first_of_parent = not index or markers[index-1][2].partition('.')[0] != parent
        head = [h for h, n in heads if n == parent and before < h < (page, y)]
        if first_of_parent and head:
            page, y = head[-1][0], head[-1][1] + 1
        out.append((page, y, label))
    return out


def cell_tops(doc, rules, markers):
    """(page, y, label, top): top is the rule opening the label's table row.

    A label set in the middle of a tall cell starts at the row's rule, not at the label, so the end
    of the part before it does not take the first lines of this part. A table header row ("Qu | Part |
    Marking guidance") directly above is kept with the part it introduces."""
    out = []
    for index, (page, y, label) in enumerate(markers):
        floor = markers[index-1][1] if index and markers[index-1][0] == page else 0
        lines = left_lines(doc[page])
        at = min((r['x'] for r in lines if abs(r['y'] - y) < 3), default=100)
        # rules that cross the label's column (a rule starting right of it splits only the other columns)
        above = [r[0] for r in rules[page] if floor + 2 < r[0] < y - .5 and r[1] <= at + 2]
        nearest = max((r[0] for r in rules[page] if y - 14 < r[0] < y), default=None)
        top = y - 3
        if above:
            c = max(above)
            left = [r for r in lines if c + 1 < r['y'] < y - 2 and r['x'] < at + 20]
            if not left:
                top = c - .75
                header = [r for r in lines if c - 44 < r['y'] < c and r['x'] < at + 20]
                higher = [r for r in above if c - 46 < r < c - 4]
                if header and higher and all(re.match(r'^(?:Qu(?:estion)?|Q)\b', h['text']) for h in header):
                    top = max(higher) - .75
            elif nearest is not None:
                top = nearest - .75
        elif nearest is not None:
            top = nearest - .75
        out.append((page, y, label, top))
    return out


def extract_schemes(path, units, cover=1):
    with fitz.open(path) as doc:
        keys = answer_keys(doc)
        schemes = {}
        keyed = [u for u in units if u['marks'] == 1 and '.' not in u['label'] and int(u['label']) in keys]
        if len(keyed) >= 5:
            for u in keyed:
                schemes[u['label']] = {'key': keys[int(u['label'])]}
        expected = [u['label'] for u in units if u['label'] not in schemes]
        markers, missing = scheme_markers(doc, [u for u in units if u['label'] in expected], cover)
        if missing and (not markers or missing[0] == expected[0] and markers[0][2] != expected[0]
                        or len(missing) > max(1, len(expected) // 4)):
            raise ValueError(f'scheme labels missing: {missing}')
        rules = {p.number: horizontal_rules(p) for p in doc}
        markers = cell_tops(doc, rules, question_headings(doc, markers, cover))
        for index, (page, y, label, top) in enumerate(markers):
            stop_page, stop_y, stop_top = (markers[index+1][0], markers[index+1][1], markers[index+1][3]) \
                if index+1 < len(markers) else (len(doc)-1, doc[-1].rect.height-50, None)
            for number in range(page+1, stop_page+1):
                # general level-of-response guidance pages belong to no single part
                first = next((r for r in board.lines(doc[number]) if 45 < r.box.y0 < doc[number].rect.height-48
                              and not re.match(r'^(?:Copyright|MARK SCHEME)', r.text)), None)
                if first is not None and GUIDANCE.match(first.text):
                    stop_page, stop_y, stop_top = number - 1, doc[number-1].rect.height - 50, None
                    break
            regions = []
            for number in range(page, stop_page+1):
                p = doc[number]
                rows = [r for r in board.lines(p) if 45 < r.box.y0 < p.rect.height-48
                        and not re.match(r'^(?:Copyright|MARK SCHEME|Qu(?:estion)?\s+(?:Part|Answers?|Marking guidance)\b)', r.text)]
                start = top if number == page else 50
                end = (stop_top if stop_top is not None else stop_y - 3) if number == stop_page else p.rect.height - 50
                body = [r for r in rows if start-1 <= r.box.y0 < end]
                if not body:
                    continue
                low = min(end, max(r.box.y1 for r in body) + 4)
                if number != page:
                    start = max(start, min(r.box.y0 for r in body) - 4)
                if low > start + 6:   # not a sliver of the next part's top rule
                    regions.append(board.source_region(doc, number, fitz.Rect(36, start, p.rect.width-32, low)))
            if not regions:
                raise ValueError(f'{label}: empty scheme')
            schemes[label] = regions
        shared = {}
        last = None
        for label in expected:
            if label in schemes and label not in missing:
                last = label
            elif label in missing:
                if last is None:
                    raise ValueError(f'scheme labels missing: {missing}')
                schemes[label] = schemes[last]
                shared[label] = last
        schemes['__shared__'] = shared
        return schemes

#!/usr/bin/env python3
"""Build source-rendered Pearson International GCSE History (4HI1) packs.

Layout (every public booklet, June 2019 to November 2025): each option is one 30-mark
question headed by its number and title ("3 Germany: development of dictatorship, 1918–45",
"A2 Russia and the Soviet Union, 1905–24", "B4 China: ..."), split into scored parts:
  * Paper 1 depth studies and Paper 2 breadth studies: (a) 6, (b) 8, then EITHER (c)(i) OR (c)(ii) 16;
  * Paper 2 historical investigations: (a) 6, (b) 8 (Sources A and B printed in the part), (c) 16
    (Extract C printed in the part; it also uses Sources A and B).
One scored unit per part, cropped from the part label to its tariff (source pixels). Context:
Paper 1 (a) shows the extract printed before it; investigation (c) shows Sources A and B.

Tags are rule-based, not a model: the option comes from the printed heading; the key topic is
the one whose dates overlap the dates the part names and whose specification wording shares
the most words with it (the "You may use" bullets weigh most). (c) essays that span several
key topics keep the others as crossover points.

Mark schemes: the part's own indicative content plus the paper's generic level descriptors for
that part ("Section B: Question (c)"), both cut from the published scheme.

Choices: Paper 1 is TWO options (ONE in the adapted 2021-22 "B" booklets); Paper 2 is one
investigation and one breadth study. Each option with a (c) choice is listed twice in its choice
group, once per (c) essay, so a sitting is (a), (b) and one (c) of each chosen option.

    python3 tools/igcsehist/build.py --sources DIR [--only PAPER_ID ...]
"""
import argparse
import concurrent.futures
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcsemaths'))
from render import SourceRenderer  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SLUG, SID, CODE = 'edxighist', 'EDX_IGCSE_HIST_4HI1', '4HI1'
LEVEL = 'International GCSE'
SIGNATURE = b'igcsehist-build-v1'
FURNITURE = re.compile(r'DO NOT WRITE|^\*P\d|^P\d{5}R?A|Turn over|^\d{1,3}$|^BLANK PAGE$|^\.{6,}|^[. ]{12,}$|©|^PMT$')
TARIFF = re.compile(r'^\(?(\d{1,2})\)$')
STOP = set('the a an of in and to was were for on by with how far did do you agree explain your answer what why which '
           'its their his her this that from as at be is are main most reason reasons two ways way effects effect causes '
           'cause years year significant significance important use may following must also information own describe '
           'features feature about give impression author extract source sources study question answer change changes '
           'more less than between before after during period c into had has it not or but'.split())


def norm(text):
    return re.sub(r'\s+', ' ', text).strip()


class Doc:
    """Content rows of every page, in reading order, with crop-box geometry."""

    def __init__(self, path):
        self.rows, self.sizes = [], []
        with pdfplumber.open(path) as doc:
            for pi, p in enumerate(doc.pages):
                x0, y0 = p.cropbox[0], p.cropbox[1]
                w, h = p.cropbox[2] - x0, p.cropbox[3] - y0
                self.sizes.append((w, h))
                words = sorted((w for w in p.extract_words(keep_blank_chars=False) if w.get('upright', True)),
                               key=lambda w: (round(w['top']), w['x0']))
                groups = []
                for wd in words:
                    if groups and abs(wd['top'] - groups[-1][0]['top']) <= 2.5:
                        groups[-1].append(wd)
                    else:
                        groups.append([wd])
                for ws in groups:
                    ws.sort(key=lambda w: w['x0'])
                    top = min(w['top'] for w in ws) - y0
                    text = ' '.join(w['text'] for w in ws)
                    if top > h - 45 or top < 20 or FURNITURE.search(text):
                        continue
                    self.rows.append({'page': pi, 'top': top, 'bottom': max(w['bottom'] for w in ws) - y0,
                                      'x0': ws[0]['x0'] - x0, 'x1': ws[-1]['x1'] - x0, 'text': text})
        self.rows.sort(key=lambda r: (r['page'], r['top']))

    def regions(self, i, j, pad_top=5, pad_bottom=6):
        """Regions covering rows i..j inclusive, one per page."""
        out = []
        for pi in sorted({r['page'] for r in self.rows[i:j + 1]}):
            rows = [r for r in self.rows[i:j + 1] if r['page'] == pi]
            w, h = self.sizes[pi]
            top = max(0, rows[0]['top'] - pad_top)
            bottom = min(h, max(r['bottom'] for r in rows) + pad_bottom)
            out.append({'page': pi + 1, 'bbox': [0.035, round(top / h, 6), 0.965, round(bottom / h, 6)]})
        return out

    def text(self, i, j):
        return norm(' '.join(r['text'] for r in self.rows[i:j + 1]))


def load_spec():
    spec = json.loads((ROOT / 'data/specs' / f'{SID}.json').read_text())
    options = {}
    for s in spec['sections']:
        for t in s['topics']:
            options[t['code']] = {'title': t['title'], 'points': t['points']}
    return spec, options


def years(text):
    """Year spans named in the text: "1929–33" -> (1929, 1933), "in 1859" -> (1859, 1859)."""
    out = []
    for m in re.finditer(r'\bc?(1[789]\d\d|20[01]\d)(?:\s*[–-]\s*c?(\d{2,4}))?', text):
        a = int(m.group(1))
        b = m.group(2)
        if b:
            b = int(b) if len(b) == 4 else int(str(a)[:4 - len(b)] + b)
            if b < a:
                b = a
        else:
            b = a
        out.append((a, b))
    return out


def words(text):
    return {w for w in re.findall(r"[a-z][a-z'’]+", text.lower()) if w not in STOP and len(w) > 2}


def tag(option, text, bullets, kind):
    """(primary point ids, crossover point ids, basis) for a part's wording."""
    pts = option['points']
    spans = years(text)
    qw, bw = words(text), words(bullets)
    scored = []
    for p in pts:
        tspan = years(p['title']) or years(p['official_reference']['statement'][:0])
        pw = words(p['title'] + ' ' + p['official_reference']['statement'])
        tw = words(p['title'])
        overlap = len(qw & pw) + 2 * len(bw & pw) + 3 * len(qw & tw)
        date = 0
        if spans and tspan:
            lo, hi = min(a for a, b in tspan), max(b for a, b in tspan)
            date = sum(1 for a, b in spans if a <= hi and b >= lo)
        scored.append((overlap + 3 * date, date, p))
    scored.sort(key=lambda s: -s[0])
    best = scored[0]
    primary = [best[2]['id']]
    crossover = []
    if kind == 'c':
        if best[1]:  # dated essays: the other key topics the dates cover, best wording first
            crossover = [s[2]['id'] for s in scored[1:] if s[1]][:2]
        else:
            crossover = [s[2]['id'] for s in scored[1:] if s[0] >= max(3, best[0] * 0.6)][:2]
    basis = f'option heading; key topic by {"dates and " if best[1] else ""}wording overlap (score {best[0]})'
    return primary, crossover, basis


def option_headings(doc, codes, titles):
    """Row index of each option's heading, in order (skipping the contents page)."""
    found = []
    for i, r in enumerate(doc.rows):
        m = re.match(r'^(?:Question\s+)?([AB]?\d)\s*:?\s+(\S.*)$', r['text'])
        if not m or m.group(1) not in codes or r['x0'] > 120:
            continue
        key = re.sub(r'[^a-z]', '', titles[m.group(1)].lower())[:12]
        if not re.sub(r'[^a-z]', '', m.group(2).lower()).startswith(key):
            continue
        # the contents page lists every option on one page with no parts after it
        nxt = doc.rows[i + 1:i + 40]
        if any(re.match(r'^\(a\)', x['text']) for x in nxt[:3]) or any('Study Extract' in x['text'] for x in nxt[:3]):
            found.append((m.group(1), i))
    seen, out = set(), []
    for code, i in found:
        if code not in seen:
            seen.add(code)
            out.append((code, i))
    return out


def part_rows(doc, start, end):
    """[(label, label_row, tariff_row, marks)] for the parts between two headings."""
    labels = []
    for i in range(start, end):
        t = re.sub(r'\(\s*([a-c]|i{1,2})\s*\)', r'(\1)', doc.rows[i]['text'])
        if doc.rows[i]['x0'] > 140 or re.search(r'OR \(c\)', t):
            continue
        m = re.match(r'^(?:EITHER\s+|OR\s+)?\((a|b|c)\)\s*(?:\((i{1,2})\))?', t) or re.match(r'^(?:OR\s+)?\((ii)\)', t)
        if not m:
            continue
        if m.re.pattern.endswith(r'\((ii)\)'):
            labels.append(('(c)(ii)', i))
        else:
            labels.append((f'({m.group(1)})' + (f'({m.group(2)})' if m.group(2) else ''), i))
    dedup = []
    for label, i in labels:  # "(b) Study Sources A and B ..." then "(b) How far does Source A ..."
        if not dedup or dedup[-1][0] != label:
            dedup.append((label, i))
    labels = dedup
    out = []
    for k, (label, i) in enumerate(labels):
        stop = labels[k + 1][1] if k + 1 < len(labels) else end
        tariff = next((j for j in range(i, stop) if TARIFF.match(doc.rows[j]['text']) and doc.rows[j]['x0'] > 350), None)
        if tariff is None and label == '(c)(i)' and k + 1 < len(labels) and labels[k + 1][0] == '(c)(ii)':
            # one (16) printed for both essays: (c)(i) ends before the OR
            j = stop - 1
            while j > i and re.match(r'^(OR|EITHER)$', doc.rows[j]['text']):
                j -= 1
            out.append((label, i, j, 16))
            continue
        if tariff is None:
            raise ValueError(f'no tariff for {label} at row {i}')
        out.append((label, i, tariff, int(TARIFF.match(doc.rows[tariff]['text']).group(1))))
    return out


def scheme_blocks(ms):
    """Specific blocks {(option, label): (i, j)} and generic blocks {(section, letter): (i, j)}."""
    rows = ms.rows
    heads = []  # (index, option, label)
    current = None
    for i, r in enumerate(rows):
        t = r['text']
        h = re.match(r'^([AB]\d|\d)\s*:\s+[A-Z]', t)
        if h and r['x0'] < 160:
            current = h.group(1)
        if r['x0'] > 160:
            continue
        m = re.match(r'^(?:Question\s+(?:number\s+)?)?([AB]?[\dX])\s*\(\s*([abc])\s*\)\s*(?:\(\s*([iI]{1,2})\s*\))?(?=\s|$)', t)
        bare = re.match(r'^\(\s*c\s*\)\s*\(\s*([iI]{1,2})\s*\)(?=\s|$)', t)
        if m:
            opt = m.group(1)
            if 'X' in opt:
                opt = current
            current = opt
            label = f'({m.group(2)})' + (f'({m.group(3).lower()})' if m.group(3) else '')
            if label == '(c)(i)' and heads and heads[-1][1:] == (opt, '(c)(i)'):
                label = '(c)(ii)'  # November 2020 1R prints "4 (c) (i)" over both essays
            heads.append((i, opt, label))
        elif bare and current and heads:
            heads.append((i, current, f'(c)({bare.group(1).lower()})'))
    generic = []
    for i, r in enumerate(rows):
        m = re.match(r'^(?:SECTION|Section)?\s*([AB])?\s*:?\s*Question\s*\(([abc])\)', r['text'])
        if m and (not heads or i < heads[0][0]):
            generic.append((i, m.group(1) or '', m.group(2)))
    first = heads[0][0] if heads else len(rows)
    gblocks = {}
    for k, (i, sec, letter) in enumerate(generic):
        j = (generic[k + 1][0] if k + 1 < len(generic) else first) - 1
        while j > i and re.match(r'^(Generic|Question\b|[AB]\d\s*:|\d\s+[A-Z])', rows[j]['text']) and not re.match(r'^Question\s*\(', rows[j]['text']):
            j -= 1
        # end before a "Question  Mark scheme" header or option heading that follows the generic section
        for x in range(i + 1, j + 1):
            if re.match(r'^Question\s*(Mark scheme)?$', rows[x]['text']) or re.match(r'^[AB]\d\s*:\s', rows[x]['text']):
                j = x - 1
                break
        while j > i and re.match(r'^(SECTION|Section) [AB]\b|^Generic', rows[j]['text']):
            j -= 1  # the next section's heading ("SECTION A: Historical Investigation")
        gblocks[(sec, letter)] = (i, j)
    sblocks = {}
    for k, (i, opt, label) in enumerate(heads):
        start = i - 1 if i > 0 and re.match(r'^Question\b', rows[i - 1]['text']) and not re.match(r'^Question\s*\(', rows[i - 1]['text']) else i
        nxt = heads[k + 1][0] if k + 1 < len(heads) else len(rows)
        j = nxt - 1
        while j > i and (re.match(r'^Question\b', rows[j]['text']) or re.match(r'^[AB]?\d\s*:\s', rows[j]['text'])
                         or re.match(r'^(Section|SECTION) [AB]\b', rows[j]['text'])):
            j -= 1
        for x in range(i + 1, j + 1):  # an option heading between blocks ("A2: Russia ...") ends the block
            if re.match(r'^[AB]\d\s*:\s', rows[x]['text']) or re.match(r'^Question\s*(Mark scheme)?$', rows[x]['text']):
                j = x - 1
                break
        sblocks.setdefault((opt, label), (start, j))
    return sblocks, gblocks


def add_full_question_context(parts):
    """Reuse the source crops for the complete option in printed order."""
    first = parts[0]
    markup = [f"<p>{html.escape(first['route_title'])}</p>"]
    # The Paper 1 extract precedes (a). Investigation (b) already contains
    # Sources A and B in its question crop, so the (c) prerequisite is not repeated.
    stem = first['context'].get('shared_stem_html', '')
    if stem:
        markup.append(stem.removeprefix('<p>Source material for this part:</p>'))
    for part in parts:
        label = part['part_label']
        if label == '(c)(i)':
            markup.append('<p>Answer either part (c)(i) or part (c)(ii).</p>')
        image = html.escape(part['content']['question_image_url'], quote=True)
        markup.append(f'<figure><img data-math-image="{image}" alt="Question part {html.escape(label)}" /></figure>')
    full_question = ''.join(markup)
    for part in parts:
        part['context']['full_question_html'] = full_question


def build_paper(info, sources, spec_version, options, reviewed_tags):
    pid = info['paper_id']
    qp, ms_path = sources / f'{pid}__question_paper.pdf', sources / f'{pid}__mark_scheme.pdf'
    qsha, msha = hashlib.sha256(qp.read_bytes()).hexdigest(), hashlib.sha256(ms_path.read_bytes()).hexdigest()
    if qsha != info['documents']['question_paper']['sha256'] or msha != info['documents']['mark_scheme']['sha256']:
        raise ValueError('source revision mismatch')
    doc, ms = Doc(qp), Doc(ms_path)
    number = info['assessment_paper']
    codes = {f'D{n}'[1:]: f'D{n}' for n in range(1, 9)} if number == '1' else \
        {c: c for c in [f'A{n}' for n in range(1, 6)] + [f'B{n}' for n in range(1, 9)]}
    titles = {k: options[v]['title'].split(' ', 1)[1] for k, v in codes.items()}
    heads = option_headings(doc, set(codes), titles)
    if not heads:
        raise ValueError('no option headings')
    full = doc.text(0, len(doc.rows) - 1)
    answer_one = bool(re.search(r'Answer ONE complete question', full))
    sblocks, gblocks = scheme_blocks(ms)
    renderer, srender = SourceRenderer(qp), SourceRenderer(ms_path)
    root = ROOT / 'assets' / SLUG / pid
    rel = lambda p: p.relative_to(ROOT).as_posix()
    records, groups, excluded = [], {}, []
    for k, (printed, hi) in enumerate(heads):
        end = heads[k + 1][1] if k + 1 < len(heads) else len(doc.rows)
        end = next((j for j in range(hi + 1, end) if re.search(r'Total for Question', doc.rows[j]['text'])), end)
        code = codes[printed]
        option = options[code]
        parts = part_rows(doc, hi + 1, end)
        labels = [p[0] for p in parts]
        expect = ['(a)', '(b)', '(c)'] if code[0] == 'A' else ['(a)', '(b)', '(c)(i)', '(c)(ii)']
        if labels != expect:
            raise ValueError(f'{printed}: parts {labels}')
        if sum(p[3] for p in parts) - (16 if code[0] != 'A' else 0) != 30:
            raise ValueError(f'{printed}: tariffs {[p[3] for p in parts]}')
        qnum = printed if code[0] in 'AB' else printed
        qkey = f'Q{qnum.zfill(2)}' if qnum.isdigit() else f'Q{qnum}'
        section = ('Paper 1: Depth Studies' if code[0] == 'D' else
                   'Section A: Historical Investigation' if code[0] == 'A' else 'Section B: Breadth Studies in Change')
        stem_ctx = None
        if code[0] == 'D':  # the extract printed before (a)
            s0 = hi + 1
            if parts[0][1] - 1 >= s0:
                stem_ctx = ('Extract', doc.regions(s0, parts[0][1] - 1), 'The extract printed before part (a)')
        sources_ctx = None
        if code[0] == 'A':
            b = parts[1]
            sa = next((j for j in range(b[1], b[2]) if re.match(r'^Source A\b', doc.rows[j]['text'])), None)
            qline = None
            if sa is not None:
                sb = next((j for j in range(sa, b[2]) if re.match(r'^Source B\b', doc.rows[j]['text'])), None)
                if sb is not None:
                    qline = next((j for j in range(sb + 1, b[2]) if re.match(r'^(How |What |Why |Explain )', doc.rows[j]['text'])), None)
            if sa is not None and qline:
                sources_ctx = ('Sources_A_B', doc.regions(sa, qline - 1), 'Sources A and B (printed with part (b))')
        missing = [label for label, *_ in parts if not (sblocks.get((printed, label)) or (label == '(c)' and sblocks.get((printed, '(c)'))))]
        if missing:  # the published scheme stops early (June 2023 1R ends after 8(a))
            excluded.append({'question_number': printed, 'reason': f'published mark scheme has no {", ".join(missing)}'})
            continue
        unit_ids = []
        for u, (label, li, ti, marks) in enumerate(parts, 1):
            uid = f'{pid}_{qkey}_U{u:02}'
            regions = doc.regions(li, ti, pad_bottom=4)
            # wording used for tagging: for investigation (b)/(c) only the question sentence, not the sources
            if code[0] == 'A' and label in ('(b)', '(c)'):
                anchor = max([j for j in range(li, ti) if re.match(r'^(Source B|Extract C)\b', doc.rows[j]['text'])] or [li])
                q0 = next((j for j in range(anchor + 1, ti) if re.match(r'^(How |What |Why |Extract C suggests)', doc.rows[j]['text'])), li)
                wording = doc.text(q0, ti - 1)
            else:
                wording = doc.text(li, ti - 1)
            bullets = ' '.join(re.findall(r'•\s*([^•]+?)(?=•|You must|$)', wording))
            wording_q = re.split(r'You may use', wording)[0]
            primary, crossover, basis = tag(option, wording_q + ' ' + bullets, bullets, label[1])
            # Investigation (c) has a generic instruction. The historical claim
            # being assessed is in Extract C and is reviewed against the spec.
            key = f'{printed}{label}'
            if key in reviewed_tags:
                assessed = reviewed_tags[key]
                if not assessed or len(set(assessed)) != len(assessed) or not set(assessed) <= {p['id'] for p in option['points']}:
                    raise ValueError(f'{key}: invalid source-reviewed tags')
                primary, crossover = assessed[:1], assessed[1:]
                basis = ('Extract C and question checked against the Pearson specification' if label == '(c)' else
                         'Official question and source checked against the Pearson specification')
            image = root / f'{qkey}_U{u:02}.webp'
            renderer.render(regions, image)
            letter = label[1]
            sec = '' if number == '1' else code[0]
            g = gblocks.get((sec, letter)) or gblocks.get(('', letter))
            s = sblocks.get((printed, label)) or (sblocks.get((printed, '(c)')) if label == '(c)' else None)
            if not s:
                raise ValueError(f'{printed}{label}: no mark scheme block')
            scheme_regions = ms.regions(*s)
            if g:
                scheme_regions = scheme_regions + ms.regions(*g)
            scheme_image = root / f'{qkey}_U{u:02}_scheme.webp'
            srender.render(scheme_regions, scheme_image)
            context = {}
            ctx = stem_ctx if (code[0] == 'D' and label == '(a)') else sources_ctx if (code[0] == 'A' and label == '(c)') else None
            if ctx:
                cimg = root / f'{qkey}_{ctx[0]}.webp'
                if not cimg.exists() or True:
                    renderer.render(ctx[1], cimg)
                context['shared_stem_html'] = (f'<p>Source material for this part:</p><figure><figcaption>{html.escape(ctx[2])}</figcaption>'
                                               f'<img data-math-image="{rel(cimg)}" alt="{html.escape(ctx[2])}" /></figure>')
            preview = re.sub(r'\(\d+\)$', '', wording).strip()
            preview = re.sub(r'^\((a|b|c)\)\s*(\((i{1,2})\)\s*)?|^\((ii)\)\s*', '', preview)
            preview = re.sub(r'You may use.*', '', preview).strip()[:240]
            rec = {
                'question_id': uid, 'parent_question_id': f'{pid}_{qkey}',
                'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid, 'subject_id': SID,
                'board': 'Edexcel', 'level': LEVEL, 'subject': 'History', 'tier': None,
                'spec_code': CODE, 'qualification_code': CODE, 'is_as': False, 'is_official_sample': False,
                'subject_category': 'Humanities (Essay)',
                'year': info['year'], 'series': info['series'], 'component': info['component'],
                'question_number': qnum, 'part_label': label, 'marks': marks,
                'estimated_minutes': max(1, round(marks * 1.5)),
                'difficulty': 'easy' if marks <= 6 else 'medium' if marks <= 8 else 'hard',
                'section': section, 'route_title': option['title'],
                'primary_spec_points': primary, 'crossover_spec_points': [c for c in crossover if c not in primary],
                'preview_text': preview, 'include_in_custom_pool': True, 'extended_response': marks >= 16,
                'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '',
                            'mark_scheme_image_url': rel(scheme_image)},
                'scheme_scope': 'part', 'scheme_question_number': f'{printed}{label}', 'context': context,
                'provenance': {'review_status': 'rule_tagged_lead_checked', 'reviewer_type': 'model',
                               'question_source_sha256': qsha, 'scheme_source_sha256': msha,
                               'original_question_source_sha256': qsha, 'original_scheme_source_sha256': msha,
                               'question_page_offset': 0, 'scheme_page_offset': 0,
                               'source_regions': regions, 'scheme_regions': scheme_regions,
                               'context_regions': {ctx[2]: ctx[1]} if ctx else {},
                               'original_parts': [label], 'original_tariff_indices': [0],
                               'difficulty_basis': f'{marks}-mark {"essay" if marks >= 16 else "levels-marked part"}',
                               'tag_basis': basis,
                               'context_basis': 'shared_stem' if ctx else 'independent',
                               'specification_version': spec_version, 'qualification_code': CODE,
                               'extraction_version': 'igcsehist-layout-v1'},
            }
            records.append(rec)
            unit_ids.append(uid)
        add_full_question_context(records[-len(unit_ids):])
        if code[0] == 'A':
            opts = [unit_ids]
        else:
            opts = [unit_ids[:3], unit_ids[:2] + [unit_ids[3]]]
        groups.setdefault('P1' if code[0] == 'D' else code[0], []).extend(opts)
    choose = {'P1': 1 if answer_one else 2, 'A': 1, 'B': 1}
    names = list(groups)
    if number == '2' and answer_one:
        raise ValueError('unexpected one-question Paper 2')
    total = 30 * sum(choose[n] for n in names)
    if number == '2' and re.search(r'Answer ONE question\.?\s*$', full[:3000]) and len(names) == 1:
        total = 30
    max_marks = total
    if max_marks != info['max_marks'] and not (answer_one or len(names) == 1):
        raise ValueError(f'total {max_marks} != {info["max_marks"]}')
    year, series = info['year'], info['series']
    runtime = {'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': SID, 'board': 'Edexcel',
               'level': LEVEL, 'subject': 'History', 'tier': None, 'spec_code': CODE, 'year': year, 'series': series,
               'paper_code': info['component'], 'title': f"{series} {year} · {info['component_title']}",
               'calculator': None, 'total_marks': max_marks,
               'duration_minutes': 45 * (max_marks // 30), 'qualification_code': CODE, 'is_as': False,
               'question_ids': [r['question_id'] for r in records], 'is_official_sample': False,
               'choice_groups': [groups[n] for n in names], 'choice_choose': [choose[n] for n in names],
               'choice_note': ('Answer ONE complete question: (a), (b) and one of (c)(i) or (c)(ii).' if answer_one else
                               'Answer TWO complete questions: (a), (b) and one of (c)(i) or (c)(ii) for each.' if number == '1' else
                               'Answer one question from Section A and one from Section B (in Section B, one of (c)(i) or (c)(ii)).'),
               'full_paper_pdf_url': info['documents']['question_paper']['url'],
               'full_mark_scheme_pdf_url': info['documents']['mark_scheme']['url'],
               'official_source_url': info['documents']['question_paper']['url'],
               'examiner_report_url': info['documents'].get('examiner_report', {}).get('url')}
    if excluded:
        runtime['excluded_questions'] = excluded
    if len(names) == 1 and number == '2':
        runtime['choice_note'] = 'Answer ONE question.'
    return {'pack_id': pid.lower(), 'papers': [runtime], 'questions': records}


def job(args):
    info, sources = args
    pid = info['paper_id']
    target = ROOT / 'data/packs' / SLUG / f'{pid}.json'
    try:
        spec, options = load_spec()
        reviews = json.loads((ROOT / 'data/imports' / SLUG / 'source-reviewed-tags.json').read_text())
        reviewed_tags = reviews.get(pid, {})
        signature = hashlib.sha256(SIGNATURE + Path(__file__).read_bytes() + json.dumps(info, sort_keys=True).encode()
                                   + json.dumps(spec, sort_keys=True).encode()
                                   + json.dumps(reviewed_tags, sort_keys=True).encode()).hexdigest()
        if target.exists() and json.loads(target.read_text()).get('build_signature') == signature:
            pack = json.loads(target.read_text())
            return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions']), 'resumed': True}
        pack = build_paper(info, sources, spec['specification_version'], options, reviewed_tags)
        pack['build_signature'] = signature
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + '\n')
        return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions']),
                'total_marks': pack['papers'][0]['total_marks']}
    except Exception as e:  # noqa: BLE001
        return {'paper_id': pid, 'status': 'needs_review', 'error': f'{type(e).__name__}: {e}'[:300]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--only', action='extend', nargs='+')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    papers = json.loads((ROOT / 'data/imports' / SLUG / 'papers.json').read_text())['papers']
    jobs = [(p, a.sources) for p in papers if not a.only or p['paper_id'] in a.only]
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
        for result in pool.map(job, jobs):
            status.append(result)
            if result['status'] != 'built':
                print(result, flush=True)
    (ROOT / 'data/imports' / SLUG / 'build-status.json').write_text(json.dumps(status, indent=1) + '\n')
    print(sum(s['status'] == 'built' for s in status), 'of', len(status), 'built;',
          sum(s.get('units', 0) for s in status), 'units')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Source-coordinate extraction of public OCR Cambridge Technical Level 3 papers
(Business Units 1-3, Sport Units 1 and 3). Adapted from tools/cs/extract.py.

Additions over the Computer Science layout:
- section headings ("Section A") are recorded on each unit;
- multiple-choice items: a "Put a tick" instruction makes the following question(s)
  multiple choice; their options (A-D, or "(a)"-"(d)" in Sport) are never parts;
- text printed between a tariff and the next question number (Unit 2 "Text 1", a
  Unit 1 Section C business scenario, a Sport stimulus) is kept as that question's
  preamble context (P<q>) instead of being dropped;
- rotated (landscape) pages are left out of the text stream and recorded;
- the page-header filter sits above OCR's first printed line (top 40pt, not 58pt).

The original Computer Science notes follow.

OCR prints the question number, part "(a)" and sub-part "(i)" at the left margin and the
tariff "[n]" at the right, usually fused onto the last dotted answer line ("....[2]").
Each tariff closes one scored unit: its lowest labelled part. A question's stem (the
lines between "1" and "(a)", e.g. a pseudocode listing) and a part's lead-in (between
"(a)" and "(i)") are shared, unscored context for the parts beneath them. A unit's own
crop starts at its own label and keeps its printed lines, tables and diagrams; blank
dotted answer lines are left out, but the tariff line is kept. "(i)" is read as a
sub-part numeral or as part letter i by which sequence it continues.

Reconciliation: the sum of tariffs must equal the cover total (140 A level, 70 AS), with
question numbers consecutive and part letters/numerals in order. Output is a review
candidate; crops are source pixels, never re-typed code.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

VERSION = 'ocr-cnat-layout-v1'
import os
DEBUG = bool(os.environ.get('CNAT_DEBUG'))
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
TARIFF = re.compile(r'\[(\d{1,2})\]$')
DOTS = re.compile(r'^[.…\s]{8,}(\[\d{1,2}\])?$')
FURNITURE = re.compile(r'^(Turn over|© OCR \d{4}|© Cambridge OCR|PLEASE DO NOT WRITE|BLANK PAGE|DO NOT WRITE (IN THIS|ON THIS)|'
                       r'Section [A-D]$|Section [A-D]\b.*answer|Oxford Cambridge and RSA|Answer all the questions\.?$)', re.I)
SECTION = re.compile(r'^Section ([A-D])$', re.I)
TICK = re.compile(r'Put a (tick|cross)', re.I)
TICK_RANGE = re.compile(r'questions? (\d{1,2}) (?:to|-|–) (\d{1,2})')
STOP = re.compile(r'^(END OF QUESTION PAPER|ADDITIONAL ANSWER SPACE|Copyright Information)', re.I)
WATERMARK = re.compile(r'(?:(?:S|A|M|P|L|E|SA|PL|MP|LE|AM)\s*)+')
REMOVED = re.compile(r'not reproduced|copyright restrictions|has been removed', re.I)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lines_of(page):
    words = [w for w in page.extract_words(keep_blank_chars=False, extra_attrs=['upright'])
             if 40 < w['top'] < page.height - 40 and w.get('upright', True)
             and w['bottom'] - w['top'] < 30]   # sample papers' huge SAMPLE watermark letters are not text
    rows = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1]['top'] - w['top']) < 3:
            rows[-1]['words'].append(w)
        else:
            rows.append({'top': w['top'], 'words': [w]})
    for r in rows:
        r['words'].sort(key=lambda w: w['x0'])
        r['text'] = ' '.join(w['text'] for w in r['words']).strip()
        r['bottom'] = max(w['bottom'] for w in r['words'])
        r['x0'] = r['words'][0]['x0']
    return rows


def footnote_mark(row):
    """A row opening with a superscript digit (smaller than the text after it)."""
    w = row['words']
    first = w[0]
    if len(first['text']) > 1 and first['text'][0].isdigit():   # "1Padel": digit fused to the word
        return True
    return len(w) > 1 and first['bottom'] - first['top'] < 0.8 * (w[1]['bottom'] - w[1]['top'])


def graphics(page):
    out = []
    for o in page.images + page.rects + page.curves + page.lines:
        h, w = o['bottom'] - o['top'], o['x1'] - o['x0']
        if h > 0.8 * page.height or (h < 2 and w < 40):
            continue
        out.append((o['top'], o['bottom']))
    return out


# Reviewed per-source fixes, keyed by question-paper SHA-256.
FORCED_STARTS = {
    # January 2025 Unit 1: "28" and its stem are printed on the landscape organisation chart page 16.
    '2ea2be6058e007b10185253a97eaf7597b94c76154601dc88b5b066f1a787c95': {'28': 'A copy of the organisation chart from page 16'},
}


def extract(path):
    import pdfplumber
    exceptions = []
    forced_starts = FORCED_STARTS.get(digest(path), {})
    with pdfplumber.open(path) as pdf:
        cover = ' '.join((pdf.pages[i].extract_text() or '') for i in range(2))
        m = re.search(r'total mark for this paper is (\d+)', cover)
        expected = int(m.group(1)) if m else None
        stream, stopped, rotated_pages = [], False, []
        for pi, page in enumerate(pdf.pages[1:], start=1):
            if stopped:
                break
            if page.chars and sum(not c.get('upright', True) for c in page.chars) > 0.5 * len(page.chars):
                rotated_pages.append(pi + 1)
            for row in lines_of(page):
                if STOP.match(row['text']):
                    stopped = True
                    break
                sec = SECTION.match(row['text'])
                if sec:
                    stream.append((pi, {'marker': 'section', 'value': sec.group(1).upper()}))
                    continue
                if TICK.search(row['text']):
                    stream.append((pi, {'marker': 'tick', 'text': row['text']}))
                if WATERMARK.fullmatch(row['text']):
                    continue   # letters of the diagonal SAMPLE watermark on sample papers
                if FURNITURE.match(row['text']) or re.fullmatch(r'\d{1,2}', row['text']) and row['top'] < 52 and 250 < row['x0'] < 350:
                    continue
                stream.append((pi, row))
        q = part = sub = None
        node = None   # rows being collected for the current lowest label
        stems, leads, units = {}, {}, []
        section, mcq_questions, mcq_section, pending, preambles = None, set(), None, [], {}
        tick_next = False
        # Pre-pass: a margin number is a question label only if a tariff is printed before the
        # next margin number. Numbered items inside a text or table ("1 Are you single ...")
        # are followed directly by more numbers.
        cands, tariffs = [], []
        for i, (pi, row) in enumerate(stream):
            if 'marker' in row:
                continue
            w = row['words']
            if w[0]['x0'] < 76 and re.fullmatch(r'\d{1,2}\*?', w[0]['text']) and (len(w) == 1 or re.match(r'^[A-Z(\u2018\u201c]', w[1]['text'])):
                cands.append(i)
            if TARIFF.search(w[-1]['text']) or len(w) > 1 and w[-1]['text'] == ']':
                tariffs.append(i)
        listed = set()
        for a, b in zip(cands, cands[1:] + [len(stream)]):
            if not any(a <= t < b for t in tariffs):
                listed.add(a)
        # Multiple-choice options: three or more consecutive lettered rows, "(a)".."(d)" (Sport)
        # or "A".."D" (Business), each followed only by wrapped text, then a lone [1] tariff.
        options = set()
        rows_only = [(i, r) for i, (_, r) in enumerate(stream) if 'marker' not in r]
        for n, (i, r) in enumerate(rows_only):
            first = r['words'][0]['text']
            style = 'paren' if first == '(a)' else 'bare' if first == 'A' and len(r['words']) > 1 else None
            if not style or r['words'][0]['x0'] > 115 or '....' in r['text']:
                continue   # "A ......" is a labelled answer line, not an option
            seen, members, letter = [i], ['a'], 'a'
            for j, r2 in rows_only[n + 1:]:
                w0 = r2['words'][0]['text']
                nxt = chr(ord(letter) + 1)
                if ((style == 'paren' and w0 == f'({nxt})') or (style == 'bare' and w0 == nxt.upper() and len(r2['words']) > 1)) \
                        and '....' not in r2['text']:
                    letter = nxt
                    members.append(letter)
                    seen.append(j)
                elif len(r2['words']) == 1 and TARIFF.fullmatch(w0) or len(r2['words']) == 2 and r2['text'].replace(' ', '') in ('[1]', '[2]'):
                    if len(members) >= 3:
                        options.update(seen)
                    break
                elif DOTS.match(r2['text']) or r2['words'][0]['x0'] < 76 or TARIFF.search(r2['words'][-1]['text']):
                    break
                else:
                    seen.append(j)   # an option wrapped onto a second line
                if len(members) > 6:
                    break
        for idx, (pi, row) in enumerate(stream):
            if 'marker' in row:
                if row['marker'] == 'section':
                    section = row['value']
                    pending = []
                else:
                    r = TICK_RANGE.search(row['text'])
                    if r:
                        mcq_questions |= {str(n) for n in range(int(r.group(1)), int(r.group(2)) + 1)}
                    elif node is not None and node.get('open'):
                        node['mcq'] = True   # a tick box inside one part
                    elif re.search(r'each question', row['text']) or re.search(r'answer for$', row['text']):
                        mcq_section = section
                    else:
                        tick_next = True   # the instruction precedes its own question label
                continue
            words = row['words']
            # Peel left-margin labels off the start of the row: "1", "1*", "(a)", "(i)".
            labels, k, starred = [], 0, False
            lq, lp, ls = q, part, sub   # label state as each label on this row is read
            in_mcq = node is not None and node.get('open') and node.get('mcq')
            forced = next((n for n, start in forced_starts.items() if row['text'].startswith(start)), None)
            if forced:
                # The question number is printed only on a rotated page (an organisation chart
                # set landscape): start the question at its first upright line.
                labels = [('q', forced, False)]
                k = len(words) + 1
            while not forced and k < len(words) and words[k]['x0'] < 115:   # label column (indented layouts reach ~96)
                if idx in options:
                    break   # multiple-choice options "(a)"-"(d)" are not parts
                t = words[k]['text']
                nq = str(int(lq) + 1) if lq else '1'
                if not labels and lq and t == lq and words[k]['x0'] < 76 and k + 1 < len(words) \
                        and re.fullmatch(r'\([a-z]{1,4}\)\*?', words[k + 1]['text']):
                    k += 1   # sample papers repeat the question number before each part ("3 (b)")
                    continue
                if not labels and idx not in listed and words[k]['x0'] < 76 and re.fullmatch(r'\d{1,2}\*?', t) and t.rstrip('*') == nq \
                        and (words[k]['x0'] < 68 and (k + 1 == len(words) or re.match(r'^[A-Z(\u2018\u201c]', words[k + 1]['text']))
                             or k + 1 < len(words) and re.match(r'^[A-Z(\u2018\u201c]', words[k + 1]['text'])):
                    # A number alone counts only in the true margin; table cells and listings sit further right.   # question text, not a listing, table row or numbered answer line
                    labels.append(('q', t.rstrip('*'), t.endswith('*')))
                    lq, lp, ls = t.rstrip('*'), None, None
                elif re.fullmatch(r'\([a-z]{1,4}\)\*?', t) and not (k + 1 < len(words) and re.match(r'^[.…]{3}', words[k + 1]['text'])):
                    # "(a) ......" is a lettered answer cell in a table, not a part label.
                    v = t.rstrip('*')[1:-1]
                    star = t.endswith('*')
                    if v == lp and not labels:   # the current part label repeated on a continuation page
                        k += 1
                        continue
                    next_sub = ROMAN[ROMAN.index(ls) + 1] if ls in ROMAN[:-1] else 'i'
                    next_part = chr(ord(lp) + 1) if lp else 'a'
                    if v == next_sub and lp and v != next_part:
                        labels.append(('s', v, star))
                        ls = v
                    elif v == next_part:
                        labels.append(('p', v, star))
                        lp, ls = v, None
                    elif v == next_sub and lp:
                        labels.append(('s', v, star))
                        ls = v
                    else:
                        break
                else:
                    break
                k += 1
            if labels and pending and units:
                # A footnote printed under the last tariff ("1Padel is a racket sport ...")
                # explains the question above it, not the next one.
                foot = [i for i, (pp, r) in enumerate(pending) if re.match(r'^\d ?[A-Z][a-z]', r['text']) and footnote_mark(r) and pp + 1 <= units[-1]['tariff']['page']]
                if foot:
                    units[-1]['rows'] += pending[foot[0]:]
                    pending = pending[:foot[0]]
            if labels and pending:
                text = [r for _, r in pending if not DOTS.match(r['text'])]
                first = labels[0]
                key = 'P' + (first[1] if first[0] == 'q' else f'{q}({first[1]})' if first[0] == 'p' else f'{q}({part})({first[1]})')
                if text:
                    preambles[key] = {'rows': pending, 'section': section}
                pending = []
            if DEBUG and labels:
                print('LAB', pi + 1, round(row['top']), labels, row['text'][:50])
            shared_continue = False
            for lab in labels:
                if node is not None and node.get('open') and lab[0] == node['level'] and lab[0] in ('p', 's'):
                    # A sibling label before any tariff: OCR printed one tariff for both, e.g.
                    # "(i) Identify a national sports event. (ii) Identify ... [2]". One unit,
                    # labelled at the parent level, keeps both.
                    node['shared'] = True
                    if lab[0] == 's':
                        sub = lab[1]
                    else:
                        part = lab[1]
                    shared_continue = True
                    continue
                if node is not None and node.get('open'):
                    # A new label while the previous one has no tariff: it was a stem/lead-in.
                    target = stems if node['level'] == 'q' else leads
                    target[node['key']] = node
                    node['open'] = False
                if lab[0] == 'q':
                    q, part, sub = lab[1], None, None
                    node = {'level': 'q', 'key': q, 'rows': [], 'open': True, 'extended': lab[2],
                            'mcq': q in mcq_questions or (mcq_section is not None and section == mcq_section) or tick_next}
                    tick_next = False
                elif lab[0] == 'p':
                    part, sub = lab[1], None
                    node = {'level': 'p', 'key': f'{q}({part})', 'rows': [], 'open': True, 'extended': lab[2],
                            'mcq': bool(stems.get(q, {}).get('mcq')) and False}
                else:
                    sub = lab[1]
                    lead = leads.get(f'{q}({part})', {})
                    node = {'level': 's', 'key': f'{q}({part})({sub})', 'rows': [], 'open': True, 'extended': lab[2],
                            'mcq': bool(lead.get('mcq'))}   # a tick instruction in the lead-in covers its numerals
                # The asterisk belongs only to the label printed with it (OCR "(a)*"), never its siblings.
            if node is None or not node.get('open') and not labels:
                last = row['words'][-1]
                t2 = TARIFF.search(last['text'])
                if t2 and last['x1'] > 480 and units and node is not None and node['key'].endswith('+'):
                    # A second printed tariff before any new label: one part answered in two boxes
                    # ("Boston Matrix category ... [1]", "Explanation ... [2]"). Both belong to it.
                    units[-1]['marks'] += int(t2.group(1))
                    units[-1]['rows'] += pending + [(pi, row)]
                    units[-1].setdefault('joint_tariffs', []).append(int(t2.group(1)))
                    pending = []
                    continue
                pending.append((pi, row))   # text between a tariff and the next label
                continue
            node['rows'].append((pi, row))
            if idx in options:
                node['has_options'] = True
            last = words[-1]
            t = TARIFF.search(last['text'])
            if not t and len(words) > 1 and last['text'] == ']':   # "[1" "]" kerned apart
                t = TARIFF.search(words[-2]['text'] + ']')
            if t and last['x1'] > 480:
                label = f'{q}' + (f'({part})' if part else '') + (f'({sub})' if sub else '')
                if node.get('shared'):
                    label = label.rsplit('(', 1)[0]   # the shared tariff covers the parent
                mcq = bool(node.get('has_options')) or bool(node.get('mcq')) and int(t.group(1)) <= 2
                if DEBUG:
                    print('TAR', pi + 1, round(row['top']), label, t.group(1))
                units.append({'question': q, 'label': label, 'marks': int(t.group(1)), 'rows': node['rows'],
                              'extended_response': bool(node.get('extended')), 'section': section, 'mcq': mcq,
                              'tariff': {'page': pi + 1, 'top': row['top']}})
                node['open'] = False
                node = {'level': node['level'], 'key': node['key'] + '+', 'rows': [], 'open': False}
        # Regions: keep printed lines and graphics, drop blank dotted answer lines.
        def regions(rows):
            kept = [(pi, r) for pi, r in rows if not DOTS.match(r['text']) or TARIFF.search(r['text'])]
            blocks = []
            for pi, r in kept:
                if blocks and blocks[-1]['page'] == pi and r['top'] - blocks[-1]['bottom'] < 60:
                    blocks[-1]['bottom'] = max(blocks[-1]['bottom'], r['bottom'])
                else:
                    blocks.append({'page': pi, 'top': r['top'], 'bottom': r['bottom']})
            joined = []
            for b in blocks:   # a figure printed between two kept blocks joins them
                if joined and joined[-1]['page'] == b['page'] and any(
                        gt >= joined[-1]['bottom'] - 2 and gb <= b['top'] + 2 and gb - gt > 20
                        for gt, gb in graphics(pdf.pages[b['page']])):
                    joined[-1]['bottom'] = b['bottom']
                else:
                    joined.append(b)
            blocks = joined
            for n, b in enumerate(blocks):
                page = pdf.pages[b['page']]
                for _ in range(2):
                    for gt, gb in graphics(page):
                        if gb > b['top'] - 2 and gt < b['bottom'] + 2:   # overlapping a kept block
                            # The block holding the printed label never grows upwards: a figure
                            # that starts above it belongs to the question's context.
                            b['top'], b['bottom'] = (b['top'] if n == 0 else min(b['top'], gt)), max(b['bottom'], gb)
            merged = []
            for b in blocks:   # blocks that now overlap (a table reaching the tariff line) become one
                if merged and merged[-1]['page'] == b['page'] and b['top'] <= merged[-1]['bottom'] + 8:
                    merged[-1]['bottom'] = max(merged[-1]['bottom'], b['bottom'])
                else:
                    merged.append(dict(b))
            out = []
            for b in merged:
                page = pdf.pages[b['page']]
                out.append({'page': b['page'] + 1, 'bbox': [round(25 / page.width, 6), round(max(45, b['top'] - 5) / page.height, 6),
                                                         round((page.width - 25) / page.width, 6), round(min(page.height - 35, b['bottom'] + 5) / page.height, 6)]})
            return out

        out = []
        for u in units:
            text = '\n'.join(r['text'] for _, r in u['rows'] if not DOTS.match(r['text']))
            entry = {'question': u['question'], 'label': u['label'], 'marks': u['marks'], 'regions': regions(u['rows']),
                     'text': text, 'extended_response': u['extended_response'], 'tariff': u['tariff'],
                     'section': u['section'], 'multiple_choice': u['mcq'],
                     **({'joint_tariffs': u['joint_tariffs']} if u.get('joint_tariffs') else {})}
            q_, *_ = u['label'].split('(')
            ctx = []
            if 'P' + q_ in preambles:
                ctx.append('P' + q_)
            if q_ in stems and stems[q_]['rows']:
                ctx.append(q_)
            pk = u['label'].rsplit('(', 1)[0] if u['label'].count('(') == 2 else None
            if pk and 'P' + pk in preambles:
                ctx.append('P' + pk)
            if pk and pk in leads and leads[pk]['rows']:
                ctx.append(pk)
            if u['label'] != q_ and 'P' + u['label'] in preambles:
                ctx.append('P' + u['label'])
            if ctx:
                entry['context'] = ctx
            if REMOVED.search(text):
                entry['copyright_removed_content'] = True
            out.append(entry)
        context = {}
        for key, n in list(preambles.items()) + list(stems.items()) + list(leads.items()):
            if n['rows']:
                text = '\n'.join(r['text'] for _, r in n['rows'] if not DOTS.match(r['text']))
                regs = regions(n['rows'])
                height = sum(r['bbox'][3] - r['bbox'][1] for r in regs)
                if len(text.split()) <= 1 and height < 0.035:
                    continue   # only the printed label ("4", "(b)"): nothing a part needs
                context[key] = {'regions': regs, 'text': text, 'copyright_removed_content': bool(REMOVED.search(text)),
                                **({'kind': 'preamble', 'section': n['section']} if key.startswith('P') else {})}
        for u in out:   # point units only at the context blocks that were kept
            if 'context' in u:
                u['context'] = [k for k in u['context'] if k in context]
                if not u['context']:
                    del u['context']
        total = sum(u['marks'] for u in out)
        if expected is not None and total != expected:
            exceptions.append({'type': 'paper_marks_mismatch', 'expected': expected, 'actual': total})
        numbers = [int(u['question']) for u in out if u['question']]
        if sorted(set(numbers)) != list(range(1, max(numbers) + 1)):
            exceptions.append({'type': 'question_sequence', 'found': sorted(set(numbers))})
        if len({u['label'] for u in out}) != len(out):
            exceptions.append({'type': 'duplicate_label'})
        for u in out:
            if not u['regions']:
                exceptions.append({'type': 'empty_region', 'unit': u['label']})
        return {'extraction_version': VERSION, 'source_sha256': digest(path), 'page_count': len(pdf.pages),
                'expected_total_marks': expected, 'total_marks': total, 'units': out, 'context': context,
                'rotated_pages': rotated_pages, 'exceptions': exceptions}


def run(job):
    paper, sources, output = job
    doc = paper['documents']['question_paper']
    path = sources / doc['file_name']
    if digest(path) != doc['sha256']:
        raise SystemExit(f'Checksum mismatch: {path.name}')
    data = extract(path)
    data['paper_id'], data['source_file'] = paper['paper_id'], doc['file_name']
    (output / f"{paper['paper_id']}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    return (paper['paper_id'], len(data['units']), data['total_marks'], paper['max_marks'], data['exceptions'],
            [u['label'] for u in data['units'] if u.get('joint_tariffs')])


def main():
    import concurrent.futures
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inventory', type=Path)
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    jobs = [(p, a.sources, a.output) for p in json.loads(a.inventory.read_text())['papers']
            if not a.only or any(o in p['paper_id'] for o in a.only)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as pool:
        for pid, n, total, expected, exc, joint in pool.map(run, jobs):
            print(pid, n, 'units', total, '/', expected, 'joint:' + ','.join(joint) if joint else '', exc or '')


if __name__ == '__main__':
    main()

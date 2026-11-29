#!/usr/bin/env python3
"""Source-coordinate extraction of OCR GCSE History B (SHP) J411 question papers.

Route (owner, 2026-11-16): Crime and Punishment with The Norman Conquest (J411/14),
History Around Us (J411/21) and Viking Expansion with Living under Nazi Rule (J411/33);
in November 2021 and June 2022 the same studies were separate components (41, 52, 61,
71, 83).

J411 question papers print no answer space for the studies (candidates write in a
separate answer booklet), so the question pages hold only the questions and the printed
interpretations and sources. One scored unit per printed tariff:

* a lettered part (1(a), 1(b), 1(c), 6(a), 6(b)) is its own unit; its crop runs from its
  label to its tariff (the first part's crop also carries the bare question number);
* an unlettered question is one unit from its number to its tariff;
* a "Spelling, punctuation and grammar ... [5]" line straight after a tariff belongs to that
  question: its marks are added to the unit and recorded as spag_marks;
* "Interpretation X" and "Source X" blocks are separate context pixels. A unit gets exactly
  the blocks its wording names ("Interpretations B and C", "Sources C and D"). A block runs
  from its heading to the next heading, question, part or rubric line, including any picture.

A block whose text says it was removed for copyright makes every unit that needs it
incomplete; those units are excluded and listed. Optional questions form choice groups
("Answer Question 4 or Question 5"; History Around Us: "Answer any two questions").
Reconciliation: compulsory tariffs plus the best options of each choice group must equal the
cover total, with zero exceptions. The sample papers print a giant SPECIMEN watermark; its
characters (over 30 pt) are ignored for text matching.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

VERSION = 'ocr-j411-layout-v1'
QSTART = re.compile(r'^(\d{1,2})\.?(\*)?(?:\s+(.*))?$')
PART = re.compile(r'^\(([a-e])\)\s*(.*)$')
TARIFF = re.compile(r'\[(\d{1,2})\]$')
SPAG = re.compile(r'Spelling, punctuation and grammar.*\[(\d)\]$')
MATERIAL = re.compile(r'^(Interpretation|Source)\s+([A-F])\b(?!\s+(?:and|or|,))')
STOP = re.compile(r'^(END OF QUESTION PAPER|State the site you have studied|Copyright Information|SAMPLE MARK SCHEME|'
                  r'Oxford Cambridge and RSA$)')
RUBRIC = re.compile(r'^(Section [AB]\b|Answer (Questions?|either|any)|TURN OVER|You must clearly state|In your answers you must)', re.I)
FOOTER = re.compile(r'^(©\s*OCR|Turn over$|BLANK PAGE$|\*[\dA-Z ]+\*$|Oxford Cambridge and RSA$|OCR is an exempt Charity|DC \()', re.I)
REMOVED = re.compile(r'removed due to third party copyright|not reproduced here|copyright restrictions|has been removed', re.I)
REFS = re.compile(r'\b(Interpretations?|Sources?)\s+([A-F](?:\s*(?:,|and|&)\s*[A-F])*)\b')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows_of(page):
    """Text rows in reading order, ignoring the SPECIMEN watermark and running heads/feet."""
    clean = page.filter(lambda o: not (o.get('object_type') == 'char' and o.get('size', 0) > 30))
    words = [w for w in clean.extract_words(x_tolerance=1.5) if 20 < w['top'] < page.height - 20]
    rows = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1]['top'] - w['top']) < 3:
            rows[-1]['words'].append(w)
        else:
            rows.append({'top': w['top'], 'words': [w]})
    out = []
    for r in rows:
        r['words'].sort(key=lambda w: w['x0'])
        r['text'] = ' '.join(w['text'] for w in r['words']).strip()
        r['bottom'] = max(w['bottom'] for w in r['words'])
        r['x0'] = r['words'][0]['x0']
        out.append(r)
    return out


def graphics_bottom(page, top, limit):
    """Lowest picture or drawing edge that starts inside [top, limit)."""
    bottom = top
    for obj in list(page.images) + [o for o in page.rects + page.curves if (o['x1'] - o['x0']) < page.width * 0.95]:
        if top - 2 <= obj['top'] < limit and obj['bottom'] <= limit + 2:
            bottom = max(bottom, obj['bottom'])
    return bottom


def region(page, pi, top, bottom, left=36, right=36):
    w, h = float(page.width), float(page.height)
    return {'page': pi + 1, 'bbox': [round(left / w, 6), round(max(0, top - 6) / h, 6),
                                     round((w - right) / w, 6), round(min(h, bottom + 6) / h, 6)]}


def letters(text):
    out = []
    for kind, group in REFS.findall(text):
        kind = 'Interpretation' if kind.startswith('Interpretation') else 'Source'
        out += [(kind, x) for x in re.findall(r'[A-F]', group)]
    return out


def extract(path):
    import pdfplumber
    exceptions = []
    with pdfplumber.open(path) as pdf:
        cover = ' '.join((pdf.pages[i].extract_text() or '') for i in range(min(2, len(pdf.pages))))
        expected = int(re.search(r'(?:total|maximum) mark for this paper is (\d+)', cover, re.I).group(1))
        stream, content_bottom = [], {}
        done = False
        for pi in range(1, len(pdf.pages)):
            page = pdf.pages[pi]
            rows = rows_of(page)
            feet = [r['top'] for r in rows if r['text'].startswith('©') and r['top'] > page.height * 0.8]
            content_bottom[pi] = min(feet) - 4 if feet else page.height - 40
            for r in rows:
                if STOP.match(r['text']) and r['top'] < content_bottom[pi]:
                    done = True
                    break
                if FOOTER.match(r['text']) or r['top'] >= content_bottom[pi] or (r['top'] < 62 and re.match(r'^\d{1,2}$', r['text'])):
                    continue
                stream.append((pi, r))
            if done:
                break
        # Pass 1: classify rows.
        units, materials, choice, choose = [], {}, [], []
        current = mat = None
        qnum, qrow, stem = 0, None, []
        last_closed = None

        def close_material(pi_stop=None, top_stop=None):
            nonlocal mat
            if mat is None:
                return
            # Extend the block's last band down to the stop line, or to the end of its page.
            pi, top = mat['bands'][-1][0], mat['bands'][-1][1]
            limit = top_stop if pi_stop == pi else content_bottom[pi]
            mat['bands'][-1][2] = max(mat['bands'][-1][2], graphics_bottom(pdf.pages[pi], top, limit))
            materials[mat['key']] = mat
            mat = None

        for pi, row in stream:
            text = row['text']
            m_q = QSTART.match(text)
            m_p = PART.match(text)
            m_m = MATERIAL.match(text)
            is_q = bool(m_q and int(m_q.group(1)) == qnum + 1 and row['x0'] < 75 and current is None)
            is_p = bool(m_p and row['x0'] < 110 and current is None and qnum)
            if mat is not None and (is_q or is_p or m_m or RUBRIC.match(text)):
                close_material(pi, row['top'])
            if mat is not None:
                if mat['bands'][-1][0] != pi:
                    # Continuation on a new page: close the previous page's band at its foot.
                    prev = mat['bands'][-1]
                    prev[2] = max(prev[2], graphics_bottom(pdf.pages[prev[0]], prev[1], content_bottom[prev[0]]))
                    mat['bands'].append([pi, row['top'], row['bottom']])
                mat['bands'][-1][2] = max(mat['bands'][-1][2], row['bottom'])
                mat['text'].append(text)
                continue
            if last_closed is not None and not re.search(r'[A-Za-z0-9]', text):
                continue                   # the SPaG pencil symbol printed before its line
            if last_closed is not None and SPAG.search(text):
                last_closed['spag_marks'] = int(SPAG.search(text).group(1))
                last_closed['rows'].append((pi, row))
                last_closed = None
                continue
            last_closed = None
            if m_m and current is None:
                key = (m_m.group(1), m_m.group(2))
                if key in materials:
                    exceptions.append({'type': 'duplicate_material', 'key': list(key)})
                mat = {'key': key, 'bands': [[pi, row['top'], row['bottom']]], 'text': [text]}
                continue
            ch = re.match(r'^Answer (?:either )?Question (\d+) or (?:Question )?(\d+)', text, re.I)
            if ch:
                choice.append([ch.group(1), ch.group(2)])
                choose.append(1)
                continue
            if re.match(r'^Answer any two questions', text, re.I) and not choice:
                choice.append('ALL')
                choose.append(2)
                continue
            if current is None and is_q:
                qnum += 1
                qrow, stem = (pi, row), []
                rest = (m_q.group(3) or '').strip()
                star = bool(m_q.group(2))
                inner = PART.match(rest) if rest else None
                if inner:
                    current = {'number': str(qnum), 'part': inner.group(1), 'rows': [(pi, row)], 'star': star}
                elif rest:
                    current = {'number': str(qnum), 'part': '', 'rows': [(pi, row)], 'star': star}
                else:
                    current = None   # bare number: parts follow
                    qrow = (pi, row)
                if current is not None:
                    units.append(current)
                    qrow = None
                    if TARIFF.search(text):
                        current['marks'] = int(TARIFF.search(text).group(1))
                        last_closed, current = current, None
                continue
            if current is None and is_p:
                current = {'number': str(qnum), 'part': m_p.group(1), 'rows': [(pi, row)], 'star': False}
                if qrow is not None:          # the first part carries the bare question number
                    current['rows'].insert(0, qrow)
                    qrow = None
                if stem:
                    current['stem_rows'] = list(stem)
                units.append(current)
                if TARIFF.search(text):
                    current['marks'] = int(TARIFF.search(text).group(1))
                    last_closed, current = current, None
                continue
            if current is not None:
                current['rows'].append((pi, row))
                if TARIFF.search(text):
                    current['marks'] = int(TARIFF.search(text).group(1))
                    last_closed, current = current, None
                continue
            if qrow is not None and not RUBRIC.match(text):
                stem.append((pi, row))     # lead-in printed between the number and part (a)
        close_material()
        if current is not None:
            exceptions.append({'type': 'no_tariff', 'question': current['number'] + current['part']})
        out = []
        for u in units:
            if 'marks' not in u:
                continue
            by_page = {}
            for pi, r in u['rows']:
                b = by_page.setdefault(pi, [r['top'], r['bottom']])
                b[0], b[1] = min(b[0], r['top']), max(b[1], r['bottom'])
            text = '\n'.join(r['text'] for _, r in u['rows'])
            label = u['number'] + (f"({u['part']})" if u['part'] else '')
            entry = {'number': u['number'], 'part': u['part'], 'label': label,
                     'tariff': u['marks'], 'spag_marks': u.get('spag_marks', 0), 'marks': u['marks'] + u.get('spag_marks', 0),
                     'extended_response': u['star'] or u['marks'] >= 9,
                     'regions': [region(pdf.pages[p], p, t, b) for p, (t, b) in sorted(by_page.items())], 'text': text}
            if u.get('stem_rows'):
                sb = {}
                for pi, r in u['stem_rows']:
                    b = sb.setdefault(pi, [r['top'], r['bottom']])
                    b[0], b[1] = min(b[0], r['top']), max(b[1], r['bottom'])
                entry['stem_regions'] = [region(pdf.pages[p], p, t, b) for p, (t, b) in sorted(sb.items())]
                entry['stem_text'] = '\n'.join(r['text'] for _, r in u['stem_rows'])
            refs = []
            for key in letters(text + ' ' + entry.get('stem_text', '')):
                if key not in refs:
                    refs.append(key)
            ctx = []
            for key in refs:
                m = materials.get(key)
                if not m:
                    exceptions.append({'type': 'missing_material', 'question': label, 'material': ' '.join(key)})
                    continue
                ctx.append({'label': f'{key[0]} {key[1]}', 'regions': [region(pdf.pages[p], p, t, b) for p, t, b in m['bands']],
                            'text': '\n'.join(m['text']), 'copyright_removed': bool(REMOVED.search(' '.join(m['text'])))})
            if ctx:
                entry['materials'] = ctx
            if any(c['copyright_removed'] for c in ctx):
                entry['copyright_removed_content'] = True
            out.append(entry)
        unused = [' '.join(k) for k in materials if not any(c['label'] == ' '.join(k) for q in out for c in q.get('materials', []))]
        if unused:
            exceptions.append({'type': 'unused_material', 'materials': unused})
        # Choice groups by question number.
        groups = []
        for g in choice:
            if g == 'ALL':
                groups.append(sorted({q['number'] for q in out}, key=int))
            else:
                groups.append(g)
        marks_of = {}
        for q in out:
            marks_of[q['number']] = marks_of.get(q['number'], 0) + q['marks']
        in_choice = {n for g in groups for n in g}
        total = sum(m for n, m in marks_of.items() if n not in in_choice)
        for g, k in zip(groups, choose):
            total += sum(sorted((marks_of.get(n, 0) for n in g), reverse=True)[:k])
        if total != expected:
            exceptions.append({'type': 'paper_marks_mismatch', 'expected': expected, 'actual': total})
        for q in out:
            if not re.search(r'\S', q['text']) or len(q['text']) < 15:
                exceptions.append({'type': 'near_empty_unit', 'question': q['label']})
        return {'extraction_version': VERSION, 'source_sha256': digest(path), 'page_count': len(pdf.pages),
                'expected_total_marks': expected, 'total_marks': total, 'choice_groups': groups, 'choice_choose': choose,
                'questions': out, 'exceptions': exceptions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--only', nargs='*')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for paper in json.loads(args.inventory.read_text())['papers']:
        if args.only and paper['paper_id'] not in args.only:
            continue
        doc = paper['documents']['question_paper']
        path = args.sources / doc['file_name']
        if digest(path) != doc['sha256']:
            raise SystemExit(f'Checksum mismatch: {path.name}')
        data = extract(path)
        data['paper_id'] = paper['paper_id']
        (args.output / f"{paper['paper_id']}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
        print(paper['paper_id'], [(q['label'], q['marks'], ''.join(c['label'][-1] for c in q.get('materials', [])),
                                   'CR' if q.get('copyright_removed_content') else '') for q in data['questions']],
              data['total_marks'], '/', data['expected_total_marks'], data['choice_groups'], data['choice_choose'], data['exceptions'] or '')


if __name__ == '__main__':
    main()

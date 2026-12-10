"""Index Pearson International GCSE English (4EA1, 4ET1, 4XEA1, 4XET1) mark schemes per question.

Each question's indicative content starts at a "Question / Number" header with the question
number below it in the left column (x < 110pt) and runs to the next header, level grid or
section heading. Level grids are found by their heading row ("Level Mark ...", "Question 4
Level Mark ...", "Writing assessment grids for Questions 6 and 7", "Assessment grid for
Question 5"). A grid that names its questions belongs to those questions. An unnamed grid is
shared by its section: Literature schemes print one after some questions only (2024 June
4ET1/01 prints the Section C grid after Questions 5 and 11), so a question takes the next
unnamed grid in its section, else the previous one. Returns, per question number, the indicative-content regions
followed by its grid's regions. Coordinates are page fractions. Point-marked questions are named
by the caller (an unlabelled Question 4 grid otherwise looks shared with Questions 1 to 3).
"""
import re

import pdfplumber

LEFT = 110
GRID = re.compile(r'^(?:Questions? (?P<nums>[\d ,and&]+?) )?Level Mark\b|^(?:Writing )?[Aa]ssessment grids? for (?P<nums2>.+)$')
SECTION = re.compile(r'^SECTION [A-C]\b|^Section [A-C]\b')


def rows(page):
    words = sorted((w for w in page.extract_words()
                    # top: 2025 November 4ET1/01 starts at 6pt; bottom: page-number footer
                    if w.get('upright', True) and 2 < w['top'] < page.height - 50),
                   key=lambda w: (w['top'], w['x0']))
    groups = []
    for w in words:  # a row is words within 2.5pt of its first word's top
        if groups and w['top'] - groups[-1][0]['top'] <= 2.5:
            groups[-1].append(w)
        else:
            groups.append([w])
    out = []
    for ws in groups:
        ws.sort(key=lambda w: w['x0'])
        if len(ws) == 1 and re.fullmatch(r'\d{1,2}', ws[0]['text']) and ws[0]['top'] > page.height - 90:
            continue  # page number
        out.append({'top': min(w['top'] for w in ws), 'bottom': max(w['bottom'] for w in ws),
                    'x0': ws[0]['x0'], 'text': ' '.join(w['text'] for w in ws), 'words': ws})
    return out


def numbers(text):
    return {int(n) for n in re.findall(r'\d+', text or '')}


def scheme_index(path, question_numbers, point_marked=()):
    """{question number: [regions]} for the given printed question numbers (strings).

    point_marked: question numbers marked by points, not levels (Language Paper 1 Questions 1
    to 3); they never take a grid, even an unlabelled one printed after them."""
    wanted = [int(n) for n in question_numbers]
    with pdfplumber.open(path) as doc:
        pages = doc.pages
        page_rows = [rows(p) for p in pages]
        events = []  # (page, top, kind, payload)
        for pi, rs in enumerate(page_rows):
            for i, r in enumerate(rs):
                if SECTION.match(r['text']) and len(r['words']) <= 8:  # headings are often centred
                    events.append((pi, r['top'], 'section', None))
                m = GRID.match(r['text'])
                if m and r['x0'] < 150:
                    named = m.group('nums') or m.group('nums2')
                    if named and re.match(r'Section\b', named.strip()):
                        named = None  # 2018: "Assessment grid for Section C Modern Prose - max mark 40" is shared
                    label = rs[i - 1] if i else None
                    if not named and label and r['top'] - label['top'] < 22 \
                            and re.fullmatch(r'Questions? [\d ,and&]+', label['text']):
                        named = label['text']  # "Question 4" printed on its own row above the grid
                    events.append((pi, r['top'], 'grid', numbers(named)))
                    continue
                head = r['words'][0]['text']
                if head.startswith('Questi') and r['x0'] < LEFT and re.search(r'Indicative|AO\d|Mark$', r['text']):
                    # The number sits in the left column below "Number"; some PDFs fuse it into
                    # that word ("N13u", 2019 January 4ET1/02R) and one prints none at all
                    # (2025 June 4EA1/01R Q5): that header goes to the next missing question.
                    below = [o for o in rs[i + 1:i + 6] if 0 < o['top'] - r['top'] < 70]
                    number = None
                    for o in below:
                        first = o['words'][0]
                        if first['x0'] < LEFT and re.fullmatch(r'\d{1,2}', first['text']) and o['top'] - r['top'] > 8:
                            number = int(first['text'])
                            break
                        fused = re.fullmatch(r'N(\d{1,2})u', first['text'])
                        if fused:
                            number = int(fused.group(1))
                            break
                    events.append((pi, r['top'], 'question', number))
        # Fallback for a header that is missing, garbled or orphaned on the previous page
        # (2018 June 4ET1/02R Q13, 2025 November 4ET1/01): the first left-column row that starts
        # with the question number, between the neighbouring questions' starts.
        have = {e[3] for e in events if e[2] == 'question'}
        for n in wanted:
            if n in have:
                continue
            after = max([(e[0], e[1]) for e in events if e[2] == 'question' and e[3] is not None and e[3] < n] or [(0, 0)])
            before = min([(e[0], e[1]) for e in events if e[2] == 'question' and e[3] is not None and e[3] > n] or [(len(pages), 0)])
            def in_level_table(pi, r):
                # a lone "3" just under "Level Mark" / "0 No rewardable material" is a level number
                return any(0 < r['top'] - o['top'] < 120 and re.match(r'^(Level\b|0 No rewardable)', o['text'])
                           for o in page_rows[pi])
            hit = next(((pi, r['top']) for pi, rs in enumerate(page_rows) for r in rs
                        if after < (pi, r['top']) < before and r['x0'] < LEFT and r['words'][0]['text'] == str(n)
                        and (len(r['words']) > 1 or not in_level_table(pi, r))), None)
            if hit:
                events.append((hit[0], hit[1], 'question', n))
        events.sort(key=lambda e: (e[0], e[1]))
        events.sort(key=lambda e: (e[0], e[1]))
        # Numberless headers take the next missing question number after the previous header,
        # unless a numbered question starts right after them (a header orphaned at a page foot).
        keep = []
        for k, e in enumerate(events):
            if not (e[2] == 'question' and e[3] is None):
                keep.append(e)
                continue
            nxt = next((x for x in events[k + 1:] if x[2] == 'question' and x[3] is not None), None)
            if nxt and ((nxt[0] == e[0] and nxt[1] - e[1] < 80) or (nxt[0] == e[0] + 1 and nxt[1] < 80)):
                continue
            taken = {x[3] for x in events if x[2] == 'question' and x[3] is not None}
            prev = [x[3] for x in events[:k] if x[2] == 'question' and x[3] is not None]
            free = [n for n in wanted if n not in taken and n > (prev[-1] if prev else 0)]
            if free:
                keep.append((e[0], e[1], 'question', free[0]))
        events = keep
        last = len(pages) - 1
        while last > 0 and len(page_rows[last]) < 12 and \
                'Registered company number' in ' '.join(r['text'] for r in page_rows[last]):  # back page only
            last -= 1

        def span(start, end):
            (p0, y0), (p1, y1) = start, end
            out = []
            for pi in range(p0, p1 + 1):
                page = pages[pi]
                lo = y0 - 4 if pi == p0 else 2  # 2025 November 4ET1/01 prints from 6pt
                hi = y1 - 2 if pi == p1 else page.height
                inside = [r for r in page_rows[pi] if lo <= r['top'] < hi]
                if not inside:
                    continue
                bottom = min(page.height - 30, max(r['bottom'] for r in inside) + 6)
                out.append({'page': pi + 1, 'bbox': [20 / page.width, max(lo, 0) / page.height,
                                                     (page.width - 20) / page.width, bottom / page.height]})
            return out

        end_of_doc = (last, 10_000)
        blocks, section = [], 0  # (kind, payload, start, end, section)
        for i, (pi, top, kind, payload) in enumerate(events):
            if kind == 'section':
                section += 1
                continue
            nxt = next(((e[0], e[1]) for e in events[i + 1:] if e[2] in ('question', 'section')
                        or (kind == 'question' and e[2] == 'grid')), end_of_doc)
            if kind == 'grid' and blocks and blocks[-1][0] == 'grid' and blocks[-1][3] == (pi, top):
                continue  # a grid's second page (AO5 after AO4) is already in the block
            blocks.append([kind, payload, (pi, top), nxt, section])
        # merge consecutive grid rows into one block: a grid ends only at a question or section
        questions = [b for b in blocks if b[0] == 'question']
        grids = [b for b in blocks if b[0] == 'grid']
        merged = []
        for g in grids:
            if merged and merged[-1][2] <= g[2] <= merged[-1][3] and merged[-1][4] == g[4]:
                merged[-1][1] = merged[-1][1] | g[1]
                merged[-1][3] = max(merged[-1][3], g[3])
            else:
                merged.append(list(g))
        found = {}
        for q in questions:
            if q[1] in found:
                raise ValueError(f'Question {q[1]} indexed twice: {path}')
            named = [g for g in merged if q[1] in g[1]]
            shared = [g for g in merged if not g[1] and g[4] == q[4]]
            after = [g for g in shared if g[2] > q[2]]
            before = [g for g in shared if g[2] < q[2]]
            if str(q[1]) in {str(n) for n in point_marked}:
                grid = None
            elif named:
                grid = named[0]
            else:
                grid = after[0] if after else (before[-1] if before else None)
            found[q[1]] = span(q[2], q[3]) + (span(grid[2], grid[3]) if grid else [])
        missing = [n for n in wanted if n not in found]
        if missing:
            raise ValueError(f'Scheme has no indicative content for questions {missing}: {path}')
        return {str(n): found[n] for n in wanted}


if __name__ == '__main__':
    import json, sys
    r = scheme_index(sys.argv[1], sys.argv[2].split(','))
    print(json.dumps({k: [(x['page'], round(x['bbox'][1], 2), round(x['bbox'][3], 2)) for x in v] for k, v in r.items()}))

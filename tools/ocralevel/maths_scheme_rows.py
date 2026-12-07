"""Strict mark-scheme row finder for OCR A-level maths schemes (H240, H640).

OCR prints each part's label (\"13 (d)\", \"(ii)\") in the scheme's Question column. markers() reads
those labels in order (longest increasing run, so stray numbers in answer cells and later AO grids
are ignored) and regions_for() takes a unit's rows from its label to the next unit's label, across
pages. trim() cuts trailing blank space and page numbers.
"""
import re, collections
import fitz

ROMAN = ('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii')
TOK = re.compile(r'^(\d{1,2})?((?:\([a-h]\))?)((?:\((?:i|ii|iii|iv|v|vi|vii|viii)\))?)$')
BACK = re.compile(r'Assessment Objective|AO1|Exemplar|Appendix|BLANK PAGE|Summary of updates|Version', re.I)


def norm(label):
    return label.replace(' ', '')


def hrules(page):
    """Horizontal table rules: y positions where horizontal strokes cover most of the table width."""
    W = page.rect.width
    segs = []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 1 and abs(a.x - b.x) > 3:
                    segs.append(((a.y + b.y) / 2, min(a.x, b.x), max(a.x, b.x)))
            elif it[0] == 're':
                r = it[1]
                if r.width < 3:
                    continue
                if r.height < 2.5:
                    segs.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
                else:
                    segs.append((r.y0, r.x0, r.x1)); segs.append((r.y1, r.x0, r.x1))
    segs.sort()
    groups = []
    for y in segs:
        if groups and abs(groups[-1][-1][0] - y[0]) < 1.6:
            groups[-1].append(y)
        else:
            groups.append([y])
    out = []
    for g in groups:
        ivs = sorted((a, b) for _, a, b in g)
        cover, cur = 0, None
        for a, b in ivs:
            if cur and a <= cur[1] + 2:
                cur = (cur[0], max(cur[1], b))
            else:
                if cur:
                    cover += cur[1] - cur[0]
                cur = (a, b)
        cover += cur[1] - cur[0]
        if cover > 0.5 * W:
            out.append((sum(s[0] for s in g) / len(g), min(a for a, _ in ivs), max(b for _, b in ivs)))
    return out


def markers(path, units):
    """Ordered list of (page_index, y_top_of_row, label) for scheme rows whose printed label is a unit
    label or a parent of one. Stops at back matter or when labels go backwards."""
    labels = [norm(u) for u in units]
    parents = set()
    for l in labels:
        m = re.match(r'(\d+)((?:\([a-h]\))?)((?:\([ivx]+\))?)', l)
        parents.add(m[1]); parents.add(m[1] + m[2])
    valid = set(labels) | parents
    order = {}
    for i, l in enumerate(labels):
        order.setdefault(l, i)
        m = re.match(r'(\d+)((?:\([a-h]\))?)', l)
        order.setdefault(m[1] + m[2], i); order.setdefault(m[1], i)
    doc = fitz.open(path)
    out, pages = [], {}
    cur_q = cur_l = None
    last_order = -1
    last_o = -1
    qnums = [re.match(r'\d+', l)[0] for l in labels]

    def nextq(o):
        for k in range(max(o, 0), len(qnums)):
            if qnums[k] != (qnums[o] if o >= 0 else None):
                return qnums[k]
        return None
    started = False
    for pno, page in enumerate(doc):
        W, H = page.rect.width, page.rect.height
        words = page.get_text('words')
        text = page.get_text()
        head = [w for w in words if w[4] == 'Question' and w[0] < 0.2 * W]
        if not head and not started:
            continue
        htop = head[0][1] + 3 if head else 0.075 * H
        rules = hrules(page)
        bottoms = [w[3] + 2 for w in words if w[3] < 0.93 * H and w[1] > htop and 0.05 * W < w[0] < 0.95 * W]
        pages[pno] = {'rules': rules, 'head': htop, 'W': W, 'H': H, 'bottoms': [max(bottoms)] if bottoms else []}
        before = len(out)
        lines = collections.defaultdict(list)
        for w in words:
            if w[0] < 0.21 * W and w[1] > htop:
                lines[round(w[1] / 4)].append(w)
        for key in sorted(lines):
            ws = sorted(lines[key], key=lambda w: w[0])
            if ws[0][0] > 0.125 * W and not (ws[0][0] < 0.155 * W and re.fullmatch(r'\((?:[a-h]|i|ii|iii|iv|v|vi)\)', ws[0][4])):
                continue
            s, keep = '', []
            for w in ws:
                if TOK.match(s + w[4]) and (not keep or w[0] - keep[-1][2] < 0.06 * W):
                    s += w[4]; keep.append(w)
                else:
                    break
            ws = keep or ws
            m = TOK.match(s)
            if not m or not s:
                continue
            q, l, r = m[1], m[2], m[3]
            if q:
                opts = [q + l + r]
            elif l:
                opts = [c + l + r for c in (cur_q, nextq(last_o)) if c]
            elif r:
                opts = [c + (cur_l or '') + r for c in (cur_q,) if c]
            else:
                continue
            opts = [o for o in opts if o in valid]
            if not opts:
                continue
            lab = ([o for o in opts if order[o] >= last_o] or opts)[0]
            o = order[lab]
            if last_o <= o <= last_o + 8:
                last_o = o
            started = True
            mm = re.match(r'(\d+)((?:\([a-h]\))?)', lab)
            cur_q, cur_l = mm[1], mm[2] or None
            y = (ws[0][1] + ws[0][3]) / 2 - 1
            above = [ru[0] for ru in rules if ru[0] <= y + 1]
            top = max(above) if above else htop
            out.append((pno, top, lab, o))
            pages[pno]['raw'] = True
        if started and len(out) == before and re.search(
                r'Assessment Objectives? grid|Exemplar|Summary of updates|Appendix|Blank Page', text, re.I):
            pages.pop(pno, None)
    doc.close()
    # keep the longest non-decreasing run of labels: drops stray numbers and later grids
    n = len(out)
    best, prev = [1] * n, [-1] * n
    for i in range(n):
        for j in range(i):
            if out[j][3] <= out[i][3] and best[j] + 1 > best[i]:
                best[i], prev[i] = best[j] + 1, j
    i = max(range(n), key=lambda k: best[k]) if n else -1
    chain = []
    while i >= 0:
        chain.append(out[i]); i = prev[i]
    chain.reverse()
    result = []
    for m in chain:
        if result and result[-1][2] == m[2]:
            continue
        result.append(m[:3])
    return result, pages


def regions_for(label, mk, pages, units):
    """Scheme regions for a unit: its marker rows (and descendants') until the next foreign marker."""
    lab = norm(label)
    own = lambda l: l == lab or l.startswith(lab) or lab.startswith(l) and l != lab and False
    idx = [i for i, m in enumerate(mk) if m[2] == lab or (m[2].startswith(lab) and m[2] != lab)]
    if not idx:
        # parent row only (e.g. scheme printed for 3(a) covering (a)(i),(a)(ii))
        return None
    i0 = idx[0]
    j = i0
    while j + 1 < len(mk) and (mk[j + 1][2] == lab or mk[j + 1][2].startswith(lab)):
        j += 1
    start = mk[i0]
    end = mk[j + 1] if j + 1 < len(mk) else None
    regs = []
    p = start[0]
    y0 = start[1]
    last_page = max(pages)
    while True:
        info = pages.get(p)
        if info is None:
            break
        rules = [r for r in info['rules'] if r[0] > info['head']]
        x0 = min((r[1] for r in rules), default=0.05 * info['W']); x1 = max((r[2] for r in rules), default=0.95 * info['W'])
        if end and end[0] == p:
            y1 = end[1]
            if y1 - y0 > 2:
                regs.append((p, x0, y0, x1, y1))
            break
        y1 = max([r[0] for r in rules] + [b for b in info.get('bottoms', [])], default=0.92 * info['H'])
        if y1 - y0 > 2:
            regs.append((p, x0, y0, x1, y1))
        if end is None:
            # last unit: continue only onto immediately following scheme pages before any marker
            nxt = p + 1
            if nxt in pages and not pages[nxt].get('raw'):
                p = nxt; y0 = pages[nxt]['head']
                # header row bottom: first rule below the header word
                hr = [r[0] for r in pages[nxt]['rules'] if r[0] > pages[nxt]['head']]
                y0 = hr[0] if hr else y0
                continue
            break
        p += 1
        if p not in pages:
            break
        hr = [r[0] for r in pages[p]['rules'] if r[0] > pages[p]['head']]
        y0 = hr[0] if hr else pages[p]['head']
    out = []
    for p, x0, y0, x1, y1 in regs:
        W, H = pages[p]['W'], pages[p]['H']
        out.append({'page': p + 1, 'bbox': [round(max(0, x0 - 2) / W, 7), round(max(0, y0 - 1) / H, 7),
                                            round(min(W, x1 + 2) / W, 7), round(min(H, y1 + 1) / H, 7)]})
    return out


def trim(path, regions):
    """Cut trailing blank space and the page number from scheme regions."""
    doc = fitz.open(path)
    out = []
    for r in regions:
        pg = doc[r['page'] - 1]
        W, H = pg.rect.width, pg.rect.height
        a, b, c, e = r['bbox']
        ws = [w for w in pg.get_text('words') if b * H - 1 <= w[1] and w[3] <= e * H + 1 and a * W <= w[0] <= c * W
              and not (re.fullmatch(r'\d{1,2}', w[4]) and 0.4 * W < w[0] < 0.6 * W and w[1] > 0.85 * H)]
        if not ws:
            continue
        bottom = max(w[3] for w in ws) + 3
        rules = [y for y, _, _ in hrules(pg) if bottom - 3 <= y <= bottom + 14]
        bottom = min(rules) + 1 if rules else bottom
        out.append({'page': r['page'], 'bbox': [a, b, c, round(min(e, bottom / H), 7)]})
    doc.close()
    return out or regions

"""Find printed material between parts of OCR maths questions, and clipped tops/bottoms of part crops."""
import re
import fitz, numpy as np

TOP, BOTTOM = 0.066, 0.935
SCALE = 1.5


class Pages:
    def __init__(self, path):
        self.doc = fitz.open(path)
        self.cache = {}

    def ink(self, page):
        """Per-row ink flags for a 1-based page (content x range only)."""
        if page not in self.cache:
            pg = self.doc[page - 1]
            pix = pg.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), colorspace=fitz.csGRAY)
            a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
            x0, x1 = int(0.04 * pix.width), int(0.96 * pix.width)
            rows = (a[:, x0:x1] < 170).sum(axis=1) >= 2
            self.cache[page] = rows
        return self.cache[page]


def rows_of(pages, page, y0, y1):
    ink = pages.ink(page)
    n = len(ink)
    return ink, int(round(y0 * n)), int(round(y1 * n)), n


def fix_clip(pages, region, limit=0.035):
    """Extend a region whose top or bottom edge cuts through ink, to the next blank row."""
    p, (a, b, c, d) = region['page'], region['bbox']
    ink = pages.ink(p); n = len(ink)
    t, u = int(b * n), int(d * n)
    nt, nu = t, u
    if 0 < t < n and ink[t] and ink[t - 1]:
        while nt > 0 and ink[nt - 1] and t - nt < limit * n and nt / n > TOP:
            nt -= 1
    if 0 < u < n - 1 and ink[u - 1] and ink[u]:
        while nu < n - 1 and ink[nu] and nu - u < limit * n and nu / n < BOTTOM:
            nu += 1
    if (nt, nu) == (t, u):
        return region, False
    nb = round(min(b, (nt - 2) / n), 7)
    nd = round(max(d, (nu + 2) / n), 7)
    return {'page': p, 'bbox': [a, nb, c, nd]}, True


def blocks(pages, page, y0, y1):
    """Ink blocks between two fractions of a page, inside the content zone."""
    ink = pages.ink(page); n = len(ink)
    lo, hi = max(int(y0 * n) + 1, int(TOP * n)), min(int(y1 * n) - 1, int(BOTTOM * n))
    out, start, blank = [], None, 0
    for i in range(lo, hi):
        if ink[i]:
            if start is None:
                start = i
            last = i; blank = 0
        elif start is not None:
            blank += 1
            if blank > 0.012 * n:
                out.append((start, last)); start = None
    if start is not None:
        out.append((start, last))
    return [(s / n, e / n) for s, e in out if (e - s) >= 0.006 * n]


def band_segments(pages, prev, nxt, total_pages):
    """Regions of printed material between region prev's bottom and region nxt's top."""
    segs = []
    spans = []
    if prev['page'] == nxt['page']:
        spans.append((prev['page'], prev['bbox'][3], nxt['bbox'][1]))
    else:
        spans.append((prev['page'], prev['bbox'][3], 1.0))
        for p in range(prev['page'] + 1, nxt['page']):
            spans.append((p, 0.0, 1.0))
        spans.append((nxt['page'], 0.0, nxt['bbox'][1]))
    for p, y0, y1 in spans:
        if not (0 < p <= total_pages):
            continue
        bl = blocks(pages, p, y0, y1)
        if not bl:
            continue
        txt = pages.doc[p - 1].get_text('text', clip=fitz.Rect(0, bl[0][0] * pages.doc[p - 1].rect.height,
                                                                 pages.doc[p - 1].rect.width, bl[-1][1] * pages.doc[p - 1].rect.height))
        clean = ' '.join(txt.split())
        if re.fullmatch(r'(?:Turn over|BLANK PAGE|PLEASE DO NOT WRITE ON THIS PAGE|\s|\d)*', clean, re.I):
            continue
        segs.append({'page': p, 'bbox': [prev['bbox'][0], round(max(0, bl[0][0] - 0.004), 7),
                                         prev['bbox'][2], round(min(1, bl[-1][1] + 0.004), 7)], 'text': clean[:200]})
    return segs



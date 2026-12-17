"""Source-coordinate question and mark-scheme regions for Pearson Edexcel A-level PDFs.

Generic over 9CH0, 9BI0, 9PS0, 9ST0, 9FR0, 9GN0 and 9MU0, which all close every question
with "(Total for Question N = M marks)". A question's region runs from the end of the
previous question (or the first content page) to its total line; blank pages and the
page furniture (side margins, barcode footer) are excluded. Mark-scheme regions run from
the first left-column reference to question N to the first reference to the next
question. Images are always source pixels: text is read only for tagging and previews.
"""
import hashlib
import io
import json
from pathlib import Path
import re

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image

TOTAL = re.compile(r'(?:\(|^)\s*Total\s+(?:Marks?\s+)?for\s+Question\s+(\d{1,2})\s*(?:[=:]|is)\s*(\d{1,3})\s*marks?\s*\)', re.I)
FOOTER = re.compile(r'^\*?[A-Z]\d{5}[A-Z]?\d*\*?$|^Turn$|^over$|^\*?P\d{5}', re.I)
SCHEME_REF = re.compile(r'^\*?Q?(\d{1,2})(?:\s*\(?[a-h]\)?|\s*\(?[ivx]+\)?)*\*?$')
MARGIN, SCALE = 34, 1.6
SCHEME_REGION_REVIEWS = json.loads(Path(__file__).with_name('alevel_scheme_region_reviews.json').read_text())


def _objects(page):
    return page.chars + page.images + page.rects + page.lines + page.curves


def _band(page, lo, hi, footer):
    """Tight vertical extent of real content in [lo, hi), ignoring side margins and footer."""
    w = page.width
    tops, bottoms = [], []
    for o in _objects(page):
        if o['top'] >= hi or o['bottom'] <= lo or o['top'] >= footer:
            continue
        if o.get('x1', w) < MARGIN or o.get('x0', 0) > w - MARGIN:
            continue
        if o.get('object_type') == 'char' and not o.get('upright', True):
            continue
        if o.get('object_type') in ('rect', 'line') and (o['x1'] - o['x0']) > w * 0.95 and (o['bottom'] - o['top']) > page.height * 0.8:
            continue  # page border
        tops.append(max(lo, o['top'])); bottoms.append(min(hi, footer, o['bottom']))
    if not tops:
        return None
    return min(tops), max(bottoms)


def _footer_top(page, words):
    low = [x for x in words if x['top'] > page.height - 90 and FOOTER.match(x['text'])]
    return min((x['top'] for x in low), default=page.height - 36) - 3


def _lines(words):
    rows = []
    for x in sorted(words, key=lambda x: (round(x['top']), x['x0'])):
        if rows and abs(rows[-1][0] - x['top']) < 3:
            rows[-1][1].append(x)
        else:
            rows.append([x['top'], [x]])
    return [(t, ' '.join(y['text'] for y in sorted(ws, key=lambda y: y['x0'])), max(y['bottom'] for y in ws)) for t, ws in rows]


def questions(path):
    """[{number, marks, regions:[{page, bbox}], text}] in paper order; page numbers are 1-based."""
    out = []
    with pdfplumber.open(path) as doc:
        pages = []
        for p in doc.pages:
            ws = [x for x in p.extract_words(keep_blank_chars=False) if x.get('upright', True) and MARGIN < x['x0'] < p.width - MARGIN]
            text = ' '.join(x['text'] for x in ws)
            pages.append((p, ws, _footer_top(p, ws), re.search(r'BLANK\s+PAGE', text) and len(ws) < 40))
        expected, start = 1, (1, 30.0)
        for pi in range(1, len(pages)):
            p, ws, footer, blank = pages[pi]
            if blank:
                continue
            for top, line, bottom in _lines(ws):
                m = TOTAL.search(line)
                if not m or int(m.group(1)) != expected:
                    continue
                regions, text = [], []
                for qi in range(start[0], pi + 1):
                    q, qws, qfoot, qblank = pages[qi]
                    if qblank:
                        continue
                    lo = start[1] if qi == start[0] else 30.0
                    hi = bottom + 3 if qi == pi else qfoot
                    band = _band(q, lo, hi, qfoot)
                    if not band or band[1] - band[0] < 8 or not any(lo <= x['top'] and x['bottom'] <= hi for x in qws):
                        continue
                    a, b = max(lo, band[0] - 5), min(hi, band[1] + 5)
                    regions.append({'page': qi + 1, 'bbox': [MARGIN / q.width, a / q.height, 1 - MARGIN / q.width, b / q.height]})
                    text.append(' '.join(x['text'] for x in qws if a <= x['top'] < b))
                out.append({'number': expected, 'marks': int(m.group(2)), 'regions': regions, 'text': ' '.join(text)})
                expected += 1
                start = (pi, bottom + 3)
        cover = ' '.join(x['text'] for x in pages[0][1])
    return out, cover


def scheme(path, numbers, *, paper_id=None):
    """Map question numbers to scheme regions, preferring reviewed boundaries when available."""
    review = SCHEME_REGION_REVIEWS.get(paper_id)
    if review and hashlib.sha256(Path(path).read_bytes()).hexdigest() != review['source_sha256']:
        raise ValueError(f'Mark scheme differs from the reviewed Pearson PDF: {paper_id}')

    with pdfplumber.open(path) as doc:
        pages = [(p, [x for x in p.extract_words() if x.get('upright', True)]) for p in doc.pages]
        found, want = [], sorted(numbers)
        idx = 0
        for pi, (p, ws) in enumerate(pages):
            if pi < 1:
                continue
            for x in sorted(ws, key=lambda x: (x['top'], x['x0'])):
                if idx >= len(want) or x['x0'] > p.width * 0.22 or x['x0'] < 15:
                    continue
                m = SCHEME_REF.match(x['text'])
                if not m:
                    continue
                n = int(m.group(1))
                if n == want[idx] or (idx + 1 < len(want) and n == want[idx + 1] and found):
                    while want[idx] != n:
                        idx += 1
                    head = [h['top'] for h in ws if h['text'] in ('Question', 'Qu', 'Q') and h['x0'] < p.width * 0.22
                            and 0 < x['top'] - h['top'] < 40]
                    found.append((n, pi, (min(head) if head else x['top']) - 4)); idx += 1
        out = {}
        for i, (n, pi, top) in enumerate(found):
            ep, ey = (found[i + 1][1], found[i + 1][2]) if i + 1 < len(found) else (len(pages) - 1, 1e9)
            regions = []
            for qi in range(pi, ep + 1):
                p, ws = pages[qi]
                foot = _footer_top(p, ws) if p.height > p.width else p.height - 20
                lo = top if qi == pi else 20
                hi = min(ey, foot) if qi == ep else foot
                band = _band(p, lo, hi, foot)
                if not band or band[1] - band[0] < 8:
                    continue
                regions.append({'page': qi + 1, 'bbox': [12 / p.width, max(0, band[0] - 4) / p.height,
                                                         1 - 12 / p.width, min(p.height, band[1] + 4) / p.height]})
            if regions:
                out[n] = regions
        if review:
            for number, regions in review['questions'].items():
                if int(number) in numbers:
                    out[int(number)] = regions
        return out


class Renderer:
    def __init__(self, path):
        self.doc = pdfium.PdfDocument(path)
        self.cache = {}

    def page(self, n):
        if n not in self.cache:
            self.cache[n] = self.doc[n - 1].render(scale=SCALE).to_pil().convert('RGB')
        return self.cache[n]

    def crop(self, regions, *, preserve_color=False):
        parts = []
        for r in regions:
            im = self.page(r['page'])
            W, H = im.size
            x0, y0, x1, y1 = r['bbox']
            parts.append(im.crop((round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H))))
        width = max(p.width for p in parts)
        gap = 14
        if sum(p.height for p in parts) > 15000:
            raise ValueError('crop too tall')
        out = Image.new('RGB', (width, sum(p.height for p in parts) + gap * (len(parts) - 1)), 'white')
        y = 0
        for p in parts:
            out.paste(p, (0, y)); y += p.height + gap
        if not preserve_color and _greyish(out):
            out = out.convert('L')
        buf = io.BytesIO()
        out.save(buf, 'WEBP', lossless=True, method=6)
        return buf.getvalue()


def _greyish(im):
    small = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
    return all(max(px) - min(px) < 24 for px in small.getdata())

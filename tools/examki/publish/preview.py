"""Preview shadow questions with their figures, as the site will show them.

    python3 tools/examki/publish/preview.py OUT_DIR UNIT_OR_SHADOW_PREFIX [...] [--ms] [--no-shots] [--sheets]

Writes OUT_DIR/preview.html and one PNG per shadow (OUT_DIR/<shadow_id>.png) for checking by eye.
--sheets writes instead one contact sheet per unit (OUT_DIR/<unit_id>.sheet.png): the figures of all
its shadows side by side at their on-screen size, which is much cheaper to look at.
Figures that fail to draw are listed with their error; placement warnings are printed.
"""

from __future__ import annotations

import base64
import glob
import json
import os
import re
import subprocess
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)

from figures import F, load_all  # noqa: E402
from layout import context_for, mark_scheme_html  # noqa: E402
from render import question_html  # noqa: E402
from typeset import esc  # noqa: E402


def unit_id(shadow_id):
    return re.sub(r'_S\d+$', '', shadow_id)


def iter_shadows(prefixes):
    for path in sorted(glob.glob(os.path.join(ROOT, 'data/examki/shadows/*.json'))):
        if '.blind-' in os.path.basename(path):
            continue
        for unit in json.load(open(path)):
            for k, sh in enumerate(unit.get('shadows') or [], 1):
                if any(sh['shadow_id'].startswith(p) for p in prefixes):
                    from build import fixed  # the same corrections the build applies
                    yield unit, fixed(sh), k


def draw(registry, sh, k):
    fn = registry.get(unit_id(sh['shadow_id']))
    if not fn:
        return [], None
    try:
        figs = fn(sh, k) or []
        for f in figs:
            if not isinstance(f, F):
                raise TypeError(f'drawing returned {type(f).__name__}, not F')
        return figs, None
    except Exception:  # noqa: BLE001
        return [], traceback.format_exc(limit=4)


def main(argv):
    shots = '--no-shots' not in argv
    with_ms = '--ms' in argv
    args = [a for a in argv if not a.startswith('--')]
    out_dir, prefixes = args[0], args[1:]
    os.makedirs(out_dir, exist_ok=True)
    registry = load_all(strict=False)
    css = ''.join(f'<link rel="stylesheet" href="file://{ROOT}/css/{n}.css">' for n in ('base', 'components', 'exam-type'))
    html = [f'<!doctype html><html><head><meta charset="utf-8">{css}<style>body{{padding:16px;width:780px;background:#f6f3ec}}'
            '.item{margin:0 0 18px;padding:4px} .sid{font:12px monospace;color:#555} .err{color:#b00;font:12px monospace;white-space:pre-wrap}</style></head><body>']
    ids = []
    sheets = {}
    for unit, sh, k in iter_shadows(prefixes):
        figs, err = draw(registry, sh, k)
        sheets.setdefault(unit_id(sh['shadow_id']), []).append((k, figs, err))

        def src_for(f, _i):
            data, w, h = f.img
            return f'src="data:image/webp;base64,{base64.b64encode(data).decode()}" width="{round(w * f.scale)}" height="{round(h * f.scale)}"'

        ctx = context_for(sh['question_text'])
        body, warnings = question_html(sh, figs, src_for, ctx)
        qnum = re.search(r'_Q(\d+)_', sh['shadow_id']).group(1).lstrip('0')
        notes = ''.join(f'<div class="err">{esc(w)}</div>' for w in warnings) + (f'<div class="err">{esc(err)}</div>' if err else '')
        for w in warnings:
            print(f'{sh["shadow_id"]}: {w}')
        if err:
            print(f'{sh["shadow_id"]}: ERROR\n{err}')
        ms = f'<div class="ms" style="margin-top:8px"><div class="qcontent">{mark_scheme_html(sh, qnum, [], ctx)}</div></div>' if with_ms else ''
        safe = sh['shadow_id']
        ids.append(safe)
        html.append(f'<div class="item" id="{safe}"><div class="sid">{safe}</div>{notes}<div class="qcontent"><div class="xq xq--numbered">'
                    f'<span class="xq-num">{qnum}.</span>{body}</div></div>{ms}</div>')
    html.append('</body></html>')
    page = os.path.join(os.path.abspath(out_dir), 'preview.html')
    open(page, 'w').write(''.join(html))
    print(f'{len(ids)} shadow(s) -> {page}')
    if '--sheets' in argv:
        for uid, items in sheets.items():
            contact_sheet(os.path.join(out_dir, f'{uid}.sheet.png'), items)
        print(f'{len(sheets)} contact sheet(s) in {out_dir}')
        return
    if shots and ids:
        subprocess.run(['node', os.path.join(HERE, 'shoot.cjs'), page, os.path.abspath(out_dir), *ids], check=True)


def contact_sheet(path, items):
    import io

    from PIL import Image, ImageDraw
    tiles = []
    for k, figs, err in items:
        for i, f in enumerate(figs):
            if f.img:
                im = Image.open(io.BytesIO(f.img[0])).convert('L')
                w, h = round(f.img[1] * f.scale), round(f.img[2] * f.scale)
                tiles.append((f'S{k} fig {i + 1}' + (' [NOT accurately drawn]' if f.na else '') + (f' [{f.caption}]' if f.caption else ''),
                              im.resize((max(w, 1), max(h, 1)), Image.LANCZOS)))
            elif f.html:
                tiles.append((f'S{k} fig {i + 1}: HTML table', Image.new('L', (200, 30), 235)))
        if err:
            tiles.append((f'S{k}: ERROR {err.strip().splitlines()[-1][:60]}', Image.new('L', (300, 30), 200)))
        if not figs and not err:
            tiles.append((f'S{k}: no figures', Image.new('L', (160, 20), 245)))
    pad, top = 16, 18
    width = min(1700, sum(t.width + pad for _, t in tiles) + pad)
    rows, row, x = [], [], pad
    for label, im in tiles:
        if row and x + im.width > width:
            rows.append(row)
            row, x = [], pad
        row.append((label, im))
        x += im.width + pad
    rows.append(row)
    height = sum(max(im.height for _, im in r) + top + pad for r in rows if r) + pad
    sheet = Image.new('L', (max(width, 200), height), 255)
    draw_ = ImageDraw.Draw(sheet)
    y = pad
    for r in rows:
        x = pad
        for label, im in r:
            draw_.text((x, y), label, fill=90)
            sheet.paste(im, (x, y + top))
            draw_.rectangle([x - 1, y + top - 1, x + im.width, y + top + im.height], outline=215)
            x += im.width + pad
        y += max((im.height for _, im in r), default=0) + top + pad
    sheet.save(path)


if __name__ == '__main__':
    main(sys.argv[1:])

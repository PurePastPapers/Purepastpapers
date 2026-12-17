"""EDX 1MA1 November 2023 Paper 3H: Q4 number line, Q8 cube, Q9 line L, Q12 reflex sector, Q13 cumulative frequency graph."""

import math
import re

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_1MA1_2023_NOVEMBER_3H_'


@fig(P + 'Q04_U01')
def q04_number_line(sh, k):
    spec = sh['figures'][0]
    lo, hi = spec['min'], spec['max']
    a, b = spec['ends']
    assert lo == -5 and hi == 5 and a['at'] < b['at']
    for e in (a, b):
        assert e['circle'] in ('open', 'solid')
    img = fl.number_line(lo, hi, marks=[{'at': a['at'], 'open': a['circle'] == 'open', 'to': b['at'],
                                         'to_open': b['circle'] == 'open'}])
    desc = lambda e: f"{e['circle']} circle at {e['at']}"
    return [F(img, after='Here is their answer', alt=f"A number line from {lo} to {hi} marked with whole numbers. A {desc(a)}, a {desc(b)}, "
                       f"and a straight line joining the two circles.")]


@fig(P + 'Q08_U01')
def q08_cube(sh, k):
    g = fl.Geo(-0.2, 1.8, -0.2, 1.7, scale=95)
    fl.draw_cuboid(g, 1, 1, 1)
    return [F(g.save(), na=True, alt='A solid cube resting on one face, drawn in oblique view with the hidden edges dashed.')]


@fig(P + 'Q09_U01')
def q09_line(sh, k):
    pts = sh['figures'][0]['points']
    (x1, y1), (x2, y2) = pts
    assert x1 == 0
    m = (y2 - y1) / (x2 - x1)
    c = y1
    t = sh.get('question_text_before_fixes', sh['question_text'])
    assert f'(0, {c})' in t and f'({x2}, {y2})'.replace('-', '−') in t.replace('-', '−')
    xmin, xmax, ymin, ymax = -3, 5, -5, 6
    p = fl.Plot(xmin, xmax, ymin, ymax, unit_px=28)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    # draw the line over the part of the grid it crosses, ending on whole-number grid points
    xs = [x for x in range(xmin, xmax + 1) if ymin <= m * x + c <= ymax]
    p.line((xs[0], m * xs[0] + c), (xs[-1], m * xs[-1] + c))
    lx = min((x for x in xs if x >= 1), key=lambda x: abs(m * x + c - 2.5))
    p.text((lx + 0.3, m * lx + c), 'L', ha='left')
    return [F(p.save(), alt=f'A coordinate grid with x from {xmin} to {xmax} and y from {ymin} to {ymax}. A straight line labelled L '
                            f'passes through ({x1}, {y1}) on the y-axis and through ({x2}, {y2}).')]


@fig(P + 'Q12_U01')
def q12_sector(sh, k):
    t = sh['question_text']
    r = float(re.search(r'radius ([\d.]+) cm', t).group(1))
    area = float(re.search(r'area of the shaded sector is ([\d.]+) cm', t).group(1))
    x = area * 360 / (math.pi * r * r)
    assert 180 < x < 360
    gap = 360 - x
    t1, t2 = 270 + gap / 2, 630 - gap / 2
    R = 3.0
    g = fl.Geo(-R - 0.5, R + 0.5, -R * math.cos(math.radians(gap / 2)) - 0.6, R + 0.4, scale=60)
    O = (0, 0)
    g.sector(O, R, t1, t2, fill=fl.SHADE)
    Q = (R * math.cos(math.radians(t1)), R * math.sin(math.radians(t1)))
    Pp = (R * math.cos(math.radians(t2)), R * math.sin(math.radians(t2)))
    g.dot(O, size=3)
    g.arc(O, 0.55, t1, t2, lw=fl.LW_THIN)
    g.text((0, 0.8), 'x', size=fl.FS)
    g.label(O, 'O', direction=(0, -1), px=13)
    g.label(Pp, 'P', away=O)
    g.label(Q, 'Q', away=O)
    g.side(O, Q, f'{r:g} cm', away=Pp)
    return [F(g.save(), na=True, alt=f'A shaded sector POQ of a circle with centre O and radius {r:g} cm. The reflex angle POQ at O, '
                                     f'inside the shaded sector, is marked x.')]


def _parse_points(text):
    m = re.search(r'through these points \(([^)]*)\): (.*)\]', text)
    pts = [(float(a), float(b)) for a, b in re.findall(r'\(([\d.]+), ([\d.]+)\)', m.group(2))]
    return m.group(1), pts


@fig(P + 'Q13_U01', P + 'Q13_U02', P + 'Q13_U03', P + 'Q13_U04')
def q13_cf(sh, k):
    t = sh.get('question_text_before_fixes', sh['question_text'])
    unit, pts = _parse_points(t)
    total = int(re.search(r'(?:grew|timed) (\d+) ', t).group(1))
    assert pts[-1][1] == total and all(b[1] >= a[1] for a, b in zip(pts, pts[1:]))
    if 'seconds' in unit:
        xl = 'Time (seconds)'
    else:
        xl = 'Height (cm)'
    xmax = pts[-1][0]
    xmax = math.ceil(xmax / 25) * 25 if xmax <= 200 else math.ceil(xmax / 50) * 50
    xmaj = 25 if xmax <= 125 else 50
    xmin_ = 10 if xmaj == 50 else 5
    ymaj = 10 if total <= 60 else 20
    ymin_ = ymaj / 5
    p = fl.Plot(0, xmax, 0, total, width_px=470, height_px=380)
    p.grid(xmaj, ymaj, xmin_, ymin_)
    p.box_axes(xl, 'Cumulative frequency', x_ticks=range(0, int(xmax) + 1, xmaj), y_ticks=range(0, total + 1, ymaj))
    p.smooth(pts)
    return [F(p.save(), alt=f'A cumulative frequency graph on graph paper. The horizontal axis is {xl.lower()} from 0 to {xmax:g} '
                            f'in steps of {xmaj}; the vertical axis is cumulative frequency from 0 to {total} in steps of {ymaj}. '
                            f'A smooth curve rises from {pts[0][1]:g} at {pts[0][0]:g} to {total} at {pts[-1][0]:g}.')]


text_fix(P + 'Q04_U01', (r'\[Number line[^\n]*\]', 'Here is their answer.'))
text_fix(P + 'Q09_U01', (r'\[The line L is drawn[^\n]*\]', '[Diagram: the line L on a coordinate grid.]'))
text_fix([P + 'Q13_U01', P + 'Q13_U02', P + 'Q13_U03', P + 'Q13_U04'],
         (r'\n*\[The cumulative frequency graph is a smooth curve[^\n]*\]\n*', '\n\n'))

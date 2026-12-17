"""Edexcel 1MA1 November 2023 Paper 1H: Q9 (ratio grid), Q11 (box plot), Q15 (distance-time), Q19 (sine graph), Q20 (triangle)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_1MA1_2023_NOVEMBER_1H_'


def _spec(sh, typ):
    return next(f for f in sh['figures'] if f['type'] == typ)


@fig(P + 'Q09_U01')
def ratio_grid(sh, k):
    f = _spec(sh, 'grid')
    t = sh['question_text']
    m = re.search(r'= (\d+) : (\d+)', t)
    a, b = int(m.group(1)), int(m.group(2))
    (_, xmax), (_, ymax) = f['x_range'], f['y_range']
    assert a <= xmax and b <= ymax, 'the ratio point must lie on the grid'
    p = fl.Plot(0, xmax, 0, ymax, unit_px=30 if ymax <= 8 else 26)
    p.grid(1, 1, 0.2, 0.2)
    p.cross_axes(1, 1, x_label='x', y_label='y', y_every=1 if ymax <= 10 else 2)
    p.text((xmax / 2, -p.px_y(44)), f['x_label'].capitalize(), va='top', raw=False)
    p.text((-p.px_x(36), ymax / 2), f['y_label'].capitalize(), ha='right', raw=False)
    alt = (f'Blank graph paper with x-axis "{f["x_label"]}" from 0 to {xmax} and y-axis "{f["y_label"]}" from 0 to {ymax}, '
           f'with grid squares of 1 unit divided into fifths.')
    return [F(p.save(), alt=alt)]


def _step(lo, hi):
    for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500):
        if (hi - lo) % s == 0 and (hi - lo) / s <= 10:
            return s
    raise ValueError


@fig(P + 'Q11_U01')
def box_blank(sh, k):
    f = _spec(sh, 'box_plot')
    lo, hi = f['axis']
    q1, q3 = f['box']
    t = sh['question_text']
    label = re.search(r'horizontal axis, (.+?), from', t).group(1)
    assert lo < q1 < q3 < hi
    s = _step(lo, hi)
    p = fl.Plot(lo, hi, 0, 3, width_px=470, height_px=190)
    p.grid(s, 1, s / 5, 0.2)
    p.box_axes(label, '', x_ticks=range(lo, hi + 1, s))
    p.poly([(q1, 1), (q3, 1), (q3, 2), (q1, 2)], fill='white')
    alt = (f'An incomplete box plot on graph paper. Horizontal axis: {label}, from {lo} to {hi} in steps of {s}. '
           f'A rectangle is drawn from {q1} to {q3}, with no median line and no whiskers.')
    return [F(p.save(), alt=alt)]


@fig(P + 'Q15_U01')
def dist_time(sh, k):
    f = _spec(sh, 'line_graph')
    pts = f['points']
    t = sh.get('question_text_before_fixes', sh['question_text'])
    for tt, dd in re.findall(r't = (\d+): d = (\d+)', t):
        assert [float(tt), float(dd)] in [[float(a), float(b)] for a, b in pts]
    tmax = max(x for x, _ in pts)
    dmax = max(y for _, y in pts)
    ys = 20 if dmax > 100 else 10
    ytop = int(math.ceil(dmax / ys) * ys)
    p = fl.Plot(0, tmax, 0, ytop, width_px=460, height_px=380)
    p.grid(1, ys, 0.2, ys / 5)
    p.box_axes('Time (seconds)', 'Distance (metres)', x_ticks=range(0, int(tmax) + 1), y_ticks=range(0, ytop + 1, ys))
    p.smooth(pts)
    alt = (f'A distance-time graph on graph paper. Horizontal axis: Time (seconds), 0 to {tmax:g}. Vertical axis: Distance '
           f'(metres), 0 to {ytop} in steps of {ys}. A smooth curve rises from (0, 0), getting steeper, to ({pts[-1][0]:g}, {pts[-1][1]:g}).')
    return [F(p.save(), alt=alt)]


@fig(P + 'Q19_U01')
def sine_graph(sh, k):
    f = _spec(sh, 'line_graph')
    pts = f['points']
    p = fl.Plot(-180, 180, -1.2, 1.2, width_px=520, height_px=250)
    p.grid(90, 1, 10, 0.1, y0=-1.2, y1=1.2)
    p.cross_axes(90, 1, x_label='x', y_label='y', x_every=1, y_every=1)
    p.smooth(pts)
    alt = ('Graph of y = sin x° on graph paper for x from −180 to 180. The x-axis is marked at −180, −90, 90 and 180 and the '
           'y-axis at −1 and 1. The curve passes through (−180, 0), (−90, −1), the origin O, (90, 1) and (180, 0).')
    return [F(p.save(), alt=alt)]


def _root(s):
    s = s.replace(' cm', '').strip()
    m = re.fullmatch(r'(\d*)√(\d+)', s)
    if m:
        return int(m.group(1) or 1) * math.sqrt(int(m.group(2)))
    return float(s)


@fig(P + 'Q20_U01')
def triangle(sh, k):
    f = _spec(sh, 'triangle')
    sd = f['sides']
    ab, bc, ac = (_root(sd[x]) for x in ('AB', 'BC', 'AC'))
    t = sh.get('question_text_before_fixes', sh['question_text'])
    for v in sd.values():
        assert v in t
    # angle at B from the cosine rule; B at the origin, A along the x-axis
    cosb = (ab ** 2 + bc ** 2 - ac ** 2) / (2 * ab * bc)
    ang = math.acos(cosb)
    B = np.array([0.0, 0.0])
    A = np.array([ab, 0.0])
    C = np.array([bc * math.cos(ang), bc * math.sin(ang)])
    g = fl.Geo(-1.5, ab + 1.5, -1.2, C[1] + 1.2, scale=32)
    g.poly([A, B, C])
    cen = (A + B + C) / 3
    for n, p_ in (('A', A), ('B', B), ('C', C)):
        g.label(p_, n, away=cen, px=12)
    g.side(A, B, sd['AB'], away=C, px=14)
    g.side(B, C, sd['BC'], away=A, px=14)
    g.side(A, C, sd['AC'], away=B, px=14)
    alt = f'Triangle ABC with AB = {sd["AB"]}, BC = {sd["BC"]} and AC = {sd["AC"]}.'
    return [F(g.save(), alt=alt, na=True)]


text_fix(P + 'Q15_U01',
         (r'The distance-time graph shows the distance \(d metres\) (\w+) t seconds after the start\.[^\n]*\n[^\n]*\n',
          r'Here is the distance-time graph for the distance (d metres) \1 t seconds after the start.\n'),
         (r'Use the table:[^\n]*\n', ''))
text_fix(P + 'Q19_U01',
         (r'Here is a table of values[^\n]*\n[^\n]*\n+The graph is the curve[^\n]*\n',
          'Here is the graph of y = sin x\u00b0 for \u2212180 \u2264 x \u2264 180\n'),
         (r'Use the table of values and the shape of the graph described above', 'Use the graph'))
text_fix(P + 'Q20_U01',
         (r'AB = [^\n]*\n', ''))

text_fix(P + 'Q09_U01', (r'\[Grid: [^\]]*\]\s*', ''))

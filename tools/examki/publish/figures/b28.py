"""Edexcel 9MA0 October 2020 Paper 31: Q1 four-event Venn diagram, Q2 scatter diagram, Q3 box and whisker plot."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig


@fig('EDX_9MA0_2020_OCTOBER_31_Q01_U01', 'EDX_9MA0_2020_OCTOBER_31_Q01_U02')
def four_event_venn(sh, k):
    t = sh['question_text']
    m = re.search(r'circle (\w) on the left, ellipse (\w) in the middle and circle (\w) on the right', t)
    L, M, R = m.groups()
    I = re.search(r'small circle (\w) is drawn completely inside', t).group(1)
    assert sorted([L, M, R, I]) == list('ABCD')
    num = r'([\d.]+|[pqrs])'
    def grab(pat):
        return re.search(pat + r': ' + num, t).group(1)
    v_l = grab(rf'in {L} but not in {I} or {M}')
    v_lm = grab(rf'in both {L} and {M}')
    v_m = grab(rf'in {M} only')
    v_mr = grab(rf'in both {M} and {R}')
    v_r = grab(rf'in {R} only')
    v_i = grab(rf'in {I}')
    v_o = grab(r'outside all the circles')
    g = fl.Geo(0, 12, 0, 6.4, scale=34)
    g.poly([(0, 0), (12, 0), (12, 6.4), (0, 6.4)])
    cl, rl = (3.0, 3.1), 2.3
    cr, rr = (9.0, 3.1), 2.3
    ce, we, he = (6.0, 3.6), 4.6, 2.8   # ellipse: overlaps both circles, clear of the inner circle
    ci, ri = (2.7, 2.0), 0.7
    g.circle(cl, rl)
    g.circle(cr, rr)
    g.ellipse(ce, we, he)
    g.circle(ci, ri)
    g.text((0.7, 5.75), 'ℰ', raw=True)
    g.text((cl[0] - 1.5, cl[1] + 2.0), L, ha='right')
    g.text((ce[0], ce[1] + he / 2 + 0.35), M)
    g.text((cr[0] + 1.6, cr[1] + 2.0), R, ha='left')
    g.text((ci[0] - 0.55, ci[1] + 1.05), I)
    g.text(ci, v_i)
    g.text((2.9, 3.9), v_l)
    g.text((4.35, 3.6), v_lm)
    g.text((6.0, 4.3), v_m)
    g.text((7.7, 3.6), v_mr)
    g.text((9.4, 2.6), v_r)
    g.text((6.0, 0.7), v_o)
    # sanity: numeric probabilities sum with unknowns to 1 only when all numbers are known; check they are valid
    for v in (v_l, v_lm, v_m):
        assert 0 < float(v) < 1
    alt = (f'Venn diagram in a rectangle with three overlapping or separate regions: circle {L} on the left, ellipse {M} in the middle, '
           f'circle {R} on the right. {L} and {M} overlap, {M} and {R} overlap, {L} and {R} do not overlap. A small circle {I} lies completely '
           f'inside {L} and does not touch {M}. Probabilities: in {L} but not {I} or {M}: {v_l}; in both {L} and {M}: {v_lm}; in {M} only: {v_m}; '
           f'in both {M} and {R}: {v_mr}; in {R} only: {v_r}; in {I}: {v_i}; outside all the circles: {v_o}.')
    return [F(g.save(), alt=alt)]


@fig('EDX_9MA0_2020_OCTOBER_31_Q02_U01')
def weather_scatter(sh, k):
    t = sh['question_text']
    m = re.search(r'x = (.+?) on the horizontal axis and y = (.+?) on the vertical axis\. The (\d+) points \(x, y\) are: (.+?)\.\]', t)
    xl, yl, n, ptxt = m.groups()
    pts = [(float(a), float(b)) for a, b in re.findall(r'\(([\d.]+), ([\d.]+)\)', ptxt)]
    assert len(pts) == int(n) == 15
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xstep = 2 if max(xs) - min(xs) > 6 else 1
    x0 = math.floor(min(xs) / xstep) * xstep
    if x0 == min(xs):
        x0 -= xstep
    x1 = math.ceil(max(xs) / xstep) * xstep
    if x1 == max(xs):
        x1 += xstep
    y1 = math.ceil((max(ys) + 0.5) / 2) * 2
    p = fl.Plot(x0, x1, 0, y1, width_px=440, height_px=380)
    p.grid(xstep, 2, xstep / 5, 0.4)
    p.box_axes(xl, yl, x_ticks=range(int(x0), int(x1) + 1, xstep), y_ticks=range(0, int(y1) + 1, 2))
    p.points(pts)
    alt = (f'Scatter diagram, Figure 1, on graph paper: {xl} on the horizontal axis from {x0} to {x1} and {yl} on the vertical axis '
           f'from 0 to {y1}. The {n} points (x, y) plotted are ' + '; '.join(f'({a:g}, {b:g})' for a, b in pts) + '.')
    return [F(p.save(), alt=alt, caption='Figure 1')]


@fig('EDX_9MA0_2020_OCTOBER_31_Q03_U01', 'EDX_9MA0_2020_OCTOBER_31_Q03_U02', 'EDX_9MA0_2020_OCTOBER_31_Q03_U03')
def time_box_plot(sh, k):
    t = sh['question_text']
    m = re.search(r'left whisker starts at ([\d.]+); the lower quartile is ([\d.]+); the median is ([\d.]+); the upper quartile is '
                  r'([\d.]+); the right whisker ends at ([\d.]+); the (\d+) outliers are marked with a cross at ([\d, and]+)\.', t)
    lo, q1, med, q3, hi = (float(m.group(i)) for i in range(1, 6))
    outs = [float(v) for v in re.findall(r'[\d.]+', m.group(7))]
    assert len(outs) == int(m.group(6))
    assert lo < q1 < med < q3 < hi < min(outs) and max(outs) <= 80
    p = fl.Plot(0, 80, 0, 3, width_px=480, height_px=150)
    p.grid(10, 1, 2, 0.2, y0=0.5, y1=3)
    p.box_axes('Time (x minutes)', '', x_ticks=range(0, 81, 10))
    p.ax.plot([0, 0], [0, 3], color='white', lw=2, zorder=1)
    y = 1.75
    p.poly([(q1, y - 0.7), (q3, y - 0.7), (q3, y + 0.7), (q1, y + 0.7)], fill='white')
    p.line((med, y - 0.7), (med, y + 0.7))
    p.line((lo, y), (q1, y))
    p.line((q3, y), (hi, y))
    p.line((lo, y - 0.4), (lo, y + 0.4))
    p.line((hi, y - 0.4), (hi, y + 0.4))
    p.points([(o, y) for o in outs])
    olist = ', '.join(f'{o:g}' for o in outs)
    alt = (f'Box and whisker plot of Time (x minutes) on a scale from 0 to 80: left whisker ends at {lo:g}, lower quartile {q1:g}, '
           f'median {med:g}, upper quartile {q3:g}, right whisker ends at {hi:g}; outliers marked with crosses at {olist}.')
    return [F(p.save(), alt=alt)]

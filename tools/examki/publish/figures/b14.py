"""Edexcel 1MA1 November 2022 Paper 1H: Q14 histogram grid, Q15 sector, Q18 tangent, Q21 cosine sketch, Q22 triangle, Q24 solids."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P_ = 'EDX_1MA1_2022_NOVEMBER_1H_'


@fig(P_ + 'Q14_U01')
def hist_grid(sh, k):
    fg = sh['figures']
    grid = next(f for f in fg if f['type'] == 'grid')
    table = next(f for f in fg if f['type'] == 'table')
    x0, x1 = grid['x_range']
    y0, y1 = grid['y_range']
    xs = []
    for row in table['rows']:
        m = re.match(r'(\d+) < \w ≤ (\d+)', row[0])
        xs += [int(m.group(1)), int(m.group(2))]
    assert x0 < min(xs) and max(xs) < x1 and y1 == 8
    xlab = re.sub(r'\s*\(', ' (', table['columns'][0])
    p = fl.Plot(x0, x1, y0, y1, width_px=460, height_px=400)
    p.grid(10, 1, 2, 0.2)
    p.box_axes(xlab, grid['y_label'], x_ticks=range(x0, x1 + 1, 10), y_ticks=range(y0, y1 + 1))
    return [F(p.save(), alt=f'Blank graph paper for the histogram. Horizontal axis: {xlab}, from {x0} to {x1} in steps of 10. '
                            f'Vertical axis: {grid["y_label"]}, from {y0} to {y1} in steps of 1.')]


@fig(P_ + 'Q15_U01')
def sector(sh, k):
    q = sh['question_text']
    r = int(re.search(r'radius (\d+) cm', q).group(1))
    arc = int(re.search(r'arc is (\d+)π', q).group(1))
    x = 360 * arc / (2 * r)
    R = 4.0
    g = fl.Geo(-R - 1.6, R + 1.6, -0.9, R + 0.5, scale=40)
    O = np.array([0, 0.0])
    t1, t2 = 90 - x / 2, 90 + x / 2
    A = R * np.array([math.cos(math.radians(t1)), math.sin(math.radians(t1))])
    B = R * np.array([math.cos(math.radians(t2)), math.sin(math.radians(t2))])
    g.sector(O, R, t1, t2)
    g.dot(O)
    g.label(O, 'O', direction='s', px=10)
    g.side(O, B, f'{r} cm', away=(0, R * 0.6))
    g.angle(O, A, B, 'x°', r_px=34, label_px=58)
    return [F(g.save(), na=True, alt=f'A sector of a circle with centre O and radius {r} cm. The angle at O between the two radii is x°.')]


@fig(P_ + 'Q18_U01')
def tangent(sh, k):
    q = sh['question_text']
    g = fl.Geo(-1.6, 1.7, -1.75, 1.35, scale=95)
    th = math.radians
    O = np.array([0, 0.0])
    B = np.array([math.cos(th(215)), math.sin(th(215))])
    A = np.array([math.cos(th(340)), math.sin(th(340))])
    t = np.array([-B[1], B[0]])
    C, D = B + 0.95 * t, B - 0.95 * t
    cr = lambda P: (A[0] - B[0]) * (P[1] - B[1]) - (A[1] - B[1]) * (P[0] - B[0])
    assert cr(O) * cr(D) > 0 > cr(O) * cr(C)
    g.circle(O, 1)
    g.seg(O, A); g.seg(O, B); g.seg(A, B)
    g.seg(D, C)
    g.dot(O, size=2.5)
    g.label(O, 'O', direction='n', px=9)
    g.label(A, 'A', away=O); g.label(B, 'B', direction=(-1, -0.6)); g.label(C, 'C', away=B); g.label(D, 'D', away=B)
    alt = 'A circle with centre O. Points A and B are on the circle, with lines OA, OB and AB drawn. The straight line DBC touches the circle at B, with D on the same side of AB as O and C on the other side. '
    if 'Angle AOB = x' in q:
        g.angle(O, A, B, 'x°', r_px=20, label_px=30)
        alt += 'Angle AOB is marked x°.'
    elif 'Angle ABC = z' in q:
        g.angle(B, A, C, 'z°', r_px=22, label_px=34)
        alt += 'Angle ABC is marked z°.'
    else:
        assert 'APB = w' in q
        Pp = np.array([math.cos(th(100)), math.sin(th(100))])
        g.seg(Pp, A); g.seg(Pp, B)
        g.label(Pp, 'P', away=O)
        g.angle(Pp, A, B, 'w°', r_px=26, label_px=48)
        alt += 'P is a point on the major arc AB, with lines PA and PB drawn. Angle APB is marked w°.'
    return [F(g.save(), alt=alt)]


@fig(P_ + 'Q21_U01')
def cos_sketch(sh, k):
    q = sh['question_text']
    m = re.search(r'y = (\d*) ?cos x°(?: ([−+]) (\d+))?', q)
    a = int(m.group(1) or 1)
    c = int(m.group(3) or 0) * (-1 if m.group(2) == '−' else 1)
    f = lambda x: a * math.cos(math.radians(x)) + c
    lo, hi = c - a, c + a
    span = max(hi, 0) - min(lo, 0)
    p = fl.Plot(-25, 360 * 1.1, min(lo, 0) - 0.3 * span, max(hi, 0) + 0.3 * span, width_px=420, height_px=270)
    p.sketch_axes(x_label='x', y_label='y')
    p.fn(f, 0, 360)
    p.points([(180, lo)], marker='x')
    p.text((180, lo - p.px_y(16)), 'P')
    return [F(p.save(), alt='Sketch of part of the curve y = ' + re.search(r'y = (.*?)(?: for|$)', q.split('\n')[0]).group(1) +
                            ' on x and y axes, from x = 0 to x = 360, starting at a maximum on the y-axis. The minimum point is marked with a cross and labelled P.')]


@fig(P_ + 'Q22_U01')
def triangle(sh, k):
    q = sh['question_text']
    m = re.search(r'\[Diagram: triangle (\w)(\w)(\w) with angle at \w equal to 30°, side \w\w = ([\d.]+) cm and side \w\w = ([\d.]+) cm', q)
    n = m.groups()[:3]
    a, b = float(m.group(4)), float(m.group(5))
    assert b > a * 0.5
    V0 = np.array([0, 0.0])
    V2 = a * np.array([math.cos(math.radians(30)), 0.5])
    V1 = np.array([V2[0] + math.sqrt(b * b - V2[1] ** 2), 0])
    g = fl.Geo(-1.2, V1[0] + 1.2, -1.0, V2[1] + 1.0, scale=30)
    g.poly([V0, V1, V2])
    cen = (V0 + V1 + V2) / 3
    g.label(V0, n[0], away=cen); g.label(V1, n[1], away=cen); g.label(V2, n[2], away=cen)
    g.side(V0, V2, f'{a:g} cm', away=cen)
    g.side(V1, V2, f'{b:g} cm', away=cen)
    g.angle(V0, V1, V2, '30°', r_px=32, label_px=50)
    return [F(g.save(), na=True, alt=f'Triangle {"".join(n)} with angle {n[2]}{n[0]}{n[1]} = 30°, side {n[0]}{n[2]} = {a:g} cm and side {n[1]}{n[2]} = {b:g} cm.')]


def _r_arrow(g, C, r):
    g.dot(C, size=2.5)
    g.arrow(C, (C[0] + r, C[1]), head=8)
    g.ax.text(C[0] + r / 2, C[1], fl.tex('r'), ha='center', va='center', fontsize=fl.FS, zorder=6,
              bbox=dict(fc='white', ec='none', pad=1.2))


@fig(P_ + 'Q24_U01', P_ + 'Q24_U02')
def solids(sh, k):
    q = sh['question_text'].split('\n')[0]
    m = re.search(r'a (hemisphere|sphere) of radius r and a (cone|cylinder) with base radius r(, slant height l)?', q)
    left, right, slant = m.group(1), m.group(2), bool(m.group(3))
    r = 1.3
    h = 3.4 if right == 'cone' else 2.6
    cx2 = 4.4
    g = fl.Geo(-r - 0.4, cx2 + r + 1.5, -0.7, h + 0.6, scale=40)
    if left == 'sphere':
        C = np.array([0, r]); fl.draw_sphere(g, r, centre=C)
    else:
        C = np.array([0, r]); fl.draw_hemisphere(g, r, centre=C, up=False)
    _r_arrow(g, C, r)
    B = np.array([cx2, 0.0])
    if right == 'cone':
        info = fl.draw_cone(g, r, h, centre=B)
    else:
        info = fl.draw_cylinder(g, r, h, centre=B)
    _r_arrow(g, B, r)
    if slant:
        ap = np.array([cx2, h]); E = np.array([cx2 + r, 0.0])
        v = E - ap; nrm = np.array([-v[1], v[0]]) / np.hypot(*v)
        off = g.d(16)
        g.arrow(ap + nrm * off, E + nrm * off, both=True, head=8)
        mid = (ap + E) / 2 + nrm * g.d(30)
        g.text(mid, 'l')
        dim = 'slant height l'
    else:
        xa = cx2 + r + 0.4
        g.arrow((xa, 0), (xa, h), both=True, head=8)
        g.text((xa + g.d(10), h / 2), 'h', ha='left')
        dim = 'vertical height h' if right == 'cone' else 'height h'
    return [F(g.save(), alt=f'A solid {left} with radius r marked from its centre, and a solid {right} with base radius r and {dim} marked.')]


text_fix(P_ + 'Q22_U01',
         (r'Angle \w+ = 30°\n', ''),
         (r'\n\w\w = [\d.]+ cm\n\w\w = [\d.]+ cm', ''))

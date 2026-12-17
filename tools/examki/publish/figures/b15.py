"""Edexcel 1MA1 November 2022 Paper 2H: Q1 scatter graph, Q4 garden plan, Q5 right-angled triangle, Q7 quadratic graph."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_1MA1_2022_NOVEMBER_2H_'


def _n(s):
    v = float(s.replace('−', '-'))
    return int(v) if v == int(v) else v


def _fmt(v):
    return str(int(v)) if abs(v - round(v)) < 1e-9 else f'{v:g}'


def _step(span):
    for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500):
        if span / s <= 10:
            return s
    return 1000


# ───────────────────────────── Q1: scatter graph ─────────────────────────────

@fig(P + 'Q01_U01', P + 'Q01_U02', P + 'Q01_U03')
def scatter(sh, k):
    t = sh['question_text']
    f = sh['figures'][0]
    pts = [tuple(q) for q in f['points']]
    x0, x1, y0, y1 = {'daily maximum temperature (°C)': (0, 30, 0, 100), 'hours of revision': (0, 8, 0, 60),
                      'floor area (m²)': (30, 100, 0, 600)}[f['x_label']]
    assert len(pts) == 10 and all(x0 <= a <= x1 and y0 <= b <= y1 for a, b in pts)
    xs, ys = _step(x1 - x0), _step(y1 - y0)
    p = fl.Plot(x0, x1, y0, y1, width_px=460, height_px=380)
    p.grid(xs, ys, xs / 5, ys / 5)
    cap = lambda s: s[0].upper() + s[1:]
    p.box_axes(cap(f['x_label']), cap(f['y_label']), x_ticks=fl._steps(x0, x1, xs), y_ticks=fl._steps(y0, y1, ys))
    p.points(pts)
    return [F(p.save(), after='The scatter graph shows the information.', alt=f'Scatter graph on graph paper of {f["y_label"]} (vertical axis, {_fmt(y0)} to {_fmt(y1)} in steps of {_fmt(ys)}) '
                            f'against {f["x_label"]} (horizontal axis, {_fmt(x0)} to {_fmt(x1)} in steps of {_fmt(xs)}). Ten crosses are plotted: '
                            + '; '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in pts) + '.')]


# ───────────────────────────── Q4: garden plan ─────────────────────────────

@fig(P + 'Q04_U01')
def garden(sh, k):
    t = sh['question_text']
    g_ = lambda name: _n(re.search(name + r' = ([\d.]+) m', t).group(1))
    AB, BC, DE, EF = g_('AB'), g_('BC'), g_('DE'), g_('EF')
    f = sh['figures'][0]
    assert (f['AB'], f['BC'], f['DE'], f['EF']) == (AB, BC, DE, EF) and BC == DE == f['sector_radius']
    r = BC
    sc = 270 / (AB + r)
    g = fl.Geo(-r - 1.6, AB + 1.6, -EF - 1.3, BC + 1.2, scale=sc)
    O = np.array([0.0, 0.0])
    A, B, C, D = (0, BC), (AB, BC), (AB, 0), (0, -EF)
    E, Fp = (-DE, -EF), (-DE, 0)
    g.arc(O, r, 90, 180)
    for a, b in ((A, B), (B, C), (C, D), (D, E), (E, Fp)):
        g.seg(a, b)
    for a, b in ((O, A), (O, C), (O, D), (O, Fp)):
        g.seg(a, b, dashed=True, lw=fl.LW_THIN)
    g.right_angle(B, A, C)
    g.right_angle(E, D, Fp)
    g.right_angle(O, A, Fp)
    g.right_angle(O, C, D)
    cen = np.array([AB / 2, -EF / 3])
    for P_, s in ((A, 'A'), (B, 'B'), (C, 'C'), (D, 'D'), (E, 'E'), (Fp, 'F'), (O, 'O')):
        g.label(P_, s, away=O if s != 'O' else None, direction='ne' if s == 'O' else None)
    g.side(A, B, f'{AB} m', away=O)
    g.side(B, C, f'{BC} m', away=O)
    g.side(D, E, f'{DE} m', away=O)
    g.side(E, Fp, f'{EF} m', away=O)
    return [F(g.save(), na=True,
              alt=f'Plan of a garden. ABCO and DEFO are rectangles, CDO is a right-angled triangle with the right angle at O, and AFO is a quarter-circle '
                  f'sector with centre O and angle AOF 90 degrees. A is above O, D below O, F left of O, C right of O. AB = {AB} m along the top, '
                  f'BC = {BC} m down the right-hand side, DE = {DE} m along the bottom, EF = {EF} m up the left-hand side. Dashed lines join O to A, C, D and F; '
                  f'the curve AF is the arc of the sector.')]


# ───────────────────────────── Q5: right-angled triangle ─────────────────────────────

@fig(P + 'Q05_U01')
def right_triangle(sh, k):
    t = sh['question_text']
    m = re.search(r'triangle (\w+), right angle at (\w); (\w\w) = ([\d.]+) cm .*?angle (\w\w\w) = ([\d.]+)°, side (\w\w) = x cm', t)
    tri, rv, hyp, L, ang, deg, xs_ = m.groups()
    L, deg = _n(L), _n(deg)
    assert deg == sh['figures'][0]['angle'] and ang[1] == hyp[1] == xs_[0] and rv == xs_[1] == ang[2]
    c = math.radians(deg)
    h, w = L * math.cos(c), L * math.sin(c)       # vertical side x, horizontal side
    sc = 230 / max(h, w)
    g = fl.Geo(-w - 1.2 * 0 - 0.5, 1.8 * 18 / sc, -0.5, h + 0.5, scale=sc)
    C = np.array([0.0, 0.0])      # vertex of the marked angle
    Bv = np.array([0.0, h])       # right angle
    Av = np.array([-w, h])
    g.poly([Av, Bv, C])
    g.right_angle(Bv, Av, C)
    g.angle(C, Bv, Av, f'{deg}°', r_px=34, label_px=52)
    g.side(Av, C, f'{_fmt(L)} cm', away=Bv)
    g.side(Bv, C, 'x cm', away=Av)
    return [F(g.save(), na=True,
              alt=f'Right-angled triangle with the right angle at the top right. The longest side (hypotenuse) is labelled {_fmt(L)} cm, '
                  f'the vertical side next to the right angle is labelled x cm, and the angle between the hypotenuse and the vertical side, '
                  f'at the bottom, is {deg} degrees.')]


# ───────────────────────────── Q7: quadratic graph ─────────────────────────────

@fig(P + 'Q07_U01', P + 'Q07_U02', P + 'Q07_U03')
def quadratic(sh, k):
    t = sh['question_text']
    m = re.search(r'y = x² ([−-]) (\d+)x ([+−-]) (\d+)', t)
    b = _n(m.group(2)) * (-1 if m.group(1) in '−-' else 1)
    c = _n(m.group(4)) * (-1 if m.group(3) in '−-' else 1)
    f = lambda x: x * x + b * x + c
    pts = sh['figures'][0]['points']
    assert all(abs(f(x) - y) < 1e-9 for x, y in pts)
    xmax = max(x for x, _ in pts)
    ymin = min(y for _, y in pts)
    ymax = max(y for _, y in pts)
    ys = _step(ymax - ymin + 2)
    ylo = math.floor((ymin - 0.5) / ys) * ys
    yhi = math.ceil((ymax + 0.6 * ys) / ys) * ys
    xlo, xhi = -1, xmax + 1
    p = fl.Plot(xlo, xhi, ylo, yhi, width_px=470, height_px=470 if yhi - ylo < 14 else 420)
    p.grid(1, ys, 0.2, ys / 5)
    p.cross_axes(1, ys, 'x', 'y')
    p.fn(f, xlo, xhi)
    return [F(p.save(), after='Here is the graph of', alt=f'Graph of y = x² {"−" if b < 0 else "+"} {abs(b)}x {"−" if c < 0 else "+"} {abs(c)} on graph paper. The x axis runs from {xlo} to {xhi} '
                            f'in steps of 1 and the y axis from {ylo} to {yhi} in steps of {ys}. The curve is a smooth U shape passing through '
                            f'(0, {_fmt(c)}), with its lowest point at ({_fmt(-b / 2)}, {_fmt(f(-b / 2))}).')]


text_fix(['EDX_1MA1_2022_NOVEMBER_2H_Q01_U01', 'EDX_1MA1_2022_NOVEMBER_2H_Q01_U02', 'EDX_1MA1_2022_NOVEMBER_2H_Q01_U03'],
         (r'The scatter graph shows the information\. The horizontal axis[^\n]*\n[^\n]*\n', 'The scatter graph shows the information.\n'))

text_fix(['EDX_1MA1_2022_NOVEMBER_2H_Q07_U01', 'EDX_1MA1_2022_NOVEMBER_2H_Q07_U02', 'EDX_1MA1_2022_NOVEMBER_2H_Q07_U03'],
         (r'\[The graph is a smooth[^\n]*\]\n*', ''))

"""Batch b01: 1MA1 June 2019 (1H, 2H, 3H) and November 2020 1H diagrams."""

import math
import re
from fractions import Fraction

import numpy as np

import figlib as fl
from figures import F, fig

U = 'EDX_1MA1_2019_JUNE_'


# ───────────────────────────── helpers ─────────────────────────────

def _t(p, P, s, ha='center', va='center', size=fl.FS, raw=False, bg=True):
    """Text on a Plot with a small white background (so grid lines do not run through it)."""
    kw = dict(boxstyle='square,pad=0.12', fc='white', ec='none') if bg else None
    p.ax.text(P[0], P[1], s if raw else fl.tex(s), ha=ha, va=va, fontsize=size, clip_on=False, zorder=8,
              bbox=kw)


def _num(s):
    return float(str(s).replace('−', '-').strip())


def _unit_label(s):
    """'Height (h cm)' -> raw mathtext with an italic variable."""
    return re.sub(r'\((\w) ', r'($\1$ ', s)


def _chart_axes(p, x_label, y_label, x_ticks, y_ticks, y_gap=None, x_gap=26):
    """box_axes with raw (upright) axis titles."""
    p.box_axes('', '', x_ticks=x_ticks, y_ticks=y_ticks)
    longest = max(len(fl._fmt(y)) for y in y_ticks)
    p.ax.text((p.xmin + p.xmax) / 2, p.ymin - p.px_y(x_gap), x_label, ha='center', va='top', fontsize=fl.FS, clip_on=False)
    p.ax.text(p.xmin - p.px_x(14 + 7 * longest + (y_gap or 0)), (p.ymin + p.ymax) / 2, y_label, ha='right', va='center',
              rotation=90, fontsize=fl.FS, clip_on=False)


def _pt(x, y):
    return np.array([x, y], float)


def _polar(c, r, deg):
    return np.array([c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))])


def _fit_scale(w, h, max_w=300, max_h=260, cap=40):
    return min(max_w / w, max_h / h, cap)


# ───────────────────────────── 1H Q04: plan and elevations ─────────────────────────────

@fig(U + '1H_Q04_U01')
def plan_elev(sh, k):
    spec = {
        1: dict(plan='rect', W=6, D=3, front=(6, 4), side=('rect', 3, 4)),
        2: dict(plan='circle', W=6, D=6, front=(6, 4), side=('tri', 6, 4)),
        3: dict(plan='square', W=4, D=4, front=(4, 5), side=('tri', 4, 5)),
    }[k]
    W, D = spec['W'], spec['D']
    fw, fh = spec['front']
    sw = spec['side'][1]
    x_side = fw + 2
    xmax = x_side + sw + 1
    ymax = fh + 2 + D + 2
    p = fl.Plot(-1, xmax, -2, ymax, unit_px=21)
    p.grid(1, 1, 1, 1)
    # front elevation (triangle)
    p.poly([(0, 0), (fw, 0), (fw / 2, fh)])
    # side elevation
    if spec['side'][0] == 'rect':
        p.poly([(x_side, 0), (x_side + sw, 0), (x_side + sw, fh), (x_side, fh)])
    else:
        p.poly([(x_side, 0), (x_side + sw, 0), (x_side + sw / 2, fh)])
    # plan, above the front elevation
    y0 = fh + 2
    if spec['plan'] == 'rect':
        p.poly([(0, y0), (W, y0), (W, y0 + D), (0, y0 + D)])
        p.line((W / 2, y0), (W / 2, y0 + D))
    elif spec['plan'] == 'circle':
        t = np.linspace(0, 2 * math.pi, 200)
        p.curve(W / 2 + 3 * np.cos(t), y0 + 3 + 3 * np.sin(t))
        p.dot((W / 2, y0 + 3), size=4)
    else:
        p.poly([(0, y0), (W, y0), (W, y0 + D), (0, y0 + D)])
        p.line((0, y0), (W, y0 + D))
        p.line((0, y0 + D), (W, y0))
    _t(p, (fw / 2, -1), 'Front elevation')
    _t(p, (x_side + sw / 2, -1), 'Side elevation') if False else None
    _t(p, (x_side + sw / 2, -1), 'Side elevation', ha='center', size=fl.FS - 1.5)
    _t(p, (W / 2, y0 + D + 0.8), 'Plan')
    desc = {
        1: 'a rectangle 6 cm by 3 cm with a line down its middle',
        2: 'a circle of diameter 6 cm with a dot at its centre',
        3: 'a square 4 cm by 4 cm with both diagonals drawn',
    }[k]
    sd = ('a rectangle ' + f'{sw} cm wide and {fh} cm high') if spec['side'][0] == 'rect' else f'an isosceles triangle with base {sw} cm and height {fh} cm'
    return [F(p.save(), alt=f'Plan, front elevation and side elevation of a solid on a centimetre grid. The plan, at the top, is {desc}. '
                            f'The front elevation, below it, is an isosceles triangle with base {fw} cm and height {fh} cm. '
                            f'The side elevation, to its right, is {sd}.')]


# ───────────────────────────── 1H Q05: transformation grid ─────────────────────────────

@fig(U + '1H_Q05_U01')
def reflect_translate(sh, k):
    shapes = {s['label']: s['vertices'] for s in sh['figures'][0]['shapes']}
    p = fl.Plot(-8, 8, -8, 8, unit_px=24)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    for name, v in shapes.items():
        p.poly(v)
        cx = (v[0][0] + v[1][0] + v[2][0]) / 3
        cy = (v[0][1] + v[1][1] + v[2][1]) / 3
        _t(p, (cx, cy), name, bg=False)
    fmt = lambda v: '(' + ', '.join(fl._fmt(c) for c in v) + ')'
    return [F(p.save(), alt='Coordinate grid with x and y from −8 to 8. Triangle A has vertices ' + fmt(shapes['A'][0]) + ', '
                            + fmt(shapes['A'][1]) + ' and ' + fmt(shapes['A'][2]) + '. Triangle B has vertices ' + fmt(shapes['B'][0]) + ', '
                            + fmt(shapes['B'][1]) + ' and ' + fmt(shapes['B'][2]) + '.')]


# ───────────────────────────── 1H Q07: two rectangles ─────────────────────────────

@fig(U + '1H_Q07_U01')
def two_rects(sh, k):
    t = sh['question_text']
    qr = _num(re.search(r'QR = ([\d.]+)', t).group(1))
    per = _num(re.search(r'perimeter of ABCD is ([\d.]+)', t).group(1))
    area = _num(re.search(r'area of PQRS is ([\d.]+)', t).group(1))
    # One fixed, clearly not-to-scale layout for every version (a to-scale drawing would let the answer be measured).
    ab, bc, qr_d = 3.7, 3.0, 4.3
    gap = 4.0
    g = fl.Geo(-1.2, ab + gap + qr_d + 1.2, -1.6, bc + 1.6, scale=_fit_scale(ab + gap + qr_d + 2.4, bc + 3.2, 430, 200))
    A, B, C, D = _pt(0, 0), _pt(ab, 0), _pt(ab, bc), _pt(0, bc)
    x0 = ab + gap
    P, Q, R, S = _pt(x0, bc), _pt(x0, 0), _pt(x0 + qr_d, 0), _pt(x0 + qr_d, bc)
    g.poly([A, B, C, D])
    g.poly([P, Q, R, S])
    c1 = (A + C) / 2
    c2 = (P + R) / 2
    for pt, s, dr in ((A, 'A', (-1, -0.7)), (B, 'B', (1, -0.7)), (C, 'C', (1, 0.7)), (D, 'D', (-1, 0.7))):
        g.label(pt, s, direction=dr, px=10)
    for pt, s, dr in ((P, 'P', (-1, 0.7)), (Q, 'Q', (-1, -0.7)), (R, 'R', (1, -0.7)), (S, 'S', (1, 0.7))):
        g.label(pt, s, direction=dr, px=10)
    g.side(Q, R, f'{fl._fmt(qr)} cm', away=c2)
    return [F(g.save(), na=True, alt=f'Two rectangles. Rectangle ABCD has A bottom left, B bottom right, C top right and D top left, '
                                      f'so AB is horizontal and BC vertical. Rectangle PQRS has P top left, Q bottom left, R bottom right and S top right, '
                                      f'so PQ is vertical and QR horizontal. QR = {fl._fmt(qr)} cm.')]


# ───────────────────────────── 1H Q10: simultaneous equations by graph ─────────────────────────────

def _parse_eq(s):
    s = s.replace('−', '-').replace(' ', '')
    lhs, rhs = s.split('=')
    coef = {'x': Fraction(0), 'y': Fraction(0)}
    for m in re.finditer(r'([+-]?)(\d*)([xy])', lhs):
        c = int(m.group(2)) if m.group(2) else 1
        coef[m.group(3)] += -c if m.group(1) == '-' else c
    return coef['x'], coef['y'], Fraction(rhs)


@fig(U + '1H_Q10_U01')
def sim_graph(sh, k):
    eqs = sh['figures'][0]['lines']
    p = fl.Plot(-1, 4, -4, 4, unit_px=58)
    p.grid(1, 1, 0.2, 0.2)
    p.cross_axes()
    for e in eqs:
        a, b, c = _parse_eq(e)
        f = lambda x: float((c - a * Fraction(x).limit_denominator(100000)) / b)
        xs = np.linspace(-1, 4, 51)
        ys = np.array([float((c - a * float(x)) / b) for x in xs])
        p.curve(xs, ys)
    return [F(p.save(), alt=f'Coordinate grid with x from −1 to 4 and y from −4 to 4 (small squares 0.2). Two straight lines are drawn: '
                            f'{eqs[0]} and {eqs[1]}, crossing at one point.')]


# ───────────────────────────── 1H Q15: cone on hemisphere ─────────────────────────────

@fig(U + '1H_Q15_U01')
def cone_hemi(sh, k):
    t = sh['question_text']
    h = _num(re.search(r'height of the cone is ([\d.]+) cm', t).group(1))
    d = _num(re.search(r'diameter of ([\d.]+) cm', t).group(1))
    r = d / 2
    sc = min(60 / r, 300 / (h + r), 40)
    g = fl.Geo(-r - 0.6, r + 0.6, -r - 0.3, h + 0.5, scale=sc)
    ratio = 0.3
    g.arc((0, 0), r, 180, 360)
    g.ellipse((0, 0), 2 * r, 2 * r * ratio, t1=180, t2=360)
    g.seg((-r, 0), (0, h))
    g.seg((r, 0), (0, h))
    g.seg((0, 0), (0, h), dashed=True, lw=fl.LW_THIN)
    g.seg((-r, 0), (r, 0), dashed=True, lw=fl.LW_THIN)
    g.ax.text(0, h * 0.3, fl.tex(f'{fl._fmt(h)} cm'), ha='center', va='center', fontsize=fl.FS, zorder=8, bbox=dict(boxstyle='square,pad=0.1', fc='white', ec='none'))
    g.text((0, -r * 0.62), f'{fl._fmt(d)} cm')
    return [F(g.save(), na=True, alt=f'A solid made of a cone sitting on top of a hemisphere with the same base. The height of the cone is '
                                      f'{fl._fmt(h)} cm, shown by a dashed vertical line, and the diameter of the base is {fl._fmt(d)} cm, shown by a dashed horizontal line.')]


# ───────────────────────────── 2H Q01 (b): number line ─────────────────────────────

@fig(U + '2H_Q01_U02')
def numline(sh, k):
    img = fl.number_line(-6, 6, 1, marks=(), width_px=460)
    return [F(img, alt='A blank number line from −6 to 6 with every integer marked.')]


# ───────────────────────────── 2H Q02: blank grid ─────────────────────────────

@fig(U + '2H_Q02_U01')
def blank_axes(sh, k):
    ax = sh['figures'][0]
    xa, ya = ax['x_axis'], ax['y_axis']
    p = fl.blank_grid(0, 0, unit_px=24, axes=(xa['min'], xa['max'], ya['min'], ya['max']))
    return [F(p.save(), alt=f'A blank coordinate grid with x from {fl._fmt(xa["min"])} to {fl._fmt(xa["max"])} and y from '
                            f'{fl._fmt(ya["min"])} to {fl._fmt(ya["max"])}, with labelled axes and squares of 1 unit.')]


# ───────────────────────────── 2H Q04: cuboid ─────────────────────────────

@fig(U + '2H_Q04_U01')
def cuboid(sh, k):
    L = sh['figures'][0]['length_labels']
    l, w, h = _num(L['length'].split()[0]), _num(L['width'].split()[0]), _num(L['height'].split()[0])
    proj = fl.Oblique(35, 0.5)
    sc = min(300 / (l + 0.41 * w), 200 / (h + 0.29 * w), 14)
    sc = max(sc, 6)
    g = fl.Geo(-1.8 * 20 / sc, l + 0.41 * w + 1.8 * 20 / sc, -0.9 * 20 / sc, h + 0.29 * w + 0.9 * 20 / sc, scale=sc)
    P = fl.draw_cuboid(g, l, h, w, proj)
    c = (P['A'] + P['G']) / 2
    g.side(P['A'], P['B'], f'{fl._fmt(l)} cm', away=c, px=10)
    g.side(P['B'], P['F'], f'{fl._fmt(w)} cm', away=c, px=10)
    g.side(P['A'], P['D'], f'{fl._fmt(h)} cm', away=c, px=10)
    return [F(g.save(), na=True, alt=f'A cuboid container with length {fl._fmt(l)} cm, width {fl._fmt(w)} cm and height {fl._fmt(h)} cm.')]


# ───────────────────────────── 2H Q05: right-angled triangle ─────────────────────────────

@fig(U + '2H_Q05_U01')
def right_tri(sh, k):
    t = sh['question_text']
    ac = _num(re.search(r'AC = ([\d.]+) cm', t).group(1))
    ang = _num(re.search(r'Angle (ACB|BAC) = ([\d.]+)°', t).group(2))
    which = re.search(r'Angle (ACB|BAC) = ', t).group(1)
    if which == 'ACB':
        ab, bc = ac * math.sin(math.radians(ang)), ac * math.cos(math.radians(ang))
    else:
        ab, bc = ac * math.cos(math.radians(ang)), ac * math.sin(math.radians(ang))
    B, C, A = _pt(0, 0), _pt(bc, 0), _pt(0, ab)
    sc = min(240 / bc, 200 / ab)
    g = fl.Geo(-1.2 * 24 / sc * 1.2, bc + 1.2 * 24 / sc, -0.9 * 24 / sc, ab + 0.9 * 24 / sc, scale=sc)
    g.poly([A, B, C])
    g.right_angle(B, A, C)
    cen = (A + B + C) / 3
    g.label(A, 'A', away=cen)
    g.label(B, 'B', away=cen)
    g.label(C, 'C', away=cen)
    g.side(A, C, f'{fl._fmt(ac)} cm', away=B)
    if which == 'ACB':
        g.angle(C, A, B, f'{fl._fmt(ang)}°', r_px=34, label_px=52)
    else:
        g.angle(A, B, C, f'{fl._fmt(ang)}°', r_px=34, label_px=52)
    return [F(g.save(), na=True, alt=f'A right-angled triangle ABC with the right angle at B, A directly above B and C to the right of B. '
                                      f'AC = {fl._fmt(ac)} cm and angle {which} = {fl._fmt(ang)}°.')]


# ───────────────────────────── 2H Q10: probability tree ─────────────────────────────

@fig(U + '2H_Q10_U01')
def prob_tree(sh, k):
    t = sh['question_text']
    given = re.search(r'late on any day is ([\d.]+)', t).group(1)
    g = fl.Geo(-0.3, 9.2, -3.7, 3.7, scale=44)
    root = _pt(0, 0)
    nodes = [(_pt(3.4, 1.9), 'late', given), (_pt(3.4, -1.9), 'not late', '')]
    for N, lab, pr in nodes:
        up = N[1] > 0
        g.seg(root, N, lw=fl.LW_THIN)
        mid = (root + N) / 2
        off = 0.38 if up else -0.38
        if pr:
            g.text((mid[0] - 0.15, mid[1] + off), pr, va='bottom')
        else:
            g.ax.plot(np.linspace(mid[0] - 0.55, mid[0] + 0.3, 9), [mid[1] + off - 0.1] * 9, '.', ms=1.6, color=fl.INK)
        g.text((N[0] - 0.1, N[1] + (0.28 if up else -0.28)), lab, ha='right', va='bottom' if up else 'top')
        for dy, lab2 in ((1.0, 'late'), (-1.0, 'not late')):
            L = _pt(7.3, N[1] + dy * 1.0)
            g.seg(N, L, lw=fl.LW_THIN)
            m2 = (N + L) / 2
            o2 = 0.38 if dy > 0 else -0.38
            g.ax.plot(np.linspace(m2[0] - 0.45, m2[0] + 0.45, 9), [m2[1] + o2 - 0.08] * 9, '.', ms=1.6, color=fl.INK)
            g.text((L[0] + 0.15, L[1]), lab2, ha='left')
    img = g.save()
    return [F(img, alt=f'A probability tree diagram with two stages. First stage: branch "late" with probability {given} and branch '
                       f'"not late" with its probability left blank. From each first-stage branch, second-stage branches "late" and "not late" '
                       f'each with the probability left blank to be completed.')]


# ───────────────────────────── 2H Q11 (b): cumulative frequency grid ─────────────────────────────

@fig(U + '2H_Q11_U02')
def cf_grid(sh, k):
    t = sh['question_text']
    n = int(re.search(r'(\d+) (?:office workers|students|runners)', t).group(1))
    big = k == 3
    xmax = 60 if big else 120
    xs = 10 if big else 20
    ys = {1: 10, 2: 5, 3: 20}[k]
    p = fl.Plot(0, xmax, 0, n, width_px=460, height_px=330)
    p.grid(xs, ys, xs / 5, ys / 5)
    xl = re.search(r'\|\s*(Time[^|]*?)\s*\|', t).group(1)
    _chart_axes(p, _unit_label(xl), 'Cumulative frequency', fl._steps(0, xmax, xs), fl._steps(0, n, ys))
    return [F(p.save(), alt=f'Blank graph paper for a cumulative frequency graph. The horizontal axis is time from 0 to {xmax} in steps of {xs}; '
                            f'the vertical axis is cumulative frequency from 0 to {n} in steps of {ys}.')]


# ───────────────────────────── 2H Q12: sector ─────────────────────────────

@fig(U + '2H_Q12_U01')
def sector(sh, k):
    t = sh['question_text']
    r = _num(re.search(r'radius ([\d.]+) cm', t).group(1))
    area = _num(re.search(r'area of the sector is ([\d.]+)', t).group(1))
    th = math.degrees(2 * area / r ** 2)
    sc = 200 / r
    g = fl.Geo(-r * 1.05 - 0.3, r * 1.05 + 0.3, -0.6, r + 0.5, scale=sc)
    O = _pt(0, 0)
    a1, a2 = 90 + th / 2, 90 - th / 2
    A, B = _polar(O, r, a1), _polar(O, r, a2)
    g.seg(O, A)
    g.seg(O, B)
    g.arc(O, r, a2, a1)
    cen = _pt(0, r * 0.55)
    g.label(O, 'O', direction='s', px=10)
    g.label(A, 'A', away=O, px=10)
    g.label(B, 'B', away=O, px=10)
    g.side(O, A, f'{fl._fmt(r)} cm', away=cen, px=11)
    g.side(O, B, f'{fl._fmt(r)} cm', away=cen, px=11)
    return [F(g.save(), na=True, alt=f'A sector OAB of a circle with centre O. OA = OB = {fl._fmt(r)} cm.')]


# ───────────────────────────── 2H Q14: speed-time graph ─────────────────────────────

@fig(U + '2H_Q14_U01', U + '2H_Q14_U03')
def speed_time(sh, k):
    s = sh['figures'][0]
    pts = np.array(s['points'], float)
    p = fl.Plot(0, 20, 0, 25, width_px=460, height_px=380)
    p.grid(2, 5, 0.5, 1)
    _chart_axes(p, 'Time (seconds)', 'Speed (m/s)', list(range(0, 21, 2)), list(range(0, 26, 5)))
    p.curve(pts[:, 0], pts[:, 1])
    return [F(p.save(), alt='A graph of speed (m/s) against time (seconds) on graph paper, time from 0 to 20 and speed from 0 to 25. '
                            'The curve starts at the origin and rises, getting less steep as time increases, to a speed of '
                            f'{fl._fmt(pts[-1][1])} m/s at 20 seconds. It passes through ({fl._fmt(pts[20][0])}, {fl._fmt(pts[20][1])}) '
                            f'and ({fl._fmt(pts[30][0])}, {fl._fmt(pts[30][1])}).')]


# ───────────────────────────── 2H Q18: cyclic quadrilateral ─────────────────────────────

@fig(U + '2H_Q18_U01')
def cyclic(sh, k):
    t = sh['question_text']
    a = _num(re.search(r'Angle ABD = ([\d.]+)°', t).group(1))
    th = 45 - a / 4
    arcs = {'AB': 180 - a, 'BC': 2 * th, 'CD': 2 * th, 'DA': 2 * a}
    start = 215
    ang = {'A': start}
    ang['B'] = ang['A'] + arcs['AB']
    ang['C'] = ang['B'] + arcs['BC']
    ang['D'] = ang['C'] + arcs['CD']
    R = 2.2
    g = fl.Geo(-R - 1.4, R + 1.4, -R - 1.0, R + 1.0, scale=min(40, 140 / R * 1.0))
    O = _pt(0, 0)
    g.circle(O, R)
    P = {n: _polar(O, R, v) for n, v in ang.items()}
    g.poly([P['A'], P['B'], P['C'], P['D']])
    E = P['D'] + (P['D'] - P['C']) / np.linalg.norm(P['D'] - P['C']) * 1.6
    g.seg(P['D'], E)
    g.seg(P['B'], P['D'])
    g.ticks(P['B'], P['A'], 1)
    g.ticks(P['B'], P['D'], 1)
    g.ticks(P['C'], P['B'], 2)
    g.ticks(P['C'], P['D'], 2)
    g.angle(P['B'], P['A'], P['D'], f'{fl._fmt(a)}°', r_px=30, label_px=46)
    for n in 'ABCD':
        g.label(P[n], n, away=O, px=11)
    g.label(E, 'E', away=P['D'], px=10)
    return [F(g.save(), na=True, alt=f'A circle through the points A, B, C and D, which form quadrilateral ABCD. CD is extended in a straight line '
                                      f'to E beyond D. BA and BD are marked equal, and CB and CD are marked equal. Angle ABD is {fl._fmt(a)}°.')]


# ───────────────────────────── 2H Q19: pyramid / prism ─────────────────────────────

@fig(U + '2H_Q19_U01')
def prism(sh, k):
    # Triangular prism on the square base ABCD: E vertically above B, its partner above C.
    t = sh['question_text']
    s = _num(re.search(r'side length ([\d.]+) cm', t).group(1))
    ang = _num(re.search(r'Angle EAB = ([\d.]+)°', t).group(1))
    m = re.search(r'DM : MA = (\d+) : (\d+)', t)
    dm, ma = int(m.group(1)), int(m.group(2))
    hE = s * math.tan(math.radians(ang))
    # Recede more steeply than AE so the sloping face ADFE is in view (and AD stays clear of AE).
    proj = fl.Oblique(min(ang + 25, 78), 0.5)
    A, B, C, D = proj(0, 0, 0), proj(s, 0, 0), proj(s, 0, s), proj(0, 0, s)
    E, Fv = proj(s, hE, 0), proj(s, hE, s)
    M = D + (A - D) * dm / (dm + ma)
    pts = [A, B, C, D, E, Fv]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    sc = min(330 / (max(xs) - min(xs)), 240 / (max(ys) - min(ys)), 26)
    pad = 30 / sc
    g = fl.Geo(min(xs) - pad * 1.3, max(xs) + pad, min(ys) - pad * 1.2, max(ys) + pad, scale=sc)
    g.poly([A, B, E])
    g.path([E, Fv, D, A])
    g.path([B, C, Fv])
    g.seg(D, C, dashed=True, lw=fl.LW_THIN)
    g.dot(M)
    g.label(A, 'A', direction=(-1, -0.5), px=10)
    g.label(B, 'B', direction=(0.6, -1), px=10)
    g.label(C, 'C', direction=(1, -0.2), px=10)
    g.label(D, 'D', direction=(-1, 0.5), px=10)
    # Keep E clear of the vertical edge FC (it is very close to E when the angle is large).
    if abs(E[0] - Fv[0]) * sc < 30:
        g.label(E, 'E', direction=(-1, 0.1), px=9)
    else:
        g.label(E, 'E', direction=(1, -0.7), px=10)
    g.label(M, 'M', direction=(-1, 0), px=10)
    g.side(A, B, f'{fl._fmt(s)} cm', away=E, px=11)
    g.angle(A, E, B, f'{fl._fmt(ang)}°', r_px=30, label_px=46)
    return [F(g.save(), na=True, alt=f'A triangular prism on a square base ABCD of side {fl._fmt(s)} cm. E is vertically above B, so '
                                      f'angles ABE and CBE are right angles. Angle EAB = {fl._fmt(ang)}°. M is a point on the edge DA.')]


# ───────────────────────────── 2H Q20 (b): vector quadrilateral ─────────────────────────────

@fig(U + '2H_Q20_U02')
def vec_quad(sh, k):
    a = _pt(1, 0)
    b = {1: _pt(0.35, 1.5), 2: _pt(0.35, 1.5), 3: _pt(0.9, 1.0)}[k]
    C = _pt(0, 0)
    D, E = a, a + b
    F_ = {1: b - 2 * a, 2: b - 3 * a, 3: 3 * b - 2 * a}[k]
    M = (D + E) / 2
    # X: intersection of FM and CE
    Ev, Mv = E - C, M - F_
    lam, mu = np.linalg.solve(np.array([Ev, -Mv]).T, F_ - C)
    X = C + lam * Ev
    n_chk = mu / (1 - mu)
    expect = {1: 6, 2: 8, 3: 10}[k]
    assert abs(n_chk - expect) < 1e-6, (n_chk, expect)
    pts = [C, D, E, F_]
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    sc = min(300 / (max(xs) - min(xs)), (300 if k == 3 else 200) / (max(ys) - min(ys)), 80 if k != 3 else 110)
    pad = 26 / sc
    g = fl.Geo(min(xs) - pad * 1.2, max(xs) + pad * 1.2, min(ys) - pad * 1.2, max(ys) + pad * 1.2, scale=sc)
    g.poly(pts)
    g.seg(F_, M)
    g.seg(C, E)
    cen = np.mean(pts, axis=0)
    g.label(C, 'C', away=cen, px=11)
    g.label(D, 'D', away=cen, px=11)
    g.label(E, 'E', away=cen, px=11)
    g.label(F_, 'F', away=cen, px=11)
    g.label(M, 'M', direction=(1, 0), px=9)
    g.label(X, 'X', direction=(0, -1) if k != 3 else (-1, 0.15), px=9)
    g.dot(M, 3)
    g.dot(X, 3)
    # vector labels a and b with arrow heads on CD and DE
    for P1, P2, name, fr in ((C, D, r'$\mathbf{a}$', 0.5), (D, E, r'$\mathbf{b}$', 0.25)):
        mid = P1 + (P2 - P1) * fr
        u = (P2 - P1) / np.linalg.norm(P2 - P1)
        g.arrow(mid - u * g.d(5), mid + u * g.d(5), head=9)
        nrm = np.array([u[1], -u[0]])
        if np.dot(nrm, mid - cen) < 0:
            nrm = -nrm
        g.text(mid + nrm * g.d(13), name, raw=True)
    return [F(g.save(), na=True, alt='A quadrilateral CDEF. M is the midpoint of DE and X is the point where line FM crosses the straight line CE. '
                                      'CD is labelled a and DE is labelled b, each with an arrow showing direction.')]


# ───────────────────────────── 3H Q01 (a): blank Venn ─────────────────────────────

@fig(U + '3H_Q01_U01')
def venn_blank(sh, k):
    img = fl.venn(('A', 'B'), universal=r'$\xi$')
    return [F(img, alt='A blank Venn diagram: a rectangle labelled ξ containing two overlapping circles labelled A and B, with no numbers written in.')]


# ───────────────────────────── 3H Q03 (b): frequency polygon grid ─────────────────────────────

@fig(U + '3H_Q03_U02')
def poly_grid(sh, k):
    xl = _unit_label(sh['figures'][0]['x_label'])
    ymax = {1: 24, 2: 20, 3: 24}[k]
    p = fl.Plot(0, 80, 0, ymax, width_px=480, height_px=320)
    p.grid(10, 4, 2, 1)
    _chart_axes(p, xl, 'Frequency', list(range(0, 81, 10)), list(range(0, ymax + 1, 4)))
    return [F(p.save(), alt=f'Blank graph paper for a frequency polygon. The horizontal axis is {sh["figures"][0]["x_label"]} from 0 to 80 in steps of 10; '
                            f'the vertical axis is frequency from 0 to {ymax} in steps of 4.')]


# ───────────────────────────── 3H Q04: faulty time series graphs ─────────────────────────────

@fig(U + '3H_Q04_U01')
def time_series(sh, k):
    def axes(p, xpos, xlabs, years, ypos, ylabs, ylab=None, xlab='Quarter'):
        p.ax.plot([p.xmin, p.xmax], [p.ymin, p.ymin], color=fl.INK, lw=fl.LW_THIN, clip_on=False)
        p.ax.plot([p.xmin, p.xmin], [p.ymin, p.ymax], color=fl.INK, lw=fl.LW_THIN, clip_on=False)
        for x, s in zip(xpos, xlabs):
            p.line((x, p.ymin), (x, p.ymin - p.px_y(4)), clip=False)
            p.ax.text(x, p.ymin - p.px_y(6), s, ha='center', va='top', fontsize=fl.FS_SMALL, clip_on=False)
        for y, s in zip(ypos, ylabs):
            p.line((p.xmin, y), (p.xmin - p.px_x(4), y), clip=False)
            p.ax.text(p.xmin - p.px_x(7), y, s, ha='right', va='center', fontsize=fl.FS_SMALL, clip_on=False)
        for (x0, x1), yr in years:
            p.ax.text((x0 + x1) / 2, p.ymin - p.px_y(26), yr, ha='center', va='top', fontsize=fl.FS_SMALL, clip_on=False)
        p.ax.text((p.xmin + p.xmax) / 2, p.ymin - p.px_y(46), xlab, ha='center', va='top', fontsize=fl.FS, clip_on=False)
        if ylab:
            p.ax.text(p.xmin - p.px_x(44), (p.ymin + p.ymax) / 2, ylab, ha='right', va='center', rotation=90, fontsize=fl.FS, clip_on=False)

    if k == 1:
        vals = [22, 29, 34, 25, 24, 31, 35, 27]
        p = fl.Plot(0.4, 8.6, 20, 36.5, width_px=420, height_px=260)
        xs = list(range(1, 9))
        axes(p, xs, ['1', '2', '3', '4'] * 2, [((0.5, 4.5), '2017'), ((4.5, 8.5), '2018')], [20, 25, 30, 35], ['20', '25', '30', '35'],
             'Ice creams sold (hundreds)')
        p.smooth(list(zip(xs, vals)))
        p.points(list(zip(xs, vals)))
        alt = ('A time series graph of ice creams sold in hundreds by quarter for 2017 and 2018. The vertical axis is labelled 20, 25, 30 and 35 and starts at 20 '
               'with no break. The eight points, quarters 1 to 4 of 2017 then 1 to 4 of 2018, are joined by a smooth curve. '
               'Values (hundreds): 22, 29, 34, 25, 24, 31, 35, 27.')
    elif k == 2:
        # vertical axis labelled 2, 4, 5, 8 at equal spacing
        heights = [1.2, 2.2, 1.7, 1.0, 2.1, 2.6, 2.0]
        xs = list(range(1, 8))
        labs = ['1', '2', '4', '1', '2', '3', '4']
        p = fl.Plot(0.4, 7.6, 0, 3.3, width_px=420, height_px=260)
        axes(p, xs, labs, [((0.5, 3.5), '2018'), ((3.5, 7.5), '2019')], [0, 1, 2, 3], ['2', '4', '5', '8'],
             'Number of people (thousands)')
        p.curve(xs, heights)
        p.points(list(zip(xs, heights)))
        alt = ('A time series graph of the number of people in thousands using a leisure centre. The vertical axis is labelled 2, 4, 5 and 8 at equal spacing. '
               'The horizontal axis shows quarters 1, 2 and 4 of 2018 and quarters 1, 2, 3 and 4 of 2019, so quarter 3 of 2018 is missing. '
               'The seven points are joined by straight lines.')
    else:
        vals = [3, 5, 9, 6, 4, 7, 11, 8]
        xs = [1, 2.3, 3.0, 4.6, 6.0, 6.7, 8.3, 9.0]
        p = fl.Plot(0.3, 9.7, 0, 12.5, width_px=420, height_px=260)
        axes(p, xs, ['1', '2', '3', '4'] * 2, [((1, 4.6), '2016'), ((6.0, 9.0), '2017')], list(range(0, 13, 2)), [str(v) for v in range(0, 13, 2)])
        p.curve(xs, vals)
        p.points(list(zip(xs, vals)))
        alt = ('A time series graph of train tickets sold. The vertical axis is numbered 0 to 12 in steps of 2 with no title. '
               'The horizontal axis shows quarters 1 to 4 of 2016 and quarters 1 to 4 of 2017, but the quarters are spaced unevenly along the axis. '
               'The eight points are joined by straight lines.')
    return [F(p.save(), alt=alt)]


# ───────────────────────────── 3H Q05: hexagon ─────────────────────────────

@fig(U + '3H_Q05_U01')
def hexagon(sh, k):
    t = sh['question_text']
    b = _num(re.search(r'Angle ABC = ([\d.]+)°', t).group(1))
    m = int(re.search(r'BCD = (\d) × angle CDE', t).group(1))
    cd_sum = (720 - 2 * b) / 2
    d = cd_sum / (m + 1)
    c = m * d
    # Draw it deliberately NOT to scale (angles at C/F and D/E shifted by 25 degrees, still a valid symmetric hexagon),
    # so that the angle the candidate must find cannot be measured off the diagram.
    c, d = c - 25, d + 25
    s, p_len, q_len = 1.0, 1.7, 1.5
    h0 = 0.0
    A, Bp = _pt(-s, 0), _pt(s, 0)
    h1 = 180 - b
    h2 = h1 + (180 - c)
    C = Bp + p_len * np.array([math.cos(math.radians(h1)), math.sin(math.radians(h1))])
    D = C + q_len * np.array([math.cos(math.radians(h2)), math.sin(math.radians(h2))])
    E = _pt(-D[0], D[1])
    Fp = _pt(-C[0], C[1])
    pts = [A, Bp, C, D, E, Fp]
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    sc = min(280 / (max(xs) - min(xs)), 220 / (max(ys) - min(ys)), 80)
    pad = 28 / sc
    g = fl.Geo(min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad, scale=sc)
    g.poly(pts)
    cen = np.mean(pts, axis=0)
    for n, q in zip('ABCDEF', pts):
        g.label(q, n, away=cen, px=11)
    g.ticks(Fp, A, 1)
    g.ticks(Bp, C, 1)
    g.ticks(E, Fp, 2)
    g.ticks(C, D, 2)
    g.angle(Bp, A, C, f'{fl._fmt(b)}°', r_px=22, label_px=40)
    return [F(g.save(), na=True, alt=f'A hexagon ABCDEF with one line of symmetry. AB is the base. FA and BC are marked equal, and EF and CD are marked equal. '
                                      f'Angle ABC is {fl._fmt(b)}°.')]


# ───────────────────────────── 3H Q06: cylinder ─────────────────────────────

@fig(U + '3H_Q06_U01')
def cylinder(sh, k):
    L = sh['figures'][0]['length_labels']
    d = _num(L['diameter'].split()[0])
    h = _num(L['height'].split()[0])
    r = d / 2
    ratio = 0.5
    sc = min(62 / r, 230 / h)
    g = fl.Geo(-r - 0.9 * 60 / sc, r + 1.1 * 60 / sc, -r * ratio - 0.15, h + r * ratio + 0.15, scale=sc)
    fl.draw_cylinder(g, r, h, (0, 0), ratio=ratio)
    top = (0, h)
    g.seg((-r, h), (r, h), dashed=True, lw=fl.LW_THIN)
    g.ax.text(0, h + g.d(1), fl.tex(f'{d:.1f} m'), ha='center', va='center', fontsize=fl.FS, zorder=8,
              bbox=dict(boxstyle='square,pad=0.15', fc='white', ec='none'))
    g.side((r, 0), (r, h), f'{h:.1f} m', away=(0, h / 2), px=10)
    return [F(g.save(), na=True, alt=f'A closed cylinder (a tank) with diameter {d:.1f} m, shown by a dashed line across the top, and height {h:.1f} m.')]


# ───────────────────────────── 3H Q08 (b): enlargement grid ─────────────────────────────

@fig(U + '3H_Q08_U02')
def enlarge_grid(sh, k):
    shapes = sh['figures'][0]['shapes']
    P = shapes[0]['vertices']
    X = shapes[1]['vertices']
    xmax = math.ceil(max(v[0] for v in X)) + 1
    ymax = math.ceil(max(v[1] for v in X)) + 1
    p = fl.Plot(0, xmax, 0, ymax, unit_px=38 if xmax <= 7 else 34)
    p.grid(1, 1, 0.5, 0.5)
    p.cross_axes(origin=False)
    p.poly(P)
    p.poly(X)
    p.dot((0, 0), size=4)
    _t(p, (-0.0, -0.0), 'C', ha='right', va='top', bg=False)
    pc = np.mean(P, axis=0)
    xc = np.mean(X, axis=0)
    for names, V, c in (('PQR', P, pc), ('XYZ', X, xc)):
        for n, v in zip(names, V):
            v = np.array(v, float)
            dv = v - c
            if n == 'X' and k in (2, 3):
                dv = np.array([1.0, -0.6]) if k == 2 else np.array([-1.0, -0.6])
            dv = dv / (np.linalg.norm(dv) or 1)
            p.ax.text(v[0] + dv[0] * p.px_x(11), v[1] + dv[1] * p.px_y(11), fl.tex(n),
                      ha='center', va='center', fontsize=fl.FS, zorder=8)
    return [F(p.save(), alt=f'A coordinate grid with x from 0 to {xmax} and y from 0 to {ymax}. The point C is at the origin (0, 0). Triangle PQR has '
                            f'vertices at P({fl._fmt(P[0][0])}, {fl._fmt(P[0][1])}), Q({fl._fmt(P[1][0])}, {fl._fmt(P[1][1])}) and R({fl._fmt(P[2][0])}, {fl._fmt(P[2][1])}). '
                            f'Roy\'s triangle XYZ has vertices at X({fl._fmt(X[0][0])}, {fl._fmt(X[0][1])}), Y({fl._fmt(X[1][0])}, {fl._fmt(X[1][1])}) '
                            f'and Z({fl._fmt(X[2][0])}, {fl._fmt(X[2][1])}).')]


# ───────────────────────────── 3H Q14: rectangle and two triangles ─────────────────────────────

@fig(U + '3H_Q14_U01')
def rect_tris(sh, k):
    t = sh['question_text']
    af = _num(re.search(r'AF = BC = ([\d.]+) cm', t).group(1))
    m = re.search(r'AB : AE = (\d+) : (\d+)', t)
    ae = af * 1.7  # fixed proportions: a to-scale drawing would let AE be measured
    ab = ae * int(m.group(1)) / int(m.group(2))
    ang = 30
    A, E = _pt(0, 0), _pt(ae, 0)
    B, D = _pt(0, -ab), _pt(ae, -ab)
    Fp = A + af * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    Cp = B + af * np.array([math.cos(math.radians(ang)), -math.sin(math.radians(ang))])
    top = Fp[1]
    bot = -ab + Cp[1] - (-ab)
    ymin = Cp[1]
    sc = min(330 / ae, 260 / (top - ymin), 14)
    pad = 24 / sc
    g = fl.Geo(-pad * 1.2, ae + pad * 1.2, ymin - pad * 1.1, top + pad * 1.2, scale=sc)
    g.poly([A, E, D, B])
    g.poly([A, Fp, E])
    g.poly([B, Cp, D])
    cen = _pt(ae / 2, -ab / 2)
    g.label(A, 'A', direction=(-1, 0.6), px=10)
    g.label(E, 'E', direction=(1, 0.6), px=10)
    g.label(B, 'B', direction=(-1, -0.6), px=10)
    g.label(D, 'D', direction=(1, -0.6), px=10)
    g.label(Fp, 'F', direction='n', px=10)
    g.label(Cp, 'C', direction='s', px=10)
    g.side(A, Fp, f'{fl._fmt(af)} cm', away=_pt(ae / 2, 0), px=11)
    g.side(B, Cp, f'{fl._fmt(af)} cm', away=_pt(ae / 2, -ab), px=11)
    g.angle(A, Fp, E, '30°', r_px=30, label_px=44)
    g.angle(B, Cp, D, '30°', r_px=30, label_px=44)
    return [F(g.save(), na=True, alt=f'A rectangle ABDE with A top left, B bottom left, D bottom right and E top right, with AE longer than AB. '
                                      f'Triangle AFE sits on side AE above the rectangle and triangle BCD sits on side BD below it. AF = BC = {fl._fmt(af)} cm and '
                                      f'angle FAE = angle CBD = 30°.')]


# ───────────────────────────── sketch panels (3H Q17, Nov 1H Q03) ─────────────────────────────

def _curves(kind):
    x = np.linspace(-1.4, 1.4, 400)
    xp = np.linspace(0.12, 1.4, 300)
    segs = []
    if kind == 'exp':
        segs = [(x, 0.5 * np.exp(1.2 * x))]
    elif kind == 'line':
        segs = [(x, x)]
    elif kind == 'sin':
        segs = [(x, 0.85 * np.sin(2.4 * x))]
    elif kind == 'cos':
        segs = [(x, 0.85 * np.cos(2.4 * x))]
    elif kind == 'recip13':
        k_ = 0.5
        segs = [(xp, k_ / xp), (-xp[::-1], -k_ / xp[::-1])]
    elif kind == 'recip24':
        k_ = 0.5
        segs = [(xp, -k_ / xp), (-xp[::-1], k_ / xp[::-1])]
    elif kind == 'para_up_off':
        segs = [(x, 0.8 * x ** 2 - 0.5)]
    elif kind == 'para_up':
        segs = [(x, 0.9 * x ** 2)]
    elif kind == 'para_down':
        segs = [(x, -0.9 * x ** 2)]
    elif kind == 'cubic_up':
        segs = [(x, 0.9 * x ** 3)]
    elif kind == 'cubic_down':
        segs = [(x, -0.9 * x ** 3)]
    elif kind == 'cubic_turn':
        segs = [(x, 1.5 * (x ** 3 - 0.8 * x))]
    out = []
    for sx, sy in segs:
        mask = (np.abs(sy) <= 1.4) & (np.abs(sx) <= 1.4)
        cur = []
        for a, b, m in zip(sx, sy, mask):
            if m:
                cur.append((a, b))
            elif cur:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def _panels(assign, one_mark=None):
    sc = 50
    g = fl.Geo(-1.9, 5.5, -5.35, 1.9, scale=sc)
    cent = {'A': (0, 0), 'B': (3.6, 0), 'C': (0, -3.6), 'D': (3.6, -3.6)}
    for letter, kind in assign.items():
        cx, cy = cent[letter]
        g.arrow((cx - 1.5, cy), (cx + 1.5, cy), lw=fl.LW_THIN, head=9)
        g.arrow((cx, cy - 1.5), (cx, cy + 1.5), lw=fl.LW_THIN, head=9)
        for seg in _curves(kind):
            g.path([(cx + a, cy + b) for a, b in seg])
        g.text((cx, cy - 1.8), letter)
        if one_mark and one_mark == kind:
            g.seg((cx - g.d(3), cy + 0.5), (cx + g.d(3), cy + 0.5), lw=fl.LW_THIN)
            g.text((cx - g.d(8), cy + 0.5), '1', ha='right', size=fl.FS_SMALL)
    return g


_DESC = {
    'exp': 'an exponential growth curve crossing the y-axis above the origin', 'line': 'a straight line through the origin with positive gradient',
    'sin': 'a sine wave through the origin', 'cos': 'a cosine wave crossing the y-axis at its maximum',
    'recip13': 'a two-branch curve in the first and third quadrants', 'recip24': 'a two-branch curve in the second and fourth quadrants',
    'para_up_off': 'a U-shaped parabola', 'para_up': 'a U-shaped parabola with its vertex at the origin',
    'para_down': 'an inverted (n-shaped) parabola with its vertex at the origin',
    'cubic_up': 'a cubic curve through the origin rising from bottom left to top right',
    'cubic_down': 'a cubic curve through the origin falling from top left to bottom right',
    'cubic_turn': 'a cubic curve with a turning point either side of the y-axis',
}


def _panel_fig(assign, one_mark=None):
    g = _panels(assign, one_mark)
    alt = 'Four sketch graphs, each on its own axes: ' + '; '.join(f'graph {l} is {_DESC[kd]}' for l, kd in assign.items()) + '.'
    return [F(g.save(), alt=alt)]


@fig(U + '3H_Q17_U01')
def sketches_3h(sh, k):
    assign = {
        1: dict(A='exp', B='line', C='sin', D='recip13'),
        2: dict(A='para_up_off', B='recip13', C='cubic_turn', D='line'),
        3: dict(A='cos', B='exp', C='para_up_off', D='recip13'),
    }[k]
    return _panel_fig(assign)


@fig('EDX_1MA1_2020_NOVEMBER_1H_Q03_U01')
def sketches_nov(sh, k):
    assign = {
        1: dict(A='cubic_up', B='recip13', C='exp', D='para_down'),
        2: dict(A='cubic_down', B='line', C='para_up', D='recip24'),
        3: dict(A='para_down', B='cubic_up', C='recip13', D='cubic_down'),
    }[k]
    return _panel_fig(assign, one_mark='exp' if k == 1 else None)


# ───────────────────────────── 3H Q21: histogram ─────────────────────────────

@fig(U + '3H_Q21_U01')
def histogram(sh, k):
    s = sh['figures'][0]
    bars = s['bars']
    xmax = bars[-1][1]
    xstep = {1: 20, 2: 10, 3: 15}[k]
    ymax = {1: 10, 2: 12, 3: 7}[k]
    ystep = {1: 1, 2: 2, 3: 1}[k]
    p = fl.Plot(0, xmax, 0, ymax, width_px=470, height_px=300)
    p.grid(xstep, ystep, xstep / 5, ystep / 5 if ystep > 1 else 0.2)
    for lo, hi, fd in bars:
        p.poly([(lo, 0), (lo, fd), (hi, fd), (hi, 0)], fill='white')
    xl = s['x_label'].replace('Length (mm)', 'Length (mm)')
    _chart_axes(p, xl, 'Frequency density', fl._steps(0, xmax, xstep), fl._steps(0, ymax, ystep))
    desc = ', '.join(f'{fl._fmt(lo)} to {fl._fmt(hi)} with frequency density {fl._fmt(fd)}' for lo, hi, fd in bars)
    return [F(p.save(), alt=f'A histogram of {xl} against frequency density. The bars are: {desc}.')]


# ───────────────────────────── 3H Q22: circle with tangent ─────────────────────────────

@fig(U + '3H_Q22_U01')
def circle_tangent(sh, k):
    t = sh['question_text']
    bx = _num(re.search(r'Point B has coordinates \(([\d.]+), 0\)', t).group(1))
    pm = re.search(r'Point P has coordinates \((\d)p, (\d?)p\)', t)
    px_, py_ = int(pm.group(1)), int(pm.group(2) or 1)
    r = bx / 2
    sc = 300 / (bx * 1.3)
    g = fl.Geo(-r * 1.25, bx * 1.12, -r * 1.25, r * 1.25, scale=sc)
    O, B = _pt(0, 0), _pt(bx, 0)
    A = _polar(O, r, 60)
    # P lies on the circle in direction (px_, py_)
    u = np.array([px_, py_], float)
    P = u / np.linalg.norm(u) * r
    g.circle(O, r)
    g.arrow((-r * 1.2, 0), (bx * 1.08, 0), lw=fl.LW_THIN, head=10)
    g.arrow((0, -r * 1.2), (0, r * 1.22), lw=fl.LW_THIN, head=10)
    g.text((bx * 1.08 + g.d(8), 0), 'x', ha='left')
    g.text((g.d(9), r * 1.22), 'y', ha='left', va='top')
    g.seg(A, B)
    g.dot(A, 3)
    g.dot(P, 3)
    g.dot(B, 3)
    g.text((-g.d(6), -g.d(6)), 'O', ha='right', va='top')
    g.label(A, 'A', away=O, px=10)
    g.text(P + _pt(g.d(8), -g.d(6)), 'P', ha='left', va='top')
    g.text(B + _pt(g.d(4), -g.d(8)), f'B({fl._fmt(bx)}, 0)', ha='center', va='top')
    g.angle(B, O, A, '30°', r_px=44, label_px=62)
    return [F(g.save(), na=True, alt=f'A circle with centre O at the origin of x and y axes. B is the point ({fl._fmt(bx)}, 0) on the positive x-axis. '
                                      f'The line AB is a tangent to the circle at A, above the x-axis, and angle OBA = 30°. P is a point on the circle in the first quadrant.')]


# ───────────────────────────── 3H Q23: bearings ─────────────────────────────

@fig(U + '3H_Q23_U01')
def bearings(sh, k):
    pts = sh['figures'][0]['points']
    A, B, C = (_pt(*pts[n]) for n in 'ABC')
    t = sh['question_text']
    b1, b2 = (re.findall(r'on a bearing of (\d+)°', t) + ['', ''])[:2]
    L = sh['figures'][0]['length_labels']
    allp = [A, B, C]
    xs = [q[0] for q in allp]
    ys = [q[1] for q in allp]
    ntop = 3.0
    sc = min(300 / (max(xs) - min(xs) + 3), 250 / (max(ys) + ntop - min(ys)), 32)
    pad = 26 / sc
    g = fl.Geo(min(xs) - pad * 1.5, max(xs) + pad * 2.5, min(ys) - pad * 1.2, max(ys) + ntop + pad * 1.6, scale=sc)
    g.poly([A, B, C], closed=False)
    for P_ in (A, B):
        top = P_ + _pt(0, ntop)
        g.arrow(P_, top, lw=fl.LW_THIN, head=9)
        g.text(top + _pt(0, g.d(10)), 'N')
    for P_, Q_, bb in ((A, B, b1), (B, C, b2)):
        if int(bb) < 45:
            g.angle(P_, P_ + _pt(0, 1), Q_, None, r_px=26)
            g.text(P_ + _pt(-g.d(5), g.d(30)), f'{bb}°', ha='right')
        else:
            g.angle(P_, P_ + _pt(0, 1), Q_, f'{bb}°', r_px=26, label_px=48)
    g.label(A, 'A', direction=(-1, -0.7), px=10)
    g.label(B, 'B', direction=(1, 0.6), px=10)
    g.label(C, 'C', direction=(1, -0.5), px=10)

    def opp(P_, Q_):
        u1 = np.array([0, 1.0])
        u2 = (Q_ - P_) / np.linalg.norm(Q_ - P_)
        v = u1 + u2
        return P_ + v / np.linalg.norm(v) * 3

    g.side(A, B, L['AB'], away=opp(A, B), px=9)
    g.side(B, C, L['BC'], away=opp(B, C), px=9)
    return [F(g.save(), na=True, alt=f'A diagram of three towns A, B and C. B is {L["AB"]} from A on a bearing of {b1}°, and C is {L["BC"]} from B on a bearing of {b2}°. '
                                      f'North lines are drawn upwards from A and from B, with the bearings measured clockwise from north.')]


# ───────────────────────────── Nov 2020 1H Q04: four triangles ─────────────────────────────

def _tri_from(lengths_angles):
    return lengths_angles


@fig('EDX_1MA1_2020_NOVEMBER_1H_Q04_U01')
def four_triangles(sh, k):
    sc = 15
    g = fl.Geo(-1.6, 24.5, -2.6, 17.5, scale=sc)
    # cell origins
    cells = {'A': (0.5, 9.5), 'B': (13.5, 9.5), 'C': (0.5, 0.5), 'D': (13.5, 0.5)}

    def place(letter, pts, labels, rights=(), angs=()):
        ox, oy = cells[letter]
        P = [np.array([ox + q[0], oy + q[1]]) for q in pts]
        g.poly(P)
        cen = np.mean(P, axis=0)
        g.text((ox - 1.0, oy + 6.8), letter)
        for (i, j, s) in labels:
            g.side(P[i], P[j], s, away=cen, px=9, size=fl.FS - 1.5)
        for (i, j, m) in rights:
            g.right_angle(P[i], P[j], P[m], px=8)
        for (i, j, m, s) in angs:
            g.angle(P[i], P[j], P[m], s, r_px=22, label_px=34, size=fl.FS - 1.5)
        return P

    def sas(a, b, ang, flip=False):
        # side a along the base, side b at angle ang
        P0, P1 = np.array([0.0, 0.0]), np.array([a, 0.0])
        P2 = b * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        pts = [P0, P1, P2]
        if flip:
            w = max(q[0] for q in pts)
            pts = [np.array([w - q[0], q[1]]) for q in pts]
            pts = [pts[0], pts[1], pts[2]]
        return pts

    sc_ = {1: 1.0, 2: 1.45, 3: 0.8}[k]
    if k == 1:
        specs = {'A': (7, 9, 60, False), 'B': (7, 9, 50, False), 'D': (9, 7, 50, True)}
        # triangle sides: base a, other side b, angle between at P0
        for L_, (a, b, ang, flip) in specs.items():
            pts = [q * sc_ for q in sas(a, b, ang, flip)]
            i0 = 1 if flip else 0
            lab = [(0, 1, f'{a} cm'), (0, 2, f'{b} cm')]
            P = place(L_, [tuple(q) for q in pts], lab, angs=[(0, 1, 2, f'{ang}°')])  # the angle between the two sides, flipped or not
        # C: 50 degrees at P0, adjacent side 9, opposite side 7
        a_, opp, ang = 9, 7, 50
        x = (2 * a_ * math.cos(math.radians(ang)) - math.sqrt((2 * a_ * math.cos(math.radians(ang))) ** 2 - 4 * (a_ ** 2 - opp ** 2))) / 2
        P0, P1 = np.array([0.0, 0.0]), np.array([a_, 0.0])
        P2 = x * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        pts = [tuple(q * sc_) for q in (P0, P1, P2)]
        place('C', pts, [(0, 1, '9 cm'), (1, 2, '7 cm')], angs=[(0, 1, 2, '50°')])
        alt = ('Four triangles A, B, C and D. A: sides 7 cm and 9 cm with the 60° angle between them. B: sides 7 cm and 9 cm with the 50° angle between them. '
               'C: sides 7 cm and 9 cm, with the 50° angle opposite the 7 cm side. D: sides 9 cm and 7 cm with the 50° angle between them (drawn the other way round).')
    elif k == 2:
        def asa(a, a1, a2, flip=False):
            third = 180 - a1 - a2
            side1 = a * math.sin(math.radians(a2)) / math.sin(math.radians(third))
            P0, P1 = np.array([0.0, 0.0]), np.array([a, 0.0])
            P2 = side1 * np.array([math.cos(math.radians(a1)), math.sin(math.radians(a1))])
            pts = [P0, P1, P2]
            if flip:
                pts = [np.array([a - q[0], q[1]]) for q in pts]
            return pts
        for L_, (a1, a2, flip) in {'A': (40, 70, False), 'B': (40, 80, False), 'C': (80, 40, False)}.items():
            pts = [tuple(q * sc_) for q in asa(6, a1, a2)]
            place(L_, pts, [(0, 1, '6 cm')], angs=[(0, 1, 2, f'{a1}°'), (1, 2, 0, f'{a2}°')])
        # D: angles 40 (at P) and 70 (at Q), 6 cm opposite the 40 degree angle (build.py SHADOW_FIXES)
        assert 'opposite the 40° angle' in sh['question_text']
        long_side = 6 * math.sin(math.radians(70)) / math.sin(math.radians(40))
        P0 = np.array([0.0, 0.0])
        Q0 = np.array([long_side, 0.0])
        R0 = long_side * np.array([math.cos(math.radians(40)), math.sin(math.radians(40))])
        pts = [tuple(q) for q in (P0, Q0, R0)]
        place('D', pts, [(1, 2, '6 cm')], angs=[(0, 1, 2, '40°'), (1, 2, 0, '70°')])
        alt = ('Four triangles A, B, C and D. A: angles 40° and 70° with a side of 6 cm between them. B: angles 40° and 80° with a side of 6 cm between them. '
               'C: angles 80° and 40° with a side of 6 cm between them. D: angles 40° and 70° with a side of 6 cm opposite the 40° angle.')
    else:
        def rt(l1, l2, rot=0, flip=False):
            pts = [np.array([0.0, 0.0]), np.array([l1, 0.0]), np.array([0.0, l2])]
            if flip:
                pts = [np.array([l1 - q[0], q[1]]) for q in pts]
            return pts
        s_ = 0.62
        # A: legs 5 and 12 (hyp 13)
        ptsA = [tuple(q * s_) for q in rt(5, 12)]
        place('A', ptsA, [(1, 2, '13 cm'), (0, 1, '5 cm')], rights=[(0, 1, 2)])
        # B: legs 13 and 5
        ptsB = [tuple(q * s_) for q in rt(13, 5)]
        place('B', ptsB, [(0, 1, '13 cm'), (0, 2, '5 cm')], rights=[(0, 1, 2)])
        # C: same as A, rotated: legs 12 horizontal, 5 vertical
        ptsC = [tuple(q * s_) for q in rt(12, 5, flip=True)]
        place('C', ptsC, [(1, 2, '13 cm'), (0, 2, '5 cm')], rights=[(0, 1, 2)])
        # D: hyp 13, other side 12.5
        l2 = math.sqrt(169 - 12.5 ** 2)
        ptsD = [tuple(q * s_) for q in rt(12.5, l2)]
        place('D', ptsD, [(1, 2, '13 cm'), (0, 1, '12.5 cm')], rights=[(0, 1, 2)])
        alt = ('Four right-angled triangles A, B, C and D. A: hypotenuse 13 cm and one other side 5 cm. B: the two shorter sides are 13 cm and 5 cm. '
               'C: hypotenuse 13 cm and one other side 5 cm, drawn in a different orientation. D: hypotenuse 13 cm and one other side 12.5 cm.')
    return [F(g.save(), na=True, alt=alt)]


# ───────────────────────────── Nov 2020 1H Q06: parallel lines in a triangle ─────────────────────────────

@fig('EDX_1MA1_2020_NOVEMBER_1H_Q06_U01')
def par_tri(sh, k):
    t = sh['question_text']
    ebc = _num(re.search(r'Angle EBC = ([\d.]+)°', t).group(1))
    adc = _num(re.search(r'Angle ADC = ([\d.]+)°', t).group(1))
    c_ang = 180 - ebc
    D, C = _pt(0, 0), _pt(10, 0)
    # A is the intersection of rays from D (angle adc) and from C (angle 180 - c_ang)
    td, tc = math.tan(math.radians(adc)), math.tan(math.radians(c_ang))
    x = 10 * tc / (td + tc)
    A = _pt(x, x * td)
    f = 0.5
    E = D + (A - D) * f
    B = C + (A - C) * f
    pts = [A, D, C]
    sc = min(300 / 10, 220 / A[1], 40)
    pad = 24 / sc
    g = fl.Geo(-pad * 1.3, 10 + pad * 1.3, -pad * 1.3, A[1] + pad * 1.5, scale=sc)
    g.poly(pts)
    g.seg(E, B)
    cen = (A + D + C) / 3
    g.label(A, 'A', direction='n', px=10)
    g.label(D, 'D', direction=(-1, -0.6), px=10)
    g.label(C, 'C', direction=(1, -0.6), px=10)
    g.label(E, 'E', direction=(-1, 0.2), px=10)
    g.label(B, 'B', direction=(1, 0.2), px=10)
    g.angle(D, C, A, f'{fl._fmt(adc)}°', r_px=30, label_px=42)
    g.angle(B, E, C, f'{fl._fmt(ebc)}°', r_px=22, label_px=36)
    g.parallel(E, B, 1, at=0.35)
    g.parallel(D, C, 1, at=0.8)
    return [F(g.save(), na=True, alt=f'Triangle ADC with E on AD and B on AC, so AED and ABC are straight lines. EB is parallel to DC (marked with arrows). '
                                      f'Angle ADC = {fl._fmt(adc)}° and angle EBC = {fl._fmt(ebc)}°.')]

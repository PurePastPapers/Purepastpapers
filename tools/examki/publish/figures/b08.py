"""Batch b08: 1MA1 June 2025 2H/3H and 9MA0 June 2018 Papers 1, 2 and 3."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig


# ───────────────────────────── helpers ─────────────────────────────

def _n(s):
    """'−3.5' -> -3.5"""
    return float(str(s).replace('−', '-').replace(' ', ''))


def _find(pattern, text, cast=_n):
    m = re.search(pattern, text)
    if not m:
        raise ValueError(f'pattern not found: {pattern}')
    return [cast(g) for g in m.groups()] if len(m.groups()) > 1 else cast(m.group(1))


def _fmt(v):
    return fl._fmt(v)


def _rot(v, deg):
    t = math.radians(deg)
    return np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)])


def _bbox(pts, pad):
    pts = np.asarray(pts, float)
    return pts[:, 0].min() - pad, pts[:, 0].max() + pad, pts[:, 1].min() - pad, pts[:, 1].max() + pad


def _circ_int(P0, r0, P1, r1, pick_left=True):
    """Intersection of two circles; pick the point to the left of P0->P1 (or right)."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    d = np.hypot(*(P1 - P0))
    a = (r0 ** 2 - r1 ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(max(r0 ** 2 - a ** 2, 0))
    u = (P1 - P0) / d
    M = P0 + a * u
    n = np.array([-u[1], u[0]])
    return M + h * n if pick_left else M - h * n


# ───────────────────────────── 1MA1 June 2025 Paper 2H ─────────────────────────────

@fig('EDX_1MA1_2025_JUNE_2H_Q17_U01')
def exp_sketch(sh, k_):
    y1 = _find(r'\(−1, ([\d.]+)\)', sh['question_text'])
    k = 1 / y1
    ymax = y1 * 1.45
    p = fl.Plot(-3.0, 3.0, -0.18 * ymax, ymax, width_px=300, height_px=270)
    p.sketch_axes()
    x_top = math.log(ymax) / math.log(k)
    p.fn(lambda x: k ** x, max(x_top, -3.0), 2.9)
    p.dot((-1, y1))
    p.text((-1 - p.px_x(8), y1 - p.px_y(4)), f'(−1, {_fmt(y1)})', ha='right', va='top')
    return [F(p.save(), alt=f'Sketch of the graph of y = k to the power x on x and y axes with origin O. The curve is decreasing: '
                            f'it comes down steeply from the top left, crosses the y-axis above O and approaches the positive x-axis '
                            f'on the right without touching it. The point (−1, {_fmt(y1)}) on the curve is marked.')]


@fig('EDX_1MA1_2025_JUNE_2H_Q19_U01')
def cuboid_angles(sh, k_):
    t = sh['question_text']
    a_gef = _find(r'Angle GEF = (\d+)°', t)
    a_bhg = _find(r'Angle BHG = (\d+)°', t)
    ef = _find(r'EF = ([\d.]+) cm', t)
    # bottom face GFEH (E front left, F front right, G back right, H back left); B above G, A above H,
    # C above F, D above E.  EF = l, FG = depth, BG = height
    l = 1.0
    d = math.tan(math.radians(a_gef))
    h = math.tan(math.radians(a_bhg))
    d = min(max(d, 0.75), 1.25)
    h = min(max(h, 0.45), 0.85)
    proj = fl.Oblique(angle=38, k=0.62)
    P3 = {'E': (0, 0, 0), 'F': (l, 0, 0), 'G': (l, 0, d), 'H': (0, 0, d),
          'D': (0, h, 0), 'C': (l, h, 0), 'B': (l, h, d), 'A': (0, h, d)}
    P = {key: proj(*v) for key, v in P3.items()}
    pts = list(P.values())
    x0, x1, y0, y1 = _bbox(pts, 0.25)
    g = fl.Geo(x0, x1, y0, y1, scale=300 / (x1 - x0))
    for a, b in ('EF', 'FG', 'GH', 'HE', 'DC', 'CB', 'BA', 'AD', 'ED', 'FC', 'GB', 'HA'):
        g.seg(P[a], P[b])
    g.seg(P['E'], P['G'], lw=fl.LW_THIN)
    g.seg(P['H'], P['B'], lw=fl.LW_THIN)
    cen = np.mean(pts, axis=0)
    off = {'E': 'sw', 'F': 'se', 'G': 'e', 'H': 'nw', 'D': 'w', 'C': 'e', 'B': 'ne', 'A': 'nw'}
    for key, dirn in off.items():
        g.label(P[key], key, direction=dirn, px=10)
    g.angle(P['E'], P['F'], P['G'], f'{a_gef:g}°', r_px=30, label_px=44)
    g.angle(P['H'], P['G'], P['B'], f'{a_bhg:g}°', r_px=30, label_px=46)
    g.side(P['E'], P['F'], f'{_fmt(ef)} cm', away=cen)
    return [F(g.save(), na=True,
              alt=f'Cuboid ABCDEFGH. The bottom face is EFGH with E at the front left, F at the front right, G at the back right '
                  f'and H at the back left. The top face is DCBA with D above E, C above F, B above G and A above H. '
                  f'The lines EG (across the bottom face) and HB (across the back face) are drawn. '
                  f'EF = {_fmt(ef)} cm, angle GEF = {a_gef:g}° and angle BHG = {a_bhg:g}°.')]


@fig('EDX_1MA1_2025_JUNE_2H_Q22_U01')
def blank_axes(sh, k_):
    p = fl.Plot(-1, 1, -1, 1, width_px=300, height_px=300)
    p.sketch_axes()
    return [F(p.save(), after='the points where circle B meets the y-axis',
              alt='A blank pair of axes for the sketch: x-axis and y-axis crossing at the origin O, with no scale.')]


@fig('EDX_1MA1_2025_JUNE_2H_Q23_U01')
def quad_abcd(sh, k_):
    t = sh['question_text']
    ad, dc, cb = _find(r'AD = ([\d.]+) cm, DC = ([\d.]+) cm, CB = ([\d.]+) cm', t)
    aa, ac = _find(r'Angle DAB = (\d+)°, angle DCB = (\d+)°', t)
    # triangle DCB gives DB; triangle DAB (angle A, AD, DB) gives AB
    db = math.sqrt(dc ** 2 + cb ** 2 - 2 * dc * cb * math.cos(math.radians(ac)))
    abd = math.degrees(math.asin(ad * math.sin(math.radians(aa)) / db))
    adb = 180 - aa - abd
    ab = db * math.sin(math.radians(adb)) / math.sin(math.radians(aa))
    A = np.array([0.0, 0.0])
    B = np.array([ab, 0.0])
    D = ad * np.array([math.cos(math.radians(aa)), math.sin(math.radians(aa))])
    C = _circ_int(D, dc, B, cb, pick_left=True)  # on the far side of DB from A
    pts = [A, B, C, D]
    x0, x1, y0, y1 = _bbox(pts, 1.6)
    g = fl.Geo(x0, x1, y0, y1, scale=330 / (x1 - x0))
    g.poly(pts)
    cen = np.mean(pts, axis=0)
    for P, s in zip(pts, 'ABCD'):
        g.label(P, s, away=cen, px=11)
    g.side(A, D, f'{_fmt(ad)} cm', away=cen)
    g.side(D, C, f'{_fmt(dc)} cm', away=cen)
    g.side(C, B, f'{_fmt(cb)} cm', away=cen)
    g.angle(A, B, D, f'{_fmt(aa)}°', r_px=16)
    g.angle(C, D, B, f'{_fmt(ac)}°', r_px=24)
    return [F(g.save(), na=True,
              alt=f'Quadrilateral ABCD with A at the bottom left, B at the bottom right, C at the top right and D at the top left. '
                  f'AD = {_fmt(ad)} cm, DC = {_fmt(dc)} cm, CB = {_fmt(cb)} cm. Angle DAB = {_fmt(aa)}° and angle DCB = {_fmt(ac)}° are marked. '
                  f'AB is not labelled.')]


# ───────────────────────────── 1MA1 June 2025 Paper 3H ─────────────────────────────

@fig('EDX_1MA1_2025_JUNE_3H_Q01_U01')
def freq_poly_axes(sh, k_):
    spec = sh['figures'][0]
    xa, ya = spec['x_axis'], spec['y_axis']
    xmax, xs = xa['max'], xa['major_step']
    ymax, ys = ya['max'], ya['major_step']
    p = fl.Plot(0, xmax, 0, ymax, width_px=440, height_px=300)
    p.grid(xs, ys, xs / 5, ys / 5)
    p.box_axes(xa['label'], ya['label'], x_ticks=fl._steps(0, xmax, xs), y_ticks=fl._steps(0, ymax, ys))
    return [F(p.save(),
              alt=f'Blank graph paper for the frequency polygon. The horizontal axis is {xa["label"]} from 0 to {xmax} '
                  f'with labels every {xs}; the vertical axis is Frequency from 0 to {ymax} with labels every {ys}.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q07_U01')
def straight_abc(sh, k_):
    t = sh['question_text']
    ax_, ay_, bx_, by_ = [_n(v) for v in re.search(r'A has coordinates \((.+?), (.+?)\)\s*\n?.*?B has coordinates \((.+?), (.+?)\)', t, re.S).groups()]
    f = re.search(r'BC = (\d+)/(\d+) AB', t)
    ratio = int(f.group(1)) / int(f.group(2))
    A = np.array([ax_, ay_])
    B = np.array([bx_, by_])
    C = B + ratio * (B - A)
    pts = [A, B, C]
    x0, x1 = min(p_[0] for p_ in pts), max(p_[0] for p_ in pts)
    y0, y1 = min(p_[1] for p_ in pts), max(p_[1] for p_ in pts)
    xmin, xmax = min(-0.15 * (x1 - x0), x0 - 0.1 * (x1 - x0)), x1 * 1.12 + 0.5
    ymin, ymax = min(-0.15 * (y1 - y0), y0 - 0.1 * (y1 - y0)), y1 * 1.2 + 0.5
    p = fl.Plot(xmin, xmax, ymin, ymax, width_px=300, height_px=300 * (ymax - ymin) / (xmax - xmin) if False else 260)
    p.sketch_axes()
    ext = 0.18
    p.line(A - ext * (B - A) * 0, C + ext * (C - A) * 0.12)
    for P, s in zip(pts, 'ABC'):
        p.dot(P)
        p.text((P[0] - p.px_x(9), P[1] + p.px_y(8)), s, ha='right', va='bottom')
    return [F(p.save(), na=True,
              alt='A pair of axes with origin O and a straight line passing through three points A, B and C in that order, '
                  'rising from left to right, with B between A and C.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q08_U01')
def trapezium(sh, k_):
    t = sh['question_text']
    ab = _find(r'AB = ([\d.]+) cm', t)
    ad = _find(r'AD = ([\d.]+) cm', t)
    area = _find(r'area of ([\d.]+) cm', t)
    dc = 2 * area / ad - ab
    # AB and DC parallel, right angles at A and D: draw A bottom left, D above A, C to the right
    A, B, D, C = np.array([0, 0.]), np.array([ab, 0]), np.array([0, ad]), np.array([dc, ad])
    pts = [A, B, C, D]
    x0, x1, y0, y1 = _bbox(pts, 2.2)
    g = fl.Geo(x0, x1, y0, y1, scale=320 / (x1 - x0))
    g.poly([A, B, C, D])
    cen = np.mean(pts, axis=0)
    for P, s in zip(pts, 'ABCD'):
        g.label(P, s, away=cen, px=11)
    g.right_angle(A, B, D)
    g.right_angle(D, A, C)
    g.side(A, B, f'{_fmt(ab)} cm', away=cen)
    g.side(A, D, f'{_fmt(ad)} cm', away=cen)
    return [F(g.save(), na=True,
              alt=f'Trapezium ABCD with A at the bottom left, B at the bottom right, C at the top right and D at the top left. '
                  f'AB and DC are parallel, with right angles at A and D. AB = {_fmt(ab)} cm and AD = {_fmt(ad)} cm. '
                  f'BC and DC are not labelled.')]


def _cell_graph(p, cx, cy, s, fnc, letter, mark_one=False, branches=None):
    """One sketch graph inside a cell of the 8-graph figure (cell coordinates u, v in [-1.2, 1.2])."""
    from matplotlib.patches import FancyArrowPatch
    kw = dict(arrowstyle='-|>', mutation_scale=9, lw=fl.LW_THIN, color=fl.INK, shrinkA=0, shrinkB=0)
    L = 1.15
    p.ax.add_patch(FancyArrowPatch((cx - L * s, cy), (cx + L * s, cy), **kw))
    p.ax.add_patch(FancyArrowPatch((cx, cy - L * s), (cx, cy + L * s), **kw))
    p.text((cx + L * s + 4, cy - 2), 'x', ha='left', size=12)
    p.text((cx + 8, cy + L * s + 1), 'y', ha='left', va='bottom', size=12)
    for lo, hi in (branches or [(-1.1, 1.1)]):
        us = np.linspace(lo, hi, 300)
        vs = np.array([fnc(u) for u in us], float)
        vs[np.abs(vs) > 1.12] = np.nan
        p.curve(cx + us * s, cy + vs * s, clip=False)
    p.text((cx - 1.2 * s, cy + 1.2 * s), letter, ha='left', va='bottom', size=fl.FS)
    if mark_one:
        p.ax.plot([cx - 3, cx + 3], [cy + 0.5 * s, cy + 0.5 * s], color=fl.INK, lw=fl.LW_THIN)
        p.text((cx - 6, cy + 0.5 * s), '1', ha='right', size=11)


@fig('EDX_1MA1_2025_JUNE_3H_Q13_U01')
def eight_graphs(sh, k_):
    W, H, s = 172, 150, 44
    p = fl.Plot(0, 4 * W, 0, 2 * H, width_px=4 * W, height_px=2 * H)
    exp_dec = lambda u: 0.5 * math.exp(-1.45 * u)
    exp_inc = lambda u: 0.5 * math.exp(1.45 * u)
    graphs = [
        ('A', exp_dec, True, None),
        ('B', lambda u: 0.6 - 0.85 * u * u, False, None),
        ('C', lambda u: 0.3 / u, False, [(-1.1, -0.2), (0.2, 1.1)]),
        ('D', lambda u: -0.6 + 0.85 * u * u, False, None),
        ('E', lambda u: 0.9 * u ** 3, False, None),
        ('F', lambda u: 1.6 * u * (u * u - 0.55), False, None),
        ('G', lambda u: -0.3 / u, False, [(-1.1, -0.2), (0.2, 1.1)]),
        ('H', exp_inc, True, None),
    ]
    for i, (letter, f, one, br) in enumerate(graphs):
        col, row = i % 4, 1 - i // 4
        _cell_graph(p, col * W + W / 2 + 4, row * H + H / 2 - 4, s, f, letter, one, br)
    return [F(p.save(), alt='Eight sketch graphs labelled A to H, each on its own x and y axes. '
                            'A: a decreasing exponential curve crossing the y-axis at 1. '
                            'B: an inverted U-shaped parabola with its maximum on the positive y-axis. '
                            'C: a reciprocal curve with branches in the first and third quadrants. '
                            'D: a U-shaped parabola with its minimum on the negative y-axis. '
                            'E: a cubic curve through the origin, increasing throughout. '
                            'F: a cubic curve with three x-intercepts, a maximum to the left of the y-axis and a minimum to the right. '
                            'G: a reciprocal curve with branches in the second and fourth quadrants. '
                            'H: an increasing exponential curve crossing the y-axis at 1.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q14_U01')
def tri_sas(sh, k_):
    t = sh['question_text']
    ab, ac = _find(r'AB = ([\d.]+) cm, AC = ([\d.]+) cm', t)
    ang = _find(r'angle BAC = (\d+)°', t)
    A = np.array([0.0, 0.0])
    B = np.array([ab, 0.0])
    C = ac * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    pts = [A, B, C]
    x0, x1, y0, y1 = _bbox(pts, 1.2)
    g = fl.Geo(x0, x1, y0, y1, scale=320 / (x1 - x0))
    g.poly(pts)
    cen = np.mean(pts, axis=0)
    for P, s in zip(pts, 'ABC'):
        g.label(P, s, away=cen, px=11)
    g.side(A, B, f'{_fmt(ab)} cm', away=cen)
    g.side(A, C, f'{_fmt(ac)} cm', away=cen)
    g.angle(A, B, C, f'{ang:g}°', r_px=24, label_px=40 if ang < 80 else 38)
    return [F(g.save(), na=True,
              alt=f'Triangle ABC with AB = {_fmt(ab)} cm, AC = {_fmt(ac)} cm and angle BAC = {ang:g}°.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q16_U01')
def cone_on_cylinder(sh, k_):
    r, hc, hk = 1.5, 1.2, 2.8
    g = fl.Geo(-r - 1.0, r + 7.0, -1.0, hc + hk + 0.7, scale=44)
    fl.draw_cylinder(g, r, hc, centre=(0, 0))
    fl.draw_cone(g, r, hk, centre=(0, hc))
    # formula box
    bx0, bx1, by0, by1 = r + 1.0, r + 6.8, 0.7, 2.7
    g.poly([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)])
    g.text(((bx0 + bx1) / 2, (by0 + by1) / 2), r'Volume of cone $= \frac{1}{3}\pi r^{2}h$', raw=True)
    return [F(g.save(), na=True,
              alt='A solid made of a cone on top of a cylinder, the cone base having the same radius as the cylinder. '
                  'Beside it is a box with the formula: Volume of cone = one third times pi times r squared times h.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q18_U01')
def venn3_blank(sh, k_):
    t = sh['question_text']
    letters = re.findall(r'\(([A-Z])\)', t.split('\n\n')[0])
    return [F(fl.venn(sets=tuple(letters), three=True, width_px=380),
              alt=f'A blank Venn diagram: a rectangle containing three overlapping circles labelled {letters[0]}, {letters[1]} and {letters[2]}. '
                  f'No numbers are written in any region.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q20_U01')
def cyclic(sh, k_):
    t = sh['question_text']
    a_dab = _find(r'Angle DAB = (\d+)°', t)
    b_odc = _find(r'angle ODC = (\d+)°', t)
    dob = 2 * a_dab
    doc = 180 - 2 * b_odc
    cob = dob - doc
    rot = -25
    ang = {'C': 0 + rot, 'D': doc + rot, 'B': -cob + rot, 'A': doc + (360 - dob) / 2 + rot + 0 * 1}
    ang['A'] = doc + rot + (360 - dob) / 2 + 0
    pt = {key: np.array([math.cos(math.radians(v)), math.sin(math.radians(v))]) for key, v in ang.items()}
    O = np.array([0.0, 0.0])
    g = fl.Geo(-1.4, 1.4, -1.4, 1.4, scale=150)
    g.circle(O, 1.0)
    g.poly([pt['A'], pt['B'], pt['C'], pt['D']])
    g.seg(O, pt['D'])
    g.seg(O, pt['B'])
    g.dot(O, size=3)
    g.label(O, 'O', direction='s', px=10) if False else g.text(O + np.array([g.d(10), -g.d(9)]), 'O')
    for key in 'ABCD':
        g.label(pt[key], key, away=O, px=11)
    g.angle(pt['A'], pt['B'], pt['D'], f'{a_dab:g}°', r_px=22, label_px=40)
    g.angle(pt['D'], O, pt['C'], f'{b_odc:g}°', r_px=26, label_px=58)
    return [F(g.save(), na=True,
              alt=f'A circle with centre O and points A, B, C and D on the circumference, joined to form quadrilateral ABCD. '
                  f'O is joined to D and to B. Angle DAB = {a_dab:g}° and angle ODC = {b_odc:g}°.')]


@fig('EDX_1MA1_2025_JUNE_3H_Q23_U01')
def oacb(sh, k_):
    t = sh['question_text']
    m = _find(r'OB→ = (\d+)b', t)
    pp, qq = _find(r'BN : NC = (\d+) : (\d+)', t)
    O = np.array([0.0, 0.0])
    a = np.array([4.3, 0.0])
    B = np.array([2.2, 5.0])
    b = B / m
    A = a
    C = A + b
    M = a / 2
    N = B + pp / (pp + qq) * (C - B)
    # P: intersection of line MN with line AC
    d1, d2 = N - M, b
    s = np.linalg.solve(np.array([d1, -d2]).T, A - M)
    P = M + s[0] * d1
    pts = [O, A, C, B, P, M, N]
    x0, x1, y0, y1 = _bbox(pts, 0.9)
    g = fl.Geo(x0, x1, y0, y1, scale=330 / (x1 - x0))
    g.poly([O, A, C, B])
    g.seg(C, P)
    g.seg(M, P, lw=fl.LW)
    for Q in (M, N, P):
        g.dot(Q, size=3)
    cen = np.mean([O, A, C, B], axis=0)
    g.label(O, 'O', direction='sw', px=10)
    g.label(A, 'A', direction='s', px=10)
    g.label(C, 'C', direction='e', px=10)
    g.label(B, 'B', direction='nw', px=10)
    g.label(P, 'P', direction='ne', px=10)
    g.label(M, 'M', direction='s', px=10)
    g.label(N, 'N', direction='w', px=10)
    return [F(g.save(), na=True,
              alt='Quadrilateral OACB with O at the bottom left, A at the bottom right, C above and to the right of A, and B above O. '
                  'OB is parallel to AC. The line AC is extended beyond C to a point P. M is the midpoint of OA and N is on BC. '
                  'The points M, N and P lie on a straight line.')]


# ───────────────────────────── 9MA0 June 2018 Paper 1 ─────────────────────────────

@fig('EDX_9MA0_2018_JUNE_01_Q03_U01')
def sector(sh, k_):
    t = sh['question_text']
    r = _find(r'perimeter of the sector is (\d+) times', t)
    theta = {1: 1.0, 2: 0.4, 3: 2.0}[k_]
    # perimeter 2r + r*theta = m * r * theta  ->  theta = 2 / (m - 1)
    theta = 2 / (r - 1)
    R = 4.0
    O = np.array([0.0, 0.0])
    A = R * np.array([math.cos(theta / 2), math.sin(theta / 2)])
    B = R * np.array([math.cos(theta / 2), -math.sin(theta / 2)])
    th = math.degrees(theta)
    pts = [O, A, B, (R, 0)]
    if theta > math.pi / 2:
        pts.append((R * math.cos(theta / 2), 0))
    x0 = min(p_[0] for p_ in pts) - 1.4
    x1 = max(p_[0] for p_ in pts) + 1.2
    y0 = min(p_[1] for p_ in pts) - 1.0
    y1 = max(p_[1] for p_ in pts) + 1.0
    g = fl.Geo(x0, x1, y0, y1, scale=min(260 / (x1 - x0), 70))
    g.sector(O, R, -th / 2, th / 2)
    mid = (A + B) / 2 + np.array([0, 0.0])
    axis_pt = np.array([R * 0.55 * math.cos(0), 0.0])
    g.label(O, 'O', direction='w', px=10)
    g.label(A, 'A', away=O, px=10)
    g.label(B, 'B', away=O, px=10)
    g.side(O, A, 'r cm', away=np.array([R * 0.6, 0.0]), px=10)
    g.side(O, B, 'r cm', away=np.array([R * 0.6, 0.0]), px=10)
    if theta < 0.8:
        g.angle(O, A, B, 'θ', r_px=60, label_px=80)
    else:
        g.angle(O, A, B, 'θ', r_px=24, label_px=40)
    return [F(g.save(), caption='Figure 1',
              alt='A sector AOB of a circle with centre O. The radii OA and OB are each labelled r cm and the angle AOB at O is labelled θ.')]


@fig('EDX_9MA0_2018_JUNE_01_Q04_U02')
def cobweb_graph(sh, k_):
    t = sh['question_text']
    a, c = _find(r'y = (\d+) ln\((\d+) − x\)', t, cast=float)
    x1 = _find(r'starting with x₁ = (\d+)', t)
    f = lambda x: a * math.log(c - x)
    alpha = 0.0
    lo, hi = 0.0, c - 1e-6
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(mid) - mid > 0:
            lo = mid
        else:
            hi = mid
    alpha = lo
    ytop = max(f(0), c) + 0.6
    xt = c + 0.8
    ybot = -1.6
    unit = 400 / (xt + 0.4)
    p = fl.Plot(-0.4, xt, ybot, ytop, unit_px=unit)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='sw')
    xe = c - math.exp(ybot * 0.85 / a)
    p.fn(f, 0, xe)
    xl = min(ytop - 0.2, xt - 0.6)
    p.line((0, 0), (xl, xl))
    p.dot((alpha, alpha))
    p.line((alpha, alpha), (alpha, 0), dashed=True)
    p.text((alpha, -p.px_y(7)), 'α', va='top')
    p.ax.plot([x1, x1], [0, p.px_y(5)], color=fl.INK, lw=fl.LW_THIN)
    p.text((x1 + p.px_x(3), p.px_y(9)), '$x_1$', ha='left', va='bottom', raw=True)
    lx = 1.6 if f(0) > ytop - 1.2 else 0.3
    p.text((lx, f(lx) + p.px_y(10)), f'$y={int(a)}\\ln(9-x)$'.replace('9', str(int(c))), ha='left', va='bottom', raw=True)
    p.text((xl + p.px_x(5), xl), '$y=x$', ha='left', va='bottom', raw=True)
    return [F(p.save(), caption='Figure 2',
              alt=f'Axes with origin O showing the curve y = {int(a)} ln({int(c)} − x), which decreases from the y-axis towards the right and '
                  f'passes below the x-axis, and the straight line y = x through the origin. They cross at the point with x-coordinate α, '
                  f'marked on the x-axis with a dashed line. The starting value x₁ is marked on the x-axis.')]


def _tangent_circle(sh):
    t = sh['question_text']
    cx, cy = _find(r'coordinates \((\d+), (\d+)\)', t, cast=float)
    m, c = _find(r'y = (\d+)x ([+−-] \d+)', t.replace('−', '-').replace('- ', '-').replace('+ ', '+'), cast=float) if False else (None, None)
    mm = re.search(r'y = (\d+)x ([+−]) (\d+)', t)
    m = float(mm.group(1))
    c = float(mm.group(3)) * (1 if mm.group(2) == '+' else -1)
    # foot of perpendicular from A to y = mx + c
    px = (cx + m * (cy - c)) / (1 + m * m)
    py = m * px + c
    r = math.hypot(cx - px, cy - py)
    return np.array([cx, cy]), m, c, np.array([px, py]), r


@fig('EDX_9MA0_2018_JUNE_01_Q06_U01', 'EDX_9MA0_2018_JUNE_01_Q06_U02')
def circle_tangent(sh, k_):
    A, m, c, P, r = _tangent_circle(sh)
    xlo = min(-1.6, A[0] - r - 0.5, -c / m - 1.5 if -c / m < 0 else -1.6)
    xhi = A[0] + r + 1.8
    ylo = min(-1.0, c - 0.5 if c < 0 and c > -9 else -1.0)
    yhi = A[1] + r + 1.6
    if c < 0:
        ylo = min(ylo, c * 1.0 - 0.8) if abs(c) < 9 else -1.0
    if xlo > -1.5:
        xlo = -1.5
    ylo = min(ylo, A[1] - r - 0.5)
    unit = min(26, 340 / (xhi - xlo), 380 / (yhi - ylo))
    p = fl.Plot(xlo, xhi, ylo, yhi, unit_px=unit)
    p.sketch_axes()
    th = np.linspace(0, 2 * math.pi, 400)
    p.curve(A[0] + r * np.cos(th), A[1] + r * np.sin(th))
    xa, xb = (ylo - c) / m, (yhi - 0.3 - c) / m
    p.line((xa, ylo), (xb, yhi - 0.3))
    p.dot(A)
    p.dot(P)
    # labels
    p.text((A[0] + p.px_x(7), A[1] - p.px_y(7)), 'A', ha='left', va='top')
    v = (P - A) / r
    p.text(P + np.array([p.px_x(-9 if v[0] < 0 else 9) * 1, p.px_y(9)]) if False else (P[0] - p.px_x(10), P[1] + p.px_y(8)), 'P', ha='right', va='bottom')
    p.text((xb + p.px_x(8), yhi - 0.3 - p.px_y(2)), 'l', ha='left', va='top')
    ang = math.radians(35)
    p.text((A[0] + (r + p.px_x(12)) * math.cos(ang), A[1] + (r + p.px_y(12)) * math.sin(ang)), 'C', ha='left', va='bottom')
    return [F(p.save(), caption='Figure 3', na=False,
              alt=f'A circle C with centre A and a straight line l, drawn on x and y axes with origin O. The line l touches the circle at the point P '
                  f'(l is a tangent). A and P are marked with dots.')]


def _implicit(sh):
    t = sh['question_text']
    b = _find(r'x² [−+] (\d+)xy', t)
    sign = -1 if re.search(r'x² − \d+xy', t) else 1
    cc = _find(r'xy \+ (\d+)y²', t)
    rhs = _find(r'= (\d+)(?:\n|,| )', t)
    return sign * b, cc, rhs


@fig('EDX_9MA0_2018_JUNE_01_Q09_U01', 'EDX_9MA0_2018_JUNE_01_Q09_U02')
def implicit_curve(sh, k_):
    b, cc, rhs = _implicit(sh)
    th = np.linspace(0, 2 * math.pi, 1200)
    den = np.cos(th) ** 2 + b * np.cos(th) * np.sin(th) + cc * np.sin(th) ** 2
    rr = np.sqrt(rhs / den)
    xs, ys = rr * np.cos(th), rr * np.sin(th)
    i_q = int(np.argmax(xs))
    i_p = int(np.argmin(xs))
    xm, ym = xs.max() * 1.18, np.abs(ys).max() * 1.35
    unit = 175 / max(ym, 1e-9) if False else min(300 / xm / 2, 200 / ym / 2 * 1.0)
    p = fl.Plot(-xm, xm, -ym, ym, unit_px=unit)
    p.sketch_axes()
    p.curve(np.append(xs, xs[0]), np.append(ys, ys[0]))
    p.dot((xs[i_p], ys[i_p]))
    p.dot((xs[i_q], ys[i_q]))
    p.text((xs[i_p] - p.px_x(7), ys[i_p] + p.px_y(2)), 'P', ha='right', va='center')
    p.text((xs[i_q] + p.px_x(7), ys[i_q] - p.px_y(2)), 'Q', ha='left', va='center')
    return [F(p.save(), caption='Figure 4',
              alt='A closed oval curve centred at the origin O, on x and y axes, tilted so that it leans up to the right. '
                  'The point P on the curve is the furthest to the left (west) and the point Q is the furthest to the right (east); both are marked.')]


# ───────────────────────────── 9MA0 June 2018 Paper 2 ─────────────────────────────

@fig('EDX_9MA0_2018_JUNE_02_Q08_U01', 'EDX_9MA0_2018_JUNE_02_Q08_U02')
def trajectory(sh, k_):
    t = sh['question_text']
    hmax = _find(r'maximum height of (\d+) metres', t)
    rng = _find(r'at a point (\d+) metres from', t)
    p = fl.Plot(-0.06 * rng, rng * 1.14, -0.12 * hmax * 1.3, hmax * 1.3, width_px=440, height_px=230)
    p.sketch_axes(x_label='x', y_label='H')
    p.fn(lambda x: 4 * hmax * x * (rng - x) / rng ** 2, 0, rng)
    return [F(p.save(), caption='Figure 1',
              alt='A graph of height H against horizontal distance x with origin O. The curve is an upside-down U shape (a parabola): '
                  'it starts at O, rises to a maximum and comes back down to meet the x-axis again. No values are marked on the axes.')]


@fig('EDX_9MA0_2018_JUNE_02_Q13_U01')
def xlnx(sh, k_):
    t = sh['question_text']
    m = re.search(r'y = (\d*)x ln x', t)
    a = float(m.group(1) or 1)
    xp = {1: math.e ** 2, 2: math.e, 3: math.e}[k_]
    yp = a * xp * math.log(xp)
    slope = a * (math.log(xp) + 1)
    xi = xp + yp * slope           # normal meets the x-axis
    f = lambda x: a * x * math.log(x)
    xmax = xi * 1.1
    ymax = yp * 1.35
    p = fl.Plot(-0.06 * xmax, xmax, -0.2 * ymax, ymax, width_px=450, height_px=240)
    xs = np.linspace(1, xp, 200)
    shade = list(zip(xs, [f(x) for x in xs])) + [(xi, 0)]
    p.shade(shade)
    p.sketch_axes()
    x_end = xp * 1.22
    xs_all = np.exp(np.linspace(math.log(1e-4), math.log(x_end), 700))
    p.curve(xs_all, [f(x) for x in xs_all])
    p.line((xp, yp), (xi, 0))
    p.dot((xp, yp))
    p.text((xp - p.px_x(7), yp + p.px_y(5)), 'P', ha='right', va='bottom')
    p.text((x_end + p.px_x(6), f(x_end)), 'C', ha='left', va='center')
    mx, my = (xp + xi) / 2, yp / 2
    p.text((mx + p.px_x(10), my + p.px_y(8)), 'l', ha='left', va='bottom')
    p.text((xp + (xi - xp) * 0.2, yp * 0.2), 'R', ha='center', va='center') if False else p.text((xp * 0.9 + (xi - xp * 0.9) * 0.28 + 0, yp * 0.17), 'R')
    return [F(p.save(), caption='Figure 2',
              alt=f'A sketch of part of the curve C with equation y = {"" if a == 1 else _fmt(a)}x ln x for x greater than 0, on x and y axes with origin O. '
                  f'The curve starts at the origin, dips slightly below the x-axis, crosses the x-axis at x = 1 and then rises. '
                  f'P is a point on the curve. The straight line l is the normal at P and goes down to the right to meet the x-axis. '
                  f'The region R bounded by the curve, the line l and the x-axis is shaded.')]


# ───────────────────────────── 9MA0 June 2018 Paper 3 ─────────────────────────────

@fig('EDX_9MA0_2018_JUNE_03_Q04_U04', 'EDX_9MA0_2018_JUNE_03_Q04_U05', 'EDX_9MA0_2018_JUNE_03_Q04_U06',
     'EDX_9MA0_2018_JUNE_03_Q04_U07')
def box_outliers(sh, k_):
    spec = sh['figures'][0]
    lo, q1, me, q3, hi = spec['min_whisker'], spec['Q1'], spec['median'], spec['Q3'], spec['max_whisker']
    outs = spec.get('outliers', [])
    top = max([hi] + list(outs))
    step = 10 if top > 60 else 5
    amax = (int(top // step) + 1) * step
    p = fl.Plot(0, amax, 0, 2.4, width_px=500, height_px=150)
    p.box_axes('Time (minutes)', '', x_ticks=fl._steps(0, amax, step))
    y = 1.3
    h = 0.55
    p.poly([(q1, y - h), (q3, y - h), (q3, y + h), (q1, y + h)], fill='white')
    p.line((me, y - h), (me, y + h))
    p.line((lo, y), (q1, y))
    p.line((q3, y), (hi, y))
    p.line((lo, y - 0.3), (lo, y + 0.3))
    p.line((hi, y - 0.3), (hi, y + 0.3))
    if outs:
        p.points([(o, y) for o in outs])
    oc = f' There are outliers marked with crosses at {outs[0]} and {outs[1]}.' if outs else ' There are no outliers.'
    return [F(p.save(),
              alt=f'A box plot of the times in minutes on a horizontal axis from 0 to {amax}. The lower whisker ends at {lo}, the lower quartile is {q1}, '
                  f'the median is {me}, the upper quartile is {q3} and the upper whisker ends at {hi}.' + oc)]


@fig('EDX_9MA0_2018_JUNE_03_Q07_U01')
def crate(sh, k_):
    t = sh['question_text']
    mass = _find(r'crate of mass (\d+) kg', t)
    force = _find(r'(?:tension|thrust) in the handle is (\d+) N', t)
    a_, b_ = _find(r'tan α = (\d+)/(\d+)', t)
    alpha = math.degrees(math.atan2(a_, b_))
    pulled_first = 'pulled in a straight line' in t
    mass_s, force_s = _fmt(mass), _fmt(force)

    def draw(pull):
        W, Hh = 2.6, 1.3
        hl = 2.4  # handle length
        ca = math.radians(alpha)
        g = fl.Geo(-2.4, W + 3.6, -0.7, Hh + 2.4, scale=44)
        g.seg((-2.2, 0), (W + 3.4, 0), lw=fl.LW)
        g.poly([(0, 0), (W, 0), (W, Hh), (0, Hh)])
        g.text((W / 2, Hh / 2), f'{mass_s} kg')
        if pull:
            base = np.array([W, Hh * 0.7])
            tip = base + hl * np.array([math.cos(ca), math.sin(ca)])
            g.seg(base, tip)
            g.arrow(base + 0.45 * (tip - base), tip, head=11)
            g.seg(base, base + np.array([1.7, 0]), dashed=True, lw=fl.LW_THIN)
            g.angle(base, base + np.array([1, 0]), tip, 'α', r_px=36, label_px=50)
            g.text(tip + np.array([g.d(8), g.d(2)]) , f'{force_s} N', ha='left', va='center')
        else:
            base = np.array([0.0, Hh * 0.7])
            tip = base + hl * np.array([-math.cos(ca), math.sin(ca)])
            g.seg(base, tip)
            g.arrow(base + 0.55 * (tip - base), base + 0.12 * (tip - base), head=11)
            g.seg(base, base - np.array([1.7, 0]), dashed=True, lw=fl.LW_THIN)
            g.angle(base, base - np.array([1, 0]), tip, 'α', r_px=36, label_px=50)
            g.text(tip + np.array([-g.d(8), g.d(2)]), f'{force_s} N', ha='right', va='center')
        return g.save()

    fig1_pull = pulled_first
    pull_desc = ('The handle is attached to the right-hand (front) top of the crate and slopes up and to the right; the force {f} N acts along the handle, away from the crate (a pull)',
                 'The handle is attached to the left-hand (back) top of the crate and slopes up and to the left; the force {f} N acts along the handle, towards the crate (a push)')
    def alt(pull):
        return (f'A crate of mass {mass_s} kg resting on a horizontal floor. ' + pull_desc[0 if pull else 1].format(f=force_s) +
                '. The angle between the handle and the horizontal floor is α.')
    return [F(draw(fig1_pull), caption='Figure 1', alt=alt(fig1_pull)),
            F(draw(not fig1_pull), caption='Figure 2', after='as shown in Figure 2 below', alt=alt(not fig1_pull))]

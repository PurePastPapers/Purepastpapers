"""Edexcel 1MA1 November 2022 Paper 3H: diagrams for Q16, Q20, Q23, Q24, Q25 and Q26."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix


def _unit_v(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ───────────── Q16: cyclic quadrilateral ABDE, lines ABC and EDC ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q16_U01')
def cyclic_quad(sh, k):
    q = sh['question_text']
    f = sh['figures'][0]
    A, B, D, E = f['vertices']
    C = f['extra_point']
    theta = float(re.search(r'Angle %s%s%s = (\d+)°' % (D, B, C), q).group(1))
    m = re.search(r'angle %s%s%s : size of angle %s%s%s = (\d+) : (\d+)' % (E, A, B, B, C, D), q)
    ra, rb = int(m.group(1)), int(m.group(2))
    r = ra / rb
    x = (180 - theta) / (1 + r)          # angle BCD
    ang_d = 180 - x - theta               # angle BDC = angle EAB (cyclic quadrilateral)
    assert abs(ang_d - r * x) < 1e-6
    rad = math.radians
    # C at the origin; line CED along the negative x axis, line CBA going up and left at angle x
    cd = 1.6
    cb = cd * math.sin(rad(ang_d)) / math.sin(rad(theta))
    ca = cb + 1.4
    ce = cb * ca / cd                     # power of the point C: CB.CA = CD.CE
    assert ce > cd
    u1 = np.array([-1.0, 0.0])
    u2 = np.array([-math.cos(rad(x)), math.sin(rad(x))])
    Cp = np.zeros(2)
    Pd, Pe, Pb, Pa = Cp + cd * u1, Cp + ce * u1, Cp + cb * u2, Cp + ca * u2
    # circumcentre of A, B, D (E lies on the same circle by the power of the point)
    M = np.array([[2 * (Pb[0] - Pa[0]), 2 * (Pb[1] - Pa[1])], [2 * (Pd[0] - Pa[0]), 2 * (Pd[1] - Pa[1])]])
    rhs = np.array([Pb @ Pb - Pa @ Pa, Pd @ Pd - Pa @ Pa])
    O = np.linalg.solve(M, rhs)
    R = np.linalg.norm(Pa - O)
    assert abs(np.linalg.norm(Pe - O) - R) < 1e-6
    pad = 1.0
    g = fl.Geo(O[0] - R - pad, Cp[0] + pad, O[1] - R - pad * 0.6, O[1] + R + pad * 0.8, scale=62)
    g.circle(O, R)
    g.seg(Pa, Cp)
    g.seg(Pe, Cp)
    g.seg(Pb, Pd)
    g.seg(Pa, Pe)
    for P, s in ((Pa, A), (Pb, B), (Pd, D), (Pe, E)):
        g.label(P, s, away=O, px=12)
    g.label(Cp, C, away=(Cp[0] - 1, Cp[1]), px=12)
    g.angle(Pb, Pd, Cp, None, r_px=24)
    bis = _unit_v(_unit_v(Pd - Pb) + _unit_v(Cp - Pb))
    g.text(Pb + bis * g.d(38) + [g.d(3), -g.d(9)], '%d°' % theta, ha='left', va='center')
    return [F(g.save(), na=True,
              alt=f'Circle through the points {A}, {B}, {D} and {E} in that order, so {A}{B}{D}{E} is a cyclic quadrilateral. '
                  f'Straight lines {A}{B}{C} and {E}{D}{C} meet at {C}, outside the circle, with {B} between {A} and {C} and '
                  f'{D} between {E} and {C}. The line {B}{D} is drawn and angle {D}{B}{C} is marked {theta:g}°.')]


# ───────────── Q20: triangle with four points on the base ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q20_U01')
def base_cevians(sh, k):
    f = sh['figures'][0]
    a, b, c, d = f['base_points']
    e = f['apex']
    m = re.search(r'%s%s:%s%s:%s%s = (\d+):(\d+):(\d+)' % (a, b, b, c, c, d), sh['question_text'])
    p1, p2, p3 = (int(v) for v in m.groups())
    assert p1 == p3
    tot = p1 + p2 + p3
    W = 6.0
    xs = [0, W * p1 / tot, W * (p1 + p2) / tot, W]
    base = [(x, 0) for x in xs]
    apex = (W / 2, -5.2)
    g = fl.Geo(-0.6, W + 0.6, -5.9, 0.7, scale=52)
    g.seg(base[0], base[3])
    for P in base:
        g.seg(P, apex)
    for P, s in zip(base, (a, b, c, d)):
        g.text((P[0], 0.4), s)
    g.text((apex[0], apex[1] - 0.4), e)
    return [F(g.save(), na=True,
              alt=f'Triangle {a}{d}{e} with {a}, {b}, {c} and {d} in that order along the top side {a}{d}, and {e} below it. '
                  f'The lines {e}{a}, {e}{b}, {e}{c} and {e}{d} are drawn. {a}{b}:{b}{c}:{c}{d} = {p1}:{p2}:{p3}.')]


# ───────────── Q23(a): graph of a cubic on a grid ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q23_U01')
def cubic_grid(sh, k):
    f = sh['figures'][0]
    roots = f['roots']
    x0, x1 = f['x_range']
    y0, y1 = f['y_range']
    r1, r2, r3 = roots
    assert -r1 * r2 * r3 == f['y_intercept']
    p = fl.Plot(x0, x1, y0, y1, unit_px=30)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    p.fn(lambda x: (x - r1) * (x - r2) * (x - r3), x0, x1)
    return [F(p.save(),
              alt=f'Coordinate grid with x from {x0} to {x1} and y from {y0} to {y1}. The graph of y = f(x) is a smooth cubic curve '
                  f'rising from the bottom left to the top right, crossing the x axis at ({r1}, 0), ({r2}, 0) and ({r3}, 0) '
                  f'and the y axis at (0, {f["y_intercept"]}).')]


# ───────────── Q23(b): graph A reflected to give graph B ─────────────
def _num(s):
    return float(s.replace('−', '-'))


@fig('EDX_1MA1_2022_NOVEMBER_3H_Q23_U02')
def two_curves(sh, k):
    fg = sh['figures'][0]
    q = 'Graph A is %s.\nGraph B is %s.' % (fg['A'], fg['B'])   # description lives in the spec; stem text is trimmed
    if k == 1:
        m = re.search(r'Graph A is a U-shaped curve with its minimum at \((−?\d+), (−?\d+)\), crossing the x axis at \((−?\d+), 0\)', q)
        mx, my, r1 = (_num(v) for v in m.groups())
        m2 = re.search(r'Graph B is a U-shaped curve with its minimum at \((−?\d+), (−?\d+)\)', q)
        assert (_num(m2.group(1)), _num(m2.group(2))) == (-mx, my)
        # y = (x − mx)² + my, passing through (r1, 0)
        assert abs((r1 - mx) ** 2 + my) < 1e-9
        a = lambda x: (x - mx) ** 2 + my
        x0, x1, y0, y1 = -5, 5, -2, 5
        desc = f'Graph A is a U-shaped curve with its minimum at ({mx:g}, {my:g}); graph B is its mirror image in the y axis, with its minimum at ({-mx:g}, {my:g})'
    elif k == 2:
        m = re.search(r'Graph A is a curve that touches the x axis at \((\d+), 0\), crosses the x axis at \(0, 0\), and passes through \((\d+), (\d+)\) and \((\d+), (\d+)\)', q)
        t, xa, ya, xb, yb = (int(v) for v in m.groups())
        a = lambda x: x * (x - t) ** 2
        assert abs(a(xa) - ya) < 1e-9 and abs(a(xb) - yb) < 1e-9
        x0, x1, y0, y1 = -5, 5, -4, 4
        desc = (f'Graph A is a curve that touches the x axis at ({t}, 0), crosses it at (0, 0) and passes through ({xa}, {ya}) and ({xb}, {yb}); '
                f'graph B is its mirror image in the y axis, touching the x axis at ({-t}, 0) and passing through ({-xa}, {ya}) and ({-xb}, {yb})')
    else:
        m = re.search(r'Graph A is an increasing curve that passes through \((\d+), (\d+)\), \((\d+), (\d+)\) and \((\d+), (\d+)\)', q)
        v = [int(s) for s in m.groups()]
        a = lambda x: 2.0 ** x
        assert all(abs(a(v[i]) - v[i + 1]) < 1e-9 for i in (0, 2, 4))
        x0, x1, y0, y1 = -5, 5, -2, 6
        desc = ('Graph A is an increasing curve through (0, 1), (1, 2) and (2, 4), close to the negative x axis on the left; '
                'graph B is its mirror image in the y axis, a decreasing curve through (0, 1), (−1, 2) and (−2, 4), close to the positive x axis on the right')
    b = lambda x: a(-x)
    p = fl.Plot(x0, x1, y0, y1, unit_px=30)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    p.fn(a, x0, x1)
    p.fn(b, x0, x1)

    for fn, name in ((a, 'A'), (b, 'B')):
        # label the curve at the frame edge where it leaves the grid
        xs = np.linspace(x0, x1, 4001)
        outs = [(x, 'top' if fn(x) > y1 else 'bottom') for x in xs if fn(x) > y1 or fn(x) < y0]
        sgn = 1 if name == 'A' else -1                       # ties: A is labelled on the right, B on the left
        x, side = max(outs, key=lambda t: (round(abs(t[0]), 6), sgn * t[0]))     # end of the curve furthest from the y axis
        x = float(np.clip(x, x0 + 0.5, x1 - 0.5))
        yy = y1 + p.px_y(14) if side == 'top' else y0 - p.px_y(14)
        p.text((x, yy), r'graph $\mathbf{%s}$' % name, raw=True)
    return [F(p.save(),
              alt=f'Coordinate grid with x from {x0} to {x1} and y from {y0} to {y1} showing two graphs, labelled graph A and graph B. {desc}.')]


# ───────────── Q24: quadrilateral CDEF with vector arrows ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q24_U01')
def vector_quad(sh, k):
    q = sh['question_text']
    m = re.search(r'→FE = (\d*)a\s+→ED = (\d*)b\s+→CD = (\d*)a', q)
    mf, mb, mc = (int(s) if s else 1 for s in m.groups())
    U, V = 1.0, 1.5
    F_ = np.array([0.0, 0.0])
    E = F_ + [mf * U, 0]
    D = E + _unit_v([0.68, 0.73]) * mb * V
    C = D - [mc * U, 0]
    assert C[0] < F_[0] and F_[0] > C[0]
    cen = (F_ + E + D + C) / 4
    g = fl.Geo(C[0] - 0.6, D[0] + 0.6, -0.9, D[1] + 0.9, scale=58)
    g.poly([C, D, E, F_])

    def mid_arrow(P, Q):
        M = (P + Q) / 2
        t = _unit_v(Q - P)
        g.arrow(M - t * 0.06, M + t * 0.06, head=11, lw=1.0)

    mid_arrow(F_, E)
    mid_arrow(C, D)
    mid_arrow(E, D)

    def vlabel(n, ch):
        s = (str(n) if n > 1 else '') + ch
        return r'$\mathbf{%s}$' % s
    g.text(((C + D) / 2) + [0, 0.3], vlabel(mc, 'a'), raw=True)
    g.text(((F_ + E) / 2) + [0, -0.3], vlabel(mf, 'a'), raw=True)
    g.text(((E + D) / 2) + [0.32, -0.12], vlabel(mb, 'b'), raw=True)
    for P, s in ((C, 'C'), (D, 'D'), (E, 'E'), (F_, 'F')):
        g.label(P, s, away=cen, px=12)
    return [F(g.save(),
              alt=f'Quadrilateral CDEF. C and D are the top vertices, F and E the bottom vertices, with CD parallel to FE. '
                  f'D is above and to the right of E; F is below and to the right of C. Arrows mark the directions of the sides: '
                  f'FE is labelled {"" if mf == 1 else mf}a, CD is labelled {"" if mc == 1 else mc}a, '
                  f'and ED is labelled {"" if mb == 1 else mb}b.')]


# ───────────── Q25: square-based pyramid cut by a plane parallel to its base ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q25_U01')
def cut_pyramid(sh, k):
    B1, B2, B3, B4 = (np.array(v, float) for v in ((0, 0), (1.9, -0.55), (3.5, 0.3), (1.6, 0.85)))
    Ap = np.array([1.75, 4.6])
    f = 0.5
    X1, X2, X3, X4 = (Ap + f * (B - Ap) for B in (B1, B2, B3, B4))
    g = fl.Geo(-0.4, 5.6, -1.0, 5.0, scale=52)
    # outline and visible edges
    g.seg(Ap, B1)
    g.seg(Ap, B2)
    g.seg(Ap, B3)
    g.seg(B1, B2)
    g.seg(B2, B3)
    g.seg(B3, B4, dashed=True, lw=fl.LW_THIN)
    g.seg(B4, B1, dashed=True, lw=fl.LW_THIN)
    g.seg(Ap, B4, dashed=True, lw=fl.LW_THIN)
    g.seg(X1, X2)
    g.seg(X2, X3)
    g.seg(X3, X4, dashed=True, lw=fl.LW_THIN)
    g.seg(X4, X1, dashed=True, lw=fl.LW_THIN)
    # leader lines to the two labels
    top_pt = Ap + 0.25 * (B3 - Ap)
    bot_pt = X3 + 0.5 * (B3 - X3)
    g.seg(top_pt + [0.12, 0], (4.3, 3.6))
    g.text((4.45, 3.6), 'top', ha='left', raw=True)
    g.seg(bot_pt + [0.1, 0], (4.3, 1.3))
    g.text((4.45, 1.3), 'bottom', ha='left', raw=True)
    letter = re.search(r'pyramid (\w) is formed', sh['question_text']).group(1)
    return [F(g.save(),
              alt=f'Square-based pyramid {letter} cut by a plane parallel to its base into a smaller pyramid at the top, '
                  f'labelled top, and a lower part, labelled bottom. Hidden edges are dashed.')]


# ───────────── Q26: regular heptagon with a diagonal ─────────────
@fig('EDX_1MA1_2022_NOVEMBER_3H_Q26_U01')
def heptagon(sh, k):
    labels = re.search(r'(\w{7}) is a regular heptagon', sh['question_text']).group(1)
    assert len(set(labels)) == 7
    R = 2.6
    pts = [np.array([R * math.cos(math.radians(90 - 360 / 7 * i)), R * math.sin(math.radians(90 - 360 / 7 * i))]) for i in range(7)]
    g = fl.Geo(-R - 0.9, R + 0.9, -R - 0.5, R + 0.7, scale=50)
    g.poly(pts)
    g.seg(pts[1], pts[6])
    for P, s in zip(pts, labels):
        g.label(P, s, away=(0, 0), px=13)
    return [F(g.save(),
              alt=f'Regular heptagon {labels} with vertex {labels[0]} at the top and the other vertices labelled in order '
                  f'clockwise. The line {labels[6]}{labels[1]} is drawn, joining the two vertices next to {labels[0]}, to form triangle '
                  f'{labels[0]}{labels[1]}{labels[6]}.')]


text_fix('EDX_1MA1_2022_NOVEMBER_3H_Q23_U01', (r'\n*\[Grid[^\n]*\]\n*', '\n\n'))
text_fix('EDX_1MA1_2022_NOVEMBER_3H_Q23_U02',
         (r'\n*Graph A is [^\n]*\nGraph B is [^\n]*\n*', '\n\n'),
         (r'Graph A has been reflected to give graph B\.', 'On the same axes, graph A has been reflected to give graph B.'))

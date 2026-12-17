"""Batch b07: 1MA1 November 2024 3H (Q03-Q23) and June 2025 1H / 2H diagrams."""

import math

import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path

import figlib as fl
from figures import F, fig

N = 'EDX_1MA1_2024_NOVEMBER_3H_'
J1 = 'EDX_1MA1_2025_JUNE_1H_'
J2 = 'EDX_1MA1_2025_JUNE_2H_'


def u(deg):
    return np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])


def tri_sides(BC, CA, AB):
    """B at the origin, C on the x-axis, A above: returns (A, B, C)."""
    x = (AB ** 2 + BC ** 2 - CA ** 2) / (2 * BC)
    y = math.sqrt(max(AB ** 2 - x ** 2, 0))
    return np.array([x, y]), np.array([0.0, 0.0]), np.array([float(BC), 0.0])


def _pchip(xs, ys, n=400):
    """Monotone cubic through the points (no wiggles)."""
    x = np.asarray(xs, float)
    y = np.asarray(ys, float)
    h = np.diff(x)
    d = np.diff(y) / h
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    ox, oy = [], []
    for i in range(len(x) - 1):
        t = np.linspace(0, 1, 40, endpoint=False)
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        ox.extend(x[i] + t * h[i])
        oy.extend(h00 * y[i] + h10 * h[i] * m[i] + h01 * y[i + 1] + h11 * h[i] * m[i + 1])
    ox.append(x[-1])
    oy.append(y[-1])
    return np.array(ox), np.array(oy)


def tree2(l1, p1, l2, p2):
    """Two-stage tree. l1, l2: outcome labels; p1: [prob, prob] first stage; p2: [[..],[..]] second stage ('' = blank)."""
    sc = 46
    x1 = 3.0
    xs2 = x1 + 0.25 + 0.165 * max(len(t) for t in l1)
    xe = xs2 + 3.0
    g = fl.Geo(-0.2, xe + 0.2 + 0.165 * max(len(t) for t in l2) + 0.2, -2.3, 2.3, scale=sc)

    def prob(A, B, val):
        M = (A + B) / 2
        up = B[1] > A[1]
        if val == '':
            g.text((M[0], M[1] + (0.38 if up else -0.38)), '.........', size=fl.FS - 2)
        else:
            g.text((M[0] - 0.05, M[1] + (0.3 if up else -0.3)), val, size=fl.FS - 0.5)
    root = np.array([0.0, 0])
    for i, y1 in enumerate((1.2, -1.2)):
        N1 = np.array([x1, y1])
        g.seg(root, N1, lw=fl.LW_THIN)
        g.text((x1 + 0.1, y1), l1[i], ha='left')
        prob(root, N1, p1[i])
        S = np.array([xs2, y1])
        for j, dy in enumerate((0.5, -0.5)):
            E = np.array([xe, y1 + dy])
            g.seg(S, E, lw=fl.LW_THIN)
            g.text((xe + 0.1, y1 + dy), l2[j], ha='left')
            prob(S, E, p2[i][j])
    return g.save()


def coord_grid(x0, x1, y0, y1, unit_px=26, major=None, x_label='x', y_label='y'):
    p = fl.Plot(x0, x1, y0, y1, unit_px=unit_px)
    if major:
        p.grid(major, major, 1, 1)
    else:
        p.grid(1, 1, 1, 1)
    p.cross_axes(x_label=x_label, y_label=y_label)
    return p


# ───────────────────────── Nov 2024 3H Q03: angle bisector ─────────────────────────

@fig(N + 'Q03_U01')
def q03(sh, k):
    ang = {1: 72, 2: 118, 3: 44}[k]
    names = {1: 'PQR', 2: 'XYZ', 3: 'DEF'}[k]
    a, v, b = names
    g = fl.Geo(-0.6, 6.6, -0.6 if ang < 90 else -0.6, 5.0, scale=48)
    V = np.array([0.0, 0.0])
    # symmetric about the horizontal: arms at +-ang/2 from the x-axis, rotated for variety
    rot = {1: 12, 2: -8, 3: 6}[k]
    L = 5.6 if ang < 100 else 5.2
    A = L * u(rot + ang / 2)
    B = L * u(rot - ang / 2)
    g = fl.Geo(min(A[0], B[0], 0) - 0.6, max(A[0], B[0]) + 0.6, min(A[1], B[1], 0) - 0.5, max(A[1], B[1]) + 0.5, scale=46)
    g.seg(V, A)
    g.seg(V, B)
    g.label(V, v, direction=u(rot + 180), px=12)
    g.label(A, a, away=V, px=11)
    g.label(B, b, away=V, px=11)
    return [F(g.save(), alt=f'Angle {names}: two straight arms {v}{a} and {v}{b} meeting at the point {v}, drawn accurately, '
                            f'for the candidate to bisect. No construction lines are shown.')]


# ───────────────────────── Nov 2024 3H Q04: probability tree ─────────────────────────

@fig(N + 'Q04_U01')
def q04(sh, k):
    pr = {1: '0.8', 2: '0.45', 3: '0.35'}[k]
    yes, no = {1: ('scores', 'does not score'), 2: ('hits', 'does not hit'), 3: ('wins', 'does not win')}[k]
    img = tree2([yes, no], [pr, ''], [yes, no], [['', ''], ['', '']])
    return [F(img, alt=f'Probability tree diagram with two stages. First stage: branch "{yes}" has probability {pr}; '
                       f'branch "{no}" is blank. Second stage: from each first-stage branch there are two blank branches, '
                       f'"{yes}" and "{no}". All blank probabilities are to be completed.')]


# U02 (b): the question text gives all the information; the tree placeholder is dropped on purpose.
@fig(N + 'Q04_U02')
def q04b(sh, k):
    return []


# ───────────────────────── Nov 2024 3H Q08: right-angled triangle ─────────────────────────

@fig(N + 'Q08_U01')
def q08(sh, k):
    BC, ang = {1: (9.3, 37), 2: (5.8, 71), 3: (12.4, 24)}[k]
    AB = BC * math.tan(math.radians(ang))
    s = 300 / max(BC, AB * 1.3)
    s = min(s, 300 / BC)
    g = fl.Geo(-0.7, BC + 1.0, -0.8, AB + 0.8, scale=min(s, 330 / (BC + 1.7)))
    B, C, A = np.array([0.0, 0]), np.array([BC, 0.0]), np.array([0.0, AB])
    g.poly([A, B, C])
    g.right_angle(B, A, C)
    g.label(A, 'A', away=(BC / 3, AB / 3))
    g.label(B, 'B', away=(BC / 3, AB / 3))
    g.label(C, 'C', away=(BC / 3, AB / 3))
    g.side(B, C, f'{BC} cm', away=A)
    g.angle(C, B, A, f'{ang}°', r_px=34 if ang < 40 else 28, label_px=None)
    return [F(g.save(), alt=f'Right-angled triangle ABC with the right angle at B. BC = {BC} cm and angle ACB = {ang}°. '
                            f'AB is the vertical side, BC the horizontal base.', na=True)]


# ───────────────────────── Nov 2024 3H Q11: sector with reflex angle ─────────────────────────

@fig(N + 'Q11_U01')
def q11(sh, k):
    r, ang = {1: (5.2, 290), 2: (3.8, 250), 3: (5.7, 262)}[k]
    gap = 360 - ang
    t1, t2 = gap / 2, 360 - gap / 2   # sector occupies the angles t1..t2 (anticlockwise)
    R = 3.0
    g = fl.Geo(-R - 0.6, R + 0.9, -R - 0.5, R + 0.5, scale=46)
    O = np.array([0.0, 0])
    A, B = R * u(t1), R * u(t2)
    g.arc(O, R, t1, t2)
    g.seg(O, A)
    g.seg(O, B)
    g.dot(O, size=2.6)
    # reflex angle marker (inside the sector, on the far side)
    g.arc(O, 0.55, t1, t2, lw=fl.LW_THIN)
    g.label(O, 'O', direction=u(0), px=16)
    g.label(A, 'A', away=O, px=11)
    g.label(B, 'B', away=O, px=11)
    # radius label on OA
    M = A / 2
    n = np.array([-math.sin(math.radians(t1)), math.cos(math.radians(t1))])
    g.text(M + n * g.d(26), f'{r} m', ha='center', va='center')
    return [F(g.save(), alt=f'Sector OAB of a circle with centre O and radius {r} m. The sector is the large part of the circle '
                            f'(more than half), with a small wedge missing between OA and OB. The reflex angle AOB, inside the sector, '
                            f'is marked with an arc but no value.', na=True)]


# ───────────────────────── Nov 2024 3H Q13: trapezium BCDE ─────────────────────────

@fig(N + 'Q13_U01')
def q13(sh, k):
    BE, CD, AC = {1: (4.5, 7.5, 12.5), 2: (2.8, 4.9, 10.5), 3: (5.4, 7.2, 9.6)}[k]
    AB = AC * BE / CD
    sc = 330 / AC
    g = fl.Geo(-0.6, AC + 1.2, -1.0, CD + 0.9, scale=min(sc, 300 / CD * 1.0, 40))
    A, Bp, C = np.array([0.0, 0]), np.array([AB, 0.0]), np.array([AC, 0.0])
    D, E = np.array([AC, CD]), np.array([AB, BE])
    g.seg(A, C)
    g.seg(C, D)
    g.seg(A, D)
    g.seg(Bp, E)
    g.right_angle(Bp, A, E)
    g.right_angle(C, A, D)
    cen = np.array([AC * 0.6, CD * 0.4])
    g.label(A, 'A', direction=u(200), px=11)
    g.label(Bp, 'B', direction='s', px=10)
    g.label(C, 'C', direction=u(-45), px=11)
    g.label(D, 'D', direction=u(45), px=11)
    g.label(E, 'E', direction=u(110), px=11)
    g.side(Bp, E, f'{BE} cm', away=C, px=9)
    g.side(C, D, f'{CD} cm', away=A, px=9)
    g.side(A, C, f'{AC} cm', away=D, px=30)
    return [F(g.save(), alt=f'Triangle ACD with a right angle at C. B is on AC and E is on AD, with BE parallel to CD and a right angle '
                            f'at B. ABC and AED are straight lines. BE = {BE} cm, CD = {CD} cm, AC = {AC} cm.', na=True)]


# ───────────────────────── Nov 2024 3H Q16: rectangle OBCD ─────────────────────────

@fig(N + 'Q16_U01')
def q16(sh, k):
    B, E = {1: ((1, -3), (7, -6)), 2: ((3, -2), (7, -2.5)), 3: ((2, -3), (9.5, -4.5))}[k]
    B, E = np.array(B, float), np.array(E, float)
    perp = np.array([-B[1], B[0]])      # direction of OD, up-right
    perp = perp if perp[1] > 0 else -perp
    # D = t*perp, E = D + s*B
    M = np.array([[perp[0], B[0]], [perp[1], B[1]]])
    t, s = np.linalg.solve(M, E)
    D = t * perp
    C = D + B
    xs = [0, B[0], C[0], D[0], E[0]]
    ys = [0, B[1], C[1], D[1], E[1]]
    x0, x1 = -1.2, max(xs) + 1.6
    y0, y1 = min(ys) - 1.2, max(ys) + 1.4
    u_px = min(300 / (x1 - x0), 280 / (y1 - y0), 44)
    p = fl.Plot(x0, x1, y0, y1, unit_px=u_px)
    p.sketch_axes(origin=False)
    p.poly([(0, 0), tuple(B), tuple(C), tuple(D)])
    p.line(tuple(C), tuple(E))
    px, py = p.px_x, p.px_y
    p.text((-px(8), py(8)), 'O', ha='right', va='bottom')
    p.text((B[0] + px(4), B[1] - py(8)), 'B', ha='left', va='top')
    p.text((C[0] + px(9), C[1]), 'C', ha='left', va='center') if k == 1 else p.text((C[0], C[1] - py(8)), 'C', ha='center', va='top')
    p.text((D[0], D[1] + py(8)), 'D', ha='center', va='bottom')
    p.text((E[0] + px(8), E[1]), 'E', ha='left', va='center')
    # right angle at O? mark at B and D... keep clean
    return [F(p.save(), alt=f'Rectangle OBCD drawn on x and y axes, with O at the origin, B below the x-axis at ({fl._fmt(B[0])}, {fl._fmt(B[1])}) '
                            f'and D above the x-axis. The line DC is extended beyond C to the point E ({fl._fmt(E[0])}, {fl._fmt(E[1])}). '
                            f'DCE is a straight line. The axes have no scale marked.')]


# ───────────────────────── Nov 2024 3H Q17: triangle with three sides ─────────────────────────

@fig(N + 'Q17_U01')
def q17(sh, k):
    AB, AC, BC = {1: (13.1, 8.6, 17.9), 2: (15.2, 11.4, 20.6), 3: (6.4, 9.1, 11.7)}[k]
    A, B, C = tri_sides(BC, AC, AB)
    sc = min(330 / BC, 220 / A[1], 30)
    g = fl.Geo(-0.8, BC + 0.8, -1.0, A[1] + 0.8, scale=sc)
    g.poly([A, B, C])
    cen = (A + B + C) / 3
    g.label(A, 'A', away=cen)
    g.label(B, 'B', away=cen)
    g.label(C, 'C', away=cen)
    g.side(A, B, f'{AB} cm', away=cen)
    g.side(A, C, f'{AC} cm', away=cen)
    g.side(B, C, f'{BC} cm', away=cen)
    return [F(g.save(), alt=f'Triangle ABC with AB = {AB} cm, AC = {AC} cm and BC = {BC} cm. BC is the base.', na=True)]


# ───────────────────────── Nov 2024 3H Q19: cone ─────────────────────────

@fig(N + 'Q19_U01')
def q19(sh, k):
    ratio = {1: 5 / 12, 2: 4 / 3, 3: 8 / 15}[k]
    r, h = 1.0, 1.0 / ratio
    # keep a sensible picture: scale so the cone fits 170 x 200 px
    s = min(190 / h, 210 / (2 * r) * 0.9)
    r, h = r * 1.0, h
    g = fl.Geo(-r - 0.3, r + 1.3, -r * 0.32 - 0.5, h + 0.45, scale=min(185 / h, 150 / r))
    info = fl.draw_cone(g, r, h)
    O = np.array([0.0, 0])
    apex = info['apex']
    g.seg(O, apex, dashed=True, lw=fl.LW_THIN)
    g.seg(O, (r, 0), dashed=True, lw=fl.LW_THIN)
    g.right_angle(O, (r, 0), apex, px=8)
    g.text((r / 2, g.d(9)), 'r', va='bottom')
    g.text((-g.d(8), h * 0.62), 'h', ha='right')
    g.text((r / 2 + g.d(12), h / 2 + g.d(4)) if False else ((r + 0) / 2 + g.d(14), h / 2 + g.d(10)), 'l', ha='left')
    return [F(g.save(), alt='A cone standing on its circular base, with apex at the top. The vertical height h (dashed) goes from the centre of the '
                            'base to the apex, the radius r (dashed) lies along the base, and the slant height l is along the sloping side. '
                            'A right angle is marked between the height and the radius.', na=True)]


# ───────────────────────── Nov 2024 3H Q21: reflect graph in x-axis ─────────────────────────

@fig(N + 'Q21_U01')
def q21a(sh, k):
    segs = {1: [(-4, -2), (-2, 3), (1, 3), (4, -1)], 2: [(-3, 1), (-1, -3), (2, 0), (4, 0)],
            3: [(-4, 0), (-1, 2), (0, -1), (3, 3)]}[k]
    p = coord_grid(-5, 5, -5, 5, unit_px=28)
    p.curve([a for a, b in segs], [b for a, b in segs], lw=fl.LW * 1.1)
    pts = ', '.join(f'({a}, {b})'.replace('-', '−') for a, b in segs)
    return [F(p.save(), alt=f'Coordinate grid with x and y from −5 to 5 and the graph of y = f(x): straight line segments joining the points {pts}.')]


# ───────────────────────── Nov 2024 3H Q21 U02: sketch of sin/cos with P ─────────────────────────

@fig(N + 'Q21_U02')
def q21b(sh, k):
    fn, kind, _ = {1: ('sin', 'maximum', 90), 2: ('cos', 'minimum', 180), 3: ('sin', 'minimum', 270)}[k]
    f = math.sin if fn == 'sin' else math.cos
    xp = {1: 90, 2: 180, 3: 270}[k]
    yp = f(math.radians(xp))
    p = fl.Plot(-45, 400, -1.55, 1.6, width_px=440, height_px=190)
    p.cross_axes(x_step=90, y_step=1, x_label='x', y_label='y')
    xs = np.linspace(0, 360, 361)
    p.curve(xs, [f(math.radians(x)) for x in xs])
    p.dot((xp, yp), size=4.5)
    if yp > 0:
        p.text((xp, yp + p.px_y(10)), 'P', va='bottom')
    else:
        p.text((xp, yp - p.px_y(10)), 'P', va='top')
    return [F(p.save(), alt=f'Sketch of y = {fn} x° for x from 0 to 360, with x marked at 90, 180, 270 and 360 and y marked at 1 and −1. '
                            f'The point P, a turning point ({kind}), is marked on the curve and labelled P.')]


# ───────────────────────── Nov 2024 3H Q22: velocity-time graph (curve only) ─────────────────────────

@fig(N + 'Q22_U01')
def q22(sh, k):
    pts, xmax, xmaj, xmin_, ymax, ymaj, ymin_, thing = {
        1: ([(0, 0), (5, 30), (10, 48), (15, 60), (20, 70), (25, 78), (30, 84)], 30, 5, 1, 90, 10, 2, 'train'),
        2: ([(0, 0), (10, 4), (20, 6), (30, 7.5), (40, 9), (50, 9.6), (60, 10)], 60, 10, 2, 12, 2, 0.5, 'cyclist'),
        3: ([(0, 0), (2, 8), (4, 14), (6, 18), (8, 22), (10, 24), (12, 26)], 12, 2, 0.5, 30, 5, 1, 'car'),
    }[k]
    p = fl.Plot(0, xmax, 0, ymax, width_px=440, height_px=310)
    p.grid(xmaj, ymaj, xmin_, ymin_)
    p.box_axes('Time (s)', 'Velocity (m/s)', x_ticks=fl._steps(0, xmax, xmaj), y_ticks=fl._steps(0, ymax, ymaj))
    px_, py_ = _pchip([a for a, b in pts], [b for a, b in pts])
    p.curve(px_, py_)
    ptxt = ', '.join(f'({fl._fmt(a)}, {fl._fmt(b)})' for a, b in pts)
    return [F(p.save(), alt=f'Velocity-time graph for a {thing}: time in seconds on the horizontal axis from 0 to {xmax}, velocity in m/s on the '
                            f'vertical axis from 0 to {ymax}, on a grid. A smooth increasing curve passes through {ptxt}.')]


# ───────────────────────── Nov 2024 3H Q23: blank axes for a sketch ─────────────────────────

@fig(N + 'Q23_U01')
def q23(sh, k):
    p = fl.Plot(-1.2, 4.6, -1.2, 3.2, width_px=300, height_px=230)
    p.sketch_axes()
    return [F(p.save(), alt='Blank pair of axes, x horizontal and y vertical, meeting at the origin O, for a sketch graph.',
              after='You must show all your working.')]


# ───────────────────────── June 2025 1H Q03 U02: blank grid for a curve ─────────────────────────

@fig(J1 + 'Q03_U02')
def j1q03(sh, k):
    x0, x1, y0, y1 = {1: (-2, 3, -4, 4), 2: (-4, 1, -3, 5), 3: (-1, 4, -2, 6)}[k]
    p = fl.Plot(x0, x1, y0, y1, unit_px=56)
    p.grid(1, 1, 0.2, 0.2)
    p.cross_axes(x_label='x', y_label='y')
    return [F(p.save(), alt=f'Blank graph paper for plotting a curve, with x from {x0} to {x1} and y from {y0} to {y1}; '
                            f'each unit is divided into five small squares (0.2).'.replace('-', '−'),
              after='On the grid, draw the graph')]


# ───────────────────────── June 2025 1H Q06: shapes meeting at C ─────────────────────────

@fig(J1 + 'Q06_U01')
def j1q06(sh, k):
    a1, a2 = {1: (60, 108), 2: (60, 60), 3: (90, 45)}[k]
    alpha = a1 + a2
    ext = 180 - alpha
    cb, cd = -90 - alpha / 2, -90 + alpha / 2
    cx = cb + a1
    s = 1.0
    C = np.zeros(2)
    B = s * u(cb)
    D = s * u(cd)
    X = s * u(cx)
    shapes = {}
    labels = {}
    if k == 1:
        shapes['tri'] = [C, B, X]
        # pentagon C, D, Y, Z, X traversed clockwise (right turns of 72)
        Y = D + s * u(-6 - 72)
        Z = Y + s * u(-6 - 144)
        shapes['pent'] = [C, D, Y, Z, X]
        extra = {'Y': Y, 'Z': Z}
    elif k == 2:
        shapes['tri'] = [C, B, X]
        shapes['tri2'] = [C, D, X]
        extra = {}
    else:
        W = B + (X - C)
        shapes['sq'] = [C, B, W, X]
        D = math.sqrt(2) * u(cd)
        shapes['tri2'] = [C, D, X]
        extra = {'W': W}
    L = s
    LD = np.linalg.norm(D)
    dirBC = cb + 180
    A = B - L * u(dirBC + ext)
    E = D + LD * u(cd - ext)
    pts = [A, B, C, D, E] + list(extra.values()) + [X]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    g = fl.Geo(min(xs) - 0.4, max(xs) + 0.4, min(ys) - 0.45, max(ys) + 0.45, scale=min(340 / (max(xs) - min(xs) + 0.8), 120))
    for sp in shapes.values():
        g.poly(sp)
    g.path([A, B, C, D, E], lw=fl.LW)
    cen = np.array([0, -3.0])
    for name, P in (('A', A), ('B', B), ('C', C), ('D', D), ('E', E)):
        g.label(P, name, away=cen if name == 'C' else cen, px=11)
    g.label(X, 'X', away=(X[0], X[1] + 1.0), px=11) if k != 2 else g.label(X, 'X', direction='s', px=11)
    if k == 1:
        Yp, Zp = extra['Y'], extra['Z']
        pc = (C + D + Yp + Zp + X) / 5
        g.label(Yp, 'Y', away=pc, px=11)
        g.label(Zp, 'Z', away=pc, px=11)
    if k == 3:
        g.label(extra['W'], 'W', away=(B + extra['W'] + C + X) / 4, px=11)
        g.right_angle(X, C, D, px=9)
    desc = {1: 'BCX is an equilateral triangle and CDYZX is a regular pentagon sharing the side CX',
            2: 'BCX and CDX are equilateral triangles sharing the side CX',
            3: 'BCXW is a square and CDX is a right-angled isosceles triangle with the right angle at X, sharing the side CX'}[k]
    return [F(g.save(), alt=f'Part of a regular polygon with sides AB, BC, CD and DE. At vertex C the interior angle BCD is filled by two shapes: {desc}. '
                            f'No angles or lengths are marked.', na=True)]


# ───────────────────────── June 2025 1H Q08: similar right-angled triangles ─────────────────────────

@fig(J1 + 'Q08_U01', J1 + 'Q08_U02')
def j1q08(sh, k):
    names, (H, W, hh, ww, short, base, full) = {
        1: ('PRQST', (20, 16, 5, 12, 0, 0, 0)), 2: ('KMLNJ', (30, 25, 12, 15, 0, 0, 0)), 3: ('FHGUV', (25, 35, 15, 14, 0, 0, 0))}[k]
    P, R, Q, S, T = names
    ST_, RQ_, PR_ = {1: (12, 16, 20), 2: (15, 25, 30), 3: (14, 35, 25)}[k]
    sc = min(300 / H, 300 / W) if k != 3 else min(260 / H, 340 / W)
    g = fl.Geo(-1.3 * 14 / sc * 1.0 - 0.6, W + 0.8, -0.9, H + 0.9, scale=sc)
    # S, T are drawn at a fixed height (not to scale) so the picture does not reveal the length asked for
    hh = 0.35 * H
    ww = W * (H - hh) / H
    Pp, Rp, Qp, Sp, Tp = np.array([0, H]), np.array([0.0, 0]), np.array([W, 0.0]), np.array([0.0, hh]), np.array([ww, hh])
    g.poly([Pp, Rp, Qp])
    g.seg(Sp, Tp)
    g.right_angle(Rp, Pp, Qp)
    g.parallel(Sp, Tp, 1, at=0.5)
    g.parallel(Rp, Qp, 1, at=0.5)
    cen = np.array([W / 3, H / 3])
    g.label(Pp, P, direction='n', px=11)
    g.label(Rp, R, direction='sw', px=11)
    g.label(Qp, Q, direction='se', px=11)
    g.label(Sp, S, direction='w', px=11)
    g.label(Tp, T, direction=u(20), px=11)
    g.side(Sp, Tp, f'{ST_} cm', away=Pp, px=10)
    g.side(Rp, Qp, f'{RQ_} cm', away=Pp, px=10)
    g.text((-g.d(26), H * 0.68), f'{PR_} cm', ha='right')
    return [F(g.save(), alt=f'Right-angled triangle {P}{R}{Q} with the right angle at {R}; {R} is at the bottom left, {P} directly above it and {Q} to the right. '
                            f'{S} is on {P}{R} and {T} is on {P}{Q}, with {S}{T} parallel to {R}{Q} (marked with arrows). '
                            f'{S}{T} = {ST_} cm, {R}{Q} = {RQ_} cm and {P}{R} = {PR_} cm.', na=True)]


# ───────────────────────── June 2025 1H Q09: transformations ─────────────────────────

@fig(J1 + 'Q09_U01')
def j1q09a(sh, k):
    A, B = {1: ([(2, 1), (5, 1), (6, 4), (3, 3)], [(3, -2), (3, -5), (6, -6), (5, -3)]),
            2: ([(1, 2), (4, 2), (4, 5)], [(-1, 2), (-4, 2), (-4, -1)]),
            3: ([(3, -5), (6, -5), (6, -3), (4, -2)], [(7, 3), (7, 6), (5, 6), (4, 4)])}[k]
    p = coord_grid(-7, 7, -7, 7, unit_px=26)
    for pts, name in ((A, 'A'), (B, 'B')):
        p.poly(pts, lw=fl.LW * 1.1)
        cx, cy = np.mean([a for a, b in pts]), np.mean([b for a, b in pts])
        p.text((cx, cy), name, size=fl.FS)
    fmt = lambda pts: ', '.join(f'({a}, {b})'.replace('-', '−') for a, b in pts)
    return [F(p.save(), alt=f'Coordinate grid with x and y from −7 to 7. Shape A has vertices {fmt(A)}. Shape B has vertices {fmt(B)}.')]


@fig(J1 + 'Q09_U02')
def j1q09b(sh, k):
    T = {1: [(5, 4), (5, 8), (9, 4)], 2: [(4, 5), (4, 8), (7, 5)], 3: [(-6, -3), (-2, -3), (-6, 3)]}[k]
    p = coord_grid(-6, 10, -6, 9, unit_px=24)
    p.poly(T, lw=fl.LW * 1.1)
    fmt = lambda pts: ', '.join(f'({a}, {b})'.replace('-', '−') for a, b in pts)
    return [F(p.save(), alt=f'Coordinate grid with x from −6 to 10 and y from −6 to 9. A triangle has vertices {fmt(T)}.')]


# ───────────────────────── June 2025 1H Q12: velocity-time curve ─────────────────────────

@fig(J1 + 'Q12_U01', J1 + 'Q12_U03')
def j1q12(sh, k):
    a, b, xmax = {1: (12, 0.5, 6), 2: (9, 1 / 3, 9), 3: (15, 1.0, 6)}[k]
    v = lambda t: a * t - b * t * t
    p = fl.Plot(0, xmax, 0, 60, width_px=min(60 * xmax + 60, 480) if xmax == 9 else 420, height_px=340)
    p.grid(1, 10, 0.2, 2)
    p.box_axes('Time (t seconds)', '', x_ticks=range(0, xmax + 1), y_ticks=range(0, 61, 10))
    p.text((-p.px_x(34), 30), r'Velocity ($v$ m/s)', raw=True, rotation=90)
    p.fn(v, 0, xmax)
    return [F(p.save(), alt=f'Velocity-time graph on a grid: time t seconds from 0 to {xmax} on the horizontal axis, velocity v m/s from 0 to 60 on the '
                            f'vertical axis. A smooth curve starts at the origin and rises with decreasing gradient, reaching v = {v(xmax):g} at t = {xmax}. '
                            f'It passes through (1, {v(1):g}), (2, {v(2):g}) and (3, {v(3):g}).')]


# ───────────────────────── June 2025 1H Q15: histogram ─────────────────────────

@fig(J1 + 'Q15_U01')
def j1q15(sh, k):
    bars, xlab, xr, xt, ymax = {
        1: ([(0, 10, 4), (10, 25, 6), (25, 40, 8), (40, 55, 10)], 'Length (cm)', (0, 60), 10, 12),
        2: ([(20, 30, 6), (30, 40, 14), (40, 60, 8), (60, 80, 2)], 'Time (minutes)', (20, 80), 10, 16),
        3: ([(60, 80, 3), (80, 90, 12), (90, 110, 9), (110, 130, 2)], 'Mass (grams)', (60, 130), 10, 14),
    }[k]
    p = fl.Plot(xr[0], xr[1], 0, ymax, width_px=450, height_px=310)
    p.grid(xt, 2, xt / 2, 1)
    p.box_axes(xlab, 'Frequency density', x_ticks=fl._steps(xr[0], xr[1], xt), y_ticks=fl._steps(0, ymax, 2))
    for lo, hi, d in bars:
        p.poly([(lo, 0), (lo, d), (hi, d), (hi, 0)], fill='white')
    desc = '; '.join(f'{lo} to {hi}: frequency density {d}' for lo, hi, d in bars)
    return [F(p.save(), alt=f'Histogram. Horizontal axis {xlab}, vertical axis Frequency density from 0 to {ymax}. Bars: {desc}.')]


# ───────────────────────── June 2025 2H Q03: garden plan ─────────────────────────

@fig(J2 + 'Q03_U01')
def j2q03(sh, k):
    b, h, d = {1: (18, 12, 6), 2: (20, 15, 8), 3: (14, 16, 6)}[k]
    sc = min(340 / b, 230 / h)
    g = fl.Geo(-0.6, b + 0.6, -1.4, h + 0.9, scale=sc)
    A = np.array([b / 2, h])
    Bp, C = np.array([0.0, 0]), np.array([float(b), 0])
    g.poly([A, Bp, C], fill='#d4d4d4')
    # circle: tangent-free, centre at one third of the height
    cc = np.array([b / 2, h / 3])
    g.circle(cc, d / 2, fill='white', zorder=4)
    g.seg(A, (b / 2, 0), dashed=True, lw=fl.LW_THIN, zorder=3) if False else None
    g.seg((b / 2, h), (b / 2, d / 2 + h / 3 + 0.0), dashed=True, lw=fl.LW_THIN)
    g.seg((b / 2, h / 3 - d / 2), (b / 2, 0), dashed=True, lw=fl.LW_THIN)
    g.right_angle((b / 2, 0), Bp, A, px=8)
    g.ax.plot([cc[0] - d / 2, cc[0] + d / 2], [cc[1], cc[1]], color=fl.INK, lw=fl.LW_THIN, zorder=6)
    g.ax.text(cc[0], cc[1] + g.d(11), fl.tex(f'{d} m'), ha='center', va='center', fontsize=fl.FS, zorder=7)
    g.side(Bp, C, f'{b} m', away=A, px=10)
    ymid = (h + h / 3 + d / 2) / 2
    g.ax.text(b / 2, ymid, fl.tex(f'{h} m'), ha='center', va='center', rotation=90, fontsize=fl.FS, zorder=7,
              bbox=dict(facecolor='#d4d4d4', edgecolor='none', pad=1.5))
    return [F(g.save(), alt=f'Plan of a garden: an isosceles triangle with base {b} m and perpendicular height {h} m (shown by a dashed line with a right angle at the base). '
                            f'The triangle is shaded grey. Inside it is an unshaded circle of diameter {d} m.', na=True)]


# ───────────────────────── June 2025 2H Q04: locus grid ─────────────────────────

@fig(J2 + 'Q04_U01')
def j2q04(sh, k):
    n, r, inside = {1: (9, 3, True), 2: (7, 2, False), 3: (11, 4, True)}[k]
    p = fl.Plot(0, n, 0, n, unit_px=30)
    p.grid(1, 1, 1, 1)
    c = n / 2
    th = np.linspace(0, 2 * math.pi, 200)
    circ = np.column_stack([c + r * np.cos(th), c + r * np.sin(th)])
    box = np.array([[0, 0], [n, 0], [n, n], [0, n]], float)
    if inside:
        verts, codes = circ, [Path.MOVETO] + [Path.LINETO] * (len(circ) - 2) + [Path.CLOSEPOLY]
    else:
        verts = np.vstack([box, box[:1], circ, circ[:1]])
        codes = [Path.MOVETO] + [Path.LINETO] * 3 + [Path.CLOSEPOLY] + [Path.MOVETO] + [Path.LINETO] * (len(circ) - 1) + [Path.CLOSEPOLY]
    p.ax.add_patch(PathPatch(Path(verts, codes), facecolor='black', alpha=0.2, edgecolor='none', zorder=1))
    p.ax.plot(circ[:, 0], circ[:, 1], color=fl.INK, lw=fl.LW, zorder=4)
    p.ax.plot([0, n, n, 0, 0], [0, 0, n, n, 0], color=fl.INK, lw=fl.LW_THIN, zorder=4)
    p.dot((c, c), size=3.6)
    p.text((c + p.px_x(7), c + p.px_y(8)), 'C', ha='left', va='bottom')
    where = 'inside' if inside else 'outside'
    return [F(p.save(), alt=f'A centimetre grid, {n} cm by {n} cm. The point C is marked at the centre of the grid. A circle of radius {r} cm centred on C is drawn, '
                            f'and the region {where} the circle is shaded grey.')]


# ───────────────────────── June 2025 2H Q07: right-angled triangle, angle x ─────────────────────────

@fig(J2 + 'Q07_U01')
def j2q07(sh, k):
    ABt, BCt = {1: (9, 5), 2: (3, 8), 3: (11, 6)}[k]
    AB, BC = (8.0, 5.0) if ABt > BCt else (4.5, 7.0)   # fixed, not-to-scale layout; the labels carry the real lengths
    sc = min(300 / AB, 250 / BC, 40)
    g = fl.Geo(-0.7, AB + 0.8, -0.9, BC + 0.9, scale=sc)
    A, Bp, C = np.array([0.0, BC]), np.array([float(AB), BC]), np.array([float(AB), 0.0])
    g.poly([A, Bp, C])
    g.right_angle(Bp, A, C)
    cen = (A + Bp + C) / 3
    g.label(A, 'A', away=cen)
    g.label(Bp, 'B', away=cen)
    g.label(C, 'C', away=cen)
    g.side(A, Bp, f'{ABt} cm', away=C)
    g.side(Bp, C, f'{BCt} cm', away=A)
    g.angle(C, A, Bp, 'x°', r_px=34, label_px=50)
    AB, BC = ABt, BCt
    return [F(g.save(), alt=f'Right-angled triangle ABC with the right angle at B. A is at the top left, B at the top right and C directly below B. '
                            f'AB = {AB} cm and BC = {BC} cm. The angle at C, angle BCA, is marked x°.', na=True)]


# ───────────────────────── June 2025 2H Q11: partly completed tree ─────────────────────────

@fig(J2 + 'Q11_U01')
def j2q11(sh, k):
    p1, p2 = {1: ('0.7', '0.65'), 2: ('0.9', '0.55'), 3: ('0.6', '0.95')}[k]
    kids = lambda first: [('Pass', first, None), ('Fail', '', None)]
    img = fl.tree([('Pass', p1, kids(p2)), ('Fail', '', kids(''))], width_px=420)
    return [F(img, alt=f'Probability tree diagram with two stages. First stage: Pass with probability {p1}; Fail is blank. '
                       f'Second stage after Pass: Pass with probability {p2}; Fail is blank. Second stage after Fail: Pass and Fail are both blank. '
                       f'The blank probabilities are to be completed.')]


# ───────────────────────── June 2025 2H Q12: blank axis for box plot ─────────────────────────

@fig(J2 + 'Q12_U01')
def j2q12(sh, k):
    lo, hi, lab = {1: (10, 80, 'Time (minutes)'), 2: (0, 70, 'Height (cm)'), 3: (0, 100, 'Mark')}[k]
    img = fl.box_plot(lo, hi, 10, lab, boxes=(), minor=1)
    return [F(img, alt=f'A blank horizontal scale for drawing a box plot, labelled {lab}, from {lo} to {hi} in tens, with a small tick for every 1.')]


# ───────────────────────── June 2025 2H Q15: blank grid for inequalities ─────────────────────────

@fig(J2 + 'Q15_U01')
def j2q15(sh, k):
    p = fl.Plot(-6, 6, -6, 6, unit_px=28)
    p.grid(2, 2, 1, 1)
    p.cross_axes(x_label='x', y_label='y')
    return [F(p.save(), alt='Blank coordinate grid with x and y both from −6 to 6, for drawing lines and shading a region.')]


# ───────────────────────── June 2025 2H Q16: two similar jars ─────────────────────────

def _jar(g, x, H, w_ratio=0.62):
    """Jar silhouette with its base centre at (x, 0) and height H."""
    hw = H * w_ratio / 2
    nw = hw * 0.6
    lw_ = hw * 0.7
    pts = [(x - hw, 0), (x + hw, 0), (x + hw, 0.70 * H), (x + nw, 0.80 * H), (x + nw, 0.89 * H), (x + lw_, 0.89 * H),
           (x + lw_, H), (x - lw_, H), (x - lw_, 0.89 * H), (x - nw, 0.89 * H), (x - nw, 0.80 * H), (x - hw, 0.70 * H)]
    g.poly(pts)
    g.seg((x - nw, 0.89 * H), (x + nw, 0.89 * H), lw=fl.LW_THIN)
    return hw


@fig(J2 + 'Q16_U01')
def j2q16(sh, k):
    vs, vl, hl = {1: (40, 1000, 15), 2: (54, 864, 14), 3: (30, 1200, 18)}[k]
    hs = hl * 0.36   # fixed ratio (not to scale), so the drawing does not reveal h
    xl, xs = 0.0, 0.0
    big = 9.0
    scale_ = big / hl
    Hl, Hs = hl * scale_, hs * scale_
    sc = 22
    g = fl.Geo(-6.6, 6.6, -2.0, Hl + 0.6, scale=sc)
    xl, xs = 3.2, -3.0
    hwl = _jar(g, xl, Hl)
    hws = _jar(g, xs, Hs)
    # height dimension lines on the left of each jar
    def dim(x, H, label, vlabel, xc):
        g.arrow((x, 0), (x, H), both=True, head=7, lw=fl.LW_THIN)
        g.text((x - g.d(5), H / 2), label, ha='right')
        g.text((xc, -g.d(16)), vlabel, va='top')
    dim(xl - hwl - 0.6, Hl, f'{hl} cm', f'{vl} cm³', xl)
    dim(xs - hws - 0.6, Hs, 'h cm', f'{vs} cm³', xs)
    return [F(g.save(), alt=f'Two mathematically similar jars side by side. The smaller jar has volume {vs} cm³ and height h cm. '
                            f'The larger jar has volume {vl} cm³ and height {hl} cm.', na=True)]

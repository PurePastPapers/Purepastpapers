"""Batch b06: 1MA1 June 2024 3H Q18/Q21, November 2024 1H, 2H and 3H Q1 diagrams."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

U = 'EDX_1MA1_2024_'


# ───────────────────────────── helpers ─────────────────────────────

def _f(s):
    """'−2.5' -> -2.5"""
    return float(str(s).replace('−', '-').replace('–', '-').strip())


def _fmt(v):
    return fl._fmt(round(v, 6))


def _placeholder(text):
    m = re.search(r'^\[(.*)\]$', text, re.M)
    return m.group(1) if m else ''


def _pchip(xs, ys, n=400):
    """Monotone cubic (Fritsch-Carlson) through the points: no overshoot, for cumulative frequency curves."""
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
    out_x, out_y = [], []
    for i in range(len(x) - 1):
        t = np.linspace(0, 1, max(8, n // (len(x) - 1)), endpoint=False)
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        out_x.extend(x[i] + t * h[i])
        out_y.extend(h00 * y[i] + h10 * h[i] * m[i] + h01 * y[i + 1] + h11 * h[i] * m[i + 1])
    out_x.append(x[-1])
    out_y.append(y[-1])
    return np.array(out_x), np.array(out_y)


def _rot(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {k: np.array([c * p[0] - s * p[1], s * p[0] + c * p[1]]) for k, p in pts.items()}


def _fit_geo(pts, width_px=None, height_px=None, pad=0.0, margin_px=34):
    """Geo canvas around a dict/list of points, scaled to the given width (or height) in CSS px."""
    P = np.array(list(pts.values()) if isinstance(pts, dict) else pts, float)
    x0, y0 = P.min(axis=0)
    x1, y1 = P.max(axis=0)
    w, h = x1 - x0, y1 - y0
    scale = (width_px / w) if width_px else (height_px / h)
    m = margin_px / scale + pad
    return fl.Geo(x0 - m, x1 + m, y0 - m, y1 + m, scale=scale)


class Proj3:
    """Orthographic view: azimuth about the vertical (y) axis, then elevation (looking down)."""

    def __init__(self, az=25, el=20):
        self.ca, self.sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        self.ce, self.se = math.cos(math.radians(el)), math.sin(math.radians(el))

    def rot(self, p):
        x, y, z = p
        return np.array([x * self.ca + z * self.sa, y, -x * self.sa + z * self.ca])

    def __call__(self, p):
        x, y, z = self.rot(p)
        return np.array([x, y * self.ce + z * self.se])

    def facing(self, normal):
        """True if a face with this outward normal (world coords) faces the viewer (in front, above)."""
        n = self.rot(normal)
        return n[1] * self.se - n[2] * self.ce > 1e-9


# ───────────────────────────── June 2024 3H ─────────────────────────────

@fig(U + 'JUNE_3H_Q18_U01')
def quad_two_triangles(sh, k):
    t = sh['question_text']
    ab = _f(re.search(r'AB = ([\d.]+) cm', t).group(1))
    bac = _f(re.search(r'angle BAC = ([\d.]+)°', t).group(1))
    acd = _f(re.search(r'angle ACD = ([\d.]+)°', t).group(1))
    adc = _f(re.search(r'angle ADC = ([\d.]+)°', t).group(1))
    area = _f(re.search(r'area of triangle ABC is ([\d.]+) cm²', t).group(1))
    ac = 2 * area / (ab * math.sin(math.radians(bac)))
    cad = 180 - acd - adc
    ad = ac * math.sin(math.radians(acd)) / math.sin(math.radians(adc))
    P = {'A': np.array([0.0, 0.0]), 'C': np.array([ac, 0.0]),
         'B': ab * np.array([math.cos(math.radians(-bac)), math.sin(math.radians(-bac))]),
         'D': ad * np.array([math.cos(math.radians(cad)), math.sin(math.radians(cad))])}
    # turn the quadrilateral so that it sits wider than tall, B and D left and right of AC's line
    best = min(range(-90, 91, 5), key=lambda r: abs(_aspect(_rot(P, r)) - 1.25) + (0 if _rot(P, r)['A'][0] < _rot(P, r)['C'][0] else 9))
    P = _rot(P, best)
    g = _fit_geo(P, width_px=330)
    A, B, C, D = P['A'], P['B'], P['C'], P['D']
    g.poly([A, B, C, D])
    g.seg(A, C)
    cen = (A + B + C + D) / 4
    for name, p in P.items():
        g.label(p, name, away=cen, px=12)
    g.side(A, B, f'{_fmt(ab)} cm', away=C)
    g.angle(A, B, C, f'{_fmt(bac)}°', r_px=26)
    g.angle(C, A, D, f'{_fmt(acd)}°', r_px=22)
    g.angle(D, A, C, f'{_fmt(adc)}°', r_px=20)
    alt = (f'Quadrilateral ABCD with diagonal AC. Triangle ABC is on one side of AC and triangle ACD on the other. '
           f'AB = {_fmt(ab)} cm, angle BAC = {_fmt(bac)}°, angle ACD = {_fmt(acd)}°, angle ADC = {_fmt(adc)}°.')
    return [F(g.save(), alt=alt, na=True)]


def _aspect(P):
    Q = np.array(list(P.values()))
    w, h = np.ptp(Q[:, 0]), np.ptp(Q[:, 1])
    return w / h


def _regular(n, R, start_deg, centre=(0, 0)):
    return [np.array([centre[0] + R * math.cos(math.radians(start_deg + 360 * i / n)),
                      centre[1] + R * math.sin(math.radians(start_deg + 360 * i / n))]) for i in range(n)]


@fig(U + 'JUNE_3H_Q21_U01')
def circle_polygons(sh, k):
    t = sh['question_text']
    names = {'square': 4, 'squares': 4, 'equilateral triangle': 3, 'equilateral triangles': 3, 'regular hexagon': 6}
    m_two = re.search(r'radius r cm, and two (squares|equilateral triangles)', t)
    if m_two:
        n_in = n_out = names[m_two.group(1)]
    else:
        n_out = names[re.search(r'Each side of the (square|regular hexagon|equilateral triangle) is a tangent', t).group(1)]
        n_in = names[re.search(r'Each side of the (square|regular hexagon|equilateral triangle) is a chord', t).group(1)]
    r = 1.0
    # outer polygon: sides tangent (apothem r); inner: vertices on the circle
    start_out = {3: 90, 4: 45, 6: 0}[n_out]
    start_in = {3: 90, 4: 45, 6: 0}[n_in]
    outer = _regular(n_out, r / math.cos(math.pi / n_out), start_out)
    inner = _regular(n_in, r, start_in)
    pts = outer + inner
    g = _fit_geo(pts, width_px=280 if n_out != 3 else 300, margin_px=10)
    g.poly(outer)
    g.circle((0, 0), r)
    g.poly(inner)
    word = {3: 'equilateral triangle', 4: 'square', 6: 'regular hexagon'}
    alt = (f'A circle of radius r cm. A {word[n_out]} is drawn outside the circle with each of its sides touching the circle '
           f'(a tangent). A {word[n_in]} is drawn inside the circle with each of its vertices on the circle, so each of its '
           f'sides is a chord.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────────── November 2024 1H ─────────────────────────────

def _table_html(rows, head_col=True):
    out = ['<table class="xq-table">']
    for r in rows:
        cells = []
        for j, c in enumerate(r):
            tag = 'th' if (j == 0 and head_col) else 'td'
            cells.append(f'<{tag}>{c}</{tag}>')
        out.append('<tr>' + ''.join(cells) + '</tr>')
    out.append('</table>')
    return ''.join(out)


def _line_table(text, labels):
    """Rows 'Label: a, b, c' of the question text -> list of rows ('(blank)' -> empty cell)."""
    rows = []
    for lab in labels:
        m = re.search(r'^' + re.escape(lab) + r': (.*)$', text, re.M)
        cells = [c.strip() for c in m.group(1).split(',')]
        rows.append([lab] + ['' if c == '(blank)' else c for c in cells])
    return rows


@fig(U + 'NOVEMBER_1H_Q02_U01')
def dice_table(sh, k):
    return []  # table printed by the build


@fig(U + 'NOVEMBER_1H_Q02_U02', U + 'NOVEMBER_1H_Q05_U02')
def no_figure_restated(sh, k):
    return []


@fig(U + 'NOVEMBER_1H_Q04_U01')
def parallelogram_diag(sh, k):
    t = sh['question_text']
    ph = _placeholder(t)
    m = re.match(r'([A-Z])([A-Z])([A-Z])([A-Z]) is a parallelogram with diagonal ([A-Z])([A-Z])\. Angle ([A-Z])([A-Z])([A-Z]) = (\d*)e and angle ([A-Z])([A-Z])([A-Z]) = (\d*)e', ph)
    P1, Q1, R1, S1 = m.group(1, 2, 3, 4)
    c1 = m.group(10) or '1'
    c2 = m.group(14) or '1'
    # parallelogram P Q R S with diagonal PR; angle QPR (at P) and angle PSR (at S)
    P = np.array([0.0, 0.0])
    Q = np.array([3.6, -0.3])
    S = np.array([1.4, 2.4])
    R = Q + S - P
    pts = {P1: P, Q1: Q, R1: R, S1: S}
    g = _fit_geo(pts, width_px=330, margin_px=30)
    g.poly([P, Q, R, S])
    g.seg(P, R)
    cen = (P + Q + R + S) / 4
    for n, p in pts.items():
        g.label(p, n, away=cen, px=12)
    a1 = f'{c1 if c1 != "1" else ""}e'
    a2 = f'{c2 if c2 != "1" else ""}e'
    g.angle(P, Q, R, a1, r_px=40, label_px=54)
    g.angle(S, P, R, a2, r_px=24, label_px=40)
    alt = (f'Parallelogram {P1}{Q1}{R1}{S1} with the diagonal {P1}{R1} drawn. Angle {Q1}{P1}{R1} is marked {a1} and '
           f'angle {P1}{S1}{R1} is marked {a2}.')
    return [F(g.save(), alt=alt, na=True)]


def _pentagon_with_angles(angs, seed_len=None):
    """Convex pentagon with the given interior angles (degrees, in order); side lengths solved so it closes."""
    turn = [180 - a for a in angs]
    dirs = np.cumsum([0] + turn[:-1])  # direction of side i (from vertex i to i+1)... exterior turning at each vertex
    U = np.array([[math.cos(math.radians(d)), math.sin(math.radians(d))] for d in dirs])
    # sides l_i along direction dirs[i], sum l_i U_i = 0, regularised towards equal length
    A = np.vstack([U.T * 10, np.eye(5) * 0.05])
    b = np.concatenate([[0, 0], np.ones(5) * 0.05 * 1.0])
    l = np.linalg.lstsq(A, b, rcond=None)[0]
    assert (l > 0.05).all(), l
    pts = [np.array([0.0, 0.0])]
    for i in range(4):
        pts.append(pts[-1] + l[i] * U[i])
    return pts, l


@fig(U + 'NOVEMBER_1H_Q06_U01')
def pentagon_angles(sh, k):
    t = sh['question_text']
    b = _f(re.search(r'Angle b = ([\d.]+)°', t).group(1))
    mult = {'two': 2, 'three': 3, 'four': 4}
    md = mult[re.search(r'Angle d is (\w+) times', t).group(1)]
    me = mult[re.search(r'Angle e is (\w+) times', t).group(1)]
    a = (540 - b) / (2 + md + me)
    angs = [a, b, a, md * a, me * a]  # interior angles at vertices a, b, c, d, e
    pts, l = _pentagon_with_angles(angs)
    # check orientation: anticlockwise polygon expected
    P = {n: p for n, p in zip('abcde', pts)}
    g = _fit_geo(P, width_px=300, margin_px=30)
    g.poly(pts)
    cen = np.mean(pts, axis=0)
    names = 'abcde'
    for i, n in enumerate(names):
        p, prv, nxt = pts[i], pts[i - 1], pts[(i + 1) % 5]
        r = 26 if angs[i] > 100 else 30
        g.angle(p, prv, nxt, None, r_px=r)
        # label inside along the bisector
        v1 = (prv - p) / np.hypot(*(prv - p))
        v2 = (nxt - p) / np.hypot(*(nxt - p))
        bis = v1 + v2
        bis = bis / np.hypot(*bis)
        g.text(p + bis * g.d(r + 12), n)
    alt = ('A pentagon with its five interior angles marked a, b, c, d and e, in order round the shape. '
           'Angle b is the one given as 150° in the text.' if False else
           'A pentagon with its five interior angles marked a, b, c, d and e in order round the shape.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_1H_Q07_U01')
def line_graph(sh, k):
    t = sh['question_text']
    m = re.search(r'from \((\d+), (\d+)\) to \((\d+), (\d+)\)', t)
    x0, y0, x1, y1 = (float(v) for v in m.groups())
    ph = _placeholder(t)
    m2 = re.search(r'from \((\d+), (\d+)\) to \((\d+), (\d+)\)', ph)
    x0, y0, x1, y1 = (float(v) for v in m2.groups())
    ys, xs = (y0, y1), (x0, x1)
    xmax, ymax = max(xs), max(ys)
    cfg = {1: ('d', 'Distance travelled (d km)', 'P', 'Petrol volume (P litres)', 100, 10),
           2: ('h', 'Time (h hours)', 'C', 'Cost (£C)', 1, 20),
           3: ('t', 'Time (t minutes)', 'h', 'Candle height (h cm)', 20, 4)}[k]
    xl, xt, yl, yt, xs_, ys_ = cfg
    p = fl.Plot(0, xmax, 0, ymax, width_px=400, height_px=270)
    p.grid(xs_, ys_, xs_, ys_)
    p.box_axes(xt, yt, x_ticks=fl._steps(0, xmax, xs_), y_ticks=fl._steps(0, ymax, ys_), y_label_vertical=True)
    p.line((x0, y0), (x1, y1))
    alt = (f'Straight-line graph on a grid. Horizontal axis {xt} from 0 to {_fmt(xmax)}, vertical axis {yt} from 0 to {_fmt(ymax)}. '
           f'The line goes from ({_fmt(x0)}, {_fmt(y0)}) to ({_fmt(x1)}, {_fmt(y1)}).')
    return [F(p.save(), alt=alt)]


@fig(U + 'NOVEMBER_1H_Q08_U01')
def prism_floor(sh, k):
    t = sh['question_text']
    w = _fmt(_f(re.search(r'width (\d+(?:\.\d+)?) m', t).group(1)))
    wv = _f(w)
    section = [(0, 0), (wv, 0), (wv * 0.42, wv * 0.7)]
    g = fl.Geo(-0.6, wv + 2.6, -0.9, wv * 0.7 + 1.5, scale=48 if wv > 3 else 56)
    proj = fl.Oblique(angle=28, k=0.42)
    fl.draw_prism(g, section, wv * 1.5, proj=proj)
    g.seg((-0.4, 0), (wv + 2.4, 0), lw=fl.LW_THIN)
    g.text((wv / 2, -0.32), f'{w} m', va='top')
    alt = f'A solid triangular prism lying on a horizontal floor. The rectangular face on the floor has width {w} m.'
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_1H_Q09_U01', U + 'NOVEMBER_1H_Q09_U02')
def cf_and_box(sh, k):
    t = sh['question_text']
    ph = _placeholder(t)
    n = int(re.search(r'that (\d+) students', ph).group(1))
    pts = [(float(a), float(b)) for a, b in re.findall(r'\((\d+), (\d+)\)', ph)]
    ystep = 5 if n <= 40 else 10
    p = fl.Plot(0, 100, 0, n, width_px=470, height_px=300)
    p.grid(10, ystep, 2, ystep / 5)
    p.box_axes('Mark', 'Cumulative frequency', x_ticks=range(0, 101, 10), y_ticks=fl._steps(0, n, ystep))
    xs, ys = _pchip([a for a, _ in pts], [b for _, b in pts])
    p.curve(xs, ys)
    alt = (f'Cumulative frequency graph for the marks of {n} students. Horizontal axis Mark from 0 to 100, vertical axis '
           f'Cumulative frequency from 0 to {n}. A smooth curve through the points ' +
           ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in pts) + '.')
    out = [F(p.save(), alt=alt)]
    if sh['question_text'].find('draw a box plot') >= 0:
        bp = fl.box_plot(0, 100, 10, 'Mark', boxes=(), minor=2)
        out.append(F(bp, alt='Blank grid for the box plot: a horizontal scale labelled Mark from 0 to 100 in tens.',
                     after='draw a box plot'))
    return out


@fig(U + 'NOVEMBER_1H_Q13_U01')
def two_cuboids(sh, k):
    t = sh['question_text']
    m = re.search(r'Cuboid A has edges (.+?), (.+?) and (.+?)\. Cuboid B has edges (.+?), (.+?) and (.+?)\]', _placeholder(t) + ']')
    A = m.group(1, 2, 3)
    B = m.group(4, 5, 6)
    x = _f(sh['answer'])

    def val(e):
        mm = re.fullmatch(r'(\d*)x(?: ([+−-]) (\d+))?', e.strip())
        a = float(mm.group(1) or 1)
        c = float(mm.group(3) or 0) * (-1 if mm.group(2) in ('−', '-') else 1)
        return a * x + c
    proj = fl.Oblique(angle=35, k=0.5)
    sc = 2.9 / max(val(e) for e in A + B)  # longest edge -> 2.9 units
    g = fl.Geo(-1.3, 9.3, -1.5, 3.6, scale=44)
    for i, (E, name, ox) in enumerate(((A, 'A', 0.0), (B, 'B', 5.4))):
        # length = the edge with 2x (second), height = first, depth = third
        l, h, d = (max(0.9, sc * val(E[1])), max(0.9, sc * val(E[0])), max(0.9, sc * val(E[2])))
        Pt = fl.draw_cuboid(g, l, h, d, proj=proj, origin=(ox, 0, 0))
        g.text((Pt['A'][0] + l / 2, -0.4), E[1] + '', va='top')
        g.text((Pt['A'][0] - 0.12, h / 2), E[0], ha='right')
        mid = (Pt['B'] + Pt['F']) / 2
        g.text(mid + np.array([0.12, -0.18]), E[2], ha='left', va='top')
        g.text((Pt['A'][0] + l / 2 - 0.3, -1.05), name, va='top')
    alt = ('Two cuboids. Cuboid A has edges ' + f'{A[1]} (length), {A[0]} (height) and {A[2]} (depth)'
           + '. Cuboid B has edges ' + f'{B[1]}, {B[0]} and {B[2]}' + '. Each cuboid is labelled A or B underneath.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_1H_Q14_U01')
def triangle_asa(sh, k):
    t = sh['question_text']
    ph = _placeholder(t)
    m = re.search(r'AC = (.+?) cm, angle ACB = (\d+)°, angle ABC = (\d+)°', ph)
    ac_txt, C, B = m.group(1), float(m.group(2)), float(m.group(3))
    A_ = 180 - B - C
    # draw to scale: AC = 1
    sinr = math.sin
    r = math.radians
    bc = sinr(r(A_)) / sinr(r(B))
    ab = sinr(r(C)) / sinr(r(B))
    Bp = np.array([0.0, 0.0])
    Cp = np.array([bc, 0.0])
    Ap = ab * np.array([math.cos(r(B)), math.sin(r(B))])
    pts = {'A': Ap, 'B': Bp, 'C': Cp}
    g = _fit_geo(pts, width_px=330, margin_px=34)
    g.poly([Ap, Bp, Cp])
    cen = (Ap + Bp + Cp) / 3
    for n_, p in pts.items():
        g.label(p, n_, away=cen, px=12)
    g.side(Ap, Cp, f'{ac_txt} cm', away=Bp)
    g.angle(Cp, Bp, Ap, f'{_fmt(C)}°', r_px=24)
    g.angle(Bp, Cp, Ap, f'{_fmt(B)}°', r_px=30, label_px=44)
    alt = f'Triangle ABC. AC = {ac_txt} cm, angle ACB = {_fmt(C)}°, angle ABC = {_fmt(B)}°.'
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_1H_Q15_U01')
def parallelogram_vec(sh, k):
    t = sh['question_text']
    m = re.search(r'OM : MY = (\d+) : (\d+)', t)
    pm, qm = float(m.group(1)), float(m.group(2))
    n = re.search(r'ON : NZ = (\d+) : (\d+)', t)
    pn, qn = float(n.group(1)), float(n.group(2))
    O = np.array([0.0, 0.0])
    Z = np.array([1.0, 2.3])
    X = np.array([3.8, 0.0])
    Y = X + Z
    M = O + (Y - O) * pm / (pm + qm)
    N = O + (Z - O) * pn / (pn + qn)
    pts = {'O': O, 'X': X, 'Y': Y, 'Z': Z}
    g = _fit_geo(pts, width_px=360, margin_px=34)
    g.poly([O, X, Y, Z])
    g.seg(O, Y)
    g.seg(X, N)
    cen = (O + X + Y + Z) / 4
    for n_, p in pts.items():
        g.label(p, n_, away=cen, px=12)
    g.dot(M, size=3)
    g.dot(N, size=3)
    g.label(M, 'M', direction='se', px=10)
    g.label(N, 'N', direction='w', px=8)
    alt = ('Parallelogram OXYZ with the diagonal OY drawn. M is a point on OY and N is a point on OZ. '
           'The straight line XN is drawn, crossing OY at M.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_1H_Q17_U01')
def circle_tangent(sh, k):
    t = sh['question_text']
    th = _f(re.search(r'Angle BCD = ([\d.]+)°', t).group(1))
    mult = _f(re.search(r'Angle OAB = (\d+) × angle OAC', t).group(1))
    y = th / (mult + 1)
    acb = 90 + y - th
    abc = 90 - y
    arc_bc, arc_ab, arc_ac = 2 * th, 2 * acb, 2 * abc
    ang = lambda d: np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
    O = np.array([0.0, 0.0])
    # start with C at the bottom, B anticlockwise from C, then A
    rot = 28
    tC = -90 + rot
    C, B, A = ang(tC), ang(tC + arc_bc), ang(tC + arc_bc + arc_ab)
    tang = np.array([-math.sin(math.radians(tC)), math.cos(math.radians(tC))])  # anticlockwise tangent at C, towards B
    D = C + tang * 0.75
    E = C - tang * 0.6
    pts = [A, B, C, D, E, O, ang(0), ang(90), ang(180), ang(270)]
    g = fl.Geo(-1.55, 1.55, -1.5, 1.35, scale=130)
    g.circle(O, 1.0)
    g.seg(E, D)
    for P_, Q_ in ((O, A), (O, B), (A, B), (A, C), (B, C)):
        g.seg(P_, Q_)
    g.dot(O, size=3)
    g.label(O, 'O', direction='ne', px=10)
    for n_, p in (('A', A), ('B', B), ('C', C)):
        g.label(p, n_, away=O, px=11)
    g.text(D + tang * g.d(2) + np.array([0, g.d(12)]) * 0 + np.array([g.d(10), 0]), 'D', ha='left')
    g.angle(C, B, D, f'{_fmt(th)}°', r_px=20, label_px=2 * 130 * math.sin(math.radians(th / 2)) + 14)
    alt = (f'Circle with centre O. A, B and C are points on the circle. The tangent at C is drawn and D is a point on it. '
           f'Lines OA, OB, AB, AC and BC are drawn. Angle BCD is marked {_fmt(th)}°.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────────── November 2024 2H ─────────────────────────────

SCATTER = {
    1: dict(xt='Height (m)', yt='Trunk diameter (cm)', xs=(4, 20, 2, 0.5), ys=(10, 50, 5, 1)),
    2: dict(xt='Age (years)', yt='Value (£1000s)', xs=(0, 10, 1, 0.2), ys=(0, 22, 2, 0.5)),
    3: dict(xt='Temperature (°C)', yt='Ice creams sold', xs=(10, 30, 2, 0.5), ys=(20, 110, 10, 2)),
}


@fig(U + 'NOVEMBER_2H_Q02_U01', U + 'NOVEMBER_2H_Q02_U02', U + 'NOVEMBER_2H_Q02_U03')
def scatter(sh, k):
    spec = sh['figures'][0]
    c = SCATTER[k]
    x0, x1, xs_, xm = c['xs']
    y0, y1, ys_, ym = c['ys']
    assert [x0, x1] == spec['x_axis'] and [y0, y1] == spec['y_axis']
    p = fl.Plot(x0, x1, y0, y1, width_px=440, height_px=330)
    p.grid(xs_, ys_, xm, ym)
    p.box_axes(c['xt'], c['yt'], x_ticks=fl._steps(x0, x1, xs_), y_ticks=fl._steps(y0, y1, ys_))
    p.points(spec['points'])
    alt = (f'Scatter graph on a grid. Horizontal axis {c["xt"]} from {_fmt(x0)} to {_fmt(x1)}, vertical axis {c["yt"]} from '
           f'{_fmt(y0)} to {_fmt(y1)}. Twelve points plotted: ' + ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in spec['points']) + '.')
    return [F(p.save(), alt=alt, after='scatter graph shows')]


@fig(U + 'NOVEMBER_2H_Q03_U01')
def price_labels(sh, k):
    return []


def _venn_text(items, per=2):
    items = [str(i) for i in items]
    return '\n'.join(', '.join(items[i:i + per]) for i in range(0, len(items), per))


@fig(U + 'NOVEMBER_2H_Q04_U01')
def venn_sam(sh, k):
    r = sh['figures'][0]['regions']
    names = ('A', 'B')
    reg = {'A': _venn_text(r['A'], 2), 'AB': _venn_text(r['AB']), 'B': _venn_text(r['B'], 2), 'out': _venn_text(r['out'])}
    img = fl.venn(names, reg, width_px=400)
    alt = ('Venn diagram with two overlapping circles, A and B, inside a rectangle ℰ. In A only: ' + ', '.join(map(str, r['A']))
           + '. In both A and B: ' + ', '.join(map(str, r['AB'])) + '. In B only: ' + ', '.join(map(str, r['B']))
           + '. Outside both circles: ' + (', '.join(map(str, r['out'])) if r['out'] else 'nothing') + '.')
    return [F(img, alt=alt)]


@fig(U + 'NOVEMBER_2H_Q05_U01')
def table_values(sh, k):
    return []  # table printed by the build


@fig(U + 'NOVEMBER_2H_Q05_U02')
def blank_graph_grid(sh, k):
    spec = sh['figures'][0]
    x0, x1 = spec['x_range']
    y0, y1 = spec['y_range']
    p = fl.blank_grid(0, 0, unit_px=26, axes=(x0 - 1, x1 + 1, y0 - 1, y1 + 1))
    alt = (f'Blank coordinate grid with x from {_fmt(x0 - 1)} to {_fmt(x1 + 1)} and y from {_fmt(y0 - 1)} to {_fmt(y1 + 1)}, '
           f'axes labelled x and y.')
    return [F(p.save(), alt=alt, after='On the grid')]


def _lin(e):
    """'2x + 8' / '4x − 1' -> (a, b) for a*x + b"""
    m = re.fullmatch(r'(\d*)x(?: ([+−-]) (\d+))?', e.strip())
    a = float(m.group(1) or 1)
    b = float(m.group(3) or 0) * (-1 if m.group(2) in ('−', '-') else 1)
    return a, b


@fig(U + 'NOVEMBER_2H_Q07_U01')
def isosceles_expr(sh, k):
    spec = sh['figures'][0]
    ac, bc, ab = spec['AC'], spec['BC'], spec['AB']
    (a1, b1), (a2, b2), (a3, b3) = _lin(ac), _lin(bc), _lin(ab)
    x = (b2 - b1) / (a1 - a2) * -1 if False else (b1 - b2) / (a2 - a1)
    lac, lab = a1 * x + b1, a3 * x + b3
    h = math.sqrt(lac ** 2 - (lab / 2) ** 2)
    A = np.array([-lab / 2, 0.0])
    B = np.array([lab / 2, 0.0])
    C = np.array([0.0, h])
    pts = {'A': A, 'B': B, 'C': C}
    g = _fit_geo(pts, width_px=340, margin_px=48) if h < 1.2 * lab else _fit_geo(pts, height_px=300, margin_px=48)
    g.poly([A, B, C])
    g.ticks(A, C, 1)
    g.ticks(B, C, 1)
    cen = (A + B + C) / 3
    for n_, p in pts.items():
        g.label(p, n_, away=cen, px=12)
    g.side(A, C, f'{ac}', away=B, px=14)
    g.side(B, C, f'{bc}', away=A, px=14)
    g.side(A, B, f'{ab}', away=C, px=14)
    alt = f'Triangle ABC with AC = {ac}, BC = {bc} and AB = {ab}.'
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_2H_Q09_U01')
def two_polygons(sh, k):
    n = int(re.search(r'(\d+)-sided', _placeholder(sh['question_text'])).group(1))
    I = 180 - 360 / n
    gam = 360 - 2 * I
    s = 1.0
    R = s / (2 * math.sin(math.pi / n))
    B = np.array([0.0, 0.0])
    ang = lambda d: np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
    bis_l = 270 - I / 2
    c1 = B + R * ang(bis_l)
    c2 = B + R * ang(180 - bis_l)
    th1 = math.degrees(math.atan2(*(B - c1)[::-1]))
    th2 = math.degrees(math.atan2(*(B - c2)[::-1]))
    poly1 = [c1 + R * ang(th1 + 360 * i / n) for i in range(n)]
    poly2 = [c2 + R * ang(th2 + 360 * i / n) for i in range(n)]
    A = B + s * ang(90 + gam / 2)
    C = B + s * ang(90 - gam / 2)
    D = A + C - B
    allp = poly1 + poly2 + [D]
    g = fl.Geo(min(p[0] for p in allp) - 0.15, max(p[0] for p in allp) + 0.15,
               min(p[1] for p in allp) - 0.3, max(p[1] for p in allp) + 0.3, scale=330 / (2 * 2 * R * 1.0) * 1.0)
    g.poly(poly1)
    g.poly(poly2)
    g.seg(A, D)
    g.seg(C, D)
    g.label(A, 'A', direction='nw', px=15)
    g.label(C, 'C', direction='ne', px=15)
    g.label(B, 'B', direction='s', px=8)
    g.label(D, 'D', direction='n', px=8)
    alt = (f'Two congruent regular {n}-sided polygons side by side, sharing the edge that goes down from B. '
           f'Above B is a gap shaped like a quadrilateral ABCD: A is the vertex of the left polygon next to B, '
           f'C is the vertex of the right polygon next to B, and D is the point at the top completing the quadrilateral.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_2H_Q11_U01')
def transformation_grid(sh, k):
    t = sh['question_text']
    ph = _placeholder(t)
    spec = sh['figures'][0]
    x0, x1 = spec['x_range']
    y0, y1 = spec['y_range']
    shapes = {}
    for name in ('A', 'B'):
        m = re.search(r'triangle ' + name + r' has vertices ((?:\(.*?\)(?:, )?)+)', ph)
        shapes[name] = [(_f(a), _f(b)) for a, b in re.findall(r'\((−?\d+), (−?\d+)\)', m.group(1))]
    assert shapes == {n_: [tuple(map(float, v)) for v in vs] for n_, vs in spec['shapes'].items()}
    p = fl.Plot(x0, x1, y0, y1, unit_px=30)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1)
    for name, pts in shapes.items():
        p.poly(pts)
        cx = sum(a for a, _ in pts) / 3
        cy = sum(b for _, b in pts) / 3
        if name == 'A':
            ra = pts[1]
            p.text((ra[0] * 0.4 + cx * 0.6, ra[1] * 0.4 + cy * 0.6), name)
        else:
            p.text((min(a for a, _ in pts) + 0.4, max(b for _, b in pts) + 0.5), name)
    alt = ('Coordinate grid, x from ' + _fmt(x0) + ' to ' + _fmt(x1) + ', y from ' + _fmt(y0) + ' to ' + _fmt(y1)
           + '. Triangle A has vertices ' + ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in shapes['A'])
           + '. Triangle B has vertices ' + ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in shapes['B']) + '.')
    return [F(p.save(), alt=alt)]


@fig(U + 'NOVEMBER_2H_Q12_U01')
def cylinder_cube(sh, k):
    ph = _placeholder(sh['question_text'])
    r = _f(re.search(r'radius (\d+(?:\.\d+)?) cm', ph).group(1))
    h = _f(re.search(r'height (\d+(?:\.\d+)?) cm', ph).group(1))
    side = 0.85 * max(h, 1.6 * r) if False else max(h, 2 * r) * 0.8
    gx = 2 * r + 3.3
    top = max(h, side * 1.3)
    scale = 190 / max(2 * r + side + 3.0, top) if False else 38 * 7 / max(h + 2 * r * 0.32 + 1, 7)
    g = fl.Geo(-r - 1.5, gx + r + side + 1.8, -1.2, top + r * 0.32 + 1.0, scale=min(38, 330 / (2 * r + side + 3.5)))
    info = fl.draw_cylinder(g, r, h, centre=(0, 0))
    g.seg((0, 0), (r, 0), lw=fl.LW_THIN)
    g.dot((0, 0), size=2.5)
    g.text((r / 2, -0.32 * r - 0.15), f'{_fmt(r)} cm', va='top')
    g.text((r + 0.25, h / 2), f'{_fmt(h)} cm', ha='left')
    ox = r + 2.9
    fl.draw_cuboid(g, side, side, side, proj=fl.Oblique(35, 0.5), origin=(ox, 0, 0))
    g.text((ox + side / 2, -0.15), 'h cm', va='top')
    alt = (f'A solid cylinder with base radius {_fmt(r)} cm (a radius is drawn on the base) and height {_fmt(h)} cm, '
           f'next to a solid cube with edge length h cm.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_2H_Q13_U03')
def sketch_axes_blank(sh, k):
    m = re.search(r'Axes: (\w+) horizontal, (\w+) vertical', _placeholder(sh['question_text']))
    xl, yl = m.group(1), m.group(2)
    p = fl.Plot(0, 5, 0, 3.6, width_px=300, height_px=216)
    p.sketch_axes(x_label=xl, y_label=yl)
    return [F(p.save(), alt=f'Blank axes for a sketch: {xl} on the horizontal axis, {yl} on the vertical axis, origin O.')]


@fig(U + 'NOVEMBER_2H_Q16_U01')
def histogram(sh, k):
    spec = sh['figures'][0]
    ymax, ystep, ymin_ = {1: (5, 1, 0.2), 2: (2.5, 0.5, 0.1), 3: (3.5, 0.5, 0.1)}[k]
    p = fl.Plot(0, 50, 0, ymax, width_px=480, height_px=320)
    p.grid(5, ystep, 1, ymin_)
    p.box_axes(spec['x_label'], 'Frequency density', x_ticks=range(0, 51, 10), y_ticks=fl._steps(0, ymax, ystep))
    for a, b, d in spec['bars']:
        p.poly([(a, 0), (a, d), (b, d), (b, 0)], fill='white')
    alt = (f'Incomplete histogram on a grid. Horizontal axis {spec["x_label"]} from 0 to 50, vertical axis Frequency density '
           f'from 0 to {_fmt(ymax)}. Bars drawn: ' + '; '.join(f'{_fmt(a)} to {_fmt(b)} with height {_fmt(d)}' for a, b, d in spec['bars'])
           + '. There are no bars yet for 5 to 10 and for 20 to 30.')
    return [F(p.save(), alt=alt)]


@fig(U + 'NOVEMBER_2H_Q18_U01')
def circle_chords(sh, k):
    t = sh['question_text']
    m = re.search(r'([A-Z])([A-Z]) = ([A-Z])([A-Z])', t)
    common = (set(m.group(1, 2)) & set(m.group(3, 4))).pop()
    ends = [c for c in (m.group(1), m.group(2), m.group(3), m.group(4)) if c != common]
    ends = sorted(set(ends), key=lambda c: t.index(c))
    ang = lambda d: np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
    O = np.array([0.0, 0.0])
    top = ang(90)
    left, right = ang(90 + 118), ang(90 - 118)
    pts = {common: top, ends[0]: left, ends[1]: right}
    g = fl.Geo(-1.45, 1.45, -1.4, 1.4, scale=120)
    g.circle(O, 1.0)
    g.seg(top, left)
    g.seg(top, right)
    g.dot(O, size=3)
    g.label(O, 'O', direction='n', px=10)
    for n_, p in pts.items():
        g.label(p, n_, away=O, px=11)
    alt = (f'A circle with centre O. Points {", ".join(pts)} are on the circle. Chords {common}{ends[0]} and {common}{ends[1]} are drawn.')
    return [F(g.save(), alt=alt, na=True)]


@fig(U + 'NOVEMBER_2H_Q20_U01')
def pyramid(sh, k):
    t = sh['question_text']
    vf = _f(re.search(r'VF = (\d+(?:\.\d+)?) cm', t).group(1))
    ang_ = _f(re.search(r'Angle VCM = (\d+)°', t).group(1))
    fc = vf / math.tan(math.radians(ang_))
    mc = 1.5 * fc
    s = mc * 2 / math.sqrt(3)
    pr = Proj3(az=-14, el=26)
    Aw = np.array([-s / 2, 0, 0.0])
    Bw = np.array([s / 2, 0, 0.0])
    Cw = np.array([0, 0, mc])
    Mw = np.array([0, 0, 0.0])
    Fw = Mw + (Cw - Mw) / 3
    Vw = Fw + np.array([0, vf, 0])
    W = {'A': Aw, 'B': Bw, 'C': Cw, 'V': Vw, 'M': Mw, 'F': Fw}
    Pp = {n_: pr(p) for n_, p in W.items()}
    # faces and visibility
    cen = (Aw + Bw + Cw + Vw) / 4
    faces = {'VAB': (Vw, Aw, Bw), 'VBC': (Vw, Bw, Cw), 'VCA': (Vw, Cw, Aw), 'ABC': (Aw, Bw, Cw)}
    vis = {}
    for name, (p1, p2, p3) in faces.items():
        nrm = np.cross(p2 - p1, p3 - p1)
        if np.dot(nrm, (p1 + p2 + p3) / 3 - cen) < 0:
            nrm = -nrm
        vis[name] = pr.facing(nrm)
    edges = {'AB': ('VAB', 'ABC'), 'BC': ('VBC', 'ABC'), 'CA': ('VCA', 'ABC'),
             'VA': ('VAB', 'VCA'), 'VB': ('VAB', 'VBC'), 'VC': ('VBC', 'VCA')}
    allp = list(Pp.values())
    g = _fit_geo(allp, width_px=420, margin_px=34)
    for e, (f1, f2) in edges.items():
        v = vis[f1] or vis[f2]
        g.seg(Pp[e[0]], Pp[e[1]], dashed=not v, lw=fl.LW if v else fl.LW_THIN)
    g.seg(Pp['M'], Pp['C'], dashed=True, lw=fl.LW_THIN)
    g.seg(Pp['V'], Pp['F'], dashed=True, lw=fl.LW_THIN)
    g.dot(Pp['F'], size=2.5)
    g.dot(Pp['M'], size=2.5)
    cen2 = np.mean(allp, axis=0)
    g.label(Pp['V'], 'V', direction='n', px=9)
    g.label(Pp['A'], 'A', direction='sw', px=10)
    g.label(Pp['B'], 'B', direction='se', px=10)
    g.label(Pp['C'], 'C', direction='w', px=9)
    g.label(Pp['M'], 'M', direction='s', px=10)
    g.label(Pp['F'], 'F', direction='se', px=8)
    mid = (Pp['V'] + Pp['F']) / 2
    g.text(mid + np.array([g.d(8), g.d(20)]), f'{_fmt(vf)} cm', ha='left')
    g.angle(Pp['C'], Pp['V'], Pp['M'], f'{_fmt(ang_)}°', r_px=18, label_px=30)
    alt = (f'Solid pyramid VABC with an equilateral triangle base ABC and apex V. M is the midpoint of AB. F is the point on MC '
           f'with MF : FC = 1 : 2 and V is vertically above F. VF = {_fmt(vf)} cm and angle VCM = {_fmt(ang_)}°. '
           f'Hidden edges are dashed.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────────── November 2024 3H ─────────────────────────────

@fig(U + 'NOVEMBER_3H_Q01_U01')
def frequency_polygon_grid(sh, k):
    spec = sh['figures'][1]
    x0, x1 = spec['x_range']
    y0, y1 = spec['y_range']
    xt = sh['figures'][0]['columns'][0]
    xl = re.sub(r'\(.*\)', '', xt).strip()
    xs_, xm = {1: (10, 2), 2: (10, 2), 3: (5, 1)}[k]
    ys_, ym = {1: (5, 1), 2: (2, 0.5), 3: (5, 1)}[k]
    p = fl.Plot(x0, x1, y0, y1, width_px=480, height_px=320)
    p.grid(xs_, ys_, xm, ym)
    p.box_axes(xt, 'Frequency', x_ticks=fl._steps(x0, x1, xs_), y_ticks=fl._steps(y0, y1, ys_))
    alt = (f'Blank grid for the frequency polygon. Horizontal axis {xt} from {_fmt(x0)} to {_fmt(x1)}, vertical axis Frequency '
           f'from {_fmt(y0)} to {_fmt(y1)}.')
    return [F(p.save(), alt=alt, after='On the grid')]

"""Diagrams for batch b03 (1MA1 Nov 2021 papers 1H/2H/3H and June 2022 papers 1H/2H)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2021_NOVEMBER_'
Q = 'EDX_1MA1_2022_JUNE_'


# ───────────────────────── helpers ─────────────────────────

def paper(xmax, xstep, xminor, ymax, ystep, yminor, xlabel, ylabel, w=440, h=330, xmin=0, ymin=0, x_ticks=None, y_ticks=None):
    """Graph paper with statistics axes on the left and bottom edges."""
    p = fl.Plot(xmin, xmax, ymin, ymax, width_px=w, height_px=h)
    p.grid(xstep, ystep, xminor, yminor)
    p.box_axes(xlabel, ylabel,
               x_ticks=x_ticks if x_ticks is not None else fl._steps(xmin, xmax, xstep),
               y_ticks=y_ticks if y_ticks is not None else fl._steps(ymin, ymax, ystep))
    return p


def nums(text, pattern):
    out = []
    for m in re.findall(pattern, text):
        out += [float(v) for v in (m if isinstance(m, tuple) else (m,))]
    return out


def fmtn(v):
    return fl._fmt(v)


# ───────────────────────── 1H Q12 / 2022 1H Q10: cumulative frequency grids ─────────────────────────

def _cf(sh, k, spec, extra_alt=''):
    xmax, xstep, xminor, ymax, ystep, yminor, xl = spec[k]
    p = paper(xmax, xstep, xminor, ymax, ystep, yminor, xl, 'Cumulative frequency', w=450, h=340)
    alt = (f'Blank graph paper for the cumulative frequency graph. Horizontal axis: {xl}, from 0 to {xmax:g} in steps of {xstep:g}. '
           f'Vertical axis: Cumulative frequency, from 0 to {ymax:g} in steps of {ystep:g}. Nothing is plotted.')
    return [F(p.save(), alt=alt, after='On the grid')]


@fig(P + '1H_Q12_U01')
def cf_nov21(sh, k):
    spec = {1: (60, 10, 2, 60, 10, 2, 'Mass (grams)'), 2: (36, 6, 1, 80, 10, 2, 'Time (minutes)'),
            3: (24, 4, 1, 50, 10, 2, 'Length (centimetres)')}
    return _cf(sh, k, spec)


@fig(Q + '1H_Q10_U02')
def cf_jun22(sh, k):
    spec = {1: (120, 20, 4, 80, 10, 2, 'Time (minutes)'), 2: (24, 4, 1, 100, 10, 2, 'Mass (kilograms)'),
            3: (30, 5, 1, 120, 20, 4, 'Distance (kilometres)')}
    return _cf(sh, k, spec)


# ───────────────────────── 1H Q14: rectilinear shape ─────────────────────────

@fig(P + '1H_Q14_U01')
def lshape(sh, k):
    # (x used for drawing), top, step, left, bottom labels, numeric W, H, c, top width
    d = {1: dict(top='x + 2', c='3', left='x + 9', bottom='2x + 5', W=11, H=12, c_=3, t=5),
         2: dict(top='x + 3', c='5', left='x + 8', bottom='2x + 7', W=13, H=11, c_=5, t=6),
         3: dict(top='x + 4', c='2', left='x + 12', bottom='3x + 1', W=13, H=16, c_=2, t=8)}[k]
    W, H, c, t = d['W'], d['H'], d['c_'], d['t']
    g = fl.Geo(-2, W + 2.5, -1.5, H + 1.5, scale=250 / max(W, H))
    pts = [(0, 0), (W, 0), (W, H - c), (t, H - c), (t, H), (0, H)]
    g.poly(pts)
    ctr = (W / 2, H / 2)
    g.side(pts[5], pts[4], d['top'], away=ctr)
    g.side(pts[0], pts[5], d['left'], away=ctr)
    g.side(pts[0], pts[1], d['bottom'], away=ctr)
    g.text((t + g.d(8), H - c / 2), d['c'], ha='left')
    for a, b, cc in ((pts[5], pts[0], pts[1]), (pts[0], pts[1], pts[5]), (pts[1], pts[2], pts[0]), (pts[2], pts[3], pts[1]),
                     (pts[3], pts[4], pts[2]), (pts[4], pts[5], pts[3])):
        pass
    for i in (0, 1, 2, 4, 5):
        g.right_angle(pts[i], pts[(i - 1) % 6], pts[(i + 1) % 6], px=8)
    alt = (f'A rectilinear shape with all right angles, dimensions in centimetres. The left side is {d["left"]}, the bottom is '
           f'{d["bottom"]}, the top edge is {d["top"]} and the vertical step down on the top right is {d["c"]}.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────── 1H Q17: inequalities grid ─────────────────────────

@fig(P + '1H_Q17_U01')
def ineq_grid(sh, k):
    p = fl.blank_grid(12, 12, unit_px=27, axes=(-6, 6, -6, 6))
    return [F(p.save(), alt='Blank coordinate grid with x axis from −6 to 6 and y axis from −6 to 6, 1 unit per square, for drawing the '
                            'three boundary lines and shading the region.', after='On the grid show')]


# ───────────────────────── 1H Q18: trapezium ─────────────────────────

@fig(P + '1H_Q18_U01')
def trapezium(sh, k):
    t = sh['question_text']
    bc = float(re.search(r'BC = ([\d.]+) cm', t).group(1))
    area = float(re.search(r'area of the trapezium is ([\d.]+)', t).group(1))
    m, n = (int(v) for v in re.search(r'AB : the length of CD = (\d+) : (\d+)|CD = (\d+) : (\d+)', t).groups()[:2]) \
        if re.search(r'AB : the length of CD = (\d+) : (\d+)', t) else (2, 3)
    m, n = (int(v) for v in re.search(r'the length of CD = (\d+) : (\d+)', t).groups())
    # one fixed layout, not to scale: to scale, AB could be measured off the drawing
    bcd, L, ab = 2.6, 5.0, 3.1
    h = bcd * math.sin(math.radians(30))
    D, C = (0, 0), (L, 0)
    B = (L - bcd * math.cos(math.radians(30)), h)
    A = (B[0] - ab, h)
    xs = [A[0], B[0], C[0], D[0]]
    sc = 330 / (max(xs) - min(xs))
    g = fl.Geo(min(xs) - 1.2, max(xs) + 1.2, -h * 0.35, h * 1.4, scale=sc)
    g.poly([A, B, C, D])
    cen = ((A[0] + C[0]) / 2, h / 2)
    g.label(A, 'A', away=cen)
    g.label(B, 'B', away=cen)
    g.label(C, 'C', away=cen, direction='e')
    g.label(D, 'D', away=cen, direction='w')
    g.side(B, C, f'{bc:g} cm', away=cen)
    g.parallel(A, B, 1)
    g.parallel(D, C, 1, at=0.35)
    g.angle(C, B, D, '30°', r_px=36, label_px=64)
    alt = (f'Trapezium ABCD with AB at the top parallel to DC at the bottom (marked with arrows). BC = {bc:g} cm and angle BCD = 30°.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────── 1H Q20: circle on grid ─────────────────────────

@fig(P + '1H_Q20_U01')
def circle_graph(sh, k):
    r2 = float(re.search(r'x² \+ y² = ([\d.]+)', sh['question_text']).group(1))
    r = math.sqrt(r2)
    p = fl.blank_grid(14, 14, unit_px=27, axes=(-7, 7, -7, 7))
    th = np.linspace(0, 2 * math.pi, 400)
    p.curve(r * np.cos(th), r * np.sin(th))
    return [F(p.save(), alt=f'Coordinate grid with x and y axes from −7 to 7, 1 unit per square, showing the circle x² + y² = {r2:g}, '
                            f'centre the origin and radius {r:.4g}.', after='The diagram shows the graph')]


# ───────────────────────── 2H Q01: number lines ─────────────────────────

@fig(P + '2H_Q01_U01')
def nl_given(sh, k):
    m = {1: dict(at=3, open=True, dir='left'), 2: dict(at=-2, open=False, dir='right'), 3: dict(at=1, open=False, dir='left')}[k]
    img = fl.number_line(-5, 5, 1, marks=[m], width_px=420)
    s = {1: 'an open circle at 3 with an arrow to the left', 2: 'a closed circle at −2 with an arrow to the right',
         3: 'a closed circle at 1 with an arrow to the left'}[k]
    return [F(img, alt=f'Number line from −5 to 5 showing {s}.', replace='The number line shows')]


@fig(P + '2H_Q01_U02')
def nl_blank(sh, k):
    return [F(fl.number_line(-5, 5, 1, marks=[], width_px=420), alt='Blank number line from −5 to 5 in steps of 1.',
              after='On the number line')]


# ───────────────────────── 2H Q03: travel graph ─────────────────────────

@fig(P + '2H_Q03_U01', P + '2H_Q03_U02')
def travel(sh, k):
    t = sh['question_text']
    m = re.search(r'to \(10 (\d\d), ([\d.]+) km\)', t)
    tm, dist = int(m.group(1)), float(m.group(2))
    final = {1: 39.5, 2: 40.0, 3: 46.0}[k]
    ymax = 50 if final > 45 else 45
    p = fl.Plot(0, 60, 0, ymax, width_px=500, height_px=340)
    p.grid(10, 5, 2, 1)
    p.box_axes('', 'Distance from start (kilometres)', x_ticks=[], y_ticks=fl._steps(0, ymax, 5))
    for x in range(0, 61, 10):
        p.line((x, 0), (x, -p.px_y(4)), clip=False)
        p.text((x, -p.px_y(6)), f'{10 + x // 60} {x % 60:02d}', va='top', size=fl.FS_SMALL)
    p.text((30, -p.px_y(30)), 'Time (24-hour clock)', va='top')
    p.line((0, 0), (tm, dist))
    return [F(p.save(), alt=f'Travel graph on graph paper. Horizontal axis: time of day from 10 00 to 11 00, ticks every 10 minutes. '
                            f'Vertical axis: distance from start in km, 0 to {ymax}. A straight line is drawn from (10 00, 0 km) to '
                            f'(10 {tm:02d}, {dist:g} km).',
              after=('The travel graph shows' if sh['shadow_id'].find('Q03_U01') >= 0 else 'On the grid, complete'))]


# ───────────────────────── quadratic grids ─────────────────────────

@fig(P + '2H_Q04_U02')
def quad_grid_a(sh, k):
    r = {1: (-2, 6, -4, 7), 2: (-5, 3, -5, 6), 3: (-2, 5, -3, 6)}[k]
    p = fl.blank_grid(r[1] - r[0], r[3] - r[2], unit_px=30, axes=r)
    return [F(p.save(), alt=f'Blank coordinate grid, x from {fmtn(r[0])} to {fmtn(r[1])} and y from {fmtn(r[2])} to {fmtn(r[3])}, '
                            f'1 unit per square, for drawing the graph.', after='On the grid')]


@fig(Q + '1H_Q06_U02')
def quad_grid_b(sh, k):
    r = {1: (-2, 4, -3, 4), 2: (-1, 6, -4, 4), 3: (-5, 3, -4, 7)}[k]
    p = fl.blank_grid(r[1] - r[0], r[3] - r[2], unit_px=30, axes=r)
    return [F(p.save(), alt=f'Blank coordinate grid, x from {fmtn(r[0])} to {fmtn(r[1])} and y from {fmtn(r[2])} to {fmtn(r[3])}, '
                            f'1 unit per square, for drawing the graph.', after='On the grid')]


# ───────────────────────── 2H Q05: two triangles ─────────────────────────

@fig(P + '2H_Q05_U01')
def two_triangles(sh, k):
    a, b = nums(sh['question_text'], r'shorter sides ([\d.]+) mm and ([\d.]+) mm')[:2]  # a vertical, b horizontal
    unit = 'mm'
    sc = 20 * 9 / b if b >= a else 20
    sc = 200 / (b + 0.6 * a) if True else 20
    # single triangle
    g = fl.Geo(-1.5, b + 1.5, -1, a + 1, scale=sc)
    O, Pp, T = (0, 0), (b, 0), (0, a)
    g.poly([O, Pp, T])
    g.right_angle(O, Pp, T, px=9)
    g.side(O, T, f'{a:g} mm', away=(b / 3, a / 3))
    g.side(O, Pp, f'{b:g} mm', away=(b / 3, a / 3))
    alt1 = f'A right-angled triangle with shorter sides {a:g} mm (vertical) and {b:g} mm (horizontal).'
    f1 = F(g.save(), alt=alt1, na=True, after='Here is a right-angled triangle')
    # shape
    hyp = math.hypot(a, b)
    u = np.array([b, -a]) / hyp
    n = np.array([a, b]) / hyp
    Tt = np.array(T, float)
    Qp = Tt + b * u
    R = Qp + a * n
    pts = [O, Pp, tuple(Qp), tuple(R), T]
    g2 = fl.Geo(-1, R[0] + 1, -1, R[1] + 1, scale=sc)
    g2.poly(pts, fill=fl.SHADE)
    g2.seg(T, tuple(Qp), lw=fl.LW_THIN)
    g2.right_angle(O, Pp, T, px=9)
    g2.right_angle(tuple(Qp), T, tuple(R), px=9)
    alt2 = ('A shaded shape made from two copies of the triangle. The first triangle has its vertical short side on the left and its '
            'long short side along the bottom. The second triangle sits on its hypotenuse, with its long short side along the '
            'hypotenuse starting at the top, and its other short side at right angles to the hypotenuse.')
    f2 = F(g2.save(), alt=alt2, na=True, after='The second triangle sits')
    return [f1, f2]


# ───────────────────────── 2H Q09: box plots ─────────────────────────

@fig(P + '2H_Q09_U01', P + '2H_Q09_U02')
def doctor_box(sh, k):
    vals = nums(sh['question_text'], r'Shortest ([\d.]+), lower quartile ([\d.]+), median ([\d.]+), upper quartile ([\d.]+), longest ([\d.]+)')
    mx = 200 if vals[4] <= 200 else 260
    img = fl.box_plot(0, mx, 20, 'Waiting time (minutes)', boxes=[('', tuple(vals))], minor=5, width_px=520)
    return [F(img, alt=f'Box plot on a scale from 0 to {mx} minutes. Smallest value {vals[0]:g}, lower quartile {vals[1]:g}, median {vals[2]:g}, '
                       f'upper quartile {vals[3]:g}, largest value {vals[4]:g}.', after='The box plot shows')]


# ───────────────────────── 2H Q14: tangent and cyclic quadrilateral ─────────────────────────

@fig(P + '2H_Q14_U01')
def tangent_cyclic(sh, k):
    # One clear layout for every version, NOT drawn to scale (as on the paper): drawn to scale, A sits
    # almost on B in some versions, and the angles could be measured instead of worked out.
    t = sh['question_text']
    abd = float(re.search(r'Angle ABD = (\d+)°', t).group(1))
    pt = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    A, B, C, D = pt(192), pt(270), pt(25), pt(118)
    g = fl.Geo(-1.75, 1.75, -1.25, 1.2, scale=105)
    g.circle((0, 0), 1)
    g.poly([A, B, C, D])
    g.seg(B, D)
    S, T = (-1.55, -1), (1.55, -1)
    g.seg(S, T)
    g.label(B, 'B', direction='s', px=11)
    for P_, s_ in ((A, 'A'), (C, 'C'), (D, 'D')):
        g.label(P_, s_, away=(0, 0), px=12)
    g.text((S[0] - g.d(8), S[1]), 'S', ha='right')
    g.text((T[0] + g.d(8), T[1]), 'T', ha='left')
    g.angle(tuple(B), tuple(A), tuple(D), f'{abd:g}°', r_px=52, label_px=68)
    alt = (f'A circle with four points A, B, C and D on it forming quadrilateral ABCD, with the diagonal BD drawn. A straight line SBT '
           f'touches the circle at B, with S on the left (the side of A) and T on the right. Angle ABD is marked {abd:g}°.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────── 2H Q17: histogram ─────────────────────────

@fig(P + '2H_Q17_U01')
def histogram(sh, k):
    bars = sh['figures'][0]['bars']
    xmax = bars[-1]['to']
    ymax = math.ceil(max(b['frequency_density'] for b in bars) * 2 + 0.01) / 2
    ymax = max(ymax, 3.0)
    p = fl.Plot(0, xmax, 0, ymax, width_px=470, height_px=320)
    p.grid(10, 0.5, 5, 0.1)
    p.box_axes('Score', 'Frequency density', x_ticks=fl._steps(0, xmax, 10), y_ticks=fl._steps(0, ymax, 0.5))
    for b in bars:
        x0, x1, h = b['from'], b['to'], b['frequency_density']
        p.poly([(x0, 0), (x0, h), (x1, h), (x1, 0)], fill='white')
    desc = ', '.join(f'{b["from"]} to {b["to"]}: frequency density {b["frequency_density"]:g}' for b in bars)
    return [F(p.save(), alt=f'Histogram of scores. Horizontal axis: Score, 0 to {xmax}. Vertical axis: Frequency density, 0 to {ymax:g}. '
                            f'Bars: {desc}.', after='The histogram gives')]


# ───────────────────────── 2H Q18: sine and cosine graph ─────────────────────────

@fig(P + '2H_Q18_U01')
def trig(sh, k):
    fn = math.cos if 'y = cos' in sh['question_text'] else math.sin
    name = 'cosine' if fn is math.cos else 'sine'
    p = fl.Plot(0, 360, -1, 1, width_px=460, height_px=250)
    p.grid(90, 0.5, 10, 0.1)
    p.cross_axes(x_step=90, y_step=0.5, x_label='x', y_label='y')
    for t in p.ax.texts:
        x_, y_ = t.get_position()
        if t.get_va() == 'top' and t.get_ha() == 'center' and abs(y_ + p.px_y(5)) < 1e-6:
            t.set_position((x_, -1 - p.px_y(5)))
            p.line((x_, -1), (x_, -1 - p.px_y(3)), clip=False)
    p.fn(lambda x: fn(math.radians(x)), 0, 360)
    return [F(p.save(), alt=f'Graph of y = {name[:3]} x° for x from 0 to 360 on graph paper. x axis marked 0, 90, 180, 270, 360 and '
                            f'y axis from −1 to 1 in steps of 0.5. The curve is a smooth {name} wave.', after='Here is a graph of')]


# ───────────────────────── 2H Q18 U03: transformation of f(x) ─────────────────────────

@fig(P + '2H_Q18_U03')
def f_graph(sh, k):
    pts = sh['figures'][0]['points']
    p = fl.blank_grid(14, 6, unit_px=28, axes=(-9, 5, -3, 3))
    p.curve([a for a, b in pts], [b for a, b in pts])
    lab = {1: ((-4.0, 1.0), 'left'), 2: ((2.0, 0.6), 'left'), 3: ((-4.4, -1.8), 'right')}[k]
    (lx, ly), side = lab
    off = {1: (0.25, 0.25), 2: (0.2, 0.2), 3: (0, 0)}[k]
    p.text((lx + off[0], ly + off[1]), 'y = f(x)', ha='left' if side == 'left' else 'right', va='bottom')
    desc = ', '.join(f'({a:g}, {b:g})'.replace('-', '−') for a, b in pts)
    return [F(p.save(), alt=f'Coordinate grid, x from −9 to 5 and y from −3 to 3. The graph y = f(x) is drawn as straight lines joining {desc}.',
              after='Here is a graph of y = f(x)')]


# ───────────────────────── 3H Q01: scatter graphs ─────────────────────────

@fig(P + '3H_Q01_U01', P + '3H_Q01_U02')
def scatter(sh, k):
    spec = sh['figures'][0]
    pts = spec['points']
    cfg = {1: (10, 30, 5, 1, 0, 180, 20, 4), 2: (0, 11, 1, 0.2, 0, 18, 2, 0.4), 3: (0, 16, 2, 0.4, 0, 80, 10, 2)}[k]
    xmin, xmax, xs, xm, ymin, ymax, ys, ym = cfg
    xl = spec['x_label'].replace('(°C)', '(degrees Celsius)')
    p = paper(xmax, xs, xm, ymax, ys, ym, xl, spec['y_label'], w=460, h=340, xmin=xmin, ymin=ymin,
              x_ticks=fl._steps(xmin, xmax, xs if k != 2 else 1))
    p.points(pts)
    return [F(p.save(), alt=f'Scatter graph of {spec["y_label"]} against {spec["x_label"]} with {len(pts)} points plotted: ' +
                            ', '.join(f'({fmtn(a)}, {fmtn(b)})' for a, b in pts) + '.', after='The scatter graph shows')]


# ───────────────────────── 3H Q07: segment of a circle ─────────────────────────

@fig(P + '3H_Q07_U01')
def segment(sh, k):
    r = float(re.search(r'radius ([\d.]+) cm', sh['question_text']).group(1))
    R_ = 1.0
    g = fl.Geo(-0.3, 1.2, -0.25, 1.2, scale=190)
    O, Pp, Rr = (0, 0), (0, R_), (R_, 0)
    th = np.radians(np.linspace(0, 90, 80))
    arc = [(R_ * math.cos(t), R_ * math.sin(t)) for t in th]
    g.ax.add_patch(fl.Polygon(np.array(arc), closed=True, facecolor=fl.SHADE, edgecolor='none', zorder=1))
    g.sector(O, R_, 0, 90)
    g.seg(Pp, Rr)
    g.right_angle(O, Pp, Rr, px=11)
    g.label(O, 'O', direction='sw', px=10)
    g.label(Pp, 'P', direction='nw', px=10)
    g.label(Rr, 'R', direction='se', px=10)
    g.label((math.cos(math.pi / 4), math.sin(math.pi / 4)), 'Q', direction='ne', px=10)
    g.side(O, Pp, f'{r:g} cm', away=(0.5, 0.5))
    g.side(O, Rr, f'{r:g} cm', away=(0.5, 0.5))
    return [F(g.save(), alt=f'Quarter circle OPQR with centre O and radius {r:g} cm (OP = OR = {r:g} cm), angle POR = 90°. The chord PR is '
                            f'drawn and the segment between chord PR and arc PQR is shaded.', na=True)]


# ───────────────────────── 3H Q10: similar triangles ─────────────────────────

@fig(P + '3H_Q10_U01')
def tri_in_tri(sh, k):
    t = sh['question_text']
    ad = float(re.search(r'AD = ([\d.]+) cm', t).group(1))
    de = float(re.search(r'DE = ([\d.]+) cm', t).group(1))
    db = float(re.search(r'DB = ([\d.]+) cm', t).group(1))
    ab = ad + db
    eb = math.sqrt(db ** 2 - de ** 2)
    # fixed proportions, not to scale: to scale, CB could be measured off the drawing
    frac = db / ab
    cb = 4.0
    ac = 3.0
    frac = min(max(frac, 0.3), 0.55)
    Cc, Bb, Aa = np.array([0, 0.0]), np.array([cb, 0.0]), np.array([0, ac])
    Dd = Bb + (Aa - Bb) * frac
    Ee = np.array([Dd[0], 0.0])
    g = fl.Geo(-1, cb + 1.2, -1, ac + 1, scale=300 / cb)
    g.poly([Cc, Bb, Aa])
    g.seg(Dd, Ee)
    g.right_angle(Cc, Bb, Aa, px=9)
    g.right_angle(Ee, Bb, Dd, px=9)
    cen = np.array([cb / 2, ac / 3])
    g.label(Aa, 'A', direction='nw')
    g.label(Bb, 'B', direction='e')
    g.label(Cc, 'C', direction='sw')
    g.label(Dd, 'D', direction='ne', px=11)
    g.label(Ee, 'E', direction='s', px=11)
    g.side(Aa, Dd, f'{ad:g} cm', away=Cc)
    g.side(Dd, Bb, f'{db:g} cm', away=Cc)
    g.side(Dd, Ee, f'{de:g} cm', away=Bb)
    return [F(g.save(), alt=f'Right-angled triangle ACB with the right angle at C. D is on AB and E is on CB, with DE perpendicular to CB '
                            f'(right angle at E). AD = {ad:g} cm, DE = {de:g} cm and DB = {db:g} cm.', na=True)]


# ───────────────────────── 3H Q13: four rectangles ─────────────────────────

@fig(P + '3H_Q13_U01')
def rectangles(sh, k):
    t = sh['question_text']
    ax, ay = (float(v) for v in re.search(r'Point A has coordinates \(([\d.]+), ([\d.]+)\)', t).groups())
    bx, by = (float(v) for v in re.search(r'Point B has coordinates \(([\d.]+), ([\d.]+)\)', t).groups())
    dx, dy = bx - ax, by - ay
    L = (dx + dy) / 4
    W = (dy - dx) / 2
    rects = [(ax, ay, L, W), (ax + L - W, ay + W, W, L), (ax + L, ay + L, L, W), (ax + 2 * L - W, ay + L + W, W, L)]
    xmax, ymax = ax + 2 * L + 2.5, by + 2.5
    p = fl.Plot(0, xmax, 0, ymax, unit_px=min(14, 330 / ymax))
    p.sketch_axes('x', 'y')
    for (x0, y0, w, h) in rects:
        p.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)])
    p.dot((ax, ay), size=4)
    p.dot((bx, by), size=4)
    p.dot((ax + L, ay + W), size=4)
    p.text((ax, ay - p.px_y(7)), 'A', ha='center', va='top')
    p.text((bx - p.px_x(6), by + p.px_y(6)), 'B', ha='right', va='bottom')
    p.text((ax + L + p.px_x(7), ay + W - p.px_y(4)), 'C', ha='left', va='top')
    return [F(p.save(), alt='Four identical rectangles with sides parallel to the axes, drawn on x and y axes in a staircase from A upwards to B. '
                            'The first lies flat starting at A (its bottom left corner); the second stands upright on the right-hand end of '
                            'the first; the third lies flat to the right of the top of the second; the fourth stands upright on the '
                            'right-hand end of the third. B is the top left corner of the fourth rectangle and C is the top right corner of '
                            'the first.', na=True, after='The sides of the rectangles')]


# ───────────────────────── 3H Q15: volume against time ─────────────────────────

@fig(P + '3H_Q15_U01')
def volume_time(sh, k):
    t = sh['question_text']
    v0 = float(re.search(r'starts with ([\d.]+) litres', t).group(1))
    T = float(re.search(r'empty after ([\d.]+) seconds', t).group(1))
    cfg = {1: (10, 2, 10, 2, 80), 2: (10, 2, 20, 4, 100), 3: (5, 1, 10, 2, 50)}[k]
    xs, xm, ys, ym, ymax = cfg
    p = paper(T, xs, xm, ymax, ys, ym, 'Time (t seconds)', 'Volume (litres)', w=470, h=340)
    p.fn(lambda x: v0 * (1 - x / T) ** 2, 0, T)
    return [F(p.save(), alt=f'Graph of volume of water in litres against time t in seconds, on graph paper. The curve starts at (0, {v0:g}), '
                            f'decreases less and less steeply and reaches 0 at t = {T:g}. Horizontal axis 0 to {T:g}; vertical axis 0 to {ymax}.',
              after='The graph gives')]


# ───────────────────────── 3H Q21 / 2022 1H Q14: curves through points ─────────────────────────

def _curve_pts(sh, k, xmax, ymax_by_k, ystep, yminor, xl, yl, alt_intro, after):
    pts = sh['figures'][0]['points']
    ymax = ymax_by_k[k]
    p = paper(xmax, 1, 0.2, ymax, ystep[k], yminor[k], xl, yl, w=460, h=340)
    p.smooth([tuple(q) for q in pts])
    desc = ', '.join(f'({fmtn(a)}, {fmtn(b)})' for a, b in pts)
    return [F(p.save(), alt=f'{alt_intro} on graph paper, with a smooth curve through {desc}. Horizontal axis {xl}, 0 to {xmax}; '
                            f'vertical axis {yl}, 0 to {ymax}.', after=after)]


@fig(P + '3H_Q21_U01')
def speed_time_a(sh, k):
    return _curve_pts(sh, k, 5, {1: 14, 2: 10, 3: 18}, {1: 2, 2: 1, 3: 2}, {1: 0.5, 2: 0.2, 3: 0.5},
                      'Time (t seconds)', 'Speed (metres per second)', 'Speed-time graph', 'Here is a speed-time graph')


@fig(Q + '1H_Q14_U01')
def speed_time_b(sh, k):
    return _curve_pts(sh, k, 6, {1: 14, 2: 10, 3: 10}, {1: 2, 2: 2, 3: 2}, {1: 0.5, 2: 0.5, 3: 0.5},
                      'Time (t seconds)', 'Speed (metres per second)', 'Speed-time graph', 'Here is a speed-time graph')


# ───────────────────────── 2022 1H Q05: square and regular polygon ─────────────────────────

@fig(Q + '1H_Q05_U01')
def square_polygon(sh, k):
    n = {1: 6, 2: 8, 3: 5}[k]
    name = {6: 'regular hexagon', 8: 'regular octagon', 5: 'regular pentagon'}[n]
    ext = 360 / n
    Pp, Qq = np.array([0.0, 0.0]), np.array([0.0, 1.0])
    # polygon traversed Q -> P -> ... turning left
    verts = [Qq, Pp]
    dirn = np.array([0.0, -1.0])
    for _ in range(n - 2):
        a = math.radians(ext)
        dirn = np.array([dirn[0] * math.cos(a) - dirn[1] * math.sin(a), dirn[0] * math.sin(a) + dirn[1] * math.cos(a)])
        verts.append(verts[-1] + dirn)
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    g = fl.Geo(-1.35, max(xs) + 0.35, min(ys) - 0.3, max(ys) + 0.55, scale=85)
    g.poly([(-1, 0), (0, 0), (0, 1), (-1, 1)])
    g.poly(verts)
    # edge from Q into polygon (other than QP)
    e = verts[-1] - Qq
    g.angle(tuple(Qq), (-1, 1), tuple(Qq + e), 'x', r_px=24, label_px=36)
    return [F(g.save(), alt=f'A square on the left and a {name} on the right sharing one vertical side. At the top end of the shared side, the '
                            f'angle x lies outside both shapes, between the top side of the square and the adjacent side of the {name}.',
              na=True)]


# ───────────────────────── 2022 1H Q09: cube on cuboid ─────────────────────────

@fig(Q + '1H_Q09_U01')
def cube_on_cuboid(sh, k):
    t = sh['question_text']
    c = float(re.search(r'edges of length ([\d.]+) cm', t).group(1))
    l, d, h = (float(v) for v in re.search(r'dimensions ([\d.]+) cm by ([\d.]+) cm by ([\d.]+) cm', t).groups())
    pr = fl.Oblique(35, 0.55)
    g = fl.Geo(-2, l + d * 0.45 + 2, -1, h + c + d * 0.3 + 1.2, scale=250 / (l + 0.45 * d))
    Pc = fl.draw_cuboid(g, l, h, d, pr)
    cp = fl.cuboid_points(c, c, c, pr, origin=((l - c) / 2, h, (d - c) / 2))
    g.ax.add_patch(fl.Polygon(np.array([cp[q] for q in 'ABFGHD']), closed=True, facecolor='white', edgecolor='none', zorder=2.5))
    g.poly([cp['A'], cp['B'], cp['C'], cp['D']], zorder=3)
    g.path([cp['B'], cp['F'], cp['G'], cp['C']], zorder=3)
    g.path([cp['D'], cp['H'], cp['G']], zorder=3)
    g.side(Pc['A'], Pc['B'], f'{l:g} cm', away=Pc['H'])
    g.side(Pc['B'], Pc['F'], f'{d:g} cm', away=Pc['A'])
    g.side(Pc['A'], Pc['D'], f'{h:g} cm', away=Pc['B'])
    g.side(cp['A'], cp['D'], f'{c:g} cm', away=cp['B'], px=17)
    return [F(g.save(), alt=f'A solid made of a cube of edge {c:g} cm sitting on top of a cuboid. The cuboid is {l:g} cm long, {d:g} cm deep and '
                            f'{h:g} cm high; the cube sits on its {l:g} cm by {d:g} cm face.', na=True)]


# ───────────────────────── 2022 1H Q21: three circles ─────────────────────────

@fig(Q + '1H_Q21_U01')
def three_circles(sh, k):
    r = float(re.search(r'radius ([\d.]+) cm', sh['question_text']).group(1))
    R_ = 1.0
    g = fl.Geo(-2.25, 2.25, -1.25, 1.55, scale=78)
    ax = g.ax
    ax.add_patch(fl.Circle((0, 0), R_, facecolor=fl.SHADE, edgecolor='none', zorder=1))
    for cx in (-1, 1):
        ax.add_patch(fl.Circle((cx, 0), R_, facecolor='white', edgecolor='none', zorder=1.5))
    for cx in (-1, 0, 1):
        g.circle((cx, 0), R_, zorder=3)
    g.seg((-1, 0), (1, 0), lw=fl.LW_THIN)
    for cx, s in ((-1, 'A'), (0, 'B'), (1, 'C')):
        g.dot((cx, 0), size=3.4)
        if s == 'B':
            g.text((g.d(7), -g.d(9)), s, ha='left', va='top')
        else:
            g.text((cx + (-1 if s == 'A' else 1) * g.d(8), -g.d(2)), s, ha='right' if s == 'A' else 'left', va='center')
    g.text((-0.5, g.d(10)), f'{r:g} cm', va='bottom')
    g.text((0.5, g.d(10)), f'{r:g} cm', va='bottom')
    return [F(g.save(), alt=f'Three circles of radius {r:g} cm with centres A, B and C on a straight line, AB = BC = {r:g} cm. Each outer circle '
                            f'passes through the centre of the middle circle. The two parts of the middle circle (centre B) that are outside '
                            f'both outer circles, one above and one below the line, are shaded.', na=True)]


# ───────────────────────── 2022 2H Q02: shapes on a grid ─────────────────────────

@fig(Q + '2H_Q02_U01')
def shapes_grid(sh, k):
    p = fl.blank_grid(12, 12, unit_px=27, axes=(-6, 6, -6, 6))
    desc = []
    for s in sh['figures'][0]['shapes']:
        v = s['vertices']
        p.poly([tuple(q) for q in v], lw=fl.LW)
        cx = sum(q[0] for q in v) / len(v)
        cy = sum(q[1] for q in v) / len(v)
        pos = {(1, 'T'): (1.8, 0.8), (2, 'T'): (2.2, -1.5)}.get((k, s['label']), (cx, cy))
        p.text(pos, s['label'])
        desc.append(f'shape {s["label"]} with vertices ' + ', '.join(f'({a}, {b})'.replace('-', '−') for a, b in v))
    return [F(p.save(), alt='Coordinate grid with x and y from −6 to 6, 1 unit per square, showing ' + ' and '.join(desc) + '.',
              after='Describe fully') if False else
            F(p.save(), alt='Coordinate grid with x and y from −6 to 6, 1 unit per square, showing ' + ' and '.join(desc) + '.')]


# ───────────────────────── 2022 2H Q10: blank box plot grid ─────────────────────────

@fig(Q + '2H_Q10_U02')
def blank_box(sh, k):
    mx = {1: 350, 2: 400, 3: 350}[k]
    img = fl.box_plot(0, mx, 50, 'Sales (£000s)', boxes=[], minor=10, width_px=500)
    return [F(img, alt=f'Blank grid for a box plot. Horizontal axis: Sales (£000s), from 0 to {mx} in steps of 50, with smaller squares of 10.',
              after='On the grid')]

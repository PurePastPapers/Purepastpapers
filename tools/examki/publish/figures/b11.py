"""Batch b11: 9MA0 June 2023 (Papers 1, 31, 32) and June 2025 (Papers 1, 2) diagrams."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

G = 9.8


def _num(s):
    return float(s.replace('−', '-'))


def _placeholder(sh):
    m = re.search(r'^\[(.*)\]\s*$', sh['question_text'], re.M)
    return m.group(1) if m else ''


def _fmt(v):
    return fl._fmt(v)


# ───────────────────────── 2023 Paper 1 Q11: log₁₀ V against t ─────────────────────────

@fig('EDX_9MA0_2023_JUNE_01_Q11_U01', 'EDX_9MA0_2023_JUNE_01_Q11_U02')
def log_line(sh, k):
    m = re.search(r'passes through the points \(([\d.]+), ([\d.]+)\) and \(([\d.]+), ([\d.]+)\)', sh['question_text'])
    t0, y0, t1, y1 = (float(m.group(i)) for i in range(1, 5))
    up = y1 > y0
    # a sketch: the intercept is drawn well up the axis and the gradient exaggerated
    p = fl.Plot(-0.10, 1.12, -0.08, 1.12, width_px=400, height_px=270)
    p.sketch_axes(x_label='t', y_label='log₁₀ V')
    ya = 0.50 if up else 0.78
    xb = 0.62
    yb = ya + (0.24 if up else -0.26)
    slope = (yb - ya) / xb
    xe = 1.02
    p.line((0, ya), (xe, ya + slope * xe))
    p.dot((0, ya))
    p.dot((xb, yb))
    p.text((-p.px_x(7), ya), f'(0, {_fmt(y0)})', ha='right', va='center')
    if up:
        p.text((xb + p.px_x(4), yb - p.px_y(8)), f'({_fmt(t1)}, {_fmt(y1)})', ha='left', va='top')
    else:
        p.text((xb + p.px_x(2), yb + p.px_y(9)), f'({_fmt(t1)}, {_fmt(y1)})', ha='left', va='bottom')
    trend = 'rising' if up else 'falling'
    return [F(p.save(), caption='Figure 2',
              alt=f'Figure 2: sketch of a straight line graph of log₁₀ V (vertical axis) against t (horizontal axis), with origin O. '
                  f'The line starts on the vertical axis at the point (0, {_fmt(y0)}) and is {trend}, passing through the marked '
                  f'point ({_fmt(t1)}, {_fmt(y1)}).')]


# ───────────────────────── 2023 Paper 31 Q01: Venn diagram, A and C disjoint ─────────────────────────

@fig('EDX_9MA0_2023_JUNE_31_Q01_U01', 'EDX_9MA0_2023_JUNE_31_Q01_U02', 'EDX_9MA0_2023_JUNE_31_Q01_U03')
def venn_chain(sh, k):
    ph = _placeholder(sh)
    val = {}
    for key, pat in (('A', r'A only: ([^;\]]+)'), ('AB', r'A ∩ B: ([^;\]]+)'), ('B', r'B only: ([^;\]]+)'),
                     ('BC', r'B ∩ C: ([^;\]]+)'), ('C', r'C only: ([^;\]]+)'), ('out', r'outside all three: ([^;\]]+)')):
        val[key] = re.search(pat, ph).group(1).strip()
    W, H = 10.0, 5.4
    g = fl.Geo(0, W, 0, H, scale=46)
    g.poly([(0, 0), (W, 0), (W, H), (0, H)])
    r, cy = 1.85, 2.6
    ca, cb, cc = (2.5, cy), (5.0, cy), (7.5, cy)
    for c in (ca, cb, cc):
        g.circle(c, r)
    g.text((ca[0] - r * 0.78, cy + r * 0.86), 'A', ha='right', va='bottom')
    g.text((cb[0], cy + r + 0.12), 'B', ha='center', va='bottom')
    g.text((cc[0] + r * 0.78, cy + r * 0.86), 'C', ha='left', va='bottom')
    pos = {'A': (1.85, cy), 'AB': (3.75, cy), 'B': (5.0, cy), 'BC': (6.25, cy), 'C': (8.15, cy), 'out': (9.2, 0.55)}
    for key, (x, y) in pos.items():
        g.text((x, y), val[key])
    return [F(g.save(),
              alt=f'Venn diagram in a rectangle with three circles A, B and C in a row. A and C do not overlap; B overlaps both. '
                  f'A only: {val["A"]}; A and B: {val["AB"]}; B only: {val["B"]}; B and C: {val["BC"]}; C only: {val["C"]}; '
                  f'outside all three circles: {val["out"]}.')]


# ───────────────────────── 2023 Paper 31 Q06: histogram ─────────────────────────

HIST_X = {
    'EDX_9MA0_2023_JUNE_31_Q06_U01': {1: 'Time (minutes)', 2: 'Time (minutes)', 3: 'Time (days)'},
    'EDX_9MA0_2023_JUNE_31_Q06_U02': {1: 'Time (minutes)', 2: 'Reaction time (tenths of a second)', 3: 'Time (days)'},
}


def _grid_steps(values, top_guess, height_px):
    """y major and minor steps: values should sit on minor lines; minor squares at least ~4.5 px."""
    best = None
    for major in (0.25, 0.5, 1, 2, 5, 10, 20, 25, 50):
        for n in (5, 10):
            minor = major / n
            top = math.ceil(top_guess / major - 1e-9) * major
            if top / major > 9 or top / major < 3:
                continue
            px = height_px * minor / top
            if px < 4.5:
                continue
            exact = all(abs(v / minor - round(v / minor)) < 1e-6 for v in values)
            score = (exact, n == 5, -top / major)
            if best is None or score > best[0]:
                best = (score, major, minor, top)
    return best[1], best[2], best[3]


@fig('EDX_9MA0_2023_JUNE_31_Q06_U01', 'EDX_9MA0_2023_JUNE_31_Q06_U02')
def histogram(sh, k):
    ph = _placeholder(sh)
    bars = [(float(a), float(b), float(d)) for a, b, d in re.findall(r'([\d.]+)–([\d.]+): frequency density ([\d.]+)', ph)]
    uid = re.sub(r'_S\d+$', '', sh['shadow_id'])
    xlab = HIST_X[uid][k]
    x0, x1 = bars[0][0], bars[-1][1]
    widths = sorted({round(b - a, 9) for a, b, _ in bars})
    xmaj = widths[0]
    xminor = xmaj / 5 if (xmaj / 5) * 480 / (x1 - x0) >= 4.5 else xmaj / 2
    fds = [d for _, _, d in bars]
    H = 300
    ymaj, ymin_, ytop = _grid_steps(fds, max(fds) * 1.08, H)
    Wpx = min(500, max(380, 60 * (x1 - x0) / xmaj))
    p = fl.Plot(x0, x1, 0, ytop, width_px=Wpx, height_px=H)
    p.grid(xmaj, ymaj, xminor, ymin_)
    yt = fl._steps(0, ytop, ymaj)
    p.box_axes('', '', x_ticks=fl._steps(x0, x1, xmaj), y_ticks=yt)
    for a, b, d in bars:
        p.poly([(a, 0), (a, d), (b, d), (b, 0)], closed=False, lw=fl.LW)
    p.text(((x0 + x1) / 2, -p.px_y(26)), xlab, va='top', raw=True)
    longest = max(len(_fmt(y)) for y in yt)
    p.text((x0 - p.px_x(14 + 7 * longest), ytop / 2), 'Frequency density', ha='right', rotation=90, raw=True)
    desc = '; '.join(f'{_fmt(a)} to {_fmt(b)}: {_fmt(d)}' for a, b, d in bars)
    return [F(p.save(),
              alt=f'Histogram on graph paper. Horizontal axis: {xlab}, from {_fmt(x0)} to {_fmt(x1)}. Vertical axis: frequency density, '
                  f'from 0 to {_fmt(ytop)}. Bars (class: frequency density): {desc}.')]


# ───────────────────────── 2023 Paper 32 Q02: particle pulled on a rough plane ─────────────────────────

@fig('EDX_9MA0_2023_JUNE_32_Q02_U01')
def pulled_particle(sh, k):
    force = re.search(r'horizontal force of magnitude (\d+) N', sh['question_text']).group(1)
    g = fl.Geo(-3.2, 3.6, -0.4, 1.6, scale=48)
    g.seg((-3.0, 0), (3.0, 0))
    s = 0.9
    g.poly([(-s / 2, 0), (s / 2, 0), (s / 2, s), (-s / 2, s)])
    g.text((0, s / 2), 'P')
    g.arrow((s / 2, s / 2), (2.3, s / 2))
    g.text((2.3 + g.d(6), s / 2), f'{force} N', ha='left')
    g.arrow((-s / 2, 0.16), (-2.1, 0.16))
    g.text((-2.1 - g.d(6), 0.16), 'F', ha='right')
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: a particle P drawn as a small block on a horizontal line representing the rough plane. '
                  f'A horizontal arrow to the right labelled {force} N pulls P; a horizontal arrow to the left along the plane '
                  f'is labelled F (the friction).')]


# ───────────────────────── 2023 Paper 32 Q05: projectile through A ─────────────────────────

@fig('EDX_9MA0_2023_JUNE_32_Q05_U01', 'EDX_9MA0_2023_JUNE_32_Q05_U02', 'EDX_9MA0_2023_JUNE_32_Q05_U03',
     'EDX_9MA0_2023_JUNE_32_Q05_U04')
def projectile(sh, k):
    q = sh['question_text']
    u = float(re.search(r'with speed (\d+) m s⁻¹', q).group(1))
    m = re.search(r'A is (\d+) m horizontally and (\d+) m vertically', q)
    X, Y = float(m.group(1)), float(m.group(2))
    obj = re.search(r'path of the (\w+)', _placeholder(sh))
    obj = obj.group(1) if obj else 'object'
    # tan α from c tan²α − X tan α + (Y + c) = 0, c = gX²/(2u²): draw the smaller root (both are valid)
    c = G * X * X / (2 * u * u)
    disc = X * X - 4 * c * (Y + c)
    tan_a = (X - math.sqrt(disc)) / (2 * c)
    a = math.atan(tan_a)
    R = u * u * math.sin(2 * a) / G
    Hmax = (u * math.sin(a)) ** 2 / (2 * G)
    span = max(R, X) * 1.12
    sc = 420 / span
    g = fl.Geo(-0.10 * span, span, -0.16 * span * 0.6, Hmax * 1.18, scale=sc)
    g.seg((-0.06 * span, 0), (span * 0.98, 0))
    xs = np.linspace(0, R, 300)
    ys = xs * math.tan(a) - G * xs ** 2 / (2 * u * u * math.cos(a) ** 2)
    g.ax.plot(xs, ys, color=fl.INK, lw=fl.LW, clip_on=False)
    O = np.array([0.0, 0.0])
    A = np.array([X, Y])
    g.dot(A, size=3.6)
    g.label(O, 'O', direction='sw', px=9)
    # A: label on the outer side of the path
    slope = math.tan(a) - G * X / (u * u * math.cos(a) ** 2)
    nrm = np.array([-slope, 1.0]) / math.hypot(slope, 1)
    g.text(A + nrm * g.d(13), 'A', ha='center', va='center')
    # height of A
    F_ = np.array([X, 0.0])
    g.seg(A, F_, dashed=True, lw=fl.LW_THIN)
    g.text((X + g.d(6), Y / 2), f'{_fmt(Y)} m', ha='left')
    # horizontal distance under the ground line
    yb = -g.d(16)
    g.arrow((0, yb), (X, yb), lw=fl.LW_THIN, head=8, both=True)
    g.seg((X, -g.d(4)), (X, yb - g.d(5)), lw=fl.LW_THIN)
    g.seg((0, -g.d(4)), (0, yb - g.d(5)), lw=fl.LW_THIN)
    g.text((X / 2, yb - g.d(5)), f'{_fmt(X)} m', va='top')
    # initial velocity and the angle α
    L = g.d(70)
    tip = O + L * np.array([math.cos(a), math.sin(a)])
    g.arrow(O, tip, head=10)
    g.text(tip + np.array([-g.d(6), g.d(2)]), rf'{_fmt(u)} m s$^{{-1}}$', ha='right', va='bottom', raw=True)
    g.angle(O, (1, 0), tip, 'α', r_px=24)
    return [F(g.save(), caption='Figure 2',
              alt=f'Figure 2: the path of the {obj}, a parabola starting at O on horizontal ground. At O an arrow along the path is '
                  f'labelled {_fmt(u)} m s⁻¹ and the angle between this arrow and the ground is marked α. The path passes through the '
                  f'point A; a dashed vertical line from A to the ground is labelled {_fmt(Y)} m, and the horizontal distance from O '
                  f'to the foot of this line is labelled {_fmt(X)} m. The path then comes back down to the ground.')]


# ───────────────────────── 2023 Paper 32 Q06: rod against a wall ─────────────────────────

ROD = {
    1: dict(ends=('C', 'D'), tan=1.5, particle=('D', 1.0)),
    2: dict(ends=('P', 'Q'), tan=1.25, particle=('R', 0.5)),
    3: dict(ends=('E', 'H'), tan=5 / 3, particle=('K', 0.75)),
}


@fig('EDX_9MA0_2023_JUNE_32_Q06_U01', 'EDX_9MA0_2023_JUNE_32_Q06_U02', 'EDX_9MA0_2023_JUNE_32_Q06_U03',
     'EDX_9MA0_2023_JUNE_32_Q06_U04')
def rod_wall(sh, k):
    d = ROD[k]
    low, high = d['ends']
    th = math.atan(d['tan'])
    L = 6.0
    wx = 0.0
    Cg = np.array([wx + L * math.cos(th), 0.0])
    Dw = np.array([wx, L * math.sin(th)])
    g = fl.Geo(-1.0, Cg[0] + 1.6, -0.5, Dw[1] + 0.9, scale=44)
    g.seg((wx, -0.0), (wx, Dw[1] + 0.7))
    g.seg((wx, 0), (Cg[0] + 1.4, 0))
    g.seg(Cg, Dw, lw=2.6)
    g.angle(Cg, (wx, 0), Dw, 'θ', r_px=26)
    g.label(Cg, low, direction='se', px=9)
    g.label(Dw, high, direction=(0.9, 0.45), px=13)
    name, frac = d['particle']
    Ppos = Cg + frac * (Dw - Cg)
    g.dot(Ppos, size=6.5)
    if name != high:
        g.label(Ppos, name, direction=(0.55, 0.83), px=11)
    where = {1.0: f'at the end {high}', 0.5: f'at the midpoint {name} of the rod', 0.75: f'at the point {name}, three quarters of the way from {low} to {high}'}[frac]
    return [F(g.save(), caption='Figure 3',
              alt=f'Figure 3: a rod {low}{high} resting with end {low} on horizontal ground and end {high} against a vertical wall to the '
                  f'left of {low}. The angle between the rod and the ground at {low} is marked θ. A particle, shown as a dot, is attached '
                  f'{where}.')]


# ───────────────────────── 2025 Paper 1 Q07: quartic with maxima on the x-axis ─────────────────────────

QUARTIC = {1: (-2, -2, 4), 2: (-4, -3, 1), 3: (-1, 1, 7)}   # f(x) = A (x − p)² (x − q)²


@fig('EDX_9MA0_2025_JUNE_01_Q07_U01', 'EDX_9MA0_2025_JUNE_01_Q07_U02')
def quartic(sh, k):
    A, p_, q_ = QUARTIC[k]
    f = lambda x: A * (x - p_) ** 2 * (x - q_) ** 2
    mid = (p_ + q_) / 2
    fmin = f(mid)
    yint = f(0)
    assert f'(0, {_fmt(yint)})' in sh['question_text']
    low = 1.3 * fmin
    # x where f = low on each side
    half = (q_ - p_) / 2
    w = math.sqrt(half ** 2 + math.sqrt(low / A))
    xl, xr = mid - w, mid + w
    xmin = min(xl, -0.06 * (xr - xl)) - 0.08 * (xr - xl)
    xmax = xr + 0.08 * (xr - xl)
    ytop = -0.2 * fmin
    pl = fl.Plot(xmin, xmax, low * 1.05, ytop, width_px=420, height_px=300)
    pl.sketch_axes(x_label='x', y_label='y', o_pos='nw' if 0 < p_ else 'sw')
    pl.fn(f, xl, xr)
    pl.dot((p_, 0), size=3)
    pl.dot((q_, 0), size=3)
    pl.text((p_, pl.px_y(7)), f'({_fmt(p_)}, 0)', va='bottom', ha='center' if abs(p_) > 0.12 * (xmax - xmin) else 'left')
    pl.text((q_, pl.px_y(7)), f'({_fmt(q_)}, 0)', va='bottom')
    pl.dot((0, yint), size=3)
    side_right = p_ < 0 < q_ and k != 1
    if side_right:
        # y-axis between the maxima: label to the right of the axis, under the curve's rising branch
        pl.text((pl.px_x(7), yint - pl.px_y(4)), f'(0, {_fmt(yint)})', ha='left', va='top')
    elif p_ < 0 < q_:
        pl.text((-pl.px_x(7), yint - pl.px_y(4)), f'(0, {_fmt(yint)})', ha='right', va='top')
    else:
        pl.text((-pl.px_x(7), yint + pl.px_y(3)), f'(0, {_fmt(yint)})', ha='right', va='bottom')
    # C beside the right-hand branch
    xc = xr - 0.03 * (xr - xl)
    pl.text((xc + pl.px_x(8), f(xc)), 'C', ha='left', va='center')
    return [F(pl.save(), caption='Figure 1',
              alt=f'Figure 1: sketch of the curve C, y = f(x), on x and y axes with origin O. The curve comes up from below on the left, '
                  f'touches the x-axis at the maximum point ({_fmt(p_)}, 0), falls to a minimum, rises to touch the x-axis again at the '
                  f'maximum point ({_fmt(q_)}, 0), then falls away. It crosses the y-axis at (0, {_fmt(yint)}).')]


# ───────────────────────── 2025 Paper 1 Q09: speed-time graph ─────────────────────────

@fig('EDX_9MA0_2025_JUNE_01_Q09_U01', 'EDX_9MA0_2025_JUNE_01_Q09_U02', 'EDX_9MA0_2025_JUNE_01_Q09_U03')
def speed_time(sh, k):
    m = re.search(r'v = (\d+)t − t e\^\(([\d.]+)t\)', sh['question_text'])
    a, b = float(m.group(1)), float(m.group(2))
    T = math.log(a) / b
    v = lambda t: a * t - t * math.exp(b * t)
    vmax = max(v(T * i / 400) for i in range(401))
    p = fl.Plot(-0.06 * T, T * 1.14, -0.12 * vmax, vmax * 1.2, width_px=400, height_px=250)
    p.sketch_axes(x_label='t', y_label='v')
    p.fn(v, 0, T)
    p.line((T, 0), (T, p.px_y(4)), lw=fl.LW_THIN)
    p.text((T, -p.px_y(6)), 'T', va='top')
    return [F(p.save(), caption='Figure 2',
              alt='Figure 2: sketch of the speed-time graph, v against t, with origin O. The curve starts at O, rises to a maximum '
                  'and falls back to the t-axis at t = T.')]


# ───────────────────────── 2025 Paper 1 Q12: rational curve and line ─────────────────────────

RATIONAL = {
    1: dict(f=lambda x: 15 * x / ((x + 2) * (x - 4)), asy=(-2, 4), m=1, c=-5, xr=(-8, 11.5), yr=(-15, 11)),
    2: dict(f=lambda x: 8 * x / ((3 * x + 5) * (x - 4)), asy=(-5 / 3, 4), m=1, c=-3, xr=(-7.5, 9), yr=(-9.5, 8)),
    3: dict(f=lambda x: 12 * x / ((x + 5) * (x - 3)), asy=(-5, 3), m=3, c=-12, xr=(-10, 8.5), yr=(-34, 16)),
}


@fig('EDX_9MA0_2025_JUNE_01_Q12_U01')
def rational(sh, k):
    d = RATIONAL[k]
    f, m, c = d['f'], d['m'], d['c']
    (x0, x1), (y0, y1) = d['xr'], d['yr']
    # intersections: f(x) = mx + c; Q is the smallest root
    xs = np.linspace(x0, x1, 40001)
    with np.errstate(all='ignore'):
        h = np.array([f(x) for x in xs]) - (m * xs + c)
    roots = []
    for i in range(len(xs) - 1):
        if np.isfinite(h[i]) and np.isfinite(h[i + 1]) and h[i] * h[i + 1] < 0 and abs(h[i] - h[i + 1]) < 50:
            roots.append((xs[i] + xs[i + 1]) / 2)
    xq = min(roots)
    yq = m * xq + c
    p = fl.Plot(x0, x1, y0, y1, width_px=430, height_px=330)
    p.sketch_axes(x_label='x', y_label='y', o_pos='sw')
    for a in d['asy']:
        p.line((a, y0), (a, y1), dashed=True, lw=fl.LW_THIN)
    a1, a2 = d['asy']
    eps = 1e-3
    p.fn(f, x0, a1 - eps, n=1500)
    p.fn(f, a1 + eps, a2 - eps, n=1500)
    p.fn(f, a2 + eps, x1, n=1500)
    # line l between the frame edges
    lx0 = max(x0, (y0 - c) / m)
    lx1 = min(x1, (y1 - c) / m)
    p.line((lx0, m * lx0 + c), (lx1, m * lx1 + c))
    p.dot((xq, yq), size=3.4)
    p.text((xq - p.px_x(8), yq + p.px_y(2)), 'Q', ha='right', va='bottom')
    # labels: l near its upper end, C on the right-hand branch
    lxl = lx1 - p.px_x(18)
    p.text((lxl + p.px_x(9), m * lxl + c - p.px_y(12)), 'l', ha='left', va='center')   # below the line, clear of its end
    xc = a2 + 0.55 * (x1 - a2)
    p.text((xc + p.px_x(2), f(xc) + p.px_y(8)), 'C', ha='left', va='bottom')
    return [F(p.save(), caption='Figure 3',
              alt=f'Figure 3: sketch of the curve C and the straight line l on x and y axes with origin O. C has three branches separated '
                  f'by dashed vertical asymptotes at x = {_fmt(round(a1, 3)) if k != 2 else "−5/3"} and x = {_fmt(a2)}: on the left a branch '
                  f'below the x-axis falling to minus infinity, in the middle a decreasing branch through O, and on the right a branch above '
                  f'the x-axis decreasing towards it. The line l has positive gradient and crosses each branch; the point Q, where l meets '
                  f'the left-hand branch, is marked.')]


# ───────────────────────── 2025 Paper 1 Q15: sector joined to a rectangle ─────────────────────────

@fig('EDX_9MA0_2025_JUNE_01_Q15_U01')
def stage(sh, k):
    frac = re.search(r'are r metres and \(1/(\d+)\)r metres', sh['question_text']).group(1)
    wr = 1 / float(frac)
    r = 5.0
    th = 1.15  # θ is not fixed by the question (r varies); drawn at about 66°
    O = np.array([0.0, 0.0])
    B = np.array([r, 0.0])
    A = r * np.array([math.cos(th), math.sin(th)])
    w = r * wr
    C = np.array([r, -w])
    D = np.array([0.0, -w])
    g = fl.Geo(-0.8, r + 0.8, -w - 0.7, r * math.sin(th) + 0.7, scale=56)
    ts = np.linspace(0, th, 200)
    arc = np.c_[r * np.cos(ts), r * np.sin(ts)]
    outline = np.vstack([[D, C, B], arc, [A, O]])
    g.poly(outline)
    g.seg(O, B)
    g.angle(O, B, A, 'θ', r_px=24)
    g.label(O, 'O', direction='w', px=9)
    g.label(A, 'A', direction=(math.cos(th), math.sin(th)), px=10)
    g.label(B, 'B', direction='e', px=9)
    g.label(C, 'C', direction='se', px=8)
    g.label(D, 'D', direction='sw', px=8)
    g.side(O, A, 'r', away=B, px=8)
    return [F(g.save(), caption='Figure 4',
              alt=f'Figure 4: plan view of the stage. A sector AOB of a circle, centre O, radius r (marked on OA), with angle AOB marked θ, '
                  f'is joined along OB to a rectangle OBCD below it. OB is the length of the rectangle and BC (= OD) its width. The outline '
                  f'is the arc AB and the straight edges BC, CD, DO and OA.')]


# ───────────────────────── 2025 Paper 1 Q16: curve and shaded region R ─────────────────────────

REGION = {
    1: dict(a=3, lo=1.5, hi=3 * math.sqrt(3) / 2, lo_s='3/2', hi_s=r'$\dfrac{3\sqrt{3}}{2}$', lo_raw=False, hi_raw=True,
            lo_alt='3/2', hi_alt='3√3/2'),
    2: dict(a=2, lo=math.sqrt(2), hi=math.sqrt(3), lo_s='√2', hi_s='√3', lo_raw=False, hi_raw=False, lo_alt='√2', hi_alt='√3'),
    3: dict(a=5, lo=2.5, hi=5 / math.sqrt(2), lo_s='5/2', hi_s=r'$\dfrac{5}{\sqrt{2}}$', lo_raw=False, hi_raw=True,
            lo_alt='5/2', hi_alt='5/√2'),
}


@fig('EDX_9MA0_2025_JUNE_01_Q16_U01')
def region_R(sh, k):
    d = REGION[k]
    a = d['a']
    f = lambda x: 1 / (x * x * math.sqrt(a * a - x * x))
    ymin = f(a * math.sqrt(2 / 3))
    ytop = ymin * 5.2
    p = fl.Plot(-0.08 * a, a * 1.18, -0.9 * ymin, ytop, width_px=400, height_px=290)
    lo, hi = d['lo'], d['hi']
    xs = np.linspace(lo, hi, 200)
    p.shade(np.vstack([[(lo, 0)], np.c_[xs, [f(x) for x in xs]], [(hi, 0)]]))
    p.sketch_axes(x_label='x', y_label='y', o_pos='sw')
    # curve inside the frame
    xl = 1 / math.sqrt(ytop * a) * 0.98
    p.fn(f, xl * 0.97, a - 1e-6, n=3000)
    p.line((a, 0), (a, ytop), dashed=True, lw=fl.LW_THIN)
    p.line((lo, 0), (lo, f(lo)))
    p.line((hi, 0), (hi, f(hi)))
    p.text(((lo + hi) / 2, f((lo + hi) / 2) * 0.42), 'R')
    p.text((lo, -p.px_y(5)), d['lo_s'], va='top', raw=d['lo_raw'])
    p.text((hi, -p.px_y(5)), d['hi_s'], va='top', raw=d['hi_raw'])
    p.text((a + p.px_x(4), -p.px_y(5)), str(a), va='top', ha='left')
    xc = xl * 1.35               # keep the C label beside the curve, inside the frame
    p.text((xc + p.px_x(7), f(xc)), 'C', ha='left', va='bottom')
    return [F(p.save(), caption='Figure 5',
              alt=f'Figure 5: sketch of the curve C for 0 < x < {a}, on x and y axes with origin O. The curve comes down from high up '
                  f'near the y-axis, has a minimum above the x-axis, and rises steeply towards the dashed vertical line x = {a}. '
                  f'The region R, shaded, lies between the curve and the x-axis from the line x = {d["lo_alt"]} to the line x = {d["hi_alt"]}.')]


# ───────────────────────── 2025 Paper 2 Q04: sector ABC inside triangle ABD ─────────────────────────

@fig('EDX_9MA0_2025_JUNE_02_Q04_U01')
def sector_triangle(sh, k):
    q = sh['question_text']
    AD = float(re.search(r'AD = ([\d.]+) cm', q).group(1))
    BD = float(re.search(r'BD = ([\d.]+) cm', q).group(1))
    BA = float(re.search(r'BA = BC = ([\d.]+) cm', q).group(1))
    ang = math.acos((BA ** 2 + BD ** 2 - AD ** 2) / (2 * BA * BD))
    s = 9.0 / BD
    B = np.array([0.0, 0.0])
    D = np.array([BD * s, 0.0])
    C = np.array([BA * s, 0.0])
    A = BA * s * np.array([math.cos(ang), math.sin(ang)])
    ts = np.linspace(0, ang, 120)
    arc = np.c_[BA * s * np.cos(ts), BA * s * np.sin(ts)]
    g = fl.Geo(-0.8, D[0] + 0.8, -0.7, A[1] + 0.8, scale=46)
    g.poly(np.vstack([[C, D, A], arc[::-1][:-1]]), fill=fl.SHADE, lw=0.01, color='white', zorder=1)
    g.poly([B, D, A])
    g.path(arc)
    g.label(A, 'A', direction='n', px=9)
    g.label(B, 'B', direction='w', px=9)
    g.label(C, 'C', direction='s', px=10)
    g.label(D, 'D', direction='e', px=9)
    M = (C + D + A) / 3
    g.text(M + np.array([0.15, -0.05]), 'R')
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: triangle ABD with base BD. Inside it is the sector ABC of a circle with centre B, radius BA = BC, with C on BD. '
                  f'The region R, bounded by the line CD, the line DA and the arc AC, is shaded.')]


# ───────────────────────── 2025 Paper 2 Q12: modulus graph ─────────────────────────

@fig('EDX_9MA0_2025_JUNE_02_Q12_U01', 'EDX_9MA0_2025_JUNE_02_Q12_U02', 'EDX_9MA0_2025_JUNE_02_Q12_U03')
def modulus(sh, k):
    m = re.search(r'f\(x\) = (\d+)\|x − (\d+)\| − (\d+)', sh['question_text'])
    a, h, c = (float(m.group(i)) for i in range(1, 4))
    f = lambda x: a * abs(x - h) - c
    xl, xr = -0.35 * h, 2 * h + 0.35 * h
    ytop = max(f(xl), f(xr))
    p = fl.Plot(-0.5 * h, 2.5 * h, -c * 1.6, ytop * 1.08, width_px=380, height_px=290)
    p.sketch_axes(x_label='x', y_label='y', o_pos='sw')
    p.curve([xl, h, xr], [f(xl), -c, f(xr)])
    return [F(p.save(), caption='Figure 3',
              alt='Figure 3: sketch of the graph y = f(x) on x and y axes with origin O: a V shape whose vertex lies below the x-axis '
                  'to the right of the y-axis. The graph crosses the positive y-axis and crosses the positive x-axis twice.')]


# ───────────────────────── 2025 Paper 2 Q14: trapezium ABCD ─────────────────────────

TRAP = {1: 3 / 4, 2: 1 / 2, 3: 5 / 6}   # AD = λ BC, from AD = AB + BD in each shadow


@fig('EDX_9MA0_2025_JUNE_02_Q14_U01')
def trapezium(sh, k):
    lam = TRAP[k]
    BCl = 8.0
    h = 3.6
    B = np.array([0.0, 0.0])
    C = np.array([BCl, 0.0])
    ADl = lam * BCl
    xa = (BCl - ADl) / 2 - 0.5
    A = np.array([xa, h])
    D = np.array([xa + ADl, h])
    g = fl.Geo(-0.8, BCl + 0.8, -0.7, h + 0.7, scale=46)
    g.poly([A, B, C, D])
    g.seg(B, D)
    g.parallel(A, D, 1)
    g.parallel(B, C, 1)
    g.label(A, 'A', direction='nw', px=9)
    g.label(B, 'B', direction='sw', px=9)
    g.label(C, 'C', direction='se', px=9)
    g.label(D, 'D', direction='ne', px=9)
    return [F(g.save(), caption='Figure 4',
              alt='Figure 4: trapezium ABCD with AD at the top and the longer side BC at the bottom; arrows mark AD and BC as parallel. '
                  'The diagonal BD is drawn.')]


# 32 Q04: only the introductory note about i and j (no diagram needed)
@fig('EDX_9MA0_2023_JUNE_32_Q04_U01', 'EDX_9MA0_2023_JUNE_32_Q04_U02')
def no_figure_q04(sh, k):
    return []

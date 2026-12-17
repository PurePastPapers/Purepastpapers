"""Batch b09: 9MA0 A level diagrams (2018 P3, 2019 P1/P2, 2020 Oct P1, 2022 P1)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig


def _num(s):
    s = s.strip().replace('−', '-')
    if '/' in s:
        a, b = s.split('/')
        return float(a) / float(b)
    return float(s)


def _fmt(v):
    return f'{v:g}'.replace('-', '−')


# ───────────────────────── 2018 June Paper 3 (Mechanics) ─────────────────────────

@fig('EDX_9MA0_2018_JUNE_03_Q09_U01', 'EDX_9MA0_2018_JUNE_03_Q09_U02', 'EDX_9MA0_2018_JUNE_03_Q09_U03')
def plank(sh, k):
    m = re.search(r'tan α = (\d+)/(\d+)', sh['question_text'])
    t = int(m.group(1)) / int(m.group(2))
    L = 4.6                      # plank length (2a) in the drawing
    H = min(L * t, 5.6)          # height of C
    if L * t > 5.6:
        H = 5.6                  # keep the figure a sensible height; the angle is still drawn from the geometry below
    alpha_deg = math.degrees(math.atan(t))
    L2 = H / t if L * t > 5.6 else L
    L = L2
    g = fl.Geo(-0.9, L + 1.0, -1.1, H + 0.8, scale=46)
    th = 0.16
    A, B, C = (0, 0), (L, 0), (0, H)
    # wall with hatching
    g.seg((0, -0.5), (0, H + 0.5), lw=1.6)
    for y in np.arange(-0.4, H + 0.5, 0.3):
        g.seg((0, y), (-0.22, y - 0.22), lw=fl.LW_THIN)
    # plank (thin rectangle, upper face on y = 0.. th) : centre line at y=0 is the rod
    g.poly([(0, -th / 2), (L, -th / 2), (L, th / 2), (0, th / 2)], fill='#e4e4e4')
    # rope from B to C
    g.seg((L, th / 2), (0, H))
    # block P
    xp = 0.5 * L                # neutral position: U02 asks for x, so the drawing must not show the answer
    bw = 0.32
    g.poly([(xp - bw / 2, th / 2), (xp + bw / 2, th / 2), (xp + bw / 2, th / 2 + bw), (xp - bw / 2, th / 2 + bw)], fill='#bdbdbd')
    # labels
    g.text((-0.2, -0.0), 'A', ha='right', va='top')
    g.text((-0.2, -0.0), '', ha='right')
    g.label((L, 0), 'B', direction='se', px=6)
    g.label((0, H), 'C', direction='nw', px=6)
    g.text((xp, th / 2 + bw + g.d(11)), 'P', va='center')
    # angle alpha at B between plank (towards A) and rope (towards C)
    g.angle((L, 0), (0, 0), C, 'α', r_px=34, label_px=58)
    # dimension lines under the plank
    yd = -0.45
    g.arrow((0.0, yd), (xp, yd), both=True, head=7, lw=fl.LW_THIN)
    g.text(((xp) / 2, yd - g.d(11)), 'x', va='top')
    yd2 = -0.95
    g.arrow((0.0, yd2), (L, yd2), both=True, head=7, lw=fl.LW_THIN)
    g.text((L / 2, yd2 - g.d(11)), '2a', va='top')
    for xx in (0, xp, L):
        g.seg((xx, -0.12), (xx, yd2 - 0.1 if xx != xp else yd - 0.1), lw=fl.LW_THIN, dashed=False)
    return [F(g.save(), caption='Figure 3',
              alt=f'A uniform plank AB of length 2a lies horizontally with end A against a vertical wall on the left. A rope joins B to the point C on the wall, vertically above A. The angle between the rope and the plank at B is α. A block P sits on the plank at distance x from A. Dimension lines show AP = x and AB = 2a.')]


@fig('EDX_9MA0_2018_JUNE_03_Q10_U01', 'EDX_9MA0_2018_JUNE_03_Q10_U02')
def projectile(sh, k):
    # (launch height, max height, tan alpha, target (x, y)); the text of U02 gives the target, U01 shares the same numbers
    data = {1: (2.2, 3.7, 0.4, (18, 0.76)), 2: (2.0, 4.0, 0.45, (20, 0.875)), 3: (1.6, 2.85, 0.5, (12, 0.4))}
    h0, hm, t, T = data[k]
    rise = hm - h0
    xa = 2 * rise / t
    f = lambda x: h0 + rise * (1 - ((x - xa) / xa) ** 2)
    c = 0.5   # horizontal squash (sketch)
    xs = np.linspace(0, T[0], 200)
    pts = [(x * c, f(x)) for x in xs]
    Wd = T[0] * c
    g = fl.Geo(-0.8, Wd + 1.0, -0.9, hm + 1.0, scale=34 if hm < 3.5 else 32)
    g.seg((-0.5, 0), (Wd + 0.8, 0), lw=fl.LW)
    for x in np.arange(-0.4, Wd + 0.7, 0.4):
        g.seg((x, 0), (x - 0.18, -0.18), lw=fl.LW_THIN)
    g.path(pts, dashed=False)
    A = (0, h0)
    slope = t / c
    d = np.array([1.0, slope]) / math.hypot(1, slope)
    g.dot(A)
    g.seg(A, (1.9, h0), dashed=True, lw=fl.LW_THIN)
    g.arrow(A, tuple(np.array(A) + d * 1.5), head=9)
    g.angle(A, (1.9, h0), tuple(np.array(A) + d), 'α', r_px=26, label_px=40)
    g.text((1.0 * d[0] - 0.3 * d[1], h0 + 1.0 * d[0] * 0 + 1.0 * d[1] + 0.3 * d[0]), 'U', ha='right', va='bottom')
    g.label(A, 'A', direction='nw', px=6)
    Tp = (T[0] * c, T[1])
    g.dot(Tp)
    g.label(Tp, 'T', direction='ne', px=6)
    return [F(g.save(), caption='Figure 4',
              alt='A ball is thrown from the point A, above horizontal ground, with speed U at an angle α above the horizontal. '
                  'It follows a curved path, rising to a highest point and then falling to the target T, which is above the ground.')]


# ───────────────────────── 2019 June Paper 1 ─────────────────────────

@fig('EDX_9MA0_2019_JUNE_01_Q02_U01')
def cos_plot(sh, k):
    pi = math.pi
    p = fl.Plot(-2 * pi - 0.5, 2 * pi + 0.5, -1.45, 1.45, width_px=520, height_px=210)
    p.ax.plot([p.xmin, p.xmax + p.px_x(10)], [0, 0], color=fl.INK, lw=fl.LW_THIN)
    p.ax.annotate('', xy=(p.xmax + p.px_x(12), 0), xytext=(p.xmax - 0.2, 0),
                  arrowprops=dict(arrowstyle='-|>', color=fl.INK, lw=fl.LW_THIN, mutation_scale=11, shrinkA=0, shrinkB=0), annotation_clip=False)
    p.ax.annotate('', xy=(0, p.ymax + p.px_y(12)), xytext=(0, p.ymax - 0.2),
                  arrowprops=dict(arrowstyle='-|>', color=fl.INK, lw=fl.LW_THIN, mutation_scale=11, shrinkA=0, shrinkB=0), annotation_clip=False)
    p.ax.plot([0, 0], [p.ymin, p.ymax], color=fl.INK, lw=fl.LW_THIN)
    p.text((p.xmax + p.px_x(18), 0), 'x', ha='left')
    p.text((0, p.ymax + p.px_y(14)), 'y', va='bottom')
    labels = {-4: r'$-2\pi$', -3: r'$-\dfrac{3\pi}{2}$', -2: r'$-\pi$', -1: r'$-\dfrac{\pi}{2}$', 1: r'$\dfrac{\pi}{2}$', 2: r'$\pi$',
              3: r'$\dfrac{3\pi}{2}$', 4: r'$2\pi$'}
    for n, lab in labels.items():
        x = n * pi / 2
        p.line((x, 0), (x, -p.px_y(4)), clip=False)
        # Odd multiples of π/2 are where the curve crosses the axis: set the label beside the crossing,
        # on the side where the curve is above the axis, so the curve does not run through it.
        if n % 2:
            side = 1 if math.sin(x) < 0 else -1          # cos falls through the axis where sin > 0
            p.ax.text(x + side * p.px_x(3), -p.px_y(6), lab, ha='left' if side > 0 else 'right', va='top',
                      fontsize=fl.FS_SMALL + 1.5, clip_on=False, zorder=6)
        else:
            p.ax.text(x, -p.px_y(8), lab, ha='center', va='top', fontsize=fl.FS_SMALL + 1.5, clip_on=False, zorder=6,
                      bbox=dict(boxstyle='square,pad=0.12', fc='white', ec='none'))
    for y in (-1, 1):
        p.ax.plot([0, -p.px_x(4)], [y, y], color=fl.INK, lw=fl.LW_THIN)
        # The curve peaks at (0, 1), so the 1 sits just above that level, clear of the curve.
        p.ax.text(-p.px_x(7), y + (p.px_y(1) if y > 0 else 0), '1' if y > 0 else '−1', ha='right',
                  va='bottom' if y > 0 else 'center', fontsize=fl.FS_SMALL)
    p.ax.text(-p.px_x(5), -p.px_y(5), '$O$', ha='right', va='top', fontsize=fl.FS_SMALL + 0.5)
    p.fn(math.cos, -2 * pi, 2 * pi)
    return [F(p.save(), caption='Figure 1',
              alt='Graph of y = cos x for x from −2π to 2π radians, with x-axis marked at multiples of π/2 and y-axis marked at 1 and −1. '
                  'The curve has maxima at (−2π, 1), (0, 1) and (2π, 1) and minima at (−π, −1) and (π, −1).')]


@fig('EDX_9MA0_2019_JUNE_01_Q08_U01', 'EDX_9MA0_2019_JUNE_01_Q08_U02')
def cubic_regions(sh, k):
    qt = sh['question_text']
    m = re.search(r'y = x\(x \+ (\d+)\)\(x − (\d+)\)', qt)
    a, c = int(m.group(1)), int(m.group(2))
    f = lambda x: x * (x + a) * (x - c)
    both = '_U02' in sh.get('id', '') or 'R₂' in qt
    bs = {1: 0.569, 2: 1.838, 3: 1.139}
    b = bs[k]
    xs = np.linspace(-a - 0.9, c + 0.9, 400)
    ymax = max(f(x) for x in np.linspace(-a, 0, 200)) * 1.35
    ymin = min(f(x) for x in np.linspace(0, c, 200)) * 1.2
    p = fl.Plot(-a - 0.9, c + 1.0, ymin, ymax * 1.4, width_px=380, height_px=250)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='ne')
    # R1
    xr = np.linspace(-a, 0, 80)
    p.shade([(x, f(x)) for x in xr] + [(0, 0)] if False else [(-a, 0)] + [(x, f(x)) for x in xr] + [(0, 0)])
    p.text(((-a) / 2, f(-a / 2) / 2 + 0.0), 'R₁')
    if both:
        xr2 = np.linspace(0, b, 80)
        p.shade([(0, 0)] + [(x, f(x)) for x in xr2] + [(b, 0)])
        p.line((b, 0), (b, f(b)), dashed=True)
        p.text((b, p.px_y(10)), 'b', va='bottom')
        p.text((b + p.px_x(6), -p.px_y(12)), 'R₂', ha='left', va='top')
    p.fn(f, -a - 0.9, c + 0.9)
    for xv, s in ((-a, f'−{a}'), (c, f'{c}')):
        p.ax.text(xv + p.px_x(3), -p.px_y(7), fl.tex(s), ha='left', va='top', fontsize=fl.FS_SMALL + 1, zorder=6, bbox=dict(boxstyle='square,pad=0.12', fc='white', ec='none'))
    cap = 'Figure 2' if not both else None
    desc = (f'Sketch of the cubic curve y = x(x + {a})(x − {c}) crossing the x-axis at −{a}, 0 and {c}. The region R₁ between x = −{a} and x = 0, '
            f'above the x-axis, is shaded.')
    if both:
        desc += ' The region R₂ between x = 0 and x = b (0 < b < ' + str(c) + '), below the x-axis and above the curve, is also shaded, with a dashed line at x = b.'
    return [F(p.save(), caption=cap, alt=desc)]


@fig('EDX_9MA0_2019_JUNE_01_Q12_U01')
def decay_osc(sh, k):
    m = re.search(r'f\(x\) = ([\d.]+)e\^\(−([\d.]+)x\) sin x', sh['question_text'])
    A, d = float(m.group(1)), float(m.group(2))
    f = lambda x: A * math.exp(-d * x) * math.sin(x)
    xmax = 4 * math.pi + 0.3
    ys = [f(x) for x in np.linspace(0, xmax, 600)]
    top, bot = max(ys), min(ys)
    p = fl.Plot(-0.5, xmax, bot * 1.25, top * 1.3, width_px=470, height_px=230)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='nw')
    p.fn(f, 0, xmax - 0.25)
    return [F(p.save(),
              alt=f'Sketch of the curve y = f(x) = {A:g}e^(−{d:g}x) sin x for x ≥ 0: a wave starting at the origin whose oscillations about the x-axis '
                  'decrease steadily in height, crossing the x-axis at multiples of π.')]


@fig('EDX_9MA0_2019_JUNE_01_Q13_U01')
def rational_region(sh, k):
    qt = sh['question_text']
    m = re.search(r'y = \((\d+) − ?(\d*)x\)/\(\(2x − (\d+)\)\(x \+ (\d+)\)\)', sh['figures'][0]['function']) if sh.get('figures') else None
    fn = sh['figures'][0]['function'].replace('1x', 'x')
    mm = re.search(r'\((\d+) − (\d*)x\)/\(\(2x − (\d+)\)\(x \+ (\d+)\)\)', fn)
    pp, kk, q, s = int(mm.group(1)), int(mm.group(2) or 1), int(mm.group(3)), int(mm.group(4))
    x0 = float(re.search(r'line with equation x = (\d+)', qt).group(1))
    root = pp / kk
    asy = q / 2
    f = lambda x: (pp - kk * x) / ((2 * x - q) * (x + s))
    y0 = f(x0)
    xmin, xmax = -s - 3.2, root + 2.2
    mid = np.linspace(-s + 0.02, asy - 0.02, 4000)
    mid_top = max(f(x) for x in mid)          # least negative point of the middle branch
    p = fl.Plot(xmin, xmax, min(-1.3 * y0, 1.3 * mid_top), max(3.6 * y0, f(xmin) * 1.3), width_px=440, height_px=300)
    p.sketch_axes(x_label='x', y_label='y', origin=False)
    xr = np.linspace(x0, root, 100)
    p.shade([(x0, 0)] + [(x, f(x)) for x in xr] + [(root, 0)])
    for xv in (-s, asy):
        p.line((xv, p.ymin), (xv, p.ymax), dashed=True)
    p.line((x0, 0), (x0, y0), lw=fl.LW)
    xs_ = np.linspace(xmin, xmax, 2000)
    for lo, hi in ((xmin, -s - 0.03), (-s + 0.03, asy - 0.03), (asy + 0.03, xmax - 0.1)):
        p.fn(f, lo, hi, n=800)
    p.text((root, -p.px_y(8)), f'{root:g}' if False else 'x = ' + f'{x0:g}', va='top') if False else None
    p.text((x0, -p.px_y(8)), f'{x0:g}', va='top')
    p.text((-s, p.ymax + p.px_y(3)), f'x = −{s}', va='bottom', size=fl.FS_SMALL + 1)
    p.text((asy, p.ymax + p.px_y(3)), f'x = {asy:g}', va='bottom', size=fl.FS_SMALL + 1)
    p.text(((x0 + root) / 2 + p.px_x(9), f((x0 + root) / 2) + p.px_y(16)), 'R')
    return [F(p.save(), caption='Figure 4',
              alt=f'Sketch of the curve C with vertical asymptotes x = −{s} and x = {asy:g} drawn as dashed lines. For x greater than {asy:g} the curve is above the x-axis, '
                  f'falls and crosses the x-axis at x = {root:g}. The region R bounded by the curve, the x-axis and the vertical line x = {x0:g} is shaded.')]


# ───────────────────────── 2019 June Paper 2 ─────────────────────────

@fig('EDX_9MA0_2019_JUNE_02_Q03_U01')
def sector(sh, k):
    m = re.search(r'radius (\d+) cm and angle AOB = (\d+)°', sh['question_text'])
    r, ang = int(m.group(1)), int(m.group(2))
    sc = 1.0 / r * 5.0
    g = fl.Geo(-0.7, 5.8, -0.6, 4.6, scale=60)
    R = 5.0
    O = (0, 0)
    a = math.radians(ang)
    # orient so the sector is symmetric about the horizontal-ish: OA along the x-axis
    Ap = (R, 0)
    Bp = (R * math.cos(a), R * math.sin(a))
    g.sector(O, R, 0, ang, fill='#efefef')
    g.dot(O, 2.5)
    g.label(O, 'O', direction='sw', px=7)
    g.label(Ap, 'A', direction='e', px=6)
    g.label(Bp, 'B', direction='ne', px=6)
    g.angle(O, Ap, Bp, f'{ang}°', r_px=48 if ang > 40 else 56, label_px=70 if ang > 40 else 80)
    g.side(O, Ap, f'{r} cm', away=(2.5, 3), px=10)
    return [F(g.save(), na=False,
              alt=f'Sector AOB of a circle with centre O and radius {r} cm. Angle AOB = {ang}°.')]


@fig('EDX_9MA0_2019_JUNE_02_Q04_U01')
def param_circle(sh, k):
    qt = sh['question_text']
    a, b = re.search(r'x = (\d+) cos t,\s+y = (\d*)(√\d+|)\s*sin t', qt).group(1, 2)
    m = re.search(r'x = (\d+) cos t,\s+y = ([^ ]+) sin t', qt)
    a = float(m.group(1))
    ys = m.group(2)
    if '√' in ys:
        coef, rad = re.match(r'(\d*)√(\d+)', ys).groups()
        b = (float(coef) if coef else 1.0) * math.sqrt(float(rad))
    else:
        b = float(ys)
    R2 = float(re.search(r'x² \+ y² = (\d+)', qt).group(1))
    R = math.sqrt(R2)
    lim = R + 1.3
    p = fl.Plot(-lim, lim + 0.6, -lim, lim, unit_px=190 / lim)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='sw')
    t = np.linspace(0, 2 * math.pi, 400)
    p.curve(a * np.cos(t), b * np.sin(t))
    p.curve(R * np.cos(t), R * np.sin(t))
    rr = math.radians(48)
    p.text((R * math.cos(rr) + p.px_x(8), R * math.sin(rr) + p.px_y(8)), 'C₂', ha='left', va='bottom')
    p.text((-a * 0.3, b * math.sqrt(1 - 0.09) + p.px_y(11)), 'C₁', va='bottom')
    return [F(p.save(), caption='Figure 2',
              alt='Sketch of the ellipse C₁ and the circle C₂, both centred at the origin. The ellipse is wider than it is tall, so it crosses the circle '
                  'at four points, one in each quadrant, with the ellipse outside the circle near the x-axis and inside near the y-axis.')]


@fig('EDX_9MA0_2019_JUNE_02_Q05_U01')
def riemann(sh, k):
    data = {1: (lambda x: math.sqrt(x), 1, 9, 5.0, 10.6, 3.6), 2: (lambda x: x * math.sqrt(x), 1, 4, 2.4, 5.2, 9.6),
            3: (lambda x: x ** (1 / 3), 1, 8, 4.0, 9.6, 2.6)}
    f, lo, hi, x0, xm, ym = data[k]
    p = fl.Plot(-0.35 * xm / 10, xm, -0.12 * ym, ym, width_px=400, height_px=260)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='sw')
    dx = xm * 0.03
    p.fn(f, 0, hi * 1.0 + (xm - hi) * 0.6)
    p.shade([(x0, 0), (x0, f(x0)), (x0 + dx, f(x0 + dx)), (x0 + dx, 0)], fill='#8c8c8c')
    p.line((x0, 0), (x0, f(x0)), lw=fl.LW_THIN)
    p.line((x0 + dx, 0), (x0 + dx, f(x0 + dx)), lw=fl.LW_THIN)
    p.dot((x0, f(x0)))
    p.text((x0 - p.px_x(5), f(x0) + p.px_y(5)), 'P', ha='right', va='bottom')
    p.text((x0 - p.px_x(5), f(x0) * 0.4), 'y', ha='right')
    p.text((x0 - p.px_x(1), -p.px_y(7)), 'x', ha='right', va='top')
    p.text((x0 + dx + p.px_x(1), -p.px_y(7)), r'$\delta x$', ha='left', va='top', raw=True)
    for xv in (lo, hi):
        p.line((xv, 0), (xv, f(xv)), dashed=True, lw=fl.LW_THIN)
        p.text((xv, -p.px_y(7)), f'{xv}', va='top', size=fl.FS_SMALL + 1)
    return [F(p.save(), caption='Figure 3',
              alt=f'Sketch of an increasing curve in the first quadrant. Dashed vertical lines mark x = {lo} and x = {hi}. A thin shaded rectangle of width δx stands on the x-axis '
                  'under the curve at the point P(x, y), with height y.')]


@fig('EDX_9MA0_2019_JUNE_02_Q06_U01', 'EDX_9MA0_2019_JUNE_02_Q06_U02', 'EDX_9MA0_2019_JUNE_02_Q06_U03')
def piecewise_g(sh, k):
    qt = sh['question_text']
    m = re.search(r'g\(x\) = \(x − (\d+)\)² \+ (\d+)\s+for x ≤ \d+\s+g\(x\) = (\d+)x − (\d+)\s+for x > ', qt)
    m2 = re.search(r'g\(x\) = \(x − (\d+)\)² \+ (\d+)\s+for x ≤ (\d+)', qt)
    v, w = int(m2.group(1)), int(m2.group(2))
    m3 = re.search(r'g\(x\) = (\d+)x ([−+]) (\d+)\s+for x >', qt)
    s = int(m3.group(1))
    ic = int(m3.group(3)) * (1 if m3.group(2) == '+' else -1)
    f = lambda x: (x - v) ** 2 + w if x <= v else s * x + ic
    xmin = -1.4 if v > 2 else -2.0
    xmax = v + (3.0 if s >= 3 else 3.5)
    ymax = f(xmin) * 1.0
    p = fl.Plot(xmin, xmax, 0, max(f(xmin), f(xmax)) * 1.1, width_px=380, height_px=250)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='sw')
    p.fn(f, xmin, v)
    p.fn(f, v, xmax)
    p.dot((v, w))
    p.text((v + p.px_x(3), w + p.px_y(26)), f'({v}, {w})', ha='center', va='bottom')
    return [F(p.save(),
              alt=f'Sketch of y = g(x): for x ≤ {v} a U-shaped parabola with its minimum at ({v}, {w}), and for x > {v} a straight line of gradient {s} '
                  f'rising from the point ({v}, {w}).')]


@fig('EDX_9MA0_2019_JUNE_02_Q10_U01')
def vec_triangle(sh, k):
    qt = sh['question_text']
    cm = {1: 3.0, 2: 2.0, 3: 1.5}[k]
    mf = {1: 0.5, 2: 1 / 3, 3: 0.5}[k]     # AM/AB
    A = np.array([2.0, 0.0])
    B = np.array([0.9, 2.3])
    O = np.array([0.0, 0.0])
    C = cm * A
    M = A + mf * (B - A)
    # N = CM ∩ OB
    d = M - C
    # solve O + u(B) = C + v d
    mat = np.array([[B[0], -d[0]], [B[1], -d[1]]])
    u, v = np.linalg.solve(mat, C - O)
    N = u * B
    wpos = C[0] + 1.0
    g = fl.Geo(-0.8, wpos, -0.8, 3.1, scale=min(60, 400 / wpos))
    g.poly([O, A, B])
    g.seg(A, C)
    g.seg(C, N)
    for P, s_, dr in ((O, 'O', 'sw'), (A, 'A', 's'), (B, 'B', 'n'), (C, 'C', 's'), (M, 'M', 'ne'), (N, 'N', 'nw')):
        g.label(P, s_, direction=dr, px=8)
    for P in (M, N):
        g.dot(P, 2.6)
    return [F(g.save(), caption='Figure 7',
              alt='Triangle OAB with the line OA extended beyond A to the point C. M is a point on AB. The straight line from C through M meets OB at the point N. '
                  'Points O, A, C lie on one horizontal line, with A between O and C.')]


@fig('EDX_9MA0_2019_JUNE_02_Q11_U01')
def xx_curve(sh, k):
    data = {1: (lambda x: (2 * x) ** x, 1.5, 4.0), 2: (lambda x: (3 * x) ** x, 1.25, 5.0), 3: (lambda x: (x / 2) ** x, 3.0, 4.0)}
    f, xm, ym = data[k]
    p = fl.Plot(-0.1 * xm, xm, 0, ym, width_px=360, height_px=250)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='sw')
    xs = np.linspace(1e-4, xm * 0.98, 400)
    p.curve(xs, [f(x) for x in xs])
    p.text((xm * 0.82, f(xm * 0.82) + p.px_y(14)), 'C', ha='right') if False else p.text((xm * 0.8 + p.px_x(0), f(xm * 0.8) - p.px_y(0)), '') if False else None
    xl = xm * 0.9
    p.text((xl - p.px_x(10), f(xl) + p.px_y(4)), 'C', ha='right', va='bottom')
    return [F(p.save(), caption='Figure 8',
              alt='Sketch of the curve C for x > 0: it starts on the y-axis side at a point above the x-axis, dips to a single minimum turning point and then rises steeply.')]


@fig('EDX_9MA0_2019_JUNE_02_Q13_U01')
def tank(sh, k):
    r, h = 1.0, 1.9
    g = fl.Geo(-1.9, 1.9, -1.6, 2.5, scale=70)
    e = 0.42 * r
    cy_top = h
    # cylinder walls and closed top (full ellipse)
    g.ellipse((0, cy_top), 2 * r, 2 * e)
    g.seg((-r, 0), (-r, cy_top))
    g.seg((r, 0), (r, cy_top))
    # hemisphere shell below the cylinder: lower half-circle, with the junction dashed at the back
    g.arc((0, 0), r, 180, 360)
    g.ellipse((0, 0), 2 * r, 2 * e, t1=180, t2=360, lw=fl.LW_THIN)
    g.ellipse((0, 0), 2 * r, 2 * e, t1=0, t2=180, dashed=True, lw=fl.LW_THIN)
    # r : radius on the top face
    g.seg((0, cy_top), (r, cy_top), lw=fl.LW_THIN)
    g.dot((0, cy_top), 2.2)
    g.text((r / 2, cy_top + g.d(3)), 'r', va='bottom')
    # h: dimension on the left
    xd = -r - 0.35
    g.arrow((xd, 0), (xd, cy_top), both=True, head=7, lw=fl.LW_THIN)
    g.text((xd - g.d(6), cy_top / 2), 'h', ha='right')
    g.seg((-r - 0.05, 0), (xd - 0.08, 0), lw=fl.LW_THIN)
    g.seg((-r - 0.05, cy_top), (xd - 0.08, cy_top), lw=fl.LW_THIN)
    formula = F(html='<table class="xq-table"><tr><td>A sphere of radius <i>r</i> has volume (4/3)&pi;<i>r</i><sup>3</sup> and surface area 4&pi;<i>r</i><sup>2</sup></td></tr></table>',
                alt='A sphere of radius r has volume (4/3)πr³ and surface area 4πr².')
    return [F(g.save(), caption='Figure 9',
              alt='A tank made of a vertical cylinder of radius r and height h with a flat closed top, and a hemispherical shell of radius r forming the bottom. '
                  'The radius r is marked on the top face and the height h of the cylinder is marked by a dimension line on the left.'), formula]


# ───────────────────────── 2020 October Paper 1 ─────────────────────────

@fig('EDX_9MA0_2020_OCTOBER_01_Q07_U01')
def region_between(sh, k):
    qt = sh['question_text']
    m = re.search(r'at the points \((−?\d+), (\d+)\) and \(0, (\d+)\)', qt)
    x1, y1, y2 = int(m.group(1).replace('−', '-')), int(m.group(2)), int(m.group(3))
    a = (y2 - y1) / (x1 ** 2)
    f = lambda x: a * (x - x1) ** 2 + y1
    line = lambda x: y1 + (y2 - y1) / (0 - x1) * (x - x1)   # through (x1, y1) and (0, y2)
    xmin, xmax = x1 * 1.0 - abs(x1) * 0.9 - 0.6, 1.4 + abs(x1) * 0.5
    xs = np.linspace(x1, 0, 100)
    ymax_ = line(xmax)
    ymin_ = 0
    p = fl.Plot(xmin, xmax, -y1 * 0.35, max(y2, f(xmin), line(xmax)) * 0.9, width_px=400, height_px=340)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='se')
    p.shade([(x, f(x)) for x in xs] + [(x, line(x)) for x in xs[::-1]])
    p.fn(f, xmin, xmax)
    p.line((xmin, line(xmin)), (xmax, line(xmax)))
    p.dot((x1, y1))
    p.dot((0, y2))
    p.text((x1 - p.px_x(5), y1 - p.px_y(7)), f'({_fmt(x1)}, {y1})', ha='right', va='top') if False else p.text((x1 + p.px_x(8), y1 - p.px_y(8)), f'({_fmt(x1)}, {y1})', ha='left', va='top')
    p.text((-p.px_x(8), y2 + p.px_y(12)), f'(0, {y2})', ha='right', va='bottom')
    p.text(((x1) * 0.45, (f(x1 * 0.5) + line(x1 * 0.5)) / 2), 'R') if False else p.text((x1 * 0.5, (f(x1 * 0.5) + line(x1 * 0.5)) / 2), 'R')
    p.text((xmin + p.px_x(10), line(xmin) + p.px_y(14)), 'l', ha='left') if False else None
    xl = xmax - 0.35
    p.text((xl + p.px_x(6), line(xl) - p.px_y(16)), 'l', ha='left', va='top')
    xc = xmin + 0.15
    p.text((xc + p.px_x(6), f(xc) - p.px_y(4)), 'C', ha='left', va='top') if False else p.text((xmax - 0.5 + p.px_x(10), f(xmax - 0.5) - p.px_y(0)), 'C', ha='left', va='center') if False else None
    p.text((xmin + p.px_x(26), f(xmin + 0.35) + p.px_y(8)), 'C', ha='left', va='bottom')
    return [F(p.save(), after='A sketch shows a curve C',
              alt=f'Sketch of the curve C, a U-shaped parabola with its minimum at ({_fmt(x1)}, {y1}), and the straight line l. The line meets the curve at ({_fmt(x1)}, {y1}) and at (0, {y2}). '
                  'The finite region R between the curve (below) and the line (above) is shaded.')]


# ───────────────────────── 2022 June Paper 1 ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_01_Q06_U01', 'EDX_9MA0_2022_JUNE_01_Q06_U02', 'EDX_9MA0_2022_JUNE_01_Q06_U03')
def cubic_turning(sh, k):
    m = re.search(r'maximum turning point at \((\d+), (\d+)\)', sh['question_text'])
    xm, ym = int(m.group(1)), int(m.group(2))
    m2 = re.search(r'minimum turning point at \((\d+), 0\)', sh['question_text'])
    xn = int(m2.group(1))
    kk = ym / (xm * (xm - xn) ** 2)
    f = lambda x: kk * x * (x - xn) ** 2
    xmin, xmax = -0.45 * xn, xn * 1.35
    p = fl.Plot(xmin, xmax, f(xmin) * 1.0 if f(xmin) < -0.0 else -ym * 0.0, ym * 1.3, width_px=380, height_px=260) if False else None
    ylo = f(xmin) * 1.1
    p = fl.Plot(xmin, xmax, ylo, ym * 1.3, width_px=380, height_px=270)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='nw')
    p.fn(f, xmin, xmax)
    p.dot((xm, ym))
    p.dot((xn, 0))
    p.text((xm + p.px_x(6), ym + p.px_y(6)), f'({xm}, {ym})', ha='left', va='bottom')
    p.text((xn, p.px_y(10)), f'({xn}, 0)', ha='center', va='bottom') if False else p.text((xn + p.px_x(0), -p.px_y(8)), f'({xn}, 0)', ha='center', va='top')
    p.text((xmax - p.px_x(0), f(xmax) + p.px_y(14)), 'C', ha='right', va='bottom') if False else p.text((xmax - p.px_x(26), f(xmax * 0.97) + p.px_y(10)), 'C', ha='right', va='bottom')
    return [F(p.save(),
              alt=f'Sketch of the cubic curve C: from the lower left it rises through the origin O to a maximum turning point at ({xm}, {ym}), '
                  f'falls to a minimum turning point at ({xn}, 0) on the x-axis, then rises again.')]


@fig('EDX_9MA0_2022_JUNE_01_Q09_U01')
def parallelogram(sh, k):
    g = fl.Geo(-0.8, 5.8, -0.8, 2.6, scale=56)
    P, Q, R, S = (0, 0), (3.4, 0.35), (5.0, 2.0), (1.6, 1.65)
    g.poly([P, Q, R, S])
    for pt, s_, dr in ((P, 'P', 'sw'), (Q, 'Q', 'se'), (R, 'R', 'ne'), (S, 'S', 'nw')):
        g.label(pt, s_, direction=dr, px=8)
    return [F(g.save(), alt='A parallelogram with vertices P, Q, R and S labelled in order around the shape.')]


@fig('EDX_9MA0_2022_JUNE_01_Q11_U01', 'EDX_9MA0_2022_JUNE_01_Q11_U02')
def two_curves(sh, k):
    qt = sh['question_text']
    m1 = re.search(r'y = (\d+)x³ \+ (\d+)\s', qt)
    m2 = re.search(r'y = (\d+)x − (\d+)x² − (\d+)\s', qt)
    c3, c0 = int(m1.group(1)), int(m1.group(2))
    b, a, c = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
    f1 = lambda x: c3 * x ** 3 + c0
    f2 = lambda x: b * x - a * x ** 2 - c
    # second intersection P
    xs = np.linspace(0.01, 6, 20000)
    d = np.array([f1(x) - f2(x) for x in xs])
    roots = [xs[i] for i in range(len(xs) - 1) if d[i] * d[i + 1] < 0]
    xP = roots[-1]
    xmax = xP * 1.35
    top = f1(xmax) * 0.95
    p = fl.Plot(-0.12 * xmax, xmax, min(f2(0), 0) * 1.15, top, width_px=400, height_px=270)
    p.sketch_axes(x_label='x', y_label='y', origin=True, o_pos='nw')
    p.fn(f1, 0, xmax)
    p.fn(f2, 0, xmax)
    xl = xmax * 0.93
    p.text((xl - p.px_x(6), f1(xl) + p.px_y(2)), 'C₁', ha='right', va='bottom') if False else p.text((xmax * 0.98, f1(xmax * 0.98)), '') if False else None
    xl1 = xmax * 0.85
    p.text((xl1 - p.px_x(6), f1(xl1) + p.px_y(6)), 'C₁', ha='right', va='bottom')
    xl2 = xmax * 0.1
    p.text((xl2 - p.px_x(10), f2(xl2) + p.px_y(0)), 'C₂', ha='right', va='center') if False else None
    xl2 = 0.14 * xmax
    p.text((xl2 + p.px_x(14), f2(xl2) - p.px_y(8)), 'C₂', ha='left', va='top')
    alt = ('Sketch of part of the curves C₁ and C₂ for x > 0. C₁ starts on the y-axis above the origin and rises increasingly steeply. '
           'C₂ is an upside-down parabola starting below the x-axis, rising to a maximum and falling. The curves cross twice.')
    if '_U02' in sh.get('id', '') or 'intersect again at the point P' in qt:
        p.dot((xP, f1(xP)))
        p.text((xP + p.px_x(6), f1(xP) - p.px_y(7)), 'P', ha='left', va='top')
        alt += ' The second crossing point is labelled P.'
    return [F(p.save(), alt=alt)]

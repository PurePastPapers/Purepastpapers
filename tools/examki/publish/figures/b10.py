"""Batch b10: 9MA0 2022 June P1 Q15, Q16; P2 Q1, Q6, Q8, Q9, Q16; P31 Q5(c), Q6; P32 Q2, Q4, Q5; 2023 June P1 Q8."""

import math
import re

import numpy as np
from matplotlib.path import Path

import figlib as fl
from figures import F, fig


def _txt(sh):
    return sh['question_text']


# ───────────────────────── 2022 P1 Q15: sector prism ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_01_Q15_U01', 'EDX_9MA0_2022_JUNE_01_Q15_U02')
def sector_prism(sh, k):
    th = float(re.search(r'angle BAC = ([\d.]+) radians', _txt(sh)).group(1))
    thd = 1.05  # not to scale: one clear layout for every version
    r = 3.0
    dep = np.array([-math.cos(math.radians(22)), math.sin(math.radians(22))]) * 1.7
    A = np.array([0.0, 0.0])
    ang = np.linspace(0, thd, 60)
    arcpts = np.array([[r * math.cos(a), r * math.sin(a)] for a in ang])
    C, B = arcpts[0], arcpts[-1]
    front = np.vstack([[A], arcpts])
    fpath = Path(front)
    g = fl.Geo(-2.3, r + 0.9, -0.9, r * math.sin(thd) + 1.0, scale=62)

    def hidden_aware(P, Q):
        ts = np.linspace(0, 1, 120)
        pts = np.array([P + (Q - P) * t for t in ts])
        mids = (pts[:-1] + pts[1:]) / 2
        ins = fpath.contains_points(mids, radius=-1e-4)
        i = 0
        while i < len(mids):
            j = i
            while j + 1 < len(mids) and ins[j + 1] == ins[i]:
                j += 1
            g.seg(pts[i], pts[j + 1], dashed=bool(ins[i]), lw=fl.LW_THIN if ins[i] else fl.LW)
            i = j + 1

    g.poly(front, lw=fl.LW)
    D, E, Fp = A + dep, B + dep, C + dep
    back = np.vstack([[D], arcpts + dep])
    outline = np.vstack([back, back[:1]])
    for P, Q in zip(outline[:-1], outline[1:]):
        hidden_aware(P, Q)
    for P in (A, B, C):
        hidden_aware(P, P + dep)
    g.label(A, 'A', direction=(-0.2, -1), px=11)
    g.label(B, 'B', direction=(0.5, 1), px=11)
    g.label(C, 'C', direction=(0.3, -1), px=11)
    g.label(D, 'D', direction=(-1, 0.4), px=11)
    g.label(E, 'E', direction=(-0.3, 1), px=11)
    g.label(Fp, 'F', direction=(0, 1), px=11)
    g.side(A, C, 'r', away=B, px=9)
    g.side(B, E, 'h', away=C, px=9, flip=True) if False else g.side(C, Fp, 'h', away=A, px=9)
    g.angle(A, C, B, None, r_px=24)
    g.text((0.5, 0.27), f'{th:g} rad', ha='left', va='center', size=fl.FS_SMALL + 1)
    return [F(g.save(), alt=(f'A prism with a sector of a circle as its cross-section. Front face ABC is a sector with centre A, '
                             f'radii AB and AC of length r and angle BAC = {th:g} radians. The back face DEF is congruent to it, with D '
                             f'behind A, E behind B and F behind C. The edges AD, BE and CF have length h.'), na=True)]


# ───────────────────────── 2022 P1 Q16: parametric curve with shaded region ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_01_Q16_U01')
def param_region(sh, k):
    t = _txt(sh)
    m = re.search(r'x = (\d+) sin² t\s+y = (\d*) ?sin 2t \+ (\d+) sin t', t)
    a, b, c = (float(v or 1) for v in m.groups())
    X = lambda s: a * np.sin(s) ** 2
    Y = lambda s: b * np.sin(2 * s) + c * np.sin(s)
    ts = np.linspace(0, math.pi / 2, 400)
    xs, ys = X(ts), Y(ts)
    t3 = math.asin(math.sqrt(3 / a))
    ymax = ys.max()
    p = fl.Plot(-0.07 * a, a * 1.2, -0.13 * ymax, ymax * 1.18, width_px=400, height_px=280)
    p.sketch_axes('x', 'y')
    sel = ts <= t3
    poly = list(zip(xs[sel], ys[sel])) + [(3, 0)]
    p.shade(poly)
    p.curve(xs, ys)
    p.line((3, 0), (3, Y(t3)))
    p.text((3, -p.px_y(7)), '3', va='top')
    p.text((1.5 * 0.9, Y(t3) * 0.35), 'R')
    p.label((xs[-1], ys[-1]), 'C', dx_px=6, dy_px=-2, va='top')
    return [F(p.save(), alt=(f'Sketch of the curve C starting at the origin O, rising and bending over to end at the point '
                             f'({a:g}, {ys[-1]:g}). The vertical line x = 3 meets the x-axis at 3. The region R, shaded, is bounded by the curve, '
                             f'the x-axis and the line x = 3.'))]


# ───────────────────────── 2022 P2 Q1: y = |a − bx| ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_02_Q01_U01')
def abs_graph(sh, k):
    m = re.search(r'y = \|(\d+) − (\d+)x\|', _txt(sh))
    a, b = float(m.group(1)), float(m.group(2))
    v = a / b
    xlo, xhi = -0.45 * v - 0.3, v * 2.3
    f = lambda x: abs(a - b * x)
    ytop = max(f(xlo), f(xhi))
    p = fl.Plot(xlo, xhi, -0.15 * ytop, ytop * 1.1, width_px=360, height_px=250)
    p.sketch_axes('x', 'y')
    p.fn(f, xlo, xhi)
    from fractions import Fraction
    fr = Fraction(int(a), int(b))
    vlabel = f'{fr.numerator}/{fr.denominator}' if fr.denominator != 1 else f'{fr.numerator}'
    p.text((v, -p.px_y(7)), vlabel, va='top')
    p.text((-p.px_x(7), a), f'{a:g}', ha='right')
    return [F(p.save(), alt=(f'Sketch of the graph y = |{a:g} − {b:g}x|: a V shape with its vertex on the x-axis at x = {vlabel} and '
                             f'crossing the y-axis at {a:g}.'), caption='Figure 1')]


# ───────────────────────── 2022 P2 Q6: y = f(x) sketch ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_02_Q06_U01', 'EDX_9MA0_2022_JUNE_02_Q06_U02')
def f_sketch(sh, k):
    m = re.search(r'f\(x\) = (\d+) sin\(½x\) − (\d+)x \+ (\d+)', _txt(sh))
    A_, B_, C_ = (float(v) for v in m.groups())
    f = lambda x: A_ * math.sin(x / 2) - B_ * x + C_
    xs = np.linspace(0.001, 30, 6000)
    ys = np.array([f(x) for x in xs])
    # local maxima
    d = np.diff(ys)
    maxima = [xs[i + 1] for i in range(len(d) - 1) if d[i] > 0 >= d[i + 1]]
    P = [x for x in maxima if f(x) < 0][0]
    alpha = next(x for x in xs if f(x) < 0)
    # refine alpha
    lo, hi = alpha - 0.01, alpha
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    alpha = lo
    xr = P + 3.2
    ybot = f(xr) - 1
    ytop = max(ys[xs < xr].max(), 1) + 0.16 * (max(ys[xs < xr].max(), 1) - ybot)
    p = fl.Plot(-0.05 * xr, xr * 1.06, ybot * 1.0, ytop, width_px=400, height_px=290)
    p.sketch_axes('x', 'y')
    p.fn(f, 0.001, xr)
    p.dot((P, f(P)), size=3.4)
    p.label((P, f(P)), 'P', dx_px=0, dy_px=5, ha='center', va='bottom')
    p.text((alpha - p.px_x(4), -p.px_y(7)), 'α', ha='right', va='top')
    return [F(p.save(), alt=('Sketch of part of the curve y = f(x) for x > 0. It starts on the positive y-axis, rises and falls, crossing the '
                             'x-axis at x = α, then oscillates downwards to a local maximum point P below the x-axis, to the right of α.'),
              caption='Figure 2')]


# ───────────────────────── 2022 P2 Q8: area under x-axis ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_02_Q08_U01')
def area_below(sh, k):
    m = re.search(r'y = \(x − (\d+)\)\(x − (\d+)\)/\((\d+)√x\)', _txt(sh))
    p1, p2, q = (float(v) for v in m.groups())
    f = lambda x: (x - p1) * (x - p2) / (q * math.sqrt(x))
    x0 = max(1.6 if p2 > 8 else 0.4, p1 * 0.35)   # start clear of the y label when the curve is wide
    x1 = p2 * 1.35
    xs = np.linspace(x0, x1, 400)
    ys = np.array([f(x) for x in xs])
    ymin = min(f(x) for x in np.linspace(p1, p2, 200))
    ytop = max(ys.max(), -ymin * 0.5)
    pl = fl.Plot(-0.09 * x1, x1 * 1.08, ymin * 1.9, min(ytop, -ymin * 1.6) * 1.0, width_px=400, height_px=260)
    pl.sketch_axes('x', 'y', origin=True)
    sx = np.linspace(p1, p2, 100)
    pl.shade([(x, f(x)) for x in sx] + [(p2, 0)])
    pl.fn(f, x0, x1)
    pl.text(((p1 + p2) / 2, ymin * 0.45), 'R')
    return [F(pl.save(), alt=(f'Sketch of part of the curve y = (x − {p1:g})(x − {p2:g})/({q:g}√x) for x > 0. The curve falls from above the '
                              f'x-axis, crosses it, dips below the x-axis and crosses it again before rising. The region R, shaded, lies below the '
                              f'x-axis between the two x intercepts, bounded by the curve and the x-axis.'), caption='Figure 3')]


# ───────────────────────── 2022 P2 Q9: height of a passenger ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_02_Q09_U01', 'EDX_9MA0_2022_JUNE_02_Q09_U02')
def wheel_graph(sh, k):
    t = _txt(sh)
    A_ = float(re.search(r'maximum height of the passenger above the ground is ([\d.]+) m', t).group(1))
    h0 = float(re.search(r'the passenger is ([\d.]+) m above the ground', t).group(1))
    T = float(re.search(r'takes ([\d.]+) seconds', t).group(1))
    al = math.degrees(math.asin(h0 / A_))
    b = 180 / T
    H = lambda s: abs(A_ * math.sin(math.radians(b * s + al)))
    p = fl.Plot(-0.07 * T, T * 1.1, -0.13 * A_, A_ * 1.2, width_px=420, height_px=250)
    p.sketch_axes('t', 'H')
    p.fn(H, 0, T, n=1500)
    return [F(p.save(), alt=('Sketch of the graph of H against t for one revolution of the wheel: H starts just above 0 at t = 0, rises to a '
                             'maximum, falls to 0 and begins to rise again at the end of the revolution.'), caption='Figure 5')]


# ───────────────────────── 2022 P2 Q16: parametric curve and normal ─────────────────────────

def _tan_curve(sh):
    m = re.search(r'x = (\d+) tan t ([−+]) (\d+)\s+y =\s*(\d*) sec² t \+ (\d+)', _txt(sh)) or \
        re.search(r'x = (\d+) tan t ([−+]) (\d+)\s+y =\s*(\d*)\s*sec² t ([−+]) (\d+)', _txt(sh))
    return m


def _curve_params(sh):
    s = _txt(sh)
    m = re.search(r'x = (\d+) tan t ([−+]) (\d+)\s+y = +(\d*) ?sec² t \+ (\d+)', s)
    a = float(m.group(1))
    c = float(m.group(3)) * (1 if m.group(2) == '+' else -1)
    b = float(m.group(4) or 1)
    d = float(m.group(5))
    return a, b, c, d


def _tan_figure(sh, with_normal):
    a, b, c, d = _curve_params(sh)
    X = lambda t: a * np.tan(t) + c
    Y = lambda t: b / np.cos(t) ** 2 + d
    ts = np.linspace(-math.pi / 4, math.pi / 3, 300)
    xs, ys = X(ts), Y(ts)
    xlo = min(-0.12 * xs.max(), -0.9, xs.min() - 0.25 * (xs.max() - xs.min()) * 0.15)
    xhi = xs.max() * 1.25
    yhi = ys.max() * 1.15
    pl = fl.Plot(xlo, xhi, -0.12 * yhi, yhi, width_px=400, height_px=290)
    pl.sketch_axes('x', 'y')
    pl.curve(xs, ys)
    pl.label((xs[-1], ys[-1]), 'C', dx_px=6, dy_px=-3, va='top')
    alt = 'Sketch of the curve C: a U-shaped curve, lying above the x-axis, with its lowest point between its two ends.'
    if with_normal:
        P = (a + c, 2 * b + d)
        slope = -a / (2 * b)
        xa, xb = P[0] - (xhi - xlo) * 0.42, P[0] + (xhi - xlo) * 0.16
        if -pl.px_x(34) < xa < pl.px_x(34):      # keep the end of l and its label clear of the y-axis
            xa = pl.px_x(34)
        pl.line((xa, P[1] + slope * (xa - P[0])), (xb, P[1] + slope * (xb - P[0])))
        pl.dot(P)
        # put P in the widest empty wedge between the four rays (line and curve tangent, both directions) leaving P on screen
        sx_, sy_ = pl.px_x(1), pl.px_y(1)            # data units per css px
        dt = 1e-3
        tpi = math.pi / 4
        cvec = np.array([(X(tpi + dt) - X(tpi - dt)) / sx_, (Y(tpi + dt) - Y(tpi - dt)) / sy_])
        lvec = np.array([1 / sx_, slope / sy_])
        rays = sorted(math.atan2(v[1], v[0]) % (2 * math.pi) for v in (cvec, -cvec, lvec, -lvec))
        gaps = [((rays[(i + 1) % 4] - rays[i]) % (2 * math.pi), rays[i]) for i in range(4)]
        gw, g0 = max(gaps)
        ang_ = g0 + gw / 2
        pl.text((P[0] + math.cos(ang_) * 13 * sx_, P[1] + math.sin(ang_) * 13 * sy_), 'P')
        pl.label((xa, P[1] + slope * (xa - P[0])), 'l', dx_px=-4, dy_px=0, ha='right', va='center')
        alt += ' The straight line l, sloping downwards to the right, meets the curve at the marked point P on the right of the curve; l is the normal to C at P.'
    return [F(pl.save(), alt=alt, caption='Figure 6')]


@fig('EDX_9MA0_2022_JUNE_02_Q16_U01')
def tan_normal(sh, k):
    return _tan_figure(sh, True)


@fig('EDX_9MA0_2022_JUNE_02_Q16_U02', 'EDX_9MA0_2022_JUNE_02_Q16_U03')
def tan_curve(sh, k):
    return _tan_figure(sh, False)


# ───────────────────────── 2022 P31 Q5(c): Venn ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_31_Q05_U03')
def venn_hrf(sh, k):
    m = re.search(r'H ∩ R ∩ F′ = (\d+), R only = (\d+), H ∩ F ∩ R′ = (\d+), F only = (\d+)', _txt(sh))
    if m:
        hr, ronly, hf, fonly = m.groups()
    else:
        raise ValueError('venn spec not found')
    img = fl.venn(('H', 'R', 'F'), {'AB': hr, 'B': ronly, 'AC': hf, 'C': fonly}, three=True, width_px=380)
    return [F(img, alt=(f'Venn diagram in a rectangle with three overlapping circles H, R and F. In the region of H and R only is {hr}; '
                        f'R only is {ronly}; H and F only is {hf}; F only is {fonly}. The other regions are empty for the candidate to fill in.'))]


# ───────────────────────── 2022 P31 Q6: scatter diagram ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_31_Q06_U01')
def scatter(sh, k):
    spec = sh['figures'][0]
    pts = np.array(spec['points'], float)
    xl, yl = spec['x_label'], spec['y_label']
    xmax = pts[:, 0].max()
    ymin, ymax = pts[:, 1].min(), pts[:, 1].max()
    xstep = fl.nice_step(xmax * 1.05, 6)
    xtop = math.ceil(xmax * 1.05 / xstep) * xstep
    if ymin > 1.5 * (ymax - ymin):
        ystep = fl.nice_step(ymax - ymin, 5)
        ybot = math.floor(ymin / ystep) * ystep
        ytop = math.ceil(ymax / ystep) * ystep
        if ytop - ymax < 0.2 * ystep:
            ytop += ystep
    else:
        ystep = fl.nice_step(ymax, 6)
        ybot = 0
        ytop = math.ceil(ymax * 1.05 / ystep) * ystep
    p = fl.Plot(0, xtop, ybot, ytop, width_px=420, height_px=290)
    p.grid(xstep, ystep, xstep / 5 if xstep >= 5 else xstep, ystep / 5 if ystep >= 5 else ystep / 2)
    p.box_axes(xl, yl, x_ticks=fl._steps(0, xtop, xstep), y_ticks=fl._steps(ybot, ytop, ystep), y_label_vertical=False)
    p.points(pts)
    desc = '; '.join(f'({x:g}, {y:g})' for x, y in pts)
    return [F(p.save(), alt=f'Scatter diagram of {yl} against {xl} with {len(pts)} points: {desc}.')]


# ───────────────────────── 2022 P32 Q2: block on inclined plane ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_32_Q02_U01', 'EDX_9MA0_2022_JUNE_32_Q02_U02')
def block_plane(sh, k):
    m = re.search(r'tan α = (\d+)/(\d+)', _txt(sh))
    tn = int(m.group(1)) / int(m.group(2))
    al = math.atan(tn)
    W = 5.0 if tn < 1 else 3.6
    H = W * tn
    g = fl.Geo(-0.9, W + 0.9, -0.9, H + 1.0, scale=48 if tn < 1 else 42)
    O, Bt, Tp = np.array([0, 0.0]), np.array([W, 0.0]), np.array([W, H])
    g.poly([O, Bt, Tp])
    g.right_angle(Bt, O, Tp, px=9)
    u = np.array([math.cos(al), math.sin(al)])
    n = np.array([-math.sin(al), math.cos(al)])
    s = 0.85
    M = Tp * 0.52
    P0, P1 = M - u * s / 2, M + u * s / 2
    g.poly([P0, P1, P1 + n * s, P0 + n * s], fill='white', zorder=3)
    g.text(M + n * s / 2, 'B', size=fl.FS)
    Fp = (P0 + (P0 + n * s)) / 2
    g.arrow((Fp[0] - 1.35, Fp[1]), Fp, head=11)
    g.text((Fp[0] - 0.7, Fp[1] + 0.22), 'X')
    g.angle(O, Bt, Tp, 'α', r_px=30, label_px=44)
    return [F(g.save(), alt=('A wedge-shaped inclined plane rising to the right at angle α to the horizontal at its bottom-left corner. '
                             'A small block B rests on the sloping surface. A horizontal force of X newtons, drawn as an arrow pointing to the right, '
                             'acts on B towards the plane.'), caption='Figure 1')]


# ───────────────────────── 2022 P32 Q4: rod held by a string ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_32_Q04_U01', 'EDX_9MA0_2022_JUNE_32_Q04_U02', 'EDX_9MA0_2022_JUNE_32_Q04_U03', 'EDX_9MA0_2022_JUNE_32_Q04_U04')
def rod_string(sh, k):
    t = _txt(sh)
    m = re.search(r'uniform rod (\w)(\w) has', t)
    e1, e2 = m.group(1), m.group(2)
    pm = re.search(r'attached to the rod at the point (\w)', t)
    pc = pm.group(1)
    frac = {1: 0.5, 2: 5 / 6, 3: 0.7}[k]
    cos_th = {1: 4 / 5, 2: 5 / 13, 3: 12 / 13}[k]
    th = math.acos(cos_th)
    L = 4.2
    A = np.array([0.0, 0.0])
    B = A + L * np.array([-math.cos(th), math.sin(th)])
    C = A + (B - A) * frac
    sdir = np.array([math.sin(th), math.cos(th)])
    S = B + sdir * 1.7
    g = fl.Geo(B[0] - 1.0, 1.6, -0.9, S[1] + 0.8, scale=56)
    g.seg((B[0] - 0.9, 0), (1.4, 0))
    for x in np.arange(B[0] - 0.8, 1.4, 0.22):
        g.seg((x, 0), (x - 0.14, -0.18), lw=fl.LW_THIN)
    g.seg(A, B, lw=3.2)
    g.seg(B, S)
    g.seg((S[0] - 0.55, S[1]), (S[0] + 0.55, S[1]))
    for x in np.arange(S[0] - 0.5, S[0] + 0.55, 0.2):
        g.seg((x, S[1]), (x + 0.13, S[1] + 0.17), lw=fl.LW_THIN)
    g.ax.plot([C[0]], [C[1]], 'o', ms=7, color=fl.INK, zorder=6)
    g.angle(A, (-1, 0), B, 'θ', r_px=36, label_px=48)
    g.text(A + np.array([0.0, -0.32]), e1, va='top')
    g.text(B + np.array([-0.28, 0.12]), e2)
    g.label(C, pc, direction=(0.9, 0.6), px=13)
    return [F(g.save(), alt=(f'A rod {e1}{e2} with end {e1} on horizontal ground and end {e2} up and to the left, making an angle θ with the ground at {e1}. '
                             f'A light string is attached at {e2}, perpendicular to the rod, going up and to the right to a fixed point above. '
                             f'A particle is attached to the rod at {pc}.'), caption='Figure 2')]


# ───────────────────────── 2022 P32 Q5: path of a projectile ─────────────────────────

@fig('EDX_9MA0_2022_JUNE_32_Q05_U01', 'EDX_9MA0_2022_JUNE_32_Q05_U02', 'EDX_9MA0_2022_JUNE_32_Q05_U03', 'EDX_9MA0_2022_JUNE_32_Q05_U04')
def projectile(sh, k):
    ab = re.search(r'AB = ([\d.]+) m', _txt(sh)).group(1)
    R = 10.0
    tn = 0.8
    ht = lambda x: tn * x * (1 - x / R)
    g = fl.Geo(-1.0, R + 1.0, -1.4, tn * R / 4 + 1.0, scale=40)
    g.seg((-0.8, 0), (R + 0.8, 0))
    xs = np.linspace(0, R, 120)
    g.path([(x, ht(x)) for x in xs])
    g.arrow((2.6, ht(2.6)), (3.0, ht(3.0)), head=10)
    g.dot((0, 0))
    g.dot((R, 0))
    g.text((-0.2, -0.35), 'A', ha='right', va='top')
    g.text((R + 0.2, -0.35), 'B', ha='left', va='top')
    g.angle((0, 0), (1, 0), (1, tn), 'α', r_px=36, label_px=48)
    g.arrow((0, -0.95), (R, -0.95), both=True, head=9, lw=fl.LW_THIN)
    g.text((R / 2, -1.25), f'{ab} m', va='top')
    return [F(g.save(), alt=(f'The path of the projectile: a curved arc starting at point A on horizontal ground at an angle α to the ground, '
                             f'rising and falling to land at point B on the ground. The distance AB is {ab} m.'), caption='Figure 3')]


# ───────────────────────── 2023 P1 Q8: plan of a stage ─────────────────────────

@fig('EDX_9MA0_2023_JUNE_01_Q08_U01', 'EDX_9MA0_2023_JUNE_01_Q08_U02', 'EDX_9MA0_2023_JUNE_01_Q08_U03')
def stage(sh, k):
    t = _txt(sh)
    cone = float(re.search(r'angle COE = ([\d.]+) radians', t).group(1))
    arcl = float(re.search(r'arc length CDE = ([\d.]+) m', t).group(1))
    # one clear not-to-scale layout for every version
    cone_d = 1.95
    beta = (math.pi - cone_d) / 2
    r, OA, ob = 3.4, 2.7, 4.5
    dirC = np.array([-math.cos(beta), -math.sin(beta)])
    dirE = np.array([math.cos(beta), -math.sin(beta)])
    O = np.array([0.0, 0.0])
    A, G = np.array([-OA, 0.0]), np.array([OA, 0.0])
    B, Fp = O + dirC * ob, O + dirE * ob
    C, E = O + dirC * r, O + dirE * r
    D = np.array([0.0, -r])
    g = fl.Geo(-ob * 0.9 - 0.8, ob * 0.9 + 0.8, -r - 0.9, 0.9, scale=48)
    g.seg(A, G)
    g.seg(A, B)
    g.seg(O, B)
    g.seg(G, Fp)
    g.seg(O, Fp)
    a1 = math.degrees(math.atan2(*(C - O)[::-1])) % 360
    a2 = math.degrees(math.atan2(*(E - O)[::-1])) % 360
    g.arc(O, r, a1, a2 + 360 if a2 < a1 else a2)
    g.dot(O, size=2.6)
    g.angle(O, C, E, f'{cone:g} rad', r_px=30, label_px=58)
    g.label(A, 'A', direction=(-1, 0.4), px=11)
    g.label(G, 'G', direction=(1, 0.4), px=11)
    g.label(O, 'O', direction=(0, 1), px=11)
    g.label(B, 'B', direction=dirC, px=11)
    g.label(Fp, 'F', direction=dirE, px=11)
    g.text(C + np.array([-0.3, -0.45]), 'C')
    g.text(E + np.array([0.3, -0.45]), 'E')
    g.label(D, 'D', direction=(0, -1), px=11)
    return [F(g.save(), alt=('Plan view of a stage. The back of the stage is the straight line AOG with O at its midpoint. Two triangles ABO and GFO '
                             'lie either side of a sector OCDEO of a circle with centre O, whose arc CDE is the middle of the front of the stage. '
                             'OCB and OEF are straight lines, so B and F lie on OC and OE extended. The front of the stage is B, C, D, E, F.'),
              caption='Figure 1')]

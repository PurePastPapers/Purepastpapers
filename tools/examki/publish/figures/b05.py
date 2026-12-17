"""Batch b05: 1MA1 June 2024 1H Q12-Q19, 2H Q01-Q22, 3H Q03-Q12."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

U = 'EDX_1MA1_2024_JUNE_'


def _n(s):
    return float(str(s).replace('−', '-').replace('–', '-').strip())


def _fmt(v):
    return ('%g' % v).replace('-', '−')


# ───────────────────────────── 1H Q12: sketch graphs ─────────────────────────────

_GRAPHS = {
    '∪-shaped parabola with its vertex on the negative y-axis': lambda u: 2.2 * u * u - 0.8,
    'cubic with three x-intercepts, one at O, rising from bottom left': lambda u: 2.2 * u * (u + 0.7) * (u - 0.8),
    'reciprocal curve in the 2nd and 4th quadrants': lambda u: -0.3 / u,
    'straight line through O with negative gradient': lambda u: -0.9 * u,
    'cubic through O, decreasing (top left to bottom right) with a flat point at O': lambda u: -1.6 * u ** 3,
    'straight line with positive gradient and positive y-intercept': lambda u: 0.7 * u + 0.35,
    'cubic y = kx³ shape through O, increasing': lambda u: 1.6 * u ** 3,
    '∩-shaped parabola crossing the y-axis above O and the x-axis twice': lambda u: 0.7 - 2.2 * u * u,
    'reciprocal curve in the 1st and 3rd quadrants': lambda u: 0.3 / u,
}


@fig(U + '1H_Q12_U01', U + '1H_Q12_U02', U + '1H_Q12_U03')
def graph_set(sh, k):
    # from the spec: build.py takes the "Graph A: …" lines out of the text, as they give the answers away
    spec = next(f for f in sh['figures'] if f.get('type') == 'graph_set')
    items = list(spec['graphs'].items())
    cw, ch, hw, hh = 150, 140, 48, 40
    W, H = cw * 3, ch * 3
    p = fl.Plot(0, W, 0, H, width_px=W, height_px=H)
    desc = []
    for i, (letter, d) in enumerate(items):
        f = _GRAPHS[d.strip()]
        cx = cw * (i % 3) + cw / 2 + 4
        cy = H - ch * (i // 3) - 62
        kw = dict(arrowstyle='-|>', mutation_scale=9, lw=fl.LW_THIN, color=fl.INK, shrinkA=0, shrinkB=0)
        p.ax.annotate('', xy=(cx + hw + 8, cy), xytext=(cx - hw, cy), arrowprops=kw)
        p.ax.annotate('', xy=(cx, cy + hh + 8), xytext=(cx, cy - hh), arrowprops=kw)
        p.text((cx + hw + 14, cy), 'x', ha='left', size=fl.FS_SMALL)
        p.text((cx, cy + hh + 13), 'y', va='bottom', size=fl.FS_SMALL)
        us = np.linspace(-1, 1, 1201)
        us = us[np.abs(us) > 1e-3]
        vs = np.array([f(u) for u in us])
        ok = np.abs(vs) <= 1.0
        xs = np.where(ok, cx + us * hw, np.nan)
        ys = np.where(ok, cy + vs * hh, np.nan)
        # break at the asymptote gap for reciprocal curves
        p.ax.plot(np.where(us < 0, xs, np.nan), np.where(us < 0, ys, np.nan), color=fl.INK, lw=fl.LW, zorder=3)
        p.ax.plot(np.where(us > 0, xs, np.nan), np.where(us > 0, ys, np.nan), color=fl.INK, lw=fl.LW, zorder=3)
        p.text((cx, cy - hh - 14), letter, va='top')
        desc.append(f'Graph {letter}: {d.strip()}')
    return [F(p.save(), alt='Nine sketch graphs, each on its own x and y axes. ' + '; '.join(desc) + '.',
              after='Here are some graphs.')]


# ───────────────────────────── 1H Q13: histogram axes ─────────────────────────────

@fig(U + '1H_Q13_U01')
def histogram_grid(sh, k):
    rows = re.findall(r'\| (\d+) < t ≤ (\d+) \| (\d+) \|', sh['question_text'])
    top = max(int(f) / (int(b) - int(a)) for a, b, f in rows)
    xmax = int(rows[-1][1])
    ymax = int(math.ceil(top)) + (1 if top - math.floor(top) > 0.0 else 0)
    if ymax > 6:
        ystep, yminor = 1, 0.2
    else:
        ystep, yminor = 0.5, 0.1
    ymax = math.ceil(top / ystep) * ystep + ystep * (0 if top % ystep else 0)
    xs = 10 if xmax > 50 else 5
    p = fl.Plot(0, xmax, 0, ymax, width_px=480, height_px=300)
    p.grid(xs, ystep, xs / 5, yminor)
    p.box_axes('Time (t minutes)', 'Frequency density', x_ticks=list(fl._steps(0, xmax, xs)),
               y_ticks=list(fl._steps(0, ymax, ystep)), y_label_vertical=True)
    return [F(p.save(), alt=f'Blank grid for the histogram. Horizontal axis: time (t minutes) from 0 to {xmax} in steps of {xs}. '
                            f'Vertical axis: frequency density from 0 to {_fmt(ymax)} in steps of {_fmt(ystep)}.',
              after='On a grid, draw a histogram')]


# ───────────────────────────── sectors, triangles, quadrilaterals ─────────────────────────────

@fig(U + '1H_Q15_U01')
def sector(sh, k):
    t = sh['question_text']
    r = _n(re.search(r'radius (\d+) cm', t).group(1))
    arc = _n(re.search(r'arc AB is (\d+)π', t).group(1))
    ang = arc * math.pi / (2 * math.pi * r) * 360
    a0 = 90 - ang / 2 + 0  # symmetric about vertical
    a0 = 20 if ang < 150 else 10
    a1 = a0 + ang
    sc = 150 / r
    g = fl.Geo(-0.4 * r, 1.1 * r, -0.25 * r, 1.1 * r, scale=sc)
    O = np.array([0.0, 0.0])
    A = r * np.array([math.cos(math.radians(a0)), math.sin(math.radians(a0))])
    B = r * np.array([math.cos(math.radians(a1)), math.sin(math.radians(a1))])
    g.seg(O, A)
    g.seg(O, B)
    g.arc(O, r, a0, a1)
    g.label(O, 'O', away=(A + B) / 2, px=11)
    g.label(A, 'A', away=O)
    g.label(B, 'B', away=O)
    g.side(O, A, f'{int(r)} cm', away=B)
    g.side(O, B, f'{int(r)} cm', away=A)
    return [F(g.save(), alt=f'Sector OAB of a circle with centre O. OA and OB are both {int(r)} cm.', na=True)]


@fig(U + '1H_Q19_U01')
def similar_tri(sh, k):
    m, n = (int(v) for v in re.search(r'BC : CD = (\d+) : (\d+)', sh['question_text']).groups())
    d = 1.0
    a = math.sqrt(m / (m + n))
    s = 270
    B = np.array([0.0, 0.0])
    D = np.array([d, 0.0])
    ax_ = a * a / (2 * d)
    A = np.array([ax_, math.sqrt(a * a - ax_ * ax_)])
    C = np.array([a * a / d, 0.0])
    g = fl.Geo(-0.12, 1.12, -0.15, A[1] + 0.15, scale=s)
    g.poly([A, B, D])
    g.seg(A, C)
    for P, nm in ((A, 'A'), (B, 'B'), (C, 'C'), (D, 'D')):
        g.label(P, nm, direction={'A': 'n', 'B': 'sw', 'C': 's', 'D': 'se'}[nm])
    return [F(g.save(), alt='Triangle ABD with C on the side BD. A is joined to C, making triangle ABC inside triangle ABD. '
                            'AB = AC and AD = BD.', na=True)]


@fig(U + '2H_Q01_U01')
def right_tri(sh, k):
    ac, ab = (_n(v) for v in re.search(r'AC = (\d+) cm, AB = (\d+) cm', sh['question_text']).groups())
    cb = math.sqrt(ac * ac - ab * ab)
    sc = 230 / cb
    B = np.array([0.0, 0.0])
    C = np.array([cb, 0.0])
    A = np.array([0.0, ab])
    g = fl.Geo(-0.15 * cb, 1.1 * cb, -0.12 * cb, ab + 0.12 * cb, scale=sc)
    g.poly([A, B, C])
    g.right_angle(B, A, C)
    g.label(A, 'A', direction='nw')
    g.label(B, 'B', direction='sw')
    g.label(C, 'C', direction='se')
    g.side(A, B, f'{int(ab)} cm', away=C)
    g.side(A, C, f'{int(ac)} cm', away=B)
    return [F(g.save(), alt=f'Right-angled triangle ABC with the right angle at B. AB = {int(ab)} cm and AC = {int(ac)} cm.', na=True)]


# ───────────────────────────── 2H Q05 quadratic graphs ─────────────────────────────

_Q5 = {1: (lambda x: x * x + x, (-3, 2), (-4, 3, -2, 7)),
       2: (lambda x: x * x - 2 * x, (-1, 4), (-2, 5, -3, 9)),
       3: (lambda x: x * x - 3 * x, (-1, 4), (-2, 5, -3, 6))}


def _q5_plot(k, curve):
    f, (a, b), (x0, x1, y0, y1) = _Q5[k]
    p = fl.Plot(x0, x1, y0, y1, unit_px=28)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    if curve:
        p.fn(f, a, b)
    return p


@fig(U + '2H_Q05_U02')
def quad_blank(sh, k):
    p = _q5_plot(k, False)
    x0, x1, y0, y1 = _Q5[k][2]
    return [F(p.save(), alt=f'Blank coordinate grid, x from {_fmt(x0)} to {_fmt(x1)} and y from {_fmt(y0)} to {_fmt(y1)}, '
                            'with axes numbered in steps of 1.', after='On a grid, draw the graph')]


@fig(U + '2H_Q05_U03')
def quad_drawn(sh, k):
    p = _q5_plot(k, True)
    f, (a, b), _ = _Q5[k]
    eq = ['y = x² + x', 'y = x² − 2x', 'y = x² − 3x'][k - 1]
    return [F(p.save(), alt=f'Coordinate grid with the smooth curve {eq} drawn for x from {_fmt(a)} to {_fmt(b)}.')]


@fig(U + '2H_Q07_U01')
def quad_angles(sh, k):
    m = re.search(r'Angle A = (.+?)°, angle B = (.+?)°, angle C = (.+?)°, angle D = (.+?)°\]', sh['question_text'])
    lab = [v.strip('()') if False else v for v in m.groups()]
    P = {'A': np.array([0.35, 3.0]), 'B': np.array([0.0, 0.0]), 'C': np.array([5.2, 0.4]), 'D': np.array([4.3, 2.8])}
    g = fl.Geo(-1.2, 7.6, -0.7, 3.8, scale=52)
    g.poly([P['A'], P['B'], P['C'], P['D']])
    off = {'A': (0.78, -0.42), 'B': (1.35, 0.42), 'C': (-1.0, 0.35), 'D': (-1.1, -0.38)}
    for key, l in zip('ABCD', lab):
        g.label(P[key], key, direction={'A': 'nw', 'B': 'sw', 'C': 'se', 'D': 'ne'}[key], px=9)
        g.text(P[key] + np.array(off[key]), f'{l}°', size=fl.FS - 1.5)
    return [F(g.save(), alt='Quadrilateral ABCD with angle A = (' + lab[0] + ')°, angle B = (' + lab[1] + ')°, angle C = ('
              + lab[2] + ')°, angle D = (' + lab[3] + ')°.', na=True)]


@fig(U + '2H_Q08_U01')
def scale_triangle(sh, k):
    t = sh['question_text']
    km = _n(re.search(r'1 cm to (\d+) m', t).group(1))
    area = _n(re.search(r'area of triangle PQR on the scale drawing is (\d+) cm', t).group(1))
    qr = _n(re.search(r'real length of QR is (\d+) m', t).group(1)) / km
    pq = 2 * area / qr
    u = 250 / max(qr, pq) if max(qr, pq) > 8 else 30
    u = min(u, 22)
    g = fl.Geo(-1.2, qr + 1.2, -1.1, pq + 1.1, scale=u)
    P, Q, R = np.array([0.0, pq]), np.array([0.0, 0.0]), np.array([qr, 0.0])
    g.poly([P, Q, R])
    g.right_angle(Q, P, R, px=10)
    g.label(P, 'P', direction='nw')
    g.label(Q, 'Q', direction='sw')
    g.label(R, 'R', direction='se')
    return [F(g.save(), alt='Scale drawing of triangle PQR with a right angle at Q.')]


@fig(U + '2H_Q10_U01')
def two_tris(sh, k):
    t = sh['question_text']
    m1 = re.search(r'hypotenuse is (\d+) and the side opposite angle a is (\d+) − 2x', t)
    m2 = re.search(r'side opposite angle b is 1 \+ x and the side adjacent to angle b is (\d+)', t)
    hyp, c = int(m1.group(1)), int(m1.group(2))
    adj2 = int(m2.group(1))
    x = _n(sh['answer'])
    opp1 = c - 2 * x
    adj1 = math.sqrt(hyp ** 2 - opp1 ** 2)
    opp2 = 1 + x
    sc = 230.0 / hyp
    ox = adj1 + 4.0 * hyp / 10
    g = fl.Geo(-0.8, ox + adj2 + 0.8, -1.4 * hyp / 10, max(opp1, opp2) + 0.8, scale=sc)
    # triangle 1: right angle at lower right; angle a at left vertex
    R1 = np.array([adj1, 0.0])
    L1 = np.array([0.0, 0.0])
    T1 = np.array([adj1, opp1])
    g.poly([L1, R1, T1])
    g.right_angle(R1, L1, T1)
    g.angle(L1, R1, T1, 'a', r_px=26, label_px=38)
    g.side(L1, T1, f'{hyp}', away=R1)
    g.side(R1, T1, f'{c} − 2x', away=L1)
    # triangle 2: right angle lower left, angle b at right vertex
    L2 = np.array([ox, 0.0])
    R2 = np.array([ox + adj2, 0.0])
    T2 = np.array([ox, opp2])
    g.poly([L2, R2, T2])
    g.right_angle(L2, R2, T2)
    g.angle(R2, T2, L2, 'b', r_px=26, label_px=38)
    g.side(L2, T2, '1 + x', away=R2)
    g.side(L2, R2, f'{adj2}', away=T2)
    return [F(g.save(), alt=f'Two right-angled triangles. In the first, the hypotenuse is {hyp}, the side opposite angle a is '
                            f'{c} − 2x. In the second, the side opposite angle b is 1 + x and the side adjacent to angle b is {adj2}.',
              na=True)]


# ───────────────────────────── 2H Q11 cumulative frequency ─────────────────────────────

def _cf_data(sh):
    t = sh['question_text']
    rows = re.findall(r'(\d+) < \w ≤ (\d+) \| (\d+)', t)
    xs = [0] + [int(b) for a, b, f in rows]
    cum = np.cumsum([0] + [int(f) for a, b, f in rows])
    return xs, [int(c) for c in cum], rows


def _cf_plot(sh, curve):
    xs, cum, rows = _cf_data(sh)
    m = re.search(r'^(Time|Length|Weight) \((\w) (\w+)\) \| Frequency', sh['question_text'], re.M)
    xlab = f'{m.group(1)} ({m.group(2)} {m.group(3)})'
    rawlab = f'{m.group(1)} (${m.group(2)}$ {m.group(3)})'
    xmax, ymax = xs[-1], cum[-1]
    if xmax == 50:
        xmaj, ymaj = 10, 10
    elif xmax == 25:
        xmaj, ymaj = 5, 5
    else:
        xmaj, ymaj = 2, 10
    p = fl.Plot(0, xmax, 0, ymax, width_px=470, height_px=340)
    p.grid(xmaj, ymaj, xmaj / 5, ymaj / 5)
    p.text(((0 + xmax) / 2, -p.px_y(26)), rawlab, va='top', raw=True)
    p.box_axes('', 'Cumulative frequency', x_ticks=list(fl._steps(0, xmax, xmaj)), y_ticks=list(fl._steps(0, ymax, ymaj)))
    if curve:
        p.smooth(list(zip(xs, cum)))
        p.points(list(zip(xs, cum)))
    return p, xlab, xmaj, ymaj, xmax, ymax


@fig(U + '2H_Q11_U02')
def cf_blank(sh, k):
    xs, cum, rows = _cf_data(sh)
    t = sh['question_text']
    head = re.search(r'^(.+?) \| Frequency', t, re.M).group(1)
    var = re.search(r'\((\w) ', head).group(1)
    trs = ''.join(f'<tr><td>0 &lt; {var} ≤ {b}</td><td>{c}</td></tr>' for (a, b, f), c in zip(rows, cum[1:]))
    tab = F(html=f'<table class="xq-table"><tr><th>{re.sub(r'\((\w) ', r'(<i>\1</i> ', head)}</th><th>Cumulative frequency</th></tr>{trs}</table>',
            alt='Completed cumulative frequency table: ' + ', '.join(f'0 < {var} ≤ {b}: {c}' for (a, b, f), c in zip(rows, cum[1:])))
    p, xlab, xmaj, ymaj, xmax, ymax = _cf_plot(sh, False)
    grid = F(p.save(), alt=f'Blank grid for a cumulative frequency graph. Horizontal axis {xlab} from 0 to {xmax} in steps of {xmaj}; '
                           f'vertical axis cumulative frequency from 0 to {ymax} in steps of {ymaj}.',
             after='draw a cumulative frequency graph')
    return [tab, grid]


@fig(U + '2H_Q11_U03', U + '2H_Q11_U04')
def cf_drawn(sh, k):
    p, xlab, xmaj, ymaj, xmax, ymax = _cf_plot(sh, True)
    xs, cum, _ = _cf_data(sh)
    return [F(p.save(), alt=f'Cumulative frequency graph, {xlab} against cumulative frequency, a smooth curve through '
                            + ', '.join(f'({a}, {b})' for a, b in zip(xs, cum)) + '.')]


# ───────────────────────────── 2H Q13 inequalities grid ─────────────────────────────

@fig(U + '2H_Q13_U01')
def ineq_grid(sh, k):
    p = fl.Plot(-6, 6, -6, 6, unit_px=26)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    return [F(p.save(), alt='Blank coordinate grid, x and y from −6 to 6, axes numbered in steps of 1.')]


# ───────────────────────────── 2H Q14 velocity-time ─────────────────────────────

_VT = {1: (lambda t: (6 - t / 2) ** 2, 12, 40, 1, 5), 2: (lambda t: 0.5 * (8 - t) ** 2, 8, 35, 1, 5),
       3: (lambda t: 0.5 * (10 - t) ** 2, 10, 50, 1, 10)}


@fig(U + '2H_Q14_U01', U + '2H_Q14_U02')
def vt_graph(sh, k):
    f, T, vmax, xs, ys = _VT[k]
    p = fl.Plot(0, T, 0, vmax, width_px=480, height_px=330)
    p.grid(xs, ys, xs / 5, ys / 5)
    p.box_axes('Time (t seconds)', 'Velocity (m/s)', x_ticks=list(fl._steps(0, T, xs)), y_ticks=list(fl._steps(0, vmax, ys)))
    p.fn(f, 0, T)
    pts = ', '.join(f'({t}, {_fmt(f(t))})' for t in range(0, T + 1))
    return [F(p.save(), alt=f'Velocity-time graph: velocity (m/s) against time (t seconds), a smooth decreasing curve from '
                            f'(0, {_fmt(f(0))}) to ({T}, 0), passing through {pts}.')]


# ───────────────────────────── 2H Q17 similar cylinders ─────────────────────────────

@fig(U + '2H_Q17_U01')
def cylinders(sh, k):
    hs = [int(v) for v in re.findall(r'\d+', sh['answer'])]
    sc = 118 / max(hs)
    rr = 0.36
    g = fl.Geo(-0.8, 16.5, -1.3, max(hs) * 1.0 + 1.3, scale=1.0)
    # work in cm-like units: scale chosen so tallest = 130px
    unit = 130 / max(hs)
    g = fl.Geo(0, 1, 0, 1, scale=1)
    W = sum(2 * rr * h * unit for h in hs) + 40 * (len(hs) - 1) + 40
    g = fl.Geo(0, W, -rr * max(hs) * unit * 0.32 - 34, max(hs) * unit + 24, scale=1.0)
    x = 20
    alt = []
    for name, h in zip('LMP', hs):
        r = rr * h * unit
        cx = x + r
        fl.draw_cylinder(g, r, h * unit, centre=(cx, 0))
        g.text((cx, -r * 0.32 - 16), name)
        x += 2 * r + 40
    return [F(g.save(), alt='Three similar solid cylinders labelled L, M and P, drawn side by side with different sizes.', na=True)]


# ───────────────────────────── 2H Q19 vectors ─────────────────────────────

@fig(U + '2H_Q19_U01', U + '2H_Q19_U02')
def oacb(sh, k):
    t = sh['question_text']
    m = re.search(r'OM : MA = (\d+) : (\d+)', t)
    om, ma = (int(m.group(1)), int(m.group(2))) if m else (1, 1)
    m = re.search(r'BN : NC = (\d+) : (\d+)', t)
    bn, nc = int(m.group(1)), int(m.group(2))
    O = np.array([0.0, 0.0])
    B = np.array([2.2, 0.0])
    A = np.array([0.7, 2.0])
    C = np.array([5.2, 2.0])
    M = O + (A - O) * om / (om + ma)
    N = B + (C - B) * bn / (bn + nc)
    g = fl.Geo(-0.8, 6.0, -0.7, 2.8, scale=62)
    g.poly([O, A, C, B])
    g.seg(M, N)
    g.dot(M)
    g.dot(N)
    g.label(O, 'O', direction='sw')
    g.label(A, 'A', direction='nw')
    g.label(C, 'C', direction='ne')
    g.label(B, 'B', direction='se')
    g.label(M, 'M', direction='w', px=8)
    g.label(N, 'N', direction='e', px=8)
    out = [F(g.save(), alt='Quadrilateral OACB with OB and AC horizontal, OA and BC the slanted sides. M is on OA and N is on BC; '
                           'M and N are joined by a straight line.', na=True)]
    # the "[From part (a), MN = …]" line stays in the question as text (render.keep_as_text)
    return out


# ───────────────────────────── 2H Q21 transformations ─────────────────────────────

@fig(U + '2H_Q21_U01')
def g_graph(sh, k):
    vx, vy = {1: (2, -1), 2: (-1, -3), 3: (3, -5)}[k]
    a = 0.75
    f = lambda x: a * (x - vx) ** 2 + vy
    p = fl.Plot(-6, 6, -6, 6, unit_px=26)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    p.fn(f, -6, 6)
    cxl = vx if (vx - 1.0 > 0.3 or vx + 1.0 < -0.3) else vx - 0.7
    p.text((cxl, 4.8), 'y = g(x)')
    return [F(p.save(), alt=f'Coordinate grid, x and y from −6 to 6. The curve y = g(x) is a ∪-shaped curve with its lowest point '
                            f'at ({_fmt(vx)}, {_fmt(vy)}).')]


# ───────────────────────────── 2H Q22 tangents ─────────────────────────────

@fig(U + '2H_Q22_U01')
def tangents(sh, k):
    m = re.search(r'from the point (\w) touch the circle at (\w) and (\w)', sh['question_text'])
    Q, C, D = m.groups()
    r = 1.0
    d = 2.4
    O = np.array([0.0, 0.0])
    Qp = np.array([d, 0.0])
    ang = math.acos(r / d)
    Cp = r * np.array([math.cos(ang), math.sin(ang)])
    Dp = r * np.array([math.cos(ang), -math.sin(ang)])
    g = fl.Geo(-1.35, 3.1, -1.35, 1.35, scale=105)
    g.circle(O, r)
    g.seg(Qp, Cp)
    g.seg(Qp, Dp)
    g.seg(O, Cp)
    g.seg(O, Dp)
    g.seg(O, Qp)
    for P in (O, Cp, Dp):
        g.dot(P)
    g.label(O, 'O', direction='w', px=9)
    g.label(Cp, C, direction='ne', px=10)
    g.label(Dp, D, direction='se', px=10)
    g.label(Qp, Q, direction='e', px=9)
    return [F(g.save(), alt=f'A circle with centre O. Tangents from the point {Q} touch the circle at {C} and {D}. '
                            f'The lines O{C}, O{D} and O{Q} are drawn.', na=True)]


# ───────────────────────────── 3H Q03 prism, elevations ─────────────────────────────

def _prism_fig(b, s, L, arrow):
    h = math.sqrt(s * s - (b / 2) ** 2)
    proj = fl.Oblique(40, 0.42)
    sc = 300 / (b + 0.45 * L + 3.5)
    g = fl.Geo(-1.6, b + 0.45 * L + 3.2, -1.2, h + 0.5 * L * 0.57 + 1.0, scale=sc)
    sec = [(0, 0), (b, 0), (b / 2, h)]
    fl.draw_prism(g, sec, L, proj=proj)
    F0, F1, F2 = (proj(*p, 0) for p in sec)
    B1 = proj(b, 0, L)
    g.side(F0, F1, f'{b:g} cm', away=(b / 2, h / 2), px=8)
    g.side(F0, F2, f'{s:g} cm', away=(b / 2, 0.3 * h), px=8)
    g.side(F1, B1, f'{L:g} cm', away=F0, px=8)
    if arrow:
        mid = (proj(b, 0, L / 2) + proj(b / 2, h, L / 2)) / 2
        nrm = np.array([h, b / 2])
        nrm = nrm / np.linalg.norm(nrm)
        g.arrow(mid + nrm * g.d(78), mid + nrm * g.d(8))
    return g


@fig(U + '3H_Q03_U01')
def prism_elev(sh, k):
    t = sh['question_text']
    m = re.search(r'two sides of (\d+) cm and a base of (\d+) cm', sh['question_text']) or None
    spec = re.search(r'sides of (\d+) cm and a base of (\d+) cm.*?length of the prism is (\d+)', sh['figures'] and str(sh['figures']) or '') 
    s, b, L = {1: (5, 8, 6), 2: (5, 6, 8), 3: (3, 4, 9)}[k]
    g = _prism_fig(b, s, L, True)
    prism = F(g.save(), alt=f'Solid triangular prism. The cross-section is an isosceles triangle with two sides of {s} cm and a base of '
                            f'{b} cm. The length of the prism is {L} cm. An arrow points at the sloping {L} cm by {s} cm face from the side.', na=True)
    p = fl.Plot(0, L + 2, 0, s + 2, unit_px=28)
    p.grid(1, 1, 1, 1)
    p.poly([(1, 1), (1 + L, 1), (1 + L, 1 + s), (1, 1 + s)], lw=fl.LW)
    grid = F(p.save(), alt=f'A centimetre grid with a rectangle {L} cm wide and {s} cm high.', after='her answer on a centimetre grid'
             if k == 1 else 'answer on a centimetre grid')
    return [prism, grid]


@fig(U + '3H_Q03_U02')
def prism_plan(sh, k):
    s, b, L = {1: (5, 8, 6), 2: (5, 6, 8), 3: (3, 4, 9)}[k]
    g = _prism_fig(b, s, L, False)
    prism = F(g.save(), alt=f'Solid triangular prism. The cross-section is an isosceles triangle with two sides of {s} cm and a base of '
                            f'{b} cm. The length of the prism is {L} cm.', na=True)
    p = fl.Plot(0, 12, 0, 11, unit_px=28)
    p.grid(1, 1, 1, 1)
    grid = F(p.save(), alt='A blank centimetre grid, 12 squares wide and 11 squares high.', after='draw a plan')
    return [prism, grid]


# ───────────────────────────── 3H Q06 tree ─────────────────────────────

@fig(U + '3H_Q06_U01')
def prob_tree(sh, k):
    spec = sh['figures'][0]
    (n1, p1), (n2, _) = list(spec['first'].items())
    (m1, q1), (m2, _) = list(spec['second'].items())
    sc = 60.0
    lw1 = (max(len(n1), len(n2)) * 8.5 + 14) / sc
    lw2 = max(len(m1), len(m2)) * 8.5 / sc
    x1 = 2.9
    x2 = x1 + 0.12 + lw1 + 0.15
    x3 = x2 + 2.9
    g = fl.Geo(-0.2, x3 + lw2 + 0.5, -0.3, 4.3, scale=sc)
    root = (0.0, 2.0)

    def dots(x, y):
        g.ax.plot(np.linspace(x - 0.4, x + 0.4, 9), [y] * 9, '.', ms=1.6, color=fl.INK)

    def branch(a, b, lab, prob):
        g.seg(a, b, lw=fl.LW_THIN)
        g.text((b[0] + 0.1, b[1]), lab, ha='left')
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        up = b[1] > a[1]
        if prob == '':
            dots(mx, my + (0.3 if up else -0.3))
        else:
            g.text((mx, my + (0.12 if up else -0.12)), prob, va='bottom' if up else 'top', size=fl.FS - 0.5)

    n1y = [3.0, 1.0]
    branch(root, (x1, n1y[0]), n1, p1)
    branch(root, (x1, n1y[1]), n2, '')
    for ny, probs in zip(n1y, [(q1, ''), ('', '')]):
        for dy, lab, pr in zip((0.5, -0.5), (m1, m2), probs):
            branch((x2, ny), (x3, ny + dy), lab, pr)
    return [F(g.save(), alt=f'Probability tree diagram with two stages. First stage: {n1} with probability {p1}, {n2} with probability left blank. '
                            f'Second stage after {n1}: {m1} {q1}, {m2} blank; after {n2}: {m1} blank, {m2} blank.')]


# ───────────────────────────── 3H Q08 vectors grid ─────────────────────────────

@fig(U + '3H_Q08_U01')
def vector_grid(sh, k):
    p = fl.Plot(0, 12, 0, 11, unit_px=28)
    p.grid(1, 1, 1, 1)
    return [F(p.save(), alt='A blank centimetre grid, 12 squares wide and 11 squares high.', after='On a centimetre grid')]


# ───────────────────────────── 3H Q09 cube and pyramid ─────────────────────────────

@fig(U + '3H_Q09_U01')
def cube_pyramid(sh, k):
    s, w = {1: (5, 10), 2: (3, 4), 3: (10, 16)}[k]
    proj = fl.Oblique(35, 0.5)
    unit = 470 / (s + w + 0.41 * (s + w) + 1.4 * 0.12 * (s + w) + 2.2)
    sc = unit
    ph = 1.0 * w
    ph = w * 0.7
    cx0 = s * 0.0
    gap = 2.2 * (w / 10 + 0.3) if False else 0.12 * (s + w) + 0.8 * w * 0.2
    xoff = s + 0.5 * s * 0.82 + gap
    wd = xoff + w + 0.5 * w * 0.82 + 0.4
    top = max(s * 1.0, ph + 0.5 * w * 0.57 * 0.5)
    g = fl.Geo(-0.4 * w * 0.05 - 0.3, wd, -0.6 * w * 0.12 - 0.4, top + 0.5 * w * 0.12 + 0.6, scale=sc)
    g.scale = sc
    fl.draw_cuboid(g, s, s, s, proj=proj)
    g.side(proj(0, 0, 0), proj(s, 0, 0), f'{s} cm', away=(s / 2, s * 0.7), px=8)
    # pyramid
    ox = xoff
    FL, FR = proj(ox, 0, 0), proj(ox + w, 0, 0)
    BR, BL = proj(ox + w, 0, w), proj(ox, 0, w)
    ap = proj(ox + w / 2, ph, w / 2)
    foot = proj(ox + w / 2, 0, w / 2)
    g.poly([FL, FR, ap], lw=fl.LW)
    g.seg(FR, BR)
    g.seg(BR, ap)
    g.seg(FL, ap)
    g.seg(FL, BL, dashed=True, lw=fl.LW_THIN)
    g.seg(BL, BR, dashed=True, lw=fl.LW_THIN)
    g.seg(BL, ap, dashed=True, lw=fl.LW_THIN)
    g.seg(ap, foot, dashed=True, lw=fl.LW_THIN)
    g.right_angle(foot, ap, FR, px=7) if False else None
    hp = foot + (ap - foot) * 0.5
    g.ax.text(hp[0] - g.d(4), hp[1], fl.tex('h cm'), ha='right', va='center', fontsize=fl.FS - 0.5, zorder=6,
              bbox=dict(facecolor='white', edgecolor='none', pad=1.2))
    g.side(FL, FR, f'{w} cm', away=(ox + w / 2, ph / 2), px=8)
    g.side(FR, BR, f'{w} cm', away=FL, px=8)
    return [F(g.save(), alt=f'A cube with edges of {s} cm and a square-based pyramid with base {w} cm by {w} cm and perpendicular height h cm.', na=True)]


# ───────────────────────────── 3H Q11 box plots ─────────────────────────────

_BOX = {1: ('Time (minutes)', [('Monday', (22, 38, 46, 52, 64)), ('Thursday', (25, 34, 41, 45, 60))]),
        2: ('Mass (kg)', [('Saturday', (28, 40, 47, 50, 58)), ('Sunday', (20, 32, 43, 49, 65))]),
        3: ('Speed (mph)', [('Tuesday', (15, 30, 36, 46, 62)), ('Saturday', (24, 35, 44, 49, 60))])}


@fig(U + '3H_Q11_U01')
def box_blank(sh, k):
    lab = _BOX[k][0]
    img = fl.box_plot(10, 70, 10, label=lab, boxes=(), minor=1)
    return [F(img, alt=f'Blank grid for a box plot. Horizontal axis: {lab} from 10 to 70 in steps of 10.', after='draw a box plot')]


@fig(U + '3H_Q11_U02')
def box_two(sh, k):
    lab, boxes = _BOX[k]
    img = fl.box_plot(10, 70, 10, label=lab, boxes=boxes, minor=1)
    alt = f'Two box plots on the same {lab} scale from 10 to 70. ' + ' '.join(
        f'{n}: lowest {v[0]}, lower quartile {v[1]}, median {v[2]}, upper quartile {v[3]}, highest {v[4]}.' for n, v in boxes)
    return [F(img, alt=alt)]


# ───────────────────────────── 3H Q12 enlargement ─────────────────────────────

@fig(U + '3H_Q12_U01')
def enlarge_grid(sh, k):
    tri = {1: [(2, 1), (4, 1), (2, 2)], 2: [(-2, 1), (-1, 1), (-1, 3)], 3: [(1, 1), (2, 1), (1, 2)]}[k]
    p = fl.Plot(-8, 8, -8, 8, unit_px=24)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    p.poly(tri, lw=fl.LW)
    cx = sum(x for x, y in tri) / 3
    cy = sum(y for x, y in tri) / 3
    lx = {1: 3.6, 2: -2.7, 3: 2.4}[k]
    ly = {1: 2.0, 2: 3.1, 3: 1.3}[k]
    p.text((lx, ly), 'T') if False else p.text((lx, ly), 'T')
    return [F(p.save(), alt='Coordinate grid, x and y from −8 to 8, showing triangle T with vertices '
              + ', '.join(f'({_fmt(x)}, {_fmt(y)})' for x, y in tri) + '.')]

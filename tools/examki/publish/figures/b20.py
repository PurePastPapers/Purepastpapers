"""Edexcel 1MA1 June 2023 Paper 2H: Q16 histogram, Q19 right triangle, Q20 vectors, Q21 graph grids, Q23 similar triangles, Q24 octagons."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2023_JUNE_2H_'


@fig(P + 'Q16_U01', P + 'Q16_U02')
def histogram(sh, k):
    spec = sh['figures'][0]
    bars = [(b['from'], b['to'], b['height_cm']) for b in spec['bars']]
    text = sh['question_text']
    # consistency: frequencies quoted in the stem must match the bars (k per cm^2 constant)
    m30 = re.search(r'(\d+) \w+ (?:waited|travelled|worked|used)[^\n]* between 30 and 40', text)
    if m30:
        h30 = [b[2] for b in bars if b[0] == 30][0]
        kk = int(m30.group(1)) / (h30 * 10)
        m40 = re.search(r'(\d+) \w+ [^\n]*between 40 and 60', text)
        if m40 and len(bars) == 4:
            assert abs(bars[3][2] * 20 * kk - int(m40.group(1))) < 1e-6, 'bar 40-60 disagrees with stem'
    ymax = math.ceil(max(b[2] for b in bars)) + 1
    unit = 38
    p = fl.Plot(0, 65, 0, ymax, width_px=65 / 5 * unit, height_px=ymax * unit)
    p.grid(5, 1, 1, 0.2)
    for lo, hi, h in bars:
        p.poly([(lo, 0), (lo, h), (hi, h), (hi, 0)], fill='white')
    p.box_axes(spec['x_label'][0].upper() + spec['x_label'][1:], 'Frequency density',
               x_ticks=range(0, 61, 10), y_ticks=[0], y_label_vertical=False)
    desc = '; '.join(f'{lo} to {hi}: {h:g} cm' for lo, hi, h in bars)
    drawn = 'with the bar from 40 to 60 not drawn' if len(bars) == 3 else 'complete'
    return [F(p.save(), alt=f'Histogram on graph paper, {drawn}. Horizontal axis: {spec["x_label"]}, 0 to 60 in tens, 1 cm representing 5. '
                            f'Vertical axis: Frequency density, with no scale. Bar heights: {desc}.')]


@fig(P + 'Q19_U01')
def right_triangle(sh, k):
    spec = sh['figures'][0]
    A, B, C = spec['vertices']          # right angle at the middle letter B, x at the third letter C
    assert spec['right_angle'] == B and list(spec['angle_marked']) == [C]
    given = {m.group(1): float(m.group(2)) for m in re.finditer(r'\b([A-Z]{2}) = ([\d.]+) cm', sh['question_text'])}
    d = {}
    for key, v in given.items():
        d[frozenset(key)] = v
    kab, kbc, kac = frozenset(A + B), frozenset(B + C), frozenset(A + C)
    assert len(d) == 2
    if kac in d and kab in d:
        d[kbc] = math.sqrt(d[kac] ** 2 - d[kab] ** 2)
    elif kac in d and kbc in d:
        d[kab] = math.sqrt(d[kac] ** 2 - d[kbc] ** 2)
    else:
        d[kac] = math.hypot(d[kab], d[kbc])
    ab, bc, ac = d[kab], d[kbc], d[kac]
    lab = {kab: given.get(A + B), kbc: given.get(B + C), kac: given.get(A + C)}
    s = 28
    g = fl.Geo(-2, bc + 2, -1.2, ab + 1.2, scale=s)
    pB, pC, pA = (0, 0), (bc, 0), (0, ab)
    g.poly([pA, pB, pC])
    g.right_angle(pB, pA, pC)
    g.angle(pC, pB, pA, 'x', r_px=34, label_px=46)
    g.label(pA, A, direction='n', px=12)
    g.label(pB, B, direction='sw', px=12)
    g.label(pC, C, direction='e', px=12)
    for (X, Y), key, away in (((pA, pB), kab, pC), ((pB, pC), kbc, pA), ((pA, pC), kac, pB)):
        if lab[key] is not None:
            g.side(X, Y, f'{lab[key]:g} cm', away=away)
    given_txt = ', '.join(f'{k} = {v:g} cm' for k, v in given.items())
    return [F(g.save(), na=True, alt=f'Right-angled triangle {A}{B}{C} with the right angle at {B}, {A}{B} vertical, '
                                     f'{B}{C} horizontal along the bottom, {A}{C} the hypotenuse, labelled {given_txt}, '
                                     f'and the angle at {C} marked x.')]


@fig(P + 'Q20_U01')
def vectors(sh, k):
    spec = sh['figures'][0]
    A, B, C = spec['vertices']
    m = re.search(rf'{A}M : M{B} = (\d+) : (\d+)', sh['question_text'])
    r1, r2 = int(m.group(1)), int(m.group(2))
    assert spec['ratio'] == f'{r1}:{r2}'
    pA, pC, pB = np.array([0, 0.0]), np.array([6.4, 0]), np.array([4.6, 4.2])
    M = pA + (pB - pA) * r1 / (r1 + r2)
    g = fl.Geo(-1.2, 7.6, -1.1, 5.2, scale=48)
    g.poly([pA, pB, pC])
    g.ticks(pA, M, 1)
    g.dot(M, size=2.5)
    # arrow heads on AC (a) and BC (b)
    for X, Y, lab, away in ((pA, pC, 'a', pB), (pB, pC, 'b', pA)):
        mid = (X + Y) / 2
        d = (Y - X) / np.linalg.norm(Y - X)
        g.arrow(mid - d * 0.02, mid + d * 0.12, head=11, lw=0.1)
        n = np.array([-d[1], d[0]])
        if np.dot(n, mid - away) < 0:
            n = -n
        g.text(mid + n * g.d(14), rf'$\mathbf{{{lab}}}$', raw=True)
    g.label(pA, A, direction='sw')
    g.label(pB, B, direction='n')
    g.label(pC, C, direction='se')
    g.label(M, 'M', direction='w', px=9)
    return [F(g.save(), alt=f'Triangle {A}{B}{C} with {A}{C} along the base and {B} at the top. An arrow along {A}{C} points from {A} '
                            f'to {C} and is labelled a. An arrow along {B}{C} points from {B} to {C} and is labelled b. '
                            f'The point M is marked on {A}{B}.', na=False)]


def _f_points(sh):
    pts = sh['figures'][0]['points']
    xr, yr = sh['figures'][0]['x_range'], sh['figures'][0]['y_range']
    assert xr == [-6, 6] and yr == [-5, 5]
    for x, y in pts:
        assert -6 <= x <= 6 and -5 <= y <= 5
    return pts


def _grid():
    p = fl.Plot(-7, 7, -5, 5, unit_px=26)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1, x_every=2, y_every=2)
    return p


@fig(P + 'Q21_U01', P + 'Q21_U02')
def f_graphs(sh, k):
    pts = _f_points(sh)
    p = _grid()
    p.line_pts = pts
    p.curve([a for a, _ in pts], [b for _, b in pts], lw=fl.LW * 1.3)
    desc = ', '.join(f'({a}, {b})' for a, b in pts)
    first = F(p.save(), alt=f'Graph of y = f(x) on a coordinate grid, x from -6 to 6 and y from -5 to 5, made of straight line segments '
                            f'joining the points {desc}.')
    q = _grid()
    fr = 'f(x) − ' if 'f(x) −' in sh['question_text'] else 'f(−x)'
    anchor = 'On the grid below'
    second = F(q.save(), after=anchor, alt='Blank coordinate grid, x from -6 to 6 and y from -5 to 5, with axes labelled x and y, '
                                           'on which the graph is to be drawn.')
    return [first, second]


@fig(P + 'Q23_U01')
def similar(sh, k):
    m = re.search(r'AB : BC : CD = (\d+) : (\d+) : (\d+)', sh['question_text'])
    n1, n2, n3 = (int(v) for v in m.groups())
    t = [n1, n1 + n2, n1 + n2 + n3]
    H = 4.4
    f = H / t[2]
    half = 0.36
    apex = np.array([0.0, H])
    def R(i): return np.array([half * t[i] * f, H - t[i] * f])
    def L(i): return np.array([-half * t[i] * f, H - t[i] * f])
    g = fl.Geo(-2.2, 2.2, -0.5, H + 0.5, scale=50)
    g.path([L(2), apex, R(2)])
    g.path([L(2), R(2)])
    for i in range(2):
        g.path([L(i), R(i)])
    for i in range(3):
        g.parallel(L(i), R(i), at=0.5 if i else 0.5)
    g.label(apex, 'A', direction='n', px=10)
    for i, (l, r) in enumerate(zip('GFE', 'BCD')):
        g.label(L(i), l, direction='w' if i < 2 else 'sw', px=9)
        g.label(R(i), r, direction='e' if i < 2 else 'se', px=9)
    return [F(g.save(), na=True, alt=f'Triangle ADE with apex A at the top. B, C, D lie on one side with AB : BC : CD = {n1} : {n2} : {n3}, '
                                     f'and G, F, E lie on the other side. The lines GB, FC and ED are parallel, marked with arrows, '
                                     f'giving three similar triangles ABG, ACF and ADE.')]


@fig(P + 'Q24_U01')
def octagons(sh, k):
    s = 1.0
    w = s * (1 + math.sqrt(2))
    H = w + s / 2
    q = (w + s) / 2
    u = (w - s) / 2
    def octagon(cx, cy):
        return [(cx + s / 2, cy + w / 2), (cx - s / 2, cy + w / 2), (cx - w / 2, cy + s / 2), (cx - w / 2, cy - s / 2),
                (cx - s / 2, cy - w / 2), (cx + s / 2, cy - w / 2), (cx + w / 2, cy - s / 2), (cx + w / 2, cy + s / 2)]
    shape = [(0, w), (u, q), (q, q), (q, u), (w, 0), (q, -u), (q, -q), (u, -q), (0, -w), (-u, -q), (-q, -q), (-q, -u),
             (-w, 0), (-q, u), (-q, q), (-u, q)]
    ext = H + w / 2 + 0.15
    g = fl.Geo(-ext, ext, -ext, ext, scale=36)
    g.poly(shape, fill=fl.SHADE, lw=0.01)
    for cx, cy in [(w / 2, H), (-w / 2, H), (w / 2, -H), (-w / 2, -H), (H, w / 2), (H, -w / 2), (-H, w / 2), (-H, -w / 2)]:
        g.poly(octagon(cx, cy))
    return [F(g.save(), alt='Eight identical regular octagons arranged in a ring in four pairs: a pair at the top, bottom, left and right, '
                            'each pair sharing a side and touching the next pair at a vertex. The space enclosed in the middle, a square '
                            'with a triangular point on each side, is shaded.')]

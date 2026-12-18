"""EDX 1MA1 November 2023 Paper 2H: Q16 (trapezium), Q18 (midpoint quadrilateral), Q21 (Venn diagram)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2023_NOVEMBER_2H_'


def _num(s):
    return fl._fmt(float(s))


@fig(P + 'Q16_U01')
def trapezium(sh, k):
    spec = sh['figures'][0]
    txt = sh['question_text']
    ab = float(re.search(r'AB = ([\d.]+) cm', txt).group(1))
    bc = float(re.search(r'BC = ([\d.]+) cm', txt).group(1))
    a = float(re.search(r'DAB = (\d+)', txt).group(1))
    d = float(re.search(r'ADB = (\d+)', txt).group(1))
    assert (ab, bc, a, d) == (spec['AB'], spec['BC'], spec['angle_DAB'], spec['angle_ADB'])
    # A at origin, AB along +x; AD leaves A at angle a from AB (pointing down-left when a > 90)
    ad = ab * math.sin(math.radians(180 - a - d)) / math.sin(math.radians(d))
    u = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))])
    A = np.array([0.0, 0.0])
    B = np.array([ab, 0.0])
    D = A + ad * u
    C = B + bc * u
    pts = [A, B, C, D]
    g = fl.Geo(min(p[0] for p in pts) - 1.2, max(p[0] for p in pts) + 3.2,
               min(p[1] for p in pts) - 1.0, 1.2, scale=24)
    g.poly([A, B, C, D])
    g.seg(B, D)
    cen = (A + B + C + D) / 4
    g.label(A, 'A', away=cen)
    g.label(B, 'B', away=cen)
    g.label(C, 'C', away=cen)
    g.label(D, 'D', away=cen)
    g.side(A, B, f'{_num(ab)} cm', away=cen)
    g.side(B, C, f'{_num(bc)} cm', away=cen)
    g.parallel(A, D, 1, at=0.45)
    g.parallel(B, C, 1, at=0.45)
    g.angle(A, B, D, f'{a:.0f}°', r_px=34, label_px=44)
    g.angle(D, A, B, f'{d:.0f}°', r_px=34, label_px=44)
    return [F(g.save(), na=True,
              alt=f'Trapezium ABCD with AD parallel to BC (arrow marks). AB = {_num(ab)} cm at the top, BC = {_num(bc)} cm on '
                  f'the right, angle DAB = {a:.0f}°. The diagonal BD is drawn and angle ADB = {d:.0f}°.')]


@fig(P + 'Q18_U01')
def midpoint_quad(sh, k):
    spec = sh['figures'][0]
    V = spec['vertices']
    mids = spec['midpoints']
    assert [v + w for v, w in zip(V, V[1:] + V[:1])] == list(mids.keys())
    pos = {V[0]: (0.0, 0.0), V[1]: (3.9, 2.8), V[2]: (5.6, 0.9), V[3]: (4.1, -1.9)}
    g = fl.Geo(-1.0, 6.8, -2.9, 3.8, scale=44)
    g.poly([pos[v] for v in V])
    cen = np.mean([pos[v] for v in V], axis=0)
    for v in V:
        g.label(pos[v], v, away=cen)
    for i, v in enumerate(V):
        w = V[(i + 1) % 4]
        M = (np.array(pos[v]) + np.array(pos[w])) / 2
        # one small tick across the side at its midpoint, as the original marks E, F, G, H
        d = np.array(pos[w]) - np.array(pos[v])
        nrm = np.array([-d[1], d[0]]) / np.hypot(*d) * g.d(5)
        g.seg(M - nrm, M + nrm, lw=fl.LW_THIN)
        g.label(M, mids[v + w], away=cen, px=14)
    mid_txt = ', '.join(f'{m} on {s}' for s, m in mids.items())
    return [F(g.save(), alt=f'Quadrilateral {"".join(V)}. Each midpoint is marked with a small tick across its side: {mid_txt}.')]


@fig(P + 'Q21_U01')
def venn_stamps(sh, k):
    t = sh['question_text']
    m = re.search(r'only in A is (.+?); the number in both A and B is (.+?); the number only in B is (.+?); '
                  r'the number in neither A nor B is (\d+)', t)
    a, ab, b, out = m.groups()
    img = fl.venn(('A', 'B'), regions={'A': a, 'AB': ab, 'B': b, 'out': out})
    return [F(img, alt=f'Venn diagram with universal set ℰ and two overlapping sets A and B. Only A: {a}. Both A and B: {ab}. '
                       f'Only B: {b}. Outside both sets: {out}.')]

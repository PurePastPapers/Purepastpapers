"""Edexcel 1MA1 June 2023 Paper 3H diagrams: Q14, Q16, Q17, Q18, Q19 (Q23 has no figure in the original)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P_ = 'EDX_1MA1_2023_JUNE_3H_'


def _fig(sh):
    return sh['figures'][0]


def _num(x):
    return f'{x:g}'


# ───────────────────────────── Q14 triangle + sector ─────────────────────────────

@fig(P_ + 'Q14_U01')
def tri_sector(sh, k):
    d = _fig(sh)
    AB, AO, al, be = d['AB'], d['AO'], d['angle_A'], d['angle_BOC']
    t = sh.get('question_text_before_fixes', sh['question_text'])
    m = re.search(r'AB = (\d+) cm, AO = (\d+) cm and angle OAB = (\d+)°.*angle BOC = (\d+)°', t, re.S)
    assert [AB, AO, al, be] == [float(v) for v in m.groups()]
    A = np.array([0.0, 0.0])
    O = np.array([float(AO), 0.0])
    B = AB * np.array([math.cos(math.radians(al)), math.sin(math.radians(al))])
    r = float(np.hypot(*(B - O)))
    thB = math.degrees(math.atan2(B[1] - O[1], B[0] - O[0]))
    C = O + r * np.array([math.cos(math.radians(thB - be)), math.sin(math.radians(thB - be))])
    xs = [A[0], B[0], O[0] + r, O[0] - r]
    g = fl.Geo(min(A[0], B[0]) - 1.2, O[0] + r + 1.2, min(-0.9, C[1] - 1.0), B[1] + 1.2, scale=max(14, 300 / (O[0] + r - min(A[0], B[0]))))
    cen = (A + B + O) / 3
    g.poly([A, B, O])
    g.sector(O, r, thB - be, thB)
    g.seg(O, C)
    g.angle(A, O, B, f'{al:g}°')
    g.angle(O, B, C, f'{be:g}°')
    g.side(A, B, f'{AB:g} cm', away=O)
    g.side(A, O, f'{AO:g} cm', away=B)
    g.label(A, 'A', away=B)
    g.label(B, 'B', away=O)
    g.label(O, 'O', direction=(0.0, -1.0))
    g.label(C, 'C', away=O)
    return [F(g.save(), na=True, after='centre O', alt=f'Triangle OAB with AB = {AB:g} cm, AO = {AO:g} cm and angle OAB = {al:g}°. OBC is a sector of a '
                                      f'circle with centre O and angle BOC = {be:g}°, joined to the triangle along OB. A, O and C are labelled.')]


# ───────────────────────────── Q16 enlargement grid ─────────────────────────────

@fig(P_ + 'Q16_U01')
def enlargement(sh, k):
    d = _fig(sh)
    obj = d['object']
    lo, hi = d['grid']
    m = re.search(r'Its vertices are \((.*?)\), \((.*?)\), \((.*?)\)', sh.get('question_text_before_fixes', sh['question_text']).replace('−', '-'))
    assert [[int(v) for v in s.split(',')] for s in m.groups()] == obj
    p = fl.Plot(lo, hi, lo, hi, unit_px=24)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1, x_every=2, y_every=2)
    p.poly(obj, fill=fl.SHADE)
    cx = sum(v[0] for v in obj) / 3
    cy = sum(v[1] for v in obj) / 3
    p.text((cx, cy - 0.2), r'$\mathbf{T}$', raw=True)
    vs = '; '.join(f'({a}, {b})' for a, b in obj)
    return [F(p.save(), alt=f'Coordinate grid with x and y axes from {lo} to {hi}, 1 unit squares. Triangle T, shaded, has vertices {vs}.')]


# ───────────────────────────── Q17 gradient of a curve ─────────────────────────────

@fig(P_ + 'Q17_U01')
def gradient_curve(sh, k):
    d = _fig(sh)
    pts = d['points']
    ymax_data = max(y for _, y in pts)
    assert pts[0][0] == 0 and pts[-1][0] == 4 and 0 < d['tangent_at'] < 4
    if ymax_data > 50:
        ymax, major, minor = 100, 10, 2
    else:
        ymax, major, minor = 30, 5, 1
    assert ymax_data <= ymax
    p = fl.Plot(0, 4.5, 0, ymax, width_px=440, height_px=400)
    p.grid(1, major, 0.2, minor)
    p.box_axes(d['x_label'], d['y_label'], x_ticks=range(0, 5), y_ticks=range(0, ymax + 1, major))
    p.smooth(pts)
    return [F(p.save(), before='Time (', alt=f"A graph of {d['y_label']} against {d['x_label']} on graph paper. The horizontal axis runs from 0 to 4.5 "
                            f"in steps of 1 and the vertical axis from 0 to {ymax} in steps of {major}. A smooth curve rises from "
                            f"({_num(pts[0][0])}, {_num(pts[0][1])}) getting steeper to ({_num(pts[-1][0])}, {_num(pts[-1][1])}).")]


# ───────────────────────────── Q18 frustum ─────────────────────────────

@fig(P_ + 'Q18_U01')
def frustum(sh, k):
    d = _fig(sh)
    R, L, s = float(d['base_radius']), float(d['large_slant']), float(d['small_slant'])
    t = sh.get('question_text_before_fixes', sh['question_text'])
    assert f'{s:g} cm' in t and f'{L:g} cm' in t and f'{R:g} cm' in t
    H = math.sqrt(L * L - R * R)
    f = s / L
    rt = R * f
    yt = H * (1 - f)
    e = 0.3
    u = 3.4 / R          # scale so that R is about 3.4 units
    R, H2, rt2, yt2 = R * u, H * u, rt * u, yt * u
    g = fl.Geo(-R - 3.6, R + 3.2, -R * e - 0.9, H2 + 0.9, scale=34)
    g.ellipse((0, 0), 2 * R, 2 * R * e, t1=180, t2=360)
    g.ellipse((0, 0), 2 * R, 2 * R * e, t1=0, t2=180, dashed=True, lw=fl.LW_THIN)
    g.ellipse((0, yt2), 2 * rt2, 2 * rt2 * e)
    g.seg((-R, 0), (-rt2, yt2))
    g.seg((R, 0), (rt2, yt2))
    g.seg((-rt2, yt2), (0, H2), dashed=True, lw=fl.LW_THIN)
    g.seg((rt2, yt2), (0, H2), dashed=True, lw=fl.LW_THIN)
    # slant height arrows, offset from the cone outline
    n = np.array([-H2, -R]) / math.hypot(H2, R)       # outward normal of the left edge
    off = 0.55
    g.arrow(np.array([-R, 0]) + off * n, np.array([0, H2]) + off * n, both=True)
    g.side((-R, 0), (0, H2), f'{L:g} cm', away=(R, H2 / 2), px=22)
    nr = np.array([H2, R]) / math.hypot(H2, R)
    g.arrow(np.array([rt2, yt2]) + 0.45 * nr, np.array([0, H2]) + 0.45 * nr, both=True)
    mid = np.array([rt2 / 2, (yt2 + H2) / 2]) + 0.45 * nr + 0.3 * nr
    g.text(mid, f'{s:g} cm', ha='left')
    g.dot((0, 0), size=2.5)
    g.arrow((0, 0), (R, 0), head=8)
    g.text((R / 2, -0.12), f'{R / u:g} cm', va='top')
    return [F(g.save(), na=True, alt=f'A solid frustum made by removing a small cone from a large cone. The large cone has base radius '
                                      f'{R / u:g} cm and slant height {L:g} cm; the small cone removed from the top has slant height {s:g} cm. '
                                      f'The cut part of the large cone is drawn with dashed lines.')]


# ───────────────────────────── Q19 exponential graph drawn wrongly ─────────────────────────────

@fig(P_ + 'Q19_U01')
def wrong_exp(sh, k):
    t = sh.get('question_text_before_fixes', sh['question_text'])
    m = re.search(r'The grid has x from 0 to (\d+) and y from 0 to (\d+)', t)
    xmax, ymax_stem = int(m.group(1)), int(m.group(2))
    ymax = int(math.ceil(ymax_stem / 5.0) * 5)
    major, minor = (10, 2) if ymax >= 60 else (5, 1)
    if k == 1:
        base, xs = 2, [0, 1, 2, 3, 4]
        f = lambda x: 2.0 ** x
        desc = 'a smooth curve through (0, 1), (1, 2), (2, 4), (3, 8) and (4, 16) that stops at x = 4'
    elif k == 2:
        f = lambda x: 2.0 ** x
        desc = 'a smooth curve through (0, 1), (1, 2), (2, 4) and (3, 8)'
    else:
        f = lambda x: 3.0 ** x
        desc = 'three straight line segments joining (0, 1), (1, 3), (2, 9) and (3, 27)'
    p = fl.Plot(0, xmax, 0, ymax, unit_px=None, width_px=300 if xmax == 4 else 360, height_px=380)
    p.grid(1, major, 0.2, minor)
    p.cross_axes(1, major)
    if k == 1:
        p.curve(np.linspace(0, 4, 200), [f(x) for x in np.linspace(0, 4, 200)])
    elif k == 2:
        p.curve(np.linspace(0, 3, 200), [f(x) for x in np.linspace(0, 3, 200)])
    else:
        assert 'joins them with straight line' in t
        p.curve([0, 1, 2, 3], [1, 3, 9, 27])
    return [F(p.save(), alt=f'A graph on a grid with x from 0 to {xmax} and y from 0 to {ymax}, gridlines every {major} on y. '
                            f'The drawn graph is {desc}.')]


# ───────────────────────────── text fixes ─────────────────────────────

text_fix(P_ + 'Q14_U01',
         (r'\[Diagram, not accurately drawn:[^\]]*\]', 'OAB is a triangle.\nOBC is a sector of a circle, centre O.'))
text_fix(P_ + 'Q17_U01',
         (r'\[The graph of.*?Points on the curve:\s*', ''),
         (r'(\d)\]\n', r'\1\n'))
text_fix(P_ + 'Q18_U01',
         (r'from a large cone\.', 'from a large cone\nas shown in the diagram.'))

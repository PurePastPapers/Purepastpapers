"""Edexcel 1MA1 November 2022 Paper 2H: Q11 (cumulative frequency graph and blank box-plot grid), Q16, Q17, Q18, Q20."""

import math
import re

import numpy as np

import figlib as fl
from fractions import Fraction

from figures import F, fig, text_fix

P = 'EDX_1MA1_2022_NOVEMBER_2H_'


def _spec(sh, typ):
    for f in sh['figures']:
        if f['type'] == typ:
            return f
    raise AssertionError(typ)


@fig(P + 'Q11_U01')
def q11_cf_and_box_grid(sh, k):
    q = sh['question_text']
    pts = _spec(sh, 'cumulative_frequency_graph')['points']
    n = int(re.search(r'(\d+) students each', q).group(1))
    ymax = n
    assert ymax == n and pts[-1][1] == n and pts[0][1] == 0
    lo = int(re.search(r'least time taken was (\d+)', q).group(1))
    hi = int(re.search(r'greatest time taken was (\d+)', q).group(1))
    xmax = hi // 20 * 20 + 20
    assert pts[0][0] == lo and pts[-1][0] == hi
    xt = list(range(0, xmax + 1, 20))
    p = fl.Plot(0, xmax, 0, ymax, width_px=460, height_px=400)
    p.grid(10, 10, 2, 2)
    p.box_axes('Time taken (seconds)', 'Cumulative frequency', x_ticks=xt, y_ticks=range(0, ymax + 1, 10))
    p.smooth([tuple(t) for t in pts])
    a = fl.Plot(0, xmax, 0, 3, width_px=460, height_px=120)
    a.grid(10, 1, 2, 0.2)
    a.box_axes('Time taken (seconds)', '', x_ticks=xt)
    a.ax.plot([0, 0], [0.05, 3], color='white', lw=3, zorder=5)
    alt1 = (f'Cumulative frequency graph on graph paper: time taken (seconds) from 0 to {xmax} across, cumulative frequency from 0 to '
            f'{ymax} up. A smooth increasing curve through ' + ', '.join(f'({x}, {y})' for x, y in pts) + '.')
    alt2 = f'A blank grid with a horizontal axis for time taken (seconds) from 0 to {xmax}, for drawing the box plot.'
    return [F(p.save(), alt=alt1), F(a.save(), alt=alt2, after='On a grid')]


@fig(P + 'Q16_U01')
def q16_lines(sh, k):
    q = sh['question_text']
    spec = _spec(sh, 'region')
    ln = spec['lines']
    x1 = int(re.fullmatch(r'x = (-?\d+)', ln['L1']).group(1))
    y2 = int(re.fullmatch(r'y = (-?\d+)', ln['L2']).group(1))
    m3, b3 = (re.fullmatch(r'y = (-?[\d/]+)x \+ (-?\d+)', ln['L3']).groups())
    m4, b4 = (re.fullmatch(r'y = (-?[\d/]+)x \+ (-?\d+)', ln['L4']).groups())
    m3, m4, b3, b4 = float(Fraction(m3)), float(Fraction(m4)), int(b3), int(b4)
    a3, a4 = -b3 / m3, -b4 / m4
    # region: x >= x1, y <= y2, y >= m3 x + b3, y >= m4 x + b4; vertices in order
    ix = (b4 - b3) / (m3 - m4)
    V = [(x1, m4 * x1 + b4), (x1, y2), ((y2 - b3) / m3, y2), (ix, m3 * ix + b3)]
    for v, w in zip(sorted(V), sorted(map(tuple, spec['vertices']))):
        assert abs(v[0] - w[0]) < 1e-6 and abs(v[1] - w[1]) < 1e-6, (V, spec['vertices'])
    ip = spec['interior_point']
    assert ip[0] > x1 and ip[1] < y2 and ip[1] > m3 * ip[0] + b3 and ip[1] > m4 * ip[0] + b4
    ymax = int(math.ceil(y2 / 2.0) * 2) + 2
    p = fl.Plot(-8, 8, -8, ymax, unit_px=24)
    p.grid(1, 1, 1, 1)
    p.cross_axes()
    p.shade([V[0], V[1], V[2], V[3]])
    p.line((x1, -8), (x1, ymax))
    p.line((-8, y2), (8, y2))
    p.line((-8, m3 * -8 + b3), (8, m3 * 8 + b3))
    p.line((-8, m4 * -8 + b4), (8, m4 * 8 + b4))
    alt = (f'Coordinate grid from −8 to 8 on both axes with four straight lines: a vertical line x = {x1}, a horizontal line y = {y2}, '
           f'a line through ({a3:g}, 0) and (0, {b3}) and a line through (0, {b4}) and ({a4:g}, 0). The quadrilateral they bound, with '
           f'corners at ' + ', '.join(f'({x:.1f}, {y:.1f})' for x, y in V) + ', is shaded.')
    return [F(p.save(), alt=alt)]


@fig(P + 'Q17_U01')
def q17_prisms(sh, k):
    q = sh['question_text']
    s = _spec(sh, 'similar_prisms')
    va, vb = (float(v) for v in re.search(r'volume of prism A is ([\d.]+) cm³\s*The volume of prism B is ([\d.]+) cm³', q).groups())
    b = float(re.search(r'length of the base of the triangle is ([\d.]+) cm', q).group(1))
    area = float(re.search(r'area of the triangle is ([\d.]+) cm²', q).group(1))
    assert (va, vb, b, area) == (s['A']['volume'], s['B']['volume'], s['B']['base'], s['B']['triangle_area'])
    f = (vb / va) ** (1 / 3)
    assert abs(f - round(f)) < 1e-6
    hb = 2 * area / b
    sc = 1 / f
    dx, dy = 0.75 * b, 0.42 * b  # receding edge direction (prism length), scaled with the prism
    def draw(g, ox, s_):
        bb, hh = b * s_, hb * s_
        d = np.array([dx * s_, dy * s_])
        A0, A1, A2 = np.array([ox, 0.0]), np.array([ox + bb, 0.0]), np.array([ox, hh])
        g.poly([A0, A1, A2], fill=fl.SHADE)
        g.seg(A2, A2 + d)
        g.seg(A2 + d, A1 + d)
        g.seg(A1, A1 + d)
        g.right_angle(A0, A1, A2, px=8)
        return A0, A1, A2, d
    gap = 2.0
    wb = b + dx
    g = fl.Geo(-1.8 - 0.3, b / f + gap + wb + 0.3, -2.3, hb + dy + 0.4, scale=17)
    A0, A1, A2, d = draw(g, 0, sc)
    ox = b * sc + dx * sc + gap
    B0, B1, B2, dB = draw(g, ox, 1.0)
    g.text((A0[0] - g.d(6), (A0[1] + A2[1]) / 2), 'h cm', ha='right')
    g.text(((B0 + B1)[0] / 2, -g.d(14)), f'{b:g} cm')
    g.text((B0[0] + g.d(5), hb * 0.17), f'{area:g} cm²', ha='left')
    g.text(((A0[0] + A1[0] + dx * sc) / 2, -2.0), 'Prism A')
    g.text(((B0[0] + B1[0] + dx) / 2, -2.0), 'Prism B')
    alt = (f'Two similar triangular prisms, A on the left and B on the right, each with a right-angled triangular cross section '
           f'shaded. Prism A is smaller; its triangle has height h cm. Prism B has base {b:g} cm and triangle area {area:g} cm². '
           f'Labelled Prism A and Prism B.')
    return [F(g.save(), alt=alt, na=True)]


@fig(P + 'Q18_U01')
def q18_triangle(sh, k):
    q = sh['question_text']
    sp = _spec(sh, 'triangle')
    a, c = (float(v) for v in sp['sides_with_included_angle'])
    th = int(sp['included_angle'])
    t = math.radians(th / 2)
    sc = 24.0 / max(a, c)
    Pt = np.array([0.0, 0.0])
    # bisector points straight down, tilted so the triangle is not symmetric
    rot = math.radians(-6)
    ang1, ang2 = math.radians(270) - t + rot, math.radians(270) + t + rot
    A = Pt + a * 0.7 * np.array([math.cos(ang1), math.sin(ang1)])
    C = Pt + c * 0.7 * np.array([math.cos(ang2), math.sin(ang2)])
    pts = np.array([Pt, A, C])
    x0, y0 = pts.min(0) - 1.6
    x1, y1 = pts.max(0) + 1.6
    g = fl.Geo(x0, x1, y0, y1, scale=40)
    g.poly([Pt, A, C])
    cen = pts.mean(0)
    g.angle(Pt, A, C, f'{th}°', r_px=20, label_px=34)
    g.side(Pt, A, f'{a:g} cm', away=cen, px=10)
    g.side(Pt, C, f'{c:g} cm', away=cen, px=10)
    alt = (f'A triangle with two sides of lengths {a:g} cm and {c:g} cm meeting at the top vertex, where the angle between them is {th}°.')
    return [F(g.save(), alt=alt, na=True)]


@fig(P + 'Q20_U01')
def q20_cuboid(sh, k):
    q = sh['question_text']
    ad = float(re.search(r'AD = (\d+) cm', q).group(1))
    fd = float(re.search(r'FD = (\d+) cm', q).group(1))
    ang = float(re.search(r'Angle GHF = (\d+)°', q).group(1))
    sp = _spec(sh, 'cuboid')
    assert (sp['AD'], sp['FD'], sp['angle_GHF']) == (ad, fd, ang)
    h = math.sqrt(fd ** 2 - ad ** 2)           # AF = DE
    dep = ad * math.tan(math.radians(ang))     # GF
    sc = 22.0 / max(ad, h)
    proj = fl.Oblique(angle=16, k=0.5)
    w, hh, d = ad * sc, h * sc, dep * sc
    # front face: A top-left, D top-right, F bottom-left, E bottom-right; back face B, C, G, H
    Pt = {'F': proj(0, 0, 0), 'E': proj(w, 0, 0), 'D': proj(w, hh, 0), 'A': proj(0, hh, 0),
          'G': proj(0, 0, d), 'H': proj(w, 0, d), 'C': proj(w, hh, d), 'B': proj(0, hh, d)}
    allp = np.array(list(Pt.values()))
    x0, y0 = allp.min(0) - 1.6
    x1, y1 = allp.max(0) + 1.6
    g = fl.Geo(x0, x1, y0, y1, scale=17)
    g.poly([Pt['A'], Pt['D'], Pt['E'], Pt['F']])
    g.path([Pt['A'], Pt['B'], Pt['C'], Pt['H'], Pt['E']])
    g.seg(Pt['D'], Pt['C'])
    g.seg(Pt['B'], Pt['G'], dashed=True, lw=fl.LW_THIN)
    g.seg(Pt['G'], Pt['H'], dashed=True, lw=fl.LW_THIN)
    g.seg(Pt['F'], Pt['G'], dashed=True, lw=fl.LW_THIN)
    cen = allp.mean(0)
    for n_, pt in Pt.items():
        g_dir = {'A': (-1, 0.3), 'F': (-1, -0.3), 'G': (-0.7, 0.7), 'B': (0, 1), 'C': (0.5, 1), 'D': (-1, -0.7),
                 'E': (0.3, -1), 'H': (1, -0.3)}[n_]
        g.label(pt, n_, direction=g_dir, px=12)
    alt = ('A cuboid ABCDEFGH drawn in perspective. Front face A (top left), D (top right), E (bottom right), F (bottom left); '
           'back face B (top left), C (top right), H (bottom right), G (bottom left). Hidden edges BG, GH and GF are dashed.')
    return [F(g.save(), alt=alt, na=True)]


text_fix(P + 'Q11_U01', (r'\n*\[The graph is[^\n]*\]\n*', '\n\n'))
text_fix(P + 'Q16_U01',
         (r'Four straight lines are drawn on a coordinate grid\.', 'The shaded region shown on the grid is bounded by four straight lines.'),
         (r'\nLine L\d[^\n]*', ''),
         (r'\n*The four lines bound[^\n]*', ''),
         (r'inequalities that define the region', 'inequalities that define the shaded region'))
text_fix(P + 'Q18_U01', (r'\nTwo sides of the triangle have lengths[^\n]*', ''))
text_fix(P + 'Q20_U01', (r'\nABCD is the top face[^\n]*', ''), (r'\nAD is parallel to FE[^\n]*', ''))

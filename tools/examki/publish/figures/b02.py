"""Batch b02: 1MA1 November 2020 (1H, 2H, 3H) and the first units of November 2021 1H."""

import math
import re

import numpy as np
from matplotlib.path import Path

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2020_NOVEMBER_'
Q = 'EDX_1MA1_2021_NOVEMBER_'


# ───────────────────────────── helpers ─────────────────────────────

def _geo(pts, width_px=None, height_px=None, margin_px=30):
    """Geo canvas fitted around the points (dict or list), scaled to a width or a height in CSS px."""
    A = np.array(list(pts.values()) if isinstance(pts, dict) else pts, float)
    x0, y0 = A.min(axis=0)
    x1, y1 = A.max(axis=0)
    scale = (width_px / (x1 - x0)) if width_px else (height_px / (y1 - y0))
    m = margin_px / scale
    return fl.Geo(x0 - m, x1 + m, y0 - m, y1 + m, scale=scale)


def _nums(text, pattern, cast=float):
    m = re.search(pattern, text)
    return [cast(v.replace('−', '-')) for v in m.groups()]


def _centroid(pts):
    return np.mean(np.array(pts, float), axis=0)


def _cgrid(xmin, xmax, ymin, ymax, unit=24, **kw):
    """Pearson coordinate grid with numbered axes (squares of one unit)."""
    p = fl.Plot(xmin, xmax, ymin, ymax, unit_px=unit)
    p.grid(1, 1, 1, 1)
    p.cross_axes(**kw)
    return p


def _tri_label(p, tri, other, name):
    """Letter for a shape on a grid, placed just outside the shape on the side away from the other shape."""
    c = _centroid(tri)
    d = c - _centroid(other)
    d = d / (np.hypot(*d) or 1)
    path = Path(np.array(tri, float))
    q = c.copy()
    for _ in range(80):
        if not path.contains_point(q):
            break
        q = q + d * 0.1
    q = q + d * 0.45
    p.text(q, name)



def _axis_labels(p, xl, yl, y_ticks, fmt=None):
    """Axis titles with units upright (literal text, bypassing the italic-variable rule)."""
    fmt = fmt or fl._fmt
    longest = max(len(fmt(y)) for y in y_ticks)
    p.text(((p.xmin + p.xmax) / 2, p.ymin - p.px_y(26)), xl, va='top', raw=True)
    p.text((p.xmin - p.px_x(14 + 7 * longest), (p.ymin + p.ymax) / 2), yl, ha='right', rotation=90, raw=True)


# ───────────────────────────── 1H Q08: prism on the floor ─────────────────────────────

@fig(P + '1H_Q08_U01')
def prism_floor(sh, k):
    h = float(re.search(r'height (\d+) m', sh['question_text']).group(1))
    hu = 0.8 * h
    section = [(0, 0), (4.0, 0), (3.2, hu), (0.8, hu)]
    proj = fl.Oblique(32, 0.5)
    g = fl.Geo(-1.8, 8.2, -0.9, hu + 3.2, scale=34)
    fl.draw_prism(g, section, 3.4, proj)
    g.seg((-0.7, 0), (7.2, 0), lw=fl.LW_THIN)
    g.arrow((-0.5, 0), (-0.5, hu), both=True, head=7, lw=fl.LW_THIN)
    g.text((-0.65, hu / 2), f'{h:g} m', ha='right')
    return [F(g.save(), alt=f'A prism standing on a horizontal floor. Its cross-section is a trapezium; the height of the prism is marked {h:g} m.', na=True)]


# ───────────────────────────── 1H Q22: two shaded shapes ─────────────────────────────

@fig(P + '1H_Q22_U01')
def ring_and_circle(sh, k):
    t = sh['question_text']
    ang = float(re.search(r'angle (\d+)°', t).group(1))
    inner, outer = re.search(r'radius (\([^)]*\)) cm from a sector of the circle with radius (\([^)]*\)) cm', t).groups()
    dia = re.search(r'diameter (\([^)]*\)) cm', t).group(1)
    r, R = 1.5, 3.3
    th = np.radians(np.linspace(0, ang, 60))
    pts = [(R * math.cos(a), R * math.sin(a)) for a in th] + [(r * math.cos(a), r * math.sin(a)) for a in th[::-1]]
    top = R * math.sin(math.radians(ang)) if ang < 90 else R
    g = fl.Geo(-2.0, 8.4, -2.3, top + 0.6, scale=40)
    g.poly(pts, fill=fl.SHADE)
    e = math.radians(ang)
    g.arc((0, 0), 0.55, 0, ang, lw=fl.LW_THIN)
    g.text((0.95 * math.cos(e / 2) + 0.12, 0.95 * math.sin(e / 2)), f'{ang:g}°', size=fl.FS - 1.5)
    for y, x1, lab, dy in ((-0.5, r, inner, -0.15), (-1.35, R, outer, -0.15)):
        g.arrow((0, y), (x1, y), head=7, both=True, lw=fl.LW_THIN)
        g.text((x1 / 2, y + dy), f'{lab} cm', va='top', size=fl.FS - 1.5)
    g.text((R * 0.62 * math.cos(e / 2) + 0.3, R * 0.62 * math.sin(e / 2) + 0.35), 'A')
    # shape B
    c = (6.2, 1.4)
    g.circle(c, 1.4, fill=fl.SHADE)
    g.seg((c[0] - 1.4, c[1]), (c[0] + 1.4, c[1]), lw=fl.LW_THIN)
    g.text((c[0], c[1] + 0.35), 'B')
    g.text((c[0], c[1] - 0.2), f'{dia} cm', va='top', size=fl.FS - 1.5)
    return [F(g.save(), alt=f'Shape A is a ring-shaped sector with angle {ang:g}° at the centre, between radius {inner} cm and '
                            f'radius {outer} cm, shaded. Shape B is a shaded circle with diameter {dia} cm.', na=True)]


# ───────────────────────────── 2H Q02 and 2021 1H Q02: blank Venn diagram ─────────────────────────────

@fig(P + '2H_Q02_U01', Q + '1H_Q02_U01')
def venn_blank(sh, k):
    return [F(fl.venn(('A', 'B'), universal='ξ'), alt='Empty Venn diagram: a rectangle labelled ξ containing two overlapping '
                                                       'circles labelled A and B, with no numbers in any region.')]


# ───────────────────────────── 2H Q04: blank grid for y = cubic ─────────────────────────────

@fig(P + '2H_Q04_U02')
def cubic_grid(sh, k):
    ymin, ymax = {1: (-13, 5), 2: (-6, 12), 3: (-7, 11)}[k]
    p = fl.Plot(-2.4, 2.4, ymin, ymax, width_px=360, height_px=(ymax - ymin) * 21)
    p.grid(1, 1, 0.2, 1)
    p.cross_axes(1, 1)
    return [F(p.save(), alt=f'Blank grid for drawing a graph: x axis from −2 to 2 in steps of 1 (each square 0.2 wide), y axis '
                            f'from {ymin} to {ymax} in steps of 1.')]


# ───────────────────────────── 2H Q05: right-angled triangle ─────────────────────────────

@fig(P + '2H_Q05_U01')
def right_triangle(sh, k):
    t = sh['question_text']
    hyp = re.search(r'hypotenuse is (\d+) mm', t).group(1)
    ang = float(re.search(r'angle is (\d+)°', t).group(1))
    opposite = 'opposite' in t
    L = 4.4
    a = math.radians(ang)
    A, C, B = np.array([0, 0.0]), np.array([L * math.cos(a), 0.0]), np.array([L * math.cos(a), L * math.sin(a)])
    g = _geo([A, B, C], width_px=300 if L * math.cos(a) > 2.5 else 230, margin_px=34)
    g.poly([A, C, B])
    g.right_angle(C, A, B)
    cen = _centroid([A, B, C])
    g.side(A, B, f'{hyp} mm', away=C, px=11)
    if opposite:
        g.side(B, C, 'x mm', away=A)
    else:
        g.side(A, C, 'x mm', away=B)
    g.angle(A, C, B, f'{ang:g}°', r_px=30 if ang < 35 else 24, label_px=44 if ang < 35 else 36)
    where = 'opposite' if opposite else 'next to'
    return [F(g.save(), alt=f'A right-angled triangle. The hypotenuse is labelled {hyp} mm. One angle is {ang:g}°. The side '
                            f'labelled x mm is {where} the {ang:g}° angle.', na=True)]


# ───────────────────────────── 2H Q07: triangle and quarter circle ─────────────────────────────

@fig(P + '2H_Q07_U01')
def triangle_quarter(sh, k):
    ab, ac = _nums(sh['question_text'], r'AB = (\d+) m and AC = (\d+) m')
    r = math.sqrt(ac * ac - ab * ab)
    s = 0.8 / 8 if False else 1.0
    Cc, B, A = np.array([0.0, 0.0]), np.array([r, 0.0]), np.array([r, ab])
    D = np.array([0.0, -r])
    g = _geo([Cc, B, A, D], width_px=280, margin_px=30)
    g.poly([Cc, B, A])
    g.sector((0, 0), r, -90, 0)
    g.right_angle(B, Cc, A)
    g.right_angle(Cc, B, D)
    g.label(A, 'A', away=Cc)
    g.label(B, 'B', direction=(1, -0.3))
    g.label(Cc, 'C', direction=(-1, 0.6))
    g.side(A, Cc, f'{ac:g} m', away=B, px=10)
    g.side(A, B, f'{ab:g} m', away=Cc, px=10)
    return [F(g.save(), alt=f'A right-angled triangle ABC with the right angle at B, AB = {ab:g} m and AC = {ac:g} m. Below side CB '
                            f'is a quarter circle with centre C and radius CB, sharing the side CB with the triangle.', na=True)]


# ───────────────────────────── 2H Q09: Aisha's box plot ─────────────────────────────

@fig(P + '2H_Q09_U01')
def aisha_box(sh, k):
    vals = _nums(sh['question_text'], r'least value (\d+), lower quartile (\d+), median (\d+), upper quartile (\d+), greatest value (\d+)')
    lo, hi, step, label = {1: (130, 190, 10, 'Height (cm)'), 2: (10, 40, 5, 'Mass (kg)'), 3: (0, 25, 5, 'Height (m)')}[k]
    p = fl.Plot(lo, hi, 0, 2.6, width_px=470, height_px=132)
    p.grid(step, 0.5, step / 5, 0.5, y0=0, y1=2.6)
    p.box_axes('', '', x_ticks=fl._steps(lo, hi, step))
    p.text(((lo + hi) / 2, -p.px_y(26)), label, va='top', raw=True)
    y = 1.3
    mn, q1, me, q3, mx = vals
    p.poly([(q1, y - 0.6), (q3, y - 0.6), (q3, y + 0.6), (q1, y + 0.6)], fill='white')
    p.line((me, y - 0.6), (me, y + 0.6))
    p.line((mn, y), (q1, y))
    p.line((q3, y), (mx, y))
    p.line((mn, y - 0.35), (mn, y + 0.35))
    p.line((mx, y - 0.35), (mx, y + 0.35))
    img = p.save()
    return [F(img, after='Her box plot shows',
              alt=f'Aisha\'s box plot on a scale from {lo} to {hi}: minimum {vals[0]:g}, lower quartile {vals[1]:g}, median {vals[2]:g}, '
                  f'upper quartile {vals[3]:g}, maximum {vals[4]:g}. Axis label: {label}.')]


# ───────────────────────────── 2H Q12: petrol graph ─────────────────────────────

@fig(P + '2H_Q12_U01')
def petrol_graph(sh, k):
    (x0, y0), (x1, y1) = (_nums(sh['question_text'], r'from \((\d+), (\d+)\) to \((\d+), (\d+)\)')[i:i + 2] for i in (0, 2))
    xmax = {1: 450, 2: 300, 3: 350}[k]
    ymax = {1: 50, 2: 60, 3: 40}[k]
    ytick = 10
    p = fl.Plot(0, xmax, 0, ymax, width_px=440, height_px=ymax * 6.4 + 20)
    p.grid(50, 5, 10, 1)
    p.box_axes('', '', x_ticks=fl._steps(0, xmax, 50), y_ticks=fl._steps(0, ymax, ytick))
    _axis_labels(p, r'Distance ($d$ kilometres)', r'Volume ($v$ litres)', fl._steps(0, ymax, ytick))
    p.line((x0, y0), (x1, y1), lw=fl.LW + 0.2)
    return [F(p.save(), alt=f'Graph of volume v litres against distance d kilometres, on a grid. A straight line from ({x0:g}, {y0:g}) '
                            f'to ({x1:g}, {y1:g}). The d axis goes to {xmax} in steps of 50, the v axis to {ymax} in steps of 10.')]


# ───────────────────────────── 2H Q13: triangle with two angles ─────────────────────────────

@fig(P + '2H_Q13_U01')
def tri_two_angles(sh, k):
    t = sh['question_text']
    acb, bac = _nums(t, r'Angle ACB = (\d+)°, angle BAC = (\d+)°')
    ac = float(re.search(r'AC = ([\d.]+) cm', t).group(1))
    ab = ac * math.sin(math.radians(acb)) / math.sin(math.radians(acb + bac))
    a = math.radians(bac)
    A, C = np.array([0.0, 0.0]), np.array([ac, 0.0])
    B = np.array([ab * math.cos(a), ab * math.sin(a)])
    g = _geo([A, B, C], width_px=360, margin_px=32)
    g.poly([A, B, C])
    g.label(A, 'A', direction=(-1, -0.6))
    g.label(C, 'C', direction=(1, -0.6))
    g.label(B, 'B', direction=(0, 1))
    g.side(A, C, f'{ac:g} cm', away=B, px=10)
    g.angle(A, C, B, f'{bac:g}°', r_px=34, label_px=52)
    g.angle(C, A, B, f'{acb:g}°', r_px=30, label_px=46)
    return [F(g.save(), alt=f'Triangle ABC with AC = {ac:g} cm along the bottom, angle BAC = {bac:g}° at A and angle ACB = {acb:g}° at C.',
              na=True)]


# ───────────────────────────── 2H Q15 and 3H Q11: transformations on a grid ─────────────────────────────

@fig(P + '2H_Q15_U01')
def transform_ab(sh, k):
    shapes = {s['label']: s['vertices'] for s in sh['figures'][0]['shapes']}
    A, B = shapes['A'], shapes['B']
    allv = np.array(A + B, float)
    xmin, xmax = min(-7, int(allv[:, 0].min()) - 1), max(7, int(allv[:, 0].max()) + 1)
    ymin, ymax = min(-8, int(allv[:, 1].min()) - 1), max(7, int(allv[:, 1].max()) + 1)
    p = _cgrid(xmin, xmax, ymin, ymax, unit=24)
    p.poly(A)
    p.poly(B)
    _tri_label(p, A, B, 'A')
    if k == 2:
        p.text((-2.8, 0.35), 'B')
    else:
        _tri_label(p, B, A, 'B')
    fmt = lambda v: '(' + ', '.join(f'{c:g}'.replace('-', '−') for c in v) + ')'
    return [F(p.save(), alt=f'Coordinate grid, x from {xmin} to {xmax} and y from {ymin} to {ymax}, with triangle A with vertices '
                            f'{", ".join(fmt(v) for v in A)} and triangle B with vertices {", ".join(fmt(v) for v in B)}.')]


@fig(P + '3H_Q11_U01', P + '3H_Q11_U02')
def triangle_p(sh, k):
    Pv = sh['figures'][0]['shapes'][0]['vertices']
    p = _cgrid(-7, 7, -7, 7, unit=26)
    p.poly(Pv)
    c = _centroid(Pv)
    p.text(c + np.array([0.0, 0.0]) if False else _p_label(Pv), 'P')
    fmt = lambda v: '(' + ', '.join(f'{c:g}'.replace('-', '−') for c in v) + ')'
    return [F(p.save(), alt=f'Coordinate grid from −7 to 7 on both axes with triangle P, vertices {", ".join(fmt(v) for v in Pv)}.')]


def _p_label(tri):
    """Label point just outside the triangle, away from the origin."""
    c = _centroid(tri)
    d = c / (np.hypot(*c) or 1)
    path = Path(np.array(tri, float))
    q = c.copy()
    for _ in range(80):
        if not path.contains_point(q):
            break
        q = q + d * 0.1
    return q + d * 0.45


# ───────────────────────────── 2H Q18: cone with a circle round it ─────────────────────────────

@fig(P + '2H_Q18_U01')
def cone_circle(sh, k):
    d, l, s = _nums(sh['question_text'], r'base diameter of (\d+) cm and a slant height of (\d+) cm.*?slant height of (\d+) cm above', int) \
        if False else (None, None, None)
    t = sh['question_text']
    d = float(re.search(r'base diameter of (\d+) cm', t).group(1))
    l = float(re.search(r'slant height of (\d+) cm\.', t).group(1))
    s = float(re.search(r'at a slant height of (\d+) cm above', t).group(1))
    r = d / 2
    h = math.sqrt(l * l - r * r)
    f = 3.0 / h          # drawing units per cm so that height is 3
    r, h = r * f, h * f
    ratio = 0.32
    u = max(s / l, 0.38)    # not to scale: keep the circle clear of the base
    cy, cr = u * h, r * (1 - u)
    g = fl.Geo(-r - 1.5, r + 1.6, -r * ratio - 0.75, h + 0.5, scale=64)
    # grey part above the circle
    th = np.radians(np.linspace(180, 360, 60))
    front = [(cr * math.cos(a), cy + cr * ratio * math.sin(a)) for a in th]
    g.poly([(0, h)] + front, fill=fl.SHADE, lw=0)
    fl.draw_cone(g, r, h, ratio=ratio)
    g.ellipse((0, cy), 2 * cr, 2 * cr * ratio, t1=180, t2=360)
    g.ellipse((0, cy), 2 * cr, 2 * cr * ratio, t1=0, t2=180, dashed=True, lw=fl.LW_THIN)
    g.seg((-r, 0), (r, 0), dashed=True, lw=fl.LW_THIN)
    g.text((0, -0.14), f'{d:g} cm', va='top', size=fl.FS - 1)
    nl = np.array([-h, r]) / math.hypot(h, r) * 0.5
    A1, B1 = np.array([-r, 0]) + nl, np.array([0, h]) + nl
    g.arrow(A1, B1, both=True, lw=fl.LW_THIN, head=8)
    M1 = (A1 + B1) / 2
    g.ax.text(M1[0], M1[1], fl.tex(f'{l:g} cm'), ha='center', va='center', fontsize=fl.FS, zorder=8,
              bbox=dict(boxstyle='square,pad=0.2', fc='white', ec='none'))
    g.side((r, 0), (cr, cy), f'{s:g} cm', away=(-r, h / 2), px=8)
    return [F(g.save(), alt=f'A solid cone with base diameter {d:g} cm (marked across the base) and slant height {l:g} cm (marked on the '
                            f'left side). A circle round the cone is {s:g} cm along the slant from the base (marked on the right side); '
                            f'the curved surface above the circle is shaded grey.', na=True)]


# ───────────────────────────── 2H Q21: f(x) on a grid ─────────────────────────────

@fig(P + '2H_Q21_U01')
def f_on_grid(sh, k):
    pts = sh['figures'][0]['points']
    p = _cgrid(-5, 5, -4, 5, unit=28)
    p.smooth(pts)
    lab_x = {1: (-3.0, 3.2), 2: (1.0, 3.2), 3: (4.0, 2.3)}[k]
    top = max(pts, key=lambda q: q[1])
    p.text((top[0] + (-0.55 if k != 3 else 0.55), top[1] + 0.35), 'y = f(x)' if False else '', size=fl.FS)
    ptxt = ', '.join('(' + f'{a:g}, {b:g}'.replace('-', '−') + ')' for a, b in pts)
    return [F(p.save(), alt=f'Coordinate grid with x from −5 to 5 and y from −4 to 5, showing a smooth curve through {ptxt}.')]


# ───────────────────────────── 3H Q05: tree diagram with blanks ─────────────────────────────

@fig(P + '3H_Q05_U01')
def spinner_tree(sh, k):
    n = _nums(sh['question_text'], r'Spinner A is a (\d)-sided.*Spinner B is a (\d)-sided', int) if False else None
    spec = sh['figures'][0]['branches']
    num = re.search(r'lands on (\d)', spec[0]).group(1)
    yes, no = num, f'not {num}'
    g = fl.Geo(-0.3, 8.6, -2.9, 2.9, scale=50)
    dots = lambda x, y: g.ax.plot(np.linspace(x - 0.4, x + 0.4, 9), [y] * 9, '.', ms=1.6, color=fl.INK)
    root = (0, 0)
    for i, (yy, lab) in enumerate(((1.4, yes), (-1.4, no))):
        g.seg(root, (2.6, yy), lw=fl.LW_THIN)
        g.text((2.72, yy), lab, ha='left')
        dots(1.25, yy / 2 + (0.3 if yy > 0 else -0.3))
        for yy2, lab2 in ((yy + 0.7, yes), (yy - 0.7, no)):
            g.seg((4.1 if i == 0 else 4.1, yy), (7.2, yy2), lw=fl.LW_THIN)
            g.text((7.32, yy2), lab2, ha='left')
            dots(5.65, (yy + yy2) / 2 + (0.3 if yy2 > yy else -0.3))
    img = g.save()
    return [F(img, alt=f'Probability tree diagram with two stages (spinner A, then spinner B). Each stage has two branches, '
                       f'"{yes}" and "{no}". All six branch probabilities are left blank to be completed.')]


# ───────────────────────────── 3H Q06: simultaneous equations by graph ─────────────────────────────

@fig(P + '3H_Q06_U01')
def lines_graph(sh, k):
    t = sh['question_text']
    e1, e2 = sh['figures'][0]['lines']
    fs = {
        1: (lambda x: (18 - 4 * x) / 5, lambda x: -2 * x),
        2: (lambda x: (3 * x + 26) / 7, lambda x: -x / 2),
        3: (lambda x: (13 - 2 * x) / 5, lambda x: -3 * x),
    }[k]
    p = _cgrid(-10, 5, -3, 9, unit=26, x_every=1, y_every=1)
    x0, x1 = -10, 5
    for f in fs:
        xs = np.linspace(x0, x1, 400)
        p.curve(xs, [f(x) for x in xs], lw=fl.LW)
    pos = {
        1: ((-6.8, 7.6, 'right'), (1.8, -1.9, 'left')),
        2: ((4.9, 6.6, 'right'), (-9.6, 6.4, 'left')),
        3: ((-9.7, 7.2, 'left'), (-3.3, 8.6, 'right')),
    }[k]
    lab2 = e2
    if k == 2:
        lab2 = r'$y=-\frac{1}{2}x$'
    for (x, y, ha), e in zip(pos, (e1, lab2)):
        p.text((x, y), e, size=fl.FS - 1, ha=ha, raw=e.startswith('$'))
    return [F(p.save(), alt=f'Coordinate grid with x from −10 to 5 and y from −3 to 9. Two straight lines are drawn and labelled: '
                            f'{e1} and {e2}.')]


@fig(P + '3H_Q06_U02')
def quad_graph(sh, k):
    a, b, c = {1: (1, -2, -4), 2: (1, -5, 3), 3: (1, 3, 1)}[k]
    eq = sh['figures'][0]['equation']
    p = fl.Plot(-4, 6, -8, 8, width_px=330, height_px=330)
    p.grid(1, 1, 0.2, 0.2)
    p.cross_axes(1, 1, y_every=1)
    p.fn(lambda x: a * x * x + b * x + c, -4, 6)
    return [F(p.save(), alt=f'Graph of {eq} on a grid with x from −4 to 6 and y from −8 to 8: a U-shaped curve crossing the x axis twice.')]


# ───────────────────────────── 3H Q09: prism with pentagon section ─────────────────────────────

@fig(P + '3H_Q09_U01')
def house_prism(sh, k):
    t = sh['question_text']
    w, h = _nums(t, r'a (\d+) cm by (\d+) cm rectangle')
    ang = float(re.search(r'base angles of the triangle are (\d+)°', t).group(1))
    L = float(re.search(r'prism is (\d+) cm long', t).group(1))
    H = h + (w / 2) * math.tan(math.radians(ang))
    ww = 3.6
    hh = min(h / w * ww, 5.6) if k != 2 else h / w * ww
    HH = hh + (ww / 2) * math.tan(math.radians(ang))
    section = [(0, 0), (ww, 0), (ww, hh), (ww / 2, HH), (0, hh)]
    D = 1.35 * ww
    proj = fl.Oblique(30, 0.5)
    g = fl.Geo(-1.4, ww + 0.866 * 0.5 * D + 1.0, -1.0, HH + 0.5 * 0.5 * D + 0.5, scale=38)
    fl.draw_prism(g, section, D, proj, hidden=False)
    g.seg((0, hh), (ww, hh), dashed=True, lw=fl.LW_THIN)
    g.angle((0, hh), (ww / 2, HH), (ww, hh), f'{ang:g}°', r_px=26, label_px=42)
    cen = np.array([ww / 2 + 0.2, HH / 2])
    g.side((0, 0), (ww, 0), f'{w:g} cm', away=(ww / 2, HH / 2), px=9)
    g.side((0, 0), (0, hh), f'{h:g} cm', away=(ww / 2, hh / 2), px=9)
    B, F2 = proj(ww, 0, 0), proj(ww, 0, D)
    g.side(B, F2, f'{L:g} cm', away=(ww / 2, HH / 2), px=9)
    return [F(g.save(), alt=f'A prism whose cross-section is a rectangle {w:g} cm wide and {h:g} cm high with an isosceles triangle on '
                            f'top of the {w:g} cm side; the base angles of the triangle are {ang:g}°. The length of the prism is {L:g} cm.',
              na=True)]


# ───────────────────────────── 3H Q13: inequalities ─────────────────────────────

@fig(P + '3H_Q13_U01')
def ineq_grid(sh, k):
    p = _cgrid(-3, 8, -3, 8, unit=28)
    return [F(p.save(), after='Label the region R.',
              alt='Blank coordinate grid with x from −3 to 8 and y from −3 to 8, for drawing the inequalities.')]


@fig(P + '3H_Q13_U02')
def region_s(sh, k):
    m, n, c = {1: (3, 1 / 3, 8), 2: (2, 1 / 2, 9), 3: (5, 1 / 4, 10)}[k]
    xa = c / (m + 1)           # y = m x meets x + y = c
    xb = c / (1 + n)           # y = n x meets x + y = c
    pts = [(0, 0), (xa, m * xa), (xb, n * xb)]
    p = _cgrid(0, 10, 0, 10, unit=26)
    p.shade(pts)
    p.poly(pts)
    # label S inside
    cx, cy = _centroid(pts)
    p.text((cx, cy), 'S')
    fm = lambda v: f'({v:.2f}'.rstrip('0').rstrip('.') + ')'
    return [F(p.save(), alt=f'Coordinate grid with x and y from 0 to 10. A shaded triangle S with one vertex at the origin, bounded by '
                            f'the lines through the origin with gradients {m:g} and {n:g} and by the line x + y = {c}. '
                            f'The triangle is labelled S.')]


# ───────────────────────────── 3H Q14: circle and tangent ─────────────────────────────

@fig(P + '3H_Q14_U01')
def circle_tangent(sh, k):
    t = sh['question_text']
    dee, bdf = _nums(t, r'Angle DEF = (\d+)° and angle BDF = (\d+)°')
    # one fixed, not-to-scale layout for every version (the angles are given, not to be measured)
    angB, angD, angE, angF = 90.0, 25.0, -75.0, -160.0
    pos = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    B, D, E, Fp = pos(angB), pos(angD), pos(angE), pos(angF)
    Aa, Cc = np.array([1.55, 1.0]), np.array([-1.55, 1.0])
    g = fl.Geo(-1.9, 1.9, -1.45, 1.45, scale=105)
    g.circle((0, 0), 1)
    g.seg(Cc, Aa)
    g.poly([B, D, E, Fp])
    g.seg(B, Fp)
    g.seg(D, Fp)
    g.label(B, 'B', direction=(0.3, 1), px=12)
    g.label(D, 'D', away=(0, 0), px=12)
    g.label(E, 'E', away=(0, 0), px=12)
    g.label(Fp, 'F', away=(0, 0), px=12)
    g.label(Aa, 'A', direction=(0, 1), px=11)
    g.label(Cc, 'C', direction=(0, 1), px=11)
    g.angle(D, B, Fp, f'{bdf:g}°', r_px=22, label_px=48)
    g.angle(E, D, Fp, f'{dee:g}°', r_px=13, label_px=27)
    return [F(g.save(), alt=f'A circle through points B, D, E and F. ABC is the tangent at B (A on the D side, C on the F side). Chords '
                            f'BD, DE, EF, FB and DF are drawn. Angle BDF is {bdf:g}° and angle DEF is {dee:g}°.', na=True)]


# ───────────────────────────── 3H Q16: speed-time graphs ─────────────────────────────

@fig(P + '3H_Q16_U01', P + '3H_Q16_U02')
def speed_time(sh, k):
    spec = sh['figures'][0]
    pts = spec['points']
    xmax = spec['x_axis']['max']
    ymax = spec['y_axis']['max']
    top = max(q[1] for q in pts)
    xs, ys = fl.catmull_rom(pts, 12)
    ys = np.minimum(ys, top)
    ys = np.maximum(ys, 0)
    p = fl.Plot(0, xmax, 0, ymax, width_px=470, height_px=ymax * 14 + 20 if ymax <= 24 else 330)
    p.grid(20, 4, 5, 1)
    p.box_axes('', '', x_ticks=fl._steps(0, xmax, 20), y_ticks=fl._steps(0, ymax, 4))
    _axis_labels(p, 'Time (s)', 'Speed (m/s)', fl._steps(0, ymax, 4))
    p.curve(xs, ys)
    return [F(p.save(), alt=f'Speed-time graph on a grid, time in seconds from 0 to {xmax} and speed in m/s from 0 to {ymax}. The curve '
                            f'starts at the origin, rises gradually (curving upwards at first) to {top:g} m/s at the point where the '
                            f'curve levels off, then continues as a horizontal line to {xmax} seconds.')]


# ───────────────────────────── 3H Q17: histogram ─────────────────────────────

@fig(P + '3H_Q17_U01')
def histogram(sh, k):
    spec = sh['figures'][0]
    bars = spec['bars']
    lo, hi = bars[0]['from'], bars[-1]['to']
    top = max(b['frequency_density'] for b in bars)
    ystep = {1: 2, 2: 1, 3: 0.5}[k]
    ymax = math.ceil(top / ystep) * ystep + (ystep if top + 1e-9 >= math.ceil(top / ystep) * ystep else 0)
    ymax = max(ymax, top + 0.01)
    gx = {1: (2, 1), 2: (10, 5), 3: (10, 5)}[k]
    p = fl.Plot(lo, hi, 0, ymax, width_px=470, height_px=290)
    p.grid(gx[0], ystep, gx[1], ystep / 5 if k != 1 else 1, x0=lo)
    ticks = [bars[0]['from']] + [b['to'] for b in bars]
    p.box_axes('', '', x_ticks=ticks, y_ticks=fl._steps(0, ymax, ystep))
    _axis_labels(p, spec['x_label'], spec['y_label'], fl._steps(0, ymax, ystep))
    for b in bars:
        a, c, d = b['from'], b['to'], b['frequency_density']
        p.poly([(a, 0), (a, d), (c, d), (c, 0)], fill='white')
    return [F(p.save(), alt=f'Histogram of {spec["x_label"]} with frequency density on the vertical axis. Bars: ' +
                            '; '.join(f'{b["from"]} to {b["to"]} with frequency density {b["frequency_density"]:g}' for b in bars) + '.')]


# ───────────────────────────── 3H Q18: cube with a diagonal ─────────────────────────────

@fig(P + '3H_Q18_U01')
def cube_diagonal(sh, k):
    m = re.search(r'\n([A-Z])([A-Z]) is a diagonal', '\n' + sh['question_text'])
    n1, n2 = m.group(1), m.group(2)
    s = 3.0
    proj = fl.Oblique(35, 0.55)
    g = fl.Geo(-1.0, s + 0.45 * s + 0.9, -0.9, s + 0.32 * s + 0.9, scale=62)
    Pt = fl.draw_cuboid(g, s, s, s, proj)
    # diagonal: PQ = A to G; AG = A to G; BH = B to H
    ends = {'P': ('A', 'G'), 'A': ('A', 'G'), 'B': ('B', 'H')}[n1]
    g.seg(Pt[ends[0]], Pt[ends[1]])
    g.label(Pt[ends[0]], n1, away=_centroid([Pt[v] for v in 'ABCDEFGH']), px=11)
    g.label(Pt[ends[1]], n2, away=_centroid([Pt[v] for v in 'ABCDEFGH']), px=11)
    return [F(g.save(), alt=f'A cube with the diagonal {n1}{n2} drawn between two opposite corners, labelled {n1} and {n2}.', na=True)]


# ───────────────────────────── 3H Q19: enlargement, shaded region ─────────────────────────────

@fig(P + '3H_Q19_U01')
def enlarged_shape(sh, k):
    s3 = math.sqrt(3) / 2
    if k == 1:
        p = 1.75
        A, B, C = np.array([0, 0.0]), np.array([1.0, 0]), np.array([0.5, s3])
        D, E = A + p * (B - A), A + p * (C - A)
        g = _geo([A, D, E], width_px=330, margin_px=30)
        g.poly([A, D, E], fill=fl.SHADE)
        g.poly([A, B, C], fill='white')
        g.side(A, B, 'x', away=C, px=10)
        cen = _centroid([A, D, E])
        for v, n in ((A, 'A'), (D, 'D'), (E, 'E')):
            g.label(v, n, away=cen, px=12)
        g.label(B, 'B', direction=(0.3, -1), px=11)
        g.label(C, 'C', direction=(-1, 0.4), px=11)
        alt = ('Equilateral triangle ABC with side x inside a larger triangle ADE, enlarged from A: B lies on AD and C lies on AE. '
               'The part of ADE outside ABC is shaded.')
    elif k == 2:
        p = 1.7
        A, B = np.array([0, 0.0]), np.array([1.0, 0])
        Dd = np.array([0.5, s3])
        C = B + Dd
        E, G, Fq = A + p * B, A + p * Dd, A + p * C
        g = _geo([A, E, Fq, G], width_px=340, margin_px=30)
        g.poly([A, E, Fq, G], fill=fl.SHADE)
        g.poly([A, B, C, Dd], fill='white')
        g.side(A, B, 'x', away=Dd + np.array([0.5, 0.0]), px=10)
        cen = _centroid([A, E, Fq, G])
        g.label(A, 'A', direction=(-1, -0.6), px=12)
        g.label(E, 'E', direction=(0.6, -1), px=12)
        g.label(Fq, 'F', direction=(1, 0.5), px=12)
        g.label(G, 'G', direction=(-0.3, 1), px=12)
        g.label(B, 'B', direction=(0.2, -1), px=11)
        g.label(C, 'C', direction=(0.5, -0.9), px=11)
        g.label(Dd, 'D', direction=(-0.5, 0.9), px=11)
        g.angle(A, B, Dd, '60°', r_px=22, label_px=33)
        alt = ('Rhombus ABCD with sides x and angle DAB = 60° inside a larger rhombus AEFG enlarged from A: B lies on AE and D lies on AG. '
               'The part of AEFG outside ABCD is shaded.')
    else:
        p = 1.65
        V = {n: np.array([math.cos(math.radians(60 * i + 30 - 90)) * 2.0, math.sin(math.radians(60 * i + 30 - 90)) * 2.0])
             for i, n in enumerate('ABCDEF')}
        # regular hexagon of side 2 (circumradius 2); F is the centre of the enlargement
        Fv = V['F']
        W = {n: Fv + p * (V[n] - Fv) for n in 'ABCDEF'}
        names = dict(zip('ABCDE', 'GHIJK'))
        big = [W[n] for n in 'ABCDEF']
        g = _geo(big, width_px=360, margin_px=30)
        g.poly(big, fill=fl.SHADE)
        g.poly([V[n] for n in 'ABCDEF'], fill='white')
        cs, cb = _centroid([V[n] for n in 'ABCDEF']), _centroid(big)
        for n in 'ABCDE':
            g.label(W[n], names[n], away=cb, px=12)
            g.label(V[n], n, away=cs, px=11)
        g.label(Fv, 'F', away=cb, px=12)
        g.side(V['A'], V['B'], '2x', away=cs, px=10)
        alt = ('Regular hexagon ABCDEF with sides 2x inside a larger hexagon FGHIJK, enlarged from vertex F. The part of the large '
               'hexagon outside ABCDEF is shaded.')
    return [F(g.save(), alt=alt, na=True)]


# ───────────────────────────── 2021 1H Q06: triangular prism ─────────────────────────────

@fig(Q + '1H_Q06_U01')
def tri_prism(sh, k):
    b, L = _nums(sh['question_text'], r'base of the triangle has length (\d+) cm.*?prism has length (\d+) cm', float) \
        if False else (None, None)
    t = sh['question_text']
    b = float(re.search(r'base of the triangle has length (\d+) cm', t).group(1))
    L = float(re.search(r'prism has length (\d+) cm', t).group(1))
    vol = float(re.search(r'volume (\d+) cm', t).group(1))
    hgt = 2 * vol / (b * L)
    f = min(1.0, 3.2 / hgt) * 0.5
    bw, hh = b * 0.5, min(hgt * 0.5, 3.3)
    D = 4.2
    section = [(0, 0), (bw, 0), (0, hh)]
    proj = fl.Oblique(32, 0.5)
    g = fl.Geo(-1.4, bw + 0.85 * 0.5 * D + 1.4, -1.1, hh + 0.5 * 0.5 * D + 0.6, scale=40)
    fl.draw_prism(g, section, D, proj)
    g.right_angle((0, 0), (bw, 0), (0, hh))
    g.side((0, 0), (bw, 0), f'{b:g} cm', away=(bw / 2, hh), px=9)
    g.side(proj(bw, 0, 0), proj(bw, 0, D), f'{L:g} cm', away=(bw / 2, hh / 2), px=9)
    return [F(g.save(), alt=f'A triangular prism whose cross-section is a right-angled triangle with base {b:g} cm. The length of the '
                            f'prism is {L:g} cm.', na=True)]


# ───────────────────────────── 2021 1H Q07: cube and sphere ─────────────────────────────

@fig(Q + '1H_Q07_U01')
def cube_sphere(sh, k):
    r = float(re.search(r'sphere of radius (\d+) cm', sh['question_text']).group(1))
    g = fl.Geo(-0.8, 8.0, -1.3, 3.5, scale=46)
    proj = fl.Oblique(35, 0.5)
    fl.draw_cuboid(g, 2.4, 2.4, 2.4, proj)
    g.side((0, 0), (2.4, 0), 'x cm', away=(1.2, 1.2), px=9)
    c = (6.0, 1.3)
    fl.draw_sphere(g, 1.35, centre=c, equator=False)
    g.dot(c, size=2.5)
    g.seg(c, (c[0] + 1.35, c[1]), lw=fl.LW_THIN)
    g.text((c[0] + 0.62, c[1] + g.d(3)), f'{r:g} cm', va='bottom', size=fl.FS - 1.5)
    return [F(g.save(), alt=f'A cube with edges of length x cm, and a sphere with radius {r:g} cm marked from its centre to its surface.',
              na=True)]


# ───────────────────────────── 2021 1H Q10: shape made of identical squares ─────────────────────────────

_SQUARES = {
    1: [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],                                      # cross, 5
    2: [(0, 0), (1, 0), (2, 0), (2, 1)],                                              # L shape, 4
    3: [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (0, 2), (1, 2), (3, 2), (4, 2)],      # large cross, 9
}


@fig(Q + '1H_Q10_U01', Q + '1H_Q10_U02')
def squares_shape(sh, k):
    cells = _SQUARES[k]
    n = len(cells)
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    g = fl.Geo(min(xs) - 0.5, max(xs) + 1.5, min(ys) - 0.5, max(ys) + 1.5, scale=40 if k != 3 else 34)
    for x, y in cells:
        g.poly([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)])
    return [F(g.save(), alt=f'A shape made from {n} identical squares joined edge to edge' +
                            {1: ', arranged as a cross: one square in the middle with a square on each of its four sides.',
                             2: ', arranged as an L: three squares in a row with a fourth square on top of one end square.',
                             3: ', arranged as a large cross: a middle square with two squares on each of its four sides.'}[k],
              na=True)]


# ───────────────────────────── 2021 1H Q11: two rectangles ─────────────────────────────

@fig(Q + '1H_Q11_U01')
def two_rects(sh, k):
    t = sh['question_text']
    ma = re.search(r'Rectangle A is (.+?) cm by (.+?) cm\.', t)
    mb = re.search(r'Rectangle B is (.+?) cm by (.+?) cm\.', t)
    a1, a2, b1, b2 = ma.group(1), ma.group(2), mb.group(1), mb.group(2)
    g = fl.Geo(-2.4, 9.8, -1.0, 3.3, scale=44)
    A = [(0, 0), (2.4, 0), (2.4, 1.9), (0, 1.9)]
    off = 5.4
    B = [(off, 0), (off + 3.0, 0), (off + 3.0, 2.5), (off, 2.5)]
    g.poly(A)
    g.poly(B)
    g.text((1.2, 0.95), 'A')
    g.text((off + 1.5, 1.25), 'B')
    g.side(A[0], A[1], f'{a1} cm', away=(1.2, 1), px=8, size=fl.FS - 1)
    g.side(A[3], A[0], f'{a2} cm', away=(1.2, 1), px=8, size=fl.FS - 1)
    g.side(B[0], B[1], f'{b1} cm', away=(off + 1.5, 1), px=8, size=fl.FS - 1)
    g.side(B[1], B[2], f'{b2} cm', away=(off + 1.5, 1), px=8, size=fl.FS - 1)
    return [F(g.save(), alt=f'Two rectangles. Rectangle A has width {a1} cm and height {a2} cm. Rectangle B has width {b1} cm and height {b2} cm.',
              na=True)]

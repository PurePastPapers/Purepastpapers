"""Batch b27: 1MA1 November 2023 3H Q15, Q18, Q19, Q20(b), Q21 and Q24 diagrams."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P_ = 'EDX_1MA1_2023_NOVEMBER_3H_'


def _fmt(v):
    return fl._fmt(round(float(v), 6))


def _p(v):
    return f'({_fmt(v[0])}, {_fmt(v[1])})'


# ───────────────────────────── Q15 similar triangles ─────────────────────────────

@fig(P_ + 'Q15_U01')
def similar_triangles(sh, k):
    fg = sh['figures'][0]
    A, B, C = fg['vertices']
    ad, db, ae, ec = (float(fg[x]) for x in ('AD', 'DB', 'AE', 'EC'))
    m = re.search(r'Point (\w) lies on (\w)(\w) and point (\w) lies on (\w)(\w)', sh.get('question_text_before_fixes', sh['question_text']))
    D, E = m.group(1), m.group(4)
    assert (m.group(2), m.group(3), m.group(5), m.group(6)) == (A, B, A, C)
    ab, ac = ad + db, ae + ec
    assert math.isclose(ac / ad, ab / ae, rel_tol=1e-6)
    s = 8.0 / max(ab, ac)
    ang = math.radians(58)
    PA = np.array([0.0, 0.0])
    PB = ab * s * np.array([math.cos(ang), math.sin(ang)])
    PC = np.array([ac * s, 0.0])
    PD = PB * ad / ab
    PE = PC * ae / ac
    g = fl.Geo(-1.2, 9.4, -1.2, 8.0, scale=34)
    g.poly([PA, PB, PC])
    g.seg(PD, PE)
    cen = (PA + PB + PC) / 3
    for P, n in ((PA, A), (PB, B), (PC, C), (PD, D), (PE, E)):
        g.label(P, n, away=cen if n in (A, B, C) else None, direction=None) if n in (A, B, C) else None
    g.label(PD, D, direction=(1, -0.25), px=11)
    g.label(PE, E, direction=(0.3, 1), px=10)
    g.side(PA, PD, f'{_fmt(ad)} cm', away=cen)
    g.side(PD, PB, f'{_fmt(db)} cm', away=cen)
    g.side(PA, PE, f'{_fmt(ae)} cm', away=cen)
    g.side(PE, PC, f'{_fmt(ec)} cm', away=cen)
    alt = (f'Triangle {A}{B}{C} with point {D} on {A}{B} and point {E} on {A}{C}, and {D}{E} drawn. '
           f'{A}{D} = {_fmt(ad)} cm, {D}{B} = {_fmt(db)} cm, {A}{E} = {_fmt(ae)} cm, {E}{C} = {_fmt(ec)} cm.')
    return [F(g.save(), alt=alt)]


# ───────────────────────────── Q18 coordinate grid with triangle P ─────────────────────────────

def _grid_triangle(verts, lo_x, hi_x, lo_y, hi_y):
    ev = 2 if max(hi_x - lo_x, hi_y - lo_y) > 14 else 1
    p = fl.Plot(lo_x, hi_x, lo_y, hi_y, unit_px=25)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1, x_every=ev, y_every=ev)
    p.shade(verts)
    p.poly(verts)
    cx = sum(v[0] for v in verts) / 3
    cy = sum(v[1] for v in verts) / 3
    # nudge the label towards the right-angle corner so it sits inside the triangle
    rx = [v for v in verts][0]
    p.text((0.55 * cx + 0.45 * rx[0], 0.55 * cy + 0.45 * rx[1]), r'$\mathbf{P}$', raw=True)
    return p


@fig(P_ + 'Q18_U01')
def enlarge_grid(sh, k):
    verts = [tuple(v) for v in sh['figures'][0]['vertices']]
    c = tuple(sh['figures'][0]['centre'])
    m = re.search(r'scale factor (−?)(\d+)(½)?', sh.get('question_text_before_fixes', sh['question_text']))
    sf = int(m.group(2)) + (0.5 if m.group(3) else 0)
    if m.group(1):
        sf = -sf
    img = [(c[0] + sf * (x - c[0]), c[1] + sf * (y - c[1])) for x, y in verts]
    xs = [v[0] for v in verts + img + [c]] + [0]
    ys = [v[1] for v in verts + img + [c]] + [0]
    lo_x, hi_x = math.floor(min(xs)) - 1, math.ceil(max(xs)) + 1
    lo_y, hi_y = math.floor(min(ys)) - 1, math.ceil(max(ys)) + 1
    p = _grid_triangle(verts, lo_x, hi_x, lo_y, hi_y)
    alt = (f'A coordinate grid, x from {lo_x} to {hi_x} and y from {lo_y} to {hi_y}, with 1 unit squares and axes through O. '
           f'Triangle P, shaded and labelled P, has vertices {", ".join(_p(v) for v in verts)}.')
    return [F(p.save(), alt=alt)]


@fig(P_ + 'Q18_U02')
def rotate_grid(sh, k):
    verts = [tuple(v) for v in sh['figures'][0]['vertices']]
    b = max(abs(x) for v in verts for x in v) + 3
    b = int(b + (b % 2))
    p = _grid_triangle(verts, -b, b, -b, b)
    alt = (f'A coordinate grid, x and y both from {-b} to {b}, with 1 unit squares and axes through O. '
           f'Triangle P, shaded and labelled P, has vertices {", ".join(_p(v) for v in verts)}.')
    return [F(p.save(), alt=alt)]


# ───────────────────────────── Q19 frustum and hemisphere ─────────────────────────────

@fig(P_ + 'Q19_U01')
def frustum(sh, k):
    fg = sh['figures'][0]
    D, H, h = float(fg['D']), float(fg['H']), float(fg['h'])
    t = sh.get('question_text_before_fixes', sh['question_text'])
    assert f'{_fmt(H - h)} cm below' in t and f'diameter {_fmt(D)} cm' in t
    r = D / 2
    d = H - h
    rs = r * h / H
    ratio = 0.3
    sc = 250.0 / D
    out = []
    # first diagram: the frustum F with the removed cone dashed
    g = fl.Geo(-r * 1.1, r * 1.55, -0.12 * H, H + r * ratio + 2.2 * 14 / sc, scale=sc)
    g.ellipse((0, H), D, 2 * r * ratio)
    g.seg((-r, H), (-rs, h))
    g.seg((r, H), (rs, h))
    g.seg((-rs, h), (0, 0), dashed=True, lw=fl.LW_THIN)
    g.seg((rs, h), (0, 0), dashed=True, lw=fl.LW_THIN)
    g.ellipse((0, h), 2 * rs, 2 * rs * ratio, t1=180, t2=360)
    g.ellipse((0, h), 2 * rs, 2 * rs * ratio, t1=0, t2=180, dashed=True, lw=fl.LW_THIN)
    top = H + r * ratio + 12 / sc
    g.arrow((-r, top), (r, top), both=True, head=9, lw=fl.LW_THIN)
    g.text((0, top + 8 / sc), f'{_fmt(D)} cm', va='bottom')
    xa = r * 1.2
    g.arrow((xa, h), (xa, H), both=True, head=9, lw=fl.LW_THIN)
    g.text((xa + 5 / sc, (h + H) / 2), f'{_fmt(d)} cm', ha='left')
    out.append(F(g.save(), after='The diagram shows a frustum',
                 alt=(f'A frustum F of a cone, larger circular face at the top with diameter {_fmt(D)} cm. The removed cone below the '
                      f'smaller face is shown dashed. The height of the frustum is {_fmt(d)} cm.')))
    # second diagram: solid S, frustum inside the hemisphere
    g = fl.Geo(-r * 1.1, r * 1.5, -r * 1.05, r * ratio + 2.2 * 14 / sc, scale=sc)
    fl.draw_hemisphere(g, r, centre=(0, 0), ratio=ratio, up=False)
    g.seg((-r, 0), (-rs, -d), dashed=True, lw=fl.LW_THIN)
    g.seg((r, 0), (rs, -d), dashed=True, lw=fl.LW_THIN)
    g.ellipse((0, -d), 2 * rs, 2 * rs * ratio, dashed=True, lw=fl.LW_THIN)
    top = r * ratio + 12 / sc
    g.arrow((-r, top), (r, top), both=True, head=9, lw=fl.LW_THIN)
    g.text((0, top + 8 / sc), f'{_fmt(D)} cm', va='bottom')
    xa = r * 1.12
    g.arrow((xa, 0), (xa, -d), both=True, head=9, lw=fl.LW_THIN)
    g.text((xa + 5 / sc, -d / 2), f'{_fmt(d)} cm', ha='left')
    out.append(F(g.save(), after='The solid S is made by removing F',
                 alt=(f'Solid S: a hemisphere of diameter {_fmt(D)} cm with its flat face at the top and the frustum F, shown with '
                      f'dashed lines, inside it. The frustum is {_fmt(d)} cm deep.')))
    return out


# ───────────────────────────── Q20(b) graph of y = f(x) ─────────────────────────────

@fig(P_ + 'Q20_U02')
def f_graph(sh, k):
    (mx, my), (x0, y0), (x1, y1) = (tuple(map(float, q)) for q in sh['figures'][0]['points'])
    assert math.isclose(mx - x0, x1 - mx) and math.isclose(y0, y1)
    c = float(re.search(r'f\(−x\) \+ (\d+)', sh.get('question_text_before_fixes', sh['question_text'])).group(1))
    a = (my - y0) / (mx - x0) ** 2
    xs = np.linspace(x0, x1, 200)
    ys = my - a * (xs - mx) ** 2
    bx = math.ceil(max(abs(x0), abs(x1))) + 1
    lo_y, hi_y = math.floor(y0) - 1, math.ceil(my + c) + 1
    p = fl.Plot(-bx, bx, lo_y, hi_y, unit_px=26)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1, x_every=1 if bx <= 8 else 2, y_every=1 if hi_y - lo_y <= 14 else 2)
    p.curve(xs, ys)
    alt = (f'A coordinate grid, x from {-bx} to {bx} and y from {lo_y} to {hi_y}, with the graph of y = f(x): a smooth ∩-shaped curve '
           f'with maximum point {_p((mx, my))}, starting at {_p((x0, y0))} and finishing at {_p((x1, y1))}.')
    return [F(p.save(), alt=alt, before='(b) ')]


# ───────────────────────────── Q21 circle theorem ─────────────────────────────

@fig(P_ + 'Q21_U01')
def circle_theorem(sh, k):
    ang = sh['figures'][0]['angles']
    a, e = float(ang['CAD']), float(ang['DEC'])
    t = sh.get('question_text_before_fixes', sh['question_text'])
    assert f'CAD = {_fmt(a)}°' in t and f'DEC = {_fmt(e)}°' in t
    bac = 90 - e - a
    assert bac > 0
    pa = 100.0

    def pt(deg):
        return np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    PA, PC = pt(pa), pt(pa + 180)
    PD = pt(pa + 180 + 2 * a)
    PB = pt(pa + 180 - 2 * bac)
    # E = intersection of AD and BC
    M = np.array([PD - PA, -(PC - PB)]).T
    s, _ = np.linalg.solve(M, PB - PA)
    PE = PA + s * (PD - PA)
    u, v = PD - PE, PC - PE
    chk = math.degrees(math.acos(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v)))
    assert abs(chk - e) < 1e-6
    O = np.zeros(2)
    g = fl.Geo(-1.3, PE[0] + 0.35, min(PE[1], -1) - 0.3, 1.3, scale=125)
    g.circle(O, 1)
    g.seg(PA, PE)
    g.seg(PB, PE)
    g.seg(PA, PC)
    g.seg(PB, PD)
    g.seg(PD, PC)
    g.dot(O)
    g.text(O + np.array([-g.d(10), 0]), 'O', ha='right')
    for P, n in ((PA, 'A'), (PB, 'B'), (PC, 'C')):
        g.label(P, n, away=O, px=12)
    g.label(PD, 'D', direction=(0.7, 1), px=12)
    g.label(PE, 'E', direction=(1, -0.3), px=10)
    g.angle(PA, PC, PD, f'{_fmt(a)}°', r_px=40, label_px=78)
    g.angle(PE, PD, PC, f'{_fmt(e)}°', r_px=55, label_px=86)
    alt = (f'A circle with centre O and points A, B, C, D on its circumference in that order. AC is a diameter through O. '
           f'Straight lines ADE and BCE meet at E outside the circle. Lines BD and DC are drawn. '
           f'Angle CAD is marked {_fmt(a)}° and angle DEC is marked {_fmt(e)}°.')
    return [F(g.save(), alt=alt)]


# ───────────────────────────── Q24 prism ─────────────────────────────

@fig(P_ + 'Q24_U01')
def prism(sh, k):
    fg = sh['figures'][0]
    L, W, h = float(fg['AB']), float(fg['BC']), float(fg['MT'])
    t = sh.get('question_text_before_fixes', sh['question_text'])
    assert f'AB = {_fmt(L)} cm' in t and f'BC = {_fmt(W)} cm' in t and f'MT = {_fmt(h)} cm' in t
    u, v = np.array([0.93, 0.28]), np.array([-0.7, 0.42])

    def pr(x, y, z):
        return x * u + z * v + np.array([0, y])
    A, B, D, C = pr(0, 0, 0), pr(L, 0, 0), pr(0, 0, W), pr(L, 0, W)
    M, T, T2 = pr(0, 0, W / 2), pr(0, h, W / 2), pr(L, h, W / 2)
    xs = [q[0] for q in (A, B, C, D, T)]
    ys = [q[1] for q in (A, B, C, D, T, T2)]
    sc = 380.0 / (max(xs) - min(xs) + 1.6)
    g = fl.Geo(min(xs) - 0.8, max(xs) + 0.8, min(ys) - 0.9, max(ys) + 0.9, scale=sc)
    g.path([A, B, T2, T])
    g.poly([A, D, T])
    for P, Q in ((D, C), (C, B), (C, T2)):
        g.seg(P, Q, dashed=True, lw=fl.LW_THIN)
    g.seg(M, T, dashed=True, lw=fl.LW_THIN)
    g.seg(B, T2)
    g.label(T, 'T', direction=(0, 1), px=11)
    g.label(A, 'A', direction=(1, -0.6), px=11)
    g.label(B, 'B', direction=(1, -0.2), px=11)
    g.label(C, 'C', direction=(0.2, -1), px=12)
    g.label(D, 'D', direction=(-1, 0.2), px=11)
    g.label(M, 'M', direction=(-0.3, -1), px=11)
    alt = ('A triangular prism with a horizontal rectangular base ABCD. The triangular end face stands on AD with its top vertex T '
           'directly above M, the midpoint of AD; the hidden edges are dashed. '
           f'AB = {_fmt(L)} cm, BC = {_fmt(W)} cm and MT = {_fmt(h)} cm.')
    return [F(g.save(), alt=alt)]


# ───────────────────────────── second pass: text that only described the drawings ─────────────────────────────

text_fix(P_ + 'Q19_U01',
         (r'The diagram shows a frustum F of a cone, with its larger circular face at the top and its smaller circular face \d+ cm below it\.',
          'The diagram shows a frustum F of a cone.'))
text_fix(P_ + 'Q20_U02',
         (r'The graph of y = f\(x\) is[^\n]*\n', ''),
         (r'\(b\) Sketch', '(b) On the grid, sketch'),
         (r'\n?In your answer, give the coordinates of the maximum point and of both end points of your sketch\.', ''))

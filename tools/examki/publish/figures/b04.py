"""Batch b04: 1MA1 June 2022 2H/3H, June 2023 1H, June 2024 1H diagrams."""

import math

import numpy as np

import figlib as fl
from figures import F, fig

P22 = 'EDX_1MA1_2022_JUNE_'
P23 = 'EDX_1MA1_2023_JUNE_1H_'
P24 = 'EDX_1MA1_2024_JUNE_1H_'


def _m(v):
    return fl._fmt(v)


def _coord_grid(x0, x1, y0, y1, unit=22):
    p = fl.Plot(x0, x1, y0, y1, unit_px=unit)
    p.grid(1, 1, 1, 1)
    p.cross_axes(1, 1)
    return p


def _pt(x, y):
    return f'({_m(x)}, {_m(y)})'


# ───────────────────────────── 2022 June 2H ─────────────────────────────

@fig(P22 + '2H_Q13_U01')
def q13(sh, k):
    shapes = {1: [(1, 1), (3, 1), (1, 4)], 2: [(1, 1), (2, 1), (2, 3), (1, 3)], 3: [(4, 2), (8, 2), (8, 6)]}
    rng = {1: (-8, 5, -9, 6), 2: (-7, 4, -10, 5), 3: (-6, 9, -4, 7)}
    p = _coord_grid(*rng[k])
    pts = shapes[k]
    p.poly(pts, fill=fl.SHADE, lw=fl.LW)
    cx = sum(a for a, b in pts) / len(pts)
    cy = sum(b for a, b in pts) / len(pts)
    alt = (f'Coordinate grid with x from {rng[k][0]} to {rng[k][1]} and y from {rng[k][2]} to {rng[k][3]}. '
           f'A shaded shape has vertices {", ".join(_pt(*q) for q in pts)}.')
    return [F(p.save(), alt=alt, after='The shaded shape has vertices')]


def _venn3_values(vals):
    return {'A': vals[0], 'B': vals[1], 'C': vals[2], 'AB': vals[3], 'BC': vals[4], 'AC': vals[5], 'ABC': vals[6], 'out': vals[7]}


@fig(P22 + '2H_Q16_U01')
def q16a(sh, k):
    return [F(fl.venn(('A', 'B', 'C'), three=True, universal='ℰ'),
              alt='Empty Venn diagram: a rectangle containing three overlapping circles labelled A, B and C, with no numbers in any region.')]


@fig(P22 + '2H_Q16_U02')
def q16b(sh, k):
    v = {1: (47, 20, 0, 9, 10, 9, 5, 20), 2: (29, 17, 0, 7, 7, 6, 3, 11), 3: (56, 28, 0, 12, 14, 10, 6, 24)}[k]
    d = _venn3_values(v)
    return [F(fl.venn(('A', 'B', 'C'), d, three=True, universal='ℰ'),
              alt=f'Venn diagram of three overlapping circles A, B and C in a rectangle. A only {v[0]}, B only {v[1]}, C only {v[2]}, '
                  f'A and B only {v[3]}, B and C only {v[4]}, A and C only {v[5]}, in all three {v[6]}, outside all circles {v[7]}.')]


def _unit_vec(v):
    return np.asarray(v, float) / np.hypot(*v)


def _circle_pts1(bod, aeb, d=2.3):
    """Unit circle, centre O at origin, E on the x axis at distance d; ADE and BCE straight lines
    (angle between them aeb); the pair of lines is rotated until angle BOD is as given."""
    lim = math.degrees(math.asin(1 / d)) - 0.5
    E = np.array([d, 0.0])

    def build(phi):
        out = {'E': E}
        for nm_near, nm_far, ang in (('D', 'A', phi), ('C', 'B', phi - aeb)):
            h = math.radians(ang)
            u = np.array([-math.cos(h), math.sin(h)])
            b = np.dot(E, u)
            disc = b * b - (d * d - 1)
            if disc < 0:
                return None
            out[nm_near], out[nm_far] = E + (-b - math.sqrt(disc)) * u, E + (-b + math.sqrt(disc)) * u
        return out

    def ang(pts):
        a = math.degrees(math.atan2(*pts['B'][::-1]) - math.atan2(*pts['D'][::-1])) % 360
        return min(a, 360 - a)

    best = None
    for phi in np.linspace(aeb - lim, lim, 400):
        pts = build(phi)
        if pts is None:
            continue
        err = abs(ang(pts) - bod)
        if best is None or err < best[0]:
            best = (err, pts)
    return best[1]


def _line_dist(P, A, B):
    A, B, P = (np.asarray(v, float) for v in (A, B, P))
    t = B - A
    return abs(t[0] * (P - A)[1] - t[1] * (P - A)[0]) / np.hypot(*t)


def _circle_pts(bod, aeb):
    best = None
    for d in np.linspace(1.5, 5.0, 36):
        if math.degrees(math.asin(1 / d)) < aeb / 2 + 1:
            continue
        pts = _circle_pts1(bod, aeb, d)
        a = math.degrees(math.atan2(*pts['B'][::-1]) - math.atan2(*pts['D'][::-1])) % 360
        if abs(min(a, 360 - a) - bod) > 0.5:
            continue
        O = (0, 0)
        score = min(np.hypot(*(pts['D'] - pts['C'])), 1.2 * _line_distance(O, pts), 1.5 / d)
        if best is None or score > best[0]:
            best = (score, pts)
    return best[1]


def _line_distance(O, pts):
    return min(_line_dist(O, pts['A'], pts['D']), _line_dist(O, pts['B'], pts['C']))


@fig(P22 + '2H_Q20_U01')
def q20(sh, k):
    bod, aeb = {1: (140, 22), 2: (110, 25), 3: (150, 12)}[k]
    pts = _circle_pts(bod, aeb)
    A, B, C, D, E = (pts[x] for x in 'ABCDE')
    O = np.array([0.0, 0.0])
    ext = max(abs(E[0]), 1.2)
    g = fl.Geo(-1.35, E[0] + 0.45, -1.3, 1.3, scale=120)
    g.circle(O, 1)
    g.seg(A, E)
    g.seg(B, E)
    g.seg(A, B)
    g.seg(O, B)
    g.seg(O, D)
    g.seg(C, D)
    g.dot(O, size=2.6)
    for nm in 'ABCD':
        g.label(pts[nm], nm, away=O)
    g.label(E, 'E', direction='e')
    mid = _unit_vec(B) + _unit_vec(D)
    mid = -mid / np.hypot(*mid)
    g.text(O + mid * g.d(11), 'O')
    g.angle(O, B, D, f'{bod}°', r_px=18, label_px=34)
    if aeb < 20:      # too narrow for the label inside: arc at E, label just above the wedge
        g.angle(E, A, B, '', r_px=30, label_px=60)
        g.text(E + np.array([-g.d(52), g.d(22)]), f'{aeb}°')
    else:
        g.angle(E, A, B, f'{aeb}°', r_px=30, label_px=max(60, 15 / math.tan(math.radians(aeb / 2))))
    return [F(g.save(), na=True, alt=f'Circle with centre O and points A, B, C and D on its circumference. Straight lines ADE and BCE meet at E outside '
                                       f'the circle. Lines OB, OD, AB and CD are drawn. Angle BOD is {bod}° and angle AEB is {aeb}°.')]


# ───────────────────────────── 2022 June 3H ─────────────────────────────

@fig(P22 + '3H_Q01_U01')
def q01(sh, k):
    hyp, side = {1: (6.5, 6), 2: (12.5, 12), 3: (14.5, 10)}[k]
    x = math.sqrt(hyp ** 2 - side ** 2)
    # fixed proportions, not to scale: drawn to scale, x could be measured
    w, h = 5.0, 3.7
    g = fl.Geo(-0.6, w + 0.6, -0.8, h + 0.8, scale=min(230 / w, 190 / h))
    A, B, C = (0, 0), (w, 0), (0, h)
    g.poly([A, B, C])
    g.right_angle(A, B, C)
    g.side(A, B, f'{_m(side)} cm', away=C)
    g.side(B, C, f'{_m(hyp)} cm', away=A)
    g.side(A, C, f'{x:.0f}'.replace('.', '.') and 'x cm', away=B)
    return [F(g.save(), na=True, alt=f'Right-angled triangle. The horizontal side is {_m(side)} cm, the hypotenuse is {_m(hyp)} cm and the '
                                       f'remaining vertical side is x cm.')]


def _freq_axes(p, xl, yl, xt, yt):
    p.box_axes(xl, yl, x_ticks=xt, y_ticks=yt)


@fig(P22 + '3H_Q05_U01')
def q05(sh, k):
    if k == 1:
        # vertical axis labelled 0,5,10,15,25,30 at equal spaces
        labs = [0, 5, 10, 15, 25, 30]

        def idx(v):
            for i in range(len(labs) - 1):
                if labs[i] <= v <= labs[i + 1]:
                    return i + (v - labs[i]) / (labs[i + 1] - labs[i])
        pts = [(10, 8), (30, 14), (50, 22), (70, 12), (100, 4)]
        p = fl.Plot(0, 100, 0, 5, width_px=440, height_px=270)
        p.grid(20, 1, 10, 0.5, )
        p.box_axes('Mass (m grams)', '', x_ticks=range(0, 101, 20), y_ticks=[])
        p.text((-p.px_x(36), 2.5), 'Frequency', ha='right', rotation=90)
        for i, v in enumerate(labs):
            p.ax.plot([0, -p.px_x(4)], [i, i], color=fl.INK, lw=fl.LW_THIN, clip_on=False)
            p.text((-p.px_x(7), i), str(v), ha='right', size=fl.FS_SMALL)
        xy = [(x, idx(y)) for x, y in pts]
        p.line(*[xy[0], xy[1]]) if False else None
        for a, b in zip(xy, xy[1:]):
            p.line(a, b)
        p.points(xy)
        alt = ('Graph for a frequency polygon, horizontal axis Mass (m grams) from 0 to 100 in steps of 20, vertical axis Frequency labelled '
               '0, 5, 10, 15, 25, 30 at equal spacing. Crosses at (10, 8), (30, 14), (50, 22), (70, 12) and (100, 4), joined by straight lines.')
    else:
        cfg = {2: dict(xl='Time (t minutes)', xmax=25, xs=5, ymax=30, pts=[(2.5, 6), (7.5, 18), (12.5, 20), (17.5, 9), (22.5, 3)], close=True),
               3: dict(xl='Height (h cm)', xmax=50, xs=10, ymax=35, pts=[(10, 12), (20, 30), (30, 12), (40, 16), (50, 7)], close=False)}[k]
        p = fl.Plot(0, cfg['xmax'], 0, cfg['ymax'], width_px=440, height_px=290)
        p.grid(cfg['xs'], 5, cfg['xs'] / 5, 1)
        p.box_axes(cfg['xl'], 'Frequency', x_ticks=range(0, cfg['xmax'] + 1, cfg['xs']), y_ticks=range(0, cfg['ymax'] + 1, 5))
        pts = cfg['pts']
        for a, b in zip(pts, pts[1:]):
            p.line(a, b)
        if cfg['close']:
            p.line(pts[-1], pts[0])
        p.points(pts)
        alt = (f'Graph for a frequency polygon, horizontal axis {cfg["xl"]} from 0 to {cfg["xmax"]}, vertical axis Frequency from 0 to {cfg["ymax"]} in fives. '
               f'Crosses at {", ".join(_pt(*q) for q in pts)}, joined by straight lines' + (', and the last point is also joined to the first.' if cfg['close'] else '.'))
    return [F(p.save(), alt=alt, replace='The points are plotted at')]


@fig(P22 + '3H_Q07_U01')
def q07(sh, k):
    cfg = {1: dict(x=2, tq=1, st=6, sr=2, rv=4), 2: dict(x=1.5, tq=3, st=2, sr=5, rv=7), 3: dict(x=1.5, tq=2, st=6, sr=4, rv=3)}[k]
    x = cfg['x']
    tq, h, sr, rv = cfg['tq'] * x, cfg['st'] * x, cfg['sr'] * x, cfg['rv']
    w = sr + rv
    sc = min(300 / w, 210 / h)
    g = fl.Geo(-0.8, w + 0.8, -0.8, h + 0.8, scale=sc)
    S, V, U, T = (0, 0), (w, 0), (w, h), (0, h)
    Q, R = (tq, h), (sr, 0)
    g.poly([Q, U, V, R], fill=fl.SHADE)
    g.poly([S, V, U, T])
    g.seg(Q, R)
    cen = (w / 2, h / 2)
    labels = {'S': (S, 'sw'), 'V': (V, 'se'), 'U': (U, 'ne'), 'T': (T, 'nw')}
    for nm, (pt, d) in labels.items():
        g.label(pt, nm, direction=d, px=10)
    g.label(Q, 'Q', direction='n', px=10)
    g.label(R, 'R', direction='s', px=10)
    g.side(T, Q, f'{["", "x", "3x", "2x"][0] or ""}' + {1: 'x', 2: '3x', 3: '2x'}[k], away=(w / 2, 0))
    g.side(S, T, {1: '6x', 2: '2x', 3: '6x'}[k], away=(w, h / 2))
    g.side(S, R, {1: '2x', 2: '5x', 3: '4x'}[k], away=(w / 2, h))
    g.side(R, V, str(cfg['rv']), away=(w / 2, h))
    tq_s, st_s, sr_s = {1: ('x', '6x', '2x'), 2: ('3x', '2x', '5x'), 3: ('2x', '6x', '4x')}[k]
    return [F(g.save(), na=True, alt=f'Rectangle STUV with T top left, U top right, S bottom left and V bottom right. Point Q is on TU with TQ = {tq_s}; '
                                       f'point R is on SV with SR = {sr_s} and RV = {cfg["rv"]}. ST = {st_s}. Trapezium QUVR is shaded.')]


@fig(P22 + '3H_Q08_U01')
def q08(sh, k):
    xe, ye, xmaj, xmin, ymaj, ymin, xmax, ymax = {
        1: (200, 36, 50, 10, 10, 2, 200, 40), 2: (80, 20, 20, 4, 5, 1, 100, 25), 3: (150, 18, 50, 10, 5, 1, 150, 20)}[k]
    p = fl.Plot(0, xmax, 0, ymax, width_px=440, height_px=300)
    p.grid(xmaj, ymaj, xmin, ymin)
    p.box_axes('', 'Cost (£)', x_ticks=fl._steps(0, xmax, xmaj), y_ticks=fl._steps(0, ymax, ymaj))
    p.text((xmax / 2, -p.px_y(26)), 'Number of units used', va='top', raw=True)  # tex() would italicise "of"
    p.line((0, 0), (xe, ye))
    return [F(p.save(), alt=f'Graph with horizontal axis Number of units used from 0 to {xmax} and vertical axis Cost (£) from 0 to {ymax}. '
                            f'A straight line from the origin (0, 0) to ({xe}, {ye}).', replace='The graph is a straight line from')]


@fig(P22 + '3H_Q12_U01')
def q12(sh, k):
    dc, ad, ab = {1: (6, 40, 25), 2: (9, 55, 30), 3: (7.5, 35, 18)}[k]
    ac = dc * math.tan(math.radians(ad))
    cb = ac / math.tan(math.radians(ab))
    D, C, B, A = (0, 0), (dc, 0), (dc + cb, 0), (dc, ac)
    sc = min(330 / (dc + cb), 210 / ac)
    g = fl.Geo(-0.8, dc + cb + 0.8, -0.8, ac + 0.8, scale=sc)
    g.poly([D, B, A])
    g.seg(A, C)
    g.right_angle(C, B, A)
    g.label(A, 'A', direction='n')
    g.label(D, 'D', direction='sw')
    g.label(B, 'B', direction='se')
    g.label(C, 'C', direction='s', px=11)
    g.side(D, C, f'{_m(dc)} cm', away=A)
    g.angle(D, C, A, f'{ad}°', r_px=34, label_px=50)
    g.angle(B, C, A, f'{ab}°', r_px=34, label_px=52)
    return [F(g.save(), na=True, alt=f'Triangle ADB with C on DB and AC perpendicular to DB (right angle at C). DC = {_m(dc)} cm, angle ADC = {ad}°, angle ABC = {ab}°.')]


def _hist_axes(xmax, xmaj, xmin, ymax, ymaj, ymin, xl, yl, width=450, height=330, ylabels=True):
    p = fl.Plot(0, xmax, 0, ymax, width_px=width, height_px=height)
    p.grid(xmaj, ymaj, xmin, ymin)
    p.box_axes(xl, yl, x_ticks=fl._steps(0, xmax, xmaj), y_ticks=fl._steps(0, ymax, ymaj) if ylabels else [])
    return p


@fig(P22 + '3H_Q17_U01')
def q17a(sh, k):
    xl, xmax, xmaj, xmin, ymax, ymaj, ymin, h = {
        1: ('Time (t minutes)', 50, 10, 2, 10, 1, 0.2, 360),
        2: ('Mass (m kg)', 10, 1, 0.2, 45, 5, 1, 400),
        3: ('Height (h cm)', 20, 2, 0.5, 20, 2, 0.5, 360)}[k]
    p = _hist_axes(xmax, xmaj, xmin, ymax, ymaj, ymin, xl, 'Frequency density', height=h)
    return [F(p.save(), alt=f'Blank graph paper for a histogram. Horizontal axis {xl} from 0 to {xmax}; vertical axis Frequency density from 0 to {ymax}.',
              after='draw a histogram')]


@fig(P22 + '3H_Q17_U02')
def q17b(sh, k):
    xl, bars, xmaj, xmin = {
        1: ('Time (t minutes)', [(0, 10, 5), (10, 20, 8), (20, 30, 4), (30, 50, 2)], 10, 2),
        2: ('Mass (m kg)', [(0, 2, 3), (2, 4, 6), (4, 6, 5), (6, 10, 4)], 2, 1),
        3: ('Height (h cm)', [(0, 4, 2), (4, 8, 5), (8, 12, 6), (12, 20, 3)], 4, 1)}[k]
    xmax = bars[-1][1]
    ymax = max(b[2] for b in bars) + 1.5
    ymax = math.ceil(ymax)
    p = fl.Plot(0, xmax, 0, ymax, width_px=400, height_px=ymax * 25)
    p.grid(xmaj, 5, xmin, 1)
    p.box_axes(xl, 'Frequency density', x_ticks=fl._steps(0, xmax, xmaj), y_ticks=[])
    for a, b, hh in bars:
        p.poly([(a, 0), (a, hh), (b, hh), (b, 0)], fill='white')
    return [F(p.save(), alt=f'Histogram with horizontal axis {xl} and a vertical frequency density axis with no scale (squared paper). '
                            'Bars: ' + '; '.join(f'{a} to {b}: height {hh} squares' for a, b, hh in bars) + '.', replace='Bar heights:')]


def _prism_3d(sh, k):
    side, cr, ratio, area = {1: (12, 10, (1, 2), 96), 2: (10, 11, (3, 2), 85), 3: (16, 13, (5, 3), 168)}[k]
    ds = 2 * area / side - cr
    bt, tc = ratio
    zt = side * tc / (bt + tc)  # distance of T from C along CB
    sc = 11.0 if side > 12 else 12.0
    sc = 250 / (side * 1.45)
    g = fl.Geo(-1.5, side * 1.6, -2, cr + 0.4 * side + 2, scale=sc)
    proj = fl.Oblique(angle=35, k=0.55)
    section = [(0, 0), (side, 0), (side, cr), (0, ds)]  # D, C, R, S
    front, back = fl.draw_prism(g, section, side, proj)
    D, C, R, S = front
    A, B, Q, Pp = back
    T = proj(side, 0, zt)
    g.seg(S, T, dashed=True, lw=fl.LW_THIN)
    g.dot(T, size=3)
    g.label(D, 'D', direction='sw', px=9)
    g.label(C, 'C', direction='se', px=9)
    g.label(R, 'R', direction='e', px=9)
    g.label(S, 'S', direction='w', px=9)
    g.label(A, 'A', direction='s', px=9)
    g.label(B, 'B', direction='se', px=9)
    g.label(Q, 'Q', direction='ne', px=9)
    g.label(Pp, 'P', direction='n', px=9)
    g.label(T, 'T', direction='e', px=9)
    g.side(D, C, f'{side} cm', away=(side / 2, cr))
    g.side(C, R, f'{cr} cm', away=(0, cr / 2))
    return g, side, cr


@fig(P22 + '3H_Q18_U01')
def q18(sh, k):
    g, side, cr = _prism_3d(sh, k)
    return [F(g.save(), na=True, alt=f'Prism ABCDSPQR on a horizontal square base ABCD of side {side} cm. The vertical edges are AP, BQ, CR and DS, with CR = {cr} cm '
                                      f'and DS shorter. Face DCRS is a trapezium. T is a point on BC and the line ST is drawn.')]


# ───────────────────────────── 2023 June 1H ─────────────────────────────

@fig(P23 + 'Q04_U01')
def w04(sh, k):
    xl, x0, x1, xmaj, xmin, ymax = {
        1: ('Length (L cm)', 0, 20, 4, 1, 20), 2: ('Time (t minutes)', 10, 60, 10, 2, 30), 3: ('Height (h cm)', 0, 30, 6, 1, 20)}[k]
    p = fl.Plot(x0, x1, 0, ymax, width_px=450, height_px=340 if ymax == 30 else 320)
    p.grid(xmaj, 5, xmin, 1)
    p.box_axes(xl, 'Frequency', x_ticks=fl._steps(x0, x1, xmaj), y_ticks=fl._steps(0, ymax, 5))
    return [F(p.save(), alt=f'Blank graph paper for a frequency polygon. Horizontal axis {xl} from {x0} to {x1}; vertical axis Frequency from 0 to {ymax}.',
              after='Draw a frequency polygon')]


def venn2(labels, p_only, both, q_only, out, universal, width=380):
    """Two-set Venn with number lists written in the regions (lists are laid out in short lines)."""
    g = fl.Geo(0, 9, 0, 5.8, scale=width / 9)
    g.poly([(0, 0), (9, 0), (9, 5.8), (0, 5.8)])
    ca, cb, r = np.array([3.3, 2.8]), np.array([5.7, 2.8]), 2.0
    g.circle(ca, r)
    g.circle(cb, r)
    g.text((ca[0] - r * 0.85, ca[1] + r * 0.95), labels[0], ha='right', va='bottom')
    g.text((cb[0] + r * 0.85, cb[1] + r * 0.95), labels[1], ha='left', va='bottom')
    if universal:
        g.text((0.25, 5.55), universal, ha='left', va='top', raw=True)

    def put(items, cx, cy, per=1, gap=0.5, colgap=0.7):
        items = [str(i) for i in items]
        rows = [items[i:i + per] for i in range(0, len(items), per)]
        n = len(rows)
        for ri, row in enumerate(rows):
            y = cy + (n - 1) / 2 * gap - ri * gap
            for ci, it in enumerate(row):
                x = cx + (ci - (len(row) - 1) / 2) * colgap
                g.text((x, y), it)

    put(p_only, 2.3, 2.8)
    put(both, 4.5, 2.8)
    put(q_only, 6.7, 2.8)
    put(out, 8.0, 1.0, per=2, gap=0.45, colgap=0.8)
    return g.save()


def _set_notation(nm):
    return nm


@fig(P23 + 'Q05_U01')
def w05a(sh, k):
    return [F(fl.venn(('A', 'B'), universal='ℰ'), alt='Empty Venn diagram: a rectangle ℰ containing two overlapping circles labelled A and B, with no numbers in any region.')]


@fig(P23 + 'Q05_U02')
def w05b(sh, k):
    v = {1: ([2, 4, 8, 10], [6, 12], [3, 9], [1, 5, 7, 11]),
         2: ([2], [3, 5, 7, 11, 13], [1, 9, 15], [4, 6, 8, 10, 12, 14]),
         3: ([2, 5, 10, 20], [1, 4], [9, 16], [3, 6, 7, 8, 11, 12, 13, 14, 15, 17, 18, 19])}[k]
    desc = {1: 'ℰ = whole numbers from 1 to 12, A = even numbers, B = multiples of 3',
            2: 'ℰ = whole numbers from 1 to 15, A = prime numbers, B = odd numbers',
            3: 'ℰ = whole numbers from 1 to 20, A = factors of 20, B = square numbers'}[k]
    return [F(_venn_filled(('A', 'B'), v, 'ℰ'), alt=f'Venn diagram for {desc}. A only: {", ".join(map(str, v[0]))}. A and B: {", ".join(map(str, v[1]))}. '
                                                  f'B only: {", ".join(map(str, v[2]))}. Outside both circles: {", ".join(map(str, v[3]))}.')]


def _venn_filled(labels, v, universal):
    """Venn whose number lists are laid out compactly; handles long lists in the outer region."""
    wide = len(v[3]) > 4
    W = 10.8 if wide else 9.6
    g = fl.Geo(0, W, 0, 5.8, scale=44)
    g.poly([(0, 0), (W, 0), (W, 5.8), (0, 5.8)])
    ca, cb, r = np.array([3.3, 2.8]), np.array([5.7, 2.8]), 2.0
    g.circle(ca, r)
    g.circle(cb, r)
    g.text((ca[0] - r * 0.85, ca[1] + r * 0.95), labels[0], ha='right', va='bottom')
    g.text((cb[0] + r * 0.85, cb[1] + r * 0.95), labels[1], ha='left', va='bottom')
    g.text((0.25, 5.55), universal, ha='left', va='top', raw=True)

    def block(items, cx, cy, per, gap=0.42, colgap=0.55):
        items = [str(i) for i in items]
        rows = [items[i:i + per] for i in range(0, len(items), per)]
        for ri, row in enumerate(rows):
            y = cy + (len(rows) - 1) / 2 * gap - ri * gap
            for ci, it in enumerate(row):
                g.text((cx + (ci - (len(row) - 1) / 2) * colgap, y), it)

    a_only, both, b_only, out = v
    block(a_only, 2.35, 2.8, 2 if len(a_only) > 3 else 1)
    block(both, 4.5, 2.8, 2 if len(both) > 3 else 1)
    block(b_only, 6.65, 2.8, 2 if len(b_only) > 3 else 1)
    if len(out) > 6:
        block(out, W - 1.45, 1.3, 3, gap=0.45, colgap=0.6)
    else:
        block(out, W - 1.15, 1.1, 2)
    return g.save()


@fig(P23 + 'Q06_U01', P23 + 'Q06_U02')
def w06(sh, k):
    pts, xl, yl, xmax, xmaj, xmin, ymax, ymaj, ymin = {
        1: ([[1, 1.9], [1.5, 1.5], [2, 2.2], [2.5, 1.8], [3, 2.8], [4, 2.9], [4.5, 3.7], [5, 3.2], [6, 4.1], [6.5, 4.1], [7, 4.9], [8, 4.6], [8.5, 5.4], [9, 5.7], [10, 5.9]],
            'Age (years)', 'Height (m)', 10, 1, 0.5, 7, 1, 0.5),
        2: ([[1, 17.2], [1.5, 15.3], [2, 15.4], [2.5, 13.4], [3, 14.1], [3.5, 12.5], [4, 13.0], [5, 9.9], [5.5, 9.9], [6, 8.6], [7, 8.2], [7.5, 6.0], [8, 6.2], [9, 5.0], [10, 2.9]],
            'Age (years)', 'Value (£1000s)', 10, 1, 0.5, 20, 2, 1),
        3: ([[2, 29.8], [3, 30.8], [4, 36.9], [5, 37.9], [5.5, 43.5], [6, 43.4], [7, 50.4], [8, 50.5], [9, 56.3], [10, 59.1], [11, 65.8], [12, 66.2], [13, 72.6], [14, 77.2], [15, 79.7]],
            'Revision (hours)', 'Mark', 16, 2, 1, 90, 10, 2)}[k]
    p = fl.Plot(0, xmax, 0, ymax, width_px=450, height_px=330)
    p.grid(xmaj, ymaj, xmin, ymin)
    p.box_axes(xl, '' if yl == 'Height (m)' else yl, x_ticks=fl._steps(0, xmax, xmaj), y_ticks=fl._steps(0, ymax, ymaj))
    if yl == 'Height (m)':  # tex() would italicise the unit
        p.text((-p.px_x(14 + 7), ymax / 2), 'Height (m)', ha='right', rotation=90, raw=True)
    p.points(pts)
    return [F(p.save(), alt=f'Scatter graph of {yl} against {xl}, horizontal axis 0 to {xmax}, vertical axis 0 to {ymax}. Points (x, y): '
                            + ', '.join(_pt(*q) for q in pts) + '.')]


def _cyl_box(sh, k, kind):
    g = fl.Geo(-1.6, 7.0 if kind == 'sph' else 6.1, -0.6, 3.4, scale=60)
    if kind == 'cyl':
        h = {1: '60 cm', 2: '27 cm', 3: '32 cm'}[k]
        fl.draw_cylinder(g, 0.9, 2.7, centre=(0, 0), hidden=False)
        e = 0.9 * 0.32
        g.seg((-1.6, -e), (1.6, -e), lw=2.0)
        g.arrow((1.4, 0), (1.4, 2.7), both=True, head=8, lw=fl.LW_THIN)
        g.text((1.55, 1.35), h, ha='left')
    else:
        fl.draw_sphere(g, 1.3, centre=(0, 1.35))
        g.dot((0, 1.35), size=2.5)
        g.arrow((0, 1.35), (1.3 * math.cos(math.radians(25)), 1.35 + 1.3 * math.sin(math.radians(25))), head=6, lw=fl.LW_THIN) if False else None
        g.seg((0, 1.35), (1.3 * math.cos(math.radians(25)), 1.35 + 1.3 * math.sin(math.radians(25))), lw=fl.LW_THIN)
        g.text((0.75, 1.9), 'r')
    # formula box
    bx0, bx1, by0, by1 = (2.6, 6.9, 0.8, 1.9) if kind == 'sph' else (3.0, 6.0, 0.8, 1.9)
    g.poly([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], lw=fl.LW_THIN)
    if kind == 'cyl':
        g.text(((bx0 + bx1) / 2, (by0 + by1) / 2), r'$\mathrm{pressure}\ =\ \dfrac{\mathrm{force}}{\mathrm{area}}$', raw=True)
    else:
        g.text(((bx0 + bx1) / 2, (by0 + by1) / 2), r'surface area of sphere $=\ 4\pi r^2$', raw=True, size=fl.FS - 1)
    return g


@fig(P23 + 'Q08_U01')
def w08(sh, k):
    g = _cyl_box(sh, k, 'cyl')
    h = {1: 60, 2: 27, 3: 32}[k]
    return [F(g.save(), na=True, alt=f'A solid cylinder standing on a horizontal floor, height {h} cm. Beside it a box with the formula: pressure = force divided by area.')]


@fig(P23 + 'Q16_U01')
def w16(sh, k):
    g = _cyl_box(sh, k, 'sph')
    return [F(g.save(), na=True, alt='A sphere with a radius r drawn from its centre. Beside it a box with the formula: surface area of sphere = 4πr².')]


@fig(P23 + 'Q09_U01')
def w09(sh, k):
    eq = {1: (lambda x: (1 - x) / 3, lambda x: 1.5 * x - 12.5, (-3, 12, -10, 4)),
          2: (lambda x: (9 - x) / 3, lambda x: 2 * x + 10, (-7, 8, -4, 11)),
          3: (lambda x: (-x - 6) / 2, lambda x: 2 * x - 13, (-6, 9, -10, 4))}[k]
    f1, f2, (x0, x1, y0, y1) = eq
    p = _coord_grid(x0, x1, y0, y1, unit=22)
    for f in (f1, f2):
        xs = np.linspace(x0, x1, 400)
        p.curve(xs, [f(x) for x in xs])
    txt = {1: '1 − 3y = x and 2y = 3x − 25', 2: '3y + x = 9 and y = 2x + 10', 3: '2y = −x − 6 and y = 2x − 13'}[k]
    return [F(p.save(), alt=f'Coordinate grid, x from {x0} to {x1} and y from {y0} to {y1}, with the straight lines {txt} drawn. The lines cross at one point.')]


def _pentagon(A_int, C_int, D_int, B_int):
    """Convex pentagon ABCDE (anticlockwise) with interior angles at A, C, D (given) and B; E found by closure."""
    E_int = 540 - A_int - B_int - C_int - D_int
    ints = {'A': A_int, 'B': B_int, 'C': C_int, 'D': D_int, 'E': E_int}
    # directions of edges AB, BC, CD, DE, EA: turn left by 180 - interior at each vertex
    dirs = []
    th = 0.0
    for v in 'BCDEA':
        dirs.append(th)
        th += 180 - ints[v]
    U = [np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]) for t in dirs]
    M = np.array([U[3], U[4]]).T
    best = None
    for a in np.linspace(0.5, 2.0, 13):
        for b in np.linspace(0.5, 2.0, 13):
            for c in np.linspace(0.5, 2.0, 13):
                rest = -(a * U[0] + b * U[1] + c * U[2])
                l4, l5 = np.linalg.solve(M, rest)
                if l4 <= 0 or l5 <= 0:
                    continue
                ls = [a, b, c, l4, l5]
                score = min(ls) / max(ls)
                if best is None or score > best[0]:
                    best = (score, ls)
    lens = best[1]
    pts = {}
    P = np.zeros(2)
    for name, u, l in zip('ABCDE', U, lens):
        pts[name] = P.copy()
        P = P + u * l
    return pts, ints, lens


@fig(P23 + 'Q10_U01')
def w10(sh, k):
    a, c, d, b = {1: (105, 130, 115, 38), 2: (115, 100, 125, 50), 3: (140, 120, 100, 60)}[k]
    # choose B angle (solution of the question) only to build a believable shape; it is not labelled
    # B and E are not given and one is to be found: shift the drawn B (and E) off the true values so neither can be measured
    pts, ints, lens = _pentagon(a, c, d, b + 15)
    assert min(lens) > 0.15, (k, lens)
    P = pts
    cen = np.mean([P[x] for x in 'ABCDE'], axis=0)
    g = fl.Geo(min(p[0] for p in P.values()) - 0.4, max(p[0] for p in P.values()) + 0.4,
               min(p[1] for p in P.values()) - 0.3, max(p[1] for p in P.values()) + 0.3, scale=190)
    g.poly([P[x] for x in 'ABCDE'])
    for nm in 'ABCDE':
        g.label(P[nm], nm, away=cen, px=11)
    order = 'ABCDE'
    for nm, val in (('A', a), ('C', c), ('D', d)):
        i = order.index(nm)
        g.angle(P[nm], P[order[i - 1]], P[order[(i + 1) % 5]], f'{val}°', r_px=22, label_px=38)
    return [F(g.save(), na=True, alt=f'Pentagon ABCDE. Angle EAB is {a}°, angle BCD is {c}° and angle CDE is {d}°. Angles at B and E are not marked.')]


@fig(P23 + 'Q12_U01')
def w12(sh, k):
    s1, s2 = {1: (('3/5', '2/5'), ('3/7', '4/7')), 2: (('2/3', '1/3'), ('5/8', '3/8')), 3: (('4/7', '3/7'), ('1/3', '2/3'))}[k]
    kids = lambda: [('Win', s2[0], None), ('Lose', s2[1], None)]
    img = fl.tree([('Win', s1[0], kids()), ('Lose', s1[1], kids())], width_px=470, leaf_gap=1.75)
    return [F(img, alt=f'Probability tree diagram for two events. First stage: Win {s1[0]}, Lose {s1[1]}. After each first-stage branch, second stage: '
                       f'Win {s2[0]}, Lose {s2[1]}.')]


@fig(P23 + 'Q21_U01')
def w21(sh, k):
    bod, abo = {1: (50, 48), 2: (80, 58), 3: (46, 40)}[k]
    aob = 180 - 2 * abo
    pol = lambda deg: np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    O = np.array([0.0, 0.0])
    D = pol(270)
    B = pol(270 + bod)
    A = pol(270 + bod + aob)
    C = np.array([1.75, -1.0])
    E = np.array([-1.75, -1.0])
    g = fl.Geo(-1.9, 1.95, -1.25, 1.2, scale=150)
    g.circle(O, 1)
    g.seg(E, C)
    g.seg(A, D)
    g.seg(O, B)
    g.seg(O, D)
    g.seg(A, B)
    g.dot(O, size=2.6)
    for nm, pt in (('A', A), ('B', B)):
        g.label(pt, nm, away=O)
    g.label(D, 'D', direction='s', px=11)
    g.label(C, 'C', direction='e', px=8)
    g.label(E, 'E', direction='w', px=8)
    g.text((O[0] - g.d(11), O[1] + g.d(9)), 'O', ha='right', va='bottom')
    g.angle(O, B, D, None, r_px=20)
    g.text((O[0] - g.d(6), O[1] - g.d(34)), f'{bod}°', ha='right', size=fl.FS - 1)
    g.angle(B, A, O, f'{abo}°', r_px=24, label_px=50, size=fl.FS - 1)
    return [F(g.save(), na=True, alt=f'Circle with centre O and points A, B and D on the circumference. CDE is the tangent at D, with C on the same side as B. '
                                       f'Lines OB, OD, AB and AD are drawn. Angle BOD is {bod}° and angle ABO is {abo}°.')]


@fig(P23 + 'Q22_U01')
def w22(sh, k):
    proj = fl.Oblique(angle=32, k=0.5)
    l, h, d = 5, 3.2, 3.4
    P = fl.cuboid_points(l, h, d, proj)
    # lettering: base A (front left), B (front right), C (back right), D (back left); F above A, G above B, H above C, E above D
    M = {'A': P['A'], 'B': P['B'], 'C': P['F'], 'D': P['E'], 'F': P['D'], 'G': P['C'], 'H': P['G'], 'E': P['H']}
    g = fl.Geo(-0.8, l + d * proj.c + 0.8, -0.8, h + d * proj.s + 0.8, scale=62)
    fl.draw_cuboid(g, l, h, d, proj)
    g.seg(M['F'], M['C'], lw=fl.LW)
    g.seg(M['A'], M['C'], dashed=True, lw=fl.LW)
    cen = (l / 2 + d * proj.c / 2, h / 2 + d * proj.s / 2)
    for nm, dr in (('A', 'sw'), ('B', 'se'), ('C', 'e'), ('D', 'nw'), ('F', 'nw'), ('G', 'ne'), ('H', 'ne'), ('E', 'nw')):
        g.label(M[nm], nm, direction=dr, px=9)
    return [F(g.save(), na=True, alt='Cuboid ABCDEFGH with base ABCD (A front left, B front right, C back right, D back left) and F directly above A. '
                                       'The diagonal FC is drawn, and the diagonal AC of the base.')]


# ───────────────────────────── 2024 June 1H ─────────────────────────────

@fig(P24 + 'Q03_U01', P24 + 'Q03_U02')
def y03(sh, k):
    top, left, right, bottom = {1: (11, 9, 5, 7), 2: (9, 7, 4, 5), 3: (12, 9, 6, 7)}[k]
    pts = [(0, left), (top, left), (top, left - right), (bottom, left - right), (bottom, 0), (0, 0)]
    sc = 270 / top
    g = fl.Geo(-0.9, top + 0.9, -0.9, left + 0.9, scale=sc)
    g.poly(pts)
    cen = (top / 2, left / 2)
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        g.right_angle(b, a, c, px=8)
    g.side(pts[0], pts[1], f'{top} m', away=cen)
    g.side(pts[5], pts[0], f'{left} m', away=cen)
    g.side(pts[1], pts[2], f'{right} m', away=cen)
    g.side(pts[4], pts[5], f'{bottom} m', away=cen)
    return [F(g.save(), na=True, alt=f'Plan of an L-shaped floor with all corners right angles. Top edge {top} m, left edge {left} m, right edge {right} m, bottom edge {bottom} m; '
                                       'the bottom right corner is missing (a rectangular notch).')]


@fig(P24 + 'Q04_U01', P24 + 'Q04_U02')
def y04(sh, k):
    v = {1: ([21, 24, 27], [20], [22, 26], [23, 25, 28, 29]),
         2: ([32, 36], [30, 34, 38], [31, 35], [33, 37, 39]),
         3: ([2, 4, 8], [6, 12], [3, 9], [1, 5, 7, 10, 11])}[k]
    img = _venn_filled(('P', 'Q'), v, 'ξ')
    return [F(img, alt=f'Venn diagram in a rectangle ξ with overlapping circles P and Q. P only: {", ".join(map(str, v[0]))}. P and Q: {", ".join(map(str, v[1]))}. '
                       f'Q only: {", ".join(map(str, v[2]))}. Outside both circles: {", ".join(map(str, v[3]))}.')]


@fig(P24 + 'Q06_U01')
def y06(sh, k):
    ys = {1: (-4, 5, lambda x: 2 * x / 3 + 2, '(−3, 0), (0, 2) and (3, 4)'),
          2: (-4, 6, lambda x: 4 * x / 3 + 1, '(−3, −3), (0, 1) and (3, 5)'),
          3: (-4, 8, lambda x: 5 * x / 2 + 2, '(−2, −3), (0, 2) and (2, 7)')}[k]
    y0, y1, f, desc = ys
    p = _coord_grid(-4, 4, y0, y1, unit=26)
    xs = np.linspace(-4, 4, 400)
    p.curve(xs, [f(x) for x in xs])
    xl = {1: 3.25, 2: 2.75, 3: 1.75}[k]
    p.label((xl, f(xl)), 'L', dx_px=-14, dy_px=2, ha='right', va='bottom')
    return [F(p.save(), alt=f'Coordinate grid, x from −4 to 4 and y from {y0} to {y1}. A straight line L passing through {desc}.')]


@fig(P24 + 'Q11_U01')
def y11(sh, k):
    tri = {1: [(-4, 1), (-3, 1), (-3, 3)], 2: [(1, 3), (3, 3), (1, 4)], 3: [(-5, -1), (-4, -1), (-4, 2)]}[k]
    p = _coord_grid(-6, 6, -6, 6, unit=26)
    p.poly(tri, fill=fl.SHADE)
    p.text({1: (-4.0, 2.45), 2: (2.2, 2.55), 3: (-5.0, 1.1)}[k], 'A')
    return [F(p.save(), alt=f'Coordinate grid, x and y from −6 to 6. Triangle A has vertices {", ".join(_pt(*q) for q in tri)}.')]

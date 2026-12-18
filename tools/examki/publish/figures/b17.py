"""EDX 1MA1 November 2022 Paper 3H: Q4 (tank), Q5 (similar triangles), Q6 (probability tree), Q13 (cumulative frequency graph)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_1MA1_2022_NOVEMBER_3H_'


@fig(P + 'Q04_U01')
def tank(sh, k):
    fg = sh['figures'][0]
    d, h = fg['diameter_cm'], fg['height_cm']
    t = sh['question_text']
    assert re.search(rf'diameter {d} ?cm and height {h} ?cm', t)
    s = 2.6 / (h / 160.0) if False else 150.0 / h * 1.0
    s = min(150.0 / h, 130.0 / d) * 1.0
    r = d / 2
    g = fl.Geo(-r * 1.1, r * 1.9, -r * 0.4, h + r * 0.75, scale=s)
    fl.draw_cylinder(g, r, h, centre=(0, 0))
    ytop = h + r * 0.32 + g.d(16)
    g.arrow((-r, ytop), (r, ytop), both=True)
    g.text((0, ytop + g.d(10)), f'{d} cm', va='bottom')
    xa = r * 1.35
    g.arrow((xa, 0), (xa, h), both=True)
    g.text((xa + g.d(6), h / 2), f'{h} cm', ha='left')
    return [F(g.save(), alt=f'A cylinder, diameter {d} cm and height {h} cm, with both measurements marked by double-headed arrows.')]


@fig(P + 'Q05_U01', P + 'Q05_U02')
def similar(sh, k):
    t = sh['question_text']
    BC, AC = (float(x) for x in re.search(r'BC = ([\d.]+) cm and AC = ([\d.]+) cm', t).groups())
    DE, DF = (float(x) for x in re.search(r'DE = ([\d.]+) cm and DF = ([\d.]+) cm', t).groups())
    fg = sh['figures'][0]
    assert (fg['small']['BC'], fg['small']['AC'], fg['large']['DE'], fg['large']['DF']) == (BC, AC, DE, DF)
    f = DF / AC                      # AC corresponds to DF
    EF, AB = BC * f, DE / f          # BC <-> EF, AB <-> DE
    assert abs(f - EF / BC) < 1e-9

    def build(base, left, right, ox, size):
        # base = bottom side length, left = side from left vertex, right = side from right vertex
        sc = size / max(base, left, right)
        b, l, r = base * sc, left * sc, right * sc
        x = (l * l + b * b - r * r) / (2 * b)
        y = math.sqrt(max(l * l - x * x, 1e-9))
        return np.array([ox, 0.0]), np.array([ox + b, 0.0]), np.array([ox + x, y])

    B, C, A = build(BC, AB, AC, 0.0, 3.8)
    E, Fp, D = build(EF, DE, DF, 5.0, 5.6)
    g = fl.Geo(-0.7, 11.3, -0.9, max(A[1], D[1]) + 0.7, scale=38)
    for tri in ((A, B, C), (D, E, Fp)):
        g.poly(list(tri), lw=fl.LW)
    cs, cl = (A + B + C) / 3, (D + E + Fp) / 3
    for Pt, n, c in ((A, 'A', cs), (B, 'B', cs), (C, 'C', cs), (D, 'D', cl), (E, 'E', cl), (Fp, 'F', cl)):
        g.label(Pt, n, away=c, px=12)
    g.angle(B, C, A, r_px=20)
    g.angle(E, Fp, D, r_px=20)
    g.angle(C, B, A, r_px=20, double=True)
    g.angle(Fp, E, D, r_px=20, double=True)
    fmt = lambda v: f'{v:g} cm'
    g.side(B, C, fmt(BC), away=cs, px=14)
    g.side(A, C, fmt(AC), away=cs)
    g.side(D, E, fmt(DE), away=cl, px=12)
    g.side(D, Fp, fmt(DF), away=cl)
    alt = (f'Two similar triangles. Triangle ABC has BC = {BC:g} cm and AC = {AC:g} cm; triangle DEF has DE = {DE:g} cm and '
           f'DF = {DF:g} cm. Angles B and E are marked equal with a single arc, angles C and F are marked equal with a double arc. '
           f'AB and EF are not labelled.')
    return [F(g.save(), alt=alt, na=True)]


@fig(P + 'Q06_U01')
def quiz_tree(sh, k):
    t = sh['question_text']
    p1 = re.search(r'win the [\w ]+ quiz is ([\d.]+)', t).group(1)
    p2 = re.search(r'win the [\w ]+ quiz is ([\d.]+)\n[\s\S]*?win the [\w ]+ quiz is ([\d.]+)', t).group(2)
    assert f'labelled {p1}' in t and f'labelled {p2}' in t
    g = fl.Geo(-0.2, 10.4, -0.2, 6.2, scale=50)
    O = (0.0, 3.0)
    n1 = {'win': (3.0, 4.5), 'do not win': (3.0, 1.5)}
    g.seg(O, n1['win'], lw=fl.LW_THIN)
    g.seg(O, n1['do not win'], lw=fl.LW_THIN)
    g.text((1.5, 4.0), p1, va='bottom')
    g.text((1.2, 1.9), '', va='top')
    g.text((1.5, 1.8), '.........', va='top', raw=True)
    g.text((3.1, 4.5), 'win', ha='left')
    g.text((3.1, 1.5), 'do not win', ha='left', raw=True)
    for key, (x0, y0) in (('win', (3.0, 4.5)), ('dnw', (3.0, 1.5))):
        sx = 3.0 + (0.8 if key == 'win' else 1.8)
        ex = 8.6
        for dy, lab in ((0.7, 'win'), (-0.7, 'do not win')):
            g.seg((sx, y0), (ex, y0 + dy), lw=fl.LW_THIN)
            g.text((ex + 0.1, y0 + dy), lab, ha='left', raw=(lab != 'win'))
            mx, my = (sx + ex) / 2 + 0.1, y0 + dy / 2
            if lab == 'win':
                g.text((mx, my + 0.08), p2, va='bottom')
            else:
                g.text((mx, my - 0.1), '.........', va='top', raw=True)
    alt = (f'A probability tree diagram with two stages. First stage: win with probability {p1}, and do not win with its '
           f'probability left blank. Second stage: after win, win with probability {p2} and do not win with a blank probability; '
           f'after do not win, win with probability {p2} and do not win with a blank probability.')
    return [F(g.save(), alt=alt)]


def _raw_text(sh):
    # the drawing is built from the stem as written; text_fix then removes the sentences it duplicates
    return sh.get('question_text_before_fixes', sh['question_text'])


@fig(P + 'Q13_U01')
def cf_graph(sh, k):
    t = _raw_text(sh)
    rows = sh['figures'][0]['rows']
    xlab = sh['figures'][0]['columns'][0]
    pts = [(float(a), float(b)) for a, b in re.findall(r'\(([\d.]+), ([\d.]+)\)', re.search(r'plots the points (.*?) and joins', t).group(1))]
    assert len(pts) == len(rows) == 5
    assert [p[1] for p in pts] == [float(r[1]) for r in rows]
    start0 = 'starting at (0, 0)' in t
    no_x = 'horizontal axis is numbered' in t
    ymax_tab = pts[-1][1]
    xmax = int(re.search(r'numbered 0 to (\d+)', t).group(1)) if no_x else None
    xr = max(p[0] for p in pts)
    # x axis: numbered to the top of the class intervals
    xend = xmax if xmax else (25 if xr <= 20 else 50)
    xstep = 10 if xend == 50 else 5
    top = int(re.search(r'numbered 0 to (\d+)', t).group(1)) if not no_x else None
    ymax = top if top else (80 if ymax_tab <= 80 else 100)
    ystep = {60: 10, 80: 10, 120: 20, 100: 20}[ymax]
    p = fl.Plot(0, xend, 0, ymax, width_px=440, height_px=400)
    p.grid(xstep, ystep, xstep / 5, ystep / 5)
    p.box_axes('' if no_x else xlab, 'Cumulative frequency' if no_x else '', x_ticks=range(0, xend + 1, xstep),
               y_ticks=range(0, ymax + 1, ystep))
    pl = ([(0, 0)] if start0 else []) + pts
    p.smooth(pl)
    p.points(pts)
    which = 'horizontal' if no_x else 'vertical'
    alt = (f'A cumulative frequency graph on graph paper. The horizontal axis is numbered 0 to {xend} in steps of {xstep}; the vertical axis '
           f'is numbered 0 to {ymax} in steps of {ystep}. The {which} axis has no label. Crosses are plotted at '
           + ', '.join(f'({a:g}, {b:g})' for a, b in pts) + ' and joined with a smooth curve' + (' starting at (0, 0).' if start0 else '.'))
    return [F(p.save(), alt=alt)]


text_fix([P + 'Q13_U01'],
         (r'Dmitri draws a cumulative', 'Dmitri draws this cumulative'),
         (r'He plots the points[^\n]*\n?', ''),
         (r'The (?:horizontal|vertical) axis is numbered[^\n]*\n?', ''))

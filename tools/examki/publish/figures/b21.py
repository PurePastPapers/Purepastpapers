"""EDX 1MA1 June 2023 Paper 3H: Q3 (parallel lines), Q7 (quadratic graph), Q10 (right-angled triangles), Q11 (box plots)."""

import math
import re

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2023_JUNE_3H_'


@fig(P + 'Q03_U01')
def parallel_lines(sh, k):
    fg = sh['figures'][0]
    (l1, l2) = fg['straight_lines']          # e.g. ACF, ADG
    top = l1[0]
    c, f_ = l1[1], l1[2]
    d, g_ = l2[1], l2[2]
    upper, lower = fg['parallel']            # e.g. BCD, EFG
    b, e = upper[0], lower[0]
    assert upper == b + c + d and lower == e + f_ + g_
    (k1, v1), (k2, v2) = list(fg['angles'].items())
    a1, a2 = float(v1.rstrip('°')), float(v2.rstrip('°'))
    assert k1 == e + f_ + c and k2 == c + d + g_
    t = sh['question_text']
    assert f'Angle {k1} = {v1}' in t and f'angle {k2} = {v2}' in t
    th1 = math.radians(180 - a1)             # direction of F->C (up and to the right)
    th2 = math.radians(a2)                   # direction of D->A (up, leaning left when a2 > 90)
    h, w = 2.6, 3.4
    Fp = (0.0, 0.0)
    C = (h / math.tan(th1), h)
    D = (C[0] + w, h)
    # apex: C + s(cos th1, sin th1) = D + u(cos th2, sin th2)
    det = -math.cos(th1) * math.sin(th2) + math.sin(th1) * math.cos(th2)
    s = (-(D[0] - C[0]) * math.sin(th2) + (D[1] - C[1]) * math.cos(th2)) / det
    A = (C[0] + s * math.cos(th1), C[1] + s * math.sin(th1))
    G = (D[0] - h * math.cos(th2) / math.sin(th2), 0.0)
    E = (-2.2, 0.0)
    B = (C[0] - 2.6, h)
    assert A[1] > h
    g = fl.Geo(-3.2, G[0] + 1.0, -0.6, A[1] + 0.7, scale=44)
    g.seg(A, Fp)
    g.seg(A, G)
    g.seg(B, D)
    g.seg(E, G)
    g.parallel((B[0], h), (D[0], h), at=0.35)
    g.parallel(E, G, at=0.35)
    g.angle(Fp, E, C, f'{v1}', r_px=26, label_px=40)
    g.angle(D, C, G, f'{v2}', r_px=26, label_px=40)
    g.label(A, top, direction=(0, 1), px=12)
    g.label(B, b, direction=(-1, 0.3), px=12)
    g.label(C, c, direction=(-0.2, 1), px=12)
    g.label(D, d, direction=(0.7, 0.8), px=12)
    g.label(E, e, direction=(-1, -0.5), px=12)
    g.label(Fp, f_, direction=(0, -1), px=12)
    g.label(G, g_, direction=(0.7, -0.7), px=12)
    alt = (f'Diagram: {l1} and {l2} are straight lines from the top vertex {top}. {upper} and {lower} are parallel '
           f'horizontal lines marked with arrows. {c} and {d} lie on the upper line, {f_} and {g_} on the lower line, '
           f'in the order {upper} and {lower} from left to right. Angle {k1} = {v1} and angle {k2} = {v2}.')
    return [F(g.save(), alt=alt, na=True)]


@fig(P + 'Q07_U01', P + 'Q07_U02')
def quadratic_graph(sh, k):
    t = sh['question_text']
    m = re.search(r'y = x² ([−+]) (\d+)x ([−+]) (\d+)', t)
    sg = lambda s: -1 if s == '−' else 1
    bq, cq = sg(m.group(1)) * int(m.group(2)), sg(m.group(3)) * int(m.group(4))
    f = lambda x: x * x + bq * x + cq
    pts = [(int(a.replace('−', '-')), int(b.replace('−', '-')))
           for a, b in re.findall(r'\((−?\d+), (−?\d+)\)', t.split('passes through')[1].split('It crosses')[0])]
    assert pts and all(f(x) == y for x, y in pts)
    lo, hi = sh['figures'][0]['x_range']
    assert pts[0][0] == lo and pts[-1][0] == hi
    ymin = math.floor(min(y for _, y in pts)) - 1
    ymax = max(y for _, y in pts) + 1
    p = fl.Plot(lo - 1, hi + 1, ymin, ymax, unit_px=28)
    p.grid(1, 1, 0.2, 0.2)
    p.cross_axes()
    p.fn(f, lo - 1, hi + 1)
    alt = (f'Graph of y = x² {m.group(1)} {m.group(2)}x {m.group(3)} {m.group(4)} on a coordinate grid, x axis from '
           f'{lo - 1} to {hi + 1} and y axis from {ymin} to {ymax}, one square for each 0.2. A smooth U-shaped curve '
           f'through the points ' + ', '.join(f'({x}, {y})' for x, y in pts) + '.')
    return [F(p.save(), alt=alt)]


@fig(P + 'Q10_U01')
def triangle_altitude(sh, k):
    fg = sh['figures'][0]
    AB, B, D = fg['AB'], fg['angle_B'], fg['angle_D']
    t = sh['question_text']
    assert f'AB = {AB} cm' in t and f'angle ABC = {B}°' in t and f'angle ADC = {D}°' in t
    h = AB * math.sin(math.radians(B))
    CB = AB * math.cos(math.radians(B))
    DC = h / math.tan(math.radians(D))
    A, C, Bp, Dp = (0, h), (0, 0), (CB, 0), (-DC, 0)
    sc = 300 / (DC + CB)
    g = fl.Geo(-DC - 0.6, CB + 0.8, -0.9, h + 0.8, scale=sc)
    g.poly([Dp, Bp, A])
    g.seg(A, C)
    g.right_angle(C, Dp, A)
    g.angle(Dp, Bp, A, f'{D}°', r_px=30, label_px=46)
    g.angle(Bp, Dp, A, f'{B}°', r_px=30, label_px=46)
    g.side(A, Bp, f'{fl._fmt(AB)} cm', away=Dp)
    g.label(A, 'A', direction=(0, 1))
    g.label(Bp, 'B', direction=(1, -0.4))
    g.label(Dp, 'D', direction=(-1, -0.4))
    g.label(C, 'C', direction=(0, -1))
    alt = (f'Triangle ABD with C on the base BD, D on the left and B on the right, and AC drawn from A perpendicular '
           f'to BD (right angle at C). AB = {fl._fmt(AB)} cm, angle ADC = {D}° and angle ABC = {B}°.')
    return [F(g.save(), alt=alt, na=True)]


def _box_axes_plot(lo, hi, step, label, rows):
    p = fl.Plot(lo, hi, 0, rows * 2 + 0.6, width_px=480, height_px=70 + 62 * rows)
    p.grid(step, 0.5, step / 5, 0.5, y0=0, y1=rows * 2 + 0.6)
    p.box_axes(label, '', x_ticks=fl._steps(lo, hi, step))
    p.ax.plot([lo, lo], [0, rows * 2 + 0.6], color='white', lw=2, zorder=1)
    return p


@fig(P + 'Q11_U01')
def box_blank(sh, k):
    fg = sh['figures'][0]
    ax = fg['axis']
    lo, hi, lab, name = ax['min'], ax['max'], ax['label'], fg['label']
    t = sh['question_text']
    assert f'runs from {lo} to {hi}' in t and name in t and lab in t
    p = _box_axes_plot(lo, hi, 5, lab, 1)
    p.text((lo - p.px_x(8), 1.3), name, ha='right')
    alt = (f'Blank grid for a box plot: horizontal axis {lab} from {lo} to {hi} with a labelled line every 5 and '
           f'1 small square for each 1; one empty row labelled {name}.')
    return [F(p.save(), alt=alt)]


@fig(P + 'Q11_U02')
def box_two(sh, k):
    figs = sh['figures']
    t = sh['question_text']
    m = re.search(r'axis, ([^,]+), from (\d+) to (\d+)', t)
    lab, lo, hi = m.group(1), int(m.group(2)), int(m.group(3))
    boxes, desc = [], []
    for e in figs:
        v = (e['min'], e['lq'], e['median'], e['uq'], e['max'])
        assert lo <= v[0] <= v[1] <= v[2] <= v[3] <= v[4] <= hi
        boxes.append((e['label'], v))
        desc.append(f"{e['label']}: least {v[0]:g}, lower quartile {v[1]:g}, median {v[2]:g}, upper quartile {v[3]:g}, greatest {v[4]:g}")
    for e in figs[:1]:
        assert f"{e['min']:g}" in t and f"{e['median']:g}" in t
    assert all(f'{x:g}' in t for x in boxes[1][1][:1] + boxes[1][1][-1:])
    out = []
    for (nm, v), dsc in zip(boxes, desc):
        alt = (f'Box plot on a horizontal axis, {lab} from {lo} to {hi} with a labelled line every 5, row labelled {nm}. '
               + dsc + '.')
        out.append(F(fl.box_plot(lo, hi, 5, lab, boxes=[(nm, v)]), alt=alt))
    return out

"""EDX 1MA1 June 2023 Paper 2H: Q4(b) number line, Q5 triangle and rectangle, Q9(b) cumulative frequency graph, Q12 rectangle in circle, Q13 triangle."""

import math
import re

import figlib as fl
from figures import F, fig

P = 'EDX_1MA1_2023_JUNE_2H_'


def _num(v):
    return str(int(v)) if float(v) == int(v) else str(v)


@fig(P + 'Q04_U02')
def number_line_m(sh, k):
    m = re.search(r'show the inequality (−?\d+) ≤ m < (−?\d+)', sh['question_text'])
    assert m, sh['question_text']
    lo, hi, step = -6, 6, 1
    p = fl.Plot(lo - 0.6, hi + 0.6, -1, 0.6, width_px=460, height_px=70)
    y = 0
    p.ax.annotate('', xy=(hi + 0.6, y), xytext=(lo - 0.6, y),
                  arrowprops=dict(arrowstyle='<|-|>', mutation_scale=10, lw=fl.LW_THIN, color=fl.INK))
    for x in range(lo, hi + 1):
        p.line((x, y - 0.12), (x, y + 0.12), lw=fl.LW_THIN)
        p.text((x, y - 0.25), str(x).replace('-', '−'), va='top', size=fl.FS_SMALL)
    p.text((hi + 0.6, y + 0.3), 'm', ha='right')
    return [F(p.save(), alt='A blank number line from −6 to 6 with every whole number marked, the axis labelled m.')]


@fig(P + 'Q05_U01')
def tri_rect(sh, k):
    fg = sh['figures'][0]['shapes']
    a, b = fg[0]['legs']
    c, d = fg[1]['sides']
    t = sh['question_text']
    assert str(a) in t and str(b) in t and str(c) in t and str(d) in t
    xv = 2.0
    def val(e):
        e = str(e).replace('−', '-').replace(' ', '')
        m = re.fullmatch(r'(\d*)x(?:([+-]\d+))?', e)
        if m:
            return (int(m.group(1)) if m.group(1) else 1) * xv + (int(m.group(2)) if m.group(2) else 0)
        return float(e)
    vh, hw = val(a), val(b)
    rw, rh = val(c), val(d)
    s = 1.0 if max(vh, hw) < 16 else 0.8
    g = fl.Geo(-2.5, hw * s + rw * s + 5.5, -1.6, vh * s + 0.6, scale=26)
    A, B, C = (0, 0), (hw * s, 0), (0, vh * s)
    g.poly([A, B, C])
    g.right_angle(A, B, C)
    g.text((-0.9, vh * s / 2), str(a))
    g.text((hw * s / 2, -0.8), str(b))
    x0 = hw * s + 2.5
    g.poly([(x0, 0), (x0 + rw * s, 0), (x0 + rw * s, rh * s), (x0, rh * s)])
    g.text((x0 + rw * s / 2, -0.8), str(c))
    g.text((x0 + rw * s + 1.6, rh * s / 2), str(d))
    return [F(g.save(), na=True,
              alt=f'A right-angled triangle with the two sides at the right angle labelled {a} cm (vertical) and {b} cm '
                  f'(horizontal), and a rectangle with sides labelled {c} cm and {d} cm.')]


@fig(P + 'Q09_U02')
def cf_graph(sh, k):
    t = sh['question_text']
    pts = [(float(x), float(y)) for x, y in re.findall(r'\((\d+), (\d+)\)', t.split('[A cumulative')[1])]
    tot = int(re.search(r'of (\d+)', t).group(1)) if re.search(r'about the \w+ of (\d+)', t) else None
    tot = int(re.search(r'(\d+) (?:people|students|parcels)', t).group(1))
    assert pts[-1][1] == tot and pts[0][1] == 0
    x0, x1 = pts[0][0], pts[-1][0]
    xs = x1 - x0
    xstep = 10 if xs >= 50 else 5 if xs >= 20 else 2
    xminor = xstep / 5
    ymax = int(math.ceil(tot / 10.0) * 10)
    p = fl.Plot(x0, x1 + xstep * 0.0, 0, ymax, width_px=440, height_px=400)
    p.grid(xstep, 10, xminor, 2)
    lab = re.search(r'\((\w) (years|minutes|kg)\)|\((\w) (\w+)\)', t)
    xlabel = {'a': 'Age (years)', 't': 'Time (minutes)', 'm': 'Mass (kg)'}[re.search(r'\((a|t|m) (?:years|minutes|kg)\)', t).group(1)]
    p.box_axes(xlabel, 'Cumulative frequency', x_ticks=range(int(x0), int(x1) + 1, xstep), y_ticks=range(0, ymax + 1, 10))
    p.curve([a for a, _ in pts], [b for _, b in pts])
    p.points(pts, marker='x')
    ptxt = ', '.join(f'({_num(a)}, {_num(b)})' for a, b in pts)
    return [F(p.save(), alt=f'A cumulative frequency graph on graph paper, {xlabel} on the horizontal axis from {_num(x0)} to '
                            f'{_num(x1)} and cumulative frequency up to {ymax} on the vertical axis, drawn through the points {ptxt}.')]


@fig(P + 'Q12_U01')
def rect_in_circle(sh, k):
    t = sh['question_text']
    m = re.search(r'rectangle ([A-Z])([A-Z])([A-Z])([A-Z]) drawn', sh['question_text'].split('\n')[0]) or re.search(r'\bis a rectangle', t)
    names = sh['figures'][0]['rectangle']
    w, h = sh['figures'][0]['sides']
    n1, n2, n3, n4 = names
    assert f'{n1}{n2} = {w} cm' in t and f'{n2}{n3} = {h} cm' in t
    R = math.hypot(w, h) / 2
    s = 1.0 if R < 9 else 0.8
    g = fl.Geo(-R * s - 2.3, R * s + 2.3, -R * s - 1.4, R * s + 1.4, scale=22 if R < 9 else 26)
    W, H = w / 2 * s, h / 2 * s
    Pa, Qb, Rc, Sd = (-W, H), (W, H), (W, -H), (-W, -H)   # P top-left, Q top-right, R bottom-right, S bottom-left
    g.circle((0, 0), R * s)
    g.poly([Pa, Qb, Rc, Sd])
    g.cross((0, 0))
    g.text((0.7, 0.55), 'O')
    for pt, nm in ((Pa, n1), (Qb, n2), (Rc, n3), (Sd, n4)):
        g.label(pt, nm, away=(0, 0))
    g.text((0, H - 0.65), f'{w} cm')
    g.side(Qb, Rc, f'{h} cm', away=(0, 0))
    return [F(g.save(), na=True,
              alt=f'A circle with centre O (marked with a cross) and rectangle {names} inside it with all four corners on the '
                  f'circle. {n1}{n2} = {w} cm (top side) and {n2}{n3} = {h} cm (right side).')]


@fig(P + 'Q13_U01')
def triangle_abc(sh, k):
    f = sh['figures'][0]
    A, B, C = f['vertices']
    ang = f['angle'][B]
    sA = f['sides']
    ab, ac = sA[A + B], sA[A + C]
    assert f'angle {A}{B}{C} = {ang}°' in sh['question_text'] and f'{A}{B} = {ab} cm' in sh['question_text']
    sinC = ab * math.sin(math.radians(ang)) / ac
    assert sinC < 1
    gC = math.asin(sinC)
    gA = math.pi - math.radians(ang) - gC
    bc = ac * math.sin(gA) / math.sin(math.radians(ang))
    Bp = (0, 0)
    Cp = (bc, 0)
    Ap = (ab * math.cos(math.radians(ang)), ab * math.sin(math.radians(ang)))
    sc = 0.5 if max(bc, ab) > 14 else 0.6
    Ap, Cp = (Ap[0] * sc, Ap[1] * sc), (Cp[0] * sc, 0)
    cen = ((Ap[0] + Cp[0]) / 3, Ap[1] / 3)
    g = fl.Geo(min(0, Ap[0]) - 1.8, Cp[0] + 1.8, -1.6, Ap[1] + 1.4, scale=34)
    g.poly([Ap, Bp, Cp])
    g.angle(Bp, Cp, Ap, f'{ang}°', r_px=26)
    g.label(Ap, A, away=cen)
    g.label(Bp, B, away=cen)
    g.label(Cp, C, away=cen)
    g.side(Bp, Ap, f'{ab} cm', away=cen)
    g.side(Ap, Cp, f'{ac} cm', away=cen)
    return [F(g.save(), na=True,
              alt=f'Triangle {A}{B}{C} with angle {A}{B}{C} = {ang}°, {A}{B} = {ab} cm and {A}{C} = {ac} cm.')]

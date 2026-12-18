"""Batch b31: 9MA0 June 2024 Paper 32 (Mechanics) Q1, Q2, Q3, Q5, Q6 diagrams."""

import math
import re

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_9MA0_2024_JUNE_32_'


def _ylab(p):
    p.text((p.px_x(9), p.ymax), r'speed $(\mathrm{m\,s^{-1}})$', ha='left', va='top', raw=True)


@fig(P + 'Q01_U01')
def particle_on_table(sh, k):
    t = sh['question_text']
    m = re.search(r'of mass ([\d.]+) kg', t)
    mass = m.group(1)
    word = re.search(r'A (\w+) P of mass', t).group(1)
    g = fl.Geo(-5, 5, -0.6, 2.0, scale=44)
    g.seg((-5, 0), (5, 0))
    g.dot((0, 0.2), size=7)
    g.text((0, 0.95), f'P ({mass} kg)', size=fl.FS)
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: a {word} P of mass {mass} kg shown as a dot on a horizontal line, labelled P ({mass} kg).')]


@fig(P + 'Q02_U01')
def speed_first(sh, k):
    t = sh['question_text']
    m = re.search(r'speed of (\d+) m s⁻¹ at t = (\d+)', t)
    v, T = int(m.group(1)), int(m.group(2))
    p = fl.Plot(-0.12 * T, T * 1.3, -0.14 * v, v * 1.3, width_px=360, height_px=240)
    p.sketch_axes(x_label='t (s)', y_label='', o_pos='sw')
    _ylab(p)
    p.line((0, 0), (T, v))
    p.line((T, 0), (T, v), dashed=True)
    p.line((0, v), (T, v), dashed=True)
    p.text((T, -p.px_y(8)), str(T), va='top')
    p.text((-p.px_x(8), v), str(v), ha='right')
    return [F(p.save(), caption='Figure 2',
              alt=f'Figure 2: speed-time graph, speed (m s⁻¹) against t (s). A straight line from the origin rises to speed {v} at t = {T}, '
                  f'with dashed lines to the axes marked {v} and {T}.')]


@fig(P + 'Q02_U02')
def speed_race(sh, k):
    t = sh.get('question_text_before_fixes', sh['question_text'])
    m = re.search(r'in a (\d+) m race that takes (\d+) s', t)
    D, end = int(m.group(1)), int(m.group(2))
    m = re.search(r'speed of (\d+) m s⁻¹ at t = (\d+)', t)
    v, t1 = int(m.group(1)), int(m.group(2))
    t2 = int(re.search(r'from t = \d+ to t = (\d+)', t).group(1))
    assert re.search(r'from t = %d to t = %d, crossing' % (t2, end), t)
    U = (2 * (D - v * (t2 - t1 / 2)) / (end - t2)) - v
    assert 0 < U < v
    p = fl.Plot(-0.12 * end, end * 1.2, -0.14 * v, v * 1.3, width_px=420, height_px=250)
    p.sketch_axes(x_label='t (s)', y_label='', o_pos='sw')
    _ylab(p)
    p.poly([(0, 0), (t1, v), (t2, v), (end, U)], closed=False)
    for x, y in ((t1, v), (t2, v), (end, U)):
        p.line((x, 0), (x, y), dashed=True)
    p.line((0, v), (t1, v), dashed=True)
    p.line((0, U), (end, U), dashed=True)
    for x in (t1, t2, end):
        p.text((x, -p.px_y(8)), str(x), va='top')
    p.text((-p.px_x(8), v), str(v), ha='right')
    p.text((-p.px_x(8), U), 'U', ha='right')
    return [F(p.save(), caption='Figure 2',
              alt=f'Figure 2: speed-time graph. Straight line from the origin to speed {v} at t = {t1}, level at {v} until t = {t2}, '
                  f'then falling in a straight line to speed U at t = {end}. Dashed lines drop to the t axis at {t1}, {t2} and {end}; '
                  f'the axis is marked {v} and U.')]


@fig(P + 'Q03_U01')
def incline(sh, k):
    m = re.search(r'tan α = (\d+)/(\d+)', sh['question_text'])
    a, b = int(m.group(1)), int(m.group(2))
    L = 6.0
    h = L * a / b
    if h > 4.2:
        L = 4.2 * b / a
        h = 4.2
    # plane rises to the right
    g = fl.Geo(-0.8, L + 0.6, -0.6, h + 0.9, scale=46)
    O, B, C = (0, 0), (L, 0), (L, h)
    g.poly([O, B, C])
    th = math.atan2(h, L)
    u, nrm = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
    s = 0.55 * L
    c = (s * u[0] + 0.14 * nrm[0], s * u[1] + 0.14 * nrm[1])
    g.dot(c, size=7)
    g.text((c[0] + 0.42 * nrm[0], c[1] + 0.42 * nrm[1]), 'P')
    g.angle(O, B, C, 'α', r_px=36)
    return [F(g.save(), caption='Figure 3',
              alt=f'Figure 3: a right-angled wedge forming a plane inclined at angle α to the horizontal (tan α = {a}/{b}), '
                  f'with a particle P resting on the sloping surface.')]


@fig(P + 'Q05_U01')
def projectile(sh, k):
    t = sh['question_text']
    v = float(re.search(r'velocity (\d+) m s⁻¹', t).group(1))
    a, b = (int(x) for x in re.search(r'tan α = (\d+)/(\d+)', t).groups())
    al = math.atan2(a, b)
    R = 2 * v * v * math.sin(al) * math.cos(al) / 9.8
    H = (v * math.sin(al)) ** 2 / (2 * 9.8)
    # scale so width is about 6 units
    S = 6.0 / R
    f = lambda x: x * math.tan(al) - 4.9 * x * x / (v * math.cos(al)) ** 2
    pts = [(S * R * i / 100, S * f(R * i / 100)) for i in range(101)]
    h = S * H
    g = fl.Geo(-0.7, 6.8, -0.7, h + 0.9, scale=44)
    g.seg((-0.5, 0), (6.5, 0))
    g.path(pts)
    d = 1.5 / math.hypot(1, math.tan(al))
    g.arrow((0, 0), (d, d * math.tan(al)), dashed=False)
    g.angle((0, 0), (1, 0), (math.cos(al), math.sin(al)), 'α', r_px=34)
    g.text((d * 0.5 - 0.5, d * math.tan(al) * 0.5 + 0.35), rf'${int(v)}\ \mathrm{{m\,s^{{-1}}}}$', raw=True)
    g.text((-0.3, -0.3), 'O')
    g.text((6.0 + 0.3, -0.3), 'A')
    return [F(g.save(),
              alt=f'Figure: the path of a stone projected from a point O on horizontal ground at {int(v)} m s⁻¹ at angle α to the '
                  f'horizontal (tan α = {a}/{b}); it rises to a greatest height and lands at A on the same ground. Labels O, A, α and '
                  f'{int(v)} m s⁻¹.')]


@fig(P + 'Q06_U01')
def rod_peg(sh, k):
    t = sh['question_text']
    ac = float(re.search(r'AC = ([\d.]+)a', t).group(1))
    a, b = (int(x) for x in re.search(r'tan θ = (\d+)/(\d+)', t).groups())
    th = math.atan2(a, b)
    L = 5.2
    u = (math.cos(th), math.sin(th))
    nrm = (-math.sin(th), math.cos(th))
    A = (0, 0)
    B = (L * u[0], L * u[1])
    C = (L * ac / 2 * u[0], L * ac / 2 * u[1])
    g = fl.Geo(-0.8, B[0] + 0.8, -0.8, B[1] + 0.8, scale=44)
    g.seg((-0.6, 0), (B[0] + 0.6, 0))
    g.seg(A, B, lw=2.2)
    r = 0.13
    g.circle((C[0] - r * nrm[0], C[1] - r * nrm[1]), r, fill='white', zorder=3)
    g.text((C[0] - 0.55 * nrm[0] + 0.1, C[1] - 0.55 * nrm[1]), 'P')
    g.text((A[0] - 0.3, A[1] - 0.3), 'A')
    g.text((B[0] + 0.3 * nrm[0] + 0.1, B[1] + 0.3 * nrm[1] + 0.1), 'B')
    g.text((C[0] + 0.45 * nrm[0], C[1] + 0.45 * nrm[1]), 'C')
    g.angle(A, (1, 0), u, 'θ', r_px=42)
    return [F(g.save(), caption='Figure 5',
              alt=f'Figure 5: a rod AB leaning at angle θ to horizontal ground (tan θ = {a}/{b}), end A on the ground, resting against a small '
                  f'peg P at point C between A and B, where AC = {ac}a.')]


text_fix(P + 'Q02_U02', (r'in a (\d+) m race that takes', r'in a race of \1 m that takes'))

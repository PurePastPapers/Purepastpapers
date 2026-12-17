"""Batch b12: 9MA0 June 2025 Paper 2 Q15, Paper 31 Q1 and Paper 32 Q2, Q5, Q6.

Paper 32 Q3 and Q4 have no diagram: their only bracketed line is the "[In this question, ...]"
instruction, which is question text, not a figure placeholder.
"""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig


# ───────────────────────────── local helpers ─────────────────────────────

def _hatched(g, A, B, side, step_px=8, len_px=7):
    """Line AB (a wall, the ground) with short hatch strokes on the `side` (unit-ish vector) of it."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    g.seg(A, B, lw=fl.LW)
    t = B - A
    L = math.hypot(*t)
    t = t / L
    s = np.asarray(side, float)
    s = s / math.hypot(*s)
    stroke = (s - t) / math.sqrt(2) * g.d(len_px)
    n = int(L / g.d(step_px))
    for i in range(n + 1):
        P = A + t * (g.d(3) + i * g.d(step_px))
        if np.dot(P - A, t) > L:
            break
        g.seg(P, P + stroke, lw=fl.LW_THIN * 0.8)


def _dotted(g, M, half_px=20):
    """A short dotted answer line ('........') centred at M."""
    xs = np.linspace(M[0] - g.d(half_px), M[0] + g.d(half_px), 11)
    g.ax.plot(xs, [M[1]] * len(xs), '.', ms=1.7, color=fl.INK, clip_on=False)


def _frac(s):
    a, b = s.split('/')
    return float(a) / float(b)


# ───────────────────────────── Paper 2 Q15: y = f(x) with a peak on the y-axis ─────────────────────────────

@fig('EDX_9MA0_2025_JUNE_02_Q15_U01', 'EDX_9MA0_2025_JUNE_02_Q15_U02')
def p2_q15(sh, k):
    text = sh['question_text']
    m = re.search(r'intersects the x-axis at (−?[\d.]+) and (−?[\d.]+)', text)
    lo, hi = m.group(1), m.group(2)
    # f(x) = c(a² − x²)/(a² + x²)² has the same shape for every a: in u = x/a it is (1 − u²)/(1 + u²)².
    # Sketch: the dip below the axis is exaggerated with a smooth positive factor (zeros and turning-point
    # pattern unchanged), as in a real sketch where the minima would otherwise be invisible.
    def y(u):
        return (1 - u * u) / (1 + u * u) ** 2 * (1 + 2.2 * u * u / (1 + u * u))

    us = np.linspace(1, 4, 3001)
    u_min = us[np.argmin([y(u) for u in us])]
    y_min = y(u_min)
    U = 3.9
    p = fl.Plot(-U, U + 0.15, -0.62, 1.22, width_px=440, height_px=250)
    uu = np.linspace(-1, 1, 200)
    p.shade(list(zip(uu, [y(u) for u in uu])) + [(1, 0), (-1, 0)])
    p.sketch_axes(x_label='x', y_label='y', o_pos='sw')
    p.fn(y, -U + 0.1, U - 0.1)
    p.text((1 - p.px_x(4), -p.px_y(5)), hi, ha='right', va='top', size=fl.FS_SMALL + 1)
    p.text((-1 + p.px_x(4), -p.px_y(5)), lo, ha='left', va='top', size=fl.FS_SMALL + 1)
    p.text((-u_min, y_min - p.px_y(6)), 'P', va='top')
    p.text((u_min, y_min - p.px_y(6)), 'Q', va='top')
    p.text((0.42, 0.3), 'R')
    alt = (f'Figure 5: sketch of the curve y = f(x) on x and y axes with origin O. The curve has a single maximum on the '
           f'positive y-axis and is symmetrical about the y-axis. It crosses the x-axis at {lo} and {hi}, falls to a minimum '
           f'point P to the left of {lo} and a minimum point Q to the right of {hi}, both below the x-axis, and then rises '
           f'towards the x-axis from below as x moves further from O in either direction. The finite region R between the '
           f'curve and the x-axis, from x = {lo} to x = {hi}, is shaded.')
    return [F(p.save(), alt=alt, caption='Figure 5')]


# ───────────────────────────── Paper 31 Q1: tree diagram, probabilities to complete ─────────────────────────────

def _bag_tree(first, second, heads=('Bag A', 'Bag B'), width_px=420):
    """Two-stage tree with every probability left as a dotted answer line."""
    n1, n2 = len(first), len(second)
    gap = 1.0
    leaves = n1 * n2
    top = (leaves - 1) / 2 * gap
    leaf_y = [top - i * gap for i in range(leaves)]
    node_y = [np.mean(leaf_y[i * n2:(i + 1) * n2]) for i in range(n1)]
    X1, lab1 = 3.3, 1.55          # first-stage branch end, room for the longest first-stage word
    X2s = X1 + lab1
    X2 = X2s + 3.0
    W = X2 + 1.6
    g = fl.Geo(-0.2, W, leaf_y[-1] - 0.6, top + 1.25, scale=width_px / (W + 0.2))
    root = np.array([0.0, 0.0])
    for i, word in enumerate(first):
        E = np.array([X1, node_y[i]])
        g.seg(root, E, lw=fl.LW_THIN)
        g.text((X1 + 0.12, node_y[i]), word, ha='left')
        M = (root + E) / 2
        nrm = fl._unit(fl._perp(E - root))
        if nrm[1] < 0:
            nrm = -nrm
        side = 1 if node_y[i] >= 0 else -1
        _dotted(g, M + nrm * side * g.d(13) + np.array([0, 0]), half_px=19)
        for j, word2 in enumerate(second):
            S = np.array([X2s, node_y[i]])
            E2 = np.array([X2, leaf_y[i * n2 + j]])
            g.seg(S, E2, lw=fl.LW_THIN)
            g.text((X2 + 0.12, E2[1]), word2, ha='left')
            M2 = (S + E2) / 2
            up = E2[1] >= S[1]
            _dotted(g, M2 + np.array([0, g.d(11) if up else -g.d(11)]), half_px=19)
    g.text((X1 + 0.12 + 0.55, top + 0.9), heads[0], ha='center', va='center', raw=True)
    g.text((X2 + 0.12 + 0.55, top + 0.9), heads[1], ha='center', va='center', raw=True)
    return g.save()


@fig('EDX_9MA0_2025_JUNE_31_Q01_U01')
def p31_q01(sh, k):
    img = _bag_tree(['Red', 'Yellow', 'Green'], ['Red', 'Yellow'])
    alt = ('Tree diagram to complete. The first set of branches is for Bag A and has three branches labelled Red, Yellow '
           'and Green. From the end of each of these, a second set of branches for Bag B has two branches labelled Red and '
           'Yellow. There is a dotted line on each of the nine branches for its probability to be written in; no '
           'probabilities are given.')
    return [F(img, alt=alt, after='Hence complete the tree diagram')]


# ───────────────────────────── Paper 32 Q2: box on a rough horizontal plane ─────────────────────────────

@fig('EDX_9MA0_2025_JUNE_32_Q02_U01')
def p32_q02(sh, k):
    text = sh['question_text']
    force = re.search(r'force of magnitude ([\d.]+) N', text).group(1)
    sin_a = _frac(re.search(r'sin α = (\d+/\d+)', text).group(1))
    a = max(math.asin(sin_a), math.radians(22))   # roughly to scale; very small angles opened up a little to label
    down = 'pointing downwards' in text
    g = fl.Geo(-3.2, 3.4, -0.35, 2.6, scale=62)
    w, h = 0.75, 0.95
    g.seg((-3.0, 0), (3.2, 0))
    g.poly([(-w, 0), (w, 0), (w, h), (-w, h)])
    g.text((0, h / 2), 'B')
    L = 1.9
    if not down:
        P = np.array([w, h * 0.5])
        T = P + L * np.array([math.cos(a), math.sin(a)])
        g.arrow(P, T, head=11)
        g.seg(P, P + np.array([1.25, 0]), dashed=True, lw=fl.LW_THIN)
        g.angle(P, P + np.array([1, 0]), T, 'α', r_px=26)
        g.text(T + np.array([g.d(4), g.d(4)]), f'{force} N', ha='left', va='bottom')
        how = (f'a force of magnitude {force} N acts on the right-hand side of the box, pulling it, along a line at angle α '
               f'above the horizontal; α is marked between the force and a dashed horizontal line')
    else:
        P = np.array([-w, h * 0.62])
        S = P - L * np.array([math.cos(a), -math.sin(a)])
        g.arrow(S, P, head=11)
        g.seg(P, P - np.array([1.4, 0]), dashed=True, lw=fl.LW_THIN)
        g.angle(P, P - np.array([1, 0]), S, 'α', r_px=34)
        g.text(S + np.array([-g.d(4), g.d(4)]), f'{force} N', ha='right', va='bottom')
        how = (f'a force of magnitude {force} N acts on the left-hand side of the box, pushing it, along a line at angle α '
               f'below the horizontal, pointing down towards the plane; α is marked between the force and a dashed '
               f'horizontal line')
    alt = f'Figure 2: a box B rests on a horizontal line representing the plane; {how}.'
    return [F(g.save(), alt=alt, caption='Figure 2')]


# ───────────────────────────── Paper 32 Q5: stone projected from a cliff ─────────────────────────────

@fig('EDX_9MA0_2025_JUNE_32_Q05_U01')
def p32_q05(sh, k):
    text = sh['question_text']
    u = float(re.search(r'speed ([\d.]+) m s⁻¹', text).group(1))
    tan_t = _frac(re.search(r'tan θ = (\d+/\d+)', text).group(1))
    na = float(re.search(r'NA = ([\d.]+) m', text).group(1))
    th = max(math.atan(tan_t), math.radians(32))   # drawn angle (not to scale): keep a shallow launch from crowding its labels
    tan_t = math.tan(th)
    ux, uy = u * math.cos(th), u * math.sin(th)
    # not to scale: H is asked for in the question, so the cliff is drawn with a fixed, neutral height; the path keeps the stated
    # launch angle and still lands at A.
    H = 0.34 * na
    kq = (H + na * tan_t) / na ** 2                 # y = H + x tan(th) - kq x^2
    top = H + tan_t ** 2 / (4 * kq)
    s = 360 / na                                   # px per metre: NA is 360 px wide
    g = fl.Geo(-0.16 * na, na * 1.1, -60 / s, top + 22 / s, scale=s)
    cw = 0.14 * na
    g.poly([(-cw, 0), (0, 0), (0, H), (-cw, H)], closed=True, fill=fl.SHADE, lw=0.01, color='white')
    g.path([(-cw, H), (0, H), (0, 0)])
    g.seg((-cw, 0), (na * 1.08, 0))
    xs_ = np.linspace(0, na, 300)
    g.path(list(zip(xs_, H + xs_ * tan_t - kq * xs_ ** 2)))
    O = np.array([0, H])
    d = np.array([math.cos(th), math.sin(th)])
    small = th < math.radians(30)
    V = O + d * g.d(66 if small else 62)
    g.arrow(O, V, head=11)
    g.seg(O, O + np.array([g.d(84 if small else 58), 0]), dashed=True, lw=fl.LW_THIN)
    g.angle(O, O + np.array([1, 0]), V, 'θ', r_px=50 if small else 30, label_px=60 if small else None)
    sp = f'{u:g}'
    g.text(V + d * g.d(3) + np.array([-g.d(2), g.d(3)]), sp + r' m s$^{-1}$', ha='right', va='bottom', raw=True)
    g.text(O + np.array([-g.d(5), g.d(5)]), 'O', ha='right', va='bottom')
    g.text((0, -g.d(6)), 'N', va='top')
    g.text((na, -g.d(6)), 'A', va='top')
    g.text((g.d(7), H / 2), '$H$ m', ha='left', raw=True)
    yd = -g.d(36)
    g.arrow((0, yd), (na, yd), both=True, head=9, lw=fl.LW_THIN)
    g.seg((0, -g.d(24)), (0, yd - g.d(5)), lw=fl.LW_THIN * 0.8)
    g.seg((na, -g.d(24)), (na, yd - g.d(5)), lw=fl.LW_THIN * 0.8)
    g.text((na / 2, yd - g.d(4)), f'{na:g} m', va='top')
    alt = (f'Figure 3: a cliff with vertical face ON, where O is at the top of the cliff and N is at its foot on horizontal '
           f'ground; ON is labelled H m. A stone is projected from O with speed {sp} m s⁻¹ at an angle θ above the '
           f'horizontal (θ marked between the velocity arrow and a dashed horizontal line through O). Its path rises to a '
           f'highest point and then falls to hit the ground at A. The distance NA along the ground is marked {na:g} m.')
    return [F(g.save(), alt=alt, caption='Figure 3')]


# ───────────────────────────── Paper 32 Q6: rod against a wall ─────────────────────────────

def _rod(ac, angle_deg, letter, particle_at_b=False):
    """Rod AB (length 2 units) with A on the ground and B against a wall on the right; C at distance ac from A."""
    a = math.radians(angle_deg)
    A = np.array([-2 * math.sin(a), 0.0])
    B = np.array([0.0, 2 * math.cos(a)])
    x0 = min(A[0] - 0.4, -1.7)
    g = fl.Geo(x0 - 0.05, 0.32, -0.3, B[1] + 0.32, scale=125)
    _hatched(g, (x0, 0), (0, 0), (0, -1))
    _hatched(g, (0, 0), (0, B[1] + 0.28), (1, 0))
    g.seg(A, B, lw=2.4)
    C = A + (B - A) * ac / 2
    g.dot(C, size=6)
    if particle_at_b:
        g.dot(B, size=6)
    g.angle(B, A, (0, 0), letter, r_px=30 if angle_deg >= 27 else 44)
    nrm = fl._unit(fl._perp(B - A))          # points up-left, away from the wall corner
    if nrm[0] > 0:
        nrm = -nrm
    g.text(A + np.array([-g.d(4), g.d(4)]), 'A', ha='right', va='bottom')
    g.text(B + np.array([-g.d(7), g.d(3)]), 'B', ha='right', va='bottom')
    g.text(C + nrm * g.d(12), 'C', ha='right', va='bottom')
    return g.save()


def _ac(text):
    m = re.search(r'AC = ([\d.]*)a', text)
    return float(m.group(1) or 1)


@fig('EDX_9MA0_2025_JUNE_32_Q06_U01', 'EDX_9MA0_2025_JUNE_32_Q06_U02', 'EDX_9MA0_2025_JUNE_32_Q06_U03')
def p32_q06(sh, k):
    ac = _ac(sh['question_text'])
    img = _rod(ac, 28, 'α')
    acs = f'{ac:g}a' if ac != 1 else 'a'
    where = {1.0: 'at the midpoint of the rod', 1.5: 'three quarters of the way from A to B',
             0.5: 'one quarter of the way from A to B'}.get(ac, f'at distance {acs} from A')
    alt = (f'Figure 4: a rod AB with end A on horizontal ground and end B against a vertical wall. The rod makes an angle α '
           f'with the wall, marked at B between the rod and the wall. A particle is attached at the point C on the rod, '
           f'{where} (AC = {acs}).')
    return [F(img, alt=alt, caption='Figure 4')]


@fig('EDX_9MA0_2025_JUNE_32_Q06_U04')
def p32_q06d(sh, k):
    text = sh['question_text']
    ac = _ac(text)
    tb = _frac(re.search(r'tan β = (\d+/\d+)', text).group(1))
    img = _rod(ac, math.degrees(math.atan(tb)), 'β', particle_at_b=True)
    acs = f'{ac:g}a' if ac != 1 else 'a'
    alt = (f'Figure 5: a rod AB with end A on horizontal ground and end B against a vertical wall. The rod makes an angle β '
           f'with the wall, marked at B between the rod and the wall. Particles are attached to the rod at the point C, '
           f'where AC = {acs}, and at the end B.')
    return [F(img, alt=alt, caption='Figure 5')]

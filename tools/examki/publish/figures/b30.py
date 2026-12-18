"""EDX 9MA0 Nov 2021 Paper 32 (mechanics): Q2 pulley on a rough plane, Q3 beam against a wall, Q4 projectile from a cliff."""

import math
import re
from fractions import Fraction

import numpy as np

import figlib as fl
from figures import F, fig

P = 'EDX_9MA0_2021_NOVEMBER_32_'


def _tan(text):
    m = re.search(r'tan α = (\d+)/(\d+)', text)
    return int(m.group(2)) and (int(m.group(1)), int(m.group(2)))


@fig(P + 'Q02_U01', P + 'Q02_U02')
def pulley_plane(sh, k):
    t = sh['question_text']
    n, d = _tan(t)
    ang = math.atan2(n, d)
    ma = re.search(r'A of mass (\d*m)', t).group(1)
    mb = re.search(r'B of mass (\d*m)', t).group(1)
    assert ma in t and mb in t
    L = 6.0
    c, s = math.cos(ang), math.sin(ang)
    top = np.array([L * c, L * s])
    g = fl.Geo(-0.6, top[0] + 3.2, -0.9, top[1] + 1.1, scale=46)
    g.seg((-0.4, 0), (top[0] + 3.0, 0))
    g.seg((0, 0), tuple(top))
    nrm = np.array([-s, c])
    off = nrm * g.d(5)
    a_pos = np.array([c, s]) * L * 0.62
    pr = g.d(8)
    pc = top + nrm * pr
    g.circle(tuple(pc), pr, fill='white')
    # string: along the slope from A, over the pulley, then down to B
    g.seg(tuple(a_pos + off), tuple(pc + nrm * 0))
    bx = pc[0] + pr * s
    b_pos = np.array([bx, top[1] + nrm[1] * pr * 2 - 1.7 - 0.2])
    b_pos[1] = max(b_pos[1], 1.0)
    g.seg((bx, pc[1] - 0.0), tuple(b_pos))
    g.dot(tuple(a_pos + nrm * g.d(9)), size=7)
    g.dot(tuple(b_pos), size=7)
    g.text(tuple(pc + np.array([g.d(10), g.d(14)])), 'P', ha='left', va='bottom')
    g.text(tuple(a_pos + nrm * g.d(9) + np.array([-g.d(12), g.d(6)])), f'$A$ ({ma[:-1]}$m$)', ha='right', va='bottom', raw=True)
    g.text(tuple(b_pos + np.array([g.d(10), 0])), f'$B$ ({mb[:-1]}$m$)', ha='left', va='center', raw=True)
    g.angle((0, 0), (1, 0), (c, s), 'α', r_px=32)
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: a plane inclined at angle α to the horizontal ground. Particle A of mass {ma} rests on the plane. '
                  f'A string from A runs up the plane parallel to it and over a pulley P at the top. Particle B of mass {mb} hangs '
                  f'vertically below P.')]


@fig(P + 'Q03_U01', P + 'Q03_U02')
def beam_wall(sh, k):
    t = sh['question_text']
    m = re.search(r'AG = (\d+)a/(\d+)', t)
    f = Fraction(int(m.group(1)), int(m.group(2))) / 2   # AG as a fraction of AB (length 2a)
    assert 0 < f < 1
    th = math.radians(62)
    L = 6.0
    A = np.array([0.0, 0.0])
    B = np.array([L * math.cos(th), L * math.sin(th)])
    g = fl.Geo(-1.4, B[0] + 1.0, -0.8, B[1] + 0.9, scale=42)
    g.seg((-1.2, 0), (B[0], 0))
    g.seg((B[0], 0), (B[0], B[1] + 0.7))
    g.seg(tuple(A), tuple(B))
    u = (B - A) / L
    n = np.array([-u[1], u[0]])
    o = n * g.d(26)
    g.arrow(tuple(A + o), tuple(B + o), head=8, both=True, lw=fl.LW_THIN)
    M = (A + B) / 2 + o
    g.text(tuple(M + n * g.d(12)), '2a', ha='right')
    G = A + u * L * float(f)
    g.dot(tuple(G), size=5)
    g.text(tuple(G + np.array([g.d(10), -g.d(10)])), 'G', ha='left', va='top')
    g.text((A[0] - g.d(6), -g.d(6)), 'A', ha='right', va='top')
    g.text((B[0] + g.d(8), B[1] + g.d(4)), 'B', ha='left', va='bottom')
    g.angle(tuple(A), (1, 0), tuple(u), 'θ', r_px=34)
    return [F(g.save(), caption='Figure 2',
              alt=f'Figure 2: a beam AB of length 2a leaning against a vertical wall. End A is on horizontal ground, end B touches the wall '
                  f'on the right, and the beam makes angle θ with the ground. The length 2a is marked along the beam. The centre of mass G '
                  f'is marked on the beam with AG = {m.group(1)}a/{m.group(2)}.')]


@fig(P + 'Q04_U01', P + 'Q04_U02')
def projectile(sh, k):
    t = sh['question_text']
    v = float(re.search(r'speed (\d+) m s⁻¹', t).group(1))
    h = float(re.search(r'is (\d+) m vertically above', t).group(1))
    n, d = _tan(t)
    ang = math.atan2(n, d)
    vx, vy = v * math.cos(ang), v * math.sin(ang)
    T = (vy + math.sqrt(vy * vy + 20 * h)) / 10
    R = vx * T
    assert abs(vx * 0 + h + vy * T - 5 * T * T) < 1e-6
    ymax = h + vy * vy / 20
    sc = 8.0 / R                       # keep the whole picture the same width, true shape
    g = fl.Geo(-1.6, 8.0 + 0.9, -0.6, h * sc + 2.0 + (ymax - h) * sc, scale=44)
    O = np.array([0.0, h * sc])
    xs = np.linspace(0, T, 200)
    ys = (h + vy * xs - 5 * xs ** 2) * sc
    g.path(list(zip(vx * xs * sc, ys)))
    g.seg((-1.2, 0), (R * sc + 0.7, 0))
    g.seg((0, 0), tuple(O))
    g.seg((-1.2, O[1]), (-0.02, O[1]))
    g.seg((0, O[1]), (1.6, O[1]), dashed=True)
    g.arrow((-0.35, O[1]), (-0.35, 0), head=8, both=True, lw=fl.LW_THIN)
    g.text((-0.5, O[1] / 2), f'{int(h)} m', ha='right')
    g.text((0.12, 0.12), 'N', ha='left', va='bottom') if False else g.text((-0.05, -0.1), 'N', ha='right', va='top')
    g.text((R * sc, -0.1), 'A', va='top')
    g.text((-0.12, O[1] + 0.1), 'O', ha='right', va='bottom')
    tip = O + np.array([math.cos(ang), math.sin(ang)]) * 1.7
    g.arrow(tuple(O), tuple(tip), head=9)
    g.text(tuple(tip + np.array([-0.05, 0.12])), f'{int(v)} m s$^{{-1}}$', ha='right', va='bottom', raw=True)
    g.angle(tuple(O), (1, O[1]) if False else tuple(O + (1, 0)), tuple(tip), 'α', r_px=44, label_px=62 + (14 if ang < 0.4 else 0))
    return [F(g.save(), caption='Figure 3',
              alt=f'Figure 3: a vertical cliff with N on horizontal ground at its foot and O at the top, {int(h)} m above N. A curved path '
                  f'starts at O with speed {int(v)} m s⁻¹ at angle α above the horizontal (dashed line from O) and reaches the ground at A, '
                  f'to the right of N.')]

"""9MA0 October 2020 Paper 32 (Mechanics): Q4 ladder against a rail (Figure 1) and Q5 projectile from a height (Figure 2)."""

import math
import re

import figlib as fl
from figures import F, fig


@fig('EDX_9MA0_2020_OCTOBER_32_Q04_U01', 'EDX_9MA0_2020_OCTOBER_32_Q04_U02')
def ladder_rail(sh, k):
    t = sh['question_text']
    m = re.search(r'\[Figure 1: a uniform (?:ladder|plank) ([A-Z])([A-Z]) leans against a horizontal rail at ([A-Z]).*?'
                  r'\1\2 = (\d+)a and the vertical height of \3 above the ground is (\d+)a', t, re.S)
    lo, hi, rail, n, h = m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))
    s = re.search(r'sin α = (\d+)/(\d+)', t)
    sa = int(s.group(1)) / int(s.group(2))
    assert f'{n}a' in t and f'height {h}a' in t
    ca = math.sqrt(1 - sa * sa)
    ac = h / sa
    assert ac < n, 'rail must be below the top of the ladder'
    L = 10.0
    u = L / n                                   # drawing units per a
    ex, ey = ca, sa                              # ladder direction
    A = (0.0, 0.0)
    B = (L * ex, L * ey)
    C = (ac * u * ex, ac * u * ey)
    g = fl.Geo(-2.3, L * ex + 2.2, -1.1, L * ey + 1.0, scale=26)
    g.seg((-1.6, 0), (C[0] + 2.0, 0))
    g.seg(A, B, lw=2.2)
    g.dot(C, size=7)
    g.angle(A, (1, 0), B, 'α', r_px=34)
    g.label(A, lo, direction=(-0.4, -1), px=13)
    g.label(B, hi, direction=(0.6, 0.8), px=12)
    g.label(C, rail, direction=(-1, 0.6), px=11)
    # vertical height arrow to the right of C
    xv = C[0] + 1.7
    g.arrow((xv, 0), (xv, C[1]), both=True, head=9, lw=0.9)
    g.seg((C[0], C[1]), (xv + 0.25, C[1]), lw=0.6, dashed=True)
    g.text((xv + 0.15, C[1] / 2), f'{h}a', ha='left')
    # length arrow parallel to the ladder, up-left of it
    nx, ny = -ey, ex
    off = 1.4
    P, Q = (A[0] + nx * off, A[1] + ny * off), (B[0] + nx * off, B[1] + ny * off)
    g.arrow(P, Q, both=True, head=9, lw=0.9)
    M = ((P[0] + Q[0]) / 2 + nx * 0.55, (P[1] + Q[1]) / 2 + ny * 0.55)
    g.text(M, f'{n}a', ha='center')
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: a ladder {lo}{hi} of length {n}a leans against a horizontal rail at {rail}, with end {lo} on horizontal '
                  f'ground and the ladder inclined at an angle α to the ground. The vertical height of {rail} above the ground is {h}a '
                  f'(marked with a double-headed arrow), and the length {n}a is marked along {lo}{hi}.')]


@fig('EDX_9MA0_2020_OCTOBER_32_Q05_U01', 'EDX_9MA0_2020_OCTOBER_32_Q05_U02')
def projectile(sh, k):
    t = sh['question_text']
    m = re.search(r'\[Figure 2:.*?O is (\d+) m vertically above the point N.*?AN = (\d+) m\. '
                  r'The \w+ leaves O at (\d+)° above the horizontal with speed (U|\d+) m s⁻¹', t, re.S)
    h, d, ang, sp = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
    assert f'{h} m' in t and f'AN = {d} m' in t
    W = 6.0
    H = max(h / d * W, 1.7)                      # not to scale vertically when the cliff is low
    g = fl.Geo(-2.9, W + 1.0, -0.7, H + 2.2, scale=44)
    O, N, A = (0.0, H), (0.0, 0.0), (W, 0.0)
    g.seg((-2.2, H), O)                          # top of the cliff
    g.seg(O, N)                                  # cliff face
    g.seg(N, (W + 0.6, 0))                       # ground
    g.seg(O, (2.2, H), dashed=True)
    r = 1.9
    tip = (r * math.cos(math.radians(ang)), H + r * math.sin(math.radians(ang)))
    g.arrow(O, tip, head=11)
    g.angle(O, (1, H), tip, f'{ang}°', r_px=40, label_px=52)
    g.text((tip[0] + 0.05, tip[1] + 0.12), (r'$U$' if sp == 'U' else sp) + r' m s$^{-1}$', ha='left', va='bottom', raw=True)
    g.text((-0.2, H + 0.05), 'O', ha='right', va='bottom') if False else g.label(O, 'O', direction=(-0.7, -0.7), px=12)
    g.label(N, 'N', direction=(-0.7, -0.7), px=12)
    g.label(A, 'A', direction=(0.3, 1), px=12)
    xa = -0.95
    g.arrow((xa, 0), (xa, H), both=True, head=9, lw=0.9)
    g.text((xa - 0.15, H / 2), f'{h} m', ha='right')
    ya = -0.45
    g.arrow((W / 2 - 0.6, ya), (0.0, ya), head=9, lw=0.9)
    g.arrow((W / 2 + 0.6, ya), (W, ya), head=9, lw=0.9)
    g.text((W / 2, ya), f'{d} m')
    spd = 'U m s⁻¹' if sp == 'U' else f'{sp} m s⁻¹'
    return [F(g.save(), caption='Figure 2',
              alt=f'Figure 2: a vertical cliff with O at the top and N at the foot on horizontal ground, O being {h} m above N. '
                  f'A is on the ground with AN = {d} m. A dashed horizontal line through O and an arrow from O at {ang}° above it, '
                  f'labelled {spd}, show the direction of projection. The path of the particle is not drawn.')]

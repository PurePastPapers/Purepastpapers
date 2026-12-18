"""9MA0 Sample Paper 3 (mechanics): Q09 ladder against a wall (Figure 1) and Q10 projectile from a height (Figure 2)."""

import math
import re

import figlib as fl
from figures import F, fig


@fig('EDX_9MA0_SAMPLE_03_Q09_U01', 'EDX_9MA0_SAMPLE_03_Q09_U02', 'EDX_9MA0_SAMPLE_03_Q09_U03')
def ladder(sh, k):
    t = sh['question_text']
    m = re.search(r'tan α = (\d+)/(\d+)', t)
    num, den = int(m.group(1)), int(m.group(2))
    assert 'length 2a' in t
    al = math.atan2(num, den)
    L = 4.6
    bx, by = L * math.cos(al), L * math.sin(al)
    g = fl.Geo(-0.7, bx + 0.9, -0.5, by + 0.6, scale=62)
    g.seg((-0.3, 0), (bx + 0.7, 0), lw=fl.LW_THIN)
    g.seg((bx, 0), (bx, by), lw=fl.LW_THIN)
    g.seg((0, 0), (bx, by), lw=2.6)
    g.arc((0, 0), 0.75, 0, math.degrees(al), lw=fl.LW_THIN)
    a_mid = al / 2
    g.text((1.07 * math.cos(a_mid), 1.07 * math.sin(a_mid)), r'α')
    g.text((-0.27, 0.17), 'A')
    g.text((bx + 0.17, by + 0.14), 'B')
    # length label beside the ladder, on the upper-left side
    mx, my = bx / 2, by / 2
    nx, ny = -math.sin(al), math.cos(al)
    g.text((mx + 0.3 * nx, my + 0.3 * ny), '2a')
    return [F(g.save(), caption='Figure 1',
              alt=f'Figure 1: a ladder AB of length 2a leans with its upper end B against a vertical wall, its lower end A on '
                  f'horizontal ground, making an angle α with the ground at A (tan α = {num}/{den}).')]


@fig('EDX_9MA0_SAMPLE_03_Q10_U01')
def projectile(sh, k):
    t = sh['question_text']
    ta = re.search(r'tan α = (\d+)/(\d+)', t)
    tn = int(ta.group(1)) / int(ta.group(2))
    h = float(re.search(r'The point O is (\d+(?:\.\d+)?) m above', t).group(1))
    d = float(re.search(r'horizontal distance of (\d+(?:\.\d+)?) m', t).group(1))
    lvl = re.search(r'm above (sea level|water level|the lawn|[a-z ]+?)[.\n]', t).group(1)
    level = {'the lawn': 'Ground level'}.get(lvl, lvl.capitalize())
    cos2 = 1 / (1 + tn * tn)
    U2 = 5 * d * d / (cos2 * (h + d * tn))
    # trajectory y = h + x tan α − 5x²/(U² cos² α); it must land at x = d
    y = lambda x: h + x * tn - 5 * x * x / (U2 * cos2)
    assert abs(y(d)) < 1e-6
    sx = 0.12 * d
    g = fl.Geo(-0.45 * d * 0.45, d * 1.38, -0.2 * h - 0.13 * d, h + 0.5 * d * 0.5 + 0.2 * h, scale=300 / d)
    # cliff, ground
    g.seg((-0.12 * d, 0), (d * 1.3, 0), lw=fl.LW_THIN)
    g.seg((0, 0), (0, h), lw=fl.LW_THIN)
    g.seg((-0.1 * d, h), (0, h), lw=fl.LW_THIN)
    xs = [d * i / 200 for i in range(201)]
    g.path([(x, y(x)) for x in xs])
    # launch direction arrow and angle
    ang = math.atan(tn)
    ln = 0.14 * d
    g.arrow((0, h), (ln * math.cos(ang), h + ln * math.sin(ang)), head=8)
    g.seg((0, h), (0.28 * d, h), dashed=True, lw=fl.LW_THIN)
    g.arc((0, h), 0.1 * d, 0, math.degrees(ang), lw=fl.LW_THIN)
    g.text((0.21 * d, h + 0.035 * d), 'α')
    g.text((0.02 * d, h - 0.06 * d), 'O', ha='left')
    g.text((ln * math.cos(ang) - 0.005 * d, h + ln * math.sin(ang) + 0.05 * d), r'$U$ m s$^{-1}$', ha='right', raw=True)
    g.text((d + 0.03 * d, 0.07 * d), 'S', ha='left')
    g.text((d * 1.31, 0), level, ha='left')
    # dimensions
    xd = -0.07 * d
    g.arrow((xd, 0), (xd, h), both=True, head=7, lw=fl.LW_THIN)
    g.text((xd - 0.015 * d, h / 2), f'{h:g} m', ha='right')
    yd = -0.08 * d
    gap = 0.07 * d
    g.arrow((d / 2 - gap, yd), (0, yd), head=7, lw=fl.LW_THIN)
    g.arrow((d / 2 + gap, yd), (d, yd), head=7, lw=fl.LW_THIN)
    g.text((d / 2, yd), f'{d:g} m')
    return [F(g.save(), caption='Figure 2',
              alt=f'Figure 2: a particle is thrown from a point O, {h:g} m above {level.lower()}, with speed U m s⁻¹ at an angle α '
                  f'above the horizontal; its path is a curve landing at S on {level.lower()}, a horizontal distance of {d:g} m '
                  f'from the foot of the vertical below O.')]

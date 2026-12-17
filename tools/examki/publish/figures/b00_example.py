"""Worked example: the speed-time graph shared by the three parts of 9MA0 June 2022 Paper 1 Q8."""

import math
import re

import figlib as fl
from figures import F, fig


@fig('EDX_9MA0_2022_JUNE_01_Q08_U01', 'EDX_9MA0_2022_JUNE_01_Q08_U02', 'EDX_9MA0_2022_JUNE_01_Q08_U03')
def speed_time(sh, k):
    # v = (a − bt) ln(t + 1), 0 ≤ t ≤ T where T = a/b: read a and b from this shadow's own text
    m = re.search(r'v = \(([\d.]+) − ([\d.]+)t\) ln\(t \+ 1\)', sh['question_text'])
    a, b = float(m.group(1)), float(m.group(2))
    T = a / b
    v = lambda t: (a - b * t) * math.log(t + 1)
    vmax = max(v(T * i / 400) for i in range(401))
    p = fl.Plot(-0.06 * T, T * 1.12, -0.12 * vmax, vmax * 1.18, width_px=400, height_px=250)
    p.sketch_axes(x_label='t', y_label='v')
    p.fn(v, 0, T)
    p.text((T, -p.px_y(6)), 'T', va='top')
    return [F(p.save(), alt=f'Sketch of the speed-time graph: v against t, a curve starting at O, rising to a maximum and '
                            f'returning to zero at t = T.')]

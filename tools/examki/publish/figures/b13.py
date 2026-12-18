"""EDX 1MA1 November 2022 Paper 1H: Q09(b) blank grid for the cubic, Q11 enlargement of two trapezia."""

import re

import figlib as fl
from figures import F, fig

PID = 'EDX_1MA1_2022_NOVEMBER_1H_'


@fig(PID + 'Q09_U02')
def cubic_grid(sh, k):
    g = [f for f in sh['figures'] if f['type'] == 'grid'][0]
    (x0, x1), (y0, y1) = g['x_range'], g['y_range']
    m = re.search(r'x from (−?\d+) to (\d+)', sh['question_text'])
    assert (int(m.group(1).replace('−', '-')), int(m.group(2))) == (x0, x1)
    tab = [f for f in sh['figures'] if f['type'] == 'table'][0]
    ys = [int(v) for v in tab['rows'][0][1:]]
    assert max(ys) <= y1 and min(ys) >= y0
    p = fl.Plot(x0, x1, y0, y1, width_px=480, height_px=480)
    p.grid(1, 5, 0.2, 1)
    p.cross_axes(1, 5)
    return [F(p.save(), alt=f'Blank graph paper for the graph: x axis from {x0} to {x1} with a number at every 1, '
                            f'y axis from {y0} to {y1} with a number at every 5, axes crossing at the origin O, no curve drawn.')]


@fig(PID + 'Q11_U01')
def enlargement(sh, k):
    f = sh['figures'][0]
    (x0, x1), (y0, y1) = f['x_range'], f['y_range']
    polys = f['polygons']
    txt = sh['question_text']
    for name in 'PQ':
        nums = re.search(r'Shape %s is a trapezium with vertices ([^.]*)\.' % name, txt).group(1)
        pts = [tuple(map(int, t)) for t in re.findall(r'\((\d+), (\d+)\)', nums)]
        assert pts == [tuple(v) for v in polys[name]], name
    p = fl.Plot(x0, x1, y0, y1, unit_px=26)
    p.grid(2, 2, 2, 2)
    p.cross_axes(2, 2)
    desc = []
    for name in 'PQ':
        pts = polys[name]
        p.poly(pts, fill=fl.SHADE)
        cx = sum(v[0] for v in pts) / len(pts)
        cy = sum(v[1] for v in pts) / len(pts)
        p.text((cx, cy), name)
        desc.append(f'shape {name} with vertices ' + ', '.join(f'({a}, {b})' for a, b in pts))
    return [F(p.save(), alt=f'Coordinate grid with x and y axes from {x0} to {x1}, squares of 2 units, showing two shaded '
                            f'trapezia: ' + '; '.join(desc) + '.')]

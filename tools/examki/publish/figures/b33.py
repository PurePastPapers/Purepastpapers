"""Edexcel 9MA0 November 2021 Paper 31 Q2 (scatter diagram, parts a-b) and June 2024 Paper 31 Q2 (scatter diagram, parts c-d)."""

import math
import re

import figlib as fl
from figures import F, fig

P21 = 'EDX_9MA0_2021_NOVEMBER_31_'
P24 = 'EDX_9MA0_2024_JUNE_31_'


def _fmt(v):
    return f'{v:g}'


@fig(P21 + 'Q02_U01', P21 + 'Q02_U02')
def scatter21(sh, k):
    pts = [tuple(p) for p in sh['figures'][0]['points']]
    t = sh['question_text']
    m = re.search(r'x on the horizontal axis from 0 to (\d+), y on the vertical axis from 0 to (\d+)', t)
    xm, ym = int(m.group(1)), int(m.group(2))
    n = int(re.search(r'random sample of (\d+)', t).group(1))
    assert len(pts) == n, (len(pts), n)
    assert all(0 <= x <= xm and 0 <= y <= ym for x, y in pts)
    sx = 1 if xm <= 10 else 2
    sy = 1 if ym <= 11 else 2
    p = fl.Plot(0, xm, 0, ym, width_px=440, height_px=int(440 * 0.8))
    p.grid(sx, sy, sx, sy)
    p.box_axes('x', 'y', x_ticks=range(0, xm + 1, sx), y_ticks=range(0, ym + 1, sy))
    p.points(pts)
    lst = ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in pts)
    alt = (f'Scatter diagram on graph paper of y against x, x axis numbered 0 to {xm // sx * sx} in steps of {sx}, y axis numbered 0 to {ym // sy * sy} '
           f'in steps of {sy}. The {n} points plotted are: {lst}.')
    return [F(p.save(), alt=alt)]


@fig(P24 + 'Q02_U03', P24 + 'Q02_U04')
def scatter24(sh, k):
    t = sh['question_text']
    m = re.search(r'Scatter diagram of (\w) against (\w), showing these points \(\w, \w\): (.*?)\]', t)
    yv, xv = m.group(1), m.group(2)
    pts = [(float(a), float(b)) for a, b in re.findall(r'\(([\d.]+), ([\d.]+)\)', m.group(3))]
    n = int(re.search(r'for (\d+) values of', t).group(1))
    assert len(pts) == n, (len(pts), n)
    xmax = max(x for x, _ in pts)
    ymax = max(y for _, y in pts)
    xt = int(math.ceil(xmax + 0.5))
    ystep = fl.nice_step(ymax, 6)
    yt = int(math.ceil((ymax + 0.01) / ystep) * ystep)
    p = fl.Plot(-0.3, xt + 0.6, -ystep * 0.12, yt + ystep * 0.35, width_px=440, height_px=340)
    p.grid(1, ystep, 1, ystep / 2 if ystep % 2 == 0 or ystep == 5 else ystep, x0=0, y0=0, x1=xt, y1=yt)
    p.cross_axes(1, ystep, x_label=xv, y_label=yv)
    p.points(pts)
    lst = ', '.join(f'({_fmt(a)}, {_fmt(b)})' for a, b in pts)
    alt = (f'Scatter diagram on graph paper of {yv} against {xv}, {xv} axis from 0 to {xt} in steps of 1, {yv} axis from 0 '
           f'to {yt} in steps of {_fmt(ystep)}. The {n} points plotted are: {lst}.')
    return [F(p.save(), alt=alt, caption='Figure 1')] if 'Figure 1' in t else [F(p.save(), alt=alt)]

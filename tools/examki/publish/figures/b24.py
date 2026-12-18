"""Edexcel 1MA1 November 2023 Paper 2H: Q07 cylinder, Q10 tree, Q11 sketch graphs, Q15 histograms (Q12 has no figure)."""

import math
import re

import numpy as np

import figlib as fl
from figures import F, fig, text_fix

P = 'EDX_1MA1_2023_NOVEMBER_2H_'


def _n(s):
    return float(str(s).replace('−', '-'))


@fig(P + 'Q07_U01')
def cylinder(sh, k):
    m = re.search(r'radius ([\d.]+) cm and height ([\d.]+) cm', sh['question_text'])
    r, h = float(m.group(1)), float(m.group(2))
    fg = sh['figures'][0]
    assert (r, h) == (fg['radius_cm'], fg['height_cm'])
    s = 4.0 / (2 * r)           # drawing width about 4 units
    R, H = r * s, h * s
    g = fl.Geo(-R - 0.3, R + 2.6, -R * 0.32 - 0.3, H + R * 0.32 + 0.3, scale=60)
    fl.draw_cylinder(g, R, H)
    g.dot((0, H), size=2.5)
    g.arrow((0, H), (R, H), head=8)
    g.text((R / 2 + 0.05, H - 0.28), f'{fl._fmt(r)} cm', size=fl.FS - 1)
    g.text((R + 0.15, H / 2), f'{fl._fmt(h)} cm', ha='left')
    return [F(g.save(), alt=f'A cylinder standing on a circular base, with the radius of the top face marked as {fl._fmt(r)} cm '
                            f'and the height marked as {fl._fmt(h)} cm.', na=False)]


@fig(P + 'Q10_U01')
def tree(sh, k):
    f = sh['figures'][0]
    first = f['first']['pass']
    assert first is not None and f['first']['fail'] is None
    assert str(first) in sh['question_text']
    img = fl.tree([('pass', str(first), [('pass', '', None), ('fail', '', None)]),
                   ('fail', '', [('pass', '', None), ('fail', '', None)])])
    return [F(img, alt=f'Probability tree diagram for two tests. First test: pass with probability {first}, fail with a blank '
                       f'probability to fill in. After each first-test outcome, second test branches pass and fail, '
                       f'all four probabilities left blank.')]


@fig(P + 'Q11_U01')
def sketches(sh, k):
    gs = sh['figures'][0]['graphs']
    fns = {'x²': lambda x: x * x / 4, 'x': lambda x: x, '√x': lambda x: 2 * math.sqrt(x), '1/x': lambda x: 2 / x}
    for name, d in gs.items():
        fn = fns[d['relation']]
        for x, y in d['points']:
            assert abs(fn(x) - y) < 0.02, (name, x, y)
    W, Hh = 4.6, 3.6
    g = fl.Geo(-1.6, 2 * W + 0.2, -2 * Hh - 0.2, 0.3, scale=44)
    desc = []
    for i, name in enumerate('ABCD'):
        ox = -0.0 + (i % 2) * W
        oy = -(i // 2) * Hh - 3.0
        ox += 0.9 if False else 0
        g.arrow((ox, oy), (ox + 3.3, oy), head=9)
        g.arrow((ox, oy), (ox, oy + 2.8), head=9)
        g.text((ox - 0.25, oy - 0.25), 'O', size=fl.FS - 1)
        g.text((ox + 3.3, oy - 0.3), 'x')
        g.text((ox - 0.3, oy + 2.8), 'y')
        g.text((ox - 0.5, oy + 1.4), f'Graph {name}', ha='right')
        rel = gs[name]['relation']
        fn = fns[rel]
        if rel == '1/x':
            xs = np.linspace(0.5, 4, 80)
        else:
            xs = np.linspace(0, 4, 80)
        pts = [(ox + x * 0.72, oy + fn(x) * 0.68) for x in xs]
        if rel == '1/x':
            pts = [(ox + x * 0.72, oy + fn(x) * 0.6) for x in xs]
        g.path(pts)
    desc = '; '.join(f'Graph {n}: ' + {'x²': 'a curve from O getting steeper', 'x': 'a straight line from O',
                                        '√x': 'a curve from O rising steeply then levelling', '1/x': 'a falling curve starting high near the y-axis'}[gs[n]['relation']]
                     for n in 'ABCD')
    return [F(g.save(), alt='Four sketch graphs of y against x, each with axes meeting at O and labelled x and y. ' + desc + '.')]


def _hist(sh, nbars):
    f = sh['figures'][0]
    b, h = f['bounds'], f['heights']
    assert len(b) == len(h) + 1
    return b, h


def _draw_hist(b, h, xlabel, shown, extra=(), xend=None):
    x0, x1 = b[0], max(b[-1], xend or 0)
    ymax = max(list(h) + list(extra))
    top = math.ceil(ymax * 1.15 / 0.5) * 0.5
    ymajor = 0.5 if top <= 4 else 1
    span = x1 - x0
    xmaj = 5 if span <= 30 else 10
    xmax = math.ceil((x1 + 4) / xmaj) * xmaj
    xmin = math.floor(x0 / xmaj) * xmaj - (xmaj if x0 % xmaj == 0 and x0 > 0 else 0)
    xmin = 0
    p = fl.Plot(xmin, xmax, 0, top, width_px=460, height_px=340)
    p.grid(xmaj, ymajor, xmaj / 5, ymajor / 5)
    for i in range(shown):
        p.poly([(b[i], 0), (b[i], h[i]), (b[i + 1], h[i]), (b[i + 1], 0)], fill='white')
    yt = [round(v * ymajor, 1) for v in range(int(round(top / ymajor)) + 1)]
    p.box_axes(xlabel, 'Frequency density', x_ticks=range(xmin, xmax + 1, xmaj), y_ticks=yt)
    return p, xmaj, ymajor, top, xmax


@fig(P + 'Q15_U01', P + 'Q15_U02')
def hist_partial(sh, k):
    b, h = _hist(sh, 3)
    q = sh.get('question_text_before_fixes', sh['question_text'])
    m = re.search(r'Three bars are drawn: (.*?)\. The bars', q)
    assert m and len(re.findall(r'with height', m.group(1))) == 3
    hts = [float(v) for v in re.findall(r'height ([\d.]+)', m.group(1))]
    assert hts == h[:3] and b[:4] == [float(v) for v in re.findall(r'(\d+) to (?:\d+) with', m.group(1))] + [b[3]]
    xlabel = 'Time (seconds)' if 'time' in q.split('\n')[0] else re.search(r'on the horizontal axis', q) and \
        ('Length (minutes)' if 'length' in q else 'Mass (grams)')
    first = q.split('\n')[0]
    xlabel = 'Time (seconds)' if 'times' in first else 'Length (minutes)' if 'lengths' in first else 'Mass (grams)'
    rows = re.findall(r'(\d+) < \w ≤ (\d+) \| (\d+)', q)
    extra = [int(f) / (int(hi) - int(lo)) for lo, hi, f in rows]
    assert len(rows) == 4
    p, *_ = _draw_hist(b, h, xlabel, 3, extra, xend=max(int(r[1]) for r in rows))
    bars = ', '.join(f'{b[i]} to {b[i+1]} with height {fl._fmt(h[i])}' for i in range(3))
    return [F(p.save(), alt=f'An incomplete histogram of frequency density against {xlabel} on graph paper. Bars drawn: {bars}. '
                            f'The remaining bars are not drawn.')]


@fig(P + 'Q15_U03')
def hist_full(sh, k):
    b, h = _hist(sh, 5)
    q = sh.get('question_text_before_fixes', sh['question_text'])
    m = re.search(r'Its five bars are: (.*?)\.\n', q + '\n')
    assert [float(v) for v in re.findall(r'height|with height ([\d.]+)', m.group(1)) if v] == h or \
        [float(v) for v in re.findall(r'with height ([\d.]+)', m.group(1))] == h
    first = q.split('\n')[0]
    xlabel = 'Time (seconds)' if 'times' in first else 'Length (minutes)' if 'lengths' in first else 'Mass (grams)'
    p, *_ = _draw_hist(b, h, xlabel, 5)
    bars = ', '.join(f'{b[i]} to {b[i+1]} with height {fl._fmt(h[i])}' for i in range(5))
    return [F(p.save(), alt=f'A histogram of frequency density against {xlabel} on graph paper. Bars: {bars}.')]


text_fix(P + 'Q11_U01', (r'Graph [A-D]: [^\n]*\n?', ''))
text_fix([P + 'Q15_U01', P + 'Q15_U02', P + 'Q15_U03'], (r'The histogram has frequency density[^\n]*\n?', ''))

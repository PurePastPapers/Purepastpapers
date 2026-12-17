"""Exam-style figure drawing for the ExamKI shadow questions (matplotlib, Times-like STIX font).

Everything is drawn at 2x for screens: DPI 192, so 1 CSS pixel = 2 image pixels and a 13.5 pt
label is about 18 CSS px, the size of the question text. Figures are cropped to their ink
(bbox_inches='tight') and saved as greyscale WebP.

Two canvases:
  Geo(...)    equal-aspect drawing in data units (geometry, solids, sketches, Venn, trees)
  Plot(...)   graph paper / chart axes with independent x and y scales

Labels go through `tex()`, which italicises variables the way Pearson prints them
("x + 2" -> $x$ + 2, "8 cm" stays upright, "52°" stays upright).
"""

from __future__ import annotations

import io
import math
import re

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge  # noqa: E402,F401
from PIL import Image  # noqa: E402

DPI = 192
PX = 1 / 96          # one CSS pixel in inches
FS = 13.5            # label size (pt) ~ 18 CSS px
FS_SMALL = 11.5      # tick labels
LW = 1.25            # main line width (pt)
LW_THIN = 0.9
INK = '#111111'
GRID_MINOR = '#cfcfcf'
GRID_MAJOR = '#8f8f8f'
SHADE = '#d9d9d9'

plt.rcParams.update({
    'font.family': 'STIXGeneral',
    'mathtext.fontset': 'stix',
    'font.size': FS,
    'axes.linewidth': LW_THIN,
    'axes.edgecolor': INK,
    'text.color': INK,
    'axes.labelcolor': INK,
    'xtick.color': INK,
    'ytick.color': INK,
    'xtick.labelsize': FS_SMALL,
    'ytick.labelsize': FS_SMALL,
    'lines.linewidth': LW,
    'lines.color': INK,
    'savefig.dpi': DPI,
    'hatch.linewidth': 0.6,
})

UNITS = {'mm', 'cm', 'm', 'km', 'g', 'kg', 'mg', 's', 'h', 'N', 'J', 'W', 'l', 'ml', 'litres', 'litre', 'min',
         'mins', 'p', 'kN', 'ms', 'm/s', 'km/h', 'mph', 'cm²', 'cm³', 'm²', 'm³', 'mm²', 'km²'}
ENGLISH_2 = {'of', 'in', 'to', 'on', 'at', 'by', 'is', 'or', 'an', 'as', 'be', 'if', 'it', 'no', 'up', 'per'}
FUNCS = {'sin', 'cos', 'tan', 'ln', 'log', 'exp', 'cosec', 'sec', 'cot', 'arcsin', 'arccos', 'arctan', 'lim'}
GREEK_TEX = {'α': r'\alpha', 'β': r'\beta', 'γ': r'\gamma', 'δ': r'\delta', 'θ': r'\theta', 'λ': r'\lambda',
             'μ': r'\mu', 'σ': r'\sigma', 'φ': r'\phi', 'ω': r'\omega', 'ρ': r'\rho', 'π': r'\pi', 'ϕ': r'\phi'}
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿ', '0123456789-n')
SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉ₙ', '0123456789n')


def tex(s) -> str:
    """Label text -> matplotlib text with italic variables (mathtext)."""
    if s is None:
        return ''
    s = str(s).replace('$', r'\$').replace('−', '−')
    out = []
    i = 0
    s = re.sub(r'(?<![\d./])(\d+)/(\d+)(?![\d./])', lambda m: '\x03' + m.group(1) + '|' + m.group(2) + '\x04', s)
    s = re.sub(r'\^\(([^()]*)\)|\^([A-Za-z0-9.−-]+)', lambda m: '\x01' + (m.group(1) or m.group(2)) + '\x02', s)
    pattern = r"\x03[^\x04]*\x04|\x01[^\x02]*\x02|√\(?[0-9A-Za-z.]+\)?|[A-Za-z]+[′']*[⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿ]*[₀₁₂₃₄₅₆₇₈₉ₙ]*|[αβγδθλμσφωρπϕ][⁰¹²³⁴⁵⁶⁷⁸⁹⁻]*|\d+(?:\.\d+)?|."
    found = list(re.finditer(pattern, s, re.S))
    tokens = [m.group(0) for m in found]
    # Units in brackets on axis titles stay upright: "Time (s)", "Speed (m/s)", "Temperature (°C)".
    unit_spans = []
    for m in re.finditer(r'\(([^()]*)\)', s):
        words = re.findall(r'[A-Za-z]+', m.group(1))
        # "(h cm)", "(t s)": a variable then its unit, so the letter stays italic
        if words and all(w in UNITS or w in ('C', 'F') for w in words) and not re.match(r'\s*[A-Za-z]\s+[A-Za-z]', m.group(1)) \
                and not re.sub(r'[A-Za-z\s/°²³⁻¹·.\-−]', '', m.group(1)):
            unit_spans.append((m.start(1), m.end(1)))
    in_units = [any(a <= m.start() < b for a, b in unit_spans) or (m.group(0) == 'C' and m.start() > 0 and s[m.start() - 1] == '°')
                for m in found]
    prev = ''
    skip = False
    for k, tok in enumerate(tokens):
        if skip:
            skip = False
            continue
        if tok.startswith('\x03'):
            a, b = tok[1:-1].split('|')
            out.append(rf'$\dfrac{{{a}}}{{{b}}}$')
            continue
        if tok.startswith('\x01'):
            out.append('$^{' + tok[1:-1].replace('π', r'\pi ') + '}$')
            continue
        if tok == 'e' and k + 1 < len(tokens) and (tokens[k + 1][0] in '\x01⁰¹²³⁴⁵⁶⁷⁸⁹⁻'):
            out.append('e')
            continue
        if tok.startswith('√'):
            inner = tok[1:].strip('()')
            out.append(rf'$\sqrt{{{inner}}}$')
        elif re.fullmatch(r"[A-Za-z]+[′']*[⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿ]*[₀₁₂₃₄₅₆₇₈₉ₙ]*", tok):
            m = re.fullmatch(r"([A-Za-z]+)([′']*)([⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿ]*)([₀₁₂₃₄₅₆₇₈₉ₙ]*)", tok)
            word, primes, sup, sub = m.groups()
            # a unit after a number ("8 cm"), an English word, or a function name stays upright
            before = ''.join(tokens[:k])
            prev_num = bool(re.search(r'[\dπ)²³°]\s*$', before))
            prev_var = bool(re.search(r'(?:^|[^A-Za-z])[A-Za-z]\s+$', before))  # "x cm"
            fn_name = word in ('f', 'g', 'h') and k + 1 < len(tokens) and tokens[k + 1] == '('  # upright f(x), as in typeset.py
            if word in FUNCS or in_units[k] or fn_name or (word in UNITS and (prev_num or (prev_var and len(word) > 1))) \
                    or (len(word) > 1 and not word.isupper() and len(word) > 2) \
                    or word in ('NOT', 'eg', 'oe') or word in ENGLISH_2:
                out.append(word + primes.replace("'", '′') + (rf'$^{{{sup.translate(SUP)}}}$' if sup else '') + (rf'$_{{{sub.translate(SUB)}}}$' if sub else ''))
            else:
                body = word + ("'" * len(primes))
                if sup:
                    body += '^{' + sup.translate(SUP).replace('-', '−') + '}'
                if sub:
                    body += '_{' + sub.translate(SUB) + '}'
                out.append(f'${body}$')
        elif tok[0] in GREEK_TEX:
            sup = tok[1:]
            g = GREEK_TEX[tok[0]]
            if tok[0] == 'π':
                out.append('π' + (rf'$^{{{sup.translate(SUP)}}}$' if sup else ''))
            else:
                out.append(f'${g}' + (f'^{{{sup.translate(SUP)}}}' if sup else '') + '$')
        elif tok in '⁰¹²³⁴⁵⁶⁷⁸⁹':
            out.append(rf'$^{{{tok.translate(SUP)}}}$')
        else:
            out.append(tok)
        prev = tok
    text = ''.join(out)
    return text.replace('$$', '')


def _unit(v):
    v = np.asarray(v, float)
    n = np.hypot(*v)
    return v / n if n else v


def _perp(v):
    return np.array([-v[1], v[0]])


class Geo:
    """Equal-aspect drawing in data units. `scale` is CSS px per data unit."""

    def __init__(self, xmin, xmax, ymin, ymax, scale=40.0):
        self.scale = scale
        self.xlim = (xmin, xmax)
        self.ylim = (ymin, ymax)
        w = (xmax - xmin) * scale * PX
        h = (ymax - ymin) * scale * PX
        self.fig = plt.figure(figsize=(max(w, 0.2), max(h, 0.2)))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        self.centre = np.array([(xmin + xmax) / 2, (ymin + ymax) / 2])

    # px → data
    def d(self, px):
        return px / self.scale

    # ── primitives ──
    def seg(self, A, B, dashed=False, lw=LW, color=INK, **kw):
        ls = (0, (4, 3)) if dashed else '-'
        self.ax.plot([A[0], B[0]], [A[1], B[1]], color=color, lw=lw, ls=ls, solid_capstyle='round', clip_on=False, **kw)

    def poly(self, pts, closed=True, fill=None, hatch=None, lw=LW, dashed=False, color=INK, zorder=2):
        pts = np.asarray(pts, float)
        if fill or hatch:
            self.ax.add_patch(Polygon(pts, closed=True, facecolor=fill or 'none', edgecolor='none', hatch=hatch, lw=0, zorder=zorder - 1))
        if closed:
            pts = np.vstack([pts, pts[:1]])
        ls = (0, (4, 3)) if dashed else '-'
        self.ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, ls=ls, solid_joinstyle='miter', clip_on=False, zorder=zorder)

    def path(self, pts, dashed=False, lw=LW, color=INK, zorder=2):
        self.poly(pts, closed=False, dashed=dashed, lw=lw, color=color, zorder=zorder)

    def circle(self, C, r, fill=None, lw=LW, dashed=False, hatch=None, zorder=2):
        self.ax.add_patch(Circle(C, r, facecolor=fill or 'none', edgecolor=INK, lw=lw, ls=(0, (4, 3)) if dashed else '-',
                                 hatch=hatch, clip_on=False, zorder=zorder))

    def arc(self, C, r, t1, t2, lw=LW, dashed=False):
        """Arc from angle t1 to t2 (degrees, anticlockwise)."""
        self.ax.add_patch(Arc(C, 2 * r, 2 * r, theta1=t1, theta2=t2, edgecolor=INK, lw=lw, ls=(0, (4, 3)) if dashed else '-', clip_on=False))

    def sector(self, C, r, t1, t2, fill=None, hatch=None, lw=LW):
        self.ax.add_patch(Wedge(C, r, t1, t2, facecolor=fill or 'none', edgecolor=INK, lw=lw, hatch=hatch, clip_on=False))

    def ellipse(self, C, w, h, lw=LW, dashed=False, fill=None, t1=0, t2=360):
        if t1 == 0 and t2 == 360:
            self.ax.add_patch(Ellipse(C, w, h, facecolor=fill or 'none', edgecolor=INK, lw=lw, ls=(0, (4, 3)) if dashed else '-', clip_on=False))
        else:
            self.ax.add_patch(Arc(C, w, h, theta1=t1, theta2=t2, edgecolor=INK, lw=lw, ls=(0, (4, 3)) if dashed else '-', clip_on=False))

    def dot(self, P, size=3.2, filled=True):
        self.ax.plot([P[0]], [P[1]], 'o', ms=size, color=INK if filled else 'white', mec=INK, mew=1, clip_on=False, zorder=5)

    def cross(self, P, size_px=5):
        d = self.d(size_px)
        self.seg((P[0] - d, P[1] - d), (P[0] + d, P[1] + d), lw=LW_THIN)
        self.seg((P[0] - d, P[1] + d), (P[0] + d, P[1] - d), lw=LW_THIN)

    def arrow(self, A, B, lw=LW, head=10, both=False, dashed=False):
        style = '<|-|>' if both else '-|>'
        self.ax.add_patch(FancyArrowPatch(A, B, arrowstyle=style, mutation_scale=head, lw=lw, color=INK,
                                          linestyle=(0, (4, 3)) if dashed else '-', shrinkA=0, shrinkB=0, clip_on=False))

    def text(self, P, s, ha='center', va='center', size=FS, rotation=0, raw=False, bold=False):
        self.ax.text(P[0], P[1], s if raw else tex(s), ha=ha, va=va, fontsize=size, rotation=rotation, clip_on=False,
                     fontweight='bold' if bold else 'normal')

    # ── labels ──
    def label(self, P, s, away=None, px=13, direction=None, size=FS, raw=False):
        """Label point P, pushed `px` away from `away` (default: canvas centre) or along `direction`."""
        P = np.asarray(P, float)
        if direction is not None:
            v = _unit(_dir(direction))
        else:
            ref = self.centre if away is None else np.asarray(away, float)
            v = _unit(P - ref)
            if not v.any():
                v = np.array([0, 1.0])
        Q = P + v * self.d(px)
        ha = 'center' if abs(v[0]) < 0.35 else ('left' if v[0] > 0 else 'right')
        va = 'center' if abs(v[1]) < 0.35 else ('bottom' if v[1] > 0 else 'top')
        self.text(Q, s, ha=ha, va=va, size=size, raw=raw)

    def side(self, A, B, s, away=None, px=9, size=FS, raw=False, flip=False):
        """Length label at the midpoint of AB, outside the shape (away from `away`)."""
        A, B = np.asarray(A, float), np.asarray(B, float)
        M = (A + B) / 2
        n = _unit(_perp(B - A))
        ref = self.centre if away is None else np.asarray(away, float)
        if np.dot(n, M - ref) < 0:
            n = -n
        if flip:
            n = -n
        Q = M + n * self.d(px)
        ha = 'center' if abs(n[0]) < 0.3 else ('left' if n[0] > 0 else 'right')
        va = 'center' if abs(n[1]) < 0.3 else ('bottom' if n[1] > 0 else 'top')
        self.text(Q, s, ha=ha, va=va, size=size, raw=raw)

    def angle(self, P, A, B, s=None, r_px=20, label_px=None, size=FS, double=False, raw=False, reflex=False):
        """Arc for angle APB (the smaller one unless reflex) with an optional label on the bisector."""
        P, A, B = (np.asarray(v, float) for v in (P, A, B))
        a1 = math.degrees(math.atan2(*(A - P)[::-1]))
        a2 = math.degrees(math.atan2(*(B - P)[::-1]))
        span = (a2 - a1) % 360
        if (span > 180) != reflex:
            a1, a2 = a2, a1
            span = 360 - span
        r = self.d(r_px)
        self.arc(P, r, a1, a1 + span, lw=LW_THIN)
        if double:
            self.arc(P, r + self.d(3.5), a1, a1 + span, lw=LW_THIN)
        if s:
            mid = math.radians(a1 + span / 2)
            v = np.array([math.cos(mid), math.sin(mid)])
            lp = self.d(label_px if label_px is not None else r_px + 6 + (4 if span < 40 else 0))
            Q = P + v * lp
            ha = 'center' if abs(v[0]) < 0.4 else ('left' if v[0] > 0 else 'right')
            va = 'center' if abs(v[1]) < 0.4 else ('bottom' if v[1] > 0 else 'top')
            self.text(Q, s, ha=ha, va=va, size=size, raw=raw)

    def right_angle(self, P, A, B, px=9):
        P, A, B = (np.asarray(v, float) for v in (P, A, B))
        u, w = _unit(A - P) * self.d(px), _unit(B - P) * self.d(px)
        self.path([P + u, P + u + w, P + w], lw=LW_THIN)

    def ticks(self, A, B, n=1, px=6):
        A, B = np.asarray(A, float), np.asarray(B, float)
        M = (A + B) / 2
        t = _unit(B - A)
        nrm = _perp(t)
        gap = self.d(3)
        for k in range(n):
            c = M + t * gap * (k - (n - 1) / 2)
            self.seg(c - nrm * self.d(px), c + nrm * self.d(px), lw=LW_THIN)

    def parallel(self, A, B, n=1, px=6, at=0.5):
        A, B = np.asarray(A, float), np.asarray(B, float)
        t = _unit(B - A)
        nrm = _perp(t)
        M = A + (B - A) * at
        for k in range(n):
            tip = M + t * self.d(4 * (k - (n - 1) / 2) + 3)
            self.path([tip - t * self.d(px) + nrm * self.d(px * 0.7), tip, tip - t * self.d(px) - nrm * self.d(px * 0.7)], lw=LW_THIN)

    def save(self, path=None):
        return save(self.fig, path)


def _dir(direction):
    if isinstance(direction, str):
        return {'n': (0, 1), 's': (0, -1), 'e': (1, 0), 'w': (-1, 0), 'ne': (1, 1), 'nw': (-1, 1), 'se': (1, -1), 'sw': (-1, -1)}[direction]
    return direction


# ───────────────────────────── 3D (oblique) ─────────────────────────────

class Oblique:
    """Cabinet projection: x right, y up, z (depth) receding at `angle` degrees, scaled by `k`."""

    def __init__(self, angle=35, k=0.55):
        self.c = math.cos(math.radians(angle)) * k
        self.s = math.sin(math.radians(angle)) * k

    def __call__(self, x, y, z):
        return np.array([x + z * self.c, y + z * self.s])


def cuboid_points(l, h, d, proj=None, origin=(0, 0, 0)):
    """Vertices of a cuboid (length l along x, height h along y, depth d along z).
    Names: front face A B C D (bottom-left, bottom-right, top-right, top-left), back face E F G H."""
    proj = proj or Oblique()
    x0, y0, z0 = origin
    P = {
        'A': proj(x0, y0, z0), 'B': proj(x0 + l, y0, z0), 'C': proj(x0 + l, y0 + h, z0), 'D': proj(x0, y0 + h, z0),
        'E': proj(x0, y0, z0 + d), 'F': proj(x0 + l, y0, z0 + d), 'G': proj(x0 + l, y0 + h, z0 + d), 'H': proj(x0, y0 + h, z0 + d),
    }
    return P


def draw_cuboid(g: Geo, l, h, d, proj=None, origin=(0, 0, 0), hidden=True):
    P = cuboid_points(l, h, d, proj, origin)
    g.poly([P['A'], P['B'], P['C'], P['D']])
    g.path([P['B'], P['F'], P['G'], P['C']])
    g.path([P['D'], P['H'], P['G']])
    if hidden:
        g.seg(P['A'], P['E'], dashed=True, lw=LW_THIN)
        g.seg(P['E'], P['F'], dashed=True, lw=LW_THIN)
        g.seg(P['E'], P['H'], dashed=True, lw=LW_THIN)
    return P


def draw_cylinder(g: Geo, r, h, centre=(0, 0), ratio=0.32, hidden=True):
    """Upright cylinder: base ellipse centred at `centre`, radius r, height h."""
    cx, cy = centre
    e = r * ratio
    g.ellipse((cx, cy + h), 2 * r, 2 * e)
    g.ellipse((cx, cy), 2 * r, 2 * e, t1=180, t2=360)
    if hidden:
        g.ellipse((cx, cy), 2 * r, 2 * e, t1=0, t2=180, dashed=True, lw=LW_THIN)
    g.seg((cx - r, cy), (cx - r, cy + h))
    g.seg((cx + r, cy), (cx + r, cy + h))
    return {'top': np.array([cx, cy + h]), 'base': np.array([cx, cy]), 'e': e}


def draw_cone(g: Geo, r, h, centre=(0, 0), ratio=0.32, hidden=True, apex_up=True):
    cx, cy = centre
    e = r * ratio
    apex = np.array([cx, cy + h if apex_up else cy - h])
    if apex_up:
        g.ellipse((cx, cy), 2 * r, 2 * e, t1=180, t2=360)
        if hidden:
            g.ellipse((cx, cy), 2 * r, 2 * e, t1=0, t2=180, dashed=True, lw=LW_THIN)
    else:
        g.ellipse((cx, cy), 2 * r, 2 * e)
    g.seg((cx - r, cy), apex)
    g.seg((cx + r, cy), apex)
    return {'apex': apex, 'base': np.array([cx, cy]), 'e': e}


def draw_sphere(g: Geo, r, centre=(0, 0), ratio=0.3, equator=True):
    g.circle(centre, r)
    if equator:
        g.ellipse(centre, 2 * r, 2 * r * ratio, t1=180, t2=360, lw=LW_THIN)
        g.ellipse(centre, 2 * r, 2 * r * ratio, t1=0, t2=180, lw=LW_THIN, dashed=True)


def draw_hemisphere(g: Geo, r, centre=(0, 0), ratio=0.3, up=False):
    """Hemisphere with its flat face at `centre` (bowl below if up=False)."""
    cx, cy = centre
    if up:
        g.arc((cx, cy), r, 0, 180)
        g.ellipse((cx, cy), 2 * r, 2 * r * ratio, t1=180, t2=360)
        g.ellipse((cx, cy), 2 * r, 2 * r * ratio, t1=0, t2=180, dashed=True, lw=LW_THIN)
    else:
        g.arc((cx, cy), r, 180, 360)
        g.ellipse((cx, cy), 2 * r, 2 * r * ratio)


def draw_prism(g: Geo, section, length, proj=None, hidden=True):
    """Prism with a 2D cross-section (list of (x, y) in the front plane) extruded along depth."""
    proj = proj or Oblique()
    front = [proj(x, y, 0) for x, y in section]
    back = [proj(x, y, length) for x, y in section]
    g.poly(front)
    n = len(section)
    # visible edges: a back edge is hidden when it faces away; use a simple test on the 2D outline
    centre = np.mean(front, axis=0)
    shift = proj(0, 0, length)
    for k in range(n):
        a, b = k, (k + 1) % n
        A, B = np.array(section[a], float), np.array(section[b], float)
        normal = np.array([B[1] - A[1], -(B[0] - A[0])])  # outward for anticlockwise sections
        visible = np.dot(normal, shift) > 1e-9
        g.seg(back[a], back[b], dashed=hidden and not visible, lw=LW if visible else LW_THIN) if (visible or hidden) else None
    for k in range(n):
        prev_e = np.array(section[k]) - np.array(section[k - 1])
        next_e = np.array(section[(k + 1) % n]) - np.array(section[k])
        n1 = np.array([prev_e[1], -prev_e[0]])
        n2 = np.array([next_e[1], -next_e[0]])
        vis = np.dot(n1, shift) > 1e-9 or np.dot(n2, shift) > 1e-9
        if vis:
            g.seg(front[k], back[k])
        elif hidden:
            g.seg(front[k], back[k], dashed=True, lw=LW_THIN)
    return front, back


# ───────────────────────────── graph paper and charts ─────────────────────────────

class Plot:
    """Axes with separate x and y scales (graph paper, charts, sketches)."""

    def __init__(self, xmin, xmax, ymin, ymax, width_px=440, height_px=None, unit_px=None):
        if unit_px:  # equal scale, e.g. coordinate grids
            width_px = (xmax - xmin) * unit_px
            height_px = (ymax - ymin) * unit_px
        height_px = height_px or width_px * 0.72
        self.fig = plt.figure(figsize=(width_px * PX, height_px * PX))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        self.wpx, self.hpx = width_px, height_px
        for spine in self.ax.spines.values():
            spine.set_visible(False)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_facecolor('white')
        self.ax.patch.set_alpha(0)

    def px_x(self, px):
        return px * (self.xmax - self.xmin) / self.wpx

    def px_y(self, px):
        return px * (self.ymax - self.ymin) / self.hpx

    def grid(self, major_x, major_y, minor_x=None, minor_y=None, x0=None, y0=None, x1=None, y1=None):
        """Graph paper: light minor squares and darker major squares."""
        x0 = self.xmin if x0 is None else x0
        x1 = self.xmax if x1 is None else x1
        y0 = self.ymin if y0 is None else y0
        y1 = self.ymax if y1 is None else y1
        minor_x = minor_x or major_x / 5
        minor_y = minor_y or major_y / 5
        ax = self.ax
        self._graph_paper = True
        for x in _steps(x0, x1, minor_x):
            ax.plot([x, x], [y0, y1], color=GRID_MINOR, lw=0.35, zorder=0)
        for y in _steps(y0, y1, minor_y):
            ax.plot([x0, x1], [y, y], color=GRID_MINOR, lw=0.35, zorder=0)
        for x in _steps(x0, x1, major_x):
            ax.plot([x, x], [y0, y1], color=GRID_MAJOR, lw=0.6, zorder=0)
        for y in _steps(y0, y1, major_y):
            ax.plot([x0, x1], [y, y], color=GRID_MAJOR, lw=0.6, zorder=0)

    def cross_axes(self, x_step=1, y_step=1, x_label='x', y_label='y', x_every=1, y_every=1, origin=True, arrows=True,
                   tick_labels=True, fmt=None):
        """Axes through the origin with integer tick labels, 'O' at the origin (Pearson coordinate grids)."""
        ax = self.ax
        x_axis_y = 0 if self.ymin <= 0 <= self.ymax else self.ymin
        y_axis_x = 0 if self.xmin <= 0 <= self.xmax else self.xmin
        kw = dict(arrowstyle='-|>', mutation_scale=11, lw=LW_THIN, color=INK, shrinkA=0, shrinkB=0, clip_on=False)
        ext_x = self.px_x(14) if arrows else 0
        ext_y = self.px_y(14) if arrows else 0
        if arrows:
            ax.add_patch(FancyArrowPatch((self.xmin, x_axis_y), (self.xmax + ext_x, x_axis_y), **kw))
            ax.add_patch(FancyArrowPatch((y_axis_x, self.ymin), (y_axis_x, self.ymax + ext_y), **kw))
        else:
            ax.plot([self.xmin, self.xmax], [x_axis_y, x_axis_y], color=INK, lw=LW_THIN)
            ax.plot([y_axis_x, y_axis_x], [self.ymin, self.ymax], color=INK, lw=LW_THIN)
        if x_label:
            ax.text(self.xmax + ext_x + self.px_x(5), x_axis_y, tex(x_label), ha='left', va='center', fontsize=FS, clip_on=False)
        if y_label:
            ax.text(y_axis_x, self.ymax + ext_y + self.px_y(4), tex(y_label), ha='center', va='bottom', fontsize=FS, clip_on=False)
        fmt = fmt or _fmt
        if tick_labels:
            for k, x in enumerate(_steps(self.xmin, self.xmax, x_step)):
                if abs(x - y_axis_x) < 1e-9 or (round(x / x_step) % x_every):
                    continue
                ax.plot([x, x], [x_axis_y, x_axis_y - self.px_y(3)], color=INK, lw=LW_THIN)
                # the digits sit under the tick and the minus sign hangs to the left, as on printed grids
                shift = -self.px_x(3) if x < 0 else 0
                self._grid_number(x + shift, x_axis_y - self.px_y(5), fmt(x), 'center', 'top', kind=('x', x, x_axis_y, x_step * x_every))
            for y in _steps(self.ymin, self.ymax, y_step):
                if abs(y - x_axis_y) < 1e-9 or (round(y / y_step) % y_every):
                    continue
                ax.plot([y_axis_x, y_axis_x - self.px_x(3)], [y, y], color=INK, lw=LW_THIN)
                self._grid_number(y_axis_x - self.px_x(5), y, fmt(y), 'right', 'center', kind=('y', y_axis_x, y, y_step * y_every))
        if origin and x_axis_y == 0 and y_axis_x == 0:
            self._grid_number(-self.px_x(4), -self.px_y(4), 'O', 'right', 'top', italic=True, kind=('o', 0, 0, 0))

    def _grid_number(self, x, y, s, ha, va, italic=False, kind=None):
        """A number printed on a grid: a white patch the size of its glyphs keeps grid lines out of it.
        kind = ('x', tick x, axis y, step), ('y', axis x, tick y, step) or ('o', 0, 0, 0) lets save() move the number
        beside its tick when a curve runs through it (see _clear_numbers)."""
        em = FS_SMALL * 96 / 72  # CSS px
        widths = {'−': 0.62, '-': 0.62, '.': 0.27, ',': 0.27, ' ': 0.27}
        w = sum(widths.get(c, 0.5) for c in s) * em
        ink = 0.68 * em  # digit / capital height
        # baseline from the requested anchor, so the ink (not the font's line box) sits where asked
        if va == 'top':
            base = y - self.px_y(ink)
        else:
            base = y - self.px_y(ink / 2)
        left = {'center': x - self.px_x(w / 2), 'right': x - self.px_x(w), 'left': x}[ha]
        pad = 1.5
        rect = Rectangle((left - self.px_x(pad), base - self.px_y(pad)), self.px_x(w + 2 * pad), self.px_y(ink + 2 * pad),
                         facecolor='white', edgecolor='none', zorder=0.5, clip_on=False)  # over grid lines only
        self.ax.add_patch(rect)
        if italic:
            w *= 1.35  # an italic capital is wider than a digit
        text = self.ax.text(x, base, f'${s}$' if italic else s, ha=ha, va='baseline', fontsize=FS_SMALL + (0.5 if italic else 0),
                            clip_on=False, zorder=5)
        if not hasattr(self, '_numbers'):
            self._numbers = []
        self._numbers.append({'rect': rect, 'text': text, 'left': left, 'base': base, 'w': w, 'ink': ink, 'pad': pad, 'kind': kind})

    def _clear_numbers(self):
        """Move axis numbers that a curve runs through.

        A sketch's curve often crosses the axis at a labelled tick (a root at x = 2, cos x at 90°), and
        a number printed centred under the tick is then struck through. As on printed papers, such a
        number goes beside its tick, on the side the curve leaves clear: x numbers to the left or
        right, y numbers above or below, O into another corner. On graph paper a number labels its
        grid line, so it moves only where the lines are far apart (at least three number-widths), as
        on a trig graph in 90° steps. A number stays where it is if every other place is blocked too."""
        nums = getattr(self, '_numbers', [])
        if not any(n['kind'] for n in nums):
            return
        T = self.ax.transData
        k = self.fig.dpi / 96  # display px per CSS px
        samples = []
        for ln in self.ax.lines:
            if ln.get_zorder() < 3 or ln.get_linestyle() in ('None', 'none', '', ' '):
                continue
            xy = np.column_stack([np.asarray(ln.get_xdata(), float), np.asarray(ln.get_ydata(), float)])
            if len(xy) < 2:
                continue
            d = T.transform(xy)
            for a, b in zip(d[:-1], d[1:]):
                if np.isfinite(a).all() and np.isfinite(b).all():
                    n = int(np.hypot(*(b - a)) / k) + 1
                    samples.append(a + (b - a) * np.linspace(0, 1, n + 1)[:, None])
        if not samples:
            return
        ink_pts = np.vstack(samples)
        renderer = self.fig.canvas.get_renderer()
        mine = {id(n['text']) for n in nums}
        others = [t.get_window_extent(renderer) for t in self.ax.texts if id(t) not in mine and t.get_visible() and t.get_text()]
        others = [(b.x0, b.y0, b.x1, b.y1) for b in others]

        def box(n, L, B):
            return (L, B, L + n['w'] * k, B + n['ink'] * k)

        def placed(n):
            L, B = T.transform((n['left'], n['base']))
            return box(n, L, B)

        boxes = {id(n['text']): placed(n) for n in nums}

        def blocked(n, bx):
            m = 1.6 * k
            x0, y0, x1, y1 = bx[0] - m, bx[1] - m, bx[2] + m, bx[3] + m
            if np.any((ink_pts[:, 0] > x0) & (ink_pts[:, 0] < x1) & (ink_pts[:, 1] > y0) & (ink_pts[:, 1] < y1)):
                return True
            for o in others + [b for key, b in boxes.items() if key != id(n['text'])]:
                if o[0] < x1 and o[2] > x0 and o[1] < y1 and o[3] > y0:
                    return True
            return False

        paper = getattr(self, '_graph_paper', False)
        for n in nums:
            if not n['kind']:
                continue
            current = boxes[id(n['text'])]
            if not blocked(n, current):
                continue
            kind, a, b, step = n['kind']
            W, H = n['w'] * k, n['ink'] * k
            if paper and kind != 'o':
                gap = abs((T.transform((step, 0)) - T.transform((0, 0)))[0]) if kind == 'x' \
                    else abs((T.transform((0, step)) - T.transform((0, 0)))[1])
                if gap < 3 * (W if kind == 'x' else H):
                    continue
            tx, ty = T.transform((a, b))
            if kind == 'x':      # beside the tick, on the same line
                B = current[1]
                options = [(tx + 3 * k, B), (tx - 3 * k - W, B)]
            elif kind == 'y':    # above or below the tick, against the axis; else across the axis
                R = tx - 5 * k
                options = [(R - W, ty + 2 * k), (R - W, ty - 2 * k - H), (tx + 5 * k, ty - H / 2)]
            else:                # O: the other corners of the origin
                options = [(tx + 4 * k, ty + 4 * k), (tx + 4 * k, ty - 4 * k - H), (tx - 4 * k - W, ty + 4 * k)]
            for L, B in options:
                bx = box(n, L, B)
                if not blocked(n, bx):
                    dl, db = T.inverted().transform((L, B))
                    n['text'].set_position((dl, db))
                    n['text'].set_ha('left')
                    n['rect'].set_xy((dl - self.px_x(n['pad']), db - self.px_y(n['pad'])))
                    n['left'], n['base'] = dl, db
                    boxes[id(n['text'])] = bx
                    break

    def box_axes(self, x_label='', y_label='', x_ticks=None, y_ticks=None, fmt=None, y_label_vertical=True):
        """Statistics axes along the left and bottom edges, with titles."""
        ax = self.ax
        fmt = fmt or _fmt
        ax.plot([self.xmin, self.xmax], [self.ymin, self.ymin], color=INK, lw=LW_THIN, clip_on=False)
        ax.plot([self.xmin, self.xmin], [self.ymin, self.ymax], color=INK, lw=LW_THIN, clip_on=False)
        for x in x_ticks if x_ticks is not None else []:
            ax.plot([x, x], [self.ymin, self.ymin - self.px_y(4)], color=INK, lw=LW_THIN, clip_on=False)
            ax.text(x, self.ymin - self.px_y(6), fmt(x), ha='center', va='top', fontsize=FS_SMALL, clip_on=False)
        for y in y_ticks if y_ticks is not None else []:
            ax.plot([self.xmin, self.xmin - self.px_x(4)], [y, y], color=INK, lw=LW_THIN, clip_on=False)
            ax.text(self.xmin - self.px_x(6), y, fmt(y), ha='right', va='center', fontsize=FS_SMALL, clip_on=False)
        if x_label:
            ax.text((self.xmin + self.xmax) / 2, self.ymin - self.px_y(26), tex(x_label), ha='center', va='top', fontsize=FS, clip_on=False)
        if y_label:
            longest = max([len(fmt(y)) for y in (y_ticks if y_ticks is not None else [])] or [1])
            if y_label_vertical:
                ax.text(self.xmin - self.px_x(14 + 7 * longest), (self.ymin + self.ymax) / 2, tex(y_label), ha='right', va='center',
                        rotation=90, fontsize=FS, clip_on=False)
            else:
                ax.text(self.xmin, self.ymax + self.px_y(8), tex(y_label), ha='center', va='bottom', fontsize=FS, clip_on=False)
        if self.xmin == 0 and self.ymin == 0 and x_ticks is not None and 0 in list(x_ticks):
            pass

    def sketch_axes(self, x_label='x', y_label='y', origin=True, o_pos='sw'):
        """Bare arrowed axes for sketches (no ticks)."""
        ax = self.ax
        kw = dict(arrowstyle='-|>', mutation_scale=12, lw=LW_THIN, color=INK, shrinkA=0, shrinkB=0, clip_on=False)
        y0 = 0 if self.ymin <= 0 <= self.ymax else self.ymin
        x0 = 0 if self.xmin <= 0 <= self.xmax else self.xmin
        ax.add_patch(FancyArrowPatch((self.xmin, y0), (self.xmax, y0), **kw))
        ax.add_patch(FancyArrowPatch((x0, self.ymin), (x0, self.ymax), **kw))
        if x_label:
            ax.text(self.xmax + self.px_x(6), y0, tex(x_label), ha='left', va='center', fontsize=FS, clip_on=False)
        if y_label:
            ax.text(x0 + self.px_x(9), self.ymax, tex(y_label), ha='left', va='top', fontsize=FS, clip_on=False)
        if origin:
            dx = -self.px_x(5) if 'w' in o_pos else self.px_x(5)
            dy = -self.px_y(5) if 's' in o_pos else self.px_y(5)
            ax.text(x0 + dx, y0 + dy, '$O$', ha='right' if 'w' in o_pos else 'left', va='top' if 's' in o_pos else 'bottom', fontsize=FS)

    def curve(self, xs, ys, lw=LW, dashed=False, color=INK, clip=True):
        self.ax.plot(xs, ys, color=color, lw=lw, ls=(0, (4, 3)) if dashed else '-', clip_on=clip, solid_capstyle='round', zorder=3)

    def fn(self, f, x0=None, x1=None, n=600, lw=LW, dashed=False, clip=True):
        x0 = self.xmin if x0 is None else x0
        x1 = self.xmax if x1 is None else x1
        xs = np.linspace(x0, x1, n)
        with np.errstate(all='ignore'):
            ys = np.array([_safe(f, x) for x in xs], float)
        # break the line at asymptotes and outside the frame
        span = self.ymax - self.ymin
        ys[(ys > self.ymax + span) | (ys < self.ymin - span)] = np.nan
        jumps = np.where(np.abs(np.diff(ys)) > span * 0.8)[0]
        for j in jumps:
            ys[j + 1] = np.nan
        self.curve(xs, ys, lw=lw, dashed=dashed, clip=clip)

    def smooth(self, points, lw=LW, dashed=False, samples=24):
        xs, ys = catmull_rom(points, samples)
        self.curve(xs, ys, lw=lw, dashed=dashed)

    def line(self, P, Q, lw=LW, dashed=False, clip=True, color=INK):
        self.ax.plot([P[0], Q[0]], [P[1], Q[1]], color=color, lw=lw, ls=(0, (4, 3)) if dashed else '-', clip_on=clip, zorder=3)

    def points(self, pts, marker='x', size=6.5):
        pts = np.asarray(pts, float)
        if marker == 'x':
            self.ax.plot(pts[:, 0], pts[:, 1], 'x', ms=size, mew=1.2, color=INK, zorder=4, clip_on=False)
        else:
            self.ax.plot(pts[:, 0], pts[:, 1], 'o', ms=size * 0.55, color=INK, zorder=4, clip_on=False)

    def dot(self, P, size=3.4, filled=True):
        self.ax.plot([P[0]], [P[1]], 'o', ms=size, color=INK if filled else 'white', mec=INK, mew=1, zorder=5, clip_on=False)

    def text(self, P, s, ha='center', va='center', size=FS, raw=False, rotation=0):
        self.ax.text(P[0], P[1], s if raw else tex(s), ha=ha, va=va, fontsize=size, clip_on=False, rotation=rotation)

    def label(self, P, s, dx_px=6, dy_px=6, ha='left', va='bottom', size=FS, raw=False):
        self.text((P[0] + self.px_x(dx_px), P[1] + self.px_y(dy_px)), s, ha=ha, va=va, size=size, raw=raw)

    def shade(self, pts, fill=SHADE, hatch=None):
        self.ax.add_patch(Polygon(np.asarray(pts, float), closed=True, facecolor=fill or 'none', hatch=hatch, edgecolor='none', zorder=1))

    def poly(self, pts, closed=True, lw=LW, fill=None):
        pts = np.asarray(pts, float)
        if fill:
            self.ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor='none', zorder=2))
        if closed:
            pts = np.vstack([pts, pts[:1]])
        self.ax.plot(pts[:, 0], pts[:, 1], color=INK, lw=lw, zorder=3, solid_joinstyle='miter')

    def save(self, path=None):
        self._clear_numbers()
        return save(self.fig, path)


def _safe(f, x):
    try:
        v = f(x)
        return float(v) if v is not None and np.isfinite(v) else np.nan
    except (ValueError, ZeroDivisionError, OverflowError, TypeError):
        return np.nan


def _steps(a, b, step):
    if step <= 0:
        return []
    start = math.ceil(a / step - 1e-9) * step
    out = []
    x = start
    while x <= b + 1e-9:
        out.append(round(x, 10))
        x += step
    return out


def _fmt(v):
    if abs(v - round(v)) < 1e-9:
        s = str(int(round(v)))
    else:
        s = f'{v:.10g}'
    return s.replace('-', '−')


def nice_step(span, target=8):
    raw = span / target
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag + 1e-12:
            return m * mag
    return 10 * mag


def catmull_rom(points, samples=24):
    pts = np.asarray(points, float)
    if len(pts) < 3:
        return pts[:, 0], pts[:, 1]
    P = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    xs, ys = [], []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, samples, endpoint=False):
            t2, t3 = t * t, t * t * t
            v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            xs.append(v[0])
            ys.append(v[1])
    xs.append(pts[-1, 0])
    ys.append(pts[-1, 1])
    return np.array(xs), np.array(ys)


# ───────────────────────────── saving ─────────────────────────────

def save(fig, path=None, pad_px=8):
    """Save tight to the ink as greyscale WebP. Returns (bytes, css_width, css_height)."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=DPI, bbox_inches='tight', pad_inches=pad_px * PX, facecolor='white')
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert('L')
    # Pad to a whole multiple of 10 CSS px wide: the page shows figures through fixed-width
    # classes (.xq-w430 etc. in css/exam-type.css), because site CSS stretches question images.
    width = -(-im.width // 20) * 20
    if width != im.width:
        padded = Image.new('L', (width, im.height), 255)
        padded.paste(im, ((width - im.width) // 2, 0))
        im = padded
    out = io.BytesIO()
    im.save(out, format='WEBP', lossless=True, quality=100, method=6)
    data = out.getvalue()
    if path:
        with open(path, 'wb') as fh:
            fh.write(data)
    return data, round(im.width / 2), round(im.height / 2)


# ───────────────────────────── ready-made figures ─────────────────────────────
# Each returns (bytes, css_width, css_height) like save(). Keep figures consistent by using these.

def venn(sets=('A', 'B'), regions=None, universal='ℰ', shade=None, three=False, width_px=360):
    """Two- or three-set Venn diagram in a rectangle.
    regions: dict of region -> label text. Two sets: keys 'A', 'AB', 'B', 'out'.
    Three sets: 'A','B','C','AB','AC','BC','ABC','out' (names are the letters' positions, not the set labels).
    shade: iterable of region keys to shade (e.g. ['AB'])."""
    regions = regions or {}
    if not three:
        g = Geo(0, 9, 0, 5.6, scale=width_px / 9)
        g.poly([(0, 0), (9, 0), (9, 5.6), (0, 5.6)], lw=LW)
        ca, cb, r = np.array([3.3, 2.7]), np.array([5.7, 2.7]), 2.0
        if shade:
            _venn_shade(g, [ca, cb], r, shade, 'AB')
        g.circle(ca, r)
        g.circle(cb, r)
        g.text((ca[0] - r * 0.85, ca[1] + r * 0.95), sets[0], ha='right', va='bottom')
        g.text((cb[0] + r * 0.85, cb[1] + r * 0.95), sets[1], ha='left', va='bottom')
        pos = {'A': (2.25, 2.7), 'AB': (4.5, 2.7), 'B': (6.75, 2.7), 'out': (8.2, 0.6)}
    else:
        g = Geo(0, 9, 0, 7.6, scale=width_px / 9)
        g.poly([(0, 0), (9, 0), (9, 7.6), (0, 7.6)], lw=LW)
        r = 1.95
        ca, cb, cc = np.array([3.5, 4.6]), np.array([5.5, 4.6]), np.array([4.5, 2.9])
        if shade:
            _venn_shade(g, [ca, cb, cc], r, shade, 'ABC')
        for c in (ca, cb, cc):
            g.circle(c, r)
        g.text((ca[0] - r * 0.8, ca[1] + r * 0.9), sets[0], ha='right', va='bottom')
        g.text((cb[0] + r * 0.8, cb[1] + r * 0.9), sets[1], ha='left', va='bottom')
        g.text((cc[0] + r * 0.95, cc[1] - r * 0.85), sets[2], ha='left', va='top')
        pos = {'A': (2.7, 5.2), 'B': (6.3, 5.2), 'C': (4.5, 2.0), 'AB': (4.5, 5.5), 'AC': (3.28, 3.33), 'BC': (5.72, 3.33),
               'ABC': (4.5, 4.15), 'out': (8.2, 0.6)}
    if universal:
        g.text((0.25, g.ylim[1] - 0.25), universal, ha='left', va='top', raw=True)
    for key, txt in regions.items():
        if txt is not None and key in pos:
            g.text(pos[key], str(txt))
    return g.save()


def _venn_shade(g, centres, r, shade, allkeys):
    xs = np.linspace(g.xlim[0], g.xlim[1], 700)
    ys = np.linspace(g.ylim[0], g.ylim[1], 500)
    X, Y = np.meshgrid(xs, ys)
    inside = [((X - c[0]) ** 2 + (Y - c[1]) ** 2) <= r * r for c in centres]
    mask = np.zeros_like(X, bool)
    letters = 'ABC'[:len(centres)]
    for key in shade:
        if key == 'out':
            m = ~np.any(inside, axis=0)
        else:
            m = np.ones_like(X, bool)
            for i, L in enumerate(letters):
                m &= inside[i] if L in key else ~inside[i]
        mask |= m
    g.ax.contourf(X, Y, mask.astype(float), levels=[0.5, 1.5], colors=[SHADE], zorder=0)


def tree(branches, width_px=440, level_gap=3.4, leaf_gap=1.05, label_pos=0.55):
    """Probability tree. branches: list of (label, probability, children) for the first stage, where
    children is the same structure (or None). Empty strings leave a gap to fill in (drawn as a short line)."""
    def leaves(b):
        return sum(leaves(c[2]) if c[2] else 1 for c in b)
    depth = 1
    stack = [(branches, 1)]
    while stack:
        b, d = stack.pop()
        depth = max(depth, d)
        for c in b:
            if c[2]:
                stack.append((c[2], d + 1))
    n = leaves(branches)
    H = n * leaf_gap
    W = depth * level_gap + 1.2
    g = Geo(-0.2, W, -0.3, H + 0.3, scale=width_px / (W + 0.2))
    counter = [0]

    def draw(b, x, y):
        ys = []
        for label, prob, kids in b:
            if kids:
                k = leaves(kids)
                cy = (counter[0] + k / 2) * leaf_gap
                cy = H - cy
                pass
            ys.append(None)
        res = []
        for i, (label, prob, kids) in enumerate(b):
            if kids:
                start = counter[0]
                child_y = None
                xs = x + level_gap
                # children drawn first to know their centre
                mid = _tree_child(kids)
                cy = H - (start + mid) * leaf_gap
            else:
                cy = H - (counter[0] + 0.5) * leaf_gap
            ex = x + level_gap - 0.45
            g.seg((x, y), (ex, cy), lw=LW_THIN)
            g.text((ex + 0.12, cy), label, ha='left')
            mx, my = x + (ex - x) * label_pos, y + (cy - y) * label_pos
            if prob == '':
                yy = my + (0.3 if cy >= y else -0.3)
                g.ax.plot(np.linspace(mx - 0.4, mx + 0.4, 9), [yy] * 9, '.', ms=1.6, color=INK)
            elif prob is not None:
                g.text((mx, my + (0.12 if cy >= y else -0.12)), prob, ha='center', va='bottom' if cy >= y else 'top', size=FS - 0.5)
            if kids:
                draw(kids, ex + 0.45 + 0.35 if len(str(label)) > 3 else ex + 0.7, cy)
            else:
                counter[0] += 1

    def _tree_child(kids):
        return leaves(kids) / 2

    draw(branches, 0, H / 2)
    return g.save()


def box_plot(axis_min, axis_max, step, label='', boxes=(), minor=None, width_px=480, grid=True):
    """Horizontal box plots on a scale. boxes: list of (name or '', (min, q1, med, q3, max))."""
    rows = max(1, len(boxes))
    h = 70 + 62 * rows
    p = Plot(axis_min, axis_max, 0, rows * 2 + 0.6, width_px=width_px, height_px=h)
    if grid:
        p.grid(step, 0.5, minor or step / 5, 0.5 / 5 * 5, y0=0, y1=rows * 2 + 0.6)
    p.box_axes(label, '', x_ticks=_steps(axis_min, axis_max, step))
    p.ax.plot([axis_min, axis_min], [0, rows * 2 + 0.6], color='white', lw=2, zorder=1)  # no y axis
    for i, (name, vals) in enumerate(boxes):
        y = rows * 2 - 1 - i * 2 + 0.3
        lo, q1, me, q3, hi = vals
        p.poly([(q1, y - 0.45), (q3, y - 0.45), (q3, y + 0.45), (q1, y + 0.45)], fill='white')
        p.line((me, y - 0.45), (me, y + 0.45))
        p.line((lo, y), (q1, y))
        p.line((q3, y), (hi, y))
        p.line((lo, y - 0.25), (lo, y + 0.25))
        p.line((hi, y - 0.25), (hi, y + 0.25))
        if name:
            p.text((axis_min - p.px_x(8), y), name, ha='right')
    return p.save()


def number_line(lo, hi, step=1, marks=(), width_px=460, labels_every=1, arrows=True):
    """Number line. marks: list of dicts like {'at': 2, 'open': True, 'to': 5, 'to_open': False}
    or {'at': -1, 'open': False, 'dir': 'right'} (arrow to the end)."""
    p = Plot(lo - 0.6 * step, hi + 0.6 * step, -1, 1.6, width_px=width_px, height_px=78 + 26 * len(marks))
    y = -0.4
    p.ax.annotate('', xy=(hi + 0.6 * step, y), xytext=(lo - 0.6 * step, y),
                  arrowprops=dict(arrowstyle='<|-|>' if arrows else '-', mutation_scale=10, lw=LW_THIN, color=INK))
    for k, x in enumerate(_steps(lo, hi, step)):
        p.line((x, y - 0.12), (x, y + 0.12), lw=LW_THIN)
        if round((x - lo) / step) % labels_every == 0:
            p.text((x, y - 0.25), _fmt(x), va='top', size=FS_SMALL)
    for i, m in enumerate(marks):
        yy = 0.25 + i * 0.45
        a = m['at']
        b = m.get('to', hi + 0.45 * step if m.get('dir') == 'right' else lo - 0.45 * step if m.get('dir') == 'left' else None)
        if b is not None:
            if m.get('dir'):
                p.ax.annotate('', xy=(b, yy), xytext=(a, yy), arrowprops=dict(arrowstyle='-|>', mutation_scale=10, lw=LW, color=INK))
            else:
                p.line((a, yy), (b, yy))
        p.dot((a, yy), size=6, filled=not m.get('open'))
        if 'to' in m:
            p.dot((m['to'], yy), size=6, filled=not m.get('to_open'))
    return p.save()


def pie(sectors, width_px=300, show_angles=False, start=90):
    """Pie chart. sectors: list of (label, angle_degrees). Labels are written inside the sectors."""
    g = Geo(-1.25, 1.25, -1.25, 1.25, scale=width_px / 2.5)
    t = start
    for label, ang in sectors:
        g.sector((0, 0), 1, t - ang, t)
        mid = math.radians(t - ang / 2)
        g.text((0.62 * math.cos(mid), 0.62 * math.sin(mid)), label, size=FS - 1)
        if show_angles:
            g.angle((0, 0), (math.cos(math.radians(t - ang)), math.sin(math.radians(t - ang))),
                    (math.cos(math.radians(t)), math.sin(math.radians(t))), f'{ang:g}°', r_px=16)
        t -= ang
    g.dot((0, 0), size=2.5)
    return g.save()


def bar_chart(categories, values, y_max, y_step, x_label='', y_label='Frequency', width_px=440, height_px=290, minor=None,
              bar_width=0.6, dual=None, dual_names=None):
    """Vertical bar chart on graph paper. dual: second series for a dual bar chart (hatched)."""
    n = len(categories)
    p = Plot(0, n, 0, y_max, width_px=width_px, height_px=height_px)
    p.grid(n * 10, y_step, n * 10, minor or y_step / 5, x0=0, x1=n)
    for x in range(n + 1):
        pass
    p.box_axes(x_label, y_label, x_ticks=None, y_ticks=_steps(0, y_max, y_step))
    for i, (c, v) in enumerate(zip(categories, values)):
        if dual is None:
            a, b = i + 0.5 - bar_width / 2, i + 0.5 + bar_width / 2
            p.poly([(a, 0), (a, v), (b, v), (b, 0)], fill='white')
        else:
            w = bar_width / 2
            p.poly([(i + 0.5 - w, 0), (i + 0.5 - w, v), (i + 0.5, v), (i + 0.5, 0)], fill='white')
            v2 = dual[i]
            p.ax.add_patch(Polygon([(i + 0.5, 0), (i + 0.5, v2), (i + 0.5 + w, v2), (i + 0.5 + w, 0)], closed=True, facecolor='white',
                                   hatch='////', edgecolor=INK, lw=LW, zorder=3))
        p.text((i + 0.5, -p.px_y(6)), c, va='top', size=FS_SMALL)
    if dual is not None and dual_names:
        p.text((n - 0.1, y_max - p.px_y(4)), f'□ {dual_names[0]}    ▨ {dual_names[1]}', ha='right', va='top', size=FS_SMALL, raw=True)
    return p.save()


def blank_grid(cols, rows, unit_px=26, axes=None, **axes_kw):
    """Squared paper; axes=(xmin, xmax, ymin, ymax) draws labelled cross axes on it."""
    if axes:
        xmin, xmax, ymin, ymax = axes
        p = Plot(xmin, xmax, ymin, ymax, unit_px=unit_px)
        p.grid(1, 1, 1, 1)
        p.cross_axes(**axes_kw)
    else:
        p = Plot(0, cols, 0, rows, unit_px=unit_px)
        p.grid(1, 1, 1, 1)
    return p

"""Extra helpers for the 9MA0 2018-2021 generators (kept separate so common.py, shared with other threads, is untouched)."""
from common import *
import sympy as sp, re as _re
x, y, t = sp.symbols("x y t")

def pe(e):
    """SymPy expression -> student text (x², √, π, minus signs, no *)."""
    s = sp.sstr(e)
    s = s.replace('sqrt', '√').replace('pi', 'π').replace('exp', 'e^').replace('log', 'ln')
    s = _re.sub(r'√\((\d+)\)', r'√\1', s)
    s = s.replace('**2', '²').replace('**3', '³').replace('**4', '⁴')
    s = _re.sub(r'(?<=[\d)])\*(?=[a-zA-Z(√π])', '', s)
    s = s.replace('*', '×')
    return s.replace(' - ', ' − ').replace('-', '−')

def sg(v, n=3):
    """n significant figures, keeping trailing zeros (lesson 22)."""
    return f"{float(v):#.{n}g}".rstrip('.')

def lin(a, b, var='x'):
    """a·var + b as text, a, b numbers."""
    a = F(a); b = F(b)
    ta = '' if a == 1 else ('−' if a == -1 else fs(a).replace('-', '−'))
    if a == 0: return fs(b).replace('-', '−')
    s = f"{ta}{var}"
    if b: s += f" {'+' if b > 0 else '−'} {fs(abs(b))}"
    return s

def poly(coeffs, var='x'):
    """coeffs high->low as text, eg [1,-2,0,5] -> x³ − 2x² + 5"""
    n = len(coeffs) - 1; parts = []
    sup = {0: '', 1: '', 2: '²', 3: '³', 4: '⁴', 5: '⁵'}
    for i, c in enumerate(coeffs):
        c = F(c); p = n - i
        if c == 0: continue
        a = abs(c); cs = '' if (a == 1 and p > 0) else fs(a)
        term = f"{cs}{var if p > 0 else ''}{sup[p] if p > 1 else ''}"
        if not parts: parts.append(('−' if c < 0 else '') + term)
        else: parts.append(('− ' if c < 0 else '+ ') + term)
    return ' '.join(parts) if parts else '0'

def sgn(v): return '+' if v >= 0 else '−'

def squarefree(n):
    k = 2
    while k * k <= n:
        if n % (k * k) == 0: return False
        k += 1
    return True

def timestr(hours):
    """hours after midnight -> '10:46 am' to nearest minute."""
    m = int(round(hours * 60)); h, mm = divmod(m, 60)
    suf = 'am' if h < 12 else 'pm'; hh = h if 1 <= h <= 12 else (h - 12 if h > 12 else 12)
    return f"{hh}:{mm:02d} {suf}"

import functools
_FR = _re.compile(r'(?<![\w/(.^])(\d+/\d+)(?=[a-zA-Zθπ√(])')
def fixfrac(s):
    """'7/2x' -> '(7/2)x' (lesson 35: write coefficients as (2/5)x)."""
    return _FR.sub(r'(\1)', s) if isinstance(s, str) else s
def fixall(U):
    for u in U.values():
        g = u['gen']
        @functools.wraps(g)
        def w(g=g):
            out = g()
            for s in out:
                s['question_text'] = fixfrac(s['question_text']); s['answer'] = fixfrac(s['answer'])
                s['method_steps'] = [fixfrac(v) for v in s['method_steps']]; s['common_errors'] = [fixfrac(v) for v in s['common_errors']]
                for r in s['mark_scheme']: r['criterion'] = fixfrac(r['criterion']); r['accept'] = [fixfrac(v) for v in r['accept']]
            return out
        u['gen'] = w

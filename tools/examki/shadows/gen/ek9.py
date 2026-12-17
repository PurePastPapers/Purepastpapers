"""Extra helpers for the 9MA0 2022-2024 + specimen generators (stats tables, rounding)."""
from common import *
from scipy import stats as _st
def Phi(z): return float(_st.norm.cdf(z))
def invPhi(p): return float(_st.norm.ppf(p))
def bpmf(n, p, k): return float(_st.binom.pmf(k, n, p))
def bcdf(n, p, k): return float(_st.binom.cdf(k, n, p)) if k >= 0 else 0.0
def pcdf(lam, k): return float(_st.poisson.cdf(k, lam))
def ncdf(x, mu, sd): return float(_st.norm.cdf(x, mu, sd))
def pmcc_cv(n, alpha):
    """Critical value of r (one tail at level alpha) as in the Edexcel table, 4 d.p."""
    t = float(_st.t.ppf(1 - alpha, n - 2)); return round(t / math.sqrt(n - 2 + t*t), 4)
def a3(v):
    """3 s.f. keeping trailing zeros (lesson 22)."""
    return f"{v:#.3g}".rstrip('.') if abs(v) < 1 or abs(v) >= 1 else f"{v:#.3g}"
def sf(v, n=3):
    s = f"{v:#.{n}g}"; return s.rstrip('.') if 'e' not in s else s
def crit_two(n, p, tail=0.025):
    """Two-tailed binomial critical regions: (lower c1 with P(X<=c1)<=tail or None, upper c2 with P(X>=c2)<=tail)."""
    lo = [c for c in range(n + 1) if bcdf(n, p, c) <= tail]; c1 = max(lo) if lo else None
    c2 = min(c for c in range(n + 1) if 1 - bcdf(n, p, c - 1) <= tail)
    return c1, c2

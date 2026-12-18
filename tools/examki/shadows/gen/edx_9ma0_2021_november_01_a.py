"""ExamKI shadows for Edexcel A-level Maths 9MA0 Nov 2021 Paper 1 (Pure 1), part a: Q01_U01 to Q07_U01. 3 shadows per unit."""
from common import *
import sympy as sp
import random, itertools
from fractions import Fraction as F
P = "EDX_9MA0_2021_NOVEMBER_01"
U = {}; SKIP = {}
x, k, X = sp.symbols('x k X')
NOCALC = "In this question you should show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

def mn(v):
    """Number with a real minus sign."""
    return str(v).replace('-', '−')
def terms(ts):
    """[(coef, symbol)] -> 'x² + y² − 10x + 4y + 11' (zero terms dropped, unit coefficients dropped)."""
    out = ""
    for c, s in ts:
        if c == 0: continue
        body = (str(abs(c)) if (abs(c) != 1 or s == "") else "") + s
        if out == "": out = ("−" if c < 0 else "") + body
        else: out += (" − " if c < 0 else " + ") + body
    return out or "0"
def vs(c):
    return terms([(c[0], "i"), (c[1], "j"), (c[2], "k")])
def gbp(v):
    return "£" + f"{int(v):,}".replace(",", " ")

# ---------------------------------------------------------------- Q01 factor theorem
# f(x) = a x^3 + p x^2 - q a x - r, (x - c) a factor
Q01P = ((5, 11, 2, 6, 1), (4, 3, 3, 20, 2), (7, 17, 3, 3, 1))   # a, p, q, r, c
def q01():
    out = []
    a_ = sp.symbols('a')
    for a, p, q, r, c in Q01P:
        f = lambda t: a*t**3 + p*t**2 - q*a*t - r
        assert f(c) == 0 and a != 3 and a > 0 and (c**3 - q*c) != 0
        sol = sp.solve(a_*c**3 + p*c**2 - q*a_*c - r, a_); assert sol == [a]
        cof = c**3 - q*c
        fc = f"a({c})³ + {p}({c})² − {q}a({c}) − {r} = 0"
        stem = NOCALC.replace("In this question you should show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n", "") + \
            f"f(x) = ax³ + {p}x² − {q}ax − {r}\n\nGiven that (x − {c}) is a factor of f(x), find the value of the constant a.\n\nYou must make your method clear.\n\n(3)"
        stem = stem.replace("(x − 1)", "(x − 1)")
        out.append(sh("new cubic" if c == 1 else "new cubic and factor", stem, f"a = {a}",
            ms(("M1", f"Attempts f({c}) = 0, eg {fc}", f"Implied by {terms([(c**3 - q*c, 'a'), (p*c*c - r, '')])} = 0 (condone a slip); attempting f(−{c}) = 0 is M0"),
               ("M1", f"Solves the resulting linear equation in a: {terms([(cof, 'a'), (p*c*c - r, '')])} = 0 ⇒ a = ..."),
               ("A1", f"a = {a}")),
            [f"f({c}) = 0", f"{terms([(cof, 'a'), (p*c*c - r, '')])} = 0", f"a = {a}"],
            ["Using f(−" + str(c) + ") = 0 instead of f(" + str(c) + ") = 0", f"Simplifying a({c})³ wrongly (eg as a³)", "Sign slips when solving the linear equation", "Algebraic division, which is long and error prone"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="algebra (factor theorem with a parameter)", method="Set f(c) = 0 and solve the linear equation in a.", profile={"givens": "integer coefficients", "answer": "positive integer"}, gen=q01, orig="a = 3")

# ---------------------------------------------------------------- Q02 completing the square
Q02P = ((-3, 4), (-5, 2), (-4, 3))   # (x+a)^2 + b
def q02():
    out = []
    for a, b in Q02P:
        c = a*a + b; lin = 2*a
        assert a < 0 and b > 0 and (a, b) != (-2, 1) and c > b
        fx = terms([(1, "x²"), (lin, "x"), (c, "")])
        fa = f"(x {'+' if a > 0 else '−'} {abs(a)})² {'+' if b > 0 else '−'} {abs(b)}"
        out.append(sh("new quadratic", f"Given that\n\nf(x) = {fx}    x ∈ ℝ\n\n(a) express f(x) in the form (x + a)² + b where a and b are integers to be found.\n\n(2)\n\nThe curve with equation y = f(x)\n\n• meets the y-axis at the point P\n\n• has a minimum turning point at the point Q\n\n(b) Write down\n\n(i) the coordinates of P\n\n(ii) the coordinates of Q\n\n(2)",
            f"(a) f(x) = {fa}; (b) (i) P = (0, {c}); (ii) Q = ({-a}, {b})",
            ms(("M1", f"Achieves (x {'+' if a > 0 else '−'} {abs(a)})² ± ... or states a = {a}"),
               ("A1", f"(x {'+' if a > 0 else '−'} {abs(a)})² + {b}", f"Condone a = {a} and b = {b}"),
               ("B1", f"P = (0, {c})", f"Allow x = 0, y = {c}"),
               ("B1ft", f"Q = ({-a}, {b})", "Allow follow through from their a and b as (−a, b) with numeric values")),
            [f"x² + {lin}x = (x {'+' if a > 0 else '−'} {abs(a)})² − {a*a}", f"f(x) = {fa}", f"x = 0: y = {c}, so P = (0, {c})", f"Minimum when x {'+' if a > 0 else '−'} {abs(a)} = 0, so Q = ({-a}, {b})"],
            ["Writing (x + " + str(-a) + ")² instead of (x − " + str(-a) + ")²", f"Giving +{a*a + b} instead of +{b} for b (not subtracting the square)", f"Writing P = {c} rather than (0, {c})", "Differentiating to find Q instead of using the completed square form"], cw="Express"))
    return out
U["Q02_U01"] = dict(type="algebra (completing the square)", method="Complete the square; read the y-intercept and vertex.", profile={"givens": "integers", "answer": "integer a (negative) and b (positive)"}, gen=q02, orig="(a) (x − 2)² + 1; (b) P = (0, 5), Q = (2, 1)")

# ---------------------------------------------------------------- Q03 recurrence u_{n+1} = k - m/u_n
Q03P = ((3, 10), (6, 20), (4, 24))   # u1 = a, d = m/a
def q03_vals(a, d):
    m = a*d; B = a - 5*d; C = -a*d + 2*d*d - m
    disc = B*B - 12*C; s = sp.integer_nthroot(disc, 2); assert s[1]
    rs = [F(-B + s[0], 6), F(-B - s[0], 6)]
    ints = [r for r in rs if r.denominator == 1]; oth = [r for r in rs if r.denominator != 1]
    assert len(ints) == 1 and len(oth) == 1 and oth[0].denominator == 3
    kk = int(ints[0]); u2 = kk - d; assert u2 != 0 and u2 < 0
    u3 = F(kk) - F(m, u2); assert u3.denominator == 1 and u3 != 10
    return m, B, C, kk, oth[0], u2, int(u3)
def q03_stem(a, m):
    return f"The sequence u₁, u₂, u₃, … is defined by\n\nuₙ₊₁ = k − {m}/uₙ    u₁ = {a}\n\nwhere k is an integer.\n\n"
def q03a():
    out = []
    for a, d in Q03P:
        m, B, C, kk, oth, u2, u3 = q03_vals(a, d)
        quad = f"{terms([(3, 'k²'), (B, 'k'), (C, '')])} = 0"
        # check algebra symbolically
        u2s = k - sp.Rational(m, a); u3s = k - m/u2s
        assert sp.simplify(sp.together(a + 2*u2s + u3s)*(k - d) - (3*k**2 + B*k + C)/1) == 0 or sp.simplify((a + 2*u2s + u3s)*(k - d) - (3*k**2 + B*k + C)) == 0
        lin = terms([(3, 'k'), (a - 2*d, '')])
        out.append(sh("new constants", q03_stem(a, m) + f"Given that u₁ + 2u₂ + u₃ = 0\n\n(a) show that\n\n{quad}\n\n(3)", quad,
            ms(("M1", f"Applies the formula once: u₂ = k − {m}/{a} = k − {d} or u₃ = k − {m}/u₂"),
               ("dM1", f"Applies the formula for both and forms {a} + 2(k − {d}) + [k − {m}/(k − {d})] = 0"),
               ("A1*", f"Removes the fraction, eg ({lin})(k − {d}) − {m} = 0, and expands with no errors to reach {quad}", "At least one correct intermediate line is needed")),
            [f"u₂ = k − {m}/{a} = k − {d}", f"u₃ = k − {m}/(k − {d})", f"{a} + 2(k − {d}) + k − {m}/(k − {d}) = 0, so {lin} − {m}/(k − {d}) = 0", f"({lin})(k − {d}) − {m} = 0", quad],
            [f"Leaving u₂ as k − {m}/{a} without simplifying, which makes u₃ hard to simplify", "Using u₁ + u₂ + u₃ = 0 instead of u₁ + 2u₂ + u₃ = 0", "Not showing the line where the fraction is removed", "Algebra slips when expanding"], cw="Show that"))
    return out
def q03b():
    out = []
    for a, d in Q03P:
        m, B, C, kk, oth, u2, u3 = q03_vals(a, d)
        quad = f"{terms([(3, 'k²'), (B, 'k'), (C, '')])} = 0"
        assert kk * 1 == kk and oth.denominator == 3
        out.append(sh("new constants", q03_stem(a, m) + f"Given that u₁ + 2u₂ + u₃ = 0, it can be shown that\n\n{quad}\n\n(b) Find the value of k, giving a reason for your answer.\n\n(2)\n\n(c) Find the value of u₃\n\n(1)", f"k = {kk}; u₃ = {u3}",
            ms(("M1", f"Attempts to solve the quadratic, eg k = ... leading to k = {kk} and k = {fs(oth)}", f"Implied by sight of k = {kk}; a calculator solution giving at least k = {kk} is acceptable"),
               ("A1", f"Chooses k = {kk} with a minimal reason, eg {kk} is an integer or {fs(oth)} is not an integer"),
               ("B1", f"u₃ = {u3}", f"From u₂ = {kk} − {d} = {u2} and u₃ = {kk} − {m}/({u2}) = {u3}")),
            [f"({3}k − {int(oth*3)})(k − {kk}) = 0 gives k = {kk} or k = {fs(oth)}", f"k is an integer, so k = {kk}", f"u₂ = {kk} − {d} = {u2}", f"u₃ = {kk} − {m}/({u2}) = {u3}"],
            [f"Not saying that k = {kk} is an integer or that {fs(oth)} is not an integer", f"Rejecting {fs(oth)} because it is 'not whole' without stating k must be an integer, or because it is irrational", "Giving both values of k in part (c)", "Sign error when dividing by the negative u₂"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="sequences (recurrence, show that)", method="Find u2 and u3 in terms of k, form the equation, clear the fraction.", profile={"givens": "integers", "answer": "quadratic with integer coefficients, leading coefficient 3"}, gen=q03a, orig="3k² − 58k + 240 = 0")
U["Q03_U02"] = dict(type="sequences (recurrence, select root)", method="Solve the quadratic, choose the integer root, find u3.", profile={"givens": "integers", "answer": "integer k and integer u3"}, gen=q03b, orig="k = 6; u3 = 10")

# ---------------------------------------------------------------- Q04 stationary point of x^2 + ln(px^2 - qx + r)
Q04P = ((3, 8, 10, F(4, 10)), (4, 6, 6, F(3, 10)), (2, 6, 9, F(2, 10)))   # p, q, r, x1
def q04_cubic(p, q, r):
    A = p; B = -q; Cc = r + p; D = -F(q, 2)
    return A, B, Cc, D
def q04_data(p, q, r, x1):
    assert q % 2 == 0
    A, B, Cc, D = q04_cubic(p, q, r); Dn = int(-q//2)
    # 2x(px^2 - qx + r) + 2px - q = 0, divided by 2: p x^3 - q x^2 + (r+p) x - q/2
    xs = sp.symbols('xs'); fexpr = xs**2 + sp.log(p*xs**2 - q*xs + r)
    h = sp.expand(sp.together(sp.diff(fexpr, xs)*(p*xs**2 - q*xs + r))/2)
    hh = A*xs**3 + B*xs**2 + Cc*xs + Dn
    assert sp.expand(h - hh) == 0
    assert len(sp.real_roots(sp.Poly(hh, xs))) == 1 and p*0 + r*1 > 0 and q*q - 4*p*r < 0
    return hh
def cubic_str(p, q, r):
    A, B, Cc, D = q04_cubic(p, q, r)
    return terms([(A, "x³"), (B, "x²"), (Cc, "x"), (int(D), "")])
def q04_iter(p, q, r):
    """x = (1/C)(-D - B x^2 - A x^3) ; returns the printed formula and a float function."""
    A, B, Cc, D = q04_cubic(p, q, r)
    inner = terms([(int(-D), ""), (int(-B), "xₙ²"), (-A, "xₙ³")])
    g = lambda t: (-D - B*t**2 - A*t**3)/Cc
    return f"xₙ₊₁ = (1/{Cc})({inner})", g
def q04_root(p, q, r):
    A, B, Cc, D = q04_cubic(p, q, r); lo, hi = 0.0, 1.0
    h = lambda t: A*t**3 + B*t**2 + Cc*t + float(D)
    assert h(lo)*h(hi) < 0
    for _ in range(200):
        mid = (lo + hi)/2
        if h(lo)*h(mid) <= 0: hi = mid
        else: lo = mid
    return (lo + hi)/2, h
def q04a():
    out = []
    for p, q, r, x1 in Q04P:
        hh = q04_data(p, q, r, x1); cub = cubic_str(p, q, r)
        quad_in = terms([(p, "x²"), (-q, "x"), (r, "")]); num = terms([(2*p, "x"), (-q, "")])
        raw = f"2x({quad_in}) + {num} = 0".replace("+ −", "− ")
        out.append(sh("new quadratic inside the logarithm", f"The curve with equation y = f(x) where\n\nf(x) = x² + ln({quad_in})\n\nhas a single turning point at x = α\n\n(a) Show that α is a solution of the equation\n\n{cub} = 0\n\n(4)", f"{cub} = 0",
            ms(("M1", f"Differentiates ln({quad_in}) to obtain g(x)/({quad_in}) where g(x) could be 1"),
               ("A1", f"f′(x) = 2x + ({num})/({quad_in})"),
               ("dM1", f"Sets f′(x) = 0 and clears the fraction, eg 2x({quad_in}) + {num} = 0, condoning slips, and attempts to simplify"),
               ("A1*", f"Achieves {cub} = 0 with no errors")),
            [f"f′(x) = 2x + ({num})/({quad_in})", f"Set f′(x) = 0: 2x({quad_in}) + {num} = 0", f"Expand: {terms([(2*p, 'x³'), (-2*q, 'x²'), (2*r + 2*p, 'x'), (-q, '')])} = 0", f"Divide by 2: {cub} = 0"],
            ["Omitting the chain rule, so the numerator is 1 or 2x − " + str(q//1) + " instead of " + num, "Sign errors when removing the fraction", "Not dividing through by 2 to reach the printed form"], cw="Show that"))
    return out
def q04b():
    out = []
    for p, q, r, x1 in Q04P:
        q04_data(p, q, r, x1); cub = cubic_str(p, q, r); form, g = q04_iter(p, q, r)
        xs = [float(x1)]
        for _ in range(3): xs.append(g(xs[-1]))
        # rounding at each step to 4 dp must not change x4
        yy = float(x1)
        for _ in range(3): yy = round(g(yy), 4)
        assert round(xs[3], 4) == yy and abs(round(xs[1], 4) - 0.3294) > 1e-9 and abs(round(xs[3], 4) - 0.3398) > 1e-9
        for v in (xs[1], xs[3]): assert abs((v*1e4) % 1 - 0.5) > 0.03
        root, h = q04_root(p, q, r); assert abs(xs[3] - root) < abs(xs[1] - root)
        x2 = f"{xs[1]:.4f}"; x4 = f"{xs[3]:.4f}"
        out.append(sh("new equation and iteration", f"The equation {cub} = 0 has a root α.\n\nThe iterative formula\n\n{form}\n\nis used to find an approximate value for α.\n\nStarting with x₁ = {dec(x1)}\n\ncalculate, giving each answer to 4 decimal places,\n\n(i) the value of x₂\n\n(ii) the value of x₄\n\n(3)", f"x₂ = {x2}, x₄ = {x4}",
            ms(("M1", f"Attempts to use the formula with x₁ = {dec(x1)}", f"If no method is shown, award for x₂ = awrt {xs[1]:.2f}"),
               ("A1", f"x₂ = awrt {x2}", "Condone an incorrect suffix if a correct value has clearly been found"),
               ("A1", f"x₄ = awrt {x4}")),
            [f"x₂ = {form.split('= ')[1].replace('xₙ', '(' + dec(x1) + ')').replace('(' + dec(x1) + ')²', '(' + dec(x1) + ')²')}", f"x₂ = {x2}", f"x₃ = {xs[2]:.4f}", f"x₄ = {x4}"],
            ["Misreading the multiplier in front of the bracket, eg using 1/2 instead of 1/" + form.split('(1/')[1].split(')')[0], "Stopping at x₃ or giving x₃ as the answer for x₄", "Rounding too early, or giving fewer than 4 decimal places"], cw="Calculate"))
    return out
def q04c():
    out = []
    for p, q, r, x1 in Q04P:
        q04_data(p, q, r, x1); cub = cubic_str(p, q, r); root, h = q04_root(p, q, r)
        r3 = round(root, 3); lo_, hi_ = r3 - 0.0005, r3 + 0.0005
        assert abs(root - r3) < 0.0004 and h(lo_)*h(hi_) < 0 and abs(h(lo_)) > 1e-4 and abs(h(hi_)) > 1e-4
        def s1(v): return f"{v:.1g}"
        hf = f"h(x) = {cub}"
        out.append(sh("new equation", f"The equation {cub} = 0 has a root α.\n\nUsing a suitable interval and a suitable function that should be stated, show that α is {r3:.3f} to 3 decimal places.\n\n(2)", f"α = {r3:.3f} to 3 decimal places",
            ms(("M1", f"Chooses h(x) = {cub} (or f′(x)) and substitutes x = {lo_:.4f} and x = {hi_:.4f} (or a tighter interval containing the root), getting one value correct to 1 s.f.", f"h({lo_:.4f}) = {s1(h(lo_))}; h({hi_:.4f}) = {s1(h(hi_))}"),
               ("A1", f"Both values correct to 1 s.f., a statement of a change of sign, h (or f′) is continuous, and a minimal conclusion that α = {r3:.3f} to 3 decimal places")),
            [hf, f"h({lo_:.4f}) = {h(lo_):.5f} ({'negative' if h(lo_) < 0 else 'positive'})", f"h({hi_:.4f}) = {h(hi_):.5f} ({'negative' if h(hi_) < 0 else 'positive'})", f"There is a change of sign and h is continuous, so the root lies between {lo_:.4f} and {hi_:.4f}, so α = {r3:.3f} to 3 decimal places"],
            ["Iterating further instead of showing a sign change (not a proof of location)", "Substituting into an unsuitable function such as f(x) or the iterative formula", "Not stating that the function is continuous", "Using an interval wider than ±0.0005 around the value"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="differentiation (stationary point, show that)", method="Chain rule on ln, set to zero, clear fraction.", profile={"givens": "integers", "answer": "cubic with integer coefficients, positive leading coefficient"}, gen=q04a, orig="2x³ − 4x² + 7x − 2 = 0")
U["Q04_U02"] = dict(type="numerical methods (iteration)", method="Apply xₙ₊₁ = g(xₙ) three times; 4 d.p.", profile={"givens": "1 d.p. start", "answer": "4 d.p. decimals"}, gen=q04b, orig="x₂ = 0.3294, x₄ = 0.3398")
U["Q04_U03"] = dict(type="numerical methods (change of sign)", method="Evaluate a stated function at the ends of a 3 d.p. interval; sign change and continuity.", profile={"givens": "cubic", "answer": "3 d.p. root"}, gen=q04c, orig="α = 0.341")

# ---------------------------------------------------------------- Q05 geometric profit model
Q05P = ((25000, 6, 70000, 18), (40000, 5, 100000, 25), (15000, 12, 60000, 15))   # first-year profit, % rate, threshold, N years
def q05_stem(p0, rt):
    return f"A company made a profit of {gbp(p0)} in its first year of trading, Year 1\n\nA model for future trading predicts that the yearly profit will increase by {rt}% each year, so that the yearly profits will form a geometric sequence.\n\n"
def q05a():
    out = []
    for p0, rt, T, N in Q05P:
        r = 1 + F(rt, 100); y3 = p0*r*r; assert y3.denominator == 1 and y3 != 23328
        y2 = p0*r
        out.append(sh("new profit and rate", q05_stem(p0, rt) + f"According to the model,\n\n(a) show that the profit for Year 3 will be {gbp(y3)}\n\n(1)", f"{gbp(y3)}",
            ms(("B1*", f"Uses a correct method, eg {gbp(p0)} × {dec(float(r))}² = {gbp(y3)}", f"Or two steps: {gbp(p0)} × {dec(float(r))} = {gbp(y2)} then {gbp(y2)} × {dec(float(r))} = {gbp(y3)}", "Stating only the Year 1 and Year 3 values with no method is not enough")),
            [f"Year 3 = {gbp(p0)} × {dec(float(r))}²", f"= {gbp(y3)}"],
            [f"Using {dec(float(r))}³ (counting three increases instead of two)", "Stating Year 2 and Year 3 values with no method shown"], cw="Show that"))
    return out
def q05_n(p0, rt, T):
    r = 1 + F(rt, 100); import math
    v = math.log(T/p0)/math.log(float(r)); return v
def q05b():
    out = []
    for p0, rt, T, N in Q05P:
        r = 1 + F(rt, 100); v = q05_n(p0, rt, T); frac = v - int(v)
        assert 0.15 < frac < 0.85 and T % 1000 == 0
        n = int(v) + 2
        # direct check
        assert p0*r**(n - 1) > T and p0*r**(n - 2) <= T and n != 17
        out.append(sh("new profit, rate and target", NOCALC + q05_stem(p0, rt) + f"According to the model,\n\n(b) find the first year when the yearly profit will exceed {gbp(T)}\n\n(3)", f"Year {n}",
            ms(("M1", f"Sets up an inequality or equation, eg {p0} × {dec(float(r))}ⁿ⁻¹ > {T}", "Allow n or N for n − 1; condone slips on the first-year profit or the target but the multiplier must be correct"),
               ("M1", f"Uses logs correctly to solve an equation or inequality in n, eg n − 1 > ln({fs(F(T, p0))})/ln({dec(float(r))}) = {v:.2f}", "Condone an error on the multiplier; it cannot be gained from a sum formula"),
               ("A1", f"Year {n}", f"Or by trial: Year {n - 1} profit = awrt {gbp(round(p0*float(r)**(n - 2), -2))} and Year {n} profit = awrt {gbp(round(p0*float(r)**(n - 1), -2))}, both seen, then Year {n}")),
            [f"{p0} × {dec(float(r))}ⁿ⁻¹ > {T}", f"{dec(float(r))}ⁿ⁻¹ > {fs(F(T, p0))}", f"n − 1 > ln({fs(F(T, p0))})/ln({dec(float(r))}) = {v:.2f}", f"n − 1 must be a whole number above {v:.2f}, so n − 1 = {int(v) + 1}", f"Year {n}"],
            [f"Giving n − 1 = {v:.1f} or n = {int(v) + 1} instead of Year {n}", "Using the sum formula instead of the nth term", f"Using {rt/100} or {dec(float(r) - 1)} as the common ratio instead of {dec(float(r))}", "Using n instead of n − 1 as the index and giving n − 1 as the answer"], cw="Find"))
    return out
def q05c():
    out = []
    for p0, rt, T, N in Q05P:
        r = 1 + F(rt, 100); S = p0*(r**N - 1)/(r - 1); fl = float(S); rd = int(round(fl, -3))
        assert S.denominator != 1 or True
        assert abs(fl % 1000 - 500) > 60 and fl % 1000 > 40 and N != 20 and rd != 915000
        out.append(sh("new profit, rate and number of years", NOCALC + q05_stem(p0, rt) + f"According to the model,\n\n(c) find the total profit for the first {N} years of trading, giving your answer to the nearest £1000\n\n(2)", f"{gbp(rd)}",
            ms(("M1", f"Uses a correct sum formula with the model, eg S = {p0}({dec(float(r))}^{N} − 1)/({dec(float(r))} − 1) = {fl:,.0f}".replace(",", " "), "A list of all terms is acceptable if the multiplier is seen at least 4 times and the terms are summed; condone a slip on the first-year profit or a different ratio matching part (b)"),
               ("A1", f"awrt {gbp(rd)}", "Condone a missing £ sign; answers without working score M0 A0")),
            [f"S = {p0}({dec(float(r))}^{N} − 1)/({dec(float(r))} − 1)", f"S = {fl:,.2f}".replace(",", " "), f"{gbp(rd)} to the nearest £1000"],
            [f"Using n = {N - 1} in the sum formula instead of n = {N}", f"Finding the {N}th term instead of the sum", "Adding a list of terms with accumulated rounding errors", "Not rounding to the nearest £1000"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="sequences (geometric, show that)", method="First term × ratio² for Year 3.", profile={"givens": "whole-number profit, whole % rate", "answer": "whole £ amount"}, gen=q05a, orig="£23 328")
U["Q05_U02"] = dict(type="sequences (geometric, logs)", method="Inequality a r^(n−1) > T, logs, interpret as a year.", profile={"givens": "integers, whole % rate", "answer": "integer year from a non-integer n − 1"}, gen=q05b, orig="Year 17")
U["Q05_U03"] = dict(type="sequences (geometric sum)", method="S_N formula, round to nearest 1000.", profile={"givens": "integers", "answer": "rounded to nearest 1000"}, gen=q05c, orig="£915 000")

# ---------------------------------------------------------------- Q06 vectors and cos ABC
def sqfree(n):
    f = sp.factorint(n); r = 1
    for pr, e in f.items():
        if e % 2: r *= pr
    return r
def q06_pairs():
    rng = random.Random(11); res = []; seen = set()
    cand = list(itertools.product(range(1, 7), repeat=3))
    for ab in cand:
        for bc in cand:
            AB = tuple(-t for t in ab); BC = bc
            if (ab[0] % 2 == 0 and ab[1] % 2 == 0 and ab[2] % 2 == 0): continue
            if max(BC) > 5: continue
            if rng.random() > 0.03: continue
            x_ = sum(t*t for t in AB); y_ = sum(t*t for t in BC)
            if int(x_**0.5)**2 == x_ or int(y_**0.5)**2 == y_: continue
            if sqfree(x_) != sqfree(y_) or x_ > 80 or y_ > 60: continue
            BA = tuple(-t for t in AB); dot = sum(i*j for i, j in zip(BA, BC))
            if dot <= 0: continue
            denom2 = sp.sqrt(x_*y_)
            if not denom2.is_Integer: continue
            cs = F(dot, int(denom2))
            if cs >= 1 or cs.denominator == 1 or cs == F(9, 10): continue
            AC = tuple(i + j for i, j in zip(AB, BC))
            if 0 in AC: continue
            if (x_, y_) in seen: continue
            seen.add((x_, y_)); res.append((AB, BC, cs))
    return res
def q06_choice():
    allp = q06_pairs(); out = []; used = set()
    for AB, BC, cs in allp:
        if cs in used: continue
        if any(AB == o[0] for o in out): continue
        used.add(cs); out.append((AB, BC, cs))
        if len(out) == 3: break
    assert len(out) == 3
    return out
def q06():
    out = []
    for AB, BC, cs in q06_choice():
        AC = tuple(i + j for i, j in zip(AB, BC)); x_ = sum(t*t for t in AB); y_ = sum(t*t for t in BC); z_ = sum(t*t for t in AC)
        N = x_ + y_ - z_; den = int(sp.sqrt(x_*y_)); assert F(N, 2*den) == cs and den*den == x_*y_
        dot = sum(-i*j for i, j in zip(AB, BC)); assert 2*dot == N
        sab = " + ".join(f"{abs(t)}²" for t in AB); sbc = " + ".join(f"{abs(t)}²" for t in BC); sac = " + ".join(f"{abs(t)}²" for t in AC)
        stem = (f"Figure 1 shows a sketch of triangle ABC with vertices A, B and C (not drawn accurately).\n\nGiven that\n\n• AB→ = {vs(AB)}\n\n• BC→ = {vs(BC)}\n\n(a) find AC→\n\n(2)\n\n(b) show that cos ABC = {fs(cs)}\n\n(3)")
        out.append(sh("new vectors", stem, f"(a) AC→ = {vs(AC)}; (b) cos ABC = {fs(cs)}",
            ms(("M1", f"Attempts AC→ = AB→ + BC→ (adds, does not subtract): {vs(AB)} + ({vs(BC)})"),
               ("A1", f"AC→ = {vs(AC)}", "Column vector form is also acceptable"),
               ("M1", f"Squares and adds the components for at least two of the three sides: AC² = {sac} = {z_}, AB² = {sab} = {x_}, BC² = {sbc} = {y_}", "Follow through their AC"),
               ("M1", f"Applies the cosine rule with the correct angle: {z_} = {x_} + {y_} − 2√{x_}√{y_} cos ABC", "Condone slips on the lengths; the sides must be in the right places for angle ABC. Alternative: scalar product BA→·BC→ = " + str(dot) + " = √" + str(x_) + "√" + str(y_) + " cos ABC"),
               ("A1*", f"cos ABC = ({x_} + {y_} − {z_})/(2√{x_}√{y_}) = {N}/{2*den} = {fs(cs)}", "Sufficient intermediate working to establish the printed result")),
            [f"AC→ = AB→ + BC→ = {vs(AC)}", f"AB² = {x_}, BC² = {y_}, AC² = {z_}", f"Cosine rule: {z_} = {x_} + {y_} − 2√{x_}√{y_} cos ABC", f"cos ABC = {N}/(2√{x_}√{y_}) = {N}/{2*den} = {fs(cs)}"],
            ["Subtracting AB→ and BC→ instead of adding", "Assuming the triangle is right-angled and using Pythagoras", "Using the scalar product with AB→ instead of BA→, so cos ABC comes out with the wrong sign and is not explained", "Not showing enough intermediate working for the printed result"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="vectors (3D, triangle angle)", method="AC = AB + BC; cosine rule or scalar product to show cos ABC.", profile={"givens": "integer components, surd side lengths with a rational product", "answer": "3D vector; rational cosine"}, gen=q06, orig="(a) −2i − 3j − k; (b) cos ABC = 9/10")

# ---------------------------------------------------------------- Q07 circle and parallel tangents
Q07P = ((4, -3, 12, 2), (6, -1, 8, 4), (2, -5, 27, 2))   # centre (p, q), r^2, gradient m
def q07():
    out = []
    for p, q, r2, m in Q07P:
        c = p*p + q*q - r2; assert q < 0 and p > 0
        rad = sp.sqrt(r2); assert rad.is_Mul and not rad.is_Integer
        ex = sp.sqrt(r2*(1 + m*m)); assert ex.is_Mul and not ex.is_Integer
        a_, b_ = ex.as_coeff_Mul(); a_ = int(a_); b_ = int(sp.simplify(b_**2))
        assert sp.sqrt(b_) * a_ == ex and a_ > 1
        k0 = q - m*p
        ra, rb = rad.as_coeff_Mul(); ra = int(ra); rb = int(sp.simplify(rb**2))
        # symbolic check of the tangent condition
        e = sp.expand(x**2 + (m*x + k)**2 - 2*p*x - 2*q*(m*x + k) + c)
        pe = sp.Poly(e, x); A_, B_, C_ = pe.all_coeffs()
        disc = sp.expand(B_**2 - 4*A_*C_); dq = sp.Poly(disc, k).all_coeffs(); g = sp.igcd(*[int(t) for t in dq]); dq = [int(t)//g for t in dq]
        if dq[0] < 0: dq = [-t for t in dq]
        sols = sp.solve(disc, k); assert {sp.simplify(s) for s in sols} == {k0 + ex, k0 - ex} or {sp.simplify(s - (k0 + ex)) for s in sols} == {0, -2*ex}
        circ = f"x² + y² {terms([(-2*p, 'x'), (-2*q, 'y'), (c, '')]).join(['− ', '']) if False else ''}".strip()
        circ = terms([(1, "x²"), (1, "y²"), (-2*p, "x"), (-2*q, "y"), (c, "")])
        line = f"y = {m}x + k"
        Bs = terms([(2*m, "k"), (-2*p - 2*q*m, "")]); Cs = terms([(1, "k²"), (-2*q, "k"), (c, "")])
        quad_k = f"{terms([(dq[0], 'k²'), (dq[1], 'k'), (dq[2], '')])} = 0"
        kans = f"k = {mn(k0)} ± {a_}√{b_}"
        stem = (f"The circle C has equation\n\n{circ} = 0\n\n(a) Find\n\n(i) the coordinates of the centre of C,\n\n(ii) the exact radius of C, giving your answer as a simplified surd.\n\n(4)\n\nThe line l has equation {line} where k is a constant.\n\nGiven that l is a tangent to C,\n\n(b) find the possible values of k, giving your answers as simplified surds.\n\n(5)")
        out.append(sh("new circle and gradient", stem, f"(a)(i) ({p}, {mn(q)}); (ii) radius = {ra}√{rb}; (b) {kans}",
            ms(("M1", f"Completes the square: (x − {p})² + (y {'+' if q < 0 else '−'} {abs(q)})² = ..."),
               ("A1", f"Centre ({p}, {mn(q)})"),
               ("M1", f"r = √({p}² + {abs(q)}² − {c if c >= 0 else '(' + mn(c) + ')'}) = √{r2}"),
               ("A1", f"r = {ra}√{rb}"),
               ("M1", f"Substitutes y = {m}x + k into the circle equation to obtain a quadratic in x"),
               ("A1", f"{A_}x² + ({Bs})x + {Cs} = 0", "oe, terms collected correctly"),
               ("M1", f"Applies b² − 4ac = 0: ({Bs})² − 4({A_})({Cs}) = 0, and attempts to solve for k"),
               ("M1", f"Solves the quadratic in k, eg {quad_k}, using the formula, completing the square or a calculator"),
               ("A1", f"{kans}", "Both values needed; simplified surds")),
            [f"Complete the square: (x − {p})² + (y {'+' if q < 0 else '−'} {abs(q)})² = {r2}", f"Centre ({p}, {mn(q)}), radius √{r2} = {ra}√{rb}", f"Substitute y = {m}x + k: {A_}x² + ({Bs})x + {Cs} = 0", f"Tangent so b² − 4ac = 0: {quad_k}", kans],
            ["Sign errors in the centre, or not halving the x and y coefficients", f"Expanding ({m}x + k {'+' if q < 0 else '−'} {abs(q)})² incorrectly or not collecting the x terms", "Stopping after the substitution, not seeing that b² − 4ac = 0 is needed", "Using b² − 4ac > 0 or leaving the answer as decimals instead of simplified surds", "Finding only the equation of the radius (normal) and not going further"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="coordinate geometry (circle, tangent condition)", method="Complete the square; substitute line; discriminant = 0; solve for k.", profile={"givens": "integers, centre with one negative coordinate", "answer": "centre integers; radius a√b; k = integer ± a√b"}, gen=q07, orig="(a)(i) (5, −2); (ii) 3√2; (b) k = −17 ± 6√5")

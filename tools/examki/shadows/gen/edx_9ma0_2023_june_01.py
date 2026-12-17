"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2023 Paper 1 (Pure 1). 3 shadows per unit."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2023_JUNE_01"
U = {}; SKIP = {}
x, k, h = sp.symbols('x k h')
def ss(e):
    s = sp.sstr(e).replace('sqrt(', '√(')
    return s
def surdq(e):
    """(p ± √q)/r style string for a sympy expression like (-5+sqrt(185))/8"""
    return str(e).replace('sqrt(', '√').replace(')', '').replace('*', '')
def pmf(lo, hi):
    mid = sp.nsimplify((lo + hi)/2); rad = sp.radsimp(hi - mid)
    rs = str(rad).replace('sqrt(', '√').replace(')', '').replace('*', '')
    ms_ = "" if mid == 0 else str(mid)
    return (f"{ms_} − {rs}".strip() if ms_ else f"−{rs}"), (f"{ms_} + {rs}" if ms_ else rs)
def cf(v):
    v = F(v); return fs(v) if v.denominator == 1 else f"({fs(v)})"
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

# Q01 ∫ √x (px − q)/r dx
Q01P = ((3, 7, 2), (4, 3, 5), (5, 2, 3))
def q01():
    out = []
    for p, q, r in Q01P:
        c1 = F(p, r)*F(2, 5); c2 = F(q, r)*F(2, 3); assert (c1, c2) != (F(4, 15), F(10, 9)) and c1.denominator > 1 and c2.denominator > 1
        out.append(sh("new coefficients", f"Find\n\n∫ (√x ({p}x − {q}))/{r} dx\n\nwriting each term in simplest form.\n\n(4)", f"({fs(c1)})x^(5/2) − ({fs(c2)})x^(3/2) + c",
          ms(("M1", "Multiply out: ...x^(3/2) + ...x^(1/2)"), ("A1", f"({fs(F(p, r))})x^(3/2) − ({fs(F(q, r))})x^(1/2)"), ("dM1", "Increase a fractional power by one: x^(3/2) → x^(5/2) or x^(1/2) → x^(3/2)"), ("A1", f"({fs(c1)})x^(5/2) − ({fs(c2)})x^(3/2) + c", "Must include + c and simplest form")),
          [f"Integrand = ({fs(F(p, r))})x^(3/2) − ({fs(F(q, r))})x^(1/2)", f"∫ = ({fs(F(p, r))})(2/5)x^(5/2) − ({fs(F(q, r))})(2/3)x^(3/2) + c", f"= ({fs(c1)})x^(5/2) − ({fs(c2)})x^(3/2) + c"],
          ["Forgetting + c", "Multiplying by the new power instead of dividing", "Not simplifying the coefficients"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="integration (fractional powers)", method="Expand to powers of x, integrate term by term.", profile={"answer": "fraction coefficients, + c"}, gen=q01, orig="(4/15)x^(5/2) − (10/9)x^(3/2) + c")

# Q02 factor theorem with parameter a
Q02P = ((2, 3, -8, 6, F(1, 2)), (3, 4, -11, 7, F(2, 3)), (5, 7, -9, 3, F(3, 5)))
def q02_f(p, q, r, s): return f"{p}x³ + {q}x² − {-r}x + {s}a"
def q02a():
    out = []
    for p, q, r, s, a0 in Q02P:
        quad = f"{p}a² + {q}a − {-(r + s)}"; e = p*k**2 + q*k + (r + s); rts = sp.solve(e, k); assert [t for t in rts if t > 0] == [sp.Rational(a0.numerator, a0.denominator)]
        out.append(sh("new cubic", NOCALC + f"f(x) = {q02_f(p, q, r, s)}    x ∈ ℝ\n\nwhere a is a positive constant.\n\nGiven (x − a) is a factor of f(x),\n\n(a) show that\n\na({quad}) = 0\n\n(2)", f"a({quad}) = 0",
          ms(("M1", f"Attempt f(a) = 0: {p}a³ + {q}a² − {-r}a + {s}a = 0, and take out a factor of a"), ("A1*", f"a({quad}) = 0 with no errors")),
          [f"f(a) = {p}a³ + {q}a² − {-r}a + {s}a = 0", f"{p}a³ + {q}a² − {-(r + s)}a = 0", f"a({quad}) = 0"], ["Using f(−a) = 0", "Not combining the a terms"], cw="Show that"))
    return out
def q02b():
    out = []
    for p, q, r, s, a0 in Q02P:
        quad = f"{p}a² + {q}a − {-(r + s)}"; tgt = s*a0
        sols = sp.solve(p*x**3 + q*x**2 + r*x, x); irr = [t for t in sols if t != 0]; assert all(not t.is_rational for t in irr) and len(irr) == 2
        rs = sorted(irr, key=lambda t: float(t)); disc = q*q - 4*p*r; sd = sp.sqrt(disc); den = 2*p
        g = sp.gcd(sp.Integer(q), sp.Integer(den));
        form = f"x = (−{q} ± √{disc})/{den}"
        simp = sp.simplify((-q + sd)/den); fs_ = str(sp.nsimplify(simp))
        pq = f'(−{q} ± √{disc})/{den}' if sp.sqrt(disc) == sp.sqrt(sp.Integer(disc)) and 'sqrt(' + str(disc) + ')' == str(sp.sqrt(disc)) else f'(−{q // 2} ± √{disc // 4})/{den // 2}'
        out.append(sh("new cubic", NOCALC + f"f(x) = {q02_f(p, q, r, s)}    x ∈ ℝ\n\nwhere a is a positive constant.\n\nGiven (x − a) is a factor of f(x), a({quad}) = 0\n\n(b) Hence\n\n(i) find the value of a\n\n(ii) use algebra to find the exact solutions of the equation\n\nf(x) = {fs(tgt)}\n\n(4)",
          f"(i) a = {fs(a0)}; (ii) x = 0, x = {pq}",
          ms(("B1", f"a = {fs(a0)} only (a > 0)"), ("M1", f"Substitute a: {p}x³ + {q}x² − {-r}x + {fs(tgt)} = {fs(tgt)}, so {p}x³ + {q}x² − {-r}x = 0, and attempt to solve"), ("B1", "x = 0"), ("A1", f"x = (−{q} ± √{disc})/{den} oe (exact)")),
          [f"{quad} = 0 factorises; positive root a = {fs(a0)}", f"f(x) = {fs(tgt)} ⇒ x({p}x² + {q}x − {-r}) = 0", f"x = 0 or x = (−{q} ± √{disc})/{den}"],
          ["Dividing by x and losing x = 0", "Keeping the negative value of a", "Decimal answers instead of exact"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="algebra (factor theorem with a parameter)", method="f(a) = 0 and factor out a.", profile={"answer": "a(quadratic) = 0"}, gen=q02a, orig="a(4a² + 5a − 6) = 0")
U["Q02_U02"] = dict(type="algebra (solve cubic exactly)", method="Positive root for a; cubic reduces to x(quadratic) = 0; formula.", profile={"answer": "fraction a; 0 and surd roots"}, gen=q02b, orig="a = 3/4; x = 0, (−5 ± √185)/8")

# Q03 3D vectors
Q03P = (((6, 1, 2), (3, 2)), ((2, 7, 3), (4, 1)), ((3, 6, 1), (5, 3)))
def q03_vals(A, B):
    m2 = sum(t*t for t in A); b0 = B[0]**2 + B[1]**2; amin = math.isqrt(m2 - b0) + 1; return m2, b0, amin
def q03_stem(A, B):
    return f"Relative to a fixed origin O\n\n• the point A has position vector {A[0]}i + {A[1]}j + {A[2]}k\n\n• the point B has position vector {B[0]}i + {B[1]}j + ak\n\nwhere a is a positive integer.\n\n".replace(" 1j", " j").replace(" 1i", " i").replace("+ 1k", "+ k")
def q03a():
    out = []
    for A, B in Q03P:
        m2, b0, amin = q03_vals(A, B); assert not sp.sqrt(m2).is_rational and sp.sqrt(m2) == sp.sqrt(sp.Integer(m2)) and m2 != 38 and 'sqrt' in str(sp.sqrt(m2))
        sq = " + ".join(f"{t}²" for t in A)
        out.append(sh("new vectors", q03_stem(A, B) + f"(a) Show that |OA→| = √{m2}\n\n(1)", f"|OA→| = √{m2}", ms(("B1*", f"√({sq}) = √{m2}", "Must see how √" + str(m2) + " is found")), [f"|OA| = √({sq}) = √{m2}"], ["Adding the components without squaring"], cw="Show that"))
    return out
def q03b():
    out = []
    for A, B in Q03P:
        m2, b0, amin = q03_vals(A, B); assert amin != 5 and b0 + (amin - 1)**2 <= m2 < b0 + amin**2
        out.append(sh("new vectors", q03_stem(A, B) + f"|OA→| = √{m2}\n\n(b) Find the smallest value of a for which\n\n|OB→| > |OA→|\n\n(2)", f"a = {amin}",
          ms(("M1", f"|OB| = √({B[0]}² + {B[1]}² + a²) = √({b0} + a²) and test a positive integer, or solve {b0} + a² > {m2}"), ("A1cso", f"a = {amin}")),
          [f"{b0} + a² > {m2}", f"a² > {m2 - b0}", f"a = {amin - 1}: {b0 + (amin - 1)**2} (not enough); a = {amin}: {b0 + amin**2} > {m2}", f"a = {amin}"], ["Giving a non-integer value", f"Giving a = {amin - 1} (equality or less)"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="vectors (3D magnitude)", method="Pythagoras in 3D.", profile={"answer": "unsimplifiable surd"}, gen=q03a, orig="√38")
U["Q03_U02"] = dict(type="vectors (magnitude inequality)", method="Form inequality, smallest integer.", profile={"answer": "integer"}, gen=q03b, orig="5")

# Q04 small angle approx for stationary point; tangent at (0, c)
Q04P = ((3, F(2, 3), -2), (4, F(1, 3), 5), (1, F(1, 5), 4))
def q04_f(m, c): return f"{m if m != 1 else ''}x + {cf(c)}cos x".replace("(1/", "(1/")
def q04a():
    out = []
    for m, c, y0 in Q04P:
        al = sp.symbols('al'); e = m*al + sp.Rational(c.numerator, c.denominator)*(1 - al**2/2); rts = sp.solve(e, al)
        small = min(rts, key=lambda t: abs(float(t))); v = float(small); assert abs(v) < 0.6 and f"{v:.3f}" != "-0.243"
        qd = sp.Poly(sp.expand(-e*2/sp.Rational(c.numerator, c.denominator)), al).all_coeffs()
        out.append(sh("new derivative", NOCALC + f"The curve C has equation y = f(x) where x ∈ ℝ\n\nGiven that\n\n• f′(x) = {q04_f(m, c)}\n\n• the curve has a stationary point with x coordinate α\n\n• α is small\n\n(a) use the small angle approximation for cos x to estimate the value of α to 3 decimal places.\n\n(3)",
          f"α = {v:.3f}", ms(("M1", f"Substitute cos x ≈ 1 − x²/2: {m if m != 1 else ''}α + {cf(c)}(1 − α²/2) = 0"), ("dM1", f"Form a 3TQ, eg α² − {-qd[1]}α − {-qd[2]} = 0, and solve"), ("A1", f"α = {v:.3f} only", "The other root is not small")),
          [f"{m if m != 1 else ''}α + {cf(c)}(1 − α²/2) = 0", f"α² − {-qd[1]}α − {-qd[2]} = 0", f"α = {surdq(small)} = {v:.3f} (the other root is large)"], ["Using cos x ≈ 1", "Keeping both roots", "Using cos x ≈ 1 − x²"], cw="Use"))
    return out
def q04b():
    out = []
    for m, c, y0 in Q04P:
        ys = f"y = {cf(c)}x {'+' if y0 > 0 else '−'} {abs(y0)}"; assert c != F(1, 2)
        out.append(sh("new derivative and point", f"The curve C has equation y = f(x) where x ∈ ℝ\n\nf′(x) = {q04_f(m, c)}\n\nThe point P(0, {y0}) lies on C\n\n(b) Find the equation of the tangent to the curve at P, giving your answer in the form y = mx + c, where m and c are constants to be found.\n\n(2)",
          ys, ms(("M1", f"f′(0) = {cf(c)}cos 0 = {fs(c)} and use with (0, {y0})"), ("A1", ys)), [f"m = f′(0) = 0 + {fs(c)} × 1 = {fs(c)}", ys], ["Using cos 0 = 0", "Using the stationary point instead of P"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="trig (small angle approximation)", method="cos x ≈ 1 − x²/2, 3TQ, small root.", profile={"answer": "3 d.p. negative"}, gen=q04a, orig="−0.243")
U["Q04_U02"] = dict(type="differentiation (tangent)", method="Gradient f′(0); y = mx + c.", profile={"answer": "fraction gradient"}, gen=q04b, orig="y = (1/2)x + 3")

# Q05 trapezium rule with missing ordinates
Q05P = (((1, F(2, 10)), (8, F(124, 10), 15, F(176, 10), F(161, 10), F(113, 10))),
        ((0, F(4, 10)), (12, F(96, 10), 7, F(58, 10), F(64, 10), F(82, 10))),
        ((2, F(2, 10)), (4, F(75, 10), 13, F(142, 10), F(129, 10), F(96, 10))))
def q05_vals(x0, hh, ys):
    a, y1, b, y3, y4, y5 = ys; area = hh/2*(a + y5 + 2*(y1 + b + y3 + y4)); K = a + 2*b; tot = sum(ys); return area, K, tot
def q05_stem(x0, hh, ys):
    xs = [x0 + i*hh for i in range(6)]; a, y1, b, y3, y4, y5 = ys
    return ("A continuous curve has equation y = f(x).\n\nThe table shows corresponding values of x and y for this curve, where a and b are constants.\n\n"
            f"x: {' | '.join(dec(t) for t in xs)}\ny: a | {dec(y1)} | b | {dec(y3)} | {dec(y4)} | {dec(y5)}\n\n")
def q05a():
    out = []
    for (x0, hh), ys in Q05P:
        area, K, tot = q05_vals(x0, hh, ys); assert K != 51 and len(dec(area).split('.')[-1]) <= 2
        xe = x0 + 5*hh; a, y1, b, y3, y4, y5 = ys
        out.append(sh("new table", q05_stem(x0, hh, ys) + f"The trapezium rule is used, with all the y values in the table, to find an approximate area under the curve between x = {x0} and x = {dec(xe)}\n\nGiven that this area is {dec(area)}\n\n(a) show that a + 2b = {K}\n\n(3)", f"a + 2b = {K}",
          ms(("B1", f"h = {dec(hh)}"), ("M1", f"½ × {dec(hh)} × {{a + {dec(y5)} + 2({dec(y1)} + b + {dec(y3)} + {dec(y4)})}} = {dec(area)}"), ("A1*", f"a + 2b = {K} from correct working")),
          [f"h = {dec(hh)}", f"{dec(hh/2)}(a + {dec(y5)} + 2b + {dec(2*(y1 + y3 + y4))}) = {dec(area)}", f"a + 2b + {dec(y5 + 2*(y1 + y3 + y4))} = {dec(area/(hh/2))}", f"a + 2b = {K}"],
          ["Using h = 1/6 (counting ordinates not strips)", "Doubling the end ordinates"], cw="Show that"))
    return out
def q05b():
    out = []
    for (x0, hh), ys in Q05P:
        area, K, tot = q05_vals(x0, hh, ys); a, y1, b, y3, y4, y5 = ys; assert (a, b) != (5, 23); others = y1 + y3 + y4 + y5
        out.append(sh("new table", q05_stem(x0, hh, ys) + f"The trapezium rule gives a + 2b = {K}\n\nGiven also that the sum of all the y values in the table is {dec(tot)}\n\n(b) find the value of a and the value of b\n\n(3)", f"a = {a}, b = {b}",
          ms(("M1", f"a + {dec(y1)} + b + {dec(y3)} + {dec(y4)} + {dec(y5)} = {dec(tot)} ⇒ a + b = {a + b}, and solve with a + 2b = {K}"), ("A1", f"a = {a} or b = {b}"), ("A1", f"a = {a} and b = {b}")),
          [f"a + b = {dec(tot)} − {dec(others)} = {a + b}", f"Subtract from a + 2b = {K}: b = {b}", f"a = {a}"], ["Arithmetic slips with the decimals", "Solving the simultaneous equations the wrong way round"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="numerical methods (trapezium rule)", method="Trapezium rule with unknown ordinates.", profile={"givens": "1 d.p. y values, 2 d.p. area", "answer": "linear equation"}, gen=q05a, orig="a + 2b = 51")
U["Q05_U02"] = dict(type="algebra (simultaneous equations)", method="Sum gives a + b; solve.", profile={"answer": "integers"}, gen=q05b, orig="a = 5, b = 23")

# Q06 logs
Q06P = ((3, 9, "∛x", "1/3", "x³ + 9x²", "2a + b", "9 + 81/x", 2),
        (5, 25, "1/√x", "−1/2", "x⁴ + 25x³", "3a + b", "5 + 125/x", 1),
        (2, 4, "⁴√x", "1/4", "4x² + 16x", "2 + a + b", "16 + 64/x", 4))
def q06_stem(B, n):
    return f"a = log{B} x    b = log{B}(x + {n})\n\nExpress in terms of a and/or b\n\n"
def q06a():
    out = []
    for B, n, ra, ca, *_ in Q06P:
        ans = {"1/3": "(1/3)a", "−1/2": "−(1/2)a", "1/4": "(1/4)a"}[ca]
        out.append(sh("new base and root", q06_stem(B, n) + f"(a) log{B} {ra}\n\n(1)", ans, ms(("B1", f"{ans} oe")), [f"log{B} {ra} = {ca} log{B} x = {ans}"], ["Writing √a", "Sign error for a reciprocal"], cw="Express"))
    return out
def q06b():
    out = []
    for B, n, ra, ca, eb, ab, *_ in Q06P:
        fac = {"x³ + 9x²": "x²(x + 9)", "x⁴ + 25x³": "x³(x + 25)", "4x² + 16x": "4x(x + 4)"}[eb]
        out.append(sh("new expression", q06_stem(B, n) + f"(b) log{B}({eb})\n\n(2)", ab, ms(("M1", f"Factorise: log{B} {fac} and use the addition law"), ("A1", ab)),
          [f"{eb} = {fac}", f"log{B} {fac} = " + " + ".join(([f"log{B} 4"] if B == 2 else []) + (["2 log3 x"] if B == 3 else ["3 log5 x"] if B == 5 else [f"log{B} x"]) + [f"log{B}(x + {n})"]), ab], ["log(A × B) = log A × log B", "Not factorising first"], cw="Express"))
    return out
def q06c():
    out = []
    for B, n, ra, ca, eb, ab, ec, kk in Q06P:
        ans = f"{kk} + b − a"; assert ans != "3 + b − a"; lead = B**kk
        out.append(sh("new base and constant", q06_stem(B, n) + f"(c) log{B}({ec})\n\nGive your answer in simplest form.\n\n(3)", ans,
          ms(("B1", f"Single fraction: {lead}(x + {n})/x"), ("M1", f"Laws of logs with log{B} {lead} = {kk}: {kk} + log{B}(x + {n}) − log{B} x"), ("A1", ans)),
          [f"{ec} = {lead}(x + {n})/x", f"log{B} {lead} + log{B}(x + {n}) − log{B} x", ans], ["Splitting log of a sum into a sum of logs", f"Writing log{B} {lead} ≠ {kk}"], cw="Express"))
    return out
U["Q06_U01"] = dict(type="logarithms (power law)", method="Root as a power.", profile={"answer": "fraction × a"}, gen=q06a, orig="(1/2)a")
U["Q06_U02"] = dict(type="logarithms (product law)", method="Factorise, addition law.", profile={"answer": "a + b form"}, gen=q06b, orig="a + b")
U["Q06_U03"] = dict(type="logarithms (single fraction)", method="Single fraction, then laws.", profile={"answer": "n + b − a"}, gen=q06c, orig="3 + b − a")

# Q07 f(x) = p + √(x − q), g(x) = N/(x − p)
Q07P = ((2, 5, 8, 14, 0), (4, 1, 12, 26, 0), (5, 3, 20, 12, 0))
def q07_stem(p, q, N):
    return f"The function f is defined by\n\nf(x) = {p} + √(x − {q})    x ∈ ℝ, x > {q}\n\n"
def g_stem(p, N): return f"The function g is defined by\n\ng(x) = {N}/(x − {p})    x ∈ ℝ, x ≠ {p}\n\n"
def q07a():
    out = []
    for p, q, N, xv, _ in Q07P:
        out.append(sh("new function", q07_stem(p, q, N) + "(a) State the range of f\n\n(1)", f"f(x) > {p}", ms(("B1", f"f(x) > {p} oe", "Accept f > " + str(p))), [f"√(x − {q}) > 0 for x > {q}", f"so f(x) > {p}"], ["Using ≥", "Giving the domain"], cw="State"))
    return out
def q07b():
    out = []
    for p, q, N, xv, _ in Q07P:
        out.append(sh("new function", q07_stem(p, q, N) + "(b) Find f⁻¹\n\n(3)", f"f⁻¹(x) = (x − {p})² + {q}, x > {p}",
          ms(("M1", f"y = {p} + √(x − {q}) ⇒ x = (y − {p})² + {q}"), ("A1", f"f⁻¹(x) = (x − {p})² + {q}"), ("B1ft", f"x > {p}")), [f"√(x − {q}) = y − {p}", f"x = (y − {p})² + {q}", f"f⁻¹(x) = (x − {p})² + {q}, domain x > {p} (range of f)"], ["Forgetting the domain", f"Writing (x − {p}²) + {q}"], cw="Find"))
    return out
def q07c():
    out = []
    for p, q, N, xv, _ in Q07P:
        fx = p + sp.sqrt(xv - q); assert fx.is_integer; gv = F(N, int(fx) - p); assert gv != F(15, 2)
        out.append(sh("new functions", q07_stem(p, q, N) + g_stem(p, N) + f"(c) Find gf({xv})\n\n(2)", f"{fs(gv)}",
          ms(("M1", f"f({xv}) = {p} + √{xv - q} = {fx}, then g({fx})"), ("A1", f"{fs(gv)} oe")), [f"f({xv}) = {fx}", f"g({fx}) = {N}/({fx} − {p}) = {fs(gv)}"], ["Working out fg instead of gf"], cw="Find"))
    return out
def q07d():
    out = []
    for p, q, N, xv, _ in Q07P:
        a = sp.symbols('a', positive=True); sols = [s for s in sp.solve(sp.Eq((p + a)*(a - p), N), a) if s > p]; assert len(sols) == 1
        s0 = sols[0]; assert not s0.is_rational and s0.is_Mul and s0 != 2*sp.sqrt(6)
        out.append(sh("new functions", q07_stem(p, q, N) + g_stem(p, N) + f"(d) Find the exact value of the constant a for which\n\nf(a² + {q}) = g(a)\n\n(2)", f"a = {surdq(s0)}",
          ms(("M1", f"{p} + √(a²) = {N}/(a − {p}) ⇒ (a + {p})(a − {p}) = {N}, a quadratic in a"), ("A1", f"a = {surdq(s0)} only", "Reject the negative root")),
          [f"f(a² + {q}) = {p} + a (a > 0)", f"({p} + a)(a − {p}) = {N}", f"a² = {N + p*p}", f"a = {surdq(s0)}"], ["Keeping the negative root", "Writing √(a² + " + str(q) + ")"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="functions (range)", method="√ ≥ 0 shifted.", profile={"answer": "inequality"}, gen=q07a, orig="f(x) > 3")
U["Q07_U02"] = dict(type="functions (inverse)", method="Swap and rearrange; domain = range of f.", profile={"answer": "inverse with domain"}, gen=q07b, orig="(x − 3)² + 2, x > 3")
U["Q07_U03"] = dict(type="functions (composite)", method="Inner function first.", profile={"answer": "fraction"}, gen=q07c, orig="15/2")
U["Q07_U04"] = dict(type="functions (equation)", method="Difference of two squares; reject negative.", profile={"answer": "simplified surd"}, gen=q07d, orig="2√6")

# Q08 stage plan
Q08P = ((F(22, 10), F(22), 12, 29), (F(24, 10), F(336, 10), 18, 40), (F(25, 10), F(20), 10, 25))
def q08_vals(th, L, AG, T):
    r = L/th; ang = (math.pi - float(th))/2; OB = r + (T - L)/2; area = float(F(1, 2)*r*r*th) + 2*0.5*float(OB)*AG/2*math.sin(ang); return r, ang, OB, area
def q08_stem(th, L, AG, T):
    return ("[Figure 1: plan view of a stage. Back of stage AOG is a straight line with O its midpoint; triangles ABO and GFO either side of a sector OCDEO (centre O); B, C, D, E, F form the front of the stage; OCB and OEF are straight lines, so B lies on OC produced and F lies on OE produced.]\n\n"
            "Figure 1 shows the plan view of a stage.\n\nThe plan view shows two congruent triangles ABO and GFO joined to a sector OCDEO of a circle, centre O, where\n\n"
            f"• angle COE = {dec(th)} radians\n\n• arc length CDE = {dec(L)} m\n\n• AOG is a straight line of length {AG} m\n\n")
def q08a():
    out = []
    for prm in Q08P:
        r, ang, OB, area = q08_vals(*prm); assert is_int(r) and r != 12
        out.append(sh("new angle and arc", q08_stem(*prm) + f"(a) Show that OC = {r} m.\n\n(2)", f"OC = {r} m", ms(("M1", f"OC × {dec(prm[0])} = {dec(prm[1])}"), ("A1*", f"OC = {r} m")), [f"l = rθ ⇒ r = {dec(prm[1])}/{dec(prm[0])} = {r}"], ["Using degrees", "Using area formula"], cw="Show that"))
    return out
def q08b():
    out = []
    for prm in Q08P:
        r, ang, OB, area = q08_vals(*prm); assert f"{ang:.3f}" != "0.421"
        out.append(sh("new angle", q08_stem(*prm) + f"(b) Show that the size of angle AOB is {ang:.3f} radians correct to 3 decimal places.\n\n(2)", f"angle AOB = {ang:.3f} rad",
          ms(("M1", f"2 × AOB = π − {dec(prm[0])}"), ("A1*", f"AOB = (π − {dec(prm[0])})/2 = {ang:.4f}… = {ang:.3f}")), [f"Angles on a straight line: 2∠AOB + {dec(prm[0])} = π", f"∠AOB = {ang:.5f} = {ang:.3f}"], ["Using 180 instead of π", "Forgetting to halve"], cw="Show that"))
    return out
def q08c():
    out = []
    for th, L, AG, T in Q08P:
        r, ang, OB, area = q08_vals(th, L, AG, T); assert round(area) != 214
        sec = float(F(1, 2)*r*r*th); tri = 0.5*float(OB)*AG/2*math.sin(ang)
        out.append(sh("new stage", q08_stem(th, L, AG, T) + f"OC = {r} m and angle AOB = {ang:.3f} radians to 3 decimal places.\n\nGiven that the total length of the front of the stage, BCDEF, is {T} m,\n\n(c) find the total area of the stage, giving your answer to the nearest square metre.\n\n(6)", f"{round(area)} m²",
          ms(("M1", f"Sector area = ½ × {r}² × {dec(th)}"), ("A1", f"= {dec(F(1, 2)*r*r*th)} (m²)"), ("B1", f"OB = {r} + ({T} − {dec(L)})/2 = {dec(OB)} m"), ("M1", f"Triangle area = ½ × {dec(OB)} × {fs(F(AG, 2)) if AG % 2 == 0 else dec(F(AG, 2))} × sin {ang:.3f} (= {tri:.1f})"), ("dM1", f"Total = {dec(F(1, 2)*r*r*th)} + 2 × {tri:.1f}"), ("A1", f"awrt {round(area)} (m²)")),
          [f"Sector = {dec(F(1, 2)*r*r*th)}", f"BC = ({T} − {dec(L)})/2 = {dec((T - L)/2)}, OB = {dec(OB)}", f"OA = {dec(F(AG, 2))}", f"Each triangle = ½ × {dec(OB)} × {dec(F(AG, 2))} × sin {ang:.3f} = {tri:.2f}", f"Total = {sec + 2*tri:.2f} ≈ {round(area)}"],
          ["Using OB = OC", "Only one triangle", "Calculator in degrees"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="radians (arc length)", method="l = rθ.", profile={"answer": "integer"}, gen=q08a, orig="12")
U["Q08_U02"] = dict(type="radians (angles on a line)", method="(π − θ)/2.", profile={"answer": "3 d.p."}, gen=q08b, orig="0.421")
U["Q08_U03"] = dict(type="radians (sector + triangle area)", method="Sector ½r²θ + 2 × ½ab sin C.", profile={"answer": "nearest integer"}, gen=q08c, orig="214")

# Q09 geometric sequence in k
Q09P = ((2, 1, 6, 2, 12), (2, 5, 10, 2, 13), (2, 7, 11, 2, 12))
def q09_vals(A, B, C, D, E):
    e = sp.expand((C - D*k)**2 - (A*k + B)*(k + E)); P_ = sp.Poly(e, k); co = [int(c) for c in P_.all_coeffs()]
    g_ = math.gcd(*co); co = [c//g_ for c in co]
    rts = sp.solve(e, k); info = [(r, sp.Rational(C - D*r, A*r + B)) for r in rts]; conv = [t for t in info if abs(t[1]) < 1][0]
    S = (A*conv[0] + B)/(1 - conv[1]); return co, info, conv, S
def q09_terms(A, B, C, D, E): return f"{A}k + {B}    {C} − {D}k    k + {E}"
def eqs(co): return f"{co[0]}k² − {-co[1]}k + {co[2]} = 0" if co[2] > 0 else f"{co[0]}k² − {-co[1]}k − {-co[2]} = 0"
def q09a():
    out = []
    for prm in Q09P:
        co, info, conv, S = q09_vals(*prm); A, B, C, D, E = prm; assert co != [3, -62, 40]
        out.append(sh("new terms", f"The first three terms of a geometric sequence are\n\n{q09_terms(*prm)}\n\nwhere k is a constant.\n\n(a) Show that k satisfies the equation\n\n{eqs(co)}\n\n(2)", eqs(co),
          ms(("M1", f"({C} − {D}k)/({A}k + {B}) = (k + {E})/({C} − {D}k) or ({C} − {D}k)² = ({A}k + {B})(k + {E})"), ("A1*", eqs(co))), [f"({C} − {D}k)² = ({A}k + {B})(k + {E})", f"Expand and collect: {eqs(co)}"], ["Using a common difference", "Expansion sign errors"], cw="Show that"))
    return out
def q09b():
    out = []
    for prm in Q09P:
        co, info, conv, S = q09_vals(*prm); A, B, C, D, E = prm; other = [t for t in info if t is not conv][0] if info[0] is not conv else info[1]
        assert S != sp.Rational(256, 7) and abs(other[1]) > 1
        out.append(sh("new terms", f"The first three terms of a geometric sequence are\n\n{q09_terms(*prm)}\n\nwhere k is a constant and k satisfies {eqs(co)}\n\nGiven that the sequence converges,\n\n(b) (i) find the value of k, giving a reason for your answer,\n\n(ii) find the value of S∞\n\n(5)",
          f"(i) k = {conv[0]} (k = {other[0]} gives r = {other[1]}, |r| > 1); (ii) S∞ = {conv[0]*A + B}/(1 − ({conv[1]})) = {S}",
          ms(("M1", f"Solve: k = {other[0]} or k = {conv[0]}"), ("M1", "Find r for at least one value"), ("A1", f"k = {conv[0]} with reason: r = {conv[1]}, |r| < 1 (k = {other[0]} gives r = {other[1]})"), ("M1", "S∞ = a/(1 − r) with their a and r, |r| < 1"), ("A1", f"S∞ = {S}")),
          [f"k = {other[0]}: r = {other[1]} (diverges)", f"k = {conv[0]}: terms {A*conv[0] + B}, {C - D*conv[0]}, {conv[0] + E}; r = {conv[1]}", f"S∞ = {A*conv[0] + B}/(1 + {abs(conv[1])}) = {S}"],
          ["Choosing the k with |r| > 1", "Sign error in 1 − r with negative r"], cw="Find"))
    return out
U["Q09_U01"] = dict(type="sequences (geometric: form equation)", method="Common ratio equal.", profile={"answer": "quadratic in k"}, gen=q09a, orig="3k² − 62k + 40 = 0")
U["Q09_U02"] = dict(type="sequences (geometric: convergence, S∞)", method="|r| < 1; a/(1 − r).", profile={"answer": "integer k; fraction S∞"}, gen=q09b, orig="k = 20, S∞ = 256/7")

# Q10 circle with parameter, line intersects twice
Q10P = ((2, 2, 5, 2, -1), (2, 2, 3, 2, -2), (6, 2, 9, 1, -3))   # x² + y² + 2p kx − 2q ky + c = 0 ; line y = m x + n
def q10_eq(p2, q2, c):
    return f"x² + y² + {p2}kx − {q2}ky + {c} = 0".replace(" 1kx", " kx").replace(" 1ky", " ky")
def q10_vals(p2, q2, c, m, n):
    X = sp.symbols('X'); e = sp.expand(X**2 + (m*X + n)**2 + p2*k*X - q2*k*(m*X + n) + c); P_ = sp.Poly(e, X); a2, b2, c2 = P_.all_coeffs()
    D = sp.expand(b2**2 - 4*a2*c2); rts = sp.solve(D, k); return e, D, rts
def q10a():
    out = []
    for p2, q2, c, m, n in Q10P:
        cx, cy = sp.Rational(-p2, 2), sp.Rational(q2, 2); r2 = sp.expand((cx*k)**2 + (cy*k)**2 - c)
        cen = f"({ss(cx*k)}, {ss(cy*k)})"; rad = f"√({ss(r2)})"
        out.append(sh("new circle", f"A circle C has equation\n\n{q10_eq(p2, q2, c)}\n\nwhere k is a constant.\n\n(a) Find in terms of k,\n\n(i) the coordinates of the centre of C\n\n(ii) the radius of C\n\n(3)", f"(i) {cen}; (ii) {rad}",
          ms(("M1", f"Complete the square: (x ± ...k)² + (y ± ...k)² = ..."), ("A1", f"Centre {cen}"), ("A1", f"Radius {rad}")), [f"(x + {ss(-cx*k)})² + (y − {ss(cy*k)})² = {ss(r2)}", f"Centre {cen}, radius {rad}"], ["Sign of the centre coordinates", "Forgetting to subtract the constant"], cw="Find"))
    return out
def q10b():
    out = []
    for p2, q2, c, m, n in Q10P:
        e, D, rts = q10_vals(p2, q2, c, m, n); lo, hi = sorted(rts, key=float); assert all(not t.is_rational for t in rts)
        assert sp.Poly(D, k).LC() > 0
        # radius must be real outside (lo, hi)
        r2 = sp.Rational(p2*p2 + q2*q2, 4)*k**2 - c; assert r2.subs(k, lo) > 0 and r2.subs(k, hi) > 0
        ln = f"y = {m if m != 1 else ''}x {'+' if n > 0 else '−'} {abs(n)}"
        Dn = sp.Poly(D, k).all_coeffs(); g_ = math.gcd(*[int(t) for t in Dn]); Ds = sp.expand(D/g_)
        out.append(sh("new circle and line", f"A circle C has equation\n\n{q10_eq(p2, q2, c)}\n\nwhere k is a constant.\n\nThe line with equation {ln} intersects C at 2 distinct points.\n\n(b) Find the range of possible values of k.\n\n(6)",
          f"k < {pmf(lo, hi)[0]} or k > {pmf(lo, hi)[1]}",
          ms(("M1", f"Substitute {ln} into C"), ("A1", f"Correct 3TQ in x: {ss(sp.collect(e, sp.symbols('X'))).replace('X', 'x')} = 0"), ("dM1", "Use b² − 4ac > 0"), ("A1", f"{ss(Ds)} > 0 oe"), ("M1", "Solve the quadratic and choose the outside region"), ("A1", f"k < {pmf(lo, hi)[0]}, k > {pmf(lo, hi)[1]}")),
          [f"Substitute: {ss(sp.collect(e, sp.symbols('X'))).replace('X', 'x')} = 0", f"Discriminant > 0: {ss(Ds)} > 0", f"Critical values k = {pmf(lo, hi)[0]}, {pmf(lo, hi)[1]}", "Outside region"],
          ["Choosing the inside region", "Using ≥ 0", "Errors expanding (mx + n)²"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="circles (centre and radius)", method="Complete the square.", profile={"answer": "in terms of k"}, gen=q10a, orig="(−3k, k); √(10k² − 7)")
U["Q10_U02"] = dict(type="circles (line intersects twice)", method="Substitute, discriminant > 0, outside region.", profile={"answer": "surd bounds"}, gen=q10b, orig="k < 7 − √85, k > 7 + √85")

# Q11 log-linear model
Q11P = (("house", "years", (0, 5), (10, F(513, 100)), 20, 240000, "year"), ("car", "years", (0, 4), (5, F(382, 100)), 10, 4400, "year"), ("pair of headphones", "months", (0, 2), (4, F(194, 100)), 24, 45, "month"))
def q11_vals(p0, p1, T, actual):
    a = 10**p0[1]; m = (float(p1[1]) - p0[1])/p1[0]; b = 10**m; V = a*b**T; return a, m, b, V
def q11_stem(item, unit, p0, p1):
    return (f"[Figure 2: a straight line graph of log₁₀ V against t through (0, {p0[1]}) and ({p1[0]}, {dec(p1[1])})]\n\nThe value, V pounds, of a {item}, t {unit} after it was bought, is modelled by\n\nV = abᵗ\n\nwhere a and b are constants.\n\nFigure 2 shows the linear relationship between log₁₀ V and t.\n\n"
            f"The line passes through the points (0, {p0[1]}) and ({p1[0]}, {dec(p1[1])}) as shown.\n\nUsing these points,\n\n")
def q11a():
    out = []
    for item, unit, p0, p1, T, act, per in Q11P:
        a, *_ = q11_vals(p0, p1, T, act); assert a != 1000
        out.append(sh("new item and line", q11_stem(item, unit, p0, p1) + f"(a) find the initial value of the {item},\n\n(2)", f"£{a:,}", ms(("M1", f"log₁₀ a = {p0[1]} or V = 10^{p0[1]} at t = 0"), ("A1", f"£{a:,}")), [f"t = 0: log₁₀ V = {p0[1]}", f"V = 10^{p0[1]} = {a:,}"], ["Giving £" + str(p0[1]), "Using ln instead of log₁₀"], cw="Find"))
    return out
def q11b():
    out = []
    for item, unit, p0, p1, T, act, per in Q11P:
        a, m, b, V = q11_vals(p0, p1, T, act); bs = sf(b); assert bs != "0.953"
        rel = abs(V - act)/act < 0.1; tt = f"{T} {unit}" if unit == "months" else f"{T} years"
        verdict = (f"Reliable: the model gives £{V:,.0f}, close to £{act:,}" if rel else f"Not reliable: the model gives £{V:,.0f}, a long way from £{act:,}")
        out.append(sh("new data" + ("; verdict flipped to not reliable" if not rel else ""), q11_stem(item, unit, p0, p1) + f"(b) find a complete equation for V in terms of t, giving the exact value of a and giving the value of b to 3 significant figures.\n\n(3)\n\nExactly {tt} after it was bought, the value of the {item} was £{act:,}\n\n(c) Use this information to evaluate the reliability of the model.\n\n(2)",
          f"(b) V = {a:,} × {bs}ᵗ; (c) {verdict}",
          ms(("M1", f"Gradient = ({dec(p1[1])} − {p0[1]})/{p1[0]} = {m:g}, so log₁₀ b = {m:g}"), ("M1", f"b = 10^{m:g}"), ("A1", f"V = {a:,} × {bs}ᵗ"), ("M1", f"Substitute t = {T}: V = {V:,.0f}", f"Accept £{a*float(bs)**T:,.0f} from the rounded b = {bs}"), ("A1", f"{'Reliable' if rel else 'Not reliable'}, comparing £{V:,.0f} with £{act:,}")),
          [f"log₁₀ V = {p0[1]} {'+' if m > 0 else '−'} {abs(m):g}t", f"b = 10^{m:g} = {bs}", f"t = {T}: V = {a:,} × {bs}^{T} ≈ {V:,.0f}", verdict],
          ["Using the gradient as b", "Comparing without calculating the model value", "Using t in years when the model is in months"], cw="Find; Evaluate"))
    return out
U["Q11_U01"] = dict(type="exponentials (log graph intercept)", method="a = 10^intercept.", profile={"answer": "power of 10"}, gen=q11a, orig="£1000")
U["Q11_U02"] = dict(type="exponentials (fit and evaluate model)", method="Gradient = log b; substitute; compare.", profile={"answer": "model + verdict"}, gen=q11b, orig="V = 1000 × 0.953ᵗ; reliable")

# Q12 first principles (trig)
Q12P = (("cos x", "−sin x", (0, 1)), ("2 sin x + cos x", "2 cos x − sin x", (2, 1)), ("sin x − 3 cos x", "cos x + 3 sin x", (1, -3)))
def q12():
    out = []
    for f_, d, (A, B) in Q12P:
        expr = A*sp.sin(x) + B*sp.cos(x); dd = sp.diff(expr, x); assert sp.simplify(dd - (A*sp.cos(x) - B*sp.sin(x))) == 0 and d == {(0, 1): "−sin x", (2, 1): "2 cos x − sin x", (1, -3): "cos x + 3 sin x"}[(A, B)]
        out.append(sh("new function", f"y = {f_}\n\nwhere x is measured in radians.\n\nUse differentiation from first principles to show that\n\ndy/dx = {d}\n\nYou may\n• use without proof the formulae for sin(A ± B) and cos(A ± B)\n• assume that as h → 0, (sin h)/h → 1 and (cos h − 1)/h → 0\n\n(5)", f"dy/dx = {d}",
          ms(("B1", f"Uses f(x + h) for y = {f_}, eg {f_.replace('x', '(x + h)')}"), ("M1", "Uses the compound angle formula(e) to expand"), ("dM1", "Gradient of chord: [f(x + h) − f(x)]/h, grouped into (sin h)/h and (cos h − 1)/h terms"), ("A1", "Correct expression after grouping"), ("A1*", f"Uses the limits as h → 0 to reach dy/dx = {d}", "Must state h → 0")),
          [f"f(x + h) − f(x) for f(x) = {f_}", "Expand with compound angle formulae", "Group: (...)(cos h − 1)/h + (...)(sin h)/h", f"As h → 0: dy/dx = {d}"],
          ["Not mentioning h → 0", "Sign error in cos(x + h) = cos x cos h − sin x sin h", "Quoting the result instead of proving it"], cw="Show that"))
    return out
U["Q12_U01"] = dict(type="differentiation (first principles, trig)", method="Compound angles, group, standard limits.", profile={"answer": "given derivative"}, gen=q12, orig="cos x")

# Q13 roller coaster
Q13P = ((57, 3, 15, 3), (40, 4, 10, 2), (70, 6, 20, 4))   # max, start height, time of max, ride minutes
def q13_stem(M, h0, T0):
    return (f"On a roller coaster ride, passengers travel in carriages around a track.\n\nOn the ride, carriages complete multiple circuits of the track such that\n\n• the maximum vertical height of a carriage above the ground is {M} m\n\n• a carriage starts a circuit at a vertical height of {h0} m above the ground\n\n• the ground is horizontal\n\n"
            f"The vertical height, H m, of a carriage above the ground, t seconds after the carriage starts the first circuit, is modelled by the equation\n\nH = a − b(t − {T0})²\n\nwhere a and b are positive constants.\n\n")
def q13a():
    out = []
    for M, h0, T0, mins in Q13P:
        b = F(M - h0, T0*T0); assert terminates(b) and b != F(145, 1000) and h0 != 2
        out.append(sh("new heights and time", q13_stem(M, h0, T0) + "(a) Find a complete equation for the model.\n\n(3)\n\n(b) Use the model to determine the height of the carriage above the ground when t = " + str(2*T0) + "\n\n(1)",
          f"(a) H = {M} − {dec(b)}(t − {T0})²; (b) {h0} m", ms(("B1", f"a = {M}"), ("M1", f"Use (0, {h0}): {h0} = {M} − b({T0})²"), ("A1", f"H = {M} − {dec(b)}(t − {T0})²"), ("B1", f"(b) {h0} m")),
          [f"Maximum {M} at t = {T0}: a = {M}", f"{h0} = {M} − {T0*T0}b ⇒ b = {dec(b)}", f"t = {2*T0}: H = {M} − {dec(b)} × {T0*T0} = {h0}"], ["Using a = start height", "Arithmetic with b"], cw="Find; Use"))
    return out
def q13b():
    out = []
    for M, h0, T0, mins in Q13P:
        amp = F(M - h0, 2); beta = F(M + h0, 2); kk = F(180, T0); assert is_int(amp) and (amp, beta) != (29, 31)
        out.append(sh("new heights and time", q13_stem(M, h0, T0) + f"In an alternative model, the vertical height, H m, of a carriage above the ground, t seconds after the carriage starts the first circuit, is given by\n\nH = {amp} cos({dec(kk)}t + α)° + β    0 ≤ α < 360°\n\nwhere α and β are constants.\n\n(c) Find a complete equation for the alternative model.\n\n(2)",
          f"H = {amp} cos({dec(kk)}t + 180)° + {beta}", ms(("B1", f"β = {beta} (or α = 180)"), ("B1", f"H = {amp} cos({dec(kk)}t + 180)° + {beta}")), [f"Max {M} = {amp} + β ⇒ β = {beta}", f"t = 0: {h0} = {amp} cos α + {beta} ⇒ cos α = −1 ⇒ α = 180"], ["α = 0", f"β = {M}"], cw="Find"))
    return out
def q13c():
    out = []
    for M, h0, T0, mins in Q13P:
        a = f"The carriage completes several circuits in {mins} minutes; the cosine model repeats every {2*T0} s, but the quadratic model has only one maximum and its height falls below the ground soon after t = {2*T0} s"
        out.append(sh("new ride length", q13_stem(M, h0, T0) + f"In an alternative model the height is given by a periodic (cosine) function.\n\nGiven that the carriage moves continuously for {mins} minutes,\n\n(d) give a reason why the alternative model would be more appropriate.\n\n(1)", a,
          ms(("B1", "The alternative model is periodic so models repeated circuits, or the quadratic gives negative heights / only one circuit")), ["Think about what happens after one circuit"], ["Saying it is more accurate with no reason"], cw="Give"))
    return out
U["Q13_U01"] = dict(type="modelling (quadratic)", method="Vertex form; use start point.", profile={"answer": "decimal b; integer height"}, gen=q13a, orig="H = 60 − 0.145(t − 20)²; 2 m")
U["Q13_U02"] = dict(type="modelling (trig model)", method="Amplitude and midline; phase from start.", profile={"answer": "α = 180, integer β"}, gen=q13b, orig="H = 29 cos(9t + 180)° + 31")
U["Q13_U03"] = dict(type="modelling (evaluate)", method="Periodic vs quadratic.", profile={"answer": "reason"}, gen=q13c, orig="periodic")

# Q14 proof parity
Q14P = (("(n + 3)³ − n³", "odd", "9n² + 27n + 27 = 9n(n + 3) + 27", "n(n + 3) is even (one of n, n + 3 is even), so 9n(n + 3) is even and adding 27 gives odd"),
        ("(n + 1)³ + n³", "odd", "2n³ + 3n² + 3n + 1 = 2n³ + 3n(n + 1) + 1", "2n³ is even and n(n + 1) is even, so even + even + 1 is odd"),
        ("(n + 2)³ − n³", "even", "6n² + 12n + 8 = 2(3n² + 6n + 4)", "it is 2 × an integer, so it is even"))
def q14():
    out = []
    for e, oe, ex, why in Q14P:
        out.append(sh("new expression" + (" (flipped to even)" if oe == "even" else ""), f"Prove, using algebra, that\n\n{e}\n\nis {oe} for all n ∈ ℕ\n\n(4)", f"{ex}; {why}",
          ms(("M1", f"Expand and simplify: {ex.split(' = ')[0]}"), ("M1", "Consider n even and n odd, or factorise to show the structure"), ("A1", ex), ("A1", f"Full conclusion: {why}, so {e} is {oe}")),
          [f"Expand: {ex}", why], ["Checking a few values instead of proving", "Expanding (n + k)³ incorrectly"], cw="Prove"))
    return out
U["Q14_U01"] = dict(type="proof (parity)", method="Expand; factorise/consider cases; conclude.", profile={"answer": "proof"}, gen=q14, orig="odd")

# Q15 f(x) = Kx eˣ/√(e³ˣ − c); iteration
Q15P = ((5, 3, 1), (3, 4, 1), (4, 5, F(3, 2)))
def q15_h(c):
    return lambda t: (2*math.exp(3*t) - 2*c)/(math.exp(3*t) + 2*c)
def q15_roots(c):
    from scipy.optimize import brentq
    hh = q15_h(c); lo = math.log(c)/3 + 1e-6; xs = [lo + i*0.001 for i in range(3000)]; r = []
    for a_, b_ in zip(xs, xs[1:]):
        if (a_ - hh(a_))*(b_ - hh(b_)) < 0: r.append(brentq(lambda t: t - hh(t), a_, b_, xtol=1e-12))
    return r
def q15_stem(K, c):
    return f"A curve has equation y = f(x), where\n\nf(x) = {K}xeˣ / √(e³ˣ − {c})    x > (1/3) ln {c}\n\n"
def it_s(c): return f"(2e³ˣ − {2*c})/(e³ˣ + {2*c})"
def q15a():
    out = []
    for K, c, x1 in Q15P:
        X = sp.symbols('X'); f = K*X*sp.exp(X)/sp.sqrt(sp.exp(3*X) - c); tgt = K*sp.exp(X)*(sp.exp(3*X)*(2 - X) - 2*c*X - 2*c)/(2*(sp.exp(3*X) - c)**sp.Rational(3, 2))
        assert abs(float((sp.diff(f, X) - tgt).subs(X, 1.3))) < 1e-9 and c != 2
        out.append(sh("new constants", q15_stem(K, c) + f"(a) Show that\n\nf′(x) = {K}eˣ(e³ˣ(2 − x) + Ax + B) / (2(e³ˣ − {c})^(3/2))\n\nwhere A and B are constants to be found.\n\n(5)\n\n(b) Hence show that the x coordinates of the turning points of the curve are solutions of the equation\n\nx = {it_s(c)}\n\n(2)",
          f"A = {-2*c}, B = {-2*c}; turning points where e³ˣ(2 − x) − {2*c}x − {2*c} = 0, ie x = {it_s(c)}",
          ms(("M1", f"Product rule on {K}xeˣ: {K}(xeˣ + eˣ)"), ("A1", "Correct"), ("B1", f"d/dx (e³ˣ − {c})^(1/2) = (3/2)e³ˣ(e³ˣ − {c})^(−1/2)"), ("dM1", "Quotient (or product) rule with all parts"), ("A1", f"A = {-2*c}, B = {-2*c}"),
             ("M1", f"(b) Set e³ˣ(2 − x) − {2*c}x − {2*c} = 0 and collect x terms"), ("A1*", f"x = {it_s(c)}")),
          [f"f′ = {K}eˣ[2(1 + x)(e³ˣ − {c}) − 3xe³ˣ] / (2(e³ˣ − {c})^(3/2))", f"Numerator bracket: e³ˣ(2 − x) − {2*c}x − {2*c}", f"2e³ˣ − {2*c} = x(e³ˣ + {2*c}) ⇒ x = {it_s(c)}"],
          ["Missing the chain rule factor 3", "Sign errors collecting x terms"], cw="Show that"))
    return out
def q15c():
    out = []
    for K, c, x1 in Q15P:
        hh = q15_h(c); x2 = hh(float(x1)); v = float(x1)
        for _ in range(200): v = hh(v)
        al, be = q15_roots(c); assert abs(v - be) < 1e-9 and f"{x2:.3f}" != "1.502" and abs(be*1000 - round(be*1000) ) < 0.45
        out.append(sh("new constant and start", q15_stem(K, c) + f"The equation x = {it_s(c)} has two positive roots α and β where β > α\n\nA student uses the iteration formula\n\nxₙ₊₁ = (2e^(3xₙ) − {2*c})/(e^(3xₙ) + {2*c})\n\nUse the iteration formula with x₁ = {dec(x1)}, to find, to 3 decimal places,\n\n(d) (i) the value of x₂\n\n(ii) the value of β\n\n(3)",
          f"(i) x₂ = {x2:.3f}; (ii) β = {be:.3f}", ms(("M1", f"Substitute {dec(x1)} into the formula"), ("A1", f"x₂ = awrt {x2:.3f}"), ("dB1", f"β = {be:.3f}")), [f"x₂ = (2e^{dec(3*x1)} − {2*c})/(e^{dec(3*x1)} + {2*c}) = {x2:.5f}", f"Iterate until stable: β = {be:.3f}"], ["Calculator in degrees mode irrelevant, but rounding too early", "Stopping after x₃"], cw="Find"))
    return out
def q15e():
    out = []
    for K, c, x1 in Q15P:
        al, be = q15_roots(c); a3_ = round(al, 3); assert abs(al - a3_) < 0.0004 and f"{a3_:.3f}" != "0.432"
        hh = q15_h(c); L, R = a3_ - 0.0005, a3_ + 0.0005; gL, gR = L - hh(L), R - hh(R); assert gL*gR < 0
        out.append(sh("new constant", q15_stem(K, c) + f"The equation x = {it_s(c)} has two positive roots α and β where β > α\n\nUsing a suitable interval and a suitable function that should be stated\n\n(e) show that α = {a3_:.3f} to 3 decimal places.\n\n(2)",
          f"g(x) = x − {it_s(c)}: g({L:.4f}) = {gL:.3g}, g({R:.4f}) = {gR:.3g}; sign change and g continuous, so α = {a3_:.3f}",
          ms(("M1", f"Choose [{L:.4f}, {R:.4f}] and a suitable function, eg g(x) = x − {it_s(c)}, and evaluate both"), ("A1cao", f"Both values correct to 1 s.f. ({gL:.1g}, {gR:.1g}), sign change, continuous, conclusion")),
          [f"g({L:.4f}) = {gL:.4g}", f"g({R:.4f}) = {gR:.4g}", "Sign change and g is continuous, so the root is in the interval", f"α = {a3_:.3f} to 3 d.p."], ["Using an interval that is too wide", "No conclusion"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="differentiation (quotient/product rule, exponentials)", method="Product + chain rule; set numerator = 0; rearrange.", profile={"answer": "constants and given equation"}, gen=q15a, orig="A = −4, B = −4")
SKIP["Q15_U02"] = "Drawing a staircase diagram on a supplied printed graph: a text shadow cannot give the diagram to draw on."
U["Q15_U03"] = dict(type="numerical methods (fixed point iteration)", method="Substitute, iterate.", profile={"answer": "3 d.p."}, gen=q15c, orig="x₂ = 1.502, β = 1.968")
U["Q15_U04"] = dict(type="numerical methods (sign change)", method="Interval ±0.0005, sign change, continuity.", profile={"answer": "verification"}, gen=q15e, orig="α = 0.432")

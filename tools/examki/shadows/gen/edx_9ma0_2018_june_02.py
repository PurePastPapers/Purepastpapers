"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2018 Paper 2 (Pure 2). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2018_JUNE_02"
U = {}; SKIP = {}
th = sp.symbols("theta")

# Q01 g(x) = (ax + b)/(x − c), x ≥ d
Q01P = ((3, 1, 2, 5), (4, 3, 1, 3), (2, 7, 4, 6))
def g01(a, b, c, X): return F(a * X + b, 1) / (X - c)
def q01_stem(a, b, c, d): return f"g(x) = ({a}x + {b})/(x − {c}),   x ≥ {d}\n\n"
def q01a():
    out = []
    for a, b, c, d in Q01P:
        g1 = g01(a, b, c, F(d)); g2 = g01(a, b, c, g1); assert g1.denominator > 1 and g2.denominator > 1
        out.append(sh("new function", q01_stem(a, b, c, d) + f"(a) Find gg({d}).\n\n(2)", fs(g2),
          ms(("M1", f"Substitutes x = {d} into g(x) to get g({d}) = {fs(g1)} and substitutes this into g"), ("A1", f"gg({d}) = {fs(g2)} or awrt {float(g2):.3g}")),
          [f"g({d}) = {fs(g1)}", f"g({fs(g1)}) = {fs(g2)}"], ["Squaring g(5) or multiplying g by itself", "Arithmetic slips with the fraction"], cw="Find"))
    return out
def q01b():
    out = []
    for a, b, c, d in Q01P:
        g1 = g01(a, b, c, F(d)); assert a * c + b > 0
        out.append(sh("new function", q01_stem(a, b, c, d) + "(b) State the range of g.\n\n(1)", f"{a} < g(x) ≤ {fs(g1)}",
          ms(("B1", f"{a} < y ≤ {fs(g1)} o.e. (eg {a} < g ≤ {fs(g1)}, ({a}, {fs(g1)}])")), [f"g is decreasing for x ≥ {d}", f"g({d}) = {fs(g1)}; g → {a} as x → ∞"], ["Using ≤ at the asymptote", "Giving the domain"], cw="State"))
    return out
def q01c():
    out = []
    for a, b, c, d in Q01P:
        g1 = g01(a, b, c, F(d)); X = sp.symbols('X')
        inv = (c * X + b) / (X - a); assert sp.simplify(((a * inv + b) / (inv - c)) - X) == 0
        out.append(sh("new function", q01_stem(a, b, c, d) + "(c) Find g⁻¹(x), stating its domain.\n\n(3)", f"g⁻¹(x) = ({c if c != 1 else ''}x + {b})/(x − {a}),  {a} < x ≤ {fs(g1)}",
          ms(("M1", f"Attempts to make x (or a swapped y) the subject: y(x − {c}) = {a}x + {b} ⇒ yx − {a}x = {c}y + {b}"), ("M1", f"Factorises and divides: x = ({c}y + {b})/(y − {a})"), ("A1ft", f"g⁻¹(x) = ({c if c != 1 else ''}x + {b})/(x − {a}), {a} < x ≤ {fs(g1)} (ft their range in (b))")),
          ["Write y = g(x) and rearrange", "Swap x and y", "Domain of g⁻¹ = range of g"], ["Domain not given in terms of x", "Sign errors when collecting x terms"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="functions (composite)", method="Evaluate g twice.", profile={"answer": "non-integer fraction"}, gen=q01a, orig="40/9")
U["Q01_U02"] = dict(type="functions (range)", method="Decreasing: from the asymptote up to g(d).", profile={"answer": "inequality with decimal end"}, gen=q01b, orig="2 < y ≤ 7.5")
U["Q01_U03"] = dict(type="functions (inverse)", method="Rearrange; domain is the range of g.", profile={"answer": "rational function with domain"}, gen=q01c, orig="(3x + 5)/(x − 2), 2 < x ≤ 7.5")

# Q02 vectors
def vec(v): return " ".join([f"{'' if i == 0 else ('+ ' if c >= 0 else '− ')}{abs(c) if i else c}{u}".replace('-', '−') for i, (c, u) in enumerate(zip(v, 'ijk'))]).replace(" 1i", " i").replace(" 1j", " j").replace(" 1k", " k")
Q02P = (((3, -1, 2), (5, 2, -1), (1, 5), 5), ((4, -3, 1), (1, 2, 5), (-2, 3), 5), ((1, 2, 3), (4, -2, 1), (5, 0), 6))
def q02_info(A, B, C, n):
    rest = (C[0] - A[1])**2 + (C[1] - A[2])**2; rem = n * n - rest
    k = max(j for j in range(1, 20) if rem % (j * j) == 0); r = rem // (k * k); assert k >= 2 and r > 1 and squarefree(r)
    a = A[0] - k * math.sqrt(r); assert a < 0 and A[0] + k * math.sqrt(r) > 0
    return k, r
def q02_stem(A, B, C):
    return f"Relative to a fixed origin O,\nthe point A has position vector ({vec(A)}),\nthe point B has position vector ({vec(B)}),\nand the point C has position vector (ai {sgn(C[0])} {abs(C[0])}j {sgn(C[1])} {abs(C[1])}k), where a is a constant and a < 0\n\nD is the point such that AB→ = BD→\n\n".replace(" 0k", " 0k")
def q02a():
    out = []
    for A, B, C, n in Q02P:
        D = tuple(2 * b - a for a, b in zip(A, B))
        out.append(sh("new points", q02_stem(A, B, C) + "(a) Find the position vector of D.\n\n(2)", vec(D),
          ms(("M1", f"Attempts OB + AB or 2OB − OA; AB = {vec(tuple(b - a for a, b in zip(A, B)))}"), ("A1", f"{vec(D)}")), ["AB = OB − OA", "OD = OB + AB"], ["Using OA + AB (gives B)", "Sign errors"], cw="Find"))
    return out
def q02b():
    out = []
    for A, B, C, n in Q02P:
        k, r = q02_info(A, B, C, n)
        out.append(sh("new points", q02_stem(A, B, C) + f"Given |AC→| = {n}\n\n(b) find the value of a.\n\n(3)", f"a = {A[0]} − {k}√{r}",
          ms(("M1", f"Uses Pythagoras: (a − {A[0]})² + ({C[0]} − {A[1]})² + ({C[1]} − {A[2]})² = {n}² o.e.".replace('− -', '+ ')), ("dM1", f"Solves to a = {A[0]} ± √{n*n - (C[0]-A[1])**2 - (C[1]-A[2])**2}"), ("A1", f"a = {A[0]} − {k}√{r} only (as a < 0)")),
          [f"(a − {A[0]})² = {k*k*r}", f"a = {A[0]} ± {k}√{r}", "Reject the positive root"], ["Expanding to a 3TQ instead of square-rooting", "Giving both roots", "Rejecting the wrong root"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="vectors (position vectors)", method="OD = OB + AB.", profile={"answer": "integer vector"}, gen=q02a, orig="6i − 7j + 10k")
U["Q02_U02"] = dict(type="vectors (magnitude)", method="3D Pythagoras, choose the negative root.", profile={"answer": "p − q√r, negative"}, gen=q02b, orig="2 − 2√2")

# Q03 counter example; modulus
Q03A = (("m ÷ n", "eg m = √18, n = √2 gives m ÷ n = 3, which is rational", "Chooses two irrational numbers m ≠ n with m ÷ n rational, eg √18 and √2", "Shows m ÷ n = 3 and states that 3 is rational (so the statement is false)"),
        ("m − n", "eg m = 5 + √2, n = √2 gives m − n = 5, which is rational", "Chooses two irrational numbers m ≠ n with m − n rational, eg 5 + √2 and √2", "Shows m − n = 5 and states that 5 is rational (so the statement is false)"),
        ("m² + n²", "eg m = √2, n = √7 gives m² + n² = 9, which is rational", "Chooses two irrational numbers m ≠ n with m² + n² rational, eg √2 and √7", "Shows m² + n² = 9 and states that 9 is rational (so the statement is false)"))
def q03a():
    out = []
    for e, ans, m1, a1 in Q03A:
        out.append(sh("new statement", f"(a) “If m and n are irrational numbers, where m ≠ n, then {e} is also irrational.”\n\nDisprove this statement by means of a counter example.\n\n(2)", ans,
          ms(("M1", m1), ("A1", a1)), ["Pick irrational m and n that combine to a rational number", "Show the result and conclude"], ["Choosing m = n", "Choosing a rational m or n", "No conclusion"], cw="Disprove"))
    return out
Q03B = ((5, "+"), (2, "−"), (4, "+"))
def q03b():
    out = []
    for a, s in Q03B:
        rhs = f"|x {s} {a}|"
        if s == "+": r1, r2 = f"when x ≥ 0, |x| + {a} = x + {a} = |x + {a}|", f"when x < 0, |x| + {a} = −x + {a} > |x + {a}| (as x + {a} < −x + {a} and −(x + {a}) < −x + {a})"
        else: r1, r2 = f"when x ≤ 0, |x| + {a} = −x + {a} = |x − {a}|", f"when x > 0, |x| + {a} = x + {a} > |x − {a}|"
        out.append(sh("new modulus graph", f"(b) (i) Sketch the graph of y = |x| + {a}\n(ii) Explain why |x| + {a} ≥ {rhs} for all real values of x.\n\n(3)",
          f"(i) V shape with vertex (0, {a}); (ii) {r1}; {r2}",
          ms(("B1", f"(i) V shape with vertex on the positive y-axis at (0, {a})"), ("M1", f"(ii) One of: {r1}; or {r2} (or graph of y = {rhs} drawn beneath y = |x| + {a})"), ("A1", "(ii) Both reasons (or full graphical argument) with a conclusion")),
          ["Split into the two cases for the sign of x", "Compare both sides in each case"], ["Testing only one or two values of x", "Not considering the negative case", "Saying the graphs are parallel for all x"], cw="Explain",
          figures=[{"type": "graph_sketch", "function": f"y = |x| + {a}", "marked": {"vertex": [0, a]}}]))
    return out
U["Q03_U01"] = dict(type="proof (counter example)", method="Find one case that breaks the statement.", profile={"answer": "counter example"}, gen=q03a, orig="eg √3 × √12 = 6")
U["Q03_U02"] = dict(type="functions (modulus graphs and inequalities)", method="Sketch; argue in cases for x ≥ 0 and x < 0.", profile={"answer": "sketch + reasons"}, gen=q03b, orig="V vertex (0, 3); cases")

# Q04 series
Q04A = ((4, 3, 2, 14), (7, 2, 3, 10), (1, 4, 2, 18))
def q04a():
    out = []
    for a, b, c, n in Q04A:
        S1 = a * n; S2 = b * n * (n + 1) // 2; S3 = c * (c**n - 1) // (c - 1); tot = S1 + S2 + S3
        assert tot == sum(a + b * r + c**r for r in range(1, n + 1))
        ts = f"{tot:,}".replace(',', ' ')
        out.append(sh("new series", f"(i) Show that ∑ from r = 1 to {n} of ({a} + {b}r + {c}ʳ) = {ts}\n\n(4)", ts,
          ms(("M1", f"Splits into separate sums, eg ∑{a} + ∑{b}r + ∑{c}ʳ, or lists terms"), ("M1", f"Uses an arithmetic series sum, eg ∑({a} + {b}r) = ({n}/2)(2×{a+b} + {n-1}×{b}) or {S1} + {S2}"), ("M1", f"Uses a geometric series sum: {c}({c}^{n} − 1)/({c} − 1) = {S3}"), ("A1*", f"{ts} with no errors")),
          [f"∑{a} = {S1}", f"∑{b}r = {S2}", f"∑{c}ʳ = {S3}", f"Total {ts}"], ["Taking the first term of the geometric series as 1", "Writing down the geometric sum with no method", "Using n = " + str(n - 1)], cw="Show that"))
    return out
Q04B = ((F(4, 5), 60), (F(3, 7), 80), (F(5, 2), 50))
def q04b():
    out = []
    for u1, N in Q04B:
        u2 = 1 / u1; S = (N // 2) * (u1 + u2); assert S.denominator > 1
        out.append(sh("new sequence", f"(ii) A sequence u₁, u₂, u₃, … is defined by\n\nuₙ₊₁ = 1/uₙ,   u₁ = {fs(u1)}\n\nFind the exact value of ∑ from r = 1 to {N} of uᵣ\n\n(3)", fs(S),
          ms(("M1", f"Lists terms u₁ = {fs(u1)}, u₂ = {fs(u2)}, u₃ = {fs(u1)}, ... (can be implied)"), ("M1", f"∑ = {N//2} × ({fs(u1)} + {fs(u2)}) o.e."), ("A1", f"{fs(S)}")),
          ["The sequence alternates", f"{N//2} pairs", f"{N//2} × {fs(u1 + u2)} = {fs(S)}"], [f"Using {N} pairs", "Treating it as a geometric series"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="sequences and series (sigma notation)", method="Split into constant, arithmetic and geometric sums.", profile={"answer": "given integer"}, gen=q04a, orig="131 798")
U["Q04_U02"] = dict(type="sequences and series (periodic)", method="Spot the period-2 pattern and count pairs.", profile={"answer": "non-integer fraction"}, gen=q04b, orig="325/3")

# Q05 Newton-Raphson, f has a stationary point at the bad start
Q05P = ((1, 0, -3, -5, 2, 1), (1, 0, -12, -20, 4, 2), (1, -6, 9, -5, 5, 3))   # a,b,d,e (f = ax³+bx²+dx+e), x1, bad
def q05_info(a, b, d, e, x1, bad):
    f = lambda v: a * v**3 + b * v**2 + d * v + e; fp = lambda v: 3 * a * v**2 + 2 * b * v + d
    assert fp(bad) == 0 and len([r for r in np.roots([a, b, d, e]) if abs(r.imag) < 1e-9]) == 1
    X1 = F(x1); X2 = X1 - F(f(X1), fp(X1)); X3 = X2 - f(X2) / fp(X2)
    return X2, X3
import numpy as np
def q05_eq(a, b, d, e): return poly([a, b, d, e]) + " = 0"
def nr_formula(a, b, d, e):
    return f"({poly([2*a, b, 0, -e]).replace('x³', 'xₙ³').replace('x²', 'xₙ²')})/({poly([3*a, 2*b, d]).replace('x²', 'xₙ²').replace('x', 'xₙ') if True else ''})".replace('xₙₙ', 'xₙ')
def q05a():
    out = []
    for a, b, d, e, x1, bad in Q05P:
        nf = nr_formula(a, b, d, e)
        out.append(sh("new cubic", f"The equation {q05_eq(a, b, d, e)} has exactly one real root.\n\n(a) Show that, for this equation, the Newton-Raphson formula can be written\n\nxₙ₊₁ = {nf}\n\n(3)", f"xₙ₊₁ = {nf}",
          ms(("B1", f"f′(x) = {poly([3*a, 2*b, d])}"), ("M1", f"Applies xₙ₊₁ = xₙ − ({poly([a, b, d, e]).replace('x', 'xₙ')})/({poly([3*a, 2*b, d]).replace('x', 'xₙ')})"), ("A1*", f"Correct single fraction with no errors, including 'xₙ₊₁ ='")),
          ["Differentiate f", "xₙ − f(xₙ)/f′(xₙ)", "Combine over a common denominator"], ["Omitting 'xₙ₊₁ ='", "Bracketing and sign errors"], cw="Show that"))
    return out
def q05b():
    out = []
    for a, b, d, e, x1, bad in Q05P:
        X2, X3 = q05_info(a, b, d, e, x1, bad); nf = nr_formula(a, b, d, e)
        out.append(sh("new cubic", f"The Newton-Raphson formula for the equation {q05_eq(a, b, d, e)} is\n\nxₙ₊₁ = {nf}\n\nUsing this formula with x₁ = {x1}\n\n(b) find the values of x₂ and x₃\n\n(2)", f"x₂ = {fs(X2)}, x₃ = {fs(X3) if X3.denominator < 1000 else ''}{' = ' if X3.denominator < 1000 else ''}{float(X3):.4f}".replace(' = ' + f"{float(X3):.4f}", f" (= {float(X3):.4f})") if X3.denominator < 1000 else f"x₂ = {fs(X2)}, x₃ = {float(X3):.4f}",
          ms(("M1", f"Substitutes x₁ = {x1} into the formula to find x₂"), ("A1", f"x₂ = {fs(X2)} (awrt {float(X2):.4f}), x₃ = awrt {float(X3):.4f}")),
          [f"x₂ = {fs(X2)}", f"x₃ = {float(X3):.6f}"], ["Using the original equation instead of the formula", "Premature rounding of x₂"], cw="Find"))
    return out
def q05c():
    out = []
    for a, b, d, e, x1, bad in Q05P:
        out.append(sh("new cubic", f"The equation {q05_eq(a, b, d, e)} has exactly one real root.\n\n(c) Explain why, for this question, the Newton-Raphson method cannot be used with x₁ = {bad}\n\n(1)", f"f′({bad}) = 0 (there is a stationary point at x = {bad}), so the formula would divide by zero",
          ms(("B1", f"There is a stationary point at x = {bad} (f′({bad}) = 0, so division by zero)")), [f"f′({bad}) = 0", "Tangent is horizontal so never meets the x-axis"], ["Saying f(x₁) = 0", "Vague 'it does not work'"], cw="Explain"))
    return out
U["Q05_U01"] = dict(type="numerical methods (Newton-Raphson formula)", method="xₙ − f/f′ as a single fraction.", profile={"answer": "given"}, gen=q05a, orig="(4x³ + x² + 1)/(6x² + 2x)")
U["Q05_U02"] = dict(type="numerical methods (Newton-Raphson iterations)", method="Two iterations.", profile={"answer": "exact/decimal iterates"}, gen=q05b, orig="x₂ = 3/4, x₃ = 2/3")
U["Q05_U03"] = dict(type="numerical methods (failure of Newton-Raphson)", method="f′(x₁) = 0 at a stationary point.", profile={"answer": "reason"}, gen=q05c, orig="stationary point at x = 0")

# Q06 f(x) = (x − r)(p x² + q x + s), substitutions
Q06P = ((3, -2, 1, -4, 2, 6), (5, -1, 2, -3, -1, 4), (2, -5, 4, -1, 3, 5))   # r, p, q, s, interval start (×π), length
def q06():
    out = []
    for r, p, q, s, k0, L in Q06P:
        assert q * q - 4 * p * s < 0 and r > 0
        f = sp.expand((x - r) * (p * x**2 + q * x + s)); co = sp.Poly(f, x).all_coeffs(); co = [int(c) for c in co]
        ysol = 2 if not (int(math.isqrt(r))**2 == r) else 2
        neg = [-c for c in co]
        teq = f"{poly(neg, 'tanθ').replace('tanθ³', 'tan³θ').replace('tanθ²', 'tan²θ')} = 0"
        yeq = f"{'−' if co[0] == -1 else co[0]}y⁶ {sgn(co[1])} {abs(co[1])}y⁴ {sgn(co[2])} {abs(co[2])}y² {sgn(co[3])} {abs(co[3])} = 0".replace('-', '−')
        rng = f"{k0}π ≤ θ < {k0 + L}π".replace('-1π', '−π').replace(' 1π', ' π')
        Qs = poly([p, q, s])
        out.append(sh("new cubic", f"f(x) = {poly(co)},   x ∈ ℝ\n\n(a) (i) Calculate f({r})\n(ii) Write f(x) as a product of two algebraic factors.\n\n(3)\n\nUsing the answer to (a)(ii),\n\n(b) prove that there are exactly two real solutions to the equation\n\n{yeq}\n\n(2)\n\n(c) deduce the number of real solutions, for {rng}, to the equation\n\n{teq}\n\n(1)",
          f"(a) f({r}) = 0; f(x) = (x − {r})({Qs}); (b) y² = {r} only, so y = ±√{r}; (c) {L}",
          ms(("B1", f"(a)(i) f({r}) = 0"), ("M1", f"(a)(ii) Divides by (x − {r}) or compares coefficients to get a 3-term quadratic"), ("A1", f"(a)(ii) (x − {r})({Qs})"),
             ("M1", f"(b) Sets x = y² and considers the discriminant of {Qs}: {q}² − 4({p})({s}) = {q*q - 4*p*s} < 0"), ("A1", f"(b) Complete proof: y² = {r} gives exactly two real solutions y = ±√{r}, and the quadratic has no real roots"),
             ("B1", f"(c) Deduces there are {L} solutions (tanθ = {r} once per π interval)")),
          [f"f({r}) = 0 so (x − {r}) is a factor", f"Quadratic factor {Qs} has discriminant < 0", f"y² = {r} ⇒ y = ±√{r}", f"tan θ = {r}: one solution in each interval of length π, {L} in total"],
          ["Stating b² − 4ac < 0 without the calculation", f"Answering {2 * L} in (c) (counting the y solutions twice)", "Not writing f as a product"]))
    return out
U["Q06_U01"] = dict(type="algebra (factor theorem, hidden quadratics)", method="Factorise; substitute y² and tan θ for x; count solutions.", profile={"answer": "factorised cubic; 2 solutions; count"}, gen=q06, orig="(x − 2)(−3x² + 2x − 5); y = ±√2; 3")

# Q07 trig equations
Q07A = ((2 * sp.sqrt(2), "2√2 sin x = sec x", (0, sp.pi / 2), "0 ≤ x < π/2"), (4 / sp.sqrt(3), "4 sin x = √3 sec x", (0, sp.pi / 2), "0 ≤ x < π/2"), (sp.Integer(4), "4 sin x = sec x", (sp.pi, 3 * sp.pi / 2), "π ≤ x < 3π/2"))
def q07a():
    out = []
    for k, eq, (lo, hi), rs in Q07A:
        X = sp.symbols('X'); v = 2 / k; base = sp.asin(v)
        sols = sorted({sp.nsimplify((b + 2 * sp.pi * n) / 2) for n in range(-2, 4) for b in (base, sp.pi - base) if lo <= (b + 2 * sp.pi * n) / 2 < hi}, key=float)
        assert len(sols) == 2 and all(abs(float(k * sp.sin(s) - 1 / sp.cos(s))) < 1e-9 for s in sols)
        ans = ", ".join(pe(s) for s in sols)
        out.append(sh("new equation" if (lo, hi) == (0, sp.pi / 2) else "new interval", f"(i) Solve, for {rs}, the equation\n\n{eq}\n\n(4)", f"x = {ans}",
          ms(("B1", "Uses sec x = 1/cos x"), ("M1", f"Uses sin 2x = 2 sin x cos x to reach sin 2x = {pe(sp.nsimplify(v))}"), ("dM1", "Solves for 2x and divides by 2, in the given range"), ("A1", f"x = {ans} only")),
          ["Multiply by cos x", f"sin 2x = {pe(sp.nsimplify(v))}", f"x = {ans}"], ["Losing a solution", "Working in degrees", "Not using the double angle formula"], cw="Solve"))
    return out
Q07B = ((2, 4, 1), (3, 3, 2), (4, 5, 2))
def q07b():
    out = []
    for a, b, c in Q07B:
        R = math.hypot(a, b); al = math.degrees(math.atan2(b, a)); s = c / R; base = math.degrees(math.asin(s))
        sols = sorted(((al + base) % 360, (al + 180 - base) % 360))
        for v in sols: assert abs((v * 10) % 1 - 0.5) > 0.05
        Rs = pe(sp.sqrt(a * a + b * b))
        out.append(sh("new coefficients", f"(ii) Solve, for 0 ≤ θ < 360°, the equation\n\n{a} sin θ − {b} cos θ = {c}\n\ngiving your answers to one decimal place.\n(Solutions based entirely on graphical or numerical methods are not acceptable.)\n\n(5)", f"θ = {sols[0]:.1f}°, {sols[1]:.1f}°",
          ms(("M1", f"Uses R sin(θ − α): R = √({a}² + {b}²) = {Rs}"), ("M1", f"tan α = {b}/{a} ⇒ α = {al:.2f}°"), ("A1", f"{Rs} sin(θ − {al:.2f}°) = {c}"), ("dM1", f"sin(θ − α) = {c}/({Rs}), finds two values of θ"), ("A1", f"θ = awrt {sols[0]:.1f}°, awrt {sols[1]:.1f}° only")),
          [f"R = {Rs}, α = {al:.2f}°", f"θ − α = {base:.2f}° or {180 - base:.2f}°", f"θ = {sols[0]:.1f}°, {sols[1]:.1f}°"], ["Squaring both sides and keeping extra solutions", "Wrong sign in the R-form", "Only one solution"], cw="Solve"))
    return out
U["Q07_U01"] = dict(type="trigonometry (equations with sec, double angle)", method="sec = 1/cos; double angle; solve in range.", profile={"answer": "exact multiples of π, 2 solutions"}, gen=q07a, orig="π/12, 5π/12")
U["Q07_U02"] = dict(type="trigonometry (R-form equations)", method="a sin θ − b cos θ = R sin(θ − α).", profile={"answer": "2 solutions to 1 d.p."}, gen=q07b, orig="61.4°, 208.6°")

# Q08 ball trajectory
Q08P = (("rugby ball", 8, 50, 3, "a set of rugby posts", "the rugby ball is modelled as a particle but it is a large, oval ball that spins"),
        ("Gaelic football", 6, 32, "2.5", "a set of Gaelic football posts", "the crossbar is modelled as a line but it has thickness, so the ball must clear it by more"),
        ("American football", 10, 45, "3.05", "a set of goal posts", "wind and air resistance are ignored, so the real path would not be a symmetric parabola"))
def q08_stem(item, h, L):
    return f"[Figure 1: graph of the trajectory of a {item}: height H against horizontal distance x, a ∩-shaped curve from O]\n\nFigure 1 is a graph showing the trajectory of a {item}.\n\nThe height of the ball above the ground, H metres, has been plotted against the horizontal distance, x metres, measured from the point where the ball was kicked.\n\nThe ball travels in a vertical plane.\n\nThe ball reaches a maximum height of {h} metres and hits the ground at a point {L} metres from where it was kicked.\n\n"
def q08ab():
    out = []
    for item, h, L, bs, posts, lim in Q08P:
        bb = F(bs); A = F(4 * h, L * L); hx = F(L, 2)
        xb = float(hx) + float(hx) * math.sqrt(1 - float(bb) / h)
        out.append(sh("new trajectory", q08_stem(item, h, L) + f"(a) Find a quadratic equation linking H with x that models this situation.\n\n(3)\n\nThe ball passes over the horizontal bar of {posts} that is perpendicular to the path of the ball. The bar is {bs} metres above the ground.\n\n(b) Use your equation to find the greatest horizontal distance of the bar from O.\n\n(3)",
          f"(a) H = {fs(A)}x({L} − x){' (= ' + dec(A*L) + 'x − ' + dec(A) + 'x²)' if terminates(A) and len(dec(A)) <= 7 else ''}; (b) {sg(xb)} m",
          ms(("M1", f"(a) Uses H = Ax({L} − x) or H = {h} − A(x − {fs(hx)})²"), ("dM1", f"(a) Uses x = {fs(hx)}, H = {h} (or x = {L}, H = 0) to find A"), ("A1", f"(a) H = {fs(A)}x({L} − x) o.e."),
             ("M1", f"(b) Sets their H = {bs}"), ("dM1", "(b) Solves the quadratic (formula, completing the square)"), ("A1", f"(b) Chooses the larger root: awrt {sg(xb)} m")),
          [f"H = Ax({L} − x)", f"{h} = A × {fs(hx)} × {fs(L - hx)} ⇒ A = {fs(A)}", f"{fs(A)}x({L} − x) = {bs}", f"x = {sg(xb)}"],
          ["Using H = Ax² + bx without the root at x = 0", "Taking the smaller root", "Using the vertex at x = " + str(L)]))
    return out
def q08c():
    out = []
    for item, h, L, bs, posts, lim in Q08P:
        out.append(sh("new trajectory", q08_stem(item, h, L) + "(c) Give one limitation of the model.\n\n(1)", f"eg {lim}",
          ms(("B1", f"Any one valid limitation in context, eg {lim}")), ["Name a modelling assumption that is not realistic"], ["A vague comment such as 'it is not accurate'"], cw="Give"))
    return out
U["Q08_U01"] = dict(type="modelling (quadratic models)", method="Roots and vertex give the quadratic; solve H = bar height and choose the larger root.", profile={"answer": "quadratic; 3 s.f."}, gen=q08ab, orig="H = (3/100)x(40 − x); 37.3 m")
U["Q08_U02"] = dict(type="modelling (limitations)", method="Critique an assumption.", profile={"answer": "statement"}, gen=q08c, orig="bar modelled as a line etc")

# Q09 differentiation from first principles
Q09P = (("sin x", "cos x", "sin(A ± B)", "sin h/h → 1 and (cos h − 1)/h → 0", "sin(x + h) − sin x = sin x cos h + cos x sin h − sin x", "sin x (cos h − 1)/h + cos x (sin h/h) → cos x"),
        ("cos 2x", "−2 sin 2x", "cos(A ± B)", "sin 2h/h → 2 and (cos 2h − 1)/h → 0", "cos(2x + 2h) − cos 2x = cos 2x cos 2h − sin 2x sin 2h − cos 2x", "cos 2x (cos 2h − 1)/h − sin 2x (sin 2h/h) → −2 sin 2x"),
        ("sin 3x", "3 cos 3x", "sin(A ± B)", "sin 3h/h → 3 and (cos 3h − 1)/h → 0", "sin(3x + 3h) − sin 3x = sin 3x cos 3h + cos 3x sin 3h − sin 3x", "sin 3x (cos 3h − 1)/h + cos 3x (sin 3h/h) → 3 cos 3x"))
def q09():
    out = []
    for f, d, ab, lims, st, lim in Q09P:
        out.append(sh("new function", f"Given that x is measured in radians, prove, from first principles, that\n\nd/dx ({f}) = {d}\n\nYou may assume the formula for {ab} and that as h → 0, {lims}\n\n(5)", f"Proof: d/dx({f}) = {d}",
          ms(("B1", f"Uses the definition: ({f.replace('x', '(x + h)')} − {f})/h, with a limiting process"), ("M1", f"Uses the compound angle formula: {st}"), ("A1", "Correct expression grouped into the two limit terms"),
             ("dM1", f"Uses the limits: {lims}"), ("A1*", f"Uses h → 0 correctly to conclude d/dx({f}) = {d}, with consistent notation")),
          ["Write the difference quotient", "Expand with the compound angle formula", "Group and apply the given limits"], ["Not using a limiting argument (h → 0)", "Inconsistent notation (mixing x and θ)", "Misusing the given limits"], cw="Prove"))
    return out
U["Q09_U01"] = dict(type="proof (differentiation from first principles)", method="Difference quotient, compound angle, small-h limits.", profile={"answer": "proof"}, gen=q09, orig="d/dθ(cos θ) = −sin θ")

# Q10 dissolving sweet, dr/dt = −k/r²
Q10P = (("spherical mint", 6, 4, 5), ("spherical boiled sweet", 8, 5, 10), ("spherical gobstopper", 10, 7, 12))
def q10_info(r0, r1, T):
    c = F(r0**3); K3 = F(r0**3 - r1**3, T)   # r³ = r0³ − K3 t
    tend = c / K3; mins = int(tend); secs = (tend - mins) * 60; assert abs(float(secs) % 1 - 0.5) > 0.05
    return c, K3, tend, mins, int(round(float(secs)))
def q10ab():
    out = []
    for item, r0, r1, T in Q10P:
        c, K3, tend, mi, se = q10_info(r0, r1, T); ks = K3 / 3
        out.append(sh("new sweet and data", f"A {item} of radius {r0} mm is placed in the mouth and sucked.\n\n{['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve'][T-1]} minutes later, the radius of the {item.split()[-1]} is {r1} mm.\n\nIn a simple model, the rate of decrease of the radius of the {item.split()[-1]} is inversely proportional to the square of the radius.\n\nUsing this model and all the information given,\n\n(a) find an equation linking the radius of the {item.split()[-1]} and the time.\n(You should define the variables that you use.)\n\n(5)\n\n(b) Hence find the total time taken for the {item.split()[-1]} to completely dissolve. Give your answer in minutes and seconds to the nearest second.\n\n(2)",
          f"(a) r³ = {r0**3} − {dec(K3) if terminates(K3) else fs(K3)}t, where r mm is the radius and t minutes is the time; (b) {mi} minutes {se} seconds",
          ms(("M1", "(a) dr/dt = −k/r² (with a constant of proportionality)"), ("M1", "(a) Separates and integrates: ∫r² dr = −∫k dt ⇒ r³/3 = −kt (+ c)"), ("A1", "(a) r³/3 = −kt + c o.e."),
             ("M1", f"(a) Uses t = 0, r = {r0} and t = {T}, r = {r1} to find both constants"), ("A1", f"(a) r³ = {r0**3} − {fs(K3)}t with r (mm) the radius and t (minutes) the time defined"),
             ("M1", f"(b) Sets r = 0 ⇒ t = {fs(tend)} (awrt {float(tend):.2f} minutes)"), ("A1", f"(b) {mi} minutes {se} seconds")),
          [f"r³ = −3kt + c, c = {r0**3}", f"{r1**3} = {r0**3} − {T}×3k ⇒ 3k = {fs(K3)}", f"r = 0 ⇒ t = {float(tend):.4f} min", f"= {mi} min {se} s"],
          ["No constant of proportionality", "Integrating r² to 2r", "Variables not fully defined", f"Giving {float(tend):.2f} minutes or {round(float(tend)*60)} seconds"]))
    return out
def q10c():
    out = []
    for item, r0, r1, T in Q10P:
        nm = item.split()[-1]
        out.append(sh("new sweet", f"A {item} of radius {r0} mm dissolves in the mouth. In a simple model the rate of decrease of the radius of the {nm} is inversely proportional to the square of the radius.\n\n(c) Suggest a limitation of the model.\n\n(1)", f"eg the {nm} will not stay spherical; as r → 0 the model gives an infinite rate of decrease; the rate depends on how hard it is sucked",
          ms(("B1", f"Any valid limitation, eg the {nm} may not remain a sphere; dr/dt becomes infinite as r → 0; sucking rate is not constant")), ["Question an assumption of the model"], ["Comments that do not refer to the model"], cw="Suggest"))
    return out
U["Q10_U01"] = dict(type="differential equations (modelling, proportion)", method="dr/dt = −k/r²; separate; two conditions; r = 0.", profile={"answer": "r³ = c − kt; minutes and seconds"}, gen=q10ab, orig="r³ = 125 − 24.5t; 5 min 6 s")
U["Q10_U02"] = dict(type="modelling (limitations)", method="Critique the model.", profile={"answer": "statement"}, gen=q10c, orig="eg not spherical")

# Q11 partial fractions, decreasing
Q11P = ((2, 5, -3, 4, 3), (4, 1, -5, 2, 2), (5, 2, -1, 1, 4))   # A, B, C, p, q: A + B/(x − p) + C/(1 − qx)
def q11_info(A, B, C, p, q):
    num = sp.expand(A * (x - p) * (1 - q * x) + B * (1 - q * x) + C * (x - p)); co = [int(c) for c in sp.Poly(num, x).all_coeffs()]
    assert len(co) == 3 and all(co) and B > 0 and C < 0
    return co
def q11a():
    out = []
    for A, B, C, p, q in Q11P:
        co = q11_info(A, B, C, p, q); n = poly(co[::-1][::-1])
        num = f"{co[2]} {sgn(co[1])} {abs(co[1])}x {sgn(co[0])} {abs(co[0])}x²".replace('-', '−')
        out.append(sh("new fraction", f"({num})/((x − {p})(1 − {q}x)) ≡ A + B/(x − {p}) + C/(1 − {q}x)\n\n(a) Find the values of the constants A, B and C.\n\n(4)", f"A = {A}, B = {B}, C = {C}",
          ms(("M1", f"Writes {num} ≡ A(x − {p})(1 − {q}x) + B(1 − {q}x) + C(x − {p}) o.e. and attempts B or C"), ("B1", f"A = {A}"), ("M1", "Substitution or comparing coefficients to find B or C"), ("A1", f"B = {B} and C = {C}")),
          [f"Compare x²: A × (−{q}) = {co[0]} ⇒ A = {A}", f"x = {p}: B = {B}", f"x = 1/{q}: C = {C}"], ["Omitting A from the identity", "Sign error on C"], cw="Find"))
    return out
def q11b():
    out = []
    for A, B, C, p, q in Q11P:
        co = q11_info(A, B, C, p, q); num = f"{co[2]} {sgn(co[1])} {abs(co[1])}x {sgn(co[0])} {abs(co[0])}x²".replace('-', '−')
        out.append(sh("new fraction", f"f(x) = ({num})/((x − {p})(1 − {q}x)),   x > {p}\n\nGiven that f(x) ≡ {A} + {B}/(x − {p}) − {-C}/(1 − {q}x),\n\n(b) Prove that f(x) is a decreasing function.\n\n(3)", f"f′(x) = −{B}/(x − {p})² − {-C*q}/(1 − {q}x)² < 0 for all x > {p}",
          ms(("M1", f"Differentiates to the form ±α(x − {p})⁻² ± β(1 − {q}x)⁻²"), ("A1ft", f"f′(x) = −{B}(x − {p})⁻² − {-C*q}(1 − {q}x)⁻²"), ("A1", "Explains both terms are negative as the squares are positive, so f′(x) < 0 and f is decreasing")),
          ["Differentiate each fraction", "Each term is negative × (positive square)", "f′(x) < 0 ⇒ decreasing"], ["Chain rule sign slip on (1 − qx)⁻¹", "Not giving a reason for f′(x) < 0"], cw="Prove"))
    return out
U["Q11_U01"] = dict(type="algebra (partial fractions, improper)", method="Identity with a constant term; substitute and compare.", profile={"answer": "integers, one negative"}, gen=q11a, orig="A = 3, B = 4, C = −2")
U["Q11_U02"] = dict(type="calculus (decreasing functions)", method="Differentiate the partial fractions; sign argument.", profile={"answer": "proof"}, gen=q11b, orig="f′(x) = −4/(x − 3)² − 4/(1 − 2x)² < 0")

# Q12 identity proofs; equation via the identity
Q12A = (("1 + cos 2θ ≡ cot θ sin 2θ", "θ ≠ nπ, n ∈ ℤ", "cot θ sin 2θ = (cos θ/sin θ)(2 sin θ cos θ) = 2cos²θ", "1 + cos 2θ = 1 + (2cos²θ − 1) = 2cos²θ"),
        ("(1 − cos 2θ)/(1 + cos 2θ) ≡ tan²θ", "θ ≠ (2n + 1)π/2, n ∈ ℤ", "1 − cos 2θ = 2sin²θ", "1 + cos 2θ = 2cos²θ, so the ratio is sin²θ/cos²θ = tan²θ"),
        ("sin 2θ ≡ 2 tan θ/(1 + tan²θ)", "θ ≠ (2n + 1)π/2, n ∈ ℤ", "1 + tan²θ = sec²θ", "2 tan θ/sec²θ = 2(sin θ/cos θ)cos²θ = 2 sin θ cos θ = sin 2θ"))
def q12a():
    out = []
    for idn, cond, s1, s2 in Q12A:
        out.append(sh("new double-angle identity", f"(a) Prove that\n\n{idn},   {cond}\n\n(3)", f"Proof: {s1}; {s2}",
          ms(("M1", "Uses a correct double angle formula (sin 2θ = 2 sin θ cos θ, or the appropriate form of cos 2θ)"), ("M1", f"Uses a second correct identity (tan = sin/cos, cot = cos/sin, or 1 + tan² = sec²)"), ("A1*", f"Complete proof with no errors and a conclusion: {s2}")),
          [s1, s2], ["Working on both sides without a conclusion", "Using the wrong version of cos 2θ"], cw="Prove"))
    return out
Q12B = ((5,), (3,), (6,))
def q12b():
    out = []
    for (m,) in Q12B:
        a, b = 1 + m, m - 1   # tan²x − b tan x − m = 0 → roots m, −1
        r = math.atan(m); assert abs(r * 1000 % 1 - 0.5) > 0.05
        out.append(sh("new coefficients", f"Given that 1 − cos 2θ ≡ tan θ sin 2θ,  θ ≠ (2n + 1)π/2,\n\n(b) Hence solve, for −π/2 < x < π/2, the equation\n\n(sec²x − {a})(1 − cos 2x) = {b} tan²x sin 2x\n\nGive any non-exact answer to 3 decimal places where appropriate.\n\n(6)", f"x = 0, −π/4, {r:.3f}",
          ms(("B1", "Deduces x = 0 (from sin 2x = 0 / tan x = 0)"), ("M1", f"Uses the identity: (sec²x − {a}) tan x sin 2x = {b} tan²x sin 2x and cancels tan x sin 2x"),
             ("A1", f"Uses sec²x = 1 + tan²x to get tan²x − {b}tan x − {m} = 0"), ("M1", "Solves the quadratic for tan x"), ("A1", "x = −π/4"), ("A1", f"x = awrt {r:.3f}")),
          [f"(sec²x − {a})tan x sin 2x = {b}tan²x sin 2x", "x = 0 from tan x sin 2x = 0", f"tan²x − {b}tan x − {m} = 0 ⇒ tan x = {m} or −1", f"x = −π/4, {r:.3f}"],
          ["Cancelling tan x sin 2x and losing x = 0", "Answer in degrees", "Not giving −π/4 exactly"], cw="Solve"))
    return out
U["Q12_U01"] = dict(type="trigonometry (proving identities)", method="Double angle formulae plus a reciprocal/Pythagorean identity.", profile={"answer": "proof"}, gen=q12a, orig="1 − cos 2θ ≡ tan θ sin 2θ")
U["Q12_U02"] = dict(type="trigonometry (equations using identities)", method="Use the identity, factor out tan x sin 2x, quadratic in tan x.", profile={"answer": "0, −π/4 and a 3 d.p. value"}, gen=q12b, orig="0, −π/4, 1.326")

# Q13 area between y = c x ln x, its normal at x = e^n, and the x-axis
Q13P = ((1, 2), (2, 1), (3, 1))   # c, n (P at x = e^n)
def q13():
    out = []
    for c, n in Q13P:
        X = sp.symbols('X', positive=True); E = sp.E; xp = E**n; yp = c * xp * n
        grad = sp.diff(c * X * sp.log(X), X).subs(X, xp); xi = sp.simplify(xp + yp * grad)
        area = sp.simplify(sp.integrate(c * X * sp.log(X), (X, 1, xp)) + sp.Rational(1, 2) * (xi - xp) * yp)
        A = sp.nsimplify(sp.expand(area).coeff(E, 2 * n)); B = sp.nsimplify(sp.expand(area) - A * E**(2 * n)); assert B.is_Rational and A.is_Rational
        ys = f"{c if c > 1 else ''}x ln x"; Ps = f"P({pe(xp)}, {pe(yp)})".replace('E', 'e')
        out.append(sh("new curve/point", f"[Figure 2: sketch of part of the curve C with equation y = {ys}, the normal l at P, and the shaded region R]\n\nFigure 2 shows a sketch of part of the curve C with equation y = {ys},  x > 0\n\nThe line l is the normal to C at the point {Ps}\n\nThe region R, shown shaded in Figure 2, is bounded by the curve C, the line l and the x-axis.\n\nShow that the exact area of R is Ae^{2*n} + B where A and B are rational numbers to be found.\n\n(10)".replace('e^2 ', 'e² ').replace('e^4 ', 'e⁴ '),
          f"{fs(F(str(A)))}e{'²' if n == 1 else '⁴'} + {fs(F(str(B)))}",
          ms(("M1", f"Differentiates x ln x by the product rule: dy/dx = {c if c > 1 else ''}(ln x + 1)"), ("A1", f"Gradient at P = {grad}"), ("M1", f"Uses the normal gradient −1/{grad} to find where l meets the x-axis"), ("A1", f"l meets the x-axis at x = {pe(xi).replace('E', 'e')}"),
             ("M1", "Area R = ∫ from 1 to x_P of the curve + area of the triangle"), ("M1", "Integrates x ln x by parts: (x²/2) ln x − ∫ (x/2) dx"), ("dM1", "Correct form (x²/2) ln x − x²/4"), ("A1", "Correct integral with limits 1 and x_P"),
             ("M1", "Adds the triangle area ½ × base × height"), ("A1", f"Area = {fs(F(str(A)))}e{'²' if n == 1 else '⁴'} + {fs(F(str(B)))}")),
          [f"Gradient at P = {grad}, normal gradient = −1/{grad}", f"Normal meets x-axis at {pe(xi).replace('E', 'e')}", f"∫ from 1 = {pe(sp.integrate(c * X * sp.log(X), (X, 1, xp))).replace('E', 'e')}", f"Triangle = {pe(sp.Rational(1, 2) * (xi - xp) * yp).replace('E', 'e')}"],
          ["Integrating from 0 or from x_P to the normal's intercept", "Bracketing error when substituting the lower limit 1", "dy/dx = ln x (forgetting the + 1)"], cw="Show that",
          figures=[{"type": "graph_sketch", "function": f"y = {ys}", "normal_at": [pe(xp).replace('E', 'e'), pe(yp).replace('E', 'e')], "shaded": "between C, l and the x-axis"}]))
    return out
U["Q13_U01"] = dict(type="integration (by parts, areas with a normal)", method="Normal intercept; area = integral by parts + triangle.", profile={"answer": "Ae^k + B, rational A, B"}, gen=q13, orig="(5/4)e² + 1/4")

# Q14 logistic N = a/(b + c e^(−kt))
Q14P = (("rabbits", "on an island", 2000, 5, 15, "0.2", "weeks"), ("fish", "in a lake", 1500, 2, 8, "0.4", "months"), ("birds", "on a nature reserve", 600, 3, 9, "0.5", "years"))
def q14_info(a, b, c, ks):
    k = F(ks); L = F(a, b); co = k * b / a; assert co.numerator == 1 and L.denominator == 1
    N0 = F(a, b + c); T = math.log(c / b) / float(k)
    return int(L), co.denominator, N0, T
def q14_stem(sp_, place, a, b, c, ks, un):
    return f"A scientist is studying a population of {sp_} {place}.\n\nThe number of {sp_}, N, in the population, t {un} after the start of the study, is modelled by the equation\n\nN = {a}/({b} + {c}e^(−{ks}t)),  t ∈ ℝ,  t ≥ 0\n\n"
def q14a():
    out = []
    for sp_, pl, a, b, c, ks, un in Q14P:
        L, D, N0, T = q14_info(a, b, c, ks); assert N0.denominator == 1
        out.append(sh("new model", q14_stem(sp_, pl, a, b, c, ks, un) + f"(a) Find the number of {sp_} in the population at the start of the study.\n\n(1)", f"{N0}",
          ms(("B1", f"{N0}")), [f"t = 0: N = {a}/{b + c} = {N0}"], ["Using e⁰ = 0"], cw="Find"))
    return out
def q14b():
    out = []
    for sp_, pl, a, b, c, ks, un in Q14P:
        L, D, N0, T = q14_info(a, b, c, ks)
        Ts, Ns = sp.symbols('T N', positive=True); NN = a / (b + c * sp.exp(-sp.Rational(F(ks).numerator, F(ks).denominator) * Ts))
        assert sp.simplify(sp.diff(NN, Ts) - NN * (L - NN) / D) == 0
        out.append(sh("new model", q14_stem(sp_, pl, a, b, c, ks, un) + f"(b) Show that the rate of growth dN/dt is given by dN/dt = N({L} − N)/{D}\n\n(4)", f"dN/dt = N({L} − N)/{D}",
          ms(("M1", f"Differentiates (chain rule): dN/dt = {a}({ks})({c})e^(−{ks}t)/({b} + {c}e^(−{ks}t))²"), ("A1", "Correct derivative"), ("dM1", f"Uses {c}e^(−{ks}t) = {a}/N − {b} and {b} + {c}e^(−{ks}t) = {a}/N to eliminate t"), ("A1*", f"dN/dt = N({L} − N)/{D} with no errors")),
          ["Chain rule on the reciprocal", f"Replace e^(−{ks}t) using N", "Simplify"], ["Chain rule errors (wrong power or missing −k)", "Not fully eliminating t"], cw="Show that"))
    return out
def q14c():
    out = []
    for sp_, pl, a, b, c, ks, un in Q14P:
        L, D, N0, T = q14_info(a, b, c, ks)
        out.append(sh("new model", q14_stem(sp_, pl, a, b, c, ks, un) + f"Given that dN/dt = N({L} − N)/{D},\n\nThe rate of growth is a maximum after T {un}.\n\n(c) Find, according to the model, the value of T.\n\n(4)", f"T = {sg(T)}",
          ms(("B1", f"Deduces N = {L // 2} (can be implied)"), ("M1", f"Sets {L // 2} = {a}/({b} + {c}e^(−{ks}T)) and rearranges to e^(−{ks}T) = {fs(F(b, c))}"), ("dM1", f"Uses logs: T = (1/{ks}) ln({fs(F(c, b))})"), ("A1", f"T = awrt {sg(T)}")),
          [f"Max growth when N = {L}/2 = {L // 2}", f"e^(−{ks}T) = {fs(F(b, c))}", f"T = {sg(T)}"], ["Setting N = 0 or N = " + str(L), "Sign errors with the logarithm"], cw="Find"))
    return out
def q14d():
    out = []
    for sp_, pl, a, b, c, ks, un in Q14P:
        L, D, N0, T = q14_info(a, b, c, ks)
        out.append(sh("new model", q14_stem(sp_, pl, a, b, c, ks, un) + f"According to the model, the maximum number of {sp_} {pl} is P.\n\n(d) State the value of P.\n\n(1)", f"P = {L} (or {L - 1})",
          ms(("B1", f"Either {L - 1} or {L}")), [f"As t → ∞, e^(−{ks}t) → 0, N → {a}/{b} = {L}"], ["Using the starting value"], cw="State"))
    return out
U["Q14_U01"] = dict(type="modelling (logistic, initial value)", method="t = 0.", profile={"answer": "integer"}, gen=q14a, orig="90")
U["Q14_U02"] = dict(type="calculus (chain rule, eliminating t)", method="Differentiate, express e^(−kt) in N.", profile={"answer": "given"}, gen=q14b, orig="N(300 − N)/1200")
U["Q14_U03"] = dict(type="calculus (maximum rate, logs)", method="Max growth at half the limit; solve with logs.", profile={"answer": "3 s.f."}, gen=q14c, orig="T = 3.39")
U["Q14_U04"] = dict(type="modelling (limiting value)", method="t → ∞.", profile={"answer": "integer"}, gen=q14d, orig="300")
fixall(U)

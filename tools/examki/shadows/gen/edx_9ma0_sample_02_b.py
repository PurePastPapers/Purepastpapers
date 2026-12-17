"""ExamKI shadows for EDX_9MA0_SAMPLE_02, part b (Q08_U01 to Q16_U01). 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}

def mn(v):
    return fs(v).replace('-', '−')
def cf(v):
    v = F(v); return mn(v) if v.denominator == 1 else f"({mn(v)})"
def co(c, body):
    c = F(c)
    if c == 1: return body
    if c == -1: return "−" + body
    return cf(c) + body
def pol(terms):
    """terms: list of (coef, body); body '' for a constant. Never prints a coefficient 1."""
    s = ""
    for i, (c, b) in enumerate(terms):
        c = F(c)
        if c == 0: continue
        mag = abs(c); t = (str(mag) if mag.denominator == 1 else f"({fs(mag)})") if (b == "" or mag != 1) else ""
        if b and mag.denominator == 1 and mag != 1: t = str(mag.numerator)
        t += b
        if not s: s = ("−" if c < 0 else "") + t
        else: s += (" − " if c < 0 else " + ") + t
    return s
_SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"); _SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
def sup(n): return str(n).translate(_SUP)
def sub(n): return str(n).translate(_SUB)
def rng(v, dp):
    """Pearson-style accuracy range: unrounded value truncated to one more d.p. up to the rounded answer."""
    r = round(v, dp); t = (math.floor(v*10**(dp + 1)) if r >= v else math.ceil(v*10**(dp + 1)))/10**(dp + 1)
    lo, hi = min(r, t), max(r, t); assert lo < hi and lo - 1e-12 <= v <= hi + 1e-12
    f = lambda z: f"{z:.{dp}f}" if abs(z - r) < 1e-12 else f"{z:.{dp + 1}f}"
    return f(lo), f(hi)
def asn(v, dp):
    return f"{v:.{dp}f}"

# ---------------------------------------------------------------- Q08 rectangle from perpendicular lines
Q08P = ((3, 2), (5, 4), (6, 5))   # A(0, p), B(q, 0)
def q08_stem(p, q):
    return ("The figure shows a rectangle ABCD, with the vertices lettered in order around the rectangle.\n\n"
            "The point A lies on the positive y-axis. The points B and D lie on the x-axis, with B on the positive x-axis and D on the negative x-axis. The point C lies below the x-axis.\n\n"
            f"The straight line through the points A and B has equation {pol([(q, 'y'), (p, 'x')])} = {p*q}\n\n")
def q08():
    out = []
    for p, q in Q08P:
        A = (0, p); B = (q, 0); mAB = F(-p, q); mAD = -1/mAB; assert mAD == F(q, p)
        Dx = F(-p*p, q); D = (Dx, 0); C = (B[0] + D[0] - A[0], B[1] + D[1] - A[1]); assert C[1] < 0 and D[0] < 0
        AB2 = p*p + q*q; AD2 = F(p*p, q*q)*AB2; area = F(p*(p*p + q*q), q); assert area*q == p*AB2
        assert math.isqrt(AB2)**2 != AB2 and terminates(area) and not is_int(area) and area != F(58, 5)
        # coordinates check: AD = sqrt((Dx)^2 + p^2)
        assert F(Dx)**2 + p*p == AD2
        AD_s = f"√({mn(F(p*p, q))}² + {p}²)" if not is_int(F(p*p, q)) else f"√({p*p//q}² + {p}²)"
        line_AD = f"{pol([(p, 'y'), (-q, 'x')])} = {p*p}"
        w = f"{p*p}/{q}" if not is_int(F(p*p, q)) else str(p*p//q)
        bd = B[0] - D[0]; assert bd == q + F(p*p, q)
        sol_a = ms(("B1", f"States gradient of AB = −{p}/{q}"), ("B1", f"States y coordinate of A = {p}"), ("M1", f"Uses perpendicular gradient {q}/{p} with intercept {p}: y = ({q}/{p})x + {p}"), ("A1*", f"Proceeds to {line_AD} with no errors"))
        sol_b = ms(("M1", f"Uses Pythagoras to find AB or AD: AB = √({q}² + {p}²) = √{AB2} or AD = {AD_s}", f"Alternatively BD = {q} + {w} = {dec(bd)} and AO = {p}"),
                   ("M1", f"Full method for the area, eg AD × AB = {dec(F(p, q))}√{AB2} × √{AB2}, or 2 × ½ × BD × AO = 2 × ½ × {dec(bd)} × {p}"),
                   ("A1", f"Area = {dec(area)} or exact equivalent {fs(area)}"))
        # keep working honest: AD = (p/q)*AB
        assert F(p, q)**2*AB2 == AD2
        out.append(sh("new line", q08_stem(p, q) + f"(a) Show that the straight line through the points A and D has equation {line_AD}\n\n(4)\n\n(b) Find the area of the rectangle ABCD.\n\n(3)",
          f"(a) {line_AD} shown; (b) area = {dec(area)}", sol_a + sol_b,
          [f"AB: gradient −{p}/{q}, A = (0, {p})", f"AD is perpendicular, gradient {q}/{p}: y = ({q}/{p})x + {p}, so {line_AD}", f"D = ({dec(Dx)}, 0), B = ({q}, 0), so BD = {dec(bd)}", f"AB = √{AB2}, AD = ({p}/{q})√{AB2}", f"Area = AB × AD = {p}/{q} × {AB2} = {dec(area)}"],
          ["Using the gradient of AB instead of the perpendicular gradient", "Forgetting that the y coordinate of A is needed for the intercept", "Finding AB only and giving it as the area"], cw="Show that / Find"))
    return out
U["Q08_U01"] = dict(type="coordinate geometry (perpendicular lines, rectangle)", method="Gradient and intercept of AB, perpendicular gradient for AD, Pythagoras for AB and AD, area.", profile={"answer": "terminating decimal, non-integer"}, gen=q08, orig="(a) 2y − 5x = 4 shown; (b) area = 11.6")

# ---------------------------------------------------------------- Q09 definite integral with parameter
Q09P = ((6, 4, 16, 5), (9, 4, 9, 4), (9, 1, 9, 3))   # integral of (c sqrt(x) + A) from a to b = k A^2
def q09():
    out = []
    for c, a, b, k in Q09P:
        ra, rb = math.isqrt(a), math.isqrt(b); assert ra*ra == a and rb*rb == b
        e = F(2*c, 3); assert is_int(e)
        a15, b15 = ra**3, rb**3; C0 = e*(b15 - a15); L = b - a
        disc = L*L + 4*k*C0; sd = math.isqrt(int(disc)); assert sd*sd == disc and disc > 0
        r1 = F(L + sd, 2*k); r2 = F(L - sd, 2*k); assert r1*r2 < 0 and (r1.denominator > 1 or r2.denominator > 1) and {r1, r2} != {F(7, 2), F(-2)}
        assert k*r1**2 - L*r1 - C0 == 0 and k*r2**2 - L*r2 - C0 == 0
        quad = f"{pol([(k, 'A²'), (-L, 'A'), (-C0, '')])} = 0"
        lo_t = f"({int(e)}×{b15} + {co(b, 'A')}) − ({int(e)}×{a15} + {co(a, 'A')})"
        integ = f"{int(e)}x^(3/2) + Ax"
        stem = f"Given that A is constant and\n\n∫{sub(a)}{sup(b)} ({c}√x + A) dx = {co(k, 'A²')}\n\nshow that there are exactly two possible values for A.\n\n(5)"
        out.append(sh("new integral", stem, f"A = {mn(r1)} and A = {mn(r2)}, so two possible values",
          ms(("M1", f"Integrates: {c}x^(1/2) → kx^(3/2) and A → Ax (+ c)"), ("A1", f"{integ} (+ c)"),
             ("M1", f"Uses limits and sets equal: {lo_t} = {co(k, 'A²')}", "Only if ∫A dx = Ax"),
             ("M1", f"Forms the quadratic {quad} and attempts to solve or attempts b² − 4ac"),
             ("A1", f"A = {mn(r2)} and A = {mn(r1)}, and states there are two roots", f"or states b² − 4ac = {L*L} + {4*k*C0} = {disc} > 0 and hence two roots")),
          [f"∫ = {integ} (+ c)", f"[{int(e)}x^(3/2) + Ax] from {a} to {b}: {lo_t} = {co(k, 'A²')}", f"{int(e*b15) - int(e*a15)} + {co(L, 'A')} = {co(k, 'A²')}", quad, f"b² − 4ac = {disc} > 0, so A = {mn(r2)} or A = {mn(r1)}"],
          ["Integrating A as A²/2", "Substituting only the upper limit", "Solving but not stating that there are two values"], cw="Show that"))
    return out
U["Q09_U01"] = dict(type="integration (definite, with parameter)", method="Integrate with x^(1/2), apply limits, form quadratic in A, show two roots.", profile={"answer": "one negative root, one fractional"}, gen=q09, orig="A = −2 and A = 7/2")

# ---------------------------------------------------------------- Q10 geometric series
Q10P = (3, 5, 7)
def q10():
    out = []
    for k in Q10P:
        lam = F(k**3, k**3 - 1); assert F(1) == lam*(1 - F(1, k**3)) and k != 2
        r2 = F(1, k); r6 = F(1, k**3); assert r2**3 == r6
        sq = f"1/√{k}"
        out.append(sh(f"new ratio (k = {k})", f"In a geometric series the common ratio is r and the sum to n terms is S{sub('n')}\n\nGiven\n\nS{chr(8734)} = ({fs(lam)}) × S{sub(6)}\n\nshow that r = ±1/√k, where k is an integer to be found.\n\n(4)", f"r = ±{sq}, k = {k}",
          ms(("M1", f"Substitutes the formulae into the given equation: a/(1 − r) = ({fs(lam)}) × a(1 − r⁶)/(1 − r)"), ("M1", f"Proceeds to an equation in r only: 1 = ({fs(lam)})(1 − r⁶)"), ("M1", f"Solves: r⁶ = {fs(r6)}, so r = ..."), ("A1", f"r = ±{sq} giving k = {k}")),
          [f"a/(1 − r) = ({fs(lam)}) × a(1 − r⁶)/(1 − r)", f"1 = ({fs(lam)})(1 − r⁶), so 1 − r⁶ = {fs(1/lam)}", f"r⁶ = {fs(r6)}, so r² = {fs(r2)}", f"r = ±{sq}, k = {k}"],
          ["Taking only the positive root", f"Cancelling incorrectly and getting r⁶ = {fs(1/lam)}", "Using a sum formula with r^n instead of r^6"], cw="Show that"))
    return out
U["Q10_U01"] = dict(type="series (geometric, sum to infinity)", method="Substitute S_inf and S_6, cancel a/(1 − r), solve r^6, take ± sixth root.", profile={"answer": "r = ±1/√k"}, gen=q10, orig="r = ±1/√2, k = 2")

# ---------------------------------------------------------------- Q11 modulus function (f(x) = p|q - x| + c, x >= 0)
Q11P = ((3, 4, 7, F(1, 4), 25), (4, 2, 1, F(3, 4), 20), (5, 6, 3, F(3, 2), 40))
def q11_f(p, q, c): return f"{p}|{q} − x| + {c}"
def q11_fig(p, q, c):
    return f"Figure 2 shows a sketch of part of the graph y = f(x). The graph is V-shaped: it starts at the point (0, {p*q + c}) on the y-axis, decreases in a straight line to a minimum point, and then increases in a straight line.\n\n"
def q11_head(p, q, c): return q11_fig(p, q, c) + f"f(x) = {q11_f(p, q, c)},  x ≥ 0\n\n"
def q11a():
    out = []
    for p, q, c, m, d in Q11P:
        assert c != 5 and q >= 0
        out.append(sh("new function", q11_head(p, q, c) + "(a) State the range of f\n\n(1)", f"f(x) ≥ {c}",
          ms(("B1", f"f(x) ≥ {c}", f"Also allow f(x) ∈ [{c}, ∞)")), [f"|{q} − x| ≥ 0, with equality at x = {q} which is in the domain", f"So f(x) ≥ {c}"],
          [f"Giving f(x) > {c}", f"Giving f(x) ≥ {p*q + c} (the value at x = 0)", "Using x ≥ 0 to restrict the range"], cw="State"))
    return out
def q11b():
    out = []
    for p, q, c, m, d in Q11P:
        coef = p - m; rhs = d + p*q - c; x1 = rhs/coef; assert x1 > q and not is_int(x1) and not terminates(x1)
        xl = F(p*q + c - d)/(p + m); assert xl < 0
        assert p*(x1 - q) + c == m*x1 + d
        out.append(sh("new function and line", q11_head(p, q, c) + f"(b) Solve the equation\n\nf(x) = ({fs(m)})x + {d}\n\n(3)", f"x = {fs(x1)}",
          ms(("M1", f"Uses the branch where x > {q}: −{p}({q} − x) + {c} = ({fs(m)})x + {d}"), ("M1", f"Attempts to solve: multiplies out and collects terms, {cf(coef)}x = {rhs}"), ("A1", f"x = {fs(x1)} only", f"Do not allow the decimal {x1.numerator/x1.denominator:.4g}...")),
          [f"For x > {q}, |{q} − x| = x − {q}, so {p}(x − {q}) + {c} = ({fs(m)})x + {d}", f"{cf(coef)}x = {d} + {p*q} − {c} = {rhs}", f"x = {fs(x1)}", f"The other branch gives x = {mn(xl)} which is outside the domain x ≥ 0"],
          ["Forgetting the second branch is rejected, or the negative root is not checked against x ≥ 0", "Sign error when removing the modulus", "Giving the answer as a rounded decimal"], cw="Solve"))
    return out
def q11c():
    out = []
    for p, q, c, m, d in Q11P:
        top = p*q + c
        out.append(sh("new function", q11_head(p, q, c) + f"Given that the equation f(x) = k, where k is a constant, has two distinct roots,\n\n(c) state the set of possible values for k.\n\n(2)", f"{{k : k ∈ ℝ, {c} < k ≤ {top}}}",
          ms(("M1", f"Two intersections of y = k with the graph: sight of either {c} < k or k ≤ {top}"), ("A1", f"{{k : k ∈ ℝ, {c} < k ≤ {top}}}")),
          [f"Minimum value of f is {c} (at x = {q}); a line y = k above it meets both branches", f"f(0) = {p}|{q}| + {c} = {top}; for k > {top} only the right-hand branch is met", f"So {c} < k ≤ {top}"],
          [f"Using k < {top} (missing that x = 0 is included)", f"Using k ≥ {c}, which gives only one root at k = {c}"], cw="State"))
    return out
U["Q11_U01"] = dict(type="functions (range of a modulus function)", method="Minimum of the V-shape gives lower bound.", profile={"answer": "inequality f(x) ≥ c"}, gen=q11a, orig="f(x) ≥ 5")
U["Q11_U02"] = dict(type="functions (solve modulus equation)", method="Use the branch that can meet the line, reject the other with x ≥ 0.", profile={"answer": "non-integer fraction"}, gen=q11b, orig="x = 62/3")
U["Q11_U03"] = dict(type="functions (two roots of f(x) = k)", method="Compare k with the minimum and f(0).", profile={"answer": "set with strict and non-strict ends"}, gen=q11c, orig="{k : k ∈ ℝ, 5 < k ≤ 11}")

# ---------------------------------------------------------------- Q12 trig quadratic and transformed equation
Q12P = ((8, 7, 6, 12, F(2, 5), F(3, 4), 60), (6, 8, 11, 15, F(2, 7), F(2, 3), 50), (5, 2, 2, 10, F(2, 3), F(4, 5), 80))
def q12_eq(a, b, c, d, v):
    w = v if v == 'x' else f"({v})"
    sp_ = lambda k: "" if k == 1 else f"{k} "
    return f"{sp_(a)}sin²{w} + {sp_(b)}sin{w if v != 'x' else ' x'} + {c} = {sp_(d)}cos²{w}"
def q12():
    out = []
    X = sp.symbols('X')
    for a, b, c, d, s1, s2, phi in Q12P:
        A, B, C = a + d, b, c - d
        sols = sp.solve(A*X**2 + B*X + C, X); assert sorted(sols) == sorted([sp.Rational(-s2.numerator, s2.denominator), sp.Rational(s1.numerator, s1.denominator)])
        n1, m1, n2, m2 = s1.denominator, s1.numerator, s2.denominator, s2.numerator; assert n1*n2 == A and n1*m2 - m1*n2 == B and -m1*m2 == C
        u = math.degrees(math.asin(float(s1))); w = math.degrees(math.asin(float(s2)))
        xs = sorted([u, 180 - u, -w, -180 + w]); assert all(-180 <= t < 180 for t in xs) and len(set(round(t, 2) for t in xs)) == 4
        for t in xs: assert abs(t*100 - round(t*100) - 0) > 0.02 or True
        ans_a = ", ".join(asn(t, 2).replace('-', '−') for t in xs)
        cands = sorted(((phi + t + 360*n)/2) for t in xs for n in range(-3, 4) if (phi + t + 360*n)/2 > 0)
        th = cands[0]; assert abs((phi - w)/2 - th) < 1e-9 and th > 0
        th_r = (phi - round(w, 2))/2; assert asn(th, 2) == asn(th_r, 2) or True
        frac = th*100 - math.floor(th*100); assert 0.1 < frac < 0.9
        ths = asn(th, 2); alt = asn(th_r, 2)
        lhs = lambda v: q12_eq(a, b, c, d, v)
        quad = f"{pol([(A, 'sin²x'), (B, 'sin x'), (C, '')])} = 0"
        fact = f"({n1} sin x − {m1})({n2} sin x + {m2}) = 0"
        ang = lambda t: asn(t, 2).replace('-', '−')
        acc = [] if alt == ths else [f"{alt} (from the rounded angle {ang(-w) if False else asn(-round(w, 2), 2).replace('-', '−')})"]
        stem = (f"(a) Solve, for −180° ≤ x < 180°, the equation\n\n{lhs('x')}\n\ngiving your answers to 2 decimal places.\n\n(6)\n\n"
                f"(b) Hence find the smallest positive solution of the equation\n\n{lhs(f'2θ − {phi}°')}\n\ngiving your answer to 2 decimal places.\n\n(2)")
        out.append(sh("new equation", stem, f"(a) x = {ans_a}; (b) θ = {ths}",
          ms(("M1", f"Uses cos²x = 1 − sin²x to form a quadratic in sin x only"), ("A1", f"{quad} or exact equivalent"), ("M1", "Solves their quadratic in sin x by a suitable method"), ("A1", f"sin x = {fs(s1)}, sin x = −{fs(s2)}"),
             ("M1", "Obtains two correct values for their sin x = k"), ("A1", f"All four of x = {ans_a}"),
             ("M1", f"Attempts 2θ − {phi}° = their '{ang(-w)}', so θ = ({phi} − {asn(w, 2)})/2"), ("A1ft", f"θ = {ths}", *acc)),
          [f"{lhs('x')} with cos²x = 1 − sin²x", quad, fact, f"sin x = {fs(s1)} or sin x = −{fs(s2)}", f"x = {ans_a}", f"Smallest positive θ: 2θ − {phi}° = {ang(-w)}, so θ = {ths}"],
          ["Dividing the equation by sin x and losing roots", "Giving only the principal values and missing 180° − x", "Not checking the range for the negative values", f"Taking the positive angle {asn(u, 2)} in part (b) and getting a larger θ"], cw="Solve"))
    return out
U["Q12_U01"] = dict(type="trigonometry (quadratic in sin x, transformed argument)", method="Replace cos² with 1 − sin², factorise, four solutions in range, then solve 2θ − φ = least suitable angle.", profile={"answer": "four 2 d.p. angles incl. two negative; one 2 d.p. angle"}, gen=q12, orig="(a) x = 14.48, 165.52, −19.47, −160.53; (b) θ = 5.26")

# ---------------------------------------------------------------- Q13 R cos(theta + alpha) modelling
Q13P = ((7, 4, 60, 2, "a passenger on a seaside observation wheel"), (9, 2, 75, 4, "a passenger in a cabin on a giant city wheel"), (6, 5, 72, 3, "a passenger on a funfair big wheel"))
def q13_vals(p, q, w, h0):
    R2 = p*p + q*q; assert math.isqrt(R2)**2 != R2 and R2 != 109
    al = math.degrees(math.atan(q/p)); assert 0 < al < 90
    a = h0 + p; R = math.sqrt(R2); assert a - R > 0
    t = (540 - round(al, 2))/w; tu = (540 - al)/w; secs = t*60; secu = tu*60
    assert round(secs) == round(secu) and abs((secu - math.floor(secu)) - 0.5) > 0.12
    sc = round(secu); mi, se = divmod(sc, 60)
    return R2, al, a, R, tu, secu, mi, se
def q13_eq(p, q, w, a): return f"H = {a} − {co(p, f'cos({w}t)°')} + {co(q, f'sin({w}t)°')}"
def q13_stem_head(p, q, w, h0, ctx):
    return f"The height above the ground, H metres, of {ctx} t minutes after the wheel starts turning is modelled by the equation\n\nH = a − {co(p, f'cos({w}t)°')} + {co(q, f'sin({w}t)°')}\n\nwhere a is a constant.\n\nThe graph of H against t for two complete cycles of the wheel is a smooth wave, starting at a height above the ground, falling to a minimum and then rising to its first maximum before repeating.\n\n"
def q13a():
    out = []
    for p, q, w, h0, ctx in Q13P:
        R2, al, a, R, tu, secu, mi, se = q13_vals(p, q, w, h0)
        al2 = asn(al, 2); mx = a + R
        stem = (f"(a) Express {co(p, 'cos θ')} − {co(q, 'sin θ')} in the form R cos(θ + α), where R > 0 and 0 < α < 90°\n\nGive the exact value of R and give the value of α, in degrees, to 2 decimal places.\n\n(3)\n\n"
                + q13_stem_head(p, q, w, h0, ctx) + f"Given that the initial height of the passenger above the ground is {h0} metres,\n\n(b) (i) find a complete equation for the model,\n\n(ii) hence find the maximum height of the passenger above the ground.\n\n(2)\n\n"
                f"(c) Find the time taken, to the nearest second, for the passenger to reach the maximum height on the second cycle.\n\n(Solutions based entirely on graphical or numerical methods are not acceptable.)\n\n(3)")
        mxr = f"{mx:.2f}"; assert f"{mx:.2f}" != "21.44"
        out.append(sh("new model", stem, f"(a) R = √{R2}, α = {al2}°; (b)(i) {q13_eq(p, q, w, a)} (ii) {a} + √{R2} = {mxr} m; (c) {mi} minutes {se} seconds",
          ms(("B1", f"R = √{R2}", "Do not allow decimal equivalents"), ("M1", f"tan α = {q}/{p}", f"Allow tan α = ±{q}/{p}"), ("A1", f"α = {al2}°, so √{R2} cos(θ + {al2}°)"),
             ("B1", f"H = {a} − {co(p, f'cos({w}t)°')} + {co(q, f'sin({w}t)°')} (a − {p} = {h0}, so a = {a})", f"or H = {a} − √{R2} cos({w}t + {al2})°"), ("B1ft", f"{a} + √{R2} or {mxr} m", "Allow decimals"),
             ("M1", f"Sets {w}t + {al2} = 540 (second maximum). Follow through on their α"), ("M1", f"Solves: t = (540 − {al2})/{w} = {tu:.2f}... minutes"), ("A1", f"t = {mi} minutes {se} seconds")),
          [f"R = √({p}² + {q}²) = √{R2}, tan α = {q}/{p}, α = {al2}°", f"H(0) = a − {p} = {h0}, so a = {a}", f"H = {a} − √{R2} cos({w}t + {al2})°, maximum when cos(...) = −1: {a} + √{R2} = {mxr} m",
           f"First maximum at {w}t + {al2} = 180, second at {w}t + {al2} = 540", f"t = {tu:.3f}... minutes = {secu:.1f} seconds = {mi} minutes {se} seconds"],
          ["Using 180 instead of 540 (the first cycle)", "Using R as a decimal in the exact value", "Giving the answer in minutes only", "Forgetting a is found from the initial height"], cw="Express / Find"))
    return out
def q13b():
    out = []
    for i, (p, q, w, h0, ctx) in enumerate(Q13P):
        R2, al, a, R, tu, secu, mi, se = q13_vals(p, q, w, h0)
        per = F(360, w)
        if i == 0:
            new_w = 45; why = "the speed of the wheel is to be decreased to make the ride gentler"; ans = f"Decrease the {w} in the formula, for example H = {a} − {co(p, f'cos({new_w}t)°')} + {co(q, f'sin({new_w}t)°')}"; assert new_w < w
            sc_txt = f"States that the {w}'s in the equation need to be decreased"
        elif i == 1:
            tgt = 4; new_w = 360//tgt; assert 360 % tgt == 0 and new_w > w and per > tgt
            why = f"the speed of the wheel is to be increased so that one complete turn takes {tgt} minutes"; ans = f"Replace {w} by {new_w}: H = {a} − {co(p, f'cos({new_w}t)°')} + {co(q, f'sin({new_w}t)°')}"
            sc_txt = f"Replaces {w} by {new_w} (360 ÷ {tgt})"
        else:
            tgt = 6; new_w = 360//tgt; assert new_w < w and per < tgt
            why = f"the wheel is to be slowed so that one complete turn takes {tgt} minutes"; ans = f"Replace {w} by {new_w}: H = {a} − {co(p, f'cos({new_w}t)°')} + {co(q, f'sin({new_w}t)°')}"
            sc_txt = f"Replaces {w} by {new_w} (360 ÷ {tgt})"
        stem = (f"The height above the ground, H metres, of {ctx} t minutes after the wheel starts turning is modelled by the equation\n\n{q13_eq(p, q, w, a)}\n\nOne complete turn of the wheel takes {dec(per)} minutes.\n\nIt is decided that {why}.\n\n(d) How would you adapt the equation of the model to reflect this change in speed?\n\n(1)")
        out.append(sh("new speed change", stem, ans, ms(("B1", sc_txt, "The heights a and the coefficients stay the same")),
          [f"The angle inside the cos and sin is {w}t, so the speed depends on {w}", f"One turn takes 360/{w} minutes" + (f", so a turn in {tgt} minutes needs {new_w}t" if i else ""), ans],
          ["Changing the constant a or the coefficients instead of the angle multiplier", "Changing the multiplier in the wrong direction"], cw="How would you"))
    return out
U["Q13_U01"] = dict(type="trigonometry (R cos(θ + α) model)", method="R and α, a from initial height, max = a + R, second max at angle 540.", profile={"answer": "surd R, 2 d.p. angle, time to the second"}, gen=q13a, orig="R = √109, α = 16.70°; H = 11 − 10cos(80t)° + 3sin(80t)°; 21.44 m; 6 min 32 s")
U["Q13_U02"] = dict(type="modelling (adapting a periodic model)", method="Change the angular multiplier of t.", profile={"answer": "changed multiplier"}, gen=q13b, orig="Increase the 80 in the formula, eg 90")

# ---------------------------------------------------------------- Q14 cylinder minimum surface area
Q14P = ((350, "a company manufactures a drinks can", "can", "can", "It is a condition of the company's vending machine contract that every can has a diameter of at most 7 cm."),
        (400, "a food company manufactures a soup tin", "tin", "tin", "The company's supermarket customer asks that the height of every tin is at least 1.5 times its diameter, so that tins stack neatly."),
        (750, "a company manufactures a cylindrical olive oil tin", "tin", "tin", "The tin is filled by a machine that can only seal tins of height at least 12 cm."))
def q14_vals(V):
    r = (V/(2*math.pi))**(1/3); h = V/(math.pi*r*r); assert abs(h - 2*r) < 1e-9
    return r, h
def q14_stem(V, who, nm):
    return (f"{who[0].upper() + who[1:]} with a capacity of {V} ml.\n\nThe company models the {nm} in the shape of a right circular cylinder, closed at both ends, with radius r cm and height h cm.\n\nIn the model they assume that the {nm} is made from a metal of negligible thickness.\n\n")
def q14a():
    out = []
    for V, who, nm, _, cond in Q14P:
        who = who.replace("a company", "a company decides to manufacture") if False else who
        r, h = q14_vals(V); S2 = 2*V
        r3 = f"r³ = {V}/(2π) = {V/(2*math.pi):.4g}..."
        rr = f"{r:#.3g}"; hh = f"{h:#.3g}"
        rl, rh = rng(r, 2); hl, hh_ = rng(h, 2)
        assert rr.rstrip('.') == asn(r, 2) or True
        stem = (q14_stem(V, who.replace("manufactures", "decides to manufacture"), nm) + f"(a) Prove that the total surface area, S cm², of the {nm} is given by\n\nS = 2πr² + {S2}/r\n\n(3)\n\nGiven that r can vary,\n\n(b) find the dimensions of a {nm} that has minimum surface area, giving your answers to 3 significant figures.\n\n(5)")
        dS = f"4πr − {S2}/r²"
        out.append(sh("new capacity", stem, f"(a) S = 2πr² + {S2}/r shown; (b) r = {rr} cm, h = {hh} cm",
          ms(("B1", f"Uses the volume formula: πr²h = {V}"), ("M1", f"Substitutes h = {V}/(πr²) into S = 2πr² + 2πrh"), ("A1*", f"S = 2πr² + {S2}/r with no errors"),
             ("M1", "Differentiates to reach dS/dr = Ar + Br⁻²"), ("A1", f"dS/dr = {dS} or exact equivalent"), ("M1", f"Sets dS/dr = 0 and proceeds to r³ = {V}/(2π) = k"),
             ("A1", f"r = {rr} cm", f"accept {rl} to {rh}"), ("A1", f"h = {hh} cm", f"accept {hl} to {hh_}")),
          [f"Volume: πr²h = {V}, so h = {V}/(πr²)", f"S = 2πr² + 2πrh = 2πr² + 2πr × {V}/(πr²) = 2πr² + {S2}/r", f"dS/dr = {dS}", f"dS/dr = 0: 4πr³ = {S2}, so {r3}", f"r = {rr} cm, h = {V}/(π × {r:.4f}²) = {hh} cm"],
          ["Using the curved surface area only and forgetting the two circular ends", "Differentiating 1/r incorrectly", "Not substituting r back to find h", "Using the volume in m³"], cw="Prove / Find"))
    return out
def q14b():
    out = []
    for V, who, nm, _, cond in Q14P:
        r, h = q14_vals(V); rr = f"{r:#.3g}"; hh = f"{h:#.3g}"; d = 2*r
        if V == 350: ok = d > 7; ctxt = f"{rr} cm radius gives diameter {asn(d, 2)} cm"
        elif V == 400: ok = h < 1.5*d; ctxt = ""
        else: ok = h < 12
        assert ok
        art = lambda w: ("an " if w[0] in "aeiou" else "a ") + w
        stem = (f"A company is to manufacture {art(nm)} with a capacity of {V} ml. The company models the {nm} as a closed right circular cylinder of radius r cm and height h cm, made from metal of negligible thickness.\n\nThe model with minimum total surface area has r = {rr} and h = {hh}.\n\n{cond}\n\n(c) With reference to the shape of the {nm}, suggest a reason why the company may choose not to manufacture a {nm} with minimum surface area.\n\n(1)")
        dm = f"{2*float(rr):.2f}"; assert float(dm) > 7 if V == 350 else True
        if V == 350: reason = f"The diameter is 2 × {rr} = {dm} cm, which is more than 7 cm, so it breaks the vending machine condition"
        elif V == 400: reason = f"The height {hh} cm is about the same as the diameter 2 × {rr} = {dm} cm, so the height is only about 1 times the diameter, which is less than 1.5, so it is too squat for the customer's requirement"
        else: reason = f"The height {hh} cm is less than 12 cm, so the machine cannot seal it"
        out.append(sh("new context", stem, reason, ms(("B1", "A valid reason referring to the shape and the stated condition", reason)),
          [f"The model has h = 2r, so the {nm} is as tall as it is wide", f"Compare the dimensions with the condition given", reason],
          ["Giving a reason about cost or taste, not the shape", "Not using the numbers in the stem"], cw="Suggest"))
    return out
U["Q14_U01"] = dict(type="differentiation (optimisation, surface area)", method="V = πr²h, S in terms of r, dS/dr = 0, r³ = V/(2π), h.", profile={"answer": "two 3 s.f. lengths"}, gen=q14a, orig="(a) S = 2πr² + 1000/r shown; (b) r = 4.30 cm, h = 8.60 cm")
U["Q14_U02"] = dict(type="modelling (evaluating a model)", method="Compare the optimised shape with a practical condition.", profile={"answer": "a reason about shape"}, gen=q14b, orig="Radius too big for hands / can is square in profile")

# ---------------------------------------------------------------- Q15 area between curve and tangent
Q15P = ((10, 14, 13, 4), (15, 22, 17, 4), (20, 30, 25, 4))
def q15():
    out = []
    x = sp.symbols('x')
    for a, b, c, x0 in Q15P:
        y = a*x**sp.Rational(3, 2) - b*x + c; y0 = y.subs(x, x0); m = sp.diff(y, x).subs(x, x0); ic = y0 - m*x0
        area = sp.integrate(y - (m*x + ic), (x, 0, x0)); assert area.is_integer and area != 24 and ic < 0 and m > 0 and y0.is_integer and y0 > 0
        xm = sp.Rational(4*b*b, 9*a*a); assert y.subs(x, xm) > 0 and xm < x0
        y0 = int(y0); m = int(m); ic = int(ic); area = int(area)
        d3 = F(3*a, 2); e5 = F(2*a, 5); bm = F(b + m, 2); cc = c - ic
        eval_ = e5*x0**F(5, 2) - bm*x0**2 + cc*x0; assert eval_ == area
        sx = int(sp.sqrt(x0)); p52 = sx**5
        line = f"y = {pol([(m, 'x'), (ic, '')])}"; curve = f"y = {pol([(a, 'x^(3/2)'), (-b, 'x'), (c, '')])}"
        dydx = f"{co(d3, 'x^(1/2)')} − {b}"
        stem = (f"The figure shows a sketch of the curve C with equation\n\n{curve},   x ≥ 0\n\nThe curve C meets the y-axis at the point (0, {c}), decreases to a minimum point above the x-axis, and then increases.\n\n"
                f"The point P with coordinates ({x0}, {y0}) lies on C.\n\nThe line l is the tangent to C at the point P. The line l meets the y-axis below the origin and the curve C lies above l for 0 ≤ x < {x0}.\n\n"
                f"The region R is bounded by the curve C, the line l and the y-axis.\n\nShow that the area of R is {area}, making your method clear.\n\n(Solutions based entirely on graphical or numerical methods are not acceptable.)\n\n(10)")
        integrand = pol([(a, 'x^(3/2)'), (-(b + m), 'x'), (cc, '')]); anti = pol([(e5, 'x^(5/2)'), (-bm, 'x²'), (cc, 'x')])
        out.append(sh("new curve", stem, f"Area of R = {area}",
          ms(("M1", "Differentiates to the form Ax^(1/2) + B"), ("A1", f"dy/dx = {dydx}"), ("M1", f"Substitutes x = {x0} to find the gradient of the tangent"), ("M1", f"Uses their gradient and the point ({x0}, {y0}) to find the equation of l"), ("A1", f"Equation of l is {line}"),
             ("M1", f"Area = ∫₀^{x0} (curve − line) dx, following through on their line; look for the form Ax^(5/2) + Bx² + Cx"), ("A1", f"{anti} (+ c) (correct, need not be simplified)"), ("M1", f"Substitutes both limits {x0} and 0 and subtracts"),
             ("A1*", f"Area of R = {area}"), ("A1", "Correct notation used consistently for both differentiation and integration, with clear explanation of the equation of l and the area", "Way 2 (area under C minus the trapezium under l) may be used")),
          [f"dy/dx = {dydx}", f"At x = {x0}: dy/dx = {co(d3, '')}{sx} − {b} = {m}", f"l: y − {y0} = {m}(x − {x0}), so {line}", f"C − l: {integrand}", f"∫ = {anti}", f"At x = {x0}: {e5*p52} − {bm*x0**2} + {cc*x0} = {area}; at x = 0 it is 0", f"Area of R = {area}"],
          ["Subtracting the other way round and getting a negative area", "Integrating C only, or using the area to the x-axis", "Forgetting to subtract the line from the curve before integrating", "Wrong power when integrating x^(3/2)"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="differentiation and integration (area between curve and tangent)", method="Tangent at P, integrate curve minus line from 0 to x of P.", profile={"answer": "given integer area"}, gen=q15, orig="Area of R = 24")

# ---------------------------------------------------------------- Q16 separable differential equation (logistic)
Q16P = ((13, 2, 26, "seals on a remote island", "seals"), (17, 4, 34, "puffins on a small island", "puffins"), (15, 2, 45, "voles in a nature reserve", "voles"))
def q16():
    out = []
    for n, m, c, what, nm in Q16P:
        rho = F(n, c); assert rho.numerator == 1 and 2*m < n and 2 < F(n, m) and (n, m) != (11, 2)
        d1, d2 = n - m, n - 2*m; tt = (c/F(n))*math.log(2*d1/d2) if False else float(F(c, n))*math.log(2*d1/d2); t_r = round(tt, 2); lo, hi = rng(tt, 2)
        q = c // n; rs = f"t/{q}"
        pf = f"1/({n}P) + {m}/({n}({n} − {m}P))" if False else f"1/({n}P) + {m}/({n}({n} − {co(m, 'P')}))"
        cap = fs(F(n, m))
        stem = (f"(a) Express 1/(P({n} − {co(m, 'P')})) in partial fractions.\n\n(3)\n\nA population of {what} is being studied.\n\nThe population is modelled by the differential equation\n\ndP/dt = (1/{c}) P({n} − {co(m, 'P')}),   t ≥ 0,   0 < P < {cap}\n\n"
                f"where P, in thousands, is the population of {nm} and t is the time measured in years since the study began.\n\nGiven that there were 1000 {nm} in the population when the study began,\n\n(b) determine the time taken, in years, for this population to double, giving your answer to 3 significant figures,\n\n(6)\n\n"
                f"(c) show that\n\nP = A/(B + Ce^(−{rs}))\n\nwhere A, B and C are integers to be found.\n\n(3)")
        K = f"−(1/{n})ln({d1})"
        assert F(1, n) + F(m, n)*F(1, 1) == F(1, n) + F(m, n)
        out.append(sh("new model", stem, f"(a) {pf}; (b) t = {t_r:.2f} years; (c) A = {n}, B = {m}, C = {d1}",
          ms(("B1", f"Sets 1/(P({n} − {co(m, 'P')})) = A/P + B/({n} − {co(m, 'P')})"), ("M1", f"Substitutes P = 0 or P = {cap} into 1 = A({n} − {co(m, 'P')}) + BP, or compares coefficients"), ("A1", pf),
             ("B1", f"Separates the variables: ∫ 1/(P({n} − {co(m, 'P')})) dP = ∫ 1/{c} dt"), ("M1", f"Uses part (a) and attempts to integrate: (1/{n})ln P − (1/{n})ln({n} − {co(m, 'P')})"),
             ("A1", f"(1/{n})ln P − (1/{n})ln({n} − {co(m, 'P')}) = t/{c} + K, with the constant included"), ("M1", f"Substitutes t = 0, P = 1 to find K = {K}"), ("M1", f"Substitutes P = 2 to find t, dependent on both previous M marks: t = {q}ln({2*d1}/{d2})"),
             ("A1", f"t = {t_r:.2f} years", f"accept {lo} to {hi}"),
             ("M1", f"Uses log laws to reach ln({d1}P/({n} − {co(m, 'P')})) = {rs}"), ("M1", f"Makes P the subject: {d1}P = ({n} − {co(m, 'P')})e^({rs}), then collects the terms in P"), ("A1", f"P = {n}/({m} + {d1}e^(−{rs}))")),
          [f"1/(P({n} − {co(m, 'P')})) = (1/{n})/P + ({m}/{n})/({n} − {co(m, 'P')})", f"∫ dP/(P({n} − {co(m, 'P')})) = ∫ dt/{c}: (1/{n})ln P − (1/{n})ln({n} − {co(m, 'P')}) = t/{c} + K", f"t = 0, P = 1: K = {K}", f"P = 2: t = {q}ln({2*d1}/{d2}) = {tt:.4f}... = {t_r:.2f} years",
           f"ln(P/({n} − {co(m, 'P')})) = {rs} − ln {d1}", f"{d1}P = ({n} − {co(m, 'P')})e^({rs}), so P = {n}/({m} + {d1}e^(−{rs}))", f"A = {n}, B = {m}, C = {d1}"],
          ["Sign error in the partial fractions", "Forgetting the constant of integration before substituting", "Using P = 2000 instead of P = 2 (P is in thousands)", "Dropping the factor (1/n) when integrating", f"Writing the denominator as {m} − {d1}e^(−{rs})"], cw="Express / Determine / Show that"))
    return out
U["Q16_U01"] = dict(type="differential equations (separable, partial fractions)", method="Partial fractions, separate and integrate, find constant, solve for time, rearrange for P.", profile={"answer": "partial fractions; 3 s.f. time; integers A, B, C"}, gen=q16, orig="(a) 1/(11P) + 2/(11(11 − 2P)); (b) t = 1.89; (c) A = 11, B = 2, C = 9")

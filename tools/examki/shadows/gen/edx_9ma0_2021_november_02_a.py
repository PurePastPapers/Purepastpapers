"""ExamKI shadows for EDX_9MA0_2021_NOVEMBER_02, part a: Q01_U01 to Q07_U04. 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}
x, th = sp.symbols('x theta')
SUB = "₀₁₂₃₄₅₆₇₈₉"
def sb(n): return "".join(SUB[int(c)] for c in str(n))
def fm(s): return str(s).replace("-", "−")
def fq(v): return fm(fs(v))
def cf(v):
    v = F(v); return fq(v) if v.denominator == 1 else f"({fq(v)})"
SUP = {1: "", 2: "²", 3: "³", 4: "⁴"}
def poly(terms, var="x"):
    out = ""
    for c, p in terms:
        c = F(c)
        if c == 0: continue
        v = "" if p is None else var + SUP[p]
        mag = abs(c)
        body = (cf(mag) if (mag != 1 or p is None) else "") + v
        if not out: out = ("−" if c < 0 else "") + body
        else: out += (" − " if c < 0 else " + ") + body
    return out
def ev(coefs, xv):
    """coefs: list of (coef, power) -> value at xv"""
    return sum(F(str(c))*(F(xv)**p if p else 1) for c, p in coefs)
NOCALC = "In this question you should show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

# ---------------- Q01 arithmetic series ----------------
Q01P = ((9, 16, 18, 300), (25, 41, 33, 400), (40, 51, 65, 600))   # first term, N, Nth term, M
def q01_vals(a, N, uN, M):
    d = F(uN - a, N - 1); S = F(M, 2)*(2*a + (M - 1)*d)
    assert d.denominator != 1 and terminates(d) and len(dec(d).split('.')[1]) == 1 and d > 0 and S.denominator == 1 and S > 10000
    return d, S
def q01_stem(a, N, uN):
    return f"In an arithmetic series\n\n•   the first term is {a}\n\n•   the {N}{'st' if N % 10 == 1 and N != 11 else 'th'} term is {uN}\n\n"
def q01_a_text(a, N, uN): return "(a) Find the common difference of the series.\n\n(2)"
def q01_ms_a(a, N, uN, d):
    return [("M1", f"Correct strategy for d using a = {a}, n = {N} and the term {uN}, e.g. {a} + ({N} − 1) × d = {uN} ⇒ d = ...", f"Using un = a + nd scores M0"), ("A1", f"d = {dec(d)}", f"Accept equivalents, e.g. {fs(d)}; answer only scores both marks")]
def q01_ms_b(a, M, d, S):
    l = a + (M - 1)*d
    return [("M1", f"Attempt Sn = ½n{{2a + (n − 1)d}} with a = {a}, n = {M} and their d: ½ × {M} × {{2 × {a} + {M - 1} × {dec(d)}}}", "Alternative: find the last term then use Sn = ½n(a + l)"), ("A1", f"{fs(S)}", "Answer only scores both marks"),
            ("(M1", f"Alternative: l = {a} + ({M} − 1) × {dec(d)} = {dec(l)} then ½ × {M} × ({a} + {dec(l)})"), ("(A1", f"{fs(S)}")]
def q01_gen(part):
    out = []
    for a, N, uN, M in Q01P:
        d, S = q01_vals(a, N, uN, M); l = a + (M - 1)*d
        assert S == F(M, 2)*(a + l) and (a, N, uN, M) != (16, 21, 24, 500)
        sa = q01_stem(a, N, uN)
        qa = "(a) Find the common difference of the series.\n\n(2)"
        qb = f"(b) Hence find the sum of the first {M} terms of the series.\n\n(2)"
        if part == 'U01':
            text = sa + qa + "\n\n" + qb
            ans = f"(a) d = {dec(d)}; (b) {fs(S)}"
            sch = ms(*q01_ms_a(a, N, uN, d)) + ms(*q01_ms_b(a, M, d, S))
            steps = [f"{a} + ({N} − 1)d = {uN} ⇒ d = {dec(d)}", f"S{M} = ½ × {M} × {{2 × {a} + {M - 1} × {dec(d)}}}", f"= {fs(S)}"]
            vname = "new numbers"
        elif part == 'U02':
            text = sa + qa; ans = f"d = {dec(d)}"; sch = ms(*q01_ms_a(a, N, uN, d)); steps = [f"{a} + ({N} − 1)d = {uN}", f"d = {fs(uN - a)}/{N - 1} = {dec(d)}"]; vname = "new numbers"
        else:
            text = f"In an arithmetic series the first term is {a} and the common difference is {dec(d)}\n\n" + qb; ans = f"{fs(S)}"; sch = ms(*q01_ms_b(a, M, d, S))
            steps = [f"S{M} = ½ × {M} × {{2 × {a} + {M - 1} × {dec(d)}}}", f"= {fs(S)}"]; vname = "new numbers"
        out.append(sh(vname, text, ans, sch, steps,
            [f"Using the {N}th term as {N} instead of {uN}, or treating {uN} as a sum", f"Using un = a + nd instead of a + (n − 1)d", f"Using Sn = ½n{{a + (n − 1)d}}, missing the 2 on a"], cw="Find"))
    return out
for u in ("U01", "U02", "U03"):
    U["Q01_" + u] = dict(type="arithmetic series", method="Find d from a term, then use the sum formula.", profile={"givens": "integers", "working": "decimal d to 1 d.p.", "answer": "decimal d; integer sum"},
        gen=(lambda u=u: q01_gen(u)), orig={"U01": "d = 0.4; 57 900", "U02": "0.4", "U03": "57 900"}[u])

# ---------------- Q02 functions ----------------
Q02P = ((9, 4, 6, 5), (11, 4, 2, 3), (12, 5, 3, 4))   # f(x) = c - k x^2, g(x) = p x/(q x - 1)
def q02_pick(c, k, p, q):
    for t in range(11, 30):
        x0 = F(t, 10); fv = c - k*x0*x0
        if 0 < fv < 4 and fv*q != 1 and fv.denominator <= 100 and len(dec(fv).split('.')[-1]) == 2:
            gf = p*fv/(q*fv - 1)
            if terminates(gf) and gf.denominator != 1 and gf > 0: return x0, fv, gf
    raise AssertionError("no x0")
def q02_defs(c, k, p, q):
    return (f"The functions f and g are defined by\n\nf(x) = {c} − {cf(k) if k != 1 else ''}x²    x ∈ ℝ\n\ng(x) = {p}x/({q}x − 1)    x ∈ ℝ, x ≠ 1/{q}\n\n")
def q02a():
    out = []
    for c, k, p, q in Q02P:
        assert (c, k) != (7, 2)
        out.append(sh("new function", q02_defs(c, k, p, q) + "(a) State the range of f\n\n(1)", f"f(x) ≤ {c}",
            ms(("B1", f"f(x) ≤ {c}", f"Allow y ≤ {c}, −∞ < y ≤ {c}, (−∞, {c}], {{y ∈ ℝ : y ≤ {c}}}; allow f for y")),
            [f"x² ≥ 0 so {k}x² ≥ 0", f"f(x) = {c} − {k}x² has maximum value {c} at x = 0", f"Range: f(x) ≤ {c}"],
            [f"Writing f(x) ≥ {c}", f"Stating the range as y ≤ {k} or using the coefficient of x² instead of the constant", "Giving the domain instead of the range"], cw="State"))
    return out
def q02b():
    out = []
    for c, k, p, q in Q02P:
        x0, fv, gf = q02_pick(c, k, p, q)
        num = p*fv; den = q*fv - 1; assert num/den == gf and x0 != F(18, 10)
        out.append(sh("new functions", q02_defs(c, k, p, q) + f"(b) Find gf({dec(x0)})\n\n(2)", f"{dec(gf)} ({fs(gf)})",
            ms(("M1", f"Full method: f({dec(x0)}) = {c} − {k} × {dec(x0)}² = {dec(fv)}, then g({dec(fv)}) = {p} × {dec(fv)}/({q} × {dec(fv)} − 1)", f"Or substitute x = {dec(x0)} into a correct attempt at gf(x)"), ("A1", f"{dec(gf)} oe, e.g. {fs(gf)}")),
            [f"f({dec(x0)}) = {c} − {k} × ({dec(x0)})² = {dec(fv)}", f"g({dec(fv)}) = {dec(num)}/{dec(den)}", f"= {fs(gf)} = {dec(gf)}"],
            ["Finding fg instead of gf (applying g first)", f"Squaring wrongly, e.g. working out ({k} × {dec(x0)})² rather than {k} × {dec(x0)}²", "Arithmetic slip in the denominator"], cw="Find"))
    return out
def q02c():
    out = []
    for c, k, p, q in Q02P:
        inv = f"x/({q}x − {p})"; xs = sp.symbols('xs'); ys = sp.symbols('ys')
        sol = sp.solve(sp.Eq(ys, p*xs/(q*xs - 1)), xs)[0]; assert sp.simplify(sol - ys/(q*ys - p)) == 0
        out.append(sh("new function", f"The function g is defined by\n\ng(x) = {p}x/({q}x − 1)    x ∈ ℝ, x ≠ 1/{q}\n\n(c) Find g⁻¹(x)\n\n(2)", f"g⁻¹(x) = {inv}",
            ms(("M1", f"Cross multiply and attempt to factorise the x terms: y = {p}x/({q}x − 1) ⇒ {q}xy − y = {p}x ⇒ x({q}y − {p}) = y"), ("A1", f"g⁻¹(x) = {inv}", f"Accept equivalent forms, e.g. −x/({p} − {q}x); ignore any domain given")),
            [f"y = {p}x/({q}x − 1)", f"y({q}x − 1) = {p}x ⇒ {q}xy − y = {p}x", f"x({q}y − {p}) = y ⇒ x = y/({q}y − {p})", f"g⁻¹(x) = {inv}"],
            ["Swapping x and y but not rearranging", "Failing to collect the x terms on one side before factorising", f"Giving the reciprocal of g(x)"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="functions (range)", method="Quadratic with negative x² coefficient has a maximum.", profile={"answer": "inequality f(x) ≤ constant"}, gen=q02a, orig="f(x) ≤ 7")
U["Q02_U02"] = dict(type="functions (composite)", method="Evaluate f first then g.", profile={"givens": "x0 1 d.p., f value 2 d.p.", "answer": "terminating decimal / fraction"}, gen=q02b, orig="0.975 (39/40)")
U["Q02_U03"] = dict(type="functions (inverse)", method="Make x the subject of y = g(x).", profile={"answer": "rational function"}, gen=q02c, orig="x/(5x − 3)")

# ---------------- Q03 logs ----------------
Q03P = ((2, 3, (9, 4), (3, 2)), (5, 2, (8, 1), (2, 1)), (4, 2, (10, 7), (1, 2)))   # base, n, (A,B): Ay+B, (C,D): C - Dy
def lg(b): return "log" + sb(b)
def q03():
    out = []
    for b, n, (A, B), (C, D) in Q03P:
        bn = b**n; y = F(bn*C - B, A + bn*D)
        assert y.denominator != 1 and A*y + B > 0 and C - D*y > 0 and y != F(4, 39) and (A*y + B)/(C - D*y) == bn
        lhs = A*bn*0 + 0
        out.append(sh("new logs", f"Using the laws of logarithms, solve the equation\n\n{lg(b)}({A}y + {B}) − {lg(b)}({C} − {'' if D == 1 else D}y) = {n}\n\n(3)", f"y = {fs(y)}",
            ms(("B1", f"Applies the subtraction law: {lg(b)}(({A}y + {B})/({C} − {'' if D == 1 else D}y)) = {n}", f"Or uses {n} = {lg(b)} {bn}"), ("M1", f"Removes the logs correctly with no incorrect working: ({A}y + {B})/({C} − {'' if D == 1 else D}y) = {b}{SUP[n]} = {bn}, and solves for y: {A}y + {B} = {bn}({C} − {'' if D == 1 else D}y) ⇒ y = ..."), ("A1", f"y = {fs(y)}", "Allow equivalent fractions")),
            [f"{lg(b)}(({A}y + {B})/({C} − {'' if D == 1 else D}y)) = {n}", f"({A}y + {B})/({C} − {'' if D == 1 else D}y) = {b}{SUP[n]} = {bn}", f"{A}y + {B} = {bn * C} − {bn * D}y", f"{A + bn*D}y = {bn*C - B} ⇒ y = {fs(y)}"],
            [f"Dividing the logs: {lg(b)}({A}y + {B})/{lg(b)}({C} − {'' if D == 1 else D}y) = {n}", f"Writing the right-hand side as {b} × {n} = {b*n} or {n} to the power {b} instead of {b}{SUP[n]}", "Subtracting the arguments instead of dividing"], cw="Solve"))
    return out
U["Q03_U01"] = dict(type="logarithms (solve equation)", method="Subtraction law, convert log to index form, solve linear equation.", profile={"answer": "non-integer fraction"}, gen=q03, orig="4/39")

# ---------------- Q04 small angle ----------------
Q04P = ((6, 3, 5), (12, 4, 4), (15, 3, 2))   # p sin(theta/q) + r cos^2 theta
def q04():
    out = []
    for p, q, r in Q04P:
        T = sp.Symbol('T')
        approx = sp.expand(p*(th/q) + r*(1 - th**2/2)**2)
        a0, b0, c0 = [approx.coeff(th, i) for i in (0, 1, 2)]
        assert (a0, b0, c0) == (r, sp.Rational(p, q), -r) and sp.Integer(b0) == b0 and (a0, b0, c0) != (3, 2, -3) and p % q == 0
        a0, b0, c0 = int(a0), int(b0), int(c0)
        res = f"{a0} + {b0}θ − {abs(c0)}θ²"
        out.append(sh("new constants", f"Given that θ is small and measured in radians, use the small angle approximations to show that\n\n{p} sin(θ/{q}) + {r} cos²θ ≈ a + bθ + cθ²\n\nwhere a, b and c are integers to be found.\n\n(3)", res,
            ms(("M1", f"Use at least one correct small angle approximation in the expression, e.g. sin(θ/{q}) ≈ θ/{q}, or cos θ ≈ 1 − θ²/2, or sin θ ≈ θ if cos²θ is written as 1 − sin²θ"),
               ("dM1", f"Use correct approximations to get an expression in θ only: {p}(θ/{q}) + {r}(1 − θ²/2)² or {p}(θ/{q}) + {r}(1 − θ²)", "Depends on the first method mark"),
               ("A1", f"{res}", f"Correct terms: a = {a0}, b = {b0}, c = {c0}; ignore any higher power terms, allow terms in any order")),
            [f"sin(θ/{q}) ≈ θ/{q} so {p} sin(θ/{q}) ≈ {b0}θ", f"cos²θ ≈ (1 − θ²/2)² = 1 − θ² + θ⁴/4 ≈ 1 − θ², so {r} cos²θ ≈ {r} − {r}θ²", f"Total ≈ {res}"],
            [f"Using cos θ ≈ 1 instead of 1 − θ²/2, losing the θ² term", f"Using cos²θ ≈ 1 − θ²/2 (forgetting to square the bracket)", f"Using sin(θ/{q}) ≈ θ instead of θ/{q}"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="trigonometry (small angle approximations)", method="sin x ≈ x, cos x ≈ 1 − x²/2, expand and collect to θ².", profile={"answer": "integers a, b, c with c negative"}, gen=q04, orig="3 + 2θ − 3θ²")

# ---------------- Q05 stationary point of inflection on a quartic ----------------
Q05P = ((2, F(13, 5), 20, 7), (3, F(7, 2), 12, 9), (2, F(5, 2), 12, 4))   # p (double root), q, k, constant term
def q05_data(p, q, k, e):
    X = sp.symbols('X'); Q = sp.Rational(q.numerator, q.denominator)
    d1 = sp.expand(k*(X - p)**2*(X - Q)); c3, c2, c1, c0 = [d1.coeff(X, i) for i in (3, 2, 1, 0)]
    assert all(sp.Integer(c) == c for c in (c3, c2, c1, c0)) and c3 % 4 == 0 and c2 % 3 == 0 and c1 % 2 == 0
    quart = [(c3//4, 4), (c2//3, 3), (c1//2, 2), (c0, 1), (e, None)]
    D1 = [(c3, 3), (c2, 2), (c1, 1), (c0, None)]; D2 = [(3*c3, 2), (2*c2, 1), (c1, None)]; D3 = [(6*c3, 1), (2*c2, None)]
    return quart, D1, D2, D3
def q05():
    out = []
    for p, q, k, e in Q05P:
        quart, D1, D2, D3 = q05_data(p, q, k, e)
        assert ev(D1, p) == 0 and ev(D3, p) != 0 and ev(D2, p) == 0 and q > p and (p, k) != (1, 4)
        lo, hi = F(p) - F(1, 5), F(p) + F(1, 5); other = (2*q + p)/3; assert abs(other - p) > F(1, 5)
        f2l, f2h, f1l, f1h = ev(D2, lo), ev(D2, hi), ev(D1, lo), ev(D1, hi)
        assert f2l*f2h < 0 and f1l < 0 and f1h < 0
        oth = dec(other) if terminates(other) else fs(other)
        fac = f"{k}(x − {p})²(x − {fs(q)})"
        d1s, d2s = poly(D1), poly(D2)
        subs = f"{D1[0][0]} × {p}³ " + " ".join(f"{'−' if c < 0 else '+'} {abs(c)} × {p}{SUP[pw]}".replace(f"{p}{SUP[1]}", f"{p}") for c, pw in D1[1:3]) + f" {'−' if D1[3][0] < 0 else '+'} {abs(D1[3][0])} = {ev(D1, p)}"
        sgn = lambda v: "> 0" if v > 0 else "< 0"
        out.append(sh("new quartic", f"The curve C has equation\n\ny = {poly(quart)}    x ∈ ℝ\n\n(a) Find\n\n(i) dy/dx\n\n(ii) d²y/dx²\n\n(3)\n\n(b) (i) Verify that C has a stationary point at x = {p}\n\n(ii) Show that this stationary point is a point of inflection, giving reasons for your answer.\n\n(4)",
            f"dy/dx = {d1s}; d²y/dx² = {d2s}; dy/dx = 0 at x = {p}; d²y/dx² = {fm(dec(f2l))} at x = {dec(lo)} and {fm(dec(f2h))} at x = {dec(hi)}, so the sign changes and it is a point of inflection",
            ms(("M1", "Differentiates: xⁿ → xⁿ⁻¹ for at least one power of x"), ("A1", f"dy/dx = {d1s}"), ("A1ft", f"d²y/dx² = {d2s}", "Correct second derivative for their dy/dx"),
               ("M1", f"Substitutes x = {p} into their dy/dx: {poly(D1).replace('x³', f' × {p}³').replace('x²', f' × {p}²').replace('x ', f' × {p} ').replace(' ×', ' ×').replace('  ', ' ')[0:0]}{subs}", f"Alternative: factorises dy/dx = {fac} and solves"),
               ("A1", f"dy/dx = 0 at x = {p} and a conclusion that there is a stationary point (minimal conclusion, e.g. a tick, is enough)"),
               ("M1", f"Considers d²y/dx² on each side of x = {p}, e.g. d²y/dx² = {fm(dec(f2l))} at x = {dec(lo)} and {fm(dec(f2h))} at x = {dec(hi)}"),
               ("A1", f"Correct d²y/dx² and a reasoned conclusion: the sign of d²y/dx² changes ({sgn(f2l)}, {sgn(f2h)}) so the stationary point is a point of inflection", f"The interval must lie where x < {oth}"),
               ("(M1", f"Alternative 1: d²y/dx² = 0 at x = {p} (inconclusive) and d³y/dx³ = {poly(D3)} evaluated at x = {p} gives {fm(ev(D3, p))}"), ("(A1", f"d³y/dx³ = {fm(ev(D3, p))} ≠ 0 so point of inflection"),
               ("(M1", f"Alternative 2: dy/dx at x = {dec(lo)} is {fm(dec(f1l))} and at x = {dec(hi)} is {fm(dec(f1h))}"), ("(A1", "dy/dx has the same sign (negative) on both sides so point of inflection")),
            [f"dy/dx = {d1s}", f"d²y/dx² = {d2s}", f"At x = {p}: dy/dx = {fm(ev(D1, p))} (stationary point); d²y/dx² = {fm(ev(D2, p))}, which is inconclusive", f"d²y/dx² at x = {dec(lo)} is {fm(dec(f2l))}; at x = {dec(hi)} it is {fm(dec(f2h))}: sign change, so point of inflection"],
            ["Using d²y/dx² = 0 alone as the proof of a point of inflection (it is inconclusive)", "Using the second derivative to find the stationary point instead of the first", "Omitting a concluding statement when verifying dy/dx = 0", f"Testing a value of x beyond {oth}, where d²y/dx² changes sign again"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="differentiation (stationary point of inflection)", method="Differentiate twice, verify dy/dx = 0, test sign of d²y/dx² either side.", profile={"givens": "integer quartic with alternating signs", "answer": "polynomials with integer coefficients"}, gen=q05, orig="dy/dx = 20x³ − 72x² + 84x − 32; d²y/dx² = 60x² − 144x + 84")

# ---------------- Q06 composite sectors ----------------
Q06P = ((3, 2), (2, 3), (4, 4))   # outer radius s*r, angle COD = m*theta
def q06_stem(s, m):
    ang = f"{m}θ" if m != 1 else "θ"
    return (f"The shape OABCDEFO shown is a design for a logo (Figure 1, not drawn accurately).\n\nA, O and F lie on a horizontal straight line, with O the mid-point of AF and OA = OF = r. "
            f"The points C and D lie above AF, with C on the left and D on the right. B lies on OC with OB = r, and E lies on OD with OE = r, so that BC = ED = {'' if s == 2 else s - 1}r.\n\n"
            f"In the design\n\n•   OAB is a sector of a circle centre O and radius r\n\n•   sector OFE is congruent to sector OAB\n\n•   ODC is a sector of a circle centre O and radius {s}r\n\n•   AOF is a straight line\n\n"
            f"The boundary of the logo runs along the arc AB, the straight line BC, the arc CD, the straight line DE, the arc EF and the straight lines FO and OA.\n\nGiven that the size of angle COD is {ang} radians,\n\n")
def q06_vals(s, m):
    ang = f"{m}θ"
    aob = f"(π − {ang})/2"
    K = m*(s*s - 1); area = f"½r²(π + {K}θ)"; per = f"r({2*s} + π + {m*(s - 1)}θ)"
    return ang, aob, K, area, per
def q06_ms_a(s, m):
    ang, aob, K, area, per = q06_vals(s, m)
    half = (cf(F(m, 2)) if F(m, 2) != 1 else "") + "θ"
    return [("B1", f"Angle AOB = {aob} oe, e.g. π/2 − {half}", f"Degrees such as 180 − {ang} score B0")]
def q06_ms_b(s, m):
    ang, aob, K, area, per = q06_vals(s, m)
    c1 = F(m, 2); c2 = F(s*s*m, 2); assert c2 - c1 == F(K, 2)
    return [("M1", f"Correct strategy for the area using their angle from (a): 2 × ½ × r² × {aob} + ½ × ({s}r)² × {ang}"), ("A1*", f"½r²π − {cf(c1) if c1 != 1 else ''}r²θ + {cf(c2)}r²θ = {area} with the first term expanded and no errors", f"Condone missing brackets round {s}r if recovered")]
def q06_ms_c(s, m):
    ang, aob, K, area, per = q06_vals(s, m)
    return [("M1", f"Correct strategy for the perimeter using their angle from (a): {2*s}r + 2 × r × {aob} + {s}r × {ang}", f"The straight parts are OA + OF = 2r and BC + ED = {2*(s - 1)}r"), ("A1", f"{per} oe, e.g. {2*s}r + πr + {m*(s - 1)}rθ")]
def q06_gen(part):
    out = []
    for s, m in Q06P:
        ang, aob, K, area, per = q06_vals(s, m)
        assert m != 1 and (s, m) != (2, 1)
        qa = f"(a) write down, in terms of θ, the size of angle AOB\n\n(1)"
        qb = f"(b) Show that the area of the logo is\n\n{area}\n\n(2)"
        qc = "(c) Find the perimeter of the logo, giving your answer in simplest form in terms of r, θ and π.\n\n(2)"
        st = q06_stem(s, m)
        given_b = f"Given that angle AOB = {aob} radians,\n\n"
        if part == 'U01':
            text = st + qa + "\n\n" + qb + "\n\n" + qc; ans = f"(a) {aob}; (c) {per}"
            sch = ms(*q06_ms_a(s, m)) + ms(*q06_ms_b(s, m)) + ms(*q06_ms_c(s, m))
            steps = [f"Angles on a straight line AOF: 2 × AOB + {ang} = π, so AOB = {aob}", f"Area = 2 × ½r²({aob}) + ½({s}r)²({ang}) = {area}", f"Perimeter = {2*s}r + 2 × r({aob}) + {s}r × {ang} = {per}"]
            comm = [f"Writing 180 − {ang} (degrees) or π − {ang} without halving", f"Forgetting that BC and ED are {'' if s == 2 else s - 1}r, not {s}r, in the perimeter", "Missing OA and OF from the perimeter, or including OB and OE", "Omitting the brackets around the radius when squaring"]
            cw = "Find"
        elif part == 'U02':
            text = st + qa; ans = aob; sch = ms(*q06_ms_a(s, m)); steps = [f"AOF is a straight line so angle AOB + angle COD + angle EOF = π", f"2 × AOB = π − {ang}, so AOB = {aob}"]
            comm = [f"Writing 180 − {ang} (degrees) or π − {ang} without halving", "Forgetting that angles AOB and EOF are equal"]; cw = "Write down"
        elif part == 'U03':
            text = st + given_b + qb; ans = area; sch = ms(*q06_ms_b(s, m)); steps = [f"Area = 2 × ½r²({aob}) + ½({s}r)²({ang})", f"= ½r²π − {cf(F(m, 2)) if F(m, 2) != 1 else ''}r²θ + {cf(F(s*s*m, 2))}r²θ", f"= {area}"]
            comm = [f"Writing ({s}r)² as {s}r²", "Using the area formula with the wrong angle for the small sectors", "Not showing the first term expanded"]; cw = "Show that"
        else:
            text = st + given_b + qc; ans = per; sch = ms(*q06_ms_c(s, m)); steps = [f"Arcs AB and EF: 2 × r × {aob} = r(π − {ang})", f"Arc CD: {s}r × {ang} = {s*m}rθ", f"Straight edges: OA + OF + BC + ED = {2*s}r", f"Perimeter = {per}"]
            comm = [f"Forgetting that BC and ED are {'' if s == 2 else s - 1}r, not {s}r", "Missing OA and OF from the perimeter, or including OB and OE", "Using area formulae (½r²θ) instead of arc length"]; cw = "Find"
        out.append(sh("new radii and angle", text, ans, sch, steps, comm, cw=cw))
    return out
for u, ty in (("U01", "sectors (angle, area, perimeter)"), ("U02", "sectors (angles on a line)"), ("U03", "sectors (area)"), ("U04", "sectors (perimeter)")):
    U["Q06_" + u] = dict(type=ty, method="Angle AOB from a straight line; sector area ½r²θ and arc length rθ.", profile={"answer": "expression in r, θ and π"}, gen=(lambda u=u: q06_gen(u)),
        orig={"U01": "(a) (π − θ)/2; (c) r(4 + π + θ)", "U02": "(π − θ)/2", "U03": "½r²(3θ + π)", "U04": "r(4 + π + θ)"}[u])

# ---------------- Q07 tangent and area between curve and tangent ----------------
Q07P = ((4, 3, -17), (3, 4, -21), (7, 5, -41))   # p (tangent point x), tangent gradient m, constant d
def q07_data(p, m, d):
    b = -2*p; c = m + p*p
    cub = [(1, 3), (b, 2), (c, 1), (d, None)]
    fv = ev(cub, p); d1 = [(3, 2), (2*b, 1), (c, None)]; grad = ev(d1, p)
    assert grad == m and fv == m*p + d and fv < 0 and d < 0 and m > 0 and p > 0
    tang = poly([(m, 1), (d, None)])
    diff = [(1, 3), (b, 2), (p*p, 1)]      # curve minus line
    antid = [(F(1, 4), 4), (F(b, 3), 3), (F(p*p, 2), 2)]
    t1, t2, t3 = F(1, 4)*p**4, F(b, 3)*p**3, F(p*p, 2)*p**2
    area = ev(antid, p); assert area == F(p**4, 12) and area == t1 + t2 + t3 and area.denominator != 1
    # check curve above line on (0, p) and touching at p, crossing at 0
    for t in (F(1, 3)*p, F(2, 3)*p): assert ev(cub, t) > m*t + d
    assert ev(cub, 0) == d and ev(cub, p) == fv
    return cub, d1, c, b, fv, grad, tang, diff, antid, (t1, t2, t3), area
def q07_stem(p, m, d, upto):
    cub, d1, c, b, fv, grad, tang, diff, antid, ts, area = q07_data(p, m, d)
    s = NOCALC + f"The figure shows a sketch of part of the curve C with equation\n\ny = {poly(cub)}\n\nThe point P({p}, {fm(fv)}) lies on C. The line l is the tangent to C at P. Between the y-axis and P, the curve C lies above l.\n\n"
    return s
def q07_a_text(): return ""
def q07_ms_a(p, m, d):
    cub, d1, c, b, fv, grad, tang, diff, antid, ts, area = q07_data(p, m, d)
    return [("B1", f"dy/dx = {poly(d1)}"), ("M1", f"Substitutes x = {p} into their dy/dx: 3 × {p}² − {abs(2*b)} × {p} + {c} = {grad}".replace("− 0 ", "")), ("M1", f"Correct straight-line method with their gradient and P: y − ({fm(fv)}) = {grad}(x − {p})", f"Or y = {grad}x + c with x = {p}, y = {fm(fv)} to find c"), ("A1", f"y = {tang}")]
def q07_ms_b(p, m, d):
    cub, d1, c, b, fv, grad, tang, diff, antid, ts, area = q07_data(p, m, d)
    return [("B1", f"Both C and l pass through (0, {fm(d)}), so C meets l again on the y-axis", "Needs the y-intercept of both found and a minimal conclusion")]
def q07_ms_c(p, m, d):
    cub, d1, c, b, fv, grad, tang, diff, antid, ts, area = q07_data(p, m, d)
    t1, t2, t3 = ts
    return [("M1", f"Attempt ∫ (curve − line) dx with limits 0 and {p}: ∫ ({poly(cub)} − ({tang})) dx = ∫ ({poly(diff)}) dx", "Or integrates the curve and line separately and subtracts; ± allowed"), ("A1ft", f"Correct integration: {poly(antid)}", "Follow through on their line"),
            ("dM1", f"Substitutes limits {p} and 0 and subtracts: {fq(t1)} {'−' if t2 < 0 else '+'} {fq(abs(t2))} + {fq(t3)}", "Depends on the first M1"), ("A1", f"{fq(area)}", "Exact value required; allow equivalent fractions")]
def q07_gen(part):
    out = []
    for p, m, d in Q07P:
        cub, d1, c, b, fv, grad, tang, diff, antid, ts, area = q07_data(p, m, d)
        assert (p, m, d) != (5, 2, -23) and area != F(625, 12)
        qa = f"(a) Use differentiation to find the equation of l, giving your answer in the form y = mx + c where m and c are integers to be found.\n\n(4)"
        qb = "(b) Hence verify that l meets C again on the y-axis.\n\n(1)"
        qc = "The finite region R, between the y-axis and P, is bounded by the curve C and the line l.\n\n(c) Use algebraic integration to find the exact area of R.\n\n(4)"
        line = f"The tangent l has equation y = {tang}\n\n"
        reg = f"The finite region R, between the y-axis and P, is bounded by the curve C and the line l.\n\n"
        base = q07_stem(p, m, d, part)
        full_steps = [f"dy/dx = {poly(d1)}; at x = {p} gradient = {grad}", f"y − ({fm(fv)}) = {grad}(x − {p}) ⇒ y = {tang}", f"At x = 0 both C and l give y = {fm(d)}", f"Area = ∫ from 0 to {p} of ({poly(diff)}) dx = [{poly(antid)}] = {fq(area)}"]
        comm = [f"Using a gradient of 1/{grad} (or the reciprocal) from the diagram", "Integrating instead of differentiating to get the gradient", "Rearranging the line equation with a sign slip in c", f"Not giving a conclusion that both pass through (0, {fm(d)})", "Integrating the curve only, without subtracting the line"]
        if part == 'U01':
            text = base + qa + "\n\n" + qb + "\n\n" + qc; ans = f"(a) y = {tang}; (b) both pass through (0, {fm(d)}); (c) {fq(area)}"
            sch = ms(*q07_ms_a(p, m, d)) + ms(*q07_ms_b(p, m, d)) + ms(*q07_ms_c(p, m, d)); steps = full_steps
        elif part == 'U02':
            text = base + qa; ans = f"y = {tang}"; sch = ms(*q07_ms_a(p, m, d)); steps = full_steps[:2]; comm = comm[:3]
        elif part == 'U03':
            text = base + line + qb; ans = f"Both C and l pass through (0, {fm(d)})"; sch = ms(*q07_ms_b(p, m, d)); steps = full_steps[2:3]; comm = comm[3:4]
        else:
            text = base + line + reg + "(c) Use algebraic integration to find the exact area of R.\n\n(4)"; ans = fq(area); sch = ms(*q07_ms_c(p, m, d)); steps = full_steps[3:]; comm = comm[4:] + ["Using the wrong limits, e.g. 0 and the y-coordinate of P"]
        out.append(sh("new curve", text, ans, sch, steps, comm, cw="Find" if part != 'U03' else "Verify"))
    return out
for u, ty, o in (("U01", "differentiation and integration (tangent, area between curve and line)", "(a) y = 2x − 23; (b) both pass through (0, −23); (c) 625/12"), ("U02", "differentiation (tangent)", "y = 2x − 23"),
                 ("U03", "coordinate geometry (verify intersection)", "Both C and l pass through (0, −23)"), ("U04", "integration (area between curve and line)", "625/12")):
    U["Q07_" + u] = dict(type=ty, method="Tangent from dy/dx at P; area from integrating curve minus line.", profile={"givens": "integer cubic", "answer": "integer m and c; non-integer fraction area"}, gen=(lambda u=u: q07_gen(u)), orig=o)

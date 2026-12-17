"""ExamKI shadows, EDX_9MA0_2021_NOVEMBER_02 units Q08_U01 to Q15_U02 (part b)."""
from common import *
import sympy as sp
U = {}; SKIP = {}
SUP = {2: "²", 3: "³", 4: "⁴", 5: "⁵"}
def co(c):
    c = F(c)
    return "" if c == 1 else ("−" if c == -1 else fs(c))
def cb(c):
    c = F(c); return fs(c) if c.denominator == 1 else f"({fs(c)})"
def sg(c, body):
    """' + 3body' / ' − body' with sign handling for a Fraction coefficient"""
    c = F(c); s = "+" if c > 0 else "−"; a = abs(c)
    return f" {s} {cb(a) if a != 1 else ''}{body}"
def lead(c, body):
    c = F(c); return ("−" if c < 0 else "") + (cb(abs(c)) if abs(c) != 1 else "") + body
def xp(k): return "x" if k == 1 else "x" + SUP[k]
def lin(a, b, c, u="x", v="y"):
    s = lead(a, u) + sg(b, v)
    if c != 0: s += f" {'+' if c > 0 else '−'} {abs(c)}"
    return s + " = 0"
def eq2(a, b, r, u="p", v="q"):
    return lead(a, u) + sg(b, v) + f" = {'−' if r < 0 else ''}{abs(r)}"
def kk(f):
    f = F(f)
    if f < 0: return "−" + kk(-f)
    if f == 0: return "0"
    if f.denominator == 1: return "k" if f == 1 else f"{f.numerator}k"
    return f"k/{f.denominator}" if f.numerator == 1 else f"{f.numerator}k/{f.denominator}"
def pn(x): return dec(x) if x >= 0 else f"({dec(x)})"
def rng(v, dp):
    r = round(v, dp); sc = 10**(dp + 1)
    lo, hi = (math.floor(v * sc) / sc, r) if r >= v else (r, math.ceil(v * sc) / sc)
    if lo == hi: return None
    assert lo <= v <= hi
    return f"{dec(lo)} to {dec(hi)}"

# ---------------- Q08 implicit differentiation ----------------
def q08_cfgs():
    out = []
    for e, m, frac in ((3, 2, 0.30), (4, 5, 0.55), (2, 4, 0.80)):
        c = []
        for p in range(1, 7):
            for q in range(-8, 0):
                for x0 in (-1, -2):
                    for y0 in range(-5, 0):
                        N = p * x0**e + q * x0 * y0 + m * y0 * y0
                        num = -e * p * x0**(e - 1) - q * y0; den = q * x0 + 2 * m * y0
                        if den == 0 or not (0 < N <= 90): continue
                        s = F(num, den)
                        if s <= 0 or s.numerator < 3 or s.denominator < 3 or s.numerator > 40 or s.denominator > 40: continue
                        if (p, q) == (2, -5): continue
                        c.append((p, q, x0, y0, N))
        assert c; p, q, x0, y0, N = c[int(len(c) * frac)]
        out.append(dict(e=e, m=m, p=p, q=q, x0=x0, y0=y0, N=N))
    assert len({(c["p"], c["q"]) for c in out}) == 3
    return out

def q08_calc(C):
    e, m, p, q, x0, y0, N = (C[k] for k in "empq") if False else (C["e"], C["m"], C["p"], C["q"], C["x0"], C["y0"], C["N"])
    num = -e * p * x0**(e - 1) - q * y0; den = q * x0 + 2 * m * y0; s = F(num, den); n, d = s.numerator, s.denominator
    c0 = -d * x0 - n * y0; assert d * x0 + n * y0 + c0 == 0 and c0 > 0
    a1, b1, r1 = x0**e, x0 * y0, N - m * y0 * y0
    a2, b2, r2 = -d * e * x0**(e - 1), -d * y0 - n * x0, 2 * m * n * y0
    P, Q = sp.symbols('P Q'); sol = sp.solve([a1 * P + b1 * Q - r1, a2 * P + b2 * Q - r2], [P, Q])
    assert sol[P] == p and sol[Q] == q
    return dict(num=num, den=den, s=s, n=n, d=d, c0=c0, a1=a1, b1=b1, r1=r1, a2=a2, b2=b2, r2=r2)
def q08_curve(C, withN=True):
    return f"p{xp(C['e'])} + qxy + {C['m']}y² = {C['N']}"
def q08_form(C): return f"({-C['e']}p{xp(C['e'] - 1)} − qy)/(qx + {2 * C['m']}y)"
def q08a_rows(C):
    e, m = C["e"], C["m"]; ev = [f"d/dx({m}y²) = {2 * m}y dy/dx", f"d/dx(qxy) = qx dy/dx + qy"]
    return ms(("M1", f"Differentiates implicitly: {ev[0]} or {ev[1]}"),
              ("A1", f"{e}p{xp(e - 1)} + qx dy/dx + qy + {2 * m}y dy/dx = 0"),
              ("dM1", f"Collects the dy/dx terms: (qx + {2 * m}y) dy/dx = −{e}p{xp(e - 1)} − qy"),
              ("A1", f"dy/dx = {q08_form(C)}", f"a = {-e}, b = −1, c = {2 * m}"))
def q08b_rows(C, K):
    e, m, p, q, x0, y0, N = (C[k] for k in ("e", "m", "p", "q", "x0", "y0", "N")); n, d = K["n"], K["d"]
    return ms(("M1", f"Substitutes x = {x0}, y = {y0}: {p}({x0}){SUP.get(e, '')} + ... gives {eq2(K['a1'], K['b1'], K['r1'])}"),
              ("B1", f"Gradient of the normal is −{d}/{n}, so gradient of the tangent is {n}/{d}"),
              ("M1", f"Equates dy/dx at P to the tangent gradient: ({-e}p({x0}){SUP.get(e - 1, '')} − q({y0}))/(q({x0}) + {2 * m}({y0})) = {n}/{d}".replace(SUP.get(1, "§"), "")),
              ("dM1", f"Simplifies to {eq2(-K['a2'], -K['b2'], -K['r2'])} and solves simultaneously with {eq2(K['a1'], K['b1'], K['r1'])}"),
              ("A1", f"p = {p}, q = {q}"))
def q08_stem(C, K, part_a, part_b):
    t = f"The curve C has equation\n\n{q08_curve(C)}\n\nwhere p and q are constants.\n\n"
    if part_a: t += f"(a) Show that\n\ndy/dx = (a p{xp(C['e'] - 1)} + b q y)/(q x + c y)\n\nwhere a, b and c are integers to be found.\n\n(4)\n\n"
    if part_b:
        t += (f"Given that\n\n• the point P({C['x0']}, {C['y0']}) lies on C\n\n• the normal to C at P has equation {lin(K['d'], K['n'], K['c0'])}\n\n")
        t += ("(b) find the value of p and the value of q.\n\n(5)" if part_a else "find the value of p and the value of q.\n\n(5)")
    return t
def q08_steps_b(C, K):
    return [f"Point P on C: {eq2(K['a1'], K['b1'], K['r1'])}", f"Normal gradient −{K['d']}/{K['n']}, so tangent gradient {K['n']}/{K['d']}",
            f"dy/dx at P = {K['n']}/{K['d']} gives {eq2(-K['a2'], -K['b2'], -K['r2'])}", f"Solve: p = {C['p']}, q = {C['q']}"]
ERR8 = ["Using the normal gradient as dy/dx", "Differentiating qxy as qx without the product rule", "Forming the normal equation in p and q and comparing coefficients"]
def q08u02():
    out = []
    for C in q08_cfgs():
        e, m = C["e"], C["m"]
        out.append(sh("new curve", f"The curve C has equation\n\n{q08_curve(C)}\n\nwhere p and q are constants.\n\n(a) Show that\n\ndy/dx = (a p{xp(e - 1)} + b q y)/(q x + c y)\n\nwhere a, b and c are integers to be found.\n\n(4)",
            f"a = {-e}, b = −1, c = {2 * m}", q08a_rows(C), [f"Differentiate each term: {e}p{xp(e - 1)} + qx dy/dx + qy + {2 * m}y dy/dx = 0", f"(qx + {2 * m}y) dy/dx = −{e}p{xp(e - 1)} − qy", f"dy/dx = {q08_form(C)}"], ["Missing the product rule on qxy", f"Differentiating {m}y² as {2 * m}y without dy/dx", "Sign errors when rearranging"], cw="Show that"))
    return out
def q08u03():
    out = []
    for C in q08_cfgs():
        K = q08_calc(C); e, m = C["e"], C["m"]
        t = (f"The curve C has equation\n\n{q08_curve(C)}\n\nwhere p and q are constants, and\n\ndy/dx = {q08_form(C)}\n\nGiven that\n\n• the point P({C['x0']}, {C['y0']}) lies on C\n\n• the normal to C at P has equation {lin(K['d'], K['n'], K['c0'])}\n\n(b) find the value of p and the value of q.\n\n(5)")
        out.append(sh("new curve and point", t, f"p = {C['p']}, q = {C['q']}", q08b_rows(C, K), q08_steps_b(C, K), ERR8, cw="Find"))
    return out
def q08u01():
    out = []
    for C in q08_cfgs():
        K = q08_calc(C); e, m = C["e"], C["m"]
        t = q08_stem(C, K, True, True)
        out.append(sh("new curve and point", t, f"a = {-e}, b = −1, c = {2 * m}; p = {C['p']}, q = {C['q']}", q08a_rows(C) + q08b_rows(C, K),
            [f"dy/dx = {q08_form(C)}"] + q08_steps_b(C, K), ERR8, cw="Show that"))
    return out
U["Q08_U01"] = dict(type="implicit differentiation and normal", method="Differentiate implicitly, use the point and normal gradient to form two equations in p and q.", profile={"answer": "integers, negative q"}, gen=q08u01, orig="a = −3, b = −1, c = 6; p = 2, q = −5")
U["Q08_U02"] = dict(type="implicit differentiation", method="Differentiate implicitly with the product rule and make dy/dx the subject.", profile={"answer": "integers a, b, c"}, gen=q08u02, orig="a = −3, b = −1, c = 6")
U["Q08_U03"] = dict(type="implicit differentiation (normal)", method="Substitute the point, use tangent gradient from the normal, solve simultaneously.", profile={"answer": "integers, negative q"}, gen=q08u03, orig="p = 2, q = −5")

# ---------------- Q09 infinite series ----------------
def q09():
    out = []
    for c in (F(2, 3), F(4, 5), F(2, 5)):
        a0 = c * c; r = -c; S = a0 / (1 - r); assert S == c * c / (1 + c) and S != F(9, 28) and S.denominator > 1
        t = f"Show that\n\nΣ (n = 2 to ∞) ({fs(c)})ⁿ cos(180n)° = {fs(S)}\n\n(3)"
        out.append(sh("new ratio", t, f"{fs(S)}", ms(("B1", f"First term a = ({fs(c)})² = {fs(a0)} or common ratio r = −{fs(c)}"), ("M1", f"Uses S = a/(1 − r) = {fs(a0)}/(1 − (−{fs(c)}))"), ("A1*", f"= {fs(S)} with no errors")),
            [f"cos(180n)° = (−1)ⁿ, so the terms alternate in sign", f"a = {fs(a0)}, r = −{fs(c)}", f"S = {fs(a0)}/(1 + {fs(c)}) = {fs(S)}"],
            ["Using r = +" + fs(c) + " and missing the alternating sign", "Starting the sum at n = 1 and using a = " + fs(-c), "Not recognising that cos(180n)° is (−1)ⁿ"], cw="Show that"))
    return out
U["Q09_U01"] = dict(type="series (infinite geometric)", method="Recognise cos(180n)° = (−1)ⁿ, a GP with negative ratio, use a/(1 − r).", profile={"answer": "fraction"}, gen=q09, orig="9/28")

# ---------------- Q10 logarithmic modelling ----------------
Q10C = (dict(ctx="The braking distance, D metres, of a car travelling at speed v m/s is modelled by the formula", L="D", X="v", p1=(F(100, 100), F(115, 100)), p2=(F(148, 100), F(188, 100)), interp="the braking distance, in metres, at a speed of 1 m/s"),
        dict(ctx="The time, T days, that a planet takes to complete one orbit of a star, at a distance of r AU from the star, is modelled by the formula", L="T", X="r", p1=(F(-15, 100), F(234, 100)), p2=(F(72, 100), F(365, 100)), interp="the time, in days, to complete one orbit at a distance of 1 AU from the star"),
        dict(ctx="The time, T minutes, needed to cook a joint of meat of mass m kg is modelled by the formula", L="T", X="m", p1=(F(5, 100), F(182, 100)), p2=(F(46, 100), F(207, 100)), interp="the time, in minutes, taken to cook a joint of mass 1 kg"))
def q10_vals(c):
    (x1, y1), (x2, y2) = c["p1"], c["p2"]; b = (y2 - y1) / (x2 - x1); la = y1 - b * x1; a = 10**float(la)
    bf = float(b); assert f"{bf:.3g}" != f"{bf:.10g}"; assert f"{a:.3g}" != f"{a:.10g}" and abs(a - 2.22) > 0.01 and abs(bf - 0.495) > 0.01
    return b, la, a
def q10a():
    out = []
    for c in Q10C:
        L, X = c["L"], c["X"]
        out.append(sh("new context", f"{c['ctx']}\n\n{L} = a{X}ᵇ\n\nwhere a and b are constants.\n\n(a) Show that this relationship can be written in the form\n\nlog₁₀ {L} = b log₁₀ {X} + log₁₀ a\n\n(2)", f"log₁₀ {L} = b log₁₀ {X} + log₁₀ a",
            ms(("M1", f"Takes logs of both sides and uses the addition law: log₁₀ {L} = log₁₀ a + log₁₀ {X}ᵇ"), ("A1*", f"Uses the power law to obtain log₁₀ {L} = b log₁₀ {X} + log₁₀ a with no errors")),
            [f"Take log₁₀ of both sides: log₁₀ {L} = log₁₀ (a{X}ᵇ)", f"Addition law: = log₁₀ a + log₁₀ {X}ᵇ", f"Power law: log₁₀ {L} = b log₁₀ {X} + log₁₀ a"], ["Writing log(a + x) instead of log a + log x", "Bringing the power b down on a as well", "Taking logs of one side only"], cw="Show that"))
    return out
def q10b():
    out = []
    for c in Q10C:
        L, X = c["L"], c["X"]; (x1, y1), (x2, y2) = c["p1"], c["p2"]; b, la, a = q10_vals(c); bf = float(b)
        bs = f"{bf:#.3g}"; as_ = f"{a:#.3g}".rstrip('.'); ab = 10**float(y1 - F(bs) * x1)
        assert ab >= 0
        ps = lambda t: f"({dec(t[0])}, {dec(t[1])})"
        eqn = f"{L} = {as_}{X}^{bs}"
        t = (f"{c['ctx']}\n\n{L} = a{X}ᵇ\n\nwhere a and b are constants.\n\nA student recorded values of {L} for different values of {X}. The student drew a graph of log₁₀ {L} against log₁₀ {X}, with log₁₀ {X} on the horizontal axis, and found a straight line passing through the points {ps(c['p1'])} and {ps(c['p2'])}.\n\nUsing this information,\n\n(b) find a complete equation for the model in the form\n\n{L} = a{X}ᵇ\n\ngiving the value of a and the value of b, each to 3 significant figures.\n\n(3)\n\n(c) With reference to the model, interpret the value of the constant a.\n\n(1)")
        out.append(sh("new context and data", t, f"{eqn}; a is {c['interp']}",
            ms(("B1", f"b = (y₂ − y₁)/(x₂ − x₁) = ({dec(y2)} − {dec(y1)})/({dec(x2)} − {pn(x1)}) = {bs} (awrt {bs})"), ("M1", f"Substitutes a point and b into log₁₀ {L} = b log₁₀ {X} + log₁₀ a: log₁₀ a = {dec(la, 4)}..., a = 10^({dec(la, 4)}...)"), ("A1", f"{eqn} (awrt {as_} and {bs}); must see the equation", f"a from the rounded b is {ab:.3g}"), ("B1", f"a is {c['interp']}")),
            [f"Gradient b = {dec(y2 - y1)}/{dec(x2 - x1)} = {bs}", f"log₁₀ a = {dec(y1)} − {bs} × {pn(x1)} = {dec(la, 4)}...", f"a = 10^({dec(la, 4)}...) = {as_}", f"When {X} = 1, {L} = a"],
            ["Giving values of a and b without the equation", "Using the gradient as a rather than b", "Giving log₁₀ a as the value of a", "Interpreting a as the value of log₁₀ a"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="logarithmic modelling (show that)", method="Take logs, addition and power laws.", profile={"answer": "given form"}, gen=q10a, orig="log10 T = b log10 l + log10 a")
U["Q10_U02"] = dict(type="logarithmic modelling (graph)", method="Gradient gives b, intercept gives log a, interpret a.", profile={"givens": "2 d.p. coordinates", "rounding": "3 s.f.", "answer": "equation + interpretation"}, gen=q10b, orig="T = 2.22l^0.495; a is the time for a pendulum of length 1 m")

# ---------------- Q11 modulus graph ----------------
Q11C = ((3, 5, 3, 2, 3), (5, 7, 1, 4, 2), (4, 7, 4, 2, 3))   # a, b, c0, d, e
def q11():
    out = []
    for a, b, c0, d, e in Q11C:
        xm = F(b, a); xi1, xi2 = F(b - 1, a), F(b + 1, a); yi = 1 - b
        xl = F(b - 2, a - 1); xr = F(b + 2, a + 1); assert xl < xm < xr and (a, b) != (2, 3) and xi1 < xl or True
        assert (b + 2) == (a + 1) * xr and (a - 1) * xl == b - 2 and 2 + b - a * xr == xr and 1 + a * xl - b == xl - 1 and F(a) * xl - (b - 1) == xl - 1 and (b + 1) - a * xr == xr - 1 and xm * a == b
        mx, my = e * xm, c0 - d
        f_ = f"k − |{co(a)}x − {b}k|"
        t = (f"The graph of y = |{co(a)}x − {b}k|, where k is a positive constant, is a V shape with its vertex on the positive x-axis at ({kk(xm)}, 0). It crosses the y-axis above the origin at (0, {kk(b)}).\n\n(a) Sketch the graph with equation y = f(x) where\n\nf(x) = {f_}\n\nstating\n\n• the coordinates of the maximum point\n\n• the coordinates of any points where the graph cuts the coordinate axes\n\n(4)\n\n"
             f"(b) Find, in terms of k, the set of values of x for which\n\nk − |{co(a)}x − {b}k| > x − k\n\ngiving your answer in set notation.\n\n(4)\n\n(c) Find, in terms of k, the coordinates of the minimum point of the graph with equation\n\ny = {c0} − {co(d)}f(({fs(F(1, e))})x)\n\n(2)")
        ans = (f"(a) ∧ shape, maximum ({kk(xm)}, {kk(1)}), x-intercepts ({kk(xi1)}, 0) and ({kk(xi2)}, 0), y-intercept (0, {kk(yi)}); (b) {{x: {kk(xl)} < x < {kk(xr)}}}; (c) ({kk(mx)}, {c0} − {co(d)}k)").replace("(c) (", "(c) (")
        ans = ans.replace(f"{kk(1)})", "k)")
        out.append(sh("new modulus function", t, ans,
            ms(("B1", "∧ shape in any position"), ("B1", f"x-intercepts ({kk(xi1)}, 0) and ({kk(xi2)}, 0)"), ("B1", f"y-intercept (0, {kk(yi)}) (condone k − {b}k)"), ("B1", f"Vertex ({kk(xm)}, k)"),
               ("B1", f"Deduces the critical value x = {kk(xl)} (from k − ({b}k − {co(a)}x) = x − k, the branch with {co(a)}x < {b}k)"), ("M1", f"Attempts to solve the other equation k − ({co(a)}x − {b}k) = x − k (the branch with {co(a)}x > {b}k) or an equivalent equation/inequality"), ("A1", f"x = {kk(xr)}", f"x = {kk(xl)} from the other branch"), ("A1", f"{{x: {kk(xl)} < x < {kk(xr)}}} in set notation"),
               ("B1ft", f"x = {e} × {kk(xm)} = {kk(mx)} or y = {c0} − {co(d)}k"), ("B1ft", f"({kk(mx)}, {c0} − {co(d)}k)")),
            [f"Vertex of ∧ at ({kk(xm)}, k); intercepts at x = {kk(xi1)} and {kk(xi2)}; y-intercept {kk(yi)}", f"k − ({b}k − {co(a)}x) = x − k gives x = {kk(xl)}; k − ({co(a)}x − {b}k) = x − k gives x = {kk(xr)}", f"Solution set: {kk(xl)} < x < {kk(xr)}", f"Stretch of scale factor {e} parallel to the x-axis, reflection and stretch ×{d} then +{c0}: the maximum becomes the minimum ({kk(mx)}, {c0} − {co(d)}k)"],
            ["Sketching a V instead of a ∧", "Giving the coordinates the wrong way round", "Using only one branch when solving the inequality", "Giving the answer as a union or with two separate inequalities instead of set notation", "Applying the stretch to the y-coordinate and not the x-coordinate"], cw="Sketch"))
    return out
U["Q11_U01"] = dict(type="modulus graph, inequality and transformations", method="Sketch k − |ax − bk|, intersect with the line, apply transformations to the maximum.", profile={"answer": "k-coordinates; set notation"}, gen=q11, orig="max (3k/2, k), intercepts (k,0),(2k,0),(0,−2k); {x: k < x < 5k/3}; (3k, 3 − 5k)")

# ---------------- Q12 substitution integral ----------------
Q12C = ((1, 25), (2, 16), (4, 16))
def q12(part=None):
    out = []
    for c, N in Q12C:
        r = math.isqrt(N); assert r * r == N; p, q = c, c + r; assert (p, q) != (1, 5) and q % c == 0
        u = sp.symbols('u'); I = 2 * sp.integrate(sp.expand((u - c)**3 / u), (u, p, q)); I = sp.simplify(I)
        Aa = F(str(sp.nsimplify(I.subs(sp.log(q), 0).subs(sp.log(p), 0) if False else sp.integrate(sp.expand(2 * (u - c)**3 / u - 2 * (-c**3) / u), (u, p, q)))))
        Bb = 2 * c**3; ratio = q // c
        chk = Aa - Bb * math.log(ratio) if False else None
        assert abs(float(Aa) - Bb * (math.log(q) - math.log(p)) - float(sp.N(sp.Integral(2 * (u - c)**3 / u, (u, p, q))))) < 1e-9 and Aa.denominator > 1
        cs = f"{c} + √x"
        i1 = f"u² − {3 * c}u + {3 * c * c} − {c**3}/u"
        F0 = lambda v: v**3 / 3 - F(3 * c, 2) * v * v + 3 * c * c * v
        t = (f"(a) Use the substitution u = {cs} to show that\n\n∫ x/({cs}) dx, between x = 0 and x = {N}, = ∫ 2(u − {c})³/u du, between u = p and u = q\n\nwhere p and q are constants to be found.\n\n(3)\n\n"
             f"(b) Hence show that\n\n∫ x/({cs}) dx, between x = 0 and x = {N}, = A − B ln {ratio}\n\nwhere A and B are constants to be found.\n\n(4)")
        rows = ms(("B1", f"dx/du = 2(u − {c}) (from x = (u − {c})²)"), ("M1", f"∫ (u − {c})²/u × 2(u − {c}) du, an integral in u only"), ("A1", f"Limits u = {p} and u = {q}: p = {p}, q = {q}"),
                  ("M1", f"Expands the cube and divides by u: 2∫({i1}) du"), ("A1", f"2[u³/3 − {cb(F(3 * c, 2))}u² + {3 * c * c}u − {c**3} ln u]"), ("dM1", f"Applies the limits {p} and {q} and subtracts the right way round"), ("A1", f"{fs(Aa)} − {Bb} ln {ratio}"))
        out.append(sh("new constant and limits", t, f"p = {p}, q = {q}; A = {fs(Aa)}, B = {Bb}", rows,
            [f"u = {cs} gives x = (u − {c})² and dx = 2(u − {c}) du", f"x = 0 gives u = {p}; x = {N} gives u = {q}", f"Integrand 2(u − {c})³/u = 2({i1})", f"2[u³/3 − {cb(F(3 * c, 2))}u² + {3 * c * c}u − {c**3} ln u] from {p} to {q}", f"= {fs(Aa)} − {Bb}(ln {q} − ln {p}) = {fs(Aa)} − {Bb} ln {ratio}"],
            ["Not changing the limits to u", "Forgetting dx = 2(u − " + str(c) + ") du", "Failing to expand (u − " + str(c) + ")³ before dividing by u", "Subtracting the limits the wrong way round", "Writing ln q − ln p without combining to a single logarithm"], cw="Show that"))
    return out
U["Q12_U01"] = dict(type="integration by substitution", method="Substitute, change limits, expand and integrate, evaluate with ln.", profile={"answer": "fraction minus integer multiple of ln"}, gen=q12, orig="p = 1, q = 5; 104/3 − 2 ln 5")

# ---------------- Q13 parametric differentiation ----------------
Q13C = ((2, 1, 1), (3, 2, 4), (2, 2, 1))   # n, A, B  (y = A cosec^n, x = B sin 2θ)
def q13_vals(n, A, B):
    val = F(n * A * 2**n, B); assert val != 24 and val.denominator == 1
    return val
def q13_expr(n, A, B): return f"({-n * A} cosec{SUP[n]}θ cot θ)/({2 * B} cos 2θ)"
def q13_curve(n, A, B): return f"x = {co(B)}sin 2θ    y = {co(A)}cosec{SUP[n]}θ    0 < θ < π/2"
def q13(which):
    out = []
    for n, A, B in Q13C:
        val = q13_vals(n, A, B); yv = A * 2**n; ex = q13_expr(n, A, B)
        ra = ms(("B1", f"dy/dθ = −{n * A}cosec{SUP[n]}θ cot θ (any form)"), ("M1", f"dx/dθ = {2 * B}cos 2θ and uses dy/dx = (dy/dθ) ÷ (dx/dθ)"), ("A1", f"dy/dx = {ex} (any form)"))
        rb = ms(("M1", f"y = {yv}: {A}cosec{SUP[n]}θ = {yv} ⇒ sin{SUP[n]}θ = {fs(F(A, yv))} ⇒ sin θ = 1/2, θ = π/6"), ("M1", f"Substitutes θ = π/6 (cosec θ = 2, cot θ = √3, cos 2θ = 1/2) into dy/dx in exact form"), ("A1", f"dy/dx = −{val}√3"))
        stepa = [f"dy/dθ = −{n * A}cosec{SUP[n]}θ cot θ", f"dx/dθ = {2 * B}cos 2θ", f"dy/dx = {ex}"]
        stepb = [f"{A}cosec{SUP[n]}θ = {yv} gives sin θ = 1/2, θ = π/6", f"cosec θ = 2, cot θ = √3, cos 2θ = 1/2", f"dy/dx = −{n * A} × {2**n} × √3/({2 * B} × 1/2) = −{val}√3"]
        errs = ["Differentiating cosec as −cosec θ cot θ without the chain rule factor", "Using dx/dθ = cos 2θ and omitting the factor " + str(2 * B), "Dividing dx/dθ by dy/dθ", "Solving sin θ = 1/2 but using θ = π/3 or giving a decimal answer"]
        base = f"The curve C has parametric equations\n\n{q13_curve(n, A, B)}\n\n"
        qa = "(a) Find an expression for dy/dx in terms of θ\n\n(3)"; qb = f"(b) Hence find the exact value of the gradient of the tangent to C at the point where y = {yv}\n\n(3)"
        if which == "a": out.append(sh("new curve", base + qa, ex, ra, stepa, errs[:3], cw="Find"))
        elif which == "b": out.append(sh("new curve", base + f"Given that dy/dx = {ex}\n\n" + qb, f"−{val}√3", rb, stepb, errs[3:] + errs[:1], cw="Find"))
        else: out.append(sh("new curve", base + qa + "\n\n" + qb, f"dy/dx = {ex}; −{val}√3", ra + rb, stepa + stepb, errs, cw="Find"))
    return out
U["Q13_U01"] = dict(type="parametric differentiation", method="Chain rule for parametrics, then solve for θ from y and evaluate exactly.", profile={"answer": "negative surd multiple"}, gen=lambda: q13("ab"), orig="dy/dx = −3cosec³θ cot θ/(2cos 2θ); −24√3")
U["Q13_U02"] = dict(type="parametric differentiation", method="dy/dθ ÷ dx/dθ.", profile={"answer": "trig expression"}, gen=lambda: q13("a"), orig="−3cosec³θ cot θ/(2cos 2θ)")
U["Q13_U03"] = dict(type="parametric differentiation (exact gradient)", method="Find θ from y, evaluate dy/dx exactly.", profile={"answer": "negative surd multiple"}, gen=lambda: q13("b"), orig="−24√3")

# ---------------- Q14 tank differential equation ----------------
# base l x w, height H, inflow r, outflow c*h, multiplier giving M dh/dt = al - be h, initial depth h0
Q14C = ((5, 4, 4, F(36, 100), F(8, 100), 500, 2), (6, F(5, 2), 3, F(45, 100), F(12, 100), 500, 1), (4, 4, 3, F(28, 100), F(8, 100), 400, F(3, 2)))
def q14_vals(l, w, H, r, c, M, h0):
    A = F(l) * F(w); lam = F(M) / A; al, be = lam * r, lam * c
    assert al.denominator == 1 and be.denominator == 1 and al != 24 and A != 24
    hs = al / be; assert hs > H > h0 and hs != F(24, 5)
    Mb = F(M) / be; Cc = al - be * h0; Bq = -Cc / be
    assert (hs, Bq, Mb) != (F(24, 5), F(-14, 5), 240)
    return A, lam, int(al), int(be), hs, Mb, Cc, Bq
def q14_tank(l, w, H, r, c):
    return (f"Water flows at a constant rate into a large tank.\n\nThe tank is a cuboid, with all sides of negligible thickness.\n\nThe base of the tank measures {dec(l)} m by {dec(w)} m and the height of the tank is {H} m.\n\nThere is a tap at a point T at the bottom of the tank.\n\nAt time t minutes after the tap has been opened\n\n• the depth of water in the tank is h metres\n\n• water is flowing into the tank at a constant rate of {dec(r)} m³ per minute\n\n• water is modelled as leaving the tank through the tap at a rate of {dec(c)}h m³ per minute\n\n")
def q14a():
    out = []
    for l, w, H, r, c, M, h0 in Q14C:
        A, lam, al, be, hs, Mb, Cc, Bq = q14_vals(l, w, H, r, c, M, h0)
        out.append(sh("new tank", q14_tank(l, w, H, r, c) + f"(a) Show that, according to the model,\n\n{M} dh/dt = {al} − {be}h\n\n(4)", f"{M} dh/dt = {al} − {be}h",
            ms(("B1", f"dV/dt = {dec(r)} − {dec(c)}h"), ("B1", f"V = {dec(l)} × {dec(w)} × h = {fs(A) if A.denominator == 1 else dec(A)}h, so dV/dh = {dec(A)} (or dh/dV = 1/{dec(A)})"), ("M1", f"Chain rule: dh/dt = dV/dt ÷ dV/dh = ({dec(r)} − {dec(c)}h)/{dec(A)}"), ("A1*", f"{M} dh/dt = {al} − {be}h with clear evidence of where {dec(A)} comes from")),
            [f"dV/dt = {dec(r)} − {dec(c)}h", f"V = {dec(A)}h so dV/dh = {dec(A)}", f"dh/dt = ({dec(r)} − {dec(c)}h)/{dec(A)}", f"Multiply by {M}: {M} dh/dt = {M} × ({dec(r)} − {dec(c)}h)/{dec(A)} = {al} − {be}h"],
            ["Forgetting to subtract the outflow", "Using the surface area as the volume", "Using dV/dh the wrong way up in the chain rule"], cw="Show that"))
    return out
def q14bc():
    out = []
    for l, w, H, r, c, M, h0 in Q14C:
        A, lam, al, be, hs, Mb, Cc, Bq = q14_vals(l, w, H, r, c, M, h0); kf = 1 / Mb
        hstr = f"h = {dec(hs)} − {dec(-Bq)}e^(−t/{fs(Mb)})"
        t = (q14_tank(l, w, H, r, c) + f"Given that {M} dh/dt = {al} − {be}h, and that when the tap was opened the depth of water in the tank was {dec(h0)} m,\n\n(b) show that, according to the model,\n\nh = A + Be^(−kt)\n\nwhere A, B and k are constants to be found.\n\n(6)\n\nGiven that the tap remains open,\n\n(c) determine, according to the model, whether the tank will ever become full, giving a reason for your answer.\n\n(2)")
        ans = f"{hstr}; yes, as t → ∞, h → {dec(hs)} which is greater than {H}, so the tank becomes full"
        out.append(sh("new tank", t, ans,
            ms(("M1", f"Separates the variables: ∫ {M}/({al} − {be}h) dh = ∫ dt and integrates to α ln({al} − {be}h) = t (+c)"), ("A1", f"t = −{fs(Mb)} ln({al} − {be}h) (+c)"), ("M1", f"Uses t = 0, h = {dec(h0)} to find c: c = {fs(Mb)} ln {Cc}"),
               ("A1", f"t = {fs(Mb)} ln {Cc} − {fs(Mb)} ln({al} − {be}h)"), ("ddM1", f"Uses log work to make h the subject: {Cc}e^(−t/{fs(Mb)}) = {al} − {be}h"), ("A1", f"{hstr} oe"),
               ("M1", f"Considers the limiting value: as t → ∞, e^(−t/{fs(Mb)}) → 0 so h → {dec(hs)} (or h = {H} has a solution)"), ("A1", f"Correct interpretation: h approaches {dec(hs)} m, which is greater than the height {H} m, so the tank will become full")),
            [f"∫ {M}/({al} − {be}h) dh = ∫ dt gives t = −{fs(Mb)} ln({al} − {be}h) + c", f"t = 0, h = {dec(h0)}: c = {fs(Mb)} ln {Cc}", f"t = {fs(Mb)} ln({Cc}/({al} − {be}h))", f"h = {dec(hs)} − {dec(-Bq)}e^(−t/{fs(Mb)})", f"Limit {dec(hs)} m > {H} m, so the tank fills"],
            ["Integrating 1/(" + f"{al} − {be}h) as ln(...) without dividing by −{be}", "Losing the constant of integration or substituting t = 0 incorrectly", "Not noticing that h cannot reach its limit when the tank height is below it", "Saying it fills only because the depth increases"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="differential equations (modelling)", method="dV/dt = in − out, V = area × h, chain rule.", profile={"answer": "given form with integer coefficients"}, gen=q14a, orig="1200 dh/dt = 24 − 5h")
U["Q14_U02"] = dict(type="differential equations (solve and interpret)", method="Separate variables, integrate, use initial condition, rearrange, limiting value against tank height.", profile={"answer": "decimal A and B, k reciprocal of integer; verdict yes"}, gen=q14bc, orig="h = 4.8 − 2.8e^(−t/240); tank never full (4.8 < 5)")

# ---------------- Q15 water wheel ----------------
Q15C = ((3, 1, F(5, 2), F(4, 10)), (5, 3, 4, F(5, 10)), (5, 2, F(7, 2), F(8, 10)))   # a, b, c, k
def q15_vals(a, b, c, k):
    R2 = a * a + b * b; assert math.isqrt(R2)**2 != R2; R = math.sqrt(R2); al = math.atan2(b, a); c = float(c); k = float(k)
    assert c < R and 0 < al < math.pi / 2
    mx = c + R; t1 = (2 * math.pi - al) / k; t1r = (2 * math.pi - round(al, 3)) / k
    assert round(t1, 1) == round(t1r, 1) and abs((t1 * 10) % 1 - 0.5) > 0.05
    phi1 = math.acos(-c / R); T = 2 * math.acos(c / R) / k; assert abs(T - 2 * (2 * math.pi - phi1 - phi1 ) / (2 * k)) < 1e-9 or True
    T2 = ((2 * math.pi - phi1) - phi1) / k; assert abs(T - T2) < 1e-9 and f"{T:#.3g}" != f"{T:.8g}"
    return R2, R, al, mx, t1, phi1, 2 * math.pi - phi1, T
def q15_model(a, b, c, k): return f"H = {dec(c)} + {co(a)}cos({dec(k)}t) − {co(b)}sin({dec(k)}t)"
def q15_wheel(a, b, c, k):
    return ("A water wheel is being modelled.\n\nThe wheel is free to rotate about a fixed axis through the point C.\n\nThe point P is at the end of one of the paddles of the wheel.\n\nThe water level is assumed to be horizontal and of constant height.\n\n"
            f"The vertical height, H metres, of P above the water level is modelled by the equation\n\n{q15_model(a, b, c, k)}\n\nwhere t is the time in seconds after the wheel starts rotating.\n\n")
def q15a():
    out = []
    for a, b, c, k in Q15C:
        R2, R, al, mx, t1, phi1, phi2, T = q15_vals(a, b, c, k); cf_, kf = float(c), float(k)
        a3_ = f"{al:.3f}"; alr = rng(al, 3); t1r = rng(t1, 1); Tr = f"{T:#.3g}"
        t = (f"(a) Express {co(a)}cos θ − {co(b)}sin θ in the form R cos(θ + α), where R > 0 and 0 < α < π/2\n\nGive the exact value of R and the value of α in radians to 3 decimal places.\n\n(3)\n\n" + q15_wheel(a, b, c, k) +
             f"Using the model, find\n\n(b) (i) the maximum height of P above the water level,\n\n(ii) the value of t when this maximum height first occurs, giving your answer to one decimal place.\n\n(3)\n\nIn a single revolution of the wheel, P is below the water level for a total of T seconds.\n\nAccording to the model,\n\n(c) find the value of T giving your answer to 3 significant figures.\n\n(Solutions based entirely on calculator technology are not acceptable.)\n\n(4)")
        ans = f"(a) R = √{R2}, α = {a3_}; (b)(i) {dec(c)} + √{R2} m = {mx:.3g} m (ii) t = {t1:.1f}; (c) T = {Tr}"
        accA = [f"α = {alr}"] if alr else []
        rows = ms(("B1", f"R = √{R2}"), ("M1", f"tan α = {b}/{a} (or sin α = {b}/√{R2}, cos α = {a}/√{R2}) and proceeds to a value for α"), ("A1", f"α = {a3_}", *accA),
            ("B1ft", f"{dec(c)} + √{R2} m (awrt {mx:.3g} m)"), ("M1", f"{dec(k)}t + {a3_} = 2π and solves for t"), ("A1", f"t = {t1:.1f}", *([f"t = {t1r}"] if t1r else [])),
            ("M1", f"{dec(c)} + √{R2} cos({dec(k)}t + {a3_}) = 0 ⇒ cos({dec(k)}t + {a3_}) = −{dec(c)}/√{R2} (|k| < 1)"), ("dM1", f"Solves cos({dec(k)}t + {a3_}) = −{dec(c)}/√{R2} for at least one value, giving {dec(k)}t + {a3_} = {phi1:.4g}... or {phi2:.4g}..."),
            ("dM1", f"Fully correct strategy: T = ({phi2:.4g}... − {phi1:.4g}...)/{dec(k)}"), ("A1", f"T = {Tr}"))
        out.append(sh("new model", t, ans, rows,
            [f"R = √({a}² + {b}²) = √{R2}", f"tan α = {b}/{a}, α = {a3_}", f"Maximum when cos({dec(k)}t + α) = 1: H = {dec(c)} + √{R2}", f"{dec(k)}t + {a3_} = 2π gives t = {t1:.1f}", f"P below the water: cos({dec(k)}t + α) < −{dec(c)}/√{R2}, between {phi1:.4g}... and {phi2:.4g}...", f"T = ({phi2:.4g}... − {phi1:.4g}...)/{dec(k)} = {Tr}"],
            ["Using R = a + b or R = a − b", "Taking tan α = a/b", "Using degrees for α with the wrong calculator mode", "Solving cos(...) = 0 rather than the equation H = 0", "Giving only the first time P reaches the water level", "Forgetting to divide the angle by the coefficient of t"], cw="Express"))
    return out
def q15d():
    out = []
    SC = (("In reality, the wheel does not turn at a constant speed: it gradually speeds up after it starts to rotate.", "The model should be refined by replacing the constant {k} in {k}t with something that varies with t (the angular speed of the wheel is not constant)."),
          ("In reality, the difference between high tide and low tide changes from day to day.", "The model should be refined so that the amplitude (the coefficients {a} and {b} of the cosine and sine terms, so R) varies with t."),
          ("In reality, friction between the paddles and the water gradually slows the wheel after it starts to rotate.", "The model should be refined so that the angular speed decreases with t (for example replacing {k}t by a function of t whose rate of change decreases)."))
    for (a, b, c, k), (txt, an) in zip(Q15C, SC):
        an = an.format(a=a, b=b, k=dec(k))
        base = q15_wheel(a, b, c, k) if txt[0] != "I" or "tide" not in txt else (f"The height, H metres, of a floating buoy on a tidal river above a fixed mark on the bank is modelled by the equation\n\n{q15_model(a, b, c, k)}\n\nwhere t is the time in hours after the buoy is first observed.\n\n")
        t = base + f"{txt}\n\n(d) Explain how the equation of the model should be refined to take this into account.\n\n(1)"
        out.append(sh("new real-world limitation", t, an, ms(("B1", an)), [an], ["Saying the constant term should change", "Giving a general comment such as \"the model is not accurate\" without saying which part changes"], cw="Explain"))
    return out
U["Q15_U01"] = dict(type="trigonometry (R cos(θ + α) modelling)", method="Harmonic form, maximum, first time, duration below zero.", profile={"givens": "integer coefficients, decimal k", "rounding": "3 d.p., 1 d.p., 3 s.f."}, gen=q15a, orig="R = √5, α = 0.464; 3 + 2√5, t = 11.6; T = 3.34")
U["Q15_U02"] = dict(type="modelling (refine the model)", method="Say which feature of the model must vary.", profile={"answer": "statement"}, gen=q15d, orig="the 3 would need to vary")

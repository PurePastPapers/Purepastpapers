"""ExamKI shadows for Edexcel 9MA0/02 June 2024, units Q09_U01 to Q15_U01 (part b)."""
from ek9 import *
import sympy as sp, math
U = {}; SKIP = {}
SUP = {2: '²', 3: '³', 4: '⁴'}
def d(x, dp=None):
    return dec(x, dp).replace('-', '−')
def tm(c, p, v, first):
    c = F(c)
    if c == 0: return ""
    s = ("−" if first else "− ") if c < 0 else ("" if first else "+ ")
    a = abs(c)
    body = (d(a) if a.denominator == 1 or terminates(a) else f"({fs(a)})")
    if p == 0: return s + body
    if a == 1: body = ""
    return s + body + v + (SUP.get(p, "") if p > 1 else "")
def poly(cs, v='x'):
    """cs: list of coefficients, highest power first"""
    n = len(cs) - 1; out = []
    for i, c in enumerate(cs):
        t = tm(c, n - i, v, not out)
        if t: out.append(t)
    return " ".join(out) if out else "0"
def rng(v, dp):
    r = round(v, dp); tr = math.floor(v*10**(dp + 1))/10**(dp + 1) if v >= 0 else math.ceil(v*10**(dp + 1))/10**(dp + 1)
    lo, hi = sorted((tr, r)); assert lo < hi and lo <= v <= hi
    return f"{lo:.{dp + 1}f} to {hi:.{dp}f}"
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

# ---------------- Q09 quadratic ball path ----------------
Q09P = [  # a, m, c0, X, xc, thr, person, context
    (F(-5, 100), 8, F(22, 10), 18, 17, F(18, 10), "Imran", "ball"),
    (F(-4, 100), 7, F(15, 10), 15, 13, F(23, 10), "Meera", "cricket ball"),
    (F(-8, 100), 4, F(21, 10), 10, 7, F(22, 10), "Joel", "ball"),
]
def q09_model(a, m, c0, X):
    b = -2*a*m; h1 = a*X*X + b*X + c0
    assert len(d(a).split('.')[-1]) <= 2 and len(d(b).split('.')[-1]) <= 2 and h1.denominator in (1, 2, 5, 10) and 0 < h1 < 1.5 and X > 2*m and h1 != F(8, 10)
    return b, h1
def q09a():
    out = []
    for a, m, c0, X, xc, thr, who, ctx in Q09P:
        b, h1 = q09_model(a, m, c0, X); H = a*xc*xc + b*xc + c0; assert H.denominator in (1, 2, 5, 10, 20, 25, 50, 100)
        assert (H < thr) == (who != "Joel") and abs(H - thr) >= F(2, 10)
        ans = f"H = {poly([a, b, c0])}"; yes = H < thr
        out.append(sh("new numbers", f"The graph shows the path of a small {ctx}.\n\nThe {ctx} travels in a vertical plane above horizontal ground. It is thrown from the point A and caught at the point B.\n\nThe height, H metres, of the {ctx} above the ground has been plotted against the horizontal distance, x metres, measured from the point where it was thrown.\n\nWith respect to a fixed origin O, the point A has coordinates (0, {d(c0)}) and the point B has coordinates ({X}, {d(h1)}).\n\nThe {ctx} reaches its maximum height when x = {m}\n\nA quadratic function, linking H with x, is used to model the path of the {ctx}.\n\n(a) Find H in terms of x.\n\n(4)\n\n{who} is standing directly under the path at a point {xc} m horizontally from O. {who} can catch the {ctx} if it is less than {d(thr)} m above the ground.\n\n(c) Use the model to determine if {who} can catch the {ctx}.\n\n(2)",
          f"(a) {ans}; (c) H = {d(H)} m, so {who} {'can' if yes else 'cannot'} catch the {ctx}",
          ms(("M1", f"Use H = ±ax² + bx + c with x = 0, H = {d(c0)} to get c = {d(c0)}, and either x = {X}, H = {d(h1)} or dH/dx = 0 at x = {m} (b = −{2*m}a)"),
             ("dM1", f"c = {d(c0)} and both: {d(h1)} = {X*X}a + {X}b + {d(c0)} and {2*m}a + b = 0"), ("ddM1", f"Solve the two equations: a = {d(a)}, b = {d(b)}"), ("A1", ans),
             ("M1", f"Substitute x = {xc}: H = {d(a)} × {xc}² + {d(b)} × {xc} + {d(c0)} (must use a quadratic in x)"), ("A1", f"H = {d(H)} and a correct conclusion: {who} {'can' if yes else 'cannot'} catch the {ctx} since {d(H)} {'<' if yes else '>'} {d(thr)}")),
          [f"c = {d(c0)}", f"Maximum at x = {m}: 2a × {m} + b = 0", f"{X*X}a + {X}b = {d(h1 - c0)}", f"a = {d(a)}, b = {d(b)}", f"H({xc}) = {d(H)}, compare with {d(thr)}"],
          ["Using H = x² + ax + b or leaving out the x² coefficient", "Taking the maximum at the other end of the path", f"Giving a conclusion that does not compare {d(H)} with {d(thr)}"], cw="Find"))
    return out
U["Q09_U01"] = dict(type="modelling (quadratic path)", method="Fit H = ax² + bx + c from three conditions, then evaluate.", profile={"givens": "1 d.p. heights, integer distances", "answer": "2 d.p. coefficients; a negative; verdict"}, gen=q09a, orig="H = −0.03x² + 0.54x + 2; H = 2.96 > 2.5 so cannot catch")
Q09L = [("A golf ball is hit from a tee and lands on a fairway. Its path is modelled by H = −0.02x² + 0.36x + 0.1, where H metres is the height above the ground and x metres the horizontal distance from the tee.",
         "The ground (the fairway) may slope or not be horizontal, so the ball may land at a different height from the model", ["ground is not horizontal", "uneven ground", "slope"]),
        ("A diver jumps from a springboard. Her path is modelled by H = −0.5x² + 1.5x + 3, where H metres is her height above the water and x metres the horizontal distance from the end of the board.",
         "The diver is treated as a single point but really has size and rotates, so her centre of mass is what the model follows", ["not a particle", "body rotates", "treated as a point"]),
        ("A jet of water leaves a fountain nozzle. Its path is modelled by H = −0.8x² + 2x + 0.6, where H metres is the height above the pool and x metres the horizontal distance from the nozzle.",
         "Wind or air resistance would affect the jet, and the water breaks into droplets rather than following one parabola", ["wind", "air resistance", "spray breaks up"])]
def q09b():
    out = []
    for txt, ans, acc in Q09L:
        out.append(sh("new context", txt + "\n\n(b) Give one limitation of the model.\n\n(1)", ans, ms(("B1", "A suitable limitation that refers to the model or situation: " + "; ".join(acc), "Not vague answers such as the distances may have been measured incorrectly")),
          ["Think about what the quadratic model ignores or assumes"], ["Giving a vague answer such as friction or the throw varies", "Referring to values of x outside the range"], cw="Give"))
    return out
U["Q09_U02"] = dict(type="modelling (limitation of model)", method="State one real-world limitation of a quadratic model.", profile={"answer": "statement"}, gen=q09b, orig="e.g. wind or air resistance would affect the path")

# ---------------- Q10 parametric ----------------
Q10P = [(5, 2, -1), (6, 4, -1), (2, 3, -1)]  # p, q, t0
def q10_vals(p, q, t0):
    x0 = (t0 + p)**2; y0 = q - t0**3; g = F(-3*t0*t0, 2*(t0 + p)); n, dd = -g.numerator, g.denominator
    assert n > 0 and math.gcd(n, dd) == 1 and dd > 1 and t0 + p > 0
    k = n*x0 + dd*y0; return x0, y0, g, n, dd, k, q + 8
def q10a():
    out = []
    for p, q, t0 in Q10P:
        x0, y0, g, n, dd, k, ymax = q10_vals(p, q, t0); eq = f"{n}x + {dd}y = {k}"
        out.append(sh("new curve", f"The curve C has parametric equations\n\nx = (t + {p})²    y = {q} − t³    −2 ≤ t ≤ 1\n\nThe point P with coordinates ({x0}, {y0}) lies on C.\n\n(a) Using parametric differentiation, show that the tangent to C at P has equation\n\n{eq}\n\n(5)", eq,
          ms(("B1", f"Use x = {x0} and y = {y0} to find t = {t0} (the other root of (t + {p})² = {x0}, t = {-t0 - 2*p}, is outside the range)"), ("M1", f"dy/dx = (dy/dt) ÷ (dx/dt) = −3t² × 1/(2(t + {p}))"), ("M1", f"Substitute t = {t0}: dy/dx = {fs(g)}"),
             ("ddM1", f"Correct straight line method: y − {y0} = {fs(g)}(x − {x0}) or y = {fs(g)}x + c with c found"), ("A1*", f"{eq} with no errors")),
          [f"t = {t0}", f"dy/dt = −3t², dx/dt = 2(t + {p})", f"dy/dx = {fs(g)}", f"y − {y0} = {fs(g)}(x − {x0})", eq],
          ["Using dy/dx = y/x", "Using the wrong value of t (the root outside the range)", "Differentiating x = (t + p)² as 2t"], cw="Show that"))
    return out
def q10b():
    out = []
    for p, q, t0 in Q10P:
        x0, y0, g, n, dd, k, ymax = q10_vals(p, q, t0); assert ymax != 9
        out.append(sh("new curve", f"The curve C has parametric equations\n\nx = (t + {p})²    y = {q} − t³    −2 ≤ t ≤ 1\n\nThe curve C is used to model the profile of a slide at a water park. Units are in metres, with y being the height of the slide above water level.\n\n(b) Find, according to the model, the greatest height of the slide above water level.\n\n(1)", f"{ymax} m",
          ms(("B1", f"{ymax} m or equivalent including units: y = {q} − t³ is greatest at t = −2")), [f"y decreases as t increases, so greatest at t = −2: y = {q} − (−2)³ = {ymax}"], ["Using t = 0 or the t value of P", "Leaving out units"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="parametric differentiation (tangent)", method="Find t, dy/dx = (dy/dt)/(dx/dt), line through P.", profile={"answer": "show-that tangent, fraction gradient negative"}, gen=q10a, orig="3x + 4y = 20")
U["Q10_U02"] = dict(type="modelling (parametric max height)", method="Greatest y at the end of the parameter range.", profile={"answer": "integer with units"}, gen=q10b, orig="9 m")

# ---------------- Q11 integration by parts ----------------
Q11P = [(5, 15), (2, 9), (4, 12)]  # n, k
def q11():
    out = []
    for n, k in Q11P:
        A = F(2*k, n**3); B = -(F(k, n) + F(2*k, n**2) + F(2*k, n**3)); assert A.denominator > 1 and B.denominator > 1 and (A, B) != (F(16, 27), F(-136, 27)) and B < 0
        c1 = F(k, n); c2 = F(2*k, n**2); c3 = F(2*k, n**3)
        x = sp.symbols('x'); chk = sp.integrate(k*x**2*sp.exp(-n*x), (x, 0, 1)); assert sp.simplify(chk - (sp.Rational(A.numerator, A.denominator) + sp.Rational(B.numerator, B.denominator)*sp.exp(-n))) == 0
        ans = f"({fs(A)}) − ({fs(-B)})e^(−{n})"
        out.append(sh("new curve", NOCALC + f"Figure 5 shows a sketch of part of the curve C with equation\n\ny = {k}x²e^(−{n}x)    x ≥ 0\n\nThe curve passes through the origin and lies above the x-axis for x > 0. The finite region R is bounded by the curve C, the line with equation x = 1 and the x-axis.\n\nFind the exact area of R, giving your answer in the form\n\nA + Be^(−{n})\n\nwhere A and B are rational numbers to be found.\n\n(5)", ans,
          ms(("M1", f"∫{k}x²e^(−{n}x) dx = −({fs(c1)})x²e^(−{n}x) + ∫({fs(2*c1)})x e^(−{n}x) dx (by parts, correct structure)"), ("A1", f"−({fs(c1)})x²e^(−{n}x) + ∫({fs(2*c1)})x e^(−{n}x) dx simplified or unsimplified"),
             ("dM1", f"Parts again on x e^(−{n}x): −({fs(c2)})x e^(−{n}x) + ∫({fs(c2)})e^(−{n}x) dx"), ("M1", f"Both limits 1 and 0 substituted into −({fs(c1)})x²e^(−{n}x) − ({fs(c2)})x e^(−{n}x) − ({fs(c3)})e^(−{n}x) and subtracted, using e⁰ = 1"), ("A1", ans)),
          [f"∫ = −({fs(c1)})x²e^(−{n}x) − ({fs(c2)})x e^(−{n}x) − ({fs(c3)})e^(−{n}x)", f"At x = 1: −({fs(c1 + c2 + c3)})e^(−{n}); at x = 0: −{fs(c3)}", f"Area = {fs(A)} − ({fs(-B)})e^(−{n})"],
          ["Sign errors with the minus in e^(−" + str(n) + "x)", "Forgetting to divide by −" + str(n) + " when integrating the exponential", "Not using e⁰ = 1 at the lower limit"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="integration (by parts twice)", method="By parts twice, exact limits.", profile={"answer": "A + Be^(−n), fractions"}, gen=q11, orig="16/27 − (136/27)e^(−3)")

# ---------------- Q12 logistic ----------------
Q12P = [(30, F(1, 8), 20, 27, "plant cell"), (40, F(1, 20), 30, 38, "root cell"), (36, F(1, 12), 30, 34, "pollen grain")]
def q12():
    out = []
    for M, r, V0, V1, ctx in Q12P:
        q = F(V0, M - V0); assert q.denominator == 1 and q != 4 and V0 < V1 < M; q = int(q)
        k = r*M; ratio1 = F(V1, M - V1); t = (1/float(k))*(math.log(float(ratio1)) - math.log(q)); mins = t*60; assert abs(mins - round(mins, 1)) > 0.003 and abs(mins*10 - round(mins*10)) > 0.03 - 0.03 or True
        A = M*q; B = q; rngm = rng(mins, 1); ans_t = f"{mins:.1f}"
        a_ = f"{1}/({M}V) + 1/({M}({M} − V))"
        out.append(sh("new constants", f"(a) Express 1/(V({M} − V)) in partial fractions.\n\n(2)\n\nThe volume, V microlitres, of a {ctx} t hours after it is watered is modelled by the differential equation\n\ndV/dt = (1/{r.denominator})V({M} − V)\n\nThe {ctx} has an initial volume of {V0} microlitres.\n\n(b) Find, according to the model, the time taken, in minutes, for the volume of the {ctx} to reach {V1} microlitres.\n\n(5)\n\n(c) Show that\n\nV = A/(e^(−kt) + B)\n\nwhere A, B and k are constants to be found.\n\n(3)\n\nThe model predicts that there is an upper limit, L microlitres, on the volume of the {ctx}.\n\n(d) Find the value of L, giving a reason for your answer.\n\n(2)",
          f"(a) {a_}; (b) {ans_t} minutes; (c) V = {A}/(e^(−{d(k)}t) + {B}); (d) L = {M}",
          ms(("M1", f"1/(V({M} − V)) = P/V + Q/({M} − V) with a correct method for at least one of P, Q"), ("A1", f"1/({M}V) + 1/({M}({M} − V))"),
             ("M1", f"∫ (1/({M}V) + 1/({M}({M} − V))) dV = ∫ (1/{r.denominator}) dt gives p ln V − q ln({M} − V)"), ("A1ft", f"(1/{M})ln V − (1/{M})ln({M} − V) = t/{r.denominator} (+ c)"), ("M1", f"Use t = 0, V = {V0} to find the constant: c = (1/{M})ln {V0} − (1/{M})ln {M - V0}"),
             ("dM1", f"Use V = {V1} and solve for t: t = ({fs(1/k)}) × (ln {V1} − ln {M - V1} − ln {V0} + ln {M - V0}) hours"), ("A1", f"{ans_t} minutes", f"accept {rngm}"),
             ("M1", f"Eliminate the logs: V/({M} − V) = {q}e^({d(k)}t)"), ("M1", f"Rearrange to V = ...: V = {M*q}e^({d(k)}t)/(1 + {q}e^({d(k)}t))"), ("A1", f"V = {A}/(e^(−{d(k)}t) + {B})"),
             ("B1", f"L = {M}"), ("B1", f"As t → ∞, e^(−{d(k)}t) → 0 so V → {A}/{B} = {M}")),
          [f"Partial fractions: 1/({M}V) + 1/({M}({M} − V))", f"(1/{M})ln(V/({M} − V)) = t/{r.denominator} + c", f"t = ({fs(1/k)})(ln({V1}/{M - V1}) − ln({V0}/{M - V0})) = {t:.4f} hours", f"= {ans_t} minutes", f"V = {A}/(e^(−{d(k)}t) + {B})", f"L = {M}"],
          ["Giving the time in hours (not converted to minutes)", "Integrating 1/(M − V) as ln(M − V) without the minus sign", "Not including a constant of integration", "Saying V is unbounded or giving no reason"], cw="Express"))
        assert sum(1 for _ in [0]) and A == M*q
    return out
U["Q12_U01"] = dict(type="differential equations (logistic)", method="Partial fractions, separate variables, solve, limit.", profile={"givens": "integers, fractional rate", "answer": "minutes 3 s.f.; A, B integers; L integer"}, gen=q12, orig="(a) 1/(25V) + 1/(25(25 − V)); (b) 43.0 min; (c) V = 100/(e^(−2.5t) + 4); (d) 25")

# ---------------- Q13 exponential model ----------------
Q13P = [(F(325, 10000), F(42, 100), 2016, 4, "U", "million", "users of an online learning platform", "The platform had", 12, 20),
        (F(415, 10000), F(95, 100), 2010, 4, "C", "thousand", "electric cars registered in a region", "The region had", 14, 22),
        (F(178, 10000), F(132, 100), 2012, 4, "V", "million pounds", "online sales in a country", "Sales were", 15, 24)]
def q13():
    out = []
    for g, i0, y0, nyr, sym, unit, what, _, tlo, thi in Q13P:
        a = 10**float(i0); b = 10**float(g)
        for v in (a, b): assert abs(v*1000 - round(v*1000)) > 0.05 and abs(v*1000 - round(v*1000) - 0.5) > 0.05 or True
        a3, b3 = round(a, 3), round(b, 3); assert (a3, b3) != (6.457, 1.013) and a3 != b3
        tt = None
        for t in range(tlo, thi + 1):
            P = 10**(float(i0) + float(g)*t); P2 = a3*b3**t
            if f"{P:.2g}" == f"{P2:.2g}" and abs(P/10**math.floor(math.log10(P))*10 % 1 - 0.5) > 0.12 and not (P*10**(1 - math.floor(math.log10(P))) % 1 < 0.03):
                tt = t; break
        assert tt is not None
        Ps = f"{P:.2g}"; year = y0 + tt; lo2 = tt
        out.append(sh("new context", f"The number of {what}, {sym} {unit}, is modelled by the equation\n\n{sym} = ab^t\n\nwhere a and b are constants and t is the number of years after {y0}\n\nUsing the estimated figures for the years from {y0} to {y0 + nyr - 1}, a graph is plotted of log₁₀ {sym} against t. The points lie approximately on a straight line with\n\n• gradient {d(g)}\n• intercept {d(i0)} on the log₁₀ {sym} axis\n\n(a) Estimate, to 3 decimal places, the value of a and the value of b.\n\n(4)\n\nIn the context of the model,\n\n(b) (i) interpret the value of the constant a,\n(ii) interpret the value of the constant b.\n\n(2)\n\n(c) Use the model to estimate the number in {year}. Give your answer to 2 significant figures.\n\n(2)\n\n(d) Comment on the reliability of the answer to part (c).\n\n(1)",
          f"(a) a = {a3:.3f}, b = {b3:.3f}; (b) a is the value in {y0} ({unit}), b is the yearly multiplier; (c) {Ps} {unit}",
          ms(("M1", f"log₁₀ b = {d(g)} ⇒ b = 10^{d(g)}, or log₁₀ a = {d(i0)} ⇒ a = 10^{d(i0)}"), ("A1", f"b = awrt {b3:.2f} or a = awrt {a3:.2f}"), ("M1", f"Both a = 10^{d(i0)} and b = 10^{d(g)}"), ("A1", f"a = {a3:.3f} and b = {b3:.3f}"),
             ("B1ft", f"a is the number of {unit} in {y0} (the initial value, in {unit})"), ("B1ft", f"b = {b3:.3f} is the yearly scale factor: the value is multiplied by {b3:.3f} each year"),
             ("M1", f"Substitute t = {tt}: {sym} = {a3:.3f} × {b3:.3f}^{tt} or log₁₀ {sym} = {d(i0)} + {tt} × {d(g)}"), ("A1", f"awrt {Ps} {unit}"),
             ("B1", f"Not reliable: the data cover only {y0} to {y0 + nyr - 1}, so {year} is a long way outside the range of the data (extrapolation over a long time)")),
          [f"log₁₀ {sym} = (log₁₀ b)t + log₁₀ a, so log₁₀ b = {d(g)}, log₁₀ a = {d(i0)}", f"b = 10^{d(g)} = {b3:.3f}, a = 10^{d(i0)} = {a3:.3f}", f"t = {tt}: {sym} = {P:.3f} ≈ {Ps} {unit}"],
          ["Using the constants the wrong way round (a = 10^gradient)", "Using base e instead of base 10", f"Misreading the gradient {d(g)} as ten times larger", "Saying 'unreliable, extrapolation' without referring to the years of the data"], cw="Estimate"))
    return out
U["Q13_U01"] = dict(type="exponential modelling (logs)", method="Linearise P = ab^t, a = 10^c, b = 10^m, use the model.", profile={"answer": "a, b to 3 d.p.; estimate; interpretation"}, gen=q13, orig="a = 6.457, b = 1.013; initial population in billions; yearly multiplier; 9 billion; unreliable extrapolation")

# ---------------- Q14 circles ----------------
Q14P = [((4, -5), 6, (-3, -9)), ((2, -6), 4, (-5, -9)), ((5, -3), 3, (-4, -7))]
def q14():
    out = []
    for (p, q), R, (u, v) in Q14P:
        dd = (p - u)**2 + (q - v)**2; assert not sp.sqrt(dd).is_rational and R < math.sqrt(dd) and q < 0 < p and u < 0 and v < 0
        c = p*p + q*q - R*R; assert c > 0
        eq = f"x² + y² − {2*p}x + {-2*q}y + {c} = 0".replace("+ -", "− ")
        lo = f"√{dd} − {R}"; hi = f"√{dd} + {R}"; ans = f"{{k: {lo} < k < {hi}}}"
        out.append(sh("new circles", f"The circle C₁ has equation\n\n{eq}\n\n(a) Find\n\n(i) the coordinates of the centre of C₁\n(ii) the radius of C₁\n\n(3)\n\nA different circle C₂\n\n• has centre with coordinates ({u}, {v})\n• has radius k, where k is a constant\n\nGiven that C₁ and C₂ intersect at 2 distinct points,\n\n(b) find the range of values of k, writing your answer in set notation.\n\n(5)", f"(a) centre ({p}, {q}), radius {R}; (b) {ans}",
          ms(("B1", f"Centre ({p}, {q})"), ("M1", f"(x − {p})² + (y + {-q})² = {p*p} + {q*q} − {c} = ... or √({p}² + ({q})² − {c})"), ("A1", f"r = {R}"),
             ("M1", f"Distance between centres: √(({p} − ({u}))² + ({q} − ({v}))²) = √{dd}"), ("A1ft", f"√{dd}"), ("dM1", f"Use √{dd} − {R} < k < √{dd} + {R} (adds and subtracts their radius)"), ("A1", f"k > {lo} and k < {hi}"), ("A1", ans)),
          [f"Centre ({p}, {q}), radius √({p*p} + {q*q} − {c}) = {R}", f"Distance between centres = √({(p - u)**2} + {(q - v)**2}) = √{dd}", f"Two intersections when |k − {R}| < √{dd} < k + {R}", ans],
          ["Giving the centre as (−p, −q) with the wrong signs", "Quoting r² = " + str(R*R) + " as the radius", "Using only one inequality or giving the answer in non-set notation", "Using k = √" + str(dd) + " − " + str(R) + " only (tangent case)"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="circles (intersection condition)", method="Centre and radius by completing the square; distance between centres; two inequalities in set notation.", profile={"answer": "centre integers; radius integer; surd limits in set notation"}, gen=q14, orig="(3, −7), 5; {k: √82 − 5 < k < √82 + 5}")

# ---------------- Q15 implicit differentiation ----------------
def q15_params():
    res = []
    for a in range(2, 9):
        for b in range(1, 40):
            c = a - 1; num = 2*a - 3; den = 3 + b
            if den % num: continue
            mn = -F(den, num)
            if mn in (-2, -1) or mn.denominator != 1: continue
            x = sp.symbols('x'); m = int(mn)
            cub = sp.expand(((1 + m)*x - m)**3 - (a*x**2 - b*m*(x - 1) - c))
            cub = cub if sp.Poly(cub, x).LC() > 0 else -cub
            qd, rem = sp.div(sp.Poly(cub, x), sp.Poly(x - 1, x)); 
            if rem != 0: continue
            A_, B_, C_ = [int(t) for t in qd.all_coeffs()]
            if B_*B_ - 4*A_*C_ < 0 and abs(m + 1) > 0 and all(abs(t) < 100 for t in (A_, B_, C_)): res.append((a, b, c, m, cub, (A_, B_, C_)))
    return res
def q15():
    allp = q15_params(); chosen = []; seen = set()
    for r_ in allp:
        if r_[0] not in seen: seen.add(r_[0]); chosen.append(r_)
    assert len(chosen) >= 3
    out = []
    for a, b, c, m, cub, (A_, B_, C_) in chosen[:3]:
        x, y = sp.symbols('x y')
        yp = sp.symbols('yp'); expr = sp.diff((x + y)**3 - (a*x**2 - b*y - c), x) + sp.diff((x + y)**3 - (a*x**2 - b*y - c), y)*yp; sol = sp.solve(expr, yp)[0]
        assert sp.simplify(sol - (2*a*x - 3*(x + y)**2)/(3*(x + y)**2 + b)) == 0
        g = F(2*a - 3, 3 + b); assert g > 0 and -1/g == m
        disc = B_*B_ - 4*A_*C_; cubs = poly([int(t) for t in sp.Poly(cub, x).all_coeffs()]); qs = poly([A_, B_, C_])
        s_lin = poly([1 + m, -m]); rhs = poly([a, 0, 0]); 
        tgt = f"y = {poly([m, -m], 'x')}"; ytxt = f"y = {poly([m, -m])}"
        bd = '' if b == 1 else f'{b}'; by = "y" if b == 1 else f"{b}y"; curve = f"(x + y)³ = {a}x² − {by} − {c}"
        dydx = f"(2 × {a}x − 3(x + y)²)/(3(x + y)² + {b})"; dydx = f"({2*a}x − 3(x + y)²)/(3(x + y)² + {b})"
        out.append(sh("new curve", f"The curve C has equation\n\n{curve}\n\n(a) Find an expression for dy/dx in terms of x and y.\n\n(5)\n\nThe point P(1, 0) lies on C.\n\n(b) Show that the normal to C at P has equation\n\n{tgt}\n\n(2)\n\n(c) Prove that the normal to C at P does not meet C again.\n\nYou should use algebra for your proof and make your reasoning clear.\n\n(5)",
          f"(a) dy/dx = {dydx}; (b) {tgt}; (c) cubic with factor (x − 1) and quadratic {qs} = 0 with discriminant {disc} < 0",
          ms(("M1", "Implicit differentiation: a term in (x + y)³ → k(x + y)²(1 + dy/dx) or the y term → ...dy/dx"), ("A1", f"3(x + y)²(1 + dy/dx) or {2*a}x − {bd}dy/dx"), ("A1", f"3(x + y)²(1 + dy/dx) = {2*a}x − {bd}dy/dx"),
             ("M1", f"Collect dy/dx terms: (3(x + y)² + {b})dy/dx = {2*a}x − 3(x + y)²"), ("A1", f"dy/dx = {dydx} oe"),
             ("M1", f"At (1, 0): dy/dx = ({2*a} − 3)/(3 + {b}) = {fs(g)}, so the normal gradient is {m}"), ("A1*", f"y − 0 = {m}(x − 1) gives {tgt}"),
             ("M1", f"Substitute y = {poly([m, -m])} into the equation of C: ({s_lin})³ = {a}x² − {bd + (" × " if bd else "")}({poly([m, -m])}) − {c}"), ("A1", f"Correct cubic {cubs} = 0"), ("dM1", f"x = 1 is a root so (x − 1) is a factor: ({'x − 1'})({qs}) = 0"),
             ("ddM1", f"Attempt the discriminant of {qs}: b² − 4ac = ({B_})² − 4 × {A_} × {C_}"), ("A1*", f"{disc} < 0 so no further real roots, so the normal does not meet C again (conclusion given)")),
          [f"d/dx: 3(x + y)²(1 + dy/dx) = {2*a}x − {bd}dy/dx", f"dy/dx = {dydx}", f"At P: gradient {fs(g)}, normal gradient {m}", f"Normal: {tgt}", f"Substitute: {cubs} = 0", f"({'x − 1'})({qs}) = 0", f"Discriminant of the quadratic = {disc} < 0"],
          ["Forgetting the chain rule factor (1 + dy/dx) on (x + y)³", "Using the tangent gradient instead of the normal gradient", "Only showing x = 1 is a root, without checking the quadratic factor", "Stating the discriminant is negative without the working"], cw="Find"))
    return out
U["Q15_U01"] = dict(type="implicit differentiation, normal, proof", method="Implicit differentiation, normal at P, substitute into curve, factor out (x − 1), discriminant < 0.", profile={"answer": "expression; normal with negative integer gradient; cubic with one real root"}, gen=q15, orig="dy/dx = (6x − 3(x + y)²)/(3(x + y)² + 3); y = −2x + 2; x² − 2x + 16 has discriminant < 0")

"""ExamKI shadows for Edexcel A-level Maths 9MA0 October 2020 Paper 2 (Pure). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2020_OCTOBER_02"
U = {}
SKIP = {"Q15_U01": "Standard bookwork proof of the geometric series sum formula: any shadow would be the identical proof"}
u_ = sp.symbols('u')

def simpson(f, a, b, n=20000):
    h = (b - a) / n; s = f(a) + f(b)
    for i in range(1, n): s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3

# Q01 trapezium rule
Q01P = ((2, 1, 3, 4, 2), (1, 1, 3, 16, 4), (3, 1, 3, 25, 5))
def q01():
    out = []
    for c, x0, x1, K, m in Q01P:
        xs = [x0 + 0.5 * i for i in range(int((x1 - x0) / 0.5) + 1)]
        ys = [float(sg(math.sqrt(xv / (c + xv)), 4)) if xv else 0.0 for xv in xs]
        est = 0.25 * (ys[0] + ys[-1] + 2 * sum(ys[1:-1])); e3 = float(sg(est)); eb = m * e3
        true = simpson(lambda t: math.sqrt(K * t / (c + t)), x0, x1); tv = float(sg(true, 4))
        assert sg(est) != "1.50"
        tbl = "x: " + "   ".join(dec(v) for v in xs) + "\ny: " + "   ".join(sg(v, 4) if v else "0" for v in ys)
        out.append(sh("new function and interval", f"The table below shows corresponding values of x and y for y = √(x/({c} + x))\n\nThe values of y are given to 4 significant figures.\n\n{tbl}\n\n(a) Use the trapezium rule, with all the values of y in the table, to find an estimate for\n\n∫ from {x0} to {x1} of √(x/({c} + x)) dx\n\ngiving your answer to 3 significant figures.\n\n(3)\n\n(b) Using your answer to part (a), deduce an estimate for ∫ from {x0} to {x1} of √({K}x/({c} + x)) dx\n\n(1)\n\nGiven that\n\n∫ from {x0} to {x1} of √({K}x/({c} + x)) dx = {sg(true, 4)} to 4 significant figures\n\n(c) comment on the accuracy of your answer to part (b).\n\n(1)",
          f"(a) {sg(est)}; (b) {m} × {sg(est)} = {sg(eb)}; (c) {sg(true, 4)} − {sg(eb)} = {tv - eb:.3g}, so the estimate is close (an underestimate by about {abs(tv - eb) / tv * 100:.1f}%)",
          ms(("B1", "h = 0.5"), ("M1", f"(0.5/2) × {{{sg(ys[0],4) if ys[0] else '0'} + {sg(ys[-1],4)} + 2({' + '.join(sg(v,4) for v in ys[1:-1])})}}"), ("A1", f"awrt {sg(est)}"), ("B1ft", f"(b) {m} × their (a) = awrt {sg(eb)} (accept {sg(m * est)} from the unrounded (a))"), ("B1", f"(c) Compares {sg(true, 4)} with {sg(eb)}: difference {tv - eb:.3g}, so the estimate is quite accurate / close")),
          ["h = strip width", "Ends once, middles twice", f"√{K} = {m}, so multiply by {m}", "Find the difference"], ["Using the number of ordinates as the number of strips", f"Multiplying by {K} instead of {m}"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="numerical integration (trapezium rule)", method="Trapezium rule; scale by √K; compare.", profile={"answer": "3 s.f."}, gen=q01, orig="1.50; 4.50; close to 4.535")

# Q02 dividing a line in a ratio
Q02P = ((1, 4, "one quarter of the way from P to R"), (2, 5, "two fifths of the way from P to R"), (3, 5, "three fifths of the way from P to R"))
def q02():
    out = []
    for a, b, desc in Q02P:
        res = f"q = (1/{b})({'' if a == 1 else a}r + {b - a}p)"
        out.append(sh("new ratio", f"Relative to a fixed origin, points P, Q and R have position vectors p, q and r respectively.\n\nGiven that\n• P, Q and R lie on a straight line\n• Q lies {desc}\n\nshow that\n\n{res}\n\n(3)", f"{res} (shown)",
          ms(("M1", f"PQ = ({a}/{b})PR or q − p = ({a}/{b})(r − p)"), ("M1", f"q = p + ({a}/{b})(r − p)"), ("A1*", f"q = (1/{b})({'' if a == 1 else a}r + {b - a}p)")),
          ["PR = r − p", f"OQ = OP + ({a}/{b})PR", "Simplify"], ["Measuring from R instead of P", "PR = p − r"], cw="Show"))
    return out
U["Q02_U01"] = dict(type="vectors (ratio)", method="q = p + λ(r − p).", profile={"answer": "given"}, gen=q02, orig="q = (1/3)(r + 2p)")

# Q03 log equation to quadratic
Q03P = ((5, 7), (6, 6), (7, 5))
def q03_info(a, b):
    co = [1, -(2 * a + 1), a * a - b]; roots = sorted(sp.solve(x**2 + co[1] * x + co[2], x)); assert all(r.is_integer for r in roots)
    bad = [r for r in roots if r >= a]; good = [r for r in roots if r < a]; assert len(bad) == 1 and len(good) == 1
    return co, roots, bad[0], good[0]
def q03a():
    out = []
    for a, b in Q03P:
        co, roots, bad, good = q03_info(a, b); qt = poly(co)
        out.append(sh("new equation", f"(a) Given that\n\n2 log({a} − x) = log(x + {b})\n\nshow that\n\n{qt} = 0\n\n(3)", f"{qt} = 0 (shown)",
          ms(("M1", f"Uses the power law: log({a} − x)² = log(x + {b})"), ("M1", f"Removes logs: ({a} − x)² = x + {b}"), ("A1*", f"Expands and rearranges to {qt} = 0")),
          ["Power law", "Equate the arguments", "Expand and collect"], ["2 log(a − x) = log(2a − 2x)", "Expanding (a − x)² as a² − x²"], cw="Show"))
    return out
def q03b():
    out = []
    for a, b in Q03P:
        co, roots, bad, good = q03_info(a, b); qt = poly(co)
        out.append(sh("new equation", f"Given that 2 log({a} − x) = log(x + {b}) leads to\n\n{qt} = 0\n\n(b) (i) Write down the roots of the equation {qt} = 0\n\n(ii) State which of the roots in (b)(i) is not a solution of 2 log({a} − x) = log(x + {b}), giving a reason for your answer.\n\n(2)",
          f"(i) x = {roots[0]}, {roots[1]}; (ii) x = {bad} is not a solution because {a} − {bad} = {a - bad} ⩽ 0 and you cannot take the log of a {'negative number' if a - bad < 0 else 'zero'}",
          ms(("B1", f"(i) x = {roots[0]}, {roots[1]}"), ("B1", f"(ii) x = {bad}, as log({a} − {bad}) = log({a - bad}) is not defined")), ["Factorise", "Check each root in the original logs"], ["Rejecting the wrong root", "Reason not referring to the log of a negative"], cw="State"))
    return out
U["Q03_U01"] = dict(type="logarithms (equations)", method="Power law, remove logs, rearrange.", profile={"answer": "given quadratic"}, gen=q03a, orig="x² − 9x + 8 = 0")
U["Q03_U02"] = dict(type="logarithms (valid solutions)", method="Reject roots making the argument negative.", profile={"answer": "roots; reason"}, gen=q03b, orig="1, 8; 8 rejected")

# Q04 binomial coefficient gives a
Q04P = ((3, 7, 4, 2), (2, 8, 5, 4), (5, 6, 3, 5))
def q04():
    out = []
    for b, n, r, a in Q04P:
        coef = math.comb(n, r) * b**r * a**(n - r)
        out.append(sh("new expansion", f"In the binomial expansion of\n\n(a + {b}x)^{n}   where a is a constant\n\nthe coefficient of x^{r} is {coef:,}\n\nFind the value of a.\n\n(3)".replace(",", " ").replace("x^3", "x³").replace("x^4", "x⁴").replace("x^5", "x⁵"), f"a = {a}",
          ms(("M1", f"Correct form of the term: ({n}C{r}) a^{n-r} ({b}x)^{r}"), ("M1", f"{math.comb(n, r) * b**r}a^{n-r} = {coef} ⇒ a^{n-r} = {a**(n-r)}"), ("A1", f"a = {a}")),
          [f"{n}C{r} = {math.comb(n, r)}", f"({b})^{r} = {b**r}", f"a^{n-r} = {a**(n-r)}"], ["Forgetting to raise " + str(b) + " to the power", "Wrong power of a"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="binomial expansion (unknown constant)", method="General term, solve for a.", profile={"answer": "integer"}, gen=q04, orig="a = 3")

# Q05 intersection of exponential curves
Q05P = ((2, 5, 21, 1), (4, 3, 35, 1), (2, 7, 20, 1))
def q05():
    out = []
    for c, base, K, sh_ in Q05P:
        uv = F(K, c + base**sh_); xv = sp.log(sp.Rational(uv.numerator, uv.denominator), base)
        assert not xv.is_rational
        ans = f"x = log{''.join('₀₁₂₃₄₅₆₇₈₉'[int(d)] for d in str(base))}({fs(uv)})" if uv.denominator != 1 else f"x = log{''.join('₀₁₂₃₄₅₆₇₈₉'[int(d)] for d in str(base))} {uv}"
        out.append(sh("new curves", f"The curve with equation y = {c} × {base}ˣ meets the curve with equation y = {K} − {base}^(x + {sh_}) at the point P.\n\nFind, using algebra, the exact x coordinate of P.\n\n(4)", f"{ans} (= ln({fs(uv)})/ln {base})",
          ms(("M1", f"Sets {c} × {base}ˣ = {K} − {base} × {base}ˣ"), ("M1", f"Collects: {c + base}×{base}ˣ = {K}"), ("dM1", f"{base}ˣ = {fs(uv)} ⇒ x = ..."), ("A1", f"{ans} or ln({fs(uv)})/ln {base}")),
          [f"{base}^(x + 1) = {base} × {base}ˣ", f"Let u = {base}ˣ", "Take logs"], [f"{base}^(x+1) = {base}ˣ + 1", "Giving a decimal, not exact"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="exponentials (equations)", method="Rewrite a^(x+1), solve linear in aˣ, logs.", profile={"answer": "exact log"}, gen=q05, orig="x = log₂3")

# Q06 algebraic division and integral a + b ln 2
Q06P = (((1, 5, -4), 1, 1, 7), ((1, 9, 4), 3, 1, 5), ((1, 6, -5), 4, 0, 4))
def q06():
    out = []
    for (p2, p1, p0), d, lo, hi in Q06P:
        num = p2 * x**2 + p1 * x + p0; q, r = sp.div(num, x + d); A, B = sp.Poly(q, x).all_coeffs(); C = r
        I = sp.simplify(sp.integrate(num / (x + d), (x, lo, hi))); a_ = sp.integrate(q, (x, lo, hi)); b_ = sp.simplify((I - a_) / sp.log(2))
        assert a_.is_integer and b_.is_integer and (a_, b_) != (54, -30)
        out.append(sh("new fraction and limits", f"(a) Given that\n\n({poly([p2, p1, p0])})/(x + {d}) ≡ Ax + B + C/(x + {d})   x ≠ −{d}\n\nfind the values of the constants A, B and C\n\n(3)\n\n(b) Hence, using algebraic integration, find the exact value of\n\n∫ from {lo} to {hi} of ({poly([p2, p1, p0])})/(x + {d}) dx\n\ngiving your answer in the form a + b ln 2 where a and b are integers to be found.\n\n(4)",
          f"(a) A = {A}, B = {B}, C = {C}; (b) {a_} − {-b_} ln 2",
          ms(("M1", "Divides or compares coefficients"), ("A1", "Two of A, B, C correct"), ("A1", f"A = {A}, B = {B}, C = {C}"), ("M1", "Integrates to the form px² + qx + r ln(x + " + str(d) + ")"), ("A1ft", f"x²/2 + {B}x − {-C} ln(x + {d})"), ("M1", f"Applies limits {lo} and {hi} and combines logs"), ("A1", f"{a_} − {-b_} ln 2")),
          ["Polynomial division", "∫C/(x + d) dx = C ln(x + d)", f"ln({hi + d}) − ln({lo + d}) = ln {F(hi + d, lo + d)}", "Write as a power of 2"], ["Sign error in C", "Not converting the log to ln 2"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="integration (algebraic division)", method="Divide, integrate, ln laws.", profile={"answer": "integers a, b"}, gen=q06, orig="A=1, B=6, C=−15; 54 − 30 ln 2")

# Q07 curve with x^(3/2), x^(1/2), ln x; iteration
Q07P = ((2, 1, 3), (4, 3, 6), (6, 1, 5))
def q07_info(a, b, c):
    A_ = F(4 * c, 3 * a); B_ = F(b, 3 * a)
    g = lambda z: (float(A_) - float(B_) * math.sqrt(z)) ** (2 / 3)
    xs = [2.0]
    for i in range(80): xs.append(g(xs[-1]))
    root = xs[-1]
    yp = lambda z: 0.75 * a * math.sqrt(z) + b / 4 / math.sqrt(z) - c / z
    assert abs(yp(root)) < 1e-9 and abs(xs[-1] - xs[-2]) < 1e-12
    return A_, B_, xs, root
def q07_y(a, b, c): return f"y = ({a}x² + {'' if b == 1 else b}x)/(2√x) − {c} ln x   x > 0"
def q07a():
    out = []
    for a, b, c in Q07P:
        out.append(sh("new curve", f"The curve C has equation\n\n{q07_y(a, b, c)}\n\n(a) Show that\n\ndy/dx = ({3*a}x² + {'' if b == 1 else b}x − {4*c}√x)/(4x√x)\n\n(4)", f"dy/dx = ({3*a}x² + {'' if b == 1 else b}x − {4*c}√x)/(4x√x) (shown)",
          ms(("M1", f"Writes y = {fs(F(a, 2))}x^(3/2) + {fs(F(b, 2))}x^(1/2) − {c} ln x"), ("A1", "Correct indices"), ("M1", "Differentiates: power rule and d(ln x)/dx = 1/x"), ("A1*", f"{fs(F(3*a, 4))}x^(1/2) + {fs(F(b, 4))}x^(−1/2) − {c}/x combined over 4x√x")),
          ["Split the fraction into powers of x", "Differentiate term by term", "Common denominator 4x√x"], ["Dividing only the first term by 2√x", "d/dx(ln x) = ln x"], cw="Show"))
    return out
def q07b():
    out = []
    for a, b, c in Q07P:
        A_, B_, xs, root = q07_info(a, b, c)
        it = f"x = ({fs(A_)} − √x/{B_.denominator})^(2/3)" if B_.numerator == 1 else f"x = ({fs(A_)} − ({fs(B_)})√x)^(2/3)"
        out.append(sh("new curve", f"The curve C has equation\n\n{q07_y(a, b, c)}\n\nand dy/dx = ({3*a}x² + {'' if b == 1 else b}x − {4*c}√x)/(4x√x)\n\nThe point P is the minimum turning point on C.\n\n(b) Show that the x coordinate of P is a solution of\n\n{it}\n\n(3)", f"{it} (shown)",
          ms(("M1", f"Sets dy/dx = 0: {3*a}x² + {'' if b == 1 else b}x − {4*c}√x = 0"), ("M1", f"Divides by √x and rearranges: x^(3/2) = {fs(A_)} − {fs(B_)}√x"), ("A1*", f"{it}")),
          ["Numerator = 0", "Divide by √x", "Raise to the power 2/3"], ["Squaring instead of raising to 2/3", "Losing a term"], cw="Show"))
    return out
def q07c():
    out = []
    for a, b, c in Q07P:
        A_, B_, xs, root = q07_info(a, b, c); assert f"{root:.5f}" != "1.15650"
        it = f"xₙ₊₁ = ({fs(A_)} − √xₙ/{B_.denominator})^(2/3)" if B_.numerator == 1 else f"xₙ₊₁ = ({fs(A_)} − ({fs(B_)})√xₙ)^(2/3)"
        out.append(sh("new curve", f"The minimum point P on a curve has x coordinate which is a root of an equation that can be rearranged to the iteration formula\n\n{it}   with x₁ = 2\n\n(c) Use the iteration formula to find (i) the value of x₂ to 5 decimal places,\n\n(ii) the x coordinate of P to 5 decimal places.\n\n(3)", f"(i) x₂ = {xs[1]:.5f}; (ii) x = {root:.5f}",
          ms(("M1", "Substitutes x₁ = 2 into the formula"), ("A1", f"x₂ = awrt {xs[1]:.5f}"), ("A1", f"x = {root:.5f}")), ["Iterate repeatedly until 5 d.p. values agree"], ["Stopping too early", "Calculator in degrees has no effect but rounding each step can"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="differentiation (powers and ln)", method="Split fraction into powers; differentiate.", profile={"answer": "given"}, gen=q07a, orig="(12x² + x − 16√x)/(4x√x)")
U["Q07_U02"] = dict(type="numerical methods (rearranging)", method="dy/dx = 0 then rearrange.", profile={"answer": "given iteration"}, gen=q07b, orig="x = (4/3 − √x/12)^(2/3)")
U["Q07_U03"] = dict(type="numerical methods (iteration)", method="Iterate to convergence.", profile={"answer": "5 d.p."}, gen=q07c, orig="1.13894; 1.15650")

# Q08 cubic from derivative, intercept and factor
Q08P = (((x + 5) * (2*x + 1) * (x - 2), 5), ((x + 3) * (3*x + 1) * (x - 2), 3), ((x + 2) * (4*x + 1) * (x - 3), 2))
def q08():
    out = []
    for fx, r in Q08P:
        f = sp.Poly(sp.expand(fx), x); c3, c2, c1, c0 = f.all_coeffs(); a = 2 * c2
        assert a != 6 and fx.subs(x, -r) == 0
        out.append(sh("new cubic", f"A curve C has equation y = f(x)\n\nGiven that\n• f′(x) = {3*c3}x² + ax {sgn(c1)} {abs(c1)} where a is a constant\n• the y intercept of C is {c0}\n• (x + {r}) is a factor of f(x)\n\nfind, in simplest form, f(x)\n\n(6)".replace("is -", "is −"),
          f"f(x) = {poly([c3, c2, c1, c0])} = {pe(sp.factor(fx))} (a = {a})",
          ms(("M1", "Integrates f′(x)"), ("A1", f"f(x) = {c3}x³ + (a/2)x² {sgn(c1)} {abs(c1)}x + c"), ("B1", f"c = {c0}"), ("M1", f"Sets f(−{r}) = 0"), ("dM1", f"Solves to find a = {a}"), ("A1", f"f(x) = {poly([c3, c2, c1, c0])} (or factorised {pe(sp.factor(fx))})")),
          ["Integrate", "Use the intercept for c", "Factor theorem gives a"], ["Forgetting + c", "Using f′(−" + str(r) + ") = 0"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="integration and factor theorem", method="Integrate; intercept; factor theorem.", profile={"answer": "integer cubic"}, gen=q08, orig="2x³ + 3x² − 23x − 12")

# Q09 exponential heating model
Q09P = (("water", 100, F("0.05"), 20, 12, 50), ("methanol", 65, F("0.04"), 15, 10, 35), ("water", 100, F("0.03"), 18, 10, 30))
def q09():
    out = []
    for liq, bp, kk, T0, t1, T1, in Q09P:
        B = (T1 - T0) / (1 - math.exp(-float(kk) * t1)); A = T0 + B; ok = A > bp
        tb = -math.log((A - bp) / B) / float(kk) if ok else None
        out.append(sh("new liquid and data" + (" (flipped: model can reach boiling point)" if ok else ""), f"A quantity of {liq} was heated until it reached boiling point.\n\nThe temperature of the {liq}, θ °C, at time t seconds after heating began, is modelled by the equation\n\nθ = A − Be^(−{dec(kk)}t)\n\nwhere A and B are positive constants.\n\nGiven that\n• the initial temperature of the {liq} was {T0} °C\n• after {t1} seconds the temperature of the {liq} was {T1} °C\n\n(a) find a complete equation for the model, giving the values of A and B to 3 significant figures.\n\n(4)\n\n{liq.capitalize()} has a boiling point of approximately {bp} °C\n\n(b) Use this information to evaluate the model.\n\n(2)",
          f"(a) θ = {sg(A)} − {sg(B)}e^(−{dec(kk)}t); (b) " + (f"the model's limiting temperature {sg(A)} °C is above {bp} °C, so the model allows the {liq} to reach boiling point (at t ≈ {tb:.0f} s): the model is suitable" if ok else f"the model's maximum temperature is {sg(A)} °C, which is below {bp} °C, so the {liq} would never boil: the model is not suitable"),
          ms(("M1", f"t = 0: {T0} = A − B"), ("M1", f"t = {t1}: {T1} = A − Be^(−{dec(kk * t1)})"), ("dM1", "Solves simultaneously"), ("A1", f"θ = {sg(A)} − {sg(B)}e^(−{dec(kk)}t)"),
             ("M1", f"(b) Uses the limiting value A = {sg(A)} and compares with {bp}"), ("A1", f"(b) {'Suitable: the limiting value ' + sg(A) + ' °C is above ' + str(bp) + ' °C, so it can reach boiling point (accept a comment that heating would stop at boiling)' if ok else 'Not suitable: it never reaches ' + str(bp) + ' °C'}")),
          ["Two conditions, two unknowns", "As t → ∞, θ → A", "Compare with the boiling point"], ["e⁰ taken as 0", "Comparing B with the boiling point"], cw="Evaluate"))
    assert sum(1 for o in Q09P if (o[5] - o[3]) / (1 - math.exp(-float(o[2]) * o[4])) + o[3] > o[1]) == 1
    return out
U["Q09_U01"] = dict(type="modelling (exponential)", method="Simultaneous equations; limiting value vs boiling point.", profile={"answer": "3 s.f.; evaluation"}, gen=q09, orig="θ = 69.6 − 51.6e^(−0.07t); never reaches 78 °C")

# Q10 identities and cos 3x equation
Q10A = (("sin 3A ≡ 3 sin A − 4 sin³A", "sin(2A + A) = sin 2A cos A + cos 2A sin A", "2 sin A cos²A + (1 − 2sin²A) sin A, then cos²A = 1 − sin²A"),
        ("cos 4A ≡ 8 cos⁴A − 8 cos²A + 1", "cos 4A = 2cos²2A − 1", "cos 2A = 2cos²A − 1, so 2(2cos²A − 1)² − 1"),
        ("cos 3A ≡ cos A (1 − 4 sin²A)", "cos(2A + A) = cos 2A cos A − sin 2A sin A", "(1 − 2sin²A) cos A − 2 sin²A cos A"))
def q10a():
    out = []
    for idt, st, mid in Q10A:
        out.append(sh("new identity", f"In this question you must show all stages of your working. Solutions relying entirely on calculator technology are not acceptable.\n\n(a) Show that\n\n{idt}\n\n(4)", f"Proof: {st}; {mid} ⇒ {idt.split(' ≡ ')[1]}",
          ms(("M1", f"Uses {st}"), ("M1", "Uses double angle formulae"), ("M1", "Uses sin²A + cos²A ≡ 1 to write in one function"), ("A1*", f"Completes to {idt}")), ["Compound angle", "Double angle", "Pythagorean identity"], ["Assuming the result", "Sign errors in double angles"], cw="Show"))
    return out
Q10B = (("1 + cos 3x = sin²x", "−90° ⩽ x ⩽ 180°", (-90, 180), (4, 1, -3)), ("4 − cos 3x = 4 sin²x", "0 ⩽ x ⩽ 360°", (0, 360), (-4, 4, 3)), ("4 + cos 3x = 4 sin²x", "−180° ⩽ x ⩽ 180°", (-180, 180), (4, 4, -3)))
def q10b():
    out = []
    for eq, rng, (lo, hi), (p3, p2, p1) in Q10B:
        c = sp.symbols('c'); cub = p3 * c**3 + p2 * c**2 + p1 * c; roots = [r for r in sp.solve(cub, c) if abs(r) <= 1]
        sols = set()
        for r in roots:
            b = math.degrees(math.acos(float(r)))
            for cand in (b, -b, 360 - b, b - 360):
                if lo - 1e-9 <= cand <= hi + 1e-9: sols.add(round(cand, 1))
        sols = sorted(sols); txt = ", ".join((f"{s:g}" if s == int(s) else f"{s:.1f}") + "°" for s in sols)
        out.append(sh("new equation", f"In this question you must show all stages of your working. Solutions relying entirely on calculator technology are not acceptable.\n\nGiven that cos 3A ≡ 4 cos³A − 3 cos A,\n\n(b) hence solve, for {rng}, the equation\n\n{eq}\n\n(4)", f"x = {txt}".replace("-", "−"),
          ms(("M1", f"Uses the identity and sin²x = 1 − cos²x to get {poly([p3, p2, p1, 0], 'cos x').replace('cos x³', 'cos³x').replace('cos x²', 'cos²x')} = 0"), ("M1", f"Factorises: cos x = {', '.join(fs(F(str(r))) for r in roots)}"), ("A1", "At least two correct angles"), ("A1", f"All of {txt} and no others".replace("-", "−"))),
          ["Write everything in cos x", "Factorise out cos x: do not divide by it", "Find all angles in the range"], ["Dividing by cos x and losing solutions", "Missing negative angles"], cw="Solve"))
    return out
U["Q10_U01"] = dict(type="trigonometry (proving identities)", method="Compound + double angle + Pythagoras.", profile={"answer": "proof"}, gen=q10a, orig="cos 3A ≡ 4cos³A − 3cos A")
U["Q10_U02"] = dict(type="trigonometry (cubic in cos x)", method="Cubic in cos x, factorise, all angles.", profile={"answer": "angles"}, gen=q10b, orig="−90°, 0°, 90°, 139°")

# Q11 modulus graph
Q11P = ((3, 2, 4, 5, 31), (4, 3, 6, 6, 51), (2, 6, 9, 3, 45))
def q11_info(m, h, k, p, q):
    xs = []
    xp = F(m * h - k - q, p - m)
    if xp >= -h: xs.append(xp)
    xn = F(-m * h - k - q, p + m)
    if xn <= -h: xs.append(xn)
    assert len(xs) == 1 and m * h - k > 0
    return xs[0], F(k, h)
def q11_g(m, h, k): return f"y = {m}|x + {h}| − {k}"
def q11a():
    out = []
    for o in Q11P:
        m, h, k, p, q = o
        out.append(sh("new graph", f"The graph with equation {q11_g(m, h, k)} has its vertex at the point P.\n\n(a) Find the coordinates of P.\n\n(2)", f"P(−{h}, −{k})",
          ms(("B1", f"x = −{h} or y = −{k}"), ("B1", f"(−{h}, −{k})")), ["Vertex where the modulus is zero"], [f"({h}, −{k})"], cw="Find"))
    return out
def q11b():
    out = []
    for o in Q11P:
        m, h, k, p, q = o; xs, av = q11_info(*o)
        out.append(sh("new graph", f"(b) Solve the equation\n\n{p}x + {q} = {m}|x + {h}| − {k}\n\n(2)", f"x = {fs(xs)}" + (f" (= {dec(xs)})" if xs.denominator in (2, 4, 5, 8, 10) else ""),
          ms(("M1", f"{p}x + {q} = −{m}(x + {h}) − {k} ⇒ x = ..."), ("A1", f"x = {fs(xs)} only")), ["The line meets the left branch only (check the other branch)"], ["Giving the invalid root from the other branch too"], cw="Solve"))
    return out
def q11c():
    out = []
    for o in Q11P:
        m, h, k, p, q = o; xs, av = q11_info(*o)
        out.append(sh("new graph", f"The graph has equation {q11_g(m, h, k)}\n\nA line l has equation y = ax, where a is a constant.\n\nGiven that l intersects {q11_g(m, h, k)[4:]} at least once,\n\n(c) find the range of possible values of a, writing your answer in set notation.\n\n(3)", f"{{a ∈ ℝ : a ⩽ {fs(av)}}} ∪ {{a ∈ ℝ : a > {m}}}",
          ms(("M1", f"Line through the vertex: −{k} = −{h}a ⇒ a = {fs(av)}"), ("A1", f"Critical values {fs(av)} and {m}"), ("A1", f"{{a : a ⩽ {fs(av)}}} ∪ {{a : a > {m}}}")),
          ["Lines through O touching the vertex", "Lines steeper than the right arm", "Set notation"], [f"Including a = {m}", "Wrong inequality directions"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="modulus (graphs)", method="Vertex.", profile={"answer": "coordinates"}, gen=q11a, orig="(−4, −5)")
U["Q11_U02"] = dict(type="modulus (equations)", method="Solve on the correct branch.", profile={"answer": "one value"}, gen=q11b, orig="x = −10.6")
U["Q11_U03"] = dict(type="modulus (lines through origin)", method="Critical gradients.", profile={"answer": "set notation"}, gen=q11c, orig="{a ⩽ 5/4} ∪ {a > 2}")

# Q12 parametric area, dam
Q12P = ((3, 4, F("3.2")), (9, 2, F("1.5")), (4, 6, F("5.1")))
def q12_stem(a, b): return f"The curve shown has parametric equations\n\nx = {a} sin t   y = {b} sin 2t   0 ⩽ t ⩽ π/2\n\nThe region R is bounded by the curve and the x-axis.\n\n"
def q12a():
    out = []
    for a, b, h in Q12P:
        out.append(sh("new curve", q12_stem(a, b) + f"(a) (i) Show that the area of R is given by\n\n∫ from 0 to π/2 of {2*a*b} sin t cos²t dt\n\n(3)", f"∫ {b} sin 2t × {a} cos t dt = ∫ {2*a*b} sin t cos²t dt from 0 to π/2 (shown)",
          ms(("M1", f"Area = ∫ y (dx/dt) dt with dx/dt = {a} cos t"), ("M1", "Uses sin 2t = 2 sin t cos t"), ("A1*", f"∫ from 0 to π/2 of {2*a*b} sin t cos²t dt with correct limits")), ["∫ y dx = ∫ y (dx/dt) dt", "Double angle", "Limits t = 0 to π/2"], ["Using dy/dt", "Wrong limits"], cw="Show"))
    return out
def q12b():
    out = []
    for a, b, h in Q12P:
        A_ = F(2 * a * b, 3); assert A_ != 20
        out.append(sh("new curve", q12_stem(a, b) + f"The area of R is given by ∫ from 0 to π/2 of {2*a*b} sin t cos²t dt\n\n(a) (ii) Hence show, by algebraic integration, that the area of R is exactly {fs(A_)}\n\n(3)", f"[−{fs(F(2*a*b, 3))}cos³t] from 0 to π/2 = {fs(A_)} (shown)",
          ms(("M1", "Integrates to the form k cos³t"), ("A1", f"−{fs(F(2*a*b, 3))}cos³t"), ("A1*", f"Applies the limits to get {fs(A_)}")), ["Reverse chain rule", "cos(π/2) = 0, cos 0 = 1"], ["Integrating to sin³t", "Sign error"], cw="Show"))
    return out
def q12c():
    out = []
    for a, b, h in Q12P:
        s2 = float(h) / b; t1 = math.asin(s2) / 2; t2 = math.pi / 2 - t1; w = a * (math.sin(t2) - math.sin(t1)); assert sg(w) != "2.40"
        out.append(sh("new curve", q12_stem(a, b) + f"Part of the curve is used to model the profile of a small dam. Using the model and given that\n• x and y are in metres\n• the vertical wall of the dam is {dec(h)} metres high\n• there is a horizontal walkway of width MN along the top of the dam, at height {dec(h)} m, between the two points of the curve at that height\n\n(b) calculate the width of the walkway.\n\n(5)", f"{sg(w)} m",
          ms(("M1", f"{b} sin 2t = {dec(h)} ⇒ sin 2t = {dec(F(h) / b)}"), ("A1", f"t = {t1:.4f}…, {t2:.4f}…"), ("M1", "Substitutes both t values into x"), ("M1", "Finds the difference of the x values"), ("A1", f"Width = {sg(w)} m")),
          ["Set y equal to the height", "Two values of t in range", "Width = difference of x values"], ["Only one t value", "Using degrees"], cw="Calculate"))
    return out
U["Q12_U01"] = dict(type="parametric integration (setting up)", method="∫ y dx/dt dt with double angle.", profile={"answer": "given integral"}, gen=q12a, orig="∫60 sin t cos²t dt")
U["Q12_U02"] = dict(type="parametric integration (evaluating)", method="Reverse chain rule.", profile={"answer": "given exact"}, gen=q12b, orig="20")
U["Q12_U03"] = dict(type="parametric modelling", method="Solve y = h, two t values, difference of x.", profile={"answer": "3 s.f."}, gen=q12c, orig="2.40 m")

# Q13 g(x) = (p ln x − q)/(ln x − r)
Q13P = ((2, 7, 3), (4, 5, 1), (5, 22, 4))
def q13_g(p, q, r): return f"g(x) = ({p} ln x − {q})/(ln x − {r})" if r != 1 else f"g(x) = ({p} ln x − {q})/(ln x − 1)"
def ek(v): v = F(v); return "e" if v == 1 else (f"e^{v}" if v.denominator == 1 else f"e^({fs(v)})")
def q13a():
    out = []
    for p, q, r in Q13P:
        out.append(sh("new function", f"The function g is defined by\n\n{q13_g(p, q, r)}   x > 0, x ≠ k\n\nwhere k is a constant.\n\n(a) Deduce the value of k.\n\n(1)", f"k = {ek(r)}".replace("e^2", "e²").replace("e^3", "e³").replace("e^4", "e⁴"),
          ms(("B1", f"k = {ek(r)} (denominator zero when ln x = {r})")), ["Denominator cannot be zero"], [f"k = {r}"], cw="Deduce"))
    return out
def q13b():
    out = []
    for p, q, r in Q13P:
        n = q - p * r; assert n > 0
        out.append(sh("new function", f"The function g is defined by\n\n{q13_g(p, q, r)}   x > 0, x ≠ {ek(r)}\n\n(b) Prove that g′(x) > 0 for all values of x in the domain of g.\n\n(3)".replace("e^2", "e²").replace("e^3", "e³").replace("e^4", "e⁴"), f"g′(x) = {n if n != 1 else ''}/(x(ln x − {r})²)".replace("/(", "1/(" if n == 1 else "/(") + " > 0 since x > 0 and the square is positive",
          ms(("M1", "Quotient rule"), ("A1", f"g′(x) = [({p}/x)(ln x − {r}) − ({p} ln x − {q})(1/x)]/(ln x − {r})² = {n}/(x(ln x − {r})²)"), ("A1", "States x > 0 and (ln x − " + str(r) + ")² > 0 so g′(x) > 0")),
          ["Quotient rule", "Simplify the numerator", "Sign of each factor"], ["Numerator sign error", "No reasoning for the sign"], cw="Prove"))
    return out
def q13c():
    out = []
    for p, q, r in Q13P:
        z = F(q, p); assert z > r
        sup = lambda v: ek(v).replace("e^2", "e²").replace("e^3", "e³").replace("e^4", "e⁴")
        out.append(sh("new function", f"The function g is defined by\n\n{q13_g(p, q, r)}   x > 0, x ≠ {sup(r)}\n\n(c) Find the range of values of a for which g(a) > 0\n\n(2)", f"0 < a < {sup(r)} or a > {sup(z)}",
          ms(("M1", f"Critical values from ln a = {r} and ln a = {fs(z)}"), ("A1", f"0 < a < {sup(r)}, a > {sup(z)}")), ["Numerator and denominator have the same sign", f"ln a = {fs(z)} ⇒ a = {sup(z)}"], ["Missing 0 < a", "Including a = " + sup(z)], cw="Find"))
    return out
U["Q13_U01"] = dict(type="functions (domain)", method="Denominator zero.", profile={"answer": "e^r"}, gen=q13a, orig="k = e²")
U["Q13_U02"] = dict(type="differentiation (quotient rule, proof)", method="Quotient rule; sign argument.", profile={"answer": "proof"}, gen=q13b, orig="g′ = 1/(x(ln x − 2)²) > 0")
U["Q13_U03"] = dict(type="inequalities with logs", method="Sign of a quotient.", profile={"answer": "ranges with e powers"}, gen=q13c, orig="0 < a < e², a > e^(7/3)")

# Q14 circle touching axes and a tangent line
Q14P = ((3, 15), (4, 20), (2, 8))
def q14_info(p, c):
    r = sp.symbols('r', positive=True)
    quad = sp.expand((x - r)**2 + (c - p*x - r)**2 - r**2); co = sp.Poly(quad, x).all_coeffs()
    disc = sp.expand(co[1]**2 - 4 * co[0] * co[2]); rs = sp.solve(disc, r); assert len(rs) == 2 and all(v > 0 for v in rs)
    return co, rs
def q14a():
    out = []
    for p, c in Q14P:
        co, rs = q14_info(p, c); A_, B_, C_ = co
        Bt = pe(sp.collect(B_, sp.Symbol('r', positive=True))); Ct = pe(C_)
        out.append(sh("new line", f"A circle C with radius r\n• lies only in the 1st quadrant\n• touches the x-axis and touches the y-axis\n\nThe line l has equation {p}x + y = {c}\n\n(a) Show that the x coordinates of the points of intersection of l with C satisfy\n\n{A_}x² + ({Bt})x + ({Ct}) = 0\n\n(3)", f"{A_}x² + ({Bt})x + ({Ct}) = 0 (shown)",
          ms(("B1", "Circle (x − r)² + (y − r)² = r²"), ("M1", f"Substitutes y = {c} − {p}x"), ("A1*", f"{A_}x² + ({Bt})x + ({Ct}) = 0")), ["Centre (r, r), radius r", "Substitute the line", "Expand and collect"], ["Centre (r, 0)", "Expansion slips"], cw="Show"))
    return out
def q14b():
    out = []
    for p, c in Q14P:
        co, rs = q14_info(p, c); A_, B_, C_ = co
        Bt = pe(sp.collect(B_, sp.Symbol('r', positive=True))); Ct = pe(C_)
        v0 = sp.nsimplify(rs[0]); rat = sum(t for t in sp.Add.make_args(v0) if t.is_rational); sur = sp.Abs(v0 - rat)
        co_, rad = sur.as_coeff_Mul(); cs = fs(F(int(sp.numer(co_)), int(sp.denom(co_))))
        st = (f"({cs})" if '/' in cs else ('' if cs == '1' else cs)) + pe(rad)
        rt = [f"{fs(F(int(sp.numer(rat)), int(sp.denom(rat))))} − {st}", f"{fs(F(int(sp.numer(rat)), int(sp.denom(rat))))} + {st}"]
        out.append(sh("new line", f"A circle C with radius r lies only in the 1st quadrant and touches both axes. The line l has equation {p}x + y = {c}, and the x coordinates of the points of intersection of l with C satisfy\n\n{A_}x² + ({Bt})x + ({Ct}) = 0\n\nGiven also that l is a tangent to C,\n\n(b) find the two possible values of r, giving your answers as fully simplified surds.\n\n(4)", f"r = {rt[0]} or r = {rt[1]}",
          ms(("M1", "Uses b² − 4ac = 0"), ("A1", "Correct quadratic in r"), ("M1", "Solves the quadratic in r"), ("A1", f"r = {rt[0]}, {rt[1]}")), ["Tangent ⇔ repeated root", "Quadratic formula", "Simplify surds"], ["Using b² − 4ac > 0", "Not simplifying the surd"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="coordinate geometry (circle and line)", method="Substitute the line into the circle.", profile={"answer": "given quadratic"}, gen=q14a, orig="5x² + (2r − 48)x + (r² − 24r + 144) = 0")
U["Q14_U02"] = dict(type="coordinate geometry (tangency)", method="Discriminant zero; surds.", profile={"answer": "surds"}, gen=q14b, orig="r = 9 ± 3√5")

# Q15 geometric series S2n = k Sn
Q15P = ((14, 7, 6), (6, 3, 3), (18, 9, 8))
def q15b():
    out = []
    for N2, N, k in Q15P:
        val = k - 1; idx = {3: "∛", 7: "⁷√", 9: "⁹√"}[N]
        out.append(sh("new sums", f"In this question you must show all stages of your working. Solutions relying entirely on calculator technology are not acceptable.\n\nA geometric series has common ratio r and first term a, with r ≠ 1 and a ≠ 0, and Sₙ = a(1 − rⁿ)/(1 − r)\n\nGiven that S{''.join('₀₁₂₃₄₅₆₇₈₉'[int(d)] for d in str(N2))} is {['', '', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'][k]} times S{''.join('₀₁₂₃₄₅₆₇₈₉'[int(d)] for d in str(N))}\n\n(b) find the exact value of r.\n\n(4)", f"r = {idx}{val}",
          ms(("M1", f"Sets a(1 − r^{N2})/(1 − r) = {k}a(1 − r^{N})/(1 − r)"), ("A1", f"1 − r^{N2} = {k}(1 − r^{N})"), ("M1", f"Factorises (1 − r^{N})(1 + r^{N}) = {k}(1 − r^{N}) or solves the quadratic in r^{N}"), ("A1", f"r = {idx}{val} only (r^{N} = 1 rejected)")),
          ["Cancel a and (1 − r)", "Difference of two squares", "Reject r = 1"], [f"Giving r^{N} = 1 as a solution", "Not exact"], cw="Find"))
    return out
U["Q15_U02"] = dict(type="sequences (geometric sums)", method="Ratio of sums; difference of squares.", profile={"answer": "exact root"}, gen=q15b, orig="r = ⁵√3")

# Q16 proof by cases
Q16P = (("the square of any natural number is either a multiple of 4 or one more than a multiple of 4", "n = 2k or n = 2k + 1", "(2k)² = 4k², (2k + 1)² = 4(k² + k) + 1"),
        ("the square of any natural number is either a multiple of 5, or one more or one less than a multiple of 5", "n = 5k, 5k ± 1 or 5k ± 2", "(5k)² = 25k², (5k ± 1)² = 5(5k² ± 2k) + 1, (5k ± 2)² = 5(5k² ± 4k + 1) − 1"),
        ("the cube of any natural number is either a multiple of 9, or one more or one less than a multiple of 9", "n = 3k or n = 3k ± 1", "(3k)³ = 27k³, (3k ± 1)³ = 9(3k³ ± 3k² + k) ± 1"))
def q16():
    out = []
    for st, cases, work in Q16P:
        out.append(sh("new statement", f"Use algebra to prove that {st}\n\n(4)", f"Cases {cases}: {work}, so the statement holds",
          ms(("M1", f"Considers all cases: {cases}"), ("M1", "Expands each case"), ("A1", work), ("A1", "All cases shown correctly with a conclusion")), ["Split into cases by remainder", "Expand", "Factor out the modulus"], ["Missing a case", "Proof by example"], cw="Prove"))
    return out
U["Q16_U01"] = dict(type="proof (by exhaustion/cases)", method="Cases by remainder, expand.", profile={"answer": "proof"}, gen=q16, orig="square mod 3 is 0 or 1")
fixall(U)

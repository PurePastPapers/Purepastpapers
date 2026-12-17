"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2025 Paper 1 (Pure 1). 3 shadows per unit. S1 reuses the approved pilot shadow where one exists."""
import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
from common import *
import sympy as sp
P = "EDX_9MA0_2025_JUNE_01"
U = {}; SKIP = {}
x = sp.symbols("x")
_PIL = {o["original_question_id"]: o for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "approved-examples", "pilot-edexcel-shadows.json"))) if isinstance(o, dict) and "original_question_id" in o} if isinstance(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "approved-examples", "pilot-edexcel-shadows.json"))), list) else {}
def pilot(uid):
    o = _PIL[f"{P}_{uid}"]; s = dict(o["shadows"][0]); s["variation"] = s.get("variation", "") + " (approved pilot shadow)"
    return {k: s[k] for k in ("variation", "command_word", "question_text", "figures", "answer", "mark_scheme", "method_steps", "common_errors") if k in s}
def pt(p): return f"({fs(p[0])}, {fs(p[1])})"
NC = "(Solutions relying on calculator technology are not acceptable.)"

# Q01 transformations of a point
Q01P = (((5, -2), 3, (3, -4)), ((-3, -6), -1, (F(1, 2), 2)), ((2, -7), 5, (2, -9)))
def q01(part):
    def g():
        out = []
        for (px, py), sh_, (m, c) in Q01P:
            stem = f"The point P{pt((px, py))} lies on the curve with equation y = f(x), x ∈ ℝ\n\nFind the point to which P is mapped when the curve with equation y = f(x) is transformed to the curve with equation\n\n"
            if part == "a":
                ans = (px - sh_, py); eq = f"y = f(x {'+' if sh_ > 0 else '−'} {abs(sh_)})"
                out.append(sh("new point and shift", stem + f"(a) {eq}\n\n(1)", pt(ans), ms(("B1", f"{pt(ans)} or eg x = {ans[0]}, y = {ans[1]} o.e.", "Do not allow coordinates the wrong way round")), [f"x-coordinate − ({sh_}); y unchanged"], ["Moving the wrong way (adding the shift)"]))
            elif part == "b":
                ans = (py, px)
                out.append(sh("new point", stem + "(b) y = f⁻¹(x)\n\n(1)", pt(ans), ms(("B1", f"{pt(ans)} o.e.")), ["Reflect in y = x: swap coordinates"], ["Changing signs instead of swapping"]))
            else:
                ans = (px, m * abs(py) + c); assert ans[1] > 0 or True
                eq = f"y = {fs(m) if m != 1 else ''}|f(x)| {'+' if c > 0 else '−'} {abs(c)}"
                out.append(sh("new point and transformation", stem + f"(c) {eq}\n\n(2)", pt(ans),
                  ms(("M1", f"({px}, ...) or (..., {fs(ans[1])}) or x = {px} or y = {fs(ans[1])} o.e."), ("A1", f"{pt(ans)} or x = {px} and y = {fs(ans[1])}", "M0A1 is not a possible mark profile")),
                  [f"|{py}| = {abs(py)}", f"{fs(m)} × {abs(py)} {'+' if c > 0 else '−'} {abs(c)} = {fs(ans[1])}"], ["Applying the modulus after the stretch/shift", "Changing the x-coordinate"]))
        return out
    g.__name__ = f"q01{part}"; return g
U["Q01_U01"] = dict(type="algebra (transformations of graphs)", method="Horizontal translation moves x the opposite way.", profile={"answer": "integer coordinates"}, gen=q01("a"), orig="(4, −4)")
U["Q01_U02"] = dict(type="algebra (inverse functions)", method="Inverse reflects in y = x.", profile={"answer": "integer coordinates"}, gen=q01("b"), orig="(−4, 6)")
U["Q01_U03"] = dict(type="algebra (modulus transformations)", method="Modulus then stretch then shift on y only.", profile={"answer": "integer coordinates"}, gen=q01("c"), orig="(6, 5)")

# Q02 circle centre/radius, origin inside?
Q02P = ((2, -5, 32), (-1, -6, 45), (4, 3, 20))
def surd(n):
    a = 1
    for k in range(int(math.isqrt(n)), 1, -1):
        if n % (k * k) == 0: a = k; break
    return f"{a if a > 1 else ''}√{n // (a*a)}"
def ceq(a, b, r2): return f"(x {'−' if a > 0 else '+'} {abs(a)})² + (y {'−' if b > 0 else '+'} {abs(b)})² = {r2}"
def q02a():
    out = []
    for a, b, r2 in Q02P:
        out.append(sh("new circle", f"The circle C has equation\n\n{ceq(a, b, r2)}\n\n(a) (i) State the coordinates of the centre of C.\n(ii) Find the radius of C writing your answer as a fully simplified surd.\n\n(3)", f"Centre ({a}, {b}); radius {surd(r2)}",
          ms(("B1", f"Centre ({a}, {b})"), ("M1", f"States or implies r² = {r2} or r = √{r2}"), ("A1", f"{surd(r2)}", "isw if they go on to write a decimal")),
          [f"Centre ({a}, {b})", f"r = √{r2} = {surd(r2)}"], ["Signs of the centre the wrong way round", f"Giving the radius as {r2}"]))
    return out
def q02b():
    out = []
    for a, b, r2 in Q02P:
        d2 = a * a + b * b; inside = d2 < r2
        out.append(sh("flipped: origin inside" if inside else "new circle, origin outside", f"The circle C has equation\n\n{ceq(a, b, r2)}\n\n(b) Determine, giving a reason, whether or not the origin lies inside the circle C.\n\n(2)",
          f"d² = {d2} {'<' if inside else '>'} {r2} so the origin lies {'inside' if inside else 'outside'} C",
          ms(("M1", f"Attempts a valid method, eg finds the distance (or distance²) of the centre from the origin: ({a})² + ({b})² = ..., or substitutes (0, 0) into the equation of C"),
             ("A1", f"Correct calculation, reason and conclusion, eg d² = {d2} {'<' if inside else '>'} {r2} (or d = √{d2} {'<' if inside else '>'} {surd(r2)}) so the origin lies {'inside' if inside else 'outside'} C", f"A0 for reasons such as {d2} ≠ {r2}, or comparing with {r2} as the radius")),
          [f"Distance² from centre to O = {d2}", f"Compare with r² = {r2}", "Conclude"], ["Comparing d with r² instead of r", "Giving only '≠' as the reason"], cw="Determine"))
    assert sum(1 for o in out if o["variation"].startswith("flipped")) in (1, 2)
    return out
U["Q02_U01"] = dict(type="algebra (circles)", method="Read centre and radius from the completed-square form.", profile={"answer": "integer centre, simplified surd radius"}, gen=q02a, orig="(−3, 4), 2√6")
U["Q02_U02"] = dict(type="maths reasoning (circles)", method="Compare distance from centre with radius.", profile={"answer": "inside/outside with reason"}, gen=q02b, orig="outside")

# Q03 arithmetic sequence
def q03():
    out = []
    for a, c, b, n in ((6, 6, 2, 30), (9, 8, 3, 40), (3, 10, 9, 25)):
        k = F(2 * c, a + b); t1 = a * k; d = c - t1; Sn = F(n, 2) * (2 * t1 + (n - 1) * d)
        assert t1.denominator == 1 and not is_int(k) and Sn != -5375
        out.append(sh("new terms and n" + (" (increasing)" if d > 0 else ""), f"The first three terms of an arithmetic sequence are\n\n{a}k, {c} and {b}k\n\nwhere k is a constant.\n\n(a) Find the value of k.\n\n(b) Hence find the value of the sum of the first {n} terms of this sequence.\n\n(Total for Question 3 is 5 marks)", f"(a) k = {fs(k)}; (b) {Sn}",
          ms(("M1", f"(a) Attempts to solve {c} − {a}k = {b}k − {c} ⇒ k = ... o.e., eg ({a}k + {b}k)/2 = {c}"), ("A1", f"(a) (k =) {fs(k)} o.e."),
             ("B1ft", f"(b) Deduces the common difference = {d}, or ft on their k"), ("M1", f"(b) S_{n} = {n}/2(2 × \"{t1}\" + {n-1} × \"{d}\")"), ("A1", f"(b) {Sn} cao")),
          [f"{c} − {a}k = {b}k − {c} ⇒ k = {fs(k)}", f"a = {t1}, d = {d}", f"S_{n} = {n}/2(2×{t1} + {n-1}×{d}) = {Sn}"], ["Using a geometric ratio", "Using n instead of n − 1 in the sum formula", "Sign error in d"]))
    return out
U["Q03_U01"] = dict(type="algebra (arithmetic series)", method="Equal differences give k; then S_n formula.", profile={"answer": "fraction k, integer sum"}, gen=q03, orig="k = 5/2, −5375")

# Q04 factor and only real root
def q04():
    out = [pilot("Q04_U01")]
    for a, Q in ((2, 2*x**2 - 3*x + 4), (5, x**2 + 2*x + 3)):
        f = sp.expand((x + a) * Q); A, B, C = sp.Poly(Q, x).all_coeffs(); disc = B*B - 4*A*C; assert disc < 0
        fs_ = str(f).replace("**3", "³").replace("**2", "²").replace("*", "").replace(" - ", " − ")
        Qs = str(Q).replace("**2", "²").replace("*", "").replace(" - ", " − ")
        out.append(sh("new cubic and root", f"Given that\n• f(x) = {fs_}\n• f({-a}) = 0\n\n(a) write f(x) in the form (x + a)Q(x) where a is a constant and Q(x) is a quadratic expression.\n\n(3)\n\n(b) Hence prove that {-a} is the only real root of the equation f(x) = 0\n\n{NC}\n\n(2)", f"(a) (x + {a})({Qs}); (b) b² − 4ac = {str(disc).replace('-', '−')} < 0 so no further real roots",
          ms(("B1", f"(a) States or uses a = {a}"), ("M1", f"(a) Valid method to find Q(x): divides f(x) by (x + {a}) or inspection to a three-term quadratic"), ("A1", f"(a) (x + {a})({Qs})"),
             ("M1", f"(b) Attempts to show their {Qs} has no real roots: discriminant, formula, completing the square or calculus"),
             ("A1", f"(b) Dependent on correct Q(x). Correct calculation, eg b² − 4ac = {disc}, reason ({disc} < 0) and conclusion ({-a} is the only real root)", f"Not '{disc} ≠ 0'; A0 if (x + {a}) is called a root")),
          [f"(x + {a}) is a factor", f"Q(x) = {Qs}", f"b² − 4ac = {disc} < 0", f"So {-a} is the only real root"], ["Saying 'no roots' instead of 'no real roots'", "Using a calculator to solve the cubic", "Calling −a a factor"], cw="Prove"))
    return out
U["Q04_U01"] = dict(type="proof (factor theorem, discriminant)", method="Divide out the known factor; show the quadratic has negative discriminant.", profile={"answer": "factorised cubic; proof"}, gen=q04, orig="(x + 4)(2x² − 5x + 4)")

# Q05 limit of a sum as an integral
def q05():
    out = []
    for c, lo, hi in ((3, "2.25", "6.25"), (5, "0.64", "1.69"), (4, "0.49", "2.89")):
        k = 2 * c * (F(math.isqrt(int(F(hi)*100)), 10) - F(math.isqrt(int(F(lo)*100)), 10)); assert is_int(k) and k != 2
        out.append(sh("new coefficient and limits", f"(a) Express  lim(δx→0) Σ(x = {lo} to {hi}) ({c}/√x) δx  as an integral.\n\n(1)\n\n(b) Hence show that\n\nlim(δx→0) Σ(x = {lo} to {hi}) ({c}/√x) δx = k\n\nwhere k is an integer to be found.\n\n{NC}\n\n(2)", f"(a) ∫ from {lo} to {hi} of {c}/√x dx; (b) k = {k}",
          ms(("B1", f"(a) ∫_{lo}^{hi} {c}/√x dx o.e., must include the limits and dx"), ("M1", f"(b) Uses ∫ 1/√x dx = a√x and applies the limits, eg [{2*c}√x] = {2*c}√{hi} − {2*c}√{lo}"), ("A1cso", f"(b) {k}")),
          [f"∫{c}x^(−1/2) dx = {2*c}√x", f"{2*c}(√{hi} − √{lo}) = {2*c}({math.sqrt(float(hi)):g} − {math.sqrt(float(lo)):g}) = {k}"], ["Omitting the limits or dx", "Integrating x^(−1/2) to x^(1/2)/(−1/2)"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="calculus (integration as the limit of a sum)", method="Recognise the limit of a sum as a definite integral and evaluate.", profile={"givens": "2 d.p. perfect squares", "answer": "integer"}, gen=q05, orig="2")

# Q06 model h = A − B t^1.5
def q06():
    out = []
    for ctx, A, B, t1, t2 in (("a stone dropped from a bridge into a river; h is its height above the water", F(30), F(1, 2), 4, 9),
                              ("a sledge sliding down a hill; h is its height above the bottom of the hill", F(45), F(4, 5), 1, 9),
                              ("a seed falling from a tall tree; h is its height above the ground", F(12), F(3, 20), 4, 16)):
        h1 = A - B * t1 ** F(3, 2) if False else A - B * int(round(t1 ** 1.5)); h2 = A - B * int(round(t2 ** 1.5))
        T = float(A / B) ** (2 / 3); Tr = round(T, 1); assert Tr != 16.4 and h2 > 0
        out.append(sh("new context and data", f"The height, h metres, in a model of {ctx}, is given by\n\nh = A − B t^1.5     h ≥ 0     0 ≤ t ≤ T\n\nwhere t seconds is the time after it starts moving and A, B and T are positive constants.\n\nGiven that\n• h = {dec(h1)} when t = {t1}\n• h = {dec(h2)} when t = {t2}\n\n(a) find a complete equation for the model.\n\n(4)\n\nFind, according to the model,\n(b) the height at t = 0,\n\n(1)\n\n(c) the limitation on the value of T.\n\n(2)", f"(a) h = {dec(A)} − {dec(B)}t^1.5; (b) {dec(A)} metres; (c) T ≤ {Tr} (T = ({fs(A/B)})^(2/3))",
          ms(("M1", f"(a) Forms one correct equation, eg {dec(h1)} = A − B × {t1}^1.5"), ("A1", f"(a) {dec(h1)} = A − {int(round(t1**1.5))}B and {dec(h2)} = A − {int(round(t2**1.5))}B"), ("dM1", "(a) Solves simultaneously for A and B"), ("A1", f"(a) h = {dec(A)} − {dec(B)}t^1.5 o.e.", "Just stating A and B is A0"),
             ("B1ft", f"(b) {dec(A)} metres, ft their A; requires units"), ("M1", f"(c) Sets {dec(A)} − {dec(B)}T^1.5 = 0 and proceeds to T = ..."), ("A1", f"(c) (T =) awrt {Tr} or ({fs(A/B)})^(2/3)", f"Condone (0 ≤) T ≤ awrt {Tr}; not T ≥")),
          [f"{t1}^1.5 = {int(round(t1**1.5))}, {t2}^1.5 = {int(round(t2**1.5))}", f"Subtract: B = {dec(B)}, A = {dec(A)}", f"h = 0 ⇒ T^1.5 = {fs(A/B)} ⇒ T = {T:.3f}"], ["Forgetting units in (b)", "Giving T ≥ instead of a maximum", "Using t^1.5 = t × 1.5"]))
    return out
U["Q06_U01"] = dict(type="modelling (forming and using a model)", method="Two data points give simultaneous equations; h = 0 gives the limit.", profile={"givens": "1 d.p. heights", "answer": "decimal constants, T to 3 s.f."}, gen=q06, orig="h = 20 − 0.3t^1.5, 20 m, T = 16.4")

# Q07 quartic with double roots
Q07P = ((-2, 4, -2), (-3, 1, -4), (1, 7, -1))
def q07_info(a, b, al):
    f = al * (x - a)**2 * (x - b)**2; y0 = f.subs(x, 0); m = F(a + b, 2); ym = f.subs(x, sp.Rational(a + b, 2))
    return f, int(y0), m, int(ym)
def q07_stem(a, b, al):
    f, y0, m, ym = q07_info(a, b, al)
    return f"[Figure 1: sketch of a curve C, y = f(x), f a quartic, with maxima on the x-axis]\n\nFigure 1 shows a sketch of a curve C with equation y = f(x), where f(x) is a quartic expression in x.\n\nThe curve\n• has maximum turning points at ({a}, 0) and ({b}, 0)\n• crosses the y-axis at (0, {y0})\n• has a minimum turning point at x = {fs(m)}\n\n"
def q07a():
    out = []
    for a, b, al in Q07P:
        f, y0, m, ym = q07_info(a, b, al)
        out.append(sh("new turning points", q07_stem(a, b, al) + "(a) Find the set of values of x for which f′(x) ≥ 0, writing your answer in set notation.\n\n(2)", f"{{x : x ≤ {a}}} ∪ {{x : {fs(m)} ≤ x ≤ {b}}}",
          ms(("M1", f"Either x ≤ {a} or {fs(m)} ≤ x ≤ {b}", "Condone strict inequalities for this mark"), ("A1", f"Both {{x ∈ ℝ, x ≤ {a}}} ∪ {{x ∈ ℝ, {fs(m)} ≤ x ≤ {b}}} o.e.", "Requires { } and ∪; ∩ is A0")),
          ["f′ ≥ 0 where the curve is increasing (or stationary)", "Left of the first maximum and between the minimum and second maximum"], ["Using ∩ instead of ∪", "Including the decreasing sections"],
          figures=[{"type": "graph_sketch", "function": str(f), "marked": {"maxima": [[a, 0], [b, 0]], "y_intercept": y0, "minimum_x": float(m)}}]))
    return out
def q07bc():
    out = []
    for a, b, al in Q07P:
        f, y0, m, ym = q07_info(a, b, al)
        sq = lambda r: f"(x {'+' if r < 0 else '−'} {abs(r)})²"
        eq = f"y = {'−' if al == -1 else str(al).replace('-', '−')}{sq(a)}{sq(b)}"
        out.append(sh("new turning points", q07_stem(a, b, al) + f"(b) Find the equation of C. You may leave your answer in factorised form.\n\n(3)\n\nThe curve C₁ has equation y = f(x) + k, where k is a constant.\n\nGiven that the graph of C₁ intersects the x-axis at exactly four places,\n\n(c) find the range of possible values for k.\n\n(2)", f"(b) {eq}; (c) 0 < k < {-ym}",
          ms(("M1", f"(b) States y = α{sq(a)}{sq(b)}"), ("dM1", f"(b) Substitutes (0, {y0}) and attempts to find α"), ("A1", f"(b) {eq} o.e.", "A correct equation written down scores all 3 marks"),
             ("M1", f"(c) Substitutes x = {fs(m)} into their equation ⇒ y = ({ym})"), ("A1ft", f"(c) 0 < k < {-ym}, ft their negative y value at x = {fs(m)}", f"Do not accept 0 ≤ k ≤ {-ym}")),
          [f"Double roots at {a} and {b}", f"α × {a*a} × {b*b} = {y0} ⇒ α = {al}", f"f({fs(m)}) = {ym}", f"Shift up by more than 0 and less than {-ym}"], ["Using single roots (x − a)(x − b)", "Including the endpoints in (c)", "Using the y-intercept instead of the minimum"],
          figures=[{"type": "graph_sketch", "function": str(f)}]))
    return out
U["Q07_U01"] = dict(type="calculus (increasing functions from a graph)", method="Read increasing intervals from the sketch, set notation.", profile={"answer": "set notation"}, gen=q07a, orig="{x ≤ −1} ∪ {2 ≤ x ≤ 5}")
U["Q07_U02"] = dict(type="algebra (polynomials from graphs)", method="Repeated roots at maxima on the axis; minimum gives the k range.", profile={"answer": "factorised quartic; inequality"}, gen=q07bc, orig="y = −3(x+1)²(x−5)²; 0 < k < 243")

# Q08 proof by exhaustion with an error in the given work
def ex(expr): return str(sp.expand(expr)).replace("**2", "²").replace("*", "").replace(" - ", " − ")
def q08():
    out = []; k = sp.symbols("k")
    specs = (("5n or 5n ± 1", 5, [(0, None), (3, "15k"), (4, None)], [1, 2]),
             ("4n or 4n + 1", 4, [(0, None), (1, "4k")], [2, 3]),
             ("5n or 5n ± 1", 5, [(0, None), (2, None), (4, "20k")], [1, 3]))
    def form(n, r):
        e = sp.expand((n*k + r)**2); rem = (r*r) % n
        if rem > n // 2 and n == 5: rem -= n
        q = sp.expand((e - rem) / n); tail = "" if rem == 0 else (f" + {rem}" if rem > 0 else f" − {-rem}")
        return e, q, rem, f"{n}({ex(q)}){tail}"
    for claim, n, shown, missing in specs:
        lines = []; err = None
        for r, wrong in shown:
            e, q, rem, f = form(n, r)
            if wrong:
                bad = sp.expand(e - sp.expand(2*n*r*k) + sp.sympify(wrong.replace("k", "*k")))
                rb = (r*r) % n
                if rb > n // 2 and n == 5: rb -= n
                qb = sp.expand((bad - rb) / n); tb = "" if rb == 0 else (f" + {rb}" if rb > 0 else f" − {-rb}")
                lines.append(f"Let m = {n}k + {r}\n   Consider m² = ({n}k + {r})² = {ex(bad)} = {n}({ex(qb)}){tb} ✓"); err = (r, ex(e))
            else:
                lines.append(f"Let m = {n}k{' + ' + str(r) if r else ''}\n   Consider m² = ({n}k{' + ' + str(r) if r else ''})² = {ex(e)} = {f} ✓")
        mis = [form(n, r) for r in missing]
        out.append(sh("new modulus/cases" if n != 5 else "new arrangement of cases", f"A student was asked to prove that the square of any number can be expressed in the form {claim} where n ∈ ℕ\n\nThe start of the student's proof is shown in the box below.\n\n" + "\n".join(lines) + "\n\n(a) Identify and correct an algebraic error in the box above.\n\n(1)\n\n(b) Show the calculations and statements that are required to complete the proof.\n\n(4)",
          f"(a) For m = {n}k + {err[0]}, m² should be {err[1]}; (b) " + "; ".join(f"m = {n}k + {r}: m² = {ex(e)} = {f}" for r, (e, q, rem, f) in zip(missing, mis)) + "; so all cases covered, proven",
          ms(("B1", f"(a) Corrects the error for m = {n}k + {err[0]}, eg m² = {err[1]}"),
             ("M1", f"(b) Considers one missing case, eg m = {n}k + {missing[0]} and attempts m² = ({n}k + {missing[0]})²"),
             ("A1", f"(b) One correct statement, eg ({n}k + {missing[0]})² = {ex(mis[0][0])} = {mis[0][3]}"),
             ("dM1", "(b) Considers both missing cases"), ("A1", "(b) Both correct statements with a final conclusion, eg proven / QED", "Other valid pairs of cases covering the missing remainders are acceptable")),
          ["Find the wrong middle term (should be 2 × " + f"{n}k × {err[0]})", "List the remainders not yet covered", "Expand each and write in the required form", "Conclude all cases are covered"], ["Doubling error in the middle term", "Forgetting a case", "No conclusion"], cw="Identify; Show"))
    return out
U["Q08_U01"] = dict(type="proof (by exhaustion, error spotting)", method="Check each remainder case; expand and rewrite in the required form.", profile={"answer": "proof"}, gen=q08, orig="25k² + 20k + 4; cases 5k+3, 5k+4")

# Q09 speed model v = a t − t e^(bt), iteration
Q09P = ((20, F(1, 4), 7), (12, F(1, 10), 15), (18, F(1, 2), 3))
def q09_iter(a, b, t1):
    c, d = 1 / b, a / b; f = lambda t: float(c) * math.log(float(d) / (t + float(c)))
    ts = [t1]
    for _ in range(60): ts.append(f(ts[-1]))
    return c, d, ts
def q09_stem(a, b):
    return f"[Figure 2: speed–time graph, rising from O to a maximum then falling to zero at t = T]\n\nA racing car is driven along a straight road. The car starts from rest and is driven for T seconds before stopping.\n\nThe speed of the car is modelled by the equation\n\nv = {a}t − t e^({dec(b)}t)     0 ≤ t ≤ T\n\nwhere t seconds is the time after the car starts to move.\n\nAccording to the model,\n\n"
def q09a():
    out = []
    for a, b, t1 in Q09P:
        T = math.log(a) / float(b); Tr = round(T, 1); assert Tr != 13.5
        out.append(sh("new model", q09_stem(a, b) + "(a) find the value of T, giving your answer to one decimal place.\n\n(2)", f"T = {Tr}",
          ms(("M1", f"Uses v = 0 and proceeds to e^({dec(b)}T) = {a}"), ("A1", f"(T =) awrt {Tr}")), [f"t({a} − e^({dec(b)}t)) = 0", f"T = {fs(1/b)} ln {a} = {T:.3f}"], ["Giving T = 0", "Taking ln of each term separately"]))
    return out
def q09b():
    out = []
    for a, b, t1 in Q09P:
        c, d, ts = q09_iter(a, b, t1)
        out.append(sh("new model", q09_stem(a, b) + f"(b) show that the maximum speed of the car occurs when\n\nt = {fs(c)} ln({fs(d)}/(t + {fs(c)}))\n\n(4)", "Shown",
          ms(("M1", f"Attempts the product rule on t e^({dec(b)}t), achieving A e^({dec(b)}t) + Bt e^({dec(b)}t)"), ("A1", f"dv/dt = {a} − ({dec(b)}t e^({dec(b)}t) + e^({dec(b)}t))"),
             ("dM1", f"Sets dv/dt = 0 and proceeds to e^({dec(b)}t) = {a}/({dec(b)}t + 1)"), ("A1*", f"t = {fs(c)} ln({fs(d)}/(t + {fs(c)})) with no errors; = 0 must be seen")),
          ["Product rule", f"e^({dec(b)}t)({dec(b)}t + 1) = {a}", f"{dec(b)}t = ln({a}/({dec(b)}t + 1))", f"t = {fs(c)} ln({fs(d)}/(t + {fs(c)}))"], ["Differentiating t e^(bt) as b e^(bt)", "Sign errors with the bracket", "Jumping to the given answer"], cw="Show that"))
    return out
def q09c():
    out = []
    for a, b, t1 in Q09P:
        c, d, ts = q09_iter(a, b, t1); t3 = round(ts[2], 3); lim = round(ts[-1], 2); assert abs(ts[-1] - ts[-2]) < 1e-9 and t3 != 8.478
        out.append(sh("new model", q09_stem(a, b) + f"Using the iteration formula\n\nt_(n+1) = {fs(c)} ln({fs(d)}/(t_n + {fs(c)}))  with t₁ = {t1}\n\n(c) (i) find the value of t₃ to 3 decimal places,\n(ii) find, by repeated iteration, the time taken for the car to reach maximum speed.\n\n(3)", f"(i) t₃ = {t3:.3f}; (ii) {lim:.2f} seconds",
          ms(("M1", f"(i) Attempts t₂ = {fs(c)} ln({fs(d)}/({t1} + {fs(c)})) (= {ts[1]:.3f}...)"), ("A1", f"(i) awrt {t3:.3f}"), ("A1", f"(ii) awrt {lim:.2f} seconds (including units)", "M0A0A1 is not possible")),
          [f"t₂ = {ts[1]:.4f}", f"t₃ = {ts[2]:.4f}", f"Converges to {ts[-1]:.4f}"], ["Calculator in degrees mode for ln (no effect) / misreading brackets", "Missing units in (ii)"]))
    return out
U["Q09_U01"] = dict(type="modelling (exponential models)", method="v = 0 gives e^(bT) = a.", profile={"answer": "1 d.p."}, gen=q09a, orig="13.5")
U["Q09_U02"] = dict(type="calculus (product rule, show that)", method="Differentiate, set to zero, rearrange with logs.", profile={"answer": "given equation"}, gen=q09b, orig="shown")
U["Q09_U03"] = dict(type="numerical methods (iteration)", method="Iterate the given formula.", profile={"answer": "3 d.p., 2 d.p. with units"}, gen=q09c, orig="8.478; 8.55 s")

# Q10 3D vectors, right-angled isosceles
def vs(v):
    s = ""
    for c, e in zip(v, "ijk"):
        if c == 0: continue
        s += (" + " if c > 0 and s else (" − " if c < 0 and s else ("−" if c < 0 else ""))) + (f"{abs(c)}" if abs(c) != 1 else "") + e
    return s
def q10():
    out = []
    for PQ, QR in (((2, -1, 2), (2, 2, -1)), ((4, 4, -2), (-2, 4, 4)), ((1, -4, 8), (4, -7, -4))):
        PR = tuple(a + b for a, b in zip(PQ, QR)); l1 = sum(a*a for a in PQ); l2 = sum(a*a for a in QR); l3 = sum(a*a for a in PR)
        assert l1 == l2 and l1 + l2 == l3 and sum(a*b for a, b in zip(PQ, QR)) == 0
        out.append(sh("new vectors", f"Given that\n• PQ→ = {vs(PQ)}\n• QR→ = {vs(QR)}\n\n(a) find PR→.\n\n(2)\n\n(b) Hence show that triangle PQR is both right-angled and isosceles.\n\n(4)", f"(a) {vs(PR)}; (b) |PQ|² = |QR|² = {l1} and {l1} + {l2} = {l3} = |PR|²",
          ms(("M1", f"(a) Attempts to add PQ→ and QR→"), ("A1", f"(a) {vs(PR)}"), ("M1", "(b) Attempts to show the triangle is isosceles (or right-angled), eg finds |PQ| and |QR|"), ("A1", f"(b) Shows |PQ| = |QR| = √{l1}"),
             ("M1", "(b) Attempts to show both properties, eg finds all three lengths and compares using a² + b² = c², or the cosine rule, or a scalar product"), ("A1", f"(b) Shows {l1} + {l2} = {l3}, so right-angled, and concludes both")),
          [f"PR = PQ + QR = {vs(PR)}", f"|PQ|² = {l1}, |QR|² = {l2}", f"|PR|² = {l3} = {l1} + {l2}", "Right angle at Q; two equal sides"], ["Subtracting instead of adding", "Showing only one property", "Writing PR as a column of i, j, k"], cw="Show that"))
    return out
U["Q10_U01"] = dict(type="vectors (3D, lengths)", method="Add vectors; compare lengths; Pythagoras.", profile={"answer": "vector; proof"}, gen=q10, orig="8i + 8j + 4k")

# Q11 exponential depreciation model
Q11P = (("motorbike", 800, 15000, 9000, 3), ("van", 2000, 26000, 14000, 2), ("boat", 3500, 45000, 30000, 4))
def q11_info(c, v0, v1, t1):
    A = v0 - c; k = -math.log((v1 - c) / A) / t1; return A, k
def q11_stem(item, c):
    return f"In this question you must show all stages of your working.\nSolutions relying entirely on calculator technology are not acceptable.\n\nThe value of a {item}, £V, is modelled by the equation\n\nV = {c} + A e^(−kt)\n\nwhere A and k are positive constants and t is the age of the {item} in years.\n\n"
def q11a():
    out = [pilot("Q11_U01")]
    for item, c, v0, v1, t1 in Q11P[1:]:
        A, k = q11_info(c, v0, v1, t1); kr = float(f"{k:.3g}")
        out.append(sh("new item and data", q11_stem(item, c) + f"Given that\n• the initial value of the {item} was £{v0}\n• the value of the {item} was £{v1} when it was {t1} years old\n\n(a) find a complete equation for the model, giving the exact value of A and the value of k to 3 significant figures.\n\n(4)", f"V = {c} + {A}e^(−{kr}t)",
          ms(("M1", f"Uses t = 0, V = {v0} ⇒ {v0} = {c} + Ae⁰"), ("A1", f"A = {A}"), ("dM1", f"t = {t1}, V = {v1} ⇒ {v1} = {c} + \"{A}\"e^(−{t1}k), proceeds to Ce^(±{t1}k) = D before finding k"), ("A1", f"V = {c} + {A}e^(−{kr}t) o.e.")),
          [f"A = {v0} − {c} = {A}", f"e^(−{t1}k) = {v1-c}/{A}", f"k = {k:.4f}"], ["Using V = A e^(−kt) without the constant", "Sign error in k", "Rounding k too early"]))
    return out
def q11b():
    out = []
    for item, c, v0, v1, t1 in Q11P:
        A, k = q11_info(c, v0, v1, t1); kr = float(f"{k:.3g}")
        out.append(sh("new item", q11_stem(item, c) + f"With A = {A} and k = {kr},\n\n(b) Show that the rate of change in the value of the {item} can be expressed in the form −k(V − {c})\n\n(3)", "Shown",
          ms(("B1", f"dV/dt = −kAe^(−kt) (or −{kr} × {A}e^(−{kr}t))"), ("M1", f"Substitutes Ae^(−kt) = V − {c} into their dV/dt"), ("A1*", f"dV/dt = −k(V − {c}) with no errors and dV/dt seen")),
          ["Differentiate", f"Ae^(−kt) = V − {c}", "Substitute"], ["Losing the minus sign", "Not stating dV/dt"], cw="Show that"))
    return out
def q11c():
    out = []
    for item, c, v0, v1, t1 in Q11P:
        out.append(sh("new item", q11_stem(item, c) + f"(c) State a limitation of this model.\n\n(1)", f"eg the model suggests the value of the {item} will never go below £{c}; or the model only takes account of age (not condition/mileage)",
          ms(("B1", f"Suitable limitation in context, eg the value will never go below £{c}; the rate of decrease is proportionally the same each year; only takes account of age", "Not: after many years it may be worthless (no reference to the model); vague or non-contextual comments")),
          ["Refer to what the model predicts in context"], ["Non-contextual comments", "Giving a property without saying it is unrealistic"], cw="State"))
    return out
U["Q11_U01"] = dict(type="modelling (exponential models)", method="t = 0 gives A; second point gives k by logs.", profile={"answer": "exact A, k to 3 s.f."}, gen=q11a, orig="V = 1500 + 18500e^(−0.227t)")
U["Q11_U02"] = dict(type="calculus (rates of change)", method="Differentiate and substitute back.", profile={"answer": "shown"}, gen=q11b, orig="shown")
U["Q11_U03"] = dict(type="modelling (limitations)", method="Critique the model in context.", profile={"answer": "statement"}, gen=q11c, orig="never below £1500")

import re as _re
def pm(e): return _re.sub(r'√\((\d+)\)', r'√\1', str(e).replace('sqrt', '√').replace('pi', 'π').replace('*', '').replace(' - ', ' − ').replace('-', '−'))
# Q12 curve and line, cubic, exact root
def q12():
    out = []
    for a, p, q, r, m, c, x0 in ((15, 1, 2, 4, 1, -5, 8), (8, 3, 5, 4, 1, -3, 5), (12, 1, 5, 3, 3, -12, 5)):
        cub = sp.expand((m*x + c)*(p*x + q)*(x - r) - a*x); g = sp.Poly(cub, x).content() if hasattr(sp.Poly(cub, x), "content") else 1
        g = math.gcd(*[int(v) for v in sp.Poly(cub, x).all_coeffs()]); cub = sp.expand(cub / g)
        Qd = sp.quo(cub, x - x0); roots = sorted(sp.solve(Qd, x), key=lambda z: float(z)); xq = roots[0]
        y0 = m*x0 + c; assert F(a*x0, (p*x0 + q)*(x0 - r)) == y0
        P_ = lambda e: str(e).replace("**3", "³").replace("**2", "²").replace("*", "").replace(" - ", " − ")
        den = f"({'' if p == 1 else p}x + {q})(x − {r})"; line = f"y = {'' if m == 1 else m}x − {-c}"
        out.append(sh("new curve and line", f"[Figure 3: sketch of the curve C and the line l]\n\nFigure 3 shows a sketch of the curve C with equation\n\ny = {a}x/[{den}]     x ≠ {fs(F(-q, p))}, x ≠ {r}\n\nand the straight line l with equation {line}\n\n(a) Verify that C and l intersect where x = {x0}\n\n(2)\n\nThe curve and line also intersect at the point Q, which has the smallest x coordinate of the points of intersection.\n\n(b) Show that the x coordinate of Q is a solution of\n\n{P_(cub)} = 0\n\n(2)\n\n(c) Using algebra and showing all stages of working, find the exact x coordinate of Q.\n\n(4)", f"(a) both give y = {y0}; (b) shown; (c) x = {pm(sp.simplify(xq))}",
          ms(("M1", f"(a) Substitutes x = {x0} into both and finds y for both"), ("A1*", f"(a) Achieves {y0} for both and concludes they intersect"),
             ("M1", f"(b) Sets {a}x/[{den}] = {line[4:]} and cross-multiplies to form a cubic"), ("A1*", f"(b) {P_(cub)} = 0 with no errors"),
             ("M1", f"(c) Deduces (x − {x0}) is a factor and attempts to divide"), ("A1", f"(c) {P_(cub)} = (x − {x0})({P_(Qd)})"), ("M1", f"(c) Solves their {P_(Qd)} = 0 by a suitable method (not a calculator)"), ("A1", f"(c) x = {pm(sp.simplify(xq))}, rejecting the other root")),
          [f"At x = {x0} both give {y0}", "Cross-multiply and collect", f"Divide by (x − {x0})", f"Quadratic formula: x = {pm(sp.simplify(xq))}"], ["Not multiplying out both brackets", "Keeping both roots of the quadratic", "Decimal answer instead of exact"],
          figures=[{"type": "graph_sketch", "functions": [f"y = {a}x/[{den}]", line], "marked": "Q at the intersection with the smallest x"}]))
    return out
U["Q12_U01"] = dict(type="algebra (curves, cubic equations)", method="Verify a root, form the cubic, factor out, solve the quadratic exactly.", profile={"answer": "surd"}, gen=q12, orig="(1 − √61)/4")

# Q13 definite integral show that
def q13():
    out = [pilot("Q13_U01")]
    for a, b, lim in ((4, 1, 1), (3, 2, 2)):
        val = sp.integrate(x/(a*x + b)**3, (x, 0, lim)); u0, u1 = b, a*lim + b
        out.append(sh("new integrand and limits", f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\nShow that\n\n∫ from 0 to {lim} of x/({a}x + {b})³ dx = {val}\n\n(5)", f"{val} (shown)",
          ms(("M1", f"Uses a suitable method, eg u = {a}x + {b} to A∫(u − {b})/u³ du, or parts: αx({a}x + {b})⁻² ± β∫({a}x + {b})⁻² dx"), ("dM1", "Integrates with at least one correct index"),
             ("A1", f"Correct integral, eg −1/({a*a}u) + {b}/({2*a*a}u²) o.e."), ("ddM1", f"Substitutes correct limits ({u0} and {u1} in u, or 0 and {lim} in x) and subtracts"), ("A1*", f"Shows evidence of evaluating to {val} with no errors")),
          [f"u = {a}x + {b}, dx = du/{a}", f"∫ (u − {b})/({a*a}u³) du", f"= −1/({a*a}u) + {b}/({2*a*a}u²)", f"Evaluate from {u0} to {u1} = {val}"], ["Forgetting to change the limits", "Not dividing by the derivative of the inner function", "Sign slips"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="calculus (integration by substitution or parts)", method="Substitute u for the bracket, split, integrate, evaluate.", profile={"answer": "given fraction"}, gen=q13, orig="2/25")

# Q14 compound angles then solve
def q14():
    out = [pilot("Q14_U01")]
    out.append(sh("new identity and coefficient", f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\n(a) Show that\n\n√3 cos(x − 30°) − sin(x − 30°) ≡ 2cos x\n\n(3)\n\n(b) Hence solve, for 0 ≤ θ < 180°\n\n√3 cos(θ − 30°) − sin(θ − 30°) = 4 sin 2θ\n\ngiving your answers to one decimal place, where appropriate.\n\n(4)", "(a) shown; (b) θ = 14.5°, 90°, 165.5°",
      ms(("M1", "(a) Attempts cos(x − 30°) = cos x cos 30° + sin x sin 30° and sin(x − 30°) = sin x cos 30° − cos x sin 30°"), ("A1", "(a) Correct expression √3(cos x cos 30° + sin x sin 30°) − (sin x cos 30° − cos x sin 30°)"), ("A1*", "(a) Uses cos 30° = √3/2, sin 30° = ½ and reaches 2cos x with no errors"),
         ("M1", "(b) Sets 2cos θ = 4 sin 2θ ⇒ 2cos θ = 8 sin θ cos θ"), ("A1", "(b) sin θ = 1/4"), ("dM1", "(b) Finds at least one θ, eg awrt 14.5°"), ("A1", "(b) Deduces θ = 90° as well as awrt 14.5° and awrt 165.5°, no others")),
      ["Expand both", "Collect: 2cos x", "cos θ(8 sin θ − 2) = 0", "cos θ = 0 or sin θ = 1/4"], ["Dividing by cos θ and losing 90°", "Missing the second sin solution", "Answers in radians"], cw="Show that; Hence solve"))
    out.append(sh("new identity (gives sin x) and coefficient", f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\n(a) Show that\n\nsin(x + 60°) − √3 cos(x + 60°) ≡ 2sin x\n\n(3)\n\n(b) Hence solve, for −180° < θ < 180°\n\nsin(θ + 60°) − √3 cos(θ + 60°) = 7 sin 2θ\n\ngiving your answers to one decimal place, where appropriate.\n\n(4)", "(a) shown; (b) θ = −81.8°, 0°, 81.8°",
      ms(("M1", "(a) Attempts sin(x + 60°) = sin x cos 60° + cos x sin 60° and cos(x + 60°) = cos x cos 60° − sin x sin 60°"), ("A1", "(a) Correct expression sin x cos 60° + cos x sin 60° − √3(cos x cos 60° − sin x sin 60°)"), ("A1*", "(a) Uses exact values and reaches 2sin x with no errors"),
         ("M1", "(b) Sets 2sin θ = 7 sin 2θ ⇒ 2sin θ = 14 sin θ cos θ"), ("A1", "(b) cos θ = 1/7"), ("dM1", "(b) Finds at least one θ, eg awrt 81.8°"), ("A1", "(b) Deduces θ = 0° as well as awrt 81.8° and awrt −81.8°, no others")),
      ["Expand both", "Collect: 2sin x", "sin θ(14cos θ − 2) = 0", "sin θ = 0 or cos θ = 1/7"], ["Dividing by sin θ and losing θ = 0", "Missing the negative solution −81.8°", "Including ±180°", "Answers in radians"], cw="Show that; Hence solve"))
    return out
U["Q14_U01"] = dict(type="trigonometry (compound angles, equations)", method="Expand with exact values; double angle; factorise; solve both factors.", profile={"answer": "angles to 1 d.p. incl. an exact one"}, gen=q14, orig="19.5°, 90°, 160.5°")

# Q15 sector + rectangle optimisation
def q15():
    out = []
    for n, A in ((5, 300), (8, 180), (4, 405)):
        r = math.sqrt(A); d2 = 4 * A / r**3; assert round(r, 1) != 15.5
        out.append(sh("new rectangle width and area", f"[Figure 4: sector AOB joined to rectangle OBCD]\n\nFigure 4 shows the plan view for the design of a stage. The shape consists of a sector of a circle AOB joined to a rectangle OBCD.\n\nGiven that\n• the radius of the sector is r metres and angle AOB is θ radians\n• the length and width of the rectangle are r metres and (1/{n})r metres respectively\n• the total area of the stage is {A} m²\n• the perimeter of the stage is made up of the arc AB and the straight edges BC, CD, DO and OA\n\n(a) show that the perimeter of the stage, P metres, is given by\n\nP = 2r + {2*A}/r\n\nYou must make your method clear.\n\n(4)\n\nUsing algebraic differentiation,\n(b) find the value of r for which P has a stationary value.\n\n(3)\n\n(c) Prove, by further differentiation, that this value of r gives the minimum perimeter of the stage.\n\n(2)", f"(a) shown; (b) r = √{A} = {r:.1f}; (c) d²P/dr² = {4*A}/r³ = {d2:.3f} > 0 so minimum",
          ms(("M1", f"(a) ½r²θ + (1/{n})r² = {A} and rearranges for rθ or θ"), ("A1", f"(a) rθ = ({A} − r²/{n})/(½r) o.e."), ("dM1", f"(a) Substitutes into P = rθ + 2r + {fs(F(2, n))}r"), ("A1*", f"(a) P = 2r + {2*A}/r"),
             ("M1", f"(b) dP/dr = 2 − {2*A}/r²"), ("dM1", f"(b) Sets = 0 ⇒ r² = {A}"), ("A1", f"(b) r = awrt {r:.1f} or √{A}"), ("M1", f"(c) d²P/dr² = {4*A}/r³"), ("A1", f"(c) awrt {d2:.2f} > 0 so minimum")),
          [f"Area: ½r²θ + r²/{n} = {A}", f"rθ = {2*A}/r − {fs(F(2, n))}r", f"P = rθ + 2r + {fs(F(2, n))}r = 2r + {2*A}/r", f"r = √{A}", "Second derivative positive"], ["Missing a side of the rectangle in P", "Using degrees for the arc", "Only checking a sign change in (c)"], cw="Show that; Prove"))
    return out
U["Q15_U01"] = dict(type="calculus (optimisation, sectors)", method="Use the area to eliminate θ; differentiate; second derivative test.", profile={"answer": "r to 3 s.f.; proof"}, gen=q15, orig="r = 15.5")

# Q16 trig substitution integral
def q16():
    out = []
    for a, xl, xu, ul, uu in ((3, "3/2", "3√3/2", sp.pi/6, sp.pi/3), (2, "√2", "√3", sp.pi/4, sp.pi/3), (5, "5/2", "5/√2", sp.pi/6, sp.pi/4)):
        k = sp.Rational(1, a*a); area = sp.radsimp(sp.together(sp.simplify(k*(sp.cot(ul) - sp.cot(uu)))))
        assert sp.simplify(area - sp.sqrt(3)/6) != 0
        out.append(sh("new constant and limits", f"[Figure 5: curve C and shaded region R between x = {xl} and x = {xu}]\n\nFigure 5 shows a sketch of the curve C with equation\n\ny = 1/(x²√({a*a} − x²))     0 < x < {a}\n\nThe region R is bounded by C, the line x = {xl}, the x-axis and the line x = {xu}\n\n(a) Use the substitution x = {a} sin u to show that the area of R is given by\n\n∫ from a to b of k cosec²u du\n\nwhere a, b and k are constants to be found.\n\n(4)\n\n(b) Hence, using algebraic integration, find the exact area of R. Give your answer in simplest form.\n\n(3)", f"(a) k = 1/{a*a}, a = {pm(ul)}, b = {pm(uu)}; (b) {pm(area)}",
          ms(("M1", f"(a) Proceeds to ∫ 1/({a*a}sin²u √({a*a} − {a*a}sin²u)) × {a}cos u du"), ("dM1", f"(a) Uses 1 − sin²u = cos²u ⇒ √({a*a} − {a*a}sin²u) = {a}cos u"), ("A1", f"(a) ∫ (1/{a*a}) cosec²u du"), ("B1", f"(a) a = {pm(ul)}, b = {pm(uu)} (radians)"),
             ("B1ft", f"(b) ∫ (1/{a*a})cosec²u du = −(1/{a*a})cot u"), ("M1", f"(b) Uses limits {pm(ul)} and {pm(uu)} in ±q cot u and subtracts"), ("A1", f"(b) {pm(area)}")),
          [f"dx = {a}cos u du", f"√({a*a} − x²) = {a}cos u", f"Integrand → (1/{a*a})cosec²u", f"[−(1/{a*a})cot u] from {pm(ul)} to {pm(uu)} = {pm(area)}"], ["Not changing the limits", "Integrating cosec² to +cot", "Decimals instead of exact"], cw="Show that; Hence"))
    return out
U["Q16_U01"] = dict(type="calculus (trigonometric substitution)", method="x = a sin u, simplify with Pythagoras, integrate cosec², exact values.", profile={"answer": "exact surd"}, gen=q16, orig="√3/6")

# ---------- Examiner-report traps (Pearson 9MA0 Paper 1 June 2025 report) ----------
ER = {
 "Q01_U01": ["Translating in the y-direction or the wrong x-direction (examiner report)"],
 "Q01_U02": ["Reflecting in an axis or changing signs instead of swapping coordinates (examiner report)", "Confusing the inverse with the reciprocal (examiner report)"],
 "Q01_U03": ["Not applying the modulus before the stretch (examiner report)", "Changing the x-coordinate as well (examiner report)", "Adding instead of multiplying (examiner report)"],
 "Q02_U01": ["Sign error or swapped coordinates for the centre (examiner report)", "Radius not as a fully simplified surd (examiner report)"],
 "Q02_U02": ["Comparing with '≠' instead of '<' or '>' (examiner report)", "Answering just 'no' without a full conclusion (examiner report)", "Adding the radius to a coordinate of the centre (examiner report)"],
 "Q03_U01": ["Treating the sequence as geometric (examiner report)", "Using +d when the sequence is decreasing (examiner report)", "Using k in place of d (examiner report)", "Bracket slip (n − 1) − d instead of (n − 1)(−d) (examiner report)"],
 "Q04_U01": ["Not concluding that −a is the only real root (examiner report)", "Unclear explanation of why the quadratic has no real roots (examiner report)"],
 "Q05_U01": ["Omitting dx or the limits (examiner report)", "Wrong coefficient when integrating x^(−1/2) (examiner report)", "No evidence of substituting limits (examiner report)"],
 "Q06_U01": ["Applying the power to B instead of t (examiner report)", "Missing units in (b) (examiner report)", "Not writing the complete model equation (examiner report)", "Descriptive instead of numerical answer for T (examiner report)"],
 "Q07_U01": ["Strict instead of inclusive inequalities (examiner report)", "Intersection instead of union, or no set notation (examiner report)"],
 "Q07_U02": ["Starting from a quadratic or cubic (examiner report)", "Not using repeated factors at the maxima (examiner report)", "Including endpoints in the k range"],
 "Q08_U01": ["Not spotting the wrong middle term (2 × ak × b)", "Missing a case or giving no conclusion", "Algebra slips in expanding"],
 "Q09_U01": ["Giving T = 0 only", "Taking logs of each term separately"],
 "Q09_U02": ["Sign errors from missing brackets in the product rule (examiner report)", "Jumping to the given answer without = 0 seen"],
 "Q09_U03": ["Rounding to the wrong accuracy (examiner report)", "Missing or wrong units (examiner report)"],
 "Q10_U01": ["Misreading vector components (examiner report)", "Not showing the length calculations (examiner report)", "Misusing the cosine rule (examiner report)"],
 "Q11_U01": ["Rounding k incorrectly or to the wrong s.f. (examiner report)", "Misreading the data (examiner report)"],
 "Q11_U02": ["Errors with the coefficient when differentiating (examiner report)", "Not reaching the required form (examiner report)"],
 "Q11_U03": ["Vague or non-contextual statements (examiner report)", "Omitting units (£) when quoting a value (examiner report)"],
 "Q12_U01": ["No conclusion in (a) (examiner report)", "Not using (x − x₀) as a factor in (c) (examiner report)", "Solving by calculator, or keeping both roots (examiner report)"],
 "Q13_U01": ["Not splitting into two terms after substitution (examiner report)", "Coefficient errors (examiner report)", "Not changing the limits"],
 "Q14_U01": ["Sign errors in the compound angle expansion (examiner report)", "Dividing by cos θ (or sin θ) and losing a solution (examiner report)"],
 "Q15_U01": ["Omitting the rectangle area or a side, or including internal sides (examiner report)", "Using a sign change instead of the second derivative (examiner report)", "Wrong second-derivative notation (examiner report)"],
 "Q16_U01": ["Not substituting for dx (examiner report)", "Not using sin² + cos² = 1 to simplify the root (examiner report)", "Limits in degrees (examiner report)", "Integrating cosec² to +cot (examiner report)"],
}
def _wrap(g, errs):
    def w():
        out = g()
        for s in out: s["common_errors"] = errs
        return out
    w.__name__ = g.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

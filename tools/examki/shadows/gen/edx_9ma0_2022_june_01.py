"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2022 Paper 1 (Pure 1, calculator). 3 shadows per unit."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2022_JUNE_01"
U = {}; SKIP = {}
x, t, th = sp.symbols('x t theta')
def S(e): return str(e).replace('sqrt(', '√(').replace('**', '^').replace('*', '')
def srd(e):
    """Tidy sympy surd text: √(5) -> √5."""
    return re.sub(r'√\((\d+)\)', r'√\1', S(e))
import re
def pt(a, b): return f"({a}, {b})"
def sgn(v, var=""): return (f"+ {v}{var}" if v >= 0 else f"− {-v}{var}")

# Q01 transformations of a point
Q01P = (((3, -4), ("f(x) + 5", (3, 1)), ("2f(x + 1) + 3", (2, -5))), ((-1, -6), ("f(x) − 3", (-1, -9)), ("4f(x − 3) + 5", (2, -19))), ((4, -2), ("f(x) + 7", (4, 5)), ("5f(x + 2) − 1", (2, -11))))
def q01_stem(p): return f"The point P{pt(*p)} lies on the curve with equation y = f(x), x ∈ ℝ\n\nFind the point to which P is mapped, when the curve with equation y = f(x) is transformed to the curve with equation\n\n"
def q01a():
    return [sh("new point and translation", q01_stem(p) + f"(a) y = {a[0]}\n\n(1)", pt(*a[1]), ms(("B1", pt(*a[1]))), ["Vertical translation changes y only"], ["Translating horizontally"], cw="Find") for p, a, c in Q01P]
def q01b():
    return [sh("new point", q01_stem(p) + "(b) y = |f(x)|\n\n(1)", pt(p[0], -p[1]), ms(("B1", pt(p[0], -p[1]))), ["Negative y values are reflected in the x-axis"], ["Changing the x coordinate", "Using f(|x|)"], cw="Find") for p, a, c in Q01P]
def q01c():
    out = []
    for p, a, c in Q01P:
        assert c[1] != (0, -13)
        out.append(sh("new point and combined transformation", q01_stem(p) + f"(c) y = {c[0]}\n\n(2)", pt(*c[1]), ms(("M1", f"Either x = {c[1][0]} or y = {c[1][1]}"), ("A1", pt(*c[1]))), ["Horizontal: x − a means move right a", "Vertical: stretch then translate"], ["Moving the wrong way horizontally", "Translating before stretching"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="graphs (transformations: translation)", method="y = f(x) + a moves the point up a.", profile={"answer": "integer coordinates"}, gen=q01a, orig="(−2, −3)")
U["Q01_U02"] = dict(type="graphs (transformations: modulus)", method="|f(x)| reflects negative y.", profile={"answer": "integer coordinates"}, gen=q01b, orig="(−2, 5)")
U["Q01_U03"] = dict(type="graphs (combined transformations)", method="Apply horizontal shift and vertical stretch then shift.", profile={"answer": "integer coordinates"}, gen=q01c, orig="(0, −13)")

# Q02 factor theorem with parameter k
def q02():
    out = []
    for a, b, c, r in ((3, -2, -50, -2), (-1, 4, 36, 3), (5, -1, -56, -3)):
        k = sp.symbols('k'); f = (x - a)*(x**2 + b*x + k) + c; ks = sp.solve(f.subs(x, r), k)[0]; assert ks.is_integer and ks < 0 and ks != -17
        fx = f"(x {sgn(-a)})(x² {sgn(b, 'x')} + k) {sgn(c)}".replace(" 1x", " x").replace("− 1x", "− x")
        fac = f"(x {sgn(-r)})"; val = (r - a)*(r*r + b*r)
        out.append(sh("new cubic and factor", f"f(x) = {fx}    where k is a constant\n\nGiven that {fac} is a factor of f(x), find the value of k.\n\n(3)", f"k = {ks}",
          ms(("M1", f"Attempts f({r}) = 0"), ("M1", f"Solves the linear equation in k: {r - a}({r*r + b*r} + k) {sgn(c)} = 0"), ("A1", f"k = {ks}")),
          [f"f({r}) = ({r - a})({r*r} {sgn(b*r)} + k) {sgn(c)} = 0", f"{r*r + b*r} + k = {sp.Rational(-c, r - a)}", f"k = {ks}"],
          [f"Using f({-r}) instead of f({r}) (examiner report)", "Losing the constant term when expanding (examiner report)", "Sign error when expanding the bracket (examiner report)"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="algebra (factor theorem)", method="f(root) = 0 gives a linear equation in k.", profile={"answer": "negative integer"}, gen=q02, orig="k = −17")

# Q03 circle: centre, radius, furthest point from O
def q03():
    out = []
    for (cx, cy), r in (((-3, 6), 10), ((7, 4), 9), ((-6, -2), 11)):
        c = r*r - cx*cx - cy*cy; OC = sp.sqrt(cx*cx + cy*cy); OP = r + OC; assert c > 0
        eq = f"x² + y² {sgn(-2*cx, 'x')} {sgn(-2*cy, 'y')} = {c}"
        out.append(sh("new circle", f"A circle has equation\n\n{eq}\n\n(a) Find\n\n(i) the coordinates of the centre of the circle,\n\n(ii) the radius of the circle.\n\n(3)\n\nGiven that P is the point on the circle that is furthest away from the origin O,\n\n(b) find the exact length OP\n\n(2)",
          f"(a)(i) ({cx}, {cy}); (ii) {r}; (b) OP = {r} + {srd(OC)}", ms(("M1", "Completes the square on both x and y"), ("A1", f"Centre ({cx}, {cy})"), ("A1", f"Radius {r}"), ("M1", f"OP = radius + distance from O to centre: {r} + √({cx*cx} + {cy*cy})"), ("A1ft", f"{r} + {srd(OC)}", "ft their centre and radius")),
          [f"(x {sgn(-cx)})² + (y {sgn(-cy)})² = {c} + {cx*cx} + {cy*cy} = {r*r}", f"OC = √{cx*cx + cy*cy}", f"OP = {r} + {srd(OC)}"], ["Sign errors when completing the square (examiner report)", "Subtracting instead of adding the radius", "Decimal instead of exact answer"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="coordinate geometry (circles)", method="Complete the square; furthest point = r + |OC|.", profile={"answer": "integer centre and radius; exact surd distance"}, gen=q03, orig="(5, −8); 13; 13 + √89")

# Q04 limit of a sum as an integral of k/x
def q04():
    out = []
    for k, a, b in ((3, F(15, 10), F(75, 10)), (2, F(8, 10), F(32, 10)), (3, F(12, 10), F(24, 10))):
        K = (b/a)**k; assert K.denominator == 1 and K != 9
        out.append(sh("new coefficient and limits", f"(a) Express\n\nlim(δx → 0) Σ from x = {dec(a)} to {dec(b)} of ({k}/x) δx\n\nas an integral.\n\n(1)\n\n(b) Hence show that\n\nlim(δx → 0) Σ from x = {dec(a)} to {dec(b)} of ({k}/x) δx = ln k\n\nwhere k is a constant to be found.\n\n(2)",
          f"(a) ∫ from {dec(a)} to {dec(b)} of {k}/x dx; (b) k = {K}", ms(("B1", f"∫_{dec(a)}^{dec(b)} {k}/x dx with limits and dx"), ("M1", f"∫ {k}/x dx = {k} ln x and applies the limits"), ("A1", f"ln {K} cso")),
          [f"Integral from {dec(a)} to {dec(b)} of {k}/x", f"= {k}[ln x] = {k} ln({fs(b/a)})", f"= ln {K}"], ["Missing limits or dx", f"Writing {k} ln {fs(b/a)} without combining to ln k"], cw="Express; Show that"))
    return out
U["Q04_U01"] = dict(type="integration (limit of a sum)", method="Sum → definite integral; log laws.", profile={"answer": "integer k"}, gen=q04, orig="k = 9")

# Q05 tree model h² = at + b
def q05():
    out = []
    for (t1, h1), (t2, h2), (t3, h3), what in (((1, F(150, 100)), (8, F(400, 100)), (18, F(600, 100)), "hedge"), ((4, F(320, 100)), (15, F(610, 100)), (22, F(950, 100)), "tree"), ((2, F(210, 100)), (9, F(430, 100)), (16, F(570, 100)), "bamboo plant")):
        a = (h2**2 - h1**2)/(t2 - t1); b = h1**2 - a*t1; a3_, b3_ = float(sf(float(a))), float(sf(float(b))); assert b > 0
        hm = math.sqrt(a3_*t3 + b3_); good = abs(hm - float(h3))/float(h3) < 0.02
        verdict = (f"h = {hm:.2f} m, close to {dec(h3, 2)} m, so the model is a good fit" if good else f"h = {hm:.2f} m, well below {dec(h3, 2)} m, so the model is not a good fit at t = {t3}")
        out.append(sh("new data; model " + ("good" if good else "poor (flipped)"), f"The height, h metres, of a {what}, t years after being planted, is modelled by the equation\n\nh² = at + b     0 ≤ t < 25\n\nwhere a and b are constants.\n\nGiven that\n• the height of the {what} was {dec(h1, 2)} m, exactly {t1} year{'s' if t1 > 1 else ''} after being planted\n• the height of the {what} was {dec(h2, 2)} m, exactly {t2} years after being planted\n\n(a) find a complete equation for the model, giving the values of a and b to 3 significant figures.\n\n(4)\n\nGiven that the height of the {what} was {dec(h3, 2)} m, exactly {t3} years after being planted\n\n(b) evaluate the model, giving reasons for your answer.\n\n(2)",
          f"(a) h² = {sf(float(a))}t + {sf(float(b))}; (b) {verdict}", ms(("M1", f"Uses the model with one pair: {dec(h1**2)} = {t1}a + b"), ("A1", f"Two correct equations: {dec(h1**2)} = {t1}a + b and {dec(h2**2)} = {t2}a + b"), ("dM1", "Solves simultaneously"), ("A1", f"h² = {sf(float(a))}t + {sf(float(b))}"), ("M1", f"Substitutes t = {t3} (or h = {dec(h3, 2)}) into their model"), ("A1", f"Compares {hm:.2f} with {dec(h3, 2)} and concludes: {('good' if good else 'not a good')} model")),
          [f"{dec(h1**2)} = {t1}a + b, {dec(h2**2)} = {t2}a + b", f"a = {float(a):.5f}, b = {float(b):.5f}", f"At t = {t3}: h² = {a3_*t3 + b3_:.3f}, h = {hm:.3f}", verdict],
          ["Forgetting to square the heights", "Saying the model is poor because it does not give exactly the right value (examiner report)"], cw="Find; Evaluate"))
    return out
U["Q05_U01"] = dict(type="modelling (simultaneous equations, evaluate a model)", method="Two equations in a, b; solve; test a third data point.", profile={"givens": "2 d.p. heights", "answer": "3 s.f. constants; judgement"}, gen=q05, orig="h² = 2.41t + 1.95; good model")

# Q06 cubic through O with max (m/3, q) and min (m, 0)
Q06P = ((9, 3, 54), (3, 1, 8), (12, 4, 96))
def q06_stem(m, p, q):
    return f"[Figure: the curve C with equation y = f(x), where f(x) is a cubic expression in x, passing through O, with a maximum at ({p}, {q}) and touching the x-axis at ({m}, 0).]\n\nThe curve C\n• passes through the origin\n• has a maximum turning point at ({p}, {q})\n• has a minimum turning point at ({m}, 0)\n\n"
def q06a(): return [sh("new turning points", q06_stem(*pr) + "(a) Write down the set of values of x for which f′(x) < 0\n\n(1)", f"{pr[1]} < x < {pr[0]}", ms(("B1", f"{pr[1]} < x < {pr[0]} oe")), ["f′ < 0 where the curve decreases: between the turning points"], ["Including the end points", "Giving the y values"], cw="Write down") for pr in Q06P]
def q06b(): return [sh("new turning points", q06_stem(*pr) + "The line with equation y = k, where k is a constant, intersects C at only one point.\n\n(b) Find the set of values of k, giving your answer in set notation.\n\n(2)", f"{{k : k < 0}} ∪ {{k : k > {pr[2]}}}", ms(("M1", f"One of k > {pr[2]} or k < 0"), ("A1", f"{{k : k > {pr[2]}}} ∪ {{k : k < 0}}")), ["Horizontal lines above the maximum or below the minimum meet C once"], ["Not using set notation (examiner report)", "Using ∩ instead of ∪"], cw="Find") for pr in Q06P]
def q06c():
    out = []
    for m, p, q in Q06P:
        a = sp.Rational(q, p*(p - m)**2); f = a*x*(x - m)**2; assert sp.solve(sp.diff(f, x), x) == sorted([p, m]) and a != sp.Rational(1, 4)
        out.append(sh("new turning points", q06_stem(m, p, q) + "(c) Find the equation of C. You may leave your answer in factorised form.\n\n(3)", f"y = ({S(a)})x(x − {m})²" if not a.is_integer else f"y = {S(a)}x(x − {m})²",
          ms(("M1", f"Form y = ax(x − {m})²"), ("dM1", f"Substitutes ({p}, {q}) to find a"), ("A1", f"y = ({S(a)})x(x − {m})² oe")),
          [f"Repeated root at x = {m}, root at 0: y = ax(x − {m})²", f"{q} = a × {p} × {(p - m)**2}", f"a = {S(a)}"], [f"Giving y = x(x − {m})² with no stretch factor (examiner report)"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="graphs (gradient sign from a curve)", method="Decreasing between the turning points.", profile={"answer": "interval"}, gen=q06a, orig="2 < x < 6")
U["Q06_U02"] = dict(type="graphs (intersections with y = k)", method="Above the max or below the min.", profile={"answer": "set notation"}, gen=q06b, orig="{k > 8} ∪ {k < 0}")
U["Q06_U03"] = dict(type="algebra (cubic from roots)", method="Repeated root form, scale factor from the maximum.", profile={"answer": "fraction scale factor"}, gen=q06c, orig="y = ¼x(x − 6)²")

# Q07 proof by contradiction; inequality with negative x
def q07a():
    out = []
    for expr, vars_, form, res in (("p²q", "p or q", "(2a + 1)²(2b + 1)", "4a²(2b + 1) + 4a(2b + 1) + 2b + 1 = 2[2a²(2b + 1) + 2a(2b + 1) + b] + 1"), ("pqr", "p, q or r", "(2a + 1)(2b + 1)(2c + 1)", "8abc + 4ab + 4ac + 4bc + 2a + 2b + 2c + 1 = 2(4abc + 2ab + 2ac + 2bc + a + b + c) + 1"), ("p³q", "p or q", "(2a + 1)³(2b + 1)", "(2a + 1)³ = 8a³ + 12a² + 6a + 1 = 2m + 1 is odd, so p³q = (2m + 1)(2b + 1) = 2(2mb + m + b) + 1")):
        out.append(sh("new expression", f"(i) Given that {'p, q and r' if 'r' in expr else 'p and q'} are integers such that\n\n{expr} is even\n\nuse algebra to prove by contradiction that at least one of {vars_} is even.\n\n(3)",
          f"Assume there exist integers such that {expr} is even and {vars_.replace(' or', ' and')} are {'all' if 'r' in expr else 'both'} odd; then {expr} = {form}: {res}, which is odd: contradiction, so at least one of {vars_} is even",
          ms(("B1", f"Sets up the contradiction: assume there exist integers with {expr} even and all of {vars_.replace(' or', ' and')} odd"), ("M1", f"Uses odd forms with different letters, eg {form}, and multiplies out"), ("A1*", "Shows the product is odd (2(...) + 1), states the contradiction and conclusion")),
          ["Assume the negation", "Write each as 2a + 1 with different letters", "Expand to 2(...) + 1: odd", "Contradiction"], ["Not using 'assume' / 'there exists' language (examiner report)", "Using the same letter for different odd numbers (examiner report)"], cw="Prove"))
    return out
def q07b():
    out = []
    for a, k, c in ((1, 11, 5), (1, 15, 7), (3, 21, 2)):
        # (ax + y)² < k x² + y²  ⇒ 2a x y < (k − a²) x²  ⇒ divide by 2a x (<0 if a>0)
        lhs = f"({'' if abs(a) == 1 else abs(a)}x {'+' if a > 0 else '−'} y)²"; coef = sp.Rational(k - a*a, 2*a); assert coef == c and c != 4
        ans = f"y > {'' if c == 1 else ('−' if c == -1 else c)}x".replace("y > −5x", "y > −5x")
        out.append(sh("new inequality", f"(ii) Given that x and y are integers such that\n• x < 0\n• {lhs} < {k}x² + y²\n\nshow that {ans}\n\n(2)", ans,
          ms(("M1", f"Expands and cancels to {2*a}xy < {k - a*a}x²"), ("A1*", f"Divides by {2*a}x, which is {'negative' if a > 0 else 'positive'} since x < 0, {'reversing' if a > 0 else 'keeping'} the inequality: {ans}")),
          [f"{lhs} = {a*a}x² {'+' if a > 0 else '−'} {2*abs(a)}xy + y²", f"{2*a}xy < {k - a*a}x²", f"Divide by {2*a}x ({'< 0' if a > 0 else '> 0'})", ans], ["Not showing where the inequality reverses (examiner report)", "Dividing by x as if it were positive"], cw="Show that"))
    return out
U["Q07_U01"] = dict(type="proof (contradiction, parity)", method="Assume all odd; product odd; contradiction.", profile={"answer": "proof"}, gen=q07a, orig="pq even ⇒ one even")
U["Q07_U02"] = dict(type="proof (inequalities, sign of x)", method="Expand, cancel, divide by a negative (or positive) multiple of x.", profile={"answer": "y > cx"}, gen=q07b, orig="y > 4x")

# Q08 v = (A − Bt) ln(t + 1)
Q08P = (("A cyclist stops at two sets of traffic lights.", "cyclist", 12, F(5, 10), 6), ("A tram stops at two stations.", "tram", 9, F(3, 10), 8), ("A delivery van stops at two junctions.", "van", 8, F(4, 10), 5))
def q08_stem(s, n, A, B):
    return f"[Figure: a speed-time graph, v against t, starting at O and returning to zero at t = T]\n\n{s} The {n} takes T seconds to travel between them.\n\nThe speed of the {n} is modelled by the equation\n\nv = ({A} − {dec(B)}t) ln(t + 1)     0 ≤ t ≤ T\n\nwhere t seconds is the time after the {n} leaves the first stop.\n\n"
def q08vals(A, B, t1):
    T = F(A)/B; it = [float(t1)]
    for _ in range(60): it.append(float(T + 1)/(1 + math.log(it[-1] + 1)) - 1)
    return T, it
def q08a(): return [sh("new model", q08_stem(s, n, A, B) + "According to the model,\n\n(a) find the value of T\n\n(1)", f"T = {q08vals(A, B, t1)[0]}", ms(("B1", f"{q08vals(A, B, t1)[0]}")), ["v = 0 when A − Bt = 0"], ["Giving t = 0"], cw="Find") for s, n, A, B, t1 in Q08P]
def q08b():
    out = []
    for s, n, A, B, t1 in Q08P:
        T, _ = q08vals(A, B, t1); assert T.denominator == 1 and T != 25
        out.append(sh("new model", q08_stem(s, n, A, B) + f"(b) show that the maximum speed of the {n} occurs when\n\nt = {T + 1}/(1 + ln(t + 1)) − 1\n\n(4)", f"t = {T + 1}/(1 + ln(t + 1)) − 1",
          ms(("M1", "Product rule on v"), ("A1", f"dv/dt = −{dec(B)} ln(t + 1) + ({A} − {dec(B)}t)/(t + 1)"), ("dM1", "Sets dv/dt = 0 and rearranges towards the form"), ("A1*", f"t = {T + 1}/(1 + ln(t + 1)) − 1")),
          [f"dv/dt = −{dec(B)} ln(t + 1) + ({A} − {dec(B)}t)/(t + 1) = 0", f"{dec(B)}(t + 1) ln(t + 1) = {dec(B)}({T} − t)", f"(t + 1)(1 + ln(t + 1)) = {T + 1}", f"t = {T + 1}/(1 + ln(t + 1)) − 1"], ["Differentiating ln(t + 1) as 1/t", "Not using the product rule"], cw="Show that"))
    return out
def q08c():
    out = []
    for s, n, A, B, t1 in Q08P:
        T, it = q08vals(A, B, t1); assert abs(it[-1] - it[-2]) < 1e-9 and f"{it[2]:.3f}" != "7.298"
        out.append(sh("new model and start value", q08_stem(s, n, A, B) + f"The maximum speed occurs when t = {T + 1}/(1 + ln(t + 1)) − 1\n\nUsing the iteration formula\n\ntₙ₊₁ = {T + 1}/(1 + ln(tₙ + 1)) − 1\n\nwith t₁ = {t1}\n\n(c) (i) find the value of t₃ to 3 decimal places,\n\n(ii) find, by repeated iteration, the time taken for the {n} to reach maximum speed.\n\n(3)",
          f"(i) t₃ = {it[2]:.3f}; (ii) {it[-1]:.2f} seconds", ms(("M1", f"Uses the iteration formula at least once: t₂ = {it[1]:.4f}"), ("A1", f"t₃ = awrt {it[2]:.3f}"), ("A1", f"awrt {it[-1]:.2f} seconds")),
          [f"t₂ = {it[1]:.5f}", f"t₃ = {it[2]:.5f}", f"Converges to {it[-1]:.4f}"], ["Rounding each iterate", "Stopping too early in (ii)"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="modelling (find the end time)", method="v = 0 at the stop.", profile={"answer": "integer"}, gen=q08a, orig="25")
U["Q08_U02"] = dict(type="differentiation (product rule, rearrange)", method="Product rule; set to 0; rearrange.", profile={"answer": "given iteration form"}, gen=q08b, orig="t = 26/(1 + ln(t + 1)) − 1")
U["Q08_U03"] = dict(type="numerical methods (iteration)", method="Iterate; converge.", profile={"answer": "3 d.p. and 2 d.p."}, gen=q08c, orig="7.298; 7.33")

# Q09 rhombus from vectors
def q09():
    out = []
    for a, b in (((1, 4, -2), (4, -1, 2)), ((3, -2, 6), (2, 6, 3)), ((2, -1, 4), (4, 2, -1))):
        A, Bv = sp.Matrix(a), sp.Matrix(b); assert A.dot(A) == Bv.dot(Bv) and A.cross(Bv) != sp.zeros(3, 1)
        ar = sp.sqrt(A.cross(Bv).dot(A.cross(Bv))); PR = A + Bv; QS = Bv - A
        v = lambda w: " ".join(f"{'' if i == 0 and c >= 0 else ('+ ' if c >= 0 else '− ')}{abs(c) if abs(c) != 1 else ''}{e}" for i, (c, e) in enumerate(zip(w, "ijk")) if c != 0)
        out.append(sh("new vectors", f"[Figure: parallelogram PQRS]\n\nGiven that\n• PQ→ = {v(a)}\n• QR→ = {v(b)}\n\n(a) show that parallelogram PQRS is a rhombus.\n\n(2)\n\n(b) Find the exact area of the rhombus PQRS.\n\n(4)",
          f"(a) |PQ| = |QR| = {srd(sp.sqrt(A.dot(A)))}, so a rhombus; (b) {srd(ar)}", ms(("M1", "Attempts both |PQ| and |QR|"), ("A1", f"Both √{A.dot(A)} with a conclusion"), ("M1", f"Finds both diagonals PR = {v(list(PR))} and QS = {v(list(QS))} (or another key step)"), ("A1", "Both correct"), ("dM1", "Correct method for the area, eg ½ × PR × QS"), ("A1", f"{srd(ar)}")),
          [f"|PQ|² = {A.dot(A)} = |QR|²", f"PR = PQ + QR, QS = QR − PQ", f"Area = ½|PR||QS| = ½√{PR.dot(PR)}√{QS.dot(QS)} = {srd(ar)}"], ["Not knowing that a rhombus has equal sides (examiner report)", "Using |PQ|² as the area"], cw="Show that; Find"))
    return out
U["Q09_U01"] = dict(type="vectors (3D, rhombus area)", method="Equal side lengths; diagonals; area = ½ d₁d₂.", profile={"answer": "exact surd"}, gen=q09, orig="√517")

# Q10 exponential models
Q10P = (("rabbits", "foxes", 30, 150, F(4, 100), 15, 11, 20, 600), ("fish of species A", "fish of species B", 60, 300, F(3, 100), 20, 16, 15, 900), ("ladybirds", "aphids", 25, 180, F(6, 100), 5, 15, 5, 700))
def q10_stem(A, B, k, nA):
    return f"A scientist is studying the numbers of {nA[0]} and {nA[1]} in a nature reserve.\n\nThe number of {nA[0]}, measured in thousands, N₁, is modelled by the equation\n\nN₁ = {A} + {B}e^({dec(k)}t)\n\nwhere t is the number of years from the start of the study.\n\n"
def q10a(): return [sh("new model", q10_stem(A, B, k, (a1, a2)) + "According to the model,\n\n(a) find the number of " + a1 + " at the start of the study,\n\n(1)", f"{A + B} thousand", ms(("B1", f"{A + B} thousand or {(A + B)*1000}", f"Not just {A + B}")), ["Put t = 0"], ["Forgetting the units of thousands"], cw="Find") for a1, a2, A, B, k, t0, R, C, D in Q10P]
def q10b():
    out = []
    for a1, a2, A, B, k, t0, R, C, D in Q10P:
        r = float(B*k)*math.exp(float(k)*t0); assert round(r) == R and abs(r - R) > 0.05
        out.append(sh("new model", q10_stem(A, B, k, (a1, a2)) + f"(b) show that, exactly {t0} years after the start of the study, the number of {a1} was increasing at a rate of approximately {R} thousand per year.\n\n(3)", f"dN₁/dt = {dec(B*k)}e^({dec(k*t0)}) = {r:.2f} ≈ {R} thousand per year",
          ms(("M1", f"Differentiates to the form ke^({dec(k)}t)"), ("M1", f"Substitutes t = {t0} into their derivative"), ("A1*", f"awrt {r:.1f}, which is approximately {R} thousand per year")), [f"dN₁/dt = {dec(B*k)}e^({dec(k)}t)", f"At t = {t0}: {r:.3f}"], ["Substituting into N₁ instead of its derivative", "No conclusion linking to " + str(R) + " thousand (examiner report)"], cw="Show that"))
    return out
def q10c():
    out = []
    for a1, a2, A, B, k, t0, R, C, D in Q10P:
        u = sp.symbols('u', positive=True); sol = [s for s in sp.solve(B*u**2 + (A - C)*u - D, u) if s > 1]; assert len(sol) == 1
        T = float(sp.log(sol[0]))/float(k); assert f"{T:.2f}" != "12.08"
        out.append(sh("new models", q10_stem(A, B, k, (a1, a2)) + f"The number of {a2}, measured in thousands, N₂, is modelled by the equation\n\nN₂ = {C} + {D}e^(−{dec(k)}t)\n\nwhere t is the number of years from the start of the study.\n\nWhen t = T, according to the models, there are an equal number of {a1} and {a2}.\n\n(c) Find the value of T to 2 decimal places.\n\n(4)", f"T = {T:.2f}",
          ms(("M1", f"Sets equal and collects constants: {B}e^({dec(k)}t) {sgn(A - C)} − {D}e^(−{dec(k)}t) = 0"), ("A1", f"Quadratic in e^({dec(k)}t): {B}u² {sgn(A - C, 'u')} − {D} = 0"), ("M1", "Solves for u > 0 and takes logs"), ("A1", f"awrt {T:.2f}")),
          [f"Multiply by e^({dec(k)}t): {B}u² {sgn(A - C, 'u')} − {D} = 0", f"u = {float(sol[0]):.5f}", f"T = ln u / {dec(k)} = {T:.4f}"], ["Taking logs of each term separately (examiner report)", "Not multiplying through by e^(kt)"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="exponential models (initial value)", method="t = 0.", profile={"answer": "integer thousands"}, gen=q10a, orig="265 thousand")
U["Q10_U02"] = dict(type="exponential models (rate of change)", method="Differentiate; substitute.", profile={"answer": "decimal ≈ integer"}, gen=q10b, orig="18.1 ≈ 18")
U["Q10_U03"] = dict(type="exponential models (equal values, quadratic in eᵏᵗ)", method="Multiply by e^(kt); quadratic; logs.", profile={"answer": "2 d.p."}, gen=q10c, orig="12.08")

# Q11 cubic and quadratic curves intersecting
Q11P = ((3, 2, (6, -11), 4), (3, 1, (4, -7), 5), (2, 3, (10, -5), 1))
def q11_vals(a, r, qd, c):
    cub = sp.expand((a*x - r)*(x**2 + qd[0]*x + qd[1])); co = sp.Poly(cub, x).all_coeffs()  # a x³ + p x² + q x + s
    C2 = sp.expand(a*x**3 + c - cub)  # quadratic
    roots = [s for s in sp.solve(x**2 + qd[0]*x + qd[1], x) if s.is_real and s > 0]; return cub, C2, roots
def q11_stem(a, r, qd, c):
    cub, C2, roots = q11_vals(a, r, qd, c); p = sp.Poly(C2, x).all_coeffs()
    return f"[Figure: part of the curve C₁ and part of the curve C₂ for x > 0]\n\nFigure shows part of the curve C₁ with equation\n\ny = {a}x³ + {c}     x > 0\n\nand part of the curve C₂ with equation\n\ny = {p[1]}x − {-p[0]}x² {sgn(p[2])}     x > 0\n\n", C2, cub, roots
def q11a():
    out = []
    for prm in Q11P:
        st, C2, cub, roots = q11_stem(*prm); a, r, qd, c = prm; x0 = sp.Rational(r, a); y0 = a*x0**3 + c; assert y0 == C2.subs(x, x0) and x0 != sp.Rational(1, 2)
        out.append(sh("new curves", st + f"(a) Verify that the curves intersect at x = {S(x0)}\n\n(2)", f"Both give y = {S(y0)} at x = {S(x0)}", ms(("M1", f"Substitutes x = {S(x0)} into both equations"), ("A1*", f"Both y = {S(y0)} and a conclusion")), ["Substitute into both", "Same y value"], ["Only substituting into one curve"], cw="Verify"))
    return out
def q11b():
    out = []
    for prm in Q11P:
        st, C2, cub, roots = q11_stem(*prm); a, r, qd, c = prm; x0 = sp.Rational(r, a); assert len(roots) == 1
        cc = sp.Poly(cub, x).all_coeffs()
        out.append(sh("new curves", st + f"The curves intersect at x = {S(x0)} and intersect again at the point P\n\n(b) Using algebra and showing all stages of working, find the exact x coordinate of P\n\n(5)", f"x = {srd(roots[0])}",
          ms(("M1", f"Sets equal: {cc[0]}x³ {sgn(cc[1], 'x²')} {sgn(cc[2], 'x')} {sgn(cc[3])} = 0"), ("dM1", f"Uses ({a}x − {r}) as a factor and divides"), ("A1", f"({a}x − {r})(x² {sgn(qd[0], 'x')} {sgn(qd[1])})"), ("M1", "Solves the quadratic"), ("A1", f"x = {srd(roots[0])} only")),
          [f"Cubic: {S(cub)} = 0", f"Factor: ({a}x − {r})(x² {sgn(qd[0], 'x')} {sgn(qd[1])})", f"x = {srd(roots[0])} (other root negative)"], ["Giving a decimal instead of the exact answer (examiner report)", "Using a calculator to solve the cubic (examiner report)", "Including the negative root"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="algebra (verify intersection)", method="Substitute into both curves.", profile={"answer": "fraction x"}, gen=q11a, orig="x = 1/2")
U["Q11_U02"] = dict(type="algebra (cubic factorising, exact root)", method="Cubic = 0; known factor; quadratic formula.", profile={"answer": "a + √b"}, gen=q11b, orig="−4 + √33")

# Q12 integration by parts x^n ln x
def q12():
    out = []
    for n, m in ((4, 1), (2, 3), (5, 2)):
        val = sp.integrate(x**n*sp.log(x), (x, 1, sp.exp(m))); val = sp.expand(sp.simplify(val)); a_ = val.coeff(sp.exp(m*(n + 1))); b_ = val - a_*sp.exp(m*(n + 1))
        assert a_.is_rational and b_.is_rational and (n, m) != (3, 2)
        up = "e" if m == 1 else f"e^{m}"
        out.append(sh("new power and limit", f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\nShow that\n\n∫ from 1 to {up} of x^{n} ln x dx = ae^{m*(n + 1)} + b\n\nwhere a and b are rational constants to be found.\n\n(5)",
          f"a = {S(a_)}, b = {S(b_)}", ms(("M1", "Integration by parts the right way round"), ("M1", f"∫ x^{n}/{n + 1} dx = x^{n + 1}/{(n + 1)**2}"), ("A1", f"(x^{n + 1}/{n + 1}) ln x − x^{n + 1}/{(n + 1)**2}"), ("M1", f"Substitutes 1 and {up} and subtracts, using ln {up} = {m} and ln 1 = 0"), ("A1", f"{S(a_)}e^{m*(n + 1)} + {S(b_)}")),
          [f"u = ln x, dv = x^{n}", f"= [x^{n + 1} ln x/{n + 1} − x^{n + 1}/{(n + 1)**2}] from 1 to {up}", f"= {S(a_)}e^{m*(n + 1)} + {S(b_)}"], ["Integrating by parts the wrong way round", "Forgetting the lower limit term", f"ln {up} ≠ {m}"], cw="Show that"))
    return out
U["Q12_U01"] = dict(type="integration (by parts with ln x)", method="u = ln x; limits with ln eᵐ = m.", profile={"answer": "rational a and b"}, gen=q12, orig="a = 7/16, b = 1/16")

# Q13 arithmetic series
SKIP["Q13_U01"] = "Bookwork proof of the arithmetic series formula Sₙ = n/2[2a + (n − 1)d]: there is nothing to change except the letters, so a shadow would be the same question."
Q13P = (("Maya", "a bike", 6, F(4, 10), 44, (11, 20)), ("Josh", "a games console", 5, F(25, 100), 50, (16, 25)), ("Freya", "a camera", 9, F(6, 10), 63, (10, 21)))
def q13_stem(nm, item, a, d, S_):
    return f"{nm} saves money over a number of weeks to buy {item} that costs £{S_}\n\n{nm.split()[0]} saves £{dec(a, 2)} in week 1, £{dec(a - d, 2)} in week 2, £{dec(a - 2*d, 2)} in week 3 and so on, so that the weekly amounts form an arithmetic sequence.\n\nGiven that {nm} takes n weeks to save exactly £{S_}\n\n"
def q13eq(a, d, S_, r):
    s, p = r[0] + r[1], r[0]*r[1]; assert F(2*a + d)/d == s and F(2*S_)/d == p; return f"n² − {s}n + {p} = 0"
def q13a():
    out = []
    for nm, item, a, d, S_, r in Q13P:
        eq = q13eq(a, d, S_, r)
        out.append(sh("new savings plan", q13_stem(nm, item, a, d, S_) + f"(a) show that\n\n{eq}\n\n(2)", eq, ms(("M1", f"{S_} = (n/2)[2 × {dec(a)} + (n − 1)(−{dec(d)})] oe"), ("A1*", eq)), [f"{S_} = (n/2)({dec(2*a)} − {dec(d)}(n − 1))", f"Multiply out and rearrange: {eq}"], ["Using d = +" + dec(d), "Poor bracketing of (n − 1)d (examiner report)"], cw="Show that"))
    return out
def q13bc():
    out = []
    for nm, item, a, d, S_, r in Q13P:
        eq = q13eq(a, d, S_, r)
        out.append(sh("new savings plan", q13_stem(nm, item, a, d, S_) + f"so that {eq}\n\n(b) Solve the equation\n\n{eq}\n\n(1)\n\n(c) Hence state the number of weeks {nm} takes to save enough money to buy {item}, giving a brief reason for your answer.\n\n(1)", f"(b) n = {r[0]}, {r[1]}; (c) {r[0]} weeks: the total first reaches £{S_} after {r[0]} weeks (the larger root means the sum returns to £{S_} only after negative weekly amounts)",
          ms(("B1", f"n = {r[0]}, {r[1]}"), ("B1", f"{r[0]} weeks with a reason, eg {nm} reaches £{S_} first at {r[0]} weeks / amounts become negative after week {int(a/d) + 1}")), [f"(n − {r[0]})(n − {r[1]}) = 0", f"Choose {r[0]}"], [f"Choosing {r[1]}", "No reason"], cw="Solve; State"))
    return out
U["Q13_U02"] = dict(type="sequences (arithmetic series equation)", method="Sₙ formula with negative d; rearrange.", profile={"givens": "money to 2 d.p.", "answer": "integer quadratic"}, gen=q13a, orig="n² − 26n + 160 = 0")
U["Q13_U03"] = dict(type="sequences (interpret roots)", method="Solve; choose the root that fits.", profile={"answer": "two integers; choose the smaller"}, gen=q13bc, orig="10, 16; 10 weeks")

# Q14 trig identity tan x = k√3; solve with substitution
def q14_find():
    res = []
    for p in (2, 3, 4):
        for al in (60, 30, -30, -60):
            for be in (30, 60, -30, -60, 0):
                s_, c_ = sp.symbols('s c'); A = sp.rad = None
                lhs = p*(s_*sp.cos(sp.pi*al/180) - c_*sp.sin(sp.pi*al/180)); rhs = c_*sp.cos(sp.pi*be/180) + s_*sp.sin(sp.pi*be/180)
                e = sp.expand(lhs - rhs); cs, cc = e.coeff(s_), e.coeff(c_)
                if cs == 0: continue
                tv = sp.nsimplify(sp.simplify(-cc/cs)); res.append((p, al, be, tv))
    return res
Q14P = ((3, 60, 30), (4, 60, 30), (5, 60, 30))
def q14_t(p, al, be):
    s_, c_ = sp.symbols('s c'); lhs = p*(s_*sp.cos(sp.pi*al/180) - c_*sp.sin(sp.pi*al/180)); rhs = c_*sp.cos(sp.pi*be/180) + s_*sp.sin(sp.pi*be/180)
    e = sp.expand(lhs - rhs); return sp.radsimp(sp.nsimplify(-e.coeff(c_)/e.coeff(s_)))
def ang(a, v="x"): return f"{v} {'−' if a > 0 else '+'} {abs(a)}°" if a else v
def q14a():
    out = []
    for p, al, be in Q14P:
        tv = q14_t(p, al, be); assert tv != 3*sp.sqrt(3) and tv.has(sp.sqrt(3))
        out.append(sh("new equation", f"In this question you must show all stages of your working.\nSolutions relying entirely on calculator technology are not acceptable.\n\n(a) Given that\n\n{p} sin({ang(al)}) = cos({ang(be)})\n\nshow that\n\ntan x = {srd(tv)}\n\n(4)", f"tan x = {srd(tv)}",
          ms(("M1", "Uses both compound angle expansions"), ("A1", f"{p}(sin x cos {abs(al)}° {'−' if al > 0 else '+'} cos x sin {abs(al)}°) = cos x cos {abs(be)}° {'+' if be > 0 else '−'} sin x sin {abs(be)}°" if be else f"{p}(sin x cos {abs(al)}° {'−' if al > 0 else '+'} cos x sin {abs(al)}°) = cos x"), ("M1", "Uses exact values and collects sin x and cos x terms"), ("A1*", f"tan x = {srd(tv)}")),
          ["Expand both sides", "Exact values of sin and cos of 30°, 60°", "Divide by cos x", f"tan x = {srd(tv)}"], ["Sign errors in the expansions", "Not showing enough working for a given answer"], cw="Show that"))
    return out
def q14b():
    out = []
    for p, al, be in Q14P:
        tv = q14_t(p, al, be); base = math.degrees(math.atan(float(tv)))
        # (b): p sin 2θ = cos(2θ + al − be) with x = 2θ + al
        sh_ = al - be; sols = sorted({round((base + 180*n - al)/2, 6) for n in range(-4, 5) if 0 <= (base + 180*n - al)/2 < 180})
        assert len(sols) == 2 and [f"{s:.1f}" for s in sols] != ["9.6", "99.6"]
        rhs = f"cos(2θ {'+' if sh_ > 0 else '−'} {abs(sh_)}°)" if sh_ else "cos 2θ"
        out.append(sh("new equation", f"Given that {p} sin({ang(al)}) = cos({ang(be)}) gives tan x = {srd(tv)}\n\n(b) Hence or otherwise solve, for 0 ≤ θ < 180°\n\n{p} sin 2θ = {rhs}\n\ngiving your answers to one decimal place.\n\n(4)",
          f"θ = {sols[0]:.1f}°, {sols[1]:.1f}°", ms(("B1", f"Deduces x = 2θ {'+' if al > 0 else '−'} {abs(al)}°" if al else "x = 2θ"), ("M1", f"tan(2θ {'+' if al > 0 else '−'} {abs(al)}°) = {srd(tv)} ⇒ 2θ {'+' if al > 0 else '−'} {abs(al)}° = {base:.1f}° (+180n)"), ("dM1", "Correct method for one value of θ"), ("A1", f"θ = awrt {sols[0]:.1f}°, {sols[1]:.1f}° only")),
          [f"Let x = 2θ {'+' if al > 0 else '−'} {abs(al)}°", f"tan x = {srd(tv)}: x = {base:.2f}° + 180n", f"θ = (x {'−' if al > 0 else '+'} {abs(al)}°)/2", f"θ = {sols[0]:.2f}, {sols[1]:.2f}"], ["Missing the second solution", "Wrong order: halving before subtracting"], cw="Solve"))
    return out
U["Q14_U01"] = dict(type="trigonometry (compound angles, show tan x)", method="Expand, exact values, divide by cos x.", profile={"answer": "k√3"}, gen=q14a, orig="tan x = 3√3")
U["Q14_U02"] = dict(type="trigonometry (solve using a substitution)", method="x = 2θ + c; solve tan; two solutions.", profile={"answer": "two angles to 1 d.p."}, gen=q14b, orig="9.6°, 99.6°")

# Q15 sector prism surface area
Q15P = ((F(12, 10), 300, "A company makes chocolate bars."), (F(5, 10), 150, "A company makes cheese portions."), (F(15, 10), 270, "A company makes wooden door wedges."))
def q15_stem(ph, V, ctx):
    return f"[Figure: a prism whose cross-section ABC is a sector of a circle, centre A, radius r cm, angle BAC = {dec(ph)} radians; edges AD, BE and CF of length h cm]\n\n{ctx}\n\nEach one is modelled so that\n• face ABC is a sector of a circle with radius r cm and centre A\n• angle BAC = {dec(ph)} radians\n• faces ABC and DEF are congruent\n• edges AD, CF and BE are perpendicular to faces ABC and DEF\n• edges AD, CF and BE have length h cm\n\n"
def q15a():
    out = []
    for ph, V, ctx in Q15P:
        K = 2*V*(2 + ph)/ph; assert K.denominator == 1 and K != 1680
        out.append(sh("new angle and volume", q15_stem(ph, V, ctx) + f"Given that the volume is {V} cm³\n\n(a) show that the surface area, S cm², is given by\n\nS = {dec(ph)}r² + {K}/r\n\nmaking your method clear.\n\n(4)", f"S = {dec(ph)}r² + {K}/r",
          ms(("M1", f"Uses volume: ½r² × {dec(ph)} × h = {V}"), ("A1", f"h = {fs(2*V/ph)}/r² oe"), ("dM1", f"Substitutes into S = 2 × ½r²({dec(ph)}) + (2r + {dec(ph)}r)h"), ("A1*", f"S = {dec(ph)}r² + {K}/r")),
          [f"h = {fs(2*V/ph)}/r²", f"S = {dec(ph)}r² + {dec(2 + ph)}r × {fs(2*V/ph)}/r²", f"S = {dec(ph)}r² + {K}/r"], ["Using a sphere or cylinder volume (examiner report)", "Missing the curved face or one rectangular face"], cw="Show that"))
    return out
def q15bc():
    out = []
    for ph, V, ctx in Q15P:
        K = 2*V*(2 + ph)/ph; r3 = K/(2*ph); r = float(r3)**(1/3); d2 = 2*float(ph) + 2*float(K)/r**3; assert r > 0 and sf(r) != "10.2"
        out.append(sh("new angle and volume", q15_stem(ph, V, ctx) + f"The surface area, S cm², is given by S = {dec(ph)}r² + {K}/r\n\nUsing algebraic differentiation,\n\n(b) find the value of r for which S has a stationary point.\n\n(4)\n\n(c) Prove, by further differentiation, that this value of r gives the minimum surface area.\n\n(2)",
          f"(b) r = ∛({fs(r3)}) = {sf(r)}; (c) d²S/dr² = {dec(2*ph)} + {2*K}/r³ = {d2:.2f} > 0 so minimum",
          ms(("M1", "Derivative of the form pr ± q/r²"), ("A1", f"dS/dr = {dec(2*ph)}r − {K}/r²"), ("dM1", f"Sets = 0: r³ = {fs(r3)}"), ("A1", f"r = awrt {sf(r)}"), ("M1", f"d²S/dr² = {dec(2*ph)} + {2*K}/r³ and substitutes their r"), ("A1", f"States > 0 (eg {d2:.2f}) so a minimum")),
          [f"dS/dr = {dec(2*ph)}r − {K}r⁻²", f"r³ = {fs(r3)}", f"r = {r:.4f}", f"S'' = {d2:.3f} > 0"], ["Sign error differentiating 1/r", "Not substituting r into S''"], cw="Find; Prove"))
    return out
U["Q15_U01"] = dict(type="modelling (surface area of a sector prism)", method="Volume gives h; substitute into S.", profile={"givens": "decimal angle, integer volume", "answer": "integer coefficient"}, gen=q15a, orig="S = 0.8r² + 1680/r")
U["Q15_U02"] = dict(type="differentiation (optimisation)", method="S′ = 0; S″ > 0.", profile={"answer": "3 s.f. r"}, gen=q15bc, orig="r = 10.2")

# Q16 parametric area
def q16():
    out = []
    for a, b, c, X in ((4, 3, 6, 3), (12, 1, 4, 3), (6, 4, 2, 3)):
        t0 = sp.asin(sp.sqrt(sp.Rational(X, a))); y = b*sp.sin(2*t) + c*sp.sin(t); integrand = sp.expand(y*sp.diff(a*sp.sin(t)**2, t))
        A_ = sp.nsimplify(sp.simplify(sp.integrate(integrand, (t, 0, t0)))); p, q, r = sp.Rational(a*b, 2), sp.Rational(a*b, 2), 2*a*c
        chk = sp.simplify(sp.integrate(p - q*sp.cos(4*t) + r*sp.sin(t)**2*sp.cos(t), (t, 0, t0)) - A_); assert chk == 0 and A_ != 2*sp.pi + 4*sp.sqrt(2)
        Atxt = srd(sp.expand(A_)).replace('pi', 'π')
        out.append(sh("new curve and boundary", f"[Figure: the curve C for 0 ≤ t ≤ π/2 and the shaded region R between C, the x-axis and the line x = {X}]\n\nThe curve C has parametric equations\n\nx = {a} sin² t     y = {b if b != 1 else ''} sin 2t + {c} sin t     0 ≤ t ≤ π/2\n\nThe region R is bounded by C, the x-axis and the line with equation x = {X}\n\n(a) Show that the area of R is given by\n\n∫ from 0 to α of ({S(p)} − {S(q)} cos 4t + {r} sin² t cos t) dt\n\nwhere α is a constant to be found.\n\n(5)\n\n(b) Hence, using algebraic integration, find the exact area of R.\n\n(4)".replace("y = 1 sin", "y = sin").replace("  sin", " sin"),
          f"(a) α = {S(t0).replace('pi', 'π')}; (b) {Atxt}", ms(("M1", f"y dx/dt = ({b} sin 2t + {c} sin t) × {2*a} sin t cos t, using sin 2t = 2 sin t cos t"), ("A1", "Correct expanded integrand"), ("M1", "Uses cos 4t = 1 − 2 sin² 2t"), ("A1*", f"{S(p)} − {S(q)} cos 4t + {r} sin² t cos t"), ("B1", f"α = {S(t0).replace('pi', 'π')}"),
             ("M1", "Integrates the trig terms correctly in form"), ("A1", f"{S(p)}t − {S(q/4)} sin 4t + {S(sp.Rational(r, 3))} sin³ t"), ("M1", f"Uses limits 0 and {S(t0).replace('pi', 'π')}"), ("A1", f"{Atxt} cso")),
          [f"dx/dt = {2*a} sin t cos t", "y dx/dt expanded and converted", f"x = {X} ⇒ sin² t = {S(sp.Rational(X, a))} ⇒ t = {S(t0).replace('pi', 'π')}", f"Area = {Atxt}"], ["Trying to convert to a Cartesian equation (examiner report)", "Failing to integrate sin² t cos t to sin³ t/3 (examiner report)", "Wrong t limits"], cw="Show that; Find"))
    return out
U["Q16_U01"] = dict(type="integration (parametric area)", method="∫ y dx/dt dt with double angle identities; limits in t.", profile={"answer": "exact π and surd"}, gen=q16, orig="2π + 4√2")

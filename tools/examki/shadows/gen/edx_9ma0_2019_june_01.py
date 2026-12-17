"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2019 Paper 1 (Pure 1). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2019_JUNE_01"
U = {}; SKIP = {}

# Q01 factor theorem with a parameter
Q01P = ((2, 1, -7, 4, 4), (3, 1, -7, 1, 2), (2, 1, -5, 2, 4))   # f = p x³ + q a x² + r x + s a, factor (x + t)
def q01():
    out = []
    A = sp.symbols('a')
    for p, q, r, s, t in Q01P:
        f = p * x**3 + q * A * x**2 + r * x + s * A; sol = sp.solve(f.subs(x, -t), A); a = sol[0]
        assert a.is_integer and a > 0 and a != 3
        fs_ = f"{p}x³ {sgn(q)} {abs(q) if abs(q) != 1 else ''}ax² {sgn(r)} {abs(r)}x {sgn(s)} {abs(s) if abs(s) != 1 else ''}a"
        lin = sp.expand(f.subs(x, -t))
        out.append(sh("new cubic and factor", f"f(x) = {fs_}\n\nGiven that (x + {t}) is a factor of f(x), find the value of the constant a.\n\n(3)", f"a = {a}",
          ms(("M1", f"Uses f(−{t}) = 0 (factor theorem): {p}(−{t})³ + {q}a(−{t})² + {r}(−{t}) + {s}a = 0"), ("M1", f"Solves the linear equation {pe(lin)} = 0 to get a = ..."), ("A1", f"a = {a} cso")),
          [f"f(−{t}) = 0", f"{pe(lin)} = 0", f"a = {a}"], ["Using f(" + str(t) + ") instead of f(−" + str(t) + ")", "Sign errors with the cube"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="algebra (factor theorem)", method="f(−t) = 0, solve the linear equation.", profile={"answer": "positive integer"}, gen=q01, orig="a = 3")

# Q02 cos x = kx + c, small root
Q02P = ((3, F(0)), (4, F(1, 2)), (5, F(1, 4)))
def q02_eq(k, c): return f"cos x − {k}x{'' if c == 0 else ' − ' + fs(c)} = 0"
def q02a():
    out = []
    for k, c in Q02P:
        out.append(sh("new equation", f"[Figure 1: plot of part of the curve y = cos x, x in radians]\n\nFigure 1 shows a plot of part of the curve with equation y = cos x where x is measured in radians.\n\n(a) Use the graph to show why the equation\n\n{q02_eq(k, c)}\n\nhas only one real root, giving a reason for your answer.\n\n(2)", f"Draw y = {k}x{'' if c == 0 else ' + ' + fs(c)}: it meets y = cos x exactly once, so there is only one root",
          ms(("M1", f"Draws the straight line y = {k}x{'' if c == 0 else ' + ' + fs(c)} on the diagram"), ("A1", "States there is only one intersection, so only one (real) root")), [f"Rearrange to cos x = {k}x{'' if c == 0 else ' + ' + fs(c)}", "Count intersections"], ["Line with the wrong gradient or intercept", "No reason given"], cw="Show that",
          figures=[{"type": "graph", "curves": ["y = cos x"], "x_range": [-2 * math.pi, 2 * math.pi]}]))
    return out
def q02b():
    out = []
    for k, c in Q02P:
        disc = 4 * k * k + 8 * (1 - c); root = (-2 * k + math.sqrt(disc)) / 2
        # x² + 2kx − 2(1 − c) = 0
        cc = 2 * (1 - c); exact = sp.nsimplify(-k + sp.sqrt(k * k + cc))
        X = root
        for _ in range(50): X = X - (math.cos(X) - k * X - float(c)) / (-math.sin(X) - k)
        assert abs(X - root) < 0.01 and abs(root * 1000 % 1 - 0.5) > 0.05
        out.append(sh("new equation", f"The equation {q02_eq(k, c)} has only one real root, α, where x is measured in radians.\n\nGiven that α is small,\n\n(b) use the small angle approximation for cos x to estimate the value of α to 3 decimal places.\n\n(3)", f"α ≈ {root:.3f}",
          ms(("M1", f"Uses cos x ≈ 1 − x²/2: 1 − x²/2 − {k}x{'' if c == 0 else ' − ' + fs(c)} = 0"), ("dM1", f"Solves their quadratic x² + {2*k}x − {fs(cc)} = 0"), ("A1", f"awrt {root:.3f} (accept {pe(exact)})")),
          [f"1 − x²/2 − {k}x{'' if c == 0 else ' − ' + fs(c)} = 0", f"x² + {2*k}x − {fs(cc)} = 0", f"x = {pe(exact)} ≈ {root:.3f}"], ["Using cos x ≈ 1 − x", "Choosing the negative root"], cw="Estimate"))
    return out
U["Q02_U01"] = dict(type="functions (roots from graphs)", method="Rearrange and draw the line; count intersections.", profile={"answer": "one root, reason"}, gen=q02a, orig="draw y = 2x + ½")
U["Q02_U02"] = dict(type="trigonometry (small angle approximation)", method="cos x ≈ 1 − x²/2, solve the quadratic.", profile={"answer": "3 d.p."}, gen=q02b, orig="0.236")

# Q03 y = (p x² + 2pr x)/(x + r)²
Q03P = ((3, 2), (2, 3), (6, -1))
def q03():
    out = []
    for p, r in Q03P:
        yy = (p * x**2 + 2 * p * r * x) / (x + r)**2; d = sp.factor(sp.diff(yy, x)); A = 2 * p * r * r
        assert sp.simplify(d - A / (x + r)**3) == 0
        den = f"(x {sgn(r)} {abs(r)})"
        out.append(sh("new function", f"y = ({p}x² {sgn(2*p*r)} {abs(2*p*r)}x)/{den}²,   x ≠ {-r}\n\n(a) Show that dy/dx = A/{den}ⁿ where A and n are constants to be found.\n\n(4)\n\n(b) Hence deduce the range of values for x for which dy/dx < 0\n\n(1)", f"(a) A = {A}, n = 3; (b) x < {-r}",
          ms(("M1", "(a) Correct method to differentiate: quotient rule, or writes y = " + f"{p} − {p*r*r}/{den}² and uses the chain rule"), ("M1", f"(a) Simplifies by cancelling a factor of {den}"), ("A1", f"(a) dy/dx = {A}/{den}³"), ("B1ft", f"(a) A = {A} and n = 3 stated"),
             ("B1ft", f"(b) x < {-r}")),
          [f"y = {p} − {p*r*r}/{den}²", f"dy/dx = {A}/{den}³", f"Negative when {den}³ < 0, ie x < {-r}"], ["Not cancelling the common factor", f"Giving x > {-r}", "Squaring errors in the quotient rule"]))
    return out
U["Q03_U01"] = dict(type="calculus (quotient rule, sign of the derivative)", method="Differentiate and simplify; sign of a cubed term.", profile={"answer": "integers A, n; inequality"}, gen=q03, orig="A = 10, n = 3; x < −1")

# Q04 1/√(N − x) expansion and choosing x
Q04P = ((9, 3, (6, -18, -3)), (16, 2, (8, -34, -2)), (25, 5, (5, -55, -20)))
def q04_coeffs(N):
    s = int(math.isqrt(N)); return F(1, s), F(1, 2 * s * N), F(3, 8 * s * N * N)
def q04a():
    out = []
    for N, k, xs in Q04P:
        c0, c1, c2 = q04_coeffs(N)
        out.append(sh("new expansion", f"(a) Find the first three terms, in ascending powers of x, of the binomial expansion of\n\n1/√({N} − x)\n\ngiving each coefficient in its simplest form.\n\n(4)", f"{fs(c0)} + ({fs(c1)})x + ({fs(c2)})x²",
          ms(("B1", f"Takes out {N}^(−1/2) = {fs(c0)}: {fs(c0)}(1 − x/{N})^(−1/2)"), ("M1", "Binomial form 1 + (−½)(−x/N) + (−½)(−3/2)/2! (−x/N)²".replace('N', str(N))), ("A1", "Two correct terms"), ("A1", f"{fs(c0)} + ({fs(c1)})x + ({fs(c2)})x²")),
          [f"{fs(c0)}(1 − x/{N})^(−½)", f"= {fs(c0)}(1 + x/{2*N} + {fs(F(3, 8*N*N))}x²)", f"{fs(c0)} + ({fs(c1)})x + ({fs(c2)})x²"], ["Taking out N^(1/2) instead of N^(−1/2)", "Sign errors with (−x)"], cw="Find"))
    return out
def q04b():
    out = []
    for N, k, xs in Q04P:
        s = int(math.isqrt(N)); lines = []
        for xv in xs:
            v = sp.sqrt(sp.Rational(1, N - xv)); lines.append(f"• x = {xv} because 1/√({N} − x) = 1/√{N - xv} = {pe(sp.radsimp(v))}")
        bad = [xv for xv in xs if abs(xv) >= N][0]; good = min([xv for xv in xs if abs(xv) < N], key=abs)
        out.append(sh("new expansion", f"The binomial expansion of 1/√({N} − x), in ascending powers of x, can be used to find an approximation to √{k}\n\nPossible values of x that could be substituted into this expansion are:\n\n" + "\n".join(lines) + f"\n\n(b) Without evaluating your expansion,\n(i) state, giving a reason, which of the three values of x should not be used\n(ii) state, giving a reason, which of the three values of x would lead to the most accurate approximation to √{k}\n\n(2)",
          f"(i) x = {bad}: the expansion is only valid for |x| < {N}; (ii) x = {good}: it is the smallest |x|, so the terms decrease fastest",
          ms(("B1", f"(i) x = {bad}, as the expansion is only valid for |x| < {N}"), ("B1", f"(ii) x = {good}, as it is the value closest to 0 (smallest |x|)")), [f"Validity |x| < {N}", "Smaller |x| gives faster convergence"], ["Choosing the value with the simplest surd", "Not giving reasons"], cw="State"))
    return out
U["Q04_U01"] = dict(type="algebra (binomial expansion, negative fractional power)", method="Take out N^(−½); expand (1 − x/N)^(−½).", profile={"answer": "fractions"}, gen=q04a, orig="1/2 + x/16 + 3x²/256")
U["Q04_U02"] = dict(type="algebra (validity and accuracy of expansions)", method="|x| < N for validity; smallest |x| for accuracy.", profile={"answer": "choice with reasons"}, gen=q04b, orig="(i) x = −14; (ii) x = −1/2")

# Q05 completing the square, sketch, translation, range of reciprocal
Q05P = ((3, 2, 5, 3, -2, 3, 20), (2, -2, 3, -3, 2, 1, 15), (4, 1, 3, 3, 1, 3, 18))   # f = a(x + b)² + c ; translation (h, k); g uses p; h(x) = K/f
def q05_info(a, b, c, h, k, p, K):
    f = sp.expand(a * (x + b)**2 + c); m = 2 * a * p - 2 * a * (h - b); n = a * (h - b)**2 + c + k - a * p * p
    g = a * (x - p)**2 + m * x + n; assert sp.expand(g - (a * (x + b - h)**2 + c + k)) == 0 and c > 0 and a > 0
    co = [int(v) for v in sp.Poly(f, x).all_coeffs()]
    return co, m, n, F(K, c)
def q05ab():
    out = []
    for a, b, c, h, k, p, K in Q05P:
        co, m, n, mx = q05_info(a, b, c, h, k, p, K)
        out.append(sh("new quadratic", f"f(x) = {poly(co)},   x ∈ ℝ\n\n(a) Write f(x) in the form a(x + b)² + c, where a, b and c are integers to be found.\n\n(3)\n\n(b) Sketch the curve with equation y = f(x) showing any points of intersection with the coordinate axes and the coordinates of any turning point.\n\n(3)",
          f"(a) {a}(x {sgn(b)} {abs(b)})² + {c}; (b) U shape, y-intercept (0, {co[2]}), minimum ({-b}, {c}), no x-intercepts",
          ms(("B1", f"(a) a = {a}"), ("M1", f"(a) Attempts to complete the square: {a}(x {sgn(b)} {abs(b)})² ± ..."), ("A1", f"(a) {a}(x {sgn(b)} {abs(b)})² + {c}"),
             ("B1", "(b) U-shaped curve"), ("B1", f"(b) y-intercept at (0, {co[2]}) and does not cross the x-axis"), ("B1ft", f"(b) Minimum at ({-b}, {c})")),
          [f"Factor {a} from the x terms", f"Vertex ({-b}, {c})", f"y-intercept {co[2]}"], ["Not multiplying the b² term by a", "Drawing the curve crossing the x-axis"], figures=[{"type": "graph_sketch", "function": f"y = {poly(co)}"}]))
    return out
def q05c():
    out = []
    for a, b, c, h, k, p, K in Q05P:
        co, m, n, mx = q05_info(a, b, c, h, k, p, K)
        gs = f"{a}(x − {p})² {sgn(m)} {abs(m)}x {sgn(n)} {abs(n)}"
        out.append(sh("new quadratic", f"f(x) = {poly(co)},   x ∈ ℝ\n\n(c) (i) Describe fully the transformation that maps the curve with equation y = f(x) onto the curve with equation y = g(x) where\n\ng(x) = {gs},   x ∈ ℝ\n\n(ii) Find the range of the function\n\nh(x) = {K}/({poly(co)}),   x ∈ ℝ\n\n(4)",
          f"(i) Translation by vector ({h}, {k}); (ii) 0 < h(x) ≤ {fs(mx)}",
          ms(("M1", f"(c)(i) Writes g(x) = {a}(x {sgn(b - h)} {abs(b - h)})² + {c + k} or deduces a translation with one correct aspect"), ("A1", f"(c)(i) Translation by ({h}, {k})"), ("M1", f"(c)(ii) Uses the minimum of f, {c}, to find the maximum of h: {K}/{c}"), ("A1ft", f"(c)(ii) 0 < h(x) ≤ {fs(mx)}")),
          [f"g(x) = {a}(x {sgn(b - h)} {abs(b - h)})² + {c + k}", f"Vertex moves from ({-b}, {c}) to ({h - b}, {c + k})", f"h max = {K}/{c} = {fs(mx)}; h > 0"], ["Describing two transformations", "Including 0 in the range", "Wrong signs in the vector"]))
    return out
U["Q05_U01"] = dict(type="algebra (completing the square, sketching)", method="Complete the square; vertex and intercept.", profile={"answer": "integers"}, gen=q05ab, orig="2(x + 1)² + 7")
U["Q05_U02"] = dict(type="functions (transformations, range)", method="Complete the square for g; max of reciprocal at the vertex.", profile={"answer": "vector; 0 < h ≤ value"}, gen=q05c, orig="translation (2, −4); 0 < h ≤ 3")

# Q06 a sin 2θ = b tan θ; shifted version
Q06P = ((3, 4, 40), (7, 10, 35), (4, 5, 45))
def q06():
    out = []
    for a, b, s in Q06P:
        cc = F(b, 2 * a); assert cc < 1; ang = math.degrees(math.acos(math.sqrt(cc)))
        sols = sorted([-180, 0, 180, ang, -ang, 180 - ang, ang - 180])
        cands = sorted(v + s for v in sols if v + s > 0.05); xs = cands[0]; assert abs(xs * 10 % 1 - 0.5) > 0.05 and abs(ang * 10 % 1 - 0.5) > 0.05
        out.append(sh("new coefficients and shift", f"(a) Solve, for −180° ≤ θ ≤ 180°, the equation\n\n{a} sin 2θ = {b} tan θ\n\ngiving your answers, where necessary, to one decimal place.\n[Solutions based entirely on graphical or numerical methods are not acceptable.]\n\n(6)\n\n(b) Deduce the smallest positive solution to the equation\n\n{a} sin (2x − {2*s}°) = {b} tan (x − {s}°)\n\n(2)",
          f"(a) θ = −180°, 0°, 180°, ±{ang:.1f}°, ±{180-ang:.1f}°; (b) x = {xs:.1f}°",
          ms(("M1", "(a) Uses sin 2θ = 2 sin θ cos θ and tan θ = sin θ/cos θ"), ("M1", f"(a) Reaches sin θ = 0 or cos²θ = {fs(cc)}"), ("dM1", "(a) Solves cos θ = ±√(" + fs(cc) + ")"), ("A1", f"(a) Any one of ±{ang:.1f}°, ±{180-ang:.1f}°"), ("A1", f"(a) All four values awrt ±{ang:.1f}°, ±{180-ang:.1f}°"), ("B1", "(a) 0°, ±180°"),
             ("M1", f"(b) Attempts x − {s} = one of their solutions"), ("A1ft", f"(b) x = {xs:.1f}°")),
          [f"sin θ({2*a} cos²θ − {b}) = 0", f"cos θ = ±√({fs(cc)})", f"θ = ±{ang:.1f}°, ±{180-ang:.1f}°, 0, ±180°", f"x = θ + {s}: smallest positive {xs:.1f}°"], ["Dividing by sin θ and losing 0, ±180°", "Only taking the positive square root", f"Subtracting {s} instead of adding"]))
    return out
U["Q06_U01"] = dict(type="trigonometry (equations, double angle, transformations)", method="Factorise out sin θ; cos²θ = k; shift the solutions.", profile={"answer": "1 d.p. angles, count 7"}, gen=q06, orig="0, ±180, ±18.4, ±161.6; 6.6°")

# Q07 depreciation model
Q07P = (("motorbike", 12000, 10200, 8, 3200, "slowly"), ("van", 30000, 22500, 10, 4000, "quickly"), ("caravan", 24000, 21600, 12, 6500, "slowly"))
def q07():
    out = []
    for item, V0, V1, N, obs, sp_ in Q07P:
        k = math.log(V0 / V1); kr = round(k, 3); pred = V0 * math.exp(-kr * N); rel = abs(pred - obs) / obs < 0.1
        out.append(sh("new item and data" + ("" if rel else " (flipped: unreliable)") + ("" if sp_ == "slowly" else ", B faster"),
          f"In a simple model, the value, £V, of a {item} depends on its age, t, in years.\n\nThe following information is available for {item} A\n• its value when new is £{V0:,}\n• its value after one year is £{V1:,}\n\n(a) Use an exponential model to form, for {item} A, a possible equation linking V with t.\n\n(4)\n\nThe value of {item} A is monitored over a {N}-year period.\nIts value after {N} years is £{obs:,}\n\n(b) Evaluate the reliability of your model in light of this information.\n\n(2)\n\nThe following information is available for {item} B\n• it has the same value, when new, as {item} A\n• its value depreciates more {sp_} than that of {item} A\n\n(c) Explain how you would adapt the equation found in (a) so that it could be used to model the value of {item} B.\n\n(1)".replace(',', ' '),
          f"(a) V = {V0}e^(−{kr}t); (b) model gives £{pred:.0f} after {N} years, {'close to' if rel else 'not close to'} £{obs}, so the model is {'reliable' if rel else 'not reliable'}; (c) make the {kr} {'smaller (less negative exponent)' if sp_ == 'slowly' else 'larger (more negative exponent)'}",
          ms(("M1", "(a) Uses a model V = Ae^(−kt) o.e."), ("M1", f"(a) t = 0, V = {V0} ⇒ A = {V0}"), ("dM1", f"(a) t = 1, V = {V1} ⇒ e^(−k) = {fs(F(V1, V0))}, k = ..."), ("A1", f"(a) V = {V0}e^(−{kr}t) (or V = {V0}({dec(F(V1, V0))})ᵗ)"),
             ("M1", f"(b) Substitutes t = {N}: V ≈ £{pred:.0f} (or £{V0 * (V1 / V0) ** N:.0f} using the exact k)"), ("A1", f"(b) Compares with £{obs} and concludes the model is {'reliable' if rel else 'not reliable'}"), ("B1ft", f"(c) Makes the {kr} {'less' if sp_ == 'slowly' else 'more'} negative (or makes the base {dec(F(V1, V0))} {'larger' if sp_ == 'slowly' else 'smaller'})")),
          [f"A = {V0}", f"k = ln({fs(F(V0, V1))}) = {k:.4f}", f"t = {N}: £{pred:.0f}", f"{'Close' if rel else 'Far'} from £{obs}"], ["Using a linear model", "No conclusion in (b)", "Changing A in (c)"]))
    assert sum(1 for o in Q07P if abs(o[1] * math.exp(-round(math.log(o[1] / o[2]), 3) * o[3]) - o[4]) / o[4] >= 0.1) == 1
    return out
U["Q07_U01"] = dict(type="modelling (exponential decay)", method="V = Ae^(−kt) from two values; compare predictions; adapt k.", profile={"answer": "equation; evaluation; adaptation"}, gen=q07, orig="V = 20000e^(−0.223t); reliable; less negative k")

# Q08 cubic areas
Q08P = ((1, 3), (3, 6), (2, 6))
def q08_info(p, q):
    yy = x * (x + p) * (x - q); Fi = sp.integrate(yy, x); A1 = -Fi.subs(x, -p) + Fi.subs(x, 0)
    A1 = abs(sp.integrate(yy, (x, -p, 0))); b = sp.symbols('b')
    eq = sp.expand(12 * (Fi.subs(x, b) - Fi.subs(x, -p)))
    fac = sp.factor(eq); quad = sp.cancel(eq / (b + p)**2)
    rts = sorted([float(r) for r in sp.solve(quad, b)]); assert 0 < rts[0] < q < rts[1]
    co = [int(v) for v in sp.Poly(quad, b).all_coeffs()]; g = math.gcd(*co); co = [c // g for c in co]
    lead = sp.Poly(eq, b).all_coeffs(); gl = math.gcd(*[int(v) for v in lead])
    return yy, sp.Rational(A1), co, rts
def q08a():
    out = []
    for p, q in Q08P:
        yy, A1, co, rts = q08_info(p, q); ex = [int(v) for v in sp.Poly(sp.expand(yy), x).all_coeffs()]
        assert A1.q > 1
        out.append(sh("new cubic", f"[Figure 2: sketch of part of the curve y = x(x + {p})(x − {q}), with region R₁ between the curve and the negative x-axis shaded]\n\nFigure 2 shows a sketch of part of the curve with equation y = x(x + {p})(x − {q}).\n\nThe region R₁ shown shaded in Figure 2 is bounded by the curve and the negative x-axis.\n\n(a) Show that the exact area of R₁ is {fs(A1)}\n\n(4)", fs(A1),
          ms(("B1", f"Expands: y = {poly(ex)}"), ("M1", "Integrates: each power increased by one"), ("dM1", f"Uses the limits −{p} and 0 the correct way round"), ("A1*", f"Area = {fs(A1)}")),
          [f"y = {poly(ex)}", f"∫ from −{p} to 0", f"= {fs(A1)}"], ["Integrating without expanding", "Wrong order of limits giving a negative area left as negative"], cw="Show that"))
    return out
def q08bc():
    out = []
    for p, q in Q08P:
        yy, A1, co, rts = q08_info(p, q)
        qs = f"{co[0]}b² {sgn(co[1])} {abs(co[1])}b {sgn(co[2])} {abs(co[2])}"
        out.append(sh("new cubic", f"[Figure 2: sketch of part of the curve y = x(x + {p})(x − {q}), with regions R₁ (between −{p} and 0) and R₂ (between 0 and x = b, below the x-axis) shaded]\n\nThe curve has equation y = x(x + {p})(x − {q}). The region R₁, bounded by the curve and the negative x-axis, has area {fs(A1)}\n\nThe region R₂ is bounded by the curve, the positive x-axis and the line with equation x = b, where b is a positive constant and 0 < b < {q}\n\nGiven that the area of R₁ is equal to the area of R₂\n\n(b) verify that b satisfies the equation\n\n(b + {p})²({qs}) = 0\n\n(4)\n\nThe roots of the equation {qs} = 0 are {rts[0]:.3f} and {rts[1]:.3f} to 3 decimal places.\nThe value of b is therefore {rts[0]:.3f} to 3 decimal places.\n\n(c) Explain, with the aid of a diagram, the significance of the root {rts[1]:.3f}\n\n(2)",
          f"(b) verified; (c) b = {rts[1]:.3f} is where ∫ from −{p} to b of y dx = 0: R₁ plus the area above the axis between {q} and {rts[1]:.3f} equals the area below the axis between 0 and {q}",
          ms(("M1", f"(b) Integrates from 0 to b and sets −(their integral) = {fs(A1)}"), ("dM1", "(b) Multiplies out/rearranges to a quartic in b"), ("A1", "(b) Correct quartic"), ("A1*", f"(b) Shows it equals (b + {p})²({qs}) (expands or divides) with a conclusion"),
             ("B1", f"(c) Diagram showing the curve beyond x = {q} with the region between {q} and {rts[1]:.3f} above the axis"), ("B1", f"(c) Explains that the area above the axis (R₁ and the part between {q} and {rts[1]:.3f}) equals the area below between 0 and {q}, so the signed integral from −{p} to {rts[1]:.3f} is zero")),
          [f"∫ from 0 to b of y dx = −{fs(A1)}", "Form the quartic", f"Check (b + {p})²({qs})"], ["Forgetting the area below the axis is negative", "Saying the larger root is 'outside the range' without explaining its meaning"]))
    return out
U["Q08_U01"] = dict(type="integration (area under a cubic)", method="Expand, integrate, limits.", profile={"answer": "non-integer fraction"}, gen=q08a, orig="20/3")
U["Q08_U02"] = dict(type="integration (signed areas)", method="Equal areas give a quartic with a repeated factor; interpret the extra root.", profile={"answer": "verify; explanation"}, gen=q08bc, orig="(b + 2)²(3b² − 20b + 20); net area zero to 5.442")

# Q09 log equations
Q09P = (("log a + log b = log(a + b)", "a > 0 and b > 0", "a = b/(b − 1)", "ab = a + b ⇒ a(b − 1) = b", "b > 1", "a > 0 and b > 0, so b − 1 > 0"),
        ("log a − log b = log(a + b)", "a > 0 and b > 0", "a = b²/(1 − b)", "a/b = a + b ⇒ a = ab + b² ⇒ a(1 − b) = b²", "0 < b < 1", "a > 0 needs 1 − b > 0, and b > 0"),
        ("log a − 2 log b = log(a − b)", "a > b > 0", "a = b³/(b² − 1)", "a/b² = a − b ⇒ a = ab² − b³ ⇒ a(b² − 1) = b³", "b > 1", "a > 0 and b > 0 so b² − 1 > 0"))
def q09():
    out = []
    for eq, cond, res, st, rr, why in Q09P:
        out.append(sh("new log equation", f"Given that {cond} and that a and b satisfy the equation\n\n{eq}\n\n(a) show that\n\n{res}\n\n(3)\n\n(b) Write down the full restriction on the value of b, explaining the reason for this restriction.\n\n(2)", f"(a) {res}; (b) {rr}, since {why}",
          ms(("B1", "(a) Uses a correct log law to combine terms"), ("M1", f"(a) Removes logs and rearranges: {st}"), ("A1*", f"(a) {res}"), ("B1", f"(b) {rr}"), ("B1", f"(b) Reason: {why}")),
          ["Combine logs", st, res], ["log(a + b) = log a + log b (false law)", "Restriction not 'full' (eg b ≠ 1 only)"]))
    return out
U["Q09_U01"] = dict(type="algebra (laws of logarithms)", method="Combine logs, remove logs, make a the subject; positivity gives the restriction.", profile={"answer": "expression; restriction"}, gen=q09, orig="a = b²/(b − 1); b > 1")

# Q10 proof by cases; modulus statement
Q10A = (("n² + 1 is not divisible by 4", "n even, n = 2k: n² + 1 = 4k² + 1; n odd, n = 2k + 1: n² + 1 = 4k² + 4k + 2 = 4(k² + k) + 2", "neither is a multiple of 4"),
        ("n² − 2 is not divisible by 4", "n = 2k: n² − 2 = 4k² − 2 = 4(k² − 1) + 2; n = 2k + 1: n² − 2 = 4k² + 4k − 1 = 4(k² + k − 1) + 3", "neither is a multiple of 4"),
        ("n² + 1 is not divisible by 3", "n = 3k: 9k² + 1; n = 3k + 1: 9k² + 6k + 2; n = 3k + 2: 9k² + 12k + 5 = 3(3k² + 4k + 1) + 2", "none is a multiple of 3"))
def q10a():
    out = []
    for st, cases, con in Q10A:
        out.append(sh("new statement", f"(i) Prove that for all n ∈ ℕ, {st}\n\n(4)", f"Proof by cases: {cases}; {con}",
          ms(("M1", "Considers the cases (even/odd, or n = 3k, 3k ± 1) with a correct algebraic form"), ("A1", "One case fully correct, shown not to be a multiple"), ("A1", "Second (and every) case correct"), ("A1", f"Complete proof with conclusion: {st}")),
          [cases, con], ["Using examples instead of general cases", "Missing a case", "No conclusion"], cw="Prove"))
    return out
Q10B = ((2, 15, 7, "sometimes"), (3, 20, 7, "always"), (5, 41, 8, "sometimes"))
def q10b():
    out = []
    for a, b, c, ans in Q10B:
        xs = [i / 100 for i in range(-2000, 6000)]; tr = [abs(a * v - b) >= v - c for v in xs]
        real = "always" if all(tr) else ("never" if not any(tr) else "sometimes")
        assert real == ans
        if ans == "sometimes":
            xc = next(v for v in xs if abs(a * v - b) < v - c); why = f"eg x = {xc:g}: |{a}×{xc:g} − {b}| = {abs(a*xc - b):g} < {xc - c:g}, but x = 0 gives {b} ≥ −{c}"
        else:
            why = f"for x ≤ {c} the right-hand side is ≤ 0 ≤ |{a}x − {b}|; for x > {c}, {a}x − {b} > 0 and {a}x − {b} ≥ x − {c} since x ≥ {fs(F(b - c, a - 1))}"
        out.append(sh("new statement" + (" (flipped: always true)" if ans == "always" else ""), f"(ii) “Given x ∈ ℝ, the value of |{a}x − {b}| is greater than or equal to the value of (x − {c}).”\n\nState, giving a reason, if the above statement is always true, sometimes true or never true.\n\n(2)", f"{ans.capitalize()} true: {why}",
          ms(("M1", "Valid reasoning: a counter example, a sketch of both graphs, or algebra for the cases"), ("A1", f"{ans.capitalize()} true with a correct reason")), ["Sketch y = |ax − b| and y = x − c", "Check near the vertex"], ["Testing only easy values", "Stating 'always' from a few values"], cw="State"))
    assert [o[3] for o in Q10B].count("always") == 1
    return out
U["Q10_U01"] = dict(type="proof (by exhaustion/cases)", method="Split into cases and show the remainder is never 0.", profile={"answer": "proof"}, gen=q10a, orig="n² + 2 not divisible by 4")
U["Q10_U02"] = dict(type="proof (always/sometimes/never)", method="Sketch or counter example near the vertex.", profile={"answer": "classification with reason"}, gen=q10b, orig="sometimes true")

# Q11 race with geometric slowing
Q11P = (("15", 5, F(24, 5), F(4, 100)), ("10", 3, F(9, 2), F(6, 100)), ("16", 4, F(6), F(3, 100)))
def mmss(m):
    mi = int(m); s = (m - mi) * 60; assert abs(s % 1 - 0.5) > 0.05; s = int(round(s))
    if s == 60: mi, s = mi + 1, 0
    return mi, s
def q11():
    out = []
    for Ds, k, pace, inc in Q11P:
        D = int(Ds); r = 1 + inc; first = k * pace; t2 = first + pace * r + pace * r * r
        tot = first + pace * r * (r**(D - k) - 1) / (r - 1)
        a1, a2 = mmss(float(t2)); b1, b2 = mmss(float(tot))
        pct = dec(inc * 100)
        out.append(sh("new race", f"A competitor is running a {D} kilometre race.\n\nShe runs each of the first {k} kilometres at a steady pace of {dec(pace)} minutes per kilometre.\n\nAfter the first {k} kilometres, she begins to slow down.\n\nIn order to estimate her finishing time, the time that she will take to complete each subsequent kilometre is modelled to be {pct}% greater than the time that she took to complete the previous kilometre.\n\nUsing the model,\n\n(a) show that her time to run the first {k + 2} kilometres is estimated to be {a1} minutes {a2} seconds,\n\n(2)\n\n(b) show that her estimated time, in minutes, to run the rth kilometre, for {k+1} ≤ r ≤ {D}, is\n\n{dec(pace)} × {dec(r)}^(r − {k})\n\n(1)\n\n(c) estimate the total time, in minutes and seconds, that she will take to complete the race.\n\n(4)",
          f"(a) {a1} min {a2} s (shown); (b) shown; (c) {b1} minutes {b2} seconds",
          ms(("M1", f"(a) {k} × {dec(pace)} + {dec(pace)} × {dec(r)} + {dec(pace)} × {dec(r)}²"), ("A1*", f"(a) = {float(t2):.3f} minutes = {a1} minutes {a2} seconds"), ("B1", f"(b) Explains the time for each km after the {k}th is multiplied by {dec(r)}, so the rth km takes {dec(pace)} × {dec(r)}^(r − {k})"),
             ("M1", f"(c) Uses a geometric series for kilometres {k+1} to {D}: {dec(pace*r)}({dec(r)}^{D-k} − 1)/({dec(r)} − 1)"), ("M1", f"(c) Adds the time for the first {k} km ({dec(first)} minutes)"), ("A1", f"(c) awrt {float(tot):.1f} minutes"), ("A1", f"(c) {b1} minutes {b2} seconds")),
          [f"First {k} km: {dec(first)} min", f"GP: a = {dec(pace*r)}, r = {dec(r)}, n = {D - k}", f"Total = {float(tot):.3f} min", f"= {b1} min {b2} s"], [f"Using n = {D}", f"Using a = {dec(pace)}", "Converting decimal minutes to seconds wrongly"]))
    return out
U["Q11_U01"] = dict(type="sequences and series (geometric, modelling)", method="Constant part plus a geometric series; convert to minutes and seconds.", profile={"answer": "minutes and seconds"}, gen=q11, orig="36 min 55 s; 173 min 3 s")

# Q12 damped bouncing model
Q12P = ((8, F(1, 5), 1), (12, F(1, 2), 1), (6, F(1, 10), 2))   # A e^(−kx) sin x; between bounce n and n+1
def q12():
    out = []
    for A, k, nb in Q12P:
        tn = 1 / k; tp = nb * math.pi + math.atan(float(tn)); Hm = A * math.exp(-float(k) * tp) * abs(math.sin(tp))
        ks = dec(k); ords = {1: "first and second", 2: "second and third"}[nb]
        out.append(sh("new model" + (" (later bounce)" if nb == 2 else ""), f"f(x) = {A}e^(−{ks}x) sin x,   x ≥ 0\n\n(a) Show that the x coordinates of the turning points of the curve with equation y = f(x) satisfy the equation tan x = {fs(tn)}\n\n(4)\n\n[Figure 3: sketch of part of the curve y = f(x), a decaying oscillation]\n\n(b) Sketch the graph of H against t where\n\nH(t) = |{A}e^(−{ks}t) sin t|   t ≥ 0\n\nshowing the long-term behaviour of this curve.\n\n(2)\n\nThe function H(t) is used to model the height, in metres, of a ball above the ground t seconds after it has been kicked.\n\nUsing this model, find\n\n(c) the maximum height of the ball above the ground between the {ords} bounce.\n\n(3)\n\n(d) Explain why this model should not be used to predict the time of each bounce.\n\n(1)",
          f"(a) shown; (b) series of arches of decreasing height touching the t-axis at multiples of π, tending to 0; (c) {sg(Hm)} m; (d) the model has bounces every π seconds, but in reality the time between bounces decreases",
          ms(("M1", "(a) Product rule: f′(x) = −" + f"{dec(A*k)}e^(−{ks}x) sin x + {A}e^(−{ks}x) cos x"), ("A1", "(a) Correct f′(x)"), ("M1", "(a) Sets f′(x) = 0, cancels the exponential and divides by cos x"), ("A1*", f"(a) tan x = {fs(tn)}"),
             ("M1", "(b) Arches all above the t-axis touching it at multiples of π"), ("A1", "(b) Decreasing heights tending to zero"),
             ("M1", f"(c) Solves tan t = {fs(tn)} for the correct arch: t = {nb}π + arctan {fs(tn)} = {tp:.3f}"), ("M1", f"(c) Substitutes into H(t)"), ("A1", f"(c) awrt {sg(Hm)} m"),
             ("B1", "(d) eg the times between bounces are constant (π) in the model, which is unrealistic as they get shorter")),
          [f"f′ = e^(−{ks}x)({A} cos x − {dec(A*k)} sin x) = 0", f"tan x = {fs(tn)}", f"t = {tp:.4f}", f"H = {Hm:.4f}"], ["Using the first turning point (before the first bounce)", "Calculator in degrees", "Sign error in the product rule"]))
    return out
U["Q12_U01"] = dict(type="calculus and modelling (product rule, modulus)", method="Turning points via product rule; choose the right arch; critique.", profile={"answer": "3 s.f. height"}, gen=q12, orig="tan x = 4; 3.18 m")

# Q13 rational curve: asymptotes, partial fractions area
Q13P = ((1, 1, 2, 6, 2), (2, 1, 4, 10, 2), (2, 2, 5, 8, 3))   # y = (p − kx)/((2x − 2h)(x + r)), point x0
def q13_info(k, h, r, p, x0):
    yy = (p - k * x) / ((2 * x - 2 * h) * (x + r)); y0 = yy.subs(x, x0); root = sp.Rational(p, k)
    A = sp.expand_log(sp.simplify(sp.integrate(sp.apart(yy), (x, x0, root))), force=True); c = A.as_coefficients_dict()
    return yy, y0, root, A, c
def q13a():
    out = []
    for k, h, r, p, x0 in Q13P:
        yy, y0, root, A, c = q13_info(k, h, r, p, x0)
        out.append(sh("new curve", f"The curve C with equation\n\ny = (p − {k if k != 1 else ''}x)/((2x − q)(x + {r})),   x ∈ ℝ, x ≠ −{r}, x ≠ {h}\n\nwhere p and q are constants, passes through the point ({x0}, {fs(F(str(y0)))}) and has two vertical asymptotes with equations x = {h} and x = −{r}\n\n(a) (i) Explain why you can deduce that q = {2*h}\n(ii) Show that p = {p}\n\n(3)",
          f"(i) x = {h} is an asymptote so 2x − q = 0 when x = {h}, q = {2*h}; (ii) p = {p}",
          ms(("B1", f"(i) The denominator is zero at x = {h}, so 2({h}) − q = 0 ⇒ q = {2*h}"), ("M1", f"(ii) Substitutes ({x0}, {fs(F(str(y0)))}) with q = {2*h} and solves for p"), ("A1*", f"(ii) p = {p}")),
          [f"Asymptote where 2x − q = 0", f"{fs(F(str(y0)))} = (p − {k*x0})/({2*x0 - 2*h} × {x0 + r})", f"p = {p}"], ["Using x = −" + str(r) + " for q", "Arithmetic slips"]))
    return out
def q13b():
    out = []
    for k, h, r, p, x0 in Q13P:
        yy, y0, root, A, c = q13_info(k, h, r, p, x0)
        pf = sp.apart(yy); terms = pf.as_ordered_terms()
        logs = sorted(c.items(), key=lambda kv: str(kv[0])); names = [str(l).replace('log(', 'ln ').replace(')', '') for l, _ in logs]
        ans = " + ".join(f"({pe(v)}) {n}" for (l, v), n in zip(logs, names)).replace('+ (−', '− (').replace('(−', '−(')
        Bp = [int(n.split()[1]) for n in names]
        out.append(sh("new curve", f"[Figure 4: sketch of part of the curve C; region R between C, the x-axis and the line x = {x0} shaded]\n\nThe curve C has equation y = ({p} − {k if k != 1 else ''}x)/((2x − {2*h})(x + {r})).\n\nThe region R, shown shaded in Figure 4, is bounded by the curve C, the x-axis and the line with equation x = {x0}\n\n(b) Show that the exact value of the area of R is a ln {Bp[0]} + b ln {Bp[1]}, where a and b are rational constants to be found.\n\n(8)", ans,
          ms(("B1", f"Deduces C meets the x-axis at x = {root}"), ("M1", f"Uses partial fractions: ({p} − {k if k != 1 else ''}x)/((2x − {2*h})(x + {r})) ≡ A/(2x − {2*h}) + B/(x + {r})"), ("M1", "Finds A and B"), ("A1", f"{pe(pf)}".replace('/', '/')),
             ("M1", "Integrates to m ln(2x − ...) + n ln(x + ...)"), ("A1ft", "Correct integration"), ("dM1", f"Uses the limits {root} and {x0} and log laws"), ("A1", f"{ans}")),
          [f"Root at x = {root}", f"Partial fractions: {pe(pf)}", f"∫ from {x0} to {root}", f"= {ans}"], ["Using the wrong limits (eg 0)", "Missing the ½ from ∫ 1/(2x − c) dx", "Log law errors"], cw="Show that",
          figures=[{"type": "graph_sketch", "function": f"y = ({p} − {k}x)/((2x − {2*h})(x + {r}))", "shaded": f"between x = {x0} and x = {root}"}]))
    return out
U["Q13_U01"] = dict(type="integration (partial fractions, asymptotes, area)", method="Asymptote gives q; point gives p; area by partial fractions and logs.", profile={"answer": "a ln m + b ln n, rational a, b"}, gen=None, orig="q = 4, p = 15; 3.3 ln 3 − 4.8 ln 2")
def q13all():
    a = q13a(); b = q13b(); out = []
    for s1, s2 in zip(a, b):
        s = dict(s1); s["question_text"] = s1["question_text"] + "\n\n" + s2["question_text"].split("\n\n", 2)[-1]
        s["answer"] = f"(a) {s1['answer']}; (b) {s2['answer']}"; s["mark_scheme"] = [dict(r, criterion=("(a) " + r["criterion"])) for r in s1["mark_scheme"]] + [dict(r, criterion=("(b) " + r["criterion"])) for r in s2["mark_scheme"]]
        s["method_steps"] = s1["method_steps"] + s2["method_steps"]; s["common_errors"] = s1["common_errors"] + s2["common_errors"]; s["figures"] = s2["figures"]
        out.append(s)
    return out
U["Q13_U01"]["gen"] = q13all

# Q14 x = k sin(my)
Q14P = ((3, 2, "π/4"), (5, 3, "π/6"), (3, 4, "π/8"))
def q14a():
    out = []
    for k, m, lim in Q14P:
        out.append(sh("new curve", f"The curve C, in the standard Cartesian plane, is defined by the equation\n\nx = {k} sin {m}y,   −{lim} < y < {lim}\n\nThe curve C passes through the origin O\n\n(a) Find the value of dy/dx at the origin.\n\n(2)\n\n(b) (i) Use the small angle approximation for sin {m}y to find an equation linking x and y for points close to the origin.\n(ii) Explain the relationship between the answers to (a) and (b)(i).\n\n(2)",
          f"(a) 1/{k*m}; (b)(i) x = {k*m}y; (ii) the gradient of the line y = x/{k*m} is 1/{k*m}, the gradient of C at O",
          ms(("M1", f"(a) dx/dy = {k*m} cos {m}y and inverts"), ("A1", f"(a) dy/dx = 1/{k*m} at the origin"), ("B1", f"(b)(i) sin {m}y ≈ {m}y ⇒ x = {k*m}y"), ("B1", "(b)(ii) The value in (a) is the gradient of the line in (b)(i) (the line is the tangent at O)")),
          [f"dx/dy = {k*m} cos {m}y", f"At O: dy/dx = 1/{k*m}", f"x ≈ {k*m}y"], [f"Giving {k*m} instead of 1/{k*m}", "Differentiating with respect to x wrongly"]))
    return out
def q14c():
    out = []
    for k, m, lim in Q14P:
        out.append(sh("new curve", f"The curve C is defined by x = {k} sin {m}y,   −{lim} < y < {lim}\n\n(c) Show that, for all points (x, y) lying on C,\n\ndy/dx = 1/(a√(b − x²))\n\nwhere a and b are constants to be found.\n\n(3)", f"a = {m}, b = {k*k}",
          ms(("M1", f"Uses cos {m}y = √(1 − sin²{m}y) with sin {m}y = x/{k}"), ("A1", f"dy/dx = 1/({k*m}√(1 − x²/{k*k}))"), ("A1", f"dy/dx = 1/({m}√({k*k} − x²)), a = {m}, b = {k*k}")),
          [f"dy/dx = 1/({k*m} cos {m}y)", f"cos {m}y = √(1 − x²/{k*k})", f"= 1/({m}√({k*k} − x²))"], ["Not taking the positive root (cos > 0 in range)", f"Writing √{k*k} − x² wrongly"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="calculus (dy/dx = 1/(dx/dy), small angles)", method="Differentiate x with respect to y, invert; small angle line is the tangent.", profile={"answer": "fraction; line"}, gen=q14a, orig="1/8; x = 8y")
U["Q14_U02"] = dict(type="calculus (derivative in terms of x)", method="cos = √(1 − sin²).", profile={"answer": "a, b integers"}, gen=q14c, orig="a = 2, b = 16")
fixall(U)

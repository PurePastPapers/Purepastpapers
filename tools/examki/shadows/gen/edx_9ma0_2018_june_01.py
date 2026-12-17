"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2018 Paper 1 (Pure 1). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2018_JUNE_01"
U = {}; SKIP = {}
th = sp.symbols("theta")

# Q01 small angle approximations: (1 − cos aθ)/(bθ sin cθ) ≈ a²/(2bc)
def q01():
    out = []
    for a, b, c, fn in ((6, 4, 5, "sin"), (2, 3, 2, "sin"), (8, 5, 3, "tan")):
        v = F(a * a, 2 * b * c); assert v.denominator > 1
        num = F(a * a, 2)
        out.append(sh("new coefficients" + (" (tan in denominator)" if fn == "tan" else ""),
          f"Given that θ is small and is measured in radians, use the small angle approximations to find an approximate value of\n\n(1 − cos {a}θ) / ({b}θ {fn} {c}θ)\n\n(3)", fs(v),
          ms(("M1", f"Attempts either {fn} {c}θ ≈ {c}θ or cos {a}θ ≈ 1 − ({a}θ)²/2 in the given expression"),
             ("M1", f"Attempts both {fn} {c}θ ≈ {c}θ and cos {a}θ ≈ 1 − ({a}θ)²/2 and attempts to simplify to a single term", f"Condone a missing bracket on ({a}θ)² for this mark"),
             ("A1", f"{fs(v)} o.e. with no incorrect lines", f"Condone awrt {float(v):.2f}")),
          [f"1 − cos {a}θ ≈ ({a}θ)²/2 = {fs(num)}θ²", f"{b}θ {fn} {c}θ ≈ {b*c}θ²", f"{fs(num)}/{b*c} = {fs(v)}"],
          [f"Not squaring the {a}: 1 − cos {a}θ ≈ {a}θ²/2", f"1 − (1 − ({a}θ)²/2) simplified with the wrong sign, giving −{fs(v)}", "Careless simplification after correct substitutions"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="trigonometry (small angle approximations)", method="Replace cos and sin by their small-angle forms and simplify.", profile={"answer": "non-integer fraction"}, gen=q01, orig="4/3")

# Q02 y = a x² + b x + c√x, stationary point at x = s², nature
def q02():
    out = []
    for a, b, s in ((1, -6, 2), (-1, 10, 3), (1, -14, 3)):
        x0 = s * s; c = -2 * s * (2 * a * x0 + b)   # y = a x² + b x + c √x ; dy/dx = 2ax + b + (c/2)x^(-1/2)
        X = sp.symbols('X', positive=True); yy = a * X**2 + b * X + c * sp.sqrt(X)
        d1 = sp.diff(yy, X); d2 = sp.diff(yy, X, 2); assert sp.simplify(d1.subs(X, x0)) == 0
        v2 = sp.nsimplify(d2.subs(X, x0)); nature = "minimum" if v2 > 0 else "maximum"
        cs = f"{'+' if c > 0 else '−'} {abs(c)}√x"
        terms = f"{'−' if a < 0 else ''}x² {sgn(b)} {abs(b)}x {cs}" if a == 1 or a == -1 else ""
        if a == -1: terms = f"{b}x − x² {cs}"
        hc = F(c, 2); h3 = F(-c, 4)
        d1s = f"{2*a}x {sgn(b)} {abs(b)} {sgn(hc)} {fs(abs(hc))}x^(−1/2)".replace("1x", "x") if abs(2*a) != 1 else ""
        d1s = f"{2*a}x {sgn(b)} {abs(b)} {sgn(hc)} {fs(abs(hc))}x^(−1/2)".replace('-', '−')
        d2s = f"{2*a} {sgn(h3)} {fs(abs(h3))}x^(−3/2)".replace('-', '−')
        out.append(sh("new curve" + (" (maximum)" if nature == "maximum" else ""),
          f"A curve C has equation\n\ny = {terms},  x > 0\n\n(a) Find (i) dy/dx\n(ii) d²y/dx²\n\n(3)\n\n(b) Verify that C has a stationary point when x = {x0}\n\n(2)\n\n(c) Determine the nature of this stationary point, giving a reason for your answer.\n\n(2)",
          f"(a) dy/dx = {d1s}; d²y/dx² = {d2s}; (b) at x = {x0}, dy/dx = 0; (c) d²y/dx² = {fs(F(str(v2)))} {'>' if v2 > 0 else '<'} 0 so {nature}",
          ms(("M1", "(a)(i) Differentiates to the form Ax + B + Cx^(−1/2)"), ("A1", f"(a)(i) dy/dx = {d1s} (coefficients may be unsimplified)"),
             ("B1ft", f"(a)(ii) d²y/dx² = {d2s}, ft their dy/dx (which must have a negative or fractional index)"),
             ("M1", f"(b) Substitutes x = {x0} into their dy/dx and attempts to evaluate"), ("A1", "(b) Shows dy/dx = 0 and states 'hence there is a stationary point' o.e."),
             ("M1", f"(c) Substitutes x = {x0} into their d²y/dx² and finds its value or sign"), ("A1ft", f"(c) d²y/dx² = {fs(F(str(v2)))} {'>' if v2 > 0 else '<'} 0, hence {nature}", "Needs a correct calculation, a valid reason and the conclusion")),
          [f"√x = x^(1/2) → {fs(hc)}x^(−1/2)", f"x = {x0}: {2*a*x0} {sgn(b)} {abs(b)} {sgn(hc)} {fs(abs(hc)/s)} = 0", f"d²y/dx² at {x0} = {fs(F(str(v2)))}", nature.capitalize()],
          ["Index slips: writing √x as x² or getting −1/2 wrong", "Not stating a conclusion in (b)", "Looking at the sign of y or dy/dx either side without a calculation"]))
    assert sum("maximum" in o["variation"] for o in out) == 1
    return out
U["Q02_U01"] = dict(type="calculus (stationary points)", method="Differentiate twice; dy/dx = 0 verifies; sign of d²y/dx² gives nature.", profile={"givens": "integers, √x term", "answer": "decimal second derivative, nature"}, gen=q02, orig="2x − 2 − 12x^(−1/2); 2 + 6x^(−3/2); minimum (2.75 > 0)")

# Q03 sector: area A, perimeter = k × arc
def q03():
    out = []
    for A, k in ((7, 3), (3, 6), (17, 2)):
        thv = F(2, k - 1); r2 = F(2 * A) / thv; assert r2.denominator == 1 and squarefree(int(r2)) and thv < 2 * math.pi
        out.append(sh("new area and multiple",
          f"[Figure 1: sector AOB of a circle, centre O, radius r cm, angle AOB = θ radians]\n\nFigure 1 shows a sector AOB of a circle with centre O and radius r cm.\n\nThe angle AOB is θ radians.\n\nThe area of the sector AOB is {A} cm²\n\nGiven that the perimeter of the sector is {k} times the length of the arc AB, find the exact value of r.\n\n(4)", f"r = √{int(r2)}",
          ms(("B1", f"States or uses ½r²θ = {A}"), ("B1", f"States or uses 2r + rθ = {k}rθ o.e."), ("M1", "Full method: combines the equations to eliminate θ (or finds θ) and proceeds to r = ..."), ("A1", f"r = √{int(r2)} (exact)")),
          [f"2r + rθ = {k}rθ ⇒ θ = {fs(thv)}", f"½r² × {fs(thv)} = {A} ⇒ r² = {int(r2)}", f"r = √{int(r2)}"],
          ["Missing the ½ in the sector area", "Using the triangle area ½r² sin θ", f"Putting the {k} on the wrong side of the perimeter equation"],
          figures=[{"type": "sector", "centre": "O", "radius": "r", "angle": "θ", "angle_value_rad": float(thv), "labels": ["A", "O", "B"]}], cw="Find"))
    return out
U["Q03_U01"] = dict(type="geometry (radians, arc and sector)", method="Arc/perimeter condition gives θ; sector area gives r.", profile={"givens": "integers", "answer": "exact surd √n"}, gen=q03, orig="√33")

# Q04 y = a ln(b − x) meets y = x; sign change; iteration from a graph
Q04P = ((3, 9, 5), (5, 9, 6), (2, 10, 5))   # a, b, x1 (start)
def q04_info(a, b):
    g = lambda v: a * math.log(b - v) - v
    lo = next(n for n in range(0, b) if g(n) > 0 and g(n + 1) < 0)
    r = lo + 0.5
    for _ in range(80): r = r - (a * math.log(b - r) - r) / (-a / (b - r) - 1)
    return lo, r, -a / (b - r)
def q04a():
    out = []
    for a, b, _ in Q04P:
        lo, r, gd = q04_info(a, b); f1 = a * math.log(b - lo) - lo; f2 = a * math.log(b - lo - 1) - lo - 1
        out.append(sh("new curve", f"The curve with equation y = {a} ln({b} − x) meets the line y = x at a single point, x = α.\n\n(a) Show that {lo} < α < {lo+1}\n\n(2)", f"f({lo}) = {f1:.3f} > 0, f({lo+1}) = {f2:.3f} < 0; sign change and f continuous so {lo} < α < {lo+1}",
          ms(("M1", f"Attempts f({lo}) and f({lo+1}) where f(x) = ±({a} ln({b} − x) − x)", f"f({lo}) = {f1:.2f}, f({lo+1}) = {f2:.2f}"), ("A1*", f"Change of sign and function continuous in [{lo}, {lo+1}] ⇒ root (α lies between {lo} and {lo+1})")),
          [f"f(x) = {a} ln({b} − x) − x", f"f({lo}) > 0, f({lo+1}) < 0", "Sign change + continuity ⇒ root"], ["No mention of continuity", "No conclusion", "Comparing y-values of curve and line without forming f"], cw="Show that"))
    return out
def q04b():
    out = []
    for a, b, x1 in Q04P:
        lo, r, gd = q04_info(a, b); conv = abs(gd) < 1
        seq = [float(x1)]
        for _ in range(6):
            seq.append(a * math.log(b - seq[-1]) if seq[-1] < b else float('nan'))
        out.append(sh("converges" if conv else "flipped: diverges",
          f"[Figure 2: graphs of y = {a} ln({b} − x) and y = x, crossing at x = α]\n\nThe curve with equation y = {a} ln({b} − x) meets the line y = x at a single point, x = α.\n\nFigure 2 shows the graph of y = {a} ln({b} − x) and the graph of y = x.\n\nA student uses the iteration formula\n\nxₙ₊₁ = {a} ln({b} − xₙ),  n ∈ ℕ\n\nin an attempt to find an approximation for α.\n\nUsing the graph and starting with x₁ = {x1}\n\n(b) determine whether or not this iteration formula can be used to find an approximation for α, justifying your answer.\n\n(2)",
          (f"The iteration can be used: the cobweb diagram spirals in towards α (≈ {r:.2f})" if conv else f"The iteration cannot be used: the cobweb diagram spirals outwards, away from α (≈ {r:.2f})"),
          ms(("M1", f"Draws a cobweb diagram on the graph starting at x₁ = {x1}, with at least two spirals"),
             ("A1", ("Deduces the formula can be used because the cobweb spirals inwards (converges to α)" if conv else "Deduces the formula cannot be used because the cobweb spirals outwards (moves away from α)"))),
          ["Go up from x₁ to the curve, across to y = x, repeat", "Spirals in ⇒ converges; spirals out ⇒ diverges"],
          ["Drawing a staircase instead of a cobweb", "Judging only from the first one or two iterates without the diagram", "Giving a conclusion without the reason"],
          figures=[{"type": "graphs", "curves": [f"y = {a}ln({b} − x)", "y = x"], "x_range": [0, b], "root_x": round(r, 3), "start_x1": x1, "iterates": [round(v, 3) for v in seq[:4]]}], cw="Determine"))
    assert [o["variation"] for o in out].count("flipped: diverges") == 1
    return out
U["Q04_U01"] = dict(type="numerical methods (sign change)", method="Form f(x) = curve − line, show a sign change, state continuity.", profile={"answer": "interval between consecutive integers"}, gen=q04a, orig="3 < α < 4")
U["Q04_U02"] = dict(type="numerical methods (cobweb diagrams)", method="Draw the cobweb; inward spiral converges.", profile={"answer": "can / cannot be used with reason"}, gen=q04b, orig="can be used: cobweb spirals in")

# Q05 y = p sinθ / (q sinθ + q cosθ), dy/dθ = A/(1 + sin 2θ)
def q05():
    out = []
    for p, q in ((5, 2), (4, 3), (7, 4)):
        yy = p * sp.sin(th) / (q * sp.sin(th) + q * sp.cos(th)); d = sp.simplify(sp.diff(yy, th) * (1 + sp.sin(2 * th)))
        A = F(p, q); assert sp.simplify(d - sp.Rational(p, q)) == 0 and A.denominator > 1
        out.append(sh("new coefficients", f"Given that\n\ny = {p} sin θ / ({q} sin θ + {q} cos θ),   −π/4 < θ < 3π/4\n\nshow that\n\ndy/dθ = A / (1 + sin 2θ),   −π/4 < θ < 3π/4\n\nwhere A is a rational constant to be found.\n\n(5)", f"A = {fs(A)}",
          ms(("M1", "Attempts the quotient rule (or product rule) to get dy/dθ = (±α cos θ(..) ± β sin θ(..))/(..)²"),
             ("A1", f"dy/dθ = [({q} sin θ + {q} cos θ){p} cos θ − {p} sin θ({q} cos θ − {q} sin θ)] / ({q} sin θ + {q} cos θ)²"),
             ("M1", "Expands and uses sin²θ + cos²θ = 1 in the numerator (or denominator)"), ("M1", "Uses sin 2θ = 2 sin θ cos θ in the denominator"),
             ("A1", f"dy/dθ = {fs(A)}/(1 + sin 2θ), so A = {fs(A)}")),
          [f"Numerator simplifies to {p*q}(sin²θ + cos²θ) = {p*q}", f"Denominator {q*q}(1 + 2 sin θ cos θ) = {q*q}(1 + sin 2θ)", f"A = {p*q}/{q*q} = {fs(A)}"],
          ["Sign and bracket slips in the quotient rule numerator", "Not using sin 2θ = 2 sin θ cos θ", "Forgetting to square the denominator"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="calculus (quotient rule, trig identities)", method="Quotient rule, then Pythagoras and double angle to simplify.", profile={"answer": "non-integer fraction"}, gen=q05, orig="A = 3/2")

# Q06 circle centre A, tangent y = m x + c at P; opposite tangent
Q06P = ((4, 10, 3, 1), (6, 3, 2, 3), (8, 4, 2, 1))   # a, b, m, s with P = A + s(m, −1)·(−1)
def q06_info(a, b, m, s):
    Px, Py = a - s * m, b + s; c = Py - m * Px; r2 = (Px - a)**2 + (Py - b)**2
    Ox, Oy = 2 * a - Px, 2 * b - Py; k = Oy - m * Ox; assert k != c
    assert F(abs(m * a - b + c))**2 == F(r2) * (m * m + 1)   # line is tangent
    return Px, Py, c, r2, k
def q06_stem(a, b, m, c):
    return f"[Figure 3: circle C with centre A, and the line l touching it at P. Not to scale]\n\nThe circle C has centre A with coordinates ({a}, {b}).\n\nThe line l, with equation y = {m if m != 1 else ''}x {sgn(c)} {abs(c)}, is the tangent to C at the point P, as shown in Figure 3.\n\n"
def q06a():
    out = []
    for a, b, m, s in Q06P:
        Px, Py, c, r2, k = q06_info(a, b, m, s); rhs = m * b + a
        out.append(sh("new circle and tangent", q06_stem(a, b, m, c) + f"(a) Show that an equation of the line PA is {m if m != 1 else ''}y + x = {rhs}\n\n(3)", f"Gradient −1/{m}, through ({a}, {b}) ⇒ {m if m != 1 else ''}y + x = {rhs}",
          ms(("M1", f"Deduces that the gradient of PA is −1/{m}"), ("M1", f"Uses their gradient with the point ({a}, {b}) to find the equation of the line"), ("A1*", f"{m if m != 1 else ''}y + x = {rhs} with no errors")),
          [f"Normal gradient = −1/{m}", f"y − {b} = −(1/{m})(x − {a})", f"{m if m != 1 else ''}y + x = {rhs}"], ["Using gradient m instead of −1/m", "Using P instead of A"], cw="Show that",
          figures=[{"type": "circle_tangent", "centre": [a, b], "tangent": f"y = {m}x + {c}", "caption": "Not to scale"}]))
    return out
def q06bc():
    out = []
    for a, b, m, s in Q06P:
        Px, Py, c, r2, k = q06_info(a, b, m, s); rhs = m * b + a; ms_ = m if m != 1 else ''
        ceq = f"(x − {a})² + (y − {b})² = {r2}"
        out.append(sh("new circle and tangent", q06_stem(a, b, m, c) + f"The line PA has equation {ms_}y + x = {rhs}\n\n(b) Find an equation for C.\n\n(4)\n\nThe line with equation y = {ms_}x + k, k ≠ {c} is also a tangent to C.\n\n(c) Find the value of the constant k.\n\n(3)", f"(b) {ceq}; (c) k = {k}",
          ms(("M1", f"(b) Solves {ms_}y + x = {rhs} and y = {ms_}x {sgn(c)} {abs(c)} simultaneously"), ("A1", f"(b) P = ({Px}, {Py})"), ("M1", "(b) Finds the length (or length²) of PA"), ("A1", f"(b) {ceq} o.e."),
             ("M1", f"(c) Full method: finds the point diametrically opposite P, ({2*a-Px}, {2*b-Py}), or substitutes y = {ms_}x + k into C and sets b² − 4ac = 0"),
             ("M1", f"(c) Substitutes their ({2*a-Px}, {2*b-Py}) into y = {ms_}x + k to find k (or solves their discriminant equation)"), ("A1", f"(c) k = {k}")),
          [f"P = ({Px}, {Py})", f"r² = {r2}", f"Opposite point ({2*a-Px}, {2*b-Py})", f"k = {2*b-Py} − {m}×{2*a-Px} = {k}"],
          ["Arithmetic slips solving simultaneously", "Using r instead of r² in the circle equation", "Giving the original tangent's constant as k"],
          figures=[{"type": "circle_tangent", "centre": [a, b], "tangent": f"y = {m}x + {c}", "caption": "Not to scale"}]))
    return out
U["Q06_U01"] = dict(type="coordinate geometry (normal to a tangent)", method="Radius is perpendicular to the tangent.", profile={"answer": "given line"}, gen=q06a, orig="2y + x = 17")
U["Q06_U02"] = dict(type="coordinate geometry (circles and tangents)", method="P from simultaneous equations; r from PA; parallel tangent through the opposite end of the diameter.", profile={"answer": "integer centre, r²; negative k"}, gen=q06bc, orig="(x − 7)² + (y − 5)² = 20; k = −19")

# Q07 integrals in terms of k
def q07a():
    out = []
    X, K = sp.symbols('X K', positive=True)
    for p, q, n in ((3, 2, 4), (1, 2, 3), (5, 4, 2)):
        val = sp.simplify(sp.integrate(p / (q * X - K), (X, K, n * K)))
        R = F(n * q - 1, q - 1); assert sp.simplify(val - sp.Rational(p, q) * sp.log(sp.Rational(R.numerator, R.denominator))) == 0
        out.append(sh("new integrand and limits", f"Given that k ∈ ℝ⁺\n\n(a) show that ∫ from k to {n}k of {p}/({q}x − k) dx is independent of k.\n\n(4)", f"({fs(F(p, q))}) ln {fs(R) if R.denominator == 1 else '(' + fs(R) + ')'}, which does not depend on k",
          ms(("M1", f"Integrates to λ ln({q}x − k)"), ("A1", f"({fs(F(p, q))}) ln({q}x − k)"), ("dM1", f"Applies the limits {n}k and k and uses a log law to combine: ({fs(F(p,q))})[ln {n*q-1}k − ln {q-1}k]".replace(" 1k", " k")),
             ("A1", f"({fs(F(p, q))}) ln {fs(R)} o.e. and states it is independent of k")),
          [f"∫ = ({fs(F(p, q))}) ln({q}x − k)", f"= ({fs(F(p,q))}) ln({n*q-1}k/{q-1}k)".replace("/1k", "/k"), "k cancels"], ["Missing the 1/q factor", "No statement that the result is independent of k"], cw="Show that"))
    return out
def q07b():
    out = []
    X, K = sp.symbols('X K', positive=True)
    for p, q, n in ((3, 3, 2), (4, 2, 3), (6, 3, 3)):
        val = sp.simplify(sp.integrate(p / (q * X - K)**2, (X, K, n * K)))
        c = F(p * (n - 1), (q - 1) * (n * q - 1)); assert sp.simplify(val - sp.Rational(c.numerator, c.denominator) / K) == 0 and c != F(2, 3)
        out.append(sh("new integrand and limits", f"Given that k ∈ ℝ⁺\n\n(b) show that ∫ from k to {n}k of {p}/({q}x − k)² dx is inversely proportional to k.\n\n(3)", f"{c.numerator}/({c.denominator}k), so inversely proportional to k",
          ms(("M1", f"Integrates to λ({q}x − k)^(−1)"), ("dM1", f"Substitutes the limits {n}k and k and subtracts"), ("A1", f"{c.numerator}/({c.denominator}k) o.e. and states inversely proportional to k")),
          [f"∫ = −{fs(F(p, q))}({q}x − k)^(−1)", f"= {fs(F(p,q))}[1/({q-1}k) − 1/({n*q-1}k)]".replace("(1k)", "k"), f"= {c.numerator}/({c.denominator}k)"], ["Integrating to a natural logarithm again", "Confusing the k in the integrand with the k in the limits", "No statement about proportionality"], cw="Show that"))
    return out
U["Q07_U01"] = dict(type="integration (logarithmic, with a parameter)", method="Integrate to a log, apply limits in k, k cancels.", profile={"answer": "rational × ln (rational)"}, gen=q07a, orig="(2/3) ln 4")
U["Q07_U02"] = dict(type="integration (reverse chain rule, with a parameter)", method="Integrate (ax − k)^(−2), apply limits, get c/k.", profile={"answer": "c/k, c a non-integer fraction"}, gen=q07b, orig="2/(3k)")

# Q08 harbour depth D = a + b sin(30t)°
Q08P = ((6, 3, 7.25, 1.5, 4.0, "7:15 am", "1 hour 30 minutes"), (4, 2, 6.75, 2, 2.9, "6:45 am", "2 hours"), (7, 3, 6.5, 2.5, 5.6, "6:30 am", "2 hours 30 minutes"))
def q08_info(a, b, t1, L, d):
    D = lambda tt: a + b * math.sin(math.radians(30 * tt))
    s = (d - a) / b; base = math.degrees(math.asin(s))  # negative
    ang = 360 + base; T = ang / 30
    assert D(t1 + L) < d and t1 + L < T < 12 and all(D(t1 + L + i * 0.01) < d for i in range(int((T - t1 - L) * 100) - 1))
    mins = T * 60; assert abs(mins - round(mins)) > 0.1
    return D(t1), s, ang, T
def q08_stem(a, b):
    return f"The depth of water, D metres, in a harbour on a particular day is modelled by the formula\n\nD = {a} + {b} sin (30t)°   0 ≤ t < 24\n\nwhere t is the number of hours after midnight.\n\n"
def q08a():
    out = []
    for a, b, t1, L, d, ts, Ls in Q08P:
        D1, s, ang, T = q08_info(a, b, t1, L, d)
        out.append(sh("new model and time", q08_stem(a, b) + f"A boat enters the harbour at {ts} and it takes {Ls} to load its cargo.\n\n(a) Find the depth of the water in the harbour when the boat enters the harbour.\n\n(1)", f"{sg(D1)} m",
          ms(("B1", f"D = {a} + {b} sin(30 × {t1}) = awrt {sg(D1)} m (with units)")), [f"t = {t1}", f"D = {a} + {b} sin {30*t1:g}° = {sg(D1)}"], ["Using the wrong t (eg t = 0 or the time in minutes)", "Calculator in radians"], cw="Find"))
    return out
def q08b():
    out = []
    for a, b, t1, L, d, ts, Ls in Q08P:
        D1, s, ang, T = q08_info(a, b, t1, L, d); m1 = timestr(T); alt = timestr(math.ceil(T * 60) / 60)
        out.append(sh("new model and threshold", q08_stem(a, b) + f"A boat enters the harbour at {ts} and it takes {Ls} to load its cargo.\n\nThe boat requires the depth of water to be at least {d} metres before it can leave the harbour.\n\n(b) Find, to the nearest minute, the earliest time the boat can leave the harbour.\n(Solutions based entirely on graphical or numerical methods are not acceptable.)\n\n(4)", m1,
          ms(("M1", f"Sets {a} + {b} sin(30t) = {d} and proceeds to sin(30t) = {s:g}"), ("A1", f"30t = {ang:.1f}° (or {180 - math.degrees(math.asin(s)):.1f}°)"),
             ("dM1", f"Correct method to find the value of t after loading is complete: t = awrt {T:.2f}"), ("A1", f"{m1}" + (f" (or {alt})" if alt != m1 else ""))),
          [f"sin(30t) = {s:g}", f"30t = 360° + ({math.degrees(math.asin(s)):.2f}°) = {ang:.2f}°", f"t = {T:.3f} hours", f"Leaves at {m1}"],
          ["Taking the first solution (before loading has finished)", "Leaving the answer as a number of hours, eg t = " + f"{T:.2f}", "Rounding the depth early"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="modelling (trigonometric)", method="Substitute t in hours into the model.", profile={"answer": "decimal to 3 s.f."}, gen=q08a, orig="4.48 m")
U["Q08_U02"] = dict(type="trigonometry (solving equations in context)", method="Set D equal to the threshold, solve for 30t in the right interval, convert to a time.", profile={"answer": "time to nearest minute"}, gen=q08b, orig="10:46 am")

# Q09 implicit curve x² + p xy + q y² = c
Q09P = ((-4, 6, 72), (-2, 2, 36), (-6, 12, 96))
def q09_info(p, q, c):
    assert p * p - 4 * q < 0
    Y = sp.symbols('Y'); r = sp.Rational(-2 * q, p)  # x = r y on the vertical-tangent line
    ys = sp.solve(sp.Eq((r * Y)**2 + p * r * Y**2 + q * Y**2, c), Y); ys = sorted(ys, key=lambda v: float(v))
    yW = ys[0] if float(r * ys[0]) < 0 else ys[1]; xW = r * yW
    return r, sp.radsimp(xW), sp.radsimp(yW)
def dydx_text(p, q):
    # dy/dx = −(2x + p y)/(p x + 2q y); write as (A y − B x)/(C y − D x) with positive leading like original
    from math import gcd
    g = gcd(gcd(2, abs(p)), gcd(abs(p), 2 * q))
    return f"({fs(F(-p, g)) if -p != g else ''}y − {fs(F(2, g)) if g != 2 else ''}x)/({fs(F(2*q, g))}y − {fs(F(-p, g)) if -p != g else ''}x)", g
def curve(p, q, c): return f"x² − {abs(p)}xy + {q}y² = {c}"
def q09a():
    out = []
    for p, q, c in Q09P:
        dt, g = dydx_text(p, q)
        out.append(sh("new curve", f"[Figure 4: sketch of a closed curve, centred at O]\n\nFigure 4 shows a sketch of the curve with equation {curve(p, q, c)}\n\n(a) Show that dy/dx = {dt}\n\n(4)", f"dy/dx = {dt}",
          ms(("M1", f"Implicit differentiation: either {q}y² → {2*q}y dy/dx or −{abs(p)}xy → −{abs(p)}x dy/dx − {abs(p)}y"), ("A1", f"2x − {abs(p)}x dy/dx − {abs(p)}y + {2*q}y dy/dx = 0"),
             ("M1", "Collects the dy/dx terms and factorises"), ("A1*", f"dy/dx = {dt} with no errors")),
          ["Differentiate each term, product rule on the xy term", "Collect dy/dx terms", "Divide and simplify"], ["Missing the product rule on xy", "Sign slips when collecting terms"], cw="Show that",
          figures=[{"type": "implicit_curve", "equation": curve(p, q, c), "points": ["P (furthest west)", "Q (furthest east)"]}]))
    return out
def q09b():
    out = []
    for p, q, c in Q09P:
        dt, g = dydx_text(p, q); r, xW, yW = q09_info(p, q, c)
        den = f"{fs(F(2*q, g))}y − {fs(F(-p, g)) if -p != g else ''}x"
        out.append(sh("new curve", f"[Figure 4: sketch of the curve, with P the point furthest west and Q the point furthest east of O]\n\nFigure 4 shows a sketch of the curve with equation {curve(p, q, c)}, for which dy/dx = {dt}\n\nThe curve is used to model the shape of a cycle track with both x and y measured in km.\n\nThe points P and Q represent points that are furthest west and furthest east of the origin O, as shown in Figure 4.\n\nUsing dy/dx,\n\n(b) find the exact coordinates of the point P.\n\n(5)", f"P({pe(xW)}, {pe(yW)})",
          ms(("M1", f"Deduces that the denominator is zero: {den} = 0, so x = {pe(r)}y"), ("M1", f"Solves x = {pe(r)}y and {curve(p, q, c)} simultaneously"), ("A1", f"x = ±{pe(abs(xW))} or y = ±{pe(abs(yW))}"),
             ("dM1", "Uses x = {0}y to find the other coordinate".format(pe(r))), ("A1", f"P = ({pe(xW)}, {pe(yW)})", "Both coordinates negative, exact")),
          [f"Furthest west/east: dx/dy = 0 ⇒ {den} = 0", f"x = {pe(r)}y", f"Substitute: y² = {pe(yW**2)}", f"P = ({pe(xW)}, {pe(yW)})"],
          ["Setting the numerator to zero (that gives north/south)", "Choosing the positive (eastern) point", "Not giving exact values"], cw="Find",
          figures=[{"type": "implicit_curve", "equation": curve(p, q, c), "points": ["P (furthest west)", "Q (furthest east)"]}]))
    return out
def q09c():
    out = []
    for p, q, c in Q09P:
        dt, g = dydx_text(p, q); num = f"{fs(F(-p, g)) if -p != g else ''}y − {fs(F(2, g)) if g != 2 else ''}x"
        rr = F(2, -p)  # y = (2/(−p)) x when numerator zero
        out.append(sh("new curve", f"The curve with equation {curve(p, q, c)} models a cycle track, with dy/dx = {dt}\n\n(c) Explain briefly how to find the coordinates of the point that is furthest north of the origin O. (You do not need to carry out this calculation.)\n\n(1)",
          f"Set dy/dx = 0, so {num} = 0 (x = {fs(1/rr) if rr != 1 else ''}y); substitute into {curve(p, q, c)} and take the point with y > 0",
          ms(("B1ft", f"Sets the numerator = 0 ({num} = 0, ie x = {fs(1/rr) if rr != 1 else ''}y), substitutes into the curve and solves, choosing the positive y value")),
          ["Furthest north: dy/dx = 0", "Numerator = 0", "Solve with the curve; take y > 0"], ["Saying 'put x = 0' or 'put y = 0'", "Setting the denominator to zero"], cw="Explain"))
    return out
U["Q09_U01"] = dict(type="calculus (implicit differentiation)", method="Differentiate implicitly with the product rule; collect dy/dx.", profile={"answer": "given"}, gen=q09a, orig="(y − x)/(3y − x)")
U["Q09_U02"] = dict(type="calculus (implicit, vertical tangents)", method="Furthest west/east where the denominator of dy/dx is zero; solve with the curve.", profile={"answer": "exact surd coordinates, both negative"}, gen=q09b, orig="P(−5√3, −5√3/3)")
U["Q09_U03"] = dict(type="calculus (implicit, horizontal tangents)", method="Furthest north where dy/dx = 0.", profile={"answer": "explanation"}, gen=q09c, orig="set y − x = 0, solve with the curve")

# Q10 dH/dt = H cos(kt)/m, H(0) = H0
Q10P = (("0.5", 25, 4), ("0.2", 25, 8), ("0.4", 50, 6))
def q10_info(ks, m, H0):
    k = F(ks); c = 1 / (m * k); return k, c
def q10_stem(ks, m, H0):
    return f"The height above ground, H metres, of a passenger on a roller coaster can be modelled by the differential equation\n\ndH/dt = H cos({ks}t) / {m}\n\nwhere t is the time, in seconds, from the start of the ride.\n\nGiven that the passenger is {H0} m above the ground at the start of the ride,\n\n"
def q10a():
    out = []
    for ks, m, H0 in Q10P:
        k, c = q10_info(ks, m, H0); cs = dec(c)
        Hs, Ts = sp.symbols('H T', positive=True)
        sol = H0 * sp.exp(sp.Rational(c.numerator, c.denominator) * sp.sin(sp.Rational(k.numerator, k.denominator) * Ts))
        assert sp.simplify(sp.diff(sol, Ts) - sol * sp.cos(sp.Rational(k.numerator, k.denominator) * Ts) / m) == 0 and sol.subs(Ts, 0) == H0
        out.append(sh("new model", q10_stem(ks, m, H0) + f"(a) show that H = {H0}e^({cs} sin ({ks}t))\n\n(5)", f"H = {H0}e^({cs} sin({ks}t))",
          ms(("M1", "Separates the variables: ∫ 1/H dH = ∫ (1/{0}) cos({1}t) dt".format(m, ks)), ("M1", f"Integrates both sides: ln H = λ sin({ks}t)"), ("A1", f"ln H = {cs} sin({ks}t) + c"),
             ("dM1", f"Substitutes t = 0, H = {H0} ⇒ c = ln {H0}"), ("A1*", f"Proceeds with at least one correct line to H = {H0}e^({cs} sin({ks}t))")),
          ["Separate", f"ln H = {cs} sin({ks}t) + c", f"c = ln {H0}", f"H = {H0}e^({cs} sin({ks}t))"], ["Omitting the constant of integration", f"Integrating cos({ks}t) to {ks} sin({ks}t)", "Jumping to the given answer"], cw="Show that"))
    return out
def q10b():
    out = []
    for ks, m, H0 in Q10P:
        k, c = q10_info(ks, m, H0); cs = dec(c); Hm = H0 * math.exp(float(c))
        out.append(sh("new model", f"The height above ground, H metres, of a passenger on a roller coaster is modelled by H = {H0}e^({cs} sin ({ks}t)), where t is the time in seconds from the start of the ride.\n\n(b) State the maximum height of the passenger above the ground.\n\n(1)", f"{H0}e^{cs} = {sg(Hm)} m",
          ms(("B1", f"Maximum height = {H0}e^{cs} = awrt {sg(Hm)} m", "Condone lack of units")), ["Maximum when sin = 1", f"{H0}e^{cs}"], ["Using sin = 0", "Giving the starting height"], cw="State"))
    return out
def q10c():
    out = []
    for ks, m, H0 in Q10P:
        k, c = q10_info(ks, m, H0); cs = dec(c); T = 5 * math.pi / (2 * float(k)); Tp = F(5, 2) / k
        out.append(sh("new model", f"The height above ground, H metres, of a passenger on a roller coaster is modelled by H = {H0}e^({cs} sin ({ks}t)), where t is the time in seconds from the start of the ride.\n\nThe passenger reaches the maximum height, for the second time, T seconds after the start of the ride.\n\n(c) Find the value of T.\n\n(2)", f"T = {fs(Tp)}π = {sg(T)}",
          ms(("M1", f"Sets {ks}t = 5π/2"), ("A1", f"T = awrt {sg(T)}")), [f"Second maximum: {ks}t = 5π/2", f"T = {fs(Tp)}π ≈ {sg(T)}"], ["Using π/2 (the first maximum)", "Using 450 (degrees) instead of 5π/2"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="differential equations (separable)", method="Separate, integrate, use the initial condition.", profile={"answer": "given"}, gen=q10a, orig="H = 5e^(0.1 sin 0.25t)")
U["Q10_U02"] = dict(type="modelling (maximum of a model)", method="sin = 1 at the maximum.", profile={"answer": "3 s.f."}, gen=q10b, orig="5.53 m")
U["Q10_U03"] = dict(type="trigonometry (periodic models)", method="Second maximum at kt = 5π/2.", profile={"answer": "3 s.f."}, gen=q10c, orig="31.4")

# Q11 √((1 + a x)/(1 − b x)) expansion, validity, surd approximation
def q11_find():
    res = []
    for a in (6, 8, 3, 5, 9):
        for b in (1, 2, 3):
            if b >= a: continue
            c1 = F(a + b, 2); c2 = F(-a * a, 8) + F(a * b, 4) + F(3 * b * b, 8)
            if c2 >= 0 or c1.denominator == 1: continue
            for n in range(a + 2, 40):
                x0 = F(1, n); R = (1 + a * x0) / (1 - b * x0); N = R.numerator * R.denominator
                if squarefree(N) and N not in (6,) and N < 60:
                    res.append((a, b, n, c1, c2, R, N))
    return res
Q11P = None
def q11p():
    out = []
    for a, b, n in ((6, 1, 8), (8, 1, 22), (12, 3, 21)):
        c1 = F(a + b, 2); c2 = F(-a * a, 8) + F(a * b, 4) + F(3 * b * b, 8); x0 = F(1, n)
        R = (1 + a * x0) / (1 - b * x0); N = R.numerator * R.denominator
        assert c2 < 0 and c1.denominator > 1 and squarefree(N) and a * x0 < 1 and N != 6
        out.append((a, b, n, c1, c2, R, N))
    return out
def q11a():
    out = []
    for a, b, n, c1, c2, R, N in q11p():
        out.append(sh("new expansion", f"(a) Use binomial expansions to show that √((1 + {a}x)/(1 − {b if b != 1 else ''}x)) ≈ 1 + {fs(c1)}x − {fs(-c2)}x²\n\n(6)", f"1 + {fs(c1)}x − {fs(-c2)}x²",
          ms(("B1", f"Writes as (1 + {a}x)^(1/2)(1 − {b if b != 1 else ''}x)^(−1/2) o.e."), ("M1", f"Attempts the binomial expansion of (1 + {a}x)^(1/2): 1 + ½({a}x) + (½)(−½)/2!({a}x)²"),
             ("M1", f"Attempts the binomial expansion of (1 − {b if b != 1 else ''}x)^(−1/2): 1 + (−½)(−{b if b != 1 else ''}x) + (−½)(−3/2)/2!(−{b if b != 1 else ''}x)²"),
             ("A1", f"Both correct: (1 + {fs(F(a,2))}x − {fs(F(a*a,8))}x²)(1 + {fs(F(b,2))}x + {fs(F(3*b*b,8))}x²)"), ("dM1", "Multiplies out to find the x and x² terms"), ("A1*", f"1 + {fs(c1)}x − {fs(-c2)}x² cso, with the x² terms shown")),
          [f"(1 + {a}x)^½ ≈ 1 + {fs(F(a,2))}x − {fs(F(a*a,8))}x²", f"(1 − {b if b != 1 else ''}x)^(−½) ≈ 1 + {fs(F(b,2))}x + {fs(F(3*b*b,8))}x²", f"x²: −{fs(F(a*a,8))} + {fs(F(a*b,4))} + {fs(F(3*b*b,8))} = {fs(c2)}"],
          ["Not squaring the coefficient of x inside the bracket", "Writing down the given answer without the x² working", "Sign errors in the (−½)(−3/2) term"], cw="Show that"))
    return out
def q11b():
    out = []
    bad = {6: F(1, 4), 8: F(1, 2), 12: F(1, 4)}
    for a, b, n, c1, c2, R, N in q11p():
        xb = bad[a]; assert xb > F(1, a)
        out.append(sh("new expansion", f"√((1 + {a}x)/(1 − {b if b != 1 else ''}x)) ≈ 1 + {fs(c1)}x − {fs(-c2)}x²\n\nA student substitutes x = {fs(xb)} into both sides of this approximation in an attempt to find an approximation to √{(1+a*xb)/(1-b*xb)}".replace(f"√{(1+a*xb)/(1-b*xb)}", "a surd") + f"\n\n(b) Give a reason why the student should not use x = {fs(xb)}\n\n(1)",
          f"The expansion is only valid for |x| < 1/{a}, and x = {fs(xb)} is outside this", ms(("B1", f"The expansion is valid for |x| < 1/{a}; x = {fs(xb)} > 1/{a} so it should not be used", f"Accept |{a}x| < 1 with {a} × {fs(xb)} > 1")),
          [f"(1 + {a}x)^½ needs |{a}x| < 1", f"|x| < 1/{a}"], [f"Using |x| < 1 (from the other bracket)", "Saying the answer is 'not accurate' with no reason"], cw="Give"))
    return out
def q11c():
    out = []
    for a, b, n, c1, c2, R, N in q11p():
        x0 = F(1, n); rhs = 1 + c1 * x0 + c2 * x0 * x0; q = R.denominator
        # √R = √N / q  ⇒ √N ≈ q × rhs
        appr = q * rhs; assert appr.denominator > 1
        out.append(sh("new expansion and surd", f"Given that √((1 + {a}x)/(1 − {b if b != 1 else ''}x)) ≈ 1 + {fs(c1)}x − {fs(-c2)}x²,\n\n(c) Substitute x = {fs(x0)} into\n\n√((1 + {a}x)/(1 − {b if b != 1 else ''}x)) = 1 + {fs(c1)}x − {fs(-c2)}x²\n\nto obtain an approximation to √{N}. Give your answer as a fraction in its simplest form.\n\n(3)", f"√{N} ≈ {fs(appr)}",
          ms(("M1", f"Substitutes x = {fs(x0)} into 1 + {fs(c1)}x − {fs(-c2)}x²"), ("A1", f"Obtains {fs(rhs)}"), ("A1", f"Uses √({fs(R)}) = √{N}/{q} to get √{N} ≈ {fs(appr)}")),
          [f"LHS = √({fs(R)}) = √{N}/{q}", f"RHS = {fs(rhs)}", f"√{N} ≈ {q} × {fs(rhs)} = {fs(appr)}"], ["Arithmetic slips with the fractions", f"Forgetting to multiply by {q}", "Giving a decimal"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="algebra (binomial expansion, rational powers)", method="Expand both brackets to x², multiply.", profile={"answer": "given"}, gen=q11a, orig="1 + (5/2)x − (5/8)x²")
U["Q11_U02"] = dict(type="algebra (validity of binomial expansions)", method="Validity |ax| < 1.", profile={"answer": "reason"}, gen=q11b, orig="|x| < 1/4")
U["Q11_U03"] = dict(type="algebra (approximation using an expansion)", method="Substitute a small x; relate LHS to the surd.", profile={"answer": "non-integer fraction"}, gen=q11c, orig="√6 ≈ 1183/484")

# Q12 V = A p^t
Q12P = (("painting", 1, 2003, 18000, 2010, 26500, 60000), ("rare guitar", 1, 2005, 4200, 2013, 7300, 15000), ("vintage motorbike", 1, 2000, 9500, 2006, 12800, 25000))
def q12_info(Y1, v1, Y2, v2, th, Y0):
    t1, t2 = Y1 - Y0, Y2 - Y0; p = (v2 / v1) ** (1 / (t2 - t1)); A = v1 / p ** t1
    pr = round(p, 4); Ar = float(f"{A:.3g}")
    T = math.log(th / A) / math.log(p); Tr = math.log(th / Ar) / math.log(pr)
    assert int(T) == int(Tr) and 0.15 < T % 1 < 0.85
    return t1, t2, p, A, pr, Ar, T
def q12():
    out = []
    for item, Y0m, Y1, v1, Y2, v2, th in Q12P:
        Y0 = {2003: 1999, 2005: 2002, 2000: 1995}[Y1]
        t1, t2, p, A, pr, Ar, T = q12_info(Y1, v1, Y2, v2, th, Y0); yr = Y0 + int(T)
        Arf = f"{int(Ar):,}".replace(',', ' ') if Ar >= 10000 else str(int(Ar))
        out.append(sh("new item and data", f"The value, £V, of a {item} t years after it was first valued on 1st January {Y0}, is modelled by the equation\n\nV = Apᵗ   where A and p are constants\n\nGiven that the value of the {item} was £{v1:,} on 1st January {Y1} and £{v2:,} on 1st January {Y2}".replace(',', ' ') + f"\n\n(a) (i) find p to 4 decimal places,\n(ii) show that A is approximately {Arf}\n\n(4)\n\n(b) With reference to the model, interpret\n(i) the value of the constant A,\n(ii) the value of the constant p.\n\n(2)\n\nUsing the model,\n\n(c) find the year during which the value of the {item} first exceeds £{th:,}".replace(',', ' ') + "\n\n(4)",
          f"(a) p = {pr:.4f}, A ≈ {Arf}; (b) A: the value of the {item} on 1st January {Y0}; p: the value rises by {100*(pr-1):.2f}% each year; (c) {yr}",
          ms(("M1", f"(a) Substitutes both points: {v1} = Ap^{t1} and {v2} = Ap^{t2}, divides to get p^{t2-t1} = {v2}/{v1}"), ("A1", f"(a) p = {pr:.4f}"), ("M1", f"(a) Substitutes their p into either equation to find A"), ("A1*", f"(a) A = {A:.0f}... ≈ {Arf}"),
             ("B1", f"(b)(i) A is the value of the {item} on 1st January {Y0}"), ("B1", f"(b)(ii) The value of the {item} increases by {100*(pr-1):.2f}% each year (p is the proportional increase per year)", "Not 'the amount the value increases by'"),
             ("M1", f"(c) Sets {Arf} × {pr:.4f}ᵗ = {th}"), ("dM1", f"(c) t = log_{pr:.4f}({th}/{Arf}) (uses logs correctly)"), ("A1", f"(c) t = {T:.1f} (awrt)"), ("A1", f"(c) cso {yr}")),
          [f"p^{t2-t1} = {fs(F(v2, v1))}", f"p = {p:.6f} ≈ {pr:.4f}", f"A = {v1}/p^{t1} = {A:.1f}", f"t = {T:.2f} ⇒ during {yr}"],
          [f"Using t = {Y1} rather than t = {t1}", "Not showing A is approximately the given value", "Interpreting p as the amount of increase", f"Answering {yr+1} or {yr-1} by misreading t"], cw="Find"))
    return out
U["Q12_U01"] = dict(type="modelling (exponential, logs)", method="Divide equations to find p; substitute for A; interpret; solve with logs.", profile={"givens": "money, years", "answer": "p 4 d.p., year"}, gen=q12, orig="p = 1.0658, A ≈ 24 800, 2022")

# Q13 ∫_0^b c x √(x + a) dx
def q13():
    out = []
    X = sp.symbols('X', nonnegative=True)
    for a, b, c in ((3, 6, 1), (5, 4, 3), (2, 7, 3)):
        v = sp.nsimplify(sp.integrate(c * X * sp.sqrt(X + a), (X, 0, b)))
        v = sp.radsimp(v); rat, srd = v.as_coeff_add()
        coef = sp.Rational(srd[0] / sp.sqrt(a)) if srd else 0
        from math import gcd
        r1, r2 = sp.Rational(rat), sp.Rational(coef)
        L = sp.ilcm(r1.q, r2.q); n1, n2 = int(r1 * L), int(r2 * L); g = gcd(n1, abs(n2))
        fac = sp.Rational(g, L); in1, in2 = n1 // g, n2 // g
        assert sp.simplify(fac * (in1 + in2 * sp.sqrt(a)) - v) == 0 and in1 > 0 and in2 > 0
        tgt = f"({pe(fac)})({in1} {sgn(in2)} {abs(in2) if abs(in2) != 1 else ''}√{a})"
        out.append(sh("new integrand and limit", f"Show that\n\n∫ from 0 to {b} of {c}x√(x + {a}) dx = {tgt}\n\n(7)", tgt,
          ms(("M1", f"Chooses a suitable method: substitution u = x + {a} (or u² = x + {a}) or integration by parts"), ("B1", "Correct dx in terms of du (eg dx = du, or dx = 2u du)"),
             ("M1", f"Obtains an integral of the correct form, eg ∫ {c}(u − {a})u^½ du"), ("dM1", "Integrates to the form Au^(5/2) + Bu^(3/2) (or equivalent by parts)"),
             ("A1", f"Correct integrated expression, eg {fs(F(2*c,5))}u^(5/2) − {fs(F(2*a*c,3))}u^(3/2)"), ("ddM1", f"Uses the correct limits ({a + b} and {a} for u = x + {a}) the correct way round"), ("A1*", f"{tgt} cso with sufficient working")),
          [f"u = x + {a}: ∫ from {a} to {a+b} of {c}(u − {a})√u du", f"= [{fs(F(2*c,5))}u^(5/2) − {fs(F(2*a*c,3))}u^(3/2)]", f"= {tgt}"],
          ["Not converting dx to du", "Poor expansion of (u − a)√u", "Not changing the limits", "Jumping to the given answer"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="integration (substitution or parts)", method="Substitute u = x + a, integrate powers, use limits.", profile={"answer": "given: fraction × (integer + integer√n)"}, gen=q13, orig="(32/15)(2 + √2)")

# Q14 x = a + b sin t, y = c + d cos 2t
Q14P = ((2, 1, 3, 1), (4, 2, 7, 4), (3, 2, 9, 6))   # a, b, c, d
def q14_info(a, b, c, d):
    Y0 = c + d; m = F(2 * d, b * b); assert m.denominator == 1
    xt = a + F(1, 2 * m); assert a - b < xt < a + b
    kt = xt + Y0 - m * (xt - a)**2; ke = a + b + Y0 - m * b * b
    assert kt.denominator > 1 and ke < kt
    return Y0, int(m), kt, ke
def para(a, b, c, d): return f"x = {a} + {b if b != 1 else ''}sin t,   y = {c} + {d if d != 1 else ''}cos 2t,   0 ≤ t < 2π"
def cart(Y0, m, a): return f"y = {Y0} − {m if m != 1 else ''}(x − {a})²"
def q14a():
    out = []
    for a, b, c, d in Q14P:
        Y0, m, kt, ke = q14_info(a, b, c, d)
        out.append(sh("new parametric curve", f"A curve C has parametric equations\n\n{para(a, b, c, d)}\n\n(a) Show that all points on C satisfy {cart(Y0, m, a)}\n\n(2)", cart(Y0, m, a),
          ms(("M1", "Attempts to use cos 2t = 1 − 2sin²t in an attempt to eliminate t"), ("A1*", f"Proceeds to {cart(Y0, m, a)} without error")),
          [f"sin t = (x − {a})/{b}", f"y = {c} + {d}(1 − 2 sin²t)", cart(Y0, m, a)], ["Using cos 2t = 2cos²t − 1 and getting stuck", "Errors in squaring (x − a)/b"], cw="Show that"))
    return out
def q14bc():
    out = []
    for a, b, c, d in Q14P:
        Y0, m, kt, ke = q14_info(a, b, c, d); ey = Y0 - m * b * b
        out.append(sh("new parametric curve", f"A curve C has parametric equations\n\n{para(a, b, c, d)}\n\nAll points on C satisfy {cart(Y0, m, a)}\n\n(b) (i) Sketch the curve C.\n(ii) Explain briefly why C does not include all points of {cart(Y0, m, a)},  x ∈ ℝ\n\n(3)\n\nThe line with equation x + y = k, where k is a constant, intersects C at two distinct points.\n\n(c) State the range of values of k, writing your answer in set notation.\n\n(5)",
          f"(b) ∩-shaped parabola arc from ({a-b}, {ey}) to ({a+b}, {ey}), vertex ({a}, {Y0}); x = {a} + {b if b != 1 else ''}sin t so {a-b} ≤ x ≤ {a+b}; (c) {{k : {ke} ≤ k < {fs(kt)}}}",
          ms(("M1", "(b)(i) A ∩-shaped parabola"), ("A1", f"(b)(i) Fully correct with ends at ({a-b}, {ey}) and ({a+b}, {ey})"), ("B1", f"(b)(ii) Suitable reason, eg as x = {a} + {b if b != 1 else ''}sin t, {a-b} ≤ x ≤ {a+b}"),
             ("B1", f"(c) Finds the lower value k = {ke} (line through ({a+b}, {ey}))"), ("M1", f"(c) Finds where x + y = k meets {cart(Y0, m, a)} and proceeds to a 3TQ in x (or y)"),
             ("A1", "(c) Correct 3TQ"), ("M1", f"(c) Uses b² − 4ac = 0 to find k = {fs(kt)}"), ("A1", f"(c) {{k : {ke} ≤ k < {fs(kt)}}}", "Set notation needed; correct inequality signs")),
          [f"Domain {a-b} ≤ x ≤ {a+b}", f"End point ({a+b}, {ey}) gives k = {ke}", f"Tangent: discriminant 0 ⇒ k = {fs(kt)}", f"{ke} ≤ k < {fs(kt)}"],
          ["Drawing the whole parabola", "Using the left end point instead of the right", "Wrong inequality at the lower end (the end point is on C)", "Not using set notation"],
          figures=[{"type": "parametric_sketch", "cartesian": cart(Y0, m, a), "x_range": [a - b, a + b]}]))
    return out
U["Q14_U01"] = dict(type="parametric equations (eliminating t)", method="cos 2t = 1 − 2sin²t.", profile={"answer": "given"}, gen=q14a, orig="y = 6 − (x − 3)²")
U["Q14_U02"] = dict(type="parametric equations (restricted domain, intersections)", method="Domain from sin t; tangent by discriminant; end point gives the lower bound.", profile={"answer": "set notation, integer ≤ k < fraction"}, gen=q14bc, orig="{k : 7 ≤ k < 37/4}")

fixall(U)

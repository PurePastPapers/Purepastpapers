"""ExamKI shadows for Edexcel A-level Maths 9MA0 October 2020 Paper 1 (Pure). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2020_OCTOBER_01"
U = {}
SKIP = {"Q08_U01": "2-mark recall of the model n = Ae^(kt); the only changes possible (±k, other letters) give the same answer"}
k_ = sp.symbols('k')

# Q01 binomial (1 + ax)^(1/2) and approximating √n
Q01P = ((9, F(1, 81), 10, 3), (16, F(1, 256), 17, 4), (4, F(1, 100), 26, 5))
def q01():
    out = []
    for a, xv, n, m in Q01P:
        c = [F(1), F(a, 2), -F(a * a, 8), F(a**3, 16)]
        assert 1 + a * xv == F(n, m * m)
        ex = f"1 + {fs(c[1])}x − {fs(-c[2])}x² + {fs(c[3])}x³"
        out.append(sh("new expansion", f"(a) Find the first four terms, in ascending powers of x, of the binomial expansion of\n\n(1 + {a}x)^(1/2)\n\ngiving each term in simplest form.\n\n(3)\n\n(b) Explain how you could use x = {fs(xv)} in the expansion to find an approximation for √{n}\n\nThere is no need to carry out the calculation.\n\n(2)",
          f"(a) {ex}; (b) with x = {fs(xv)}, (1 + {a}x)^(1/2) = √({n}/{m*m}) = √{n}/{m}, so √{n} ≈ {m} × (1 + {fs(c[1])}({fs(xv)}) − ...)",
          ms(("M1", "(a) Correct binomial form for at least the x² or x³ term with n = 1/2"), ("A1", f"(a) 1 + {fs(c[1])}x + ..."), ("A1", f"(a) {ex}"),
             ("M1", f"(b) Substitutes x = {fs(xv)} into (1 + {a}x)^(1/2) to get √({n}/{m*m}) = √{n}/{m}"), ("A1ft", f"(b) Multiplies the value of the expansion by {m} to approximate √{n}")),
          ["(1 + y)^(1/2) = 1 + (1/2)y − (1/8)y² + (1/16)y³", f"y = {a}x", f"x = {fs(xv)} gives √{n}/{m}"], ["Not raising the coefficient to the power", "Forgetting to multiply by " + str(m)], cw="Find"))
    return out
U["Q01_U01"] = dict(type="binomial expansion (rational power)", method="Expand (1+ax)^(1/2); choose x so 1 + ax = n/m².", profile={"answer": "integer coefficients; explanation"}, gen=q01, orig="1 + 4x − 8x² + 32x³; x = 1/32 gives √5/2")

# Q02 logs: a^(cp − d) = b^N
Q02P = ((5, 2, 1, 3, 200), (6, 4, 3, 7, 180), (3, 5, 2, 8, 120))
def q02():
    out = []
    for a, c, d, b, N in Q02P:
        p = (N * math.log(b) / math.log(a) + d) / c; assert abs(p * 10 - round(p * 10)) > 0.05 * 1 and f"{p:.1f}" != "81.6"
        out.append(sh("new numbers", f"By taking logarithms of both sides, solve the equation\n\n{a}^({c}p − {d}) = {b}^{N}\n\ngiving the value of p to one decimal place.\n\n(3)".replace('(1p', '(p'), f"p = {p:.1f}",
          ms(("M1", f"({c}p − {d})log {a} = {N} log {b}"), ("dM1", "Rearranges to p = ..."), ("A1", f"p = awrt {p:.1f}")),
          ["Take logs of both sides", "Power law brings down the indices", "Make p the subject"], ["Taking log of the base only", "Dividing before adding " + str(d)], cw="Solve"))
    return out
U["Q02_U01"] = dict(type="logarithms (exponential equations)", method="Take logs, power law, rearrange.", profile={"answer": "1 d.p."}, gen=q02, orig="p = 81.6")

# Q03 3D vectors trapezium
Q03P = (((1, 4, -3), (2, -1, 3), 3), ((4, -2, 5), (-1, 3, 2), 4), ((-3, 6, 2), (1, -2, -4), 3))
def v3(v):
    s = ""
    for c, e in zip(v, "ijk"):
        if c == 0: continue
        a = abs(c); t = f"{'' if a == 1 else a}{e}"
        s += (("−" if c < 0 else "") + t) if not s else ((" − " if c < 0 else " + ") + t)
    return s
def q03():
    out = []
    for A, d, kk in Q03P:
        B = tuple(a + b for a, b in zip(A, d)); C = tuple(kk * x for x in d)
        BC = tuple(c - b for b, c in zip(B, C)); assert any(BC[i] * A[j] != BC[j] * A[i] for i in range(3) for j in range(3))
        out.append(sh("new points", f"Relative to a fixed origin O\n• point A has position vector {v3(A)}\n• point B has position vector {v3(B)}\n• point C has position vector {v3(C)}\n\n(a) Find AB (the vector from A to B)\n\n(2)\n\n(b) Show that quadrilateral OABC is a trapezium, giving reasons for your answer.\n\n(2)",
          f"(a) AB = {v3(d)}; (b) OC = {v3(C)} = {kk}AB, so OC is parallel to AB and OABC is a trapezium",
          ms(("M1", "(a) AB = OB − OA"), ("A1", f"(a) {v3(d)}"), ("M1", f"(b) States OC = {kk}AB"), ("A1", "(b) Explains that OC is parallel to AB, so OABC is a trapezium")),
          ["AB = b − a", f"Spot OC = {kk} × AB", "One pair of parallel sides"], ["AB = a − b", "Claiming a parallelogram", "No reason given"], cw="Show"))
    return out
U["Q03_U01"] = dict(type="vectors (3D, parallel)", method="AB = b − a; OC a multiple of AB.", profile={"answer": "integer vector; reason"}, gen=q03, orig="i − 8j + 2k; OC = 2AB")

# Q04 inverse and composite rational function
Q04P = ((4, -5, 3, 6), (2, 3, 1, 5), (6, -7, 5, 9))
def q04_f(a, b, c): return f"({lin(a, b)})/(x − {c})"
def q04a():
    out = []
    for a, b, c, v in Q04P:
        xv = F(c * v + b, v - a); assert xv != F(7, 4)
        out.append(sh("new function", f"The function f is defined by\n\nf(x) = {q04_f(a, b, c)}   x ∈ ℝ, x ≠ {c}\n\n(a) Find f⁻¹({v})\n\n(2)", fs(xv),
          ms(("M1", f"Sets {q04_f(a, b, c)} = {v} and solves (or finds f⁻¹(x) and substitutes)"), ("A1", f"{fs(xv)} oe")),
          [f"f⁻¹({v}) is the x with f(x) = {v}", f"{lin(a, b)} = {v}(x − {c})"], ["Calculating f(" + str(v) + ")", "Calculating 1/f(" + str(v) + ")"], cw="Find"))
    return out
def q04b():
    out = []
    for a, b, c, v in Q04P:
        X = sp.symbols('X'); f = lambda z: (a * z + b) / (z - c)
        ff = sp.factor(sp.together(f(f(x)))); num, den = sp.fraction(ff)
        num = sp.expand(num); den = sp.expand(den); lc = sp.Poly(den, x).LC(); num = sp.expand(num / lc); den = sp.expand(den / lc)
        A1, B1 = sp.Poly(num, x).all_coeffs(); D1 = sp.Poly(den, x).all_coeffs()[1]
        dtxt = f"x {'+' if D1 > 0 else '−'} {abs(D1)}"
        assert (A1, B1, D1) != (2, -7, -3)
        out.append(sh("new function", f"The function f is defined by\n\nf(x) = {q04_f(a, b, c)}   x ∈ ℝ, x ≠ {c}\n\n(b) Show that ff(x) = (ax + b)/({dtxt}) where a and b are integers to be found.\n\n(3)",
          f"ff(x) = ({lin(A1, B1)})/({dtxt}): a = {A1}, b = {B1}",
          ms(("M1", f"ff(x) = ({a}f(x) {sgn(b)} {abs(b)})/(f(x) − {c}) with f(x) substituted".replace('(1f', '(f')), ("dM1", f"Multiplies numerator and denominator by (x − {c}) to simplify"), ("A1", f"({lin(A1, B1)})/({dtxt})")),
          ["Substitute f(x) into f", f"Multiply through by (x − {c})", "Collect terms"], ["Finding f(x) × f(x)", "Sign errors expanding brackets"], cw="Show"))
    return out
U["Q04_U01"] = dict(type="functions (inverse)", method="Solve f(x) = value.", profile={"answer": "fraction"}, gen=q04a, orig="7/4")
U["Q04_U02"] = dict(type="functions (composite)", method="Substitute and simplify a compound fraction.", profile={"answer": "integers a, b"}, gen=q04b, orig="a = 2, b = −7")

# Q05 gears: arithmetic and geometric
Q05P = ((6, 30, 128, 4, 3), (5, 24, 102, 2, 4), (6, 32, 140, 3, 5))
def q05(part):
    out = []
    for N, s1, sN, ga, gg in Q05P:
        d = F(sN - s1, N - 1); va = s1 + (ga - 1) * d; r = (sN / s1) ** (1 / (N - 1)); vg = s1 * r ** (gg - 1)
        if part == "a":
            out.append(sh("new car", f"A car has {N} forward gears.\n\nThe fastest speed of the car\n• in 1st gear is {s1} km h⁻¹\n• in {N}th gear is {sN} km h⁻¹\n\nGiven that the fastest speed of the car in successive gears is modelled by an arithmetic sequence,\n\n(a) find the fastest speed of the car in {['', '1st', '2nd', '3rd', '4th', '5th'][ga]} gear.\n\n(3)", f"{dec(va)} km h⁻¹",
              ms(("M1", f"Uses {sN} = {s1} + {N-1}d ⇒ d = {dec(d)}"), ("M1", f"Uses {s1} + {ga-1} × d"), ("A1", f"{dec(va)} km h⁻¹")),
              [f"d = ({sN} − {s1})/{N-1}", f"u_{ga} = {s1} + {ga-1}d"], [f"Dividing by {N} instead of {N-1}", "Using the wrong term number"], cw="Find"))
        else:
            out.append(sh("new car", f"A car has {N} forward gears.\n\nThe fastest speed of the car\n• in 1st gear is {s1} km h⁻¹\n• in {N}th gear is {sN} km h⁻¹\n\nGiven that the fastest speed of the car in successive gears is modelled by a geometric sequence,\n\n(b) find the fastest speed of the car in {['', '1st', '2nd', '3rd', '4th', '5th'][gg]} gear.\n\n(3)", f"{sg(vg)} km h⁻¹",
              ms(("M1", f"Uses {sN} = {s1}r^{N-1} ⇒ r = {r:.4f}"), ("M1", f"Uses {s1} × r^{gg-1}"), ("A1", f"awrt {sg(vg)} km h⁻¹")),
              [f"r = ({sN}/{s1})^(1/{N-1})", f"u_{gg} = {s1}r^{gg-1}"], [f"Using power {N}", "Rounding r too early"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="sequences (arithmetic model)", method="Find d from first and last terms.", profile={"answer": "1 d.p."}, gen=lambda: q05("a"), orig="62.8 km/h")
U["Q05_U02"] = dict(type="sequences (geometric model)", method="Find r from first and last terms.", profile={"answer": "3 s.f."}, gen=lambda: q05("b"), orig="86.7 km/h")

# Q06 R sin(x + α) and a temperature model
Q06P = ((3, 1, 18, 2), (1, 3, 6, 3), (2, 3, 15, 1))
def q06():
    out = []
    for a, b, base, sh_ in Q06P:
        R2 = a*a + b*b; al = math.atan2(b, a); tmax = 12 / math.pi * (math.pi / 2 + sh_ - al)
        assert 0 < tmax < 24 and abs(tmax * 60 - math.floor(tmax*60) - 0.5) > 0.1
        hh, mm = divmod(int(round(tmax * 60)), 60)
        sa = "" if a == 1 else str(a); sb = "" if b == 1 else str(b)
        out.append(sh("new coefficients", f"(a) Express {sa}sin x + {sb}cos x in the form R sin(x + α) where R and α are constants, R > 0 and 0 < α < π/2\n\nGive the exact value of R and give the value of α in radians to 3 decimal places.\n\n(3)\n\nThe temperature, θ °C, inside a room on a given day is modelled by the equation\n\nθ = {base} + {sa}sin(πt/12 − {sh_}) + {sb}cos(πt/12 − {sh_})   0 ⩽ t < 24\n\nwhere t is the number of hours after midnight.\n\nUsing the equation of the model and your answer to part (a),\n\n(b) deduce the maximum temperature of the room during this day,\n\n(1)\n\n(c) find the time of day when the maximum temperature occurs, giving your answer to the nearest minute.\n\n(3)",
          f"(a) √{R2} sin(x + {al:.3f}); (b) {base} + √{R2} = {base + math.sqrt(R2):.2f} °C; (c) t = {tmax:.2f}, so {hh:02d}:{mm:02d} ({timestr(tmax)})",
          ms(("B1", f"R = √{R2}"), ("M1", f"tan α = {fs(F(b, a))} ⇒ α = ..."), ("A1", f"α = {al:.3f}"), ("B1ft", f"(b) ({base} + √{R2}) °C or awrt {base + math.sqrt(R2):.2f} °C"),
             ("M1", f"(c) πt/12 − {sh_} + {al:.3f} = π/2 ⇒ t = ..."), ("A1", f"t = awrt {tmax:.1f}"), ("A1", f"{hh:02d}:{mm:02d} or {timestr(tmax)}")),
          [f"R² = {a}² + {b}²", f"tan α = {b}/{a}", "Maximum when the sine equals 1", "Convert decimal hours to hours and minutes"], ["tan α = a/b the wrong way round", "Using degrees", "Giving t as a decimal, not a time"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="trigonometry (R-form modelling)", method="R and α; max = base + R; solve argument = π/2.", profile={"answer": "surd R, 3 d.p. α, time"}, gen=q06, orig="√5 sin(x + 1.107); 7.24 °C; 13:14")

# Q07 inequalities for a region between a parabola and a line
Q07P = ((-1, 4, 7), (-3, 5, 23), (-4, 2, 10))
def q07():
    out = []
    for h, kk, c in Q07P:
        a = F(c - kk, h * h); m = F(c - kk, -h)
        curve = f"{fs(a) if a != 1 else ''}(x {'+' if h < 0 else '−'} {abs(h)})² + {kk}"
        out.append(sh("new curve and line", f"A sketch shows a curve C with equation y = f(x) and a straight line l. The curve C meets l at the points ({h}, {kk}) and (0, {c}).\n\nThe region R is the finite region bounded by C and l (it lies above C and below l).\n\nGiven that\n• f(x) is a quadratic function in x\n• ({h}, {kk}) is the minimum turning point of y = f(x)\n\nuse inequalities to define R.\n\n(5)".replace('(-', '(−'),
          f"{curve} < y < {lin(m, c)} (or with ⩽)",
          ms(("M1", "Attempts the gradient of l"), ("A1", f"y = {lin(m, c)}"), ("M1", f"Uses the vertex form y = a(x {'+' if h < 0 else '−'} {abs(h)})² + {kk} with (0, {c}) to find a"), ("A1", f"y = {curve}"), ("B1ft", f"{curve} < y < {lin(m, c)} o.e.")),
          ["Line through two points", "Vertex form of a quadratic", "Region is above the curve and below the line"], ["Inequality signs the wrong way", "Using y = ax² + c ignoring the vertex"], cw="Use"))
    return out
U["Q07_U01"] = dict(type="inequalities (regions)", method="Line equation; quadratic from vertex; region between.", profile={"answer": "inequality"}, gen=q07, orig="3(x + 2)² + 13 < y < 6x + 25")

# Q09 f(x) = a(x² − b)e^(−cx): derivative, stationary points, ranges
Q09P = ((3, 6, 2), (2, 3, 1), (5, 12, 2))
def ex(cn, xv):
    p = -cn * xv
    return "" if p == 0 else f"e^{p}".replace("-", "−") if p != 1 else "e"
def q09_info(a, b, c):
    f = a * (x**2 - b) * sp.exp(-c * x); fp = sp.factor(sp.diff(f, x))
    roots = sorted(sp.solve(sp.diff(f, x), x)); assert len(roots) == 2 and all(r.is_integer for r in roots)
    pts = [(r, sp.simplify(f.subs(x, r))) for r in roots]
    return f, fp, roots, pts
def q09a():
    out = []
    for a, b, c in Q09P:
        f, fp, roots, pts = q09_info(a, b, c)
        q = sp.expand(sp.simplify(sp.diff(f, x) * sp.exp(c * x))); g = sp.gcd_terms(q); cont = sp.Poly(q, x).content() if False else math.gcd(*[int(v) for v in sp.Poly(q, x).all_coeffs()])
        inner = sp.expand(-q / cont); r1, r2 = roots
        inner_txt = poly([-v for v in sp.Poly(inner, x).all_coeffs()][::-1], 'x')
        inner_txt = f"{-r1*r2} + {fs(-sp.Poly(inner,x).all_coeffs()[1])}x − x²".replace("+ 1x", "+ x").replace("+ 2x", "+ 2x")
        ftxt = f"{a}(x² − {b})e^({'−' + str(c) if c != 1 else '−'}x)"
        out.append(sh("new function", f"f(x) = {ftxt}   x ∈ ℝ\n\n(a) Show that f′(x) = {cont}({inner_txt})e^({'−' + str(c) if c != 1 else '−'}x)\n\n(3)", f"f′(x) = {cont}({inner_txt})e^({'−' + str(c) if c != 1 else '−'}x) (shown)",
          ms(("M1", "Product rule: e^(−cx) × derivative of the bracket + bracket × (−c)e^(−cx)"), ("A1", f"f′(x) = {2*a}xe^(−{c}x) − {a*c}(x² − {b})e^(−{c}x)".replace('−1x', '−x')), ("A1*", "Factorises fully to the given answer")),
          ["Product rule", "Factor out the exponential", "Collect terms"], ["Forgetting the chain-rule factor −" + str(c), "Sign errors"], cw="Show"))
        out[-1]["_data"] = (cont, inner_txt)
    for s in out: s.pop("_data")
    return out
def q09bc():
    out = []
    for a, b, c in Q09P:
        f, fp, roots, pts = q09_info(a, b, c)
        (x1, y1), (x2, y2) = pts
        gmin = 2 * y1; h0 = 2 * f.subs(x, 0) - 3; hmax = 2 * y2 - 3
        assert y1 < 0 < y2 and roots[0] < 0 < roots[1]
        SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
        def ept(co, pw):
            co = int(co); pw = int(pw)
            e = "e" if pw == 1 else "e" + str(pw).translate(SUP)
            return ("−" if co < 0 else "") + ("" if abs(co) == 1 else str(abs(co))) + e
        def ft(xv): return ept(a * (xv**2 - b), -c * xv)
        out.append(sh("new function", f"f(x) = {a}(x² − {b})e^({'−' + str(c) if c != 1 else '−'}x)   x ∈ ℝ\n\nThe stationary points of y = f(x) occur where x² − {roots[0] + roots[1]}x − {-roots[0]*roots[1]} = 0\n\n(b) Hence find, in simplest form, the exact coordinates of the stationary points of the curve y = f(x).\n\n(3)\n\nThe function g and the function h are defined by\n\ng(x) = 2f(x)   x ∈ ℝ\nh(x) = 2f(x) − 3   x ⩾ 0\n\n(c) Find (i) the range of g\n\n(ii) the range of h\n\n(3)".replace("x² − 1x", "x² − x"),
          f"(b) ({x1}, {ft(x1)}) and ({x2}, {ft(x2)}); (c)(i) g(x) ⩾ {ept(2*a*(x1**2-b), -c*x1)}; (ii) {h0} ⩽ h(x) ⩽ {ept(2*a*(x2**2-b), -c*x2)} − 3",
          ms(("B1", f"(b) x = {x1}, {x2}"), ("M1", "(b) Substitutes one x value to find y"), ("A1", f"(b) ({x1}, {ft(x1)}) and ({x2}, {ft(x2)})"),
             ("B1ft", f"(c)(i) g(x) ⩾ {ept(2*a*(x1**2-b), -c*x1)}"), ("M1", f"(c)(ii) Finds h(0) = {h0} and identifies it as the lower bound"), ("A1", f"(c)(ii) {h0} ⩽ h(x) ⩽ {ept(2*a*(x2**2-b), -c*x2)} − 3")),
          ["Solve the quadratic", "Substitute into f", "g doubles y-values; h is restricted to x ⩾ 0 so its minimum is at x = 0"], [f"Using f({x1}) as the minimum of h", "Strict inequalities at attained values"], cw="Find"))
    return out
U["Q09_U01"] = dict(type="differentiation (product rule, exponentials)", method="Product rule and factorise.", profile={"answer": "given"}, gen=q09a, orig="8(2 + x − x²)e^(−2x)")
U["Q09_U02"] = dict(type="functions (stationary points, ranges)", method="Exact coordinates; range from minimum; restricted domain endpoint.", profile={"answer": "exact e-powers"}, gen=q09bc, orig="(−1, −4e²), (2, 8e⁻⁴); g ⩾ −8e²; −19 ⩽ h ⩽ 16e⁻⁴ − 3")

# Q10 substitution x = u² + 1 then partial fractions
Q10P = ((5, 5, 1, 2, 10), (2, 4, 3, 5, 17), (6, 3, 1, 2, 5))
def q10():
    out = []
    for c, a, b, x1, x2 in Q10P:
        u1, u2 = sp.sqrt(x1 - 1), sp.sqrt(x2 - 1); assert u1.is_integer and u2.is_integer
        u = sp.symbols('u'); I = sp.integrate(2 * c / (u * (a + b * u)), (u, u1, u2)); val = sp.nsimplify(sp.exp(sp.simplify(I)))
        assert val.is_rational and val != F(49, 36)
        K = F(2 * c, a)
        out.append(sh("new integral", f"(a) Use the substitution x = u² + 1 to show that\n\n∫ from {x1} to {x2} of {c}/((x − 1)({a} + {b if b != 1 else ''}√(x − 1))) dx = ∫ from p to q of {2*c}/(u({a} + {b if b != 1 else ''}u)) du\n\nwhere p and q are positive constants to be found.\n\n(4)\n\n(b) Hence, using algebraic integration, show that\n\n∫ from {x1} to {x2} of {c}/((x − 1)({a} + {b if b != 1 else ''}√(x − 1))) dx = ln a\n\nwhere a is a rational constant to be found.\n\n(6)",
          f"(a) p = {u1}, q = {u2}; (b) a = {fs(val)}",
          ms(("B1", "dx = 2u du"), ("M1", "Substitutes fully into the integrand"), ("B1", f"p = {u1}, q = {u2}"), ("A1*", f"Simplifies to {2*c}/(u({a} + {b if b != 1 else ''}u))"),
             ("M1", f"Partial fractions: {2*c}/(u({a} + {b if b != 1 else ''}u)) = A/u + B/({a} + {b if b != 1 else ''}u)"), ("A1", f"{fs(K)}/u − {fs(K*b)}/({a} + {b if b != 1 else ''}u)"),
             ("dM1", f"Integrates to {fs(K) if K != 1 else ''}ln u − {fs(K) if K != 1 else ''}ln({a} + {b if b != 1 else ''}u)"), ("A1ft", "Correct integration"), ("M1", f"Applies limits {u1} and {u2} and combines logs"), ("A1", f"ln({fs(val)})")),
          ["dx = 2u du; √(x − 1) = u; x − 1 = u²", "Change the limits", "Partial fractions", "Combine logs with the power law"], ["Not changing limits", "Forgetting the 1/" + str(b) + " factor when integrating" if b != 1 else "Not using the power law to write a single log"], cw="Show"))
    return out
U["Q10_U01"] = dict(type="integration (substitution and partial fractions)", method="x = u² + 1, partial fractions, ln laws.", profile={"answer": "rational a"}, gen=q10, orig="p = 2, q = 3; a = 49/36")

# Q11 two intersecting circles
Q11P = ((64, 12, 50), (81, 14, 45), (144, 18, 60))
def q11_info(R2, d, r2):
    R, r = math.sqrt(R2), math.sqrt(r2)
    xA = (R2 - r2 + d*d) / (2 * d); yA = math.sqrt(R2 - xA * xA); ang = 2 * math.atan(yA / xA)
    beta = math.acos((d - xA) / r); per = R * (2 * math.pi - ang) + r * (2 * math.pi - 2 * beta)
    assert d > R and d - r < R
    return xA, yA, ang, beta, per
def q11_stem(R2, d, r2):
    return f"Circle C₁ has equation x² + y² = {R2}\nCircle C₂ has equation (x − {d})² + y² = {r2}\n\nThe circles meet at points A and B.\n\n"
def q11a():
    out = []
    for o in Q11P:
        R2, d, r2 = o; xA, yA, ang, beta, per = q11_info(*o); assert sg(ang) != "0.635"
        out.append(sh("new circles", q11_stem(*o) + f"(a) Show that angle AOB = {sg(ang)} radians to 3 significant figures, where O is the origin.\n\n(4)", f"x = {fs(F(R2 - r2 + d*d, 2*d))}, y = ±{yA:.4f}; angle AOB = 2 tan⁻¹({yA:.4f}/{xA:.4f}) = {ang:.4f} = {sg(ang)} (shown)",
          ms(("M1", f"Subtracts the equations to find x = {fs(F(R2 - r2 + d*d, 2*d))}"), ("A1", f"y = ±√({R2} − x²) = ±{yA:.3f}"), ("M1", "Uses trigonometry (or the cosine rule) in triangle OAB to find angle AOB"), ("A1*", f"{ang:.4f}… = {sg(ang)}")),
          ["Solve simultaneously", "Half angle: tan = y/x", "Double it"], ["Using degrees", "Forgetting to double"], cw="Show"))
    return out
def q11b():
    out = []
    for o in Q11P:
        R2, d, r2 = o; xA, yA, ang, beta, per = q11_info(*o); perR = math.sqrt(R2) * (2 * math.pi - float(sg(ang))) + math.sqrt(r2) * (2 * math.pi - 2 * beta)
        out.append(sh("new circles", q11_stem(*o) + f"Angle AOB = {sg(ang)} radians to 3 significant figures, where O is the origin.\n\nThe shaded region is the region inside C₁ or inside C₂ (or both), so its boundary is made up of the major arc of C₁ and the major arc of C₂ between A and B.\n\n(b) Find the perimeter of the shaded region, giving your answer to one decimal place.\n\n(4)", f"{per:.1f}",
          ms(("M1", f"Major arc of C₁: {fs(F(int(math.isqrt(R2))))} × (2π − {ang:.3f}) = {math.sqrt(R2)*(2*math.pi - ang):.2f}"), ("M1", f"Angle at the centre of C₂: cos β = ({d} − {xA:.3f})/√{r2}, β = {beta:.4f}"), ("dM1", f"Adds √{r2} × (2π − 2β)"), ("A1", f"{per:.1f}" + (f" (accept {perR:.1f} from the rounded angle {sg(ang)})" if f"{perR:.1f}" != f"{per:.1f}" else ""))),
          ["Arc length = rθ with θ in radians", "Find the angle at the centre of C₂", "Add both major arcs"], ["Using minor arcs", "Using r² instead of r"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="circles (intersection, radians)", method="Solve simultaneously, trig for the angle.", profile={"answer": "given 3 s.f."}, gen=q11a, orig="0.635 rad")
U["Q11_U02"] = dict(type="radians (arc length)", method="Major arcs of both circles.", profile={"answer": "1 d.p."}, gen=q11b, orig="89.7")

# Q12 identity and equation
Q12A = (("sec θ − cos θ ≡ sin θ tan θ", "θ ≠ (90 + 180n)°", "sec θ = 1/cos θ", "(1 − cos²θ)/cos θ = sin²θ/cos θ = sin θ × (sin θ/cos θ)"),
        ("sin θ + cos θ cot θ ≡ cosec θ", "θ ≠ (180n)°", "cot θ = cos θ/sin θ", "(sin²θ + cos²θ)/sin θ = 1/sin θ"),
        ("cos θ + sin θ tan θ ≡ sec θ", "θ ≠ (90 + 180n)°", "tan θ = sin θ/cos θ", "(cos²θ + sin²θ)/cos θ = 1/cos θ"))
def q12a():
    out = []
    for idt, cond, use, mid in Q12A:
        out.append(sh("new identity", f"In this question you must show all stages of your working.\n\n(a) Show that\n\n{idt}   {cond}   n ∈ ℤ\n\n(3)", f"Proof: using {use}, LHS = {mid} ≡ RHS",
          ms(("B1", f"States or uses {use}"), ("M1", "Writes as a single fraction and uses sin²θ + cos²θ ≡ 1"), ("A1*", f"{mid}, completing the proof")), ["Convert to sin and cos", "Common denominator", "Pythagorean identity"], ["Working on both sides without linking", "Missing steps"], cw="Show"))
    return out
Q12B = (70, 110, 20)
def q12b():
    out = []
    for c in Q12B:
        sols = sorted({90} | {xx for xx in range(1, 180) if (3 * xx - c - xx) % 180 == 0})
        sols = [s for s in sols if all(((3 * s - c) % 180) != 0 for _ in [0])]
        assert len(sols) == 3 and sols != [25, 90, 115]
        out.append(sh("new equation", f"In this question you must show all stages of your working. Solutions relying entirely on calculator technology are not acceptable.\n\nGiven that cosec θ − sin θ ≡ cos θ cot θ,\n\n(b) hence, or otherwise, solve for 0 < x < 180°\n\ncosec x − sin x = cos x cot(3x − {c}°)\n\n(5)", f"x = {', '.join(str(s) + '°' for s in sols)}",
          ms(("M1", f"cos x cot x = cos x cot(3x − {c}°) ⇒ cot x = cot(3x − {c}°) ⇒ x = 3x − {c}°"), ("A1", f"x = {sols[0] if sols[0] != 90 else sols[1]}°"), ("M1", f"x + 180° = 3x − {c}°"), ("A1", f"x = {[s for s in sols if s != 90][1]}°"), ("B1", "Deduces cos x = 0 ⇒ x = 90°")),
          ["Use the identity to rewrite the left side", "Do not divide by cos x: cos x = 0 gives a solution", "cot repeats every 180°"], ["Cancelling cos x and losing x = 90°", "Missing the second cot solution"], cw="Solve"))
    return out
U["Q12_U01"] = dict(type="trigonometry (proving identities)", method="Write in sin/cos, single fraction, Pythagoras.", profile={"answer": "proof"}, gen=q12a, orig="cosec θ − sin θ ≡ cos θ cot θ")
U["Q12_U02"] = dict(type="trigonometry (equations)", method="Factor cos x; cot periodicity.", profile={"answer": "3 angles"}, gen=q12b, orig="25°, 90°, 115°")

# Q13 periodic sequence
Q13P = ((3, 6, 50), (4, 4, 62), (6, 6, 100))
def q13_info(p, q, N):
    a2 = k_ * (p + q) / p; a3 = k_ * (a2 + q) / a2; a4 = sp.together(k_ * (a3 + q) / a3)
    num = sp.Poly(sp.numer(sp.together(a4 - p)), k_); quad = sp.factor(num.as_expr());
    roots = [r for r in sp.solve(num.as_expr(), k_) if r != 0]; assert len(roots) == 2
    kc = [r for r in roots if r * (p + q) / p == p][0]; kp = [r for r in roots if r != kc][0]
    seq = [sp.Integer(p)]
    for i in range(2): seq.append(sp.simplify(kp * (seq[-1] + q) / seq[-1]))
    s = (N // 3) * sum(seq) + sum(seq[:N % 3])
    mon = sp.Poly(sp.expand((k_ - roots[0]) * (k_ - roots[1])), k_).all_coeffs()
    return kc, kp, seq, s, mon
def q13_stem(p, q):
    return f"A sequence of numbers a₁, a₂, a₃, … is defined by\n\naₙ₊₁ = k(aₙ + {q})/aₙ   n ∈ ℕ\n\nwhere k is a constant.\n\nGiven that\n• the sequence is a periodic sequence of order 3\n• a₁ = {p}\n\n"
def q13a():
    out = []
    for p, q, N in Q13P:
        kc, kp, seq, s, mon = q13_info(p, q, N); qt = poly(mon, 'k')
        out.append(sh("new sequence", q13_stem(p, q) + f"(a) show that\n\n{qt} = 0\n\n(3)", f"{qt} = 0 (shown)",
          ms(("M1", f"Uses the formula with a₁ = {p}: a₂ = {fs(F(p+q, p)) if p+q != p else ''}k".replace("1k", "k")), ("M1", "Finds a₃ in terms of k and sets a₄ = a₁"), ("A1*", f"{qt} = 0")),
          [f"a₂ = {fs(F(p+q, p))}k", "a₃ = k(a₂ + " + str(q) + ")/a₂", f"a₄ = {p}"], ["Setting a₃ = a₁ (order 2)", "Algebra slips clearing fractions"], cw="Show"))
    return out
def q13bc():
    out = []
    for p, q, N in Q13P:
        kc, kp, seq, s, mon = q13_info(p, q, N); qt = poly(mon, 'k'); assert s != -80
        out.append(sh("new sequence", q13_stem(p, q) + f"so that {qt} = 0\n\n(b) For this sequence explain why k ≠ {kc}\n\n(1)\n\n(c) Find the value of\n\nΣ from r = 1 to {N} of aᵣ\n\n(3)",
          f"(b) if k = {kc}, every term is {p} (a₂ = {p}), so the sequence would have period 1, not 3; (c) {s}",
          ms(("B1", f"(b) k = {kc} gives a constant sequence {p}, {p}, {p}, … (period 1)"), ("B1", f"(c) k = {kp}, terms {seq[0]}, {seq[1]}, {seq[2]}, …"), ("M1", f"(c) {N // 3} × ({seq[0]} + {seq[1]} + {seq[2]}) + {' + '.join(str(v) for v in seq[:N % 3])}".replace('+ -', '− ')), ("A1", f"(c) {s}")),
          [f"k = {kc}: constant", f"k = {kp}: cycle {seq[0]}, {seq[1]}, {seq[2]}", f"{N} = 3 × {N // 3} + {N % 3}"], ["Using 80 terms pattern wrongly / miscounting the leftover terms", "Using k = " + str(kc)], cw="Find"))
    return out
U["Q13_U01"] = dict(type="sequences (periodic, recurrence)", method="Iterate three times, set a₄ = a₁.", profile={"answer": "given quadratic"}, gen=q13a, orig="k² + k − 2 = 0")
U["Q13_U02"] = dict(type="sequences (periodic sums)", method="Reject the constant case; cycle sums.", profile={"answer": "integer"}, gen=q13bc, orig="k = 1 constant; −80")

# Q14 deflating balloon
Q14P = ((30, 6, 10), (50, 10, 30), (20, 4, 10))
def q14_stem(): return "A large spherical balloon is deflating.\n\nAt time t seconds the balloon has radius r cm and volume V cm³\n\nThe volume of the balloon is modelled as decreasing at a constant rate.\n\n"
Q14A = (("A spherical balloon is deflating. At time t seconds the balloon has radius r cm and surface area A cm².\n\nThe surface area of the balloon is modelled as decreasing at a constant rate.", "dr/dt = −k/r", "A = 4πr², dA/dr = 8πr", "k = c/(8π)"),
        ("A cube of ice is melting. At time t seconds the cube has edge length x cm and volume V cm³\n\nThe volume of the cube is modelled as decreasing at a constant rate.", "dx/dt = −k/x²", "V = x³, dV/dx = 3x²", "k = c/3"),
        ("A cube of ice is melting. At time t seconds the cube has edge length x cm and surface area A cm²\n\nThe surface area of the cube is modelled as decreasing at a constant rate.", "dx/dt = −k/x", "A = 6x², dA/dx = 12x", "k = c/12"))
def q14a():
    out = []
    for stem, res, d, kk in Q14A:
        out.append(sh("new shape/quantity", stem + f"\n\n(a) Using this model, show that\n\n{res}\n\nwhere k is a positive constant.\n\n(3)", f"{res} (shown), with {kk}",
          ms(("B1", "Rate of change of the quantity = −c (constant rate of decrease)"), ("M1", f"{d}, and uses the chain rule"), ("A1*", f"{res} with {kk}")),
          ["Write the quantity in terms of the length", "Chain rule", "Name the constant"], ["Missing the negative sign", "Wrong derivative of the formula"], cw="Show"))
    return out
def q14bc():
    out = []
    for r0, t1, r1 in Q14P:
        rate = F(r0**3 - r1**3, t1); tend = F(r0**3) / rate; assert tend != F(40, 7)
        out.append(sh("new numbers", q14_stem() + f"so that dr/dt = −k/r² where k is a positive constant.\n\nGiven that\n• the initial radius of the balloon is {r0} cm\n• after {t1} seconds the radius of the balloon is {r1} cm\n• the volume of the balloon continues to decrease at a constant rate until the balloon is empty\n\n(b) solve the differential equation to find a complete equation linking r and t.\n\n(5)\n\n(c) Find the limitation on the values of t for which the equation in part (b) is valid.\n\n(2)",
          f"(b) r³ = {r0**3} − {fs(rate)}t; (c) 0 ⩽ t ⩽ {fs(tend)} ({float(tend):.2f} s)",
          ms(("M1", "Separates: r² dr = −k dt and integrates"), ("A1", "r³/3 = −kt + c"), ("M1", f"t = 0, r = {r0} ⇒ c"), ("M1", f"t = {t1}, r = {r1} ⇒ k"), ("A1", f"r³ = {r0**3} − {fs(rate)}t"),
             ("M1", f"(c) Sets r³ = 0 (or {r0**3} − {fs(rate)}t ⩾ 0)"), ("A1ft", f"(c) Valid for 0 ⩽ t ⩽ {fs(tend)} s")),
          ["Separate variables", "Two conditions give two constants", "Balloon empty when r = 0"], ["Forgetting the constant of integration", "Using the radius as the volume"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="differential equations (forming)", method="Chain rule with V = (4/3)πr³.", profile={"answer": "given"}, gen=q14a, orig="dr/dt = −k/r²")
U["Q14_U02"] = dict(type="differential equations (solving, validity)", method="Separate, two conditions, r = 0 limit.", profile={"answer": "exact fractions"}, gen=q14bc, orig="r³ = 64000 − 11200t; t ⩽ 40/7")

# Q15 x² tan y = a
Q15P = (6, 12, 15)
def q15a():
    out = []
    for a in Q15P:
        out.append(sh("new constant", f"The curve C has equation\n\nx² tan y = {a}   0 < y < π/2\n\n(a) Show that\n\ndy/dx = −{2*a}x/(x⁴ + {a*a})\n\n(4)", f"dy/dx = −{2*a}x/(x⁴ + {a*a}) (shown)",
          ms(("M1", "Differentiates implicitly (or writes y = arctan(" + str(a) + "/x²))"), ("A1", f"2x tan y + x² sec²y dy/dx = 0"), ("M1", f"Uses sec²y = 1 + tan²y with tan y = {a}/x²"), ("A1*", f"dy/dx = −{2*a}x/(x⁴ + {a*a})")),
          ["Product rule / implicit differentiation", "sec²y = 1 + tan²y", "Substitute tan y and simplify"], ["Forgetting dy/dx on the sec² term", "sec² y = 1 − tan² y"], cw="Show"))
    return out
def q15b():
    out = []
    for a in Q15P:
        X4 = F(a * a, 3); assert X4 != 27
        out.append(sh("new constant", f"The curve C has equation x² tan y = {a}, 0 < y < π/2, and\n\ndy/dx = −{2*a}x/(x⁴ + {a*a})\n\n(b) Prove that C has a point of inflection at x = ⁴√{fs(X4)}\n\n(3)".replace("⁴√" + fs(X4), "⁴√" + fs(X4) if X4.denominator == 1 else "(" + fs(X4) + ")^(1/4)"), f"d²y/dx² = −{2*a}({a*a} − 3x⁴)/(x⁴ + {a*a})² = 0 when x⁴ = {fs(X4)}, and it changes sign there, so it is a point of inflection",
          ms(("M1", "Quotient rule on dy/dx"), ("A1", f"d²y/dx² = (−{2*a}(x⁴ + {a*a}) + {8*a}x⁴)/(x⁴ + {a*a})², which is 0 when x⁴ = {fs(X4)}"), ("A1", "Shows d²y/dx² changes sign either side (or d³y/dx³ ≠ 0) and concludes a point of inflection")),
          ["Differentiate dy/dx", "Set d²y/dx² = 0", "Check the sign change"], ["Only showing d²y/dx² = 0", "Quotient rule sign error"], cw="Prove"))
    return out
U["Q15_U01"] = dict(type="differentiation (implicit, trig)", method="Implicit differentiation with sec² = 1 + tan².", profile={"answer": "given"}, gen=q15a, orig="dy/dx = −18x/(x⁴ + 81)")
U["Q15_U02"] = dict(type="differentiation (points of inflection)", method="Second derivative zero with sign change.", profile={"answer": "proof"}, gen=q15b, orig="x = ⁴√27")

# Q16 proof by contradiction: difference of squares
Q16P = ((2, 1, 9), (3, 1, 49), (4, 1, 81))
def q16():
    out = []
    for a, b, n in Q16P:
        assert not any(a*a*p*p - b*b*q*q == n for p in range(1, 200) for q in range(1, 400))
        pairs = [(d, n // d) for d in range(1, int(math.isqrt(n)) + 1) if n % d == 0]
        out.append(sh("new equation", f"Prove by contradiction that there are no positive integers p and q such that\n\n{a*a}p² − q² = {n}\n\n(4)", f"Assume integers exist: ({a}p − q)({a}p + q) = {n}; factor pairs {', '.join(f'{u} × {v}' for u, v in pairs)} each give a non-integer p or q = 0: contradiction",
          ms(("M1", f"Assumes there are positive integers p and q such that {a*a}p² − q² = {n}"), ("M1", f"Factorises: ({a}p − q)({a}p + q) = {n} and considers factor pairs"), ("A1", "Correct deductions for every factor pair: " + "; ".join(f"{a}p − q = {u}, {a}p + q = {v} ⇒ p = {fs(F(u + v, 2*a))}, q = {fs(F(v - u, 2))}" for u, v in pairs)), ("A1", "Each case fails (p not an integer or q not positive), contradiction, so no such p and q exist")),
          ["Assume the opposite", "Difference of two squares", "Check every factor pair (both positive since " + f"{a}p + q > 0)"], ["Missing a factor pair", "No conclusion"], cw="Prove"))
    return out
U["Q16_U01"] = dict(type="proof (contradiction)", method="Difference of squares and factor pairs.", profile={"answer": "proof"}, gen=q16, orig="4p² − q² = 25: pairs 1×25, 5×5")
fixall(U)

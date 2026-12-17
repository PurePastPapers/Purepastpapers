"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2024 Paper 1, units Q01_U01 to Q07_U01 (part a)."""
from ek9 import *
import sympy as sp
U = {}; SKIP = {}
x, h, k = sp.symbols('x h k')
def c1(c):
    """coefficient text with 1 omitted"""
    return "" if c == 1 else str(c)
def pol(a, b, c):
    """a x^2 + b x + c as text with proper signs, coefficient 1 omitted"""
    s = ""
    for co, v in ((a, "x²"), (b, "x"), (c, "")):
        if co == 0: continue
        m = abs(co); t = (c1(m) + v) if v else str(m)
        s += (("−" if co < 0 else "") + t) if not s else (" − " if co < 0 else " + ") + t
    return s
def lin(p, q): return pol(0, p, q)
def fac(r): return f"(x + {-r})" if r < 0 else f"(x − {r})"
def fq(v):
    v = F(v); return fs(v) if v.denominator == 1 else f"({fs(v)})"

# ---------------- Q01 factor theorem, parameter k
Q01P = ((2, 2, 11, 5, 6), (4, 2, 15, 18, 8), (5, 2, 14, 8, 10))   # r, a, b, c, k
def q01():
    out = []
    for r, a, b, c, kk in Q01P:
        g = a*x**3 - b*x**2 + (k + c)*x + k
        assert sp.solve(g.subs(x, r), k) == [kk] and kk != 12 and kk > 0 and c > 0
        v3, v2 = a*r**3, b*r**2; lin_c = r*c; s1 = v3 - v2 + lin_c
        assert s1 + (r + 1)*kk == 0
        out.append(sh("new cubic and factor", f"g(x) = {a}x³ − {b}x² + (k + {c})x + k\n\nwhere k is a constant.\n\nGiven that (x − {r}) is a factor of g(x), find the value of k.\n\n(3)", f"k = {kk}",
          ms(("M1", f"Attempts g({r}) = 0: {a}({r})³ − {b}({r})² + {r}(k + {c}) + k = 0", f"May be scored for {v3} − {v2} + {r}(k + {c}) + k = 0", f"Attempting g(−{r}) = 0 scores M0"),
             ("M1", f"Solves the linear equation: {r + 1}k + {s1} = 0 ⇒ k = ..."), ("A1", f"k = {kk}")),
          [f"(x − {r}) is a factor, so g({r}) = 0", f"{v3} − {v2} + {r}k + {lin_c} + k = 0", f"{r + 1}k + {s1} = 0", f"k = {kk}"],
          [f"Using g(−{r}) = 0 instead of g({r}) = 0", "Dropping the bracket and not multiplying k by the x value", "Arithmetic slip with the signs of the cubic and quadratic terms"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="algebra (factor theorem with a parameter)", method="Set g(r) = 0, solve the linear equation in k.", profile={"givens": "integers, positive factor", "answer": "positive integer"}, gen=q01, orig="k = 12")

# ---------------- Q02 binomial (1 - px)^(1/2) and validity
Q02P = ((5, 7), (7, 5), (11, 3))   # p, N: x = (1 - N)/p
def q02_terms(p):
    c = [F(1)]
    n = F(1, 2); coef = F(1)
    for i in range(1, 4):
        coef = coef*(n - (i - 1))/i; c.append(coef*(-p)**i)
    return c
def q02_str(p):
    c = q02_terms(p); assert c[1] == F(-p, 2) and c[2] == F(-p*p, 8) and c[3] == F(-p**3, 16)
    return f"1 − {fq(p/F(2))}x − {fq(F(p*p, 8))}x² − {fq(F(p**3, 16))}x³"
def q02a():
    out = []
    for p, N in Q02P:
        ans = q02_str(p)
        out.append(sh("new coefficient", f"(a) Find, in ascending powers of x, the first four terms of the binomial expansion of\n\n(1 − {p}x)^(1/2)\n\ngiving each term in simplest form.\n\n(3)", ans,
          ms(("M1", f"Attempt at the binomial expansion with n = 1/2 and the correct structure for term 3 or term 4, eg (1/2)(−1/2)/2! (−{p}x)² or (1/2)(−1/2)(−3/2)/3! (−{p}x)³"),
             ("A1", f"Correct unsimplified expansion: 1 + (1/2)(−{p}x) + (1/2)(−1/2)/2! (−{p}x)² + (1/2)(−1/2)(−3/2)/3! (−{p}x)³", f"or at least two correct simplified terms from −({fs(F(p, 2))})x, −({fs(F(p*p, 8))})x², −({fs(F(p**3, 16))})x³"),
             ("A1", ans, "Decimal equivalents if exact")),
          [f"Use (1 + y)^n = 1 + ny + n(n − 1)y²/2! + n(n − 1)(n − 2)y³/3! with n = 1/2 and y = −{p}x", f"Term in x: (1/2)(−{p}x) = −({fs(F(p, 2))})x", f"Term in x²: (1/2)(−1/2)/2 × {p*p}x² = −({fs(F(p*p, 8))})x²", f"Term in x³: (1/2)(−1/2)(−3/2)/6 × (−{p**3})x³ = −({fs(F(p**3, 16))})x³"],
          [f"Forgetting to raise {p} to the power with the x term", "Sign errors when −px is squared and cubed", "Ignoring the coefficient of x in the bracket", "Not simplifying the coefficients"], cw="Find"))
    return out
def q02b():
    out = []
    for p, N in Q02P:
        xv = F(1 - N, p); assert 1 - p*xv == N and abs(xv) > F(1, p) and int(math.isqrt(N))**2 != N and xv < 0
        out.append(sh("new coefficient and surd", f"The binomial expansion of (1 − {p}x)^(1/2) is to be used.\n\n(b) Give a reason why x = −{fs(-xv)} should not be used in the expansion to find an approximation to √{N}\n\n(1)",
          f"The expansion is valid for |x| < {fs(F(1, p))}, and x = −{fs(-xv)} is outside this range",
          ms(("B1", f"Expansion valid for |x| < 1/{p} (−1/{p} < x < 1/{p}) and x = −{fs(-xv)} is outside this range", f"Accept: valid for |{p}x| < 1 and {p}x = −{fs(-xv*p)}, so not valid", "Do not accept vague statements such as 'it is too big' or 'outside the range' with no range given")),
          [f"(1 + y)^n is valid for |y| < 1, here y = −{p}x so |x| < 1/{p}", f"|−{fs(-xv)}| = {fs(-xv)} > 1/{p}, so the expansion does not converge"],
          ["Giving a vague statement without stating the range of validity", "Comparing the expansion value with √" + str(N) + " instead of using the range"], cw="Give a reason"))
    return out
U["Q02_U01"] = dict(type="binomial expansion (fractional power)", method="Expand (1 − px)^(1/2) to four terms.", profile={"answer": "fraction coefficients"}, gen=q02a, orig="1 − (9/2)x − (81/8)x² − (729/16)x³")
U["Q02_U02"] = dict(type="binomial expansion (validity)", method="State |x| < 1/p and compare.", profile={"answer": "range of validity"}, gen=q02b, orig="Valid for |x| < 1/9; x = −2/9 is outside")

# ---------------- Q03 root bracketing, derivative, Newton-Raphson
Q03P = ((1, 3), (3, 5), (1, 4))   # f = c x + a tan(x/2) on (pi, 3pi/2)
def q03_f(c, a): return lambda t: c*t + a*math.tan(t/2)
def q03_fp(c, a): return lambda t: c + (a/2)/math.cos(t/2)**2
def q03_vals(c, a):
    f, fp = q03_f(c, a), q03_fp(c, a); lo, hi = math.pi + 1e-9, 3*math.pi/2 - 1e-9
    assert f(hi) > 0 and f(lo) < 0
    for _ in range(200):
        m = (lo + hi)/2
        if f(m) < 0: lo = m
        else: hi = m
    root = (lo + hi)/2; l = math.floor(root*10)/10; u = l + 0.1; u = round(u, 1); l = round(l, 1)
    assert 0.2 < root*10 - math.floor(root*10) < 0.8 and f(l) < 0 < f(u) and math.pi < l and u < 3*math.pi/2 and abs(f(l)) > 0.05 and abs(f(u)) > 0.05
    x1 = u - f(u)/fp(u); assert abs(x1 - root) < 0.05 and round(x1, 3) != 3.672
    return root, l, u, x1
def q03_fs(c, a): return f"{c1(c)}x + {a}tan(½x)"
def q03_dstr(c, a):
    co = F(a, 2); return f"{c} + {fq(co) if co != 1 else ''}sec²(½x)" if c != 1 else f"1 + {fq(co) if co != 1 else ''}sec²(½x)"
def q03a():
    out = []
    for c, a in Q03P:
        root, l, u, x1 = q03_vals(c, a); f = q03_f(c, a)
        out.append(sh("new function", f"f(x) = {q03_fs(c, a)}    π < x < 3π/2    (x in radians)\n\nGiven that the equation f(x) = 0 has a single root α,\n\n(a) show that α lies in the interval [{l}, {u}]\n\n(2)", f"f({l}) = {sf(f(l))} < 0 and f({u}) = {sf(f(u))} > 0; sign change and f continuous, so {l} ≤ α ≤ {u}",
          ms(("M1", f"Attempts f({l}) and f({u}), at least one correct to 1 s.f. (rounded or truncated), and considers signs: f({l}) = {sf(f(l))}… < 0 and f({u}) = {sf(f(u))}… > 0", "Use of degrees is M0"),
             ("A1*", f"Both values correct to 1 s.f., a reference to the sign change, a reference to f being continuous, and a conclusion such as 'hence there is a root in [{l}, {u}]'")),
          [f"f({l}) = {l} + {a}tan({l/2}) = {sf(f(l))}", f"f({u}) = {sf(f(u))}", "f is continuous on the interval and changes sign, so it contains a root"],
          ["Working in degrees", "Omitting the statement that f is continuous", "Not giving a conclusion"], cw="Show that"))
    return out
def q03b():
    out = []
    for c, a in Q03P:
        ans = f"f′(x) = {q03_dstr(c, a)}"
        out.append(sh("new function", f"f(x) = {q03_fs(c, a)}    π < x < 3π/2    (x in radians)\n\n(b) Find f′(x)\n\n(2)", ans,
          ms(("M1", "Uses tan(½x) → …sec²(½x)"), ("A1", ans + " oe")),
          ["d/dx tan(kx) = k sec²(kx) with k = 1/2", ans], ["Writing the derivative of tan(½x) as sec²(½x) without the factor of 1/2", "Differentiating tan as sec"], cw="Find"))
    return out
def q03c():
    out = []
    for c, a in Q03P:
        root, l, u, x1 = q03_vals(c, a); f, fp = q03_f(c, a), q03_fp(c, a); r3 = f"{x1:.3f}"
        assert abs(x1 - float(r3)) > 1e-5
        out.append(sh("new function", f"f(x) = {q03_fs(c, a)}    π < x < 3π/2    (x in radians)\n\nf′(x) = {q03_dstr(c, a)}\n\n(c) Using {u} as a first approximation for α, apply the Newton–Raphson method once to obtain a second approximation for α. Give your answer to 3 decimal places.\n\n(2)", f"α ≈ {r3}",
          ms(("M1", f"Attempts {u} − f({u})/f′({u}) = {u} − ({sf(f(u), 4)})/({sf(fp(u), 4)}) (N.B. f({u}) = {sf(f(u), 3)}… and f′({u}) = {sf(fp(u), 3)}…)", "Must show a correct Newton–Raphson formula with values at least 3 s.f."),
             ("A1", f"awrt {r3}")),
          [f"x₁ = x₀ − f(x₀)/f′(x₀) with x₀ = {u}", f"f({u}) = {sf(f(u), 4)}, f′({u}) = {sf(fp(u), 4)}", f"x₁ = {sf(x1, 5)}… = {r3} (3 d.p.)"],
          ["Using degrees on the calculator", "Adding f/f′ instead of subtracting", "Using the wrong derivative"], cw="Apply"))
    return out
U["Q03_U01"] = dict(type="numerical methods (change of sign)", method="Evaluate f at both ends, sign change, continuity.", profile={"givens": "radians", "answer": "conclusion"}, gen=q03a, orig="f(3.6) = −0.686 < 0, f(3.7) = 0.212 > 0; root in [3.6, 3.7]")
U["Q03_U02"] = dict(type="numerical methods (differentiate and Newton-Raphson)", method="d/dx tan(½x), one NR step to 3 d.p.", profile={"answer": "f′ and 3 d.p. value"}, gen=None, orig="f′(x) = 1 + ½sec²(½x); 3.672")
def q03bc():
    out = []
    for c, a in Q03P:
        root, l, u, x1 = q03_vals(c, a); f, fp = q03_f(c, a), q03_fp(c, a); r3 = f"{x1:.3f}"; ds = q03_dstr(c, a)
        assert abs(x1 - float(r3)) > 1e-5
        out.append(sh("new function", f"f(x) = {q03_fs(c, a)}    π < x < 3π/2    (x in radians)\n\n(b) Find f′(x)\n\n(2)\n\n(c) Using {u} as a first approximation for α, apply the Newton–Raphson method once to obtain a second approximation for α. Give your answer to 3 decimal places.\n\n(2)", f"(b) f′(x) = {ds}; (c) α ≈ {r3}",
          ms(("M1", "Uses tan(½x) → …sec²(½x)"), ("A1", f"f′(x) = {ds} oe"),
             ("M1", f"Attempts {u} − f({u})/f′({u}) with their f′ (N.B. f({u}) = {sf(f(u), 3)}… and f′({u}) = {sf(fp(u), 3)}…)", "A correct Newton–Raphson formula with values at least 3 s.f."), ("A1", f"awrt {r3}")),
          ["d/dx tan(½x) = ½sec²(½x), so f′(x) = " + ds, f"x₁ = {u} − f({u})/f′({u})", f"f({u}) = {sf(f(u), 4)}, f′({u}) = {sf(fp(u), 4)}", f"x₁ = {sf(x1, 5)}… = {r3} (3 d.p.)"],
          ["Missing the factor 1/2 when differentiating tan(½x)", "Using degrees on the calculator", "Adding f/f′ instead of subtracting"], cw="Find"))
    return out
U["Q03_U02"]["gen"] = q03bc

# ---------------- Q04 differentiation from first principles
Q04P = ((3, 0), (1, 4), (2, 5))   # y = m x^2 + n x
def q04():
    out = []
    for m, n in Q04P:
        fx = m*x**2 + n*x; chord = sp.expand((fx.subs(x, x + h) - fx)/h); assert sp.expand(chord - (2*m*x + m*h + n)) == 0
        d = f"{2*m}x" + (f" + {n}" if n else ""); assert sp.expand(chord.subs(h, 0)) == sp.expand(2*m*x + n) and d != "2x"
        yf = pol(m, n, 0); sq = f"{c1(m)}(x + h)²" + (f" + {n}(x + h)" if n else "")
        top = f"{sq} − {c1(m)}x²" + (f" − {n}x" if n else ""); mid = f"{2*m}xh + {c1(m)}h²" + (f" + {n}h" if n else "")
        chordS = f"{d.split(' + ')[0]} + {m}h" + (f" + {n}" if n else "") if m != 1 else f"{2*m}x + h" + (f" + {n}" if n else "")
        out.append(sh("new function", f"Given that y = {yf}, use differentiation from first principles to show that\n\ndy/dx = {d}\n\n(3)", f"dy/dx = {d}",
          ms(("M1", f"Writes the gradient of the chord, [f(x + h) − f(x)]/h, and expands the squared bracket correctly: ({top})/h"), ("A1", f"Correct fraction with the x² terms cancelled and no errors: ({mid})/h, then {chordS}"),
             ("A1*", f"Applies the limit h → 0 and deduces dy/dx = {d} with no errors; dy/dx = or f′(x) = must be seen")),
          [f"Gradient of chord = [f(x + h) − f(x)]/h = ({top})/h", f"= ({mid})/h = {chordS}", f"As h → 0, dy/dx = {d}"],
          ["Writing f(x² + h) instead of f(x + h)", "Not cancelling h before taking the limit", "Putting h = 0 without mentioning the limit", "Losing the − f(x) term in the numerator"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="differentiation (first principles proof)", method="Chord gradient, expand, cancel h, limit.", profile={"answer": "given result, different function"}, gen=q04, orig="dy/dx = 2x")

# ---------------- Q05 quotient rule and decreasing region
Q05P = ((2, -5, 6, -1, 6), (2, -1, 12, -3, 4), (2, -7, 18, -2, 9))   # p, q, m, r1, r2
def q05():
    out = []
    for p, q, m, r1, r2 in Q05P:
        fx = (p*x + q)/(x**2 + m); a_, b_, c_ = -p, -2*q, p*m
        num = sp.expand(sp.simplify(sp.diff(fx, x)*(x**2 + m)**2)); assert sp.simplify(num - (a_*x**2 + b_*x + c_)) == 0 and q < 0
        assert sp.expand(a_*(x - r1)*(x - r2) - num) == 0 and r1 < 0 < r2 and (r1 + r2)*p == -2*q and -r1*r2 == m and (a_, b_, c_) != (-2, 6, 8)
        nm = pol(a_, b_, c_); first = f"{p}(x² + {m}) − 2x({lin(p, q)})"; assert sp.expand(p*(x**2 + m) - 2*x*(p*x + q) - num) == 0
        solset = {r1, r2}; assert sp.solve(num, x) and set(sp.solve(num, x)) == solset
        facS = f"−{p}{fac(r1)}{fac(r2)}"
        ans = f"a = {a_}, b = {b_}, c = {c_}; f is decreasing for x < {r1} or x > {r2}"
        out.append(sh("new rational function", f"The function f is defined by\n\nf(x) = ({lin(p, q)})/(x² + {m})    x ∈ ℝ\n\n(a) Show that\n\nf′(x) = (ax² + bx + c)/(x² + {m})²\n\nwhere a, b and c are constants to be found.\n\n(3)\n\n(b) Hence, using algebra, find the values of x for which f is decreasing.\nYou must show each step in your working.\n\n(3)", ans,
          ms(("M1", f"Quotient rule: [P(x² + {m}) − Qx({lin(p, q)})]/(x² + {m})² with P, Q > 0, condoning bracketing slips"), ("A1", f"Correct derivative, eg f′(x) = ({first})/(x² + {m})²"), ("A1", f"f′(x) = ({nm})/(x² + {m})²; f′(x) = must be seen"),
             ("B1ft", f"Uses algebra on their quadratic: {nm} = 0 ⇒ {facS} = 0 ⇒ x = {r1}, {r2}", "Working must be shown (factorising, formula or completing the square)"),
             ("M1", f"Chooses the correct region for their numerator and critical values (a < 0, so the outside region)"), ("A1", f"x < {r1} or x > {r2}", f"Accept x ≤ {r1} or x ≥ {r2}; do not accept {r2} < x < {r1}")),
          [f"f′(x) = ({first})/(x² + {m})² = ({nm})/(x² + {m})²", f"f decreasing: f′(x) < 0; the denominator (x² + {m})² > 0 so need {nm} < 0", f"{nm} = 0 ⇒ {facS} = 0 ⇒ x = {r1}, {r2}", f"The coefficient of x² is negative, so the numerator is negative outside the roots: x < {r1} or x > {r2}"],
          ["Sign error when expanding −2x(" + lin(p, q) + ")", "Choosing the inside region " + f"{r1} < x < {r2}", "Dividing by −" + str(p) + " and not reversing the inequality", "Solving the quadratic with a calculator and not showing the algebra", "Forgetting f′(x) = in the show-that part"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="differentiation (quotient rule, decreasing region)", method="Quotient rule; numerator < 0 gives outside region.", profile={"givens": "linear over x² + m", "answer": "integer constants, outside region"}, gen=q05, orig="a = −2, b = 6, c = 8; x < −1 or x > 4")

# ---------------- Q06 modulus graph
Q06P = ((2, 3, 6, 5, 2, 25), (4, 5, 3, 6, 1, 36), (5, 3, 4, 7, 2, 30))  # a, p, q, d, c (line y = kx + c), c0 (line c0 - dx)
def q06_stem(a, p, q):
    return (f"Figure 1 shows a sketch of the graph with equation\n\ny = {a}|x − {p}| + {q}\n\nThe graph is V-shaped, opening upwards, and crosses the y-axis. Its vertex is at the point P, which lies to the right of the y-axis and above the x-axis.\n\n")
def q06a():
    out = []
    for a, p, q, d, c, c0 in Q06P:
        out.append(sh("new modulus graph", q06_stem(a, p, q) + "(a) Find the coordinates of P.\n\n(2)", f"P({p}, {q})",
          ms(("B1", f"One correct coordinate: x = {p} or y = {q}"), ("B1", f"P({p}, {q})")), [f"The minimum of {a}|x − {p}| + {q} occurs when x − {p} = 0", f"x = {p}, y = {q}"], ["Finding the y-intercept instead of the vertex", f"Giving x = −{p}"], cw="Find"))
    return out
def q06b():
    out = []
    for a, p, q, d, c, c0 in Q06P:
        xR = F(c0 - q + a*p, a + d); xL = F(c0 - q - a*p, d - a)
        assert d > a and xR > p and xL > p and xR.denominator > 1 and xR != F(17, 7) and c0 - d*xR == a*(xR - p) + q
        xs = fs(xR) + (f" or {dec(xR)}" if terminates(xR) else "")
        out.append(sh("new modulus equation", q06_stem(a, p, q) + f"(b) Solve the equation\n\n{c0} − {d}x = {a}|x − {p}| + {q}\n\n(2)", f"x = {fs(xR)}",
          ms(("M1", f"Attempts to solve the equation without modulus signs on the right-hand branch: {c0} − {d}x = {a}(x − {p}) + {q} ⇒ x = …"), ("A1", f"x = {xs} (exact) and no other values; any other value found must be rejected")),
          [f"For x > {p}: |x − {p}| = x − {p}", f"{c0} − {d}x = {a}x − {a*p} + {q}, so {a + d}x = {c0 - q + a*p}", f"x = {fs(xR)}", f"Check: {fs(xR)} > {p}, so this is on the right-hand branch (the other branch gives x = {fs(xL)} > {p}, which is rejected as that branch needs x < {p})"],
          [f"Not rejecting x = {fs(xL)} from the equation {c0} − {d}x = −{a}(x − {p}) + {q}", f"Writing {a}|x − {p}| as {a}x + {a*p}", "Poor rearrangement of the linear equation"], cw="Solve"))
    return out
def q06c():
    out = []
    for a, p, q, d, c, c0 in Q06P:
        lo = F(q - c, p); assert 0 < lo < a and lo.denominator > 1 and c < q and (lo, a) != (F(1, 2), 3)
        out.append(sh("new modulus graph and line", q06_stem(a, p, q) + f"A line l has equation y = kx + {c} where k is a constant.\n\nGiven that l intersects y = {a}|x − {p}| + {q} at 2 distinct points,\n\n(c) find the range of values of k.\n\n(2)", f"{fs(lo)} < k < {a}",
          ms(("M1", f"Correct method for either critical value: k = {a} (gradient of the right-hand branch) or k = ({q} − {c})/{p} = {fs(lo)} (gradient of the line through (0, {c}) and P)"), ("A1", f"{fs(lo)} < k < {a}", "Accept k ∈ (" + fs(lo) + f", {a}); do not accept 'or', or a comma between the two inequalities")),
          [f"The line passes through (0, {c}), below the vertex P({p}, {q})", f"Smallest gradient: through P, ({q} − {c})/{p} = {fs(lo)}", f"Largest gradient: parallel to the right-hand branch, k = {a}", f"{fs(lo)} < k < {a}"],
          [f"Giving only k < {a} and missing the lower limit", f"Getting k = {a} by misusing the discriminant", "Using the y-intercept of the V-graph as the point P", "Using 'or' instead of 'and' in the range"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="modulus graph (vertex)", method="Vertex where the modulus is zero.", profile={"answer": "coordinates"}, gen=q06a, orig="P(2, 5)")
U["Q06_U02"] = dict(type="modulus equation", method="Solve on the correct branch, reject other.", profile={"answer": "non-integer fraction"}, gen=q06b, orig="x = 17/7")
U["Q06_U03"] = dict(type="modulus graph (line intersections)", method="Gradients through the vertex and parallel to a branch.", profile={"answer": "fraction < k < integer"}, gen=q06c, orig="1/2 < k < 3")

# ---------------- Q07 exponential water-depth model
Q07P = (("tank", "water", F("1.8"), F("0.21"), F("0.3"), F("1.5"), "a cylindrical water tank"),
        ("barrel", "rainwater", F("2.5"), F("0.16"), F("0.4"), F("2.25"), "a cylindrical barrel"),
        ("storage tank", "water", F("1.6"), F("0.2"), F("0.25"), F("1.0"), "a cylindrical storage tank"))
def q07():
    out = []
    for nm, liq, h0, a, b, H1, desc in Q07P:
        A = a/b; B = h0 - A; assert A > 0 and B > 0 and H1 < h0 and H1 > B and (A, B) != (F("0.6"), F("0.9"))
        ratio = A/(H1 - B); t = math.log(ratio)/float(b); tm = t*60; fr = tm - math.floor(tm)
        assert abs(fr - 0.5) > 0.12 and t > 1 and not (round(tm) % 60 == 0)
        hh, mm = divmod(round(tm), 60); tstr = f"{hh} hour{'s' if hh != 1 else ''} {mm} minutes"
        d0 = {"1.8": "1.8", "2.5": "2.5", "1.6": "1.6"}[dec(h0)]
        ans = f"(a) H = {dec(A)}e^(−{dec(b)}t) + {dec(B)}; (b) {tstr}; (c) {dec(B)} m"
        out.append(sh("new rate, height and context", f"Figure 2 shows {desc} of height {dec(h0)} m. The depth of {liq} in the {nm} is H metres.\n\nInitially the {nm} is full.\n\nThe {liq} starts to leak from a small hole, at a point L, in the side of the {nm}.\n\nWhile the {nm} is leaking, the depth, H metres, of the {liq} in the {nm} is modelled by the differential equation\n\ndH/dt = −{dec(a)}e^(−{dec(b)}t)\n\nwhere t hours is the time after the leak starts.\n\nUsing the model,\n\n(a) show that\n\nH = Ae^(−{dec(b)}t) + B\n\nwhere A and B are constants to be found,\n\n(3)\n\n(b) find the time taken for the depth of the {liq} to decrease to {dec(H1)} m. Give your answer in hours and minutes, to the nearest minute.\n\n(3)\n\nIn the long term, the {liq} level in the {nm} falls to the same height as the hole.\n\n(c) Find, according to the model, the height of the hole from the bottom of the {nm}.\n\n(2)", ans,
          ms(("M1", f"Integrates: H = {dec(A)}e^(−{dec(b)}t) + c (dividing by −{dec(b)}, so the sign of the coefficient changes)"), ("dM1", f"Uses t = 0, H = {dec(h0)}: {dec(h0)} = {dec(A)} + c ⇒ c = {dec(B)}"), ("A1", f"H = {dec(A)}e^(−{dec(b)}t) + {dec(B)}; A and B stated"),
             ("M1", f"Sets {dec(A)}e^(−{dec(b)}t) + {dec(B)} = {dec(H1)} and rearranges to e^(−{dec(b)}t) = {fs(F(H1 - B)/A)}"), ("dM1", f"Takes logs: t = ln({fs(F(A)/(H1 - B))})/{dec(b)}, awrt {t:.3g} hours"), ("A1", f"{tstr} cao"),
             ("M1", f"Long term: e^(−{dec(b)}t) → 0 as t → ∞, so H → B (not dH/dt = 0)"), ("A1", f"{dec(B)} m (units needed)")),
          [f"Integrate: H = (−{dec(a)}/−{dec(b)})e^(−{dec(b)}t) + c = {dec(A)}e^(−{dec(b)}t) + c", f"t = 0, H = {dec(h0)}: c = {dec(h0)} − {dec(A)} = {dec(B)}", f"{dec(A)}e^(−{dec(b)}t) = {dec(H1 - B)} ⇒ e^(−{dec(b)}t) = {fs(F(H1 - B)/A)}", f"t = ln({fs(F(A)/(H1 - B))})/{dec(b)} = {t:.4f} hours = {tstr}", f"As t → ∞, e^(−{dec(b)}t) → 0 so H → {dec(B)}"],
          [f"Multiplying by −{dec(b)} instead of dividing", f"Using {dec(h0)} as the constant of integration instead of substituting t = 0", "Converting 0.xx of an hour to minutes incorrectly", "Solving dH/dt = 0 in part (c)", "Omitting units in part (c)"], cw="Show that"))
        assert float(F(B)) == float(B)
    return out
U["Q07_U01"] = dict(type="differential equation (exponential model)", method="Integrate, use initial value, solve with logs, take the limit.", profile={"givens": "decimals", "answer": "model, hours and minutes, height"}, gen=q07, orig="H = 0.6e^(−0.2t) + 0.9; 3 hours 28 minutes; 0.9 m")

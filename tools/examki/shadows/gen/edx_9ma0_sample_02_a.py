"""ExamKI shadows for Edexcel 9MA0 Sample Paper 2 (Pure 2), units Q01_U01 to Q07_U02 (part a). 3 shadows per unit."""
from ek9 import *
import sympy as sp
U = {}; SKIP = {}
_SUP = dict(zip("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
def sup(n): return "".join(_SUP[c] for c in str(n))
def cx(p): return "" if p == 1 else str(p)
def sg(v): return f"+ {v}" if v >= 0 else f"− {-v}"
def br(v): return f"({v})".replace("(-", "(−") if v < 0 else str(v)
def sq(v): return str(v).replace("-", "−")
def lin(coef, var="a"):
    return f"{'−' if coef < 0 else ''}{cx(abs(coef))}{var}"

# ---------------------------------------------------------------- Q01 factor theorem with a parameter
Q01P = ((3, 5, 1), (2, 5, 2), (2, 4, -3))   # p, q, root r where (x - r) is the factor
def q01():
    out = []
    for p, q, r in Q01P:
        den = r + 1; const = p*r**3 + q*r**2; assert const % den == 0 or True
        a = F(-const, den); assert a.denominator == 1 and a < 0 and a != -36; a = int(a)
        assert p*r**3 + q*r**2 + a*r + a == 0
        fac = f"(x − {r})" if r > 0 else f"(x + {-r})"
        t3 = f"{p} × {br(r)}³"; t2 = f"{q} × {br(r)}²"
        eq1 = f"{t3} + {t2} + {br(r)} × a + a = 0"
        eq2 = f"{const} {'+' if den > 0 else '−'} {cx(abs(den))}a = 0"
        out.append(sh("new factor and cubic", f"f(x) = {p}x³ + {q}x² + ax + a\n\nGiven that {fac} is a factor of f(x), find the value of the constant a.\n\n(3)", f"a = {a}",
          ms(("M1", f"Selects a suitable method: f({r}) = 0, or division of f(x) by {fac}", f"{eq1}"), ("dM1", f"Solves the linear equation in a: collects the two terms in a, giving {eq2}"), ("A1", f"a = {a}")),
          [f"{fac} a factor ⇒ f({r}) = 0", eq1, eq2, f"a = {a}"],
          [f"Using f({-r}) = 0 instead of f({r}) = 0", "Forgetting the second a when collecting terms (the a terms combine to " + f"{br(den)}a)", "Sign slips when substituting a negative value"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="algebra (factor theorem with a parameter)", method="Set f(−root) = 0 and solve the linear equation in a.", profile={"givens": "integer coefficients, a appears twice", "answer": "negative integer"}, gen=q01, orig="a = −36")

# ---------------------------------------------------------------- Q02 trig error analysis
Q02P = ((1, 3, "cos θ = 3 sin θ"), (2, 5, "5 sin θ = 2 cos θ"), (2, 7, "2 cos θ = 7 sin θ"))   # eq is a1 cos = a2 sin
def q02_vals(a1, a2):
    th = math.degrees(math.atan(a1/a2)); thA = math.degrees(math.atan(a2/a1)); return th, thA
def q02_a():
    out = []
    for a1, a2, eq in Q02P:
        th, thA = q02_vals(a1, a2); assert 0 < th < 45 < thA < 90 and f"{thA:.1f}" != "63.4"
        wrong = fs(F(a2, a1)); right = fs(F(a1, a2))
        out.append(sh("new equation", f"Some A level students were given the following question.\n\nSolve, for −90° < θ < 90°, the equation\n\n{eq}\n\nStudent A's attempt is shown below.\n\n{eq}\ntan θ = {wrong}\nθ = {thA:.1f}°\n\n(a) Identify an error made by Student A.\n\n(1)",
          f"Student A has taken cos θ/sin θ as tan θ; but tan θ = sin θ/cos θ, so should get tan θ = {right} (not tan θ = {wrong})",
          ms(("B1", f"Identifies that Student A has taken tan θ = cos θ/sin θ, which is incorrect as tan θ = sin θ/cos θ", f"Accept 'they should get tan θ = {right} not tan θ = {wrong}'", f"Accept 'it should be cot θ = {wrong}'")),
          [f"{eq} gives sin θ/cos θ = {right}", f"tan θ = {right}, so θ = {th:.1f}°", f"Student A's tan θ = {wrong} comes from inverting the ratio"],
          ["Saying the calculator was in radian mode", "Saying the angle is outside the range", "Not identifying that tan θ = sin θ/cos θ was inverted"], cw="Identify"))
    return out
def q02_b():
    out = []
    for a1, a2, eq in Q02P:
        th, thA = q02_vals(a1, a2); s2 = F(a1**2, a1**2 + a2**2)
        c = math.cos(math.radians(-round(th, 1))); sv = math.sin(math.radians(-round(th, 1)))
        lhs, rhs = (a1*c, a2*sv) if eq.startswith(f"{cx(a1)} cos") else (a2*sv, a1*c)
        assert lhs*rhs < 0 and abs(abs(lhs) - abs(rhs)) < 0.01 and f"{th:.1f}" != "26.6"
        thB = f"{th:.1f}"
        l1, r1 = (f"{cx(a1)} cos θ", f"{a2} sin θ") if eq.startswith(f"{cx(a1)} cos") else (f"{a2} sin θ", f"{cx(a1)} cos θ")
        cf_ = eq.startswith(f"{cx(a1)} cos")
        sqeq = f"{cx(a1**2)}cos²θ = {a2**2} sin²θ" if cf_ else f"{a2**2} sin²θ = {cx(a1**2)}cos²θ"
        one = f"{a1**2} − {cx(a1**2)}sin²θ" if a1 > 1 else "1 − sin²θ"
        k1 = f"{one} = {a2**2} sin²θ" if cf_ else f"{a2**2} sin²θ = {one}"
        k2 = f"{a1**2 + a2**2} sin²θ = {a1**2}"
        sinq = f"sin θ = ±{a1}/√{a1**2 + a2**2}"
        sf1 = lambda v: f"{v:.3g}"
        out.append(sh("new equation", f"Some A level students were given the following question.\n\nSolve, for −90° < θ < 90°, the equation\n\n{eq}\n\nStudent B's attempt is shown below.\n\n{eq}\n{sqeq}\n{k1}\nsin²θ = {fs(s2)}\n{sinq}\nθ = ±{thB}°\n\nStudent B gives θ = −{thB}° as one of the answers to {eq}.\n\n(b) (i) Explain why this answer is incorrect.\n\n(ii) Explain how this incorrect answer arose.\n\n(2)",
          f"(i) cos(−{thB}°) = {sf1(c)} is positive but sin(−{thB}°) is negative, so the two sides have opposite signs; (ii) squaring both sides introduced the extra solution",
          ms(("B1", f"Shows that θ = −{thB}° does not satisfy the equation, eg {l1} = {sf1(lhs)} and {r1} = {sf1(rhs)}, or one side is positive and the other negative", "Accept: cos(−θ) > 0 and sin(−θ) < 0, so they cannot be equal"), ("B1", "Explains that the incorrect answer was introduced by squaring both sides, so the squared equation also has the solution of the equation with one side negated", "Accept an example such as x = 5 squared gives x² = 25 which has solutions ±5")),
          [f"cos θ and sin θ at −{thB}°: {l1} = {sf1(lhs)}, {r1} = {sf1(rhs)}", "Opposite signs, so not a solution", f"Squaring gives {sqeq}, which also has the solution from {eq.split('=')[0].strip()} = −({eq.split('=')[1].strip()})"],
          ["Saying the angle is outside the range −90° < θ < 90°", "Saying the calculator gave the wrong value", "Not linking the extra answer to squaring"], cw="Explain"))
    return out
U["Q02_U01"] = dict(type="trigonometry (error analysis)", method="Spot tan θ = sin θ / cos θ inverted.", profile={"answer": "statement"}, gen=q02_a, orig="tan θ = sin θ/cos θ, so tan θ = 1/2 not 2")
U["Q02_U02"] = dict(type="trigonometry (extraneous root from squaring)", method="Test the root in the original equation; squaring adds solutions.", profile={"answer": "two explanations"}, gen=q02_b, orig="cos(−26.6°) > 0 but 2 sin(−26.6°) < 0; squaring introduced it")

# ---------------------------------------------------------------- Q03 product + chain rule
Q03P = ((3, 5, 3), (5, 2, 4), (2, 5, 5))   # y = x(px+q)^m
def q03():
    out = []
    for p, q, m in Q03P:
        A = (m + 1)*p; B = q; n = m - 1; assert math.gcd(A, B) == 1 and (n, A, B) != (3, 10, 1)
        X = sp.symbols('x'); y = X*(p*X + q)**m; d = sp.diff(y, X); assert sp.expand(d - (p*X + q)**n*(A*X + B)) == 0
        base = f"({p}x + {q})"; mp = m*p
        out.append(sh("new bracket and power", f"Given y = x{base}{sup(m)}, show that\n\ndy/dx = {base}ⁿ({'A' }x + B)\n\nwhere n, A and B are constants to be found.\n\n(4)", f"n = {n}, A = {A}, B = {B}",
          ms(("M1", f"Attempts the product and chain rule on x{base}{sup(m)}: dy/dx = {base}{sup(m)} + Cx{base}{sup(n)}"), ("A1", f"dy/dx = {base}{sup(m)} + {mp}x{base}{sup(n)}"), ("M1", f"Takes out a common factor of {base}{sup(n)}: {base}{sup(n)}({base} + {mp}x)"), ("A1", f"dy/dx = {base}{sup(n)}({A}x + {B}), n = {n}, A = {A}, B = {B}")),
          [f"Product rule with u = x, v = {base}{sup(m)}", f"dy/dx = {base}{sup(m)} + x × {m} × {p}{base}{sup(n)}", f"= {base}{sup(n)}({base} + {mp}x)", f"= {base}{sup(n)}({A}x + {B})"],
          [f"Forgetting the factor {p} from the chain rule", "Not taking out the lowest power of the bracket as a common factor", "Expanding the bracket instead of factorising"], cw="Show that"))
    return out
U["Q03_U01"] = dict(type="differentiation (product and chain rule)", method="Product rule with chain rule, take out common factor.", profile={"answer": "n, A, B positive integers"}, gen=q03, orig="n = 3, A = 10, B = 1")

# ---------------------------------------------------------------- Q04 composite functions
Q04P = ((1, 5), (1, 7), (2, 5))   # f = e^(px), g = q ln x
def q04():
    out = []
    for p, q in Q04P:
        v = p*q; root_pow = v - 1
        xs = sp.symbols('x', positive=True)
        gf_ = sp.simplify(q*sp.log(sp.exp(p*xs))); fg_ = sp.simplify(sp.exp(p*q*sp.log(xs)))
        assert gf_ == v*xs and fg_ == xs**v
        val = v**(1/root_pow); rt = sp.Integer(v)**sp.Rational(1, root_pow); assert not rt.is_rational
        assert abs(val**root_pow - v) < 1e-9 and abs(v*val - val**v) < 1e-6
        pm = "±" if root_pow % 2 == 0 else ""
        rej = "as ln x is not defined at x = 0 and x < 0" if root_pow % 2 == 0 else "as ln x is not defined at x = 0"
        fgtxt = f"e^({q} ln x)" if p == 1 else f"e^({p} × {q} ln x) = e^({v} ln x)"
        fx = "eˣ" if p == 1 else f"e^({p}x)"
        out.append(sh("new functions", f"Given\n\nf(x) = {fx},   x ∈ ℝ\n\ng(x) = {q} ln x,   x > 0, x ∈ ℝ\n\n(a) find an expression for gf(x), simplifying your answer.\n\n(2)\n\n(b) Show that there is only one real value of x for which gf(x) = fg(x)\n\n(3)",
          f"(a) gf(x) = {v}x; (b) x = {v}^(1/{root_pow}) (= {val:.2f}) only",
          ms(("M1", f"Applies the functions in the correct order: gf(x) = {q} ln {fx}"), ("A1", f"gf(x) = {v}x (not left as {q} ln {fx})"),
             ("M1", f"Sets gf(x) = fg(x): {v}x = x^{v} (fg(x) = {fgtxt} = x^{v}) or equivalent", ), ("M1", f"Solves the equation x({'x' + sup(root_pow) if root_pow > 1 else 'x'} − {v}) = 0 obtaining at least one solution", f"Solutions x = 0, x = {pm}{v}^(1/{root_pow})"),
             ("A1", f"States x = {v}^(1/{root_pow}) only, {rej}", f"Or: {v}x = x^{v} has the solution x = 0 but ln x requires x > 0, so only one positive solution remains")),
          [(f"gf(x) = {q} ln {fx} = {q}x = {v}x" if p == 1 else f"gf(x) = {q} ln {fx} = {q} × {p}x = {v}x"), f"fg(x) = {fgtxt} = x^{v}", f"x^{v} = {v}x ⇒ x(x^{root_pow} − {v}) = 0", f"x = 0 or x = {pm}{v}^(1/{root_pow})", f"ln x needs x > 0, so only x = {v}^(1/{root_pow})"],
          ["Leaving gf(x) as a ln expression without simplifying", "Mixing up fg(x) and gf(x)", "Not rejecting x = 0 and the negative root because of the domain of g"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="functions (composite, exponential and log)", method="Compose, equate, solve and reject roots outside the domain.", profile={"answer": "linear expression; one irrational root"}, gen=q04, orig="gf(x) = 3x; x = √3")

# ---------------------------------------------------------------- Q05 exponential decay
Q05P = ((40, 0.08, 3, "months", 12, "grams", "g", "A radioactive isotope is being studied in a laboratory.", "The mass, m grams, of a sample of the isotope, t years after it was first measured, is modelled by"),
        (18, 0.12, 45, "minutes", 60, "milligrams", "mg", "A doctor monitors a medicine in a patient's blood.", "The mass, m milligrams, of the medicine in the bloodstream, t hours after it was first measured, is modelled by"),
        (60, 0.03, 18, "months", 12, "grams", "g", "A sample of a radioactive element is kept in a sealed container.", "The mass, m grams, of the sample, t years after it was first observed, is modelled by"))
def q05_vals(A, r, n, un, per):
    t = F(n, per); return t, A*math.exp(-r*float(t))
def q05a():
    out = []
    for A, r, n, un, per, _, u, ctx, mod in Q05P:
        t, m = q05_vals(A, r, n, un, per); ans = sf(m); assert abs(float(ans) - m) > 1e-4 and float(ans) != 24.4
        unit_txt = "hours" if un == "minutes" else "years"
        out.append(sh("new model", f"{ctx} {mod}\n\nm = {A}e^(−{r}t)\n\nAccording to the model, find the mass of the substance {n} {un} after it was first observed.\n\n(2)", f"m = {ans} {u}",
          ms(("M1", f"Substitutes t = {dec(float(t))} (converting {n} {un} to {unit_txt}) into m = {A}e^(−{r}t): m = {A}e^(−{r} × {dec(float(t))})"), ("A1", f"m = {ans} {u}", f"awrt {ans}")),
          [f"{n} {un} = {dec(float(t))} {unit_txt}", f"m = {A} × e^(−{r} × {dec(float(t))})", f"m = {m:.4f}... = {ans} {u}"],
          [f"Using t = {n} without converting to {unit_txt}", "Entering the power without brackets on the calculator", "Rounding to the wrong accuracy"], cw="Find"))
    return out
def q05b():
    out = []
    for A, r, n, un, per, _, u, ctx, mod in Q05P:
        k = -r; kk = f"{k}".replace("-", "−")
        out.append(sh("new model", f"{ctx} {mod}\n\nm = {A}e^(−{r}t)\n\nShow that dm/dt = km, where k is a constant to be found.\n\n(2)", f"k = {kk}",
          ms(("M1", f"States or uses d/dt(e^(−{r}t)) = ±Ce^(−{r}t)"), ("A1", f"dm/dt = −{r} × {A}e^(−{r}t) = −{r}m, so k = {kk}")),
          [f"d/dt(e^(−{r}t)) = −{r}e^(−{r}t)", f"dm/dt = −{r} × {A}e^(−{r}t)", f"= −{r}m, so k = {kk}"],
          ["Integrating instead of differentiating", f"Giving k = {r} (positive), or k = {A*r}", "Not writing the answer in terms of m"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="exponentials (evaluate a decay model)", method="Convert the time unit, substitute, 3 s.f.", profile={"givens": "2 s.f. constants, rate to 2 d.p.", "rounding": "3 s.f."}, gen=q05a, orig="24.4 g")
U["Q05_U02"] = dict(type="exponentials (differentiate a decay model)", method="d/dt of e^(kt), express in terms of m.", profile={"answer": "negative decimal k"}, gen=q05b, orig="k = −0.05")

# ---------------------------------------------------------------- Q06 always / sometimes / never
def q06a_data():
    return ((1, -8, 13, "positive", "Sometimes"), (1, 4, 9, "negative", "Never"), (-1, 6, -14, "negative", "Always"))
def quad_str(a, b, c):
    s = ("−" if a < 0 else "") + cx(abs(a)) + "x²"; s += f" {sg(b).replace('+ 1x', '+ x')}x" if abs(b) != 1 else f" {'+' if b > 0 else '−'} x"
    s += f" {sg(c)}"; return s
def q06a():
    out = []
    for a, b, c, word, verdict in q06a_data():
        h = F(-b, 2*a); mn = a*h*h + b*h + c; sgn = 1 if a > 0 else -1; xq = "x²"
        # complete the square: a(x - h)^2 + mn
        hh = int(h); hb = f"(x − {hh})" if hh > 0 else f"(x + {-hh})"
        form = f"{'−' if a < 0 else ''}{hb}² {sg(int(mn))}"
        cond = (mn > 0 and word == "positive") or (mn < 0 and word == "negative")
        if verdict == "Sometimes":
            assert a > 0 and mn < 0 and word == "positive"; x0 = int(h); x1 = x0 + 5; v0 = a*x0*x0 + b*x0 + c; v1 = a*x1*x1 + b*x1 + c; assert v0 < 0 < v1
            reason = f"{form} has minimum value {int(mn)} when x = {hh}, so it is negative for x = {x0} (value {v0}) but positive for x = {x1} (value {v1})"
        elif verdict == "Never":
            assert a > 0 and mn > 0 and word == "negative"; reason = f"{form} ≥ {int(mn)} > 0 for all real x, so it is never negative"
        else:
            assert a < 0 and mn < 0 and word == "negative"; reason = f"{form} ≤ {int(mn)} < 0 for all real x, so it is always negative"
        out.append(sh("new quadratic", f"For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: When a real value of x is substituted into {quad_str(a, b, c)} the result is {word}.\n\n(2)", f"{verdict} true: {reason}",
          ms(("M1", f"Attempts to complete the square, giving {form}, or another valid method (graph, differentiation, discriminant)"), ("A1", f"States '{verdict.lower()} true' with a valid reason: {reason}")),
          [f"{quad_str(a, b, c)} = {form}", f"The {'minimum' if a > 0 else 'maximum'} value is {int(mn)} at x = {hh}", f"So the statement is {verdict.lower()} true"],
          ["Saying 'always true' because the x² term is positive without checking the constant", "Using the discriminant but not linking it to the sign of the quadratic", "Testing one value of x only"], cw="State"))
    return out
U["Q06_U01"] = dict(type="algebra (quadratic sign, always/sometimes/never)", method="Complete the square and compare with zero.", profile={"answer": "verdict + reason"}, gen=q06a, orig="Always true: (x − 3)² + 1 ≥ 1 > 0")

def q06b():
    out = []
    # S1: sometimes, S2: never, S3: always
    a, b = -2, 1; c = 5; x0 = 0
    assert a*x0 + c > b and not (x0 > F(b - c, a)) and F(b - c, a) == 2
    s1 = sh("new statement", f"For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: If ax + {c} > b, then x > (b − {c})/a, where a and b are constants and a ≠ 0.\n\n(2)",
            f"Sometimes true: true if a > 0, but if a < 0 the inequality reverses, eg a = {a}, b = {b}: {a}x + {c} > {b} gives x < {fs(F(b - c, a))}",
            ms(("M1", "Explains that the statement need not be true, eg dividing by a negative number reverses the inequality", "Accept a numerical counter-example"), ("A1", f"States 'sometimes true' and explains: true if a > 0, but if a < 0 then x < (b − {c})/a", f"eg a = {a}, b = {b}: x = {x0} satisfies {a}x + {c} > {b} but not x > {fs(F(b - c, a))}")),
            [f"ax > b − {c}", f"Dividing by a: x > (b − {c})/a only if a > 0", f"If a < 0 the sign reverses: x < (b − {c})/a"],
            ["Saying 'always true' because the statement looks like standard rearrangement", "Saying 'never true'", "Giving a counter-example without saying 'sometimes'"], cw="State")
    a2, b2 = -2, 6
    assert a2 < 0 and F(b2, a2) == -3
    s2 = sh("new statement", f"For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: If a < 0 and ax > b, then x > b/a, where a and b are constants.\n\n(2)",
            f"Never true: dividing by the negative number a reverses the inequality, so x < b/a, eg a = {a2}, b = {b2}: {a2}x > {b2} gives x < {fs(F(b2, a2))}",
            ms(("M1", "Explains that dividing both sides by a negative number reverses the inequality sign", "Accept a numerical example"), ("A1", f"States 'never true' with the reason that x < b/a, eg a = {a2}, b = {b2}: x < {fs(F(b2, a2))}")),
            ["Divide both sides by a, which is negative", "The inequality sign reverses: x < b/a", "So x > b/a is never the conclusion"],
            ["Not reversing the inequality sign", "Saying 'sometimes true' by testing only one value", "Saying 'always true'"], cw="State")
    s3 = sh("new statement", f"For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: If (a² + 1)x > b, then x > b/(a² + 1), where a and b are real constants.\n\n(2)",
            "Always true: a² + 1 ≥ 1 > 0 for every real a, so dividing by it does not reverse the inequality",
            ms(("M1", "Explains that a² + 1 is positive (a² ≥ 0), so the inequality sign is not reversed on dividing", "Accept a² + 1 ≥ 1"), ("A1", "States 'always true' with the reason that a² + 1 > 0 for all real a")),
            ["a² ≥ 0 for all real a, so a² + 1 ≥ 1 > 0", "Dividing both sides by a positive number keeps the sign", "So the statement is always true"],
            ["Saying 'sometimes true' because a could be negative (forgetting a² is never negative)", "Saying 'never true'", "Giving no reason"], cw="State")
    return [s1, s2, s3]
U["Q06_U02"] = dict(type="algebra (inequality, dividing by a negative)", method="Dividing by a negative reverses the sign.", profile={"answer": "verdict + reason"}, gen=q06b, orig="Sometimes true: if a < 0 then x < b/a")

def q06c():
    out = []
    n = sp.symbols('n')
    # S1 always, S2 sometimes, S3 never
    d1 = sp.expand(n**2 + (n + 1)**2); assert d1 == 2*n**2 + 2*n + 1
    s1 = sh("new statement", "For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: The sum of two consecutive square numbers is odd.\n\n(2)",
            "Always true: n² + (n + 1)² = 2(n² + n) + 1 which is odd",
            ms(("M1", "Sets up algebraically, eg n² + (n + 1)² = 2n² + 2n + 1, or uses even and odd arguments"), ("A1", "States 'always true' with 2n² + 2n + 1 = 2(n² + n) + 1 = even + 1 = odd")),
            ["Let the numbers be n² and (n + 1)²", "Sum = 2n² + 2n + 1 = 2(n² + n) + 1", "2(n² + n) is even, so the sum is odd"],
            ["Testing a few pairs and stating 'always' without a general argument", "Expanding (n + 1)² incorrectly", "Saying the sum is even"], cw="State")
    d2 = sp.expand((n + 1)**2 - n**2); assert d2 == 2*n + 1
    def isp(v): return sp.isprime(v)
    n1 = 1; n2 = 4; assert isp(2*n1 + 1) and not isp(2*n2 + 1) and (n2 + 1)**2 - n2**2 == 9
    s2 = sh("new statement", "For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: The difference between the squares of two consecutive positive integers is a prime number.\n\n(2)",
            f"Sometimes true: (n + 1)² − n² = 2n + 1, which is prime for n = {n1} ({(n1 + 1)**2} − {n1**2} = {(n1 + 1)**2 - n1**2}) but not for n = {n2} ({(n2 + 1)**2} − {n2**2} = {(n2 + 1)**2 - n2**2})",
            ms(("M1", "Sets up algebraically, eg (n + 1)² − n² = 2n + 1, or tests values"), ("A1", f"States 'sometimes true' with a prime example (n = {n1}: {(n1 + 1)**2 - n1**2}) and a non-prime example (n = {n2}: {(n2 + 1)**2 - n2**2})")),
            ["(n + 1)² − n² = 2n + 1", f"n = {n1}: {2*n1 + 1} is prime", f"n = {n2}: {2*n2 + 1} = 3 × 3 is not prime"],
            ["Testing only small values (all prime up to n = 3) and saying 'always'", "Saying 'always true' because 2n + 1 is odd", "Not giving both a prime and a non-prime example"], cw="State")
    d3 = sp.expand((n + 1)**3 - n**3); assert d3 == 3*n**2 + 3*n + 1
    s3 = sh("new statement", "For the following statement, state whether it is always true, sometimes true or never true, giving a reason.\n\nStatement: The difference between two consecutive cube numbers is even.\n\n(2)",
            "Never true: (n + 1)³ − n³ = 3n(n + 1) + 1, and n(n + 1) is even, so the difference is odd",
            ms(("M1", "Sets up algebraically, eg (n + 1)³ − n³ = 3n² + 3n + 1"), ("A1", "States 'never true' with 3n² + 3n + 1 = 3n(n + 1) + 1 where n(n + 1) is a product of consecutive integers so even, hence even + 1 = odd")),
            ["(n + 1)³ − n³ = 3n² + 3n + 1", "= 3n(n + 1) + 1", "n(n + 1) is even, so 3n(n + 1) is even and the difference is odd"],
            ["Expanding (n + 1)³ incorrectly", "Testing one pair only (for example 8 − 1 = 7) without concluding 'never'", "Saying 'sometimes true'"], cw="State")
    return [s1, s2, s3]
U["Q06_U03"] = dict(type="proof (parity of consecutive numbers)", method="Algebraic set-up and parity argument.", profile={"answer": "verdict + reason"}, gen=q06c, orig="Always true: (n + 1)² − n² = 2n + 1 is odd")

# ---------------------------------------------------------------- Q07 binomial expansion
Q07P = ((16, 1, 3, "√13"), (25, 1, -30, "√55"), (9, 2, -6, "√21"))
def q07_vals(a, b):
    r = int(math.isqrt(a)); assert r*r == a
    c1 = F(-b, 2*r); k = F(-b*b, 8*r**3); u = F(b, a); br1 = F(-b, 2*a); br2 = F(-b*b, 8*a*a)
    X = sp.symbols('x'); ser = sp.series(sp.sqrt(a - b*X), X, 0, 3).removeO()
    assert sp.Rational(ser.coeff(X, 1)) == sp.Rational(c1.numerator, c1.denominator) and sp.Rational(ser.coeff(X, 2)) == sp.Rational(k.numerator, k.denominator)
    assert r*br1 == c1 and r*br2 == k
    return r, c1, k, u, br1, br2
def cf(v):
    v = F(v); s = fs(abs(v)); return s if v.denominator == 1 else f"({s})"
def q07a():
    out = []
    for a, b, x0, sr in Q07P:
        r, c1, k, u, br1, br2 = q07_vals(a, b); assert k != F(-1, 64) and k.denominator > 1
        bx = f"{cx(b)}x"; ux = f"{cf(u)}x"
        out.append(sh("new expression", f"(a) Use the binomial expansion, in ascending powers of x, to show that\n\n√({a} − {bx}) = {r} − {cf(-c1)}x + kx² + ...\n\nwhere k is a rational constant to be found.\n\n(4)", f"k = {fs(k)}",
          ms(("M1", f"Takes out a factor of {a}: ({a} − {bx})^(1/2) = {r}(1 − {ux})^(1/2)"), ("M1", f"Attempts the binomial expansion with n = 1/2: 1 + (1/2)(−{ux}) + ((1/2)(−1/2)/2)(−{ux})² + ..."),
             ("A1", f"Correct expression inside the bracket: 1 − {cf(-br1)}x − {cf(-br2)}x²", "which may be left unsimplified"), ("A1*", f"{r} − {cf(-c1)}x − {cf(-k)}x² + ..., so k = {fs(k)}")),
          [f"({a} − {bx})^(1/2) = {r}(1 − {ux})^(1/2)", f"= {r}[1 − {cf(-br1)}x − {cf(-br2)}x² + ...]", f"= {r} − {cf(-c1)}x − {cf(-k)}x² + ...", f"k = {fs(k)}"],
          [f"Writing {a}^(1/2) = {a // 2} or not taking out the factor {a} correctly", "Using (1 − ux)² instead of (ux)² in the second term", "Sign errors in the x² term"], cw="Show that"))
    return out
def q07b():
    out = []
    for a, b, x0, sr in Q07P:
        r, c1, k, u, br1, br2 = q07_vals(a, b); lim = F(a, b); ok = abs(x0) < lim; assert a - b*x0 > 0
        assert (a - b*x0) == int(sr[1:])
        ans = (f"Valid: the expansion holds for |x| < {dec(float(lim))} and |{x0}| < {dec(float(lim))}, so x = {x0} can be used" if ok else
               f"Not valid: the expansion only holds for |x| < {dec(float(lim))} and |{x0}| > {dec(float(lim))}, so x = {x0} cannot be used".replace("|-", "|−"))
        ans = ans.replace("-", "−")
        bx = f"{cx(b)}x"
        out.append(sh("new expression", f"√({a} − {bx}) = {r} − {cf(-c1)}x + kx² + ...\n\nA student attempts to substitute x = {x0} into both sides of this equation to find an approximate value for {sr}.\n\n(b) State, giving a reason, if the expansion is valid for this value of x.\n\n(1)".replace("x = -", "x = −"), ans,
          ms(("B1", f"States the expansion is valid for |{cf(u)}x| < 1, that is |x| < {dec(float(lim))}, and that x = {x0} {'satisfies' if ok else 'does not satisfy'} this, so it is {'valid' if ok else 'not valid'}")),
          [f"Expansion valid when |{cf(u)}x| < 1, so |x| < {dec(float(lim))}", f"|{x0}| {'<' if ok else '>'} {dec(float(lim))}", "Valid" if ok else "Not valid"],
          ["Saying it is valid because the number under the root is positive", "Quoting the condition |x| < 1 instead of |x| < " + dec(float(lim)), "Not stating the condition on x"], cw="State"))
    return out
U["Q07_U01"] = dict(type="binomial expansion (fractional power)", method="Factor out the constant, expand (1 + u)^(1/2), multiply back.", profile={"answer": "negative fraction"}, gen=q07a, orig="k = −1/64")
U["Q07_U02"] = dict(type="binomial expansion (validity)", method="Check |ux| < 1 for the given x.", profile={"answer": "valid / not valid with reason"}, gen=q07b, orig="Valid since |x| < 4")

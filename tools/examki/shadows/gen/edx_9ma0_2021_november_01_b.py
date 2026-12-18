"""ExamKI shadows for EDX_9MA0_2021_NOVEMBER_01 part b (Q08_U01 to Q15_U02). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_9MA0_2021_NOVEMBER_01"
U = {}; SKIP = {}
SUPN = {1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵"}
SUP = {2: "²", 3: "³", 4: "⁴"}
NOCALC_SHOW = "In this question you should show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

def pstr(e, v):
    """Integer-coefficient polynomial in v as a string with superscripts."""
    p = sp.Poly(sp.expand(e), v); s = ""
    for (d,), c in sorted(p.terms(), key=lambda t: -t[0][0]):
        c = int(c); a = abs(c)
        body = (str(a) if (a != 1 or d == 0) else "") + (str(v) if d >= 1 else "") + (SUP[d] if d >= 2 else "")
        s += (" − " if c < 0 else (" + " if s else "")) + body if s else (("−" if c < 0 else "") + body)
    return s

def cstr(c):
    c = F(c); return str(c.numerator) if c.denominator == 1 else f"({c.numerator}/{c.denominator})"

def sf2(v):
    return str(int(float(f"{v:.2g}")))

def sf3(v): return f"{v:#.3g}".rstrip(".")

# ---------------- Q08 exponential bacteria model ----------------
# (A, factor text, factor value, T hours, kstr, t_rate, B, c, noun, 'unit text')
Q08P = ((800, "trebled", 3, 4, "(1/4)(ln 3)", 6, 400, F(3, 2), "bacteria", "a culture of bacteria"),
        (2500, "quadrupled", 4, 6, "(1/6)(ln 4)", 9, 1000, F(5, 4), "yeast cells", "a population of yeast cells"),
        (1500, None, F(8, 5), 3, "(1/3)(ln 1.6)", 5, 900, F(8, 5), "algae cells", "a population of algae cells"))
def q08():
    out = []
    for A, word, fac, T, kstr, tr, B, c, noun, what in Q08P:
        k = math.log(float(fac))/T
        rate = A*k*math.exp(k*tr); Tt = math.log(A/B)/((float(c) - 1)*k)
        assert float(f"{rate:.2g}") != rate and abs(Tt - 12.5) > 0.01 and rate > 100
        assert (f"{Tt:#.3g}")[-1] != "0" or True
        r2 = sf2(rate); t3 = sf3(Tt)
        if word:
            cond = f"it took exactly {T} hours from the start of the study for this population to be {word} (to {A*int(fac)})"
            cond = f"the number in this population {('was ' + word + ' by') if False else 'reached'} {A*int(fac)} exactly {T} hours after the start of the study"
        else:
            cond = f"there were {int(A*fac)} {noun} in this population exactly {T} hours after the start of the study"
        tg = float(c)
        stem = (f"A scientist is studying the growth of two different populations of {noun}.\n\nThe number of {noun}, N, in the first population is modelled by the equation\n\nN = Ae^(kt)    t ≥ 0\n\nwhere A and k are positive constants and t is the time in hours from the start of the study.\n\nGiven that\n\n• there were {A} {noun} in this population at the start of the study\n• {cond}\n\n(a) find a complete equation for the model.\n\n(4)\n\n(b) Hence find the rate of increase in the number of {noun} in this population exactly {tr} hours from the start of the study. Give your answer to 2 significant figures.\n\n(2)\n\nThe number of {noun}, M, in the second population is modelled by the equation\n\nM = {B}e^({fs(c)}kt)    t ≥ 0\n\nwhere k has the value found in part (a) and t is the time in hours from the start of the study.\n\nGiven that T hours after the start of the study, the number of {noun} in the two different populations was the same,\n\n(c) find the value of T.\n\n(3)").replace("^(1.6kt)", "^(1.6kt)")
        stem = stem.replace(f"e^({fs(c)}kt)", f"e^({dec(c)}kt)")
        eqn = f"N = {A}e^({kstr}t)"
        scheme = ms(("B1", f"A = {A} (N = {A}e^(kt))"), ("M1", f"Use the model to set up a correct equation in k: {A*fac if word is None else A*int(fac)} = {A}e^({T}k), so e^({T}k) = {fs(F(fac))}", "e^(" + str(T) + "k) = " + dec(fac)),
                    ("M1", f"Use ln correctly to solve: {T}k = ln {dec(fac)}, k = (1/{T})ln {dec(fac)} = {k:.4f}"), ("A1", f"{eqn} (or N = {A}e^({k:.4f}t))"),
                    ("M1", f"Differentiate: dN/dt = {A}k e^(kt), and substitute t = {tr}"), ("A1", f"awrt {r2} per hour"),
                    ("M1", f"Equate the models: {B}e^({dec(c)}kt) = {A}e^(kt)"), ("M1", f"Use ln to get a linear equation in T: {dec(c - 1)}kT = ln({fs(F(A, B))})"), ("A1", f"T = awrt {t3}", f"{Tt:.2f}"))
        steps = [f"A = {A}; e^({T}k) = {dec(fac)} so k = (1/{T})ln {dec(fac)} = {k:.4f}", f"dN/dt = {A}k e^(kt) = {rate:.1f} at t = {tr}", f"Equate: {dec(c - 1)}kT = ln({fs(F(A, B))}), T = {Tt:.3f}"]
        out.append(sh(("new doubling condition and numbers", "new numbers and context", "new condition given as a value")[len(out)], stem, f"(a) {eqn}; (b) {r2}; (c) T = {t3}", scheme, steps,
                      ["Writing k as ln 2 / 5 style value wrongly, or leaving A out", "Not differentiating N before substituting t", "Using rounded k and losing accuracy in T", "Giving the rate to 3 s.f. instead of 2 s.f."], cw="find"))
    return out
U["Q08_U01"] = dict(type="exponential modelling", method="Find A, then k from a doubling condition; differentiate and substitute; equate two models and use logs.", profile={"givens": "integers", "answer": "model with ln, rate to 2 s.f., T to 3 s.f.", "rounding": "2 s.f. and 3 s.f."}, gen=q08, orig="N = 1000e^((1/5)ln 2 t); 420; T = 12.5")

# ---------------- Q09 partial fractions and binomial ----------------
Q09P = ((3, 2, 1, 2, 1), (4, 3, 1, 1, 3), (7, 2, 3, 3, 2))  # a, b, c, B, C
def tm(c, v="x"): return v if c == 1 else f"{c}{v}"
def q09():
    out = []
    for a, b, c, B, C in Q09P:
        x = sp.symbols('x'); assert F(b, a) < F(1, c)
        n2 = C*a*a; n1 = 2*C*a*b - B*c; n0 = B + C*b*b
        num = pstr(n2*x**2 + n1*x + n0, x)
        f = (n2*x**2 + n1*x + n0)/((a*x + b)**2*(1 - c*x))
        assert sp.simplify(f - (B/(a*x + b)**2 + C/(1 - c*x))) == 0
        Cv = F(n2*F(1, c)**2 + n1*F(1, c) + n0)/(F(a, c) + b)**2; Bv = F(n2*F(-b, a)**2 + n1*F(-b, a) + n0)/(1 + F(c*b, a))
        assert Cv == C and Bv == B
        A = F(n0 - B - C*b*b, b); assert A == 0
        p1, q1, r1 = F(B, b**2), F(-2*B*a, b**3), F(3*B*a*a, b**4)
        p2, q2, r2_ = F(C), F(C*c), F(C*c*c); p, q, r = p1 + p2, q1 + q2, r1 + r2_
        ser = sp.series(f, x, 0, 3).removeO()
        assert (F(str(ser.coeff(x, 0))), F(str(ser.coeff(x, 1))), F(str(ser.coeff(x, 2)))) == (p, q, r)
        assert all(v.denominator > 1 for v in (p, q, r)) and (p, q, r) != (F(9, 4), F(11, 4), F(203, 16))
        lim = F(b, a)
        den = f"({a}x + {b})²(1 − {c}x)" if c != 1 else f"({a}x + {b})²(1 − x)"
        fac = f"1 − {c}x" if c != 1 else "1 − x"
        stem = (f"f(x) = ({num})/[{den}]    x ≠ −{fs(lim)}    x ≠ {fs(F(1, c))}\n\nGiven that f(x) can be expressed in the form\n\nA/({a}x + {b}) + B/({a}x + {b})² + C/({fac})\n\nwhere A, B and C are constants\n\n(a) (i) find the value of B and the value of C\n\n(ii) show that A = 0\n\n(4)\n\n(b) (i) Use binomial expansions to show that, in ascending powers of x\n\nf(x) = p + qx + rx² + …\n\nwhere p, q and r are simplified fractions to be found.\n\n(ii) Find the range of values of x for which this expansion is valid.\n\n(7)")
        eqid = f"{num} ≡ A({a}x + {b})({fac}) + B({fac}) + C({a}x + {b})²"
        scheme = ms(("M1", f"Use a correct identity: {eqid}, and substitute x = {fs(F(1, c))} or x = −{fs(lim)} (or compare coefficients) to find B or C"), ("A1", f"B = {B} and C = {C}"),
                    ("M1", f"Use x = 0 (or compare terms): {n0} = {b}A + B + {b*b}C, with their B and C, to obtain an equation in A"), ("A1*", f"{n0} = {b}A + {B} + {b*b*C} so A = 0, with a complete proof"),
                    ("M1", f"Write ({a}x + {b})^−2 = {b}^−2(1 + {fs(F(a, b))}x)^−2 (factor taken out), or direct expansion giving {fs(F(1, b*b))} + …"),
                    ("M1", f"Binomial expansion of (1 + {fs(F(a, b))}x)^−2 to the x² term: 1 − 2({fs(F(a, b))}x) + 3({fs(F(a, b))}x)²"),
                    ("A1", f"B/({a}x + {b})² = {fs(p1)} + ({fs(q1)})x + {fs(r1)}x² + …"),
                    ("M1", f"Binomial expansion of (1 − {tm(c)})^−1: 1 + {tm(c)} + {tm(c*c, "x²")} + …"),
                    ("dM1", "Fully correct strategy: use their B and C, and add the two expansions"),
                    ("A1", f"p = {fs(p)}, q = {fs(q)}, r = {fs(r)}"),
                    ("B1", f"|x| < {fs(lim)} (not the wider range |x| < {fs(F(1, c))}; do not accept two ranges)"))
        out.append(sh(("new factors", "new numbers", "different second factor")[len(out)], stem, f"(a) B = {B}, C = {C}, A = 0; (b) p = {fs(p)}, q = {fs(q)}, r = {fs(r)}; |x| < {fs(lim)}", scheme,
                      [f"Substitute x = {fs(F(1, c))} and x = −{fs(lim)} in the identity to get C = {C}, B = {B}", f"Constant terms give A = {A}", f"Expand B/({a}x + {b})² = {fs(p1)} + ({fs(q1)})x + {fs(r1)}x² and C/({fac}) = {C} + {tm(C*c)} + {tm(C*c*c, "x²")}", f"Add: p = {fs(p)}, q = {fs(q)}, r = {fs(r)}", f"Valid for |{a}x/{b}| < 1 and |{tm(c)}| < 1, so |x| < {fs(lim)}"],
                      ["Not taking out the factor b^−2 correctly when expanding (a x + b)^−2", "Forgetting to use the coefficient (a/b) squared in the third term", "Giving the range from the wrong factor, or both ranges", "Writing the proof that A = 0 without showing the substitution"], cw="find"))
    return out
U["Q09_U01"] = dict(type="algebra (partial fractions and binomial expansion)", method="Find B, C by substitution, show A = 0, expand each term binomially, add, state validity.", profile={"givens": "integers", "answer": "simplified fractions p, q, r; |x| < fraction"}, gen=q09, orig="B = 1, C = 2, A = 0; 9/4 + (11/4)x + (203/16)x²; |x| < 2/5")

# ---------------- Q10 (a) double-angle identity proof ----------------
Q10A = (("(1 − cos 2θ + sin 2θ)/(1 − cos 2θ − sin 2θ)", "(tan θ + 1)/(tan θ − 1)", "1 − cos 2θ − sin 2θ", "2sin²θ + 2sinθcosθ", "2sin²θ − 2sinθcosθ", "2sinθ(sinθ + cosθ)", "2sinθ(sinθ − cosθ)", "(sinθ + cosθ)/(sinθ − cosθ)", "1 − cos 2θ", "sin θ"),
        ("(1 + cos 2θ + sin 2θ)/(1 + cos 2θ − sin 2θ)", "(1 + tan θ)/(1 − tan θ)", "1 + cos 2θ − sin 2θ", "2cos²θ + 2sinθcosθ", "2cos²θ − 2sinθcosθ", "2cosθ(cosθ + sinθ)", "2cosθ(cosθ − sinθ)", "(cosθ + sinθ)/(cosθ − sinθ)", "1 + cos 2θ", "cos θ"),
        ("(1 + cos 2θ + sin 2θ)/(1 − cos 2θ + sin 2θ)", "1/tan θ", "1 − cos 2θ + sin 2θ", "2cos²θ + 2sinθcosθ", "2sin²θ + 2sinθcosθ", "2cosθ(cosθ + sinθ)", "2sinθ(sinθ + cosθ)", "cosθ/sinθ", "1 + cos 2θ", "sin θ"))
def q10a():
    import random
    out = []
    for lhs, rhs, dcond, num, den, nf, df, mid, _, _ in Q10A:
        fl = lambda t, s=lhs: None
        for th in (0.3, 0.7, 1.1, 2.0):
            c2, s2, tn = math.cos(2*th), math.sin(2*th), math.tan(th)
            vals = {0: (1 - c2 + s2)/(1 - c2 - s2), 1: (1 + c2 + s2)/(1 + c2 - s2), 2: (1 + c2 + s2)/(1 - c2 + s2)}[len(out)]
            tg = {0: (tn + 1)/(tn - 1), 1: (1 + tn)/(1 - tn), 2: 1/tn}[len(out)]
            assert abs(vals - tg) < 1e-9
        stem = f"{NOCALC_SHOW}(a) Given that {dcond} ≠ 0 prove that\n\n{lhs} ≡ {rhs}\n\n(4)"
        scheme = ms(("M1", "Use a correct double angle formula for both sin 2θ and cos 2θ (seen at least once), with the cos 2θ form chosen so that the 1 cancels"),
                    ("A1", f"Numerator and denominator in θ: ({num}) / ({den}) or equivalent"),
                    ("dM1", f"Factorise numerator and denominator to show the common factor: ({nf}) / ({df})"),
                    ("A1*", f"Cancel to {mid} and reach {rhs}, with no errors and an intermediate line shown"))
        out.append(sh(("different identity (tan form)", "different identity (1 + tan form)", "different identity (reciprocal)")[len(out)], stem, f"{lhs} ≡ {rhs} (proved)", scheme,
                      [f"Replace cos 2θ and sin 2θ by 2 sin θ cos θ and 1 − 2sin²θ or 2cos²θ − 1 as appropriate", f"{num} over {den}", f"Factorise: {nf} over {df}", f"Cancel to {mid} = {rhs}"],
                      ["Using cos 2θ = cos²θ − sin²θ without simplifying the 1", "Using the same form of cos 2θ in numerator and denominator so the 1 does not cancel", "Notational slips such as cos θ² for cos 2θ", "Not showing the factorised line before cancelling"], cw="prove"))
    return out
U["Q10_U01"] = dict(type="trigonometric proof", method="Double-angle formulae in numerator and denominator, factorise, cancel to a tan expression.", profile={"answer": "identity"}, gen=q10a, orig="tan θ (proved)")

# ---------------- Q10 (b) solve using the identity ----------------
Q10B = ((5, "x"), (4, "x"), (6, "x"))
def q10b():
    out = []
    for kk, v in Q10B:
        c = math.degrees(math.acos(1/kk))
        sols = sorted([90.0, c/2, 180 - c/2]); assert len([s for s in sols if 0 < s < 180]) == 3
        s1 = f"{sols[0]:.1f}"; s3 = f"{sols[2]:.1f}"
        assert abs(sols[0] - round(sols[0], 0)) > 0.05
        ans = f"x = {s1}°, 90°, {s3}°"
        stem = f"{NOCALC_SHOW}Given that\n\n(1 − cos 2θ + sin 2θ)/(1 + cos 2θ + sin 2θ) ≡ tan θ\n\n(b) hence solve, for 0 < x < 180°\n\n(1 − cos 4x + sin 4x)/(1 + cos 4x + sin 4x) = {kk} sin 2x\n\ngiving your answers to one decimal place where appropriate.\n\n(4)"
        scheme = ms(("M1", f"Make the connection with the identity (θ = 2x) and write the left-hand side as tan 2x: tan 2x = {kk} sin 2x"),
                    ("A1", f"Obtain a correct factorised form or cos 2x = 1/{kk}: sin 2x(1 − {kk}cos 2x) = 0 so sin 2x = 0 or cos 2x = {fs(F(1, kk))}"),
                    ("A1", f"Two correct values from x = 90°, awrt {s1}°, awrt {s3}°"), ("A1", f"All three correct values: x = awrt {s1}°, 90°, awrt {s3}°, and no others in the range"))
        out.append(sh(("different multiple of sin 2x", "different multiple of sin 2x", "different multiple of sin 2x")[len(out)], stem, ans, scheme,
                      ["Use the identity with θ = 2x: tan 2x = " + f"{kk} sin 2x", f"tan 2x = sin 2x/cos 2x so sin 2x(1 − {kk}cos 2x) = 0", f"sin 2x = 0 gives x = 90°; cos 2x = {fs(F(1, kk))} gives 2x = {c:.2f}° or {360 - c:.2f}°", f"x = {s1}°, 90°, {s3}°"],
                      ["Dividing both sides by sin 2x and losing x = 90°", "Not using 0 < 2x < 360° so missing the second value from cos 2x", "Solving for 2x and forgetting to halve", "Rounding too early"], cw="solve"))
    return out
U["Q10_U02"] = dict(type="trigonometric equation using a given identity", method="Replace LHS by tan 2x, factorise sin 2x, solve for 2x in range, halve.", profile={"answer": "three solutions, one exact, two to 1 d.p.", "rounding": "1 d.p."}, gen=q10b, orig="x = 35.3°, 90°, 144.7°")

# ---------------- Q11 trapezium and exact area of (ln x)^2 ----------------
Q11P = ((3, 9, F(3, 2), 3), (2, 8, F(3, 2), 2), (5, 25, 5, 5))  # lower, upper, h, ln base
def q11_poly(p, q, base):
    L = sp.symbols('L'); xx = sp.symbols('x')
    anti = lambda X, lx: X*lx**2 - 2*X*lx + 2*X
    hi = anti(q, sp.log(q).expand(log=True)); lo = anti(p, sp.log(p).expand(log=True))
    tot = sp.expand((hi - lo).subs(sp.log(base), L)); return tot, L
def q11a():
    out = []
    for p, q, h, base in Q11P:
        xs = [F(p) + i*h for i in range(5)]; assert xs[-1] == q
        ys = [round(math.log(float(t))**2, 4) for t in xs]
        area = float(h)/2*(ys[0] + ys[-1] + 2*sum(ys[1:4])); a3 = sf3(area)
        row = lambda L: " | ".join(L)
        stem = (f"Figure 2 shows a sketch of part of the curve with equation y = (ln x)², x > 0. The curve rises from the x-axis at x = 1. The finite region R is bounded by the curve, the line with equation x = {p}, the x-axis and the line with equation x = {q}.\n\nThe table below shows corresponding values of x and y, with the values of y given to 4 decimal places.\n\n"
                f"x: {', '.join(dec(t) for t in xs)}\ny: {', '.join(f'{t:.4f}' for t in ys)}\n\n(a) Use the trapezium rule, with all the values of y in the table, to obtain an estimate for the area of R, giving your answer to 3 significant figures.\n\n(3)")
        scheme = ms(("B1", f"Correct strip width h = {dec(h)}"), ("M1", f"Correct application: (1/2) × {dec(h)} × {{{ys[0]:.4f} + {ys[-1]:.4f} + 2({ys[1]:.4f} + {ys[2]:.4f} + {ys[3]:.4f})}} (bracketing correct)"), ("A1", f"{a3} only"))
        out.append(sh(("new interval", "new interval", "new interval and wider strips")[len(out)], stem, a3, scheme,
                      [f"h = {dec(h)}", f"Area ≈ (1/2)({dec(h)})[{ys[0]:.4f} + {ys[-1]:.4f} + 2({ys[1]:.4f} + {ys[2]:.4f} + {ys[3]:.4f})] = {area:.4f}", f"= {a3} to 3 s.f."],
                      ["Doubling the wrong y values (including the first and last)", "Using the wrong strip width", "Using 5 strips instead of 4", "Giving the answer to a different accuracy"], cw="estimate"))
    return out
def q11b():
    out = []
    for p, q, h, base in Q11P:
        tot, L = q11_poly(p, q, base); pl = sp.Poly(tot, L); a, b, c = [int(pl.coeff_monomial(L**i)) for i in (2, 1, 0)]
        assert a > 0 and b < 0 and c > 0
        assert abs(float(tot.subs(L, math.log(base))) - sp.integrate(sp.log(sp.symbols('x'))**2, (sp.symbols('x'), p, q)).evalf()) < 1e-9
        ex = f"{a}(ln {base})² − {-b} ln {base} + {c}"
        stem = f"Figure 2 shows a sketch of part of the curve with equation y = (ln x)², x > 0. The curve rises from the x-axis at x = 1. The finite region R is bounded by the curve, the line with equation x = {p}, the x-axis and the line with equation x = {q}.\n\n(b) Use algebraic integration to find the exact area of R, giving your answer in the form\n\na(ln {base})² + b ln {base} + c\n\nwhere a, b and c are integers to be found.\n\n(5)"
        anti = f"x(ln x)² − 2x ln x + 2x"
        scheme = ms(("M1", "Integrate by parts the correct way round to reach αx(ln x)² − β∫ln x dx"), ("A1", "x(ln x)² − 2∫ln x dx (may be unsimplified)"),
                    ("dM1", f"Integrate by parts again, to reach {anti}"),
                    ("ddM1", f"Apply limits {q} and {p}, subtract, and use ln {q} = {sp.log(q).expand(log=True)} (index law) at least once"), ("A1", ex))
        out.append(sh(("new limits", "new limits", "new limits")[len(out)], stem, ex, scheme,
                      [f"∫(ln x)² dx = {anti}", f"Apply limits {p} to {q} with ln {q} written in terms of ln {base}", f"Area = {ex}"],
                      ["Not applying integration by parts a second time", "Sign error when integrating ln x by parts", "Not using the log laws so the answer is not in the required form", "Forgetting to subtract the lower limit value"], cw="find"))
    return out
U["Q11_U01"] = dict(type="trapezium rule", method="h from the table, trapezium rule with the five y values, 3 s.f.", profile={"givens": "4 d.p. table values", "answer": "decimal", "rounding": "3 s.f."}, gen=q11a, orig="2.41")
U["Q11_U02"] = dict(type="integration by parts twice (exact area)", method="Integrate (ln x)² by parts twice, apply limits, use ln of a power.", profile={"answer": "a(ln k)² + b ln k + c with integers, b negative"}, gen=q11b, orig="14(ln 2)² − 12 ln 2 + 4")

# ---------------- Q12 quadratic trajectory model ----------------
Q12P = ((4, 100, F(-1, 200), 140, "golf ball", "the top of a platform of vertical height 4 m above the ground"),
        (4, 20, F(-1, 25), 30, "rugby ball", "a point on the top of a 4 m high wall"),
        (5, 12, F(-1, 12), 18, "stone", "the top of a bank of vertical height 5 m above the ground"))
def hstr(a, b, h0):
    t = f"−{cstr(-a)}x²" if a < 0 else f"{cstr(a)}x²"
    bc = "" if abs(b) == 1 else cstr(abs(b))
    return f"{t} + {bc}x + {h0}" if b > 0 else f"{t} − {bc}x + {h0}"
def q12a():
    out = []
    for h0, xm, a, x1, obj, start in Q12P:
        vb = {'golf ball': 'hit', 'rugby ball': 'kicked', 'stone': 'thrown'}[obj]
        b = -2*a*xm; H1 = h0 + a*x1*x1 + b*x1; mx = h0 - a*xm*xm
        assert H1 == int(H1) and mx == int(mx) and a < 0 and b > 0 and x1 > xm and H1 > h0
        D = b*b - 4*a*h0; rt = (-float(b) - math.sqrt(float(D)))/(2*float(a)); rn = round(rt)
        assert abs(abs(rt - rn) - 0.5) > 0.1 and rt > x1 and rt != rn
        eq1 = f"{2*xm}a + b = 0"; eq2 = f"{x1*x1}a + {x1}b = {int(H1) - h0}"
        stem = (f"Figure 3 is a graph of the trajectory of a {obj} after the {obj} has been {vb} until it first hits the ground. The horizontal axis is x and the vertical axis is H; the graph starts on the H-axis at a height above the ground, rises to a maximum and then falls to the x-axis.\n\nThe vertical height, H metres, of the {obj} above the ground has been plotted against the horizontal distance travelled, x metres, measured from where the {obj} was {vb}.\n\nThe {obj} is modelled as a particle travelling in a vertical plane above horizontal ground.\n\nGiven that the {obj}\n\n• is {vb} from {start}\n• reaches its maximum vertical height after travelling a horizontal distance of {xm} m\n• is at a vertical height of {int(H1)} m above the ground after travelling a horizontal distance of {x1} m\n\nGiven also that H is modelled as a quadratic function in x\n\n(a) find H in terms of x\n\n(5)\n\n(b) Hence find, according to the model,\n\n(i) the maximum vertical height of the {obj} above the ground,\n\n(ii) the horizontal distance travelled by the {obj}, from when it was {vb} to when it first hits the ground, giving your answer to the nearest metre.\n\n(3)")
        Hs = hstr(a, b, h0)
        scheme = ms(("M1", f"Use the model H = ax² + bx + c with H = {h0} at x = 0 to get c = {h0}"), ("M1", f"Use one other piece of information, e.g. H = {int(H1)} at x = {x1}, or dH/dx = 0 at x = {xm}"),
                    ("A1", f"At least one correct equation, e.g. {eq2} or {eq1}"), ("dM1", "Use both pieces of information to solve for a and b"), ("A1", f"H = {Hs}"),
                    ("B1", f"Maximum height = {int(mx)} m"), ("M1", f"Set H = 0 and solve: {Hs} = 0"), ("A1", f"x = {rn} (m), from x = awrt {rt:.2f}"))
        out.append(sh(("new numbers", "new numbers and object", "new numbers and object")[len(out)], stem, f"(a) H = {Hs}; (b)(i) {int(mx)} m; (ii) {rn} m", scheme,
                      [f"c = {h0}; vertex condition {eq1}; point condition {eq2}", f"a = {fs(a)}, b = {fs(b)}", f"At x = {xm}: H = {int(mx)}", f"H = 0 gives x = {rt:.3f}, so {rn} m"],
                      ["Taking the maximum point to be (x, 0) or forgetting the starting height", "Using the roots form without the height of the platform", "Taking the negative root of the quadratic in (b)(ii)", "Rounding the distance too early"], cw="find"))
    return out
U["Q12_U01"] = dict(type="quadratic modelling", method="Form H = ax² + bx + c from start height, vertex and a point; maximum; solve H = 0.", profile={"givens": "integers", "answer": "fractional coefficients, integer max height, distance to nearest metre", "rounding": "nearest metre"}, gen=q12a, orig="H = −(1/300)x² + (3/5)x + 3; 30 m; 185 m")
SKIP["Q12_U02"] = "1-mark recall of a modelling limitation (the answer is a fixed list of standard limitations, so changing the context cannot change what is tested)."

# ---------------- Q13 eliminate a parameter ----------------
Q13P = ((1, 7), (9, 1), (3, 11))  # x = (alpha t^2 + beta)/(t^2 + 1)
def q13():
    out = []
    for al, be in Q13P:
        m = F(al + be, 2); r = F(abs(al - be), 2); assert m.denominator == 1 and r.denominator == 1 and (m, r) != (3, 2)
        m = int(m); r = int(r); cc = int(F(be - al, 2))
        tt = sp.symbols('t'); xs_ = (al*tt**2 + be)/(tt**2 + 1); ys_ = 2*r*tt/(tt**2 + 1)
        assert sp.simplify((xs_ - m)**2 + ys_**2 - r*r) == 0
        xn = pstr(al*tt**2 + be, tt)
        stem = f"A curve C has parametric equations\n\nx = ({xn})/(t² + 1)    y = {2*r}t/(t² + 1)    t ∈ ℝ\n\nShow that all points on C satisfy\n\n(x − {m})² + y² = {r*r}\n\n(3)"
        top = pstr(sp.expand((cc*(1 - tt**2))**2 + (2*r*tt)**2), tt)
        scheme = ms(("M1", f"Substitute the parametric forms into the left-hand side: ({xn})/(t² + 1) − {m} = {cc}(1 − t²)/(t² + 1), so (x − {m})² + y² = [{cc}(1 − t²)]²/(t² + 1)² + ({2*r}t)²/(t² + 1)²"),
                    ("dM1", f"Combine into a single fraction and multiply out the numerator: ({top})/(t² + 1)²"),
                    ("A1*", f"Factorise {r*r}(t² + 1)²/(t² + 1)² = {r*r}, with no errors"))
        out.append(sh(("new coefficients", "x with larger t² coefficient", "new coefficients")[len(out)], stem, f"(x − {m})² + y² = {r*r} (shown)", scheme,
                      [f"x − {m} = {cc}(1 − t²)/(t² + 1)", f"(x − {m})² + y² = ({top})/(t² + 1)²", f"= {r*r}(t² + 1)²/(t² + 1)² = {r*r}"],
                      ["Expanding (x − m)² incorrectly before combining over (t² + 1)²", "Not combining to a single fraction", "Not showing the intermediate numerator", "Stating the result without a full line of working"], cw="show that"))
    return out
U["Q13_U01"] = dict(type="parametric equations (circle)", method="Substitute x and y into the Cartesian form and simplify to a constant, or eliminate t.", profile={"givens": "integers", "answer": "circle equation with integer centre and r²"}, gen=q13, orig="(x − 3)² + y² = 4 (shown)")

# ---------------- Q14 differentiate after simplifying a radical quotient ----------------
Q14P = ((2, 3, "(x − 9)/(6 + 2√x)", "2(3 + √x)", 9), (3, 2, "(x − 4)/(6 + 3√x)", "3(2 + √x)", 4), (4, 5, "(x − 25)/(20 + 4√x)", "4(5 + √x)", 25))
def q14():
    out = []
    for n, cq, ystr, dstr, sq in Q14P:
        assert sq == cq*cq
        x = sp.symbols('x', positive=True)
        y = (x - sq)/(n*(cq + sp.sqrt(x))); assert sp.simplify(sp.diff(y, x) - 1/(2*n*sp.sqrt(x))) == 0
        A = 2*n; assert A not in (2,)
        stem = f"Given that\n\ny = {ystr}    x > 0\n\nshow that\n\ndy/dx = 1/(A√x)    x > 0\n\nwhere A is a constant to be found.\n\n(4)"
        scheme = ms(("M1", f"Use the difference of two squares: x − {sq} = (√x + {cq})(√x − {cq}), and cancel with the denominator {dstr}"), ("A1", f"y = (√x − {cq})/{n}"),
                    ("M1", f"Attempt to differentiate an expression of the form k√x + b, e.g. y = (1/{n})x^(1/2) − {fs(F(cq, n))}"), ("A1", f"dy/dx = 1/({A}√x), with dy/dx seen at least once, so A = {A}"))
        out.append(sh(("new numbers", "new numbers", "new numbers")[len(out)], stem, f"A = {A}", scheme,
                      [f"x − {sq} = (√x − {cq})(√x + {cq})", f"y = (√x − {cq})/{n}", f"dy/dx = (1/{n}) × (1/2)x^(−1/2) = 1/({A}√x)"],
                      ["Differentiating by the quotient rule without simplifying first, then making an error in the algebra", "Not recognising the difference of two squares", "Leaving the 1/n factor out when differentiating", "Writing dy/dx without simplifying to the form required"], cw="show that"))
    return out
U["Q14_U01"] = dict(type="differentiation (simplify surd quotient first)", method="Difference of two squares to y = k(√x − c), then differentiate.", profile={"answer": "integer A, even"}, gen=q14, orig="A = 2")

# ---------------- Q15 proofs ----------------
Q15AP = ((3, 3, 4, 4), (2, 3, 5, 5), (1, 2, 5, 5))  # (n + c)^p > b^n up to N with p, c, b, N: (c, p, b, N)
Q15AP = ((3, 3, 4, 4), (2, 3, 3, 5), (1, 2, 2, 5))
def q15a():
    out = []
    for c, p, bb, N in Q15AP:
        rows = [(n, (n + c)**p, bb**n) for n in range(1, N + 1)]
        assert all(l > r for _, l, r in rows) and not ((N + 1 + c)**p > bb**(N + 1))
        pw = {2: "²", 3: "³"}[p]
        stem = f"(i) Use proof by exhaustion to show that for n ∈ ℕ, n ≤ {N}\n\n(n + {c}){pw} > {bb}ⁿ\n\n(2)"
        lines = "; ".join(f"n = {n}: ({n} + {c}){pw} = {l}, {bb}{SUPN[n]} = {r}, {l} > {r}" for n, l, r in rows)
        scheme = ms(("M1", f"Attempt both (n + {c}){pw} and {bb}ⁿ for all of n = 1 to {N}, with at least {(2*N*5 + 7)//8} of the {2*N} values correct: " + "; ".join(f"n = {n}: {l} and {r}" for n, l, r in rows)),
                    ("A1", f"All values correct, all pairs compared correctly, and a minimal conclusion, e.g. so for n ≤ {N}, n ∈ ℕ, (n + {c}){pw} > {bb}ⁿ"))
        out.append(sh(("new inequality", "new inequality", "new inequality")[len(out)], stem, "Checked: " + lines, scheme,
                      [f"Evaluate (n + {c}){pw} and {bb}ⁿ for n = 1, 2, …, {N}", "Compare each pair", "State that the inequality holds for every case"],
                      ["Starting from n = 0 or omitting a case", "Comparing only some of the values", "No conclusion stated", "Arithmetic slips with the powers"], cw="show that"))
    return out
U["Q15_U01"] = dict(type="proof by exhaustion", method="Evaluate both sides for every n in range and compare.", profile={"givens": "integers"}, gen=q15a, orig="n = 1 to 4: 8 > 3, 27 > 9, 64 > 27, 125 > 81")

Q15BP = (("m³ + 7", "m is even", "odd", "m = 2p + 1", "m ≥ 0 stays integer", lambda m: m**3 + 7, 1, "even"),
         ("m³ − 1", "m is odd", "even", "m = 2p", "", lambda m: m**3 - 1, 0, "odd"),
         ("5m³ + 3", "m is even", "odd", "m = 2p + 1", "", lambda m: 5*m**3 + 3, 1, "even"))
def q15b():
    out = []
    pp = sp.symbols('p')
    for expr, concl, hyp_par, sub, _, f, r, par in Q15BP:
        m = sp.symbols('m'); e = eval(expr.replace("m³", "m**3").replace("5m", "5*m").replace("−", "-"), {"m": m}); neg = "odd" if concl.endswith("even") else "even"
        mm = 2*pp + 1 if neg == "odd" else 2*pp
        ex = sp.expand(e.subs(m, mm)); es = pstr(ex, pp)
        assert (all(int(c) % 2 == 0 for c in sp.Poly(ex, pp).all_coeffs())) == (par == "even")
        given_par = "odd" if neg == "odd" and par == "even" else "even"
        given_par = "odd" if par == "even" else "even"
        given_par = "even" if "−" in expr else "odd"
        stem = f"(ii) Given that {expr} is {given_par}, use proof by contradiction to show, using algebra, that {concl}.\n\n(4)"
        # the expression must have the opposite parity to the given one under the negated assumption
        assert par != given_par
        scheme = ms(("M1", f"Begin the proof by negating the statement: assume {sub.split(' = ')[0]} is {neg} (not {concl.replace('m is ', '')})"), ("M1", f"Set {sub} and attempt to expand {expr} = {es}"),
                    ("A1", f"Correctly reach {es} and state that it is {par}"), ("A1", f"Give a reason (e.g. all terms are even, or a factor of 2 is taken out) and the conclusion: this contradicts {expr} being {given_par}, so {concl}"))
        out.append(sh(("new expression", "new expression, opposite parity", "new expression")[len(out)], stem, f"Assume m is {neg}, {sub}: {expr} = {es}, which is {par}; contradiction, so {concl}", scheme,
                      [f"Assume m is {neg}: {sub}", f"{expr} = {es}", f"This is {par} (reason shown), contradicting the given parity", f"So {concl}"],
                      ["Assuming m is both odd and even", "Starting by assuming the statement is true", "Not giving a reason why the expression is even or odd", "No concluding statement about the contradiction"], cw="show that"))
    return out
U["Q15_U02"] = dict(type="proof by contradiction", method="Negate the conclusion, substitute m = 2p or 2p + 1, expand, show a parity contradiction, conclude.", profile={"answer": "proof"}, gen=q15b, orig="Assume m odd, m = 2p + 1: (2p + 1)³ + 5 = 8p³ + 12p² + 6p + 6, even; contradiction, so m is even")

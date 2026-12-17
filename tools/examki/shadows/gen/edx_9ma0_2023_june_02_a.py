"""ExamKI shadows for EDX_9MA0_2023_JUNE_02, part a: Q01_U01 to Q09_U02. 3 shadows per unit."""
from common import *
import sympy as sp
import math
U = {}; SKIP = {}
SUB = "₀₁₂₃₄₅₆₇₈₉"
SM = {"n": "ₙ", "+": "₊", "r": "ᵣ"}
def sb(n): return "".join(SM[c] if c in SM else SUB[int(c)] for c in str(n))
def fm(s): return str(s).replace("-", "−")
def fq(x): return fm(fs(x))
def cf(v):
    v = F(v); return fq(v) if v.denominator == 1 else f"({fq(v)})"
def srd(e): return str(e).replace("*", "").replace("sqrt(", "√").replace(")", "")
SUP = {2: "²", 3: "³", 4: "⁴", 1: ""}
def poly(terms):
    """terms: list of (coefficient, power of x or None for a constant) -> text like 'x³ + 4x² − 9x + 7'."""
    out = ""
    for c, p in terms:
        c = F(c)
        if c == 0: continue
        var = "" if p is None else "x" + SUP[p]
        mag = abs(c)
        body = (cf(mag) if (mag != 1 or p is None) else "") + var
        if not out: out = ("−" if c < 0 else "") + body
        else: out += (" − " if c < 0 else " + ") + body
    return out
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"

# Q01 concavity of a cubic
Q01P = ((4, -9, 7), (5, -6, 2), (7, -10, -4))
def q01():
    out = []
    for a, b, c in Q01P:
        f2 = poly([(6, 1), (2*a, None)]); r = F(-a, 3); assert r.denominator > 1 and r != F(-2, 3)
        out.append(sh("new cubic", f"f(x) = {poly([(1, 3), (a, 2), (b, 1), (c, None)])}\n\n(a) Find f″(x)\n\n(2)\n\n(b) (i) Solve f″(x) = 0\n\n(ii) Hence find the range of values of x for which f(x) is concave.\n\n(2)",
          f"f″(x) = {f2}; x = {fq(r)}; concave for x < {fq(r)}",
          ms(("M1", "Attempt to differentiate twice: ...x² + ...x + ... then ...x + ...", "Allow for any one of x³ → ...x² → ...x, or the x² term, or the x term, being differentiated correctly"), ("A1cso", f"f″(x) = {f2}"), ("B1ft", f"x = {fq(r)} oe (from solving their f″(x) = 0)"), ("B1ft", f"x < {fq(r)} oe (follow through their single value; x ≤ also allowed)", "Two inequalities given without choosing one scores B0")),
          [f"f′(x) = {poly([(3, 2), (2*a, 1), (b, None)])}", f"f″(x) = {f2}", f"{f2} = 0 ⇒ x = {fq(r)}", f"Concave means f″(x) < 0, so x < {fq(r)}"],
          ["Slip in the final coefficient when differentiating twice", "Sign error rearranging the linear equation, or not simplifying the fraction", "Giving x > the critical value: concave needs f″(x) < 0, not > 0"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="differentiation (second derivative, concavity)", method="Differentiate twice, solve f″(x) = 0, concave where f″(x) < 0.", profile={"givens": "integer coefficients, monic cubic with a negative linear term", "answer": "non-integer negative fraction, inequality x < c"}, gen=q01, orig="f″(x) = 6x + 4; x = −2/3; concave for x < −2/3")

# Q02 periodic recurrence
Q02P = ((42, 6, 4, "-", 25), (30, 8, 3, "+", 21), (50, 9, 6, "-", 29))
def q02():
    out = []
    for u1, p, q, sg, N in Q02P:
        s = -1 if sg == "-" else 1
        def step(n, u): return u + p*round(math.cos(n*math.pi/2)) + s*q*(-1)**n
        us = [u1]
        for n in range(1, N): us.append(step(n, us[-1]))
        u2, u3, u4 = us[1], us[2], us[3]; u5 = step(4, u4)
        assert u5 == u1 and all(v > 0 for v in us) and (N - 1) % 4 == 0 and len({u1, u2, u3, u4}) == 4
        S4 = u1 + u2 + u3 + u4; cyc = (N - 1)//4; tot = sum(us); assert tot == cyc*S4 + u1 and tot != 851
        rule = f"u{sb('n+1')} = u{sb('n')} + {p}cos(nπ/2) {sg.replace('-', '−')} {q}(−1)ⁿ"
        eq2 = f"u{sb(2)} = {u1} + {p}cos(π/2) {sg.replace('-', '−')} {q}(−1) = {u2}"
        out.append(sh("new constants", f"A sequence u{sb(1)}, u{sb(2)}, u{sb(3)}, ... is defined by\n\nu{sb(1)} = {u1}\n\n{rule}\n\n(a) (i) Show that u{sb(2)} = {u2}\n\n(ii) Find the value of u{sb(3)} and the value of u{sb(4)}\n\n(3)\n\nGiven that the sequence is periodic with order 4\n\n(b) (i) write down the value of u{sb(5)}\n\n(ii) find the value of Σ u{sb('r')} for r = 1 to {N}\n\n(3)",
          f"(a)(ii) u{sb(3)} = {u3}, u{sb(4)} = {u4}; (b)(i) u{sb(5)} = {u5}; (ii) {tot}",
          ms(("B1*", f"Correct use of the formula with n = 1 and no errors, e.g. {eq2}", "cos(π/2) must be seen evaluated or replaced by 0"), ("M1", f"Correct attempt to use the formula with n = 2 and u{sb(2)} = {u2}, or n = 3 with their u{sb(3)}", f"May be implied by u{sb(3)} = {u3}"), ("A1", f"u{sb(3)} = {u3} and u{sb(4)} = {u4}"), ("B1", f"u{sb(5)} = {u1}"),
             ("M1", f"Correct method for the sum, e.g. {cyc}({u1} + {u2} + {u3} + {u4}) + {u1}", "Using an AP or GP sum formula scores M0"), ("A1", f"{tot}")),
          [eq2, f"u{sb(3)} = {u2} + {p}cos(π) {sg.replace('-', '−')} {q}(+1) = {u3}; u{sb(4)} = {u3} + {p}cos(3π/2) {sg.replace('-', '−')} {q}(−1) = {u4}", f"u{sb(5)} = {u1}, so the terms repeat in blocks of 4", f"Each block sums to {S4}; {N} terms = {cyc} blocks + u{sb(1)}", f"Σ = {cyc} × {S4} + {u1} = {tot}"],
          ["Using degrees instead of radians for cos(nπ/2)", "Sign slip on the last term because of odd or even powers of −1", "Substituting un+1 for n, or using their wrong u₂ in (b) when u₂ was given", f"Multiplying a block by {cyc + 1} instead of {cyc}, or forgetting the extra term u₁", "Treating the sequence as an arithmetic progression"], cw="Show that"))
    return out
U["Q02_U01"] = dict(type="sequences (periodic recurrence relation)", method="Generate u2 to u5 from the recurrence, use period 4 to sum.", profile={"givens": "integers", "working": "integers, cos values 0, −1, 0, 1", "answer": "integer"}, gen=q02, orig="u3 = 28, u4 = 33; u5 = 35; 851")

# Q03 logarithmic equation
Q03P = ((2, 2, 1, 6), (3, 2, 2, 7), (2, 3, 4, 12))
def lg(b): return "log" + sb(b)
def q03_data():
    res = []
    for bs, c, a, b in Q03P:
        k = bs**c; A = k - 1; S = a + b; P = a*b; D = S*S + 4*A*P; r = math.isqrt(D); assert r*r == D
        r1 = F(S + r, 2*A); r2 = F(S - r, 2*A); assert r1.denominator == 1 and r1 > 0 and r2 < 0 and r2.denominator > 1 and A*r1*r1 - S*r1 - P == 0 and A*r2*r2 - S*r2 - P == 0
        res.append((bs, c, a, b, k, A, S, P, r1, r2))
    return res
def q03_eq(bs, c, a, b): return f"{lg(bs)}(x + {a}) + {lg(bs)}(x + {b}) = {c} + 2{lg(bs)}x"
def q03a():
    out = []
    for bs, c, a, b, k, A, S, P, r1, r2 in q03_data():
        quad = f"{A}x² − {S}x − {P} = 0"
        out.append(sh("new constants", f"Given that\n\n{q03_eq(bs, c, a, b)}\n\n(a) show that\n\n{quad}\n\n(3)",
          quad, ms(("M1", f"Uses one correct log law, e.g. {lg(bs)}(x + {a}) + {lg(bs)}(x + {b}) = {lg(bs)}(x + {a})(x + {b}), or {c} = {lg(bs)}{k}, or 2{lg(bs)}x = {lg(bs)}x²"), ("dM1", f"Fully correct work leading to a correct equation with no logs, e.g. (x + {a})(x + {b}) = {k}x²", "Depends on the first M1"), ("A1*", f"{quad} with no errors")),
          [f"{lg(bs)}(x + {a}) + {lg(bs)}(x + {b}) = {lg(bs)}(x + {a})(x + {b})", f"{c} + 2{lg(bs)}x = {lg(bs)}{k} + {lg(bs)}x² = {lg(bs)}{k}x²", f"(x + {a})(x + {b}) = {k}x² ⇒ {quad}"],
          ["Subtracting logs as if dividing the arguments inconsistently, e.g. log of a quotient divided by log x²", f"Writing 2{lg(bs)}x as {lg(bs)}2x", f"Writing the constant {c} as {lg(bs)}{c} instead of {lg(bs)}{k}"], cw="Show that"))
    return out
def q03b():
    out = []
    for bs, c, a, b, k, A, S, P, r1, r2 in q03_data():
        quad = f"{A}x² − {S}x − {P} = 0"
        out.append(sh("new constants", f"Given that the equation\n\n{q03_eq(bs, c, a, b)}\n\nmay be written as\n\n{quad}\n\n(b) (i) Write down the roots of the equation {quad}\n\n(ii) Hence state which of the roots in part (b)(i) is not a solution of\n\n{q03_eq(bs, c, a, b)}\n\ngiving a reason for your answer.\n\n(2)",
          f"(i) x = {fq(r1)}, x = {fq(r2)}; (ii) x = {fq(r2)} is not a solution because {lg(bs)}({fq(r2)}) is not real",
          ms(("B1", f"x = {fq(r1)}, x = {fq(r2)}"), ("B1", f"x ≠ {fq(r2)} (the negative root) and a valid reason, e.g. {lg(bs)}({fq(r2)}) is not real, or you cannot take the log of a negative number", "Not accepted: logs cannot be negative, or a math error, without saying the argument is negative")),
          [f"Solve {quad}: x = {fq(r1)} or x = {fq(r2)}", f"x must be positive, since {lg(bs)}x is only defined for x > 0", f"Reject x = {fq(r2)}"],
          ["Saying a log cannot be negative (the argument, not the value, must be positive)", "Rejecting the wrong root, or stating the reason without naming the root"], cw="State"))
    return out
U["Q03_U01"] = dict(type="logarithms (combine logs, reduce to quadratic)", method="Product law, write the constant as a log, remove logs, rearrange to the given quadratic.", profile={"givens": "integers", "answer": "given quadratic with integer coefficients"}, gen=q03a, orig="3x² − 13x − 30 = 0")
U["Q03_U02"] = dict(type="logarithms (reject invalid root)", method="Solve the quadratic; reject the root making a log argument negative.", profile={"answer": "positive integer root and negative non-integer fraction rejected"}, gen=q03b, orig="x = 6, −5/3; reject −5/3 as log₂(−5/3) is not real")

# Q04 cooling model
Q04P = (("tea", "mug", 90, 22, F(13, 2)), ("soup", "bowl", 85, 24, F(17, 2)), ("hot chocolate", "cup", 95, 18, 11))
def q04():
    out = []
    for fluid, vessel, T0, amb, rate in Q04P:
        A = T0 - amb; Bx = F(rate)/A; B = round(float(Bx), 3); assert abs(float(Bx) - B) > 1e-5 and B != 0.136 and Bx.denominator not in (1, 2, 4, 5, 8, 10) and A != 55
        Bs = f"{B:.3f}"; Bst = f"{float(Bx):.4f}"
        out.append(sh("new context", f"{fluid[0].upper() + fluid[1:]} is poured into a {vessel}.\n\nThe temperature of the {fluid}, H °C, t minutes after being poured into the {vessel} is modelled by the equation\n\nH = Ae^(−Bt) + {amb}\n\nwhere A and B are constants.\n\nInitially, the temperature of the {fluid} was {T0} °C.\n\n(a) State the value of A.\n\n(1)\n\nInitially, the {fluid} was cooling at a rate of {float(rate):g} °C per minute.\n\n(b) Find a complete equation linking H and t, giving the value of B to 3 decimal places.\n\n(3)",
          f"(a) A = {A}; (b) H = {A}e^(−{Bs}t) + {amb}",
          ms(("B1", f"A = {A}"), ("M1", f"Differentiates to obtain ± ABe^(−Bt), e.g. dH/dt = −{A}Be^(−Bt)"), ("M1", f"Substitutes t = 0 into dH/dt, sets equal to −{float(rate):g} and solves for B, e.g. −{A}B = −{float(rate):g}, B = awrt {Bs}"), ("A1cso", f"H = {A}e^(−{Bs}t) + {amb}", f"Also accept B from the unrounded value {Bst}")),
          [f"t = 0: H = A + {amb} = {T0}, so A = {A}", f"dH/dt = −{A}Be^(−Bt)", f"At t = 0 the rate is −{float(rate):g}: −{A}B = −{float(rate):g}, B = {Bst}", f"H = {A}e^(−{Bs}t) + {amb}"],
          [f"Giving A = {T0} (the initial temperature) instead of {T0} − {amb}", "Using dH/dt = +7.5-type positive rate: cooling means the rate of change is negative", "Differentiating incorrectly, e.g. leaving out the factor −B", "Rounding B before substituting into the final equation incorrectly or giving too few decimal places"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="differentiation (exponential cooling model)", method="A from initial value, differentiate, use initial rate to find B.", profile={"givens": "integer temperatures, rate to 1 d.p.", "answer": "A integer, B rounded to 3 d.p. (non-terminating)"}, gen=q04, orig="A = 55; H = 55e^(−0.136t) + 30")

# Q05 stationary point, integrate
Q05P = ((2, -6, 1, 2, -4), (2, -9, 3, 4, -35), (6, -12, 1, 1, -5))
def q05_data():
    res = []
    for a, b, c, p, yp in Q05P:
        k = -(a*p**3 + b*p*p + c*p); assert k > 0 and k != 12
        Fp = F(a, 4)*p**4 + F(b, 3)*p**3 + F(c, 2)*p*p + k*p; assert Fp.denominator == 1
        C = yp - Fp; assert C != -28 and C.denominator == 1 and F(a, 4).denominator > 1 and yp < 0
        res.append((a, b, c, p, yp, k, Fp, C))
    return res
def q05_head(a, b, c, p, yp):
    return f"The curve C has equation y = f(x)\n\nThe curve\n\n• passes through the point P({p}, {fm(yp)})\n\n• has a turning point at P\n\nGiven that\n\ndy/dx = {poly([(a, 3), (b, 2), (c, 1)])} + k\n\nwhere k is a constant,\n\n"
def q05a():
    out = []
    for a, b, c, p, yp, k, Fp, C in q05_data():
        ex = f"{a}({p})³ {fm('+' if b > 0 else '−')} {abs(b)}({p})² {fm('+' if c > 0 else '−')} {abs(c)}({p}) + k = 0"
        ev = a*p**3 + b*p*p + c*p
        out.append(sh("new curve", q05_head(a, b, c, p, yp) + f"(a) show that k = {k}\n\n(2)", f"k = {k}",
          ms(("M1", f"Substitutes x = {p} fully into the given derivative, sets = 0 and solves for k, e.g. {ex} ⇒ k = ..."), ("A1*", f"{fm(ev)} + k = 0 ⇒ k = {k} with no errors and sufficient working")),
          [f"Turning point at x = {p} so dy/dx = 0 when x = {p}", f"{ex}", f"{fm(ev)} + k = 0, so k = {k}"],
          ["Writing k = value with no substitution shown", "Substituting the y-coordinate into dy/dx instead of x", "Arithmetic slip in the powers"], cw="Show that"))
    return out
def q05b():
    out = []
    for a, b, c, p, yp, k, Fp, C in q05_data():
        integ = poly([(F(a, 4), 4), (F(b, 3), 3), (F(c, 2), 2), (k, 1)]) + " + c"
        out.append(sh("new curve", q05_head(a, b, c, p, yp) + f"Given that k = {k},\n\n(b) hence find the coordinates of the point where C crosses the y-axis.\n\n(3)", f"(0, {fq(C)})",
          ms(("M1", f"Attempts to integrate: at least two terms with the power increased by 1, e.g. {a}x³ → ...x⁴, or {fm(b)}x² → ...x³"), ("dM1", f"Substitutes x = {p}, y = {fm(yp)} into an integrated expression containing + c and solves for c, e.g. {fq(Fp)} + c = {fm(yp)}"), ("A1", f"(0, {fq(C)})", f"Accept y = {fq(C)}")),
          [f"y = {integ}", f"x = {p}, y = {fm(yp)}: {fq(Fp)} + c = {fm(yp)}, so c = {fq(C)}", f"x = 0 gives y = c = {fq(C)}", f"C crosses the y-axis at (0, {fq(C)})"],
          ["Not including + c, or substituting x = 0 before finding c", "Using the y-value of P with the wrong sign", "Differentiating instead of integrating", "Giving the point as (−c, 0), or only a value for c"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="differentiation (stationary point, find constant)", method="Substitute the turning-point x into dy/dx = 0 and solve for k.", profile={"givens": "integer coefficients, negative y-coordinate", "answer": "positive integer k"}, gen=q05a, orig="k = 12")
U["Q05_U02"] = dict(type="integration (find curve from derivative and a point)", method="Integrate, use the point to find c, evaluate at x = 0.", profile={"working": "fractional coefficients (1/2, 5/2 style) that combine to an integer", "answer": "negative integer y-intercept"}, gen=q05b, orig="(0, −28)")

# Q06 vectors: parallel sides, speed
Q06P = ((15, 20, (16, 30), 4, 3, 7), (9, 12, (20, 21), 6, 2, 7), (20, 21, (14, 48), 4, 4, 10))
def q06_data():
    res = []
    for a, b, ad, lam, laps, mins in Q06P:
        A = (a, 0); B = (0, b); D = (a + ad[0], ad[1]); C = (lam*ad[0], b + lam*ad[1])
        ab = math.hypot(a, b); assert ab == int(ab)
        bc = lam*math.hypot(*ad); da = math.hypot(*ad); assert bc == int(bc) and da == int(da)
        cdv = (C[0] - D[0], C[1] - D[1]); g = math.gcd(abs(cdv[0]), abs(cdv[1])); assert g > 1
        m = (cdv[0]//g)**2 + (cdv[1]//g)**2; assert math.isqrt(m)**2 != m
        cd = math.hypot(*cdv); per = ab + bc + da + cd; v = laps*per/mins*60/1000; assert 6 < v < 16 and abs(v - 6.99) > 0.05 and abs(v*100 - round(v*100)) > 0.02
        res.append(dict(A=A, B=B, C=C, D=D, ad=ad, lam=lam, laps=laps, mins=mins, ab=int(ab), bc=int(bc), da=int(da), cdg=g, cdm=m, cd=cd, per=per, v=v, cdv=cdv))
    return res
def vec(p):
    x, y = p; s = ""
    if x: s += (str(x) if x != 1 else "") + "i"
    if y: s += (" + " if s else "") + (str(y) if y != 1 else "") + "j"
    return s
def q06_head(d):
    return f"Relative to a fixed origin O,\n\n• A is the point with position vector {vec(d['A'])}\n\n• B is the point with position vector {vec(d['B'])}\n\n• C is the point with position vector ({vec(d['C'])})\n\n• D is the point with position vector ({vec(d['D'])})\n\n"
def q06a():
    out = []
    for d in q06_data():
        ad, lam = d['ad'], d['lam']; bc = (lam*ad[0], lam*ad[1]); g = math.gcd(*ad); u = (ad[0]//g, ad[1]//g)
        out.append(sh("new points", q06_head(d) + "(a) Show that AD is parallel to BC.\n\n(2)", f"AD = {vec(ad)}, BC = {vec(bc)} = {lam}AD, so AD is parallel to BC",
          ms(("M1", f"Attempts both AD→ = ±({vec(ad)}) and BC→ = ±({vec(bc)})", "Adding position vectors scores M0"), ("A1*cso", f"Correct vectors with BC→ = {lam}AD→ (or AD→ = (1/{lam})BC→, or equal gradients) and a conclusion that AD is parallel to BC")),
          [f"AD→ = OD→ − OA→ = {vec(ad)}", f"BC→ = OC→ − OB→ = {vec(bc)}", f"BC→ = {lam}AD→, so AD and BC are parallel"],
          ["Adding the position vectors instead of subtracting", "Showing only equal gradients without a conclusion about parallel lines", "Misreading B as bi instead of bj"], cw="Show that"))
    return out
def q06b():
    out = []
    for d in q06_data():
        ad, lam = d['ad'], d['lam']; g, m = d['cdg'], d['cdm']
        cds = f"{g}√{m}"; tot = f"{d['ab']} + {d['bc']} + {d['da']} + {cds}"
        v = d['v']; vs = f"{v:#.3g}"
        out.append(sh("new points", q06_head(d) + f"Points A, B, C and D are used to model the vertices of a running track in the shape of a quadrilateral.\n\nRunners complete one lap by running along all four sides of the track.\n\nThe lengths of the sides are measured in metres.\n\nGiven that a particular runner takes exactly {d['mins']} minutes to complete {d['laps']} laps,\n\n(b) calculate the average speed of this runner, giving the answer in kilometres per hour.\n\n(4)",
          f"{vs} km/h",
          ms(("M1", "Attempts Pythagoras to find at least two of the lengths AB, BC, CD, DA"), ("A1", f"At least two lengths correct, e.g. AB = {d['ab']}, DA = {d['da']}, BC = {d['bc']}, CD = {cds} (awrt {d['cd']:.0f} m)"),
             ("dM1", f"Attempts the average speed using all four lengths, e.g. {d['laps']} × ({d['per']:.1f}) ÷ {d['mins']} then converts units", "May divide by the number of laps and time in either order; units need not be correct for this mark"), ("A1", f"awrt {vs} (km/h)", "Accept the exact form")),
          [f"AB = √({d['A'][0]}² + {d['B'][1]}²) = {d['ab']}", f"BC→ = {vec((lam*ad[0], lam*ad[1]))}, BC = {d['bc']}", f"DA = {d['da']}", f"CD→ = {fm(vec((-d['cdv'][0], -d['cdv'][1])))} up to sign, CD = {cds} = {d['cd']:.1f}", f"One lap = {d['per']:.1f} m, {d['laps']} laps = {d['laps']*d['per']:.1f} m in {d['mins']} minutes", f"Speed = {d['laps']*d['per']/d['mins']:.1f} m/min = {vs} km/h"],
          ["Using the wrong number of laps, or dividing by the time for one lap", "Converting m/min to km/h incorrectly (× 60 ÷ 1000)", "Leaving out CD, or finding fewer than four lengths", "Not showing the Pythagoras working for each side", "Giving the answer in m/min"], cw="Calculate"))
    return out
U["Q06_U01"] = dict(type="vectors (show parallel)", method="Find AD and BC by subtraction, show one is a multiple of the other.", profile={"givens": "integer position vectors in i, j", "answer": "BC = integer multiple of AD"}, gen=q06a, orig="AD = 10i + 24j, BC = 50i + 120j = 5AD")
U["Q06_U02"] = dict(type="vectors (lengths, average speed)", method="Pythagoras for four sides, perimeter, laps over time, convert m/min to km/h.", profile={"working": "three integer lengths and a simplifying surd", "answer": "km/h to 3 s.f."}, gen=q06b, orig="6.99 km/h")

# Q07 implicit differentiation and normal
Q07P = ((3, 3, -1, 6), (4, 3, -2, 7), (3, 4, -2, 6))
def q07():
    out = []
    for p, q, x0, y0 in Q07P:
        K = x0**3 + p*x0*y0 + q*y0*y0; assert K > 0 and K != 47
        N = 3*x0*x0 + p*y0; D = p*x0 + 2*q*y0; g = math.gcd(N, D); assert g > 1 and N//g > 1 and D//g > 1 and D > 0 and N > 0
        Np, Dp = N//g, D//g; c = Np*y0 - Dp*x0; assert c > 0 and math.gcd(math.gcd(Dp, Np), c) == 1
        eq = f"{Dp}x − {Np}y + {c} = 0"
        xx, yy = sp.symbols('x y'); chk = sp.idiff(xx**3 + p*xx*yy + q*yy**2 - K, yy, xx).subs({xx: x0, yy: y0}); assert chk == sp.Rational(-N, D)
        dydx = f"−({p}y + 3x²)/({p}x + {2*q}y)"
        lhs = f"x³ + {p}xy + {q}y² = {K}"
        out.append(sh("new curve", f"In this question you must show all stages of your working.\n\nSolutions relying on calculator technology are not acceptable.\n\nA curve has equation\n\n{lhs}\n\n(a) Find dy/dx in terms of x and y\n\n(4)\n\nThe point P({fm(x0)}, {y0}) lies on the curve.\n\n(b) Find the equation of the normal to the curve at P, giving your answer in the form ax + by + c = 0, where a, b and c are integers to be found.\n\n(3)",
          f"(a) dy/dx = {dydx}; (b) {eq}",
          ms(("M1", f"Differentiates x³ → ...x² and {q}y² → ...y dy/dx (constant term differentiates to 0)"), ("B1", f"Product rule on {p}xy: {p}y + {p}x dy/dx"), ("M1", "Valid attempt to make dy/dx the subject with exactly two terms in dy/dx"), ("A1", f"dy/dx = {dydx} oe"),
             ("M1", f"Substitutes x = {fm(x0)}, y = {y0} into their dy/dx to find the gradient, {fm(-N)}/{D} = {fm(F(-N, D))}"), ("dM1", f"Uses the negative reciprocal gradient {fq(F(D, N))} with P to form the equation of the normal"), ("A1", f"{eq} or any integer multiple, including = 0")),
          [f"3x² + {p}y + {p}x dy/dx + {2*q}y dy/dx = 0", f"dy/dx = {dydx}", f"At P: dy/dx = −({p*y0} + {3*x0*x0})/({fm(p*x0)} + {2*q*y0}) = {fm(F(-N, D))}", f"Normal gradient = {fq(F(D, N))}: y − {y0} = {fq(F(D, N))}(x + {-x0})", f"{eq}"],
          ["Not differentiating the constant on the right-hand side to 0 (or including it as a term)", f"Missing the product rule on the xy term", "Sign error in the rearrangement for dy/dx", "Using the tangent gradient instead of the negative reciprocal", "Substituting into x and y the wrong way round, or not giving the equation in the required integer form"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="implicit differentiation, normal", method="Differentiate implicitly (product rule), substitute P, negative reciprocal, rearrange to integer form.", profile={"givens": "integers, P with x negative and y positive", "working": "gradient reduces, negative tangent gradient", "answer": "integer coefficients a x + b y + c = 0, b < 0, c > 0"}, gen=q07, orig="dy/dx = −(2y + 3x²)/(2x + 6y); 13x − 11y + 81 = 0")

# Q08 harmonic form and arithmetic series
Q08P = ((7, 1), (11, 1), (5, 3))
def q08():
    out = []
    for n, m in Q08P:
        q = (n - 1)*m; assert q % 2 == 0 and n % 2 == 1
        Rsq = 4 + q*q; R = sp.sqrt(Rsq); assert R.is_Mul and R != 2*sp.sqrt(17); al = math.atan2(q, 2); assert 0 < al < math.pi/2
        als = f"{al:.3f}"; assert abs(al*1000 - round(al*1000)) > 0.02 and abs(al*100 - round(al*100)) > 0.02
        mx = sp.Rational(n, 2)*R; mxs = srd(mx); Rs = srd(R)
        sx = "sin x" if m == 1 else f"{m} sin x"; sx2 = "2 sin x" if m == 1 else f"{2*m} sin x"
        x_s = f"{al:.2f}"
        out.append(sh("new sequence", f"(a) Express 2 cos θ + {q} sin θ in the form R cos(θ − α), where R and α are constants, R > 0 and 0 < α < π/2\n\nGive the exact value of R and give the value of α in radians to 3 decimal places.\n\n(3)\n\nThe first three terms of an arithmetic sequence are\n\ncos x     cos x + {sx}     cos x + {sx2}     x ≠ nπ\n\nGiven that S{sb(n)} represents the sum of the first {n} terms of this sequence as x varies,\n\n(b) (i) find the exact maximum value of S{sb(n)}\n\n(ii) deduce the smallest positive value of x at which this maximum value of S{sb(n)} occurs.\n\n(3)",
          f"(a) R = {Rs}, α = {als}; (b)(i) {mxs}; (ii) x = {x_s}",
          ms(("B1", f"R = {Rs} (or √{Rsq}); ±R scores B0, a decimal scores B0 unless the exact value is seen"), ("M1", f"Proceeds to a value for α from tan α = {q}/2, or cos α = 2/√{Rsq}, or sin α = {q}/√{Rsq}"), ("A1", f"α = awrt {als}"),
             ("M1", f"Attempts the maximum as {n}/2 × their R, e.g. {n}/2 × {Rs}", f"S{sb(n)} = {n}cos x + {n*(n-1)*m//2}sin x is also acceptable, with maximum √({n}² + {n*(n-1)*m//2}²)"), ("A1", f"{mxs} oe"), ("B1ft", f"x = awrt {x_s} (follow through their α, even if in degrees)")),
          [f"R = √(2² + {q}²) = √{Rsq} = {Rs}", f"R cos α = 2, R sin α = {q}, tan α = {q//2}, α = {als}", f"S{sb(n)} = ({n}/2)(2cos x + {q} sin x)", f"Maximum of 2cos x + {q} sin x is R = {Rs}, so maximum S{sb(n)} = ({n}/2) × {Rs} = {mxs}", f"This occurs when cos(x − α) = 1, so x = α = {x_s}"],
          ["Not relating the sum S to the form in part (a), or using the wrong factor (n instead of n/2)", "Stating the minimum value instead of the maximum", "Giving α in degrees, or a rounded R", "Reversing the form: finding tan α = 2/q rather than q/2"], cw="Express"))
    return out
U["Q08_U01"] = dict(type="trigonometry (R cos(θ − α) and arithmetic series maximum)", method="Harmonic form, sum of an AP as p cos x + q sin x, maximum is (n/2)R at x = α.", profile={"givens": "integers", "working": "R is a simplifiable surd", "answer": "exact surd maximum, α to 3 d.p., x to 3 s.f."}, gen=q08, orig="R = 2√17, α = 1.326; 9√17; x = 1.33")

# Q09 parametric to Cartesian, tangent
Q09P = ((4, 3, 5), (1, 2, 4), (6, 5, 2))
def q09_data():
    res = []
    for p, t0, A in Q09P:
        s = p + t0; B = s*s; c0 = -(t0*t0 + 2*p*t0); assert sp.isprime(s) and B == p*p - c0 and (p, t0, A) != (3, 2, 3)
        assert math.gcd(B, A) == 1
        res.append((p, t0, A, s, B, c0, 2*A*B))
    return res
def q09_eqs(p, c0, A):
    return f"x = t² + {2*p}t {fm('+' if c0 > 0 else '−')} {abs(c0)}     y = {2*A} ln(t + {p})     t > −{p}"
def q09a():
    out = []
    for p, t0, A, s, B, c0, c in q09_data():
        out.append(sh("new curve", f"The curve C has parametric equations\n\n{q09_eqs(p, c0, A)}\n\n(a) Show that a Cartesian equation for C is\n\ny = A ln(x + B)     x > −B\n\nwhere A and B are integers to be found.\n\n(3)", f"y = {A} ln(x + {B})",
          ms(("M1", f"Attempts to complete the square: x = (t + {p})² − {B}"), ("M1", f"Rearranges to (t + {p})² = x + {B}, t + {p} = (x + {B})^(1/2) and substitutes into y correctly"), ("A1cso", f"y = {A} ln(x + {B}) with all stages shown, including y =")),
          [f"x = (t + {p})² − {B}", f"t + {p} = (x + {B})^(1/2)", f"y = {2*A} ln(x + {B})^(1/2) = {A} ln(x + {B})"],
          [f"Factorising t² + {2*p}t {fm('+' if c0 > 0 else '−')} {abs(c0)} and treating one factor as t + {p}", f"Forgetting that ln of a square root halves the multiplier: {2*A} × 1/2 = {A}", "Not completing the square, so t cannot be eliminated"], cw="Show that"))
    return out
def q09b():
    out = []
    for p, t0, A, s, B, c0, c in q09_data():
        eq = f"{B}y − {A}x = {c} ln {s}"
        assert F(A, B) == F(A, B)
        out.append(sh("new curve", f"The curve C has parametric equations\n\n{q09_eqs(p, c0, A)}\n\nThe curve C cuts the y-axis at the point P\n\n(b) Show that the equation of the tangent to C at P can be written in the form\n\nax + by = c ln {s}\n\nwhere a, b and c are integers to be found.\n\n(4)",
          f"{fm(-A)}x + {B}y = {c} ln {s}",
          ms(("B1ft", f"At x = 0, y = {A} ln {B} oe, e.g. {2*A} ln {s}"), ("M1", f"dy/dx = {A}/(x + {B}) at x = 0, giving gradient {A}/{B}; or dy/dx = {2*A}/(t + {p}) ÷ (2t + {2*p}) at t = {t0}"), ("dM1", f"Equation of the tangent: y − {A} ln {B} = ({A}/{B})x"), ("A1", f"{eq} (any integer multiple, in the form ax + by = c ln {s})")),
          [f"x = 0: (t + {p})² = {B}, t = {t0}, y = {2*A} ln {s} = {A} ln {B}", f"dy/dx = {A}/(x + {B}) = {A}/{B} at P", f"y − {A} ln {B} = ({A}/{B})x", f"{B}y − {A}x = {A*B} ln {B} = {c} ln {s}"],
          ["Taking x = 0 into the parametric equation for y without solving for t", "Using the gradient of the normal, or an unsimplified dy/dx", f"Not using ln {B} = 2 ln {s} to reach the required form", "Using t = −p or the wrong root when x = 0"], cw="Show that"))
    return out
U["Q09_U01"] = dict(type="parametric equations to Cartesian (logarithmic)", method="Complete the square for x, eliminate t, apply the power law for logs.", profile={"givens": "integers", "answer": "integers A, B with B a perfect square"}, gen=q09a, orig="y = 3 ln(x + 25)")
U["Q09_U02"] = dict(type="parametric equations, tangent at the y-axis", method="Find the point at x = 0, gradient from the Cartesian form or dy/dt ÷ dx/dt, equation of the tangent in a x + b y = c ln s form.", profile={"givens": "integers", "answer": "integer a, b, c with ln of a prime"}, gen=q09b, orig="25y − 3x = 150 ln 5")

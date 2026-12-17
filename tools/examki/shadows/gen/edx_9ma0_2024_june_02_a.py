"""ExamKI shadows for EDX_9MA0_2024_JUNE_02, part a (Q01_U01 to Q08_U01). 3 shadows per unit."""
from common import *
import math
U = {}; SKIP = {}
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"
SUP = {2: "²", 3: "³"}

def co(c):
    """coefficient text without a written-out 1"""
    return "" if c == 1 else ("−" if c == -1 else str(c))
def poly(terms):
    """terms: list of (coef, monomial) with monomial like 'x²' or ''; nonzero coefs."""
    s = ""
    for i, (c, m) in enumerate(terms):
        c = F(c); assert c != 0 and c.denominator == 1; c = int(c)
        body = (str(abs(c)) if (m == "" or abs(c) != 1) else "") + m
        if i == 0: s += ("−" if c < 0 else "") + body
        else: s += (" − " if c < 0 else " + ") + body
    return s
def vec(v):
    return poly([(c, n) for c, n in zip(v, "ijk") if c != 0]) if True else ""
def vsub(a, b): return tuple(x - y for x, y in zip(a, b))
def vadd(a, b): return tuple(x + y for x, y in zip(a, b))
def vmul(f, a): return tuple(F(f) * x for x in a)
def vint(a):
    assert all(F(x).denominator == 1 for x in a); return tuple(int(x) for x in a)
def d2(a, b): return sum((x - y) ** 2 for x, y in zip(a, b))

# ---------------- Q01 ----------------
Q01P = ((5, -4, 3, -9), (3, -8, 6, -2), (7, -5, 4, -6))
def q01():
    out = []
    for a, b, c, d in Q01P:
        y = poly([(a, "x³"), (b, "x²"), (c, "x"), (d, "")])
        d1 = (3*a, 2*b, c); d1s = poly([(d1[0], "x²"), (d1[1], "x"), (d1[2], "")])
        d2c = (6*a, 2*b); d2s = poly([(d2c[0], "x"), (d2c[1], "")])
        xv = F(-2*b, 6*a)
        assert b < 0 and xv > 0 and xv.denominator > 1 and xv != F(7, 12) and a > 0 and c > 0 and d < 0
        out.append(sh("new cubic", f"y = {y}\n\n(a) Find in simplest form\n\n(i) dy/dx\n\n(ii) d²y/dx²\n\n(3)\n\n(b) Hence find the exact value of x when d²y/dx² = 0\n\n(2)",
          f"(a)(i) {d1s}; (ii) {d2s}; (b) x = {fs(xv)}",
          ms(("M1", f"Differentiates: a power of x decreased by 1, e.g. x³ → x², x² → x, {c}x → {c} or {d} → 0"), ("A1", f"dy/dx = {d1s}"), ("A1ft", f"d²y/dx² = {d2s} (or follow through their dy/dx)"),
             ("M1", f"Sets their second derivative {d2s} = 0 and proceeds to a value for x"), ("A1", f"x = {fs(xv)} oe (exact, not a rounded decimal)")),
          [f"dy/dx = {d1s}", f"d²y/dx² = {d2s}", f"{d2s} = 0 so x = {fs(xv)}"],
          ["Leaving the constant term or writing x¹ for x", "Putting dy/dx = 0 instead of d²y/dx² = 0", "Giving a rounded decimal instead of the exact value"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="differentiation", method="Differentiate a cubic twice, set the second derivative to zero.", profile={"givens": "integer coefficients, one negative", "answer": "non-integer fraction"}, gen=q01, orig="(a)(i) 12x² − 14x + 5; (ii) 24x − 14; (b) x = 7/12")

# ---------------- Q02 ----------------
Q02P = (("Priya", 6200, 500, 20, 20, 15), ("Ravi", 9900, 700, 25, 24, 20), ("Marcus", 4290, 300, 10, 22, 18))
def q02_chk(L, a, d, r1):
    B = F(2*a + d, d); C = F(2*L, d); assert B.denominator == 1 and C.denominator == 1
    r2 = B - r1; assert r1 * r2 == C and r2 > r1 and r1 + r2 == B and a - (r1 - 1) * d > 0 and F(r1 * (2*a - (r1 - 1)*d), 2) == L
    return int(B), int(C), int(r2)
def q02_intro(nm, L, a, d):
    return f"{nm} takes out an interest-free loan of £{L}\n\n{nm} makes a payment every month to pay back the loan.\n\n{nm} repays £{a} in month 1, £{a-d} in month 2, £{a-2*d} in month 3, and so on, so that the amounts repaid each month form an arithmetic sequence.\n\n"
def q02a():
    out = []
    for nm, L, a, d, r1, m in Q02P:
        q02_chk(L, a, d, r1); v = a + (m - 1) * d * -1; assert 0 < m < r1 and v > 0 and v != 290
        out.append(sh("new loan", q02_intro(nm, L, a, d) + f"Show that {nm} repays £{v} in month {m}\n\n(1)", f"£{v}",
          ms(("B1*", f"u{m} = {a} + {m-1} × (−{d}) = {v}", f"or {a} − {m-1} × {d} = {v}")),
          [f"u₁ = {a}, d = −{d}", f"u{m} = {a} + {m-1} × (−{d}) = {v}"], ["Using n instead of n − 1 and getting " + str(a + m * -d), "Adding the common difference instead of subtracting"], cw="Show that"))
    return out
def q02b():
    out = []
    for nm, L, a, d, r1, m in Q02P:
        B, C, r2 = q02_chk(L, a, d, r1)
        out.append(sh("new loan", q02_intro(nm, L, a, d) + f"After {nm}'s Nth payment, the loan is completely paid back.\n\n(a) Show that N² − {B}N + {C} = 0\n\n(2)\n\n(b) Hence find the value of N.\n\n(2)", f"N² − {B}N + {C} = 0; N = {r1}",
          ms(("M1", f"Uses a correct sum formula with a = {a} and d = −{d} (or +{d}) and sets it equal to {L}: {L} = N(2 × {a} + (N − 1) × (−{d}))/2"),
             ("A1*", f"Expands brackets then rearranges to N² − {B}N + {C} = 0 with no errors", f"e.g. {2*L} = {2*a+d}N − {d}N², so {d}N² − {2*a+d}N + {2*L} = 0"),
             ("M1", f"Solves the quadratic by any correct method to obtain at least one of N = {r1}, {r2}"),
             ("A1", f"Selects the smaller value N = {r1} (the loan is paid off after {r1} payments)")),
          [f"S_N = N(2 × {a} + (N − 1) × (−{d}))/2 = {L}", f"{2*L} = N({2*a+d} − {d}N)", f"N² − {B}N + {C} = 0, so (N − {r1})(N − {r2}) = 0", f"N = {r1} (smaller root, the loan is already repaid by then)"],
          ["Giving both values or choosing the larger root", "Using the nth term formula instead of the sum", "Missing brackets around (N − 1) × (−d)"], cw="Show that"))
    return out
U["Q02_U01"] = dict(type="arithmetic sequences", method="Find a term u_n = a + (n−1)d for a repayment plan.", profile={"givens": "integers, negative common difference", "answer": "integer money value"}, gen=q02a, orig="£290")
U["Q02_U02"] = dict(type="arithmetic series (quadratic from a sum)", method="Set S_N = loan, rearrange to quadratic, take smaller root.", profile={"givens": "integers", "answer": "smaller of two integer roots"}, gen=q02b, orig="N² − 81N + 1620 = 0; N = 36")

# ---------------- Q03 ----------------
Q03P = (((7, -3), 4, 2, 2, 4), ((5, -4), 3, 2, 3, 9), ((10, -2), 6, 4, 4, 5))
def q03():
    out = []
    for (px, py), h, p, q, r in Q03P:
        i = (px + h, py); ii = (F(px, p), py); iii = (-px, q*py + r)
        assert ii[0].denominator > 1 and iii[1] < 0 and py < 0 and iii[0] < 0 and i != (5, -2)
        iis = dec(ii[0])
        out.append(sh("new point and transformations", f"The point P({px}, −{-py}) lies on the curve with equation y = f(x), x ∈ ℝ\n\nFind the coordinates of the point to which P is mapped when the curve with equation y = f(x) is transformed to the curve with equation\n\n(i) y = f(x − {h})\n\n(ii) y = f({p}x)\n\n(iii) y = {q}f(−x) + {r}\n\n(4)",
          f"(i) ({i[0]}, −{-i[1]}); (ii) ({iis}, −{-ii[1]}); (iii) ({iii[0]}, −{-iii[1]})".replace("(-", "(−"),
          ms(("B1", f"({i[0]}, −{-i[1]}) oe"), ("B1", f"({iis}, −{-ii[1]}) oe"), ("B1", f"One correct coordinate for (iii): x = −{px} or y = −{-iii[1]}"), ("B1", f"({iii[0]}, −{-iii[1]}): both coordinates correct (B0B1 is not possible)".replace("(-", "(−"))),
          [f"(i) translation by {h} in the x direction: ({px + h}, −{-py})", f"(ii) stretch scale factor 1/{p} in x: ({iis}, −{-py})", f"(iii) x → −x gives −{px}; y → {q} × (−{-py}) + {r} = −{-iii[1]}"],
          [f"(i) Moving the point {h} to the left", f"(ii) Multiplying x by {p} instead of dividing", "(iii) Doing the +r before the multiplication, or forgetting to reflect x"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="graph transformations", method="Map a point under translation, stretch and reflection with stretch and shift.", profile={"givens": "integers, y negative", "answer": "x = decimal in (ii), negative coordinates in (iii)"}, gen=q03, orig="(i) (5, −2); (ii) (1.5, −2); (iii) (−3, −1)")

# ---------------- Q04 ----------------
def q04_cands():
    res = []
    for q in (2, 3, 4, 5):
        for p in range(1, 4*q):
            if math.gcd(p, q) != 1 or F(p, q) == F(4, 3): continue
            k = F(p, q)
            for s in range(2, 13):
                for c in range(2, 10):
                    u2 = k*s - c; u3 = k*u2 - c
                    if u2.denominator != 1 or u3.denominator != 1 or not (u2 > 0 and u3 < 0 and u3 >= -5): continue
                    m = c + u3
                    if m <= 0 or math.gcd(math.gcd(s, c), int(m)) != 1: continue
                    res.append((k, s, c, int(u3), int(m), int(u2)))
    return res
def q04_pick():
    cs = q04_cands(); got = []
    for q in (2, 3, 5):
        for t in cs:
            if t[0].denominator == q and t[0] > 1 and not any(g[0] == t[0] or g[1:4] == t[1:4] for g in got): got.append(t); break
    assert len(got) == 3 and len({g[0] for g in got}) == 3
    return got
def q04():
    out = []
    for k, s, c, t, m, u2 in q04_pick():
        u2 = int(u2); tot = s + u2 + t
        quad = poly([(s, "k²"), (-c, "k"), (-m, "")])
        other = F(-m, 1) / (s * k); assert s*k*k - c*k - m == 0 and other < 0 and tot != 8 and F(k).denominator > 1
        assert k*u2 - c == t
        out.append(sh("new recurrence", f"A sequence u₁, u₂, u₃, ... is defined by\n\nuₙ₊₁ = kuₙ − {c}\n\nu₁ = {s}\n\nwhere k is a positive constant.\n\nGiven that u₃ = −{-t}\n\n(a) show that\n\n{quad} = 0\n\n(2)\n\n(b) Hence\n\n(i) find the value of k,\n\n(ii) find the value of ∑ uᵣ, where r runs from 1 to 3\n\n(3)",
          f"k = {fs(k)}; sum = {tot}",
          ms(("M1", f"u₂ = {s}k − {c}, u₃ = k({s}k − {c}) − {c}, and sets u₃ = −{-t}"), ("A1*", f"{s}k² − {c}k − {c} = −{-t} leading to {quad} = 0, no errors"),
             ("B1", f"k = {fs(k)} (the positive root only)"), ("M1", f"Finds u₂ = {fs(k)} × {s} − {c} = {u2} and adds u₁ + u₂ + u₃ = {s} + {u2} + (−{-t})"), ("A1", f"{tot}")),
          [f"u₂ = {s}k − {c}; u₃ = k({s}k − {c}) − {c} = −{-t}", f"{quad} = 0 gives k = {fs(k)} or k = {fs(other)}; k > 0 so k = {fs(k)}", f"u₂ = {u2}, u₃ = −{-t}; sum = {s} + {u2} − {-t} = {tot}"],
          ["Giving both roots for k", "Applying the recurrence once only, to get u₂ instead of u₃", "Dropping the minus sign when building u₃"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="recurrence relations", method="Build u3 in terms of k, form quadratic, choose positive root, sum first terms.", profile={"givens": "integers, u3 negative", "answer": "fractional k, integer sum"}, gen=q04, orig="k = 4/3; sum = 8")

# ---------------- Q05 ----------------
Q05P = ((3, 4), (4, 5), (3, 5))
def q05():
    out = []
    for a, b in Q05P:
        v = F(2*a, b*b); assert v.denominator > 1 and v < 1 and v != F(4, 9)
        out.append(sh("new multiples", f"Given that θ is small and in radians, use the small angle approximations to find an approximate numerical value of\n\n(θ tan {a}θ)/(1 − cos {b}θ)\n\n(3)", fs(v),
          ms(("B1", f"One of tan {a}θ ≈ {a}θ or 1 − cos {b}θ ≈ 1 − (1 − ({b}θ)²/2)"), ("M1", f"Uses both approximations: ({a}θ²)/(1 − (1 − ({b}θ)²/2))"), ("A1", f"{fs(v)} or exact equivalent")),
          [f"tan {a}θ ≈ {a}θ", f"1 − cos {b}θ ≈ ({b}θ)²/2 = {fs(F(b*b, 2))}θ²", f"θ × {a}θ ÷ ({fs(F(b*b, 2))}θ²) = {fs(v)}"],
          ["Missing brackets in (bθ)²", "Leaving a term in θ in the answer", f"Using cos {b}θ ≈ 1 − bθ²/2 without squaring b"], cw="Use"))
    return out
U["Q05_U01"] = dict(type="small angle approximations", method="Replace tan and cos by their small angle forms and cancel θ².", profile={"answer": "proper fraction in simplest form"}, gen=q05, orig="4/9")

# ---------------- Q06 ----------------
Q06P = ((3, 2, 0.7), (5, 3, 0.7), (6, 5, 0.8))
def q06_root(a, b):
    x = 0.8
    for _ in range(400): x = math.sqrt((b - 2*math.log(x))/a)
    assert abs(a*x*x + 2*math.log(x) - b) < 1e-10; return x
def q06a():
    out = []
    for a, b, x1 in Q06P:
        c = 2*a; e = f"e^({a}x² − {b})"
        out.append(sh("new functions", f"f(x) = e^({a}x² − {b})    x > 0\n\ng(x) = {c} ln x    x > 0\n\n(a) Find\n\n(i) f′(x)\n\n(ii) g′(x)\n\n(2)\n\nGiven that f′(x) = g′(x) at x = α\n\n(b) show that α satisfies the equation\n\n{a}x² + 2 ln x − {b} = 0\n\n(2)",
          f"(a) f′(x) = {c}x{e}; g′(x) = {c}/x; (b) {a}x² + 2 ln x − {b} = 0",
          ms(("B1", f"f′(x) = {c}x{e} in any form"), ("B1", f"g′(x) = {c}/x oe"), ("M1", f"Sets {c}x{e} = {c}/x and eliminates e to reach {a}x² − {b} = −2 ln x (or e^({a}x² − {b}) = 1/x²)"), ("A1*", f"{a}x² + 2 ln x − {b} = 0 with sufficient working and no errors")),
          [f"f′(x) = {c}x{e}; g′(x) = {c}/x", f"{c}x{e} = {c}/x so x²{e} = 1", f"ln: 2 ln x + {a}x² − {b} = 0"],
          ["Forgetting the factor 2x from the chain rule", "Differentiating ln x as 1/(cx)", "Taking logs incorrectly: ln(x²e^(...)) = 2 ln x + (...)"], cw="Find"))
    return out
def q06b():
    out = []
    for a, b, x1 in Q06P:
        x2 = math.sqrt((b - 2*math.log(x1))/a); al = q06_root(a, b)
        assert round(x2, 4) != 0.7109 and abs(round(al, 4)*1e4 - al*1e4) < 0.45 and round(al, 4) != 0.6706
        out.append(sh("new equation", f"α is the positive root of the equation {a}x² + 2 ln x − {b} = 0\n\nThe iterative formula\n\nxₙ₊₁ = √[({b} − 2 ln xₙ)/{a}]\n\nis used with x₁ = {x1} to find an approximate value for α\n\nCalculate, giving each answer to 4 decimal places,\n\n(i) the value of x₂\n\n(ii) the value of α\n\n(3)",
          f"x₂ = {x2:.4f}; α = {al:.4f}",
          ms(("M1", f"Uses the formula with x₁ = {x1}: x₂ = √[({b} − 2 ln {x1})/{a}]"), ("A1", f"x₂ = {x2:.4f}"), ("B1", f"α = {al:.4f} (must be this value to 4 d.p.)")),
          [f"x₂ = √[({b} − 2 ln {x1})/{a}] = {x2:.4f}", "Keep iterating (using the previous unrounded answer) until the 4 d.p. value no longer changes", f"α = {al:.4f}"],
          ["Putting the calculator in degrees for ln (not an issue) but entering ln as log base 10", "Stopping after two or three iterations and quoting x₃ or x₄ as α", "Rounding to fewer than 4 d.p. in x₂"], cw="Calculate"))
    return out
U["Q06_U01"] = dict(type="differentiation and iteration set-up", method="Differentiate e^(ax²−b) and c ln x, equate, take logs.", profile={"answer": "show-that equation, integer coefficients"}, gen=q06a, orig="f′ = 8xe^(4x²−1); g′ = 8/x; 4x² + 2 ln x − 1 = 0")
U["Q06_U02"] = dict(type="numerical methods (iteration)", method="Apply an iteration formula once, then to convergence for 4 d.p.", profile={"answer": "two 4 d.p. decimals"}, gen=q06b, orig="x₂ = 0.7109; α = 0.6706")

# ---------------- Q07 ----------------
Q07P = (((-1, 4, 2), (5, 7, 11), 2), ((3, -2, 1), (7, 6, 9), 3), ((4, -1, 3), (13, 2, 9), 2))
def q07():
    out = []
    for A, B, k in Q07P:
        AB = vsub(B, A)
        Pin = vint(vadd(A, vmul(F(k, k + 1), AB))); Pex = vint(vadd(A, vmul(F(k, k - 1), AB)))
        for P_ in (Pin, Pex): assert d2(P_, A) == k*k*d2(P_, B)
        assert vint(AB) == AB and Pin != (4, 3, 7)
        ft = lambda f, X: vec(vint(vadd(X, vmul(f, AB))))
        out.append(sh("new points", f"Line l passes through the points A and B.\n\nRelative to a fixed origin O\n\n• the point A has position vector {vec(A)}\n\n• the point B has position vector {vec(B)}\n\n(a) Find AB→\n\n(1)\n\nGiven that a point P lies on l such that\n\n|AP→| = {k}|BP→|\n\n(b) find the possible position vectors of P.\n\n(4)",
          f"(a) AB→ = {vec(AB)}; (b) OP→ = {vec(Pin)} and {vec(Pex)}",
          ms(("B1", f"AB→ = {vec(AB)}"), ("M1", f"Complete strategy for at least one P, e.g. OP→ = OA→ + {fs(F(k, k - 1))}AB→ = {vec(A)} + {fs(F(k, k - 1))}({vec(AB)})"), ("A1", f"One of {vec(Pin)} or {vec(Pex)}"),
             ("dM1", f"Complete strategy for both, e.g. OP→ = OA→ + {fs(F(k, k + 1))}AB→ = {vec(A)} + {fs(F(k, k + 1))}({vec(AB)})"), ("A1", f"Both {vec(Pin)} and {vec(Pex)}, and no others")),
          [f"AB→ = {vec(B)} − ({vec(A)}) = {vec(AB)}", f"P between A and B: OP→ = OA→ + {fs(F(k, k + 1))}AB→ = {vec(Pin)}", f"P beyond B: OP→ = OA→ + {fs(F(k, k - 1))}AB→ = {vec(Pex)}"],
          ["Finding only the point between A and B", "Using the ratio the wrong way round (AP : PB = 1 : k)", "Subtracting position vectors the wrong way to get BA→ instead of AB→"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="vectors (division of a line)", method="AB, then two points P with AP = k BP: internal and external.", profile={"givens": "integer vectors, one negative component", "answer": "two integer position vectors"}, gen=q07, orig="(a) 3i + 9j + 3k; (b) 8i + 15j + 11k and 4i + 3j + 7k")

# ---------------- Q08 ----------------
def q08_x(m):
    t0 = math.degrees(math.atan(math.sqrt(m))); xs = [t0/2, 90 - t0/2]
    assert all(0 < v < 90 for v in xs) and all(abs(v*10 - math.floor(v*10) - 0.5) > 0.02 for v in xs); return xs
def rs(m):
    import sympy as sp
    return str(sp.sqrt(sp.Rational(m.numerator, m.denominator))).replace("sqrt(", "√").replace(")", "")
def q08():
    out = []
    # S1: sec sum, RHS tan2x cosec2x
    def chk(f, xs):
        for v in xs:
            t = math.radians(2*v); assert abs(f(t)) < 1e-9
    secsum = lambda t: 1/(1/math.cos(t) - 1) + 1/(1/math.cos(t) + 1)
    cscdif = lambda t: 1/(1/math.sin(t) - 1) - 1/(1/math.sin(t) + 1)
    for kind, m, rhs_c in (("sec", F(2), 1), ("diff", F(3, 2), 3), ("sec", F(2, 3), 3)):
        cq = '' if rhs_c == 1 else f'{rhs_c} '
        xs = q08_x(float(m)); r = [f"{v:.1f}" for v in xs]
        if kind == "sec":
            chk(lambda t: secsum(t) - rhs_c*math.tan(t)/math.sin(t), xs); assert m == F(2, rhs_c)
            ident = "1/(sec θ − 1) + 1/(sec θ + 1) ≡ 2 cot θ cosec θ"; eq = f"1/(sec 2x − 1) + 1/(sec 2x + 1) = {cq}tan 2x cosec 2x"
            sA = ("B1", "Combines the fractions: ((sec θ + 1) + (sec θ − 1))/((sec θ − 1)(sec θ + 1)) = 2 sec θ/(sec²θ − 1)"); sB = ("M1", "Uses sec²θ − 1 = tan²θ (a correct Pythagorean identity) and writes in terms of sin and cos, e.g. 2 sec θ/tan²θ = 2 cos²θ/(cos θ sin²θ)")
            sC = ("A1*", "Reaches 2 cos θ/sin²θ = 2 cot θ cosec θ with no notational errors and no mixed variables")
            b1 = ("B1", f"Uses (a): 2 cot 2x cosec 2x = {cq}tan 2x cosec 2x, so 2 cot 2x = {cq}tan 2x")
            sol = f"2 cot 2x = {cq}tan 2x, so tan²2x = {fs(m)}"
        else:
            chk(lambda t: cscdif(t) - 3, xs); assert m == F(3, 2)
            ident = "1/(cosec θ − 1) − 1/(cosec θ + 1) ≡ 2 tan²θ"; eq = "1/(cosec 2x − 1) − 1/(cosec 2x + 1) = 3"
            sA = ("B1", "Combines the fractions: ((cosec θ + 1) − (cosec θ − 1))/((cosec θ − 1)(cosec θ + 1)) = 2/(cosec²θ − 1)"); sB = ("M1", "Uses cosec²θ − 1 = cot²θ (a correct Pythagorean identity), e.g. 2/cot²θ")
            sC = ("A1*", "Reaches 2 tan²θ with no notational errors and no mixed variables")
            b1 = ("B1", "Uses (a): 2 tan²2x = 3"); sol = f"2 tan²2x = 3, so tan²2x = {fs(m)}"
        import sympy as sp
        assert abs(float(sp.sqrt(sp.Rational(m.numerator, m.denominator))) - math.sqrt(float(m))) < 1e-12
        t0 = math.degrees(math.atan(math.sqrt(float(m))))
        out.append(sh("new identity and equation", NOCALC + f"(a) Prove that\n\n{ident}    θ ≠ (90n)°, n ∈ ℤ\n\n(3)\n\n(b) Hence solve, for 0 < x < 90°, the equation\n\n{eq}\n\nGive each answer, in degrees, to one decimal place.\n\n(4)",
          f"(a) proof; (b) x = {r[0]}°, {r[1]}°",
          ms(sA, sB, sC, b1, ("M1", f"Takes square roots to obtain a value for tan 2x, tan 2x = ±{rs(m)}, or equivalent work leading to tan²2x = {fs(m)}"),
             ("M1", f"Correct order of operations: 2x = tan⁻¹({rs(m)}) = {t0:.1f}° or 2x = {180 - t0:.1f}°, then halves"), ("A1", f"x = {r[0]}° and {r[1]}° (both, and no others in range)")),
          ["Combine into a single fraction", "Use the Pythagorean identity to simplify the denominator", sol, f"tan 2x = ±{rs(m)} gives 2x = {t0:.1f}° and {180 - t0:.1f}°", f"x = {r[0]}°, {r[1]}°"],
          ["Solving for 2x but forgetting to halve", "Only taking the positive square root so only one solution", "Using a calculator-only approach in (a) or not showing the single fraction stage"], cw="Prove"))
    return out
U["Q08_U01"] = dict(type="trigonometric identities and equations", method="Combine reciprocal-trig fractions, use Pythagorean identity, then solve tan²2x = const.", profile={"answer": "two angles to 1 d.p."}, gen=q08, orig="proof; x = 17.6°, 72.4°")

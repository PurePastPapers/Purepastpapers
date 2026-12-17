"""ExamKI shadows for EDX_9MA0_2024_JUNE_01, part b (Q08_U01 to Q15_U02). 3 shadows per unit."""
from common import *
import sympy as sp, math
U = {}; SKIP = {}
x, a_, t_ = sp.symbols('x a t', positive=True)
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"
def lin(a, b, v='x'):
    s = f"{'' if a == 1 else a}{v}"
    return s + (f" + {b}" if b > 0 else f" − {-b}" if b < 0 else "")
def pf(v):
    v = F(v); return fs(v) if v.denominator == 1 else f"({fs(v)})"
def sup(e):
    e = F(e); return {1: "", 2: "²", 3: "³", 4: "⁴"}.get(e, None) if e.denominator == 1 and e in (1, 2, 3, 4) else f"^({fs(e)})"

# ---------- Q08 ----------
S8 = [(2, 5, 8, 3, 7, 1), (5, 4, 9, 2, 11, 4), (3, 3, 10, 4, 13, 2)]   # p,q,c,d,e,x0
def fg_defs(p, q, c, d, e):
    return f"f(x) = {p} − {q}x²    x ∈ ℝ\n\ng(x) = {c}/({d}x − {e})    x ∈ ℝ, x ≠ {fs(F(e, d))}\n\n"
def q08a():
    out = []
    for p, q, c, d, e, x0 in S8:
        g0 = F(c, d*x0 - e); assert g0.denominator == 1 and g0 < 0
        ans = p - q*g0**2; assert ans != 1
        out.append(sh("new functions", fg_defs(p, q, c, d, e) + f"(a) Find fg({x0})\n\n(2)", str(ans),
          ms(("M1", f"Attempt g({x0}) = {c}/({d} × {x0} − {e}) = {g0} and substitute into f, or find fg(x) then substitute x = {x0}"), ("A1", f"fg({x0}) = {p} − {q} × ({g0})² = {ans}")),
          [f"g({x0}) = {c}/({d} × {x0} − {e}) = {g0}", f"f({g0}) = {p} − {q} × ({g0})² = {ans}"],
          ["Finding gf instead of fg", "Squaring incorrectly when g is negative, e.g. −3 × (−2)² miscalculated", "Expanding fg(x) first and making algebraic errors"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="composite function", method="Evaluate g then substitute into f.", profile={"givens": "integers", "answer": "integer", "negatives": "g value negative"}, gen=q08a, orig="1")
def q08b():
    out = []
    for p, q, c, d, e, x0 in S8:
        t = F(5); y = F(c, d*t - e); assert F(c) + e*y != 0 and (F(c) + e*y)/(d*y) == t   # inverse check
        ans = f"g⁻¹(x) = ({c} + {e}x)/({d}x), x ≠ 0"
        out.append(sh("new function", f"The function g is defined by\n\ng(x) = {c}/({d}x − {e})    x ∈ ℝ, x ≠ {fs(F(e, d))}\n\n(b) Find g⁻¹\n\n(3)", ans,
          ms(("M1", f"y = {c}/({d}x − {e}) → {d}xy − {e}y = {c}, with the xy term on one side (or swap x and y first)"), ("A1", f"x = ({c} + {e}y)/({d}y) oe"), ("A1", f"g⁻¹(x) = ({c} + {e}x)/({d}x), x ≠ 0 (x ∈ ℝ), with correct notation and domain")),
          [f"y = {c}/({d}x − {e}) ⇒ y({d}x − {e}) = {c}", f"{d}xy = {c} + {e}y", f"g⁻¹(x) = ({c} + {e}x)/({d}x), x ≠ 0"],
          ["Differentiating or taking the reciprocal instead of inverting", "Sign error with the −" + f"{e}y term", "Omitting the domain x ≠ 0 or the g⁻¹(x) notation"], cw="Find"))
    return out
U["Q08_U02"] = dict(type="inverse function", method="Rearrange y = c/(dx − e) for x, state domain.", profile={"answer": "rational function with domain"}, gen=q08b, orig="g⁻¹(x) = (5 + 9x)/(2x), x ≠ 0")
def q08c():
    out = []
    for p, q, c, d, e, x0 in S8:
        D = d*p - e; assert D == -1
        gf = c/(d*(p - q*x**2) - e); assert sp.simplify(gf + c/(1 + d*q*x**2)) == 0
        out.append(sh("new functions", fg_defs(p, q, c, d, e) + f"(c) (i) Find gf(x), giving your answer as a simplified fraction.\n\n(ii) Deduce the range of gf(x).\n\n(3)", f"(i) gf(x) = −{c}/(1 + {d*q}x²); (ii) −{c} ≤ gf(x) < 0",
          ms(("M1", f"Substitute f into g: {c}/({d}({p} − {q}x²) − {e})"), ("A1", f"−{c}/(1 + {d*q}x²) or {c}/(−1 − {d*q}x²)"), ("B1", f"−{c} ≤ gf(x) < 0 (or −{c} ≤ y < 0)")),
          [f"gf(x) = {c}/({d}({p} − {q}x²) − {e}) = {c}/({d*p - e} − {d*q}x²)", f"= −{c}/(1 + {d*q}x²)", f"1 + {d*q}x² ≥ 1 so gf(x) lies from −{c} (at x = 0) up to, but not including, 0"],
          ["Treating gf(x) as g(x) × f(x)", "Giving only one end of the range, e.g. gf(x) ≥ −" + str(c), "Writing the range in terms of x"], cw="Find"))
    return out
U["Q08_U03"] = dict(type="composite function and range", method="Substitute f into g; deduce range.", profile={"answer": "negative fraction, interval range"}, gen=q08c, orig="gf(x) = −5/(1 + 6x²); −5 ≤ gf(x) < 0")
S8D = [(6, 2, 3, 4), (3, 4, 3, 6), (5, 3, 4, 8)]   # p,q,a,b
def q08d():
    out = []
    for p, q, a, b in S8D:
        A = q + a; bound = p + F(b*b, 4*A); assert bound.denominator > 1
        k = sp.symbols('k'); sol = sp.solve(sp.Eq(b*b - 4*A*(k - p), 0), k)[0]; assert sol == sp.Rational(bound.numerator, bound.denominator)
        out.append(sh("new functions", f"The functions f and h are defined by\n\nf(x) = {p} − {q}x²    x ∈ ℝ\n\nh(x) = {a}x² − {b}x + k    x ∈ ℝ\n\nwhere k is a constant.\n\n(d) Find the range of values of k for which the equation\n\nf(x) = h(x)\n\nhas no real solutions.\n\n(3)", f"k > {fs(bound)}",
          ms(("M1", f"Set f(x) = h(x) and collect terms: {A}x² − {b}x + (k − {p}) = 0"), ("dM1", f"Use b² − 4ac < 0: {b*b} − {4*A}(k − {p}) < 0 and solve for k"), ("A1", f"k > {fs(bound)} oe (k in terms of k, inequality direction reversed when dividing by −{4*A})")),
          [f"{p} − {q}x² = {a}x² − {b}x + k ⇒ {A}x² − {b}x + (k − {p}) = 0", f"No real roots: {b*b} − 4 × {A} × (k − {p}) < 0", f"{4*A}k > {b*b + 4*A*p} so k > {fs(bound)}"],
          ["Using b² − 4ac ≥ 0 or = 0 instead of < 0", "Not reversing the inequality when dividing by a negative", "Slips such as 4 × 5 × (k − 6) = 20k − 6", "Finding the discriminant of a quadratic set equal to k"], cw="Find"))
    return out
U["Q08_U04"] = dict(type="discriminant with parameter", method="Equate, collect, b²−4ac<0, solve inequality.", profile={"answer": "k > non-integer fraction"}, gen=q08d, orig="k > 29/5")

# ---------- Q09 ----------
S9 = [(3, 4, 2, 3, 1, 2, 1, F(3, 2)), (5, 2, 3, 5, 1, 2, 5, F(7, 2)), (7, 2, 6, 10, 2, 2, 8, F(9, 2))]  # b, alpha, beta, C, D, gamma, delta, k0
def q09():
    out = []
    for b, al, be, C, D, ga, de, k0 in S9:
        k = sp.symbols('k'); sol = sp.solve(sp.Eq(2*(2*C - 2*D*k), (al*k - be) + (ga*k - de)), k); assert sol == [sp.Rational(k0.numerator, k0.denominator)]
        e1, e2, e3 = al*k0 - be, 2*C - 2*D*k0, ga*k0 - de
        assert e2 - e1 == -1 and e3 - e2 == -1 and e1 > 0 and e1.denominator == 1
        a1 = b**int(e1); r = F(1, b); S = a1/(1 - r); assert S.denominator > 1 and a1 == b**int(e1)
        lhs = 4*C + be + de; co = al + ga + 4*D; assert F(lhs, co) == k0
        Dk = "k" if D == 1 else f"{D}k"
        t1 = f"{b}^({lin(al, -be, 'k')})"; t2 = f"{b*b}^({C} − {Dk})"; t3 = f"{b}^({lin(ga, -de, 'k')})"
        out.append(sh("new geometric sequence", f"The first 3 terms of a geometric sequence are\n\n{t1}    {t2}    {t3}\n\nwhere k is a constant.\n\n(a) Using algebra and making your reasoning clear, prove that k = {fs(k0)}\n\n(3)\n\n(b) Hence find the sum to infinity of the geometric sequence.\n\n(3)", f"k = {fs(k0)}; sum to infinity = {fs(S)}",
          ms(("M1", f"Write with base {b} ({b*b} = {b}²) and equate common ratios or use consecutive exponents: 2(2({C} − {Dk})) = ({lin(al, -be, 'k')}) + ({lin(ga, -de, 'k')})"), ("dM1", f"Correct processing to a linear equation {lhs} = {co}k and solve"), ("A1*", f"k = {fs(k0)} with no errors"),
            ("M1", f"Find first term and common ratio with k = {fs(k0)}: a = {b}^{int(e1)} = {a1}, r = 1/{b}"), ("M1", f"Use S = a/(1 − r) with r < 1: {a1}/(1 − 1/{b})"), ("A1", f"{fs(S)} cao")),
          [f"Exponents: ({lin(al, -be, 'k')}), 2({C} − {Dk}), ({lin(ga, -de, 'k')}) form an arithmetic sequence", f"{4*C} + {be + de} − ... gives {lhs} = {co}k so k = {fs(k0)}", f"a = {a1}, r = 1/{b}, S = {fs(S)}"],
          ["Not converting the middle term to the same base", "Verifying with k instead of proving it (only SC marks)", "Using r = u₃/u₁ or the wrong ratio", "Slips in the indices when expanding brackets"], cw="Prove"))
    return out
U["Q09_U01"] = dict(type="geometric sequence with exponents", method="Common base, equate ratios, solve k, S∞.", profile={"k": "fraction", "answer": "non-integer fraction"}, gen=q09, orig="k = 5/2; sum to infinity = 729/2")

# ---------- Q10 ----------
S10 = [(4, 16), (6, 36), (8, 64)]   # c, m  with c = sqrt(m)
def q10a():
    out = []
    for c, m in S10:
        assert c*c == m
        out.append(sh("new curve", NOCALC + f"The curve with equation\n\ny = {c}x − x^(3/2)    x ≥ 0\n\ncrosses the x-axis at the point A.\n\n(a) Verify that the x coordinate of A is {m}\n\n(1)", f"{c} × {m} − {m}^(3/2) = {c*m} − {c*m} = 0",
          ms(("B1", f"Substitute x = {m}: {c} × {m} − {m}^(3/2) = {c*m} − {m*c} = 0, or solve {c}x = x^(3/2) to get x = {m}")),
          [f"{m}^(3/2) = {m} × √{m} = {m*c}", f"y = {c*m} − {c*m} = 0"], ["Evaluating the power 3/2 as 1.5 × 16 or similar", "Relying on a calculator with no working shown"], cw="Verify"))
    return out
U["Q10_U01"] = dict(type="verify intercept", method="Substitute x into curve to show y = 0.", profile={"givens": "integers", "fractional power": True}, gen=q10a, orig="8 × 4 − 4^(5/2) = 0")
def q10b():
    out = []
    for c, m in S10:
        s = F(-c, 2); tang = f"{c//2}x + y = {c*m//2}"
        yP = F(c*m, 3); xP = F(m, 3); tri = F(1, 2)*m*yP
        integ = F(c*m*m, 2) - F(2, 5)*F(m)**2*c    # m^(5/2) = m^2 * c
        area = tri - integ
        asym = sp.integrate(c*x - x**sp.Rational(3, 2), (x, 0, m)); assert sp.Rational(integ.numerator, integ.denominator) == asym
        assert sp.Rational(area.numerator, area.denominator) == sp.Rational(m**2*c, 15) and area.denominator > 1
        assert c - F(3, 2)*c == s
        out.append(sh("new curve", NOCALC + f"The diagram shows part of the curve with equation\n\ny = {c}x − x^(3/2)    x ≥ 0\n\nThe curve starts at the origin O, rises to a maximum point and then falls, crossing the positive x-axis at the point A (where x = {m}). The line l₁ is the tangent to the curve at A. The line l₂ has equation y = {c}x and passes through O. The lines l₁ and l₂ meet at the point P, which lies above the curve. The region R is bounded by the curve from O to A, the line segment AP on l₁ and the line segment OP on l₂.\n\n(b) Use calculus to show that an equation of the line l₁ is\n\n{tang}\n\n(3)\n\n(c) Use algebraic integration to find the exact area of R.\n\n(5)", f"(b) shown; (c) {fs(area)}",
          ms(("B1", f"Correct differentiation: dy/dx = {c} − (3/2)x^(1/2)"), ("M1", f"Substitute x = {m}: dy/dx = {c} − (3/2) × {c} = {fs(s)} and use y − 0 = {fs(s)}(x − {m})"), ("A1*", f"{tang} from correct working"),
            ("M1", f"Find the intersection of l₁ and l₂: {c}x = {c*m//2} − {c//2}x gives x = {fs(xP)}, y = {fs(yP)}"), ("dM1", f"Area of triangle OAP = (1/2) × {m} × {fs(yP)} = {fs(tri)}"), ("B1", f"∫({c}x − x^(3/2)) dx = {fs(F(c, 2))}x² − (2/5)x^(5/2)"),
            ("ddM1", f"Area R = {fs(tri)} − [{fs(F(c, 2))}x² − (2/5)x^(5/2)] from 0 to {m} = {fs(tri)} − {fs(integ)}"), ("A1", f"{fs(area)} exact")),
          [f"dy/dx = {c} − (3/2)x^(1/2); at x = {m}: {c} − (3/2) × {c} = {fs(s)}", f"Tangent: y = {fs(s)}(x − {m}), i.e. {tang}", f"P = ({fs(xP)}, {fs(yP)}); triangle OAP = {fs(tri)}", f"Area under curve = {fs(integ)}; R = {fs(area)}"],
          ["Subtracting the wrong way round, or integrating l₂ − l₁ only", "Using a decimal approximation for the area", "Forgetting the triangle and integrating the curve alone", "Substituting into the curve instead of dy/dx to find the gradient"], cw="Show that"))
    return out
U["Q10_U02"] = dict(type="tangent and exact area", method="Differentiate, tangent at A, intersection, triangle minus integral.", profile={"answer": "exact fraction"}, gen=q10b, orig="(b) shown; (c) 384/35")

# ---------- Q11 ----------
S11 = [(3, "stained-glass panel"), (7, "logo"), (9, "badge")]
def q11():
    out = []
    for r, ctx in S11:
        segpi, seg3 = F(r*r, 6), F(r*r, 4)
        Rpi, R3 = F(r*r, 3) - segpi, seg3
        assert Rpi == F(r*r, 6) and R3 == F(r*r, 4) and Rpi.denominator > 1 and R3.denominator > 1
        sym = lambda: sp.Rational(1, 2)*r**2*(2*sp.pi/3) - (sp.Rational(1, 2)*r**2*(sp.pi/3) - sp.Rational(1, 2)*r**2*sp.sin(sp.pi/3))
        assert sp.simplify(sym() - (sp.Rational(Rpi.numerator, Rpi.denominator)*sp.pi + sp.Rational(R3.numerator, R3.denominator)*sp.sqrt(3))) == 0
        ans = f"({fs(R3)})√3 + ({fs(Rpi)})π cm²" if True else ""
        out.append(sh("new radius and context", f"The design of {art(ctx).lower()} is shown. The shape ABCOA is a semicircle with centre O and diameter {2*r} cm, so that A, O and C lie on a straight line with O the midpoint of AC and B on the curved edge. OB is the arc of a circle with centre A and radius {r} cm. The region R is bounded by the arc OB, the arc BC and the line OC.\n\nFind the exact area of R.\n\nGive your answer in the form (a√3 + bπ) cm², where a and b are rational numbers.\n\n(4)", ans,
          ms(("B1", f"Triangle ABO is equilateral (AB = AO = OB = {r}), so angle BAO = angle BOA = π/3 (60°) and angle BOC = 2π/3"), ("M1", f"Area of segment bounded by arc OB and chord OB = (1/2) × {r}² × π/3 − (1/2) × {r}² × sin(π/3) = {pf(segpi)}π − {pf(seg3)}√3"), ("dM1", f"Area R = sector OBC − segment = (1/2) × {r}² × 2π/3 − ({pf(segpi)}π − {pf(seg3)}√3)"), ("A1", ans)),
          [f"Angle BOC = 2π/3 since ABO is equilateral", f"Sector OBC = {pf(F(r*r, 3))}π", f"Segment = {pf(segpi)}π − {pf(seg3)}√3", f"R = {ans}"],
          ["Not spotting that triangle ABO is equilateral", "Sign error when subtracting the segment (leaving −√3 instead of +√3)", "Stopping at the area of a sector or triangle", "Using decimals instead of an exact answer"], cw="Find"))
    return out
def art(w): return ("an " if w[0] in "aeiou" else "a ") + w if False else (("An " if w[0] in "aeiou" else "A ") + w)
U["Q11_U01"] = dict(type="exact area with arcs", method="Equilateral triangle gives 60°; sector minus segment.", profile={"answer": "(a√3 + bπ), rational a,b"}, gen=q11, orig="(25/4)√3 + (25/6)π cm²")

# ---------- Q12 ----------
S12 = [(150, 360, 1200, "hares", "owls", "March", 2.5, (120, 50, 50)), (160, 300, 900, "deer", "wolves", "July", 6.5, (90, 40, 80)), (90, 400, 1100, "voles", "stoats", "April", 3.5, (110, 60, 40))]
def q12():
    out = []
    for p, q, M, n1, n2, mon, t0, (F0, fb, phi) in S12:
        K = math.isqrt(p*p + q*q); assert K*K == p*p + q*q
        al = math.degrees(math.atan(q/p)); alr = round(al, 2); assert 0 < al < 90
        A = M - K; Rmin = A - K; assert Rmin > 0 and A > K
        R0 = A + K*math.cos(math.radians(30*t0 + alr)); rel = (R0 - Rmin)/Rmin; rel_ok = rel < 0.01; assert rel < 0.01 or rel > 0.1
        T = F(270 - phi, 30); Tf = float(T); assert 0 < Tf < 12 and F0 > fb
        RT = A + p*math.cos(math.radians(30*Tf)) - q*math.sin(math.radians(30*Tf)); RT2 = A + K*math.cos(math.radians(30*Tf + alr)); Rd = round(RT)
        assert abs(RT - Rd) > 0.05 and round(RT2) == Rd and abs(RT - RT2) < 0.5
        tmin = (180 - alr)/30
        verdict = "the model is reliable" if rel_ok else "the model is not reliable"
        why = (f"R({t0}) = {R0:.1f} is very close to the minimum {Rmin}" if rel_ok else f"R({t0}) = {R0:.0f} is well above the model minimum {Rmin} (the model minimum occurs at t = {tmin:.2f}, not t = {t0})")
        ans = f"K = {K}, α = {alr:.2f}; R = {A} + {K}cos(30t + {alr:.2f})°; minimum = {Rmin}; {verdict}; R = {Rd}"
        stem = (f"(a) Express {p} cos θ − {q} sin θ in the form K cos(θ + α) where K > 0 and 0 < α < 90°\n\nState the value of K and give the value of α, in degrees, to 2 decimal places.\n\n(3)\n\n"
          f"A scientist studies the number of {n1} and the number of {n2} in a nature reserve for one year.\n\nThe number of {n1}, R, is modelled by the equation\n\nR = A + {p} cos(30t)° − {q} sin(30t)°\n\nwhere t months is the time after the start of the year (0 ≤ t ≤ 12) and A is a constant.\n\n"
          f"Given that, during the year, the maximum number of {n1} in the reserve is {M}\n\n(b) (i) find a complete equation for this model.\n\n(ii) Hence write down the minimum number of {n1} in the reserve during the year according to the model.\n\n(2)\n\n"
          f"The actual number of {n1} in the reserve is at its minimum value in the middle of {mon}.\n\n(c) Use this information to comment on the model for the number of {n1}.\n\n(2)\n\n"
          f"The number of {n2}, F, in the reserve during the same year is modelled by the equation\n\nF = {F0} + {fb} sin(30t + {phi})°\n\nThe number of {n2} is at its minimum value after T months.\n\n(d) Find, according to the models, the number of {n1} in the reserve at time T months.\n\n(4)")
        out.append(sh("new numbers and context", stem, ans,
          ms(("B1", f"K = {K}"), ("M1", f"tan α = {q}/{p} = {q/p:.4f}... (or sin α = {q}/{K}, cos α = {p}/{K})"), ("A1", f"α = awrt {alr:.2f}"),
            ("B1ft", f"R = {A} + {K}cos(30t + {alr:.2f})° (or R = {A} + {p}cos(30t)° − {q}sin(30t)°), from A + {K} = {M}"), ("B1ft", f"Rmin = {Rmin}"),
            ("M1", f"Substitute t = {t0} (condone any t from {t0 - 0.5} to {t0 + 1}) into the model: R = {A} + {K}cos(30 × {t0} + {alr:.2f})°. Alternatively: solve {A} + {K}cos(30t + {alr:.2f})° = {Rmin}, i.e. 30t + {alr:.2f} = 180, to find t (or use sin(30t + {alr:.2f})° = 0)"), ("A1", f"R = awrt {R0:.1f} compared with the minimum {Rmin}: {verdict}. Alternatively: t = {tmin:.2f} compared with t = {t0}: {verdict}"),
            ("M1", f"sin(30t + {phi}) = −1 so 30t + {phi} = 270 and solve for t"), ("A1", f"30t = {270 - phi}, T = {fs(T)} (= {Tf:.3f}...)"), ("dM1", f"Substitute T into the model for R: {A} + {K}cos(30T + {alr:.2f})°"), ("A1", f"R = {Rd} (accept values from rounding T or α if within 1 of {Rd})")),
          [f"K = √({p}² + {q}²) = {K}, tan α = {q}/{p}, α = {alr:.2f}°", f"Max = A + K = {M} so A = {A}; min = A − K = {Rmin}", f"t = {t0}: {why}", f"Minimum of {n2}: 30T + {phi} = 270, T = {fs(T)}; R(T) = {Rd}"],
          [f"Using arctan({p}/{q}) instead of arctan({q}/{p})", "Working in radians", f"Setting R = {M}, cos(30t) = −1 and sin(30t) = 0 together to find A", "Adding A and K to get the minimum", f"Using sin(30t + {phi}) = 1 or 0 instead of −1 for the minimum", "Rounding the final answer to 3 s.f. instead of the nearest whole number"], cw="Express"))
    return out
U["Q12_U01"] = dict(type="harmonic form modelling", method="R-formula, A from max, min, model comment, substitute time of fox minimum.", profile={"K": "integer", "alpha": "2 d.p.", "answer": "integer"}, gen=q12, orig="K = 500, α = 73.74; R = 1000 + 500cos(30t + 73.74)°; minimum = 500; the model is reliable; R = 1032")

# ---------- Q13 ----------
S13 = [(3, "a"), (5, "b"), (7, "p")]
def q13():
    out = []
    for m, L in S13:
        sy = sp.Symbol(L, positive=True)
        assert sp.simplify(sp.integrate(m*sp.sqrt(x)*sp.sqrt(sy - x), (x, 0, sy)) - sp.Rational(m, 8)*sp.pi*sy**2) == 0
        k = F(m, 8); h = F(m, 2)
        I = f"{m}x^(1/2)√({L} − x)"
        out.append(sh("new multiplier and letter", f"(a) Given that {L} is a positive constant, use the substitution x = {L} sin²θ to show that\n\n∫ from 0 to {L} of {I} dx = ({fs(h)}){L}² ∫ from 0 to π/2 of sin²2θ dθ\n\n(4)\n\n(b) Hence use algebraic integration to show that\n\n∫ from 0 to {L} of {I} dx = kπ{L}²\n\nwhere k is a constant to be found.\n\n(4)", f"k = {fs(k)}",
          ms(("B1", f"dx/dθ = 2{L} sinθ cosθ"), ("M1", f"Substitute: {m} × √({L}) sinθ × √({L} − {L} sin²θ) × 2{L} sinθ cosθ, fully replacing x and dx"), ("dM1", f"= {2*m}{L}² sin²θ cos²θ and use sin2θ = 2 sinθ cosθ"), ("A1*", f"Limits x = 0 → θ = 0, x = {L} → θ = π/2, giving ({fs(h)}){L}² ∫ sin²2θ dθ"),
            ("M1", "Use sin²2θ = (1 − cos4θ)/2"), ("dM1", f"Integrate: θ/2 − (sin4θ)/8"), ("A1", f"[θ/2 − sin4θ/8] from 0 to π/2 = π/4"), ("A1", f"({fs(h)}) × π/4 × {L}² = ({fs(k)})π{L}², k = {fs(k)}")),
          [f"x = {L} sin²θ, dx = 2{L} sinθ cosθ dθ", f"√x = √{L} sinθ, √({L} − x) = √{L} cosθ", f"Integrand = {2*m}{L}² sin²θ cos²θ = ({fs(h)}){L}² sin²2θ", f"∫ sin²2θ dθ = π/4, so k = {fs(k)}"],
          ["Writing √(a − a sin²θ) incorrectly or differentiating x = a sin²θ as 2a cosθ", "Using sin²2θ = (1 − cos2θ)/2", "Integrating cos4θ to sin4θ instead of (1/4)sin4θ", "Forgetting to change the limits"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="integration by trig substitution", method="x = a sin²θ, double angle, integrate.", profile={"k": "fraction with π"}, gen=q13, orig="k = 1/8")

# ---------- Q14 ----------
S14 = [(F(1, 3), 27, 10, F(2, 5), 30, "beach ball", "inflated"), (F(2), 6, 4, F(1, 4), 10, "water balloon", "filled"), (F(3), 3, 2, F(1, 5), 5, "soap bubble", "blown")]
PH = {F(1, 3): "the cube root of the radius", F(2): "the square of the radius", F(3): "the cube of the radius"}
def rn(n): return f"r^({fs(n)})" if n.denominator > 1 else f"r{sup(n)}"
def q14a():
    out = []
    for n, r0, t0, rate, t1, ob, vb in S14:
        ans = f"dr/dt = k/{rn(n)}"
        out.append(sh("new proportionality", f"A {ob} is being {vb}.\n\nIn a simple model,\n\n• the {ob} is modelled as a sphere\n\n• the rate of increase of the radius of the {ob} is inversely proportional to {PH[n]}\n\nAt time t seconds, the radius of the {ob} is r cm.\n\n(a) Write down a differential equation to model this situation.\n\n(1)", ans,
          ms(("B1", f"{ans} (any letter except t or r for k)")), [f"Inversely proportional to {PH[n]}: dr/dt = k/{rn(n)}"], [f"Writing dr/dt = 1/{rn(n)} with no constant of proportionality", "Using the reciprocal as a power of the wrong quantity (e.g. rate × radius)"], cw="Write down"))
    return out
U["Q14_U01"] = dict(type="form differential equation", method="Rate inversely proportional to a power: dr/dt = k/r^n.", profile={"answer": "k over power of r"}, gen=q14a, orig="dr/dt = k/√r")
def q14b():
    out = []
    for n, r0, t0, rate, t1, ob, vb in S14:
        k = rate*F(r0)**n if n.denominator == 1 else rate*F(round(r0**(1/3)))
        assert k == rate*(F(r0)**n if n.denominator == 1 else F(round(r0**(1/3)))) and k.denominator in (1, 5, 10)
        e = n + 1; Mc = e*k; r0e = F(r0)**e if e.denominator == 1 else F(round(r0**(1/3)))**4
        N = r0e - Mc*t0; assert N > 0
        val = float(Mc*t1 + N)**float(1/e); mm = round(val, 1); assert abs(val*10 - round(val*10)) > 0.05 and abs(val - mm) > 0
        tgt = f"{rn(e)} = {dec(Mc)}t + {dec(N)}"
        out.append(sh("new model", f"A {ob} is being {vb}.\n\nIn a simple model, the {ob} is modelled as a sphere and the rate of increase of the radius is inversely proportional to {PH[n]}, so that\n\ndr/dt = k/{rn(n)}\n\nwhere k is a constant. At time t seconds, the radius of the {ob} is r cm.\n\nAt the instant when t = {t0}\n\n• the radius is {r0} cm\n\n• the radius is increasing at a rate of {dec(rate)} cm s⁻¹\n\n(b) Solve the differential equation to show that\n\n{tgt}\n\n(5)\n\n(c) Hence find the radius of the {ob} when t = {t1}\n\nGive your answer to the nearest millimetre.\n\n(2)", f"{tgt} shown; r = {mm} cm",
          ms(("B1", f"Use dr/dt = {dec(rate)} and r = {r0}: k = {dec(k)}"), ("M1", f"Separate the variables: {rn(n)} dr = {dec(k)} dt and integrate"), ("A1", f"{fs(F(1)/e)}{rn(e)} = {dec(k)}t + c" if e.denominator > 1 else f"(1/{fs(e)}){rn(e)} = {dec(k)}t + c"), ("dM1", f"Substitute t = {t0}, r = {r0} to find c"), ("A1*", f"{tgt}"),
            ("M1", f"Substitute t = {t1}: r = ({dec(Mc)} × {t1} + {dec(N)})^({fs(1/e)}) = ({dec(Mc*t1 + N)})^({fs(1/e)})"), ("A1", f"r = {mm} cm (units required)")),
          [f"{dec(rate)} = k/{r0}^({fs(n)}) gives k = {dec(k)}", f"∫ {rn(n)} dr = ∫ {dec(k)} dt", f"{tgt}", f"t = {t1}: r = {mm} cm"],
          ["Using dr/dt = 1/r^n without k", "Substituting the rate for k instead of for dr/dt", "Integrating the power incorrectly", "Evaluating the final power of a number incorrectly, or omitting the unit cm"], cw="Solve"))
    return out
U["Q14_U02"] = dict(type="solve differential equation", method="Find k, separate, integrate, find c, evaluate.", profile={"answer": "1 d.p. cm"}, gen=q14b, orig="r^(3/2) = 5.4t + 10 shown; r = 24.1 cm")
SKIP["Q14_U03"] = "1-mark recall-style comment on a model limitation; changing numbers leaves nothing to practise"

# ---------- Q15 ----------
S15 = [(3, 2, "k"), (4, 3, "p"), (5, 4, "m")]
def q15a():
    out = []
    for h, d, v in S15:
        c = h*h + d
        assert sp.expand((sp.Symbol(v) - h)**2 + d - (sp.Symbol(v)**2 - 2*h*sp.Symbol(v) + c)) == 0
        out.append(sh("new quadratic", f"(i) Show that {v}² − {2*h}{v} + {c} is positive for all real values of {v}.\n\n(2)", f"({v} − {h})² + {d} ≥ {d} > 0",
          ms(("M1", f"Complete the square: {v}² − {2*h}{v} + {c} = ({v} − {h})² + ..."), ("A1*", f"({v} − {h})² + {d} and ({v} − {h})² ≥ 0 so the expression ≥ {d} > 0, hence always positive")),
          [f"{v}² − {2*h}{v} + {c} = ({v} − {h})² + {d}", f"({v} − {h})² ≥ 0, so the minimum value is {d}, which is positive"],
          ["Saying (k − h)² > 0 instead of ≥ 0", "Stating b² − 4ac < 0 without mentioning the positive coefficient of the squared term", "Trying a few numerical values"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="proof positive quadratic", method="Complete the square, conclude.", profile={"integers": True}, gen=q15a, orig="(k − 2)² + 1 ≥ 1 > 0")
def divs(N): return [u for u in range(1, N + 1) if N % u == 0]
def find15():
    cands = []
    for a in range(2, 6):
        for b in range(2, 6):
            for c in range(2, 5):
                for d in range(2, 7):
                    if a < c: continue
                    for N in (24, 30, 36, 40, 42, 45, 54, 56, 60):
                        De = a*d + b*c
                        if De < 11 or (a, b) == (c, d) or abs(a-c)+abs(b-d) < 2 or math.gcd(a, b) != 1 or math.gcd(c, d) != 1 or (a, b, c, d, N) == (3, 2, 2, 5, 28): continue
                        pr = [(u, N//u) for u in divs(N)]
                        sol = [(F(d*u + b*v, De), F(c*u - a*v, De)) for u, v in pr]
                        if any(X.denominator == 1 and Y.denominator == 1 and X > 0 and Y > 0 for X, Y in sol): continue
                        if not 5 <= len(pr) <= 8: continue
                        start = [i for i, (u, v) in enumerate(pr) if u > v and u >= a + b and not (sol[i][0].denominator == 1 and sol[i][1].denominator == 1)]
                        if not start or sum(1 for u, v in pr if u > v) < 3: continue
                        cands.append((a, b, c, d, N, De))
    pick = []; seenD = set(); seenN = set()
    for cnd in cands[::max(1, len(cands)//9)]:
        if cnd[5] not in seenD and cnd[4] not in seenN:
            pick.append(cnd); seenD.add(cnd[5]); seenN.add(cnd[4])
        if len(pick) == 3: break
    assert len(pick) == 3
    return pick
def q15b():
    out = []
    for a, b, c, d, N, De in find15():
        pr = [(u, N//u) for u in divs(N)]
        sol = [(F(d*u + b*v, De), F(c*u - a*v, De)) for u, v in pr]
        si = [i for i, (u, v) in enumerate(pr) if u > v and u >= a + b and not (sol[i][0].denominator == 1 and sol[i][1].denominator == 1)][len(pr)//2 % 1 or 0]
        u0, v0 = pr[si]; X0, Y0 = sol[si]
        for X, Y in sol: assert not (X.denominator == 1 and Y.denominator == 1 and X > 0 and Y > 0)
        def row(i):
            (u, v), (X, Y) = pr[i], sol[i]
            why = "not integers" if X.denominator > 1 or Y.denominator > 1 else "not positive"
            return f"{a}x + {b}y = {u}, {c}x − {d}y = {v}: x = {fs(X)}, y = {fs(Y)}, {why}"
        assert a >= c
        rest = [i for i in range(len(pr)) if i != si and pr[i][0] > pr[i][1]]
        allrest = [i for i in range(len(pr)) if i != si]
        ex = [row(i) for i in rest]
        f1 = f"({a}x + {b}y)({c}x − {d}y) = {N}"
        out.append(sh("new factor pairs", f"(ii) A student was asked to prove by contradiction that\n\n\"There are no positive integers x and y such that ({a}x + {b}y)({c}x − {d}y) = {N}\"\n\nThe start of the student's proof is shown below.\n\nAssume that positive integers x and y exist such that\n\n{f1}\n\nIf {a}x + {b}y = {u0} and {c}x − {d}y = {v0}\n\nthen x = {fs(X0)} and y = {fs(Y0)}, which are not integers.\n\nShow the calculations and statements needed to complete the proof.\n\n(4)", f"No positive integers x and y satisfy {f1}",
          ms(("M1", f"Attempt to solve one of the other pairs of simultaneous equations, e.g. {ex[0]}"), ("dM1", f"Solve at least two of the other pairs and correctly reject both, e.g. {ex[0]}; {ex[1]}"), ("ddM1", f"Attempt all other factor pairs with the first factor larger than the second ({len(rest)} other pairs; valid because {a}x + {b}y > {c}x − {d}y when x, y > 0 and {a} ≥ {c}), or all {len(allrest)} other pairs with positive right-hand sides (both factors are positive as {a}x + {b}y > 0); both approaches are accepted"), ("A1", f"All necessary cases considered with correct values and reasons ({'; '.join(ex)}), then a conclusion: contradiction, so no such positive integers exist")),
          [f"{a}x + {b}y > 0 so both factors are positive: the factor pairs of {N} with the first factor larger than the second (as {a}x + {b}y > {c}x − {d}y) are {', '.join(f'{pr[i][0]} × {pr[i][1]}' for i in sorted(set(rest) | {si}))}"] + ex + ["Each case is not integers or not positive, contradicting the assumption"],
          ["Considering only one or two factor pairs", "Including only the pair in the student's start", "Not giving a reason (not integers / not positive) for each case", "Not stating the conclusion (contradiction, hence proved)"], cw="Show"))
    return out
U["Q15_U02"] = dict(type="proof by contradiction", method="Factor pairs, solve simultaneous equations, reject each case.", profile={"fractions": True}, gen=q15b, orig="No positive integers x and y satisfy (3x + 2y)(2x − 5y) = 28")

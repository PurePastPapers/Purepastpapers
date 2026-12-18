"""ExamKI shadows for EDX_1MA1_2023_NOVEMBER_1H, units Q12_U01 to Q22_U01 (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}

def lin(p, q):
    """'px + q' with proper signs."""
    s = f"{p}x" if p != 1 else "x"
    return s + (f" + {q}" if q > 0 else f" − {-q}")
def poly(a, b, c):
    s = f"{a}x²"
    s += (f" + {b}x" if b > 0 else f" − {-b}x") if b != 0 else ""
    s += (f" + {c}" if c > 0 else f" − {-c}") if c != 0 else ""
    return s
def sd(k, n):
    """k√n as text."""
    if n == 1: return str(k)
    return ("" if k == 1 else str(k)) + f"√{n}"
def sq(k, n): return f"({sd(k, n)})²" if n != 1 and k != 1 else f"{sd(k, n)}²" if n == 1 else f"(√{n})²"
def sur(p, q, n):
    """p + q√n as text."""
    t = str(p) if p else ""
    if q:
        part = sd(abs(q), n)
        t += (f" − {part}" if q < 0 else (f" + {part}" if p else part)) if p else (("−" if q < 0 else "") + part)
    return t or "0"
def sgn(v, first=False):
    return (f"{v}" if v >= 0 else f"−{-v}") if first else (f" + {v}" if v >= 0 else f" − {-v}")
def lineeq(m, c):
    m = F(m); c = F(c)
    mp = fs(abs(m)) if abs(m).denominator == 1 else f"({fs(abs(m))})"
    mt = ("−" if m < 0 else "") + mp + "x"
    return "y = " + mt + (f" + {fs(c)}" if c > 0 else (f" − {fs(-c)}" if c < 0 else ""))

# ---------------------------------------------------------------- Q12 perpendicular line
Q12P = ((3, 5, -6, 5, -6, "L"), (4, 3, 8, 9, -7, "M"), (3, 4, 5, 8, -2, "N"))   # p y = q x + r, point
def q12():
    out = []
    for p, q, r, x0, y0, nm in Q12P:
        m = F(q, p); mp = -1/m; c = y0 - mp*x0
        assert mp < 0 and mp.denominator != 1 and c.denominator == 1 and c != -1 and x0 > 0 and y0 < 0 and F(-2, 3) != mp
        cp = y0 + F(x0, q)   # SC: gradient -1/q
        ans = lineeq(mp, c)
        alt = f"{p}x + {q}y {'−' if c > 0 else '+'} {abs(q*c)} = 0" if c != 0 else f"{p}x + {q}y = 0"
        out.append(sh("new line and point", f"The straight line {nm} has equation {p}y = {q}x {'−' if r < 0 else '+'} {abs(r)}\n\nFind an equation of the straight line perpendicular to {nm} that passes through ({x0}, {y0})\n\n(Total for Question 12 is 3 marks)", ans,
          ms(("M1", f"for a method to find gradient of perpendicular line, eg y = {fs(m)}x {'−' if r < 0 else '+'} {fs(abs(F(r, p)))} and {fs(m)} × m = −1, or gradient of perpendicular shown as {fs(mp)}"),
              ("M1", f"for a method to find the value of c, eg {y0} = {fs(mp)} × {x0} + c, or y − {y0} = {fs(mp)}(x − {x0}) oe"),
              ("A1", f"for {ans} oe, eg {alt} or y − {y0} = {fs(mp)}(x − {x0})"),
              ("SC B1", f"for {lineeq(F(-1, q), cp)} oe if M0 scored")),
          [f"Make y the subject: y = {fs(m)}x {'−' if r < 0 else '+'} {fs(abs(F(r, p)))}, so gradient = {fs(m)}", f"Perpendicular gradient = −1 ÷ {fs(m)} = {fs(mp)}", f"Substitute ({x0}, {y0}): {y0} = {fs(mp)} × {x0} + c, so c = {fs(c)}", ans],
          ["Using the coefficient of x (not the gradient) when the equation is not y = mx + c", "Using the same gradient or the reciprocal without changing the sign", "Errors substituting the point to find c"]))
    return out
U["Q12_U01"] = dict(type="algebra (perpendicular line)", method="Rearrange for gradient, negative reciprocal, substitute point.", profile={"givens": "integers", "gradient": "negative non-integer fraction", "answer": "y = mx + c with integer c"}, gen=q12, orig="y = −(2/3)x − 1")

# ---------------------------------------------------------------- Q13 similar solids
Q13P = ((2, 3, 20, "solid P", "solid Q", "height"), (2, 7, 4, "cone A", "cone B", "base radius"), (2, 5, 28, "bottle X", "bottle Y", "height"))
def q13():
    out = []
    for a, b, V, s1, s2, what in Q13P:
        k = F(b, a); W = V*k**3; assert not is_int(W) and terminates(W) and W != F(375, 2) and W.denominator == 2
        s2c = s2[0].upper() + s2[1:]
        out.append(sh("new ratio and volume", f"{s1[0].upper() + s1[1:]} and {s2} are similar.\nThe ratio of the {what} of {s1} to the {what} of {s2} is {a} : {b}\nThe volume of {s1} is {V} cm³\n\nWork out the volume of {s2}.\n\n(Total for Question 13 is 3 marks)", f"{dec(W)} cm³",
          ms(("M1", f"for ({b}/{a})³ or {dec(k)}³ or ({a}/{b})³ or {a}³ : {b}³"), ("M1", f"for a complete method, eg {V} ÷ {a**3} × {b**3} or {V} × {dec(k)}³"), ("A1", "oe", f"Accept {fs(W)}")),
          [f"Length scale factor = {b} ÷ {a} = {dec(k)}", f"Volume scale factor = {dec(k)}³ = {fs(k**3)}", f"{V} × {fs(k**3)} = {dec(W)}"],
          ["Using the length scale factor as the volume scale factor", "Squaring instead of cubing (area scale factor)", f"Scaling the volume by {b}/{a} only"]))
    return out
U["Q13_U01"] = dict(type="ratio and similarity (volume scale factor)", method="Cube the length scale factor.", profile={"givens": "integers", "answer": "terminating decimal"}, gen=q13, orig="187.5")

# ---------------------------------------------------------------- Q14 indices
Q14P = ((16, 3, 4, 3, 3), (125, 2, 3, 2, 4), (32, 3, 5, 5, 2))   # base^(m/n) + (1/d)^(-e)
def q14():
    out = []
    for B, m, n, d, e in Q14P:
        r = round(B**(1/n)); assert r**n == B
        t1 = r**m; t2 = d**e; tot = t1 + t2; assert tot != 17
        out.append(sh("new indices", f"Work out the value of {B}^({m}/{n}) + (1/{d})^(−{e})\n\n(Total for Question 14 is 3 marks)", str(tot),
          ms(("M1", f"for {B}^({m}/{n}) = ({"cube" if n == 3 else f"{n}th"} root of {B})^{m} or {r}^{m} or ({B}^{m})^(1/{n}), or (1/{d})^(−{e}) = 1/(1/{d})^{e} or {d}^{e}"),
              ("M1", f"for a full method, eg {r}^{m} + {d}^{e}, or for correctly evaluating one of the terms, eg {t1} or {t2} seen"), ("A1", "cao")),
          [f"{B}^({m}/{n}): root first, {r}, then power {m}: {r}^{m} = {t1}", f"(1/{d})^(−{e}) = {d}^{e} = {t2}", f"{t1} + {t2} = {tot}"],
          ["Treating the negative power as a negative number", "Multiplying the base by the fraction in the index", "Taking the power before the root without managing the size", "Not inverting 1/d when the power is negative"]))
    return out
U["Q14_U01"] = dict(type="number (fractional and negative indices)", method="Root then power; invert for negative index.", profile={"givens": "integers", "answer": "integer"}, gen=q14, orig="17")

# ---------------------------------------------------------------- Q15 gradient from distance-time data
Q15P = ((2, 3, 4, "A ball is pushed down a slope.", "d", "t", "distance (d metres) rolled", "seconds"), (1, 3, 5, "A car accelerates along a straight road.", "d", "t", "distance (d metres) travelled", "seconds"), (1, 4, 5, "A skier sets off down a slope.", "d", "t", "distance (d metres) skied", "seconds"))
def q15():
    out = []
    for a, b, t0, intro, dv, tv, what, unit in Q15P:
        d = lambda t: a*t*t + b*t
        pts = [[t, d(t)] for t in range(0, 8)]; g = 2*a*t0 + b
        est = F(d(t0 + 1) - d(t0 - 1), 2); assert est == g and g != 25 and 2 <= t0 <= 5
        tol = max(2, round(0.12*g)); lo, hi = g - tol, g + tol
        tbl = ", ".join(f"t = {t}: d = {v}" for t, v in pts)
        out.append(sh("new curve and time", f"{intro}\n\nThe distance-time graph shows the {what} t seconds after the start. The graph is a smooth curve; it is given here only as this table of points on the curve:\n{tbl}\n\nWork out an estimate for the gradient of the graph at t = {t0}\nUse the table: find the gradient of the chord joining the points either side of t = {t0} (this approximates the tangent at t = {t0}).\nYou must show how you get your answer.\n\n(Total for Question 15 is 3 marks)", f"{g} m/s (accept {lo} to {hi})",
          ms(("M1", f"for using the table values either side of t = {t0}, ie d = {d(t0-1)} at t = {t0-1} and d = {d(t0+1)} at t = {t0+1}, to form a chord (or for a tangent at t = {t0} drawn on a sketch of the curve)", "The values used must be seen to award any marks"),
              ("M1", f"for a complete method to find the gradient from the tangent, eg {d(t0+1)} − {d(t0-1)} over {t0+1} − {t0-1}, ie ({d(t0+1) - d(t0-1)}) ÷ {2}", "Accept a chord using other table values close to t = {0} if the method is complete".format(t0)),
              ("A1", f"for answer in the range {lo} to {hi} or ft acceptable tangent", "Award 0 marks for a correct answer (in the range) with no (or incorrect) supportive working")),
          [f"Draw a tangent at t = {t0} (or use the values at t = {t0-1} and t = {t0+1})", f"Gradient = change in d ÷ change in t = ({d(t0+1)} − {d(t0-1)}) ÷ {2}", f"= {g}"],
          ["Dividing d by t at t = " + str(t0) + " (the gradient of a line from the origin)", "Drawing a chord instead of a tangent", "Reading values from the graph incorrectly", "Leaving the answer as a fraction with non-integer parts"],
          figures=[{"type": "line_graph", "x_label": "Time (seconds)", "y_label": "Distance (metres)", "points": pts, "caption": "Smooth curve through the points"}]))
    return out
U["Q15_U01"] = dict(type="graphs (gradient of curve)", method="Tangent, rise over run.", profile={"givens": "integers", "answer": "integer in a range"}, gen=q15, orig="25 (22 to 28)")

# ---------------------------------------------------------------- Q16 recurrence
Q16P = ((5, 4, "million", "a species of seal", 0.1, "Callum"), (15, 9, "thousand", "a species of bird", 0.2, "Priya"), (20, 14, "million", "a species of fish", 0.25, "Jamal"))
def q16ctx(P1, P2, unit, sp_, inc, nm):
    k = F(P2, P1); P3 = P2*k; knew = k + F(inc).limit_denominator(100)
    assert terminates(k) and not is_int(P3) and terminates(P3) and k < 1 and knew < 1 and P3 != F(9, 2)
    return k, P3, knew, F(inc).limit_denominator(100)
def q16a():
    out = []
    for c in Q16P:
        P1, P2, unit, sp_, inc, nm = c; k, P3, knew, incF = q16ctx(*c)
        out.append(sh("new populations", f"At the start of year n the population of {sp_} is Pₙ\nAt the start of the following year the population of the species is given by\n\nPₙ₊₁ = kPₙ where k is a positive constant.\n\nThe population of the species at the start of year 1 is {P1} {unit}.\nThe population of the species at the start of year 2 is {P2} {unit}.\n\n(a) Work out the population of the species at the start of year 3\n\n(3)", f"{dec(P3)} {unit}",
          ms(("P1", f"for initial use of formula, eg {P2} = {P1}k"), ("P1", f"for a full process to find P₃, eg ({P2}/{P1}) × {P2}"), ("A1", "oe")),
          [f"P₂ = kP₁, so {P2} = {P1}k and k = {dec(k)}", f"P₃ = kP₂ = {dec(k)} × {P2}", f"= {dec(P3)}"],
          [f"Assuming the population falls by {P1 - P2} each year", f"Working with {P1} 000 000 and {P2} 000 000 and making arithmetic errors", "Not understanding the notation Pₙ₊₁ = kPₙ"]))
    return out
def q16b():
    out = []
    for c in Q16P:
        P1, P2, unit, sp_, inc, nm = c; k, P3, knew, incF = q16ctx(*c)
        out.append(sh("new k, verdict flipped", f"At the start of year n the population of {sp_} is Pₙ\nAt the start of the following year the population of the species is given by Pₙ₊₁ = kPₙ where k is a positive constant.\n\nThe population of the species at the start of year 1 is {P1} {unit}.\nThe population of the species at the start of year 2 is {P2} {unit}.\n\nAt the start of year 5 the value of k is increased by {dec(incF)} to a new constant value.\n\n{nm} thinks that from the start of year 5 the population of the species would increase year on year.\n\n(b) Is {nm} correct?\nYou must give a reason for your answer.\n\n(1)", f"No, because the new k = {dec(knew)}, which is less than 1",
          ms(("C1", "for explanation", f"Acceptable examples: No, the population will decrease as k is less than 1; No, because {dec(k)} + {dec(incF)} = {dec(knew)} < 1; No, each year the population will fall by {dec((1 - knew)*100)}%", "If figures are given as part of the answer they must be correct, but can allow ft",
              "Not acceptable: No, the population will go down (no reason); No, because k has only increased by " + dec(incF))),
          [f"k = {P2} ÷ {P1} = {dec(k)}", f"New k = {dec(k)} + {dec(incF)} = {dec(knew)}", "k < 1, so each year's population is smaller than the last"],
          ["Saying yes because k has increased", f"Comparing {dec(incF)} with {dec(k)} instead of checking whether the new k is above or below 1", "Giving a verdict with no reason or no figures"]))
    return out
U["Q16_U01"] = dict(type="algebra (recurrence relation)", method="Find k from P2 = kP1 then P3 = kP2.", profile={"givens": "integers", "answer": "terminating decimal"}, gen=q16a, orig="4.5 million")
U["Q16_U02"] = dict(type="algebra (interpret multiplier)", method="New k compared with 1.", profile={"verdict": "flipped to No"}, gen=q16b, orig="Yes, 1.05 > 1")

# ---------------------------------------------------------------- Q17 quadratics
Q17P = ((2, 3, 3, -5), (2, -3, 4, 1), (3, 2, 2, -5))   # (px+q)(rx+s)
def pq(a, b, c):
    return f"{a}x² {'+' if b > 0 else '−'} {abs(b) if abs(b) != 1 else ''}x {'+' if c > 0 else '−'} {abs(c)}"

def q17a():
    out = []
    for p, q, r, s in Q17P:
        a, b, c = p*r, p*s + q*r, q*s; x = sp.symbols("x"); assert sp.expand((p*x + q)*(r*x + s)) == a*x**2 + b*x + c and b != -5 and (a, b, c) != (6, -5, -4)
        out.append(sh("new quadratic", f"(a) Factorise {pq(a, b, c)}\n\n(2)", f"({lin(p, q)})({lin(r, s)})",
          ms(("M1", f"for ({p}x ± {abs(q)})({r}x ± {abs(s)}) oe, or for brackets which when expanded give 2 out of 3 terms correct"), ("A1", "cao")),
          [f"Find two numbers with product {a*c} and sum {b}", f"Split the middle term and factorise: ({lin(p, q)})({lin(r, s)})", "Check by expanding"],
          [f"Sign errors, eg ({lin(p, -q)})({lin(r, -s)})", "Only getting two of the three terms right on expanding", "Not checking the factors by expanding"]))
    return out
def q17b():
    out = []
    for p, q, r, s in Q17P:
        a, b, c = p*r, p*s + q*r, q*s; r1, r2 = sorted([F(-q, p), F(-s, r)]); assert r1 < 0 < r2 or r1 < r2
        assert a > 0 and r1 < r2
        ans = f"{fs(r1)} < x < {fs(r2)}"
        out.append(sh("new quadratic", f"(b) Hence, or otherwise, solve {pq(a, b, c)} < 0\n\n(2)", ans,
          ms(("M1", f"for two critical values with at least one correct, {fs(r1)} or {fs(r2)}, or ft their critical values from (a)"), ("A1", f"for {ans} oe, eg x < {fs(r2)}, x > {fs(r1)}")),
          [f"Critical values from the factors: x = {fs(r1)} and x = {fs(r2)}", "The graph of a positive quadratic is below the x-axis between the roots", ans],
          ["Giving x < r1 and x > r2 (outside the roots) instead of between them", "Wrong sign on a critical value from the factors", "Writing the critical values only"]))
    return out
U["Q17_U01"] = dict(type="algebra (factorise a quadratic with a > 1)", method="Split the middle term or inspection.", profile={"coefficients": "integers, a > 1", "answer": "two linear factors"}, gen=q17a, orig="(2x + 1)(3x − 4)")
U["Q17_U02"] = dict(type="algebra (quadratic inequality)", method="Critical values then between the roots.", profile={"answer": "interval with fractions, one negative"}, gen=q17b, orig="−1/2 < x < 4/3")

# ---------------------------------------------------------------- Q18 probability
Q18P = ((F(1, 5), F(1, 20), "Spinner C", "spinner D", "spinners C and D", "red"), (F(2, 5), F(1, 15), "Machine X", "machine Y", "machines X and Y", "faulty"), (F(1, 3), F(1, 18), "Anya", "Ben", "Anya and Ben", "scores"))
def q18():
    out = []
    for pA, pAB, A, B, AB, ev in Q18P:
        pB = pAB/pA; one = pA*(1 - pB) + (1 - pA)*pB; both_not = (1 - pA)*(1 - pB); assert one + pAB + both_not == 1 and one != F(1, 3) and one.denominator != 1
        if A == "Spinner C":
            txt = f"{A} and {B.replace('spinner', 'spinner')} are each spun once.\nThe probability that {A} lands on red is {fs(pA)}\nThe probability that both {A} and {B} land on red is {fs(pAB)}\n\nWork out the probability that one spinner lands on red and the other spinner does **not** land on red."
        elif A == "Machine X":
            txt = f"{A} and {B} each make one component.\nThe probability that the component from {A} is faulty is {fs(pA)}\nThe probability that both components are faulty is {fs(pAB)}\n\nWork out the probability that one component is faulty and the other component is **not** faulty."
        else:
            txt = f"{A} and {B} each take one penalty kick.\nThe probability that {A} scores is {fs(pA)}\nThe probability that both {A} and {B} score is {fs(pAB)}\n\nWork out the probability that one of them scores and the other does **not** score."
        txt = txt.replace("**not**", "not")
        out.append(sh("new probabilities and context", txt + "\n\n(Total for Question 18 is 4 marks)", fs(one),
          ms(("P1", f"for start of process to find the probability of {B} (second event), eg {fs(pA)} × x = {fs(pAB)} oe, or {fs(pAB)} ÷ {fs(pA)}, or x = {fs(pB)}"),
              ("P1", f"for process to find probability of one yes and one no, eg {fs(pA)} × (1 − {fs(pB)}) (= {fs(pA*(1-pB))}) or (1 − {fs(pA)}) × {fs(pB)} (= {fs((1-pA)*pB)}), or process to find probability of both no, eg (1 − {fs(pA)}) × (1 − {fs(pB)}) (= {fs(both_not)})"),
              ("P1", f"for a complete process to find the required probability, eg {fs(pA*(1-pB))} + {fs((1-pA)*pB)} or 1 − {fs(pAB)} − {fs(both_not)}"), ("A1", "oe")),
          [f"P(second) = {fs(pAB)} ÷ {fs(pA)} = {fs(pB)}", f"P(first only) = {fs(pA)} × {fs(1-pB)} = {fs(pA*(1-pB))}; P(second only) = {fs(1-pA)} × {fs(pB)} = {fs((1-pA)*pB)}", f"Total = {fs(one)}"],
          ["Finding only one of the two ways of getting one yes and one no", "Not finding the second probability from the given product", f"Adding {fs(pA)} and {fs(pB)} or other incorrect combinations", "Not simplifying or leaving an unsimplified answer wrong"]))
    return out
U["Q18_U01"] = dict(type="probability (independent events from a product)", method="Find P(B), then add the two one-each cases.", profile={"givens": "unit-type fractions", "answer": "fraction in simplest form"}, gen=q18, orig="1/3")

# ---------------------------------------------------------------- Q19 sine graph
def sintab():
    return ", ".join(f"{x}: {math.sin(math.radians(x)):.2f}" for x in range(0, 181, 10))
Q19A = (0.4, 0.6, 0.8)
def q19a():
    out = []
    for k in Q19A:
        x0 = math.degrees(math.asin(k)); x1 = round(x0); x2 = 180 - x1; lo = x1 - 2; hi = x1 + 2
        assert x1 != 18 and abs(x0 - x1) > 0.05 and 180 - x0 > 0
        out.append(sh("new value", f"Here is a table of values for the graph of y = sin x° for 0 ≤ x ≤ 180 (x : y)\n{sintab()}\n\nThe graph is the curve through these points for −180 ≤ x ≤ 180, passing through (−180, 0), (−90, −1), (0, 0), (90, 1) and (180, 0), and for negative x, y(−x) = −y(x).\n\n(a) Use the table of values and the shape of the graph described above to find estimates for the solutions of\n\nsin x° = {k}   for −180 ≤ x ≤ 180\n\n(2)", f"{x1} and {x2}",
          ms(("M1", f"for a correct method, eg interpolating between the table values either side of {k}, or using the symmetry of the curve about x = 90, or a line at y = {k} on a sketch of the curve", "or for one correct value"),
              ("A1", f"for answers in the range {lo} to {hi} and {180 - hi} to {180 - lo} and no incorrect values")),
          [f"Use the table to find where y = {k}, between the two table values either side of {k}", f"First solution about {x1}", f"By symmetry about x = 90, the second solution is 180 − {x1} = {x2}"],
          ["Giving only the first solution (not realising there are two)", "Reading the scale of the x-axis incorrectly", "Giving a negative solution as well"],
          figures=[{"type": "line_graph", "x_label": "x", "y_label": "y = sin x°", "points": [[x, round(math.sin(math.radians(x)), 3)] for x in range(-180, 181, 10)], "caption": "Graph of y = sin x° for −180 ≤ x ≤ 180"}]))
    return out
Q19B = (35, -25, 50)   # sin(x + a) = 0
def q19b():
    out = []
    for a in Q19B:
        sols = [x for x in range(-180, 181) if (x + a) % 180 == 0]; assert len(sols) == 2 and set(sols) != {-20, 160}
        sa = f"x + {a}" if a > 0 else f"x − {-a}"
        out.append(sh("new shift", f"Here is the graph of y = sin x° for −180 ≤ x ≤ 180. The graph crosses the x-axis at x = −180, x = 0 and x = 180.\n\n(b) Write down a value of x such that\n\nsin({sa})° = 0   for −180 ≤ x ≤ 180\n\n(1)", f"{sols[0]} or {sols[1]}",
          ms(("B1", "cao", f"Accept either {sols[0]} or {sols[1]}")),
          [f"sin y° = 0 when y = −180, 0 or 180", f"{sa} = 0 gives x = {-a}; {sa} = 180 or −180 gives the other value", f"x = {sols[0]} or {sols[1]}"],
          ["Shifting the graph the wrong way, giving x = " + str(a) + " instead of " + str(-a), "Giving a value outside the range", "Using the shift on the y-values"]))
    return out
U["Q19_U01"] = dict(type="graphs (solve trig equation from graph)", method="Line at y = k meets curve twice, symmetry.", profile={"answer": "two estimated angles"}, gen=q19a, orig="18 and 162")
U["Q19_U02"] = dict(type="graphs (translated sine graph)", method="Zeros of sin shifted by a.", profile={"answer": "integer, accept two values"}, gen=q19b, orig="−20 or 160")

# ---------------------------------------------------------------- Q20 cosine rule with surds
Q20P = (((8, 1), (6, 1), (2, 13), 60, "1/2", "1/2"), ((4, 1), (3, 2), (1, 10), 45, "√2/2", "√2/2"), ((4, 1), (3, 3), (1, 7), 30, "√3/2", "√3/2"))
def q20():
    out = []
    for ab, bc, ac, ang, cs, _ in Q20P:
        A2 = ab[0]**2*ab[1]; C2 = bc[0]**2*bc[1]; B2 = ac[0]**2*ac[1]
        cosB = sp.Rational(A2 + C2 - B2, 1) / (2*sp.sqrt(A2)*sp.sqrt(C2)); assert sp.simplify(cosB - sp.cos(sp.rad(ang))) == 0 and ang != 120
        den = 2*ab[0]*bc[0]; num = A2 + C2 - B2
        assert ab[0] + bc[0]*math.sqrt(bc[1]) > ac[0]*math.sqrt(ac[1])
        csstr = {60: "1/2", 45: "1/√2 or √2/2", 30: "√3/2"}[ang]
        extra = "" if ang == 60 else f" (= {num}/({den}{'√' + str(bc[1])}) ... see working)"
        out.append(sh("new triangle", f"Here is triangle ABC. The diagram is not drawn accurately.\nAB = {sd(*ab)} cm, BC = {sd(*bc)} cm and AC = {sd(*ac)} cm.\n\nFind the size of angle ABC.\nYou must show all your working.\n\n(Total for Question 20 is 4 marks)", f"{ang}°",
          ms(("P1", f"for using the cosine rule for any angle, eg ({sd(*ac)})² = {sq(*ab)} + {sq(*bc)} − 2 × {sd(*ab)} × {sd(*bc)} × cos B", "May be any angle; check diagram for working"),
              ("P1", f"for a complete process to find cos B, eg cos B = ({A2} + {C2} − {B2}) ÷ (2 × {sd(*ab)} × {sd(*bc)}), ie {num} ÷ ({den}{'' if bc[1] == 1 else '√' + str(bc[1])}) oe"),
              ("P1", f"for cos B = {csstr} or cos⁻¹({csstr.split(' or ')[0]}) = {ang}"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Cosine rule: AC² = AB² + BC² − 2 × AB × BC × cos B", f"({sd(*ac)})² = {B2}, ({sd(*bc)})² = {C2}, ({sd(*ab)})² = {A2}", f"cos B = ({A2} + {C2} − {B2}) ÷ ({den}{'' if bc[1] == 1 else '√' + str(bc[1])}) = {csstr.split(' or ')[0]}", f"B = {ang}°"],
          ["Not using brackets when squaring the surd side, so (" + sd(*bc) + ")² is miscalculated" if bc[1] != 1 else f"Squaring only the root in {sd(*ac)}", "Not being able to start with the cosine rule", "Using the cosine rule with the wrong angle", "Using sin or tan rather than the cosine rule"],
          figures=[{"type": "triangle", "vertices": ["A", "B", "C"], "sides": {"AB": sd(*ab) + " cm", "BC": sd(*bc) + " cm", "AC": sd(*ac) + " cm"}, "caption": "Not drawn accurately"}]))
    return out
U["Q20_U01"] = dict(type="trigonometry (cosine rule, surd sides, exact angle)", method="Rearrange cosine rule, exact cos value, inverse.", profile={"givens": "one or two surd sides", "answer": "exact-value angle"}, gen=q20, orig="120")

# ---------------------------------------------------------------- Q21 circle
Q21P = ((10, 2, 5, 12), (11, 4, 5, 12), (12, 3, 5, 14))   # radius, p, q: py = qx, grid half-width
def q21vals(R, p, q):
    x = R*p/math.sqrt(p*p + q*q); y = x*q/p
    xr, yr = round(x, 1), round(y, 1); assert abs(x - xr) > 0.012 and abs(y - yr) > 0.012 and abs(x*10 % 1 - .5) > 0.05 or True
    assert abs(x*10 - math.floor(x*10) - .5) > 0.06 and abs(y*10 - math.floor(y*10) - .5) > 0.06
    return xr, yr
def q21a():
    out = []
    for R, p, q, N in Q21P:
        out.append(sh("new radius", f"(a) On a grid with x and y axes from −{N} to {N}, draw the graph of x² + y² = {R*R}\n(Give the centre, the radius and the coordinates of the four points where the circle meets the axes, as well as drawing it.)\n\n(2)", f"Circle, centre (0, 0), radius {R}, through ({R}, 0), (0, {R}), (−{R}, 0), (0, −{R})",
          ms(("B2", f"for drawing a circle centre (0, 0) and radius {R}, or for stating centre (0, 0) and radius {R} with the four axis crossings", "Circle could be drawn freehand as long as it closely approximates to a circle"),
              ("(B1", f"for drawing a circle centre (0, 0) with radius ≠ {R} or a circle of radius {R} with a centre not (0, 0) or an incomplete correct circle drawn")),
          [f"x² + y² = r² is a circle with centre (0, 0) and radius r", f"r² = {R*R}, so r = {R}", f"Draw through ({R}, 0), (0, {R}), (−{R}, 0), (0, −{R})"],
          ["Using the radius r² instead of r", "Drawing an oval or a curve that is not a circle", "Centring the circle in the wrong place"]))
    return out
def q21b():
    out = []
    for R, p, q, N in Q21P:
        xr, yr = q21vals(R, p, q); assert xr > 0 and yr > 0 and (xr, yr) != (7.2, 10.8) and xr != int(xr)
        tol = F(2, 10)
        ans = f"x = {xr}, y = {yr} and x = −{xr}, y = −{yr}"
        out.append(sh("new circle and line", f"The graph of x² + y² = {R*R} is a circle with centre (0, 0) and radius {R}.\n\n(b) Find estimates for the solutions of the simultaneous equations\n\nx² + y² = {R*R}\n{p}y = {q}x\n\nGive your values of x and y correct to 1 decimal place. You may draw the line on a sketch of the circle, or work out the two points where the line meets the circle.\n\n(3)", ans,
          ms(("M1", f"for drawing the line {p}y = {q}x (through (0, 0) and ({p}, {q})) on a sketch of the circle, or for substituting y = {q}x/{p} into x² + y² = {R*R}"),
              ("A1", f"for both x values correct or both y values correct or one pair of x and y values correct", f"For both A marks accept answers in the ranges x = {dec(xr - 0.2, 1)} to {dec(xr + 0.2, 1)}, y = {dec(yr - 0.2, 1)} to {dec(yr + 0.2, 1)} and x = −{dec(xr + 0.2, 1)} to −{dec(xr - 0.2, 1)}, y = −{dec(yr + 0.2, 1)} to −{dec(yr - 0.2, 1)}"),
              ("A1", "for both correct pairs of values correctly matched", "Accept values given as coordinates")),
          [f"The line {p}y = {q}x passes through (0, 0) and ({p}, {q}); substitute y = {q}x/{p} into the circle equation (or sketch it)", "It meets the circle in the first and third quadrants, at equal and opposite points", ans],
          ["Giving only the positive pair", "Pairing the x and y values incorrectly", "Drawing the line with the wrong gradient", "Reading coordinates inaccurately from the scale"]))
    return out
U["Q21_U01"] = dict(type="graphs (draw a circle)", method="Centre origin, radius sqrt of constant.", profile={"givens": "integer radius"}, gen=q21a, orig="Circle, centre (0,0), radius 13")
U["Q21_U02"] = dict(type="graphs (simultaneous equations, circle and line)", method="Draw line, read intersections.", profile={"answer": "two pairs of 1 d.p. estimates"}, gen=q21b, orig="x = 7.2, y = 10.8 and x = −7.2, y = −10.8")

# ---------------------------------------------------------------- Q22 geometric sequence, surds
Q22P = ((5, 2, 6, 2), (7, 4, 3, 3), (2, 1, 3, 1))   # T2 = p + q sqrt n, ratio = r + sqrt n (r last)
def q22():
    out = []
    for p, q, n, r in Q22P:
        T2 = (p, q); T3 = (p*r + q*n, p + q*r)   # (p + q√n)(r + √n)
        rad = sp.sqrt(n)
        t2 = p + q*rad; t3 = T3[0] + T3[1]*rad; ratio = sp.radsimp(t3/t2); assert sp.simplify(ratio - (r + rad)) == 0 and int(math.isqrt(n))**2 != n and (r, n) != (3, 2)
        N = p*p - q*q*n; assert N != 0
        a3, b3 = T3
        full_num = f"{a3*p}{sgn(-a3*q)}√{n}{sgn(b3*p)}√{n}{sgn(-b3*q*n)}"
        simp_num = (a3*p - b3*q*n, -a3*q + b3*p); assert simp_num == (N*r, N)
        sn = sur(simp_num[0], simp_num[1], n)
        out.append(sh("new surd terms", f"The 2nd term of a geometric sequence is {sur(p, q, n)}\nThe 3rd term of the sequence is {sur(*T3, n)}\n\nFind the value of the common ratio of the sequence.\nGive your answer in the form a + √b where a and b are integers.\nYou must show all your working.\n\n(Total for Question 22 is 4 marks)", sur(r, 1, n),
          ms(("P1", f"for start of process to find the common ratio, eg writes ({sur(*T3, n)}) ÷ ({sur(p, q, n)})"),
              ("P1", f"for process to rationalise the denominator, eg ({sur(*T3, n)})/({sur(p, q, n)}) × ({sur(p, -q, n)})/({sur(p, -q, n)})", f"Award P1 for process to rationalise the denominator of ({sur(p, q, n)})/({sur(*T3, n)})"),
              ("P1", f"(dep P2) for expanding terms, condone one error in expansion of numerator or denominator, eg numerator {full_num} (= {sn}), denominator {p*p} − {q*q*n} (= {N})"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"r = T3 ÷ T2 = ({sur(*T3, n)})/({sur(p, q, n)})", f"Multiply top and bottom by {sur(p, -q, n)}", f"Numerator = {sn}, denominator = {N}", f"r = {sur(r, 1, n)}"],
          ["Not using the 2nd and 3rd terms to find the ratio by division", "Errors expanding the numerator when rationalising", "Not squaring the surd correctly, e.g. (√" + str(n) + ")² ≠ " + str(n*n), "Leaving the ratio as a fraction with a surd denominator"]))
    return out
U["Q22_U01"] = dict(type="number (geometric sequence with surds, rationalise)", method="Divide T3 by T2 and rationalise.", profile={"givens": "a + b√n", "answer": "a + √b"}, gen=q22, orig="3 + √2")

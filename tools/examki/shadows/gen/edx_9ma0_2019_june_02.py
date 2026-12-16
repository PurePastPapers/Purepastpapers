"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2019 Paper 2 (Pure 2). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2019_JUNE_02"
U = {}
SKIP = {"Q07_U01": "1-mark: 'write down a general linear equation y = kx + c'; the answer is the same for any context, so nothing changes to practise"}

# Q01 index equation
Q01P = ((2, 8, 3, "4√2", F(5, 2)), (3, 9, 2, "√3/27", F(-5, 2)), (2, 16, 4, "1/(8√2)", F(-7, 2)))
def q01():
    out = []
    for b, B, m, rhs, e in Q01P:
        # b^x × B^y = b^e, B = b^m ⇒ x + m y = e
        y_ = (e - x) / m
        ans = f"y = ({fs(e).replace('-', '−')} − x)/{m}" if True else ""
        ys = f"y = {pe(sp.Rational(e.numerator, e.denominator) / m)} − x/{m}".replace('− −', '+ ').replace('+ −', '− ')
        out.append(sh("new bases and power", f"Given\n\n{b}ˣ × {B}ʸ = {rhs}\n\nexpress y as a function of x.\n\n(3)", (f"y = ({fs(e * 2)} − 2x)/{2*m}" if e > 0 else f"y = −(2x + {fs(-e * 2)})/{2*m}"),
          ms(("B1", f"Writes {B}ʸ = {b}^({m}y) or {rhs} = {b}^({fs(e)})".replace('-', '−')), ("M1", f"Equates powers: x + {m}y = {fs(e)} and rearranges to y = ...".replace('-', '−')), ("A1", f"y = ({fs(e*2)} − 2x)/{2*m} o.e.".replace('(-', '(−'))),
          [f"{B} = {b}^{m}", f"{rhs} = {b}^({fs(e)})".replace('-', '−'), f"x + {m}y = {fs(e)}".replace('-', '−')], ["Adding instead of multiplying powers", "Sign error in the surd power"], cw="Express"))
    return out
U["Q01_U01"] = dict(type="algebra (laws of indices)", method="Write everything as a power of the same base; equate powers.", profile={"answer": "linear function with fractions"}, gen=q01, orig="y = −(2x + 3)/4")

# Q02 trapezium rule with speed data; over/under estimate
Q02P = (("small jet aircraft", 4, [0, 3, 8, 15, 24, 35], "accelerated smoothly, its acceleration increasing", "over"),
        ("car joining a motorway", 3, [0, 10, 18, 24, 28, 30], "accelerated smoothly, its acceleration decreasing", "under"),
        ("speedboat", 6, [1, 3, 7, 13, 21, 31], "accelerated smoothly, its acceleration increasing", "over"))
def q02():
    out = []
    for item, h, v, desc, ou in Q02P:
        d = F(h, 2) * (v[0] + v[-1] + 2 * sum(v[1:-1])); diffs = [b - a for a, b in zip(v, v[1:])]
        assert (all(b > a for a, b in zip(diffs, diffs[1:])) if ou == "over" else all(b < a for a, b in zip(diffs, diffs[1:])))
        ts = " ".join(str(h * i) for i in range(6)); vs = " ".join(map(str, v))
        out.append(sh("new data" + (" (flipped: underestimate)" if ou == "under" else ""), f"The speed of a {item} was measured every {h} seconds.\n\nThe results are given in the table below with the time in seconds and the speed in m s⁻¹.\n\nTime (s): {ts}\nSpeed (m s⁻¹): {vs}\n\nUsing all of this information,\n\n(a) estimate the distance travelled by the {item.split()[0] if item.startswith('car') else item.split()[-1]} in these {5*h} seconds.\n\n(3)\n\nGiven that the {item.split()[-1] if not item.startswith('car') else 'car'} {desc} in these {5*h} seconds,\n\n(b) explain whether your answer to part (a) is an underestimate or an overestimate of the distance travelled.\n\n(1)",
          f"(a) {fs(d)} m; (b) {ou}estimate: the speed–time graph is {'convex (curving upwards)' if ou == 'over' else 'concave (curving downwards)'}, so the trapezia lie {'above' if ou == 'over' else 'below'} the curve",
          ms(("M1", "(a) Uses the trapezium rule structure (h/2)[y₀ + 2(y₁ + ... + y₄) + y₅] (or sums trapezia)"), ("M1", f"(a) Correct h = {h} and values"), ("A1", f"(a) {fs(d)} m"), ("B1ft", f"(b) {ou.capitalize()}estimate, with a reason: the graph curves {'upwards' if ou == 'over' else 'downwards'} so the tops of the trapezia are {'above' if ou == 'over' else 'below'} the curve")),
          [f"(h/2) = {fs(F(h, 2))}", f"Sum = {v[0]} + {v[-1]} + 2({' + '.join(map(str, v[1:-1]))})", f"= {fs(d)}"], ["Using h = 1 or the number of strips", "Reason not linked to the shape of the curve"]))
    assert sum(o[-1] == "under" for o in Q02P) == 1
    return out
U["Q02_U01"] = dict(type="numerical methods (trapezium rule in context)", method="Trapezium rule on a speed-time table; curvature decides over/under.", profile={"answer": "integer distance; over/under"}, gen=q02, orig="415 m; overestimate")

# Q03 sector area error (degrees)
Q03P = ((6, 50), (8, 35), (4, 75))
def q03():
    out = []
    for r, d in Q03P:
        th = sp.Rational(d, 180) * sp.pi; A = sp.Rational(1, 2) * r * r * th; wrong = F(r * r * d, 2)
        out.append(sh("new sector", f"[Figure 1: sector AOB of a circle with centre O, radius {r} cm, angle AOB = {d}°]\n\nFigure 1 shows a sector AOB of a circle with centre O, radius {r} cm and angle AOB = {d}°\n\nThe attempt of a student to find the area of the sector is shown below.\n\nArea of sector = ½r²θ\n= ½ × {r}² × {d}\n= {fs(wrong)} cm²\n\n(a) Explain the error made by this student.\n\n(1)\n\n(b) Write out a correct solution.\n\n(2)",
          f"(a) The angle must be in radians ({d}° = {pe(th)}), not degrees; (b) ½ × {r}² × {pe(th)} = {pe(A)} ≈ {sg(float(A))} cm²",
          ms(("B1", f"(a) The angle should be in radians: θ = {pe(th)}, not {d}"), ("M1", f"(b) ½ × {r}² × {pe(th)}"), ("A1", f"(b) {pe(A)} cm² or awrt {sg(float(A))} cm²")),
          [f"{d}° = {d}π/180 = {pe(th)}", f"½ × {r*r} × {pe(th)} = {pe(A)}"], ["Using the arc length formula", "Converting radians the wrong way"], figures=[{"type": "sector", "radius_cm": r, "angle_deg": d}]))
    return out
U["Q03_U01"] = dict(type="geometry (radian measure, error spotting)", method="Convert the angle to radians before using ½r²θ.", profile={"answer": "exact multiple of π"}, gen=q03, orig="25π/9 ≈ 8.73 cm²")

# Q04 ellipse-type parametric curve meets a circle
Q04P = ((6, sp.sqrt(12), 2), (8, sp.sqrt(32), 3), (12, 6, 4))   # x = a cos t, y = b sin t, required quadrant
def q04():
    out = []
    T = sp.symbols('T')
    for a, b, quad in Q04P:
        for s2 in (sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(3, 4)):
            R2 = a * a - (a * a - b * b) * s2
            if R2.is_integer and R2 != 66: break
        sx = {1: 1, 2: -1, 3: -1, 4: 1}[quad]; sy = {1: 1, 2: 1, 3: -1, 4: -1}[quad]
        X = sx * a * sp.sqrt(1 - s2); Y = sy * b * sp.sqrt(s2); assert sp.simplify(X**2 + Y**2 - R2) == 0
        qn = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}[quad]
        out.append(sh("new curve, circle and quadrant", f"[Figure 2: the curve C₁ and the circle C₂ meeting at four points, one in each quadrant]\n\nThe curve C₁ with parametric equations\n\nx = {a} cos t,   y = {pe(b)} sin t,   0 ≤ t < 2π\n\nmeets the circle C₂ with equation\n\nx² + y² = {R2}\n\nat four distinct points as shown in Figure 2.\n\nGiven that one of these points, S, lies in the {qn} quadrant, find the Cartesian coordinates of S.\n\n(6)", f"S({pe(sp.radsimp(X))}, {pe(sp.radsimp(Y))})",
          ms(("M1", f"Substitutes the parametric equations into x² + y² = {R2}: {a*a}cos²t + {b**2}sin²t = {R2}"), ("M1", "Uses cos²t + sin²t = 1 to get an equation in one trig function"), ("A1", f"sin²t = {pe(s2)} (or cos²t = {pe(1 - s2)})"),
             ("dM1", f"Finds t (or sin t and cos t) giving a point in the {qn} quadrant"), ("M1", "Substitutes to find x and y"), ("A1", f"S = ({pe(sp.radsimp(X))}, {pe(sp.radsimp(Y))})")),
          [f"{a*a}cos²t + {b**2}sin²t = {R2}", f"sin²t = {pe(s2)}", f"{qn} quadrant: cos t {'>' if sx > 0 else '<'} 0, sin t {'>' if sy > 0 else '<'} 0", f"S = ({pe(sp.radsimp(X))}, {pe(sp.radsimp(Y))})"],
          ["Wrong signs for the quadrant", "Using x = a cos t with t in degrees", "Not simplifying surds"], cw="Find", figures=[{"type": "curves", "curves": [f"x = {a}cos t, y = {pe(b)}sin t", f"x² + y² = {R2}"]}]))
    return out
U["Q04_U01"] = dict(type="parametric equations (intersection with a circle)", method="Substitute, use sin² + cos² = 1, choose the quadrant.", profile={"answer": "exact surd coordinates"}, gen=q04, orig="S(5√2, −4)")

# Q05 limit of a sum as an integral
Q05P = (("√x", sp.sqrt(x), 1, 9), ("x√x", x**sp.Rational(3, 2), 1, 4), ("∛x", x**sp.Rational(1, 3), 1, 8))
def q05():
    out = []
    for txt, f, a, b in Q05P:
        v = sp.integrate(f, (x, a, b)); assert v.is_Rational and v.q > 1
        out.append(sh("new curve and limits", f"[Figure 3: the curve y = {txt} with a thin rectangle of height y and width δx under it, between x = {a} and x = {b}]\n\nFigure 3 shows a sketch of the curve with equation y = {txt}\n\nThe point P(x, y) lies on the curve.\n\nThe rectangle, shown shaded on Figure 3, has height y and width δx.\n\nCalculate\n\nlim (δx → 0) ∑ from x = {a} to {b} of {txt} δx\n\n(3)", fs(F(str(v))),
          ms(("B1", f"States lim ∑ {txt} δx = ∫ from {a} to {b} of {txt} dx"), ("M1", "Integrates: power increased by one"), ("A1", f"{fs(F(str(v)))} (awrt {float(v):.3g})")),
          [f"= ∫ from {a} to {b} of {txt} dx", f"= {fs(F(str(v)))}"], ["Not recognising the limit as an integral", "Wrong power when integrating"], cw="Calculate"))
    return out
U["Q05_U01"] = dict(type="integration (limit of a sum)", method="The limit of the sum is the definite integral.", profile={"answer": "non-integer fraction"}, gen=q05, orig="38/3")

# Q06 piecewise function
Q06P = ((3, 2, 3, 0, 21, F(-3, 2)), (1, 3, 2, 0, 10, F(-2)), (4, 1, 2, 0, 24, F(-1, 2)))   # g = (x − a)² + b (x ≤ a), c x + (b − c a) (x > a); evaluate gg(z); g(x) = k; h⁻¹(x) = v
def g06(a, b, c, X): return (X - a)**2 + b if X <= a else c * X + (b - c * a)
def q06_stem(a, b, c):
    d = b - c * a
    return f"[Figure 4: sketch of the graph of y = g(x)]\n\ng(x) = (x − {a})² + {b}   for x ≤ {a}\ng(x) = {c}x {sgn(d)} {abs(d)}   for x > {a}\n\n"
def q06a():
    out = []
    for a, b, c, z, k, v in Q06P:
        g1 = g06(a, b, c, z); g2 = g06(a, b, c, g1)
        out.append(sh("new function", q06_stem(a, b, c) + f"(a) Find the value of gg({z}).\n\n(2)", f"{g2}",
          ms(("M1", f"Full method: g({z}) = {g1}, then uses the correct piece for g({g1})"), ("A1", f"gg({z}) = {g2}")), [f"g({z}) = {g1}", f"g({g1}) = {g2}"], ["Using the wrong piece for the second application"], cw="Find"))
    return out
def q06b():
    out = []
    for a, b, c, z, k, v in Q06P:
        r1 = a - sp.sqrt(k - b); r2 = sp.Rational(k - (b - c * a), c); assert r2 > a and sp.sqrt(k - b).is_irrational and sp.Rational(r2).q > 1
        out.append(sh("new function", q06_stem(a, b, c) + f"(b) Find all values of x for which\n\ng(x) = {k}\n\n(4)", f"x = {pe(r1)}, x = {fs(F(str(r2)))}",
          ms(("M1", f"Solves either (x − {a})² + {b} = {k} or {c}x {sgn(b - c*a)} {abs(b - c*a)} = {k}"), ("A1", f"At least one correct value: x = {pe(r1)} or x = {fs(F(str(r2)))}"), ("M1", "Solves both equations"), ("A1", f"x = {pe(r1)}, x = {fs(F(str(r2)))} only (rejects {pe(a + sp.sqrt(k - b))})")),
          [f"(x − {a})² = {k - b} ⇒ x = {a} ± √{k - b}; x ≤ {a} so x = {pe(r1)}", f"{c}x = {k - (b - c*a)} ⇒ x = {fs(F(str(r2)))}"], [f"Keeping x = {pe(a + sp.sqrt(k - b))} which is not in the domain", "Only solving one piece"], cw="Find"))
    return out
def q06cd():
    out = []
    for a, b, c, z, k, v in Q06P:
        xv = (v - a)**2 + b
        out.append(sh("new function", q06_stem(a, b, c) + f"The function h is defined by\n\nh(x) = (x − {a})² + {b}   x ≤ {a}\n\n(c) Explain why h has an inverse but g does not.\n\n(1)\n\n(d) Solve the equation\n\nh⁻¹(x) = {fs(v).replace('-', '−')}\n\n(3)",
          f"(c) h is one-to-one but g is many-to-one; (d) x = {fs(xv)}",
          ms(("B1", "(c) h is one-to-one (so has an inverse); g is many-to-one"), ("M1", f"(d) Uses x = h({fs(v)}) (or finds h⁻¹(x) = {a} − √(x − {b}))".replace('(-', '(−')), ("M1", f"(d) ({fs(v)} − {a})² + {b}".replace('(-', '(−')), ("A1", f"(d) x = {fs(xv)} only cso")),
          [f"h⁻¹(x) = {fs(v)} ⇔ x = h({fs(v)})".replace('(-', '(−').replace('= -', '= −'), f"x = {fs(xv)}"], ["Saying g is 'not a function'", "Using the + root for h⁻¹"]))
    return out
U["Q06_U01"] = dict(type="functions (composite, piecewise)", method="Apply g twice, choosing the right piece.", profile={"answer": "integer"}, gen=q06a, orig="13")
U["Q06_U02"] = dict(type="functions (piecewise equations)", method="Solve each piece, check its domain.", profile={"answer": "surd and fraction"}, gen=q06b, orig="x = 2 − 3√3, 35/4")
U["Q06_U03"] = dict(type="functions (inverse)", method="One-to-one; h⁻¹(x) = v means x = h(v).", profile={"answer": "fraction"}, gen=q06cd, orig="29/4")

# Q07 linear cost model
Q07P = (("candles", 3, F("1.35"), 612, 600, 200), ("jars of jam", F("2.5"), F("0.95"), 340, 400, 100), ("loaves of bread", 2, F("1.15"), 260, 500, 200))
def q07():
    out = []
    for item, price, k, c, n1, n2 in Q07P:
        y1 = k * n1 + c; y2 = k * n2 + c; p1 = price * n1 - y1; p2 = price * n2 - y2; assert p1 > 0 > p2
        be = c / (price - k); nmin = math.floor(be) + 1; assert be.denominator > 1
        out.append(sh("new product and data", f"A small business makes {item}.\n\nOn any day, the total cost, £y, of making x {item} is modelled as a fixed cost plus a cost that is proportional to the number made that day, so y = kx + c.\n\nThe {item} are sold for £{dec(price) if price.denominator == 1 else f'{float(price):.2f}'} each.\n\nOn a day when {n1} {item} are made and sold, the business makes a profit of £{p1}\nOn a day when {n2} {item} are made and sold, the business makes a loss of £{-p2}\n\nUsing the above information,\n\n(b) show that y = {dec(k)}x + {c}\n\n(3)\n\n(c) With reference to the model, interpret the significance of the value {dec(k)} in the equation.\n\n(1)\n\nAssuming that each item is sold on the day it is made,\n\n(d) find the least number of {item} that must be made on any given day for the business to make a profit that day.\n\n(2)",
          f"(b) shown; (c) each extra item made costs £{float(k):.2f}; (d) {nmin}",
          ms(("M1", f"(b) Uses cost = income − profit: y = {dec(price*n1)} − {p1} = {dec(y1)} at x = {n1}"), ("M1", f"(b) y = {dec(price*n2)} + {-p2} = {dec(y2)} at x = {n2}; finds the gradient"), ("A1*", f"(b) y = {dec(k)}x + {c}"),
             ("B1", f"(c) The cost of making each extra item is £{float(k):.2f}"), ("M1", f"(d) {dec(price)}x > {dec(k)}x + {c} ⇒ x > {float(be):.2f}"), ("A1", f"(d) {nmin}")),
          [f"Costs: £{dec(y1)} and £{dec(y2)}", f"k = {dec(y1 - y2)}/{n1 - n2} = {dec(k)}", f"Break even at x = {float(be):.3f}", f"Least number {nmin}"], ["Using profit as cost", f"Rounding {float(be):.2f} down", "Interpreting k as the price"]))
    return out
U["Q07_U02"] = dict(type="modelling (linear models)", method="Convert profit to cost; two points give the line; break-even.", profile={"answer": "given line; integer"}, gen=q07, orig="0.84 = cost per bar; 369")

# Q08 series
Q08A = ((10, F(1, 3), 3), (12, F(2, 5), 2), (24, F(1, 2), 5))
def q08a():
    out = []
    for c, r, s in Q08A:
        v = c * r**s / (1 - r); assert v.denominator > 1
        out.append(sh("new series", f"(i) Find the value of\n\n∑ from r = {s} to ∞ of {c} × ({fs(r)})ʳ\n\n(3)", fs(v),
          ms(("M1", f"First term {c}({fs(r)})^{s} = {fs(c * r**s)}"), ("M1", f"Uses a/(1 − r) with r = {fs(r)}"), ("A1", f"{fs(v)} o.e.")), [f"a = {fs(c*r**s)}", f"S∞ = {fs(c*r**s)}/(1 − {fs(r)}) = {fs(v)}"], ["Taking the first term with r = 1", "Using S∞ from r = 0 and not subtracting"], cw="Find"))
    return out
Q08B = ((3, 1, 26, 3), (2, 2, 30, 4), (2, 3, 93, 5))
def q08b():
    out = []
    for base, k, N, val in Q08B:
        prod = F(N + k, k); assert prod == base**val
        out.append(sh("new log sum", f"(ii) Show that\n\n∑ from n = 1 to {N} of log₍{base}₎((n + {k})/(n + {k - 1}))\n\n= {val}\n\n(3)".replace("(n + 0)", "n").replace("₍", "").replace("₎", ""), f"{val} (shown)",
          ms(("M1", "Writes out terms or uses log(a/b) = log a − log b"), ("M1", f"Shows the cancelling (telescoping): log {N + k} − log {k}"), ("A1*", f"log_{base}({N + k}/{k}) = log_{base} {base**val} = {val}")),
          [f"Terms cancel leaving log_{base}({N + k}/{k})", f"= log_{base} {base**val} = {val}"], ["Adding the logs of the numerators only", "No evidence of cancelling"], cw="Show that"))
    return out
U["Q08_U01"] = dict(type="sequences and series (infinite geometric)", method="First term at r = s; a/(1 − r).", profile={"answer": "non-integer fraction"}, gen=q08a, orig="2.5")
U["Q08_U02"] = dict(type="sequences and series (telescoping logs)", method="Log law, terms cancel.", profile={"answer": "given integer"}, gen=q08b, orig="2")

# Q09 power law braking model
Q09P = ((-1.52, (50, 60), 70, 0.7, 110), (-1.92, (40, 18), 80, 0.9, 120), (-1.62, (30, 22), 50, 1.0, 80))
def q09_info(c, pt, sp_, react, dist):
    k = float(f"{10**c:.2g}"); n = math.log10(pt[1] / k) / math.log10(pt[0]); nr = float(f"{n:.3g}")
    vms = sp_ / 3.6; dr = vms * react; db = k * sp_**nr; tot = dr + db; assert abs(tot - dist) > 3
    return k, n, nr, dr, db, tot
def q09a():
    out = []
    for c, pt, sp_, react, dist in Q09P:
        k = q09_info(c, pt, sp_, react, dist)[0]
        out.append(sh("new data", f"A research engineer is testing the braking system of a car in wet conditions.\n\nThe engineer records the braking distance, d metres, when the brakes are applied from a speed of V km h⁻¹.\n\nA graph of log₁₀ d against log₁₀ V is a straight line which crosses the vertical axis at {c}\n\n(a) Explain how this graph would lead the engineer to believe that the braking distance should be modelled by the formula\n\nd = kVⁿ   where k and n are constants\n\nwith k ≈ {k}\n\n(3)".replace('at -', 'at −'),
          f"log₁₀ d = n log₁₀ V + log₁₀ k is a straight line with gradient n and intercept log₁₀ k = {c}, so k = 10^({c}) ≈ {k}".replace('= -', '= −').replace('^(-', '^(−'),
          ms(("M1", "Writes log₁₀ d = m log₁₀ V + c (straight line) or takes logs of d = kVⁿ"), ("A1", "log₁₀ d = log₁₀ k + n log₁₀ V, so the straight line gives d = kVⁿ"), ("A1", f"log₁₀ k = {c} ⇒ k = 10^({c}) ≈ {k}".replace('= -', '= −').replace('(-', '(−'))),
          ["Take logs of d = kVⁿ", "Compare with y = mx + c", f"k = 10^({c})".replace('(-', '(−')], ["Saying n is the intercept", "Not connecting the straight line to the model"], cw="Explain"))
    return out
def q09bc():
    out = []
    for c, pt, sp_, react, dist in Q09P:
        k, n, nr, dr, db, tot = q09_info(c, pt, sp_, react, dist); stop = tot < dist
        out.append(sh("new data" + ("" if stop else " (flipped: cannot stop)"), f"A research engineer models the braking distance, d metres, of a car in wet conditions from a speed of V km h⁻¹ by d = kVⁿ.\n\nA graph of d against V passes through the point ({pt[0]}, {pt[1]}).\n\nUsing this information, with k = {k}\n\n(b) find a complete equation for the model giving the value of n to 3 significant figures.\n\n(3)\n\nSam is driving this car at {sp_} km h⁻¹ in wet conditions when he notices a large puddle in the road {dist} m ahead. It takes him {react} seconds to react before applying the brakes.\n\n(c) Use your formula to find out if Sam will be able to stop before reaching the puddle.\n\n(3)",
          f"(b) d = {k}V^{nr}; (c) reaction {dr:.1f} m + braking {db:.1f} m = {tot:.1f} m {'<' if stop else '>'} {dist} m, so he {'can' if stop else 'cannot'} stop before the puddle",
          ms(("M1", f"(b) Substitutes ({pt[0]}, {pt[1]}): {pt[1]} = {k} × {pt[0]}ⁿ"), ("M1", "(b) Uses logs to find n"), ("A1", f"(b) d = {k}V^{nr}"),
             ("M1", f"(c) Reaction distance: {sp_}/3.6 × {react} = {dr:.2f} m"), ("M1", f"(c) Braking distance {k} × {sp_}^{nr} = {db:.1f} m, and adds"), ("A1", f"(c) Total {tot:.1f} m (or awrt {dr + k * sp_**n:.1f} m using unrounded n) {'<' if stop else '>'} {dist} m, so he {'will' if stop else 'will not'} stop in time")),
          [f"n = log({pt[1]}/{k})/log {pt[0]} = {n:.4f}", f"Reaction: {dr:.2f} m", f"Braking: {db:.2f} m", f"Total {tot:.1f} m"], ["Not converting km h⁻¹ to m s⁻¹", "Ignoring the reaction distance", "Using V in m s⁻¹ in the formula"]))
    assert sum(1 for o in Q09P if q09_info(*o)[5] >= o[4]) == 1
    return out
U["Q09_U01"] = dict(type="modelling (logarithmic graphs)", method="log d = log k + n log V is linear; intercept gives k.", profile={"answer": "explanation with k"}, gen=q09a, orig="k = 10^(−1.77) ≈ 0.017")
U["Q09_U02"] = dict(type="modelling (power law, logs, in context)", method="Logs give n; total stopping distance = reaction + braking.", profile={"answer": "n 3 s.f.; decision"}, gen=q09bc, orig="d = 0.017V^2.08; 98.2 m < 100 m, stops")

# Q10 vectors in a triangle
Q10P = ((3, 1, 1), (2, 1, 2), (F(3, 2), 1, 1))   # OC = k a; AM:MB = p:q
def q10():
    out = []
    for k, p, q in Q10P:
        k = F(k); w = F(q, p + q); u = F(p, p + q)   # OM = w a + u b
        lam = k / (k - w); onb = lam * u; ratio = onb / (1 - onb)
        CMa = w - k
        mpos = "the midpoint of AB" if p == q else f"the point on AB such that AM : MB = {p} : {q}"
        rn = F(ratio); rr = (rn.numerator, rn.denominator)
        out.append(sh("new ratios", f"[Figure 7: triangle OAB with C on OA extended, M on AB, and line CM meeting OB at N]\n\nFigure 7 shows a sketch of triangle OAB.\n\nThe point C is such that OC→ = {fs(k)}OA→.\n\nThe point M is {mpos}.\n\nThe straight line through C and M cuts OB at the point N.\n\nGiven OA→ = a and OB→ = b\n\n(a) Find CM→ in terms of a and b\n\n(2)\n\n(b) Show that ON→ = ({fs(k)} − {fs(-CMa) if CMa != -1 else ''}λ)a + {fs(u)}λb, where λ is a scalar constant.\n\n(2)\n\n(c) Hence prove that ON : NB = {rr[0]} : {rr[1]}\n\n(2)",
          f"(a) CM = −{fs(-CMa) if CMa != -1 else ''}a + {fs(u)}b; (b) shown; (c) λ = {fs(lam)}, ON = {fs(onb)}b, so ON : NB = {rr[0]} : {rr[1]}",
          ms(("M1", f"(a) CM = CO + OM with OM = {fs(w)}a + {fs(u)}b"), ("A1", f"(a) CM = −{fs(-CMa) if CMa != -1 else ''}a + {fs(u)}b (simplified)"), ("M1", "(b) ON = OC + λCM"), ("A1*", f"(b) ON = ({fs(k)} − {fs(-CMa)}λ)a + {fs(u)}λb"),
             ("M1", f"(c) N lies on OB so the a coefficient is 0: λ = {fs(lam)}"), ("A1*", f"(c) ON = {fs(onb)}b, NB = {fs(1 - onb)}b, so ON : NB = {rr[0]} : {rr[1]}")),
          [f"OM = {fs(w)}a + {fs(u)}b", f"CM = −{fs(-CMa)}a + {fs(u)}b", f"λ = {fs(lam)}", f"ON = {fs(onb)}b"], ["Using OC = a", "Direction errors (MC instead of CM)"], figures=[{"type": "triangle_vectors", "OC": f"{fs(k)}a", "M": mpos}]))
    return out
U["Q10_U01"] = dict(type="vectors (proof of a ratio)", method="Express CM, write ON = OC + λCM, a-coefficient zero.", profile={"answer": "ratio"}, gen=q10, orig="ON : NB = 2 : 1")

# Q11 y = (cx)^x
Q11P = ((F(2), 3, "1.2", "1.3", 1.5), (F(3), 4, "1.1", "1.2", 1.5), (F(1, 2), 2, "2.6", "2.7", 2.5))
def cxs(c): return "2x" if c == 2 else ("3x" if c == 3 else "x/2")
def q11a():
    out = []
    for c, k, lo, hi, x1 in Q11P:
        tp = sp.exp(-1) / sp.Rational(c.numerator, c.denominator)
        X = sp.symbols('X', positive=True); yy = (sp.Rational(c.numerator, c.denominator) * X)**X; assert sp.simplify(sp.diff(yy, X).subs(X, tp)) == 0
        out.append(sh("new curve", f"[Figure 8: sketch of the curve C with equation y = ({cxs(c)})ˣ, x > 0]\n\nFigure 8 shows a sketch of the curve C with equation y = ({cxs(c)})ˣ, x > 0\n\n(a) Find, by firstly taking logarithms, the x coordinate of the turning point of C.\n(Solutions based entirely on graphical or numerical methods are not acceptable.)\n\n(5)", f"x = {dict([(2, '1/(2e)'), (3, '1/(3e)')]).get(c, '2/e')} (≈ {float(tp):.3f})",
          ms(("B1", f"ln y = x ln({cxs(c)})"), ("M1", "Differentiates implicitly: (1/y) dy/dx = ..."), ("A1", f"(1/y) dy/dx = ln({cxs(c)}) + 1"), ("M1", f"Sets dy/dx = 0: ln({cxs(c)}) = −1"), ("A1", f"x = {fs(1/c) if c != 1 else ''}e⁻¹ = awrt {float(tp):.3f}")),
          [f"ln y = x ln({cxs(c)})", f"dy/dx = y(ln({cxs(c)}) + 1)", f"ln({cxs(c)}) = −1 ⇒ x = {float(tp):.4f}"], ["Differentiating xˣ as x·x^(x−1)", "Forgetting the + 1 from the product rule"], cw="Find"))
    return out
def q11b():
    out = []
    for c, k, lo, hi, x1 in Q11P:
        f = lambda v: (float(c) * v)**v - k; a, b = f(float(lo)), f(float(hi)); assert a < 0 < b
        out.append(sh("new curve", f"The curve C has equation y = ({cxs(c)})ˣ, x > 0\n\nThe point P(α, {k}) lies on C.\n\n(b) Show that {lo} < α < {hi}\n\n(2)", f"f({lo}) = {a:.3f} < 0, f({hi}) = {b:.3f} > 0, change of sign and continuous so {lo} < α < {hi}",
          ms(("M1", f"Attempts ({cxs(c)})ˣ − {k} (or compares with {k}) at x = {lo} and x = {hi}"), ("A1", f"Values {a:.2f} and {b:.2f}, sign change, continuity and conclusion")), [f"f(x) = ({cxs(c)})ˣ − {k}", "Sign change"], ["No mention of continuity"], cw="Show that"))
    return out
def q11cd():
    out = []
    for c, k, lo, hi, x1 in Q11P:
        g = lambda v: (k / float(c)) * (float(c) * v)**(1 - v); xs = [x1]
        for _ in range(60): xs.append(g(xs[-1]))
        tail = xs[-6:]; conv = max(tail) - min(tail) < 1e-4
        root = next(v / 10000 for v in range(int(float(lo) * 10000), int(float(hi) * 10000)) if ((float(c) * v / 10000)**(v / 10000) - k) * ((float(c) * (v + 1) / 10000)**((v + 1) / 10000) - k) <= 0)
        assert not conv and abs(xs[3] * 1000 % 1 - 0.5) > 0.05
        fcoef = fs(F(k) / c)
        desc = f"it oscillates (goes up and down) and does not converge to α ≈ {root:.3f}"
        if c == 2: desc = f"it oscillates, settling into a period-2 pattern between about {min(tail[-2:]):.2f} and {max(tail[-2:]):.2f}, so it does not converge to α"
        out.append(sh("new curve", f"The point P(α, {k}) lies on the curve y = ({cxs(c)})ˣ.\n\nA possible iteration formula that could be used in an attempt to find α is\n\nxₙ₊₁ = {fcoef}({cxs(c)}ₙ)^(1 − xₙ)\n\nUsing this formula with x₁ = {x1}\n\n(c) find x₄ to 3 decimal places,\n\n(2)\n\n(d) describe the long-term behaviour of xₙ\n\n(2)".replace('2xₙ', '2xₙ').replace(f"({cxs(c)}ₙ)", f"({cxs(c).replace('x', 'xₙ')})"),
          f"(c) x₄ = {xs[3]:.3f}; (d) {desc}",
          ms(("M1", f"(c) Uses the formula: x₂ = {xs[1]:.4f}"), ("A1", f"(c) x₄ = {xs[3]:.3f}"), ("B1", "(d) Oscillates / fluctuates / does not converge"), ("B1", f"(d) Fully correct description, eg {desc}")),
          [f"x₂ = {xs[1]:.4f}", f"x₃ = {xs[2]:.4f}", f"x₄ = {xs[3]:.4f}"], ["Calculator in degrees mode is irrelevant here, but rounding early changes x₄", "Saying it converges"]))
    return out
U["Q11_U01"] = dict(type="calculus (logarithmic differentiation)", method="Take logs, differentiate implicitly, set to zero.", profile={"answer": "exact in e"}, gen=q11a, orig="x = e⁻¹")
U["Q11_U02"] = dict(type="numerical methods (sign change)", method="Sign change and continuity.", profile={"answer": "interval"}, gen=q11b, orig="1.5 < α < 1.6")
U["Q11_U03"] = dict(type="numerical methods (iteration behaviour)", method="Iterate; describe the pattern.", profile={"answer": "3 d.p.; description"}, gen=q11cd, orig="x₄; oscillates between 1 and 2")

# Q12 identity and equation
Q12P = (("sin 3θ/sin θ + cos 3θ/cos θ", "4 cos 2θ", "(sin 3θ cos θ + cos 3θ sin θ)/(sin θ cos θ) = sin 4θ/(½ sin 2θ) = 2 sin 4θ/sin 2θ = 4 cos 2θ", "= 3", "0° < θ < 90°", lambda v: 4 * math.cos(math.radians(2 * v)) - 3, "cos 2θ = 3/4"),
        ("cos 2θ/sin θ + sin 2θ/cos θ", "cosec θ", "(cos 2θ cos θ + sin 2θ sin θ)/(sin θ cos θ) = cos θ/(sin θ cos θ) = 1/sin θ = cosec θ", "= 3", "90° < θ < 180°", lambda v: 1 / math.sin(math.radians(v)) - 3, "sin θ = 1/3"),
        ("sin 2θ/sin θ − cos 2θ/cos θ", "sec θ", "(sin 2θ cos θ − cos 2θ sin θ)/(sin θ cos θ) = sin θ/(sin θ cos θ) = sec θ", "= −4", "90° < θ < 180°", lambda v: 1 / math.cos(math.radians(v)) + 4, "cos θ = −1/4"))
def q12():
    out = []
    for lhs, rhs, pf, eq, rng, fn, mid in Q12P:
        lo, hi = (0, 90) if rng.startswith("0") else (90, 180)
        sols = [v / 100 for v in range(lo * 100 + 1, hi * 100) if fn(v / 100) * fn(v / 100 + 0.01) <= 0]
        assert len(sols) == 1; s = sols[0]
        for _ in range(60): pass
        th = sp.symbols('th');
        out.append(sh("new identity", f"(a) Prove\n\n{lhs} ≡ {rhs},   θ ≠ (90n)°, n ∈ ℤ\n\n(4)\n\n(b) Hence solve, for {rng}, the equation\n\n{lhs} {eq}\n\ngiving any solutions to one decimal place.\n\n(3)",
          f"(a) {pf}; (b) θ = {s:.1f}°",
          ms(("M1", "(a) Combines into a single fraction over sin θ cos θ"), ("A1", "(a) Recognises the numerator as a compound angle expansion"), ("dM1", "(a) Uses sin 2θ = 2 sin θ cos θ (or the compound angle formula) to simplify"), ("A1*", f"(a) Complete proof: {rhs}"),
             ("M1", f"(b) Uses the identity: {rhs} {eq}"), ("dM1", f"(b) {mid}, applies the inverse function and finds θ in range"), ("A1", f"(b) θ = awrt {s:.1f}° only")),
          [pf, mid, f"θ = {s:.1f}°"], ["Not combining the fractions first", "Giving extra solutions outside the range", "Not using the identity"]))
    return out
U["Q12_U01"] = dict(type="trigonometry (identities and equations)", method="Common denominator, compound angle, double angle; then solve.", profile={"answer": "1 solution to 1 d.p."}, gen=q12, orig="2 cot 2θ; 103.3°")

# Q13 tank optimisation: cylinder + hemisphere, volume V
Q13P = (("water tank", 10), ("fuel tank", 4), ("grain silo", 15))
def q13a():
    out = []
    for item, V in Q13P:
        out.append(sh("new volume", f"[Figure 9: a {item} modelled as a hollow cylinder of radius r m and height h m, closed at one end, with a hemispherical shell of radius r m at the other end]\n\n[A sphere of radius r has volume (4/3)πr³ and surface area 4πr²]\n\nA manufacturer produces a {item}.\n\nThe {item} is modelled in the shape of a hollow circular cylinder closed at one end with a hemispherical shell at the other end as shown in Figure 9.\n\nThe walls of the {item} are assumed to have negligible thickness.\n\nThe cylinder has radius r metres and height h metres and the hemisphere has radius r metres.\n\nThe volume of the {item} is {V} m³.\n\n(a) Show that, according to the model, the surface area of the {item}, in m², is given by\n\n{2*V}/r + (5/3)πr²\n\n(4)", f"{2*V}/r + (5/3)πr²",
          ms(("B1", f"States or uses {V} = πr²h + (2/3)πr³"), ("M1", "Makes h (or πrh) the subject and substitutes into the surface area"), ("M1", "Surface area = πr² + 2πrh + 2πr²"), ("A1*", f"A = {2*V}/r + (5/3)πr² with no errors")),
          [f"πr²h = {V} − (2/3)πr³", "A = 3πr² + 2πrh", f"= {2*V}/r + (5/3)πr²"], ["Missing the flat end", "Using the full sphere surface area"], cw="Show that"))
    return out
def q13bc():
    out = []
    for item, V in Q13P:
        r = (3 * V / (5 * math.pi))**(1 / 3); A = 2 * V / r + 5 / 3 * math.pi * r * r; assert abs(A % 1 - 0.5) > 0.05
        out.append(sh("new volume", f"The surface area, A m², of a {item} of radius r m is modelled by\n\nA = {2*V}/r + (5/3)πr²\n\nThe manufacturer needs to minimise the surface area of the {item}.\n\n(b) Use calculus to find the radius of the {item} for which the surface area is a minimum.\n\n(4)\n\n(c) Calculate the minimum surface area of the {item}, giving your answer to the nearest integer.\n\n(2)",
          f"(b) r = {sg(r)} m; (c) {round(A)} m²",
          ms(("M1", "(b) Differentiates: dA/dr = −" + f"{2*V}r⁻² + (10/3)πr"), ("A1", "(b) Correct derivative"), ("M1", f"(b) Sets dA/dr = 0 and solves: r³ = {fs(F(3*V, 5))}/π".replace('(', '(')), ("A1", f"(b) r = awrt {sg(r)} m"), ("M1", "(c) Substitutes their r into A"), ("A1", f"(c) {round(A)} m²")),
          [f"dA/dr = −{2*V}/r² + (10/3)πr = 0", f"r³ = {3*V}/(5π)", f"r = {r:.4f}", f"A = {A:.3f}"], ["Not checking it is a minimum is fine here, but using a rounded r early changes A", "Differentiating 1/r as ln r"]))
    return out
U["Q13_U01"] = dict(type="modelling (surface area with a volume constraint)", method="Use the volume to eliminate h.", profile={"answer": "given"}, gen=q13a, orig="12/r + (5/3)πr²")
U["Q13_U02"] = dict(type="calculus (optimisation)", method="dA/dr = 0, solve; substitute.", profile={"answer": "3 s.f.; nearest integer"}, gen=q13bc, orig="r = 1.05; 17 m²")

# Q14 substitution integral and differential equation model
Q14P = ((5, F(1, 2), 10, 4, 20), (3, F(1, 4), 25, 1, 7), (6, F(1, 2), 30, 9, 30))   # a, p, m, h0, h1
def q14():
    out = []
    for a, p, m, h0, h1 in Q14P:
        H, Tt = sp.symbols('H T', positive=True)
        prim = -2 * a * sp.log(a - sp.sqrt(H)) - 2 * sp.sqrt(H); assert sp.simplify(sp.diff(prim, H) - 1 / (a - sp.sqrt(H))) == 0
        lhs = lambda hv: float(prim.subs(H, hv)); P1 = p + 1
        T = (float(m * P1) * (lhs(h1) - lhs(h0)))**(1 / float(P1)); assert h1 < a * a
        ps = dec(p); P1s = dec(P1)
        out.append(sh("new model", f"(a) Use the substitution u = {a} − √h to show that\n\n∫ dh/({a} − √h) = −{2*a} ln|{a} − √h| − 2√h + k\n\nwhere k is a constant\n\n(6)\n\nA team of scientists is studying a species of slow growing tree.\n\nThe rate of change in height of a tree in this species is modelled by the differential equation\n\ndh/dt = t^{ps}({a} − √h)/{m}\n\nwhere h is the height in metres and t is the time, measured in years, after the tree is planted.\n\n(b) Find, according to the model, the range in heights of trees in this species.\n\n(2)\n\nOne of these trees is {h0} metre{'s' if h0 != 1 else ''} high when it is first planted.\n\nAccording to the model,\n\n(c) calculate the time this tree would take to reach a height of {h1} metres, giving your answer to 3 significant figures.\n\n(7)",
          f"(a) shown; (b) 0 < h < {a*a}; (c) {sg(T)} years",
          ms(("B1", f"(a) dh/du = −2({a} − u) or dh = −2√h du"), ("M1", f"(a) Substitutes fully: ∫ −2({a} − u)/u du"), ("M1", f"(a) Splits: ∫ (−{2*a}/u + 2) du"), ("M1", "(a) Integrates to ±α ln u ± βu"), ("A1", f"(a) −{2*a} ln u + 2u"), ("A1*", f"(a) −{2*a} ln|{a} − √h| − 2√h + k (constant absorbed)"),
             ("M1", f"(b) Uses dh/dt ≥ 0 ⇒ {a} − √h ≥ 0"), ("A1", f"(b) 0 < h < {a*a} (or h ≤ {a*a})"),
             ("B1", f"(c) Separates: ∫ dh/({a} − √h) = ∫ t^{ps}/{m} dt"), ("M1", f"(c) Integrates the t side: t^{P1s}/({dec(m*P1)})"), ("A1", "(c) Correct equation with + c"), ("M1", f"(c) Uses t = 0, h = {h0} to find c"), ("dM1", f"(c) Substitutes h = {h1}"), ("M1", f"(c) Solves for t (power 1/{P1s})"), ("A1", f"(c) t = awrt {sg(T)} years")),
          [f"∫ dh/({a} − √h) = −{2*a}ln|{a} − √h| − 2√h", f"t^{P1s}/{dec(m*P1)} = F({h1}) − F({h0}) = {lhs(h1) - lhs(h0):.4f}", f"t = {T:.3f}"], ["Not substituting for dh", "Missing the constant from the initial condition", f"Range h > {a*a}"]))
    return out
U["Q14_U01"] = dict(type="integration and differential equations (substitution, modelling)", method="Substitution u = a − √h; separate variables; initial condition.", profile={"answer": "given; range; 3 s.f."}, gen=q14, orig="0 < h < 16; 75.2 years")
fixall(U)

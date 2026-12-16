"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2025 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2025_JUNE_3H"
U = {}; SKIP = {}
def sf(x, n): return float(f"{x:.{n}g}")

# Q01 frequency polygon
def q01():
    out = []
    for what, unit, w, freqs, ymax in (("time, t minutes, that 50 people waited", "Time (t minutes)", 5, [6, 14, 18, 9, 3], 20), ("mass, m kg, of 80 parcels", "Mass (m kg)", 4, [10, 22, 27, 15, 6], 30), ("height, h cm, of 45 plants", "Height (h cm)", 20, [4, 9, 17, 11, 4], 20)):
        pts = [(w * i + w / 2, f) for i, f in enumerate(freqs)]
        tbl = "\n".join(f"| {w*i} < x ≤ {w*(i+1)} | {f} |" for i, f in enumerate(freqs))
        out.append(sh("new data", f"The table shows information about the {what}.\n\n| Interval | Frequency |\n{tbl}\n\nDraw a frequency polygon for the information in the table.\n\n[Figure: blank axes]\n\n(Total for Question 1 is 2 marks)", "Points plotted at " + ", ".join(f"({x:g}, {f})" for x, f in pts) + " and joined with line segments",
          ms(("B2", "for correct plotting of all 5 points at midpoints and joining with line segments", "Ignore any histogram drawn; ignore any part outside the first and last point"),
             ("B1", "for correct plotting of all 5 points at midpoints joined with a curve or missing/no line segments, or a polygon with one point incorrect, or with first and last points joined, or all 5 points at correct heights consistent within intervals and joined with line segments")),
          ["Find each midpoint", "Plot (midpoint, frequency)", "Join with straight lines (do not close)"], [],
          figures=[{"type": "blank_grid", "x_axis": {"label": unit, "min": 0, "max": 5 * w, "major_step": w}, "y_axis": {"label": "Frequency", "min": 0, "max": ymax, "major_step": 5}}]))
    return out
U["Q01_U01"] = dict(type="statistics (frequency polygons)", method="Plot frequencies at midpoints, join with straight lines.", profile={"answer": "drawing"}, gen=q01, orig="drawn")

# Q02 rearranging mistake; factorise
def q02a():
    out = []
    for name, d, c, sgn in (("Asha", 4, 3, "−"), ("Tom", 2, 7, "+"), ("Lena", 5, 2, "−")):
        inv = "+" if sgn == "−" else "−"
        out.append(sh("new formula", f"{name} is trying to make m the subject of  p = m/{d} {sgn} {c}\n\nHere is the working.\n\np {inv} {c} = m/{d}\n{d} × p {inv} {c} = m\nm = {d}p {inv} {c}\n\nThe answer is wrong.\n\n(a) What mistake has {name} made?\n\n(1)", f"Only the p was multiplied by {d}; the {c} should also be multiplied by {d} (m = {d}(p {inv} {c}) = {d}p {inv} {d*c})",
          ms(("C1", "for identifying the mistake", f"Acceptable: {inv}{c} should be multiplied by {d}; should have put brackets round p {inv} {c}; the answer should be m = {d}p {inv} {d*c}; only multiplied the p by {d}", "Not acceptable: should have multiplied everything; only multiplied one side; needs to get rid of the fraction")),
          ["Second line must be m = {0}(p {1} {2})".format(d, inv, c)], [], cw="What mistake"))
    return out
def q02b():
    out = []; x, y = sp.symbols("x y")
    for e, ans in ((3*x**2*y**3 + 9*x*y**2, "3xy²(xy + 3)"), (5*x**4*y**2 - 15*x**2*y, "5x²y(x²y − 3)"), (6*x*y**3 + 8*x**2*y, "2xy(3y² + 4x)")):
        f = sp.factor(e); g = sp.gcd(sp.Poly(e).terms()[0][1], 1)
        es = str(e).replace("**4", "⁴").replace("**3", "³").replace("**2", "²").replace("*", "").replace(" - ", " − ")
        assert sp.expand(f) == e
        out.append(sh("new expression", f"(b) Factorise fully  {es}\n\n(2)", ans,
          ms(("B2", f"for {ans} oe"), ("B1", "for a correct partial factorisation with at least two factors taken out, or the correct HCF outside a bracket with one term correct inside")),
          ["Find the HCF of the numbers and of each letter", f"HCF = {ans.split('(')[0]}", "Divide each term by the HCF"], []))
    return out
U["Q02_U01"] = dict(type="algebra (rearranging formulae)", method="Spot that the constant was not multiplied.", profile={"answer": "explanation"}, gen=q02a, orig="−5 not multiplied by 3")
U["Q02_U02"] = dict(type="algebra (factorising)", method="Take out the highest common factor.", profile={"answer": "factorised expression"}, gen=q02b, orig="2xy(x² + 2y)")

# Q03 percentage profit
def q03():
    out = []
    for name, cost, n, per, price, item in (("Sam", 30, 120, 4, F(3, 2), "apples"), ("Jo", 40, 150, 3, 1, "lemons"), ("Kai", 50, 160, 8, F(7, 2), "bananas")):
        bags = n // per; price = F(price); sp_ = bags * price; pct = (sp_ - cost) / cost * 100; assert pct.denominator == 1 and pct != 60
        out.append(sh("new amounts", f"{name} pays £{cost} for {n} {item}.\n\n{name} puts the {item} into bags.\nThey put {per} {item} into each bag.\n\n{name} sells all the bags of {item} for £{float(price):.2f} each bag.\n\nWork out {name}'s percentage profit.\n\n(Total for Question 3 is 3 marks)", f"{pct}%",
          ms(("P1", f"for process to find selling price of {n} {item} or number of bags, eg {n} ÷ {per} (= {bags})"),
             ("P1", f"(dep) for start to a process to find percentage profit, eg (\"{dec(sp_)}\" − {cost}) ÷ {cost} or \"{dec(sp_)}\" ÷ {cost} × 100 (= {dec(sp_/cost*100)})"), ("A1", "cao")),
          [f"Bags = {bags}", f"Income = {bags} × £{float(price):.2f} = £{dec(sp_)}", f"Profit = £{dec(sp_-cost)}", f"{dec(sp_-cost)} ÷ {cost} × 100 = {pct}%"], []))
    return out
U["Q03_U01"] = dict(type="maths calculation (percentage profit)", method="Income − cost, divide by cost.", profile={"givens": "whole numbers and money", "answer": "whole-number percentage"}, gen=q03, orig="60")

# Q04 best value with conversions (two-way; flipped)
def q04():
    out = []
    for lk, lp, nl, nd, rate in ((3, 5.40, 4, 4.50, 1.20), (2.5, 4.20, 6, 5.20, 1.20), (1.5, 2.85, 3, 3.00, 1.20)):
        lon = lp * rate / (lk * 2.2); ny = nd / nl; best = "London" if lon < ny else "New York"
        out.append(sh(f"new prices; answer {best}", f"In London, {dec(lk)} kg of carrots cost £{lp:.2f}\nIn New York, {nl} lbs of carrots cost {nd:.2f} US dollars.\n\n£1 = {rate:.2f} US dollars\n1 kg = 2.2 lbs\n\nIn which city are carrots better value for money, London or New York?\nYou must show how you get your answer.\n\n(Total for Question 4 is 4 marks)", f"{best} (London ${lon:.3f}/lb, New York ${ny:.3f}/lb)",
          ms(("P1", f"for a conversion between kg and lbs, eg {dec(lk)} × 2.2 (= {dec(lk*2.2)}) or {nl} ÷ 2.2 (= {nl/2.2:.2f}...)"),
             ("P1", f"for a conversion between pounds and US dollars, eg {lp:.2f} × {rate} (= {lp*rate:.2f}) or {nd:.2f} ÷ {rate} (= {nd/rate:.2f}...)"),
             ("P1", f"for a process to find figures to compare, eg \"{lp*rate:.2f}\" ÷ \"{dec(lk*2.2)}\" (= {lon:.3f}...) and {nd:.2f} ÷ {nl} (= {ny:.3f}...)", "Condone the incorrect assignment of units for all 3 P marks"),
             ("C1", f"for {best} with correct comparable figures, eg {lon:.2f} and {ny:.2f}")),
          ["Convert to the same units (lbs) and currency (dollars)", f"London ${lon:.3f} per lb, New York ${ny:.3f} per lb", f"Lower cost per lb is better value: {best}"], []))
    assert len({o["answer"].split()[0] for o in out}) == 2
    return out
U["Q04_U01"] = dict(type="maths reasoning (best value, unit conversions)", method="Convert units and currency, compare cost per unit.", profile={"givens": "money to 2 d.p., 1 d.p. masses", "answer": "city with comparable figures"}, gen=q04, orig="New York")

# Q05 error interval
def q05():
    out = []
    for name, v, how, h in (("Leon", "15.4", "to 1 decimal place", F(1, 20)), ("Bea", "7.1", "to 1 decimal place", F(1, 20)), ("Ravi", "140.6", "to 1 decimal place", F(1, 20))):
        lo, hi = F(v) - h, F(v) + h
        out.append(sh("new value (same 1 d.p. rounding)", f"{name} rounds a number, n, {how}.\nThe result is {v}\n\nComplete the error interval for n.\n\n.......... ≤ n < ..........\n\n(Total for Question 5 is 2 marks)", f"{dec(lo)} ≤ n < {dec(hi)}",
          ms(("B1", f"for {dec(lo)} in the correct position"), ("B1", f"for {dec(hi)} in the correct position", f"Accept {dec(hi)}…recurring 9s eg {dec(hi - h/50)}…")),
          [f"Half the unit = {dec(h)}", f"Lower {dec(lo)}, upper {dec(hi)}"], []))
    return out
U["Q05_U01"] = dict(type="maths calculation (error intervals)", method="± half the degree of accuracy.", profile={"answer": "decimal bounds"}, gen=q05, orig="23.75 ≤ n < 23.85")

# Q06 speed
def q06():
    out = []
    for h, m, d, frm, to, veh in ((3, 36, 2052, "Bristol", "Faro", "plane"), (1, 48, 1215, "Leeds", "Nice", "plane"), (2, 12, 1914, "Glasgow", "Rome", "plane")):
        t = F(h) + F(m, 60); s = F(d) / t; assert s.denominator == 1 and s != 630 and not is_int(t)
        out.append(sh("new time and distance", f"A {veh} takes {h} hour{'s' if h>1 else ''} {m} minutes to fly from {frm} to {to}.\nThe {veh} flies a distance of {d} kilometres.\n\nWork out the average speed of the {veh}.\nGive your answer in kilometres per hour.\n\n(Total for Question 6 is 3 marks)", f"{s} km/h",
          ms(("M1", f"for converting time, eg {m} minutes = {m}/60 (= {dec(F(m,60))} hours) or {h} hours {m} minutes = {h*60+m} minutes, OR for using distance ÷ time", f"{dec(t)} implies M1"),
             ("M1", f"for a complete method, eg {d} ÷ {dec(t)} or {d} ÷ {h*60+m} × 60"), ("A1", "cao")),
          [f"{h} h {m} min = {dec(t)} h", f"{d} ÷ {dec(t)} = {s}"], []))
    return out
U["Q06_U01"] = dict(type="maths calculation (speed, time conversion)", method="Convert minutes to decimal hours, distance ÷ time.", profile={"givens": "hours and minutes, 4-digit km", "answer": "whole number"}, gen=q06, orig="630")

# Q07 extend a line by a fraction
def q07():
    out = []
    for A, B, fr in (((1, 3), (7, 8), F(1, 2)), ((-3, 1), (5, 6), F(1, 2)), ((1, 1), (5, 4), F(3, 2))):
        C = (B[0] + fr * (B[0] - A[0]), B[1] + fr * (B[1] - A[1])); assert C != (11, F(29, 2))
        out.append(sh("new points" + (" and fraction" if fr != F(1, 2) else ""), f"ABC is a straight line.\n\n[Figure: A, B, C on a line, C beyond B]\n\nPoint A has coordinates {A}\nPoint B has coordinates {B}\n\nBC = {fs(fr)} AB\n\nFind the coordinates of point C.\n\n(Total for Question 7 is 3 marks)", f"({dec(C[0])}, {dec(C[1])})",
          ms(("P1", f"for process to work with coordinates, eg {B[0]} − {A[0]} (= {B[0]-A[0]}) or {B[1]} − {A[1]} (= {B[1]-A[1]})"),
             ("P1", f"for process to use proportion, eg \"{B[0]-A[0]}\" × {fs(fr)} (= {dec(fr*(B[0]-A[0]))}) or \"{B[1]-A[1]}\" × {fs(fr)} (= {dec(fr*(B[1]-A[1]))})", f"or ({dec(C[0])}, a) or (b, {dec(C[1])})"),
             ("A1", f"for ({dec(C[0])}, {dec(C[1])})", f"Award P2 for ({dec(C[1])}, {dec(C[0])})")),
          [f"AB step: ({B[0]-A[0]}, {B[1]-A[1]})", f"BC = {fs(fr)} of that: ({dec(fr*(B[0]-A[0]))}, {dec(fr*(B[1]-A[1]))})", f"C = ({dec(C[0])}, {dec(C[1])})"], [],
          figures=[{"type": "coordinate_sketch", "points": {"A": list(A), "B": list(B)}, "line": "through A and B, extended beyond B to C"}]))
    return out
U["Q07_U01"] = dict(type="algebra (coordinates and ratio)", method="Find the step from A to B, scale it, add to B.", profile={"givens": "integer coordinates", "answer": "coordinates incl. .5"}, gen=q07, orig="(11, 14.5)")

# Q08 trapezium perimeter
def q08():
    out = []
    for ab, ad, area in ((10, 6, 78), (9, 12, 150), (14, 5, 90)):
        cd = F(2 * area, ad) - ab; assert is_int(cd) and cd > ab
        bc = math.sqrt(ad**2 + (cd - ab)**2); assert not float(bc).is_integer()
        per = ab + ad + float(cd) + bc; ans = sf(per, 3); assert ans != 44.9
        out.append(sh("new dimensions and area", f"The diagram shows trapezium ABCD.\n\n[Figure: trapezium, right angles at A and D]\n\nAB = {ab} cm\nAD = {ad} cm\n\nThe trapezium has an area of {area} cm²\n\nWork out the perimeter of the trapezium.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 8 is 5 marks)", f"{ans:g}",
          ms(("P1", f"for process to find an expression for the area of the trapezium, eg ½({ab} + CD) × {ad} or for the area of the triangle, eg {area} − {ab} × {ad} (= {area-ab*ad})"),
             ("P1", f"for forming an equation and isolating terms in the unknown length, eg {ad//2 if ad%2==0 else F(ad,2)}CD = {area} − {F(ab*ad,2)} or CD = {cd} or x = {cd-ab}", f"x is the length of the line from C to where the perpendicular from B meets CD"),
             ("P1", f"for start of process to find BC, eg {ad}² + \"{cd-ab}\"²"),
             ("P1", f"for √({ad}² + \"{cd-ab}\"²) (= {bc:.3f}...)"),
             ("A1", f"for answer in the range {ans:g} to {ans+0.05:g}" if False else (f"for answer in the range {ans:g} to {ans+0.05:.2f}" if per >= ans else f"for answer in the range {math.floor(per*100)/100:.2f} to {ans:g}"))),
          [f"CD = {cd}", f"BC = √({ad}² + {cd-ab}²) = {bc:.3f}", f"Perimeter = {ab} + {ad} + {cd} + {bc:.3f} = {per:.3f} → {ans:g}"], [],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "points": {"A": [0, 0], "B": [ab, 0], "C": [float(cd), ad], "D": [0, ad]}, "right_angle_at": ["A", "D"], "length_labels": {"AB": f"{ab} cm", "AD": f"{ad} cm"}}]))
    return out
U["Q08_U01"] = dict(type="geometry with a diagram (area and Pythagoras)", method="Area formula → CD, Pythagoras → BC, add sides.", profile={"givens": "integer lengths and area", "answer": "3 s.f."}, gen=q08, orig="44.9")

# Q09 standard form
def q09a():
    return [sh("new number", f"(a) Write {m} × 10{sp.pretty(e) if False else ''}^{e} as an ordinary number.\n\n(1)".replace(f"^{e}", "⁰¹²³⁴⁵⁶⁷⁸⁹"[e] if e < 10 else f"^{e}"), str(int(F(m) * 10**e)), ms(("B1", "cao")), [f"Move the decimal point {e} places right"], [])
            for m, e in (("4.08", 5), ("9.1", 7), ("2.604", 6))]
def q09b():
    out = []
    for v, m, e in (("0.0072", "7.2", -3), ("0.00403", "4.03", -3), ("0.61", "6.1", -1)):
        assert F(m) * F(10)**e == F(v)
        out.append(sh("new number", f"(b) Write {v} in standard form.\n\n(1)", f"{m} × 10^{e}", ms(("B1", "cao")), ["Number between 1 and 10, negative power"], []))
    return out
U["Q09_U01"] = dict(type="maths calculation (standard form)", method="Positive power: ordinary number.", profile={"answer": "integer"}, gen=q09a, orig="5730000")
U["Q09_U02"] = dict(type="maths calculation (standard form)", method="Small number to standard form.", profile={"answer": "standard form, negative power"}, gen=q09b, orig="3.5 × 10^-2")

# Q10 calculator
def q10():
    out = []; r = math.radians
    for a, f1, ang1, b, ang2 in ((2.3, "sin", 40, 25.1, 80), (1.6, "cos", 25, 11.8, 82), (2.1, "sin", 55, 30.6, 87)):
        num = (a**3 * getattr(math, f1)(r(ang1)))**2; den = (b - math.tan(r(ang2)))**(1/3); v = num / den; ans = sf(v, 3)
        assert b - math.tan(r(ang2)) > 0 and ans != 12.6
        out.append(sh("new numbers", f"Use your calculator to work out  ({a}³ × {f1} {ang1}°)² ÷ ∛({b} − tan {ang2}°)\n\nGive your answer correct to 3 significant figures.\n\n(Total for Question 10 is 2 marks)", f"{ans:g}",
          ms(("M1", f"for partial evaluation, eg {num:.4f}... or ∛{b - math.tan(r(ang2)):.4f}... or {den:.4f}..."), ("A1", f"for answer in the range {math.floor(v*1000)/1000:g} to {ans:g}" if ans >= v else f"for answer in the range {ans:g} to {math.floor(v*1000)/1000:g}", f"{v:.8f}")),
          [f"Numerator = {num:.5f}", f"Denominator = {den:.5f}", f"= {v:.5f} → {ans:g}"], []))
    return out
U["Q10_U01"] = dict(type="maths calculation (calculator use)", method="Evaluate numerator and denominator, round to 3 s.f.", profile={"answer": "3 s.f."}, gen=q10, orig="12.6")

# Q11 indices
def q11a():
    out = []
    for b, p, q, r_ in ((5, 9, 4, 12), (2, 15, 6, 12), (7, 3, 10, 2)):
        n = r_ - p + q; assert n != 2 and n > 0  # original answer is a positive integer
        out.append(sh("new base and powers" + (" (negative answer)" if n < 0 else ""), f"{b}ⁿ × {b}^{p} ÷ {b}^{q} = {b}^{r_}\n\n(a) Find the value of n.\n\n(2)", str(n),
          ms(("M1", f"for a correct start using one rule of indices, eg {b}ⁿ × {b}^{p-q} = {b}^{r_}, or n + {p} − {q} = {r_}"), ("A1", "cao", f"SCB1 for an answer of {b}^{n} if M0 scored")),
          [f"n + {p} − {q} = {r_}", f"n = {n}"], []))
    return out
def q11b():
    out = []
    for c, e, fr in ((27, 9, F(2, 3)), (16, 8, F(3, 4)), (125, 6, F(4, 3))):
        a = round(c ** float(fr)); assert F(a) ** fr.denominator == F(c) ** fr.numerator; b = e * fr; assert is_int(b) and (a, b) != (16, 8)
        out.append(sh("new expression", f"(b) Write ({c}m^{e})^({fs(fr)}) in the form amᵇ where a and b are integers.\n\n(2)", f"{a}m^{b}",
          ms(("M1", f"for an intention to find the {['', '', 'square', 'cube', 'fourth'][fr.denominator]} root and the power {fr.numerator}, eg ({round(c ** (1/fr.denominator))}m^{e//fr.denominator})^{fr.numerator}, or am^{b} with a ≠ {a} or {a}m^k with k ≠ {b}"), ("A1", "cao")),
          [f"{c}^({fs(fr)}) = {a}", f"m^({e} × {fs(fr)}) = m^{b}"], []))
    return out
U["Q11_U01"] = dict(type="algebra (index laws)", method="Add/subtract powers with the same base.", profile={"answer": "integer"}, gen=q11a, orig="2")
U["Q11_U02"] = dict(type="algebra (fractional indices)", method="Root then power for both number and letter.", profile={"answer": "am^b integers"}, gen=q11b, orig="16m^8")

# Q12 reverse percentages
def q12a():
    out = []
    for item, pct, up, after, claim_before, correct in (("bike", 20, True, 360, 288, False), ("laptop", 10, True, 550, 500, True), ("sofa", 15, False, 340, 391, False)):
        orig = F(after) / (1 + F(pct if up else -pct, 100)); assert orig.denominator == 1 and (orig == claim_before) == correct
        how = f"{pct}% of £{after} is £{after*pct//100}" if not correct else f"£{after} ÷ {dec(1+F(pct,100))} = £{claim_before}"
        out.append(sh("flipped: Yes" if correct else "new numbers, answer No", f"The price of a {item} is {'increased' if up else 'decreased'} by {pct}%\n\nAfter the {'increase' if up else 'decrease'}, the price of the {item} is £{after}\n\nJim says,\n\"{how} so the price of the {item} before the {'increase' if up else 'decrease'} was £{claim_before}\"\n\n(a) Is Jim correct?\nExplain your answer.\n\n(1)",
          (f"Yes: £{after} is {100+pct}% of the original, so the original is £{after} ÷ {dec(1+F(pct,100))} = £{orig}" if correct else f"No: £{after} is {100+pct if up else 100-pct}% of the original, not 100%; the original was £{orig}"),
          ms(("C1", ("Yes with reason, eg 110% is £550 so 100% is £500" if correct else f"No with reason, eg it's {pct}% of the original price not of £{after}; the original price is £{orig}; should have divided by {dec(1+F(pct if up else -pct,100))}"), "Not acceptable: Jim is correct / Yes … (when wrong); vague statements with no reference to the original price")),
          [f"After = original × {dec(1+F(pct if up else -pct,100))}", f"Original = £{orig}"], [], cw="Explain"))
    return out
def q12b():
    out = []
    for n1, d1, n2, d2, dec_ in ((40, "fewer", 50, "more", 135), (20, "more", 30, "fewer", 168), (25, "fewer", 60, "more", 216)):
        m1 = 1 + F(n1 if d1 == "more" else -n1, 100); m2 = 1 + F(n2 if d2 == "more" else -n2, 100)
        oct_ = F(dec_) / (m1 * m2); nov = F(dec_) / m2; assert oct_.denominator == 1 and nov.denominator == 1 and oct_ != 160
        out.append(sh("new percentages", f"Tina sells bikes.\n\nIn November, Tina sold {n1}% {d1} bikes than she sold in October.\nIn December, Tina sold {n2}% {d2} bikes than she sold in November.\n\nIn December, Tina sold {dec_} bikes.\n\n(b) How many bikes did Tina sell in October?\n\n(3)", str(oct_),
          ms(("P1", f"for process to find the number sold in November, eg {dec_} ÷ {dec(m2)} (= {nov}), or {dec(m1)} × {dec(m2)} (= {dec(m1*m2)})"),
             ("P1", f"for a process to find the number sold in October, eg \"{nov}\" ÷ {dec(m1)} or {dec_} ÷ \"{dec(m1*m2)}\""), ("A1", "cao")),
          [f"November = {dec_} ÷ {dec(m2)} = {nov}", f"October = {nov} ÷ {dec(m1)} = {oct_}"], []))
    return out
U["Q12_U01"] = dict(type="maths reasoning (reverse percentages)", method="Decide if the claim divides by the right multiplier.", profile={"answer": "Yes/No with reason"}, gen=q12a, orig="No")
U["Q12_U02"] = dict(type="maths calculation (reverse percentages)", method="Divide by each multiplier in turn.", profile={"answer": "integer"}, gen=q12b, orig="160")

# Q13 graph matching (same 8 graphs)
GR = "A: decreasing exponential through (0, 1)\nB: ∩-shaped quadratic, maximum on the positive y-axis\nC: reciprocal, branches in 1st and 3rd quadrants\nD: ∪-shaped quadratic, minimum on the negative y-axis\nE: y = x³ shape through O\nF: cubic with a maximum left of O and a minimum right of O, three x-intercepts\nG: reciprocal, branches in 2nd and 4th quadrants\nH: increasing exponential through (0, 1)"
def q13():
    out = []
    for eqs in ((("y = x² − 4", "D"), ("y = −3/x", "G"), ("y = x³ − 4x", "F"), ("y = 2⁻ˣ", "A")),
                (("y = 4/x", "C"), ("y = 6 − x²", "B"), ("y = x³", "E"), ("y = x² − 3", "D")),
                (("y = 2ˣ", "H"), ("y = x³ − x", "F"), ("y = 7 − x²", "B"), ("y = −1/x", "G"))):
        ans = " ".join(l for _, l in eqs); assert ans != "E C B H"
        out.append(sh("new set of equations", "Here are some graphs.\n\n[Figure: 8 sketch graphs A–H]\n\nEach equation in the table is the equation of one of the graphs.\n\nComplete the table.\n\n| Equation | Letter of graph |\n" + "\n".join(f"| {e} | |" for e, _ in eqs) + "\n\n(Total for Question 13 is 3 marks)", ans,
          ms(("B3", "for a fully correct table"), ("B2", "for 3 correct"), ("B1", "for 2 correct")), ["Match by shape: quadratic, cubic, reciprocal, exponential", "Use intercepts and sign"], [],
          figures=[{"type": "graph_set", "graphs": GR}]))
    return out
U["Q13_U01"] = dict(type="algebra (recognising graphs)", method="Match equation type to shape.", profile={"answer": "letters"}, gen=q13, orig="E C B H")

# Q14 area of triangle with sine
def q14():
    out = []
    for b, c, A in ((7.4, 10.6, 48), (12.5, 6.8, 112), (5.9, 9.1, 63)):
        a_ = 0.5 * b * c * math.sin(math.radians(A)); ans = sf(a_, 3); assert ans != 23.3
        out.append(sh("new sides and angle" + (" (obtuse)" if A > 90 else ""), f"Here is triangle ABC.\n\n[Figure: triangle ABC]\n\nAB = {b} cm, AC = {c} cm, angle BAC = {A}°\n\nCalculate the area of triangle ABC.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 14 is 2 marks)", f"{ans:g}",
          ms(("M1", f"for a complete method, eg ½ × {b} × {c} × sin {A}"), ("A1", f"for answer in range {ans:g} to {a_:.2f}" if ans <= a_ else f"for answer in range {a_:.2f} to {ans:g}")),
          [f"½ × {b} × {c} × sin {A}° = {a_:.4f}", f"→ {ans:g} cm²"], [],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "length_labels": {"AB": f"{b} cm", "AC": f"{c} cm"}, "angle_labels": {"A": f"{A}°"}}]))
    return out
U["Q14_U01"] = dict(type="geometry with a diagram (area with sine)", method="½ab sin C with the included angle.", profile={"givens": "1 d.p. sides, integer angle", "answer": "3 s.f."}, gen=q14, orig="23.3")

# Q15 at least two (with replacement)
def q15():
    out = []
    for n1, c1, n2, c2, want in ((3, "green", 2, "yellow", "green"), (8, "black", 2, "white", "black"), (7, "blue", 3, "red", "red")):
        tot = n1 + n2; p = F(n1 if want == c1 else n2, tot); q = 1 - p
        res = p**3 + 3 * p**2 * q; assert res != F(98, 125)
        other = c2 if want == c1 else c1
        out.append(sh("new counts and colour" + (" (minority colour)" if p < F(1, 2) else ""), f"There are only {n1} {c1} pens and {n2} {c2} pens in a box.\n\nRaja takes at random one of the pens.\nHe notes the colour of the pen and puts the pen back into the box.\n\nRaja does this two more times.\n\nShow that the probability that Raja takes at least two {want} pens is {fs(res)}\n\n(Total for Question 15 is 4 marks)", "Shown",
          ms(("M1", f"for one correct product, eg {fs(p)} × {fs(p)} × {fs(p)} (= {fs(p**3)}) or {fs(p)} × {fs(p)} × {fs(q)} (= {fs(p*p*q)})", "Condone sampling without replacement for the first method mark only"),
             ("M1", f"for {fs(p)} × {fs(p)} × {fs(p)} and {fs(p)} × {fs(p)} × {fs(q)} oe"),
             ("M1", f"for {fs(p)}³ and 3 × {fs(p)}² × {fs(q)} oe"),
             ("C1", f"for a complete method and chain of reasoning leading to {fs(res)}, eg {fs(p**3)} + 3 × {fs(p*p*q)} = {fs(res)}")),
          [f"P({want}) = {fs(p)}, P({other}) = {fs(q)}", f"P(3 {want}) = {fs(p**3)}", f"P(exactly 2) = 3 × {fs(p*p*q)} = {fs(3*p*p*q)}", f"Total = {fs(res)}"], [], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="statistics (combined events, show that)", method="P(all three) + 3 × P(exactly two), with replacement.", profile={"answer": "given fraction"}, gen=q15, orig="98/125")

# Q16 cone on cylinder
def q16():
    out = []
    for r, m, H in ((6, 3, 4), (5, 6, 3), (3, 9, 3)):
        V = r * r * H * (1 + F(m, 3)); cone = m * H; assert V.denominator == 1 and cone != 15
        word = {3: "three", 6: "six", 9: "nine"}[m]
        out.append(sh("new radius, ratio and volume", f"The diagram shows a solid shape made from a cylinder and a cone.\n\n[Figure: cone on top of cylinder; formula box Volume of cone = ⅓πr²h]\n\nThe cone has a base radius of {r} cm.\nThe cylinder has a radius of {r} cm.\n\nThe vertical height of the cone is {word} times the height of the cylinder.\n\nThe volume of the solid shape is {V}π cm³\n\nWork out the vertical height of the cone.\nYou must show all your working.\n\n(Total for Question 16 is 4 marks)", f"{cone} cm",
          ms(("P1", f"for process to find volume of cylinder or cone, eg π × {r}² × H or ⅓ × π × {r}² × {m}H oe"),
             ("P1", f"(dep P1) for setting up an equation in one variable, eg π × {r}² × H + ⅓ × π × {r}² × {m}H = {V}π"),
             ("P1", f"(dep P2) for process to solve for h or H, eg H = {V}π ÷ ({r*r}π + {r*r*m//3 if (r*r*m)%3==0 else fs(F(r*r*m,3))}π) (= {H})"),
             ("A1", "cao", "Award 0 marks for a correct answer with no (or incorrect) supportive working")),
          [f"Cylinder: {r*r}πH", f"Cone: ⅓π × {r}² × {m}H = {fs(F(r*r*m,3))}πH", f"{fs(r*r*(1+F(m,3)))}πH = {V}π → H = {H}", f"Cone height = {cone}"], []))
    return out
U["Q16_U01"] = dict(type="geometry (volume of composite solids)", method="Write both volumes in one variable, solve.", profile={"answer": "integer"}, gen=q16, orig="15")

# Q17 algebraic fractions (x² cancels)
def q17():
    out = []; x = sp.symbols("x")
    for p, a, b in ((4, 9, 5), (5, 8, 3), (2, 7, 5)):
        assert a - b == p
        sol = sp.solve(sp.Eq(a*x/(p*x - 1) - b*x/(p*x + 1), 1), x); assert len(sol) == 1; s = F(str(sol[0]))
        assert s != F(-1, 7) and not terminates(s)
        out.append(sh("new coefficients", f"Solve  {a}x/({p}x − 1) − {b}x/({p}x + 1) = 1\n\n(Total for Question 17 is 3 marks)", fs(s),
          ms(("M1", f"for using a common denominator, eg ({a}x({p}x + 1) − {b}x({p}x − 1))/(({p}x − 1)({p}x + 1)) (= 1), or for removing the fraction, eg {a}x({p}x + 1) − {b}x({p}x − 1) = ({p}x − 1)({p}x + 1)", "Allow one error in total in all the expansions"),
             ("M1", f"for correct methods to remove all fractions and expand the brackets, eg {a*p}x² + {a}x − {b*p}x² + {b}x = {p*p}x² − 1"),
             ("A1", f"for {fs(s)} oe", f"Allow {float(s):.3f}... for {fs(s)}")),
          [f"{a}x({p}x + 1) − {b}x({p}x − 1) = {p*p}x² − 1", f"{p*p}x² + {a+b}x = {p*p}x² − 1", f"x = {fs(s)}"], []))
    return out
U["Q17_U01"] = dict(type="algebra (equations with algebraic fractions)", method="Common denominator, expand, x² terms cancel.", profile={"answer": "negative unit fraction"}, gen=q17, orig="-1/7")

# Q18 Venn diagram
Q18P = (("Ola", 80, ("football", "F"), ("rugby", "R"), ("cricket", "K"), "sports", 18, 12, 9, 6, 14, 8, 7),
        ("Ben", 120, ("apples", "A"), ("bananas", "B"), ("cherries", "C"), "fruits", 25, 10, 14, 9, 20, 12, 8),
        ("Zoe", 150, ("drama", "D"), ("music", "M"), ("art", "A"), "clubs", 30, 18, 16, 11, 27, 20, 9))
def q18_data(i):
    name, N, s1, s2, s3, kind, all3, s13n2, s12o, s23o, s1o, s3o, s2o = Q18P[i]
    none = N - (all3 + s13n2 + s12o + s23o + s1o + s3o + s2o); assert none > 0
    S1 = s1o + s12o + all3 + s13n2; S3 = s3o + s13n2 + all3 + s23o
    stem = (f"{name} asked {N} people if they like {s1[0]} ({s1[1]}) or {s2[0]} ({s2[1]}) or {s3[0]} ({s3[1]}).\n\n"
            f"{all3} people like all three.\n{s13n2} people like {s1[0]} and {s3[0]} but not {s2[0]}.\n{s12o + all3} people like {s1[0]} and {s2[0]}.\n{s23o + all3} people like {s2[0]} and {s3[0]}.\n{S1} people like {s1[0]}.\n{S3} people like {s3[0]}.\n{s2o} people like only {s2[0]}.\n\n")
    return name, N, s1, s2, s3, all3, s13n2, s12o, s23o, s1o, s3o, s2o, none, S1, S3, stem
def q18a():
    out = []
    for i in range(3):
        name, N, s1, s2, s3, all3, s13n2, s12o, s23o, s1o, s3o, s2o, none, S1, S3, stem = q18_data(i)
        out.append(sh("new context and numbers", stem + "(a) Complete the Venn diagram for this information.\n\n[Figure: three-set Venn diagram]\n\n(4)",
          f"{s1[1]} only {s1o}, {s2[1]} only {s2o}, {s3[1]} only {s3o}, {s1[1]}∩{s2[1]} only {s12o}, {s2[1]}∩{s3[1]} only {s23o}, {s1[1]}∩{s3[1]} only {s13n2}, all three {all3}, outside {none}",
          ms(("C4", "fully correct Venn diagram"), ("C3", "6 or 7 of the 8 regions correct"), ("C2", "4 or 5 of the 8 regions correct"), ("C1", "2 or 3 of the 8 regions correct")),
          [f"Place {all3}, {s13n2}, {s2o} first", f"{s1[1]}∩{s2[1]} only = {s12o+all3} − {all3}", f"{s1[1]} only = {S1} − {all3} − {s13n2} − {s12o}", f"Outside = {N} − total inside = {none}"], [],
          figures=[{"type": "venn3", "sets": [s1[1], s2[1], s3[1]]}]))
    return out
def q18b():
    out = []
    for i in range(3):
        name, N, s1, s2, s3, all3, s13n2, s12o, s23o, s1o, s3o, s2o, none, S1, S3, stem = q18_data(i)
        p = F(all3 + s13n2, S1); assert p != F(47, 67)
        out.append(sh("same as (a)", stem + f"One of the people is chosen at random.\n\nGiven that this person likes {s1[0]},\n\n(b) find the probability that this person also likes {s3[0]}.\n\n(2)", f"{all3+s13n2}/{S1}",
          ms(("M1", f"for {all3+s13n2}/b where b > {all3+s13n2} or a/{S1} where 0 < a < {S1}"), ("A1", f"for {all3+s13n2}/{S1} oe")),
          [f"Restrict to {s1[0]}: {S1}", f"Also {s3[0]}: {all3} + {s13n2} = {all3+s13n2}"], []))
    return out
U["Q18_U01"] = dict(type="statistics (Venn diagrams)", method="Fill from the centre out, subtract overlaps.", profile={"answer": "integers"}, gen=q18a, orig="9, 11, 5, 32, 15, 7, 4, 17")
U["Q18_U02"] = dict(type="statistics (conditional probability)", method="Restrict the sample space to the given set.", profile={"answer": "fraction"}, gen=q18b, orig="47/67")

# Q19 bounds
def q19():
    out = []
    for H, t, tsf, thing in (("8.6", "0.12", 2, "sheets of card"), ("12.3", "0.21", 2, "sheets of paper"), ("5.9", "0.094", 2, "sheets of foil")):
        Hu = F(H) * 10 + F(1, 2); tl = F(t) - F(1, 2) * F(10) ** (int(math.floor(math.log10(float(t)))) - tsf + 1)
        ub = Hu / tl; ans = math.floor(ub); assert ans != 633
        out.append(sh("new measurements", f"There are some {thing} in a pile.\n\nThe height of the pile is {H} cm, correct to the nearest mm.\nThe thickness of each sheet is {t} mm, correct to 2 significant figures.\n\nCalculate the upper bound for the number of sheets in the pile.\nYou must show all your working.\n\n(Total for Question 19 is 3 marks)", str(ans),
          ms(("B1", f"for stating any correct bound, eg {dec(Hu/10)} or {dec(Hu)} or {dec(tl)} or {dec(F(t)*2-tl)}"),
             ("P1", f"for process to find the upper bound, eg {dec(Hu)} ÷ {dec(tl)}"),
             ("A1", f"(dep on all previous marks) for an answer of {ans} or {ub:.2f}... clearly coming from working with correct values")),
          [f"UB height = {dec(Hu)} mm", f"LB thickness = {dec(tl)} mm", f"{dec(Hu)} ÷ {dec(tl)} = {float(ub):.2f} → {ans} whole sheets"], []))
    return out
U["Q19_U01"] = dict(type="maths calculation (bounds)", method="Upper ÷ lower with matching units, round down.", profile={"answer": "integer"}, gen=q19, orig="633")

# Q20 circle theorems
def q20():
    out = []
    for a, d in ((70, 38), (84, 50), (76, 31)):
        obc = 180 - a - d; assert obc != 57 and obc > 0
        out.append(sh("new angles", f"A, B, C and D are points on a circle with centre O.\n\n[Figure: cyclic quadrilateral ABCD with O joined to D and B]\n\nAngle DAB = {a}°, angle ODC = {d}°\n\nFind the size of angle OBC.\nWrite down any circle theorems that you use.\n\n(Total for Question 20 is 4 marks)", f"{obc}",
          ms(("M1", f"for method to find angle BCD, eg 180 − {a} (= {180-a})"), ("M1", f"for method to find angle DOB, eg {a} × 2 (= {2*a})"), ("A1", f"for OBC = {obc}"),
             ("C1", "(dep on M1) for one correct circle theorem appropriate to their method, eg the angle at the centre of a circle is twice the angle at the circumference, or opposite angles of a cyclic quadrilateral add up to 180", "Underlined key words: angle, centre, twice, circumference, opposite, cyclic quadrilateral")),
          [f"BCD = 180 − {a} = {180-a} (cyclic quadrilateral)", f"DOB = 2 × {a} = {2*a} (angle at centre)", f"OBC = 360 − {2*a} − {180-a} − {d} = {obc}"], [],
          figures=[{"type": "circle_diagram", "points_on_circle": ["A", "B", "C", "D"], "centre": "O", "segments": ["AB", "BC", "CD", "DA", "OD", "OB"], "angle_labels": {"DAB": f"{a}°", "ODC": f"{d}°"}}]))
    return out
U["Q20_U01"] = dict(type="geometry with a diagram (circle theorems)", method="Cyclic quad + angle at centre, then angles in a quadrilateral.", profile={"answer": "integer degrees"}, gen=q20, orig="57")

# Q21 linear + quadratic simultaneous
def q21():
    out = []; x, y = sp.symbols("x y")
    for a, b, c, p, q in ((4, 1, 85, 2, 1), (2, 5, 53, 1, 5), (3, 5, 53, 1, 3)):
        sols = sp.solve([a*x**2 + b*y**2 - c, p*x + y - q], [x, y]); assert len(sols) == 2
        sols = sorted(sols, key=lambda s: float(s[0]))
        A = a + b*p*p; B = -2*b*p*q; C = b*q*q - c
        lin = f"{'' if p == 1 else p}x + y = {q}"
        out.append(sh("new equations", f"Solve algebraically the simultaneous equations\n\n{a}x² + {'' if b == 1 else b}y² = {c}\n{lin}\n\n(Total for Question 21 is 5 marks)", " and ".join(f"x = {s[0]}, y = {s[1]}" for s in sols),
          ms(("M1", f"for substitution of a rearranged equation into the quadratic to form an equation in one variable, eg {a}x² + {'' if b==1 else b}({q} − {'' if p==1 else p}x)² = {c}"),
             ("M1", f"(dep) for multiplying out and collecting terms to form a three-term quadratic, eg {A}x² {'+' if B>=0 else '−'} {abs(B)}x {'+' if C>=0 else '−'} {abs(C)} = 0"),
             ("M1", "(dep) for a suitable method to solve their three-term quadratic (factorising, formula or completing the square)"),
             ("M1", "(dep) for substituting their 2 values of x or y into a suitable equation, or one correct pair"),
             ("A1", " and ".join(f"x = {s[0]}, y = {s[1]}" for s in sols) + " oe")),
          [f"y = {q} − {'' if p==1 else p}x", f"{A}x² {'+' if B>=0 else '−'} {abs(B)}x {'+' if C>=0 else '−'} {abs(C)} = 0", f"x = {sols[0][0]} or {sols[1][0]}", "Find matching y values"], []))
    return out
U["Q21_U01"] = dict(type="algebra (simultaneous equations, one quadratic)", method="Substitute the linear into the quadratic, solve, back-substitute.", profile={"answer": "one integer pair, one fraction pair"}, gen=q21, orig="(−6/7, 32/7) and (2, −4)")

# Q22 tangent point
fp = lambda v: fs(v) if is_int(v) else f"({fs(v)})"
def q22():
    out = []
    for a, b, c in ((2, -5, 58), (1, -4, 34), (4, -3, -50)):
        k = F(c, a*a + b*b); Pt = (a * k, -b * k) if False else (a * k, b * k)
        # line a x + b y = c ; normal direction (a, b)
        m = F(-a, b)
        assert Pt[0] * a + Pt[1] * b == c and is_int(Pt[0]) and is_int(Pt[1]) and Pt != (12, -8) and m > 0 and min(Pt) < 0  # keep the original's positive gradient and a negative coordinate
        eq = f"{'' if a==1 else a}x {'+' if b>0 else '−'} {'' if abs(b)==1 else abs(b)}y = {c}"
        m = F(-a, b); mr = -1 / m
        out.append(sh("new tangent line", f"C is a circle with centre (0, 0)\nThe straight line with equation {eq} is the tangent to C at the point P.\n\nFind the coordinates of P.\n\n(Total for Question 22 is 4 marks)", f"({Pt[0]}, {Pt[1]})",
          ms(("P1", f"for process to rearrange the equation to give y in terms of x, eg y = {fp(m)}x {'+' if F(c,b)>=0 else '−'} {fs(abs(F(c,b)))} or m = {fs(m)}"),
             ("P1", f"for process to find gradient of OP, eg −1 ÷ \"{fs(m)}\" (= {fs(mr)})"),
             ("P1", f"(dep) for starting to solve {eq} with y = {fp(mr)}x simultaneously to find x or y"), ("A1", "cao")),
          [f"Gradient of tangent = {fs(m)}", f"Radius OP has gradient {fs(mr)}: y = {fp(mr)}x", f"Solve: P = ({Pt[0]}, {Pt[1]})"], []))
    return out
U["Q22_U01"] = dict(type="algebra (circles and tangents)", method="Radius ⟂ tangent: solve the tangent with y = (−1/m)x.", profile={"answer": "integer coordinates"}, gen=q22, orig="(12, −8)")

# Q23 vectors, collinear
def q23():
    out = []; a, b, k, mu = sp.symbols("a b k mu")
    for beta, gamma, s, t in ((3, 1, 5, 2), (2, 1, 7, 3), (4, 1, 5, 2)):
        OA = sp.Matrix([1, 0]); OB = sp.Matrix([0, beta]); OC = OA + sp.Matrix([0, gamma]); OM = OA / 2
        ON = OB + sp.Rational(s, s + t) * (OC - OB); OP = OC + k * sp.Matrix([0, gamma])
        MN = ON - OM; MP = OP - OM
        sol = sp.solve([MP[0] - mu * MN[0], MP[1] - mu * MN[1]], [k, mu], dict=True)[0]; kv = F(str(sol[k]))
        assert kv > 0 and not is_int(kv) and kv != F(15, 4)
        BC = OC - OB; BN = sp.Rational(s, s + t) * BC
        vec = lambda v: f"{v[0]}a {'+' if v[1] >= 0 else '−'} {abs(v[1])}b".replace("1a", "a").replace(" 1b", " b")
        out.append(sh("new vectors and ratio", f"OACB is a quadrilateral.\nACP is a straight line.\n\n[Figure: OACB with AC extended to P; M on OA, N on BC]\n\nM is the midpoint of OA.\nN is the point on BC such that BN : NC = {s} : {t}\n\nOA→ = a    OB→ = {beta}b    AC→ = {'' if gamma == 1 else gamma}b\n\nCP→ = k × AC→  where k is a scalar.\n\nGiven that MNP is a straight line, find the value of k.\nYou must show all your working.\n\n(Total for Question 23 is 5 marks)", fs(kv),
          ms(("P1", f"for process to find BC→ or CB→, eg BC→ = −{beta}b + a + {gamma}b (= {vec(BC)})"),
             ("P1", f"for process that uses the ratio {s} : {t}, eg BN→ = {s}/{s+t}({vec(BC)})"),
             ("P1", f"for a process to find an expression for MN→ or MP→ or NP→, eg MN→ = {vec(MN)} or MP→ = ½a + {'' if gamma == 1 else gamma}b + k{'b' if gamma == 1 else f'({gamma}b)'}"),
             ("P1", "for a process to find a correct expression for the same vector, or parallel vectors, eg MP→ = λ MN→"),
             ("A1", f"for {fs(kv)} oe", "Award 0 marks for a correct answer with no supportive working")),
          [f"BC→ = {vec(BC)}", f"MN→ = {vec(MN)}", f"MP→ = ½a + ({gamma} + {gamma}k)b".replace("(1 + 1k)", "(1 + k)"), f"Parallel: compare a and b parts → k = {fs(kv)}"], []))
    return out
U["Q23_U01"] = dict(type="geometry (vectors, collinearity)", method="Write MN and MP in a, b; set MP = λMN; compare coefficients.", profile={"answer": "fraction"}, gen=q23, orig="15/4")

# ---------- Examiner-report traps (Pearson 1MA1 3H June 2025 report) ----------
ER = {
 "Q01_U01": ["Plotting at the end of the interval, not the midpoint (examiner report)", "Joining with a curve or joining first and last points (examiner report)", "Drawing a histogram instead (examiner report)"],
 "Q02_U01": ["Vague answers like 'multiply everything' without saying by what (examiner report)", "Saying 'only multiplied the p' without 'by the number' (examiner report)"],
 "Q02_U02": ["Not factorising fully, eg taking out only part of the HCF (examiner report)", "Adding or multiplying the terms instead of factorising (examiner report)"],
 "Q03_U01": ["Dividing the profit by the selling price instead of the cost (examiner report)", "Stopping at the income as a percentage of cost (eg 150%) (examiner report)"],
 "Q04_U01": ["Correct figures but wrong conclusion, eg choosing the city with fewer lbs per dollar (examiner report)", "Not getting two comparable figures (examiner report)", "Premature rounding of close values (examiner report)"],
 "Q05_U01": ["Truncating the upper bound (eg writing 23.849) (examiner report)", "Bounds in the wrong order (examiner report)", "Using a whole unit either side instead of half (examiner report)"],
 "Q06_U01": ["Writing h hours m minutes as h.m hours (examiner report)", "Leaving the speed in km per minute (examiner report)"],
 "Q07_U01": ["Adding the halved step to A instead of B (examiner report)", "Giving the step as the answer (examiner report)", "Halving the gradient instead of the steps (examiner report)"],
 "Q08_U01": ["Using the wrong pair as parallel sides (examiner report)", "Including the internal height in the perimeter (examiner report)", "Subtracting squares in Pythagoras (examiner report)", "Leaving the answer as a surd (examiner report)"],
 "Q09_U01": ["Moving the decimal point the wrong number of places (examiner report)"],
 "Q09_U02": ["Wrong power, eg positive instead of negative (examiner report)"],
 "Q10_U01": ["Calculator in radians (examiner report)", "Cube rooting only the first number in the denominator (examiner report)", "Not squaring the numerator (examiner report)"],
 "Q11_U01": ["Multiplying the bases while adding powers (examiner report)", "Multiplying or dividing the indices (examiner report)"],
 "Q11_U02": ["Applying the power to only the number or only the letter (examiner report)", "Doing only the root or only the power (examiner report)"],
 "Q12_U01": ["Saying Jim is correct when he is not (examiner report)", "Taking the percentage of the new price (examiner report)", "Describing it as a decrease when it was an increase (examiner report)"],
 "Q12_U02": ["Finding a percentage of the given amount instead of reversing (examiner report)", "Halving or using the wrong multiplier for the first step (examiner report)"],
 "Q13_U01": ["Mixing up the two reciprocal graphs (examiner report)", "Mixing up the exponential graphs (examiner report)", "Confusing the two quadratics or the two cubics (examiner report)"],
 "Q14_U01": ["Misreading the sides or angle (examiner report)", "Long cosine/sine rule routes to a different angle (examiner report)"],
 "Q15_U01": ["Treating it as without replacement (examiner report)", "Missing the 3 ways for exactly two, or one of the cases (examiner report)", "Adding along branches instead of multiplying (examiner report)"],
 "Q16_U01": ["Using the same letter for both heights (examiner report)", "Not giving a final answer after correct working (examiner report)"],
 "Q17_U01": ["Sign errors expanding −b x(px − 1) (examiner report)", "Cancelling x² across terms wrongly (examiner report)", "Transcription errors, eg dropping a minus (examiner report)"],
 "Q18_U01": ["Putting the 'likes X' total in the X-only region (examiner report)", "Mixing up 'X and Y' with 'X and Y but not Z' (examiner report)", "Forgetting the outside region (examiner report)"],
 "Q18_U02": ["Using the whole total as the denominator (examiner report)"],
 "Q19_U01": ["Not converting cm to mm (examiner report)", "Applying bounds to the final answer instead of the inputs (examiner report)", "Rounding the answer up instead of down"],
 "Q20_U01": ["Treating DOBC as the cyclic quadrilateral (examiner report)", "Using the reflex angle at O (examiner report)", "Imprecise theorem wording, eg 'perimeter', 'middle' (examiner report)"],
 "Q21_U01": ["Errors rearranging the linear equation (examiner report)", "Not showing substitution into the formula (examiner report)", "Not substituting back to find the second variable (examiner report)"],
 "Q22_U01": ["Substituting into a circle equation instead of using the perpendicular radius (examiner report)", "Using the tangent's gradient for the radius"],
 "Q23_U01": ["Missing brackets in vector expressions (examiner report)", "Using the ratio the wrong way round", "No working for the answer"],
}
def _wrap(g, errs):
    def w():
        out = g()
        for s in out: s["common_errors"] = errs
        return out
    w.__name__ = g.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

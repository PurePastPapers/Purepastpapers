"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2024 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2024_NOVEMBER_3H"
U = {}; SKIP = {}
def rng(v, dp):
    """rounded answer and a scheme-style accept range (rounded value to truncated/ceiled one more place)"""
    r = round(v, dp); s = 10**(dp + 1); assert abs(v*10**dp - math.floor(v*10**dp) - 0.5) > 0.05, "too near a rounding boundary"
    return r, min(r, math.floor(v*s)/s), max(r, math.ceil(v*s)/s)
def s3(v):
    return float(f"{v:.3g}")

# Q01 frequency polygon
Q01P = (("heights, in cm, of 80 sunflowers", "Height (h cm)", "h", 150, 10, (6, 15, 27, 20, 12)), ("masses, in kg, of 60 parcels", "Mass (m kg)", "m", 0, 10, (4, 11, 19, 16, 10)), ("ages, in years, of 70 people at a concert", "Age (a years)", "a", 15, 5, (9, 17, 24, 14, 6)))
def q01():
    out = []
    for what, col, v, st, w, fr in Q01P:
        cls = [(st + i*w, st + (i + 1)*w) for i in range(5)]; mids = [F(a + b, 2) for a, b in cls]
        pts = [f"({dec(m)}, {f})" for m, f in zip(mids, fr)]
        out.append(sh("new data", f"The table shows information about the {what}.\n\n" + "\n".join(f"{a} ≤ {v} < {b}: {f}" for (a, b), f in zip(cls, fr)) + "\n\nOn the grid, draw a frequency polygon for this information.\n\n(Total for Question 1 is 2 marks)", f"Points plotted at {', '.join(pts)} and joined with straight line segments (first and last not joined)",
          ms(("B2", "for correct plotting of 5 points at the midpoints and joining with line segments", "Ignore any histogram drawn; ignore any part of the polygon outside the range of the first and last points"), ("(B1", "for points plotted correctly at midpoints, or a polygon with one point incorrect, or first and last points joined directly, or points joined at consistent non-midpoint positions (eg all at class ends)")),
          [f"Midpoints: {', '.join(dec(m) for m in mids)}", f"Plot {', '.join(pts)}", "Join with straight lines; do not join the last point back to the first"], ["Plotting at the ends of the classes", "Joining the first and last points", "Drawing bars"],
          figures=[{"type": "table", "columns": [col, "Frequency"], "rows": [[f"{a} ≤ {v} < {b}", str(f)] for (a, b), f in zip(cls, fr)]}, {"type": "grid", "x_range": [st, st + 5*w], "y_range": [0, (max(fr)//10 + 1)*10]}]))
    return out
U["Q01_U01"] = dict(type="statistics (frequency polygon)", method="Plot frequency at class midpoints, join with segments.", profile={"answer": "points"}, gen=q01, orig="(130,12) … (210,8)")

# Q02 standard form
def q02a():
    out = []
    for m, e in ((F(2075, 1000), 6), (F(6019, 1000), 4), (F(7308, 1000), 7)):
        n = m*10**e; assert is_int(n) and n != 340200
        out.append(sh("new number", f"(a) Write {dec(m)} × 10^{e} as an ordinary number.\n\n(1)", f"{int(n):,}".replace(",", " "), ms(("B1", "cao")), [f"Move the decimal point {e} places right: {int(n)}"], ["Wrong number of zeros", "Moving the point the wrong way"]))
    return out
def q02b():
    out = []
    for x in ("0.3065", "0.07093", "0.9104"):
        d = F(x); e = 0; m = d
        while m < 1: m *= 10; e -= 1
        out.append(sh("new number", f"(b) Write {x} in standard form.\n\n(1)", f"{dec(m)} × 10^{e}".replace("-", "−"), ms(("B1", "cao")), [f"{x} = {dec(m)} ÷ 10^{-e}", f"= {dec(m)} × 10^{e}"], [f"Writing {x.lstrip('0.').lstrip('0')} × 10^…", "Using a positive power"]))
    return out
U["Q02_U01"] = dict(type="standard form (to ordinary)", method="Multiply by power of 10.", profile={"answer": "integer"}, gen=q02a, orig="340200")
U["Q02_U02"] = dict(type="standard form (small number)", method="Negative power.", profile={"answer": "a × 10^−n"}, gen=q02b, orig="8.026 × 10^−1")

# Q03 angle bisector
def q03():
    out = []
    for L, ang in (("PQR", 72), ("XYZ", 118), ("DEF", 44)):
        a, b, c = L
        out.append(sh("new angle", f"[Diagram: angle {L} of {ang}° with vertex {b}; arms {b}{a} and {b}{c}]\n\nUse ruler and compasses to construct the bisector of angle {L}.\nYou must show your construction lines.\n\n(Total for Question 3 is 2 marks)", f"Arc centre {b} cuts both arms; equal arcs from those two points cross; line from {b} through the crossing: the bisector, at {ang//2}° to each arm",
          ms(("B2", "for a correct construction with all relevant arcs drawn"), ("(B1", "for all relevant arcs drawn, or for a bisector within guidelines but with no or insufficient arcs")),
          [f"Compass point on {b}: arc cutting {b}{a} and {b}{c}", "From each crossing point, equal arcs that intersect", f"Join {b} to the intersection ({ang//2}° each side)"], ["Arcs in the wrong places", "Rubbing out construction lines", "Measuring with a protractor only"], figures=[{"type": "angle", "vertex": b, "arms": [a, c], "size_deg": ang}]))
    return out
U["Q03_U01"] = dict(type="constructions (angle bisector)", method="Compass arcs.", profile={"answer": "construction"}, gen=q03, orig="drawn")

# Q04 tree diagram
Q04P = (("Leo", "scores a penalty", "scores", "does not score", F(8, 10), "penalty"), ("Asha", "hits the target", "hits", "does not hit", F(45, 100), "throw"), ("Tom", "wins a game of chess", "wins", "does not win", F(35, 100), "game of chess"))
def q04stem(nm, ev, p, item): return f"The probability that {nm} {ev} is {dec(p)}\n\n{nm} has two attempts ({item} 1 and {item} 2). The attempts are independent.\n\n"
def q04a():
    out = []
    for nm, ev, y, n, p, item in Q04P:
        out.append(sh("new context and probability", q04stem(nm, ev, p, item) + f"(a) Complete the probability tree diagram.\n[Tree: first branch '{y}' labelled {dec(p)}, '{n}' blank; second-stage branches all blank]\n\n(2)", f"First stage: {y} {dec(p)}, {n} {dec(1 - p)}; second stage on both branches: {y} {dec(p)}, {n} {dec(1 - p)}",
          ms(("B2", "all probabilities correctly placed", "Accept equivalent fractions or percentages"), ("(B1", f"for {dec(1 - p)} correctly placed for the first stage")),
          [f"P({n}) = 1 − {dec(p)} = {dec(1 - p)}", "Same probabilities on the second stage (independent)"], ["Changing the second-stage probabilities", "Not making each pair sum to 1"], figures=[{"type": "tree", "stages": 2, "given": {"stage1_" + y: float(p)}}]))
    return out
def q04b():
    out = []
    for nm, ev, y, n, p, item in Q04P:
        q = 1 - p; a = q*q; assert a != F(49, 100)
        out.append(sh("new context and probability", f"[Tree diagram: P({y}) = {dec(p)} on each attempt]\n\n" + q04stem(nm, ev, p, item) + f"(b) Work out the probability that {nm} {n.replace('does not ', 'does not ')} on either attempt.\n\n(2)".replace("does not score on either", "does not score on either").replace(f"{n} on either", f"{n} on either"), dec(a),
          ms(("M1", f"for a correct method, eg {dec(q)} × {dec(q)} only", "ft their tree diagram provided probabilities are less than 1"), ("A1", f"for {dec(a)} oe")),
          [f"P(neither) = {dec(q)} × {dec(q)} = {dec(a)}"], ["Adding instead of multiplying", f"Using {dec(p)} instead of {dec(q)}"]))
    return out
U["Q04_U01"] = dict(type="probability (complete a tree)", method="Complements; independent stages.", profile={"answer": "decimals"}, gen=q04a, orig="0.7, 0.3, 0.7, 0.3, 0.7")
U["Q04_U02"] = dict(type="probability (tree, neither)", method="Multiply along branches.", profile={"answer": "decimal"}, gen=q04b, orig="0.49")

# Q05 percentage profit
Q05P = ((280, (3, 4), (12, 15), (7, 10), "Ellie"), (360, (5, 7), (15, 18), (8, 11), "Marcus"), (200, (1, 3), (20, 25), (4, 9), "Nadia"))
def q05():
    out = []
    for N, (r1, r2), (c1, s1), (c2, s2), nm in Q05P:
        u = N//(r1 + r2); assert u*(r1 + r2) == N; pens, pencils = r1*u, r2*u
        cost = pens*c1 + pencils*c2; sale = pens*s1 + pencils*s2; pp = (sale - cost)/cost*100; a, lo, hi = rng(pp, 1); assert a != 45.6
        out.append(sh("new numbers", f"{nm} buys a total of {N} pens and pencils, where\n\nnumber of pens : number of pencils = {r1} : {r2}\n\n{nm} pays {c1}p for each pen and sells each pen for {s1}p.\n{nm} pays {c2}p for each pencil and sells each pencil for {s2}p.\n\n{nm} sells all of the pens and pencils.\n\nWork out {nm}'s percentage profit.\nGive your answer correct to 1 decimal place.\nYou must show all your working.\n\n(Total for Question 5 is 5 marks)", f"{a:.1f}%",
          ms(("P1", f"for a process to start to work with the ratio, eg {N} ÷ ({r1} + {r2}) (= {u})"), ("P1", f"for a complete process to find the number of pens and pencils ({pens} and {pencils}), or one cost or selling amount, eg {pens} × {c1} (= {pens*c1})"), ("P1", f"for a process to find the total cost or the total selling amount, eg {pens} × {c1} + {pencils} × {c2} (= {cost}) or {pens} × {s1} + {pencils} × {s2} (= {sale})"), ("P1", f"for a complete process to find the profit as a percentage, eg ({sale} − {cost}) ÷ {cost} × 100"), ("A1", f"answer in the range {lo:g} to {hi:g}", "A correct answer with no supportive working gets 0 marks")),
          [f"{N} ÷ {r1 + r2} = {u}: {pens} pens, {pencils} pencils", f"Cost = {pens} × {c1} + {pencils} × {c2} = {cost}p", f"Sales = {pens} × {s1} + {pencils} × {s2} = {sale}p", f"Profit % = {sale - cost} ÷ {cost} × 100 = {pp:.3f} = {a:.1f}%"],
          [f"Dividing {N} by each ratio number separately", "Using the selling price as the denominator", "Giving the selling amount as a percentage of the cost (over 100%)"]))
    return out
U["Q05_U01"] = dict(type="ratio and percentage profit", method="Share in ratio, totals, profit ÷ cost × 100.", profile={"answer": "1 d.p. percentage"}, gen=q05, orig="45.6")

# Q06 stem and leaf compare
def q06data(n, lo, med, hi):
    k = n//2; a = [round(lo + (med - lo)*i/k) for i in range(k)]; b = [round(med + (hi - med)*(i + 1)/k) for i in range(k)]
    a = sorted(a); vals = a + [med] + b; assert len(vals) == n and vals == sorted(vals)
    return vals
Q06P = ((23, 31, 48, 72, 52, 38, "Oakfield", "Riverside"), (19, 44, 63, 79, 58, 44, "North", "South"), (21, 40, 71, 92, 66, 47, "Hill Top", "Park Lane"))
def q06():
    out = []
    for n, lo, med, hi, mB, rB, A, B in Q06P:
        v = q06data(n, lo, med, hi); rA = hi - lo; assert v[n//2] == med and med != mB and rA != rB
        stems = {}
        for x in v: stems.setdefault(x//10, []).append(x % 10)
        sl = "\n".join(f"{s} | {' '.join(map(str, stems.get(s, [])))}" for s in range(min(stems), max(stems) + 1))
        mc = f"the median for {A} ({med}) is {'higher' if med > mB else 'lower'} than for {B} ({mB}), so on average {A} scored {'higher' if med > mB else 'lower'}"
        rc = f"the range for {A} ({rA}) is {'greater' if rA > rB else 'smaller'} than for {B} ({rB}), so {A}'s scores were {'more' if rA > rB else 'less'} spread out"
        out.append(sh("new data and directions", f"The stem and leaf diagram shows the test scores of {n} students from School {A}.\n\n{sl}\nKey: {v[0]//10} | {v[0] % 10} represents {v[0]}\n\n{n} students from School {B} did the same test.\nTheir median score was {mB}\nThe range of their scores was {rB}\n\nCompare the distribution of the test scores of the students from School {A} with the distribution of the test scores of the students from School {B}.\n\n(Total for Question 6 is 4 marks)", f"Median {med}, range {rA}: {mc}; {rc}",
          ms(("B1", f"for correctly identifying the median of {A} as {med}"), ("C1", f"(ft, dep on a value for the median) for a correct comparison of median, eg '{mc}'"), ("B1", f"for correctly identifying the range of {A} as {rA}"), ("C1", f"(ft, dep on a value for the range) for a correct comparison of range, eg '{rc}'")),
          [f"Median = {(n + 1)//2}th value = {med}", f"Range = {hi} − {lo} = {rA}", "Compare each with School " + B + " in context"], ["Finding the median position wrongly", "Stating values without comparing", "Comparing the highest scores instead of the range"],
          figures=[{"type": "stem_leaf", "rows": {str(s): stems.get(s, []) for s in range(min(stems), max(stems) + 1)}, "key": f"{v[0]//10} | {v[0] % 10} = {v[0]}"}]))
    return out
U["Q06_U01"] = dict(type="statistics (compare distributions from stem and leaf)", method="Median and range, compare in context.", profile={"answer": "comparisons (directions varied)"}, gen=q06, orig="A higher median and range")

# Q07 truncation interval
def q07():
    out = []
    for nm, s, dp in (("Kai", "6.47", 2), ("Ruth", "125.6", 1), ("Sami", "0.38", 2)):
        a = F(s); b = a + F(1, 10**dp)
        out.append(sh("new number", f"{nm} used a calculator to find the value of a number t.\nThe answer on the calculator began {s}\n\nComplete the error interval for t.\n\n…… ≤ t < ……\n\n(Total for Question 7 is 2 marks)", f"{s} ≤ t < {dec(b, dp)}",
          ms(("B1", f"for {s} in the correct place"), ("B1", f"for {dec(b, dp)} in the correct place", f"Accept {dec(b - F(1, 10**(dp + 1)), dp + 1)}̇ or {dec(b - F(1, 10**(dp + 3)), dp + 3)}…")),
          ["Truncated: the number starts with these digits", f"So {s} ≤ t < {dec(b, dp)}"], [f"Using rounding bounds {dec(a - F(5, 10**(dp + 1)), dp + 1)} and {dec(a + F(5, 10**(dp + 1)), dp + 1)}", f"Using {dec(b - F(1, 10**(dp + 1)), dp + 1)} as the upper bound"]))
    return out
U["Q07_U01"] = dict(type="bounds (truncation error interval)", method="Truncated: lower = digits, upper = next digit.", profile={"answer": "interval"}, gen=q07, orig="10.2 ≤ t < 10.3")

# Q08 tan
def q08():
    out = []
    for bc, ang in ((F(93, 10), 37), (F(58, 10), 71), (F(124, 10), 24)):
        ab = float(bc)*math.tan(math.radians(ang)); a, lo, hi = rng(ab, 1); assert a != 14.3
        out.append(sh("new side and angle", f"[Diagram: right-angled triangle ABC, right angle at B; BC = {dec(bc)} cm; angle ACB = {ang}°]\n\nABC is a right-angled triangle.\n\nCalculate the length of AB.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 8 is 2 marks)", f"{a:.1f} cm",
          ms(("M1", f"for a correct statement for AB using trigonometry, eg tan {ang} = AB/{dec(bc)} or (AB =) {dec(bc)} × tan {ang}"), ("A1", f"answer in the range {lo:g} to {hi:g}")),
          [f"AB is opposite angle C, BC is adjacent: tan", f"AB = {dec(bc)} × tan {ang} = {ab:.4f} = {a:.1f} cm"], ["Using cos or sin", f"Writing tan {ang} = {dec(bc)}/AB"], figures=[{"type": "triangle", "right_angle": "B", "BC": float(bc), "angle_C": ang}]))
    return out
U["Q08_U01"] = dict(type="trigonometry (tan, find opposite)", method="opp = adj × tan.", profile={"answer": "1 d.p."}, gen=q08, orig="14.3")

# Q09 index laws
def q09a():
    out = []
    for (c1, v1, a1, b1), (c2, a2, b2) in (((3, "ab", 4, 2), (5, 1, 3)), ((4, "mn", 2, 6), (6, 3, 1)), ((9, "pq", 5, 1), (2, 2, 4))):
        x, y = v1; pw = lambda v, k: v if k == 1 else f"{v}^{k}"
        out.append(sh("new terms", f"(a) Simplify fully {c1}{pw(x, a1)}{pw(y, b1)} × {c2}{pw(x, a2)}{pw(y, b2)}\n\n(2)", f"{c1*c2}{x}^{a1 + a2}{y}^{b1 + b2}",
          ms(("B2", "cao"), ("(B1", f"for correct simplification of two terms, eg {c1*c2}{x}^{a1 + a2}{y}^c or {c1*c2}{x}^b{y}^{b1 + b2} or a{x}^{a1 + a2}{y}^{b1 + b2}")),
          [f"{c1} × {c2} = {c1*c2}", f"{x}: {a1} + {a2} = {a1 + a2}", f"{y}: {b1} + {b2} = {b1 + b2}"], ["Adding the numbers", "Multiplying the powers", "Forgetting a power of 1"]))
    return out
def q09b():
    out = []
    for v, a, b in (("k", 4, -2), ("t", 5, -3), ("y", 6, -2)):
        out.append(sh("new term", f"(b) Simplify ({v}^{a})^({b})\n\n(1)", f"{v}^{a*b}".replace("-", "−"), ms(("B1", f"for {v}^{a*b} or 1/{v}^{-a*b}")), [f"Multiply the powers: {a} × ({b}) = {a*b}"], ["Adding the powers", "Losing the negative sign"]))
    return out
U["Q09_U01"] = dict(type="algebra (index laws, product)", method="Multiply numbers, add powers.", profile={"answer": "monomial"}, gen=q09a, orig="14x^5y^6")
U["Q09_U02"] = dict(type="algebra (power of a power, negative)", method="Multiply powers.", profile={"answer": "negative power"}, gen=q09b, orig="m^−6")

# Q10 reverse percentage
def q10():
    out = []
    for pc, sale, item, nm in ((20, F(5840, 100), "coat", "Josh"), (35, F(3965, 100), "pair of trainers", "Freya"), (12, F(7040, 100), "lamp", "Dev")):
        np_ = sale/(1 - F(pc, 100)); assert is_int(np_) and np_ != 55
        out.append(sh("new percentage and price", f"In a sale, the normal prices are reduced by {pc}%\n{nm} buys a {item} in the sale for £{dec(sale, 2)}\n\nWork out the normal price of the {item}.\n\n(Total for Question 10 is 2 marks)", f"£{np_}",
          ms(("M1", f"for a complete method, eg {dec(sale, 2)} ÷ {dec(1 - F(pc, 100))} oe, or a correct equation, eg {dec(1 - F(pc, 100))}x = {dec(sale, 2)}"), ("A1", "accept trailing zeros")),
          [f"Sale price = {100 - pc}% of normal price", f"Normal = {dec(sale, 2)} ÷ {dec(1 - F(pc, 100))} = £{np_}"], [f"Increasing £{dec(sale, 2)} by {pc}%", f"Using {pc}% instead of {100 - pc}%"]))
    return out
U["Q10_U01"] = dict(type="percentages (reverse percentage)", method="Divide by the multiplier.", profile={"answer": "integer £"}, gen=q10, orig="55")

# Q11 reflex sector angle from perimeter
def q11():
    out = []
    for r, ang in ((F(52, 10), 290), (F(38, 10), 251), (F(57, 10), 262)):
        per = round(ang/360*2*math.pi*float(r) + 2*float(r), 1); a = (per - 2*float(r))*360/(2*math.pi*float(r)); arc = per - 2*float(r)
        lo, hi = math.floor(a), math.ceil(a); ra = round(a); assert abs(a - ra) < 0.4 and ra != 304
        out.append(sh("new radius and perimeter", f"[Diagram: sector OAB of a circle, centre O, radius {dec(r)} m; the reflex angle AOB is marked]\n\nOAB is a sector of a circle with centre O and radius {dec(r)} m.\n\nThe sector has a perimeter of {per} m.\n\nFind the size of the reflex angle AOB.\nGive your answer correct to the nearest degree.\n\n(Total for Question 11 is 3 marks)", f"{ra}°",
          ms(("P1", f"for start of process to find the arc length, eg {per} − 2 × {dec(r)} (= {arc:.1f}), or a suitable equation, eg (AOB/360) × π × 2 × {dec(r)} + 2 × {dec(r)} = {per}", "Condone omission of the 2 radii in the equation for this mark only"), ("P1", f"for complete process to find AOB, eg {arc:.1f} × 360 ÷ (π × 2 × {dec(r)})"), ("A1", f"answer in the range {lo} to {hi}")),
          [f"Arc = {per} − {dec(2*r)} = {arc:.1f}", f"Angle = {arc:.1f} ÷ (2π × {dec(r)}) × 360 = {a:.2f}", f"= {ra}°"], ["Setting the sector area equal to the perimeter", "Forgetting to subtract the two radii", "Giving the non-reflex angle"],
          figures=[{"type": "sector", "radius": float(r), "reflex": True}]))
    return out
U["Q11_U01"] = dict(type="circles (sector angle from perimeter)", method="Arc = perimeter − 2r; angle = arc/(2πr) × 360.", profile={"answer": "integer degrees"}, gen=q11, orig="304")

# Q12 compound interest / depreciation
def q12a():
    out = []
    for nm, P0, r1, r2, yrs in (("Kerry", 6200, F(31, 10), F(22, 10), 3), ("Liam", 3800, F(19, 10), F(26, 10), 4), ("Ola", 8000, F(4), F(25, 10), 3)):
        v = P0*(1 + r1/100)*(1 + r2/100)**(yrs - 1); a = round(float(v), 2); assert abs(float(v)*100 - math.floor(float(v)*100) - 0.5) > 0.01
        v1 = P0*(1 + r1/100)
        out.append(sh("new amount, rates and years", f"{nm} invests £{P0} in a savings account.\n\nThe account pays compound interest at a rate of\n\n{dec(r1)}% for the first year\n{dec(r2)}% for each extra year.\n\n(a) Work out the value of {nm}'s investment at the end of {yrs} years.\n\n(3)", f"£{a:.2f}",
          ms(("M1", f"for a method to find the value after 1 year, eg {P0} × {dec(1 + r1/100)} (= {dec(v1)})"), ("M1", f"for a complete method to find the value after {yrs} years, eg {dec(v1)} × {dec(1 + r2/100)}^{yrs - 1}", "Award of this mark implies the first M1; correct answer not rounded to 2 d.p. gains M2A0"), ("A1", f"accept {a:.2f}", "SCB1 for adding the rates or using one rate for all years if M0 scored")),
          [f"After 1 year: {P0} × {dec(1 + r1/100)} = {dec(v1)}", f"× {dec(1 + r2/100)}^{yrs - 1} = {float(v):.4f}", f"£{a:.2f}"], ["Adding the percentages and using one multiplier", "Using simple interest", "Not rounding to 2 d.p."]))
    return out
def q12b():
    out = []
    for nm, item, P0, x in (("Ben", "van", 12000, 15), ("Rhea", "motorbike", 9600, 20), ("Chen", "laptop", 5000, 18)):
        v = F(P0)*(1 - F(x, 100))**2; assert is_int(v) and x != 26
        out.append(sh("new values", f"{nm} buys a {item} for £{P0}\n\nThe value of the {item} depreciates by x% each year.\nAt the end of 2 years the value of the {item} is £{v}\n\n(b) Work out the value of x.\n\n(3)", str(x),
          ms(("P1", f"for a start to the process, eg {v} ÷ {P0} (= {dec(v/P0)})"), ("P1", f"for a process to find the percentage change, eg √{dec(v/P0)} × 100 (= {100 - x}) or 1 − √{dec(v/P0)} (= {dec(F(x, 100))})"), ("A1", "cao")),
          [f"Multiplier² = {v} ÷ {P0} = {dec(v/P0)}", f"Multiplier = √{dec(v/P0)} = {dec(1 - F(x, 100))}", f"x = {x}"], ["Halving the total percentage loss", f"Leaving the answer as {dec(1 - F(x, 100))}", "Square rooting the wrong value"]))
    return out
U["Q12_U01"] = dict(type="growth (compound interest, two rates)", method="Multiply by each year's multiplier.", profile={"answer": "£ 2 d.p."}, gen=q12a, orig="4775.38")
U["Q12_U02"] = dict(type="decay (find depreciation rate)", method="Ratio, square root, subtract from 1.", profile={"answer": "integer %"}, gen=q12b, orig="26")

# Q13 trapezium from similar triangles
def q13():
    out = []
    for be, cd, ac in ((F(45, 10), F(75, 10), F(125, 10)), (F(28, 10), F(49, 10), F(105, 10)), (F(54, 10), F(72, 10), F(96, 10))):
        ab = ac*be/cd; bc = ac - ab; area = (be + cd)/2*bc; assert area != F(189, 10) and terminates(area)
        out.append(sh("new lengths", f"[Diagram: ABC and AED are straight lines; BE and CD are parallel; angle ABE = angle ACD = 90°]\n\nABC and AED are straight lines.\nBE and CD are parallel.\n\nBE = {dec(be)} cm\nCD = {dec(cd)} cm\nAC = {dec(ac)} cm\n\nWork out the area of trapezium BCDE.\n\n(Total for Question 13 is 3 marks)", f"{dec(area)} cm²",
          ms(("P1", f"for using the length scale factor to find AB or BC, eg (AB =) {dec(ac)} × {dec(be)}/{dec(cd)} (= {dec(ab)}) or (BC =) {dec(ac)} × ({dec(cd)} − {dec(be)})/{dec(cd)} (= {dec(bc)}), or the area scale factor ({dec(cd)}/{dec(be)})²"), ("P1", f"for a complete process to find the area of the trapezium, eg ({dec(be)} + {dec(cd)})/2 × {dec(bc)} or {dec(ac)} × {dec(cd)}/2 − {dec(ab)} × {dec(be)}/2"), ("A1", "accept trailing zeros")),
          [f"Triangles ABE and ACD are similar, scale factor {dec(cd)}/{dec(be)}", f"AB = {dec(ac)} × {dec(be)}/{dec(cd)} = {dec(ab)}, BC = {dec(bc)}", f"Area = ({dec(be)} + {dec(cd)})/2 × {dec(bc)} = {dec(area)} cm²"], ["Assuming AB = BC", "Using the scale factor the wrong way up", "Using BE as the height"],
          figures=[{"type": "similar_triangles", "BE": float(be), "CD": float(cd), "AC": float(ac), "right_angles": ["B", "C"]}]))
    return out
U["Q13_U01"] = dict(type="similarity (lengths, trapezium area)", method="Scale factor for AB, then BC, trapezium area.", profile={"answer": "decimal cm²"}, gen=q13, orig="18.9")

# Q14 recurring decimal proof
def q14():
    out = []
    for d, rep in ((7, 15), (2, 43), (8, 36)):
        val = F(d, 10) + F(rep, 990); s = f"0.{d}{rep:02d}{rep:02d}{rep:02d}…"; assert val != F(229, 495)
        out.append(sh("new decimal", f"Prove algebraically that 0.{d}{rep:02d} (with the {rep:02d} recurring, ie {s}) can be written as {fs(val)}\n\n(Total for Question 14 is 3 marks)", f"x = {s}; 1000x − 10x = {d}{rep:02d}.{rep:02d}… − {d}.{rep:02d}… = {int(F(d*100 + rep) - d)}; x = {int(F(d*100 + rep) - d)}/990 = {fs(val)}",
          ms(("M1", f"for start to find multiples of x with the same recurring pattern, eg 10x = {d}.{rep:02d}{rep:02d}… and 1000x = {d}{rep:02d}.{rep:02d}{rep:02d}…"), ("M1", f"(dep M1) for a correct subtraction that would lead to a terminating decimal, eg 1000x − 10x = {d*100 + rep - d}"), ("C1", f"for correct working leading to {fs(val)}", "Proofs with terminating decimals (fewer than 5 figures) score M1M1C0")),
          [f"x = {s}", f"10x = {d}.{rep:02d}{rep:02d}…, 1000x = {d}{rep:02d}.{rep:02d}…", f"990x = {d*100 + rep - d}", f"x = {d*100 + rep - d}/990 = {fs(val)}"], ["Not showing the recurring digits (writing terminating decimals)", "Subtracting multiples with different recurring parts"], cw="Prove"))
    return out
U["Q14_U01"] = dict(type="number (recurring decimal to fraction, proof)", method="Multiply by powers of 10, subtract.", profile={"answer": "fraction"}, gen=q14, orig="229/495")

# Q15 change of subject (twice)
Q15P = ((3, 2, 4, -1, "t"), (2, -1, 7, -1, "w"), (5, -2, 3, -2, "v"))   # t = c(p + d)/(e + f p)
def q15():
    out = []
    p = sp.symbols('p')
    for c, d, e, f, v in Q15P:
        t = sp.symbols(v)
        sol = sp.solve(sp.Eq(t, c*(p + d)/(e + f*p)), p); assert len(sol) == 1
        num = c*d; ans = sp.simplify(sol[0])
        # p(c − f t) = e t − c d  ->  p = (e t − c d)/(c − f t); written with positive leading terms
        A = f"({e}{v} {'+' if -c*d > 0 else '−'} {abs(c*d)})/({c} {'+' if -f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}{v})"
        assert sp.simplify(ans - (e*t - c*d)/(c - f*t)) == 0
        inner = f"p {'+' if d > 0 else '−'} {abs(d)}"; den = f"{e} {'+' if f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}p"
        out.append(sh("new formula", f"Make p the subject of the formula {v} = {c}({inner}) / ({den})\n\n(Total for Question 15 is 4 marks)", f"p = {A}",
          ms(("M1", f"for clearing the fraction, eg {v}({den}) = {c}({inner})", "Condone error in expansion of RHS for this mark"), ("M1", f"(dep M1) for isolating p terms in a correct equation, eg {c}p {'+' if -f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}p{v} = {e}{v} {'+' if -c*d > 0 else '−'} {abs(c*d)}"), ("M1", f"(dep on two terms in p) for factorising, eg p({c} {'+' if -f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}{v}) = {e}{v} {'+' if -c*d > 0 else '−'} {abs(c*d)}"), ("A1", f"for p = {A} oe")),
          [f"{v}({den}) = {c}({inner})", f"{e}{v} {'+' if f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}p{v} = {c}p {'+' if c*d > 0 else '−'} {abs(c*d)}", f"Collect p: {e}{v} {'+' if -c*d > 0 else '−'} {abs(c*d)} = p({c} {'+' if -f > 0 else '−'} {'' if abs(f) == 1 else abs(f)}{v})", f"p = {A}"],
          ["Cancelling terms across the fraction", "Not multiplying every term by the denominator", "Sign errors when collecting p terms"]))
    return out
U["Q15_U01"] = dict(type="algebra (change subject, letter twice)", method="Clear fraction, collect, factorise, divide.", profile={"answer": "p = (at + b)/(c + dt)"}, gen=q15, orig="p = (5t + 6)/(4 + 2t)")

# Q16 rectangle vertex
Q16P = (((1, -3), (F(9, 2), F(3, 2)), (F(7), F(-6))), ((3, -2), (F(1), F(3, 2)), (F(7), F(-5, 2))), ((2, -3), (F(9, 2), F(3)), (F(19, 2), F(-9, 2))))
def q16():
    out = []
    for (a, b), D, E in Q16P:
        mOB = F(b, a); mOD = -1/mOB; c = E[1] - mOB*E[0]
        x = c/(mOD - mOB); y = mOD*x; assert (x, y) == D and (dec(x), dec(y)) != ("7", "3.5")
        out.append(sh("new coordinates", f"[Diagram: rectangle OBCD with O at the origin, B below the x-axis, D above it; DCE is a straight line continuing past C to E]\n\nOBCD is a rectangle.\nDCE is a straight line.\n\nB has coordinates ({a}, {b})\nE has coordinates ({dec(E[0])}, {dec(E[1])})\n\nWork out the coordinates of D.\nYou must show all your working.\n\n(Total for Question 16 is 5 marks)", f"({dec(x)}, {dec(y)})",
          ms(("P1", f"process to find the gradient of OB, eg {b}/{a} (= {fs(mOB)})"), ("P1", f"process to find the equation of DE, eg y − ({dec(E[1])}) = {fs(mOB)}(x − {dec(E[0])})", f"Equation of DE is y = {fs(mOB)}x {'+' if c >= 0 else '−'} {fs(abs(c))}"), ("P1", f"process to find the equation of OD, eg y = {fs(mOD)}x"), ("P1", f"(dep P3) forms an equation that can be solved to find the x coordinate of D, eg {fs(mOB)}x {'+' if c >= 0 else '−'} {fs(abs(c))} = {fs(mOD)}x"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Gradient OB = {fs(mOB)}; DE ∥ OB so gradient {fs(mOB)}", f"DE: y = {fs(mOB)}x {'+' if c >= 0 else '−'} {fs(abs(c))}", f"OD ⟂ OB: y = {fs(mOD)}x", f"Solve: x = {dec(x)}, y = {dec(y)}"], ["Finding the gradient between B and E", "Using the same gradient for OD as OB", "Errors with negative reciprocals"],
          figures=[{"type": "coordinates", "O": [0, 0], "B": [a, b], "E": [float(E[0]), float(E[1])]}]))
    return out
U["Q16_U01"] = dict(type="coordinate geometry (parallel and perpendicular lines)", method="Gradients, two line equations, intersect.", profile={"answer": "coordinates with a half"}, gen=q16, orig="(7, 3.5)")

# Q17 triangle area from three sides
def q17():
    out = []
    for AB, AC, BC in ((F(131, 10), F(86, 10), F(179, 10)), (F(152, 10), F(114, 10), F(206, 10)), (F(64, 10), F(91, 10), F(117, 10))):
        a, b, c = float(BC), float(AC), float(AB); cosA = (b*b + c*c - a*a)/(2*b*c); A = math.degrees(math.acos(cosA)); area = 0.5*b*c*math.sin(math.radians(A))
        r = s3(area); lo = min(r, math.floor(area*100)/100); hi = max(r, math.ceil(area*100)/100); assert r != 56.0 and abs(area - r) < 10**(math.floor(math.log10(area)) - 2)*0.45
        out.append(sh("new sides", f"[Diagram: triangle ABC with AB = {dec(AB)} cm, AC = {dec(AC)} cm, BC = {dec(BC)} cm]\n\nHere is triangle ABC.\n\nWork out the area of triangle ABC.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 17 is 4 marks)", f"{r:g} cm²",
          ms(("P1", f"for a start, correctly substituting into the cosine rule to find an angle, eg {dec(BC)}² = {dec(AB)}² + {dec(AC)}² − 2 × {dec(AB)} × {dec(AC)} × cos A"), ("P1", f"for rearranging to find cos A, eg cos A = ({dec(AB)}² + {dec(AC)}² − {dec(BC)}²)/(2 × {dec(AB)} × {dec(AC)}) (= {cosA:.4f}…) or A = {A:.3f}…"), ("P1", f"for process to find the area, eg ½ × {dec(AC)} × {dec(AB)} × sin {A:.3f}…"), ("A1", f"for answer in the range {lo:g} to {hi:g}")),
          [f"cos A = {cosA:.5f}, A = {A:.3f}°", f"Area = ½ × {dec(AB)} × {dec(AC)} × sin {A:.3f} = {area:.4f}", f"= {r:g} cm²"], ["Using ½ab sin C with an angle not between the two sides", "Errors rearranging the cosine rule", "Using Pythagoras in a non-right-angled triangle"],
          figures=[{"type": "triangle", "AB": float(AB), "AC": float(AC), "BC": float(BC)}]))
    return out
U["Q17_U01"] = dict(type="trigonometry (cosine rule then ½ab sin C)", method="Angle from three sides, then area.", profile={"answer": "3 s.f."}, gen=q17, orig="56.0")

# Q18 capture-recapture
Q18P = (("Sean", "fish", "pond", 60, 45, 9), ("Kerry", "squirrels", "wood", 35, 48, 12), ("Isla", "newts", "nature reserve", 24, 50, 8))
def q18a():
    out = []
    for nm, an, place, m, n, k in Q18P:
        N = F(m*n, k); assert is_int(N) and N != 200
        out.append(sh("new context and numbers", f"{nm} wants to find an estimate for the number of {an} in a {place}.\n\nOn Saturday {nm} catches {m} of the {an}, puts a tag on each one and releases them.\n\nOn Monday {nm} catches {n} of the {an}.\n{k} of them have tags.\n\n(a) Work out an estimate for the total number of {an} in the {place}.\nYou must show all your working.\n\n(3)", str(N),
          ms(("P1", f"for {n}/{k} (= {dec(F(n, k), 2) if not terminates(F(n, k)) else dec(F(n, k))}) or {k}/{n} or {m}/{k} or {k}/{m}, or starting to use a ratio, eg tagged : untagged = {k} : {n - k}"), ("P1", f"for {k}/{n} = {m}/N or {m} × {n} ÷ {k} oe"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Proportion tagged in the second sample = {k}/{n}", f"{k}/{n} = {m}/N", f"N = {m} × {n} ÷ {k} = {N}"], ["Adding the numbers caught", f"Using {m} × {k} ÷ {n}"]))
    return out
def q18b():
    out = []
    for nm, an, place, m, n, k in Q18P:
        out.append(sh("new context", f"[{nm} tagged {m} {an} in a {place}, then caught {n}, of which {k} were tagged, and estimated {m*n//k} {an}]\n\n(b) State one assumption you have made.\n\n(1)", f"Eg no {an} have left or joined the {place} between Saturday and Monday (or no tags fell off; the tagged {an} mixed back into the population; the samples were random)",
          ms(("C1", "for a suitable assumption", f"Acceptable: no {an} have left/arrived; no tags have fallen off; the sample was random/representative; tagged {an} spread out through the {place}; no {an} died or were born", f"Not acceptable: {nm} caught all the {an}; there are lots of {an}")),
          ["The population and the tags stay the same between the two samples"], ["Stating something that is not an assumption of the method"]))
    return out
U["Q18_U01"] = dict(type="statistics (capture-recapture)", method="m × n ÷ k.", profile={"answer": "integer"}, gen=q18a, orig="200")
U["Q18_U02"] = dict(type="statistics (assumption)", method="Closed population, tags kept, random.", profile={"answer": "statement in context"}, gen=q18b, orig="no frogs left/arrived")

# Q19 cone
Q19P = ((F(5, 12), 12), (F(4, 3), 9), (F(8, 15), 15))
def q19():
    out = []
    for k, h in Q19P:
        l = sp.sqrt(1 + sp.Rational(k.numerator, k.denominator)**2); assert l.is_rational
        lk = F(str(l)); coef = k*k + k*lk; tsa = coef*h*h; assert is_int(tsa) and h != 6
        out.append(sh("new ratio and area", f"[Diagram: a cone. Formula box: curved surface area of cone = πrl, with slant height l, radius r and height h]\n\nThe radius of the base of the cone is {fs(k)} of the height of the cone.\nThe total surface area of the cone is {tsa}π cm²\n\nWork out the height of the cone.\n\n(Total for Question 19 is 4 marks)", f"{h} cm",
          ms(("P1", f"for defining height h, radius {fs(k)}h and using Pythagoras for the slant height, eg l² = h² + ({fs(k)}h)² or l = {fs(lk)}h"), ("P1", f"(dep P1) for a correct expression for the curved surface area in one variable, eg π × {fs(k)}h × {fs(lk)}h (= {fs(k*lk)}πh²)", f"May include the base area: π({fs(k)}h)² + π × {fs(k)}h × {fs(lk)}h (= {fs(coef)}πh²)"), ("P1", f"for forming and simplifying a correct equation, eg {fs(coef)}πh² = {tsa}π"), ("A1", "cao")),
          [f"r = {fs(k)}h, l = √(h² + ({fs(k)}h)²) = {fs(lk)}h", f"Total SA = πr² + πrl = {fs(k*k)}πh² + {fs(k*lk)}πh² = {fs(coef)}πh²", f"{fs(coef)}h² = {tsa} so h² = {h*h}, h = {h}"], ["Leaving out the base", "Using h instead of l in πrl", "Not squaring the fraction"]))
    return out
U["Q19_U01"] = dict(type="mensuration (cone total surface area, algebraic)", method="r and l in terms of h; total SA equation.", profile={"answer": "integer"}, gen=q19, orig="6")

# Q20 linear and quadratic simultaneous, 3 s.f.
Q20P = (((2, 5), (3, 8)), ((5, -1), (-2, 3)), ((4, 7), (1, 6)))   # y² = a x² + b ; y + m x = c  (m = -(-2) for S2 means y − 2x = 3)
def q20():
    out = []
    x = sp.symbols('x')
    for (a, b), (m, c) in Q20P:
        sols = sp.solve(sp.Eq((c - m*x)**2, a*x*x + b), x); assert len(sols) == 2 and all(s.is_real and not s.is_rational for s in sols)
        pairs = sorted([(float(s), float(c - m*s)) for s in sols])
        quad = sp.expand((c - m*x)**2 - a*x*x - b); qp = sp.Poly(quad, x).all_coeffs(); g = math.gcd(*[int(v) for v in qp]); qp = [int(v)//g for v in qp]
        if qp[0] < 0: qp = [-v for v in qp]
        qs = f"{qp[0] if qp[0] != 1 else ''}x² {'+' if qp[1] >= 0 else '−'} {abs(qp[1])}x {'+' if qp[2] >= 0 else '−'} {abs(qp[2])} = 0"
        lin = f"y {'+' if m > 0 else '−'} {abs(m) if abs(m) != 1 else ''}x = {c}"
        f3 = lambda v: f"{v:#.3g}".rstrip(".").replace("-", "−")
        out.append(sh("new equations", f"Solve the simultaneous equations\n\ny² = {a}x² {'+' if b > 0 else '−'} {abs(b)}\n{lin}\n\nGive your solutions correct to 3 significant figures.\n\n(Total for Question 20 is 4 marks)", " and ".join(f"x = {f3(p[0])}, y = {f3(p[1])}" for p in pairs),
          ms(("M1", f"for correct substitution for y², eg ({c} {'−' if m > 0 else '+'} {abs(m) if abs(m) != 1 else ''}x)² = {a}x² {'+' if b > 0 else '−'} {abs(b)}"), ("M1", f"for method to write a correct simplified equation, eg {qs}"), ("M1", "for a method to solve the correct quadratic (formula or completing the square)", "Can be implied by both x values correct or both y values correct"), ("A1", " and ".join(f"x = {f3(p[0])}, y = {f3(p[1])}" for p in pairs), "Answers must be correctly paired; accept values in a small range around these")),
          [f"y = {c} {'−' if m > 0 else '+'} {abs(m) if abs(m) != 1 else ''}x", f"Substitute: {qs}", f"x = {f3(pairs[0][0])} or {f3(pairs[1][0])}", f"y = {f3(pairs[0][1])} or {f3(pairs[1][1])}"], ["Sign errors expanding the bracket", "Not finding the y values", "Pairing the values wrongly"]))
    return out
U["Q20_U01"] = dict(type="algebra (linear and quadratic simultaneous, 3 s.f.)", method="Substitute, quadratic formula, back-substitute.", profile={"answer": "two irrational pairs"}, gen=q20, orig="(26.3, −45.6), (1.71, 3.57)")

# Q21 graph transformations
Q21A = ([(-4, -2), (-2, 3), (1, 3), (4, -1)], [(-3, 1), (-1, -3), (2, 0), (4, 0)], [(-4, 0), (-1, 2), (0, -1), (3, 3)])
def q21a():
    out = []
    for pts in Q21A:
        img = [(x, -y) for x, y in pts]
        out.append(sh("new graph", f"[Grid: the graph of y = f(x) is made of straight line segments joining {', '.join(map(str, pts))}]\n\nHere is the graph of y = f(x)\n\n(a) On the grid, draw the graph of y = −f(x)\n\n(1)", f"Reflection in the x-axis: segments joining {', '.join(f'({x}, {y})' for x, y in img)}",
          ms(("B1", "for an appropriate sketch, ie reflection in the x-axis")), ["Each point (x, y) goes to (x, −y)"], ["Reflecting in the y-axis", "Translating instead of reflecting"], figures=[{"type": "graph", "segments": [list(p) for p in pts]}]))
    return out
Q21B = (("sin", (90, 1), "maximum", -90, -2), ("cos", (180, -1), "minimum", 90, 3), ("sin", (270, -1), "minimum", -45, 5))
def q21b():
    out = []
    for fn, (px, py), kind, sh_, up in Q21B:
        R = (px - sh_, py + up); assert R != (90, 3)
        inner = f"x {'+' if sh_ > 0 else '−'} {abs(sh_)}"
        out.append(sh("new function and translation", f"[Sketch of y = {fn} x° for 0 ≤ x ≤ 360 with the {kind} point P marked]\n\nHere is a sketch of the graph of y = {fn} x°\n\nThe point marked P is a turning point on the graph.\n\nThe graph of y = {fn} x° is translated to give the graph of y = {fn}({inner})° {'+' if up > 0 else '−'} {abs(up)}\n\nFollowing the translation the point P, shown on the graph, moves to point R.\n\n(b) Find the coordinates of R.\n\n(3)", f"({R[0]}, {R[1]})",
          ms(("M1", f"for coordinates of P = ({px}, {py})"), ("M1", f"for describing part of the translation, eg {px} {'−' if sh_ > 0 else '+'} {abs(sh_)} or {py} {'+' if up > 0 else '−'} {abs(up)}, or an answer of ({R[0]}, b) or (a, {R[1]})"), ("A1", "cao")),
          [f"P = ({px}, {py})", f"{fn}({inner}) moves the graph {abs(sh_)} {'left' if sh_ > 0 else 'right'}; {'+' if up > 0 else '−'}{abs(up)} moves it {'up' if up > 0 else 'down'} {abs(up)}", f"R = ({px} {'−' if sh_ > 0 else '+'} {abs(sh_)}, {py} {'+' if up > 0 else '−'} {abs(up)}) = ({R[0]}, {R[1]})"], [f"Moving {'right' if sh_ > 0 else 'left'} instead of {'left' if sh_ > 0 else 'right'}", "Adding both numbers to the y coordinate", "Misidentifying P"]))
    return out
U["Q21_U01"] = dict(type="graphs (y = −f(x))", method="Reflect in x-axis.", profile={"answer": "sketch"}, gen=q21a, orig="sketch")
U["Q21_U02"] = dict(type="graphs (translate a trig graph)", method="f(x + a) left a; + b up b.", profile={"answer": "coordinates"}, gen=q21b, orig="(90, 3)")

# Q22 area under v-t graph, 3 strips
Q22P = (("a train", 30, 10, [0, 30, 48, 60, 70, 78, 84], "m/s"), ("a cyclist", 60, 20, [0, 4, 6, 7.5, 9, 9.6, 10], "m/s"), ("a car", 12, 4, [0, 8, 14, 18, 22, 24, 26], "m/s"))
def q22():
    out = []
    for what, T, w, vs, u in Q22P:
        ends = vs[0::2]; mids = vs[1::2]; trap = sum(w/2*(ends[i] + ends[i + 1]) for i in range(3)); mid = sum(w*m for m in mids)
        trap = int(trap) if trap == int(trap) else trap; mid = int(mid) if mid == int(mid) else mid; assert trap != 1760
        pts = [[i*w/2, v] for i, v in enumerate(vs)]
        out.append(sh("new graph", f"[Velocity-time graph for {what}: a smooth increasing curve through (time s, velocity {u}) {', '.join(f'({dec(t)}, {dec(v)})' for t, v in pts)}]\n\nHere is a velocity-time graph for {what}.\n\nWork out an estimate for the distance {what} travelled in the first {T} seconds.\nUse 3 strips of equal width.\n\n(Total for Question 22 is 3 marks)", f"{trap} m (trapezia); the midpoint-rectangle method gives {mid} m",
          ms(("M1", f"for starting to find the area under the curve, eg 0.5 × {w} × {dec(ends[1])} (= {dec(w/2*ends[1])}) or 0.5 × {w} × ({dec(ends[1])} + {dec(ends[2])}), or a midpoint strip, eg {w} × {dec(mids[0])}", "Must have one correct expression"), ("M1", f"for a complete method, eg 0.5 × {w} × ({dec(ends[0])} + 2({dec(ends[1])} + {dec(ends[2])}) + {dec(ends[3])}) or {w} × ({' + '.join(dec(m) for m in mids)})", "Allow 1 error in y values used"), ("A1", f"for {trap}, or {mid} if it comes from the midpoint method")),
          [f"Strips of width {T} ÷ 3 = {w} s", f"Readings at t = 0, {w}, {2*w}, {3*w}: {', '.join(dec(e) for e in ends)}", f"Area = ½ × {w} × ({dec(ends[0])} + 2 × ({dec(ends[1])} + {dec(ends[2])}) + {dec(ends[3])}) = {trap} m"], ["Using strips of unequal width or the wrong number", "Misreading the scale", "Finding the gradient instead of the area"],
          figures=[{"type": "graph", "x_label": "Time (s)", "y_label": f"Velocity ({u})", "curve_points": pts}]))
    return out
U["Q22_U01"] = dict(type="graphs (area under velocity-time, trapezium rule)", method="Three equal strips, trapezia.", profile={"answer": "integer m"}, gen=q22, orig="1760")

# Q23 sketch quadratic with turning point in p
Q23P = ((1, 8, -3), (1, -10, -1), (-1, 4, 3))   # y = s x² + k p x + c, p > 0
def q23():
    out = []
    for s, k, c in Q23P:
        # completing the square: y = s(x + k p/(2s))² − k²p²/(4s) + c
        hx = F(-k, 2*s); hy_p2 = F(-k*k, 4*s)
        tp = f"({fs(hx) if hx != 1 else ''}p, {fs(hy_p2)}p² {'+' if c > 0 else '−'} {abs(c)})".replace("(1p", "(p").replace("(-1p", "(−p").replace("-", "−")
        quad = ("1st" if hx > 0 and hy_p2 > 0 else "2nd" if hx < 0 and hy_p2 > 0 else "3rd" if hx < 0 else "4th")
        assert (hy_p2 < 0 and c < 0) or (hy_p2 > 0 and c > 0)
        eq = f"y = {'−' if s < 0 else ''}x² {'+' if k > 0 else '−'} {abs(k)}px {'+' if c > 0 else '−'} {abs(c)}"
        sq = f"{'−' if s < 0 else ''}(x {'+' if k*s > 0 else '−'} {fs(abs(hx))}p)² {'+' if hy_p2 > 0 else '−'} {fs(abs(hy_p2))}p² {'+' if c > 0 else '−'} {abs(c)}".replace(" 1p)", " p)")
        out.append(sh("new quadratic" + (" (maximum)" if s < 0 else ""), f"Sketch the graph of\n\n{eq} where p > 0\n\nshowing the coordinates of the turning point, in terms of p, and the coordinates of the intercept with the y-axis.\nYou must show all your working.\n\n(Total for Question 23 is 5 marks)", f"{'∩' if s < 0 else 'U'}-shaped parabola with {'maximum' if s < 0 else 'minimum'} point {tp} in the {quad} quadrant and y-intercept (0, {c})".replace("(0, -", "(0, −"),
          ms(("B1", f"for a curve drawn with intercept at the point (0, {c})".replace("(0, -", "(0, −")), ("M1", f"for the start of a method to find the turning point, eg {sq.split(')²')[0]})² … or an x coordinate of {fs(hx)}p at the vertex".replace("-", "−")), ("M1", f"(dep) for a complete correct method to find the turning point, eg {sq}, or substitutes x = {fs(hx)}p into the equation".replace("-", "−")), ("B1", f"for turning point at {tp}"), ("C1", f"for a sketch of a {'∩' if s < 0 else 'U'}-shaped parabola with intercept (0, {c}) and turning point clearly shown at {tp} in the {quad} quadrant".replace("(0, -", "(0, −"), "A correct answer with no supportive working gets 0 marks")),
          [f"Complete the square: {eq[4:]} = {sq}".replace("-", "−"), f"Turning point {tp}", f"y-intercept: x = 0 gives y = {c}".replace("-", "−"), f"p > 0 puts the turning point in the {quad} quadrant"], [f"Not squaring the {fs(abs(hx))}p", "Wrong sign on the x coordinate", "Marking roots at the wrong places", "Drawing the wrong way up"],
          figures=[{"type": "axes", "x": "x", "y": "y"}]))
    return out
U["Q23_U01"] = dict(type="algebra (complete the square in terms of p, sketch)", method="Complete the square, intercept, quadrant.", profile={"answer": "sketch with TP in p"}, gen=q23, orig="(3p, −9p² − 7), (0, −7)")

ER = {
 "Q01_U01": ["Plotting at the ends of the classes instead of the midpoints (examiner report)", "Joining the last point back to the first (examiner report)"],
 "Q02_U02": ["Writing the digits as a whole number times a power, eg 8026 × 10^−4 (examiner report)"],
 "Q03_U01": ["Arcs drawn in places that are not needed, or construction lines missing (examiner report)"],
 "Q04_U02": ["Adding the probabilities instead of multiplying (examiner report)"],
 "Q05_U01": ["Dividing the total by each part of the ratio separately (examiner report)", "Giving the selling amount as a percentage of the cost, eg over 100% (examiner report)"],
 "Q06_U01": ["Finding the median wrongly, eg as the middle of the range (examiner report)", "Stating the difference in values without a comparison (examiner report)"],
 "Q07_U01": ["Using rounding bounds instead of truncation (examiner report)", "Giving an upper bound like …9 instead of the next value (examiner report)"],
 "Q08_U01": ["Choosing cos instead of tan, or writing tan the wrong way up (examiner report)"],
 "Q09_U01": ["Not simplifying the numbers, or adding them instead of multiplying (examiner report)"],
 "Q10_U01": ["Using the percentage reduction instead of 100 − reduction (examiner report)", "Increasing the sale price by the percentage (examiner report)"],
 "Q11_U01": ["Setting the sector area equal to the perimeter (examiner report)"],
 "Q12_U01": ["Adding the percentages together and using one multiplier (examiner report)", "Not rounding money to 2 decimal places (examiner report)"],
 "Q12_U02": ["Leaving the answer as the multiplier, eg 0.74 (examiner report)"],
 "Q13_U01": ["Assuming two of the lengths are equal (examiner report)"],
 "Q14_U01": ["Not showing the recurring nature of the decimal (examiner report)"],
 "Q15_U01": ["Not multiplying every term by the denominator (examiner report)", "Cancelling terms incorrectly across the fraction (examiner report)"],
 "Q16_U01": ["Finding the gradient between the two given points (examiner report)"],
 "Q17_U01": ["Substituting all three sides into ½ab sin C (examiner report)", "Errors rearranging the cosine rule (examiner report)"],
 "Q18_U01": ["Adding the tagged and untagged numbers (examiner report)", "Writing the ratio the wrong way round (examiner report)"],
 "Q19_U01": ["Errors forming the curved surface area in one variable (examiner report)"],
 "Q20_U01": ["Sign errors after substitution (examiner report)", "Not finding the y values or not pairing them (examiner report)"],
 "Q21_U01": ["Reflecting in the y-axis or translating (examiner report)", "One segment reflected wrongly (examiner report)"],
 "Q21_U02": ["Adding both numbers to the y coordinate (examiner report)", "Moving the wrong way horizontally (examiner report)"],
 "Q22_U01": ["Reading values from the graph incorrectly (examiner report)", "Not using 3 strips of equal width (examiner report)"],
 "Q23_U01": ["Not squaring the coefficient of p (examiner report)", "Marking incorrect roots on the sketch (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

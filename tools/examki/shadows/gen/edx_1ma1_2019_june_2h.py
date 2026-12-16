"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2019 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2019_JUNE_2H"
U = {}
x, m_, t_ = sp.symbols('x m t')
SKIP = {"Q03_U02": "1-mark assumption statement: the answer (the sample is representative) is the same whatever the numbers, so a shadow only repeats it.",
        "Q14_U02": "1-mark recall: what the gradient of a speed-time graph represents (acceleration); a shadow would only repeat the fact."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} marks)"
def r2(v, d): return f"{round(float(v) + 1e-12, d):.{d}f}"

# ---------------- Q01 inequalities ----------------
def q01a():
    out = []
    for a, b, c in [(9, 5, 12), (12, 7, 35), (11, 4, 28)]:
        v = F(c, a - b); assert v.denominator == 1 and v != 2
        out.append(sh("new coefficients", f"(a) Solve {a}n > {b}n + {c}\n\n(2)", f"n > {v}",
          ms(("M1", f"for a method to isolate terms in n in any inequality or equation, eg {a}n − {b}n > {c} or n = {v}", "Ignore incorrect inequality sign and accept \"=\" sign"), ("A1", "cao")),
          [f"{a}n − {b}n > {c}", f"{a-b}n > {c}", f"n > {v}"], ["Giving n = " + str(v) + " (not an inequality)", "Adding instead of subtracting the n terms"], cw="Solve"))
    return out
def q01b():
    out = []
    for lo, k, hi in [(-1, 2, 3), (-3, -1, 2), (0, 4, 5)]:
        a, b = lo - k, hi - k; ks = f"x {'+' if k > 0 else '−'} {abs(k)}"; assert (a, b) != (-5, 1) and a < 0
        out.append(sh("new double inequality", f"(b) On the number line below, show the set of values of x for which {lo} < {ks} ≤ {hi}\n\n(3)", f"{a} < x ≤ {b}: open circle at {a}, closed circle at {b}, joined by a line",
          ms(("M1", f"for {lo} {'−' if k > 0 else '+'} {abs(k)} < x ≤ {hi} {'−' if k > 0 else '+'} {abs(k)} ({a} < x ≤ {b})", f"A circle around {a} and {b} implies M1"),
             ("M1", f"for drawing a line from {a} to {b}", f"or (indep) for an open circle at either {lo} or {a} shown, or (indep) for a closed circle at {hi} or {b}"), ("A1", "cao")),
          [f"Subtract {k} from each part" if k > 0 else f"Add {abs(k)} to each part", f"{a} < x ≤ {b}", f"Open circle at {a} (not included), closed circle at {b} (included)"],
          ["Using the wrong type of circle at an end", "Only changing one side of the inequality"],
          figures=[{"type": "number_line", "min": -6, "max": 6}], cw="Show"))
    return out
U["Q01_U01"] = dict(type="algebra (linear inequality)", method="Collect the n terms on one side and divide.", profile={"answer": "n > integer"}, gen=q01a, orig="n > 2")
U["Q01_U02"] = dict(type="algebra (double inequality on a number line)", method="Do the same operation to all three parts, then show open/closed circles.", profile={"answer": "negative integer < x ≤ integer"}, gen=q01b, orig="−5 < x ≤ 1")

# ---------------- Q02 draw a straight line ----------------
def q02():
    out = []
    for mm, c, x0, x1 in [(3, -4, -1, 3), (2, 1, -3, 2), (4, -5, -1, 3)]:
        pts = [(v, mm * v + c) for v in range(x0, x1 + 1)]; assert (mm, c) != (2, -3)
        eq = f"y = {mm}x {'+' if c > 0 else '−'} {abs(c)}"
        out.append(sh("new line and x range", f"On the grid below, draw the graph of {eq} for values of x from {x0} to {x1}" + tot(2, 3), f"Straight line through " + ", ".join(f"({a}, {b})" for a, b in pts),
          ms(("B3", f"for a correct line between x = {x0} and x = {x1}"), ("B2", f"for a correct straight line segment through at least 3 of " + ", ".join(f"({a}, {b})" for a, b in pts), f"or for all of these points plotted but not joined, OR for a line drawn with a positive gradient through (0, {c}) and clear intention to use a gradient of {mm}"),
             ("B1", f"for at least 2 correct points stated or plotted OR for a line drawn with a positive gradient through (0, {c}) OR a line with gradient {mm}")),
          [f"Make a table of values for x = {x0} to {x1}", "Plot the points", "Join them with a ruled straight line"], ["Plotting the points but not joining them", f"Using a gradient of {-mm} or 1/{mm}"],
          figures=[{"type": "blank_grid", "x_axis": {"min": x0 - 1, "max": x1 + 1}, "y_axis": {"min": min(b for _, b in pts) - 1, "max": max(b for _, b in pts) + 1}}], cw="Draw"))
    return out
U["Q02_U01"] = dict(type="algebra (graphs: straight lines)", method="Make a table of values, plot and join with a straight line.", profile={"answer": "integer points on a line"}, gen=q02, orig="line through (−2, −7) to (4, 5)")

# ---------------- Q03 sample proportion ----------------
def q03():
    out = []
    for nm, tot_, s, rows, k in [("Ravi", 240, 40, [("Zoo", 12), ("Museum", 9), ("Beach", 11), ("Ice rink", 8)], 0), ("Jo", 150, 25, [("Cinema", 6), ("Bowling", 7), ("Climbing wall", 4), ("Aquarium", 8)], 1), ("Priya", 210, 35, [("Castle", 9), ("Farm", 15), ("Science centre", 6), ("Lake", 5)], 1)]:
        assert sum(v for _, v in rows) == s
        v = F(rows[k][1] * tot_, s); assert v.denominator == 1 and v != 65
        tbl = "\n".join(f"| {p} | {n} |" for p, n in rows)
        out.append(sh("new trip and sample", f"{nm} is planning a day trip for {tot_} students.\n{nm} asks a sample of {s} students where they want to go.\nEach student chooses one place.\nThe table shows information about the results.\n\n| Place | Number of students |\n{tbl}\n\n(i) Work out how many of the {tot_} students you think will want to go to the {rows[k][0]}.\n\n(2)", str(v),
          ms(("M1", f"for working with proportion eg {rows[k][1]} ÷ {s} × {tot_} (= {v})"), ("A1", "cao")),
          [f"{rows[k][1]} out of {s} = {fs(F(rows[k][1], s))}", f"{fs(F(rows[k][1], s))} × {tot_} = {v}"], [f"Using the total of the table instead of {s}", "Adding instead of scaling"], cw="Work out"))
    return out
U["Q03_U01"] = dict(type="statistics (sampling and proportion)", method="Scale the sample proportion up to the whole population.", profile={"answer": "whole number"}, gen=q03, orig="65")

# ---------------- Q04 cuboid and cups ----------------
def q04():
    out = []
    for (l, w, h), fr, cup in [((25, 8, 18), F(3, 4), 280), ((40, 5, 21), F(2, 3), 250), ((32, 9, 15), F(3, 5), 400)]:
        V = l * w * h; water = V * fr; n = math.floor(water / cup); assert water.denominator == 1 and n != 8 and water % cup != 0
        out.append(sh("new dimensions, fraction and cup size", f"A container is in the shape of a cuboid.\nThe container is {fs(fr)} full of water.\nA cup holds {cup} ml of water.\n\nWhat is the greatest number of cups that can be completely filled with water from the container?" + tot(4, 4), str(n),
          ms(("P1", f"for working with volume of the cuboid, eg {l} × {w} × {h} (= {V})", "For P marks, ignore attempts at unit conversion"), ("P1", f"for \"{V}\" × {fs(fr)} (= {int(water)})"),
             ("P1", f"(dep on P2) for \"{int(water)}\" ÷ {cup} (= {dec(round(water / cup, 2))}...)", f"OR for {cup} × {n} (= {cup*n}) or {cup} × {n+1} (= {cup*(n+1)})"), ("A1", "cao")),
          [f"Volume = {l} × {w} × {h} = {V} cm³ = {V} ml", f"Water = {fs(fr)} × {V} = {int(water)} ml", f"{int(water)} ÷ {cup} = {dec(round(water/cup,2))}...", f"Round down: {n} cups"],
          [f"Rounding {dec(round(water/cup,2))} up to {n+1}", "Using the full container", "Converting cm³ to ml wrongly"],
          figures=[{"type": "solid_diagram", "description": "cuboid", "length_labels": {"length": f"{l} cm", "width": f"{w} cm", "height": f"{h} cm"}, "caption": "Diagram NOT accurately drawn"}], cw="What is"))
    return out
U["Q04_U01"] = dict(type="geometry problem solving (volume and capacity)", method="Find the cuboid volume, take the fraction, divide by the cup size and round down.", profile={"answer": "whole number from rounding down"}, gen=q04, orig="8")

# ---------------- Q05 right-angled trig ----------------
def q05():
    out = []
    for hyp, ang, fn in [(14, 52, "sin"), (20, 27, "cos"), (11, 61, "sin")]:
        v = hyp * (math.sin if fn == "sin" else math.cos)(math.radians(ang)); s = r2(v, 2); assert s[-1] != "0" and s != "9.85"
        side = "opposite" if fn == "sin" else "adjacent to"
        out.append(sh("new lengths and angle" + (" (AB adjacent, cos)" if fn == "cos" else ""), f"ABC is a right-angled triangle.\nAngle ABC = 90°\nAC = {hyp} cm\nAngle {'ACB' if fn == 'sin' else 'BAC'} = {ang}°\n\nCalculate the length of AB.\nGive your answer correct to 2 decimal places.\n\n____ cm" + tot(5, 2), s,
          ms(("M1", f"for {fn} ({ang}) = AB/{hyp} oe", "or alternative method to find AB"), ("A1", f"for an answer in the range {r2(v-0.08,2)} to {r2(v+0.07,2)}")),
          [f"AB is {side} the {ang}° angle and AC is the hypotenuse", f"AB = {hyp} × {fn} {ang}°", f"= {s} cm"], ["Using the wrong trig ratio", "Calculator in radians", "Rounding to the wrong accuracy"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "right-angled triangle ABC, right angle at B", "length_labels": {"AC": f"{hyp} cm"}, "angle_labels": {"ACB" if fn == "sin" else "BAC": f"{ang}°"}}], cw="Calculate"))
    return out
U["Q05_U01"] = dict(type="geometry with a diagram (trigonometry)", method="Choose sin or cos from the sides involved and rearrange for AB.", profile={"answer": "2 d.p."}, gen=q05, orig="9.85")

# ---------------- Q06 truncation ----------------
def q06():
    out = []
    for v in ["6.2", "15.7", "0.48"]:
        a = F(v); step = F(1, 10 ** len(v.split('.')[1])); b = a + step
        out.append(sh("new truncated value", f"Sally used her calculator to work out the value of a number y.\nThe answer on her calculator display began\n{v}\n\nComplete the error interval for y.\n\n____ ≤ y < ____" + tot(6, 2), f"{v} ≤ y < {dec(b)}",
          ms(("B1", f"for {v} in the correct position"), ("B1", f"for {dec(b)} in the correct position", f"Accept {dec(b - step/10)} or {dec(b - step/10)}9...")),
          ["The display began " + v + ", so the number was cut off (truncated), not rounded", f"y is at least {v} and less than {dec(b)}"], [f"Using rounding bounds {dec(a - step/2)} and {dec(a + step/2)}", "Using ≤ at both ends"], cw="Complete"))
    return out
U["Q06_U01"] = dict(type="maths calculation (error intervals, truncation)", method="A truncated value gives an interval from the value up to the next step.", profile={"answer": "error interval"}, gen=q06, orig="8.3 ≤ y < 8.4")

# ---------------- Q07 shared ratio ----------------
def q07():
    out = []
    for T, a, b, k, names in [(450, 3, 4, F(1, 2), ("Asha", "Bilal", "Cara", "Dev")), (600, 4, 9, F(3, 2), ("Amir", "Beth", "Cole", "Dina")), (510, 2, 5, F(5, 2), ("Ali", "Bea", "Cal", "Dee"))]:
        parts = [a, b, k * a, k * a]; s = sum(parts); ben = T * b / s; assert ben.denominator == 1 and ben != 168
        A, B, C, D = names
        out.append(sh("new total, ratio and multiplier", f"£{T} is shared between {A}, {B}, {C} and {D}.\nThe ratio of the amount {A} gets to the amount {B} gets is {a} : {b}\n{C} and {D} each get {dec(k)} times the amount {A} gets.\n\nWork out the amount of money that {B} gets.\n\n£____" + tot(7, 4), str(int(ben)),
          ms(("P1", f"for working with ratio to find the amount for {C} or {D}, eg {dec(k)} × {a} (= {dec(k*a)}) or ({A}, {B}, {C}, {D} =) {a}, {b}, {dec(k*a)}, {dec(k*a)} oe", f"OR for suitable expressions linking {A} with {C} or {D}, eg {A} = x, {C} = {dec(k)}x"),
             ("P1", f"for \"{a} + {b} + {dec(k*a)} + {dec(k*a)}\" (= {dec(s)})", f"OR adds 4 suitable expressions, eg x + {dec(F(b, a))}x + {dec(k)}x + {dec(k)}x"), ("P1", f"for a complete process to find the amount of money, eg {T} ÷ \"{dec(s)}\" × {b}"), ("A1", "cao")),
          [f"Ratio {A} : {B} : {C} : {D} = {a} : {b} : {dec(k*a)} : {dec(k*a)}", f"Total parts = {dec(s)}", f"{B} gets {T} ÷ {dec(s)} × {b} = £{int(ben)}"],
          [f"Sharing in the ratio {a} : {b} only", f"Using {dec(k)} as the share for {C} and {D}", f"Adding {dec(k*a)} only once"], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="maths calculation (ratio problem solving)", method="Write all four shares as one ratio, add the parts and scale.", profile={"givens": "money, ratio, decimal multiplier", "answer": "whole pounds"}, gen=q07, orig="168")

# ---------------- Q08 standard form ----------------
def sform(v):
    e = math.floor(math.log10(abs(v))); return f"{dec(F(str(v)) / F(10) ** e)} × 10^{str(e).replace('-', '−')}"
def q08a():
    out = []
    for v in ["0.000748", "0.0391", "0.00206"]:
        s = sform(float(v)); assert F(s.split(' × ')[0]) * F(10) ** int(s.split('^')[1].replace('−', '-')) == F(v)
        out.append(sh("new number", f"(a) Write {v} in standard form.\n\n(1)", s, ms(("B1", "cao")), [f"Move the decimal point to get a number between 1 and 10", s], ["Wrong sign of the power", "Power out by one"], cw="Write"))
    return out
def q08b():
    out = []
    for a, e in [("2.307", 4), ("6.81", 2), ("3.045", 3)]:
        v = F(a) * 10 ** e; assert v.denominator == 1
        out.append(sh("new number", f"(b) Write {a} × 10^{e} as an ordinary number.\n\n(1)", str(int(v)), ms(("B1", "cao")), [f"Multiply {a} by 10^{e}: move the decimal point {e} places right", str(int(v))], ["Moving the decimal point the wrong way", "Missing a zero"], cw="Write"))
    return out
U["Q08_U01"] = dict(type="maths calculation (standard form)", method="Write as a number from 1 to 10 times a power of 10.", profile={"answer": "standard form with a negative power"}, gen=q08a, orig="5.62 × 10^−3")
U["Q08_U02"] = dict(type="maths calculation (standard form)", method="Multiply out the power of 10.", profile={"answer": "whole number"}, gen=q08b, orig="1452")

# ---------------- Q09 similarity ratios ----------------
def rat(p, q):
    g = math.gcd(p, q); return f"{p//g} : {q//g}"
def q09a():
    out = []
    for pc in [70, 80, 95]:
        r = rat(100 ** 2, pc ** 2); assert r != "100 : 81"
        out.append(sh("new percentage", f"The circumference of circle B is {pc}% of the circumference of circle A.\n\n(a) Find the ratio of the area of circle A to the area of circle B.\n\n(2)", r,
          ms(("M1", f"for a scale factor of {dec(F(pc,100))} oe used", f"OR for {rat(100, pc)} oe OR {rat(pc*pc, 10000)} oe OR {dec(F(pc*pc,100))}%"), ("A1", f"for {r} oe", f"eg 1 : {dec(F(pc*pc, 10000))}")),
          [f"Length scale factor A to B = {dec(F(pc,100))}", f"Area scale factor = {dec(F(pc,100))}² = {dec(F(pc*pc,10000))}", f"Area A : area B = 1 : {dec(F(pc*pc,10000))} = {r}"], [f"Giving {rat(100, pc)} (not squaring)", "Giving the ratio the wrong way round"], cw="Find"))
    return out
def q09b():
    out = []
    for pc, (e, f) in [(21, (11, 10)), (69, (13, 10)), (96, (7, 5))]:
        assert F(e * e, f * f) == 1 + F(pc, 100) and (e, f) != (6, 5)
        out.append(sh("new percentage", f"Square E has sides of length e cm.\nSquare F has sides of length f cm.\nThe area of square E is {pc}% greater than the area of square F.\n\n(b) Work out the ratio e : f\n\n(2)", f"{e} : {f}",
          ms(("P1", f"for {dec(1 + F(pc,100))} oe used as the scale factor or {dec(F(e,f))} oe", f"OR for {100+pc} : 100 oe OR {f} : {e} oe"), ("A1", f"for {e} : {f} oe", f"eg {dec(F(e,f))} : 1")),
          [f"Area scale factor = {dec(1 + F(pc,100))}", f"Length scale factor = √{dec(1 + F(pc,100))} = {dec(F(e,f))}", f"e : f = {e} : {f}"], [f"Giving {100+pc} : 100 (not square rooting)", f"Using {pc}% as the scale factor"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="geometry (similar shapes: area ratio)", method="Square the length scale factor to get the area ratio.", profile={"answer": "integer ratio"}, gen=q09a, orig="100 : 81")
U["Q09_U02"] = dict(type="geometry (similar shapes: length ratio)", method="Square root the area scale factor to get the length ratio.", profile={"answer": "integer ratio"}, gen=q09b, orig="6 : 5")

# ---------------- Q10 tree diagram ----------------
Q10 = [("Tom", "bus", F(12, 100), ("Monday", "Tuesday")), ("Zara", "ferry", F(35, 100), ("Saturday", "Sunday")), ("Kemi", "tram", F(8, 100), ("Wednesday", "Thursday"))]
def q10_stem(i):
    nm, veh, p, (d1, d2) = Q10[i]
    return nm, veh, p, d1, d2, f"{nm} travels to work by {veh} every day.\nThe probability that the {veh} will be late on any day is {dec(p)}\n\n"
def q10a():
    out = []
    for i in range(3):
        nm, veh, p, d1, d2, s = q10_stem(i); q = 1 - p
        out.append(sh("new probability and context", s + f"(a) Complete the probability tree diagram for {d1} and {d2}.\n\n(2)", f"{d1}: not late {dec(q)}; {d2}: late {dec(p)}, not late {dec(q)}, late {dec(p)}, not late {dec(q)}",
          ms(("M1", f"for 1 − {dec(p)} (= {dec(q)})"), ("A1", f"fully correct diagram: {dec(p)}, {dec(q)}, {dec(p)}, {dec(q)}, {dec(q)}")),
          [f"P(not late) = 1 − {dec(p)} = {dec(q)}", "The same probabilities go on every pair of branches"], ["Changing the probabilities on the second day", "Not making each pair of branches sum to 1"],
          figures=[{"type": "tree_diagram", "levels": [d1, d2], "branches": ["late", "not late"], "given": {f"{d1} late": dec(p)}}], cw="Complete"))
    return out
def q10b():
    out = []
    for i in range(3):
        nm, veh, p, d1, d2, s = q10_stem(i); q = 1 - p; v = 1 - q * q; assert v != F(2775, 10000)
        out.append(sh("new probability and context", s + f"(b) Work out the probability that the {veh} will be late on at least one of these two days.\n\n(3)", dec(v),
          ms(("M1", f"for one correct product eg {dec(p)} × {dec(p)} (= {dec(p*p)}) or {dec(p)} × {dec(q)} (= {dec(p*q)}) or {dec(q)} × {dec(q)} (= {dec(q*q)})", "ft their diagram provided probabilities are less than 1"),
             ("M1", f"for a complete method eg \"{dec(p*p)}\" + 2 × \"{dec(p*q)}\" OR 1 − \"{dec(q*q)}\" oe"), ("A1", f"{dec(v)} oe")),
          [f"P(not late both days) = {dec(q)} × {dec(q)} = {dec(q*q)}", f"P(at least one late) = 1 − {dec(q*q)} = {dec(v)}"], [f"Adding {dec(p)} + {dec(p)}", "Only counting late on both days", "Missing one of the two 'late once' routes"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="statistics (tree diagrams)", method="Each pair of branches sums to 1; the same probabilities repeat.", profile={"answer": "2 d.p. probabilities"}, gen=q10a, orig="0.85, 0.15, 0.85, 0.15, 0.85")
U["Q10_U02"] = dict(type="statistics (tree diagrams)", method="P(at least one) = 1 − P(none).", profile={"answer": "4 d.p. probability"}, gen=q10b, orig="0.2775")

# ---------------- Q11 cumulative frequency ----------------
Q11 = [(80, "office workers", "take to get to work", 20, [4, 18, 30, 16, 10, 2], 70), (40, "students", "spend on homework in a week", 20, [3, 9, 14, 8, 5, 1], 50), (200, "runners", "take to finish a fun run", 10, [12, 38, 70, 50, 22, 8], 45)]
def q11_data(i):
    n, who, what, w, fr, X = Q11[i]; assert sum(fr) == n
    cf = [sum(fr[:j + 1]) for j in range(len(fr))]; ub = [w * (j + 1) for j in range(len(fr))]
    j = X // w; lo_cf = cf[j - 1]; rd = lo_cf + F(X - w * j, w) * fr[j]; pct = (n - rd) / n * 100
    rows = "\n".join(f"| {w*j} < t ≤ {w*(j+1)} | {f} |" for j, f in enumerate(fr))
    stem = f"The grouped frequency table gives information about the times, in minutes, that {n} {who} {what}.\n\n| Time (t minutes) | Frequency |\n{rows}\n\n"
    return n, who, w, fr, X, cf, ub, rd, pct, stem
def q11a():
    out = []
    for i in range(3):
        n, who, w, fr, X, cf, ub, rd, pct, stem = q11_data(i)
        out.append(sh("new frequency table", stem + "(a) Complete the cumulative frequency table.\n\n(1)", ", ".join(map(str, cf)), ms(("B1", "cao")), ["Add the frequencies as you go down the table"], ["Writing the frequencies again", "Adding the class widths"], cw="Complete"))
    return out
def q11b():
    out = []
    for i in range(3):
        n, who, w, fr, X, cf, ub, rd, pct, stem = q11_data(i)
        pts = ", ".join(f"({u}, {c})" for u, c in zip(ub, cf))
        out.append(sh("new frequency table", stem + "Cumulative frequency table: " + ", ".join(f"t ≤ {u}: {c}" for u, c in zip(ub, cf)) + "\n\n(b) On the grid, draw the cumulative frequency graph for this information.\n\n(2)", f"Points plotted at {pts}, joined by a curve or line segments",
          ms(("M1", "for 5 or 6 of their points plotted correctly from a cf table", "Ignore to the left of the first point and right of the last point"), ("A1", "for a fully correct graph", "Accept a smooth curve or line segments"),
             ("SC B1", "if 5 or 6 of their points plotted not at end but consistent within each interval and joined by a curve or line segments providing no gradient is negative")),
          ["Plot each cumulative frequency at the upper end of its class", "Join with a smooth curve or line segments"], ["Plotting at the midpoints of the classes", "Plotting the frequencies instead of cumulative frequencies"], cw="Draw"))
    return out
def q11c():
    out = []
    for i in range(3):
        n, who, w, fr, X, cf, ub, rd, pct, stem = q11_data(i); assert rd.denominator == 1 and pct != F(15, 2)
        rows = ", ".join(f"{int(r)} gives {dec((n - r) / n * 100)}%" for r in range(int(rd) - 2, int(rd) + 3))
        out.append(sh("new frequency table and reading", stem + "Cumulative frequency graph drawn from: " + ", ".join(f"({u}, {c})" for u, c in zip(ub, cf)) + f" (points joined with line segments)\n\n(c) Use your graph to find an estimate for the percentage of these {who} who take more than {X} minutes.\n\n____%\n\n(3)", dec(pct),
          ms(("M1", f"for a clear method to read off the cf graph at {X}", f"Sight of {int(rd)} or {n - int(rd)} implies M1"), ("M1", f"for a full method to find the percentage eg ({n} − \"{int(rd)}\") ÷ {n} × 100"), ("A1", f"for {dec(pct)} or ft cf graph", f"Readings: {rows}")),
          [f"Read the graph at t = {X}: about {int(rd)}", f"More than {X} minutes: {n} − {int(rd)} = {n - int(rd)}", f"{n - int(rd)} ÷ {n} × 100 = {dec(pct)}%"], [f"Giving the percentage who take less than {X} minutes", "Reading from the wrong axis", "Giving the number, not the percentage"], cw="Use"))
    return out
U["Q11_U01"] = dict(type="statistics (cumulative frequency)", method="Running totals of the frequencies.", profile={"answer": "whole numbers"}, gen=q11a, orig="5, 35, 55, 70, 78, 80")
U["Q11_U02"] = dict(type="statistics (cumulative frequency)", method="Plot cumulative frequency at the upper class bounds and join.", profile={"answer": "graph"}, gen=q11b, orig="cf graph")
U["Q11_U03"] = dict(type="statistics (cumulative frequency)", method="Read the graph at the value, subtract from the total and convert to a percentage.", profile={"answer": "percentage to 1 d.p."}, gen=q11c, orig="7.5")

# ---------------- Q12 sector perimeter from area ----------------
def q12():
    out = []
    for r, A in [(9, 50), (6, 25), (11, 70)]:
        ang = A * 360 / (math.pi * r * r); arc = 2 * A / r; per = 2 * r + arc; s = f"{per:#.3g}"; assert s != "25.4"
        out.append(sh("new radius and area", f"OAB is a sector of a circle with centre O and radius {r} cm.\n\nThe area of the sector is {A} cm²\n\nCalculate the perimeter of the sector.\nGive your answer correct to 3 significant figures.\n\n____ cm" + tot(12, 4), s,
          ms(("P2", f"for finding the size of the angle eg {A} × 360 ÷ (π × {r}²) (= {ang:.2f}...)", f"or for working with proportion, eg {A}/{r*r}π (= {A/(math.pi*r*r):.4f}...)"), ("P1", f"(P1 for finding the area of the circle eg π × {r}² (= {math.pi*r*r:.1f}...))", "May be embedded"),
             ("P1", f"(dep on P2) for a process to find the arc length, eg \"{ang:.2f}\"/360 × π × 2 × {r} (= {arc:.3f}...)"), ("A1", f"for answer in the range {math.floor(per)} to {per:.2f}")),
          [f"Angle = {A} ÷ (π × {r}²) × 360 = {ang:.2f}°", f"Arc = {ang:.2f}/360 × 2π × {r} = {arc:.3f} cm", f"Perimeter = {r} + {r} + {arc:.3f} = {s} cm"], ["Giving the arc length only (forgetting the two radii)", "Using the area formula for the arc", "Using the diameter instead of the radius"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "sector OAB, centre O", "length_labels": {"OA": f"{r} cm", "OB": f"{r} cm"}}], cw="Calculate"))
    return out
U["Q12_U01"] = dict(type="geometry with a diagram (sectors)", method="Find the angle from the area, then the arc length, then add the two radii.", profile={"answer": "3 s.f."}, gen=q12, orig="25.4")

# ---------------- Q13 algebraic fractions show that ----------------
def q13():
    out = []
    for k, p, q, s in [(4, 3, 1, -2), (3, 4, -5, -3), (5, 2, -3, -4)]:   # k + [(x+p) ÷ ((x+p)(x+s)/(x+q))]
        quad = sp.expand((x + p) * (x + s)); e = sp.together(k + (x + p) / (quad / (x + q))); e = sp.factor(sp.cancel(e))
        num, den = sp.fraction(sp.cancel(k + (x + q) / (x + s)))
        num, den = sp.expand(num), sp.expand(den)
        assert sp.simplify(e - num / den) == 0
        a, b = num.coeff(x, 1), -num.coeff(x, 0); c, d = den.coeff(x, 1), -den.coeff(x, 0); assert b > 0 and d > 0 and (a, b, c, d) != (7, 13, 1, 2)
        qs = str(quad).replace('**2', '²').replace('*', '')
        xq = f"x {'+' if q > 0 else '−'} {abs(q)}"; xs = f"x − {abs(s)}"
        out.append(sh("new expression", f"Show that {k} + (x + {p}) ÷ [({qs})/({xq})] simplifies to (ax − b)/(cx − d) where a, b, c and d are integers." + tot(13, 4), f"({a}x − {b})/({'' if c == 1 else c}x − {d})",
          ms(("B1", f"for factorising eg (x + {p})({xs})"), ("M1", f"for a method to divide (x + {p}) by the algebraic fraction, eg (x + {p}) × ({xq})/({qs})", "Condone incorrect factorising"),
             ("M1", f"for finding 2 fractions with a common denominator or a single fraction, eg {k}({xs})/({xs}) + ({xq})/({xs})", "Condone incorrect factorising"), ("A1", f"({a}x − {b})/({xs})")),
          [f"{qs} = (x + {p})({xs})", f"(x + {p}) ÷ (x + {p})({xs})/({xq}) = ({xq})/({xs})", f"{k} + ({xq})/({xs}) = [{k}({xs}) + {xq}]/({xs})", f"= ({a}x − {b})/({xs})"],
          ["Multiplying by the fraction instead of its reciprocal", "Adding k to the numerator only", "Sign errors expanding k(x − d)"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="algebra show-that (algebraic fractions)", method="Factorise, divide by multiplying by the reciprocal, cancel and add over a common denominator.", profile={"answer": "(ax − b)/(x − d)"}, gen=q13, orig="(7x − 13)/(x − 2)")

# ---------------- Q14 speed-time graph ----------------
Q14 = [((0, 3, 10, 16, 19), 10, "car"), ((0, 6, 13, 17, 18), 10, "cyclist"), ((0, 2, 8, 16, 22), 15, "train")]
def pchip(vs, h=5):
    """Monotone cubic (PCHIP-style) through equally spaced readings; returns slopes at knots and an evaluator."""
    d = [F(vs[j + 1] - vs[j], h) for j in range(len(vs) - 1)]
    m = [d[0]] + [(2 / (1 / d[j - 1] + 1 / d[j]) if d[j - 1] * d[j] > 0 else F(0)) for j in range(1, len(d))] + [d[-1]]
    def ev(tt):
        j = min(int(tt // h), len(d) - 1); s_ = F(tt - j * h, h)
        h00, h10, h01, h11 = 2*s_**3 - 3*s_**2 + 1, s_**3 - 2*s_**2 + s_, -2*s_**3 + 3*s_**2, s_**3 - s_**2
        return h00 * vs[j] + h10 * h * m[j] + h01 * vs[j + 1] + h11 * h * m[j + 1]
    return m, ev
def q14_curve(i):
    vs, tg, who = Q14[i]
    m, ev = pchip(vs)
    pts = [[k, round(float(ev(F(k, 2))), 2)] for k in range(0, 41)]
    for a, b in zip(pts, pts[1:]): assert b[1] >= a[1]
    g = m[tg // 5]
    return vs, tg, who, None, g, [[p[0] / 2, p[1]] for p in pts]
def q14_stem(who, pts):
    return (f"A {who} moves from rest.\nThe graph gives information about the speed, v metres per second, of the {who} t seconds after starting to move.\n\n", [{"type": "curve_graph", "x_label": "Time (seconds)", "y_label": "Speed (m/s)", "x_axis": {"min": 0, "max": 20, "minor_step": 1}, "y_axis": {"min": 0, "max": 25, "minor_step": 1}, "points": pts, "smooth": True}])
def q14a():
    out = []
    for i in range(3):
        vs, tg, who, poly, g, pts = q14_curve(i); gv = float(g); assert abs(gv - 0.83) > 0.1
        s, fig = q14_stem(who, pts)
        out.append(sh("new curve and time", s + f"(a) (i) Calculate an estimate of the gradient of the graph at t = {tg}\n\n(3)", f"{gv:.2f} (accept {gv-0.2:.1f} to {gv+0.2:.1f})",
          ms(("B1", f"for a tangent drawn at t = {tg}", "No tangent scores 0 marks"), ("M1", "full method to use the tangent to find the gradient (vertical change ÷ horizontal change)", f"This mark can be awarded if the tangent is drawn at t ≠ {tg}"), ("A1", f"for answer in the range {gv-0.2:.1f} to {gv+0.2:.1f}")),
          [f"Draw a tangent to the curve at t = {tg}", "Pick two points far apart on the tangent", "Gradient = change in v ÷ change in t"], ["Using a chord from the origin instead of a tangent", "Reading v ÷ t at the point"], figures=fig, cw="Calculate"))
    return out
def q14b():
    out = []
    for i in range(3):
        vs, tg, who, poly, g, pts = q14_curve(i); est = F(5, 2) * (vs[0] + 2 * (vs[1] + vs[2] + vs[3]) + vs[4]); assert est != 220
        s, fig = q14_stem(who, pts)
        strips = [f"({vs[j]} + {vs[j+1]})/2 × 5 (= {dec(F(vs[j]+vs[j+1], 2) * 5)})" for j in range(4)]
        out.append(sh("new curve", s + f"(b) Work out an estimate for the distance the {who} travels in the first 20 seconds of its journey.\nUse 4 strips of equal width.\n\n____ m\n\n(3)", dec(est),
          ms(("P1", f"for splitting the area into strips and correct process to find the area of one strip, eg {strips[1]}", f"Readings {', '.join(map(str, vs))}"), ("P1", "for a complete process using at least 4 strips to find the area under the curve", "Allow one error in the reading of speeds"),
             ("A1", f"for answer in the range {dec(est-5)} to {dec(est+5)} from correct working using at least 4 strips")),
          [f"Read v at t = 0, 5, 10, 15, 20: {', '.join(map(str, vs))}", "Area of each trapezium = (a + b)/2 × 5", " + ".join(dec(F(vs[j]+vs[j+1], 2)*5) for j in range(4)) + f" = {dec(est)} m"], ["Using strips of the wrong width", "Using triangles and rectangles that do not follow the curve", "Forgetting the first strip"], figures=fig, cw="Work out"))
    return out
U["Q14_U01"] = dict(type="algebra (graphs: gradient of a curve)", method="Draw a tangent and find its gradient.", profile={"answer": "decimal gradient range"}, gen=q14a, orig="0.83")
U["Q14_U03"] = dict(type="algebra (graphs: area under a curve)", method="Split into 4 trapezia of equal width and add their areas.", profile={"answer": "whole or half metres"}, gen=q14b, orig="220")

# ---------------- Q15 change the subject ----------------
def q15():
    out = []
    for lhs, a, b, c in [("f", 2, 5, -4), ("k", 4, -3, 2), ("f", 5, 1, -2)]:
        L = sp.symbols(lhs); sol = sp.solve(sp.Eq(L, (a * m_ + b) / (m_ + c)), m_)[0]
        num = f"{a}m {'+' if b > 0 else '−'} {abs(b)}"; den = f"m {'+' if c > 0 else '−'} {abs(c)}"
        n2, d2 = sp.fraction(sp.together(sol)); ans = f"m = ({str(sp.expand(n2)).replace('*','')})/({str(sp.expand(d2)).replace('*','')})"
        assert ans != "m = (f + 4)/(f − 3)"
        out.append(sh("new formula", f"Make m the subject of the formula {lhs} = ({num})/({den})" + tot(15, 3), ans,
          ms(("M1", f"for multiplying both sides by {den}, eg {lhs}({den}) = {num}", "Condone missing brackets for this mark only"), ("M1", f"(dep) for a method to rearrange the formula to isolate terms in m in a correct equation, eg {lhs}m − {a}m = ..."), ("A1", f"for {ans} oe")),
          [f"{lhs}({den}) = {num}", f"Expand and collect m terms on one side", f"Factorise: m({lhs} − {a}) = ...", ans], ["Not multiplying every term by the denominator", "Not factorising out m", "Sign errors when moving terms"], cw="Make"))
    return out
U["Q15_U01"] = dict(type="algebra (rearranging formulae)", method="Multiply up, collect the m terms, factorise and divide.", profile={"answer": "algebraic fraction"}, gen=q15, orig="m = (f + 4)/(f − 3)")

# ---------------- Q16 perpendicular line ----------------
def q16():
    out = []
    for (k, a, b), (px, py) in [((2, 5, -3), (4, -2)), ((4, 3, 1), (-6, 5)), ((5, 2, -4), (2, -3))]:
        mL = F(a, k); mp = -1 / mL; c = py - mp * px
        assert (mp, c) != (F(-3, 4), F(-11, 4)) and c != 0
        ans = f"y = {fs(mp).replace('-', '−')}x {'+' if c > 0 else '−'} {fs(abs(c))}"
        out.append(sh("new line and point", f"The straight line L has the equation {k}y = {a}x {'+' if b > 0 else '−'} {abs(b)}\nThe point A has coordinates ({px}, {py})\n\nFind an equation of the straight line that is perpendicular to L and passes through A." + tot(16, 3), ans,
          ms(("M1", f"for identifying gradient of L as {fs(mL)}", "Ignore constant term"), ("M1", f"for beginning a method to find the gradient of the perpendicular line, eg {fs(mL)} × m = −1 or identifies gradient of perpendicular line as {fs(mp)}", "Can ft providing gradient is clearly stated"),
             ("A1", f"for {ans} or any equivalent equation", f"eg y − {py} = {fs(mp)}(x − {px})")),
          [f"L: y = {fs(mL)}x + ..., gradient {fs(mL)}", f"Perpendicular gradient = −1 ÷ {fs(mL)} = {fs(mp)}", f"Substitute A: {py} = {fs(mp)} × {px} + c, c = {fs(c)}", ans], [f"Using {a} as the gradient (not dividing by {k})", "Using the negative but not the reciprocal", "Substituting the coordinates the wrong way round"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="algebra (perpendicular lines)", method="Gradient of L, negative reciprocal, then substitute the point.", profile={"answer": "y = mx + c with fractions"}, gen=q16, orig="y = −3/4x − 11/4")

# ---------------- Q17 two ratios ----------------
Q17 = [((2, 3), (4, 5)), ((3, 4), (1, 5)), ((5, 8), (2, 7))]
def q17_stem(i):
    (s, l), (r, y) = Q17[i]
    return s, l, r, y, f"There are some small cubes and some large cubes in a bag.\nThe cubes are red or the cubes are yellow.\nThe ratio of the number of small cubes to the number of large cubes is {s} : {l}\nThe ratio of the number of red cubes to the number of yellow cubes is {r} : {y}\n\n"
def q17a():
    out = []
    for i in range(3):
        s, l, r, y, st = q17_stem(i); n = math.lcm(s + l, r + y); assert n != 88
        out.append(sh("new ratios", st + f"(a) Explain why the least possible number of cubes in the bag is {n}\n\n(1)", f"The total must be a multiple of {s+l} and of {r+y}; the LCM of {s+l} and {r+y} is {n}",
          ms(("C1", f"For stating the LCM of ({s}+{l}) and ({r}+{y}) is {n} or there is no smaller multiple of {s+l} and {r+y} (than {n})")),
          [f"Total is a multiple of {s} + {l} = {s+l}", f"Total is a multiple of {r} + {y} = {r+y}", f"Smallest common multiple = {n}"], [f"Multiplying {s+l} × {r+y} without checking for a smaller common multiple" if math.gcd(s+l, r+y) > 1 else "Adding the ratio numbers", "Only using one ratio"], cw="Explain"))
    return out
def q17b():
    out = []
    for i in range(3):
        s, l, r, y, st = q17_stem(i); n = math.lcm(s + l, r + y); small = n * s // (s + l); yel = n * y // (r + y); ans = yel - small; assert ans > 0 and ans != 23
        out.append(sh("new ratios", st + f"All the small cubes are yellow.\n\n(b) Work out the least possible number of large yellow cubes in the bag.\n\n(3)", str(ans),
          ms(("P1", f"for using a scale factor appropriately eg {s} × {n//(s+l)} (= {small}) or {y} × {n//(r+y)} (= {yel})", f"or for writing a pair of suitable fractions, eg {s}/{s+l} and {y}/{r+y}"),
             ("P1", f"for finding the number of small cubes and yellow cubes, eg {small} and {yel}", f"OR a suitable fractional equation, eg {y}/{r+y} − {s}/{s+l} = x/{n} (gives {ans}/{n}: P2A0)"), ("A1", "cao")),
          [f"Least total = {n}", f"Small = {s}/{s+l} × {n} = {small} (all yellow)", f"Yellow = {y}/{r+y} × {n} = {yel}", f"Large yellow = {yel} − {small} = {ans}"], [f"Giving the fraction {ans}/{n} instead of a number", "Using red instead of yellow", "Not using the least total"], cw="Work out"))
    return out
U["Q17_U01"] = dict(type="maths reasoning (ratio and LCM)", method="The total must be a common multiple of both ratio sums.", profile={"answer": "explanation with LCM"}, gen=q17a, orig="LCM of 11 and 8 is 88")
U["Q17_U02"] = dict(type="maths reasoning (two ratios)", method="Use the least total, find the small and yellow counts, and subtract.", profile={"answer": "whole number"}, gen=q17b, orig="23")

# ---------------- Q18 cyclic quadrilateral ----------------
def q18():
    out = []
    for th in [48, 52, 28]:
        bad = F(180 - th, 2); bcd = 180 - bad; cdb = (180 - bcd) / 2; ade = 180 - bad - cdb
        assert all(v.denominator == 1 for v in (bad, cdb, ade)) and ade != 75 and ade == 45 + F(3 * th, 4)
        out.append(sh("new angle", f"The points A, B, C and D lie on a circle.\nCDE is a straight line.\n\nBA = BD\nCB = CD\nAngle ABD = {th}°\n\nWork out the size of angle ADE.\nYou must give a reason for each stage of your working." + tot(18, 5), f"{ade}°",
          ms(("M1", f"for finding angle BAD = (180 − {th})/2 (= {bad}) or angle BDA = (180 − {th})/2 (= {bad})", "Could be shown on the diagram or in working"), ("M1", f"for finding angle BCD = 180 − \"{bad}\" (= {bcd})"), ("A1", f"for finding angle ADE = {ade}"),
             ("C2", "(dep M2) for Opposite angles of a cyclic quadrilateral add up to 180 and one other reason; all reasons given must be appropriate for their working", "Base angles of an isosceles triangle are equal; Angles in a triangle add up to 180; Angles on a straight line add up to 180"),
             ("C1", "(dep M2) for Opposite angles of a cyclic quadrilateral add up to 180, or all other reasons given appropriate for their working")),
          [f"Triangle ABD is isosceles: BAD = BDA = (180 − {th}) ÷ 2 = {bad}° (base angles of an isosceles triangle are equal; angles in a triangle add to 180°)", f"BCD = 180 − {bad} = {bcd}° (opposite angles of a cyclic quadrilateral add up to 180°)", f"Triangle BCD is isosceles: CDB = (180 − {bcd}) ÷ 2 = {cdb}°", f"ADE = 180 − {bad} − {cdb} = {ade}° (angles on a straight line add up to 180°)"],
          ["Assuming BCD = BAD", "Missing the reason words", "Treating ABD as the base angle"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "cyclic quadrilateral ABCD; CD extended to E beyond D; BA = BD and CB = CD marked; angle ABD marked", "angle_labels": {"ABD": f"{th}°"}}], cw="Work out"))
    return out
U["Q18_U01"] = dict(type="geometry with a diagram (circle theorems)", method="Isosceles base angles, opposite angles of a cyclic quadrilateral, then angles on a straight line.", profile={"answer": "whole-number angle"}, gen=q18, orig="75°")

# ---------------- Q19 3D trig ----------------
def q19():
    out = []
    for sd, ang, (p, q) in [(12, 40, (1, 3)), (20, 28, (3, 2)), (10, 50, (1, 4))]:
        MA = F(sd * q, p + q); MB = math.sqrt(sd ** 2 + float(MA) ** 2); BE = sd * math.tan(math.radians(ang)); th = math.degrees(math.atan(BE / MB)); s = f"{th:.1f}"
        assert MA.denominator == 1 and s != "31.0"
        out.append(sh("new prism", f"The diagram shows a triangular prism.\nThe base, ABCD, of the prism is a square of side length {sd} cm.\nAngle ABE and angle CBE are right angles.\nAngle EAB = {ang}°\nM is the point on DA such that DM : MA = {p} : {q}\n\nCalculate the size of the angle between EM and the base of the prism.\nGive your answer correct to 1 decimal place.\n\n____°" + tot(19, 4), s,
          ms(("P1", f"for tan {ang} = BE ÷ {sd} or BE = {BE:.2f}...", f"OR finding the length MA = {p+q and fs(MA)} OR showing the required angle on a diagram"), ("P1", f"for MB = √({sd}² + \"{fs(MA)}\"²) (= {MB:.2f}...)", "OR finding ME"),
             ("P1", f"for using appropriate trigonometry ratio to set up an equation in angle EMB eg tan θ = \"{BE:.2f}\" ÷ \"{MB:.2f}\""), ("A1", f"for answer in the range {th-0.1:.1f} to {s}")),
          [f"BE = {sd} tan {ang}° = {BE:.3f} cm", f"MA = {q}/{p+q} × {sd} = {fs(MA)} cm", f"MB = √({sd}² + {fs(MA)}²) = {MB:.3f} cm", f"tan EMB = {BE:.3f} ÷ {MB:.3f}, angle = {s}°"],
          ["Using MA instead of MB as the base of the right-angled triangle", f"Using DM instead of MA", "Finding angle EMA instead of EMB"],
          figures=[{"type": "solid_diagram", "description": "triangular prism on square base ABCD; E vertically above B; M on DA", "length_labels": {"AB": f"{sd} cm", "DA": f"{sd} cm"}, "angle_labels": {"EAB": f"{ang}°"}, "caption": "Diagram NOT accurately drawn"}], cw="Calculate"))
    return out
U["Q19_U01"] = dict(type="geometry with a diagram (3D trigonometry)", method="Find the height BE, the base diagonal MB by Pythagoras, then the angle with tan.", profile={"answer": "angle to 1 d.p."}, gen=q19, orig="31.0")

# ---------------- Q20 vectors ----------------
Q20 = [(2, 1), (3, 1), (2, 3)]   # FC = al a - be b, M midpoint of DE
def q20_n(al, be):
    tt = sp.symbols('tt'); Fa, Fb = -al, be; Ma, Mb = 1, sp.Rational(1, 2)
    s = sp.solve(sp.Eq(Fa + tt * (Ma - Fa), Fb + tt * (Mb - Fb)), tt)[0]; return s / (1 - s)
def vstr(p, q):
    a = "" if p == 0 else (f"{'' if p == 1 else p}a"); b = "" if q == 0 else (f"{'' if abs(q) == 1 else abs(q)}b")
    if not a: return ("−" if q < 0 else "") + b
    return a + ("" if not b else (" + " if q > 0 else " − ") + b)
def q20_stem(al, be): return f"CDEF is a quadrilateral.\n\nCD = a, DE = b and FC = {vstr(al, -be)} (all vectors).\n\n"
def q20a():
    out = []
    for al, be in Q20:
        fe = vstr(al + 1, 1 - be); assert fe != "2a"
        out.append(sh("new vector FC", q20_stem(al, be) + "(a) Express FE in terms of a and/or b.\nGive your answer in its simplest form.\n\n(2)", fe,
          ms(("M1", f"for {vstr(al, -be)} + a + b"), ("A1", "cao")), [f"FE = FC + CD + DE = ({vstr(al, -be)}) + a + b = {fe}"], ["Going the wrong way round the quadrilateral", "Sign errors with −b"], cw="Express"))
    return out
def q20b():
    out = []
    for al, be in Q20:
        n = q20_n(al, be); assert n.is_integer and n != 4
        out.append(sh("new vector FC", q20_stem(al, be) + "M is the midpoint of DE.\nX is the point on FM such that FX : XM = n : 1\nCXE is a straight line.\n\n(b) Work out the value of n.\n\nn = ____\n\n(4)", str(n),
          ms(("P1", f"for a process to find FM, eg FM = {vstr(al, -be)} + a + 0.5b (= {vstr(al + 1, 0) if True else ''} {'+' if sp.Rational(1,2) - be > 0 else '−'} {abs(sp.Rational(1,2) - be)}b) or CE = a + b"),
             ("P1", "for finding suitable vector expressions for CX in two ways, eg CX = FX − FC = n/(n + 1) FM − FC and CX = k(a + b)"), ("P1", "for complete process to equate the coefficients of a and b"), ("A1", "cao")),
          [f"FM = FC + CD + DM = {vstr(al, -be)} + a + ½b", f"CX = −FC + n/(n + 1) FM", "CX is a multiple of CE = a + b, so the coefficients of a and b are equal", f"Solve: n = {n}"],
          ["Using FX : XM as a fraction n/1 of FM instead of n/(n + 1)", "Not using that CX is parallel to a + b", "Sign errors in FC"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "quadrilateral CDEF with M the midpoint of DE, X on FM, and CXE a straight line"}], cw="Work out"))
    return out
U["Q20_U01"] = dict(type="geometry (vectors)", method="Add vectors round the shape.", profile={"answer": "vector in a and b"}, gen=q20a, orig="2a")
U["Q20_U02"] = dict(type="geometry (vectors, collinearity)", method="Write CX two ways and equate coefficients of a and b.", profile={"answer": "whole number"}, gen=q20b, orig="4")

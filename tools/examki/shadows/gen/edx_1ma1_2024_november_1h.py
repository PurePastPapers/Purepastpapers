"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2024 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2024_NOVEMBER_1H"
U = {}; SKIP = {}
def mixed(x):
    x = F(x); w = x.numerator // x.denominator; r = x - w
    return str(w) if r == 0 else (f"{w} {fs(r)}" if w else fs(r))

# Q01 decimal division
def q01():
    out = []
    for a, b in ((F(6256, 10), F(16, 10)), (F(9744, 10), F(24, 10)), (F(5382, 10), F(13, 10))):
        q = a/b; assert is_int(q) and q != 682 and q > 100
        out.append(sh("new numbers", f"Work out {dec(a)} ÷ {dec(b)}\n\n(Total for Question 1 is 3 marks)", str(q),
          ms(("M1", f"for a start to a method, eg {int(a*10)} ÷ {int(b*10)} (or {dec(a)} ÷ {dec(b)}) that leads to {str(q)[0]} as the first digit, or a complete method with no more than one arithmetic error"), ("A1", f"for digits {q}"), ("A1", "ft (dep M1) for correct placement of the decimal point into their final answer")),
          [f"Multiply both by 10: {int(a*10)} ÷ {int(b*10)}", f"= {q}"], ["Misplacing the decimal point", "Multiplying only one number by 10", "Remainder errors in short division"]))
    return out
U["Q01_U01"] = dict(type="number (decimal division)", method="Scale to divide by an integer.", profile={"answer": "integer"}, gen=q01, orig="682")

# Q02 probability table with equal unknowns; effect of a wrong assumption (flipped)
Q02P = (("Ella", (F(20, 100), F(15, 100), F(25, 100), F(20, 100)), 600, True), ("Sam", (F(15, 100), F(30, 100), F(5, 100), F(10, 100)), 250, False), ("Priya", (F(25, 100), F(10, 100), F(20, 100), F(5, 100)), 800, True))
def q02a():
    out = []
    for nm, ps, n, _ in Q02P:
        rest = 1 - sum(ps); each = rest/2; ans = each*n; assert is_int(ans) and ans != 75
        tab = " | ".join(["1", "2"] + [f"{dec(p):0<4}" for p in ps])
        out.append(sh("new probabilities and rolls", f"The table shows the probabilities that a biased dice will land on 3, on 4, on 5 and on 6\n\nNumber on dice: 1, 2, 3, 4, 5, 6\nProbability: (blank), (blank), {', '.join(f'{float(p):.2f}' for p in ps)}\n\n{nm} assumes that the probabilities that the dice will land on 1 and on 2 are the same.\n\n{nm} rolls the biased dice {n} times.\n\n(a) Assuming {nm} is right, work out an estimate for the number of times the dice will land on 2\n\n(3)", str(ans),
          ms(("P1", f"for process to find sum of unknown probabilities, eg 1 − ({' + '.join(f'{float(p):.2f}' for p in ps)}) (= {dec(rest)}), or the number of times on 3, 4, 5 or 6, eg ({' + '.join(f'{float(p):.2f}' for p in ps)}) × {n} (= {sum(ps)*n})"), ("P1", f"for a complete process, eg (\"{dec(rest)}\" ÷ 2) × {n}, or ({n} − \"{sum(ps)*n}\") ÷ 2"), ("A1", "cao", f"P1P1A0 for {ans} : {n} or {ans}/{n}")),
          [f"P(1) + P(2) = 1 − {dec(sum(ps))} = {dec(rest)}", f"P(2) = {dec(each)}", f"{dec(each)} × {n} = {ans}"], ["Not halving", "Giving a probability instead of a number of times", "Adding the probabilities wrongly"],
          figures=[{"type": "table", "columns": ["Number on dice", "1", "2", "3", "4", "5", "6"], "rows": [["Probability", "", ""] + [f"{float(p):.2f}" for p in ps]]}]))
    return out
def q02b():
    out = []
    for nm, ps, n, greater in Q02P:
        ans = ((1 - sum(ps))/2)*n
        out.append(sh(("2 more likely than 1" if greater else "2 less likely than 1 (flipped)"), f"[{nm} assumed the dice was equally likely to land on 1 and on 2, and estimated {ans} rolls landing on 2 out of {n}]\n\n{nm} is wrong.\nThe probability that the dice will land on 2 is {'greater' if greater else 'less'} than the probability that the dice will land on 1\n\n(b) How does this information affect your answer to part (a)?\n\n(1)", f"The number of 2s would be {'greater' if greater else 'smaller'}: the answer to (a) is an {'underestimate' if greater else 'overestimate'} (more than {ans})".replace("more than", "more than" if greater else "fewer than"),
          ms(("C1", f"for an explanation that the answer will be {'greater' if greater else 'smaller'}", f"Acceptable: it makes the answer an {'underestimate' if greater else 'overestimate'}; the number of 2s will {'increase' if greater else 'decrease'}", "Not acceptable: my answer will change; the probability will change")),
          ["P(2) is now more than half of the remaining probability" if greater else "P(2) is now less than half of the remaining probability"], ["Saying only that the answer will change", "Talking about the probability, not the answer"]))
    return out
U["Q02_U01"] = dict(type="probability (missing values, expected frequency)", method="1 − sum, halve, × trials.", profile={"answer": "integer"}, gen=q02a, orig="75")
U["Q02_U02"] = dict(type="probability (effect of an assumption)", method="Direction of change.", profile={"answer": "greater/smaller (flipped once)"}, gen=q02b, orig="will be greater")

# Q03 mixed numbers
def q03a():
    out = []
    for a, b in ((F(14, 3), F(5, 4)), (F(23, 4), F(13, 6)), (F(14, 5), F(3, 2))):
        r = a - b; assert r > 1 and not is_int(r) and r != F(7, 3) and (a - int(a)) > (b - int(b))
        out.append(sh("new mixed numbers", f"(a) Work out {mixed(a)} − {mixed(b)}\nGive your answer as a mixed number.\n\n(2)", mixed(r),
          ms(("M1", f"for a method to subtract by writing both fractions with a common denominator with at least one correct numerator, eg {fs(a)} − {fs(b)}"), ("A1", f"for {mixed(r)} or an equivalent mixed number", "Do not isw incorrect further work")),
          ["Common denominator", "Subtract whole numbers and fractions (or use improper fractions)", f"= {mixed(r)}"], ["Subtracting numerators and denominators", "Leaving the answer improper"]))
    return out
def q03b():
    out = []
    for a, b in ((F(9, 2), F(6, 5)), (F(8, 3), F(8, 5)), (F(25, 4), F(15, 8))):
        r = a/b; assert not is_int(r) and r > 1 and r != F(9, 4)
        un = f"{a.numerator*b.denominator}/{a.denominator*b.numerator}"
        out.append(sh("new mixed numbers", f"(b) Show that {mixed(a)} ÷ {mixed(b)} = {mixed(r)}\n\n(3)", f"{fs(a)} × {b.denominator}/{b.numerator} = {un} = {fs(r)} = {mixed(r)}",
          ms(("M1", f"for conversion to improper fractions, eg {fs(a)} or {fs(b)}"), ("M1", f"(dep) for method to divide by a fraction, eg {fs(a)} × {b.denominator}/{b.numerator}"), ("C1", f"for complete work showing each stage as far as {fs(r)} or {mixed(r)}", f"Must see an intermediate step, eg {un}")),
          [f"{mixed(a)} = {fs(a)}, {mixed(b)} = {fs(b)}", "Flip and multiply", f"{un} = {fs(r)} = {mixed(r)}"], ["Dividing whole numbers and fractions separately", "Flipping the first fraction", "Not showing the intermediate step"], cw="Show that"))
    return out
U["Q03_U01"] = dict(type="fractions (subtract mixed numbers)", method="Common denominator.", profile={"answer": "mixed number"}, gen=q03a, orig="2 1/3")
U["Q03_U02"] = dict(type="fractions (divide mixed numbers, show)", method="Improper fractions, multiply by reciprocal.", profile={"answer": "mixed number"}, gen=q03b, orig="2 1/4")

# Q04 parallelogram angle in terms of e
Q04P = (("PQRS", 2, 3), ("ABCD", 1, 5), ("WXYZ", 3, 4))
def q04():
    out = []
    for L, k1, k2 in Q04P:
        A, B, C, D = L; tot = k1 + k2; assert tot != 4
        c1 = '' if k1 == 1 else k1
        out.append(sh("new multiples and labels", f"[{L} is a parallelogram with diagonal {A}{C}. Angle {B}{A}{C} = {c1}e and angle {A}{D}{C} = {k2}e]\n\n{L} is a parallelogram.\n\nAll angles are measured in degrees.\n\nFind an expression, in terms of e, for the size of angle {C}{A}{D}.\nGive a reason for each stage of your working.\n\n(Total for Question 4 is 3 marks)", f"180 − {tot}e: angle {A}{C}{D} = {c1}e (alternate angles are equal), then angles in triangle {A}{C}{D} add to 180",
          ms(("M1", f"for angle {A}{C}{D} = {c1}e, or angle {A}{D}{C} + angle {B}{A}{D} = 180"), ("A1", f"for 180 − {tot}e oe", "May be unsimplified"), ("C1", "(dep M1) for an appropriate reason relating to parallel lines, eg alternate angles are equal, or co-interior angles add up to 180", "Underlined words need to be shown")),
          [f"{A}{B} ∥ {D}{C}: angle {A}{C}{D} = angle {B}{A}{C} = {c1}e (alternate)", f"Triangle {A}{C}{D}: angle {C}{A}{D} = 180 − {c1}e − {k2}e = 180 − {tot}e"], ["'Z angles' instead of alternate", "No reasons", "Using 360 instead of 180"]))
    return out
U["Q04_U01"] = dict(type="angles (parallel lines, algebraic, reasons)", method="Alternate angles, angle sum of a triangle.", profile={"answer": "180 − ke"}, gen=q04, orig="180 − 4e")

# Q05 estimate time, under/overestimate (flipped)
Q05P = ((F(297, 100), F(203, 10)), (F(412, 100), F(398, 10)), (F(794, 100), F(403, 10)))
def q05a():
    out = []
    for d, s in Q05P:
        rd, rs = round(float(d)), round(float(s), -1); t = F(rd)/F(int(rs))*60; assert is_int(t) and t != 10
        out.append(sh("new distance and speed", f"A car travelled {dec(d)} miles at an average speed of {dec(s)} miles per hour.\n\n(a) Work out an estimate for the time taken by the car.\nGive your answer in minutes.\n\n(3)", f"{t} minutes ({rd} ÷ {int(rs)} hours)",
          ms(("P1", f"for rounding of distance = {rd} (miles) or speed = {int(rs)} (mph)"), ("P1", f"(dep) for using time = distance/speed, eg {rd} ÷ {int(rs)}, or a complete process, eg {int(rs)} ÷ 60 and {rd} ÷ \"{dec(F(int(rs), 60))}\""), ("A1", "for a correct answer following through their correct rounded distance and/or speed")),
          [f"Round: {rd} miles, {int(rs)} mph", f"{rd} ÷ {int(rs)} = {fs(F(rd, int(rs)))} hour", f"× 60 = {t} minutes"], ["Not rounding (exact calculation)", "Multiplying distance by speed", "Leaving the answer in hours"]))
    return out
def q05b():
    out = []
    for d, s in Q05P:
        rd, rs = round(float(d)), round(float(s), -1); over = rd > d and rs < s; under = rd < d and rs > s; assert over or under
        out.append(sh("over" if over else "under (flipped)", f"[A car travelled {dec(d)} miles at {dec(s)} mph; the time was estimated using {rd} miles and {int(rs)} mph]\n\n(b) Is your answer to part (a) an underestimate or an overestimate?\nGive a reason for your answer.\n\n(1)", (f"Overestimate: the distance was rounded up ({dec(d)} to {rd}) and the speed was rounded down ({dec(s)} to {int(rs)}), so a larger number is divided by a smaller number" if over else f"Underestimate: the distance was rounded down ({dec(d)} to {rd}) and the speed was rounded up ({dec(s)} to {int(rs)}), so a smaller number is divided by a larger number"),
          ms(("C1", f"ft from (a) for decision with correct reasoning, eg {'overestimate' if over else 'underestimate'} as miles rounded {'up' if over else 'down'} and speed rounded {'down' if over else 'up'}", "Must relate to estimation, not rounding of the final answer")),
          ["Look at the direction of each rounding", "Effect on a division"], ["Reasoning about only one of the numbers", "Saying it is exact"]))
    return out
U["Q05_U01"] = dict(type="estimation (speed, distance, time)", method="Round to 1 s.f., time = distance ÷ speed, convert.", profile={"answer": "integer minutes"}, gen=q05a, orig="10")
U["Q05_U02"] = dict(type="estimation (under/over)", method="Direction of rounding in a division.", profile={"answer": "over/under (flipped once)"}, gen=q05b, orig="Overestimate")

# Q06 pentagon angles
Q06P = ((150, 1, 2, 2), (176, 1, 2, 3), (116, 1, 3, 3))  # b, a = c (coefficient 1), d = k1 c, e = k2 c
def q06():
    out = []
    for b, _, k1, k2 in Q06P:
        c = F(540 - b, 2 + k1 + k2); assert is_int(c) and c != 55 and all(v < 180 for v in (c, k1*c, k2*c))
        w = {2: "two", 3: "three", 4: "four"}
        out.append(sh("new angle and multiples", f"[A pentagon with angles a, b, c, d and e]\n\nAngle a = angle c\nAngle b = {b}°\nAngle d is {w[k1]} times the size of angle c\nAngle e is {w[k2]} times the size of angle c\n\nWork out the size of angle a\n\n(Total for Question 6 is 4 marks)", f"{c}°",
          ms(("P1", "for process to find the sum of the interior angles of a pentagon, eg 180 × (5 − 2) (= 540)"), ("P1", f"for the start to a process of giving each angle in a common form, eg d = {k1}c or e = {k2}c"), ("P1", f"for process to find the value of c, eg (540 − {b}) ÷ {2 + k1 + k2}, or a correct equation, eg c + {b} + c + {k1}c + {k2}c = 540"), ("A1", "cao")),
          ["Pentagon angle sum 540", f"{2 + k1 + k2}c + {b} = 540", f"c = {c}, so a = {c}"], ["Using 360 for the angle sum", "Forgetting that a = c", "Dividing by the wrong total"]))
    return out
U["Q06_U01"] = dict(type="angles (polygon angle sum, algebra)", method="Angle sum, express in c, solve.", profile={"answer": "integer degrees"}, gen=q06, orig="55")

# Q07 meaning of a gradient (context)
Q07P = (("The graph shows the volume of petrol, P litres, in the tank of a car after it has travelled d kilometres.", "decreasing straight line from (0, 40) to (500, 0)", "the rate at which petrol is used per kilometre (litres used per km)", "litres per kilometre"),
        ("The graph shows the cost, £C, of hiring a van for h hours.", "increasing straight line from (0, 20) to (8, 100)", "the cost per hour of hiring the van (how much the cost goes up each hour)", "pounds per hour"),
        ("The graph shows the height, h cm, of a candle t minutes after it is lit.", "decreasing straight line from (0, 24) to (120, 0)", "the rate at which the candle burns down (cm of height lost each minute)", "cm per minute"))
def q07():
    out = []
    for ctx, line, ans, unit in Q07P:
        out.append(sh("new context", f"{ctx}\n[{line}]\n\nWhat does the gradient of this graph represent?\n\n(Total for Question 7 is 1 mark)", ans.capitalize(),
          ms(("C1", "for a correct explanation", f"Acceptable: {ans}; rate of change in {unit}", "Not acceptable: negative correlation; 'it goes down'; the amount in seconds")),
          ["Gradient = change in y ÷ change in x", f"Units: {unit}"], ["Describing the shape of the graph", "Giving only 'positive/negative'", "Missing 'per unit' (rate)"], cw="What"))
    return out
U["Q07_U01"] = dict(type="graphs (interpret gradient)", method="Gradient = rate of change, y-units per x-unit.", profile={"answer": "explanation in context"}, gen=q07, orig="rate of change of volume")

# Q08 pressure
Q08P = ((4, 50, 700), (2, 90, 990), (2, 120, 1560))
def q08():
    out = []
    for w, p, f in Q08P:
        A = F(f, p); L = A/w; assert L != F(9, 2) and not is_int(L) and is_int(A)
        out.append(sh("new width, pressure and force", f"[A solid triangular prism on a horizontal floor; the face in contact with the floor is a rectangle of width {w} m]\n\npressure = force / area\n\nThe face in contact with the floor is a rectangle of width {w} m.\n\nThe pressure on the floor due to the prism is {p} newtons/m²\nThe force exerted by the prism on the floor is {f} newtons.\n\nWork out the length of the prism.\n\n(Total for Question 8 is 3 marks)", f"{dec(L)} m",
          ms(("P1", f"for process to find the area, eg {p} = {f}/A or (area =) {f}/{p} (= {A})"), ("P1", f"for complete process to find the length, eg \"{A}\" ÷ {w} or {f} ÷ ({w} × {p})"), ("A1", f"for {dec(L)} oe")),
          [f"Area = {f} ÷ {p} = {A} m²", f"Length = {A} ÷ {w} = {dec(L)} m"], ["Multiplying force by pressure", "Forgetting to divide by the width"]))
    return out
U["Q08_U01"] = dict(type="compound measures (pressure)", method="Area = F/P, length = area ÷ width.", profile={"answer": "decimal"}, gen=q08, orig="4.5")

# Q09 cumulative frequency graph: box plot and a pass-percentage claim (flipped)
Q09P = ((80, 12, 78, ((12, 0), (20, 8), (25, 20), (30, 32), (35, 40), (40, 52), (45, 60), (50, 66), (60, 74), (70, 78), (78, 80)), 50, 20),
        (60, 6, 68, ((6, 0), (10, 4), (20, 15), (25, 22), (30, 30), (35, 38), (40, 45), (50, 51), (60, 57), (68, 60)), 40, 25),
        (40, 15, 90, ((15, 0), (30, 4), (40, 10), (50, 20), (55, 26), (60, 30), (70, 35), (80, 38), (90, 40)), 70, F(25, 2)))
def q09at(pts, cf):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 <= cf <= y1: return x0 + F(cf - y0, y1 - y0)*(x1 - x0)
def q09cf(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1: return y0 + F(x - x0, x1 - x0)*(y1 - y0)
def q09stem(n, lo, hi, pts):
    return f"[The cumulative frequency graph gives information about the marks that {n} students got in a test. It is a smooth curve through the points " + ", ".join(f"({a}, {b})" for a, b in pts) + f"]\n\nFor these {n} students\n    the highest mark was {hi}\n    the lowest mark was {lo}\n\n"
def q09a():
    out = []
    for n, lo, hi, pts, pm, pc in Q09P:
        q1, q2, q3 = (q09at(pts, F(n*k, 4)) for k in (1, 2, 3)); assert all(is_int(v) for v in (q1, q2, q3)) and (q1, q2, q3) != (25, 34, 42)
        out.append(sh("new graph", q09stem(n, lo, hi, pts) + "(a) On a grid with marks from 0 to 100, draw a box plot for the distribution of the marks.\n\n(3)", f"Box plot: {lo}, {q1}, {q2}, {q3}, {hi}",
          ms(("B3", "for a fully correct box plot", "Accept ends that are marked (line, cross, dot) or defined by the whiskers"), ("(B2", f"for a box drawn and at least three correctly plotted values from {lo}, {q1}, {q2}, {q3}, {hi})"), ("(B1", f"for correctly identifying one of LQ ({q1}), median ({q2}), UQ ({q3}) from the cf graph)")),
          [f"LQ at cf {n//4}: {q1}", f"Median at cf {n//2}: {q2}", f"UQ at cf {3*n//4}: {q3}", f"Whiskers to {lo} and {hi}"], ["Reading quartiles on the wrong axis", "Using the graph ends instead of the given lowest and highest"]))
    return out
def q09b():
    out = []
    for n, lo, hi, pts, pm, pc in Q09P:
        passed = n - q09cf(pts, pm); actual = passed/n*100; yes = actual == pc
        out.append(sh("claim correct" if yes else "claim wrong (flipped)", q09stem(n, lo, hi, pts) + f"The pass mark for the test was {pm}\n\nSian says,\n\n\"{dec(pc)}% of the {n} students passed the test.\"\n\n(b) Is Sian correct?\nYou must show how you get your answer.\n\n(3)", f"{'Yes' if yes else 'No'}: {q09cf(pts, pm)} students got {pm} or less, so {passed} passed, which is {dec(round(actual, 1)) if not is_int(actual) else actual}%".replace(".0%", "%"),
          ms(("M1", f"for reading from the graph at mark = {pm} (= {q09cf(pts, pm)}), or for {dec(pc)} ÷ 100 × {n} (= {dec(pc*n/100)})"), ("M1", f"for ({n} − \"{q09cf(pts, pm)}\") ÷ {n} × 100 (= {dec(round(actual, 1))}), or reading the graph at cf = {n} − \"{dec(pc*n/100)}\""), ("C1", "for correct decision and correct figures")),
          [f"Read cf at {pm}: {q09cf(pts, pm)}", f"Passed = {n} − {q09cf(pts, pm)} = {passed}", f"{passed} ÷ {n} × 100 = {dec(round(actual, 1))}%"], ["Using the cf as the number who passed", "Percentage of the wrong total", "No decision"]))
    return out
U["Q09_U01"] = dict(type="statistics (box plot from cf graph)", method="Read quartiles at n/4, n/2, 3n/4.", profile={"answer": "five values"}, gen=q09a, orig="8, 25, 34, 42, 74")
U["Q09_U02"] = dict(type="statistics (cf graph, percentage claim)", method="Read cf at the pass mark; compare.", profile={"answer": "yes/no with figures (flipped once)"}, gen=q09b, orig="Yes")

# Q10 fractional and negative powers
def q10a():
    out = []
    for a, b in ((49, 27), (16, 125), (36, 64)):
        r = math.isqrt(a)*round(b ** (1/3)); assert round(b ** (1/3))**3 == b and r != 10
        out.append(sh("new numbers", f"(a) Work out {a}^(1/2) × {b}^(1/3)\n\n(2)", str(r), ms(("M1", f"for {a}^(1/2) = {math.isqrt(a)} or {b}^(1/3) = {round(b ** (1/3))}", f"Accept {a}^(1/2) = −{math.isqrt(a)} for M1 only"), ("A1", "cao")), [f"Square root of {a} = {math.isqrt(a)}", f"Cube root of {b} = {round(b ** (1/3))}", f"Product {r}"], ["Multiplying by the power: halving or thirding the number", "Adding instead of multiplying"]))
    return out
def q10b():
    out = []
    for d, p, q in ((27, 2, 3), (81, 3, 4), (125, 2, 3)):
        root = round(d ** (1/q)); assert root**q == d; r = F(1, root**p); assert r != F(1, 8)
        out.append(sh("new base and power", f"(b) Find the value of (1/{d})^({p}/{q})\n\n(2)", fs(r), ms(("M1", f"for (1/{root})^{p}, or the {'cube' if q == 3 else 'fourth' if q == 4 else str(q) + 'th'} root of (1/{d})^{p}"), ("A1", f"for {fs(r)} oe", f"SCB1 for an answer of {root**p} if M0 scored")),
          [f"{'Cube' if q == 3 else 'Fourth'} root of 1/{d} = 1/{root}", f"(1/{root})^{p} = {fs(r)}"], [f"Giving {root**p} (forgetting the reciprocal)", "Multiplying the base by the power"]))
    return out
U["Q10_U01"] = dict(type="indices (fractional powers)", method="Roots.", profile={"answer": "integer"}, gen=q10a, orig="10")
U["Q10_U02"] = dict(type="indices (fractional power of a fraction)", method="Root then power.", profile={"answer": "unit fraction"}, gen=q10b, orig="1/8")

# Q11 factorising
Q11A = (("Tom", 7, 12, "sum", "product"), ("Ana", 8, 15, "product", "sum"), ("Raj", 9, 20, "sum", "product"))
def q11a():
    out = []
    for nm, b, c, first, second in Q11A:
        val = {"sum": c, "product": b}
        said = f"The {first} of a and b must be {val[first]} and the {second} of a and b must be {val[second]}"
        out.append(sh("new quadratic", f"{nm} was asked to factorise x² + {b}x + {c} in the form (x + a)(x + b)\n\n{nm} says,\n\n\"{said}\"\n\n(a) Explain what is wrong with {nm}'s statement.\n\n(1)", f"The sum should be {b} and the product should be {c} ({nm} has them the wrong way round)",
          ms(("C1", "for explanation", f"Acceptable: the sum must be {b} and the product must be {c}; they are the wrong way round", f"Not acceptable: the answer should be (x + ...)(x + ...); the product is not {b}")),
          [f"(x + a)(x + b) = x² + (a + b)x + ab", f"So a + b = {b}, ab = {c}"], ["Only giving the correct factorisation", "Not saying which way round"], cw="Explain"))
    return out
def q11b():
    out = []
    for k, v, s in ((3, "k", 4), (5, "p", 1), (2, "y", 25)):
        r = math.isqrt(s); assert (k, s) != (2, 1)
        out.append(sh("new expression", f"(b) Factorise fully {k}{v}² − {k*s}\n\n(2)", f"{k}({v} − {r})({v} + {r})", ms(("M1", f"for a correct partial factorisation, eg {k}({v}² − {s}) or ({k}{v} − {k*r})({v} + {r})"), ("A1", "cao")), [f"Take out {k}: {k}({v}² − {s})", f"Difference of two squares: ({v} − {r})({v} + {r})"], [f"Stopping at {k}({v}² − {s})", "Not taking out the common factor first"]))
    return out
def q11c():
    out = []
    for e, ans in (("am + an − bm − bn", "(m + n)(a − b)"), ("pr + qr − ps − qs", "(p + q)(r − s)"), ("3ax + 3bx − ay − by", "(a + b)(3x − y)")):
        out.append(sh("new expression", f"(c) Factorise fully {e}\n\n(2)", ans, ms(("M1", "for a correct partial factorisation, factorising pairs of terms"), ("A1", f"for {ans} oe")),
          ["Group into pairs with a common factor", "Take out the common bracket"], ["Sign error with the negative pair", "Only partly factorising"]))
    return out
U["Q11_U01"] = dict(type="algebra (explain a factorising error)", method="Sum = coefficient of x, product = constant.", profile={"answer": "explanation"}, gen=q11a, orig="sum should be 5, product 6")
U["Q11_U02"] = dict(type="factorising (common factor and difference of squares)", method="Common factor then DOTS.", profile={"answer": "k(v − r)(v + r)"}, gen=q11b, orig="2(m − 1)(m + 1)")
U["Q11_U03"] = dict(type="factorising (grouping)", method="Factorise pairs, common bracket.", profile={"answer": "two brackets"}, gen=q11c, orig="(a + b)(x − y)")

# Q12 spheres: volumes to surface area ratio
def q12():
    out = []
    for va, vb, pct in ((8, 27, 50), (125, 64, 75), (27, 1000, 20)):
        ra, rb = round(va ** (1/3)), round(vb ** (1/3)); assert ra**3 == va and rb**3 == vb
        rc = F(rb*pct, 100); r = F(ra*ra)/(rc*rc); a, b = r.numerator, r.denominator; assert (a, b) != (64, 25)
        out.append(sh("new volumes and percentage", f"A, B and C are three solid spheres.\n\nSphere A has a volume of {va} cm³\nSphere B has a volume of {vb} cm³\n\nThe radius of sphere C is {pct}% of the radius of sphere B.\n\nWork out the ratio of the surface area of sphere A to the surface area of sphere C.\nGive your answer in the form a : b where a and b are integers.\n\n(Total for Question 12 is 4 marks)", f"{a} : {b}",
          ms(("P1", f"for start of process to find ratio of lengths of A to B, eg ∛{va} (= {ra}) or ∛{vb} (= {rb}) or {ra} : {rb}"), ("P1", f"for ∛{vb} × {pct}/100 (= {dec(rc)}) oe or (∛{va})² (= {ra*ra})"), ("P1", f"for process to find ratio of areas of A to C, eg {ra}² : {dec(rc)}² (= {ra*ra} : {dec(rc*rc)})"), ("A1", f"for {a} : {b} oe in form a : b where a and b are integers")),
          [f"Length ratio A : B = {ra} : {rb}", f"C's length = {pct}% of {rb} = {dec(rc)}", f"Area ratio = {ra*ra} : {dec(rc*rc)} = {a} : {b}"], ["Using the volume ratio directly", "Squaring the volumes", "Not giving integers"]))
    return out
U["Q12_U01"] = dict(type="similarity (volume to area ratio)", method="Cube root for length, square for area.", profile={"answer": "integer ratio"}, gen=q12, orig="64 : 25")

# Q13 cuboid volumes equation
Q13P = ((2, -1, -1, 2, 9), (3, -3, -1, 2, 10), (2, -1, -1, 4, 6))  # A = (x+a1)(2x+a2)(x+a3), B = 2x(x+b)(x-b), answer x0
def q13():
    x = sp.symbols('x'); out = []
    for a1, a2, a3, b, x0 in Q13P:
        A = (x + a1)*(2*x + a2)*(x + a3); B = 2*x*(x + b)*(x - b); K = sp.expand(A - B).subs(x, x0)
        q = sp.expand(A - B - K); rs = sp.solve(q, x); assert x0 in rs and min(rs) < 0 and x0 != 7 and sp.Poly(q, x).degree() == 2
        f = lambda e: sp.sstr(e).replace("**", "^").replace("*", "").replace("-", "−")
        out.append(sh("new expressions and difference", f"[Two cuboids. Cuboid A has edges {f(x + a1)}, {f(2*x + a2)} and {f(x + a3)}. Cuboid B has edges {f(x + b)}, 2x and {f(x - b)}]\n\nAll lengths are measured in centimetres.\n\nThe volume of cuboid A is {K} cm³ greater than the volume of cuboid B.\n\nWork out the value of x.\n\n(Total for Question 13 is 5 marks)", str(x0),
          ms(("P1", f"for setting up an equation using volumes, eg ({f(x + a1)})({f(2*x + a2)})({f(x + a3)}) = 2x({f(x + b)})({f(x - b)}) + {K}"), ("P1", "for process to find an expanded expression for the area of one face", "Condone one incorrect term"), ("P1", f"for a complete process to find a fully expanded expression for the volume of one cuboid, eg {f(sp.expand(A))} or {f(sp.expand(B))}"), ("P1", f"(dep P3) for correct rearrangement leading to a 3-term quadratic, eg {f(q)} = 0"), ("A1", "cao")),
          [f"V_A = {f(sp.expand(A))}", f"V_B = {f(sp.expand(B))}", f"{f(q)} = 0", f"x = {x0} (the other root is negative)"], ["Expansion errors with three brackets", f"Putting the {K} on the wrong side", "Giving the negative root"]))
    return out
U["Q13_U01"] = dict(type="algebra (volumes, form and solve a quadratic)", method="Expand, cubics cancel, solve quadratic, reject negative.", profile={"answer": "positive integer"}, gen=q13, orig="7")

# Q14 exact sine rule
Q14P = ((5, 2, 45, 30), (4, 3, 60, 30), (2, 6, 45, 60))  # AC = k√r, angle C, angle B
SIN = {30: sp.Rational(1, 2), 45: sp.sqrt(2)/2, 60: sp.sqrt(3)/2}
def q14():
    out = []
    for k, r, C, B in Q14P:
        AB = sp.nsimplify(k*sp.sqrt(r)*SIN[C]/SIN[B]); assert AB.is_integer and AB != 6
        out.append(sh("new side and angles", f"[ABC is a triangle. AC = {k}√{r} cm, angle ACB = {C}°, angle ABC = {B}°]\n\nABC is a triangle.\n\nWork out the length of AB.\n\n(Total for Question 14 is 3 marks)", f"{AB} cm",
          ms(("M1", f"for either sin {C} = {sp.sstr(SIN[C]).replace('sqrt', '√')} or sin {B} = {sp.sstr(SIN[B]).replace('sqrt', '√')}"), ("M1", f"for AB/sin {C} = {k}√{r}/sin {B} oe"), ("A1", "cao")),
          [f"Sine rule: AB/sin {C} = AC/sin {B}", f"AB = {k}√{r} × sin {C} ÷ sin {B}", f"= {AB}"], ["Pairing sides with the wrong angles", "Wrong exact trig values", "Not simplifying the surds"]))
    return out
U["Q14_U01"] = dict(type="trigonometry (sine rule, exact values)", method="Sine rule with exact trig values.", profile={"answer": "integer"}, gen=q14, orig="6")

# Q15 vectors: ratio XN : MN (collinear)
Q15P = ((1, 4, 1, 3), (1, 2, 1, 1), (2, 3, 2, 1))  # OM:MY = m1:m2, ON:NZ = n1:n2
def q15():
    out = []
    for m1, m2, n1, n2 in Q15P:
        m = F(m1, m1 + m2); n = F(n1, n1 + n2); assert m == n/(1 + n)
        r = 1/m; a, b = r.numerator, r.denominator; assert (a, b) != (4, 1)
        out.append(sh("new ratios", f"[OXYZ is a parallelogram with diagonal OY. M is on OY and N is on OZ]\n\nOXYZ is a parallelogram.\n\nOY = a and OZ = b\n\nM is the point on OY such that OM : MY = {m1} : {m2}\nN is the point on OZ such that ON : NZ = {n1} : {n2}\n\nWork out the ratio XN : MN\nYou must show all your working.\n\n(Total for Question 15 is 4 marks)", f"{a} : {b}",
          ms(("P1", f"for OM = {fs(m)}a or ON = {fs(n)}b, or OX = a − b"), ("P1", f"for XN = b − a + {fs(n)}b (= {fs(1 + n)}b − a) or MN = {fs(n)}b − {fs(m)}a"), ("P1", f"for XN = {fs(1 + n)}b − a and MN = {fs(n)}b − {fs(m)}a"), ("A1", f"for {a} : {b} oe", "A correct answer with no supportive working gets 0 marks")),
          ["OX = YZ... = a − b (OX + XY = OY, XY = OZ = b)", f"XN = −(a − b) + {fs(n)}b = {fs(1 + n)}b − a", f"MN = {fs(n)}b − {fs(m)}a", f"XN = {fs(r)} × MN, so XN : MN = {a} : {b}"], ["Wrong vector for OX", "Using the ratio parts as fractions of the wrong length", "Inverting the ratio"]))
    return out
U["Q15_U01"] = dict(type="vectors (collinear, ratio)", method="Express both in a and b; compare multiples.", profile={"answer": "integer ratio"}, gen=q15, orig="4 : 1")

# Q16 surds
def q16a():
    out = []
    for n, r in ((21, 7), (12, 3), (26, 13)):
        k = F(n, r); assert is_int(k) and (n, r) != (15, 5)
        out.append(sh("new surd", f"(a) Rationalise the denominator of {n}/√{r}\nGive your answer in its simplest form.\n\n(2)", f"{k}√{r}", ms(("M1", f"for {n}/√{r} × √{r}/√{r}"), ("A1", f"for {k}√{r} or √{k*k*r}")), [f"Multiply by √{r}/√{r}", f"{n}√{r}/{r} = {k}√{r}"], [f"Leaving {n}√{r}/{r} unsimplified", "Multiplying by √r on the top only"]))
    return out
Q16B = ((3, 4, 3, 1, 2), (5, 3, 2, 1, 2), (2, 5, 3, 1, 2))  # (√(k²r) − p)/(s + q√r)
def q16b():
    out = []
    for r, k, p, s, q in Q16B:
        R = sp.sqrt(r); e = sp.radsimp((sp.sqrt(k*k*r) - p)/(s + q*R)); e = sp.expand(e)
        den = sp.denom(sp.together(e)); num = sp.expand(sp.numer(sp.together(e)))
        a = num.subs(R, 0); b = -num.coeff(R)
        if den < 0: a, b, den = -a, -b, -den
        assert a > 0 and b > 0 and den > 1 and (a, b, den) != (32, 9, 11)
        out.append(sh("new surd expression", f"(b) Write (√{k*k*r} − {p})/({s} + {q}√{r}) in the form (a − b√{r})/c where a, b and c are integers.\n\n(4)", f"({a} − {b}√{r})/{den}",
          ms(("M1", f"(indep) for writing √{k*k*r} as {k}√{r}"), ("M1", f"for method to rationalise the denominator, eg ({k}√{r} − {p})/({s} + {q}√{r}) × ({s} − {q}√{r})/({s} − {q}√{r})"), ("M1", "(dep) for expanding terms, condone one error in numerator or denominator"), ("A1", f"for ({a} − {b}√{r})/{den} oe", f"Accept a = {a}, b = {b}, c = {den}")),
          [f"√{k*k*r} = {k}√{r}", f"Multiply top and bottom by {s} − {q}√{r}", f"Denominator {s}² − {q*q*r} = {s*s - q*q*r}", f"= ({a} − {b}√{r})/{den}"], ["Multiplying by the same bracket instead of the conjugate", "Errors expanding the numerator", f"Not simplifying √{k*k*r}"]))
    return out
U["Q16_U01"] = dict(type="surds (rationalise, simple)", method="Multiply by √r/√r.", profile={"answer": "k√r"}, gen=q16a, orig="3√5")
U["Q16_U02"] = dict(type="surds (rationalise with conjugate)", method="Simplify surd, multiply by conjugate, expand.", profile={"answer": "(a − b√r)/c"}, gen=q16b, orig="(32 − 9√3)/11")

# Q17 circle theorems: tangent, alternate segment, angle at centre
Q17P = ((48, 2), (36, 3), (66, 5))
def q17():
    out = []
    for t, k in Q17P:
        oac = F(t, k + 1); oab = k*oac; acb = 90 - oab; acd = acb + t; assert is_int(oac) and acd == 90 + oac and acd != 100 and oab < 90
        w = {2: "2", 3: "3", 5: "5"}[k]
        out.append(sh("new angle and multiple", f"[A, B and C are points on a circle, centre O. CD is a tangent to the circle at C. Lines OA, OB, AB, AC and BC are drawn]\n\nCD is a tangent to the circle.\n\nAngle BCD = {t}°\nAngle OAB = {w} × angle OAC\n\nWork out the size of angle ACD.\nWrite down any circle theorems that you use.\n\n(Total for Question 17 is 4 marks)", f"{acd}°",
          ms(("M1", f"for angle BAC = {t}"), ("M1", f"for angle OAC or angle OCA = {oac}, or angle OAB or angle OBA = {oab}"), ("M1", f"for angle ACB = (180 − {oab} − {oab}) ÷ 2 (= {acb}), or angle OCD = 90 or angle OCB = {90 - t}"), ("C1", f"for angle ACD = {acd} and one correct appropriate circle theorem", "Alternate segment theorem; angle at the centre is twice the angle at the circumference; tangent is perpendicular to the radius")),
          [f"Alternate segment: angle BAC = {t}", f"OAC + OAB = {t}, OAB = {k} × OAC: OAC = {oac}", f"OCA = {oac} (isosceles), OCD = 90 (tangent ⟂ radius)", f"ACD = 90 + {oac} = {acd}"], ["No circle theorems named", "Assuming angle BAC = angle BCA", "Missing the isosceles triangle"]))
    return out
U["Q17_U01"] = dict(type="circle theorems (multi-step with reasons)", method="Alternate segment, isosceles radii, tangent ⟂ radius.", profile={"answer": "integer degrees"}, gen=q17, orig="100")

# Q18 functions: inverse, composite
def q18a():
    out = []
    for a, b, c in ((3, 2, 7), (2, 5, 3), (4, 1, 5)):
        assert (a, b, c) != (5, 3, 4)
        out.append(sh("new function", f"f(x) = ({a}x − {b})/{c}\n\n(a) Find f⁻¹(x)\n\n(2)", f"({c}x + {b})/{a}",
          ms(("M1", f"for first step to change the subject of y = ({a}x − {b})/{c} or x = ({a}y − {b})/{c}, eg {c}y = {a}x − {b}"), ("A1", "oe", f"Answer of ({c}y + {b})/{a} gets M1A0")),
          [f"y = ({a}x − {b})/{c}", f"{c}y + {b} = {a}x", f"f⁻¹(x) = ({c}x + {b})/{a}"], ["Sign error moving the constant", "Leaving the answer in terms of y", "Reciprocal of f"]))
    return out
def q18b():
    out = []
    for gk, hp, hq, t in ((2, 3, 1, 7), (3, 2, 3, 4), (1, 4, 2, 6)):
        h = hp - hq*t; r = (h - gk)**2; assert r != 100
        hx = f"{hp} − {'' if hq == 1 else hq}x"
        out.append(sh("new functions", f"For all values of x\n\ng(x) = (x − {gk})² and h(x) = {hx}\n\n(b) Work out the value of gh({t})\n\n(2)", str(r),
          ms(("M1", f"for h({t}) = {hp} − {hq} × {t} (= {h}) and a clear intention to find g(\"{h}\"), or for (({hp} − {hq} × {t}) − {gk})², or for stating gh(x), eg ({hx} − {gk})²".replace("(= -", "(= −").replace('"-', '"−')), ("A1", "cao")),
          [f"h({t}) = {h}".replace("-", "−"), f"g({h}) = ({h} − {gk})² = {r}".replace("(-", "(−")], ["Working out hg instead", "Multiplying g(t) by h(t)", "Sign error squaring a negative"]))
    return out
U["Q18_U01"] = dict(type="functions (inverse)", method="Rearrange y = f(x).", profile={"answer": "(cx + b)/a"}, gen=q18a, orig="(4x + 3)/5")
U["Q18_U02"] = dict(type="functions (composite)", method="Apply h, then g.", profile={"answer": "square number"}, gen=q18b, orig="100")

# Q19 tournament probability
Q19P = (("tennis", F(7, 10), F(4, 10), F(6, 10), F(3, 10)), ("table tennis", F(8, 10), F(3, 10), F(5, 10), F(6, 10)), ("darts", F(5, 10), F(6, 10), F(4, 10), F(7, 10)))
def q19():
    out = []
    for g, pab, pac, pad, pcd in Q19P:
        r = pab*(pcd*pac + (1 - pcd)*pad); assert r != F(204, 1000)
        out.append(sh("new game and probabilities", f"In the semi-finals of a {g} tournament,\n    player A will play player B\nand player C will play player D.\n\nThe two winners will then play each other in the final.\n\nThe probability that player A will win against player B is {dec(pab)}\nThe probability that player A will win against player C is {dec(pac)}\nThe probability that player A will win against player D is {dec(pad)}\nThe probability that player C will win against player D is {dec(pcd)}\n\nWork out the probability that player A will win the {g} tournament.\n\n(Total for Question 19 is 4 marks)", dec(r),
          ms(("P1", f"for a process to find a correct product, eg P(A plays C in the final) = {dec(pab)} × {dec(pcd)} (= {dec(pab*pcd)}) or P(A plays D in the final) = {dec(pab)} × {dec(1 - pcd)} (= {dec(pab*(1 - pcd))})"), ("P1", f"for a process to find the probability of A winning against C or against D in the final, eg \"{dec(pab*pcd)}\" × {dec(pac)} (= {dec(pab*pcd*pac)}) or \"{dec(pab*(1 - pcd))}\" × {dec(pad)} (= {dec(pab*(1 - pcd)*pad)})"), ("P1", f"for a complete process, eg \"{dec(pab*pcd*pac)}\" + \"{dec(pab*(1 - pcd)*pad)}\""), ("A1", f"for {dec(r)} oe")),
          ["A must beat B", "Final opponent C or D", f"P = {dec(pab)} × ({dec(pcd)} × {dec(pac)} + {dec(1 - pcd)} × {dec(pad)}) = {dec(r)}"], ["Using P(C beats D) as P(D beats C)", "Only one possible final", "Adding instead of multiplying along a path"]))
    return out
U["Q19_U01"] = dict(type="probability (multi-stage, combined)", method="Paths: multiply along, add between.", profile={"answer": "3 d.p. decimal"}, gen=q19, orig="0.204")

# Q20 tangent to a circle at (p, 1)
def q20():
    out = []
    for r2 in (6, 7, 9):
        a = r2 - 1; assert a != 3 and math.isqrt(a)**2 != a
        out.append(sh("new circle", f"C is the circle with equation x² + y² = {r2}\n\nFind an equation of the tangent to C at the point (p, 1) where p > 0\nGive your answer in the form y + √a x = b where a and b are integers.\nYou must show all your working.\n\n(Total for Question 20 is 4 marks)", f"y + √{a}x = {r2}",
          ms(("P1", f"for process to find the value of p, eg √({r2} − 1²) (= √{a})"), ("P1", f"for a start to find the gradient of the tangent, eg gradient of radius = 1/√{a}, or gradient of tangent = −√{a}"), ("P1", f"(dep P1) for substituting (√{a}, 1) into y = −√{a}x + c, or y − 1 = −√{a}(x − √{a})"), ("A1", f"for y + √{a}x = {r2}", "A correct answer with no supportive working gets 0 marks")),
          [f"p = √({r2} − 1) = √{a}", f"Radius gradient 1/√{a}, tangent gradient −√{a}", f"y − 1 = −√{a}(x − √{a})", f"y + √{a}x = {r2}"], ["Using the radius gradient for the tangent", "Sign error in the perpendicular gradient", f"Simplifying √{a} wrongly"]))
    return out
U["Q20_U01"] = dict(type="circles (tangent equation)", method="Find point, perpendicular gradient, line through point.", profile={"answer": "y + √a x = b"}, gen=q20, orig="y + √3x = 4")

# Examiner report (1MA1 1H November 2024) common errors, added in front of each shadow's own list
ER = {
 "Q01_U01": ["Getting the digits right but misplacing the decimal point, eg dividing by 10 again (examiner report)"],
 "Q02_U01": ["Stopping at the probability instead of the number of times (examiner report)", "Dividing the known total by 2 instead of subtracting it from 1 (examiner report)", "Treating the dice as fair (÷ 6) (examiner report)"],
 "Q02_U02": ["Saying the answer will change without saying how (examiner report)", "Talking about the probability, not the number of times (examiner report)"],
 "Q03_U01": ["Not writing the answer as a mixed number (examiner report)"],
 "Q03_U02": ["Flipping the wrong fraction or both (examiner report)", "Dividing whole numbers and fractions separately (examiner report)", "Not showing the simplification to the final mixed number (examiner report)"],
 "Q04_U01": ["Giving 'corresponding angles' as the reason (examiner report)", "Trying to find a value for e (examiner report)", "Stopping at an equation such as ke + x = 180 (examiner report)"],
 "Q05_U01": ["Using the exact values instead of estimating (examiner report)", "Working out speed ÷ distance (examiner report)"],
 "Q05_U02": ["Mentioning only one of the two roundings (examiner report)", "Not considering the effect on the division (examiner report)"],
 "Q06_U01": ["Missing a c from the equation, or leaving a as a second variable (examiner report)", "Trial and improvement instead of an equation (examiner report)"],
 "Q07_U01": ["Describing what the graph shows instead of the rate (examiner report)", "'Negative correlation' or 'direct proportion' with no context (examiner report)"],
 "Q08_U01": ["Giving the area as the answer (examiner report)", "Using ½ × b × h for the base (examiner report)", "Multiplying force by pressure (examiner report)"],
 "Q09_U01": ["Plotting quartiles at quarters of the frequency or the mark range (examiner report)"],
 "Q09_U02": ["Treating the cf reading as the number who passed (examiner report)", "Not using the graph (examiner report)"],
 "Q10_U01": ["Multiplying the bases and adding the powers (examiner report)"],
 "Q10_U02": ["Giving the reciprocal (examiner report)", "Stopping at the root, eg (1/32)^(1/5) (examiner report)"],
 "Q11_U01": ["Giving the correct factorisation without explaining the error (examiner report)"],
 "Q11_U02": ["Stopping at a partial factorisation (examiner report)", "Writing km(m − 1) style answers (examiner report)"],
 "Q11_U03": ["Sign error in the second bracket, eg y(a − b) (examiner report)"],
 "Q12_U01": ["Halving the volume instead of the radius (examiner report)", "Not giving integers in the ratio (examiner report)"],
 "Q13_U01": ["Putting the difference on the wrong side of the equation (examiner report)", "Setting cuboid A's volume equal to the difference (examiner report)", "Expansion errors (examiner report)"],
 "Q14_U01": ["Wrong exact values of sin (examiner report)", "Right-angled trigonometry (examiner report)", "Errors combining surds (examiner report)"],
 "Q15_U01": ["Giving the vectors as the ratio instead of numbers (examiner report)", "Direction errors (examiner report)"],
 "Q16_U01": ["Not simplifying the fraction (examiner report)"],
 "Q16_U02": ["Multiplying by the same bracket or by √r instead of the conjugate (examiner report)", "Errors multiplying the surd terms (examiner report)"],
 "Q17_U01": ["Not naming a correct circle theorem (examiner report)", "Assuming angle OBC equals angle BCD, or ACD = 90 (examiner report)"],
 "Q18_U01": ["Rearranging errors (examiner report)", "Leaving the answer in terms of y (examiner report)", "Taking the reciprocal of f (examiner report)"],
 "Q18_U02": ["Expanding the square into four terms with errors, or −k² for (−k)² (examiner report)", "Multiplying or adding g(t) and h(t) (examiner report)"],
 "Q19_U01": ["Adding the products without the C v D result (examiner report)", "Multiplying A's three win probabilities (examiner report)"],
 "Q20_U01": ["Using the radius gradient for the tangent (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

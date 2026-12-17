"""ExamKI shadows for EDX_1MA1_2022_NOVEMBER_2H, part a (Q01_U01 to Q12_U02). 3 shadows per unit."""
from common import *
import math
U = {}; SKIP = {}
def s3(v): return f"{float(v):#.3g}"
def money(x):
    x = F(x); assert (x*100).denominator == 1
    s = f"{float(x):.2f}"; i, d = s.split(".")
    if len(i) > 4: i = i[:-3] + " " + i[-3:]
    return f"£{i}.{d}"
def num(x):
    s = f"{float(x):.4f}".rstrip("0").rstrip("."); return s
def rng3(v):
    a = round(v, 3); b = float(s3(v)); return min(a, b), max(a, b)

SKIP["Q02_U01"] = "Drawing a side elevation on a printed grid from a given front elevation and plan: the solid cannot be described fully in text without becoming a different, much easier task, and the answer is a drawing"

# ---------------- Q01 scatter graph (shared datasets) ----------------
def ds():
    out = []
    # S1 ice creams vs temperature
    xs = [12, 14, 15, 17, 18, 20, 21, 23, 25]; no = [2, -3, 4, -2, 3, -4, 1, 3, -2]
    pts = [(x, 5*x - 40 + n) for x, n in zip(xs, no)] + [(22, 15)]
    out.append(dict(pts=pts, out=(22, 15), xn="daily maximum temperature (°C)", yn="number of ice creams sold", xs="temperature", ys="ice creams sold",
        town="Mia keeps a record of the daily maximum temperature and the number of ice creams she sells at her kiosk on each of ten days.", given=48, step=1, tol=1, xu="°C", rng="0 to 30", yr="0 to 100",
        desc=lambda: "positive correlation: as the temperature increases, the number of ice creams sold increases",
        ask="Mia sells 48 ice creams on another day.", q="estimate the temperature on this day", ctx=" on this day"))
    xs = [1, 2, 2.5, 3, 4, 5, 5.5, 6.5, 7]; no = [1, -2, 2, -1, 2, -1, 1, -2, 0]
    pts = [(x, round(5.5*x + 14 + n)) for x, n in zip(xs, no)] + [(6, 18)]
    out.append(dict(pts=pts, out=(6, 18), xn="hours of revision", yn="test score (out of 60)", xs="hours of revision", ys="test score",
        town="Ten students each recorded the number of hours they spent revising and their score in a test.", given=35, step=0.5, tol=0.5, xu="hours", rng="0 to 8", yr="0 to 60",
        desc=lambda: "positive correlation: the more hours of revision, the higher the test score",
        ask="Another student scored 35 in the test.", q="estimate the number of hours this student spent revising", ctx=""))
    xs = [38, 45, 52, 58, 63, 70, 76, 82, 90]; no = [4, -6, 5, -3, 6, -4, 3, -5, 2]
    pts = [(x, round(4.5*x + 70 + n)) for x, n in zip(xs, no)] + [(60, 520)]
    out.append(dict(pts=pts, out=(60, 520), xn="floor area (m²)", yn="weekly rent (£)", xs="floor area", ys="weekly rent",
        town="An agent recorded the floor area and the weekly rent of ten flats in the same town.", given=400, step=1, tol=3, xu="m²", rng="30 to 100", yr="0 to 600",
        desc=lambda: "positive correlation: flats with a larger floor area have a higher weekly rent",
        ask="Another flat has a weekly rent of £400.", q="estimate the floor area of this flat", ctx=""))
    for d in out:
        main = [p for p in d['pts'] if p != d['out']]; n = len(main)
        mx = sum(p[0] for p in main)/n; my = sum(p[1] for p in main)/n
        b = sum((p[0]-mx)*(p[1]-my) for p in main)/sum((p[0]-mx)**2 for p in main); a = my - b*mx
        p = (d['given'] - a)/b; ans = round(p/d['step'])*d['step']
        assert abs(p - ans) < 0.3*d['step'] + 0.2 and min(q[1] for q in main) < d['given'] < max(q[1] for q in main)
        assert abs(p - ans) <= d['tol']*0.5 + 0.01
        d['ans'] = ans
        r = sum((p[0]-mx)*(p[1]-my) for p in main)/math.sqrt(sum((p[0]-mx)**2 for p in main)*sum((p[1]-my)**2 for p in main)); assert r > 0.95
        o = d['out']; assert abs(o[1] - (a + b*o[0])) > 4*max(abs(q[1] - (a + b*q[0])) for q in main)
    return out
DS = ds()
def ptxt(pts): return "; ".join(f"({num(x)}, {num(y)})" for x, y in pts)
def fig1(d): return [{"type": "scatter_graph", "x_label": d['xn'], "y_label": d['yn'], "points": [list(p) for p in d['pts']], "outlier": list(d['out'])}]
def intro1(d):
    return (f"{d['town']}\n\nThe scatter graph shows the information. The horizontal axis is the {d['xn']} (from {d['rng']}) and the vertical axis is the {d['yn']} (from {d['yr']}). "
            f"The ten points (horizontal value, vertical value) are:\n{ptxt(d['pts'])}\n\nOne of the points is an outlier.\n\n")
def q01a():
    out = []
    for d in DS:
        o = d['out']
        out.append(sh("new data set and context", intro1(d) + "(a) Write down the coordinates of this point.\n\n(1)", f"({num(o[0])}, {num(o[1])})",
          ms(("B1", "cao")), ["Find the point that does not follow the pattern of the others", f"Give (horizontal, vertical) = ({num(o[0])}, {num(o[1])})"],
          ["Giving the coordinates the wrong way round", "Choosing a point at the end of the pattern instead of the one away from it"], figures=fig1(d)))
    return out
U["Q01_U01"] = dict(type="statistics (scatter graph, outlier)", method="Spot the point away from the pattern and read its coordinates.", profile={"answer": "coordinates, positive values"}, gen=q01a, orig="(2, 1)")
def q01b():
    out = []
    for d in DS:
        out.append(sh("new data set and context", intro1(d) + f"(b) Ignoring the outlier, describe the relationship between the {d['xs']} and the {d['ys']}.\n\n(1)", d['desc']()[0].upper() + d['desc']()[1:],
          ms(("C1", f"correct description, eg {d['desc']()}", "Accept positive correlation", "Ignore any comment about strength")),
          ["Ignore the outlier", "Describe the trend in the other nine points, using the word correlation or describing how one variable changes as the other increases"],
          ["Writing only 'positive' without saying it is a correlation or describing the change", "Describing the outlier", "Describing the points as 'going up' without naming the variables"], figures=fig1(d)))
    return out
U["Q01_U02"] = dict(type="statistics (describe correlation)", method="Describe the trend ignoring the outlier.", profile={"answer": "words"}, gen=q01b, orig="Negative correlation (as rainfall decreases, sunshine increases)")
def q01c():
    out = []
    for d in DS:
        a = d['ans']; t = d['tol']; lo, hi = a - t, a + t
        out.append(sh("new data set and context", intro1(d).replace("One of the points is an outlier.\n\n", "") + f"{d['ask']}\n\n(c) Using the scatter graph, {d['q']}.\n\n{'' }(2)".replace("\n\n(2)", "\n\n(2)"), f"{num(a)} {d['xu']}",
          ms(("M1", f"for a suitable line of best fit drawn, or for a point marked at (x, {d['given']}), or a horizontal line drawn from {d['given']} across to the pattern of the points"), ("A1", f"answer in the range {num(lo)} to {num(hi)}")),
          ["Draw a line of best fit through the pattern of points", f"Draw across from {d['given']} on the vertical axis to the line, then down to the horizontal axis", f"Read off about {num(a)}"],
          ["Drawing the line of best fit too low or too high so the reading is outside the range", "Reading the vertical value instead of the horizontal value", "Using the outlier to fix the line"], figures=fig1(d)))
    return out
U["Q01_U03"] = dict(type="statistics (estimate from line of best fit)", method="Line of best fit then read across.", profile={"answer": "estimate within a range"}, gen=q01c, orig="3 to 4")

# ---------------- Q03 sequences ----------------
def q03a():
    out = []
    for a, c in ((4, 3), (5, 2), (9, 4)):
        t = [a*n + c for n in range(1, 6)]; assert c != 1 and a != 6
        out.append(sh("new sequence", f"Here are the first five terms of an arithmetic sequence.\n\n{'   '.join(map(str, t))}\n\n(a) Find an expression, in terms of n, for the nth term of this sequence.\n\n(2)", f"{a}n + {c}",
          ms(("B2", "oe"), ("(B1", f"for {a}n + c where c is an integer ≠ {c} or is missing)")), [f"Common difference = {a}", f"nth term is {a}n + c; n = 1 gives {t[0]}, so c = {c}"],
          [f"Giving n + {a}", f"Giving {a}n − {c} or {a}n + {t[0]}", "Writing the rule as 'add " + str(a) + "' only"]))
    return out
U["Q03_U01"] = dict(type="algebra (nth term, arithmetic sequence)", method="Common difference, then adjust constant.", profile={"answer": "an + c, positive integers"}, gen=q03a, orig="6n + 1")
def q03b():
    out = []
    for a, b, tgt in ((5, 4, -37), (12, 5, -48), (9, 7, -45)):
        n = F(a - tgt, b); yes = n.denominator == 1
        lst = [a - b*k for k in range(1, 4)]
        ans = f"Yes, n = {n}" if yes else f"No, n = {n.numerator}/{n.denominator} = {float(n):.4g} is not a whole number"
        assert a - b > 0 or True
        out.append(sh("new sequence and number" + ("" if yes else " (answer flipped)"), f"The nth term of a sequence is {a} − {b}n\n\n(b) Is {tgt} a term of this sequence?\nYou must show how you get your answer.\n\n(2)".replace("-", "−") , ans.replace("-", "−"),
          ms(("M1", f"for {a} − {b}n = {tgt} or {a} − {b} × {n} (= {tgt}) or starts to list terms of the sequence, with at least 3 correct, or any other valid method", f"{', '.join(str(v) for v in lst)}, ..."),
             ("A1", ("shown with working or an explanation, eg Yes and " + str(n) + " or the list of terms reaching " + str(tgt)) if yes else f"shown with working or an explanation, eg No and n = {float(n):.4g} (not a whole number)")),
          [f"Solve {a} − {b}n = {tgt}", f"n = {n if yes else float(n):.4g}", "n must be a positive whole number" if not yes else "n is a whole number so it is a term"],
          [f"Listing the sequence by subtracting {a} instead of {b}", f"Substituting n = {abs(tgt)}", "Saying yes without checking n is a whole number" if not yes else "Ending the list before reaching the number"]))
    return out
U["Q03_U02"] = dict(type="algebra (is a number a term of a sequence)", method="Set the nth term equal to the number and solve for n.", profile={"answer": "yes/no with n"}, gen=q03b, orig="Yes (n = 11)")

# ---------------- Q04 garden composite area ----------------
def q04():
    out = []
    for (W, r, h, cov, price, thing, who) in ((12, 6, 8, 12, "12.40", "wildflower seed", "Priya"), (9, 5, 7, 16, "8.75", "grass seed", "Tom"), (14, 8, 10, 18, "13.20", "lawn turf (sold in packs)", "Neil")):
        A1 = W*r; A2 = r*h; A3 = F(W*h, 2); A4 = math.pi*r*r/4; tot = A1 + A2 + float(A3) + A4; bags = tot/cov; nb = math.ceil(bags)
        assert 0.1 < bags - math.floor(bags) < 0.9; cost = F(nb)*F(price); assert money(cost) != "£186.15"
        pk = "bag" if "pack" not in thing else "pack"
        out.append(sh("new lengths and context", f"The diagram shows a plan of {who}'s garden.\n\n[Diagram: ABCO and DEFO are rectangles. CDO is a right-angled triangle with its right angle at O. AFO is a sector of a circle with centre O and angle AOF = 90°. Point O is inside the garden. A is directly above O and D is directly below O; F is directly to the left of O and C is directly to the right of O. AB = {W} m (the top edge, with B to the right of A), BC = {r} m (the right-hand edge going down from B), DE = {r} m (the bottom edge, with E to the left of D), EF = {h} m (the left-hand edge going up from E). The curve AF is the arc of the sector.]\n\n{who} is going to cover the garden with {thing}.\nEach {pk} of {thing.split(' (')[0]} covers {cov} m² of garden.\nEach {pk} costs £{price}\n\nWork out how much it will cost {who} to buy all the {pk}s needed.\n\n(Total for Question 4 is 5 marks)", money(cost),
          ms(("P1", f"for correctly finding the area of at least three sections, eg three of {W} × {r} (= {A1}), {r} × {h} (= {A2}), ½ × {W} × {h} (= {A3}), ¼ × π × {r}² (= {A4:.4f})", "Accept figures rounded or truncated to 1 dp or better throughout"),
             ("P1", f"for a method to find the number of {pk}s for one area or a combination of areas, eg \"{A1}\" ÷ {cov}"),
             ("P1", f"for a method to find the total area of all four sections, eg {A1} + {A2} + {A3} + {A4:.4f} (= {tot:.4f}), or adding the exact number of {pk}s for all four sections", "Dependent on correct processes for all four sections"),
             ("P1", f"for a method to find the cost, eg {nb} × {price}", f"The whole number of {pk}s must come from {tot:.4f} ÷ {cov} (= {bags:.4f}) rounded up"), ("A1", "cao")),
          [f"Areas: {A1}, {A2}, {A3}, {A4:.2f} m²", f"Total = {tot:.2f} m²; {tot:.2f} ÷ {cov} = {bags:.2f}, so {nb} {pk}s", f"{nb} × {price} = {money(cost)}"],
          [f"Not rounding the number of {pk}s up to a whole number", "Using the full circle or a half circle instead of a quarter", "Finding the area of the triangle without the ½", "Missing one of the four sections"],
          figures=[{"type": "composite_plan", "AB": W, "BC": r, "DE": r, "EF": h, "sector_radius": r, "caption": "Not drawn accurately"}]))
    return out
U["Q04_U01"] = dict(type="mensuration (composite area, rounding up bags)", method="Four areas, total, divide, round up, multiply by price.", profile={"givens": "integers, price 2 d.p.", "working": "pi needed", "answer": "money 2 d.p."}, gen=q04, orig="£186.15")

# ---------------- Q05 trig ----------------
def q05():
    out = []
    for hyp, ang, shape in ((17.2, 38, "ABC"), (9.6, 64, "PQR"), (23.4, 27, "XYZ")):
        v = hyp*math.cos(math.radians(ang)); assert not s3(v).endswith("0") and v != round(v, 3) and s3(v) != "8.73"
        lo, hi = rng3(v); a, b, c = shape
        out.append(sh("new lengths and angle", f"[Diagram: right-angled triangle {a}{b}{c}, right angle at {b}; {a}{c} = {hyp} cm (the longest side), angle {a}{c}{b} = {ang}°, side {c}{b} = x cm]\n\nWork out the value of x.\nGive your answer correct to 3 significant figures.\n\nx = ...\n\n(Total for Question 5 is 2 marks)", f"{s3(v)}",
          ms(("M1", f"for a correct trig statement, eg {hyp} × cos {ang} or cos {ang} = x ÷ {hyp}", "Can use a combination of skills but must have only one unknown"), ("A1", f"answer in the range {lo:.3f} to {hi:.3f}".rstrip("0") if False else f"answer in the range {lo:.3f} to {hi:.3f}", "If an answer is given in the range in working and then rounded incorrectly award full marks")),
          [f"x is adjacent to the {ang}° angle and {hyp} is the hypotenuse, so use cos", f"x = {hyp} × cos {ang} = {v:.4f}", f"x = {s3(v)}"], ["Using sin or tan instead of cos", "Dividing instead of multiplying (x = " + str(hyp) + " ÷ cos " + str(ang) + ")", "Calculator in radian mode"],
          figures=[{"type": "triangle", "right_angle": b, "hypotenuse": f"{a}{c}", "angle": ang}]))
    return out
U["Q05_U01"] = dict(type="geometry (trigonometry, adjacent side)", method="Use cos with hypotenuse and angle, round to 3 s.f.", profile={"answer": "3 s.f. decimal"}, gen=q05, orig="8.73")

# ---------------- Q06 compound interest ----------------
def q06():
    out = []
    for P, r1, r2, who, what in ((5200, F(2), F(3, 2), "Ben", "account"), (6400, F(5, 2), F(3, 2), "Sana", "savings account"), (4800, F(4), F(3, 2), "Pavel", "bond")):
        y1 = P*(1 + r1/100); y2 = y1*(1 + r2/100); assert (y2*100).denominator == 1 and y2 != F("7318.15")
        m = (1 + r1/100)*(1 + r2/100)
        out.append(sh("new amount and rates", f"{who} invests £{P} for 2 years in {"an" if what[0] in "aeiou" else "a"} {what} paying compound interest.\nIn the first year, the rate of interest is {num(r1)}%\nIn the second year, the rate of interest is {num(r2)}%\n\nWork out the value of {who}'s investment at the end of 2 years.\n\n(Total for Question 6 is 3 marks)", money(y2),
          ms(("M1", f"for a correct first step, eg working out the increase for one year, {P} × (100 + {num(r1)}) ÷ 100 (= {num(y1)}) oe, or {P} × {num(r1)} ÷ 100, or finding the multiplier for both years, eg {num(1 + r1/100)} × {num(1 + r2/100)} (= {float(m):.6g})", f"{num(y1)} or {num(y1 - P)} implies M1"),
             ("M1", f"for a compound method, eg {P} × {num(1 + r1/100)} × {num(1 + r2/100)} oe or \"{num(y1)}\" × {num(r2)} ÷ 100 (= {num(y2 - y1)})", f"{num(y2 - P)} implies M1M1A0"), ("A1", "cao")),
          [f"Year 1: {P} × {num(1 + r1/100)} = {num(y1)}", f"Year 2: {num(y1)} × {num(1 + r2/100)} = {num(y2)}", money(y2)], ["Finding only the interest (stopping at " + money(y2 - P) + ")", "Using simple interest", "Adding the two rates and applying once"]))
    return out
U["Q06_U01"] = dict(type="number (compound interest, different rates)", method="Multiply by each year's multiplier.", profile={"givens": "integer amount, % with one 1.5/2.5 style decimal", "answer": "money 2 d.p."}, gen=q06, orig="£7318.15")

# ---------------- Q07 quadratic graph ----------------
def q07pts(bb, cc):
    xs = [i/2 for i in range(0, 2*bb + 1)]
    return [(x, x*x - bb*x + cc) for x in xs]
Q07P = ((8, 9), (4, 2), (10, 19))
def q07intro(bb, cc):
    pts = q07pts(bb, cc)
    return (f"Here is the graph of y = x² − {bb}x + {cc}\n\n[The graph is a smooth ∪-shaped curve drawn on a grid with x from 0 to {bb}. It passes through these points (x, y): " + "; ".join(f"({num(x)}, {num(y)})" for x, y in pts) + "]\n\n")
def q07fig(bb, cc): return [{"type": "quadratic_graph", "equation": f"y = x² − {bb}x + {cc}", "points": [list(p) for p in q07pts(bb, cc)]}]
def q07a():
    out = []
    for bb, cc in Q07P:
        assert cc != 4
        out.append(sh("new quadratic", q07intro(bb, cc) + f"(a) Write down the y intercept of the graph of y = x² − {bb}x + {cc}\n\n(1)", str(cc), ms(("B1", f"for {cc}", f"Condone (0, {cc}) or 0, {cc}")), [f"The y intercept is where x = 0", f"y = {cc}"], ["Giving the x intercepts", "Giving the turning point"], figures=q07fig(bb, cc)))
    return out
def q07b():
    out = []
    for bb, cc in Q07P:
        tx = bb//2; ty = tx*tx - bb*tx + cc; assert ty < 0 and (tx, ty) != (3, -5)
        out.append(sh("new quadratic", q07intro(bb, cc) + f"(b) Write down the coordinates of the turning point of the graph of y = x² − {bb}x + {cc}\n\n(1)", f"({tx}, {ty})", ms(("B1", "cao")), ["The turning point is the lowest point of the curve", f"({tx}, {ty})"], ["Giving the coordinates the wrong way round", "Giving the y intercept"], figures=q07fig(bb, cc)))
    return out
def q07c():
    out = []
    for bb, cc in Q07P:
        d = math.sqrt(bb*bb - 4*cc); r1 = (bb - d)/2; r2 = (bb + d)/2
        a1, a2 = round(r1, 1), round(r2, 1); assert abs(r1 - a1) < 0.0501 and abs(r2 - a2) < 0.0501 and (r1, r2) != (0.8, 5.2)
        out.append(sh("new quadratic", q07intro(bb, cc) + f"(c) Use the graph to find estimates for the roots of x² − {bb}x + {cc} = 0\n\n(2)", f"x ≈ {a1} and x ≈ {a2}",
          ms(("M1", "for a correct method, eg marking both intercepts with the x-axis or one correct solution", "Accept both solutions given as a coordinate for M1"), ("A1", f"for answers in the range {a1 - 0.1:.1f} to {a1 + 0.1:.1f} and {a2 - 0.1:.1f} to {a2 + 0.1:.1f}", "Algebraic methods score 0 marks")),
          ["The roots are where the curve crosses the x-axis (y = 0)", f"Read off x ≈ {a1} and x ≈ {a2}"], ["Solving algebraically instead of reading from the graph", "Reading y values instead of x values", "Giving only one root"], figures=q07fig(bb, cc)))
    return out
U["Q07_U01"] = dict(type="graphs (y intercept of quadratic)", method="Read y where x = 0.", profile={"answer": "positive integer"}, gen=q07a, orig="4")
U["Q07_U02"] = dict(type="graphs (turning point)", method="Read the minimum point.", profile={"answer": "coordinates, negative y"}, gen=q07b, orig="(3, −5)")
U["Q07_U03"] = dict(type="graphs (roots from graph)", method="Read where the curve crosses y = 0.", profile={"answer": "two 1 d.p. estimates, both positive"}, gen=q07c, orig="0.8 and 5.2")

# ---------------- Q08 percentage profit ----------------
def q08():
    out = []
    for cp, sp, who, what in ((200, 229, "Raj", "bicycle"), (80, 94, "Ellie", "phone case"), (400, 434, "Omar", "guitar")):
        p = F(sp - cp, cp)*100; assert p.denominator <= 2 and p != F(25, 2)
        out.append(sh("new prices and item", f"{who} buys a {what} for £{cp}\n{who} sells the {what} for £{sp}\n\nWork out {who}'s percentage profit.\n\n(Total for Question 8 is 3 marks)", f"{num(p)}%",
          ms(("M1", f"for {sp} − {cp} (= {sp - cp}) or {sp}/{cp} (= {float(F(sp, cp)):.4g}) or {sp}/{cp} × 100 (= {float(F(sp, cp)*100):.4g})"), ("M1", f"for \"{sp - cp}\" ÷ {cp} × 100 or \"{float(F(sp, cp)*100):.4g}\" − 100 or (\"{float(F(sp, cp)):.4g}\" − 1) × 100"), ("A1", "cao")),
          [f"Profit = {sp} − {cp} = {sp - cp}", f"{sp - cp} ÷ {cp} × 100 = {num(p)}%"], ["Dividing the profit by the selling price", "Giving the profit in pounds or the 'percentage of the cost price' (" + num(F(sp, cp)*100) + "%) without subtracting 100"]))
    return out
U["Q08_U01"] = dict(type="number (percentage profit)", method="Profit divided by cost times 100.", profile={"answer": "decimal percentage, 1 d.p."}, gen=q08, orig="12.5")

# ---------------- Q09 parallel lines ----------------
def q09():
    out = []
    for (l1, m1, l2, m2, c2) in (("y = x/3 + 2", F(1, 3), (6, 3, 11), F(1, 2), 0), ("y = (3/4)x − 2", F(3, 4), (8, 6, 5), F(3, 4), 0), ("y = (2/5)x + 3", F(2, 5), (5, 3, 4), F(3, 5), 0)):
        a, b, c = l2; assert F(b, a) == m2
        par = m1 == m2; assert (c2 == 0)
        e2 = f"{a}y = {b}x + {c}"
        ans = (f"Yes: both lines have gradient {fs(m1)}" if par else f"No: the gradients are {fs(m1)} and {fs(m2)}, which are different")
        out.append(sh("new equations" + ("" if par else " (answer flipped)"), f"Here are the equations of two straight lines.\n\n{l1}          {e2}\n\nTariq says that these lines are parallel.\n\nIs Tariq correct?\nYou must give a reason for your answer.\n\n(Total for Question 9 is 2 marks)", ans,
          ms(("M1", f"for starting to manipulate an equation, eg y = {fs(m2)}x + {fs(F(c, a))} or {a}y = {b}x + {c} written with y = ... or the other equation with a y coefficient of {a}", "Ignore constant terms for both marks"),
             ("A1", f"for a statement and equations which can be used to show that the gradients are {'the same' if par else 'different'}, eg y = {fs(m1)}x + ... and y = {fs(m2)}x + ... and {'both have a gradient of ' + fs(m1) if par else 'the gradients are ' + fs(m1) + ' and ' + fs(m2)}")),
          [f"Write {e2} as y = {fs(m2)}x + {fs(F(c, a))}", f"Gradients: {fs(m1)} and {fs(m2)}", "Parallel lines have equal gradients" if par else "The gradients are not equal so the lines are not parallel"],
          ["Comparing the equations as given (e.g. the coefficient of x) without making the y coefficients the same", "Not giving a conclusion"]))
    return out
U["Q09_U01"] = dict(type="algebra (parallel lines, gradients)", method="Rearrange to the same form and compare gradients.", profile={"answer": "yes/no with gradients"}, gen=q09, orig="Yes (both gradient 1/2)")

# ---------------- Q10 reverse percentage ----------------
def q10():
    out = []
    for V, d1, d2, what, who in ((24500, 16, 22, "motorbike", "Dev"), (13200, 12, 18, "laptop", "Ines"), (18600, 25, 15, "van", "Wale")):
        m1 = F(100 - d1, 100); m2 = F(100 - d2, 100); fin = V*m1*m2; mid = V*m1; assert (fin*100).denominator == 1 and V != 17500
        out.append(sh("new rates and item", f"{who} bought a {what}.\nIn the first year after {who} bought the {what}, its value depreciated at a rate of {d1}% per annum.\nIn the second year after {who} bought the {what}, its value depreciated at a rate of {d2}% per annum.\nAt the end of the second year the {what} was worth {money(fin)}\n\nWhat was the value of the {what} when {who} bought it?\n\n(Total for Question 10 is 3 marks)", money(V),
          ms(("P1", f"for a process to find the value at the end of year 1, eg {num(fin)} ÷ {num(m2)} (= {num(mid)}) or {num(fin)} ÷ {num(m1)} (= {num(fin/m1)}), or for finding the combined multiplier, eg {num(m1)} × {num(m2)} (= {float(m1*m2):.6g})"), ("P1", f"for a complete process to find the initial value, eg \"{num(mid)}\" ÷ {num(m1)} or \"{num(fin/m1)}\" ÷ {num(m2)} or {num(fin)} ÷ \"{float(m1*m2):.6g}\""), ("A1", "cao")),
          [f"Multipliers: {num(m1)} and {num(m2)}", f"Value after year 1 = {num(fin)} ÷ {num(m2)} = {num(mid)}", f"Original = {num(mid)} ÷ {num(m1)} = {money(V)}"], [f"Multiplying by {num(1 + F(d1, 100))} and {num(1 + F(d2, 100))} instead of dividing by {num(m1)} and {num(m2)}", "Adding the percentages", "Dividing by the rates in the wrong order and then rounding"]))
    return out
U["Q10_U01"] = dict(type="number (reverse percentage, two depreciations)", method="Divide by each multiplier in turn.", profile={"givens": "whole-number percentages, 2 d.p. money", "answer": "money, whole pounds"}, gen=q10, orig="£17500")

# ---------------- Q11 box plot from cumulative frequency ----------------
Q11D = ((60, "puzzle", "seconds", "0 to 100", 28, 92, [(28, 0), (36, 6), (44, 15), (50, 22), (55, 30), (62, 38), (70, 45), (80, 53), (86, 57), (92, 60)]),
        (80, "word search", "seconds", "0 to 100", 15, 85, [(15, 0), (22, 8), (30, 20), (38, 32), (45, 40), (55, 52), (62, 60), (70, 68), (78, 75), (85, 80)]),
        (40, "quiz", "seconds", "0 to 120", 30, 100, [(30, 0), (42, 4), (50, 10), (58, 15), (64, 20), (72, 26), (78, 30), (90, 36), (100, 40)]))
def q11():
    out = []
    for n, thing, unit, axis, mn, mx, tab in Q11D:
        d = dict((cf, t) for t, cf in tab); lq, md, uq = d[n//4], d[n//2], d[3*n//4]; assert (mn, lq, md, uq, mx) != (24, 42, 54, 64, 96)
        cfs = [c for t, c in tab]; assert cfs == sorted(cfs) and tab[0][1] == 0 and tab[-1][1] == n and tab[0][0] == mn and tab[-1][0] == mx
        out.append(sh("new data and context", f"In an experiment, {n} students each completed a {thing}.\n\nThe cumulative frequency graph shows information about the times taken for the {n} students to complete the {thing}.\n\n[The graph is a smooth increasing curve with time taken ({unit}, horizontal axis {axis}) and cumulative frequency (vertical axis 0 to {n}). It passes through these points (time, cumulative frequency): " + "; ".join(f"({t}, {c})" for t, c in tab) + f"]\n\nFor these {n} students,\nthe least time taken was {mn} {unit}\nthe greatest time taken was {mx} {unit}.\n\nOn a grid with a horizontal axis for time taken ({unit}), draw a box plot for the distribution of the times taken by the students.\n\n(Total for Question 11 is 3 marks)",
          f"Box plot with minimum {mn}, lower quartile {lq}, median {md}, upper quartile {uq}, maximum {mx} (box from {lq} to {uq} with a line at {md}, whiskers to {mn} and {mx})",
          ms(("B3", "for a fully correct box plot", "Box can be of any height. Accept ends that are marked (eg line, cross, dot) or defined by the end of the whiskers if clear"),
             ("(B2", f"for a box plot showing a box and at least 3 correctly plotted values from {mn}, {lq}, {md}, {uq}, {mx})"),
             ("(B1", f"for correctly identifying one of the LQ ({lq}), median ({md}) or UQ ({uq}) from the cumulative frequency graph)", "May be implied by one of these correct on the box plot")),
          [f"Lower quartile: cumulative frequency {n//4} gives {lq}", f"Median: cumulative frequency {n//2} gives {md}", f"Upper quartile: cumulative frequency {3*n//4} gives {uq}", f"Draw the box from {lq} to {uq} with a line at {md}, and whiskers to {mn} and {mx}"],
          [f"Reading the quartiles at {n//4}, {n//2}, {3*n//4} wrongly (eg using 25, 50, 75 as if the total were 100)", "Plotting the cumulative frequencies instead of the times", "Not including the least and greatest values", "Joining the whiskers through the box"],
          figures=[{"type": "cumulative_frequency_graph", "points": [list(p) for p in tab]}, {"type": "box_plot_target", "five_number_summary": [mn, lq, md, uq, mx]}]))
    return out
U["Q11_U01"] = dict(type="statistics (box plot from cumulative frequency)", method="Read LQ, median, UQ from the curve, draw box plot with min and max.", profile={"answer": "five-number summary, integers"}, gen=q11, orig="24, 42, 54, 64, 96")

# ---------------- Q12 iteration ----------------
Q12P = (("1.18", "bacteria in a culture", "a culture"), ("1.09", "fish in a lake", "a lake"), ("1.07", "deer in a forest", "a forest"))
def q12a():
    out = []
    for ks, what, _ in Q12P:
        k = F(ks); n = 1
        while k**n < 2: n += 1
        assert n != 6 and (k**(n - 1)) < 2 <= k**n
        vals = ", ".join(f"{float(k**i):.2f}" for i in range(1, n + 1))
        out.append(sh("new multiplier and context", f"The number of {what} at the start of the year n is P_n\nThe number of {what} at the start of year (n + 1) is P_(n+1), where\n\nP_(n+1) = kP_n\n\nGiven that k has a constant value of {ks}\n\n(a) find out how many years it takes for the number of {what} to double.\nYou must show how you get your answer.\n\n(2)", f"{n}",
          ms(("M1", f"for an attempt to evaluate {ks}ⁿ for at least one value of n (with n > 1)", f"{vals}", "May be used with a starting value", "Values rounded or truncated to 2 dp or better"), ("A1", f"{n} years coming from finding n such that {ks}ⁿ ≥ 2")),
          [f"After n years the population is multiplied by {ks}ⁿ", f"{ks}^{n - 1} = {float(k**(n - 1)):.3f} (less than 2) and {ks}^{n} = {float(k**n):.3f} (more than 2)", f"It takes {n} years"],
          [f"Multiplying {ks} by the number of years instead of using powers", f"Using {ks} × 2", "Stopping at the year before the population reaches double"]))
    return out
def q12b():
    out = []
    for ks, what, _ in Q12P:
        k = F(ks); n = 1
        while k**n < 2: n += 1
        out.append(sh("k decreases (answer changed)", f"The number of {what} at the start of the year n is P_n\nThe number of {what} at the start of year (n + 1) is P_(n+1), where P_(n+1) = kP_n\n\nGiven that k has a constant value of {ks}, the number of {what} takes {n} years to double (this was the answer to an earlier part of the question).\n\nThe value of k actually decreases year on year from its value of {ks} in year 1\n\n(b) How does this affect the number of years, {n}, that it takes for the number of {what} to double?\n\n(1)", f"It will take longer than {n} years to double (the answer increases)",
          ms(("C1", "for explanation", f"Acceptable examples: it will increase; the number of years will go up; it will take longer than {n} years; the answer of {n} will be an underestimate", "Not acceptable examples: it will decrease; it will be an overestimate; we can't tell; it will stay the same")),
          [f"With a smaller k each year the population grows by less", f"So more than {n} years are needed to double"], ["Saying it will decrease because k decreases", "Saying the population halves"]))
    return out
U["Q12_U01"] = dict(type="algebra/number (iteration, repeated multiplication)", method="Evaluate k^n until it passes 2.", profile={"givens": "decimal multiplier 1.xx", "answer": "integer years"}, gen=q12a, orig="6")
U["Q12_U02"] = dict(type="number (effect of changing multiplier)", method="Interpret how changing k affects doubling time.", profile={"answer": "explanation"}, gen=q12b, orig="It will take fewer years (decrease)")

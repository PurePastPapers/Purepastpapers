"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2020 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2020_NOVEMBER_3H"
U = {}
x, y = sp.symbols('x y')
SKIP = {"Q16_U03": "1-mark explanation: speed ÷ time gives the average acceleration, not the gradient of the tangent; the answer is the same fact whatever the numbers.",
        "Q20_U01": "1-mark item whose printed scheme answer (9891, one of the listed numbers) does not match the question wording, so a faithful shadow cannot be made."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def es(e):
    s = str(sp.expand(e)).replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def sf(v, n): return float(f"{v:.{n}g}")
def stdf(v, n=2):
    m, e = f"{v:.{n-1}e}".split('e'); e = int(e)
    return f"{m} × 10{''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] if c.isdigit() else '⁻' for c in str(e))}"

# ---------------- Q01 indices and inequality ----------------
def q01a():
    out = []
    for v, a, b in [("p", 4, 7), ("t", 3, 9), ("k", 2, 5)]:
        out.append(sh("new letter and powers", f"(a) Simplify {v}{'⁰¹²³⁴⁵⁶⁷⁸⁹'[a]} × {v}{'⁰¹²³⁴⁵⁶⁷⁸⁹'[b]}\n\n(1)", f"{v}{''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] for c in str(a+b))}",
          ms(("B1", "cao")), [f"Same base, so add the powers: {a} + {b} = {a+b}"], ["Multiplying the powers", f"Writing {v}^{a*b}"], cw="Simplify"))
    return out
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def pw(v, k): return "" if k == 0 else (v if k == 1 else v + SUP[k])
def q01b():
    out = []
    for (a, b), (c, d), (p, q) in [(("a", "b"), (5, 3), (2, 1)), (("p", "q"), (7, 2), (3, 1)), (("m", "n"), (3, 5), (1, 2))]:
        r = pw(a, c - p) + pw(b, d - q)
        out.append(sh("new letters and powers", f"(b) Simplify {pw(a, c)}{pw(b, d)}/({pw(a, p)}{pw(b, q)})\n\n(2)", r,
          ms(("M1", f"for partial simplification, eg {pw(a, c-p)} or {pw(b, d-q)}", "May be seen as simplification in original fraction"), ("A1", f"for {r}")),
          [f"{a}: {c} − {p} = {c-p}", f"{b}: {d} − {q} = {d-q}", f"Answer {r}"], ["Dividing the powers", "Forgetting a letter with power 1"], cw="Simplify"))
    return out
def q01c():
    out = []
    for a, b, c in [(3, 4, 5), (7, 3, 4), (2, 5, 3)]:
        v = F(b * c, a)
        out.append(sh("new coefficients", f"(c) Solve {a}x/{b} > {c}\n\n(2)", f"x > {fs(v)}",
          ms(("M1", f"for {a}x > {b*c} or {a}x = {b*c} or critical value {fs(v)}", "Allow other signs for this mark"), ("A1", f"x > {fs(v)} oe")),
          [f"Multiply both sides by {b}: {a}x > {b*c}", f"Divide by {a}: x > {fs(v)}"], [f"Multiplying only one side by {b}", "Writing x = instead of x >"], cw="Solve"))
    return out
U["Q01_U01"] = dict(type="maths calculation (index laws)", method="Add the powers when multiplying.", profile={"answer": "power of a letter"}, gen=q01a, orig="n⁸")
U["Q01_U02"] = dict(type="maths calculation (index laws)", method="Subtract powers of each letter when dividing.", profile={"answer": "algebraic term"}, gen=q01b, orig="cd³")
U["Q01_U03"] = dict(type="algebra (linear inequality)", method="Multiply by the denominator then divide by the coefficient.", profile={"answer": "x > fraction"}, gen=q01c, orig="x > 14/5")

# ---------------- Q02 total time ----------------
def hm(h):
    m = h * 60; return int(m // 60), int(m % 60)
def q02():
    out = []
    for nm, (d1, s1), (d2, s2) in [("Zara", (36, 16), (10, 6)), ("Tom", (28, 16), (15, 9)), ("Priya", (42, 24), (7, 6))]:
        t1, t2 = F(d1, s1), F(d2, s2); H, M = hm(t1 + t2); assert (t1 + t2) * 60 % 1 == 0 and M != 0 and (H, M) != (2, 45)
        out.append(sh("new distances and speeds", f"{nm} cycles a distance of {d1} km at an average speed of {s1} km/h.\n{'She' if nm != 'Tom' else 'He'} then runs a distance of {d2} km at an average speed of {s2} km/h.\n\nWork out the total time {nm} takes.\nGive your answer in hours and minutes." + tot(2, 3), f"{H} hours {M} minutes",
          ms(("P1", f"for {d1} ÷ {s1} (= {dec(t1)}) or {d2} ÷ {s2} (= {dec(t2) if (t2*100)%1==0 else str(int(t2*60))+' minutes'})", "May be written in hours and/or minutes"), ("P1", f"for finding the sum of their two times, eg {int((t1+t2)*60)} (minutes)"), ("A1", "cao")),
          [f"Cycle: {d1} ÷ {s1} = {int(t1*60)} minutes", f"Run: {d2} ÷ {s2} = {int(t2*60)} minutes", f"Total {int((t1+t2)*60)} minutes = {H} h {M} min"], ["Treating decimal hours as minutes (eg 1.75 h = 1 h 75 min)", "Multiplying distance by speed"], cw="Work out"))
    return out
U["Q02_U01"] = dict(type="maths calculation (speed, distance, time)", method="Time = distance ÷ speed for each stage, add and convert to hours and minutes.", profile={"answer": "hours and minutes"}, gen=q02, orig="2 hours 45 minutes")

# ---------------- Q03 error interval ----------------
def q03():
    out = []
    for r in ["6.7", "12.3", "3.0"]:
        v = F(r); lo, hi = v - F(1, 20), v + F(1, 20)
        out.append(sh("new rounded value", f"A number, m, is rounded to 1 decimal place.\nThe result is {r}\n\nComplete the error interval for m.\n\n____ ≤ m < ____" + tot(3, 2), f"{dec(lo)} ≤ m < {dec(hi)}",
          ms(("B1", f"for {dec(lo)} in the correct position"), ("B1", f"for {dec(hi)} in the correct position", f"Accept {dec(hi)[:-1]}{int(dec(hi)[-1])-1}99... oe")),
          ["Half of 0.1 is 0.05", f"{r} − 0.05 = {dec(lo)}, {r} + 0.05 = {dec(hi)}"], [f"Using {r} ± 0.5", "Putting ≤ at the upper end"], cw="Complete"))
    return out
U["Q03_U01"] = dict(type="maths calculation (error intervals)", method="Add and subtract half of 0.1.", profile={"answer": "decimal bounds"}, gen=q03, orig="9.35 ≤ m < 9.45")

# ---------------- Q04 grass seed ----------------
Q04 = [("Maisie", 2, (4, 6), F(5, 2), (9, 7), 3, ("one", F(1)), "No"), ("Leo", 4, (6, 10), 3, (12, 11), 4, ("one", F(3, 2)), "No"), ("Ruth", 3, (6, 8), 2, (12, 10), 3, ("big", 4), "Yes")]
def q04_d(i):
    nm, kg, (a, b), bx, (c, d), nb, _, _ = Q04[i]
    need = F(kg) * c * d / (a * b); have = bx * nb
    s = f"{nm} knows that {pr(nm)} needs {kg} kg of grass seed to make a rectangular lawn {a} m by {b} m.\nGrass seed is sold in {dec(bx)} kg boxes.\n\n{nm} wants to make a rectangular lawn {c} m by {d} m.\n{pr(nm).capitalize()} has {nb} boxes of grass seed.\n\n"
    return nm, kg, a, b, bx, c, d, nb, need, have, s
def nd(v): return dec(v) if (F(v) * 100) % 1 == 0 else dec(v, 2)
def pr(nm): return "he" if nm == "Leo" else "she"
def q04a():
    out = []
    for i in range(3):
        nm, kg, a, b, bx, c, d, nb, need, have, s = q04_d(i); ok = have >= need
        out.append(sh("new lawns and boxes" + ("" if ok else " (this time not enough)"), s + f"(a) Has {nm} got enough grass seed to make a lawn {c} m by {d} m?\nYou must show all your working.\n\n(4)",
          f"{'Yes' if ok else 'No'}: needs {nd(need) if need.denominator > 1 and (need*100)%1 else dec(need)} kg, has {dec(have)} kg",
          ms(("P1", f"for start of process, eg {a} × {b} (= {a*b}) or {c} × {d} (= {c*d}) or {nb} × {dec(bx)} (= {dec(have)} (kg))"),
             ("P1", f"for process using ratio of areas, eg {c*d} ÷ {a*b} (= {dec(F(c*d, a*b), 2)}) or finding coverage for 1 kg, eg {a*b} ÷ {kg} (= {dec(F(a*b, kg), 2)} m²)"),
             ("P1", f"for process to find amount of seed needed, eg {c*d} ÷ {a*b} × {kg} (= {nd(need)} kg) or area that can be seeded, eg {dec(have)} ÷ {kg} × {a*b} (= {dec(have*a*b/kg, 2)} m²)"),
             ("C1", f"for \"{'Yes' if ok else 'No'}\" supported by correct figures, eg {nd(need)} and {dec(have)} or {dec(have*a*b/kg, 2)} and {c*d}")),
          [f"Area ratio {c*d} ÷ {a*b} = {dec(F(c*d, a*b), 3)}", f"Seed needed = {dec(F(c*d, a*b), 3)} × {kg} = {nd(need)} kg", f"{nb} boxes = {dec(have)} kg", f"{dec(have)} {'≥' if ok else '<'} {nd(need)}, so {'yes' if ok else 'no'}"],
          ["Using a length ratio instead of the area ratio", "Comparing boxes with kilograms"], cw="Has ... got enough"))
    return out
def q04b():
    out = []
    for i in range(3):
        nm, kg, a, b, bx, c, d, nb, need, have, s = q04_d(i); kind, w = Q04[i][6]; ans = Q04[i][7]
        new = bx * (nb - 1) + w; okn = new >= need
        if kind == "one":
            info = f"{nm} opens the {nb} boxes of grass seed.\n{pr(nm).capitalize()} finds that {nb - 1} of the boxes contain {dec(bx)} kg of grass seed.\nThe other box contains {dec(w)} kg of grass seed.\n\n"
        else:
            info = f"{nm} opens the {nb} boxes of grass seed.\n{pr(nm).capitalize()} finds that {nb - 1} of the boxes contain {dec(bx)} kg of grass seed.\nThe other box contains {dec(w)} kg of grass seed.\n\n"
        assert okn and ((ans == "No") == (have >= need))
        a_txt = f"No, {pr(nm)} still has enough: {dec(new)} kg ≥ {nd(need)} kg" if ans == "No" else f"Yes, {pr(nm)} now has enough: {dec(new)} kg ≥ {nd(need)} kg"
        out.append(sh("new contents (flipped: " + ("still enough" if ans == "No" else "now enough") + ")", s + info + f"(b) Does this affect whether {nm} has enough grass seed to make {'his' if nm == 'Leo' else 'her'} lawn?\nGive a reason for your answer.\n\n(1)", a_txt,
          ms(("C1", f"for reasoning supported with correct figures, eg compares {dec(new)} (kg) with {nd(need)} (kg)", "ft from (a)")),
          [f"New total = {nb-1} × {dec(bx)} + {dec(w)} = {dec(new)} kg", f"Compare with {nd(need)} kg needed"], ["Answering without figures", "Forgetting the boxes that are full"], cw="Does this affect"))
    return out
U["Q04_U01"] = dict(type="maths reasoning (proportion with area)", method="Scale the seed by the ratio of areas and compare with the seed available.", profile={"answer": "Yes/No with figures"}, gen=q04a, orig="Yes")
U["Q04_U02"] = dict(type="maths reasoning (proportion with area)", method="Recalculate the seed available and compare again.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q04b, orig="Yes, not enough")

# ---------------- Q05 spinners ----------------
Q05 = [(4, 4, 3), (5, 5, 1), (4, 5, 3)]
def q05_s(a, b, k): return f"Amanda has two fair spinners.\nSpinner A is a {a}-sided spinner numbered 1 to {a}.\nSpinner B is a {b}-sided spinner numbered 1 to {b}.\n\nAmanda spins each spinner once.\n\n"
def q05a():
    out = []
    for nm, (a, b, k) in zip(["Amanda"] * 3, Q05):
        pa, pb = F(1, a), F(1, b)
        out.append(sh("new spinners", q05_s(a, b, k) + f"(a) Complete the probability tree diagram.\n\n(2)", f"A: lands on {k} {fs(pa)}, not {fs(1-pa)}; B (both branches): lands on {k} {fs(pb)}, not {fs(1-pb)}",
          ms(("B2", "six fully correct probabilities", "Accept any equivalent fraction, decimal or percentage"), ("B1", "at least 2 correct probabilities")),
          [f"P(lands on {k}) = 1/{a} for A, 1/{b} for B", "Each pair of branches adds to 1"], ["Changing B's probabilities on the second set of branches", "Branches not adding to 1"],
          figures=[{"type": "tree_diagram", "levels": ["Spinner A", "Spinner B"], "branches": [f"lands on {k}", f"does not land on {k}"], "blanks": "all six"}], cw="Complete"))
    return out
def q05b():
    out = []
    for a, b, k in Q05:
        v = F(1, a) * (1 - F(1, b)); assert v != F(2, 9)
        out.append(sh("new spinners", q05_s(a, b, k) + f"(b) Work out the probability that Spinner A lands on {k} and Spinner B does not land on {k}\n\n(2)", fs(v),
          ms(("M1", f"for 1/{a} × {fs(1-F(1,b))} oe or ft probabilities from diagram"), ("A1", f"for {fs(v)} oe")),
          [f"P(A = {k}) = 1/{a}", f"P(B ≠ {k}) = {fs(1-F(1,b))}", f"Multiply: {fs(v)}"], ["Adding instead of multiplying", f"Using 1/{b} for B"], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="probability (tree diagrams)", method="Fill branches so each pair adds to 1.", profile={"answer": "fractions"}, gen=q05a, orig="1/3, 2/3 (x3)")
U["Q05_U02"] = dict(type="probability (independent events)", method="Multiply along the branches.", profile={"answer": "fraction"}, gen=q05b, orig="2/9")

# ---------------- Q06 graphs ----------------
def q06a():
    out = []
    for (a, b, c), m, (px, py) in [((4, 5, 18), -2, (-3, 6)), ((3, -7, -26), F(-1, 2), (-4, 2)), ((2, 5, 13), -3, (-1, 3))]:
        assert a * px + b * py == c and py == m * px
        e1 = f"{a}x {'+' if b > 0 else '−'} {abs(b)}y = {c if c >= 0 else '−' + str(-c)}"; e2 = f"y = {'−' if m < 0 else ''}{co(abs(m))}x"
        out.append(sh("new lines", f"The graphs of {e1} and {e2} are drawn on the grid.\n\n(a) Use these graphs to solve the simultaneous equations\n{e1}\n{e2}\n\nx = ____\ny = ____\n\n(1)", f"x = {px}, y = {py}",
          ms(("B1", "cao")), ["Find where the two lines cross", f"Read off ({px}, {py})"], ["Giving the coordinates the wrong way round", "Reading where a line crosses an axis"],
          figures=[{"type": "line_graph", "lines": [e1, e2], "x_axis": {"min": -10, "max": 5}, "y_axis": {"min": -3, "max": 9}}], cw="Use"))
    return out
def q06b():
    out = []
    for b, c in [(2, -4), (5, 3), (-3, 1)]:
        e = x**2 - b * x + c; r = sorted(float(v) for v in sp.solve(e, x)); rr = [round(v, 1) for v in r]
        es_ = es(e); out.append(sh("new quadratic", f"The graph of y = {es_} is drawn on the grid.\n\n(b) Use this graph to find estimates for the solutions of the quadratic equation {es_} = 0\n\n(2)",
          f"{rr[0]:.1f} and {rr[1]:.1f} (accept {rr[0]-0.05:.2f} to {rr[0]+0.05:.2f} and {rr[1]-0.05:.2f} to {rr[1]+0.05:.2f})",
          ms(("M1", "for correct method, eg marking intercepts with x-axis or one correct answer"), ("A1", f"for answers in the ranges {rr[0]-0.05:.2f} to {rr[0]+0.05:.2f} and {rr[1]-0.05:.2f} to {rr[1]+0.05:.2f}", "With no extras")),
          ["Solutions are where the curve crosses the x-axis (y = 0)", f"Read x ≈ {rr[0]:.1f} and x ≈ {rr[1]:.1f}"], ["Reading the y-intercept", "Giving only one solution"],
          figures=[{"type": "curve_graph", "equation": f"y = {es_}", "x_axis": {"min": -4, "max": 6}, "y_axis": {"min": -8, "max": 8}}], cw="Use"))
    return out
U["Q06_U01"] = dict(type="algebra (simultaneous equations graphically)", method="Read the intersection of the lines.", profile={"answer": "integer pair"}, gen=q06a, orig="x = −2, y = 4")
U["Q06_U02"] = dict(type="algebra (roots from a graph)", method="Read where the curve crosses the x-axis.", profile={"answer": "two 1 d.p. estimates"}, gen=q06b, orig="0.6 and 3.4")

# ---------------- Q07 combined mean ----------------
def q07():
    out = []
    for ctx, (n1, m1, g1), (n2, m2, g2), unit in [("ages of a swimming club", (12, "14.5", "boys"), (18, "15.0", "girls"), "years"), ("times, in seconds, of a running club", (24, "31.5", "juniors"), (16, "29.0", "seniors"), "seconds"), ("masses, in kg, of the parcels in a van", (15, "52.4", "large parcels"), (25, "48.8", "small parcels"), "kg")]:
        T = n1 * F(m1) + n2 * F(m2); v = T / (n1 + n2); assert terminates(v)
        out.append(sh("new groups and means", f"This question is about the {ctx}.\nThere is a total of {n1 + n2} {g1} and {g2}.\nThe mean of the {n1} {g1} is {m1} {unit}.\nThe mean of the {n2} {g2} is {m2} {unit}.\n\nCalculate the mean of all {n1 + n2} {g1} and {g2}.\n\n____ {unit}" + tot(7, 3), dec(v),
          ms(("M1", f"for method to find total of {g1}, eg {n1} × {m1} (= {dec(n1*F(m1))}) or total of {g2}, eg {n2} × {m2} (= {dec(n2*F(m2))})", f"({m1} + {m2}) ÷ 2 scores 0 marks"), ("M1", f"for complete method, eg (\"{dec(n1*F(m1))}\" + \"{dec(n2*F(m2))}\") ÷ {n1+n2}"), ("A1", "cao")),
          [f"{n1} × {m1} = {dec(n1*F(m1))}", f"{n2} × {m2} = {dec(n2*F(m2))}", f"Total {dec(T)} ÷ {n1+n2} = {dec(v)}"], ["Averaging the two means", "Dividing by 2 instead of the total number"], cw="Calculate"))
    return out
U["Q07_U01"] = dict(type="statistics (combined mean)", method="Find each total, add and divide by the total number.", profile={"answer": "decimal"}, gen=q07, orig="16.5")

# ---------------- Q08 probabilities ----------------
def q08():
    out = []
    for pb, pg, k, N in [("0.25", "0.15", 3, 400), ("0.18", "0.42", 4, 250), ("0.35", "0.29", 2, 450)]:
        rest = 1 - F(pb) - F(pg); py_ = rest / (k + 1); ny = py_ * N; assert ny.denominator == 1 and ny != 24
        kw = {2: "two", 3: "three", 4: "four"}[k]
        out.append(sh("new probabilities and multiple", f"There are some counters in a bag.\nThe counters are blue or green or red or yellow.\n\nThe table shows the probabilities that a counter taken at random from the bag will be blue or will be green.\n\n| Colour | blue | green | red | yellow |\n| Probability | {pb} | {pg} | | |\n\nThe probability that a counter taken at random from the bag will be red is {kw} times the probability that the counter will be yellow.\n\nThere are {N} counters in the bag.\n\nWork out the number of yellow counters in the bag." + tot(8, 3), str(ny),
          ms(("P1", f"for 1 − {pb} − {pg} (= {dec(rest)}) or assigning probabilities as {k}x and x or {pb} × {N} (= {dec(F(pb)*N)})"), ("P1", f"for {k}x + x = \"{dec(rest)}\" or \"{dec(rest)}\" ÷ {k+1} (= {dec(py_)}) or {N} × \"{dec(rest)}\""), ("A1", "cao")),
          [f"Red + yellow = 1 − {pb} − {pg} = {dec(rest)}", f"{k}x + x = {dec(rest)}, x = {dec(py_)}", f"{dec(py_)} × {N} = {ny}"], [f"Dividing by {k} instead of {k+1}", "Finding the number of red counters"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="probability (missing probabilities)", method="Probabilities add to 1; share the rest in the ratio; multiply by the total.", profile={"answer": "whole number"}, gen=q08, orig="24")

# ---------------- Q09 prism ----------------
def q09():
    out = []
    for w, h, a, L in [(8, 15, 35, 25), (12, 9, 50, 18), (14, 11, 30, 16)]:
        th = (w / 2) * math.tan(math.radians(a)); area = w * h + 0.5 * w * th; V = area * L; ans = str(int(sf(V, 3)))
        out.append(sh("new prism", f"The diagram shows a prism.\nThe cross section is a {w} cm by {h} cm rectangle with an isosceles triangle on top of the {w} cm side. The base angles of the triangle are {a}°.\nThe prism is {L} cm long.\n\nThe cross section of the prism has exactly one line of symmetry.\n\nWork out the volume of the prism.\nGive your answer correct to 3 significant figures.\n\n____ cm³" + tot(9, 5), ans,
          ms(("P1", f"for start to process to find height of triangle, eg tan({a}) = h/{w/2:g} oe"), ("P1", f"for complete process to find height of triangle, eg {w/2:g} tan {a} (= {th:.2f}...)"),
             ("P1", f"for start of process to find volume, eg {w} × {h} × {L} (= {w*h*L}) or 0.5 × {w} × \"{th:.2f}...\" (= {0.5*w*th:.2f}...)"), ("P1", f"for complete process, eg (0.5 × {w} × \"{th:.2f}...\" + {w} × {h}) × {L}"),
             ("A1", f"for an answer in the range {sf(V*0.998, 3):g} to {sf(V*1.002, 3):g}", "If an answer in the range is seen then rounded incorrectly, award full marks")),
          [f"Triangle height = {w/2:g} × tan {a}° = {th:.3f} cm", f"Cross section = {w} × {h} + ½ × {w} × {th:.3f} = {area:.2f} cm²", f"Volume = {area:.2f} × {L} = {V:.1f} = {ans} cm³"], [f"Using {w} instead of {w/2:g} in the tangent", "Using sin or cos instead of tan", "Forgetting the triangle"],
          figures=[{"type": "solid_diagram", "description": "prism; cross section is a rectangle with an isosceles triangle on top", "length_labels": {"rectangle width": f"{w} cm", "rectangle height": f"{h} cm", "length": f"{L} cm"}, "angle_labels": {"base angle of triangle": f"{a}°"}, "caption": "Diagram NOT accurately drawn"}], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="geometry (volume of a prism with trigonometry)", method="Use tan for the triangle height, add the rectangle, multiply by the length.", profile={"answer": "3 s.f."}, gen=q09, orig="2820")

# ---------------- Q10 standard form ----------------
def q10a():
    out = []
    for what, a_txt, a, Y, ylo, yhi in [("blinks", "1.5 × 10⁴", 15000, 75, 70, 80), ("breathes", "2 × 10⁴", 20000, 85, 80, 90), ("takes a step", "7 × 10³", 7000, 70, 70, 100)]:
        v = a * 365 * Y; lo, hi = a * 350 * ylo, a * 400 * yhi
        verb = {"blinks": "A person blinks", "breathes": "A person breathes", "takes a step": "A person takes a step"}[what]
        out.append(sh("new rate and lifetime", f"{verb} approximately {a_txt} times each day.\nA person lives for approximately {Y} years.\n\n(a) Work out an estimate for the number of times a person {what.replace('takes a step', 'takes a step')} in their lifetime.\nGive your answer in standard form correct to 2 significant figures.\n\n(2)", f"{stdf(v)} (accept {stdf(lo)} to {stdf(hi)})",
          ms(("P1", f"for correct process, eg {a_txt} × 365 × {Y}, or a correct answer not in standard form, eg {v}", f"Values may be rounded; allow 350 to 400 days and {ylo} to {yhi} years"), ("A1", f"for an answer in the range {stdf(lo)} to {stdf(hi)}")),
          [f"{a} × 365 = {a*365} per year", f"× {Y} = {v}", f"= {stdf(v)} to 2 s.f."], ["Forgetting to multiply by 365", "Not writing the answer in standard form"], cw="Work out"))
    return out
def q10b():
    out = []
    for N, Nt, M, thing, one in [(6e9, "6 × 10⁹", 15, "dust particles", "dust particle"), (4e11, "4 × 10¹¹", 2, "bacteria", "bacterium"), (8e14, "8 × 10¹⁴", 28, "grains of pollen", "grain of pollen")]:
        v = M / N; assert stdf(v) != "4.5 × 10⁻¹¹"
        out.append(sh("new numbers", f"{Nt} {thing} have a total mass of {M} grams.\n\n(b) Work out the average mass of 1 {one}.\nGive your answer in standard form.\n\n____ grams\n\n(2)", stdf(v),
          ms(("P1", f"for {M} ÷ ({Nt}) or a correct answer not in standard form"), ("A1", "cao")),
          [f"{M} ÷ ({Nt})", f"= {stdf(v)}"], ["Dividing the wrong way round", "Getting the power of 10 wrong when adjusting the number"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="maths calculation (standard form estimate)", method="Multiply per day by 365 and the years, then write in standard form.", profile={"answer": "standard form 2 s.f."}, gen=q10a, orig="3.0 × 10⁹")
U["Q10_U02"] = dict(type="maths calculation (standard form division)", method="Divide the mass by the number.", profile={"answer": "standard form"}, gen=q10b, orig="4.5 × 10⁻¹¹")

# ---------------- Q11 combined transformation ----------------
Q11 = [([(2, 1), (2, 4), (4, 4)], (-3, 4)), ([(1, 3), (3, 3), (3, 5)], (6, 2)), ([(-2, 1), (-2, 3), (-5, 1)], (-4, -5))]
def vec(a, b): return f"({a} over {b})".replace("-", "−")
def cxy(v): return dec(F(v, 2))
def q11_s(i):
    Pv, (a, b) = Q11[i]
    return f"The diagram shows triangle P on a grid. Its vertices are {', '.join(f'({u}, {w})'.replace('-', '−') for u, w in Pv)}.\n\nTriangle P is rotated 180° about (0, 0) to give triangle Q.\nTriangle Q is translated by the vector {vec(a, b)} to give triangle R.\n\n", Pv, a, b
def q11a():
    out = []
    for i in range(3):
        s, Pv, a, b = q11_s(i); Q = [(-u, -w) for u, w in Pv]; R = [(u + a, w + b) for u, w in Q]; c = f"({cxy(a)}, {cxy(b)})".replace("-", "−")
        out.append(sh("new triangle and vector", s + "(a) Describe fully the single transformation that maps triangle P onto triangle R.\n\n(3)", f"Rotation of 180° about {c}",
          ms(("M1", f"for Q drawn at {', '.join(str(t) for t in Q)} or R drawn at {', '.join(str(t) for t in R)}", "Awarded if at least 2 of the 3 aspects are correct in the description"), ("A2", f"for rotation of 180° about {c} or enlargement scale factor −1 centre {c}", "Cannot award A marks for a combination of transformations"), ("A1", "for any 2 of the 3 aspects")),
          [f"Q: {', '.join(str(t) for t in Q)}", f"R: {', '.join(str(t) for t in R)}", f"R is P turned through 180°; the centre is the midpoint of each P vertex and its image: {c}"], ["Giving two transformations", "Missing the centre", "Using the translation vector as the centre"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -7, "max": 7}, "y_axis": {"min": -7, "max": 7}, "shapes": [{"label": "P", "vertices": Pv}]}], cw="Describe fully"))
    return out
def q11b():
    out = []
    for i in range(3):
        s, Pv, a, b = q11_s(i); c = f"({cxy(a)}, {cxy(b)})".replace("-", "−")
        out.append(sh("new triangle and vector", s + "Under the transformation that maps triangle P onto triangle R, the point A is invariant.\n\n(b) Write down the coordinates of point A.\n\n(1)", c,
          ms(("B1", f"for {c}", "ft from rotation or enlargement in (a)")), ["The only point that does not move in a rotation is its centre", f"A = {c}"], ["Giving (0, 0)", "Giving a vertex of the triangle"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -7, "max": 7}, "y_axis": {"min": -7, "max": 7}, "shapes": [{"label": "P", "vertices": Pv}]}], cw="Write down"))
    return out
U["Q11_U01"] = dict(type="geometry (combined transformations)", method="Draw Q and R, then describe one rotation with angle and centre.", profile={"answer": "rotation with centre"}, gen=q11a, orig="Rotation 180° about (2.5, −1)")
U["Q11_U02"] = dict(type="geometry (invariant points)", method="The invariant point is the centre of rotation.", profile={"answer": "coordinates"}, gen=q11b, orig="(2.5, −1)")

# ---------------- Q12 algebra ----------------
def q12a():
    out = []
    for a, p, b, q in [(3, 6, 1, 2), (1, 3, 2, 6), (4, 4, 1, 1)]:
        e = a * x / (x - p) + b * x / (x + q); num = sp.factor(sp.expand(a * x * (x + q) + b * x * (x - p)))
        assert sp.simplify(e - num / ((x - p) * (x + q))) == 0
        t1 = f"{co(a)}x/(x − {p})"; t2 = f"{co(b)}x/(x + {q})"
        out.append(sh("new fractions", f"(a) Express {t1} + {t2} as a single fraction in its simplest form.\n\n(3)", f"{es(num)}/((x − {p})(x + {q}))",
          ms(("M1", f"for method to identify a common denominator, eg (x − {p})(x + {q})"), ("M1", f"for method to combine the fractions, eg ({co(a)}x(x + {q}) + {co(b)}x(x − {p}))/((x − {p})(x + {q}))"), ("A1", f"for {es(num)}/((x − {p})(x + {q})) or {es(num)}/({es((x-p)*(x+q))})")),
          [f"Common denominator (x − {p})(x + {q})", f"Numerator {co(a)}x(x + {q}) + {co(b)}x(x − {p})", f"= {es(num)}"], ["Adding numerators and denominators", "Sign error expanding −x × −" + str(p)], cw="Express"))
    return out
def q12b():
    out = []
    for f1, f2, f3 in [((1, 4), (3, -2), (2, -1)), ((1, -5), (2, 1), (3, 4)), ((2, -3), (1, 2), (4, -1))]:
        e = sp.Mul(*[a * x + b for a, b in (f1, f2, f3)], evaluate=False); ex = sp.expand(e)
        br = "".join(f"({co(a)}x {'+' if b > 0 else '−'} {abs(b)})" for a, b in (f1, f2, f3))
        two = sp.expand((f1[0] * x + f1[1]) * (f2[0] * x + f2[1]))
        out.append(sh("new brackets", f"(b) Expand and simplify {br}\n\n(3)", es(ex),
          ms(("M1", "for method to find the product of two linear expressions, eg 3 correct terms out of 4"), ("M1", f"for a complete method to obtain all terms, half of which are correct (ft their first product), eg ({es(two)}){br[br.rfind('('):]}"), ("A1", "cao")),
          [f"First two brackets: {es(two)}", f"Multiply by the third bracket", f"Collect: {es(ex)}"], ["Sign errors with negative terms", "Missing terms when multiplying out"], cw="Expand and simplify"))
    return out
U["Q12_U01"] = dict(type="algebra (algebraic fractions)", method="Common denominator then combine numerators.", profile={"answer": "single fraction"}, gen=q12a, orig="3x²/((x − 4)(x + 2))")
U["Q12_U02"] = dict(type="algebra (expanding three brackets)", method="Expand two brackets then multiply by the third.", profile={"answer": "cubic"}, gen=q12b, orig="8x³ − 2x² − 51x − 45")

# ---------------- Q13 inequalities ----------------
Q13 = [("x ≥ 1", "x ≤ 4", "y ≤ x + 2", "x + 2y ≥ 6", [(1, F(5, 2)), (1, 3), (4, 6), (4, 1)]),
       ("x ≥ 0", "x ≤ 3", "y ≤ 2x + 2", "3x + 2y ≥ 6", [(F(2, 7), F(18, 7)), (3, 8), (3, F(-3, 2))]),
       ("x ≥ −1", "x ≤ 3", "y ≤ x + 4", "x + y ≥ 2", [(-1, 3), (3, 7), (3, -1)])]
def pt(p): return f"({fs(p[0])}, {fs(p[1])})".replace("-", "−")
def q13a():
    out = []
    for i1, i2, i3, i4, vs in Q13:
        lines = [i.replace("≥", "=").replace("≤", "=") for i in (i1, i2, i3, i4)]
        out.append(sh("new inequalities", f"(a) On the grid show, by shading, the region that satisfies all these inequalities.\n\n{i1}    {i2}    {i3}    {i4}\n\nLabel the region R.\n\n(4)", f"Region R: the {'triangle' if len(vs) == 3 else 'quadrilateral'} with vertices {', '.join(pt(v) for v in vs)}",
          ms(("M1", f"for 2 of the lines {', '.join(l for l in lines if 'y' in l or l != lines[0])} correctly drawn"), ("M1", "for all the lines correctly drawn"), ("M1", "for a region which satisfies at least 2 of the inequalities"), ("A1", "for correct region identified", "Accept full or broken lines; shading not needed if intention is clear")),
          [f"Draw {', '.join(lines)}", "Test a point such as (2, 3) or (0, 0) to choose the side of each line", f"R has corners {', '.join(pt(v) for v in vs)}"], ["Shading the wrong side of a line", "Drawing a line with the wrong gradient or intercept"],
          figures=[{"type": "blank_grid", "x_axis": {"min": -3, "max": 8}, "y_axis": {"min": -3, "max": 8}}], cw="Show"))
    return out
def q13b():
    out = []
    for (m1, m2, s), (px, py), on in [((3, F(1, 3), 8), (5, 3), "x + y = 8"), ((2, F(1, 2), 9), (2, 4), "y = 2x"), ((5, F(1, 4), 10), (4, 1), "y = (1/4)x")]:
        assert py <= m1 * px and py >= m2 * px and px + py <= s
        ineq = f"y ≤ {m1}x    y ≥ {co(m2)}x    x + y ≤ {s}"
        out.append(sh("new region and boundary point (flipped: this time the claim is correct)", f"(b) The diagram shows the region S that satisfies the inequalities\n\n{ineq}\n\nGeoffrey says that the point with coordinates ({px}, {py}) satisfies all the inequalities because it lies on the edge of the region.\n\nIs Geoffrey correct?\nYou must give a reason for your answer.\n\n(1)",
          f"Yes: ({px}, {py}) lies on {on} and the inequalities include equals (≤ and ≥), so it satisfies all three",
          ms(("B1", f"for yes and reason, eg ({px}, {py}) satisfies all three: {py} ≤ {m1*px}, {py} ≥ {fs(m2*px)}, {px + py} ≤ {s}, or the point lies on the boundary {on} which is included")),
          [f"Substitute ({px}, {py}) into each inequality", f"{py} ≤ {m1*px} ✓, {py} ≥ {fs(m2*px)} ✓, {px+py} ≤ {s} ✓", "Points on a ≤ or ≥ boundary are included"], ["Thinking boundary points are never in the region", "Testing only one inequality"],
          figures=[{"type": "coordinate_diagram", "description": f"shaded triangle S bounded by y = {m1}x, y = {co(m2)}x and x + y = {s}", "x_axis": {"min": 0, "max": 10}, "y_axis": {"min": 0, "max": 10}}], cw="Is ... correct"))
    return out
U["Q13_U01"] = dict(type="algebra (graphical inequalities)", method="Draw each boundary line and shade the side that satisfies all.", profile={"answer": "region"}, gen=q13a, orig="region identified")
U["Q13_U02"] = dict(type="algebra (graphical inequalities)", method="Test the point in each inequality; boundaries are included for ≤ and ≥.", profile={"answer": "Yes/No with reason (flipped)"}, gen=q13b, orig="No")

# ---------------- Q14 circle theorems ----------------
def q14():
    out = []
    for E, D in [(110, 35), (95, 50), (115, 38)]:
        dbf = 180 - E; bfd = 180 - dbf - D; assert bfd != 60
        out.append(sh("new angles", f"Points B, D, E and F lie on a circle.\nABC is the tangent to the circle at B.\nAngle DEF = {E}° and angle BDF = {D}°.\n\nFind the size of angle ABD.\nYou must give a reason for each stage of your working." + tot(14, 4), f"{bfd}°",
          ms(("M1", f"for angle DBF = 180 − {E} (= {dbf})"), ("M1", f"for angle BFD = 180 − \"{dbf}\" − {D} (= {bfd})"), ("A1", f"for angle ABD = {bfd}"),
             ("C1", "(dep M2) for at least 2 reasons: opposite angles of a cyclic quadrilateral add up to 180°; angles in a triangle add up to 180°; alternate segment theorem")),
          [f"DBF = 180 − {E} = {dbf}° (opposite angles of a cyclic quadrilateral add up to 180°)", f"BFD = 180 − {dbf} − {D} = {bfd}° (angles in a triangle add up to 180°)", f"ABD = BFD = {bfd}° (alternate segment theorem)"], ["Giving reasons without the key words", "Using the angle in the wrong segment"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "circle through B, D, E, F; line ABC is the tangent at B; chords BD, BF, DF, DE, EF", "angle_labels": {"BDF": f"{D}°", "DEF": f"{E}°"}}], cw="Find"))
    return out
U["Q14_U01"] = dict(type="geometry (circle theorems with reasons)", method="Cyclic quadrilateral, triangle sum, then alternate segment theorem.", profile={"answer": "angle"}, gen=q14, orig="60°")

# ---------------- Q15 recurring decimal ----------------
def q15():
    out = []
    for a, b in [(4, 6), (5, 8), (8, 3)]:
        v = F(a, 10) + F(b, 90); assert v != F(11, 15)
        d = f"0.{a}{b}̇"
        out.append(sh("new recurring decimal", f"Prove algebraically that {d} can be written as {fs(v)}" + tot(15, 2), f"x = 0.{a}{b}{b}{b}..., 100x − 10x = {a}{b}.{b}{b}... − {a}.{b}{b}... = {a*10+b-a}, 90x = {a*10+b-a}, x = {a*10+b-a}/90" + ("" if v.denominator == 90 else f" = {fs(v)}"),
          ms(("M1", f"for 10x = {a}.{b}{b}{b}... and 100x = {a}{b}.{b}{b}{b}... and finding the difference that gives a terminating decimal", "1000x etc could also be used"), ("A1", f"for completing algebra to reach {a*10+b-a}/90 = {fs(v)}")),
          [f"Let x = 0.{a}{b}{b}{b}...", f"10x = {a}.{b}{b}{b}..., 100x = {a}{b}.{b}{b}{b}...", f"Subtract: 90x = {a*10+b-a}", f"x = {a*10+b-a}/90" + ("" if v.denominator == 90 else f" = {fs(v)}")], ["Subtracting x from 10x (still recurring)", "Not simplifying the fraction"], cw="Prove"))
    return out
U["Q15_U01"] = dict(type="maths proof (recurring decimal to fraction)", method="Multiply by powers of 10 so the recurring parts cancel, subtract and simplify.", profile={"answer": "proof"}, gen=q15, orig="11/15")

# ---------------- Q16 speed-time area (flipped: overestimate) ----------------
Q16 = [(16, 120, 40), (12, 100, 30), (20, 160, 60)]
def q16_d(i):
    V, D, T = Q16[i]
    v = lambda t: V * (1 - math.cos(math.pi * min(t, D) / D)) / 2
    true = V / 2 * (T - D / math.pi * math.sin(math.pi * T / D)); est = 0.5 * T * v(T)
    pts = [[t, round(v(t), 2)] for t in range(0, D + 41, 5)]
    fig = [{"type": "curve_graph", "x_label": "Time (s)", "y_label": "Speed (m/s)", "x_axis": {"min": 0, "max": D + 40, "minor_step": 5}, "y_axis": {"min": 0, "max": V + 4, "minor_step": 1}, "points": pts, "smooth": True}]
    s = f"Here is a speed-time graph for a car.\nThe car starts from rest, speeds up to {V} m/s after {D} seconds, then travels at a constant speed.\n\n"
    return V, D, T, v, true, est, fig, s
def q16a():
    out = []
    for i in range(3):
        V, D, T, v, true, est, fig, s = q16_d(i); lo, hi = math.floor(true), math.ceil(est * 1.05)
        out.append(sh("new graph and time (curve now bends upwards)", s + f"(a) Work out an estimate for the distance the car travelled in the first {T} seconds.\n\n____ m\n\n(2)", f"{est:.0f} (accept {lo} to {hi})",
          ms(("M1", f"for a method to find an estimate for the area under the curve, eg 0.5 × {T} × {v(T):.1f}", f"Do not accept {T} × {v(T):.1f}"), ("A1", f"for a value in the range {lo} to {hi}", "Award full marks for any correct method leading to a better estimate")),
          [f"Speed at {T} s ≈ {v(T):.1f} m/s", f"Area of triangle = 0.5 × {T} × {v(T):.1f} = {est:.0f} m"], ["Using speed × time (a rectangle)", "Reading the speed at the wrong time"], figures=fig, cw="Work out"))
    return out
def q16b():
    out = []
    for i in range(3):
        V, D, T, v, true, est, fig, s = q16_d(i); assert est > true
        out.append(sh("new graph (flipped: overestimate)", s + f"(a) Work out an estimate for the distance the car travelled in the first {T} seconds.\n\n(b) Is your answer to part (a) an underestimate or an overestimate of the actual distance the car travelled in the first {T} seconds?\nGive a reason for your answer.\n\n(1)",
          f"Overestimate: from 0 to {T} s the curve lies below the straight line from (0, 0) to ({T}, {v(T):.1f}), so the triangle includes area that is not under the curve",
          ms(("C1", "(dep M1) for \"overestimate\" and appropriate reason linked to their method, eg the straight line is above the curve so extra area is included")),
          ["Compare the straight edge of your shape with the curve", "The curve is below the line, so the shape's area is too big"], ["Saying underestimate because it is a curve", "No reason given"], figures=fig, cw="Is ... an underestimate or an overestimate"))
    return out
U["Q16_U01"] = dict(type="algebra (area under a speed-time graph)", method="Approximate the area with a triangle or trapezia.", profile={"answer": "range"}, gen=q16a, orig="129 to 160")
U["Q16_U02"] = dict(type="algebra (area under a speed-time graph)", method="Compare the shape's edge with the curve.", profile={"answer": "under/over with reason (flipped)"}, gen=q16b, orig="underestimate")

# ---------------- Q17 histogram mean ----------------
Q17 = [("times, in seconds, that 60 runners took to finish a sprint", "Time (s)", [(10, 14, 12), (14, 16, 18), (16, 17, 15), (17, 20, 15)]),
       ("heights, in cm, of 80 plants", "Height (cm)", [(150, 160, 12), (160, 165, 24), (165, 170, 28), (170, 180, 16)]),
       ("masses, in grams, of 50 apples", "Mass (g)", [(80, 100, 10), (100, 110, 15), (110, 115, 15), (115, 125, 10)])]
def q17():
    out = []
    for ctx, xl, cl in Q17:
        N = sum(f for _, _, f in cl); tot_ = sum(F(a + b, 2) * f for a, b, f in cl); m = tot_ / N; assert terminates(m)
        bars = [{"from": a, "to": b, "frequency_density": float(F(f, b - a))} for a, b, f in cl]
        out.append(sh("new histogram", f"The histogram gives information about the {ctx}.\n\nCalculate an estimate for the mean." + tot(17, 4), dec(m),
          ms(("P1", f"for process to use area to find at least one frequency, eg ({cl[0][1]} − {cl[0][0]}) × {dec(F(cl[0][2], cl[0][1]-cl[0][0]))} (= {cl[0][2]})"), ("P1", f"for process to find all frequencies, eg {', '.join(str(f) for *_, f in cl)}"),
             ("P1", "(dep P2) for process to estimate mean, eg (" + " + ".join(f"{dec(F(a+b,2))} × {f}" for a, b, f in cl) + f") ÷ {N}"), ("A1", f"for {dec(m)}", "Award full marks if a correct answer is seen in working then incorrectly rounded")),
          ["Frequency = frequency density × class width: " + ", ".join(str(f) for *_, f in cl), "Midpoints: " + ", ".join(dec(F(a + b, 2)) for a, b, _ in cl), f"Σfx = {dec(tot_)}, mean = {dec(tot_)} ÷ {N} = {dec(m)}"], ["Using frequency density as frequency", "Dividing by the number of classes"],
          figures=[{"type": "histogram", "x_label": xl, "y_label": "Frequency density", "bars": bars}], cw="Calculate"))
    return out
U["Q17_U01"] = dict(type="statistics (histogram mean)", method="Frequencies from areas, then midpoints × frequency ÷ total.", profile={"answer": "decimal"}, gen=q17, orig="7.645")

# ---------------- Q18 bounds with a cube ----------------
def q18():
    out = []
    for d, lbl in [("9.7", "PQ"), ("14.2", "AG"), ("8.9", "BH")]:
        lb = (float(d) - 0.05) / math.sqrt(3); ub = float(d) + 0.05
        out.append(sh("new diagonal", f"The diagram shows a cube.\n{lbl} is a diagonal of the cube, joining opposite corners.\n{lbl} = {d} cm correct to the nearest mm.\n\nCalculate the lower bound for the length of an edge of the cube.\nYou must show all your working." + tot(18, 4), f"{lb:.4f}... (accept {math.floor(lb*100)/100:.2f} to {math.ceil(lb*100)/100:.2f})",
          ms(("B1", f"for {float(d)-0.05:.2f} or {ub:.2f}"), ("M1", "for a² + a² + a² oe for the square of the length of a diagonal"), ("M1", f"for writing an equation to find the length of a side, eg a² + a² + a² = {float(d)-0.05:.2f}²"), ("A1", f"for an answer in the range {math.floor(lb*100)/100:.2f} to {math.ceil(lb*100)/100:.2f}", "Without supportive evidence award 0 marks")),
          [f"Lower bound of {lbl} = {float(d)-0.05:.2f} cm", f"3a² = {float(d)-0.05:.2f}²", f"a = {float(d)-0.05:.2f} ÷ √3 = {lb:.4f} cm"], [f"Using {d} itself", f"Using the upper bound {ub:.2f}", "Using a² + a² (face diagonal only)"],
          figures=[{"type": "solid_diagram", "description": f"cube with diagonal {lbl} joining opposite corners", "caption": "Diagram NOT accurately drawn"}], cw="Calculate"))
    return out
U["Q18_U01"] = dict(type="maths calculation (bounds with 3D Pythagoras)", method="Use the lower bound of the diagonal in 3a² = d².", profile={"answer": "decimal"}, gen=q18, orig="6.495...")

# ---------------- Q19 show that: shaded area of enlarged shape ----------------
def q19():
    out = []
    specs = [("ABC is an equilateral triangle with sides of length x.\nThis triangle is enlarged, centre A, by scale factor p to give triangle ADE.\nThe shaded region is the part of triangle ADE outside triangle ABC.", "√3/4", "(√3/4)(p² − 1)x²", "½ × x × x × sin 60 (= (√3/4)x²)", "½ × px × px × sin 60 (= (√3/4)p²x²)", "equilateral triangle ABC inside triangle ADE, enlarged from vertex A"),
             ("ABCD is a rhombus with sides of length x and angle DAB = 60°.\nThis rhombus is enlarged, centre A, by scale factor p to give rhombus AEFG.\nThe shaded region is the part of rhombus AEFG outside rhombus ABCD.", "√3/2", "(√3/2)(p² − 1)x²", "x × x × sin 60 (= (√3/2)x²)", "px × px × sin 60 (= (√3/2)p²x²)", "rhombus ABCD inside rhombus AEFG, enlarged from vertex A"),
             ("ABCDEF is a regular hexagon with sides of length 2x.\nThis hexagon is enlarged, centre F, by scale factor p to give hexagon FGHIJK.\nThe shaded region is the part of hexagon FGHIJK outside hexagon ABCDEF.", "6√3", "6√3(p² − 1)x²", "6 × ½ × 2x × 2x × sin 60 (= 6√3x²)", "6 × ½ × 2px × 2px × sin 60 (= 6√3p²x²)", "regular hexagon ABCDEF inside hexagon FGHIJK, enlarged from vertex F")]
    for txt, k, res, small, big, desc in specs:
        out.append(sh("new shape", f"{txt}\n\nShow that the area of the shaded region in the diagram is given by {res}" + tot(19, 4), res,
          ms(("P1", f"for start to process to find the area of the smaller shape, eg {small.split(' (=')[0]}, or of the larger shape"), ("P1", f"for complete process to find the area of the smaller shape, eg {small}, or of the larger shape, eg {big}"),
             ("P1", "for process to find both areas, the larger being p² times the smaller"), ("C1", f"for correct algebra leading to {res}", "Allow sin 60 left in for the first 3 marks")),
          [f"Smaller area = {small}", f"Larger lengths are p times bigger, so area = {big}", f"Shaded = larger − smaller = {res}"], ["Multiplying the area by p instead of p²", "Using sin 60 = 1/2"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": desc + "; region between them shaded"}], cw="Show that"))
    return out
U["Q19_U01"] = dict(type="maths proof (area and enlargement)", method="Area of the shape with ½ab sin C, scale the area by p², subtract.", profile={"answer": "show that"}, gen=q19, orig="(3√3/2)(p² − 1)x²")

# ---------------- Q21 ratio from equations ----------------
def q21a():
    out = []
    for a, b, e, f in [(7, 2, 3, 7), (8, 3, 2, 7), (11, 2, 5, 9)]:
        r = F(f - b, a - e); assert r != F(3, 4)
        out.append(sh("new equation", f"{a}c + {b}d = {e}c + {f}d\n\n(a) Find the ratio c : d\n\n(2)", f"{r.numerator} : {r.denominator}",
          ms(("P1", f"for start of process, eg {a-e}c = {f-b}d or divide all terms by d"), ("A1", f"for {r.numerator} : {r.denominator}", f"Accept any equivalent ratio or c = {r.numerator}, d = {r.denominator}")),
          [f"Collect terms: {a-e}c = {f-b}d", f"c/d = {f-b}/{a-e} = {fs(r)}", f"c : d = {r.numerator} : {r.denominator}"], ["Writing the ratio the wrong way round", "Not simplifying"], cw="Find"))
    return out
def q21b():
    out = []
    for (p, q), (r_, s_) in [((3, -4), (2, 1)), ((5, -3), (2, 1)), ((3, -7), (1, 2))]:
        e = sp.expand((p * x + q * y) * (r_ * x + s_ * y)); A = e.coeff(x, 2); B = -e.coeff(x, 1).coeff(y, 1); C = -e.coeff(y, 2)
        assert A > 0 and C > 0 and B != 0
        rr = F(-q, p)  # x/y
        Bt = f"{co(B)}xy" if B > 0 else None
        rhs = (f"{co(B)}xy + " if B > 0 else "") + f"{C}y²" + (f" − {co(-B)}xy" if B < 0 else "")
        out.append(sh("new quadratic relation", f"{A}x² = {rhs} where x > 0 and y > 0\n\n(b) Find the ratio x : y\n\n(3)", f"{rr.numerator} : {rr.denominator}",
          ms(("P1", f"for start of process, eg {es(e)} (= 0) or divide all terms by y²"), ("P1", f"for second step, eg ({es(p*x+q*y)})({es(r_*x+s_*y)}) (= 0) or {A}k² {'−' if B > 0 else '+'} {abs(B)}k − {C} (= 0) where k = x/y"), ("A1", f"{rr.numerator} : {rr.denominator}", "Accept equivalent ratios")),
          [f"Rearrange: {es(e)} = 0", f"Factorise: ({es(p*x+q*y)})({es(r_*x+s_*y)}) = 0", f"x, y > 0 so {es(p*x+q*y)} = 0, x/y = {fs(rr)}", f"x : y = {rr.numerator} : {rr.denominator}"], ["Using the negative root", "Writing y : x"], cw="Find"))
    return out
U["Q21_U01"] = dict(type="algebra (ratio from a linear equation)", method="Collect terms in c and d, then write as a ratio.", profile={"answer": "ratio"}, gen=q21a, orig="3 : 4")
U["Q21_U02"] = dict(type="algebra (ratio from a quadratic)", method="Rearrange to zero, factorise, use the positive solution.", profile={"answer": "ratio"}, gen=q21b, orig="5 : 2")

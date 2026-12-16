"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2021 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2021_NOVEMBER_2H"
U = {}
x, y = sp.symbols('x y')
SKIP = {"Q08_U01": "1-mark explanation: the cumulative frequency classes must all start at 0; the answer is the same fact whatever the numbers."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def es(e):
    s = str(sp.expand(e)).replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def g3(v): return f"{v:#.3g}".rstrip('.') if v < 1000 else str(int(float(f"{v:.3g}")))
def money(v):
    v = F(v); t = f"{float(v):,.2f}" if v.denominator > 1 else f"{int(v):,}"
    return t.replace(',', ' ')
def neg(v): return str(v).replace('-', '−')

# ---------------- Q01 number lines ----------------
def q01a():
    out = []
    for v, closed, right in [(3, False, False), (-2, True, True), (1, True, False)]:
        sym = (">" if not closed else "≥") if right else ("<" if not closed else "≤")
        out.append(sh("new number line", f"(a) Write down the inequality shown on this number line.\n\nThe number line shows {'a closed (filled)' if closed else 'an open'} circle at {neg(v)} with an arrow going to the {'right' if right else 'left'}.\n\n(1)", f"x {sym} {neg(v)}",
          ms(("B1", "cao")), [f"{'Closed circle: the value is included' if closed else 'Open circle: the value is not included'}", f"Arrow to the {'right: bigger values' if right else 'left: smaller values'}"], ["Mixing up open and closed circles", "Reversing the inequality sign"],
          figures=[{"type": "number_line", "min": -5, "max": 5, "circle": {"at": v, "closed": closed}, "arrow": "right" if right else "left"}], cw="Write down"))
    return out
def q01b():
    out = []
    for a, ca, b, cb in [(-2, False, 3, True), (-4, True, 1, False), (-1, False, 5, True)]:
        txt = f"{neg(a)} {'≤' if ca else '<'} y {'≤' if cb else '<'} {b}"
        out.append(sh("new inequality", f"(b) On the number line, show the inequality {txt}\n\n(2)", f"Line from {neg(a)} to {b}, {'closed' if ca else 'open'} circle at {neg(a)}, {'closed' if cb else 'open'} circle at {b}",
          ms(("C2", "for a fully correct diagram"), ("C1", f"for a line from {neg(a)} to {b}, or (indep) {'a closed' if ca else 'an open'} circle at {neg(a)}, or (indep) {'a closed' if cb else 'an open'} circle at {b}")),
          ["≤ means a filled circle, < means an open circle", f"Join the circles at {neg(a)} and {b}"], ["Using the wrong type of circle", "Arrows instead of a joined line"], figures=[{"type": "number_line", "min": -5, "max": 5}], cw="Show"))
    return out
U["Q01_U01"] = dict(type="algebra (inequalities on a number line)", method="Read the circle type and direction.", profile={"answer": "inequality"}, gen=q01a, orig="x > −1")
U["Q01_U02"] = dict(type="algebra (inequalities on a number line)", method="Circles at each end, filled for ≤, joined by a line.", profile={"answer": "diagram"}, gen=q01b, orig="line −3 to 4")

# ---------------- Q02 HCF / LCM ----------------
def pf(N): return " × ".join(str(p) for p in sp.factorint(N) for _ in range(sp.factorint(N)[p]))
def q02a():
    out = []
    for a, b in [(72, 90), (84, 126), (48, 80)]:
        h = math.gcd(a, b); assert h != 12
        out.append(sh("new numbers", f"(a) Find the Highest Common Factor (HCF) of {a} and {b}\n\n(2)", str(h),
          ms(("M1", f"for a correct factor tree for {a} or {b}, or listing factors, or prime factors {pf(a)} or {pf(b)}"), ("A1", f"for {h} or {pf(h)}")),
          [f"{a} = {pf(a)}", f"{b} = {pf(b)}", f"Common primes: {pf(h)} = {h}"], ["Giving the LCM", "Giving a common factor that is not the highest"], cw="Find"))
    return out
def q02b():
    out = []
    for a, b in [(18, 30), (28, 42), (36, 60)]:
        l = math.lcm(a, b); assert l != 120
        out.append(sh("new numbers", f"(b) Find the Lowest Common Multiple (LCM) of {a} and {b}\n\n(2)", str(l),
          ms(("M1", f"for a correct factor tree, or at least 3 multiples of both {a} and {b}, or prime factors {pf(a)} or {pf(b)}"), ("A1", f"for {l} or {pf(l)}")),
          [f"{a} = {pf(a)}, {b} = {pf(b)}", "Highest power of each prime", f"LCM = {pf(l)} = {l}"], [f"Multiplying {a} × {b}", "Giving the HCF"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="maths calculation (HCF)", method="Prime factors, common primes.", profile={"answer": "integer"}, gen=q02a, orig="12")
U["Q02_U02"] = dict(type="maths calculation (LCM)", method="Prime factors, highest powers.", profile={"answer": "integer"}, gen=q02b, orig="120")

# ---------------- Q03 travel graph ----------------
Q03 = [("Mia", 12, 10, 15, 25, 66), ("Josh", 15, 20, 5, 30, 50), ("Ana", 25, 15, 20, 15, 84)]
def q03_s(i):
    nm, d, t, stop, t2, s2 = Q03[i]; pr = "he" if nm == "Josh" else "she"
    return nm, d, t, stop, t2, s2, pr, f"{nm} drives a car on a journey.\nThe travel graph shows the first {t} minutes of the journey: a straight line from (10 00, 0 km) to (10 {t:02d}, {d} km).\n\n"
def q03a():
    out = []
    for i in range(3):
        nm, d, t, stop, t2, s2, pr, s = q03_s(i); v = F(d * 60, t); assert v != 80
        out.append(sh("new journey", s + f"(a) Work out {nm}’s speed, in km/h, for the first {t} minutes of the journey.\n\n____ km/h\n\n(2)", dec(v),
          ms(("M1", f"for a complete method, eg {d}/{t} × 60 or {d} × {fs(F(60, t))}"), ("A1", "cao")), [f"{d} km in {t} minutes", f"{t} minutes = {fs(F(t, 60))} hour", f"Speed = {d} ÷ {fs(F(t,60))} = {dec(v)} km/h"], [f"Dividing {d} by {t} only", "Using minutes as hours"], cw="Work out"))
    return out
def q03b():
    out = []
    for i in range(3):
        nm, d, t, stop, t2, s2, pr, s = q03_s(i); dd = F(s2 * t2, 60); a = t + stop; b = a + t2
        tt = lambda m: f"{10 + m // 60} {m % 60:02d}"
        out.append(sh("new stop and speed", s + f"At 10 {t:02d} {nm} stops for {stop} minutes and then drives for {t2} minutes at a speed of {s2} km/h.\n\n(b) On the grid, complete the travel graph for {nm}’s journey.\n\n(3)", f"Horizontal line from ({tt(t)}, {d}) to ({tt(a)}, {d}), then a straight line to ({tt(b)}, {dec(d + dd)})",
          ms(("M1", f"for method to find distance in the last {t2} minutes, eg {s2} × {fs(F(t2, 60))} (= {dec(dd)})"), ("C2", "for a fully correct travel graph"), ("C1", f"for a horizontal line from ({tt(t)}, {d}) to ({tt(a)}, {d}) or a line of correct length and gradient for {s2} km/h")),
          [f"Stop: flat line for {stop} minutes", f"Distance = {s2} × {t2}/60 = {dec(dd)} km", f"Line from ({tt(a)}, {d}) to ({tt(b)}, {dec(d + dd)})"], ["Drawing the stop as a sloping line", f"Using {t2} as hours"], cw="Complete"))
    return out
U["Q03_U01"] = dict(type="algebra (real-life graphs: speed)", method="Distance ÷ time in hours.", profile={"answer": "whole number km/h"}, gen=q03a, orig="80")
U["Q03_U02"] = dict(type="algebra (real-life graphs: travel graph)", method="Flat line for the stop, then distance = speed × time.", profile={"answer": "graph"}, gen=q03b, orig="graph to (10 45, 45)")

# ---------------- Q04 quadratic graph ----------------
Q04 = [((1, -4, 1), range(-1, 6), 3), ((1, 2, -3), range(-4, 3), 1), ((1, -3, 1), range(-1, 5), 2)]
def q04_d(i):
    (a, b, c), xs, k = Q04[i]; e = a * x**2 + b * x + c; ys = [int(e.subs(x, v)) for v in xs]
    return e, list(xs), ys, k
def q04a():
    out = []
    for i in range(3):
        e, xs, ys, k = q04_d(i); show = {0, len(xs) // 2, len(xs) - 1}; tb = [str(ys[j]) if j in show else "" for j in range(len(xs))]
        miss = [ys[j] for j in range(len(xs)) if j not in show]
        out.append(sh("new quadratic", f"(a) Complete the table of values for y = {es(e)}\n\n| x | " + " | ".join(neg(v) for v in xs) + " |\n| y | " + " | ".join(neg(t) for t in tb) + " |\n\n(2)", ", ".join(neg(v) for v in miss),
          ms(("B2", "for all 4 values correct"), ("B1", "for 2 or 3 correct values")), ["Substitute each x value", "Square negative x values carefully"], ["(−2)² = −4", "Sign errors with the x term"], cw="Complete"))
    return out
def q04b():
    out = []
    for i in range(3):
        e, xs, ys, k = q04_d(i)
        out.append(sh("new quadratic", f"(b) On the grid, draw the graph of y = {es(e)} for values of x from {neg(xs[0])} to {xs[-1]}\n\n(2)", "Smooth U-shaped curve through " + ", ".join(f"({neg(a)}, {neg(b)})" for a, b in zip(xs, ys)),
          ms(("M1", "ft for plotting at least 5 of their points correctly"), ("A1", "for a fully correct curve", "Freehand curve, not line segments")), ["Plot every point from the table", "Join with a smooth curve"], ["Joining points with straight lines", "A flat bottom between the lowest points"],
          figures=[{"type": "blank_grid", "x_axis": {"min": xs[0], "max": xs[-1]}, "y_axis": {"min": min(ys) - 1, "max": max(ys)}}], cw="Draw"))
    return out
def q04c():
    out = []
    for i in range(3):
        e, xs, ys, k = q04_d(i); r = sorted(float(v) for v in sp.solve(e - k, x))
        rng = lambda v: f"{v-0.08:.2f} to {v+0.08:.2f}"
        out.append(sh("new equation", f"The graph of y = {es(e)} has been drawn for x from {neg(xs[0])} to {xs[-1]}.\n\n(c) Use your graph to find estimates of the solutions of the equation {es(e)} = {k}\n\n(2)", f"{neg(round(r[0], 1))} and {round(r[1], 1)} (accept {neg(rng(r[0]))} and {rng(r[1])})",
          ms(("M1", f"for y = {k} drawn or one correct value"), ("A1", f"for answers in the ranges {neg(rng(r[0]))} and {rng(r[1])}")), [f"Draw the line y = {k}", "Read the x values where it crosses the curve"], ["Reading where the curve crosses the x-axis", "Giving only one solution"], cw="Use"))
    return out
U["Q04_U01"] = dict(type="algebra (quadratic table)", method="Substitute each x.", profile={"answer": "integers"}, gen=q04a, orig="5, 1, 2, 10")
U["Q04_U02"] = dict(type="algebra (quadratic graph)", method="Plot and join with a smooth curve.", profile={"answer": "graph"}, gen=q04b, orig="graph")
U["Q04_U03"] = dict(type="algebra (solving using a graph)", method="Draw y = k and read the intersections.", profile={"answer": "two 1 d.p. ranges"}, gen=q04c, orig="−0.7 and 2.7")

# ---------------- Q05 perimeter with Pythagoras ----------------
def q05():
    out = []
    for a, b in [(6, 9), (7, 11), (5, 11)]:
        h = math.sqrt(a * a + b * b); per = 2 * a + 2 * h; assert abs(per - 41.6) > 1
        out.append(sh("new triangles", f"Here is a right-angled triangle with shorter sides {a} mm and {b} mm.\n\nThe shaded shape is made from two of these triangles.\nThe first triangle has its {a} mm side vertical and its {b} mm side along the bottom.\nThe second triangle sits on top: its {b} mm side lies along the hypotenuse of the first triangle, starting at the top of the {a} mm side, and its {a} mm side is at right angles to that hypotenuse.\n\nWork out the perimeter of the shaded shape.\nGive your answer correct to 3 significant figures.\n\n____ mm" + tot(5, 4), g3(per),
          ms(("P1", f"for start of process to find the hypotenuse, eg {a}² + {b}² (= {a*a+b*b})"), ("P1", f"for complete process, eg √{a*a+b*b} (= {h:.2f}...)"), ("P1", f"(dep P2) for complete process for the perimeter, eg {a} + {a} + {b} + \"{h:.2f}\" + (\"{h:.2f}\" − {b})"), ("A1", f"for answer in the range {per-0.5:.1f} to {per+0.5:.1f}")),
          [f"Hypotenuse = √({a}² + {b}²) = {h:.3f} mm", f"Outside edges: {a}, {b}, {a}, {h:.3f} and the uncovered {h:.3f} − {b}", f"Perimeter = {per:.2f} = {g3(per)} mm"], ["Including the shared edge", "Forgetting the uncovered part of the first hypotenuse"],
          figures=[{"type": "geometry_diagram", "description": "two right-angled triangles joined as described; shaded shape", "length_labels": {"short side": f"{a} mm", "long side": f"{b} mm"}}], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="geometry (Pythagoras, perimeter)", method="Find the hypotenuse, then add only the outside edges.", profile={"answer": "3 s.f."}, gen=q05, orig="41.6")

# ---------------- Q06 trigonometry ----------------
def q06a():
    out = []
    for adj, ang in [(9, 52), (15, 38), (7.5, 49)]:
        v = adj * math.tan(math.radians(ang)); assert abs(v - 17.8) > 0.5
        out.append(sh("new triangle", f"ABC is a right-angled triangle with the right angle at C.\nAC = {adj:g} cm and angle BAC = {ang}°.\n\n(a) Work out the length of BC.\nGive your answer correct to 1 decimal place.\n\n____ cm\n\n(2)", f"{v:.1f}",
          ms(("M1", f"for tan {ang} = BC/{adj:g} or BC = {adj:g} × tan {ang}"), ("A1", f"for an answer in the range {v-0.05:.2f} to {v+0.05:.2f}")), [f"BC is opposite {ang}°, AC is adjacent: use tan", f"BC = {adj:g} tan {ang}° = {v:.3f}", f"= {v:.1f} cm"], ["Using sin or cos", "Calculator in radians"], cw="Work out"))
    return out
def q06b():
    out = []
    for hyp, adj in [(20, 13), (16, 11), (25, 22)]:
        v = math.degrees(math.acos(adj / hyp)); assert abs(v - 33.6) > 0.5
        out.append(sh("new triangle", f"PQR is a right-angled triangle with the right angle at Q.\nPR = {hyp} cm and RQ = {adj} cm.\nThe angle marked x is angle PRQ.\n\n(b) Work out the size of the angle marked x.\nGive your answer correct to 1 decimal place.\n\n(2)", f"{v:.1f}°",
          ms(("M1", f"for cos x = {adj}/{hyp} or x = cos⁻¹({adj}/{hyp})"), ("A1", f"for an answer in the range {v-0.1:.1f} to {v+0.1:.1f}")), [f"{adj} is adjacent to x, {hyp} is the hypotenuse: use cos", f"x = cos⁻¹({adj}/{hyp}) = {v:.2f}°"], ["Using sin⁻¹", "Dividing the wrong way round"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="geometry (right-angled trigonometry: side)", method="Choose tan, multiply.", profile={"answer": "1 d.p."}, gen=q06a, orig="17.8")
U["Q06_U02"] = dict(type="geometry (right-angled trigonometry: angle)", method="Choose cos, use inverse cos.", profile={"answer": "1 d.p. angle"}, gen=q06b, orig="33.6")

# ---------------- Q07 density of a mixture ----------------
def q07():
    out = []
    for (da, va), (db, vb) in [(("2.4", 50), ("1.4", 150)), (("0.9", 120), ("1.5", 30)), (("3.2", 25), ("1.6", 55))]:
        ma, mb = F(da) * va, F(db) * vb; d = (ma + mb) / (va + vb); assert terminates(d) and d != F(8, 5)
        out.append(sh("new liquids", f"Liquid A has a density of {da} g/cm³\nLiquid B has a density of {db} g/cm³\n\n{va} cm³ of liquid A is mixed with {vb} cm³ of liquid B to make {va + vb} cm³ of liquid C.\n\nWork out the density of liquid C.\n\n____ g/cm³" + tot(7, 3), dec(d),
          ms(("P1", f"for {da} × {va} (= {dec(ma)}) or {db} × {vb} (= {dec(mb)})"), ("P1", f"for (\"{dec(ma)}\" + \"{dec(mb)}\") ÷ ({va} + {vb})"), ("A1", "oe")),
          [f"Mass of A = {da} × {va} = {dec(ma)} g", f"Mass of B = {db} × {vb} = {dec(mb)} g", f"Density = {dec(ma + mb)} ÷ {va + vb} = {dec(d)} g/cm³"], ["Averaging the two densities", "Dividing volume by mass"], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="maths calculation (density)", method="Find each mass, add, divide by total volume.", profile={"answer": "decimal"}, gen=q07, orig="1.6")

# ---------------- Q09 box plots ----------------
Q09 = [((15, 45, 100, 160, 230), 120, (15, 40, 90, 130, 240)), ((30, 60, 135, 185, 240), 150, (25, 55, 110, 150, 250)), ((10, 35, 80, 140, 190), 90, (10, 30, 70, 110, 220))]
def q09_s(i):
    mon, thr, tue = Q09[i]
    return mon, thr, tue, f"The box plot shows information about the length of time, in minutes, some people waited to see a doctor at a hospital on Monday.\nShortest {mon[0]}, lower quartile {mon[1]}, median {mon[2]}, upper quartile {mon[3]}, longest {mon[4]}.\n\n"
def q09a():
    out = []
    for i in range(3):
        mon, thr, tue, s = q09_s(i); iqr = mon[3] - mon[1]; assert iqr != 138
        out.append(sh("new box plot", s + "(a) Work out the interquartile range of the information in the box plot.\n\n____ minutes\n\n(2)", str(iqr),
          ms(("M1", f"for upper quartile = {mon[3]} or lower quartile = {mon[1]}"), ("A1", "cao")), [f"UQ = {mon[3]}, LQ = {mon[1]}", f"IQR = {mon[3]} − {mon[1]} = {iqr}"], ["Using the range", "Using median − LQ"],
          figures=[{"type": "box_plot", "values": list(mon), "x_label": "Waiting time (minutes)"}], cw="Work out"))
    return out
def q09b():
    out = []
    for i in range(3):
        mon, thr, tue, s = q09_s(i); h = F(thr, 60)
        out.append(sh("new box plot and claim (flipped: Becky is wrong)", s + f"Becky says,\n“50% of the people waited for at least {dec(h)} hours.”\n\n(b) Is Becky correct?\nExplain why.\n\n(1)", f"No: the median is {mon[2]} minutes, so 50% waited at least {mon[2]} minutes, {'less' if mon[2] < thr else 'more'} than {thr} minutes",
          ms(("C1", f"No, with reason, eg the median is {mon[2]} minutes, not {thr} minutes ({dec(h)} hours)")), [f"{dec(h)} hours = {thr} minutes", f"Half the people waited at least the median, {mon[2]} minutes", f"{mon[2]} ≠ {thr}, so No"], ["Using the upper quartile", "Not converting hours to minutes"], figures=[{"type": "box_plot", "values": list(mon)}], cw="Is ... correct"))
        assert mon[2] != thr
    return out
def q09c():
    out = []
    for i in range(3):
        mon, thr, tue, s = q09_s(i); assert tue[2] < mon[2] and tue[3] < mon[3] and tue[4] > mon[4]
        out.append(sh("new data", s + f"The table gives information about the length of time, in minutes, some people waited at the same hospital on Tuesday.\n\n| Shortest time | {tue[0]} |\n| Lower quartile | {tue[1]} |\n| Median | {tue[2]} |\n| Upper quartile | {tue[3]} |\n| Longest time | {tue[4]} |\n\nBecky wrote,\n“People had to wait longer on Tuesday than on Monday.”\n\n(c) Give one reason why Becky may be wrong.\n\n(1)", f"The median is lower on Tuesday ({tue[2]} minutes) than on Monday ({mon[2]} minutes)",
          ms(("C1", f"for a correct reason, eg the median is lower on Tuesday ({tue[2]} vs {mon[2]}), or the upper quartile is lower on Tuesday ({tue[3]} vs {mon[3]}), or only one person may have waited {tue[4]} minutes", "Not: comparing the range or IQR")),
          [f"Compare medians: Tuesday {tue[2]}, Monday {mon[2]}", "A typical wait was shorter on Tuesday"], ["Comparing the longest times only", "Comparing ranges"], cw="Give"))
    return out
U["Q09_U01"] = dict(type="statistics (box plots: IQR)", method="UQ − LQ.", profile={"answer": "integer"}, gen=q09a, orig="138")
U["Q09_U02"] = dict(type="statistics (box plots: interpreting the median)", method="50% lie above the median.", profile={"answer": "Yes/No with reason (flipped)"}, gen=q09b, orig="Yes")
U["Q09_U03"] = dict(type="statistics (comparing distributions)", method="Compare medians (averages) and quartiles.", profile={"answer": "reason"}, gen=q09c, orig="median lower on Tuesday")

# ---------------- Q10 compound interest ----------------
def q10():
    out = []
    for X, rl, (r1, r2) in [(250000, "3", ("2.5", "4.5")), (180000, "2", ("1", "3")), (500000, "4", ("3", "5.5"))]:
        L = X * (1 + F(rl) / 100) ** 3; S = X * (1 + F(r1) / 100) ** 2 * (1 + F(r2) / 100); assert (L * 100).denominator == 1
        out.append(sh("new rates and value", f"Louise invests £x in Better Investments for 3 years.\nSadiq invests £x in County Bank for 3 years.\n\nBetter Investments: compound interest {rl}% per annum\nCounty Bank: compound interest {r1}% per annum for the first two years, {r2}% per annum for each extra year\n\nAt the end of the 3 years, the value of Louise’s investment is £{money(L)}\n\nWork out the value of Sadiq’s investment at the end of the 3 years.\n\n£ ____" + tot(10, 4), f"{float(S):.2f}",
          ms(("P1", f"for a start to finding the initial investment, eg {money(L)} ÷ {dec(1+F(rl)/100)} or {dec(1+F(rl)/100)}³"), ("P1", f"for complete process to find the original investment, eg {money(L)} ÷ {dec(1+F(rl)/100)}³ (= {X})"), ("P1", f"for [initial investment] × {dec(1+F(r1)/100)}² × {dec(1+F(r2)/100)}"), ("A1", f"for answer in the range {float(S)*0.9999:.0f} to {float(S):.2f}")),
          [f"x = {money(L)} ÷ {dec(1+F(rl)/100)}³ = {X}", f"Sadiq: {X} × {dec(1+F(r1)/100)}² × {dec(1+F(r2)/100)} = {float(S):.2f}"], ["Using simple interest", f"Applying {r2}% for two years"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="maths calculation (compound interest, reverse)", method="Divide by the multiplier cubed, then apply the other multipliers.", profile={"answer": "money to 2 d.p."}, gen=q10, orig="£344 580.48")

# ---------------- Q11 line ratio and perpendicular ----------------
Q11 = [((-4, 0), (0, 6), (1, 2)), ((-8, 0), (0, 2), (2, 1)), ((-3, 0), (0, -6), (3, 2))]
def q11_s(i):
    (px, py), (qx, qy), (a, b) = Q11[i]
    return px, py, qx, qy, a, b, f"The points P({neg(px)}, {py}) and Q({qx}, {neg(qy)}) are points on the line L.\n\n"
def q11a():
    out = []
    for i in range(3):
        px, py, qx, qy, a, b, s = q11_s(i); k = F(b, a); R = (qx + k * (qx - px), qy + k * (qy - py))
        out.append(sh("new points and ratio", s + f"The point R is such that PQR is a straight line and PQ : QR = {a} : {b}\n\n(a) Find the coordinates of R.\n\n(2)", f"({dec(R[0])}, {neg(dec(R[1]))})",
          ms(("M1", f"for x coordinate = {qx-px} × {fs(k)} or y coordinate = {abs(qy-py)} × {fs(k)}"), ("A1", "cao")), [f"P to Q: across {qx-px}, {'up' if qy > py else 'down'} {abs(qy-py)}", f"Q to R is {fs(k)} of that", f"R = ({dec(R[0])}, {neg(dec(R[1]))})"], [f"Using {a}/{a+b} of PQ", "Going from P instead of Q"], cw="Find"))
    return out
def q11b():
    out = []
    for i in range(3):
        px, py, qx, qy, a, b, s = q11_s(i); m = F(qy - py, qx - px); pm = -1 / m
        mtxt = f"{'−' if pm < 0 else ''}{co(abs(pm))}x"; ans = f"y = {mtxt} {'+' if qy > 0 else '−'} {abs(qy)}"
        out.append(sh("new line", s + "(b) Find an equation of the line that is perpendicular to L and passes through Q.\n\n(3)", ans,
          ms(("P1", f"for gradient of L, eg ({neg(qy)} − {neg(py)}) ÷ ({qx} − ({neg(px)})) (= {neg(fs(m))})"), ("P1", f"for gradient of perpendicular, eg −1 ÷ {fs(m)} (= {fs(pm)})"), ("A1", f"for {ans} oe")), [f"Gradient of L = {fs(m)}", f"Perpendicular gradient = {fs(pm)}", f"Through Q(0, {neg(qy)}): {ans}"], ["Using the same gradient", "Using the reciprocal without changing the sign"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="algebra (coordinates, ratio on a line)", method="Scale the P to Q step by the ratio.", profile={"answer": "coordinates"}, gen=q11a, orig="(9, 7.5)")
U["Q11_U02"] = dict(type="algebra (perpendicular lines)", method="Negative reciprocal gradient through Q.", profile={"answer": "y = mx + c"}, gen=q11b, orig="y = −2x + 3")

# ---------------- Q12 expand three brackets ----------------
def q12():
    out = []
    for fs3 in [((1, 3), (2, -5), (3, 1)), ((1, -4), (2, 1), (2, 5)), ((3, -1), (1, 2), (2, -3))]:
        br = "".join(f"({co(a)}x {'+' if b > 0 else '−'} {abs(b)})" for a, b in fs3); ex = sp.expand(sp.Mul(*[a * x + b for a, b in fs3])); two = sp.expand((fs3[0][0] * x + fs3[0][1]) * (fs3[1][0] * x + fs3[1][1]))
        out.append(sh("new brackets", f"Expand and simplify {br}" + tot(12, 3), es(ex),
          ms(("M1", f"for method to find the product of two linear expressions, eg {es(two)}"), ("M1", "for multiplying out remaining products, half of which are correct (ft)"), ("A1", "cao")),
          [f"First two: {es(two)}", "Multiply each term by the third bracket", f"Collect: {es(ex)}"], ["Sign errors", "Missing terms"], cw="Expand and simplify"))
    return out
U["Q12_U01"] = dict(type="algebra (expanding three brackets)", method="Two brackets first, then the third.", profile={"answer": "cubic"}, gen=q12, orig="6x³ + x² − 20x − 12")

# ---------------- Q13 product rule ----------------
def q13():
    out = []
    for a, (an, bn, cn), b, c, place in [(24, ("teacher", "girl", "boy"), 150, 130, "school"), (8, ("coach", "junior", "senior"), 35, 42, "club"), (12, ("manager", "full-time worker", "part-time worker"), 85, 95, "shop")]:
        v = a * b * c
        out.append(sh("new numbers", f"In a {place} there are {a} {an}s, {b} {bn}s and {c} {cn}s.\nOne {an}, one {bn} and one {cn} are going to be chosen to represent the {place}.\n\nWork out the number of different ways there are to choose one {an}, one {bn} and one {cn}." + tot(13, 2), str(v),
          ms(("M1", f"for {a} × {b} × {c}"), ("A1", "cao")), [f"Ways = {a} × {b} × {c} = {v}"], ["Adding instead of multiplying", f"Using {b + c} people in total"], cw="Work out"))
    return out
U["Q13_U01"] = dict(type="maths calculation (product rule for counting)", method="Multiply the numbers of choices.", profile={"answer": "integer"}, gen=q13, orig="192 000")

# ---------------- Q14 circle theorems ----------------
def q14():
    out = []
    for abd, (p, q) in [(15, (2, 1)), (10, (3, 2)), (25, (4, 1))]:
        bcd = F(180 * q, p + q); bad = 180 - bcd; adb = 180 - abd - bad; assert adb > 0 and adb != 25 and bcd.denominator == 1
        out.append(sh("new angle and ratio", f"A, B, C and D are four points on a circle.\nSBT is a tangent to the circle at B.\nAngle ABD = {abd}°\n\nthe size of angle BAD : the size of angle BCD = {p} : {q}\n\nFind the size of angle SBA.\nGive a reason for each stage of your working." + tot(14, 4), f"{adb}°",
          ms(("M1", f"for method to find angle BCD, eg 180 ÷ ({p} + {q}) × {q} (= {bcd}) or BAD = {bad}"), ("M1", f"for method to find angle BDA, eg 180 − {abd} − {bad} (= {adb}) or SBD = BCD (= {bcd})"), ("C2", f"for SBA = {adb} and both reasons: opposite angles of a cyclic quadrilateral add up to 180°; alternate segment theorem"), ("C1", "(dep M1) for one correct reason")),
          [f"BAD + BCD = 180° (opposite angles of a cyclic quadrilateral), so BAD = {bad}°, BCD = {bcd}°", f"ADB = 180 − {abd} − {bad} = {adb}° (angles in a triangle)", f"SBA = ADB = {adb}° (alternate segment theorem)"], ["Sharing 360 in the ratio", "Using the wrong segment"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "cyclic quadrilateral ABCD, tangent SBT at B, S on the side of A", "angle_labels": {"ABD": f"{abd}°"}}], cw="Find"))
    return out
U["Q14_U01"] = dict(type="geometry (circle theorems with ratio)", method="Cyclic quadrilateral with the ratio, triangle sum, alternate segment theorem.", profile={"answer": "angle"}, gen=q14, orig="25°")

# ---------------- Q15 cosine rule and area ----------------
Q15 = [(9, 13, 64), (7, 12, 81), (10, 14, 58)]
def q15a():
    out = []
    for b, c, A in Q15:
        v = math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(A)))
        out.append(sh("new triangle", f"Here is triangle ABC.\nAC = {b} cm, AB = {c} cm and angle BAC = {A}°.\n\n(a) Find the length of BC.\nGive your answer correct to 3 significant figures.\n\n____ cm\n\n(3)", g3(v),
          ms(("M1", f"for {b}² + {c}² − 2 × {b} × {c} × cos {A}"), ("M1", f"(dep) for correct order of operations, eg {b*b} + {c*c} − {2*b*c*math.cos(math.radians(A)):.2f}... (= {v*v:.2f}...)"), ("A1", f"for answer in the range {v-0.05:.2f} to {v+0.05:.2f}")),
          [f"BC² = {b}² + {c}² − 2({b})({c})cos {A}° = {v*v:.3f}", f"BC = {v:.4f} = {g3(v)} cm"], ["Working out (b² + c² − 2bc) × cos A", "Calculator in radians"], cw="Find"))
    return out
def q15b():
    out = []
    for b, c, A in Q15:
        v = 0.5 * b * c * math.sin(math.radians(A))
        out.append(sh("new triangle", f"Here is triangle ABC.\nAC = {b} cm, AB = {c} cm and angle BAC = {A}°.\n\n(b) Find the area of triangle ABC.\nGive your answer correct to 3 significant figures.\n\n____ cm²\n\n(2)", g3(v),
          ms(("M1", f"for 0.5 × {b} × {c} × sin {A}"), ("A1", f"for answer in the range {v-0.2:.1f} to {v+0.1:.1f}")), [f"Area = ½ × {b} × {c} × sin {A}° = {v:.3f} = {g3(v)} cm²"], ["Using ½ × base × height with a slant side", "Using cos instead of sin"], cw="Find"))
    return out
U["Q15_U01"] = dict(type="geometry (cosine rule)", method="Cosine rule for the side opposite the given angle.", profile={"answer": "3 s.f."}, gen=q15a, orig="11.4")
U["Q15_U02"] = dict(type="geometry (area ½ab sin C)", method="½ab sin C.", profile={"answer": "3 s.f."}, gen=q15b, orig="41.8")

# ---------------- Q16 iteration ----------------
Q16 = [(7, 3, 1), (12, 1, 2), (20, 4, 2)]
def q16_v(c, k, x0):
    vs = [x0]
    for _ in range(3): vs.append((c - k * vs[-1]) ** (1 / 3))
    return vs
def ift(c, k): return f"xₙ₊₁ = ∛({c} − {'' if k == 1 else k}xₙ)"
def q16a():
    out = []
    for c, k, x0 in Q16:
        vs = q16_v(c, k, x0)
        out.append(sh("new formula", f"(a) Use the iteration formula {ift(c, k)} to find the values of x₁, x₂ and x₃\nStart with x₀ = {x0}\n\n(3)", f"x₁ = {vs[1]:.4f}..., x₂ = {vs[2]:.4f}..., x₃ = {vs[3]:.4f}...",
          ms(("M1", f"for a correct method to find x₁, eg ∛({c} − {k} × {x0}) (= {vs[1]:.4f}...)"), ("M1", "(dep) for substitution of x₁ to give x₂ and x₂ to give x₃"), ("A1", f"for x₁ = {vs[1]:.2f}, x₂ = {vs[2]:.2f}, x₃ = {vs[3]:.2f}", "Accept 2 d.p. or more, rounded or truncated")),
          [f"x₁ = ∛({c} − {k}×{x0}) = {vs[1]:.4f}", f"x₂ = {vs[2]:.4f}", f"x₃ = {vs[3]:.4f}"], ["Using the rounded value too early", "Square root instead of cube root"], cw="Use"))
    return out
def q16b():
    out = []
    for c, k, x0 in Q16:
        out.append(sh("new formula", f"The iteration formula {ift(c, k)} gives estimates of the solution of an equation of the form x³ + ax + b = 0 where a and b are integers.\n\n(b) Find the value of a and the value of b.\n\n(1)", f"a = {k}, b = −{c}",
          ms(("C1", "cao")), [f"x = ∛({c} − {k}x) gives x³ = {c} − {k}x", f"x³ + {k}x − {c} = 0"], ["Sign error moving terms", f"Giving b = {c}"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="algebra (iteration)", method="Substitute each value back into the formula.", profile={"answer": "decimals"}, gen=q16a, orig="1.817, 1.853, 1.846")
U["Q16_U02"] = dict(type="algebra (iteration: equation)", method="Cube both sides and rearrange.", profile={"answer": "a and b"}, gen=q16b, orig="a = 2, b = −10")

# ---------------- Q17 histogram percentile ----------------
Q17 = [("scores, out of 50, in a quiz", "Score", [(0, 10, 6), (10, 20, 18), (20, 30, 24), (30, 50, 12)], 40, "high"),
       ("scores, out of 60, in a test", "Score", [(0, 20, 10), (20, 30, 20), (30, 40, 30), (40, 60, 20)], 15, "high"),
       ("scores, out of 50, in a competition", "Score", [(0, 10, 5), (10, 25, 30), (25, 35, 25), (35, 50, 15)], 40, "high")]
def q17():
    out = []
    for ctx, xl, cl, pct, _ in Q17:
        N = sum(f for *_, f in cl); top = F(pct * N, 100); rem = top; j = len(cl) - 1
        while rem > cl[j][2]: rem -= cl[j][2]; j -= 1
        a, b, f = cl[j]; fd = F(f, b - a); score = b - rem / fd; assert score.denominator == 1 and score != 30
        out.append(sh("new histogram", f"Some people took part in the first round of a competition.\nThe histogram gives information about their {ctx}.\n\n{pct}% of the people got a score high enough to qualify for the second round.\n\nWork out an estimate for the score needed to qualify for the second round.\nYou must show all your working." + tot(17, 4), str(score),
          ms(("P1", f"for process to find one correct frequency, eg {dec(F(cl[0][2], cl[0][1]-cl[0][0]))} × {cl[0][1]-cl[0][0]} (= {cl[0][2]})"), ("P1", f"for process to find the total, eg {' + '.join(str(f) for *_, f in cl)} (= {N})"), ("P1", f"for process to find {pct}% of the total, eg {N} × {pct/100:g} (= {top})"), ("A1", f"cao ({score})", "Correct answer without working gets 0 marks")),
          ["Frequencies: " + ", ".join(str(f) for *_, f in cl), f"{pct}% of {N} = {top}", f"Count {top} back from the top: the boundary is {score}"], ["Using frequency density as frequency", f"Finding {100-pct}% from the bottom wrongly"],
          figures=[{"type": "histogram", "x_label": xl, "y_label": "Frequency density", "bars": [{"from": a_, "to": b_, "frequency_density": float(F(f_, b_ - a_))} for a_, b_, f_ in cl]}], cw="Work out"))
    return out
U["Q17_U01"] = dict(type="statistics (histograms: estimating from area)", method="Frequencies from areas, find the top percentage, work back into a bar.", profile={"answer": "integer"}, gen=q17, orig="30")

# ---------------- Q18 trig graphs and transformations ----------------
def q18a():
    out = []
    for fn, k in [("sin", "0.4"), ("cos", "0.5"), ("sin", "−0.3")]:
        kv = float(k.replace("−", "-"))
        if fn == "sin":
            a = math.degrees(math.asin(kv)); base = [a, 180 - a] if kv > 0 else [180 - a, 360 + a]
        else:
            a = math.degrees(math.acos(kv)); base = [a, 360 - a]
        sols = sorted(base + [t + 360 for t in base])
        out.append(sh("new equation", f"Here is a graph of y = {fn} x° for 0 ≤ x ≤ 360\n\n(a) Using this graph, find estimates of all four solutions of\n{fn} x° = {k} for 0 ≤ x ≤ 720\n\n(2)", ", ".join(f"{t:.0f}" for t in sols) + " (each ± 3)",
          ms(("M1", "for any two correct angles, or a correct method for a solution beyond 360, eg angle + 360"), ("A1", "for all 4 angles in range: " + ", ".join(f"{t-3:.0f} to {t+3:.0f}" for t in sols))),
          [f"Read where y = {k} crosses the curve between 0 and 360: {sols[0]:.0f} and {sols[1]:.0f}", "The graph repeats every 360°: add 360", ", ".join(f"{t:.0f}" for t in sols)], ["Giving only two solutions", "Adding 180 instead of 360"], figures=[{"type": "curve_graph", "equation": f"y = {fn} x°", "x_axis": {"min": 0, "max": 360}, "y_axis": {"min": -1, "max": 1}}], cw="Find"))
    return out
def q18b():
    out = []
    for g, ans in [("y = cos x°", "y = −cos x°"), ("y = tan x°", "y = −tan x°"), ("y = sin x° + 1", "y = −sin x° − 1")]:
        out.append(sh("new graph", f"The graph of {g} is reflected in the x-axis.\n\n(b) Write down an equation of the reflected graph.\n\n(1)", ans, ms(("B1", f"for {ans} or any equivalent equation")), ["Reflecting in the x-axis changes y = f(x) to y = −f(x)", ans], ["Reflecting in the y-axis instead", "Only changing the sign of part of the function"], cw="Write down"))
    return out
Q18C = [([(-5, 2), (-3, 0), (-1, 0), (1, 2)], 3, "+"), ([(-3, -2), (-1, 1), (1, 1), (2, -1)], 1, "−"), ([(-4, 0), (-2, -2), (0, -2), (2, 1)], 2, "+")]
def q18c():
    out = []
    for pts, a, sgn in Q18C:
        d = -a if sgn == "+" else a; new = [(px + d, py) for px, py in pts]
        out.append(sh("new graph and translation", f"Here is a graph of y = f(x). It is made of straight lines joining {', '.join(f'({neg(px)}, {neg(py)})' for px, py in pts)}.\n\n(c) On the grid, draw the graph of y = f(x {sgn} {a})\n\n(1)", "Lines joining " + ", ".join(f"({neg(px)}, {neg(py)})" for px, py in new) + f" (moved {a} to the {'left' if d < 0 else 'right'})",
          ms(("C1", f"for the graph translated {a} in the {'negative' if d < 0 else 'positive'} x-direction")), [f"f(x {sgn} {a}) moves the graph {a} to the {'left' if d < 0 else 'right'}", "Move every corner point, then join"], ["Moving the graph the wrong way", "Moving it up or down"],
          figures=[{"type": "line_graph", "points": pts, "x_axis": {"min": -9, "max": 5}, "y_axis": {"min": -3, "max": 3}}], cw="Draw"))
    return out
U["Q18_U01"] = dict(type="algebra (trig graphs: solving)", method="Read from the graph, use symmetry and period 360.", profile={"answer": "four angles"}, gen=q18a, orig="37, 143, 397, 503")
U["Q18_U02"] = dict(type="algebra (graph transformations: reflection)", method="y = −f(x).", profile={"answer": "equation"}, gen=q18b, orig="y = −sin x°")
U["Q18_U03"] = dict(type="algebra (graph transformations: translation)", method="f(x − a) moves right a; f(x + a) moves left a.", profile={"answer": "graph"}, gen=q18c, orig="moved 2 right")

# ---------------- Q19 similar spheres ----------------
def q19():
    out = []
    for VA, VB, (p, q) in [(64, 8, (1, 3)), (216, 125, (2, 3)), (8, 27, (3, 1))]:
        ra, rb = round(VA ** (1 / 3)), round(VB ** (1 / 3)); rc = F(rb * q, p); r = F(ra) / rc; s = r * r
        ans = f"{s.numerator} : {s.denominator}"; assert ans != "25 : 36"
        out.append(sh("new volumes and ratio", f"A, B and C are three spheres.\nThe volume of sphere A is {VA} cm³\nThe volume of sphere B is {VB} cm³\nThe ratio of the radius of sphere B to the radius of sphere C is {p} : {q}\n\nWork out the ratio of the surface area of sphere A to the surface area of sphere C." + tot(19, 3), ans,
          ms(("P1", f"for ∛{VA} (= {ra}) and ∛{VB} (= {rb}) oe"), ("P1", f"for values in the ratio of lengths A : C, eg {ra} and {fs(rc)}"), ("A1", f"for {ans} oe")),
          [f"Length scale A : B = ∛{VA} : ∛{VB} = {ra} : {rb}", f"B : C = {p} : {q}, so C ↔ {fs(rc)}", f"A : C lengths = {ra} : {fs(rc)}", f"Areas: square it: {ans}"], ["Using the volume ratio directly", "Cubing instead of squaring"], cw="Work out"))
    return out
U["Q19_U01"] = dict(type="geometry (similar solids: volume, length, area)", method="Cube root for lengths, combine ratios, square for areas.", profile={"answer": "ratio"}, gen=q19, orig="25 : 36")

# ---------------- Q20 conditional probability chain ----------------
def q20():
    out = []
    for (ctx, ev, d1, d3), (pr, pn, p0) in [(("village", "rain", "Monday", "Wednesday")[:2] + ("Monday", "Wednesday"), ("0.7", "0.4", "0.6")), (("town", "be foggy", "Monday", "Wednesday"), ("0.9", "0.5", "0.2")), (("city", "snow", "Tuesday", "Thursday"), ("0.65", "0.3", "0.8"))]:
        a, b, c = F(pr), F(pn), F(p0); t = c * a + (1 - c) * b; w = t * a + (1 - t) * b
        terms = [c * a * a, c * (1 - a) * b, (1 - c) * b * a, (1 - c) * (1 - b) * b]; assert sum(terms) == w and w != F(187, 250)
        out.append(sh("new probabilities", f"In a {ctx},\nif it {'is foggy' if ev == 'be foggy' else ev + 's'} on one day, the probability that it will {ev} on the next day is {pr}\nif it does not {ev.replace('be foggy', 'be foggy')} on one day, the probability that it will {ev} on the next day is {pn}\n\nA weather forecaster says,\n“There is {'an' if int(c*100) in (8, 11, 18) or str(int(c*100)).startswith('8') else 'a'} {int(c*100)}% chance that it will {ev} in the {ctx} on {d1}.”\n\nWork out an estimate for the probability that it will {ev} in the {ctx} on {d3}.\nYou must show all your working." + tot(20, 4), dec(w),
          ms(("P1", f"for a correct product for 2 consecutive days, eg {p0} × {pr}"), ("P1", f"for a correct triple product, eg {p0} × {pr} × {pr} (= {dec(terms[0])})"), ("P1", f"for complete process, eg {' + '.join(dec(t_) for t_ in terms)}"), ("A1", "oe", "Correct answer without working gets 0 marks")),
          ["Four routes: yes-yes-yes, yes-no-yes, no-yes-yes, no-no-yes", "Products: " + ", ".join(dec(t_) for t_ in terms), f"Total = {dec(w)}"], ["Only using the route where it happens every day", "Using the wrong conditional probability after a 'no' day"], cw="Work out"))
    return out
U["Q20_U01"] = dict(type="probability (dependent events over days)", method="Tree over two days, sum the routes ending in the event.", profile={"answer": "decimal"}, gen=q20, orig="0.748")

# ---------------- Q21 bounds ----------------
def q21():
    out = []
    PI = 3.142
    for l, T in [("64.0", "1.61"), ("38.5", "1.25"), ("81.0", "1.81")]:
        lv, Tv = float(l), float(T); hl, hT = 0.05, 0.005
        ub = 4 * PI**2 * (lv + hl) / (Tv - hT) ** 2; lb = 4 * PI**2 * (lv - hl) / (Tv + hT) ** 2
        out.append(sh("new measurements", f"The time period, T seconds, of a simple pendulum of length l cm is given by the formula\nT = 2π√(l/g)\n\nKatie uses a simple pendulum to find an estimate for the value of g.\nl = {l} correct to 3 significant figures.\nT = {T} correct to 3 significant figures.\n\nWork out the upper bound and the lower bound for the value of g.\nUse π = 3.142\nYou must show all your working." + tot(21, 4), f"upper bound = {ub:.4f}..., lower bound = {lb:.4f}...",
          ms(("B1", f"for a bound of {lv-hl:.2f} or {lv+hl:.2f} or {Tv-hT:.3f} or {Tv+hT:.3f}"), ("P1", "for rearranging to g = 4π²l/T² oe"), ("P1", f"for using LB of l with UB of T, or UB of l with LB of T, eg 4π² × {lv-hl:.2f}/{Tv+hT:.3f}²"), ("A1", f"for upper bound = {ub:.1f}... and lower bound = {lb:.1f}...", "Accept 3 s.f. or better, rounded or truncated")),
          ["g = 4π²l/T²", f"Upper: 4 × 3.142² × {lv+hl:.2f} ÷ {Tv-hT:.3f}² = {ub:.3f}", f"Lower: 4 × 3.142² × {lv-hl:.2f} ÷ {Tv+hT:.3f}² = {lb:.3f}"], ["Using the upper bound of T for the upper bound of g", "Using ± 0.5 for 3 s.f. values"], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="maths calculation (bounds in a formula)", method="Rearrange; max = max top ÷ min bottom.", profile={"answer": "two decimals"}, gen=q21, orig="984.4 and 969.0")

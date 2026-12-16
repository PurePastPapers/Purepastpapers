"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2024 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2024_JUNE_2H"
U = {}; SKIP = {}
def s3(v): return f"{float(v):#.3g}"

# Q01 Pythagoras: shorter side
def q01():
    out = []
    for hyp, leg in ((23, 11), (15, 7), (26, 12)):
        v = math.sqrt(hyp*hyp - leg*leg); assert s3(v) != "16.2" and not s3(v).endswith("0") and v != int(v)
        out.append(sh("new lengths", f"[Diagram: right-angled triangle ABC, right angle at B; AC = {hyp} cm, AB = {leg} cm]\n\nABC is a right-angled triangle.\n\nWork out the length of CB.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 1 is 2 marks)", f"{s3(v)} cm",
          ms(("M1", f"for a correct first step to find BC, eg {hyp}² = {leg}² + BC² or {hyp}² − {leg}² (= {hyp*hyp - leg*leg}) or √({hyp}² − {leg}²)"), ("A1", f"for answer in the range {float(v) - 0.05:.1f} to {float(v) + 0.05:.1f}", "ISW incorrect rounding if answer given in range")),
          [f"BC² = {hyp}² − {leg}² = {hyp*hyp - leg*leg}", f"BC = {v:.4f}", f"{s3(v)} cm"], ["Adding the squares", "Rounding to the wrong accuracy"], figures=[{"type": "triangle", "right_angle": "B", "AC": hyp, "AB": leg}]))
    return out
U["Q01_U01"] = dict(type="geometry (Pythagoras, shorter side)", method="Subtract squares, square root.", profile={"answer": "3 s.f."}, gen=q01, orig="16.2")

# Q02 prime factors; LCM from index form
def pfac(n):
    f = sp.factorint(n); return " × ".join(f"{p}" + ("" if e == 1 else ("²" if e == 2 else "³")) for p, e in sorted(f.items()))
def q02a():
    out = []
    for n in (126, 150, 84):
        out.append(sh("new number", f"(a) Write {n} as a product of its prime factors.\n\n(2)", pfac(n),
          ms(("M1", "for a complete method to find prime factors (factor tree or repeated division) with no more than one error, or for " + ", ".join(str(p) for p, e in sorted(sp.factorint(n).items()) for _ in range(e)), "Condone the inclusion of 1 for this mark"), ("A1", f"for {pfac(n)} oe")),
          [f"Factor tree: {', '.join(str(p) for p, e in sorted(sp.factorint(n).items()) for _ in range(e))}", pfac(n)], ["Leaving a non-prime factor", "Listing factors, not writing a product"]))
    return out
def q02b():
    out = []
    for A, B in (((2, 3), (5, 1)), ((3, 2), (7, 1)), ((2, 2), (5, 1))):
        pass
    rows = (({2: 3, 5: 1}, {2: 1, 5: 2}), ({3: 2, 7: 1}, {3: 1, 7: 2}), ({2: 2, 5: 1}, {2: 1, 3: 2}))
    for a, b in rows:
        lcm = 1
        for p in set(a) | set(b): lcm *= p**max(a.get(p, 0), b.get(p, 0))
        fa = lambda d: " × ".join(f"{p}" + ("" if e == 1 else ("²" if e == 2 else "³")) for p, e in sorted(d.items()))
        assert lcm != 36
        out.append(sh("new numbers in index form", f"A = {fa(a)}\nB = {fa(b)}\n\n(b) Write down the lowest common multiple (LCM) of A and B.\n\n(1)", str(lcm), ms(("B1", f"for {lcm}", "Accept in index form")), ["Take the highest power of each prime", str(lcm)], ["Giving the HCF", "Multiplying A and B"]))
    return out
U["Q02_U01"] = dict(type="number (prime factorisation)", method="Factor tree or repeated division.", profile={"answer": "product of primes"}, gen=q02a, orig="2 × 3² × 5")
U["Q02_U02"] = dict(type="number (LCM from prime factors)", method="Highest power of each prime.", profile={"answer": "integer"}, gen=q02b, orig="36")

# Q03 inverse proportion formula
def q03():
    out = []
    for k, n1, n2 in ((120, 4, 6), (90, 5, 9), (144, 8, 12)):
        d = F(k, n1) - F(k, n2); assert d.denominator == 1 and d != 4
        out.append(sh("new formula and values", f"The number of hours, H, that some machines take to make 5000 bottles is given by\n\nH = {k}/n     where n is the number of machines.\n\nOn Monday, {n1} machines made 5000 bottles.\nOn Tuesday, {n2} machines made 5000 bottles.\n\nThe machines took more time to make the bottles on Monday than on Tuesday.\n\nHow much more time?\n\n(Total for Question 3 is 2 marks)", f"{d} hours",
          ms(("M1", f"for method to use formula, eg {k} ÷ {n1} (= {F(k, n1)}) or {k} ÷ {n2} (= {F(k, n2)})"), ("A1", "cao")), [f"{k}/{n1} = {F(k, n1)}", f"{k}/{n2} = {F(k, n2)}", f"Difference {d}"], ["Using n × k", "Giving one time only"]))
    return out
U["Q03_U01"] = dict(type="algebra (substitution, inverse proportion)", method="Substitute both values and subtract.", profile={"answer": "integer"}, gen=q03, orig="4")

# Q04 probability -> total -> ratio share
def q04():
    out = []
    for yel, p, r, b in ((30, "0.24", 3, 2), (36, "0.18", 3, 1), (14, "0.08", 4, 3)):
        tot = F(yel)/F(p); rest = tot - yel; red = rest*r/(r + b); assert tot.denominator == 1 and red.denominator == 1 and red != 70
        out.append(sh("new numbers", f"There are only red discs, blue discs and yellow discs in a bag.\nThere are {yel} yellow discs in the bag.\n\nMel is going to take at random a disc from the bag.\n\nThe probability that the disc will be yellow is {p}\n\nthe number of red discs : the number of blue discs = {r} : {b}\n\nWork out the number of red discs in the bag.\n\n(Total for Question 4 is 4 marks)", str(red),
          ms(("P1", f"for process to find number of discs in the bag, eg {yel} ÷ {p} (= {tot}), or 1 − {p} (= {dec(1 - F(p))})"), ("P1", f"for process to work with the ratio, eg ({tot} − {yel}) ÷ ({r} + {b}) (= {rest/(r + b)}) or a probability for red"), ("P1", f"for a complete process, eg {rest/(r + b)} × {r}"), ("A1", f"for {red}", "Red must be clearly identified as the answer")),
          [f"Total = {yel} ÷ {p} = {tot}", f"Red + blue = {rest}", f"Red = {rest} × {r}/{r + b} = {red}"], ["Multiplying by the probability instead of dividing", "Sharing the total, not red + blue"]))
    return out
U["Q04_U01"] = dict(type="probability and ratio (problem solving)", method="Total from probability; share the rest in the ratio.", profile={"answer": "integer"}, gen=q04, orig="70")

# Q05 quadratic table, graph, solve from graph
Q05P = ((1, range(-3, 3), (-3, -1, 1), 3), (-2, range(-1, 5), (-1, 1, 3), 2), (-3, range(-1, 5), (-1, 1, 3), 2))
def q05_eq(b): return f"y = x² {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}x"
def q05_tab(b, xs, given):
    return "| x | " + " | ".join(str(v) for v in xs) + " |\n| y | " + " | ".join(str(v*v + b*v) if v in given else " " for v in xs) + " |"
def q05a():
    out = []
    for b, xs, given, k in Q05P:
        miss = [v for v in xs if v not in given]
        ans = ", ".join(f"x = {v}: y = {v*v + b*v}" for v in miss)
        out.append(sh("new quadratic", f"(a) Complete the table of values for {q05_eq(b)}\n\n{q05_tab(b, xs, given)}\n\n(2)".replace("-", "−"), ans.replace("-", "−"), ms(("B2", "for all 3 values correct"), ("(B1", "for 1 or 2 correct values)")), [f"Substitute each x into {q05_eq(b)}"], ["Squaring negatives wrongly", "Sign error in the bx term"]))
    return out
def q05b():
    out = []
    for b, xs, given, k in Q05P:
        pts = ", ".join(f"({v}, {v*v + b*v})" for v in xs)
        out.append(sh("new quadratic", f"(b) On a grid, draw the graph of {q05_eq(b)} for values of x from {xs[0]} to {xs[-1]}\n\n(2)".replace("-", "−"), f"Smooth ∪-shaped curve through {pts}".replace("-", "−"), ms(("B2", "for a fully correct graph", "Freehand curve, not line segments"), ("(B1", "ft for plotting at least 5 of the points from their table correctly)")), ["Plot the points", "Join with a smooth curve"], ["Joining with straight lines", "Flat bottom between two points"]))
    return out
def q05c():
    out = []
    for b, xs, given, k in Q05P:
        r = sorted(((-b - math.sqrt(b*b + 4*k))/2, (-b + math.sqrt(b*b + 4*k))/2)); assert xs[0] < r[0] and r[1] < xs[-1]
        lo = f"{r[0] - 0.1:.1f} to {r[0] + 0.1:.1f}"; hi = f"{r[1] - 0.1:.1f} to {r[1] + 0.1:.1f}"
        out.append(sh("new quadratic and line", f"[The graph of {q05_eq(b)} for x from {xs[0]} to {xs[-1]} has been drawn on a grid]\n\n(c) Use the graph to find estimates for the solutions of the equation x² {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}x = {k}\n\n(2)".replace("-", "−"), f"x ≈ {r[0]:.1f} and x ≈ {r[1]:.1f}".replace("-", "−"),
          ms(("M1", f"for drawing the line y = {k} or reading off intersections where y = {k}, or one correct solution"), ("A1", f"for answers in the range {lo} and {hi}".replace("-", "−"), "Algebraic methods score 0 marks")),
          [f"Draw y = {k}", "Read the x values where it crosses the curve"], ["Reading y values instead of x", "Only one solution"]))
    return out
U["Q05_U01"] = dict(type="graphs (table of values, quadratic)", method="Substitute x values.", profile={"answer": "integers"}, gen=q05a, orig="2, 0, 6")
U["Q05_U02"] = dict(type="graphs (plotting a quadratic)", method="Plot and join with a smooth curve.", profile={"answer": "graph"}, gen=q05b, orig="graph of y = x² − x")
U["Q05_U03"] = dict(type="graphs (solving from a graph)", method="Draw y = k and read off x.", profile={"answer": "two 1 d.p. estimates, one negative"}, gen=q05c, orig="−1.6 and 2.6")

# Q06 ratio, fractions and percentages: are they now equal? (two-way flipped)
Q06P = ((7, 9, 20, F(1, 4), F(1, 5), "20"), (1, 4, 15, F(2, 5), F(1, 3), "33 1/3"), (1, 4, 16, F(3, 8), F(3, 10), "30"))
def q06():
    out = []
    for a, b, c, f, p, ptxt in Q06P:
        gA = c*f; T1 = c - gA; gL = T1*p; A, L, T = a + gA, b + gL, T1 - gL
        assert all(v.denominator == 1 for v in (gA, gL))
        eq = A == L == T; ans = f"{'Yes' if eq else 'No'}: Andy {A}, Luke {L}, Tina {T} (per {a + b + c} sweets)"
        out.append(sh("new ratio, fraction and percentage; " + ("equal" if eq else "NOT equal (flipped)"), f"Andy, Luke and Tina share some sweets in the ratio {a} : {b} : {c}\n\nTina gives {fs(f)} of her sweets to Andy.\n\nTina then gives {ptxt}% of the rest of her sweets to Luke.\n\nTina says,\n\n\"Now all three of us have the same number of sweets.\"\n\nIs Tina correct?\nYou must show how you get your answer.\n\n(Total for Question 6 is 4 marks)", ans,
          ms(("P1", f"for a process to find the number of sweets Tina gives to Andy, eg {c} ÷ {f.denominator} × {f.numerator} (= {gA}), or working with fractions of the total"), ("P1", f"for a process to find Andy and Tina after the first exchange, eg A = {a} + {gA} (= {a + gA}) and T = {c} − {gA} (= {T1}), or Tina gives ({T1}) × {ptxt}/100 (= {gL}) to Luke"),
             ("P1", f"for a process to find the final amounts for at least two of Andy, Luke and Tina, eg {A}, {L}, {T}"), ("C1", f"{'Yes' if eq else 'No'}, supported by full working and accurate figures for Andy, Luke and Tina")),
          [f"Tina gives {gA} to Andy: Andy {A}, Tina {T1}", f"{ptxt}% of {T1} = {gL} to Luke: Luke {L}, Tina {T}", ("All equal" if eq else "Not all equal")], ["Taking the percentage of Tina's original amount", "Not giving a conclusion", "Only checking two people"]))
    return out
U["Q06_U01"] = dict(type="ratio (sharing, fractions, percentages)", method="Work in parts; apply the fraction, then the percentage of the rest; compare.", profile={"answer": "yes/no with figures"}, gen=q06, orig="Yes (7, 7, 7)")

# Q07 quadrilateral angles: show it is a trapezium
Q07P = ((20, (3, 10), (5, 10), (4, 15), (2, 45)), (30, (2, 20), (3, 10), (4, -10), (1, 40)), (15, (5, -10), (6, 25), (4, 40), (2, 50)))
def q07e(c):
    a, b = c
    return (f"{'' if a == 1 else a}x" + (f" + {b}" if b > 0 else f" − {-b}"))
def q07():
    out = []
    for x, A, B, C, D in Q07P:
        ang = {k: c[0]*x + c[1] for k, c in zip("ABCD", (A, B, C, D))}
        cx = sum(c[0] for c in (A, B, C, D)); k = sum(c[1] for c in (A, B, C, D))
        assert cx*x + k == 360 and ang["A"] + ang["B"] == 180 and ang["A"] + ang["D"] != 180 and x != 25 and all(0 < v < 180 for v in ang.values())
        ex = {k2: q07e(c) for k2, c in zip("ABCD", (A, B, C, D))}
        fig = [{"type": "quadrilateral", "vertices": ["A", "B", "C", "D"], "angles": {f"{v}": ex[v] + "°" for v in "ABCD"}, "note": "Diagram NOT accurately drawn"}]
        out.append(sh("new angle expressions and x", f"[ABCD is a quadrilateral. Angle A = ({ex['A']})°, angle B = ({ex['B']})°, angle C = ({ex['C']})°, angle D = ({ex['D']})°]\n\nShow that ABCD is a trapezium.\n\n(Total for Question 7 is 4 marks)",
          f"{cx}x + {k} = 360 so x = {x}; angle A = {ang['A']}°, angle B = {ang['B']}°, A + B = 180° so AD is parallel to BC (co-interior angles add to 180°), so ABCD is a trapezium".replace("+ -", "− "),
          ms(("M1", f"for forming an equation using the sum of angles in a quadrilateral, eg {ex['A']} + {ex['B']} + {ex['C']} + {ex['D']} = 360"), ("M1", f"for isolating the terms in x, eg {cx}x = {360 - k}"), ("A1", f"for x = {x}"),
             ("C1", f"for substituting x = {x} to show a pair of co-interior angles add to 180°, eg {ang['A']} + {ang['B']} = 180, with a statement such as co-interior angles add to 180° so AD is parallel to BC")),
          [f"Sum = 360: {cx}x + {k} = 360".replace("+ -", "− "), f"x = {x}", f"A = {ang['A']}, B = {ang['B']}, C = {ang['C']}, D = {ang['D']}", "A + B = 180 so AD ∥ BC: co-interior angles"],
          ["Using 180 for the angle sum", "Finding x but not showing a pair adds to 180", "Naming the wrong pair of parallel sides", "No reason given for parallel lines"], figures=fig, cw="Show that"))
    return out
U["Q07_U01"] = dict(type="angles (quadrilateral, co-interior, show that)", method="Use angle sum 360 to find x, then show a co-interior pair sums to 180.", profile={"x": "positive integer", "angles": "integers"}, gen=q07, orig="x = 25")

# Q08 scale drawing area
Q08P = ((4, 30, 24, 0), (2, 18, 18, 0), (10, 42, 120, 0))  # scale 1cm:k m, drawing area cm2, real QR m -> real PQ
def q08():
    out = []
    for k, area, qr, _ in Q08P:
        qrd = F(qr, k); pq = F(2*area, 1)/qrd*k
        assert qrd.denominator == 1 and pq.denominator == 1 and pq != 35 and pq != qr
        out.append(sh("new scale, area and length", f"[Triangle PQR with angle PQR = 90° is shown in a scale drawing]\n\nThe scale drawing has a scale of 1 cm to {k} m.\nThe area of triangle PQR on the scale drawing is {area} cm².\n\nThe real length of QR is {qr} m.\n\nWork out the real length of PQ.\n\n(Total for Question 8 is 3 marks)", f"{pq} m",
          ms(("P1", f"for a start to the process, eg {qr} ÷ {k} (= {qrd}) or {area} × {k}² (= {area*k*k})"), ("P1", f"for a complete process to find the length of PQ on the drawing or the real length, eg {area} = ½ × PQ × {qrd} or {area*k*k} = ½ × PQ × {qr}"), ("A1", f"cao {pq}")),
          [f"QR on drawing = {qr} ÷ {k} = {qrd} cm", f"PQ on drawing = 2 × {area} ÷ {qrd} = {fs(F(2*area)/qrd)} cm", f"Real PQ = {fs(F(2*area)/qrd)} × {k} = {pq} m"],
          ["Scaling the area by k instead of k²", "Forgetting the ½ in the triangle area", "Leaving the answer as a drawing length"]))
    return out
U["Q08_U01"] = dict(type="scale drawing (area and length)", method="Convert a real length to drawing length; use ½bh; scale back.", profile={"answer": "integer"}, gen=q08, orig="35")

# Q09 bounds from 2 s.f.
Q09P = ((F(46, 10), False), (F(81, 10), True), (F(29, 10), False))
def q09a():
    out = []
    for n, _ in Q09P:
        lb = n - F(5, 100); assert lb != F(725, 100)
        out.append(sh("new rounded value", f"A number, N, is rounded to 2 significant figures.\nThe result is {dec(n)}\n\n(a) Write down the least value N could be.\n\n(1)", dec(lb), ms(("B1", f"cao {dec(lb)}")), [f"Half of 0.1 below {dec(n)}"], [f"Subtracting the full place value: {dec(n - F(1, 10))}", f"Giving a value just above the bound, eg {dec(n - F(49, 1000))}"], cw="Write down"))
    return out
def q09b():
    out = []
    for n, flip in Q09P:
        ub = n + F(5, 100)
        if flip:
            claim = f"N must be less than {dec(ub)}"; ans = f"Yes, N is always less than the upper bound {dec(ub)} (N could be {dec(ub - F(1, 10000))}, but not {dec(ub)}, which would round to {dec(n + F(1, 10))})"
            crit = f"for Yes, with a reason, eg {dec(ub)} rounds to {dec(n + F(1, 10))} so N < {dec(ub)}"
        else:
            claim = f"N cannot be greater than {dec(ub - F(1, 1000))}"; ans = f"No, N could be greater than {dec(ub - F(1, 1000))}, eg {dec(ub - F(9, 10000))}, which still rounds to {dec(n)}"
            crit = f"for No, with an explanation, eg N could be {dec(ub - F(9, 10000))} (any value between {dec(ub - F(1, 1000))} and {dec(ub)})"
        out.append(sh("new value; " + ("claim correct (flipped)" if flip else "claim wrong"), f"A number, N, is rounded to 2 significant figures.\nThe result is {dec(n)}\n\nLeila says,\n\n\"{claim}\"\n\n(b) Is Leila correct?\nYou must give a reason for your answer.\n\n(1)", ans, ms(("C1", crit)),
          [f"Upper bound is {dec(ub)}", "N is less than the upper bound but can be as close to it as we like"], ["Thinking the upper bound ends in 9s", "Saying N can equal the upper bound"]))
    return out
U["Q09_U01"] = dict(type="bounds (2 s.f.)", method="Subtract half the place value.", profile={"answer": "decimal"}, gen=q09a, orig="7.25")
U["Q09_U02"] = dict(type="bounds (upper bound reasoning)", method="N < upper bound, any value up to it.", profile={"answer": "yes/no with reason"}, gen=q09b, orig="No")

# Q10 sin a = tan b, linear equation in x
Q10P = ((9, 2, 10, 1, 5), (11, 2, 12, 1, 4), (13, 2, 16, 1, 4))  # sin a = (p - qx)/h, tan b = (r + x)/s
def q10():
    out = []
    for p, q, h, r, s in Q10P:
        x = F(p*s - r*h, q*s + h); assert x > 0 and terminates(x) and not is_int(x) and x != F(5, 4) and 0 < p - q*x < h
        out.append(sh("new lengths", f"[Two right-angled triangles. In the first, the hypotenuse is {h} and the side opposite angle a is {p} − {q}x. In the second, the side opposite angle b is {r} + x and the side adjacent to angle b is {s}]\n\nAll lengths are measured in centimetres.\n\nGiven that\n\nsin a = tan b\n\nwork out the value of x.\n\n(Total for Question 10 is 3 marks)", dec(x),
          ms(("B1", f"for (sin a =) ({p} − {q}x)/{h} or (tan b =) ({r} + x)/{s}"), ("P1", f"for start of a process to solve ({p} − {q}x)/{h} = ({r} + x)/{s}, eg {s}({p} − {q}x) = {h}({r} + x)", "Must come from a correct equation"), ("A1", f"for {dec(x)} oe")),
          [f"sin a = ({p} − {q}x)/{h}", f"tan b = ({r} + x)/{s}", f"{s}({p} − {q}x) = {h}({r} + x)", f"x = {dec(x)}"], ["Using cos or the wrong side for sin a", "Using hypotenuse in tan b", "Expanding brackets incorrectly"],
          figures=[{"type": "right triangle", "angle": "a", "hypotenuse": str(h), "opposite": f"{p} − {q}x"}, {"type": "right triangle", "angle": "b", "opposite": f"{r} + x", "adjacent": str(s)}]))
    return out
U["Q10_U01"] = dict(type="trigonometry (form and solve an equation)", method="Write sin a and tan b as ratios, set equal, solve.", profile={"answer": "terminating decimal"}, gen=q10, orig="1.25")

# Q11 cumulative frequency
Q11P = (("times, t minutes, of 80 phone calls", "Time (t minutes)", "t", 10, (6, 18, 30, 17, 9), 27, "minutes", "longer than"),
        ("lengths, l cm, of 40 leaves", "Length (l cm)", "l", 5, (3, 9, 14, 10, 4), 16, "cm", "longer than"),
        ("weights, w kg, of 60 bags", "Weight (w kg)", "w", 2, (4, 13, 22, 14, 7), 5.4, "kg", "greater than"))
def q11cf(fr): return [sum(fr[:i + 1]) for i in range(len(fr))]
def q11interp(fr, w, target):
    xs = [0] + [w*(i + 1) for i in range(len(fr))]; ys = [0] + q11cf(fr)
    for i in range(len(fr)):
        if ys[i] <= target <= ys[i + 1]: return xs[i] + (target - ys[i])/(ys[i + 1] - ys[i])*w
def q11y(fr, w, x):
    xs = [0] + [w*(i + 1) for i in range(len(fr))]; ys = [0] + q11cf(fr); i = min(int(x // w), len(fr) - 1)
    return ys[i] + (x - xs[i])/w*(ys[i + 1] - ys[i])
def q11tab(lab, v, w, fr, cfh=False):
    rows = [f"{'0' if cfh else w*i} < {v} ≤ {w*(i + 1)}" for i in range(len(fr))]
    return rows
def q11ctx(c, part):
    what, lab, v, w, fr, thr, unit, cmp = c; n = sum(fr)
    rows = "\n".join(f"{r} | {f}" for r, f in zip(q11tab(lab, v, w, fr), fr))
    return f"The frequency table gives information about the {what}.\n\n{lab} | Frequency\n{rows}\n\n"
def q11a():
    out = []
    for c in Q11P:
        what, lab, v, w, fr, thr, unit, cmp = c; cf = q11cf(fr); assert cf != [7, 28, 43, 54, 60]
        rows = "\n".join(f"{r} | " for r in q11tab(lab, v, w, fr, True))
        out.append(sh("new data", q11ctx(c, "a") + f"(a) Complete the cumulative frequency table.\n\n{lab} | Cumulative frequency\n{rows}\n\n(1)", ", ".join(map(str, cf)), ms(("B1", "cao " + ", ".join(map(str, cf)))), ["Add the frequencies as you go"], ["Writing the frequencies again", "Adding wrongly so the last value is not the total"],
          figures=[{"type": "table", "columns": [lab, "Frequency"], "rows": [[r, f] for r, f in zip(q11tab(lab, v, w, fr), fr)]}]))
    return out
def q11b():
    out = []
    for c in Q11P:
        what, lab, v, w, fr, thr, unit, cmp = c; cf = q11cf(fr)
        pts = [(w*(i + 1), y) for i, y in enumerate(cf)]
        out.append(sh("new data", q11ctx(c, "b") + f"[The cumulative frequency table has been completed: {', '.join(map(str, cf))}]\n\n(b) On a grid with {lab} from 0 to {w*5} and cumulative frequency from 0 to {sum(fr)}, draw a cumulative frequency graph for your table.\n\n(2)", "Points plotted at " + ", ".join(f"({a}, {b})" for a, b in pts) + ", joined with a smooth curve or line segments",
          ms(("M1", "for 4 or 5 points plotted correctly from a cf table", "Ignore any histograms"), ("A1", "for a fully correct graph", "Accept a smooth curve or line segments"), ("SCB1", "if 4 or 5 points plotted not at the end but consistent within each interval and joined")),
          ["Plot at the upper end of each class", "Join the points"], ["Plotting at the midpoints", "Plotting frequencies instead of cumulative frequencies"]))
    return out
def q11c():
    out = []
    for c in Q11P:
        what, lab, v, w, fr, thr, unit, cmp = c; n = sum(fr); cf = q11cf(fr)
        lq = q11interp(fr, w, n/4); uq = q11interp(fr, w, 3*n/4); d = 0.075*w
        iqr = uq - lq; lo, hi = round(iqr - 2*d*0.7, 1), round(iqr + 2*d, 1)
        assert abs(iqr - 3.6) > 0.3 or w != 2
        out.append(sh("new data", q11ctx(c, "c") + f"[The cumulative frequency graph has been drawn, through the points (0, 0), " + ", ".join(f"({w*(i + 1)}, {y})" for i, y in enumerate(cf)) + f"]\n\n(c) Use your graph to find an estimate for the interquartile range.\n\n(2)", f"about {iqr:.1f} {unit} (accept {lo} to {hi})",
          ms(("M1", f"for at least one correct quartile, eg (UQ =) value in the range {uq - d:.1f} to {uq + d:.1f} or (LQ =) value in the range {lq - d:.1f} to {lq + d:.1f}, or ft their cf graph"), ("A1", f"for answer in the range {lo} to {hi}, or ft their cf graph")),
          [f"LQ at cf = {n/4:g}: about {lq:.1f}", f"UQ at cf = {3*n/4:g}: about {uq:.1f}", f"IQR = {uq:.1f} − {lq:.1f} ≈ {iqr:.1f}"], ["Reading at n/4 and 3n/4 on the wrong axis", "Using the range instead", "Giving one quartile only"]))
    return out
def q11d():
    out = []
    for c in Q11P:
        what, lab, v, w, fr, thr, unit, cmp = c; n = sum(fr); cf = q11cf(fr)
        y = q11y(fr, w, thr); ans = n - y; r0, r1 = math.floor(y), math.floor(y) + 3
        assert thr % w != 0
        out.append(sh("new data and threshold", q11ctx(c, "d") + f"[The cumulative frequency graph has been drawn, through the points (0, 0), " + ", ".join(f"({w*(i + 1)}, {yy})" for i, yy in enumerate(cf)) + f"]\n\n(d) Use your graph to find an estimate for the number of these {what.split(' of ')[1].split(' ', 1)[1]} with a {lab.split(' (')[0].lower()} {cmp} {thr:g} {unit}.\n\n(2)", f"about {round(ans)} (accept {n - r1} to {n - r0})",
          ms(("M1", f"for cf reading at {v} = {thr:g} in the range {r0} to {r1}, or ft their cf graph"), ("A1", f"for answer in the range {n - r1} to {n - r0}, or ft their cf graph")),
          [f"Read cf at {thr:g}: about {y:.0f}", f"{n} − {y:.0f} ≈ {round(ans)}"], ["Giving the cf reading without subtracting from the total", "Reading at the wrong value"]))
    return out
U["Q11_U01"] = dict(type="cumulative frequency (table)", method="Running totals.", profile={"answer": "integers"}, gen=q11a, orig="7, 28, 43, 54, 60")
U["Q11_U02"] = dict(type="cumulative frequency (graph)", method="Plot at upper class boundaries.", profile={"answer": "graph"}, gen=q11b, orig="cf graph")
U["Q11_U03"] = dict(type="cumulative frequency (IQR)", method="Read quartiles at n/4 and 3n/4.", profile={"answer": "1 d.p. estimate"}, gen=q11c, orig="3.4 to 4")
U["Q11_U04"] = dict(type="cumulative frequency (greater than)", method="Read cf, subtract from total.", profile={"answer": "integer estimate"}, gen=q11d, orig="7 to 10")

# Q12 inverse proportion to a square
Q12P = (("P", "r", F(5, 2), 6, 3), ("T", "n", F(9, 2), 4, 5), ("y", "x", F(3, 2), 12, 7))
def q12a():
    out = []
    for f, d, fv, dv, _ in Q12P:
        k = fv*dv*dv; assert is_int(k) and k != 224
        out.append(sh("new letters and values", f"{f} is inversely proportional to {d}²\n\n{f} = {dec(fv)} when {d} = {dv}\n\n(a) Find an equation for {f} in terms of {d}.\n\n(2)", f"{f} = {k}/{d}²",
          ms(("M1", f"for {dec(fv)} = k/{dv}² oe (k = {k})", "Accept use of ∝ for the M mark"), ("A1", f"for {f} = {k}/{d}² oe")),
          [f"{f} = k/{d}²", f"k = {dec(fv)} × {dv}² = {k}"], [f"Using {d} instead of {d}²", "Using direct proportion", f"Leaving k unfound"]))
    return out
def q12b():
    out = []
    for f, d, fv, dv, t in Q12P:
        k = fv*dv*dv; v = math.sqrt(k/t); a = s3(v); assert a != "4.73" and not a.endswith("0") and v != int(v)
        out.append(sh("new letters and values", f"{f} is inversely proportional to {d}²\n\n{f} = {dec(fv)} when {d} = {dv}\n\n(b) Find the positive value of {d} when {f} = {t}\nGive your answer correct to 3 significant figures.\n\n(2)", a,
          ms(("M1", f"for {t} = \"{k}\"/{d}² or {d}² = \"{k}\" ÷ {t}", f"or ft their value for k provided {f} = k/{d}² is used"), ("A1", "for answer in range {} to {}".format(*sorted([a, f"{math.floor(v*1000)/1000:.3f}"], key=float)))),
          [f"k = {k}", f"{d}² = {k} ÷ {t} = {fs(F(k)/t) if not is_int(F(k)/t) else F(k)/t}", f"{d} = {v:.4f}... = {a}"], ["Forgetting to square root", "Rounding k or the answer too early", "Not giving 3 s.f."]))
    return out
U["Q12_U01"] = dict(type="proportion (inverse square, find equation)", method="f = k/d², find k.", profile={"given f": "1 d.p. decimal", "given d": "integer", "k": "integer"}, gen=q12a, orig="f = 224/d²")
U["Q12_U02"] = dict(type="proportion (inverse square, find value)", method="Substitute, rearrange, square root, 3 s.f.", profile={"answer": "3 s.f. decimal"}, gen=q12b, orig="4.73")

# Q13 region from four inequalities
Q13P = ((3, -2, (1, 2), (2, 3, 12)), (1, -4, (3, 2), (1, 2, 4)), (2, -1, (2, 3), (4, 3, 12)))  # x<=X, y>=Y, y<=mx+c, ax+by<=e
def q13lines(X, Y, mc, abe):
    m, c = mc; a, b, e = abe
    return [(1, 0, X), (0, -1, -Y), (-m, 1, c), (a, b, e)]  # each as px + qy <= r
def q13verts(L):
    vs = []
    for i in range(4):
        for j in range(i + 1, 4):
            p1, q1, r1 = L[i]; p2, q2, r2 = L[j]; det = p1*q2 - p2*q1
            if det == 0: continue
            x = F(r1*q2 - r2*q1, det); y = F(p1*r2 - p2*r1, det)
            if all(p*x + q*y <= r for p, q, r in L) and (x, y) not in vs: vs.append((x, y))
    return vs
def q13():
    out = []
    for X, Y, mc, abe in Q13P:
        L = q13lines(X, Y, mc, abe); vs = q13verts(L); assert len(vs) == 4 and all(-6 <= v <= 6 for p in vs for v in p)
        for p, q, r in L: assert sum(1 for x, y in vs if p*x + q*y == r) == 2
        m, c = mc; a, b, e = abe
        ineq = f"x ≤ {X}    y ≥ {Y}    y ≤ {'' if m == 1 else m}x + {c}    {'' if a == 1 else a}x + {'' if b == 1 else b}y ≤ {e}".replace("-", "−")
        vt = ", ".join(f"({fs(x)}, {fs(y)})" for x, y in vs).replace("-", "−")
        out.append(sh("new boundaries", f"[A grid with x from −6 to 6 and y from −6 to 6]\n\nOn the grid, shade the region R that satisfies all the following inequalities.\n\n{ineq}\n\nLabel the region R.\n\n(Total for Question 13 is 3 marks)", f"The quadrilateral with vertices {vt}, labelled R",
          ms(("M1", f"for at least two correct boundaries, eg y = {Y} or x = {X} or y = {'' if m == 1 else m}x + {c} or {'' if a == 1 else a}x + {'' if b == 1 else b}y = {e}".replace("-", "−")), ("M1", "for the remaining two correct boundaries or a third correct boundary with shading correct with the inequalities for at least two correct boundaries"), ("C1", "for a correct region (R) clearly identified")),
          [f"Draw x = {X} and y = {Y}".replace("-", "−"), f"Draw y = {'' if m == 1 else m}x + {c} (gradient {m}, intercept {c})", f"Draw {'' if a == 1 else a}x + {'' if b == 1 else b}y = {e} using its intercepts", "Shade the region that satisfies all four"],
          ["Drawing y = k as a vertical line", "Shading the wrong side of a line", "Plotting ax + by = e with wrong intercepts", "Not labelling R"], figures=[{"type": "grid", "x": [-6, 6], "y": [-6, 6]}]))
    return out
U["Q13_U01"] = dict(type="inequalities (region)", method="Draw each boundary, pick the correct side, find the overlap.", profile={"boundaries": "integer coefficients", "signs": "x ≤ +, y ≥ −, y ≤ +ve line, ax+by ≤ e"}, gen=q13, orig="region R")

# Q14 velocity-time graph: tangent and trapezium rule.  v = c(a - t)^2
Q14P = ((F(1, 4), 12, 4, 6, 3), (F(1, 2), 8, 3, 6, 3), (F(1, 2), 10, 4, 6, 3))  # c, a, t for gradient, T for distance, strips
def q14v(c, a, t): return c*(a - t)**2
def q14fig(c, a):
    return [{"type": "velocity-time graph", "axes": {"t": [0, a], "v (m/s)": [0, int(q14v(c, a, 0))]}, "curve": "smooth decreasing curve", "points": [[t, dec(q14v(c, a, t))] for t in range(0, a + 1)]}]
def q14a():
    out = []
    for c, a, t0, T, n in Q14P:
        g = -2*c*(a - t0); assert g != F(-5, 2)
        lo, hi = float(g) - 0.4, float(g) + 0.4
        out.append(sh("new curve and time", f"[A velocity-time graph shows the velocity of a car, in metres per second, t seconds after it starts to slow down. It is a smooth curve through " + ", ".join(f"({t}, {dec(q14v(c, a, t))})" for t in range(0, a + 1)) + f"]\n\n(a) Calculate an estimate for the acceleration of the car when t = {t0}\nYou must show all your working.\n\n(3)", f"{dec(g)} m/s² (accept {hi:.1f} to {lo:.1f})".replace("-", "−"),
          ms(("M1", f"for drawing a tangent at t = {t0}", "No tangent drawn scores 0 marks"), ("M1", f"(dep on M1) for a complete method to find the gradient, eg vertical change ÷ horizontal change of the tangent at t = {t0}, or an answer in the range {-hi:.1f} to {-lo:.1f}"), ("A1", f"for answer in the range {hi:.1f} to {lo:.1f} dependent on tangent drawn".replace("-", "−"), "Accept answers in the form a/b where a and b are integers")),
          [f"Draw a tangent at t = {t0}", "Gradient = change in v ÷ change in t", f"About {dec(g)} (negative: slowing down)".replace("-", "−")], ["Using a chord between two points instead of a tangent", "Giving a positive value", "Reading v at t instead of gradient"], figures=q14fig(c, a)))
    return out
def q14b():
    out = []
    for c, a, t0, T, n in Q14P:
        h = F(T, n); vs = [q14v(c, a, h*i) for i in range(n + 1)]
        trap = h/2*(vs[0] + vs[-1] + 2*sum(vs[1:-1])); mid = sum(h*q14v(c, a, h*(i + F(1, 2))) for i in range(n))
        assert trap != 79 and is_int(h)
        acc = dec(trap) + (f" or {dec(mid)}" if mid != trap else "")
        traps = " + ".join(f"½ × {h} × ({dec(vs[i])} + {dec(vs[i + 1])})" for i in range(n))
        out.append(sh("new curve and interval", f"[A velocity-time graph shows the velocity of a car, in metres per second, t seconds after it starts to slow down. It is a smooth curve through " + ", ".join(f"({t}, {dec(q14v(c, a, t))})" for t in range(0, a + 1)) + f"]\n\n(b) Work out an estimate for the distance the car travels in the first {T} seconds after it starts to slow down.\nUse {n} strips of equal width.\n\n(3)", f"{dec(trap)} m",
          ms(("M1", f"for a method to find the area of at least 1 trapezium under the curve, eg ½ × {h} × ({dec(vs[0])} + {dec(vs[1])}) (= {dec(h/2*(vs[0] + vs[1]))})", "or for at least 1 rectangle with heights at the midpoint", "Allow consistent use of incorrect width for both M marks"), ("M1", f"for a complete method, eg {traps}", "Allow 1 error in y values used"), ("A1", f"for {acc}", f"Allow {dec(mid)} only if it comes from the rectangle/midpoint method" if mid != trap else "")),
          [f"Strip width = {T} ÷ {n} = {h}", "Velocities: " + ", ".join(dec(v) for v in vs), f"Sum of trapezia = {dec(trap)}"], ["Using the wrong number of strips", "Using width 1", "Adding velocities without multiplying by width"], figures=q14fig(c, a)))
    return out
U["Q14_U01"] = dict(type="graphs (gradient of a curve, acceleration)", method="Draw a tangent, find its gradient.", profile={"answer": "negative decimal"}, gen=q14a, orig="−2.5")
U["Q14_U02"] = dict(type="graphs (area under a curve, distance)", method="Split into equal strips, sum trapezia.", profile={"answer": "integer"}, gen=q14b, orig="79")

# Q15 rationalise 1/(b√a + c), a prime
Q15P = ((1, 3), (1, 2), (2, 1))
def q15():
    out = []
    for b, c in Q15P:
        r = f"{'' if b == 1 else b}√a"
        num = f"{r} − {c}"; den = f"{'' if b == 1 else b*b}a − {c*c}"
        assert (b, c) != (1, 1)
        out.append(sh("new denominator", f"Given that a is a prime number, rationalise the denominator of 1/({r} + {c})\n\nGive your answer in its simplest form.\n\n(Total for Question 15 is 2 marks)", f"({num})/({den})",
          ms(("M1", f"for a correct method to rationalise the denominator, eg 1/({r} + {c}) × ({r} − {c})/({r} − {c}) or × ({c} − {r})/({c} − {r})", "Condone use of a prime number in place of a for the M1"), ("A1", f"for ({num})/({den}) or ({c} − {r})/({c*c} − {'' if b == 1 else b*b}a)", "Do not ISW")),
          [f"Multiply top and bottom by {r} − {c}", f"Denominator: ({r})² − {c}² = {den}"], ["Multiplying by √a only", f"Getting {('' if b == 1 else b*b)}a + {c*c} in the denominator", f"Writing {'' if b == 1 else b}a instead of {'' if b == 1 else b*b}a" if b != 1 else "Writing √a² as a² "]))
    return out
U["Q15_U01"] = dict(type="surds (rationalise, algebraic)", method="Multiply by the conjugate.", profile={"answer": "algebraic surd fraction"}, gen=q15, orig="(√a − 1)/(a − 1)")

# Q16 quadratic inequality < 0
Q16P = ((3, 2, 4), (5, 4, 2), (2, 5, 3))  # (px - q)(x + r) < 0
def q16():
    out = []
    for p, q, r in Q16P:
        lo, hi = -r, F(q, p); assert lo < hi and (lo, hi) != (-5, F(3, 4))
        out.append(sh("new brackets", f"Solve ({p}x − {q})(x + {r}) < 0\n\n(Total for Question 16 is 2 marks)", f"−{r} < x < {fs(hi)}",
          ms(("M1", f"for critical values −{r} and {fs(hi)} oe"), ("A1", f"−{r} < x < {fs(hi)} oe", f"Could be written as two separate expressions, eg x > −{r} and x < {fs(hi)} oe")),
          [f"Critical values x = {fs(hi)} and x = −{r}", "Sketch: ∪-shaped, below the axis between the roots", f"−{r} < x < {fs(hi)}"], [f"Giving x < −{r} or x > {fs(hi)} (outside the roots)", f"Critical value {r} instead of −{r}", "Using ≤ instead of <"]))
    return out
U["Q16_U01"] = dict(type="inequalities (quadratic)", method="Find critical values, sketch, choose the region between.", profile={"answer": "−integer < x < fraction"}, gen=q16, orig="−5 < x < 3/4")

# Q17 similar solids: ratio of heights from masses and surface areas
Q17P = ((27, 64, 196, 49), (8, 64, 225, 25), (343, 216, 100, 36))  # mass L, mass M, SA M, SA P
def q17():
    out = []
    for mL, mM, aM, aP in Q17P:
        l, m = round(mL ** (1/3)), round(mM ** (1/3)); p2, q2 = math.isqrt(aM), math.isqrt(aP)
        assert l**3 == mL and m**3 == mM and p2*p2 == aM and q2*q2 == aP
        g1 = math.gcd(l, m); l1, m1 = l//g1, m//g1; g2 = math.gcd(p2, q2); m2, p3 = p2//g2, q2//g2
        L = math.lcm(m1, m2); r = (l1*L//m1, L, p3*L//m2); g = math.gcd(*r); r = tuple(x//g for x in r)
        assert r != (12, 15, 5) and len(set(r)) == 3
        rs = " : ".join(map(str, r))
        out.append(sh("new masses and areas", f"[Three similar solid cylinders L, M and P]\n\nL, M and P are three similar solid cylinders made from the same material.\n\nL has a mass of {mL} g\nM has a mass of {mM} g\n\nM has a total surface area of {aM} cm²\nP has a total surface area of {aP} cm²\n\nWork out\n\nheight of cylinder L : height of cylinder M : height of cylinder P\n\n(Total for Question 17 is 4 marks)", rs,
          ms(("P1", f"for process to find ratio of heights of L and M, eg ∛{mL} : ∛{mM} (= {l1} : {m1}) oe", "Condone not written as a ratio as long as clear"), ("P1", f"for process to find ratio of heights of M and P, eg √{aM} : √{aP} (= {m2} : {p3}) oe"), ("P1", f"(dep on P2) for process to find ratio of heights of all 3, eg \"{l1} : {m1}\" × {L//m1} and \"{m2} : {p3}\" × {L//m2}"), ("A1", f"for {rs} oe", "Can ISW incorrect simplification of a correct ratio")),
          [f"Mass ratio is the cube of the length ratio: L : M = {l1} : {m1}", f"Area ratio is the square of the length ratio: M : P = {m2} : {p3}", f"Make M the same in both: {rs}"], ["Using the mass ratio as the length ratio", "Square-rooting the masses", "Not matching the M parts before combining"]))
    return out
U["Q17_U01"] = dict(type="similarity (length, area, volume ratios)", method="Cube root the mass ratio, square root the area ratio, combine.", profile={"answer": "3-part integer ratio"}, gen=q17, orig="12 : 15 : 5")

# Q18 probability without replacement: more of colour B than colour A left
Q18P = (("Sam", "red", "blue", "white", 5, 4), ("Priya", "green", "orange", "black", 6, 5), ("Ali", "blue", "yellow", "red", 3, 2))
def q18():
    from itertools import permutations
    out = []
    for nm, cA, cB, cC, a, b in Q18P:
        bag = [cA]*a + [cB]*b + [cC]; n = len(bag); tot = F(0); cases = {}
        for p in permutations(range(n), 3):
            d = [bag[i] for i in p]
            if b - d.count(cB) > a - d.count(cA):
                tot += F(1, n*(n - 1)*(n - 2)); cases[tuple(d)] = 1
        assert tot != F(5, 28) and len(cases) == 4
        def pr(seq):
            left = {cA: a, cB: b, cC: 1}; num = []; dd = []
            for k, s in enumerate(seq): num.append(left[s]); dd.append(n - k); left[s] -= 1
            return " × ".join(f"{x}/{y}" for x, y in zip(num, dd)), F(math.prod(num), math.prod(dd))
        L = {s: pr(s) for s in cases}; AAA = (cA,)*3
        others = [s for s in cases if s != AAA]
        full = " + ".join(f"({L[s][0]})" for s in others + [AAA])
        out.append(sh("new counts and colours", f"There are only {a} {cA} counters, {b} {cB} counters and 1 {cC} counter in a bag.\n\n{nm} takes at random three counters from the bag.\n\nWork out the probability that there are now more {cB} counters than {cA} counters in the bag.\nYou must show all your working.\n\n(Total for Question 18 is 5 marks)", fs(tot),
          ms(("P1", f"for a correct probability for 2nd or 3rd counter, eg {a - 1}/{n - 1} or {a - 2}/{n - 2}"), ("P1", f"for a correct product for 2 {cA} and 1 {cC}, eg {L[others[0]][0]} (= {fs(L[others[0]][1])})"), ("P1", f"for a correct product for 3 {cA}, eg {L[AAA][0]} (= {fs(L[AAA][1])})"), ("P1", f"for a complete process, eg {full}"), ("A1", f"for {fs(tot)} oe", "Accept equivalent fractions, decimals or percentages")),
          [f"More {cB} than {cA} left means at least 2 more {cA} taken than {cB}: {cA}{cA}{cA} or two {cA} and the {cC}", f"P(3 {cA}) = {L[AAA][0]} = {fs(L[AAA][1])}", f"P(2 {cA}, 1 {cC}) = 3 × {fs(L[others[0]][1])}", f"Total = {fs(tot)}"], ["Replacing counters (with replacement)", f"Only counting one order of 2 {cA} and 1 {cC}", f"Missing the {cA}{cA}{cA} case", "Counting cases where they become equal"]))
    return out
U["Q18_U01"] = dict(type="probability (without replacement, combined events)", method="Find the outcomes that meet the condition; multiply along, add the orders.", profile={"answer": "fraction"}, gen=q18, orig="5/28")

# Q19 vectors in OACB with AC = kb
Q19P = ((F(2, 3), "OM : MA = 2 : 1", F(1, 3), (1, 2)), (F(1, 2), "M is the midpoint of OA", F(1, 2), (1, 1)), (F(3, 4), "OM : MA = 3 : 1", F(2, 5), (2, 3)))
def q19fmt(ca, cb0, cbk):
    D = math.lcm(ca.denominator, cb0.denominator, cbk.denominator); A, B, K = ca*D, cb0*D, cbk*D
    parts = []
    if K: parts.append(f"{'' if K == 1 else K}kb")
    if B: parts.append(f"{'' if abs(B) == 1 else abs(B)}b" if not parts else f"{'+' if B > 0 else '−'} {'' if abs(B) == 1 else abs(B)}b")
    if A: parts.append(("" if A > 0 else "−") + f"{'' if abs(A) == 1 else abs(A)}a" if not parts else f"{'+' if A > 0 else '−'} {'' if abs(A) == 1 else abs(A)}a")
    inner = " ".join(parts)
    return inner if D == 1 else f"1/{D} ({inner})"
def q19coef(m, n): return (-m + n, 1 - n, n)  # MN = -m a + b + n(a + (k-1) b)
def q19stem(mt, rt):
    return f"[Quadrilateral OACB, with OA and BC the slanted sides, M on OA and N on BC]\n\n{mt}.\nN is the point on BC such that BN : NC = {rt[0]} : {rt[1]}\n\nOA = a    OB = b    AC = kb where k is a positive integer.\n\n"
def q19a():
    out = []
    for m, mt, n, rt in Q19P:
        ca, cb0, cbk = q19coef(m, n); ans = q19fmt(ca, cb0, cbk); assert ans != "1/18 (8kb + 10b − a)"
        out.append(sh("new ratios", q19stem(mt, rt) + "(a) Express MN in terms of k, a and b.\nGive your answer in its simplest form.\n\n(4)", ans,
          ms(("P1", "for a correct expression for CB or BC, eg BC = −b + a + kb"), ("P1", f"for a correct expression for BN or NC, eg BN = {fs(n)}(−b + a + kb)", "This mark implies the previous one"), ("P1", f"for a correct unsimplified expression for MN, eg −{fs(m)}a + b + {fs(n)}(−b + a + kb) oe"), ("A1", f"for {ans} oe", "Must have a maximum of 3 vector terms, a, b and kb")),
          ["BC = −b + a + kb", f"BN = {fs(n)} BC", f"MN = MO + OB + BN = −{fs(m)}a + b + {fs(n)}(a + kb − b)", f"= {ans}"], ["Using BN = n/(total) of the wrong side", "Sign errors going against a vector", "Not collecting like terms"]))
    return out
def q19b():
    out = []
    for m, mt, n, rt in Q19P:
        ca, cb0, cbk = q19coef(m, n); ans = q19fmt(ca, cb0, cbk); par = ca == 0
        out.append(sh("new ratios; " + ("parallel (flipped)" if par else "not parallel"), q19stem(mt, rt) + f"[From part (a), MN = {ans}]\n\n(b) Is MN parallel to OB?\nGive a reason for your answer.\n\n(1)", (f"Yes, MN = {ans} is a multiple of b (no a term)" if par else f"No, MN = {ans} is not a multiple of b (it has an a term)"),
          ms(("C1", ("Yes with supporting reason ft (a), eg MN is a multiple of b" if par else "No with supporting reason ft (a), eg MN is not a multiple of b, or OB has no a"), "Not acceptable: 'they share the same multiples'")),
          ["OB = b", "Parallel only if MN is a multiple of b"], ["Saying Yes because both contain b", "No reason given"]))
    return out
U["Q19_U01"] = dict(type="vectors (express a path)", method="Route through known vectors; use ratios on a line.", profile={"answer": "fractional coefficients in k, a, b"}, gen=q19a, orig="1/18 (8kb + 10b − a)")
U["Q19_U02"] = dict(type="vectors (parallel)", method="Parallel to b means a scalar multiple of b.", profile={"answer": "yes/no with reason"}, gen=q19b, orig="No")

# Q20 turning point by completing the square
Q20P = ((3, -12, 5), (2, -8, 3), (4, -24, 13))
def q20():
    out = []
    for a, b, c in Q20P:
        h = F(-b, 2*a); k = c - a*h*h; assert is_int(h) and is_int(k) and (h, k) != (3, -11) and k < 0 < h
        out.append(sh("new quadratic", f"The curve C has equation y = {a}x² − {-b}x + {c}\n\nFind the coordinates of the turning point on C.\n\n(Total for Question 20 is 3 marks)", f"({h}, −{-k})",
          ms(("P1", f"for start of a process to complete the square, eg {a}(x² − {-b//a}x)... or (x − {h})²... or an x coordinate of {h}"), ("P1", f"for completing the square (y =) {a}(x − {h})² − {-k} or substitutes their value of x into the equation to find y"), ("A1", "cao")),
          [f"Factor {a}: {a}(x² − {-b//a}x) + {c}", f"{a}((x − {h})² − {h*h}) + {c}", f"= {a}(x − {h})² − {-k}", f"Turning point ({h}, −{-k})"], [f"Forgetting to multiply {h*h} by {a}", "Sign error on the x coordinate", "Giving only one coordinate"]))
    return out
U["Q20_U01"] = dict(type="quadratics (turning point, completing the square)", method="Complete the square with a leading coefficient.", profile={"answer": "(positive integer, negative integer)"}, gen=q20, orig="(3, −11)")

# Q21 graph transformation y = g(-x) + c
Q21P = (((2, -1), 1), ((-1, -3), 3), ((3, -5), 4))  # vertex of g (points vertex ±2 are 3 higher), c
def q21():
    out = []
    for (vx, vy), c in Q21P:
        pts = [(vx - 2, vy + 3), (vx, vy), (vx + 2, vy + 3)]; new = sorted((-x, y + c) for x, y in pts)
        assert all(-6 <= v <= 6 for p in pts + new for v in p) and c != 2
        f = lambda P: ", ".join(f"({x}, {y})" for x, y in P).replace("-", "−")
        out.append(sh("new curve and translation", f"[The graph of y = g(x) is shown on a grid from −6 to 6 on both axes. It is a ∪-shaped curve through {f(pts)}, with its lowest point at ({vx}, {vy})]\n\nOn the grid, draw the graph of y = g(−x) + {c}\n\n(Total for Question 21 is 2 marks)".replace("-", "−").replace("∪−", "∪-"), f"∪-shaped curve through {f(new)}, lowest point ({-vx}, {vy + c})".replace("-", "−").replace("∪−", "∪-"),
          ms(("C2", "for a fully correct transformation"), ("(C1", f"for a correct translation of g(x) of {c} units in the positive y-direction or a correct reflection of g(x) in the y-axis, or for at least 2 of the points {f(pts)} transformed to the correct final position, eg {f(new)})")),
          ["g(−x): reflect in the y-axis", f"+ {c}: move up {c}", f"Lowest point ({-vx}, {vy + c})".replace("-", "−")], ["Reflecting in the x-axis instead", "Translating horizontally", "Doing only one of the two transformations"], figures=[{"type": "graph", "curve": "y = g(x)", "points": [list(p) for p in pts], "grid": [-6, 6]}]))
    return out
U["Q21_U01"] = dict(type="graphs (transformations)", method="g(−x) reflects in the y-axis; +c translates up.", profile={"answer": "graph"}, gen=q21, orig="curve through (1, 3), (−1, 0), (−3, 3)")

# Q22 tangents from an external point: congruence proof (different conclusion from the same congruence)
Q22P = (("C", "D", "Q", "angle OQC = angle OQD", "OQ bisects angle CQD"), ("E", "F", "T", "angle EOT = angle FOT", "angle EOT = angle FOT"), ("A", "B", "P", "triangles OAP and OBP are congruent", "triangles OAP and OBP are congruent"))
def q22():
    out = []
    for X, Y, Pn, concl, prove in Q22P:
        assert prove != "AP = BP"
        out.append(sh("new labels and conclusion", f"[A circle with centre O. Two tangents from the point {Pn} touch the circle at {X} and {Y}]\n\n{X} and {Y} are points on a circle, centre O.\n\n{Pn}{X} and {Pn}{Y} are tangents to the circle.\n\nProve that {prove}\n\n(Total for Question 22 is 4 marks)", f"Angle O{X}{Pn} = angle O{Y}{Pn} = 90° (radius and tangent); O{X} = O{Y} (radii); O{Pn} is common; so triangles O{X}{Pn} and O{Y}{Pn} are congruent (RHS)" + ("" if "congruent" in prove else f", so {concl.replace('angle OQC = angle OQD', 'angle OQC = angle OQD, so OQ bisects angle CQD')} (corresponding angles of congruent triangles)"),
          ms(("C1", f"for angle O{X}{Pn} = angle O{Y}{Pn} = 90, angle between radius and tangent is 90°", "May be seen as 2 separate diagrams"), ("C1", f"for O{X} = O{Y} both radii", "All reasons given must be clearly linked to the appropriate statement"), ("C1", f"O{Pn} is common", "Underlined words need to be shown"), ("C1", f"(dep on C3) for a complete proof with all reasons given, eg triangles O{X}{Pn} and O{Y}{Pn} are congruent RHS" + ("" if "congruent" in prove else f" so {concl}"))),
          ["Radius ⟂ tangent: two right angles", "Equal radii", "Common hypotenuse", "RHS congruence", "Corresponding parts equal"], ["Missing reasons", "Using SAS without the included angle", "Assuming the result"], cw="Prove"))
    return out
U["Q22_U01"] = dict(type="circle theorems (proof with congruence)", method="Radius ⟂ tangent, equal radii, common side, RHS.", profile={"answer": "proof"}, gen=q22, orig="Proof that AP = BP")

# Examiner report (1MA1 2H June 2024) common errors, added in front of each shadow's own list
ER = {
 "Q01_U01": ["Working as if finding the hypotenuse (adding the squares) (examiner report)", "Squaring and subtracting but not square rooting (examiner report)"],
 "Q02_U01": ["Listing the prime factors instead of writing them as a product (examiner report)", "Ending a factor-tree branch on a composite number (examiner report)"],
 "Q02_U02": ["Giving the HCF instead of the LCM (examiner report)", "Multiplying the two numbers together (examiner report)"],
 "Q03_U01": ["Using the distractor number in the formula (examiner report)"],
 "Q04_U01": ["Rounding or truncating the probability too early (examiner report)", "Not clearly identifying the final value (examiner report)"],
 "Q05_U01": ["Substituting negative values of x wrongly (examiner report)"],
 "Q05_U02": ["Joining with line segments, or a flat bottom (examiner report)"],
 "Q05_U03": ["Writing the solutions as coordinates (examiner report)"],
 "Q06_U01": ["Taking the fraction or percentage of the wrong person's amount (examiner report)", "Losing track of which value belongs to which person (examiner report)", "Correct answer with no working scores 0 (examiner report)"],
 "Q07_U01": ["Saying the angles sum to 360 so it is a trapezium (examiner report)", "Setting opposite angles to sum to 180 (examiner report)"],
 "Q08_U01": ["Multiplying the area by the length scale factor instead of its square (examiner report)"],
 "Q09_U02": ["Poorly worded or self-contradicting explanations (examiner report)"],
 "Q10_U01": ["Clearing only one denominator, eg multiplying both sides by the second denominator only (examiner report)"],
 "Q11_U02": ["Plotting at midpoints instead of upper class boundaries, or not joining the points (examiner report)"],
 "Q11_U03": ["Reading off at the wrong cumulative frequencies (not n/4 and 3n/4) (examiner report)"],
 "Q11_U04": ["Reading the graph correctly but not subtracting from the total (examiner report)"],
 "Q12_U01": ["Using f = kd² (direct) instead of f = k/d² (examiner report)", "Finding k but not writing the equation (examiner report)"],
 "Q12_U02": ["Using an equation not of the form f = k/d² (examiner report)"],
 "Q14_U01": ["Missing the negative sign (examiner report)", "Reading values at t and multiplying or dividing them, with no tangent (examiner report)"],
 "Q14_U02": ["Finding the area under the tangent, or misreading the scale (examiner report)"],
 "Q15_U01": ["Multiplying by the same bracket (with +) instead of the conjugate (examiner report)", "Simplifying a correct answer further and wrongly (examiner report)"],
 "Q16_U01": ["Critical values with the wrong signs (examiner report)", "Writing the answer with = or the wrong inequality symbol (examiner report)", "Expanding the brackets first (examiner report)"],
 "Q17_U01": ["Finding both length ratios but not combining them through M (examiner report)"],
 "Q18_U01": ["Missing one or more of the orders of the combined outcome (examiner report)", "Multiplying instead of adding the probabilities of different outcomes (examiner report)"],
 "Q19_U01": ["Applying the ratio from the wrong end of the line (examiner report)", "Errors simplifying fractions and negatives (examiner report)"],
 "Q19_U02": ["Understanding the point but not stating it clearly (examiner report)"],
 "Q20_U01": ["Finding the (x − h)² term but not completing the process (examiner report)", "Correct values with the wrong signs (examiner report)"],
 "Q21_U01": ["Reflecting in the x-axis instead of the y-axis (examiner report)", "Moving only the turning point correctly (examiner report)"],
 "Q22_U01": ["Stating facts without their reasons (examiner report)", "Claiming OP bisects the angle with no justification (examiner report)", "Writing 'isosceles' rather than 'isosceles triangle' (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

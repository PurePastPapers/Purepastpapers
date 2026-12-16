"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2023 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2023_JUNE_1H"
U = {}; SKIP = {}
def mixed(x):
    x = F(x); w = x.numerator // x.denominator; r = x - w
    return str(w) if r == 0 else (f"{w} {fs(r)}" if w else fs(r))
def M(s): return s.replace("-", "−")

# Q01 decimal division
def q01():
    out = []
    for a, b in ((F(738, 100), F(15, 100)), (F(987, 100), F(35, 100)), (F(804, 100), F(24, 100))):
        q = a/b; assert not is_int(q) and terminates(q) and q != F(564, 10)
        out.append(sh("new numbers", f"Work out {dec(a)} ÷ {dec(b)}\n\n(Total for Question 1 is 3 marks)", dec(q),
          ms(("M1", f"for a start to a method, eg {int(a*100)} ÷ {int(b*100)} or {dec(a*10)} ÷ {dec(b*10)}, that leads to {dec(q)[0]} as the first digit, or a complete method with no more than one arithmetic error"), ("A1", f"for digits {dec(q).replace('.', '')} identified"), ("A1", "(ft) dep on M1 for correct placement of the decimal point into their final answer", f"An answer of {mixed(q)} gets 3 marks")),
          [f"Multiply both by 100: {int(a*100)} ÷ {int(b*100)}", f"= {dec(q)}"], ["Misplacing the decimal point", "Scaling only one number", "Arithmetic slips in the division"]))
    return out
U["Q01_U01"] = dict(type="number (decimal division)", method="Scale divisor to an integer.", profile={"answer": "1 d.p. decimal"}, gen=q01, orig="56.4")

# Q02 mixed numbers (borrow)
def q02():
    out = []
    for a, b in ((F(32, 5), F(15, 4)), (F(49, 6), F(14, 3)), (F(37, 4), F(23, 6))):
        r = a - b; assert (a - int(a)) < (b - int(b)) and not is_int(r) and r != F(39, 8)
        out.append(sh("new mixed numbers", f"Work out {mixed(a)} − {mixed(b)}\nGive your answer as a mixed number.\n\n(Total for Question 2 is 3 marks)", mixed(r),
          ms(("M2", f"for a complete method, eg {int(a)} − {int(b)} + {fs(a - int(a))} − {fs(b - int(b))} with a common denominator, or {fs(a)} − {fs(b)} = {fs(r)}, with no more than one error"), ("(M1", f"for two fractions with a correct common denominator, or both converted to improper fractions, eg {fs(a)} and {fs(b)}"), ("A1", f"for {mixed(r)} oe", "Must be a mixed number")),
          [f"{fs(a)} − {fs(b)}", "Common denominator", f"= {fs(r)} = {mixed(r)}"], ["Not borrowing when the second fraction is bigger", "Errors converting to improper fractions", "Leaving the answer improper"]))
    return out
U["Q02_U01"] = dict(type="fractions (subtract mixed numbers)", method="Improper fractions or borrow.", profile={"answer": "mixed number"}, gen=q02, orig="4 7/8")

# Q03 cube volume from surface area
def q03():
    out = []
    for S in (216, 294, 486):
        f = S//6; s = math.isqrt(f); V = s**3; assert s*s == f and V != 125
        out.append(sh("new area", f"A cube has a total surface area of {S} cm²\n\nWork out the volume of the cube.\n\n(Total for Question 3 is 4 marks)", f"{V} cm³",
          ms(("P1", f"for process to find the area of one face, eg {S} ÷ 6 (= {f}) or 6x² = {S}"), ("P1", f"for process to find the side length, eg √{f} (= {s})"), ("P1", f"for a complete process to find the volume, eg {s} × {s} × {s}"), ("A1", "cao")),
          [f"One face: {S} ÷ 6 = {f}", f"Side = √{f} = {s}", f"Volume = {s}³ = {V}"], ["Dividing by 4 or 2 instead of square rooting", "Dividing the area by 6 and cubing that"]))
    return out
U["Q03_U01"] = dict(type="mensuration (cube from surface area)", method="÷ 6, √, cube.", profile={"answer": "cube number"}, gen=q03, orig="125")

# Q04 frequency polygon
Q04P = (("lengths of 50 worms", "Length (L cm)", "L", 0, 4, (6, 11, 18, 10, 5)), ("times of 80 journeys", "Time (t minutes)", "t", 10, 10, (7, 19, 28, 18, 8)), ("heights of 40 seedlings", "Height (h cm)", "h", 0, 6, (3, 9, 14, 10, 4)))
def q04():
    out = []
    for what, col, v, st, w, fr in Q04P:
        cls = [(st + i*w, st + (i + 1)*w) for i in range(5)]; mids = [F(a + b, 2) for a, b in cls]; pts = [f"({dec(m)}, {f})" for m, f in zip(mids, fr)]
        out.append(sh("new data", f"The table shows information about the {what}.\n\n" + "\n".join(f"{a} ≤ {v} < {b}: {f}" for (a, b), f in zip(cls, fr)) + "\n\nDraw a frequency polygon for this information.\n\n(Total for Question 4 is 2 marks)", f"Points at {', '.join(pts)} joined with straight line segments",
          ms(("B2", "for a fully correct frequency polygon with points plotted at the midpoints", "Joining must be with line segments; ignore any histogram"), ("(B1", "for all points plotted correctly but not joined with line segments, or points at correct heights not at midpoints but consistent within intervals and joined, or one point incorrect, or first and last points joined directly")),
          [f"Midpoints {', '.join(dec(m) for m in mids)}", f"Plot {', '.join(pts)}", "Join with straight lines"], ["Plotting at the ends of the intervals", "Joining with a curve or not joining", "Closing the polygon"],
          figures=[{"type": "table", "columns": [col, "Frequency"], "rows": [[f"{a} ≤ {v} < {b}", str(f)] for (a, b), f in zip(cls, fr)]}, {"type": "grid", "x_range": [st, st + 5*w], "y_range": [0, (max(fr)//10 + 1)*10]}]))
    return out
U["Q04_U01"] = dict(type="statistics (frequency polygon)", method="Midpoints, join with segments.", profile={"answer": "points"}, gen=q04, orig="(2.5, 8) … (22.5, 4)")

# Q05 Venn
Q05P = ((12, "even numbers", lambda n: n % 2 == 0, "multiples of 3", lambda n: n % 3 == 0), (15, "prime numbers", lambda n: n in (2, 3, 5, 7, 11, 13), "odd numbers", lambda n: n % 2 == 1), (20, "factors of 20", lambda n: 20 % n == 0, "square numbers", lambda n: math.isqrt(n)**2 == n))
def q05parts(N, fa, fb):
    E = range(1, N + 1)
    return ([n for n in E if fa(n) and not fb(n)], [n for n in E if fa(n) and fb(n)], [n for n in E if fb(n) and not fa(n)], [n for n in E if not fa(n) and not fb(n)])
def q05a():
    out = []
    for N, an, fa, bn, fb in Q05P:
        a, ab, b, o = q05parts(N, fa, fb)
        out.append(sh("new sets", f"ℰ = {{whole numbers from 1 to {N}}}\nA = {{{an}}}\nB = {{{bn}}}\n\n(a) Complete the Venn diagram for this information.\n[Empty Venn diagram with circles A and B inside a rectangle ℰ]\n\n(3)", f"A only: {', '.join(map(str, a))}; A and B: {', '.join(map(str, ab))}; B only: {', '.join(map(str, b))}; outside: {', '.join(map(str, o))}",
          ms(("B3", "for a fully correct Venn diagram"), ("(B2", "for two or three of the four regions correct"), ("(B1", "for just one of the four regions correct")),
          [f"List A and B from 1 to {N}", "Put numbers in both into the overlap", "Numbers in neither go outside the circles"], ["Missing 1 (1 is a square number, and is not prime)" if N != 12 else "Putting 12 or 6 in only one circle", "Leaving out numbers in neither set"], figures=[{"type": "venn", "regions": {}}]))
    return out
def q05b():
    out = []
    for N, an, fa, bn, fb in Q05P:
        a, ab, b, o = q05parts(N, fa, fb); nb = N - len(ab) - len(b); p = F(nb, N)
        out.append(sh("new sets", f"[ℰ = whole numbers from 1 to {N}, A = {{{an}}}, B = {{{bn}}}]\n\nA number is chosen at random from the universal set ℰ\n\n(b) Find the probability that this number is in the set B′\n\n(2)", f"{nb}/{N}" + (f" = {fs(p)}" if p.denominator != N else ""),
          ms(("M1", f"(ft diagram) for a/{N} where 0 < a < {N}, or 1 − {N - nb}/{N}"), ("A1", f"(ft diagram) for {nb}/{N} oe")),
          [f"B has {N - nb} numbers", f"B′ has {N} − {N - nb} = {nb}", f"P = {nb}/{N}"], ["Giving P(B) instead of P(B′)", "Counting only the A-only region"]))
    return out
U["Q05_U01"] = dict(type="sets (complete a Venn diagram)", method="Sort each element.", profile={"answer": "regions"}, gen=q05a, orig="3,5,7 | 1,9 | 4 | 2,6,8,10")
U["Q05_U02"] = dict(type="sets (probability of a complement)", method="Count outside B.", profile={"answer": "fraction"}, gen=q05b, orig="7/10")

# Q06 scatter (describe; estimate x from y)
OFF = (0.6, -0.4, 0.3, -0.7, 0.5, -0.2, 0.8, -0.5, 0.1, -0.3, 0.6, -0.6, 0.2, 0.4, -0.1)
Q06P = (dict(ctx="ages and heights of some young trees", xl="Age (years)", yl="Height (m)", xs=(1, 1.5, 2, 2.5, 3, 4, 4.5, 5, 6, 6.5, 7, 8, 8.5, 9, 10), m=0.5, c=1, sc=0.6, rel="as age increases, height increases", ask=3.5, unit="years", tol=1, item="tree", ywhat="height", yu="m"),
        dict(ctx="ages and values of some used cars", xl="Age (years)", yl="Value (£1000s)", xs=(1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 5.5, 6, 7, 7.5, 8, 9, 10), m=-1.5, c=18, sc=1.2, rel="as age increases, value decreases", ask=9, unit="years", tol=1, item="car", ywhat="value", yu="thousand pounds"),
        dict(ctx="hours of revision and test marks of some students", xl="Revision (hours)", yl="Mark", xs=(2, 3, 4, 5, 5.5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15), m=4, c=20, sc=3, rel="as revision time increases, the mark increases", ask=60, unit="hours", tol=1.5, item="student", ywhat="mark", yu=""))
def q06pts(p): return [[x, round(p["m"]*x + p["c"] + o*p["sc"], 1)] for x, o in zip(p["xs"], OFF)]
def q06a():
    out = []
    for p in Q06P:
        out.append(sh("new context" + (" (negative, flipped)" if p["m"] < 0 else ""), f"The scatter graph shows information about the {p['ctx']}.\n\n(a) Describe the relationship between the {p['xl'].split(' (')[0].lower()} and the {p['yl'].split(' (')[0].lower()}.\n\n(1)", f"{'Negative' if p['m'] < 0 else 'Positive'} correlation: {p['rel']}",
          ms(("C1", "for a valid description of the relationship", f"Acceptable: {p['rel']}; {'negative' if p['m'] < 0 else 'positive'} correlation", "Not acceptable: they are in proportion; strong correlation alone")), [f"The points go {'down' if p['m'] < 0 else 'up'} from left to right"], ["Saying the variables are proportional", "Describing only strength"],
          figures=[{"type": "scatter", "x_label": p["xl"], "y_label": p["yl"], "points": q06pts(p)}]))
    return out
def q06b():
    out = []
    for p in Q06P:
        x = (p["ask"] - p["c"])/p["m"]; lo, hi = x - p["tol"], x + p["tol"]
        out.append(sh("new context", f"The scatter graph shows information about the {p['ctx']}.\n\nAnother {p['item']} has a {p['ywhat']} of {dec(p['ask'])}{(' ' + p['yu']) if p['yu'] else ''}.\n\n(b) Using the scatter graph, find an estimate for the {p['xl'].split(' (')[0].lower()} of this {p['item']}.\n\n(2)", f"About {dec(x)} {p['unit']} (accept {dec(lo)} to {dec(hi)})",
          ms(("B2", f"for an answer in the range {dec(lo, 1)} to {dec(hi, 1)}"), ("(B1", f"for a suitable line of best fit drawn, or a point at (x, {dec(p['ask'])}) with x between {dec(lo, 1)} and {dec(hi, 1)}, or a line across from {dec(p['ask'])} to the line")),
          ["Draw a line of best fit", f"Go across from {dec(p['ask'])} on the {p['ywhat']} axis to the line, then down", f"≈ {dec(x, 1)}"], [f"Reading from {dec(p['ask'])} on the wrong axis", "Misreading the scale", "Line of best fit forced through (0, 0)"],
          figures=[{"type": "scatter", "x_label": p["xl"], "y_label": p["yl"], "points": q06pts(p)}]))
    return out
U["Q06_U01"] = dict(type="statistics (describe correlation)", method="Trend in context.", profile={"answer": "description (flipped once)"}, gen=q06a, orig="as age increases, weight increases")
U["Q06_U02"] = dict(type="statistics (estimate x from y)", method="Line of best fit, read across then down.", profile={"answer": "range"}, gen=q06b, orig="2.5 to 4.5")

# Q07 original price from the increase amount
def q07():
    out = []
    for pc, add, item in ((15, 84, "a bike"), (35, 126, "a concert ticket package"), (12, 54, "a phone contract")):
        orig = F(add*100, pc); assert is_int(orig) and orig != 1200
        out.append(sh("new percentage and amount", f"The price of {item} increases by {pc}%\nThis {pc}% increase adds £{add} to the price.\n\nWork out the price before the increase.\n\n(Total for Question 7 is 2 marks)", f"£{orig}",
          ms(("M1", f"for a fully correct method, eg {add} ÷ {dec(F(pc, 100))} or {add} ÷ {pc} × 100 oe"), ("A1", "cao", f"SC B1 for an answer of {orig - add} or {orig + add} if M0 scored")),
          [f"{pc}% = £{add}", f"1% = £{dec(F(add, pc))}", f"100% = £{orig}"], [f"Adding {add} on", f"Taking {pc}% of {add}"]))
    return out
U["Q07_U01"] = dict(type="percentages (reverse from the increase)", method="Find 1% then 100%.", profile={"answer": "integer £"}, gen=q07, orig="1200")

# Q08 pressure of a cylinder
def q08():
    out = []
    for V, h, Fn in ((2400, 60, 100), (1350, 27, 175), (1600, 32, 400)):
        A = F(V, h); p = F(Fn)/A; assert is_int(A) and terminates(p) and p != 3
        out.append(sh("new volume, height and force", f"[Diagram: a solid cylinder standing on a horizontal floor, height {h} cm. Formula box: pressure = force/area]\n\nThe diagram shows a solid cylinder on a horizontal floor.\n\nThe cylinder has a volume of {V} cm³ and a height of {h} cm.\n\nThe cylinder exerts a force of {Fn} newtons on the floor.\n\nWork out the pressure on the floor due to the cylinder.\n\n(Total for Question 8 is 3 marks)", f"{dec(p)} newtons/cm²",
          ms(("P1", f"for process to find the area of the base, eg {V} ÷ {h} (= {A})"), ("P1", f"for process to find the pressure, eg {Fn} ÷ {A}"), ("A1", "cao")),
          [f"Base area = {V} ÷ {h} = {A} cm²", f"Pressure = {Fn} ÷ {A} = {dec(p)} N/cm²"], ["Using the surface area of the cylinder", "Dividing area by force", "Arithmetic slips dividing"]))
    return out
U["Q08_U01"] = dict(type="compound measures (pressure from volume)", method="Area = V ÷ h; P = F ÷ A.", profile={"answer": "terminating decimal"}, gen=q08, orig="3")

# Q09 graphical simultaneous equations
Q09P = (("1 − 3y = x", (-1, -3, -1), "2y = 3x − 25", (3, -2, 25)), ("3y + x = 9", (1, 3, 9), "y = 2x + 10", (-2, 1, 10)), ("2y = −x − 6", (1, 2, -6), "y = 2x − 13", (-2, 1, -13)))
def q09():
    out = []
    for e1, (a1, b1, c1), e2, (a2, b2, c2) in Q09P:
        x, y = sp.symbols('x y'); s = sp.solve([a1*x + b1*y - c1, a2*x + b2*y - c2], [x, y]); X, Y = int(s[x]), int(s[y]); assert (X, Y) != (6, -2)
        out.append(sh("new lines", f"[Grid: the straight lines {M(e1)} and {M(e2)} are drawn; they cross at one point]\n\nUse these graphs to solve the simultaneous equations\n\n{M(e1)}\n{M(e2)}\n\n(Total for Question 9 is 1 mark)", M(f"x = {X}, y = {Y}"),
          ms(("B1", "cao")), [f"Read the crossing point: ({X}, {Y})".replace("-", "−")], ["Reading where a line crosses an axis", "Swapping x and y", "Dropping the negative sign"],
          figures=[{"type": "lines", "equations": [M(e1), M(e2)], "x_range": [-5, 15], "y_range": [-15, 15]}]))
    return out
U["Q09_U01"] = dict(type="graphs (solve simultaneous equations graphically)", method="Read intersection.", profile={"answer": "integer pair with a negative"}, gen=q09, orig="x = 6, y = −2")

# Q10 pentagon angle ratio
def q10():
    out = []
    for given, k in (((105, 130, 115), 4), ((115, 100, 125), 3), ((140, 120, 100), 2)):
        rest = 540 - sum(given); abc = F(rest, k + 1); aed = k*abc; assert is_int(abc) and aed != 140 and aed < 180
        out.append(sh("new angles and ratio", f"[Diagram: pentagon ABCDE with angle EAB = {given[0]}°, angle BCD = {given[1]}°, angle CDE = {given[2]}°]\n\nHere is a pentagon.\n\nAngle AED = {k} × angle ABC\n\nWork out the size of angle AED.\nYou must show all your working.\n\n(Total for Question 10 is 4 marks)", f"{aed}°",
          ms(("P1", "for process to find the sum of the interior angles of a pentagon, eg 180 × (5 − 2) (= 540)"), ("P1", f"(dep P1) for process to use the ratio {k} : 1, eg {' + '.join(map(str, given))} + {k}x + x = 540, or 540 − {' − '.join(map(str, given))} (= {rest})"), ("P1", f"for process to find angle ABC or AED, eg {rest} ÷ {k + 1} (= {abc}) or {rest} ÷ {k + 1} × {k}"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          ["Angle sum = 540", f"540 − {sum(given)} = {rest}", f"{k + 1} parts: {rest} ÷ {k + 1} = {abc}", f"AED = {k} × {abc} = {aed}"], [f"Dividing by {k} instead of {k + 1}", "Giving angle ABC as the answer", "Using 360 for the angle sum"]))
    return out
U["Q10_U01"] = dict(type="angles (polygon angle sum with a ratio)", method="Angle sum, remaining, share in ratio.", profile={"answer": "integer degrees"}, gen=q10, orig="140")

# Q11 index laws to ax^b y^c
def pw(v, n): return "" if n == 0 else (v if n == 1 else f"{v}^{n}".replace("-", "−"))
Q11P = (((4, 3, 2), 3, (8, 4, 5), (2, 1, -2)), ((10, 2, 4), 2, (5, 3, 1), (4, -1, 5)), ((2, 4, 3), 4, (4, 5, -1), (2, 3, 6)))
def q11():
    out = []
    for (a, p, q), n, (b1, m1, n1), (b2, m2, n2) in Q11P:
        A = F(a**n, b1*b2); X = p*n - m1 - m2; Y = q*n - n1 - n2; assert is_int(A) and (A, X, Y) != (3, 7, 2)
        out.append(sh("new expression", f"Write ({a}{pw('x', p)}{pw('y', q)})^{n} / ({b1}{pw('x', m1)}{pw('y', n1)} × {b2}{pw('x', m2)}{pw('y', n2)}) in the form ax^b y^c where a, b and c are integers.\n\n(Total for Question 11 is 3 marks)", f"{A}{pw('x', X)}{pw('y', Y)}",
          ms(("M1", f"for full evaluation of the numerator or denominator with at least 2 of 3 terms correct, eg {a**n}{pw('x', p*n)}{pw('y', q*n)} or {b1*b2}{pw('x', m1 + m2)}{pw('y', n1 + n2)}"), ("M1", f"for correct evaluation of numerator and denominator, eg {a**n}{pw('x', p*n)}{pw('y', q*n)} and {b1*b2}{pw('x', m1 + m2)}{pw('y', n1 + n2)}"), ("A1", f"for {A}{pw('x', X)}{pw('y', Y)} oe", f"Accept a = {A}, b = {X}, c = {Y}")),
          [f"Numerator: {a**n}{pw('x', p*n)}{pw('y', q*n)}", f"Denominator: {b1*b2}{pw('x', m1 + m2)}{pw('y', n1 + n2)}", f"Divide: {A}{pw('x', X)}{pw('y', Y)}"], [f"Not raising {a} to the power {n}", "Adding powers when raising to a power", "Sign errors with the negative power"]))
    return out
U["Q11_U01"] = dict(type="algebra (index laws, fraction)", method="Power of product, multiply, divide.", profile={"answer": "ax^b y^c"}, gen=q11, orig="3x^7y^2")

# Q12 tree, at least one loss
def q12():
    out = []
    for nm, w1, w2, ev in (("Kofi", F(3, 5), F(3, 7), "race"), ("Eva", F(2, 3), F(5, 8), "match"), ("Sam", F(4, 7), F(1, 3), "quiz")):
        ans = 1 - w1*w2; assert ans != F(31, 36)
        out.append(sh("new probabilities", f"{nm} takes part in a {ev} twice.\n\n[Tree diagram: 1st {ev}: win {fs(w1)}, lose {fs(1 - w1)}; 2nd {ev}: win {fs(w2)}, lose {fs(1 - w2)} on both branches]\n\nFind the probability that {nm} will lose at least one {ev}.\n\n(Total for Question 12 is 3 marks)", f"{fs(ans)}",
          ms(("M1", f"for one correct product, eg {fs(w1)} × {fs(1 - w2)} or {fs(1 - w1)} × {fs(w2)} or {fs(w1)} × {fs(w2)}"), ("M1", f"for a full method, eg {fs(w1)} × {fs(1 - w2)} + {fs(1 - w1)} × {fs(w2)} + {fs(1 - w1)} × {fs(1 - w2)}, or 1 − {fs(w1)} × {fs(w2)}"), ("A1", f"for {fs(ans)} oe")),
          [f"P(win both) = {fs(w1)} × {fs(w2)} = {fs(w1*w2)}", f"P(at least one loss) = 1 − {fs(w1*w2)} = {fs(ans)}"], ["Leaving out lose-lose", "Finding exactly one loss", "Adding along branches"],
          figures=[{"type": "tree", "stage1": {"win": fs(w1), "lose": fs(1 - w1)}, "stage2": {"win": fs(w2), "lose": fs(1 - w2)}}]))
    return out
U["Q12_U01"] = dict(type="probability (at least one, tree)", method="1 − P(no losses).", profile={"answer": "fraction"}, gen=q12, orig="62/72")

# Q13 direct proportion
def q13():
    out = []
    for y0, x0, x1 in ((18, F(12, 10), 7), (35, F(25, 10), 4), (27, F(45, 10), 11)):
        k = y0/x0; y1 = k*x1; assert is_int(k) and y1 != 80
        out.append(sh("new values", f"y is directly proportional to x.\n\ny = {y0} when x = {dec(x0)}\n\nWork out the value of y when x = {x1}\n\n(Total for Question 13 is 3 marks)", str(y1),
          ms(("M1", f"for setting up an equation with a constant, eg y = kx or {y0} = k × {dec(x0)} or k = {k}, or {y0} ÷ {dec(x0)} (= {k})"), ("M1", f"for substituting, eg y = {k} × {x1}"), ("A1", "cao")),
          [f"k = {y0} ÷ {dec(x0)} = {k}", f"y = {k} × {x1} = {y1}"], [f"Arithmetic errors dividing by {dec(x0)}", "Adding instead of scaling"]))
    return out
U["Q13_U01"] = dict(type="proportion (direct)", method="Find k, substitute.", profile={"answer": "integer"}, gen=q13, orig="80")

# Q14 indices
def q14a():
    out = []
    for b, n in ((3, -3), (5, -4), (7, -2)):
        out.append(sh("new base", f"(a) Write 1/{b**-n} in the form {b}^n where n is an integer.\n\n(1)", M(f"{b}^{n}"), ms(("B1", M(f"for {b}^{n}"), M(f"Accept n = {n}"))), [f"{b**-n} = {b}^{-n}", f"1/{b}^{-n} = {b}^{n}".replace("-", "−")], ["Missing the negative sign", f"Halving instead of using the power"]))
    return out
def q14b():
    out = []
    for (a, p1, q1), (b, p2, q2) in (((27, 4, 3), (16, 3, 2)), ((4, 5, 2), (27, 2, 3)), ((25, 3, 2), (81, 3, 4))):
        A = round(a**(p1/q1)); B = round(b**(p2/q2)); assert A**q1 == a**p1 and B**q2 == b**p2 and A - B != 5
        ra, rb = round(a**(1/q1)), round(b**(1/q2))
        out.append(sh("new powers", f"(b) Work out the value of {a}^({p1}/{q1}) − {b}^({p2}/{q2})\n\n(3)", str(A - B),
          ms(("M1", f"for {a}^({p1}/{q1}) = ({'∛' if q1 == 3 else '√' if q1 == 2 else '⁴√'}{a})^{p1} or {ra}^{p1}, or {b}^({p2}/{q2}) = {rb}^{p2}"), ("M1", f"for correctly evaluating {a}^({p1}/{q1}) or {b}^({p2}/{q2}), eg {A} or {B} seen"), ("A1", "cao")),
          [f"{a}^({p1}/{q1}) = {ra}^{p1} = {A}", f"{b}^({p2}/{q2}) = {rb}^{p2} = {B}", f"{A} − {B} = {A - B}"], ["Multiplying the root by the numerator instead of raising to a power", "Taking the wrong root"]))
    return out
U["Q14_U01"] = dict(type="indices (negative power)", method="Reciprocal = negative power.", profile={"answer": "b^−n"}, gen=q14a, orig="4^−2")
U["Q14_U02"] = dict(type="indices (fractional powers)", method="Root then power.", profile={"answer": "integer"}, gen=q14b, orig="5")

# Q15 perpendicular lines, find k
Q15P = (((4, -3), 8, -5), ((-2, 7), 10, 3), ((F(1, 2), 4), 3, 1))
def q15():
    out = []
    for (m, c), a, d in Q15P:
        k = F(a)/m; assert is_int(k) and k != 3
        l1 = f"y = {fs(m) if m != 1 else ''}x {'+' if c > 0 else '−'} {abs(c)}".replace("y = -", "y = −").replace("y = 1/2x", "y = (1/2)x")
        out.append(sh("new lines", f"The equation of line L1 is {l1}\nThe equation of line L2 is {a}y + kx {'+' if d > 0 else '−'} {abs(d)} = 0\n\nL1 is perpendicular to L2\n\nFind the value of k.\nYou must show all your working.\n\n(Total for Question 15 is 3 marks)", M(f"k = {k}"),
          ms(("P1", M(f"for process to make the y term the subject, eg {a}y = −kx {'−' if d > 0 else '+'} {abs(d)} or y = −(k/{a})x …")), ("P1", M(f"for process to find the gradient of the perpendicular, eg {fs(m)} × m = −1 or m = {fs(-1/m)}, or −k/{a} × {fs(m)} = −1")), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [M(f"Gradient of L2 = −k/{a}"), M(f"Perpendicular to {fs(m)}: gradient {fs(-1/m)}"), M(f"−k/{a} = {fs(-1/m)} so k = {k}")], ["Sign error giving the wrong sign of k", "Using the same gradient (parallel)", "Multiplying the gradients to get +1"]))
    return out
U["Q15_U01"] = dict(type="graphs (perpendicular gradients, unknown coefficient)", method="Rearrange, m1 × m2 = −1.", profile={"answer": "integer (sign varied)"}, gen=q15, orig="3")

# Q16 sphere diameter as surd
def q16():
    out = []
    for fr, part in ((F(2, 5), 72), (F(5, 6), 40), (F(1, 6), 12)):
        total = F(part)/fr; r2 = total/4; assert is_int(r2)
        r2 = int(r2); a = 1
        for s in range(int(math.isqrt(r2)), 0, -1):
            if r2 % (s*s) == 0: a = s; break
        b = r2//(a*a); assert b in (2, 3, 5, 7, 11, 13) and (2*a, b) != (10, 2)
        out.append(sh("new fraction and area", f"[Diagram: a sphere of radius r. Formula box: surface area of sphere = 4πr²]\n\n{fs(fr)} of the surface area of this sphere is {part}π cm²\n\nFind the diameter of the sphere.\nGive your answer in the form a√b where a is an integer and b is a prime number.\n\n(Total for Question 16 is 4 marks)", f"{2*a}√{b} cm",
          ms(("P1", f"for process to find the total surface area, eg {part}π ÷ {fr.numerator} × {fr.denominator} (= {total}π), or {fs(fr)} × 4πr² = {part}π"), ("P1", f"for process to find r², eg {total}π ÷ 4π (= {r2})"), ("P1", f"for process to find the radius, eg √{r2} or {a}√{b}, or 2r = √{4*r2}"), ("A1", "cao")),
          [f"Total SA = {part}π × {fr.denominator}/{fr.numerator} = {total}π", f"4πr² = {total}π so r² = {r2}", f"r = √{r2} = {a}√{b}", f"Diameter = {2*a}√{b}"], ["Giving the radius instead of the diameter", f"Simplifying √{r2} wrongly", "Multiplying by the fraction instead of dividing"]))
    return out
U["Q16_U01"] = dict(type="mensuration (sphere, surds)", method="Total SA, r², simplify surd, double.", profile={"answer": "a√b"}, gen=q16, orig="10√2")

# Q17 change subject (twice)
Q17P = ((3, 1, 4, 2, -5), (2, 3, -1, 4, 7), (5, 1, -3, 2, 1))   # y = c(px + d)/(e x + f)
def q17():
    out = []
    x, y = sp.symbols('x y')
    for c, p, d, e, f in Q17P:
        sol = sp.solve(sp.Eq(y, c*(p*x + d)/(e*x + f)), x); assert len(sol) == 1
        # y(ex + f) = cpx + cd  ->  x(ey − cp) = cd − fy  ->  x = (cd − fy)/(ey − cp); show with positive y-coefficient in the denominator
        numc, numy = c*d, -f; denc, deny = -c*p, e
        assert sp.simplify(sol[0] - (numc + numy*y)/(deny*y + denc)) == 0
        def lin(k1, k0, v="y"):
            s = (f"{'' if abs(k1) == 1 else abs(k1)}{v}" if k1 else ""); s = ("−" + s) if k1 < 0 else s
            if k0: s = (s + f" {'+' if k0 > 0 else '−'} {abs(k0)}") if s else str(k0)
            return s
        if numy < 0: numy, numc, deny, denc = -numy, -numc, -deny, -denc
        dstr = lin(deny, denc) if deny > 0 else f"{denc} − {'' if abs(deny) == 1 else abs(deny)}y"
        ans = f"x = ({lin(numy, numc)})/({dstr})"
        inner = f"{'' if p == 1 else p}x {'+' if d > 0 else '−'} {abs(d)}"; den = f"{e}x {'+' if f > 0 else '−'} {abs(f)}"
        out.append(sh("new formula", f"Make x the subject of the formula y = {c}({inner}) / ({den})\n\n(Total for Question 17 is 4 marks)", ans,
          ms(("M1", f"for clearing the fraction, eg y({den}) = {c}({inner})", "Condone error in expansion of RHS for this mark"), ("M1", "(dep M1) for isolating x terms in a correct equation"), ("M1", f"(dep on two terms in x) for factorising, eg x({dstr}) = {lin(numy, numc)}"), ("A1", f"for {ans} oe")),
          [f"y({den}) = {c}({inner})", "Collect x terms on one side", f"x({dstr}) = {lin(numy, numc)}", ans], ["Not multiplying both terms of the denominator by y (missing brackets)", "Simplifying the fraction before clearing it", "Sign errors collecting x terms"]))
    return out
U["Q17_U01"] = dict(type="algebra (change subject, letter twice)", method="Clear fraction, collect, factorise.", profile={"answer": "x = (ay + b)/(c − dy)"}, gen=q17, orig="x = (3y + 28)/(8 − 5y)")

# Q18 ratio of unit costs
def q18():
    out = []
    for (n1, i1), (n2, i2), (r1, r2), u in (((4, "apples"), (3, "pears"), (3, 4), 25), ((6, "potatoes"), (2, "onions"), (2, 5), 8), ((5, "rice"), (3, "lentils"), (4, 7), 6)):
        c1, c2 = r1*u, r2*u; tot = n1*c1 + n2*c2; assert (c1, c2) != (30, 54)
        out.append(sh("new items, ratio and total", f"{n1} kg of {i1} and {n2} kg of {i2} cost a total of {tot}p\n\ncost of 1 kg of {i1} : cost of 1 kg of {i2} = {r1} : {r2}\n\nWork out the cost of 1 kg of {i1} and the cost of 1 kg of {i2}.\n\n(Total for Question 18 is 4 marks)", f"{i1} {c1}p, {i2} {c2}p",
          ms(("P1", f"for setting up an equation, eg {n1}a + {n2}b = {tot} or {r2}a = {r1}b, or {n1} × {r1} (= {n1*r1}) and {n2} × {r2} (= {n2*r2})"), ("P1", f"for a process to eliminate a variable, or {tot} ÷ ({n1*r1} + {n2*r2}) (= {u})"), ("P1", f"for a process to find one value, eg {r1} × {u} (= {c1}) or {r2} × {u} (= {c2})"), ("A1", "cao")),
          [f"Let 1 kg {i1} = {r1}u, 1 kg {i2} = {r2}u", f"{n1} × {r1}u + {n2} × {r2}u = {n1*r1 + n2*r2}u = {tot}", f"u = {u}", f"{i1} {c1}p, {i2} {c2}p"], [f"Writing {r1}a = {r2}b (ratio the wrong way round)", "Sharing the total in the ratio directly", "Stopping at the totals"]))
    return out
U["Q18_U01"] = dict(type="ratio (unit costs from a total)", method="Ratio parts × quantities, find one part.", profile={"answer": "two integers"}, gen=q18, orig="30p, 54p")

# Q19 product rule
def q19():
    out = []
    for a, b, tot, ctx in ((4, 9, 288, ("shirts", "pairs of trousers", "hats", "outfit")), (6, 7, 378, ("breads", "fillings", "sauces", "sandwich")), (8, 15, 600, ("colours", "sizes", "logos", "T-shirt"))):
        x = F(tot, a*b); assert is_int(x) and x != 7
        out.append(sh("new context", f"A shop sells a choice of {ctx[0]}, {ctx[1]} and {ctx[2]} for a {ctx[3]}.\n\nThere are {a} {ctx[0]}.\nThere are {b} {ctx[1]}.\nThere are x {ctx[2]}.\n\nThere are {tot} different ways to choose one of each.\n\nWork out the value of x.\n\n(Total for Question 19 is 2 marks)", f"x = {x}",
          ms(("P1", f"for process to use the product rule, eg {a} × {b} × x = {tot} or {tot} ÷ ({a} × {b}) oe"), ("A1", "cao")), [f"{a} × {b} × x = {tot}", f"x = {tot} ÷ {a*b} = {x}"], ["Adding instead of multiplying", f"Dividing {tot} by only one number"]))
    return out
U["Q19_U01"] = dict(type="counting (product rule)", method="Multiply choices.", profile={"answer": "integer"}, gen=q19, orig="7")

# Q20 inverse and composite
Q20P = (((2, 9), (-1, 3), 4), ((4, -3), (5, 2), 6), ((5, 1), (3, 4), 3))   # f(x) = ax + b ; g(x) = (√x + c)/d ; gf(x) = t
def q20a():
    out = []
    for (a, b), (c, d), t in Q20P:
        out.append(sh("new functions", f"For x ≥ 0, the functions f and g are such that\n\nf(x) = {a}x {'+' if b > 0 else '−'} {abs(b)}      g(x) = (√x {'+' if c > 0 else '−'} {abs(c)}) / {d}\n\n(a) Find g⁻¹(x)\n\n(2)", f"g⁻¹(x) = ({d}x {'−' if c > 0 else '+'} {abs(c)})²",
          ms(("M1", f"for a first step to change the subject of y = (√x {'+' if c > 0 else '−'} {abs(c)})/{d}, eg {d}y = √x {'+' if c > 0 else '−'} {abs(c)}"), ("A1", "oe")),
          [f"y = (√x {'+' if c > 0 else '−'} {abs(c)})/{d}", f"√x = {d}y {'−' if c > 0 else '+'} {abs(c)}", f"x = ({d}y {'−' if c > 0 else '+'} {abs(c)})²"], ["Square rooting instead of squaring", "Forgetting to multiply by the denominator first"]))
    return out
def q20b():
    out = []
    for (a, b), (c, d), t in Q20P:
        inner = (d*t - c)**2; x = F(inner - b, a); assert inner > 0 and d*t - c > 0 and x >= 0 and x != 55
        out.append(sh("new functions", f"For x ≥ 0, the functions f and g are such that\n\nf(x) = {a}x {'+' if b > 0 else '−'} {abs(b)}      g(x) = (√x {'+' if c > 0 else '−'} {abs(c)}) / {d}\n\n(b) Solve gf(x) = {t}\n\n(3)", f"x = {dec(x)}",
          ms(("M1", f"for a method to find gf(x), eg (√({a}x {'+' if b > 0 else '−'} {abs(b)}) {'+' if c > 0 else '−'} {abs(c)})/{d}, or g⁻¹({t}) = ({d} × {t} {'−' if c > 0 else '+'} {abs(c)})² (= {inner})"), ("M1", f"for a method to solve as far as 2 steps away, eg {a}x {'+' if b > 0 else '−'} {abs(b)} = {inner}"), ("A1", "cao")),
          [f"gf(x) = (√({a}x {'+' if b > 0 else '−'} {abs(b)}) {'+' if c > 0 else '−'} {abs(c)})/{d} = {t}", f"√({a}x {'+' if b > 0 else '−'} {abs(b)}) = {d*t - c}", f"{a}x {'+' if b > 0 else '−'} {abs(b)} = {inner}", f"x = {dec(x)}"], ["Finding fg instead of gf", "Not squaring", "Arithmetic errors at the last step"]))
    return out
U["Q20_U01"] = dict(type="functions (inverse with a root)", method="Rearrange.", profile={"answer": "(dx − c)²"}, gen=q20a, orig="(5x − 2)²")
U["Q20_U02"] = dict(type="functions (solve composite)", method="Form gf, undo.", profile={"answer": "integer"}, gen=q20b, orig="55")

# Q21 circle theorems
def q21():
    out = []
    for th, ph in ((50, 48), (80, 58), (46, 40)):
        bad = F(th, 2); ado = ph - bad; adc = 90 - ado; assert adc != 71 and 0 < ado
        obd = F(180 - th, 2)
        out.append(sh("new angles", f"[Diagram: A, B and D are points on a circle with centre O; CDE is the tangent to the circle at D; chord AD, lines OB, OD and AB drawn; angle BOD = {th}°, angle ABO = {ph}°; C is on the tangent on the same side as B]\n\nA, B and D are points on a circle with centre O.\nCDE is the tangent to the circle at D.\n\nWork out the size of angle ADC.\nWrite down any circle theorems you use.\n\n(Total for Question 21 is 4 marks)", f"{adc}°",
          ms(("M1", f"for method to find angle BAD or OAB or OBD, eg angle BAD = {th} ÷ 2 (= {dec(bad)}) or angle OAB = {ph} or angle OBD = (180 − {th}) ÷ 2 (= {dec(obd)})"), ("M1", f"for method to find angle ADO, eg 180 − {th} − (180 − {ph} − {dec(bad)}) (= {dec(ado)})"), ("A1", f"for angle ADC = {adc}"), ("C1", "(dep on M1) for one circle theorem relevant to the method", "The angle at the centre is twice the angle at the circumference; the tangent is perpendicular to the radius; alternate segment theorem")),
          [f"Angle BAD = {th}/2 = {dec(bad)} (angle at centre is twice angle at circumference)", f"OA = OB so angle OAB = {ph}; angle OAD = {ph} − {dec(bad)} = {dec(ado)}", f"OA = OD so angle ODA = {dec(ado)}", f"Tangent ⟂ radius: ADC = 90 − {dec(ado)} = {adc}"], ["Halving the wrong angle", "Using angle at centre without the reason", "Assuming OD bisects angle ADC"]))
    return out
U["Q21_U01"] = dict(type="circle theorems (multi-step with reasons)", method="Centre-circumference, isosceles radii, tangent ⟂ radius.", profile={"answer": "integer degrees"}, gen=q21, orig="71")

# Q22 angle between a line and a plane (non-calculator exact)
def q22():
    out = []
    for kind, a, b, ans in (("tan", F(75, 10), F(75, 10), 45), ("cos", F(64, 10), F(128, 10), 60)):
        if kind == "tan": giv = f"AF = {dec(a)} cm\nAC = {dec(b)} cm"; stmt = f"tan x = {dec(a)}/{dec(b)} = 1"
        elif kind == "cos": giv = f"AC = {dec(a)} cm\nFC = {dec(b)} cm"; stmt = f"cos x = {dec(a)}/{dec(b)} = 0.5"
        else: giv = f"AF = {dec(a)} cm\nFC = {dec(b)}√2 cm"; stmt = f"sin x = {dec(a)}/({dec(b)}√2) = 1/√2"
        out.append(sh(f"new lengths ({kind})", f"[Diagram: cuboid ABCDEFGH; ABCD is the base, F is vertically above A]\n\nABCDEFGH is a cuboid.\n\n{giv}\n\nWork out the size of the angle between FC and the plane ABCD.\n\n(Total for Question 22 is 2 marks)", f"{ans}°",
          ms(("P1", f"for a correct trig statement using angle ACF, eg {stmt}"), ("A1", "cao")), ["The angle is FCA in right-angled triangle FAC", stmt, f"x = {ans}°"], ["Using the wrong angle (AFC)", "Not knowing the exact trig values"]))
    return out
U["Q22_U01"] = dict(type="3D trigonometry (line and plane, exact values)", method="Right triangle FAC, exact trig.", profile={"answer": "exact angle; only 2 shadows: without a calculator the only angles are 30/45/60 and 30 is the original"}, gen=q22, orig="30")

# Q23 surds
Q23P = ((2, 5, 3, 1), (3, 2, 4, 1), (2, 7, 4, 5))   # p√r/(q − √r) − s/√r
def q23():
    out = []
    for p, r, q, s in Q23P:
        R = sp.sqrt(r); e = sp.nsimplify(sp.radsimp(p*R/(q - R) - s/R)); e = sp.expand(e)
        A = e.coeff(R); B = e - A*R; c = sp.ilcm(sp.Rational(A).q, sp.Rational(B).q); a_, b_ = A*c, B*c; assert sp.simplify(e - (a_*R + b_)/c) == 0
        g = math.gcd(math.gcd(int(a_), int(b_)), int(c)); a_, b_, c = int(a_)//g, int(b_)//g, int(c)//g
        ans = f"({a_}√{r} {'+' if b_ >= 0 else '−'} {abs(b_)})/{c}"
        out.append(sh("new surds", f"Write {p}√{r}/({q} − √{r}) − {s}/√{r} in the form (a√{r} + b)/c where a, b and c are integers.\n\n(Total for Question 23 is 4 marks)", ans,
          ms(("M1", f"for a method to rationalise one of the fractions, eg {p}√{r}/({q} − √{r}) × ({q} + √{r})/({q} + √{r}) or {s}/√{r} × √{r}/√{r}"), ("M1", "for a method to rationalise both fractions, or to write as a correct single fraction without brackets"), ("M1", "for a method to write correct fractions with a common denominator, or to rationalise the single fraction"), ("A1", f"for {ans} oe")),
          [f"{p}√{r}({q} + √{r})/({q*q} − {r}) = ({p*q}√{r} + {p*r})/{q*q - r}", f"{s}/√{r} = {s}√{r}/{r}", "Common denominator and subtract", ans], ["Multiplying by (q − √r) instead of the conjugate", "Errors expanding the brackets", "Not using a common denominator"]))
    return out
U["Q23_U01"] = dict(type="surds (rationalise and combine)", method="Conjugate, common denominator.", profile={"answer": "(a√r + b)/c"}, gen=q23, orig="(10√3 + 27)/39")

# Q24 quadratic inequalities (intersection)
Q24P = (((9, -49), (8, -2, -1)), ((4, -9), (2, 1, -1)), ((16, -81), (6, -1, -1)))   # a x² + b < 0 and c + d x + e x² > 0
def q24():
    out = []
    x = sp.symbols('x')
    for (a, b), (c, d, e) in Q24P:
        r1 = sorted(sp.solve(a*x*x + b, x)); r2 = sorted(sp.solve(c + d*x + e*x*x, x))
        lo = max(r1[0], r2[0]); hi = min(r1[1], r2[1]); assert lo < hi
        f = lambda v: M(dec(F(str(v)))) if terminates(F(str(v))) else M(fs(F(str(v))))
        q2 = f"{c} {'+' if d > 0 else '−'} {'' if abs(d) == 1 else abs(d)}x − {'' if abs(e) == 1 else abs(e)}x²"
        out.append(sh("new inequalities", f"Find the set of possible values of x for which\n\n{a}x² − {abs(b)} < 0   and   {q2} > 0\n\nYou must show all your working.\n\n(Total for Question 24 is 5 marks)", f"{f(lo)} < x < {f(hi)}",
          ms(("M1", f"for method to find the critical values of {a}x² − {abs(b)} < 0, eg critical values {f(r1[0])} and {f(r1[1])}", "Accept use of = or incorrect inequality symbol for the 1st and 3rd M marks"), ("M1", f"(dep on M1) for {f(r1[0])} < x < {f(r1[1])}"), ("M1", f"for method to find the critical values of {q2} > 0, eg factorising, or critical values {f(r2[0])} and {f(r2[1])}"), ("M1", f"(dep on previous M1) for {f(r2[0])} < x < {f(r2[1])}"), ("A1", f"for {f(lo)} < x < {f(hi)} oe", "A correct answer with no supportive working gets 0 marks")),
          [f"{a}x² < {abs(b)}: {f(r1[0])} < x < {f(r1[1])}", f"{q2} > 0: {f(r2[0])} < x < {f(r2[1])}", f"Both: {f(lo)} < x < {f(hi)}"], ["Giving x < a or x > b for a 'less than' quadratic", "Not combining the two inequalities", "Sign errors factorising a negative x² coefficient"]))
    return out
U["Q24_U01"] = dict(type="algebra (quadratic inequalities, intersection)", method="Critical values, regions, overlap.", profile={"answer": "a < x < b with fractions"}, gen=q24, orig="−2.5 < x < 4/3")

ER = {
 "Q01_U01": ["Getting the digits but misplacing the decimal point (examiner report)"],
 "Q02_U01": ["Not giving the answer as a mixed number (examiner report)", "Errors converting mixed numbers to improper fractions (examiner report)"],
 "Q03_U01": ["Dividing the face area by 2 or 4 instead of square rooting (examiner report)"],
 "Q04_U01": ["Plotting at the ends of the intervals instead of the midpoints (examiner report)", "Joining with a curve or not joining at all (examiner report)"],
 "Q05_U01": ["Not recognising which numbers belong in both sets (examiner report)"],
 "Q05_U02": ["Giving the probability of B instead of B′ (examiner report)"],
 "Q06_U01": ["Saying the variables are directly proportional (examiner report)"],
 "Q06_U02": ["Reading from the wrong axis (examiner report)", "Misreading the scale (examiner report)"],
 "Q08_U01": ["Using the surface area of the cylinder in the pressure formula (examiner report)", "Arithmetic slips in the divisions (examiner report)"],
 "Q09_U01": ["Reading where a line crosses an axis instead of the intersection (examiner report)", "Swapping x and y or losing a negative sign (examiner report)"],
 "Q10_U01": ["Dividing the remaining angle by the ratio number instead of the total parts (examiner report)", "Giving angle ABC instead of angle AED (examiner report)"],
 "Q11_U01": ["Not squaring/cubing the coefficient, or multiplying the powers wrongly (examiner report)"],
 "Q12_U01": ["Leaving out the lose-lose outcome (examiner report)", "Misreading 'at least' (examiner report)"],
 "Q14_U01": ["Giving 4^−4 style answers (wrong power) or a positive power (examiner report)"],
 "Q14_U02": ["Multiplying the root by the numerator instead of raising to the power (examiner report)"],
 "Q15_U01": ["Giving k with the wrong sign (examiner report)"],
 "Q16_U01": ["Giving the radius instead of the diameter (examiner report)", "Simplifying the surd wrongly (examiner report)"],
 "Q17_U01": ["Not multiplying both terms of the denominator by y (missing brackets) (examiner report)", "Simplifying the right-hand side before clearing the fraction (examiner report)"],
 "Q18_U01": ["Setting up the ratio equation the wrong way round (examiner report)", "Finding the totals but not the cost of 1 kg (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

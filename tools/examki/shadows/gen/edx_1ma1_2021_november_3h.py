"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2021 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2021_NOVEMBER_3H"
U = {}
x, y, z = sp.symbols('x y z')
SKIP = {"Q01_U03": "1-mark interpretation: an outlier does not remove the correlation; the answer is the same fact whatever the data.",
        "Q08_U01": "1-mark sketch: direct proportion is always a straight line through the origin; nothing to vary.",
        "Q08_U02": "1-mark sketch: inverse proportion is always the same curve shape; nothing to vary.",
        "Q09_U02": "1-mark interpretation: if the rate differs the time could be more or less; the answer is the same fact whatever the numbers.",
        "Q21_U02": "1-mark recall: the area under a speed-time graph is the distance travelled.",
        "Q23_U01": "Proof with no numbers (angle bisector theorem); a shadow could only restate the same proof."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def es(e):
    s = str(sp.expand(e)).replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def g3(v): return f"{v:#.3g}".rstrip('.') if v < 1000 else str(int(float(f"{v:.3g}")))
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(k): return ''.join('⁻' if c == '-' else SUP[int(c)] for c in str(k))

# ---------------- Q01 scatter graph ----------------
Q01 = [("the temperature, in °C, and the number of ice creams sold at a kiosk each day for 15 days", "Temperature (°C)", "Ice creams sold", F(6), -60, [12, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28], 9, 160, 23),
       ("the age, in years, and the value, in £1000s, of 14 cars of the same model", "Age (years)", "Value (£1000s)", F(-3, 2), 18, [1, 2, 2, 3, 4, 4, 5, 6, 6, 7, F(15, 2), 8, 9, 10], 4, 3, F(11, 2)),
       ("the hours of revision and the test mark of 16 students", "Revision (hours)", "Test mark", F(4), 20, [2, 3, 4, 5, 5, 6, 7, 8, 8, 9, 10, 11, 12, 12, 13, 14], 12, 30, F(21, 2))]
def q01_pts(i):
    ctx, xl, yl, m, c, xs, oi, oy, q = Q01[i]
    jit = [1, -2, 2, 0, -1, 1, -2, 2, 0, -1, 1, 0, -2, 2, 1, -1]; sc = abs(m) if abs(m) >= 2 else F(1, 2)
    pts = [(xv, m * xv + c + jit[j] * sc) for j, xv in enumerate(xs)]; pts[oi] = (xs[oi], F(oy))
    return ctx, xl, yl, m, c, pts, oi, q
def ptxt(p): return f"({dec(p[0])}, {dec(p[1])})".replace("-", "−")
def q01a():
    out = []
    for i in range(3):
        ctx, xl, yl, m, c, pts, oi, q = q01_pts(i)
        out.append(sh("new data", f"The scatter graph shows information about {ctx}.\nThe points plotted are {', '.join(ptxt(p) for p in pts)}.\n\nOne point is an outlier.\n\n(a) Write down the coordinates of this point.\n\n(1)", ptxt(pts[oi]),
          ms(("B1", "cao")), ["Look for the point far away from the pattern of the others", f"Outlier {ptxt(pts[oi])}"], ["Choosing the point with the largest value", "Writing the coordinates the wrong way round"],
          figures=[{"type": "scatter_graph", "x_label": xl, "y_label": yl, "points": [[float(a), float(b)] for a, b in pts]}], cw="Write down"))
    return out
def q01b():
    out = []
    for i in range(3):
        ctx, xl, yl, m, c, pts, oi, q = q01_pts(i); v = m * q + c; tol = max(abs(m), 1)
        out.append(sh("new data", f"The scatter graph shows information about {ctx}.\nThe points plotted are {', '.join(ptxt(p) for p in pts)}.\n\nFor another case, the {xl.split(' (')[0].lower()} is {dec(q)}.\n\n(b) Estimate the {yl.split(' (')[0].lower()} for this case.\n\n(2)", f"{dec(v)} (accept {dec(v - tol)} to {dec(v + tol)})",
          ms(("M1", f"for a method to read off, eg a line of best fit drawn, or a line up from {dec(q)}"), ("A1", f"for an answer in the range {dec(v - tol)} to {dec(v + tol)}")),
          ["Draw a line of best fit (ignore the outlier)", f"Go up from {dec(q)} to the line and across", f"About {dec(v)}"], ["Including the outlier when drawing the line", "Reading from a single point"],
          figures=[{"type": "scatter_graph", "x_label": xl, "y_label": yl, "points": [[float(a), float(b)] for a, b in pts]}], cw="Estimate"))
    return out
U["Q01_U01"] = dict(type="statistics (scatter graphs: outliers)", method="Find the point away from the trend.", profile={"answer": "coordinates"}, gen=q01a, orig="(100, 18)")
U["Q01_U02"] = dict(type="statistics (scatter graphs: estimating)", method="Line of best fit, read off.", profile={"answer": "range"}, gen=q01b, orig="12.8 to 14.8")

# ---------------- Q02 ratio and cost ----------------
def q02():
    out = []
    for nm, (r1, r2, r3), (i1, i2, i3), tot_g, (cost, pk) in [("Leah", (5, 2, 3), ("flour", "sugar", "butter"), 4000, ("1.20", 250)), ("Omar", (7, 3, 2), ("rice", "lentils", "onion"), 4800, ("1.85", 140)), ("Kit", (8, 3, 1), ("oats", "honey", "seeds"), 7200, ("2.40", 400))]:
        g = F(tot_g * r2, r1 + r2 + r3); lots = g / pk; c = lots * F(cost); whole = math.ceil(lots) * F(cost)
        ans = f"£{float(c):.2f}" + ("" if lots.denominator == 1 else f" (or £{float(whole):.2f} if whole packs are bought)")
        out.append(sh("new ratio and prices", f"{nm} makes a mixture of {i1}, {i2} and {i3} so that\nweight of {i1} : weight of {i2} : weight of {i3} = {r1} : {r2} : {r3}\n\n{nm} needs to make {tot_g} g of the mixture.\n{i2.capitalize()} {'cost' if i2.endswith('s') else 'costs'} £{cost} for {pk} g.\n\nWork out the cost of the {i2} needed to make {tot_g} g of the mixture.\n\n£____" + tot(2, 4), ans,
          ms(("P1", f"for {r1} + {r2} + {r3} (= {r1+r2+r3})"), ("P1", f"for working out how many lots of {pk} g are needed, eg {tot_g} ÷ {r1+r2+r3} × {r2} ÷ {pk} (= {float(lots):.3g})"), ("P1", f"for a complete process, eg \"{float(lots):.3g}\" × {cost}"), ("A1", f"for {float(c):.2f}" + ("" if lots.denominator == 1 else f" or {float(whole):.2f}"))),
          [f"{i2.capitalize()} = {tot_g} ÷ {r1+r2+r3} × {r2} = {dec(g)} g", f"{dec(g)} ÷ {pk} = {float(lots):.4g} lots", f"× £{cost} = £{float(c):.2f}"], ["Using the wrong part of the ratio", f"Dividing {tot_g} by {r2}"], cw="Work out"))
    return out
U["Q02_U01"] = dict(type="maths calculation (ratio and best value)", method="Share in the ratio, find the number of lots, multiply by the price.", profile={"answer": "money"}, gen=q02, orig="£12.86 (or £13.50)")

# ---------------- Q03 standard form ----------------
def q03a():
    out = []
    for m, e, v in [("3.8", 6, "3 800 000"), ("7.05", 4, "70 500"), ("2.6", 7, "26 000 000")]:
        out.append(sh("new number", f"(a) Write {m} × 10{sup(e)} as an ordinary number.\n\n(1)", v, ms(("B1", "cao")), [f"Move the digits {e} places to the left (multiply by 10{sup(e)})"], ["Wrong number of zeros", "Moving the decimal point the wrong way"], cw="Write"))
    return out
def q03b():
    out = []
    for n, v in [("0.0004", "4 × 10⁻⁴"), ("0.00093", "9.3 × 10⁻⁴"), ("0.06", "6 × 10⁻²")]:
        out.append(sh("new number", f"(b) Write {n} in standard form.\n\n(1)", v, ms(("B1", "cao")), ["Number between 1 and 10 times a power of 10", f"{n} = {v}"], ["Positive power", "Counting the zeros instead of the places moved"], cw="Write"))
    return out
def q03c():
    out = []
    for (a, ea), (b, eb) in [(("6.1", 4), ("3.5", 3)), (("2.8", 5), ("7.4", 4)), (("9.5", 2), ("8.2", 1))]:
        v = F(a) * 10**ea + F(b) * 10**eb; e = len(str(int(v))) - 1; mant = v / 10**e
        ans = f"{dec(mant)} × 10{sup(e)}"
        out.append(sh("new numbers", f"(c) Work out {a} × 10{sup(ea)} + {b} × 10{sup(eb)}\nGive your answer in standard form.\n\n(2)", ans,
          ms(("M1", f"for {int(v)} oe or {dec(mant)} × 10ⁿ where n ≠ {e}"), ("A1", "cao")), [f"{a} × 10{sup(ea)} = {int(F(a)*10**ea)}", f"{b} × 10{sup(eb)} = {int(F(b)*10**eb)}", f"Sum = {int(v)} = {ans}"], ["Adding the mantissas and the powers", "Answer not in standard form"], cw="Work out"))
    return out
U["Q03_U01"] = dict(type="maths calculation (standard form)", method="Multiply by the power of 10.", profile={"answer": "ordinary number"}, gen=q03a, orig="450 000")
U["Q03_U02"] = dict(type="maths calculation (standard form)", method="Number 1 to 10 times a negative power.", profile={"answer": "standard form"}, gen=q03b, orig="7 × 10⁻³")
U["Q03_U03"] = dict(type="maths calculation (standard form addition)", method="Convert to ordinary numbers, add, convert back.", profile={"answer": "standard form"}, gen=q03c, orig="4.73 × 10³")

# ---------------- Q04 rates and units ----------------
def q04():
    out = []
    for T, (la, ma, sa), gb in [(1800, (6, 1, 15), "3"), (3000, (10, 2, 30), "1.8"), (1500, (9, 1, 30), "4")]:
        ta = T / la * (ma + sa / 60); rb = float(gb) * 4.54; tb = T / rb; d = ta - tb
        out.append(sh("new tank and rates", f"A water tank is empty.\nAnil needs to fill the tank with {T} litres of water.\n\nCompany A supplies water at a rate of {la} litres in {ma} minute{'s' if ma > 1 else ''} {sa} seconds.\nCompany B supplies water at a rate of {gb} gallons per minute.\n1 gallon = 4.54 litres\n\nCompany A would take more time to fill the tank than Company B would take.\nHow much more time?\nGive your answer in minutes correct to the nearest minute.\n\n____ minutes" + tot(4, 4), str(round(d)),
          ms(("P1", f"for conversion to common units, eg {gb} × 4.54 (= {rb:g}) or {T} ÷ {la} (= {T/la:g})"), ("P1", f"for a complete process to find the time for A or B, eg {T} ÷ {rb:g} (= {tb:.2f})"), ("P1", f"for complete processes for both: A = {ta:g} minutes, B = {tb:.2f} minutes"), ("A1", f"for an answer in the range {math.floor(d)} to {math.ceil(d)}")),
          [f"A: {T} ÷ {la} = {T/la:g} lots of {ma} min {sa} s = {ta:g} minutes", f"B: {gb} × 4.54 = {rb:g} litres per minute, {T} ÷ {rb:g} = {tb:.2f} minutes", f"Difference = {d:.2f} ≈ {round(d)} minutes"], [f"Treating {ma} min {sa} s as {ma}.{sa}", "Dividing by 4.54 instead of multiplying"], cw="How much more"))
    return out
U["Q04_U01"] = dict(type="maths calculation (rates with unit conversion)", method="Convert to the same units, find both times, subtract.", profile={"answer": "nearest minute"}, gen=q04, orig="260")

# ---------------- Q05 Fibonacci ----------------
def q05():
    out = []
    for t1, t2, S in [(2, 3, 403), (1, 3, 390), (3, 1, 198)]:
        ts = [t1, t2]
        for _ in range(3): ts.append(ts[-1] + ts[-2])
        k = sum(ts); a = F(S, k); assert a.denominator == 1 and a != 12
        out.append(sh("new terms", f"The first four terms of a Fibonacci sequence are\n{'    '.join(co(t) + 'a' for t in ts[:4])}\n\nThe sum of the first five terms of this sequence is {S}\n\nWork out the value of a." + tot(5, 3), str(a),
          ms(("P1", f"for a process to find the fifth term, eg {co(ts[2])}a + {co(ts[3])}a (= {ts[4]}a)"), ("P1", f"for setting up the equation {' + '.join(co(t) + 'a' for t in ts)} = {S}"), ("A1", "cao")),
          [f"Fifth term = {ts[2]}a + {ts[3]}a = {ts[4]}a", f"Sum = {k}a = {S}", f"a = {a}"], ["Using only the four given terms", "Adding the wrong pair for the fifth term"], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="algebra (Fibonacci-type sequences)", method="Find the next term, sum, solve.", profile={"answer": "integer"}, gen=q05, orig="12")

# ---------------- Q06 probability table ----------------
Q06 = [("0.1", "0.25", "0.15", 35), ("0.12", "0.08", "0.3", 6), ("0.2", "0.3", "0.1", 24)]
def q06a():
    out = []
    for r, b, d, nb in Q06:
        rest = 1 - F(r) - F(b); pk = (rest - F(d)) / 2; g = pk + F(d)
        out.append(sh("new probabilities", f"In a bag there are only red, blue, green and pink counters.\nA counter is taken at random from the bag.\n\n| Colour | red | blue | green | pink |\n| Probability | {r} | {b} | | |\n\nThe probability of taking a green counter is {d} more than the probability of taking a pink counter.\n\n(a) Complete the table.\n\n(2)", f"green {dec(g)}, pink {dec(pk)}",
          ms(("P1", f"for 1 − {r} − {b} (= {dec(rest)})"), ("A1", "oe")), [f"Green + pink = {dec(rest)}", f"pink + (pink + {d}) = {dec(rest)}", f"pink = {dec(pk)}, green = {dec(g)}"], [f"Splitting {dec(rest)} equally", f"Adding {d} to both"], cw="Complete"))
    return out
def q06b():
    out = []
    for r, b, d, nb in Q06:
        N = F(nb) / F(b); assert N.denominator == 1 and N != 120
        out.append(sh("new count", f"In a bag there are only red, blue, green and pink counters.\nThe probability of taking a blue counter is {b}\n\nThere are {nb} blue counters in the bag.\n\n(b) Work out the total number of counters in the bag.\n\n(2)", str(N),
          ms(("M1", f"for {nb} ÷ {b} oe"), ("A1", "cao")), [f"{b} of the total = {nb}", f"Total = {nb} ÷ {b} = {N}"], [f"{nb} × {b}", "Using the wrong colour's probability"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="probability (missing probabilities)", method="Probabilities sum to 1; split using the difference.", profile={"answer": "decimals"}, gen=q06a, orig="0.5, 0.3")
U["Q06_U02"] = dict(type="probability (expected numbers)", method="Number ÷ probability.", profile={"answer": "integer"}, gen=q06b, orig="120")

# ---------------- Q07 segment ----------------
def q07():
    out = []
    for r in [11, 6, 14]:
        v = math.pi * r * r / 4 - r * r / 2
        out.append(sh("new radius", f"The diagram shows a sector OPQR of a circle, centre O and radius {r} cm.\nAngle POR = 90°.\nOPR is a triangle.\n\nWork out the area of the shaded segment PQR.\nGive your answer correct to 3 significant figures.\n\n____ cm²" + tot(7, 4), g3(v),
          ms(("P1", f"for the area of the triangle, eg 0.5 × {r} × {r} (= {r*r/2:g})"), ("P1", f"for the area of the circle, π × {r}² (= {math.pi*r*r:.2f}...)"), ("P1", f"for the area of the sector, eg ¼ × π × {r}² (= {math.pi*r*r/4:.2f}...)"), ("A1", f"for an answer in the range {v-0.05:.2f} to {v+0.05:.2f}")),
          [f"Sector = ¼ × π × {r}² = {math.pi*r*r/4:.3f}", f"Triangle = ½ × {r} × {r} = {r*r/2:g}", f"Segment = {v:.3f} = {g3(v)} cm²"], ["Using 2πr", "Forgetting to subtract the triangle"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "quarter circle sector OPQR, chord PR, segment PQR shaded", "length_labels": {"OP": f"{r} cm", "OR": f"{r} cm"}}], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="geometry (area of a segment)", method="Sector area minus triangle area.", profile={"answer": "3 s.f."}, gen=q07, orig="18.3")

# ---------------- Q09 inverse proportion ----------------
def q09():
    out = []
    for p1, h1, p2 in [(8, 9, 6), (10, 6, 12), (14, 3, 6)]:
        h2 = F(p1 * h1, p2); assert h2 != 4
        out.append(sh("new numbers", f"On Monday, {p1} people took {h1} hours to clean a number of cars.\nOn Tuesday, {p2} people cleaned the same number of cars.\n\nAssuming that all the people worked at the same rate,\n(a) work out how many hours the {p2} people took to clean the cars.\n\n____ hours\n\n(2)", dec(h2),
          ms(("P1", f"{p1} × {h1} ÷ {p2}"), ("A1", "cao")), [f"Total work = {p1} × {h1} = {p1*h1} person-hours", f"{p1*h1} ÷ {p2} = {dec(h2)} hours"], ["Using direct proportion", f"{h1} × {p2} ÷ {p1}"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="maths calculation (inverse proportion)", method="Person-hours stay the same.", profile={"answer": "number of hours"}, gen=q09, orig="4")

# ---------------- Q10 similar right-angled triangles ----------------
def q10():
    out = []
    for ad, db, de in [(8, 4, 1.5), (10, 5, 2.5), (6, 9, 4)]:
        k = (ad + db) / db; eb = math.sqrt(db * db - de * de); cb = k * eb; assert abs(cb - 14.14) > 0.5
        out.append(sh("new lengths", f"The diagram shows two right-angled triangles ACB and DEB.\nADB is a straight line and CEB is a straight line.\nThe right angles are at C and at E.\n\nAD = {ad:g} cm\nDE = {de:g} cm\nDB = {db:g} cm\n\nCalculate the length of CB.\nGive your answer correct to 2 decimal places.\n\n____ cm" + tot(10, 4), f"{cb:.2f}",
          ms(("P1", f"for the scale factor, eg ({ad:g} + {db:g}) ÷ {db:g} (= {k:g}) or angle DBE from sin B = {de:g}/{db:g}"), ("P1", f"for Pythagoras, eg {db:g}² − {de:g}² (= {db*db-de*de:g}) or AC = {de:g} × {k:g}"), ("P1", f"for a complete process to find CB, eg {k:g} × √{db*db-de*de:g}"), ("A1", f"{cb-0.01:.2f} to {cb+0.01:.2f}")),
          [f"EB = √({db:g}² − {de:g}²) = {eb:.4f}", f"Scale factor AB/DB = {ad+db:g}/{db:g} = {k:g}", f"CB = {k:g} × {eb:.4f} = {cb:.2f} cm"], ["Using AD/DB as the scale factor", "Adding the squares instead of subtracting"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "right-angled triangle ACB (right angle at C) containing triangle DEB (right angle at E), D on AB, E on CB", "length_labels": {"AD": f"{ad:g} cm", "DE": f"{de:g} cm", "DB": f"{db:g} cm"}}], cw="Calculate"))
    return out
U["Q10_U01"] = dict(type="geometry (similar triangles with Pythagoras)", method="Pythagoras in the small triangle, then scale.", profile={"answer": "2 d.p."}, gen=q10, orig="14.14")

# ---------------- Q11 error interval ----------------
def q11():
    out = []
    for r in ["8.2", "0.7", "15.0"]:
        v = F(r); lo, hi = v - F(1, 20), v + F(1, 20)
        out.append(sh("new value", f"Freya writes down the value of x, correct to 1 decimal place.\nShe writes x = {r}\n\nComplete the error interval for x.\n\n____ ≤ x < ____" + tot(11, 2), f"{dec(lo)} ≤ x < {dec(hi)}",
          ms(("B1", f"for {dec(lo)} in the correct position"), ("B1", f"for {dec(hi)} in the correct position")), [f"{r} ± 0.05"], [f"{r} ± 0.5", "≤ at the upper end"], cw="Complete"))
    return out
U["Q11_U01"] = dict(type="maths calculation (error intervals)", method="± half of 0.1.", profile={"answer": "decimal bounds"}, gen=q11, orig="6.35 ≤ x < 6.45")

# ---------------- Q12 indices ----------------
def q12():
    out = []
    for p, n, c in [(9, F(1, 3), 4), (8, F(1, 4), 3), (4, F(1, 2), 5)]:
        a = c ** int(1 / n); q = int(p * n)
        out.append(sh("new powers", f"(ax{sup(p)})ⁿ = {c}x{sup(q)}\n\nWork out the value of a and the value of n." + tot(12, 2), f"a = {a}, n = {fs(n)}",
          ms(("P1", f"for {p}n = {q} or a^n = {c} or one correct answer"), ("A1", "cao")), [f"Powers of x: {p}n = {q}, so n = {fs(n)}", f"a^{fs(n)} = {c}, so a = {c}^{int(1/n)} = {a}"], [f"a = {c}", "n = " + str(q * p)], cw="Work out"))
    return out
U["Q12_U01"] = dict(type="algebra (index laws)", method="Match powers of x, then the coefficient.", profile={"answer": "a and n"}, gen=q12, orig="a = 49, n = 1/2")

# ---------------- Q13 rectangle pattern ----------------
def q13():
    out = []
    for (ax, ay), L, W in [((2, 6), 7, 3), ((1, 3), 9, 4), ((4, 2), 5, 2)]:
        B = (ax + 2 * L - W, ay + 2 * L + W); C = (ax + L, ay + W); assert C != (9, 8)
        out.append(sh("new points", f"A pattern is made from four identical rectangles, each L by W where L > W.\nThe sides of the rectangles are parallel to the axes.\nFrom A, a rectangle lies flat (L across, W up); the second stands upright on its right-hand end; the third lies flat to the right of the top of the second (tops level); the fourth stands upright on the right-hand end of the third.\nA is the bottom left corner of the first rectangle, B is the top left corner of the fourth rectangle, and C is the top right corner of the first rectangle.\n\nPoint A has coordinates ({ax}, {ay})\nPoint B has coordinates ({B[0]}, {B[1]})\n\nWork out the coordinates of C.\nYou must show all your working." + tot(13, 5), f"({C[0]}, {C[1]})",
          ms(("P1", f"for an equation for the width of the pattern, eg 2L − W = {B[0]-ax}"), ("P1", f"for an equation for the height, eg 2L + W = {B[1]-ay}"), ("P1", f"(dep P2) for solving both, L = {L}, W = {W}"), ("P1", f"(dep P3) for one coordinate of C, eg {ax} + {L} or {ay} + {W}"), ("A1", "cao", "0 marks for a correct answer with no working")),
          [f"Across: 2L − W = {B[0]} − {ax} = {B[0]-ax}", f"Up: 2L + W = {B[1]} − {ay} = {B[1]-ay}", f"Add: 4L = {2*(B[0]-ax+B[1]-ay)//2}, L = {L}, W = {W}", f"C = ({ax} + {L}, {ay} + {W}) = ({C[0]}, {C[1]})"], ["Using 2L + 2W for a dimension", "Forgetting the overlap of the upright rectangles"],
          figures=[{"type": "coordinate_diagram", "description": "four identical rectangles in a staircase pattern from A up to B; C marked"}], cw="Work out"))
    return out
U["Q13_U01"] = dict(type="algebra (forming and solving simultaneous equations from a diagram)", method="Write the width and height in L and W, solve, then find C.", profile={"answer": "coordinates"}, gen=q13, orig="(9, 8)")

# ---------------- Q14 linked ratios ----------------
def q14():
    out = []
    for rel, rv, (f1, f2), (o1, o2) in [("one third as many", F(1, 3), (1, 2), (2, 1)), ("twice as many", F(2), (3, 1), (5, 3)), ("two thirds as many", F(2, 3), (4, 5), (1, 5))]:
        fg = f1 + f2; oj = fg * rv; parts = [F(f1), F(f2), oj * F(o1, o1 + o2), oj * F(o2, o1 + o2)]
        L = 1
        for p_ in parts: L = L * p_.denominator // math.gcd(L, p_.denominator)
        ints = [int(p_ * L) for p_ in parts]; g = math.gcd(*ints); ints = [i // g for i in ints]; ans = " : ".join(map(str, ints)); assert ans != "8 : 12 : 9 : 1"
        out.append(sh("new ratios", f"Olivia and Jessica have in total {rel} sweets as Fran and Gary have in total.\nFran and Gary share their sweets in the ratio {f1} : {f2}\nOlivia and Jessica share their sweets in the ratio {o1} : {o2}\n\nFran got w sweets.\nGary got x sweets.\nOlivia got y sweets.\nJessica got z sweets.\n\nFind, in its simplest form, w : x : y : z" + tot(14, 4), ans,
          ms(("P1", f"for {f1} + {f2} (= {fg}) and {o1} + {o2} (= {o1+o2}) or assigning totals for F + G and O + J"), ("P1", "for a correct multiplier linking the two totals, or the sweets for F, G or for O, J from their totals"), ("P1", "for the ratio in unsimplified form"), ("A1", "cao")),
          [f"Let F + G = {fg} parts; then O + J = {fs(oj)}", f"F, G = {f1}, {f2}; O, J = {', '.join(fs(p_) for p_ in parts[2:])}", f"Scale to whole numbers and simplify: {ans}"], ["Using the wrong total for one pair", "Not simplifying"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="maths calculation (linked ratios)", method="Pick totals that fit both ratios, share, combine and simplify.", profile={"answer": "4-part ratio"}, gen=q14, orig="8 : 12 : 9 : 1")

# ---------------- Q15 rate from a tangent ----------------
def q15():
    out = []
    for V0, T, t in [(80, 50, 10), (100, 80, 20), (45, 30, 10)]:
        r = 2 * V0 / T * (1 - t / T); pts = [[s, round(V0 * (1 - s / T) ** 2, 2)] for s in range(0, T + 1, 5)]
        out.append(sh("new graph and time", f"The graph gives the volume of water, in litres, in a container at time t seconds after the water started to flow out of the container.\nThe container starts with {V0} litres and is empty after {T} seconds.\n\nUsing the graph, work out an estimate for the rate at which the water is flowing out of the container when t = {t}\nYou must show your working.\n\n____ litres per second" + tot(15, 3), f"{r:.2f} (accept {r*0.8:.2f} to {r*1.2:.2f})",
          ms(("M1", f"for a tangent to the curve drawn at t = {t}"), ("M1", "for method to find the gradient of their tangent"), ("A1", f"for an answer in the range {r*0.8:.2f} to {r*1.2:.2f}", "dependent on a tangent; ignore negative signs")),
          [f"Draw the tangent at t = {t}", "Gradient = change in volume ÷ change in time", f"About {r:.2f} litres per second"], ["Using a chord from (0, " + str(V0) + ")", "Volume ÷ time at the point"],
          figures=[{"type": "curve_graph", "x_label": "Time (t seconds)", "y_label": "Volume (litres)", "points": pts, "smooth": True}], cw="Work out"))
    return out
U["Q15_U01"] = dict(type="algebra (gradient of a curve as a rate)", method="Draw a tangent and find its gradient.", profile={"answer": "range"}, gen=q15, orig="0.7 to 1.1")

# ---------------- Q16 tangent line ----------------
def q16():
    out = []
    for (a, b, c), ltxt, (m, k) in [((1, -1, 5), "y = 3x + 1", (3, 1)), ((2, 5, 1), "y − x + 1 = 0", (1, -1)), ((1, 4, -2), "y + 2x + 11 = 0", (-2, -11))]:
        q = sp.expand(a * x**2 + b * x + c - (m * x + k)); r = sp.solve(q, x); assert len(r) == 1; xr = r[0]; yr = m * xr + k
        out.append(sh("new curve and line", f"The curve C has equation y = {es(a*x**2+b*x+c)}\nThe line L has equation {ltxt}\n\nShow, algebraically, that C and L have exactly one point in common." + tot(16, 4), f"{es(q)} = 0 has one repeated root x = {neg_(xr)}, so one point ({neg_(xr)}, {neg_(yr)})",
          ms(("M1", f"for eliminating y, eg {es(a*x**2+b*x+c)} = {es(m*x+k)}"), ("M1", f"for rearranging to {es(q)} = 0"), ("M1", f"for factorising or solving, eg {sp.factor(q)}".replace('**2', '²').replace('*', '')), ("C1", "for a statement that there is only one solution, so only one point in common", "Must be a statement in words")),
          [f"Line: y = {es(m*x+k)}", f"{es(a*x**2+b*x+c)} = {es(m*x+k)}", f"{es(q)} = 0", f"{str(sp.factor(q)).replace('**2', '²').replace('*', '')} = 0: one repeated root, so exactly one point"], ["Not rearranging the line first", "No concluding statement"], cw="Show"))
    return out
def neg_(v): return str(v).replace('-', '−')
U["Q16_U01"] = dict(type="algebra (intersection of a line and a curve)", method="Substitute, rearrange, show a repeated root.", profile={"answer": "show that"}, gen=q16, orig="(x − 1)² = 0")

# ---------------- Q17 proportion chain ----------------
def q17():
    out = []
    for (px, py_), zv, xv in [((2, 4), 2, 768), ((3, 2), 2, 16), ((F(1, 2), 6), 3, 54)]:
        pw = int(px * py_); k = F(xv, zv ** pw)
        dx = {2: "the square", 3: "the cube", F(1, 2): "the square root"}[px]; dy = {4: "the fourth power", 2: "the square", 6: "the sixth power"}[py_]
        ans = f"x = {co(k)}z{sup(pw)}" if k.denominator == 1 else f"x = z{sup(pw)}/{k.denominator}" if k.numerator == 1 else f"x = {fs(k)}z{sup(pw)}"
        assert ans != "x = z⁶/2"
        out.append(sh("new powers and values", f"x is directly proportional to {dx} of y.\ny is directly proportional to {dy} of z.\nz = {zv} when x = {xv}\n\nFind a formula for x in terms of z." + tot(17, 4), ans,
          ms(("M1", f"for setting up an equation, eg x = ky{'²' if px == 2 else '³' if px == 3 else '^(1/2)'} or y = cz{sup(py_)}"), ("M1", "for eliminating y"), ("M1", f"for substituting x = {xv}, z = {zv} to find the constant, eg {xv} = m × {zv}{sup(pw)}"), ("A1", f"{ans} oe")),
          [f"x = m z{sup(pw)} (powers multiply: {fs(px)} × {py_} = {pw})", f"{xv} = m × {zv ** pw}, m = {fs(k)}", ans], ["Adding the powers", "Finding the constant before combining (and mixing up the constants)"], cw="Find"))
    return out
U["Q17_U01"] = dict(type="algebra (direct proportion, chained)", method="Combine the proportions, then find the constant.", profile={"answer": "formula"}, gen=q17, orig="x = z⁶/2")

# ---------------- Q18 vectors ----------------
def vtxt(ca, cb):
    t = []
    for c, s in ((ca, "a"), (cb, "b")):
        if c == 0: continue
        t.append(("− " if c < 0 else "+ ") + (co(abs(c)) + s))
    r = " ".join(t)
    return r[2:] if r.startswith("+ ") else "−" + r[2:]
def q18():
    out = []
    for c, (p, q), (r, s) in [(2, (1, 2), (1, 3)), (4, (3, 1), (2, 1)), (3, (1, 4), (3, 2))]:
        OD = (F(p, p + q), F(p, p + q)); BC = (F(-1), F(c - 1)); OE = (1 + F(r, r + s) * BC[0], 1 + F(r, r + s) * BC[1]); DE = (OE[0] - OD[0], OE[1] - OD[1])
        assert DE != (F(2, 5), F(1))
        out.append(sh("new trapezium and ratios", f"OABC is a trapezium.\nOA = a, AB = b and OC = {c}b (as vectors).\n\nD is the point on OB such that OD : DB = {p} : {q}\nE is the point on BC such that BE : EC = {r} : {s}\n\nWork out the vector DE in terms of a and b.\nGive your answer in its simplest form." + tot(18, 4), vtxt(*DE),
          ms(("P1", f"for OD = {fs(F(p,p+q))}OB or BE = {fs(F(r,r+s))}BC"), ("P1", f"for OD = {vtxt(*OD)} or BC = {vtxt(*BC)} or BE = {fs(F(r,r+s))}({vtxt(*BC)})"), ("P1", "(dep P2) for an expression for DE in terms of a and b, eg DE = DB + BE"), ("A1", f"for {vtxt(*DE)} oe")),
          [f"OB = a + b, OD = {vtxt(*OD)}", f"BC = OC − OB = {vtxt(*BC)}", f"OE = OB + {fs(F(r,r+s))}BC = {vtxt(*OE)}", f"DE = OE − OD = {vtxt(*DE)}"], ["Using the ratio as a fraction of the wrong total", "Getting BC the wrong way round"], cw="Work out"))
    return out
U["Q18_U01"] = dict(type="geometry (vectors with ratios)", method="Find OD and OE from the ratios, then DE = OE − OD.", profile={"answer": "vector"}, gen=q18, orig="(2/5)a + b")

# ---------------- Q19 iterative growth ----------------
def q19():
    out = []
    for p0, p2, y0 in [(5000, 5408, 2018), (2500, 2809, 2016), (8000, 6480, 2020)]:
        k = sp.sqrt(sp.Rational(p2, p0)); assert k.is_rational and k != sp.Rational(19, 20)
        out.append(sh("new populations", f"At the start of year n, the number of animals in a population is Pₙ\nAt the start of the following year, the number of animals is Pₙ₊₁ where\nPₙ₊₁ = kPₙ\n\nAt the start of {y0} the number of animals in the population was {p0}\nAt the start of {y0 + 2} the number of animals in the population was {p2}\n\nFind the value of the constant k." + tot(19, 3), dec(F(str(k))),
          ms(("P1", f"for initial use of the formula, eg {p2} = k²Pₙ or {p0}k"), ("P1", f"for a complete method, eg √({p2}/{p0})"), ("A1", "oe")), [f"After 2 years: {p0}k² = {p2}", f"k² = {dec(F(p2, p0))}", f"k = {dec(F(str(k)))}"], ["Dividing the change by 2", "Using k instead of k²"], cw="Find"))
    return out
U["Q19_U01"] = dict(type="algebra (iterative growth)", method="Two steps give k², then square root.", profile={"answer": "decimal"}, gen=q19, orig="0.95")

# ---------------- Q20 at least one of each ----------------
def q20():
    out = []
    for desc, a, b, ea, eb in [("a fair six-sided dice n times", "1/6", "5/6", "a six", "a number that is not a six"), ("a fair spinner with three equal sections, one red and two blue, n times", "1/3", "2/3", "red", "blue"), ("a biased coin n times. The probability of a head is 0.7", "0.7", "0.3", "a head", "a tail")]:
        ans = f"1 − ({a})ⁿ − ({b})ⁿ"
        out.append(sh("new experiment", f"Pat throws {desc}{'' if 'coin' in desc else ''}.\n\nFind an expression, in terms of n, for the probability that Pat gets at least one {ea.replace('a ', '', 1) if ea.startswith('a ') else ea} and at least one {eb.replace('a ', '', 1) if eb.startswith('a ') else eb}.".replace("Pat throws a fair spinner", "Pat spins a fair spinner") + tot(20, 2), ans,
          ms(("M1", f"for ({a})ⁿ or ({b})ⁿ oe"), ("A1", f"{ans} oe")), [f"P(all {ea.split(' ', 1)[-1]}) = ({a})ⁿ", f"P(no {ea.split(' ', 1)[-1]}) = ({b})ⁿ", f"Answer = 1 − ({a})ⁿ − ({b})ⁿ"], ["Subtracting only one of the two cases", "Using n × probability"], cw="Find"))
    return out
U["Q20_U01"] = dict(type="probability (complement, repeated trials)", method="1 minus the two 'all the same' cases.", profile={"answer": "expression in n"}, gen=q20, orig="1 − 2(1/2)ⁿ")

# ---------------- Q21 trapeziums ----------------
def q21():
    out = []
    for f, (t0, t1), lab in [(lambda t: F(t * (10 - t), 2), (1, 4), "0.5t(10 − t)"), (lambda t: F(3, 10) * t * t + 1, (2, 5), "0.3t² + 1"), (lambda t: 16 - (t - 4) ** 2, (1, 4), "16 − (t − 4)²")]:
        vs = [f(t) for t in range(t0, t1 + 1)]; A = sum(F(vs[j] + vs[j + 1], 2) for j in range(3)); assert A != F(191, 10)
        pts = [[t, float(f(t))] for t in range(0, 6)]
        out.append(sh("new graph", f"Here is a speed-time graph showing the speed, in metres per second, of an object t seconds after it started to move.\nThe curve passes through " + ", ".join(f"({p[0]}, {p[1]:g})" for p in pts) + f".\n\n(a) Using 3 trapeziums of equal width, work out an estimate for the area under the graph between t = {t0} and t = {t1}\n\n(3)", dec(A),
          ms(("M1", f"for the area of at least 1 trapezium, eg 0.5 × 1 × ({dec(vs[0])} + {dec(vs[1])})"), ("M1", "for a complete method", "Allow a maximum of 2 errors in y values"), ("A1", "cao")),
          [f"Speeds at t = {t0}..{t1}: {', '.join(dec(v) for v in vs)}", "Each trapezium: ½ × 1 × (a + b)", f"Total = {dec(A)}"], ["Using strips of the wrong width", "Starting at t = 0"],
          figures=[{"type": "curve_graph", "x_label": "Time (t seconds)", "y_label": "Speed (m/s)", "points": pts, "smooth": True}], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="algebra (area under a curve, trapezium rule)", method="Read the speeds, add trapezium areas.", profile={"answer": "decimal"}, gen=q21, orig="19.1")

# ---------------- Q22 algebraic fractions ----------------
def q22():
    out = []
    for (n1, p1, a2, c2), (n2, p2, k2, r2), r in [((10, 2, 4, 100), (5, 3, 2, 5), -5), ((6, 2, 3, 27), (2, 3, 1, 3), -3), ((8, 4, 2, 72), (4, 5, 1, -6), 6)]:
        e1 = n1 * x**p1 / (a2 * x**2 - c2); e2 = n2 * x**p2 / (k2 * (x + r2)); res = sp.simplify(e1 / e2)
        assert sp.simplify(res - 1 / (x * (x + r))) == 0
        d2 = f"{'' if k2 == 1 else k2}(x {'+' if r2 > 0 else '−'} {abs(r2)})" if k2 != 1 else f"x {'+' if r2 > 0 else '−'} {abs(r2)}"
        ans = f"1/(x(x {'+' if r > 0 else '−'} {abs(r)})), r = {neg_(r)}"
        out.append(sh("new fractions", f"Show that {n1}x{sup(p1)}/({a2}x² − {c2}) ÷ {n2}x{sup(p2)}/({d2}) can be written in the form 1/(x(x + r)) where r is an integer." + tot(22, 3), ans,
          ms(("M1", f"for inverting the second fraction and multiplying, eg {n1}x{sup(p1)}/({a2}x² − {c2}) × ({d2})/({n2}x{sup(p2)})"), ("M1", f"for factorising {a2}x² − {c2}, eg {str(sp.factor(a2*x**2-c2)).replace('*', '')}"), ("A1", "cao")),
          ["Flip the second fraction and multiply", f"Factorise {a2}x² − {c2} = {str(sp.factor(a2*x**2-c2)).replace('*', '')}", "Cancel common factors", ans], ["Not factorising the difference of two squares fully", "Cancelling terms that are added"], cw="Show that"))
    return out
U["Q22_U01"] = dict(type="algebra (algebraic fractions with division)", method="Multiply by the reciprocal, factorise, cancel.", profile={"answer": "show that, r value"}, gen=q22, orig="r = 4")

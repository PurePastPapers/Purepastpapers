"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2024 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2024_NOVEMBER_2H"
U = {}; SKIP = {}
def t3(x):
    """truncate to 3 d.p. (string)"""
    return f"{math.floor(x*1000)/1000:.3f}"
def lo_hi_1dp(v):
    """answer to 1 d.p. and an accept range like the scheme's (rounded 1 d.p. to truncated/ceil 2 d.p.)"""
    r = round(v, 1); assert abs(v*10 - math.floor(v*10) - 0.5) > 0.05, "too near a rounding boundary"
    lo = min(r, math.floor(v*100)/100); hi = max(r, math.ceil(v*100)/100)
    return r, lo, hi

# Q01 calculator
def q01():
    out = []
    for a, b, c, d in ((317.4, 28.9, 7.381, 2.6), (146.8, 23.5, 3.217, 1.9), (512.6, 47.3, 9.845, 3.4)):
        num = a - b; den = c + d*d; v = math.sqrt(num/den); dig = f"{v:.10f}"
        out.append(sh("new numbers", f"Use your calculator to work out the value of\n\n√( ({dec(a)} − {dec(b)}) / ({dec(c)} + {dec(d)}²) )\n\nWrite down all the digits on your calculator display.\n\n(Total for Question 1 is 2 marks)", dig,
          ms(("M1", f"for {dec(num, 1)} or {dec(den)} or {num/den:.6f}…, or an answer of {v:.2f}, or digits {dig.replace('.', '')[:4]}…"), ("A1", f"for {dig[:5]}…", "Answer must be given to at least 3 decimal places rounded or truncated; check the first 3 decimal places only")),
          [f"Numerator {dec(a)} − {dec(b)} = {dec(num, 1)}", f"Denominator {dec(c)} + {dec(d)}² = {dec(den)}", f"Divide: {num/den:.6f}…", f"Square root: {dig}"], ["Square rooting only the numerator", "Not squaring before adding", "Rounding too early"]))
    return out
U["Q01_U01"] = dict(type="calculator (fraction under a root)", method="Evaluate numerator and denominator, divide, root.", profile={"answer": "decimal, all digits"}, gen=q01, orig="4.643069317")

# Q02 scatter graph
OFF = (1.2, -0.8, 0.5, -1.5, 0.9, -0.3, 1.4, -1.1, 0.2, -0.6, 1.0, -1.3)
Q02P = (dict(ctx="trees", xl="Height (m)", yl="Trunk diameter (cm)", xs=(4, 5.5, 6, 7.5, 8, 9.5, 11, 12, 14, 16, 18, 19), m=2, c=6, sc=1.5, kind="positive", est=13, tol=2.5, band=2.5, xa=(4, 20), ya=(10, 50), unit="cm", what="trunk diameter of this tree", given="height of 13 m"),
        dict(ctx="cars", xl="Age (years)", yl="Value (£1000s)", xs=(1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 7, 8, 9, 10), m=-1.6, c=20, sc=0.6, kind="negative", est=6.5, tol=1, band=1, xa=(0, 10), ya=(0, 22), unit="thousand pounds", what="value of this car", given="age of 6.5 years"),
        dict(ctx="days at an ice cream kiosk", xl="Temperature (°C)", yl="Ice creams sold", xs=(12, 13, 15, 16, 18, 19, 21, 23, 24, 26, 28, 30), m=4, c=-20, sc=4, kind="positive", est=21, tol=6, band=6, xa=(10, 30), ya=(20, 110), unit="ice creams", what="number of ice creams sold", given="temperature of 21 °C"))
def q02pts(p): return [(x, round(p["m"]*x + p["c"] + o*p["sc"], 1)) for x, o in zip(p["xs"], OFF)]
def q02fig(p): return [{"type": "scatter", "x_label": p["xl"], "y_label": p["yl"], "x_axis": list(p["xa"]), "y_axis": list(p["ya"]), "points": [list(t) for t in q02pts(p)]}]
def q02stem(p): return f"The scatter graph shows information about some {p['ctx']}.\nIt shows the {p['xl'].split(' (')[0].lower()} and the {p['yl'].split(' (')[0].lower()} for each.\n\n"
def q02a():
    out = []
    for p in Q02P:
        out.append(sh("new context" + (" (negative, flipped)" if p["kind"] == "negative" else ""), q02stem(p) + "(a) What type of correlation does this scatter graph show?\n\n(1)", f"{p['kind'].capitalize()} correlation ({p['ctx']}: as {p['xl'].split(' (')[0].lower()} increases, {p["yl"].split(" (")[0].lower()} {"goes up" if p["m"] > 0 else "goes down"})",
          ms(("C1", f"cao {p['kind']}", "Ignore any description of a relationship and any reference to strength of correlation")),
          [f"The points go {'up' if p['m'] > 0 else 'down'} from left to right"], ["Describing the relationship instead of naming the correlation", "Writing 'proportional'"], figures=q02fig(p)))
    return out
def q02b():
    out = []
    for p in Q02P:
        x1 = p["xs"][1]; x2 = p["xs"][-2]; y1 = p["m"]*x1 + p["c"]; y2 = p["m"]*x2 + p["c"]; b = p["band"]
        out.append(sh("new context", q02stem(p) + "(b) Draw a line of best fit on the scatter graph.\n\n(1)", f"A straight line following the trend, roughly y = {dec(p['m'])}x {'+' if p['c'] >= 0 else '−'} {abs(p['c'])}, passing between ({x1}, {dec(y1 - b/2, 1)}) and ({x1}, {dec(y1 + b/2, 1)}) and between ({x2}, {dec(y2 - b/2, 1)}) and ({x2}, {dec(y2 + b/2, 1)})",
          ms(("C1", f"for a single straight line passing between ({x1}, {dec(y1 - b/2, 1)}) and ({x1}, {dec(y1 + b/2, 1)}) and between ({x2}, {dec(y2 - b/2, 1)}) and ({x2}, {dec(y2 + b/2, 1)})")),
          ["Draw one straight line through the middle of the points, with about as many points above as below"], ["Joining corner to corner of the grid", "A line that fits only the first few points", "Joining the dots"], figures=q02fig(p)))
    return out
def q02c():
    out = []
    for p in Q02P:
        e = p["m"]*p["est"] + p["c"]; lo, hi = e - p["tol"], e + p["tol"]
        out.append(sh("new context", q02stem(p) + f"A different one has a {p['given']}.\n\n(c) Use your line of best fit to find an estimate for the {p['what']}.\n\n(1)", f"About {dec(e, 1)} (accept {dec(lo, 1)} to {dec(hi, 1)}) {p['unit']}",
          ms(("C1", f"for an answer in the range {dec(lo, 1)} to {dec(hi, 1)}, or ft a single line of best fit with a {p['kind']} gradient")),
          [f"Go up from {p['est']} on the x-axis to the line, then across to the y-axis", f"≈ {dec(e, 1)}"], ["Misreading the scale on the y-axis", "Reading from the nearest point instead of the line"], figures=q02fig(p)))
    return out
U["Q02_U01"] = dict(type="statistics (type of correlation)", method="Trend of points.", profile={"answer": "positive/negative (flipped once)"}, gen=q02a, orig="positive")
U["Q02_U02"] = dict(type="statistics (line of best fit)", method="Straight line through the trend.", profile={"answer": "line"}, gen=q02b, orig="lobf drawn")
U["Q02_U03"] = dict(type="statistics (estimate from lobf)", method="Read off the line.", profile={"answer": "range"}, gen=q02c, orig="26.5 – 29.5")

# Q03 best value across currencies
Q03P = (("Paris", 250, F(420, 100), 400, F(840, 100), "euros", F(116, 100), "€"), ("New York", 150, F(280, 100), 500, F(1100, 100), "US dollars", F(127, 100), "$"), ("Tokyo", 180, F(360, 100), 300, F(1080), "yen", F(192), "¥"))
def q03():
    out = []
    for city, g1, p1, g2, p2, cur, r, sym in Q03P:
        lon = p1/g1*100; oth = p2/r/g2*100; best = "London" if lon < oth else city
        assert abs(lon/oth - 1) > F(5, 100)
        fp = lambda x, d=2: dec(x, d)
        out.append(sh("new city and currency" + (" (London better, flipped)" if best == "London" else ""), f"[Two price labels: Choci bar, London: {g1} g, £{fp(p1)}; Choci bar, {city}: {g2} g, {fp(p2) if cur != 'yen' else int(p2)} {cur}]\n\nIn London, a {g1} g Choci bar costs £{fp(p1)}\nIn {city}, a {g2} g Choci bar costs {fp(p2) if cur != 'yen' else int(p2)} {cur}.\n\nThe exchange rate is £1 = {dec(r)} {cur}.\n\nIn which city is the Choci bar the better value for money, in London or in {city}?\nYou must show how you get your answer.\n\n(Total for Question 3 is 3 marks)",
          f"{best}: cost per 100 g is £{float(lon):.3f} in London and £{float(oth):.3f} in {city}",
          ms(("P1", f"for one process to compare, eg currency conversion {fp(p2) if cur != 'yen' else int(p2)} ÷ {dec(r)} (= {float(p2/r):.2f}), or cost of 1 g in one place, eg £{fp(p1)} ÷ {g1} (= {float(p1/g1):.4f})"),
             ("P1", f"for a complete process to find comparable figures in the same currency, eg cost per 100 g: £{fp(p1)} ÷ {g1} × 100 (= {float(lon):.3f}) and {fp(p2) if cur != 'yen' else int(p2)} ÷ {dec(r)} ÷ {g2} × 100 (= {float(oth):.3f})", "Accept figures rounded or truncated to 2 s.f. throughout"),
             ("C1", f"for {best} supported by correct comparable values, eg £{float(lon):.2f} and £{float(oth):.2f} per 100 g", "If grams per unit cost is used, the higher figure is the better value")),
          [f"{city}: {fp(p2) if cur != 'yen' else int(p2)} ÷ {dec(r)} = £{float(p2/r):.4f}", f"Per 100 g: London £{float(lon):.4f}, {city} £{float(oth):.4f}", f"Lower cost per gram is better value: {best}"],
          ["Multiplying by the exchange rate instead of dividing", "Comparing prices without making the weights the same", "Choosing the higher grams-per-pound figure as worse value"],
          figures=[{"type": "table", "columns": ["City", "Mass", "Price"], "rows": [["London", f"{g1} g", f"£{fp(p1)}"], [city, f"{g2} g", f"{fp(p2) if cur != 'yen' else int(p2)} {cur}"]]}]))
    return out
U["Q03_U01"] = dict(type="ratio (best buy with currency)", method="Convert currency, compare like amounts.", profile={"answer": "city with figures (flipped once)"}, gen=q03, orig="Zurich")

# Q04 Venn errors
Q04P = (("even numbers between 0 and 20", [2, 6, 10, 14], [4, 8, 10, 12, 16], dict(A=[2, 6, 14], AB=[10], B=[4, 8, 12, 16, 10], out=[]), 10, "B", 18, "Sam"),
        ("multiples of 3 from 3 to 30", [3, 9, 12, 21], [6, 12, 15, 24, 27, 30], dict(A=[3, 9, 21, 12], AB=[12], B=[6, 15, 24, 27, 30], out=[]), 12, "A", 18, "Leah"),
        ("whole numbers from 1 to 10", [1, 4, 9], [2, 4, 6, 8, 10], dict(A=[1, 9], AB=[4], B=[2, 6, 8, 10, 4], out=[3, 7]), 4, "B", 5, "Omar"))
def q04():
    out = []
    for uni, A, B, d, dup, where, miss, nm in Q04P:
        univ = {"even numbers between 0 and 20": list(range(2, 20, 2)), "multiples of 3 from 3 to 30": list(range(3, 31, 3)), "whole numbers from 1 to 10": list(range(1, 11))}[uni]
        placed = d["A"] + d["AB"] + d["B"] + d["out"]
        assert set(univ) - set(placed) == {miss} and placed.count(dup) == 2 and dup in A and dup in B and dup != 17 and miss != 1
        out.append(sh("new sets and errors", f"ℰ = {{{uni}}}\nA = {{{', '.join(map(str, A))}}}\nB = {{{', '.join(map(str, B))}}}\n\n{nm} was asked to draw a Venn diagram for this information.\nHere is the answer.\n\n[Venn diagram: A only: {', '.join(map(str, d['A']))}; A and B: {', '.join(map(str, d['AB']))}; B only: {', '.join(map(str, d['B']))}; outside the circles: {', '.join(map(str, d['out'])) or '(nothing)'}]\n\nWrite down two things {nm} should do to make the answer fully correct.\n\n(Total for Question 4 is 2 marks)",
          f"1. {dup} should only be in the intersection (take {dup} out of the '{where} only' region). 2. {miss} is missing: put {miss} inside the rectangle but outside both circles.",
          ms(("C1", f"for identifying that {dup} should only be in the intersection", f"Acceptable: {dup} should only be in the middle; take {dup} out of {where} only", f"Not acceptable: take {dup} out of {where} ({dup} is in set {where}); {dup} is on twice"),
             ("C1", f"for identifying that the number {miss} is missing from the diagram, and where it goes", f"Acceptable: {miss} should be in the outside region / outside the circles", f"Not acceptable: add the remaining numbers; {miss} should be outside the Venn diagram")),
          ["List ℰ and check each number appears exactly once", f"{dup} is in both sets so goes only in the overlap", f"{miss} is in neither set so goes outside both circles"], [f"Saying 'take {dup} out of {where}' (it is in {where})", "Saying 'add the missing numbers' without naming the number", "Saying outside without saying inside the rectangle"],
          figures=[{"type": "venn", "regions": d}]))
    return out
U["Q04_U01"] = dict(type="sets (errors in a Venn diagram)", method="Check each element appears once in the right region.", profile={"answer": "two statements"}, gen=q04, orig="17 only in intersection; 1 missing")

# Q05 quadratic table and graph
Q05P = (((1, -4, 1), range(-1, 6), (0, 3)), ((1, 2, -5), range(-4, 3), (-3, 0)), ((1, -1, -4), range(-2, 5), (-1, 2)))
def q05eq(a, b, c): return f"y = x² {'+' if b > 0 else '−'} {abs(b) if abs(b) != 1 else ''}x {'+' if c > 0 else '−'} {abs(c)}".replace("  ", " ")
def q05a():
    out = []
    for (a, b, c), xr, giv in Q05P:
        ys = {x: a*x*x + b*x + c for x in xr}; ask = [x for x in xr if x not in giv]
        out.append(sh("new quadratic", f"(a) Complete the table of values for {q05eq(a, b, c)}\n\nx: {', '.join(map(str, xr))}\ny: {', '.join(str(ys[x]) if x in giv else '(blank)' for x in xr)}\n\n(2)", ", ".join(f"x = {x}: {ys[x]}" for x in ask),
          ms(("B2", f"for all 5 correct values: {', '.join(str(ys[x]) for x in ask)}"), ("(B1", "for at least 2 correct values")),
          [f"Substitute each x, eg x = {xr[0]}: ({xr[0]})² {'+' if b > 0 else '−'} {abs(b)}×({xr[0]}) {'+' if c > 0 else '−'} {abs(c)} = {ys[xr[0]]}"], ["Not bracketing a negative x when squaring", "Forcing a linear pattern"],
          figures=[{"type": "table", "columns": ["x"] + [str(x) for x in xr], "rows": [["y"] + [str(ys[x]) if x in giv else "" for x in xr]]}]))
    return out
def q05b():
    out = []
    for (a, b, c), xr, giv in Q05P:
        ys = {x: a*x*x + b*x + c for x in xr}
        out.append(sh("new quadratic", f"[The completed table for {q05eq(a, b, c)} from part (a): {', '.join(f'({x}, {ys[x]})' for x in xr)}]\n\n(b) On the grid, draw the graph of {q05eq(a, b, c)} for values of x from {xr[0]} to {xr[-1]}\n\n(2)", f"A smooth U-shaped curve through {', '.join(f'({x}, {ys[x]})' for x in xr)}",
          ms(("B2", "for a fully correct graph", "Accept freehand curves that are not line segments"), ("(B1", "ft (dep on B1 in (a)) for plotting at least 5 of the points from their table correctly")),
          ["Plot each point", "Join with a smooth curve (not straight segments)"], ["Joining points with straight lines", "A flat bottom between the lowest points"],
          figures=[{"type": "grid", "x_range": [xr[0], xr[-1]], "y_range": [min(ys.values()) - 1, max(ys.values()) + 1]}]))
    return out
U["Q05_U01"] = dict(type="graphs (quadratic table)", method="Substitute.", profile={"answer": "integers incl. negatives"}, gen=q05a, orig="5, −3, −4, 0, 5")
U["Q05_U02"] = dict(type="graphs (draw quadratic)", method="Plot and join smoothly.", profile={"answer": "curve"}, gen=q05b, orig="graph")

# Q06 compare percentage increases (flipped once)
Q06P = (("A cinema ticket", 180, 207, "A bus ticket", 250, 255, 7, "Grace"), ("A loaf of bread", 120, 138, "A pint of milk", 80, 82, 7, "Ravi"), ("A train fare", 640, 720, "A taxi fare", 900, 920, 5, "Lena"))
def q06():
    out = []
    for n1, a1, b1, n2, a2, b2, t, nm in Q06P:
        p1 = F(b1 - a1, a1)*100; p2 = F(b2 - a2, a2)*100; ratio = p1/p2; yes = ratio > t
        assert abs(ratio - t) > F(1, 4)
        out.append(sh("new prices" + ("" if yes else " (No, flipped)"), f"{n1} increased in price from {a1}p to {b1}p.\n{n2} increased in price from {a2}p to {b2}p.\n\n{nm} says,\n\"The percentage increase in the price of {n1[0].lower() + n1[1:]} is more than {t} times the percentage increase in the price of {n2[0].lower() + n2[1:]}.\"\n\nIs {nm} correct?\nYou must show all your working.\n\n(Total for Question 6 is 4 marks)",
          f"{'Yes' if yes else 'No'}: {dec(p1, 2)}% and {dec(p2, 2)}%, and {dec(p1, 2)} ÷ {dec(p2, 2)} = {float(ratio):.2f} which is {'more' if yes else 'less'} than {t}",
          ms(("P1", f"for start to a process to find a percentage increase, eg {b1} − {a1} (= {b1 - a1}) or {b2} − {a2} (= {b2 - a2}) or {b1}/{a1} or {b2}/{a2}"), ("P1", f"for process to find a % increase, eg {b1 - a1}/{a1} × 100 (= {dec(p1, 2)}) or {b2 - a2}/{a2} × 100 (= {dec(p2, 2)})"), ("P1", "for processes to find both % increases"), ("C1", f"for {'Yes' if yes else 'No'} supported by correct figures, eg {dec(p1, 2)} ÷ {dec(p2, 2)} = {float(ratio):.2f} or {dec(p2, 2)} × {t} = {float(p2*t):.2f}", "Accept use of rounded and truncated figures")),
          [f"{n1}: {b1 - a1}/{a1} × 100 = {dec(p1, 2)}%", f"{n2}: {b2 - a2}/{a2} × 100 = {dec(p2, 2)}%", f"{dec(p1, 2)} ÷ {dec(p2, 2)} = {float(ratio):.2f}", f"{'Yes' if yes else 'No'}"],
          ["Dividing by the new price", "Forgetting to subtract 100%", "Comparing the increases in pence", "Rounding the percentages too early"]))
    return out
U["Q06_U01"] = dict(type="percentages (compare percentage increases)", method="% increase = increase ÷ original × 100; compare ratio.", profile={"answer": "yes/no with figures (flipped once)"}, gen=q06, orig="Yes")

# Q07 isosceles triangle area
Q07P = (((2, 8), (4, -1), (2, 7), 50), ((2, 12), (4, -1), (2, 1), 64), ((2, 4), (4, -7), (2, 7), 48))
def lin(a, b): return f"{a}x {'+' if b > 0 else '−'} {abs(b)}"
def q07():
    out = []
    for ac, bc, ab, per in Q07P:
        x = F(ac[1] - bc[1], bc[0] - ac[0]); L = [ac[0]*x + ac[1], bc[0]*x + bc[1], ab[0]*x + ab[1]]
        assert L[0] == L[1] and sum(L) == per
        h = math.sqrt(L[0]**2 - (L[2]/2)**2); assert abs(h - round(h)) < 1e-9; area = F(L[2])*int(round(h))/2; assert area != 240 and is_int(area)
        out.append(sh("new expressions and perimeter", f"[Diagram: triangle ABC with AC = {lin(*ac)}, BC = {lin(*bc)}, AB = {lin(*ab)}]\n\nIn the diagram, all measurements are in centimetres.\n\nAC = BC\n\nThe perimeter of the triangle is {per} cm.\n\nWork out the area of the triangle.\n\n(Total for Question 7 is 5 marks)", f"{area} cm²",
          ms(("P1", f"for forming an appropriate equation, eg {lin(*ac)} = {lin(*bc)} or the sum of the sides = {per}"), ("P1", f"(dep P1) for process to isolate terms in x, eg {bc[0] - ac[0]}x = {ac[1] - bc[1]} or x = {dec(x)}"), ("P1", f"for correct application of Pythagoras, eg {L[0]}² − ({L[2]}/2)², or a correct trig statement for an angle"), ("P1", f"for process to find the area, eg {L[2]} × {int(round(h))} ÷ 2, or ½ × {L[0]} × {L[2]} × sin(angle)"), ("A1", "cao")),
          [f"{lin(*ac)} = {lin(*bc)} gives x = {dec(x)}", f"Sides: AC = BC = {L[0]}, AB = {L[2]} (check perimeter {per})", f"Height = √({L[0]}² − {L[2]//2 if is_int(F(L[2], 2)) else dec(F(L[2], 2))}²) = {int(round(h))}", f"Area = ½ × {L[2]} × {int(round(h))} = {area} cm²"],
          ["Not halving the base before Pythagoras", "Using a slant side as the height", "Adding the squares in Pythagoras"],
          figures=[{"type": "triangle", "AC": lin(*ac), "BC": lin(*bc), "AB": lin(*ab), "equal_sides": ["AC", "BC"]}]))
    return out
U["Q07_U01"] = dict(type="algebra and geometry (isosceles triangle area)", method="Equate equal sides, find lengths, Pythagoras for height, area.", profile={"answer": "integer cm²"}, gen=q07, orig="240")

# Q08 standard form k
def sf(m, e): return f"{dec(m)} × 10^{e}".replace("-", "−")
def q08():
    out = []
    for (m1, e1), (m2, e2) in (((F(15, 10), -13), (F(24, 10), -21)), ((F(14, 10), -8), (F(32, 10), -15)), ((F(21, 10), -11), (F(56, 10), -18))):
        q = m1/m2; e = e1 - e2
        while q < 1: q *= 10; e -= 1
        assert terminates(q) and 1 <= q < 10
        out.append(sh("new numbers", f"{sf(m1, e1)} = k × ({sf(m2, e2)})\n\nWork out the value of k.\nGive your answer in standard form.\n\n(Total for Question 8 is 2 marks)", sf(q, e),
          ms(("M1", f"for (k =) ({sf(m1, e1)}) ÷ ({sf(m2, e2)}) or for the digits {dec(q).replace('.', '')}"), ("A1", "cao", f"Rounded answers such as {sf(round(float(q), 1), e)} score M1A0")),
          [f"k = ({sf(m1, e1)}) ÷ ({sf(m2, e2)})", f"{dec(m1)} ÷ {dec(m2)} = {dec(m1/m2)}, powers 10^{e1 - e2}", f"k = {sf(q, e)}"], ["Multiplying instead of dividing", "Dividing the wrong way round", "Not adjusting to standard form"]))
    return out
U["Q08_U01"] = dict(type="standard form (rearrange and divide)", method="k = LHS ÷ coefficient; adjust to standard form.", profile={"answer": "a × 10^n, terminating"}, gen=q08, orig="3.125 × 10^7")

# Q09 two regular polygons, show not a square
def q09():
    out = []
    for n, name in ((10, "10-sided polygons (decagons)"), (12, "12-sided polygons (dodecagons)"), (15, "15-sided polygons")):
        ia = F((n - 2)*180, n); abc = 360 - 2*ia; assert is_int(abc) and abc != 90 and abc != 80
        out.append(sh("new polygon", f"[Diagram: two congruent regular {n}-sided polygons meet at vertex B; A is a vertex of the first polygon and C a vertex of the second, both next to B; D completes quadrilateral ABCD in the gap between them]\n\nThe diagram shows two congruent regular {name}.\nABCD is a quadrilateral.\n\nShow that ABCD is not a square.\n\n(Total for Question 9 is 3 marks)", f"Interior angle = {ia}°, so angle ABC = 360 − {ia} − {ia} = {abc}°, which is not 90°, so ABCD is not a square",
          ms(("M1", f"for method to find the interior angle, eg ({n} − 2) × 180 ÷ {n} (= {ia}), or exterior angle 360 ÷ {n} (= {F(360, n)})"), ("M1", f"for a complete method to find angle ABC, eg 360 − {ia} − {ia} (= {abc}) or {F(360, n)} × 2 (= {abc}), or angle sum assuming a square, eg 90 + {ia} + {ia} (= {90 + 2*ia})"), ("A1", f"for complete solution with correct conclusion, eg interior angle of a square is 90, not {abc}")),
          [f"Interior angle = ({n} − 2) × 180 ÷ {n} = {ia}", f"Angle ABC = 360 − 2 × {ia} = {abc}", f"{abc} ≠ 90 so not a square"], ["Assuming another polygon touches AD", "Using the exterior angle as the interior angle", "No conclusion"], cw="Show that"))
    return out
U["Q09_U01"] = dict(type="angles (regular polygons, show)", method="Interior angle, angles round a point.", profile={"answer": "angle ≠ 90"}, gen=q09, orig="80 ≠ 90")

# Q10 simultaneous equations
def eqs(a, b, c): return f"{a}x {'+' if b > 0 else '−'} {abs(b)}y = {c}"
def q10():
    out = []
    for e1, e2 in (((4, -3, 6), (6, 5, -29)), ((2, -7, 7), (4, 3, -20)), ((6, -4, 17), (8, 3, -19))):
        x, y = sp.symbols('x y'); s = sp.solve([e1[0]*x + e1[1]*y - e1[2], e2[0]*x + e2[1]*y - e2[2]], [x, y]); X, Y = F(str(s[x])), F(str(s[y]))
        assert X < 0 and Y < 0 and not is_int(X) and is_int(Y) and (X, Y) != (F(-5, 2), -6)
        out.append(sh("new equations", f"Use algebra to solve the simultaneous equations\n\n{eqs(*e1)}\n{eqs(*e2)}\n\nYou must show all your working.\n\n(Total for Question 10 is 4 marks)", f"x = {dec(X)}, y = {Y}",
          ms(("M1", "for a correct method to eliminate one variable (condone one arithmetic error)"), ("A1", f"for either x = {dec(X)} or y = {Y} oe"), ("M1", "(dep M1) for substituting the found value into one of the equations or a correct method after starting again"), ("A1", f"for x = {dec(X)} and y = {Y} oe", "SCB2 for both correct answers if no more than 1 mark awarded; SCB1 for one correct answer if no marks awarded")),
          ["Scale to match coefficients of one variable", "Add or subtract to eliminate", f"Solve: x = {dec(X)}, then y = {Y}"], ["Subtracting when the signs mean you should add", "Sign errors with negatives", "No algebraic working"]))
    return out
U["Q10_U01"] = dict(type="algebra (linear simultaneous equations)", method="Elimination.", profile={"answer": "negative decimal x, negative integer y"}, gen=q10, orig="x = −2.5, y = −6")

# Q11 enlargement fractional sf
Q11P = ((F(1, 2), (-3, -1), [(-1, 3), (1, 3), (1, 1)]), (F(3, 4), (-6, -3), [(-3, 3), (0, 3), (0, -3)]), (F(1, 3), (-5, -2), [(-4, 0), (-3, 0), (-3, -1)]))
def q11():
    out = []
    for k, C, Bv in Q11P:
        Av = [(C[0] + (b[0] - C[0])/k, C[1] + (b[1] - C[1])/k) for b in Bv]
        assert all(is_int(a[0]) and is_int(a[1]) for a in Av) and k != F(2, 3)
        Av = [(int(a[0]), int(a[1])) for a in Av]
        out.append(sh("new scale factor and centre", f"[Grid: triangle A has vertices {', '.join(map(str, Av))}; triangle B has vertices {', '.join(map(str, Bv))}]\n\nDescribe fully the single transformation that maps triangle A onto triangle B.\n\n(Total for Question 11 is 2 marks)", f"Enlargement, scale factor {fs(k)}, centre ({C[0]}, {C[1]})",
          ms(("C2", f"for enlargement, scale factor {fs(k)} oe, centre ({C[0]}, {C[1]})", "Award no marks if more than one transformation is given"), ("(C1", "for 2 of the 3 aspects")),
          ["Compare corresponding sides: B is smaller", f"Scale factor = length on B ÷ length on A = {fs(k)}", f"Ray lines through corresponding vertices meet at ({C[0]}, {C[1]})"], [f"Giving the scale factor as {fs(1/k)} (A from B)", "Assuming an enlargement must make the shape bigger", "Giving a negative scale factor"],
          figures=[{"type": "grid", "x_range": [-7, 7], "y_range": [-4, 8], "shapes": {"A": Av, "B": Bv}}]))
    return out
U["Q11_U01"] = dict(type="transformations (describe fractional enlargement)", method="Scale factor = image ÷ object; ray lines for centre.", profile={"answer": "enlargement, fraction sf, negative centre"}, gen=q11, orig="enlargement sf 2/3 centre (−4, −2)")

# Q12 cylinder and cube equal mass
Q12P = ((4, 6, "aluminium", F(27, 10), "copper", F(896, 100)), (5, 4, "iron", F(787, 100), "lead", F(113, 10)), (2, 9, "brass", F(85, 10), "aluminium", F(27, 10)))
def q12():
    out = []
    for r, H, m1, d1, m2, d2 in Q12P:
        V = math.pi*r*r*H; M = V*float(d1); V2 = M/float(d2); h = V2**(1/3); a, lo, hi = lo_hi_1dp(h)
        out.append(sh("new sizes and densities", f"[Diagram: a solid cylinder with base radius {r} cm and height {H} cm; a solid cube with side length h cm]\n\nThe diagram shows a solid cylinder with base radius {r} cm and height {H} cm.\nIt also shows a solid cube with side length h cm.\n\nThe cylinder is made from {m1} with a density of {dec(d1)} g/cm³\nThe cube is made from {m2} with a density of {dec(d2)} g/cm³\n\nThe mass of the cylinder is equal to the mass of the cube.\n\nWork out the value of h.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 12 is 5 marks)", f"{a:.1f}",
          ms(("P1", f"for a process to find the volume of the cylinder, eg π × {r}² × {H} (= {V:.2f}…)", f"Can be implied by {r*r*H}π"), ("P1", f"for process to find the mass of the cylinder, eg {V:.2f} × {dec(d1)} (= {M:.2f}…)"), ("P1", f"for process to find the volume of the cube, eg {M:.2f} ÷ {dec(d2)} (= {V2:.2f}…)"), ("P1", f"for process to find the side length, eg ∛{V2:.2f}"), ("A1", f"for answer in range {lo:g} to {hi:g}")),
          [f"Cylinder volume = π × {r}² × {H} = {V:.4f}", f"Mass = {V:.4f} × {dec(d1)} = {M:.4f} g", f"Cube volume = {M:.4f} ÷ {dec(d2)} = {V2:.4f}", f"h = ∛{V2:.4f} = {h:.4f} = {a:.1f}"],
          ["Finding a surface area instead of the volume", "Dividing by 3 instead of cube rooting", "Multiplying by the second density instead of dividing"],
          figures=[{"type": "solids", "cylinder": {"radius": r, "height": H}, "cube": {"side": "h"}}]))
    return out
U["Q12_U01"] = dict(type="compound measures (density, equal masses)", method="V cyl, mass, V cube, cube root.", profile={"answer": "1 d.p."}, gen=q12, orig="5.9")

# Q13 proportion
Q13A = (((3, 6, 9, 12), (2, 7, 12, 17), "Ben", 5, 3), ((2, 5, 8, 11), (6, 15, 24, 33), "Mia", 9, 3), ((1, 3, 5, 7), (5, 11, 17, 23), "Kofi", 6, 2))
def q13a():
    out = []
    for xs, ys, nm, dy, dx in Q13A:
        rs = [F(y, x) for x, y in zip(xs, ys)]; prop = len(set(rs)) == 1
        assert all(ys[i + 1] - ys[i] == dy for i in range(3)) and all(xs[i + 1] - xs[i] == dx for i in range(3))
        ans = (f"Yes: y ÷ x = {fs(rs[0])} every time ({', '.join(f'{y} ÷ {x}' for x, y in zip(xs, ys))}), so y = {fs(rs[0])}x" if prop else f"No: y ÷ x is not constant, eg {ys[0]} ÷ {xs[0]} = {dec(rs[0], 2) if not terminates(rs[0]) else dec(rs[0])} but {ys[1]} ÷ {xs[1]} = {dec(rs[1], 2) if not terminates(rs[1]) else dec(rs[1])} (the graph would not pass through (0, 0))")
        out.append(sh("new table" + (" (Yes, flipped)" if prop else ""), f"Here is a table of values of x and y.\n\nx: {', '.join(map(str, xs))}\ny: {', '.join(map(str, ys))}\n\n{nm} says that y is directly proportional to x because the value of y increases by {dy} as the value of x increases by {dx}\n\n(a) Is {nm} correct?\nYou must give a reason for your answer.\n\n(1)", ans,
          ms(("C1", f"for {'Yes' if prop else 'No'} with reason", f"Acceptable: {'y ÷ x is the same each time; y = ' + fs(rs[0]) + 'x' if prop else f'{ys[0]} ÷ {xs[0]} ≠ {ys[1]} ÷ {xs[1]}; it would not pass through (0, 0)'}", "Not acceptable: they increase by the same number; they have the same constant")),
          [f"Check y ÷ x for at least two pairs: {fs(rs[0])}, {fs(rs[1])}", "Proportional only if the ratio is constant"], ["Using equal increases as the reason", "Checking only one pair"],
          figures=[{"type": "table", "columns": ["x"] + list(map(str, xs)), "rows": [["y"] + list(map(str, ys))]}]))
    return out
Q13B = (("p", "d", 72, 81, F(1225, 100)), ("Q", "h", 60, 144, F(676, 100)), ("A", "r", 150, 25, F(196, 100)))
def q13b():
    out = []
    for w, t, w0, t0, t1 in Q13B:
        k = F(w0)/int(math.isqrt(t0)); s1 = F(str(math.sqrt(float(t1)))); w1 = k*s1; assert is_int(w1) and s1*s1 == t1 and w1 != 49
        out.append(sh("new letters and values", f"{w} is directly proportional to the square root of {t}.\n\n{w} = {w0} when {t} = {t0}\n\n(b)(i) Calculate the value of {w} when {t} = {dec(t1)}\n\n(3)", str(w1),
          ms(("M1", f"for stating a correct relationship, eg {w} = k × √{t} or {w0} = k × √{t0}", "Condone the use of 'α' instead of '=' for both M marks"), ("M1", f"for method to find the constant, eg {w0} ÷ √{t0} (= {fs(k)})", "Award of this mark implies the previous mark"), ("A1", "cao")),
          [f"{w} = k√{t}", f"{w0} = k × {math.isqrt(t0)} so k = {fs(k)}", f"{w} = {fs(k)} × √{dec(t1)} = {fs(k)} × {dec(s1)} = {w1}"], [f"Using {t} instead of √{t}", f"Working out {w0} × √{t0} instead of ÷"]))
    return out
def q13c():
    out = []
    for w, t, w0, t0, t1 in Q13B:
        out.append(sh("new letters", f"{w} is directly proportional to the square root of {t}.\n{w} = {w0} when {t} = {t0}\n\n(b)(ii) On the axes, sketch a graph to show the relationship between {w} and {t}.\n[Axes: {t} horizontal, {w} vertical, origin O]\n\n(1)", f"A curve starting at O, increasing, with the gradient decreasing (shape of {w} = k√{t}), eg through ({t0}, {w0})",
          ms(("C1", f"for a sketch of the shape {w} = k√{t}: starts at the origin, increasing, gradient decreasing")),
          ["Square-root graph: through (0, 0), rises steeply then flattens"], ["Drawing a straight line through the origin", "Drawing a curve that gets steeper"], figures=[{"type": "axes", "x": t, "y": w}]))
    return out
U["Q13_U01"] = dict(type="proportion (test direct proportion)", method="Constant ratio y/x.", profile={"answer": "yes/no with reason (flipped once)"}, gen=q13a, orig="No")
U["Q13_U02"] = dict(type="proportion (square root)", method="w = k√t, find k, substitute.", profile={"answer": "integer"}, gen=q13b, orig="49")
U["Q13_U03"] = dict(type="proportion (sketch square-root graph)", method="Shape of y = k√x.", profile={"answer": "sketch"}, gen=q13c, orig="sketch")

# Q14 league games
def q14():
    out = []
    for n, t, sport in ((12, 3, "hockey"), (8, 5, "netball"), (16, 2, "rugby")):
        g = n*(n - 1)*t//2; assert g != 180
        out.append(sh("new numbers", f"There are {n} {sport} teams in a league.\nEach team plays every other team {['', 'once', 'twice'][t] if t <= 2 else f'{t} times'}.\n\nWork out the total number of games played.\n\n(Total for Question 14 is 2 marks)", str(g),
          ms(("M1", f"for {n} × {n - 1} × {t} (= {n*(n - 1)*t}) or {n} × {n - 1} × {t} ÷ 2 or {n} × {n - 1} ÷ 2 (= {n*(n - 1)//2}) or ({n - 1} × {t}) + ({n - 2} × {t}) + … + (1 × {t})"), ("A1", "cao")),
          [f"Pairs of teams: {n} × {n - 1} ÷ 2 = {n*(n - 1)//2}", f"Each pair plays {t} times: {n*(n - 1)//2} × {t} = {g}"], ["Not halving (counting each game twice)", f"Using {n} × {n} × {t}"]))
    return out
U["Q14_U01"] = dict(type="counting (product rule, pairs)", method="n(n − 1)/2 pairs × games per pair.", profile={"answer": "integer"}, gen=q14, orig="180")

# Q15 sequences
def q15a():
    out = []
    for a, b, c in ((3, 4, -2), (4, 3, -5), (2, 7, -6)):
        seq = [a*n*n + b*n + c for n in range(1, 6)]; assert (a, b, c) != (5, 2, -4)
        ex = f"{a}n² + {b}n {'+' if c > 0 else '−'} {abs(c)}"
        out.append(sh("new sequence", f"Here are the first five terms of a quadratic sequence.\n\n{'    '.join(map(str, seq))}\n\n(a) Find an expression, in terms of n, for the nth term of this sequence.\n\n(3)", ex,
          ms(("M1", f"for a correct start, eg constant 2nd difference {2*a} and n², or states 2a = {2*a} or 3a + b = {seq[1] - seq[0]}"), ("M1", f"for working with {a}n², eg {a}n² and the sequence {', '.join(str(seq[i] - a*(i + 1)**2) for i in range(3))}, …, or 2a = {2*a} and 3a + b = {seq[1] - seq[0]}"), ("A1", f"for {ex} oe")),
          [f"First differences: {', '.join(str(seq[i + 1] - seq[i]) for i in range(4))}", f"Second difference {2*a} so {a}n²", f"Subtract {a}n²: {', '.join(str(seq[i] - a*(i + 1)**2) for i in range(5))} = {b}n {'+' if c > 0 else '−'} {abs(c)}", ex], [f"Using {2*a}n² instead of {a}n²", "Errors subtracting the n² terms", "Giving the linear part only"]))
    return out
def q15b():
    out = []
    for u1, u2 in ((7, 4), (11, 3), (4, 3)):
        k = F(u2, u1 + 1); u3 = k*u2 + k; u4 = k*u3 + k; assert terminates(u4) and not is_int(u4) and u4 != F(6, 5)
        out.append(sh("new terms", f"The terms of a different sequence are given by the rule u(n+1) = k × u(n) + k where k is a constant.\n\nGiven that u1 = {u1} and u2 = {u2}\n\n(b) find the value of u4\n\n(3)", dec(u4),
          ms(("M1", f"for substituting values, eg {u2} = k × {u1} + k or {u2} = k({u1} + 1) (k = {dec(k)})"), ("M1", f"for (u3 =) {dec(k)} × {u2} + {dec(k)} (= {dec(u3)})"), ("A1", f"for {dec(u4)} oe")),
          [f"{u2} = {u1}k + k = {u1 + 1}k so k = {dec(k)}", f"u3 = {dec(k)} × {u2} + {dec(k)} = {dec(u3)}", f"u4 = {dec(k)} × {dec(u3)} + {dec(k)} = {dec(u4)}"], ["Not knowing how to solve for k", "Giving u3 instead of u4", "Forgetting the + k"]))
    return out
U["Q15_U01"] = dict(type="sequences (quadratic nth term)", method="Second difference, subtract an², linear rest.", profile={"answer": "an² + bn − c"}, gen=q15a, orig="5n² + 2n − 4")
U["Q15_U02"] = dict(type="sequences (iterative rule with unknown k)", method="Form equation for k, iterate.", profile={"answer": "terminating decimal"}, gen=q15b, orig="1.2")

# Q16 histogram completion
Q16P = ((80, 12, F(20, 10), F(4, 10), "pupils", "", "km", "cycled"), (50, 8, F(12, 10), F(5, 10), "runners", "", "km", "ran"), (70, 9, F(17, 10), F(6, 10), "drivers", "", "miles", "drove"))
def q16():
    out = []
    for N, f0, fd2, fd4, who, _, unit, verb in Q16P:
        f2 = fd2*10; f4 = fd4*20; rest = N - f0 - f2 - f4; assert rest > 0 and rest % 2 == 0; each = rest//2
        fd1 = F(each, 5); fd3 = F(each, 10); assert (fd1, fd3) != (F(28, 10), F(14, 10))
        out.append(sh("new totals and bars", f"[Histogram, frequency density against distance ({unit}): bars drawn for 0–5 (fd {dec(F(f0, 5))}), 10–20 (fd {dec(fd2)}) and 30–50 (fd {dec(fd4)}); no bars yet for 5–10 and 20–30]\n\nThe histogram gives information about the distances that {N} {who} {verb} on one day.\nThe histogram is incomplete.\n\n{f0} of the {who} {verb} between 0 {unit} and 5 {unit}.\nNone of the {who} {verb} more than 50 {unit}.\n\nThe number of {who} who {verb} between 5 {unit} and 10 {unit} is the same as the number who {verb} between 20 {unit} and 30 {unit}.\n\nComplete the histogram.\n\n(Total for Question 16 is 4 marks)",
          f"Bar 5–10 at frequency density {dec(fd1)} and bar 20–30 at frequency density {dec(fd3)} ({each} {who} in each)",
          ms(("M1", f"for method to use area to find at least one other frequency (not {f0}), eg 10 × {dec(fd2)} (= {f2}) or 20 × {dec(fd4)} (= {f4})"), ("M1", f"for method to find the unknown frequencies, eg ({N} − {f0} − {f2} − {f4}) ÷ 2 (= {each})", "Condone one error in reading FD"), ("M1", f"ft for method to find an unknown frequency density, eg {each} ÷ 5 (= {dec(fd1)}) or {each} ÷ 10 (= {dec(fd3)}), or one correct bar drawn"), ("C1", "cao")),
          [f"Frequencies: 10–20: 10 × {dec(fd2)} = {f2}; 30–50: 20 × {dec(fd4)} = {f4}", f"Remaining: {N} − {f0} − {f2} − {f4} = {rest}, so {each} in each class", f"fd: {each} ÷ 5 = {dec(fd1)}, {each} ÷ 10 = {dec(fd3)}"],
          ["Plotting frequency instead of frequency density", "Drawing both new bars at the same height", "Misreading the frequency density scale"],
          figures=[{"type": "histogram", "x_label": f"Distance ({unit})", "bars": [[0, 5, float(F(f0, 5))], [10, 20, float(fd2)], [30, 50, float(fd4)]], "missing": [[5, 10], [20, 30]]}]))
    return out
U["Q16_U01"] = dict(type="statistics (complete a histogram)", method="Frequency = fd × width; share the rest; fd = f ÷ width.", profile={"answer": "two bar heights"}, gen=q16, orig="fd 2.8 and 1.4")

# Q17 algebraic fractions show k/y
Q17P = (((10, 2), 12, 3, ((1, 13), 6)), ((10, 3), 14, 2, ((2, 23), 7)), ((6, 2), 15, 3, ((1, 3), 5)))
def q17():
    out = []
    x, y = sp.symbols('x y', positive=True)
    for (a, b), L, q, ((c, d), M) in Q17P:
        e = (a*x - b*y)/(L*x*y) + 1/(q*x) - (c*y - d*x)/(M*x*y); k = sp.simplify(e*y); assert k.is_integer and k != 2
        t1 = f"({a}x − {'' if b == 1 else b}y)/({L}xy)"; t3 = f"({'' if c == 1 else c}y − {d}x)/({M}xy)"
        n2 = L//q; n3 = L//M
        out.append(sh("new fractions", f"Show that {t1} + 1/({q}x) − {t3} simplifies to k/y where k is an integer.\n\n(Total for Question 17 is 3 marks)", f"{k}/y: over {L}xy the numerator is {a}x − {b}y + {n2}y − {n3*c}y + {n3*d}x = {a + n3*d}x, and {a + n3*d}x/({L}xy) = {k}/y",
          ms(("M1", f"for use of a common denominator for 2 correct fractions, eg {n2}y/({L}xy) or {n3}({'' if c == 1 else c}y − {d}x)/({L}xy) oe"), ("M1", f"for a correct method to write as a single fraction, eg ({a}x − {b}y + {n2}y − {n3*c}y + {n3*d}x)/({L}xy) or {a + n3*d}x/({L}xy)", "If seen in steps all arithmetic must be correct"), ("C1", f"for correct working leading to {k}/y")),
          [f"Common denominator {L}xy", f"1/({q}x) = {n2}y/({L}xy); {t3} = {n3}({'' if c == 1 else c}y − {d}x)/({L}xy)", f"Numerator: {a}x − {b}y + {n2}y − {n3*c}y + {n3*d}x = {a + n3*d}x", f"{a + n3*d}x/({L}xy) = {k}/y"],
          ["Sign error subtracting the last fraction (the two negatives)", "Not multiplying every term of the numerator", "Adding denominators"], cw="Show that"))
    return out
U["Q17_U01"] = dict(type="algebra (add/subtract algebraic fractions, show)", method="Common denominator, expand, simplify.", profile={"answer": "k/y"}, gen=q17, orig="2/y")

# Q18 circle proof
Q18P = (("P, Q and R", "QP = QR", "Prove that OQ bisects angle PQR.", "P", "Q", "R", "angle PQO = angle RQO, so OQ bisects angle PQR"),
        ("A, B and C", "BA = BC", "Prove that angle OAB = angle OCB.", "A", "B", "C", "angle OAB = angle OCB (corresponding angles of congruent triangles)"),
        ("D, E and F", "ED = EF", "Prove that angle DOE = angle FOE.", "D", "E", "F", "angle DOE = angle FOE"))
def q18():
    out = []
    for pts, giv, task, A, B, C, concl in Q18P:
        out.append(sh("new labels / different conclusion", f"[Diagram: {pts} are three points on a circle, centre O; chords {B}{A} and {B}{C} are drawn]\n\n{pts} are three points on a circle, centre O.\n\n{giv}\n\n{task}\n\n(Total for Question 18 is 3 marks)",
          f"{A}{B} = {C}{B} (given), O{A} = O{C} (radii of the circle), O{B} is common, so triangles {A}{B}O and {C}{B}O are congruent (SSS); therefore {concl}",
          ms(("M1", f"begins proof to show that triangles {A}{B}O and {C}{B}O are congruent by giving one pair of equal sides with reason"), ("M1", "for a different pair of equal sides with reason"), ("C1", f"for full proof that triangles {A}{B}O and {C}{B}O are congruent (SSS) and therefore {concl}", f"{A}{B} = {C}{B} (given); {B}O is common; O{A} = O{C} radii of circle")),
          [f"{A}{B} = {C}{B} (given)", f"O{A} = O{C} (radii)", f"O{B} common", "SSS congruence", concl], ["Stating only one pair of equal sides", "Missing reasons such as 'radii'", "Assuming the result"], cw="Prove"))
    return out
U["Q18_U01"] = dict(type="geometric proof (congruence in a circle)", method="SSS with radii and common side.", profile={"answer": "proof"}, gen=q18, orig="proof")

# Q19 bounds suitable accuracy
Q19P = ((260, 5, F(94, 10), F(29, 10)), (520, 5, F(76, 10), F(24, 10)), (1530, 10, F(74, 10), F(23, 10)))
def sig(x, s):
    if x == 0: return 0
    d = s - 1 - math.floor(math.log10(abs(x))); return round(x, d)
def q19():
    out = []
    for w, wa, a, c in Q19P:
        wl, wu = w - F(wa, 2), w + F(wa, 2); al, au = a - F(5, 100), a + F(5, 100); cl, cu = c - F(5, 100), c + F(5, 100)
        lo = wl/(au - cl); hi = wu/(al - cu)
        s = max(sf_ for sf_ in (1, 2, 3) if sig(float(lo), sf_) == sig(float(hi), sf_)); ans = sig(float(lo), s); assert s == 1 and ans != 60
        ans = int(ans)
        out.append(sh("new values", f"T = w / (a − c)\n\nw = {w} correct to the nearest {wa}\na = {dec(a)} correct to 2 significant figures.\nc = {dec(c)} correct to 2 significant figures.\n\nBy considering bounds, calculate the value of T to a suitable degree of accuracy.\nYou must show all your working and give a reason for your final answer.\n\n(Total for Question 19 is 5 marks)", f"{ans}: lower bound {float(lo):.4f}… and upper bound {float(hi):.4f}… both round to {ans} (1 s.f.)",
          ms(("B1", f"for {dec(wl)} or {dec(wu)} or {dec(al)} or {dec(au)} or {dec(cl)} or {dec(cu)}"), ("M1", f"for a correct process to find a bound for T, eg {dec(wl)} ÷ ({dec(au)} − {dec(cl)}) or {dec(wu)} ÷ ({dec(al)} − {dec(cu)})"), ("M1", "for a correct process to find both the lower and upper bound for T"), ("A1", f"(dep on all previous marks) for {float(lo):.4f}… and {float(hi):.4f}…", "Accept bounds rounded or truncated to at least 4 s.f."), ("C1", f"for {ans} from {float(lo):.4f}… and {float(hi):.4f}… and statement that both LB and UB round to {ans}")),
          [f"w: {dec(wl)} to {dec(wu)}; a: {dec(al)} to {dec(au)}; c: {dec(cl)} to {dec(cu)}", f"LB of T = {dec(wl)} ÷ ({dec(au)} − {dec(cl)}) = {float(lo):.4f}", f"UB of T = {dec(wu)} ÷ ({dec(al)} − {dec(cu)}) = {float(hi):.4f}", f"Both round to {ans} to 1 s.f. (not to 2 s.f.)"],
          ["Using all lower or all upper bounds in the subtraction", f"Bounds of w as {w} ± {wa}", "No reason for the degree of accuracy"]))
    return out
U["Q19_U01"] = dict(type="bounds (suitable degree of accuracy, subtraction in denominator)", method="UB of a − LB of c etc; compare rounded bounds.", profile={"answer": "integer to 1 s.f."}, gen=q19, orig="60")

# Q20 pyramid
def q20():
    out = []
    for VF, th in ((6, 48), (10, 59), (9, 44)):
        FC = VF/math.tan(math.radians(th)); MC = 1.5*FC; s = MC/math.sin(math.radians(60)); a, lo, hi = lo_hi_1dp(s); assert a != 10.8
        out.append(sh("new height and angle", f"[Diagram: solid pyramid VABC with equilateral base ABC; M is the midpoint of AB; F is on MC; V is vertically above F]\n\nVABC is a solid pyramid.\nABC is an equilateral triangle.\n\nM is the midpoint of AB.\nF is the point on MC such that MF : FC = 1 : 2\n\nThe vertex V is vertically above F.\nVA = VB = VC\n\nVF = {VF} cm      Angle VCM = {th}°\n\nWork out the side length of the equilateral triangle ABC.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 20 is 3 marks)", f"{a:.1f} cm",
          ms(("P1", f"for process to find FC, eg tan {th} = {VF}/FC (FC = {FC:.4f}…)"), ("P1", f"for process that will lead to the side length, eg sin 60 = ({FC:.3f} × 1.5)/BC or cos 30 = ({FC:.3f} × 1.5)/BC or ({FC:.3f} × 1.5)² + (0.5x)² = x²"), ("A1", f"for answer in range {lo:g} to {hi:g}")),
          [f"FC = {VF} ÷ tan {th} = {FC:.4f}", f"MC = 1.5 × FC = {MC:.4f}", f"Side = MC ÷ sin 60 = {s:.4f} = {a:.1f} cm"], ["Finding VC instead of FC", "Using MC = 2 × FC", "Using the wrong angle in triangle MBC"],
          figures=[{"type": "pyramid", "VF": VF, "angle_VCM": th, "ratio_MF_FC": "1:2"}]))
    return out
U["Q20_U01"] = dict(type="3D trigonometry (pyramid)", method="tan for FC, ratio for MC, trig for side.", profile={"answer": "1 d.p."}, gen=q20, orig="10.8")

# Q21 right angle at R(k, k + m)
Q21P = (((-2, 5), (6, -4), 4), ((-5, 6), (5, -7), -2), ((-5, 2), (3, -3), 2))
def q21():
    out = []
    k = sp.symbols('k')
    for (p1, p2), (q1, q2), m in Q21P:
        eq = sp.expand((k - p1)*(k - q1) + (k + m - p2)*(k + m - q2)); r = sorted(sp.solve(eq, k)); assert len(r) == 2 and all(x.is_rational for x in r) and [str(x) for x in r] != ["-6", "7/2"]
        A, B, C = sp.Poly(eq, k).all_coeffs(); rs = [dec(F(str(x))) for x in r]
        Rk = f"(k, k {'+' if m > 0 else '−'} {abs(m)})"; ry = f"k {'+' if m > 0 else '−'} {abs(m)}"
        out.append(sh("new points", f"The point P has coordinates ({p1}, {p2})\nThe point Q has coordinates ({q1}, {q2})\n\nThe point R has coordinates {Rk}\n\nGiven that angle PRQ is a right angle,\n\nfind the possible values of k.\nYou must show all your working.\n\n(Total for Question 21 is 5 marks)", f"k = {rs[0]} or k = {rs[1]}",
          ms(("P1", f"for process to find gradient of PR or QR, eg ({ry} − {p2})/(k − {p1}) or ({ry} − ({q2}))/(k − {q1}), or start to use Pythagoras, eg PR² = (k − ({p1}))² + ({ry} − {p2})²", "Condone missing bracket for first P1 only"), ("P1", "for forming a correct equation, eg product of the gradients = −1, or PR² + RQ² = PQ²"), ("P1", f"for writing in the form ak² + bk + c (= 0), eg {A}k² {'+' if B >= 0 else '−'} {abs(B)}k {'+' if C >= 0 else '−'} {abs(C)} (= 0)"), ("P1", f"(dep P3) for factorising or use of the formula for {A}k² {'+' if B >= 0 else '−'} {abs(B)}k {'+' if C >= 0 else '−'} {abs(C)} = 0"), ("A1", "cao", "SCB4 for correct answer coming from consistent use of reciprocals of gradients")),
          [f"Gradient PR = ({ry} − {p2})/(k − ({p1})), gradient QR = ({ry} − ({q2}))/(k − {q1})", "Product = −1", f"(k − ({p1}))(k − {q1}) + ({ry} − {p2})({ry} − ({q2})) = 0", f"{A}k² {'+' if B >= 0 else '−'} {abs(B)}k {'+' if C >= 0 else '−'} {abs(C)} = 0", f"k = {rs[0]} or {rs[1]}"],
          ["Sign errors with the negative coordinates", "Using reciprocal gradients instead of negative reciprocal", "Errors expanding many squared brackets (Pythagoras route)"]))
    return out
U["Q21_U01"] = dict(type="coordinate geometry (perpendicular gradients, quadratic)", method="Product of gradients −1 → quadratic in k.", profile={"answer": "negative integer and positive half"}, gen=q21, orig="−6, 3.5")

# Q22 counters probability
Q22P = ((F(2, 3), 24, "blue", "green", "Jack"), (F(3, 4), 36, "red", "white", "Aisha"), (F(4, 7), 28, "black", "yellow", "Tom"))
def q22():
    out = []
    for p, n, c1, c2, nm in Q22P:
        R = p*n; Y = n - R; assert is_int(R) and Y != 26
        R, Y = int(R), int(Y); Pr = F(R*(R - 1) + Y*(Y - 1), n*(n - 1)); b = p.denominator; a = p.numerator; x = n//b
        out.append(sh("new fraction and probability", f"There are only {c1} counters and {c2} counters in a bag.\n{fs(p)} of the counters are {c1}.\n\n{nm} takes at random two counters from the bag.\n\nThe probability that the two counters are the same colour is {fs(Pr)}\n\nWork out the number of {c2} counters in the bag.\nYou must show all your working.\n\n(Total for Question 22 is 5 marks)", str(Y),
          ms(("P1", f"for a correct 2nd probability, eg ({a}x − 1)/({b}x − 1) or ({b - a}x − 1)/({b}x − 1) (with {b}x counters)"), ("P1", f"for a correct product, eg {a}x/{b}x × ({a}x − 1)/({b}x − 1) or {b - a}x/{b}x × ({b - a}x − 1)/({b}x − 1)", "Award of this mark implies P2"), ("P1", f"for process to form an equation, eg {a}x/{b}x × ({a}x − 1)/({b}x − 1) + {b - a}x/{b}x × ({b - a}x − 1)/({b}x − 1) = {fs(Pr)}", "Award of this mark implies P3"), ("P1", "for process to eliminate fractions and reduce the equation to linear or quadratic form"), ("A1", "cao")),
          [f"Let there be {b}x counters: {a}x {c1}, {b - a}x {c2}", f"P(same) = [{a}x({a}x − 1) + {b - a}x({b - a}x − 1)] / [{b}x({b}x − 1)] = {fs(Pr)}", f"Solve: x = {x}", f"{c2} counters = {b - a} × {x} = {Y}"],
          ["Working with numbers only (no algebra)", "Using one product instead of two", "Replacing the first counter"]))
    return out
U["Q22_U01"] = dict(type="probability (without replacement, algebraic)", method="Form and solve an equation for the total.", profile={"answer": "integer"}, gen=q22, orig="26")

ER = {
 "Q01_U01": ["Square rooting only the numerator (examiner report)"],
 "Q02_U01": ["Explaining the relationship instead of naming the correlation (examiner report)"],
 "Q02_U02": ["Joining the bottom-left corner of the grid to the top-right corner (examiner report)", "A line that fits the early points but not all of them (examiner report)"],
 "Q02_U03": ["Misreading the scale on the vertical axis (examiner report)"],
 "Q03_U01": ["Using grams per unit cost and choosing the higher figure as worse value (examiner report)"],
 "Q04_U01": ["Saying only 'remove it from the set' when the number belongs in that set (examiner report)", "Saying 'include the other numbers' without naming the missing number (examiner report)", "Saying 'put it outside' without saying inside the rectangle (examiner report)"],
 "Q05_U01": ["Missing a bracket around a negative x on the calculator (examiner report)", "Trying to make the table fit a linear pattern (examiner report)"],
 "Q05_U02": ["Line segments instead of a curve, or a missed point (examiner report)"],
 "Q06_U01": ["Using the new value instead of the original as the denominator (examiner report)", "Correct figures but the wrong conclusion (examiner report)", "Rounding the percentages early and reaching the wrong conclusion (examiner report)"],
 "Q07_U01": ["Not halving the base when finding the height (examiner report)"],
 "Q08_U01": ["Multiplying or dividing the wrong way round after rearranging (examiner report)", "Errors converting to standard form (examiner report)"],
 "Q09_U01": ["Assuming another polygon is joined along AD (examiner report)"],
 "Q10_U01": ["Adding when you should subtract (or the reverse) to eliminate (examiner report)"],
 "Q11_U01": ["Giving the scale factor the wrong way up (eg 1 ÷ k) by mixing up object and image (examiner report)", "A negative scale factor (examiner report)", "Inaccurate ray lines giving a decimal centre (examiner report)"],
 "Q12_U01": ["Finding a surface area, or radius × height, instead of the volume (examiner report)", "Dividing by 3 or square rooting instead of cube rooting (examiner report)"],
 "Q13_U01": ["Checking y ÷ x for only one pair (examiner report)"],
 "Q13_U02": ["Using t instead of √t (examiner report)", "Multiplying instead of dividing to find k (examiner report)"],
 "Q13_U03": ["Drawing a straight line through the origin (examiner report)"],
 "Q14_U01": ["Not halving for games counted twice (examiner report)", "Using n × n × games (examiner report)"],
 "Q15_U02": ["Not knowing how to solve for k (examiner report)", "Giving u3 instead of u4 (examiner report)"],
 "Q16_U01": ["Drawing the second new bar at the same height as the first (examiner report)", "Misreading the frequency density of a given bar (examiner report)"],
 "Q17_U01": ["Sign error with the two negatives in the last fraction (examiner report)"],
 "Q18_U01": ["Stating only a single pair of equal sides (examiner report)"],
 "Q19_U01": ["Using all upper or all lower bounds for T (examiner report)", "Wrong bounds for w (examiner report)"],
 "Q20_U01": ["Finding VC instead of FC (examiner report)"],
 "Q21_U01": ["Errors with the many terms and negative signs on the Pythagoras route (examiner report)"],
 "Q22_U01": ["Working only with numerical probabilities (examiner report)", "Using only one product instead of two (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

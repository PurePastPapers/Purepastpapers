"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2022 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2022_JUNE_3H"
U = {}
x = sp.symbols('x')
SKIP = {"Q08_U02": "1-mark interpretation: the gradient is the cost per unit; the answer is the same fact whatever the numbers.",
        "Q09_U02": "1-mark explanation of the power-of-a-power rule (multiply, not square the index); same fact whatever the numbers.",
        "Q15_U01": "Geometric proof with no numbers (angles in the same segment, vertically opposite angles); any shadow is the same proof."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def neg(v): return str(v).replace('-', '−')
def es(e):
    s = str(sp.expand(e)).replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def g3(v): return f"{v:#.3g}".rstrip('.') if v < 1000 else str(int(float(f"{v:.3g}")))
def lin(a, b, v="x"):
    s = ("" if a == 1 else ("−" if a == -1 else neg(a))) + v
    return s + ("" if b == 0 else (f" + {b}" if b > 0 else f" − {-b}"))
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(k): return ''.join('⁻' if c == '-' else SUP[int(c)] for c in str(k))

# Q01 Pythagoras (shorter side)
def q01():
    out = []
    for hyp, leg in [("6.5", "6"), ("12.5", "12"), ("14.5", "10")]:
        v = F(hyp) ** 2 - F(leg) ** 2; r = sp.sqrt(sp.Rational(v.numerator, v.denominator)); assert r.is_rational; r = F(str(r))
        out.append(sh("new lengths", f"Here is a right-angled triangle.\nThe hypotenuse is {hyp} cm.\nOne of the other sides is {leg} cm.\nThe third side is x cm.\n\nWork out the value of x." + tot(1, 2), dec(r),
          ms(("M1", f"for correct use of Pythagoras, eg {hyp}² − {leg}² (= {dec(v)}) or {leg}² + x² = {hyp}²"), ("A1", f"for {dec(r)} oe")), [f"x² = {hyp}² − {leg}² = {dec(v)}", f"x = √{dec(v)} = {dec(r)}"], ["Adding the squares", "Forgetting to square root"],
          figures=[{"type": "triangle", "right_angle": True, "labels": {"hypotenuse": f"{hyp} cm", "side": f"{leg} cm", "third side": "x cm"}, "caption": "Diagram NOT accurately drawn"}], cw="Work out"))
    return out
U["Q01_U01"] = dict(type="geometry (Pythagoras)", method="Subtract the squares, then square root.", profile={"answer": "decimal (1 d.p.)"}, gen=q01, orig="7.5")

# Q02 substitution and rearranging
def q02a():
    out = []
    for L, a, c, v, val in [("P", 3, -20, "k", -4), ("W", 5, 7, "n", -2), ("H", 2, -50, "t", -6)]:
        T = a * val ** 2 + c
        out.append(sh("new formula", f"{L} = {a}{v}² {'+' if c > 0 else '−'} {abs(c)}\n\n(a) Work out the value of {L} when {v} = {neg(val)}\n\n(2)", str(T),
          ms(("M1", f"for ({L} =) {a} × ({neg(val)})² {'+' if c > 0 else '−'} {abs(c)} or {a} × ({neg(val)})² = {a*val**2}"), ("A1", "cao")), [f"({neg(val)})² = {val**2}", f"{a} × {val**2} = {a*val**2}", f"{a*val**2} {'+' if c > 0 else '−'} {abs(c)} = {neg(T)}"], [f"Squaring {a}{v} instead of {v}", f"Using −{val**2} for ({neg(val)})²"], cw="Work out"))
    return out
def q02b():
    out = []
    for s, t, a, b in [("w", "q", 5, -2), ("k", "r", 7, 9), ("s", "t", 4, -11)]:
        ans = f"{t} = ({s} {'−' if b > 0 else '+'} {abs(b)})/{a}"
        out.append(sh("new formula", f"(b) Make {t} the subject of the formula {s} = {lin(a, b, t)}\n\n(2)", ans,
          ms(("M1", f"for a correct first step, eg {s} {'−' if b > 0 else '+'} {abs(b)} = {a}{t} or {s}/{a} = {t} {'+' if b > 0 else '−'} {F(abs(b), a)}"), ("A1", f"for {ans} oe")), [f"{s} {'−' if b > 0 else '+'} {abs(b)} = {a}{t}", ans], [f"Dividing only {s} by {a}", "Using the wrong inverse operation"], cw="Make the subject"))
    return out
U["Q02_U01"] = dict(type="algebra (substitution)", method="Square the negative first, then multiply and add.", profile={"answer": "integer"}, gen=q02a, orig="25")
U["Q02_U02"] = dict(type="algebra (rearranging formulae)", method="Undo the addition, then divide.", profile={"answer": "formula"}, gen=q02b, orig="p = (d − 4)/3")

# Q03 counters ratio
def q03():
    out = []
    for (A, B, C), k, sgn, d, tot_ in [(("Aisha", "Ben", "Cara"), 3, -1, 4, 66), (("Dev", "Ella", "Finn"), 2, 1, 6, 46), (("Gina", "Hal", "Iris"), 4, -1, 12, 60)]:
        n = F(tot_ - sgn * d, 1 + 2 * k); assert n.denominator == 1; n = int(n); Cn = k * n + sgn * d; p = F(Cn, n); assert terminates(p) and p.denominator != 1 and p != F(3, 2)
        rel = f"{d} counters {'more' if sgn > 0 else 'less'} than {B}"
        times = {2: "twice", 3: "three times", 4: "four times"}[k]
        out.append(sh("new people and numbers", f"{A}, {B} and {C} are playing a game with counters.\n{A} has some counters.\n{B} has {times} as many counters as {A}.\n{C} has {rel}.\nIn total they have {tot_} counters.\n\nthe number of counters {A} has : the number of counters {C} has = 1 : p\n\nWork out the value of p." + tot(3, 5), dec(p),
          ms(("P1", f"for 3 algebraic expressions, eg n, {k}n, {k}n {'+' if sgn > 0 else '−'} {d}"), ("P1", f"for n + {k}n + {k}n {'+' if sgn > 0 else '−'} {d} = {tot_}"), ("P1", f"for starting to solve, eg {1+2*k}n = {tot_ - sgn*d} (n = {n})"), ("P1", f"for {n} : {Cn} oe"), ("A1", f"for {dec(p)} oe (accept 1 : {dec(p)})")),
          [f"{A} = n, {B} = {k}n, {C} = {k}n {'+' if sgn > 0 else '−'} {d}", f"{1+2*k}n {'+' if sgn > 0 else '−'} {d} = {tot_}, n = {n}", f"{C} has {Cn}", f"1 : {Cn}/{n} = 1 : {dec(p)}"], ["Giving the ratio as n : number rather than 1 : p", f"Using {B}'s number instead of {C}'s"], cw="Work out"))
    return out
U["Q03_U01"] = dict(type="algebra (forming and solving equations, ratio)", method="Write each amount in n, sum to the total, solve, then write as 1 : p.", profile={"answer": "decimal"}, gen=q03, orig="1.5")

# Q04 best buy (flipped: pack shop with discount is cheaper)
def q04():
    out = []
    for N, item, (an, ap), (bn, bp, pc) in [(15, "rolls of wallpaper", (3, 27), (5, 50, 15)), (20, "tins of paint", (4, 44), (5, 60, 10)), (18, "bags of compost", (6, 75), (3, 40, 8))]:
        Ac = F(N, an) * ap; Bn = F(N, bn) * bp; Bc = Bn * (1 - F(pc, 100)); assert Bc < Ac and Ac.denominator == 1
        out.append(sh("new prices, cheaper shop flipped", f"Jo is going to buy {N} {item}.\nHere is some information about the cost from each of two shops.\n\nShop A: {an} {item.split(' of ')[0]} for £{ap}\nShop B: pack of {bn} {item.split(' of ')[0]}, normal price £{bp}; {pc}% off the normal price\n\nJo wants to buy the {N} {item} as cheaply as possible.\nShould Jo buy from Shop A or from Shop B?\nYou must show how you get your answer." + tot(4, 4), f"Shop B: £{float(Bc):.2f} compared with £{int(Ac)} at Shop A",
          ms(("P1", f"for the cost of {N} from Shop A, eg {N//an} × {ap} (= {int(Ac)}), or the cost of {N} from Shop B at normal price, eg {N//bn} × {bp} (= {int(Bn)})"), ("P1", f"for a first step with the discount, eg {pc/100:g} × {int(Bn)} (= {float(Bn*F(pc,100)):g}) or {1-pc/100:g}"), ("P1", f"for the full cost at Shop B, eg {int(Bn)} × {1-pc/100:g} (= {float(Bc):.2f})"), ("C1", f"for Shop B with {int(Ac)} and {float(Bc):.2f} (or matching unit costs)")),
          [f"Shop A: {N} ÷ {an} = {N//an} lots × £{ap} = £{int(Ac)}", f"Shop B: {N} ÷ {bn} = {N//bn} packs × £{bp} = £{int(Bn)}", f"{pc}% off: £{int(Bn)} × {1-pc/100:g} = £{float(Bc):.2f}", f"£{float(Bc):.2f} < £{int(Ac)}, so Shop B"], ["Taking the discount off only one pack", "Comparing a different number of items at each shop"], cw="Should"))
    return out
U["Q04_U01"] = dict(type="number (best buy with percentage discount)", method="Cost the same number at each shop, apply the discount, compare.", profile={"answer": "shop choice with money"}, gen=q04, orig="Chic Decor (180 vs 184.80)")

# Q05 frequency polygon mistakes
Q05 = [
 ("masses, in grams, of some apples", "Mass (m grams)", "m", [(0, 20, 8), (20, 40, 14), (40, 60, 22), (60, 80, 12), (80, 100, 4)],
  "The vertical axis is labelled 0, 5, 10, 15, 25, 30 at equal spaces. The points are plotted at (10, 8), (30, 14), (50, 22), (70, 12) and (100, 4) and joined with straight lines.",
  "the vertical scale is not linear (20 is missing between 15 and 25)", "the last point is plotted at (100, 4) instead of the midpoint (90, 4)"),
 ("times, in minutes, some people waited for a bus", "Time (t minutes)", "t", [(0, 5, 6), (5, 10, 18), (10, 15, 25), (15, 20, 9), (20, 25, 3)],
  "Both axes have linear scales. The points are plotted at (2.5, 6), (7.5, 18), (12.5, 20), (17.5, 9) and (22.5, 3) and joined with straight lines, and the last point is also joined back to the first point.",
  "the point for 10 < t ≤ 15 is plotted at a frequency of 20 instead of 25", "the polygon is closed: the last point should not be joined to the first"),
 ("heights, in cm, of some plants", "Height (h cm)", "h", [(0, 10, 12), (10, 20, 30), (20, 30, 21), (30, 40, 16), (40, 50, 7)],
  "Both axes have linear scales. The points are plotted at (10, 12), (20, 30), (30, 12), (40, 16) and (50, 7) and joined with straight lines.",
  "the points are plotted at the ends of the classes instead of at the midpoints (5, 15, 25, 35, 45)", "the frequency for 20 < h ≤ 30 is plotted as 12 instead of 21"),
]
def q05():
    out = []
    for what, xl, v, rows, desc, m1, m2 in Q05:
        tab = "\n".join(f"| {a} < {v} ≤ {b} | {f} |" for a, b, f in rows)
        out.append(sh("new data and new mistakes", f"The table gives information about the {what}.\n\n| {xl} | Frequency |\n{tab}\n\nAmos draws a frequency polygon for the information in the table.\n{desc}\n\nWrite down two mistakes that Amos has made." + tot(5, 2), f"1: {m1}; 2: {m2}",
          ms(("C2", f"for two different correct mistakes, eg {m1}; {m2}"), ("C1", "for one correct mistake")), ["Check each plotted point is at (class midpoint, frequency)", "Check both scales go up in equal steps", "Check the ends are not joined"], ["Saying the polygon should start at the origin", "Saying the points should be at the class ends"],
          figures=[{"type": "graph", "description": desc, "x_label": xl, "y_label": "Frequency"}], cw="Write down"))
    return out
U["Q05_U01"] = dict(type="statistics (frequency polygons)", method="Check points at (midpoint, frequency), linear scales, not closed.", profile={"answer": "two written mistakes"}, gen=q05, orig="40 missing from frequency scale; point (50, 5) should be (45, 5)")

# Q06 average speed
def q06():
    out = []
    for (t1, v1), (t2, v2), tA in [((20, 6), (30, 10), 40), ((24, 5), (36, 10), 50), ((30, 8), (45, 12), 65)]:
        d = F(t1, 60) * v1 + F(t2, 60) * v2; s = d / F(tA, 60); assert terminates(s) and s != 10
        out.append(sh("new times and speeds", f"Jessica runs for {t1} minutes at an average speed of {v1} miles per hour.\nShe then runs for {t2} minutes at an average speed of {v2} miles per hour.\nIt takes Amy {tA} minutes to run the same total distance that Jessica runs.\n\nWork out Amy’s average speed.\nGive your answer in miles per hour." + tot(6, 4), dec(s),
          ms(("P1", f"for distance = speed × time for one part, eg {v1} × {t1}/60 (= {dec(F(t1,60)*v1)})"), ("P1", f"for the total distance, {dec(d)} miles"), ("P1", f"for {dec(d)} ÷ {dec(F(tA,60))} oe"), ("A1", "cao")),
          [f"{v1} × {t1}/60 = {dec(F(t1,60)*v1)} miles", f"{v2} × {t2}/60 = {dec(F(t2,60)*v2)} miles", f"Total {dec(d)} miles", f"{dec(d)} ÷ {tA}/60 = {dec(s)} mph"], ["Averaging the two speeds", "Using minutes as hours"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="ratio (speed, distance, time)", method="Find each distance, add, divide by Amy's time in hours.", profile={"answer": "decimal or integer speed"}, gen=q06, orig="10")

# Q07 trapezium area show that
def q07():
    out = []
    for tq, h, sr, rv in [(1, 6, 2, 4), (3, 2, 5, 7), (2, 6, 4, 3)]:
        qu = sp.expand(sr * x + rv - tq * x); A = sp.expand(sp.Rational(1, 2) * h * x * (qu + rv)); target = es(A)
        assert sp.Poly(A, x).degree() == 2
        def t(c): return "x" if c == 1 else f"{c}x"
        out.append(sh("new lengths", f"The diagram shows rectangle STUV.\nTQU and SRV are straight lines.\nAll measurements are in cm.\nTQ = {t(tq)}, ST = {t(h)}, SR = {t(sr)} and RV = {rv}.\n\nThe area of trapezium QUVR is A cm²\n\nShow that A = {target}" + tot(7, 3), f"QU = {es(qu)}; A = ½ × {t(h)} × (({es(qu)}) + {rv}) = {target}",
          ms(("M1", f"for QU = {t(sr)} + {rv} − {t(tq)} (= {es(qu)}) or the area of rectangle STUV, {t(h)}({t(sr)} + {rv})"), ("M1", f"for ½ × {t(h)} × ({es(qu)} + {rv}) or rectangle minus trapezium TQRS"), ("C1", "for correct algebra to the given form")),
          [f"QU = TU − TQ = {t(sr)} + {rv} − {t(tq)} = {es(qu)}", f"A = ½ × {t(h)} × ({es(qu)} + {rv})", f"A = {target}"], ["Using TQ for QU", "Forgetting the ½"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "rectangle STUV (T top left, U top right, S bottom left, V bottom right); Q on TU, R on SV; trapezium QUVR shaded", "length_labels": {"TQ": t(tq), "ST": t(h), "SR": t(sr), "RV": str(rv)}}], cw="Show that"))
    return out
U["Q07_U01"] = dict(type="algebra (area expressions, show that)", method="Find QU, use the trapezium formula, expand.", profile={"answer": "show that"}, gen=q07, orig="A = 2x² + 20x")

# Q08 gradient from graph
def q08():
    out = []
    for what, X, Y in [("gas", 200, 36), ("water", 80, 20), ("electricity", 150, 18)]:
        g = F(Y, X); assert g != F(7, 50)
        out.append(sh("new graph", f"A company charges the same fixed amount for each unit of {what} used.\nDavid uses a graph to work out the total cost of the {what} he has used.\nThe graph is a straight line from (0, 0) to ({X}, {Y}), with number of units used across and cost (£) up.\n\n(a) Work out the gradient of the straight line.\n\n(2)", dec(g),
          ms(("M1", f"for a method to find the gradient, eg {Y} ÷ {X} using readings from the graph"), ("A1", f"for {dec(g)} (accept {dec(g - F(5,1000))} to {dec(g + F(5,1000))})")), [f"Gradient = rise ÷ run = {Y} ÷ {X}", f"= {dec(g)}"], ["Dividing run by rise", "Reading the scales wrongly"],
          figures=[{"type": "line_graph", "lines": [{"from": [0, 0], "to": [X, Y]}], "x_label": "Number of units used", "y_label": "Cost (£)"}], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="algebra (gradient as rate)", method="Rise over run from two points on the line.", profile={"answer": "decimal"}, gen=q08, orig="0.14")

# Q09a index laws
def q09():
    out = []
    for top, a, b in [(300, 120, 80), (420, 180, 100), (500, 220, 120)]:
        e = F(top - a - b, 2); assert e.denominator == 1 and e != 60
        out.append(sh("new powers", f"(a) Express √(10{sup(top)} ÷ (10{sup(a)} × 10{sup(b)})) as a power of 10\n\n(3)", f"10{sup(int(e))}",
          ms(("M1", f"for a correct first step, eg 10{sup(a)} × 10{sup(b)} = 10{sup(a+b)} or √10{sup(top)} = 10{sup(top//2)}"), ("M1", f"for √10{sup(top-a-b)} or 10{sup(top-a-b)}"), ("A1", "cao")), [f"10{sup(a)} × 10{sup(b)} = 10{sup(a+b)}", f"10{sup(top)} ÷ 10{sup(a+b)} = 10{sup(top-a-b)}", f"√10{sup(top-a-b)} = 10{sup(int(e))}"], ["Multiplying the powers instead of adding", "Square rooting the power wrongly (taking the square root of the index number)"], cw="Express"))
    return out
U["Q09_U01"] = dict(type="number (index laws)", method="Add powers, subtract powers, halve for the square root.", profile={"answer": "power of 10"}, gen=q09, orig="10⁶⁰")

# Q10 reverse percentages
def q10():
    out = []
    for V, p1, p2 in [(25000, 20, 15), (30000, 8, 5), (20000, 10, 20)]:
        m = (1 - F(p1, 100)) * (1 - F(p2, 100)) ** 2; end = V * m; assert end.denominator == 1
        out.append(sh("new percentages", f"Jane bought a new car three years ago.\nAt the end of the first year the value of the car had decreased by {p1}%\nThe value of the car then decreased by {p2}% each year for the next two years.\nAt the end of the three years, the value of the car was £" + f"{int(end):,}".replace(",", " ") + "\n\nWork out the value of the car when Jane bought it three years ago." + tot(10, 3), str(V),
          ms(("P1", f"for use of {dec(1-F(p1,100))} or {dec(1-F(p2,100))}"), ("P1", f"for {dec(1-F(p2,100))}² × {dec(1-F(p1,100))} (= {dec(m)}) oe"), ("A1", "cao")), [f"Multiplier {dec(1-F(p1,100))} × {dec(1-F(p2,100))}² = {dec(m)}", f"{int(end)} ÷ {dec(m)} = {V}"], [f"Adding {p1 + 2*p2}% back on", "Multiplying instead of dividing"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="ratio (reverse percentages, repeated change)", method="Combine the multipliers, then divide.", profile={"answer": "integer money"}, gen=q10, orig="24000")

# Q11 product rule
def q11():
    out = []
    for nm, items in [("Leah", [(12, "tops"), (4, "skirts"), (6, "pairs of shoes")]), ("Omar", [(9, "shirts"), (7, "ties"), (4, "jackets")]), ("Priya", [(14, "T-shirts"), (3, "pairs of shorts"), (5, "caps")])]:
        n = items[0][0] * items[1][0] * items[2][0]; assert n != 240
        one = [f"1 {w.split(' ')[0] if not w.startswith('pairs') else 'pair of ' + w.split(' of ')[1]}" for _, w in items]
        one = [o[:-1] if o.endswith('s') and not o.startswith('1 pair') else o for o in one]
        out.append(sh("new clothes", f"{nm} has\n" + "\n".join(f"{c} {w}" for c, w in items) + f"\n\n{nm} chooses an outfit to wear.\nAn outfit is {one[0]}, {one[1]} and {one[2]}.\n\nWork out how many different outfits {nm} can choose." + tot(11, 2), str(n),
          ms(("M1", f"for {items[0][0]} × {items[1][0]} × {items[2][0]}"), ("A1", "cao")), [f"{items[0][0]} × {items[1][0]} × {items[2][0]} = {n}"], ["Adding the numbers", "Multiplying only two of them"], cw="Work out"))
    return out
U["Q11_U01"] = dict(type="number (product rule for counting)", method="Multiply the numbers of choices.", profile={"answer": "integer"}, gen=q11, orig="240")

# Q12 two right-angled triangles
def q12():
    out = []
    for dc, adc, abc in [(6, 40, 25), (9, 55, 30), (7.5, 35, 18)]:
        ac = dc * math.tan(math.radians(adc)); ab = ac / math.sin(math.radians(abc)); assert g3(ab) != "23.4"
        out.append(sh("new lengths and angles", f"ABC and ACD are right-angled triangles.\nD, C and B lie on a straight line, with C between D and B, and AC is perpendicular to DB.\n\nDC = {dc:g} cm\nAngle ADC = {adc}°\nAngle ABC = {abc}°\n\nWork out the length of AB.\nGive your answer correct to 3 significant figures." + tot(12, 3), g3(ab),
          ms(("M1", f"for a relationship to find AC, eg AC = {dc:g} × tan {adc} (= {ac:.4f}...)"), ("M1", f"for a relationship to find AB, eg sin {abc} = \"{ac:.4f}\" ÷ AB"), ("A1", f"for answer in the range {float(g3(ab))-0.05:.2f} to {float(g3(ab))+0.05:.2f}".rstrip('0'))),
          [f"AC = {dc:g} tan {adc}° = {ac:.4f}", f"AB = AC ÷ sin {abc}° = {ab:.4f}", f"AB = {g3(ab)} cm"], ["Using cos instead of sin for AB", "Using DC as the side opposite the angle at B"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "triangle ADB with A at the top; C on DB with AC perpendicular to DB; right angle at C", "length_labels": {"DC": f"{dc:g} cm"}, "angle_labels": {"ADC": f"{adc}°", "ABC": f"{abc}°"}}], cw="Work out"))
    return out
U["Q12_U01"] = dict(type="geometry (trigonometry in two triangles)", method="Find the shared side with tan, then the hypotenuse with sin.", profile={"answer": "decimal (3 s.f.)"}, gen=q12, orig="23.4")

# Q13 column vectors
def cv(v): return f"({neg(v[0])} over {neg(v[1])})"
def q13():
    out = []
    for a, (k1, k2), b in [((5, -2), (2, 3), (3, -1)), ((-3, 4), (3, 2), (-5, 2)), ((1, 5), (4, 3), (-2, 6))]:
        r = (k1 * a[0] - k2 * b[0], k1 * a[1] - k2 * b[1])
        out.append(sh("new vectors", f"a and b are vectors such that\na = {cv(a)} and {k1}a − {k2}b = {cv(r)}\n\nFind b as a column vector." + tot(13, 3), cv(b),
          ms(("M1", f"for {k1}{cv(a)} − {k2}b = {cv(r)} or for {cv((k1*a[0], k1*a[1]))}"), ("M1", f"for {k2}b = {cv((k2*b[0], k2*b[1]))} oe, or one element correct"), ("A1", "cao")),
          [f"{k1}a = {cv((k1*a[0], k1*a[1]))}", f"{k2}b = {k1}a − {cv(r)} = {cv((k2*b[0], k2*b[1]))}", f"b = {cv(b)}"], ["Sign error when rearranging", f"Forgetting to divide by {k2}"], cw="Find"))
    return out
U["Q13_U01"] = dict(type="geometry (column vectors)", method="Work out k1a, rearrange for k2b, divide.", profile={"answer": "column vector, integers"}, gen=q13, orig="(−1 over 4)")

# Q14 factorising / expanding
def q14a():
    out = []
    for v, k, s in [("y", 3, 5), ("m", 5, 2), ("x", 2, 7)]:
        out.append(sh("new expression", f"(a) Factorise fully {k}{v}² − {k*s*s}\n\n(2)", f"{k}({v} − {s})({v} + {s})",
          ms(("M1", f"for {k}({v}² − {s*s}) or a partial factorisation with two linear factors, eg ({k}{v} − {k*s})({v} + {s})"), ("A1", f"for {k}({v} − {s})({v} + {s})")), [f"Take out {k}: {k}({v}² − {s*s})", f"Difference of two squares: {k}({v} − {s})({v} + {s})"], ["Stopping at one common factor", f"Writing ({v} − {s})²"], cw="Factorise fully"))
    return out
def q14b():
    out = []
    for f1, f2, f3 in [((1, 3), (2, -7), (4, 1)), ((1, -2), (3, 4), (2, -5)), ((1, 6), (5, -2), (2, 3))]:
        e = sp.expand((f1[0]*x + f1[1]) * (f2[0]*x + f2[1]) * (f3[0]*x + f3[1])).subs(x, sp.Symbol('m'))
        txt = "".join(f"({lin(a, b, 'm')})" for a, b in (f1, f2, f3)); first = sp.expand((f1[0]*x + f1[1]) * (f2[0]*x + f2[1])).subs(x, sp.Symbol('m'))
        out.append(sh("new brackets", f"(b) Show that {txt} can be written in the form am³ + bm² + cm + d\nwhere a, b, c and d are integers.\n\n(3)", es(e),
          ms(("M1", f"for the product of two brackets with 3 of 4 terms correct, eg {es(first)}"), ("M1", "for a complete method for all terms, at least half correct"), ("A1", f"for {es(e)}")), [f"First two: {es(first)}", f"Multiply by ({lin(*f3, 'm')})", es(e)], ["Sign errors with the negative terms", "Missing a term when multiplying out"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="algebra (factorising, difference of two squares)", method="Take out the common factor, then difference of two squares.", profile={"answer": "factorised"}, gen=q14a, orig="4(p − 3)(p + 3)")
U["Q14_U02"] = dict(type="algebra (expanding triple brackets)", method="Expand two brackets, then multiply by the third and collect.", profile={"answer": "cubic"}, gen=q14b, orig="6m³ + 11m² − 57m − 20")

# Q16 upper bound with a root
def q16():
    out = []
    for k, (e, edp), (f, fsf) in [(3, ("5.2", "1 decimal place"), ("0.04", "1 significant figure")), (2, ("8.4", "1 decimal place"), ("0.07", "1 significant figure")), (5, ("3.6", "1 decimal place"), ("0.09", "1 significant figure"))]:
        eu = F(e) + F(1, 20); fl = F(f) - F(5, 1000); ub = math.sqrt(k * eu / fl)
        out.append(sh("new values", f"p = √({k}e ÷ f)\n\ne = {e} correct to {edp}.\nf = {f} correct to {fsf}.\n\nWork out the upper bound for the value of p.\nGive your answer correct to 3 significant figures.\nYou must show all your working." + tot(16, 3), g3(ub),
          ms(("B1", f"for any correct bound, eg {dec(F(e)-F(1,20))} or {dec(eu)} or {dec(fl)} or {dec(F(f)+F(5,1000))}"), ("M1", f"for √({k} × {dec(eu)} ÷ {dec(fl)})"), ("A1", f"for {g3(ub)} from correct working")),
          [f"Upper bound of e = {dec(eu)}", f"Lower bound of f = {dec(fl)}", f"√({k} × {dec(eu)} ÷ {dec(fl)}) = {ub:.4f}", f"= {g3(ub)}"], ["Using the upper bound of f", "Using bounds of ±0.5 for f"], cw="Work out"))
    return out
U["Q16_U01"] = dict(type="number (bounds)", method="Use UB of the numerator and LB of the denominator inside the root.", profile={"answer": "decimal (3 s.f.)"}, gen=q16, orig="17.4")

# Q17 histogram
Q17 = [("times, in minutes, that some Year 10 students take to travel to school", "Time (t minutes)", "t", [(0, 10, 40), (10, 15, 45), (15, 20, 30), (20, 30, 24), (30, 50, 16)]),
       ("masses, in kg, of some parcels", "Mass (m kg)", "m", [(0, 2, 30), (2, 3, 42), (3, 4, 26), (4, 6, 18), (6, 10, 12)]),
       ("heights, in cm, of some seedlings", "Height (h cm)", "h", [(0, 4, 24), (4, 6, 36), (6, 8, 20), (8, 12, 12), (12, 20, 8)])]
def q17a():
    out = []
    for what, xl, v, rows in Q17:
        fds = [F(f, b - a) for a, b, f in rows]
        tab = "\n".join(f"| {a} < {v} ≤ {b} | {f} |" for a, b, f in rows)
        out.append(sh("new data", f"The table gives information about the {what}.\n\n| {xl} | Frequency |\n{tab}\n\n(a) On the grid, draw a histogram for this information.\n\n(3)", "Bars with frequency densities " + ", ".join(dec(d) for d in fds),
          ms(("B3", "for a fully correct histogram, eg relative heights " + ", ".join(dec(d) for d in fds)), ("B2", "for 4 correct bars, or all 5 frequency densities and 2 correct bars of different widths"), ("B1", "for 2 correct bars of different widths, or at least 3 frequency densities")),
          ["Frequency density = frequency ÷ class width"] + [f"{a}–{b}: {f} ÷ {b-a} = {dec(d)}" for (a, b, f), d in zip(rows, fds)], ["Plotting frequency instead of frequency density", "Equal-width bars"],
          figures=[{"type": "blank_grid", "x_label": xl, "y_label": "Frequency density", "x_range": [0, rows[-1][1]]}], cw="Draw"))
    return out
def q17b():
    out = []
    for xl, (lo1, hi1, h1), (lo2, hi2, h2), other in [("Time (t minutes)", (10, 20, 8), (30, 50, 2), [(0, 10, 5), (20, 30, 4)]), ("Mass (m kg)", (2, 4, 6), (6, 10, 4), [(0, 2, 3), (4, 6, 5)]), ("Height (h cm)", (4, 8, 5), (12, 20, 3), [(0, 4, 2), (8, 12, 6)])]:
        k = F((hi2 - lo2) * h2, (hi1 - lo1) * h1); assert k != F(2, 5)
        bars = sorted(other + [(lo1, hi1, h1), (lo2, hi2, h2)])
        desc = "; ".join(f"{a} to {b}: height {h} squares" for a, b, h in bars)
        unit = xl.split('(')[1].split(' ')[1].rstrip(')')
        kt = f"{dec(k)}n" if terminates(k) else f"{k.numerator}n/{k.denominator}"
        out.append(sh("new histogram", f"The histogram shows information about another group. The frequency density axis has no scale.\nBar heights: {desc}.\n\nThe number in this group between {lo1} and {hi1} {unit} is n.\n\n(b) Find an expression, in terms of n, for the number between {lo2} and {hi2} {unit}.\n\n(2)", kt,
          ms(("M1", f"for comparing areas of the bars, eg {(hi1-lo1)*h1} and {(hi2-lo2)*h2}, or the ratio {(hi1-lo1)*h1} : {(hi2-lo2)*h2}"), ("A1", f"for {kt} oe")),
          [f"Area of {lo1}–{hi1} bar = {hi1-lo1} × {h1} = {(hi1-lo1)*h1} (this is n)", f"Area of {lo2}–{hi2} bar = {hi2-lo2} × {h2} = {(hi2-lo2)*h2}", f"Number = {(hi2-lo2)*h2}/{(hi1-lo1)*h1} × n = {kt}"], ["Comparing bar heights instead of areas", "Writing the ratio upside down"],
          figures=[{"type": "histogram", "x_label": xl, "y_label": "Frequency density", "bars": [[a, b, h] for a, b, h in bars], "y_scale": False}], cw="Find"))
    return out
U["Q17_U01"] = dict(type="statistics (drawing histograms)", method="Frequency ÷ class width for each bar.", profile={"answer": "frequency densities"}, gen=q17a, orig="relative heights 90, 96, 44, 8, 6")
U["Q17_U02"] = dict(type="statistics (histograms, frequency as area)", method="Compare bar areas; scale n.", profile={"answer": "expression in n"}, gen=q17b, orig="0.4n")

# Q18 angle between line and plane in prism
def q18():
    out = []
    for s, (bt, tc), area, cr in [(12, (1, 2), 96, 10), (10, (3, 2), 85, 11), (16, (5, 3), 168, 13)]:
        TC = F(s * tc, bt + tc); SD = F(2 * area, s) - cr; assert TC.denominator == 1 and SD > 0
        TD = math.sqrt(s * s + TC * TC); ang = math.degrees(math.atan(float(SD) / TD)); assert f"{ang:.1f}" != "30.6"
        out.append(sh("new prism", f"Here is a prism ABCDSPQR.\nThe base ABCD of the prism is a square of side {s} cm. AP, BQ, CR and DS are vertical edges.\nT is the point on BC such that BT : TC = {bt} : {tc}\n\nThe cross section of the prism (face DCRS) is in the shape of a trapezium of area {area} cm²\nCR = {cr} cm\n\nFind the size of the angle between the line ST and the base ABCD.\nGive your answer correct to 1 decimal place." + tot(18, 5), f"{ang:.1f}°",
          ms(("P1", f"for TC = {s} × {tc}/{bt+tc} (= {TC})"), ("P1", f"for TD = √({s}² + {TC}²) (= {TD:.3f}...)"), ("P1", f"for SD from {area} = 0.5 × (SD + {cr}) × {s}, SD = {dec(SD)}"), ("P1", f"for tan⁻¹({dec(SD)} ÷ {TD:.3f}...)"), ("A1", f"for answer in the range {ang-0.15:.1f} to {ang+0.15:.1f}")),
          [f"TC = {TC} cm", f"TD = √({s}² + {TC}²) = {TD:.3f} cm", f"½(SD + {cr}) × {s} = {area}, so SD = {dec(SD)} cm", f"tan θ = {dec(SD)} ÷ {TD:.3f}, θ = {ang:.1f}°"], ["Using BT instead of TC", "Using CR as the height above D"],
          figures=[{"type": "solid_diagram", "description": "prism on square base ABCD; vertical edges AP, BQ, CR, DS; T on BC; line ST", "length_labels": {"AB": f"{s} cm", "CR": f"{cr} cm"}, "caption": "Diagram NOT accurately drawn"}], cw="Find"))
    return out
U["Q18_U01"] = dict(type="geometry (3D trigonometry)", method="Find TC, then TD by Pythagoras, SD from the trapezium area, then tan⁻¹.", profile={"answer": "angle (1 d.p.)"}, gen=q18, orig="30.6")

# Q19 algebraic fractions
def q19():
    out = []
    for p, k, (q, r) in [(4, 3, (3, 2)), (5, 1, (4, -3)), (2, 5, (1, 4))]:
        e = sp.together(p * x / (x + k) - (q * x + r) / (x - k) - 1); num, den = sp.fraction(sp.factor(e)); num = sp.expand(num * sp.expand(den) / sp.expand(x**2 - k * k)).simplify()
        nn = sp.expand(p * x * (x - k) - (q * x + r) * (x + k) - (x**2 - k * k)); assert sp.Poly(nn, x).degree() == 1
        a, b = sp.Poly(nn, x).all_coeffs()
        nt = lin(int(a), int(b)) if int(a) != 0 else str(b)
        tx = f"{p}x/(x + {k}) − ({lin(q, r)})/(x − {k}) − 1"
        out.append(sh("new fractions", f"Show that {tx} can be written in the form (ax + b)/(x² − {k*k})\nwhere a and b are integers." + tot(19, 4), f"({nt})/(x² − {k*k})",
          ms(("M1", f"for writing at least one term over x² − {k*k}, eg {p}x(x − {k})/(x² − {k*k})"), ("M1", f"for {p}x(x − {k}) − ({lin(q, r)})(x + {k}) − (x² − {k*k}) all over x² − {k*k}"), ("M1", f"for a correct expanded numerator, eg {es(p*x*(x-k))} − ({es((q*x+r)*(x+k))}) − x² + {k*k}"), ("A1", f"for ({nt})/(x² − {k*k})")),
          [f"Common denominator (x + {k})(x − {k}) = x² − {k*k}", f"Numerator: {p}x(x − {k}) − ({lin(q, r)})(x + {k}) − (x² − {k*k})", f"= {nt}"], ["Not multiplying the −1 by the denominator", "Sign error with the second subtraction"], cw="Show that"))
    return out
U["Q19_U01"] = dict(type="algebra (algebraic fractions)", method="Common denominator x² − k², expand, collect.", profile={"answer": "show that"}, gen=q19, orig="(−11x + 2)/(x² − 4)")

# Q20 iterative profit
def q20():
    out = []
    for (y1, P1), c, a in [((2018, 30000), 1000, F(11, 10)), ((2017, 25000), 600, F(6, 5)), ((2019, 8000), 200, F(3, 2))]:
        P2 = a * P1 + c; P3 = a * P2 + c; P4 = a * P3 + c; assert P4.denominator == 1 and P4 != 44384
        out.append(sh("new profits", f"The profit made by a shop increases each year.\nThe profit made by the shop in year n is £Pₙ\nGiven that the profit made by the shop in the next year is £Pₙ₊₁ then\nPₙ₊₁ = aPₙ + {c} where a is a constant.\n\nThe profit made by the shop in {y1} was £{P1:,} and in {y1+1} was £{int(P2):,}".replace(",", " ") + f"\n\nWork out the profit predicted to be made by the shop in {y1+3}" + tot(20, 4), str(int(P4)),
          ms(("P1", f"for {int(P2)} = {P1}a + {c} or a = {dec(a)}"), ("P1", f"for ({y1+2}) {dec(a)} × {int(P2)} + {c} (= {int(P3)})"), ("P1", f"for ({y1+3}) {dec(a)} × {int(P3)} + {c}"), ("A1", "cao")),
          [f"{int(P2)} = {P1}a + {c}, a = {dec(a)}", f"{y1+2}: {dec(a)} × {int(P2)} + {c} = {int(P3)}", f"{y1+3}: {dec(a)} × {int(P3)} + {c} = {int(P4)}"], [f"Stopping at {y1+2}", f"Forgetting the + {c}"], cw="Work out"))
    return out
U["Q20_U01"] = dict(type="algebra (iteration, sequences in context)", method="Find a from the two years, then iterate twice.", profile={"answer": "integer money"}, gen=q20, orig="44384")

# Q21 probability of sum parity (no replacement)
def q21():
    out = []
    from itertools import combinations
    for lo, hi, want in [(1, 7, "odd"), (2, 10, "even"), (1, 11, "odd")]:
        cards = list(range(lo, hi + 1)); n = len(cards); combs = list(combinations(cards, 3))
        good = sum(1 for c in combs if (sum(c) % 2 == 0) == (want == "even")); p = F(good, len(combs)); assert p != F(11, 21)
        ev = sum(1 for c in cards if c % 2 == 0); od = n - ev
        out.append(sh("new cards", f"Ray has {n} cards numbered {lo} to {hi}\n{' '.join(map(str, cards))}\n\nRay takes at random three of these cards.\nHe works out the sum of the numbers on the three cards and records the result.\n\nWork out the probability that the result is an {want} number." + tot(21, 4), fs(p),
          ms(("P1", f"for a product of 3 probabilities of the form a/{n} × b/{n-1} × c/{n-2}"), ("P1", f"for a product giving an {want} sum, eg {'E,E,E' if want == 'even' else 'O,O,O'}"), ("P1", "for summing the products for all the correct orders"), ("A1", f"for {fs(p)} oe")),
          [f"{ev} even and {od} odd cards", f"An {want} sum needs " + ("EEE or one E with two O" if want == "even" else "OOO or one O with two E"), f"P = {fs(p)}"], ["Using replacement", "Missing the different orders of the mixed case"], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="probability (without replacement, combined events)", method="List the parity patterns that give the sum, multiply along, count orders, add.", profile={"answer": "fraction"}, gen=q21, orig="11/21")

# Q22 line and curve intersection
def q22():
    out = []
    for m, c, A, B, C in [(3, -2, 11, -13, -2), (1, 3, 3, 9, -11), (2, 1, 6, -1, -2)]:
        sols = sp.solve(sp.Eq((m * x + c) ** 2, A * x**2 + B * x + C), x); assert len(sols) == 2
        pts = sorted((F(str(s)), F(str(m * s + c))) for s in sols)
        quad = sp.expand(A * x**2 + B * x + C - (m * x + c) ** 2)
        ans = " and ".join(f"({neg(dec(a))}, {neg(dec(b))})" for a, b in pts)
        out.append(sh("new line and curve", f"L is the straight line with equation y = {lin(m, c)}\nC is a graph with equation y² = {es(A*x**2 + B*x + C)}\n\nUsing algebra, find the coordinates of the points of intersection of L and C.\nYou must show all your working." + tot(22, 5), ans,
          ms(("M1", f"for eliminating y, eg ({lin(m, c)})² = {es(A*x**2 + B*x + C)}"), ("M1", f"for expanding the square, eg {es((m*x+c)**2)} = {es(A*x**2 + B*x + C)}"), ("M1", f"for solving {es(quad)} = 0 (or a multiple), eg x = {', '.join(neg(dec(a)) for a, _ in pts)}"), ("A1", f"for ({neg(dec(pts[0][0]))}, {neg(dec(pts[0][1]))})"), ("A1", f"for ({neg(dec(pts[1][0]))}, {neg(dec(pts[1][1]))})")),
          [f"({lin(m, c)})² = {es((m*x+c)**2)}", f"{es(quad)} = 0", f"x = {' or '.join(neg(dec(a)) for a, _ in pts)}", ans], ["Forgetting to square the whole bracket", "Giving only the x-values"], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (simultaneous equations, linear and quadratic)", method="Substitute the line, expand, solve the quadratic, find y.", profile={"answer": "two coordinate pairs"}, gen=q22, orig="(−3, −11) and (5.5, 6)")

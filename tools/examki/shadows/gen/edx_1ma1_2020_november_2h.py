"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2020 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2020_NOVEMBER_2H"
U = {}
x, n = sp.symbols('x n')
SKIP = {"Q10_U01": "1-mark recall: anything to the power 0 is 1; a shadow would only repeat the fact.",
        "Q12_U02": "1-mark interpretation: the gradient is the petrol used per km; the answer is the same fact whatever the numbers."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def es(e): return str(sp.expand(e)).replace('**2', '²').replace('**3', '³').replace('*', '')
def pf(N): return " × ".join(str(p) for p in sp.factorint(N) for _ in range(sp.factorint(N)[p]))

# ---------------- Q01 prime factors, LCM ----------------
Q01 = [(126, 60), (150, 84), (132, 90)]
def q01a():
    out = []
    for N, M in Q01:
        out.append(sh("new number", f"(a) Write {N} as a product of its prime factors.\n\n(2)", pf(N),
          ms(("M1", f"for a complete method to find prime factors, could be shown on a factor tree, with no more than one arithmetic error, or for {', '.join(pf(N).split(' × '))}", "Condone the use of 1"), ("A1", f"for {pf(N)} oe")),
          ["Divide by primes until you reach 1", f"{N} = {pf(N)}"], ["Leaving a non-prime factor", "Listing the factors instead of multiplying"], cw="Write"))
    return out
def q01b():
    out = []
    for N, M in Q01:
        L = math.lcm(N, M); assert L != 420
        out.append(sh("new numbers", f"(b) Find the lowest common multiple (LCM) of {M} and {N}\n\n(2)", str(L),
          ms(("M1", f"for at least 3 multiples of both {M} and {N}, or finds the prime factors of both {N} ({pf(N)}) and {M} ({pf(M)})"), ("A1", f"{L} or {pf(L)} oe")),
          [f"{M} = {pf(M)}, {N} = {pf(N)}", "Take each prime to its highest power", f"LCM = {pf(L)} = {L}"], ["Giving the HCF", f"Multiplying {M} × {N}"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="maths calculation (prime factors)", method="Factor tree to primes.", profile={"answer": "product of primes"}, gen=q01a, orig="2 × 2 × 3 × 7")
U["Q01_U02"] = dict(type="maths calculation (LCM)", method="Highest power of each prime.", profile={"answer": "whole number"}, gen=q01b, orig="420")

# ---------------- Q02 Venn ----------------
Q02 = [(12, "odd numbers", lambda k: k % 2 == 1, "factors of 12", lambda k: 12 % k == 0), (10, "multiples of 3", lambda k: k % 3 == 0, "factors of 18", lambda k: 18 % k == 0), (15, "prime numbers", lambda k: sp.isprime(k), "factors of 30", lambda k: 30 % k == 0)]
def q02_d(i):
    N, an, af, bn, bf = Q02[i]; E = set(range(1, N + 1)); A = {k for k in E if af(k)}; B = {k for k in E if bf(k)}
    return N, E, A, B, f"ξ = {{1, 2, 3, ..., {N}}}\nA = {{{an}}}\nB = {{{bn}}}\n\n"
def st(s): return "{" + ", ".join(map(str, sorted(s))) + "}"
def q02a():
    out = []
    for i in range(3):
        N, E, A, B, s = q02_d(i)
        out.append(sh("new sets", s + "(a) Complete the Venn diagram for this information.\n\n(3)", f"A ∩ B: {st(A&B)}; A only: {st(A-B)}; B only: {st(B-A)}; outside: {st(E-A-B)}",
          ms(("M1", "for correct numbers in at least one region"), ("M1", "for correct numbers in at least two regions"), ("A1", "for all regions correct")),
          ["List A and B in full", "Put the common numbers in the overlap", "Then each set only, then the rest outside"], ["Writing common numbers twice", "Forgetting the numbers outside both sets"], figures=[{"type": "venn_blank", "sets": ["A", "B"]}], cw="Complete"))
    return out
def q02b():
    out = []
    for i in range(3):
        N, E, A, B, s = q02_d(i); v = F(len(A & B), N); assert v != F(1, 5) or N != 10
        out.append(sh("new sets", s + "A number is chosen at random from the universal set, ξ\n\n(b) Find the probability that this number is in the set A ∩ B\n\n(2)", fs(v),
          ms(("M1", f"for a/{N} where 0 < a < {N} and a is an integer, or {len(A&B)}/b where b > {len(A&B)}, or ft diagram"), ("A1", f"{len(A&B)}/{N} oe or ft diagram")),
          [f"A ∩ B = {st(A & B)}", f"P = {len(A&B)}/{N} = {fs(v)}"], ["Using A ∪ B", "Dividing by the size of A"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="statistics (Venn diagrams)", method="List the sets, place the overlap first.", profile={"answer": "sets"}, gen=q02a, orig="2, 10 in the overlap")
U["Q02_U02"] = dict(type="statistics (Venn probability)", method="Elements of A ∩ B over the size of ξ.", profile={"answer": "fraction"}, gen=q02b, orig="2/10")

# ---------------- Q03 boxes, flipped claim ----------------
def q03():
    out = []
    for nm, s_, l_, T, (p, q), pc in [("Rosa", 8, 24, 4800, (3, 5), 40), ("Dan", 5, 12, 3600, (1, 2), 50), ("Lena", 6, 15, 2700, (4, 5), 35)]:
        sm = T * p // (p + q) // s_; lg = T * q // (p + q) // l_; assert T * p % ((p + q) * s_) == 0 and T * q % ((p + q) * l_) == 0
        frac = F(lg, sm + lg) * 100; assert frac < pc  # claim correct (flipped)
        out.append(sh("new box sizes, ratio and claim (this time the claim is correct)", f"{nm} puts tins into small boxes and into large boxes.\n{nm} puts {s_} tins into each small box.\n{nm} puts {l_} tins into each large box.\n\n{nm} puts a total of {T} tins into the boxes so that\nnumber of tins in small boxes : number of tins in large boxes = {p} : {q}\n\n{nm} says that less than {pc}% of the boxes filled with tins are large boxes.\n\nIs {nm} correct?\nYou must show all your working." + tot(3, 5),
          f"Yes: {lg} large out of {sm + lg} boxes = {float(frac):.1f}%, less than {pc}%",
          ms(("P1", f"for {T} ÷ ({p} + {q}) (= {T//(p+q)})"), ("P1", f"for \"{T//(p+q)}\" × {p} (= {T*p//(p+q)}) or \"{T//(p+q)}\" × {q} (= {T*q//(p+q)})"), ("P1", f"for \"{T*p//(p+q)}\" ÷ {s_} (= {sm}) or \"{T*q//(p+q)}\" ÷ {l_} (= {lg})"),
             ("P1", f"for \"{lg}\" ÷ (\"{sm}\" + \"{lg}\") × 100 (= {float(frac):.1f}...) oe or {dec(F(pc,100))} × (\"{sm}\" + \"{lg}\") (= {dec(F(pc,100)*(sm+lg))})", "Full method to compare"), ("C1", f"correct conclusion and fully correct calculations eg Yes and {float(frac):.1f}%", "No working, answer only no marks")),
          [f"Tins: small {T*p//(p+q)}, large {T*q//(p+q)}", f"Boxes: small {sm}, large {lg}", f"Large boxes = {lg} ÷ {sm+lg} = {float(frac):.1f}%", f"{float(frac):.1f}% < {pc}%, so yes"], ["Using the tin ratio as the box ratio", "Dividing by the number of small boxes only"], cw="Is ... correct"))
    return out
U["Q03_U01"] = dict(type="maths reasoning (ratio and percentage, testing a claim)", method="Share tins in the ratio, turn into boxes, find the percentage of large boxes and compare.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q03, orig="No")

# ---------------- Q04 cubic table and graph ----------------
Q04 = [(1, -4), (-1, 3), (1, 2)]   # y = s x^3 + c
def q04_eq(s, c): return f"y = x³ {'+' if c > 0 else '−'} {abs(c)}" if s == 1 else f"y = {c} − x³"
def q04a():
    out = []
    for s, c in Q04:
        ys = [s * v ** 3 + c for v in range(-2, 3)]; shown = [("" if j != 1 else ys[1]) for j in range(5)]; miss = [ys[j] for j in (0, 2, 3, 4)]
        out.append(sh("new cubic", f"(a) Complete the table of values for {q04_eq(s, c)}\n\n| x | −2 | −1 | 0 | 1 | 2 |\n| y | " + " | ".join(str(t) for t in shown) + " |\n\n(2)", ", ".join(map(str, miss)),
          ms(("B2", "for all 4 values correct"), ("B1", "for 2 or 3 correct values")), ["Substitute each x", "Cube first, keeping the sign: (−2)³ = −8"], ["(−2)³ = 8", "Doing x³ before the subtraction wrongly"], cw="Complete"))
    return out
def q04b():
    out = []
    for s, c in Q04:
        pts = [(v, s * v ** 3 + c) for v in range(-2, 3)]
        out.append(sh("new cubic", f"(b) Draw the graph of {q04_eq(s, c)} for values of x from −2 to 2\n\n(2)", "Smooth curve through " + ", ".join(f"({a}, {b})" for a, b in pts),
          ms(("M1", "(dep on B1) for plotting at least 4 of the points from their table correctly"), ("A1", "for a fully correct curve drawn", "Accept a freehand curve, not line segments")),
          ["Plot the points from the table", "Join with a smooth curve"], ["Joining with straight lines", "Plotting points at the wrong height"], figures=[{"type": "blank_grid", "x_axis": {"min": -2, "max": 2}, "y_axis": {"min": min(b for _, b in pts) - 1, "max": max(b for _, b in pts) + 1}}], cw="Draw"))
    return out
U["Q04_U01"] = dict(type="algebra (cubic graphs: table)", method="Substitute each x value.", profile={"answer": "integers"}, gen=q04a, orig="13, 5, 4, −3")
U["Q04_U02"] = dict(type="algebra (cubic graphs: draw)", method="Plot and join with a smooth curve.", profile={"answer": "graph"}, gen=q04b, orig="curve")

# ---------------- Q05 trig ----------------
def q05():
    out = []
    for hyp, ang, fn in [(165, 41, "sin"), (212, 27, "sin"), (148, 52, "cos")]:
        v = hyp * getattr(math, fn)(math.radians(ang)); s = f"{v:.1f}"; assert s[-1] != "0" and s != "99.5"
        out.append(sh("new lengths and angle", f"The diagram shows a right-angled triangle.\nThe hypotenuse is {hyp} mm.\nOne angle is {ang}°.\nThe side x mm is {'opposite' if fn == 'sin' else 'next to'} the {ang}° angle.\n\nWork out the value of x.\nGive your answer correct to 1 decimal place." + tot(5, 2), s,
          ms(("M1", f"for {fn} ({ang}) = x/{hyp} oe"), ("A1", f"for answer in range {v-0.1:.1f} to {v+0.1:.1f}")), [f"x = {hyp} × {fn} {ang}°", f"= {s}"], ["Wrong trig ratio", "Calculator in radians"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "right-angled triangle", "length_labels": {"hypotenuse": f"{hyp} mm", "x side": "x mm"}, "angle_labels": {"marked": f"{ang}°"}}], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="geometry with a diagram (trigonometry)", method="Choose sin or cos and multiply by the hypotenuse.", profile={"answer": "1 d.p."}, gen=q05, orig="99.5")

# ---------------- Q06 column vectors ----------------
def q06():
    out = []
    for a, b, (k1, k2) in [((2, -3), (4, 1), (3, 2)), ((-1, 5), (3, 2), (2, 3)), ((4, 2), (-3, 5), (2, 3))]:
        r = (k1 * a[0] - k2 * b[0], k1 * a[1] - k2 * b[1]); assert r != (-9, 14)
        out.append(sh("new vectors and multiples", f"a = ({a[0]}, {a[1]})  b = ({b[0]}, {b[1]})  (column vectors, top number first)\n\nFind {k1}a − {k2}b as a column vector." + tot(6, 2), f"({r[0]}, {r[1]})",
          ms(("M1", f"for {k1}({a[0]}, {a[1]}) − {k2}({b[0]}, {b[1]}) or ({k1*a[0]}, {k1*a[1]}) and ({k2*b[0]}, {k2*b[1]})", "Condone incorrect notation if method is clear"), ("A1", "cao")),
          [f"{k1}a = ({k1*a[0]}, {k1*a[1]})", f"{k2}b = ({k2*b[0]}, {k2*b[1]})", f"Subtract: ({r[0]}, {r[1]})"], ["Sign errors subtracting a negative", "Adding instead of subtracting"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="geometry (column vectors)", method="Multiply each vector, then subtract component by component.", profile={"answer": "integer column vector with negatives"}, gen=q06, orig="(−9, 14)")

# ---------------- Q07 quarter circle ----------------
def q07():
    out = []
    for ab, ac in [(5, 8), (7, 12), (4, 11)]:
        cb2 = ac * ac - ab * ab; A = math.pi * cb2 / 4; s = f"{A:#.3g}"; assert s != "35.3"
        out.append(sh("new lengths", f"The diagram shows a right-angled triangle and a quarter circle.\n\nThe right-angled triangle ABC has angle ABC = 90°, AB = {ab} m and AC = {ac} m.\nThe quarter circle has centre C and radius CB.\n\nWork out the area of the quarter circle.\nGive your answer correct to 3 significant figures.\nYou must show all your working.\n\n____ m²" + tot(7, 4), s,
          ms(("P1", f"for starting the process to find length of third side of triangle, eg {ac}² − {ab}² (= {cb2})"), ("P1", f"for √({cb2}) (= {math.sqrt(cb2):.2f}...) or r² = {cb2}"), ("P1", "for stating or using π × [radius]² ÷ 4"), ("A1", f"for answer in range {A-0.1:.1f} to {A+0.1:.1f}", "No working, answer only, no marks")),
          [f"CB² = {ac}² − {ab}² = {cb2}", f"Area = π × {cb2} ÷ 4", f"= {s} m²"], ["Adding the squares", "Using the whole circle", "Using AB or AC as the radius"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "right-angled triangle ABC (right angle at B) with a quarter circle centre C, radius CB", "length_labels": {"AB": f"{ab} m", "AC": f"{ac} m"}}], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="geometry problem solving (Pythagoras and circles)", method="Pythagoras for CB², then a quarter of πr².", profile={"answer": "3 s.f."}, gen=q07, orig="35.3")

# ---------------- Q08 reverse percentage, varying interest ----------------
def q08a():
    out = []
    for nm, item, pc, paid in [("Megan", "bike", 15, 612), ("Jon", "phone", 8, 437), ("Asif", "tablet", 12, 352)]:
        v = F(paid * 100, 100 - pc); assert v.denominator == 1 and v != 580
        out.append(sh("new discount and price", f"{nm} buys a {item}.\n{nm} gets a discount of {pc}% off the normal price.\n{nm} pays £{paid} for the {item}.\n\n(a) Work out the normal price of the {item}.\n\n£____\n\n(2)", str(v),
          ms(("M1", f"for method to find value before decrease eg {paid} ÷ {dec(F(100-pc,100))}"), ("A1", "cao")), [f"{paid} is {100-pc}% of the normal price", f"{paid} ÷ {dec(F(100-pc,100))} = {v}"], [f"Adding {pc}% of {paid}", f"Multiplying by {dec(F(100-pc,100))}"], cw="Work out"))
    return out
def q08b():
    out = []
    for nm, P0, r1, r2, yrs in [("Bea", 8000, "3.1", "2.2", 3), ("Carl", 4500, "1.9", "2.6", 4), ("Dina", 12000, "2.8", "1.5", 3)]:
        v = P0 * (1 + F(r1) / 100) * (1 + F(r2) / 100) ** (yrs - 1); s = f"{float(v):.2f}"
        out.append(sh("new amount, rates and years", f"{nm} invests £{P0} in a savings account.\nThe savings account pays compound interest at a rate of\n{r1}% for the first year\n{r2}% for each extra year.\n\n(b) Work out the value of {nm}'s investment at the end of {yrs} years.\n\n£____\n\n(3)", s,
          ms(("M1", f"for {P0} × {dec(1 + F(r1)/100)} oe (= {dec(P0*(1+F(r1)/100))})"), ("M1", f"for \"{dec(P0*(1+F(r1)/100))}\" × {dec(1 + F(r2)/100)}^{yrs-1} oe"), ("A1", f"for {float(v)-0.01:.2f} or {s} or {float(v)+0.01:.2f}", "If correct answer stated and then interest only given award M2A0")),
          [f"After year 1: {P0} × {dec(1 + F(r1)/100)} = {dec(P0*(1+F(r1)/100))}", f"Then × {dec(1 + F(r2)/100)} for each of the other {yrs-1} years", f"= £{s}"], [f"Using {r1}% for every year", "Giving the interest only", "Simple interest"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="maths calculation (reverse percentages)", method="Divide by the decimal multiplier.", profile={"answer": "whole pounds"}, gen=q08a, orig="580")
U["Q08_U02"] = dict(type="maths calculation (compound interest, changing rate)", method="Multiply by each year's multiplier.", profile={"answer": "money to 2 d.p."}, gen=q08b, orig="6354.67")

# ---------------- Q09 box plot errors ----------------
def q09():
    out = []
    for who, unit, lo, lq, iqr, med, rng, wrong in [("boys", "cm", 138, 150, 21, 160, 46, {"lower quartile": 152, "median": 158}), ("dogs", "kg", 12, 18, 9, 23, 25, {"median": 22, "upper quartile": 29}), ("trees", "m", 4, 9, 7, 12, 17, {"least value": 5, "upper quartile": 17})]:
        uq, hi = lq + iqr, lo + rng; true = {"least value": lo, "lower quartile": lq, "median": med, "upper quartile": uq, "greatest value": hi}
        plotted = dict(true); plotted.update(wrong); errs = [k for k in true if plotted[k] != true[k]]; assert len(errs) == 2
        ans = "; ".join(f"plot the {k} at {true[k]}, not {plotted[k]}" for k in errs)
        out.append(sh("new data and different mistakes", f"Aisha recorded the {'heights' if unit != 'kg' else 'masses'}, in {unit}, of some {who}.\nShe used her results to work out the information in this table.\n| Least value | {lo} {unit} |\n| Lower quartile | {lq} {unit} |\n| Interquartile range | {iqr} {unit} |\n| Median | {med} {unit} |\n| Range | {rng} {unit} |\n\nAisha drew a box plot for the information in the table. The box plot is not fully correct.\nHer box plot shows: " + ", ".join(f"{k} {v}" for k, v in plotted.items()) + "\n\nWrite down the two things Aisha should do to make the box plot fully correct.\n\n1 ____\n2 ____" + tot(9, 2), ans,
          ms(("C1", f"{errs[0]} should be plotted at {true[errs[0]]}, not {plotted[errs[0]]} oe"), ("C1", f"{errs[1]} should be plotted at {true[errs[1]]}, not {plotted[errs[1]]} oe")),
          [f"Upper quartile = {lq} + {iqr} = {uq}", f"Greatest value = {lo} + {rng} = {hi}", "Compare each plotted value with the true value"], ["Reading the IQR as the upper quartile", "Reading the range as the greatest value"],
          figures=[{"type": "box_plot", "values": plotted, "caption": "Aisha's box plot"}], cw="Write down"))
    return out
U["Q09_U01"] = dict(type="statistics (box plots)", method="Work out UQ and greatest value from IQR and range, then compare with the plot.", profile={"answer": "two corrections"}, gen=q09, orig="median at 162 not 161; UQ at 171 not 172")

# ---------------- Q10 algebra simplify ----------------
def q10b():
    out = []
    for k, c in [(5, 3), (7, -2), (12, 9)]:
        b = f"(x {'+' if c > 0 else '−'} {abs(c)})"; ans = f"{k}/{b}"
        out.append(sh("new expression", f"(b) Simplify {k}{b}/{b}²\n\n(1)", ans, ms(("B1", "cao")), [f"Cancel one factor of {b}", ans], ["Cancelling the x terms only", f"Giving {k}{b}"], cw="Simplify"))
    return out
def q10c():
    out = []
    for c, (l1, p1), (l2, p2), k in [(2, ("a", 3), ("b", 5), 4), (5, ("p", 2), ("q", 4), 3), (4, ("x", 5), ("y", 1), 2)]:
        ans = f"{c**k}{l1}^{p1*k}{l2}^{p2*k}"
        y2 = '' if p2 == 1 else f'^{p2}'
        out.append(sh("new term and power", f"(c) Simplify ({c}{l1}^{p1}{l2}{y2})^{k}\n\n(2)", ans,
          ms(("B2", "cao"), ("B1", f"for two of {c**k}, {l1}^{p1*k}, {l2}^{p2*k} in a product")), [f"{c}^{k} = {c**k}", f"Multiply each power by {k}"], [f"{c} × {k} = {c*k}", "Adding the powers"], cw="Simplify"))
    return out
U["Q10_U02"] = dict(type="algebra (simplifying algebraic fractions)", method="Cancel a common bracket.", profile={"answer": "k/(x + c)"}, gen=q10b, orig="8/(x − 4)")
U["Q10_U03"] = dict(type="algebra (index laws)", method="Raise the number and multiply each power.", profile={"answer": "monomial"}, gen=q10c, orig="27n¹²w⁶")

# ---------------- Q11 counting claim (flipped) ----------------
def q11():
    out = []
    for nm, a, b, claim in [("Ella", 7, 6, 100), ("Kai", 4, 9, 150), ("Rob", 6, 5, 200)]:
        assert claim % (a * b) != 0
        out.append(sh("new menu and claim (this time it cannot be correct)", f"{nm} is in a restaurant.\nThere are {a} starters, {b} main courses and some desserts on the menu.\n{nm} is going to choose one starter, one main course and one dessert.\n{nm} says there are {claim} ways to choose the starter, the main course and the dessert.\n\nCould {nm} be correct?\nYou must show how you get your answer." + tot(11, 2), f"No: {claim} ÷ ({a} × {b}) = {claim}/{a*b}, not a whole number of desserts",
          ms(("P1", f"for process to find number of combinations, eg {a} × {b} (= {a*b}) or {claim} ÷ {a} ÷ {b}"), ("C1", f"No and {dec(F(claim, a*b)) if F(claim, a*b).denominator in (2, 4, 5) else f'{claim}/{a*b}'} (not a whole number)")),
          [f"Starter and main: {a} × {b} = {a*b} ways", f"Desserts = {claim} ÷ {a*b} = {float(claim/(a*b)):.2f}...", "Not a whole number, so no"], ["Adding the numbers of choices", f"Dividing {claim} by {a + b}"], cw="Could ... be correct"))
    return out
U["Q11_U01"] = dict(type="maths reasoning (product rule for counting)", method="Divide the claimed total by starters × mains and check for a whole number.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q11, orig="Yes, 6 desserts")

# ---------------- Q12 gradient ----------------
def q12():
    out = []
    for nm, v0, v1, d1 in [("Ana", 45, 13, 400), ("Tom", 50, 20, 250), ("Lee", 36, 15, 300)]:
        g = F(v1 - v0, d1); assert g != F(-9, 100)
        out.append(sh("new graph", f"The graph gives information about the volume, v litres, of petrol in the tank of {nm}'s car after it has travelled a distance of d kilometres.\nThe graph is a straight line from (0, {v0}) to ({d1}, {v1}).\n\n(a) Find the gradient of the graph.\n\n(2)", dec(g),
          ms(("M1", f"for suitable method to find gradient, eg {v0 - v1} ÷ {d1}", "Condone missing negative for M1"), ("A1", f"for answer in the range {dec(g - F(1,100))} to {dec(g + F(1,100))} oe")),
          [f"Change in v = {v1} − {v0} = {v1 - v0}", f"Change in d = {d1}", f"Gradient = {v1 - v0} ÷ {d1} = {dec(g)}"], ["Missing the negative sign", "Dividing distance by volume"],
          figures=[{"type": "line_graph", "x_label": "Distance (d kilometres)", "y_label": "Volume (v litres)", "points": [[0, v0], [d1, v1]]}], cw="Find"))
    return out
U["Q12_U01"] = dict(type="algebra (gradient of a real-life graph)", method="Change in v ÷ change in d.", profile={"answer": "negative decimal"}, gen=q12, orig="−0.09")

# ---------------- Q13 sine rule ----------------
def q13():
    out = []
    for c_, a_, AC in [(38, 29, 18.6), (41, 22, 31.4), (27, 35, 26.2)]:
        B = 180 - c_ - a_; AB = AC * math.sin(math.radians(c_)) / math.sin(math.radians(B)); s = f"{AB:.1f}"; assert s[-1] != "0" and s != "15.4"
        out.append(sh("new angles and side", f"Here is triangle ABC.\nAngle ACB = {c_}°, angle BAC = {a_}°, AC = {AC} cm\n\nWork out the length of AB.\nGive your answer correct to 1 decimal place.\n\n____ cm" + tot(13, 3), s,
          ms(("M1", f"for AB/sin {c_} = {AC}/sin \"{B}\"", f"\"{B}\" comes from 180 − {a_} − {c_}"), ("M1", f"for (AB =) {AC}/sin \"{B}\" × sin {c_}"), ("A1", f"for answer in range {AB-0.04:.2f} to {AB+0.04:.2f}")),
          [f"Angle ABC = 180 − {a_} − {c_} = {B}°", f"AB/sin {c_}° = {AC}/sin {B}°", f"AB = {s} cm"], [f"Using {a_}° opposite AC", "Using the cosine rule without two sides"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "triangle ABC", "length_labels": {"AC": f"{AC} cm"}, "angle_labels": {"ACB": f"{c_}°", "BAC": f"{a_}°"}}], cw="Work out"))
    return out
U["Q13_U01"] = dict(type="geometry with a diagram (sine rule)", method="Find the third angle, then use the sine rule.", profile={"answer": "1 d.p."}, gen=q13, orig="15.4")

# ---------------- Q14 squares ----------------
def q14():
    out = []
    for d, A in [(5, 82), (3, 40), (6, 100)]:
        a = F(A - d * d, 2 * d); B = (a + d) ** 2; s = f"{float(B):#.3g}"; assert a.denominator > 1 and float(B) != round(float(B)) and s != "116."
        out.append(sh("new difference in side and area", f"Here are two squares, A and B.\n\nThe length of each side of square B is {d} cm greater than the length of each side of square A.\nThe area of square B is {A} cm² greater than the area of square A.\n\nFind the area of square B.\nGive your answer correct to 3 significant figures.\nYou must show all your working.\n\n____ cm²" + tot(14, 4), s.rstrip('.'),
          ms(("P1", f"for setting up an equation, eg (x + {d})² = x² + {A}"), ("P1", f"for process to reduce equation down to a linear equation ready to solve eg {2*d}x = {A - d*d} oe"), ("A1", f"for {dec(a) if terminates(a) else fs(a)} oe (side of A)"), ("B1", f"ft (dep P2) for finding the area of B or for answer in range {float(B)-0.5:.0f} to {float(B)+0.5:.0f}" if float(B) > 100 else f"ft (dep P2) for finding the area of B ({float(B):.2f}...)")),
          [f"(x + {d})² − x² = {A}", f"{2*d}x + {d*d} = {A}, so x = {dec(a) if terminates(a) else fs(a)}", f"Side of B = {dec(a+d) if terminates(a) else fs(a+d)}", f"Area of B = {float(B):.4f}... = {s.rstrip('.')} cm²"], ["Expanding (x + d)² as x² + d²", "Giving the area of A", "Using trial and improvement"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="algebra (forming equations from areas)", method="Form (x + d)² = x² + A, which becomes linear, then square the new side.", profile={"answer": "3 s.f."}, gen=q14, orig="116")

# ---------------- Q15 enlargement negative scale factor ----------------
def q15():
    out = []
    for A, k, c in [([(2, 1), (4, 1), (2, 2)], F(-2), (1, 0)), ([(-4, 4), (0, 4), (-4, 6)], F(-1, 2), (-2, 2)), ([(3, 2), (5, 2), (3, 4)], F(-3, 2), (1, -2))]:
        B = [(c[0] + k * (px - c[0]), c[1] + k * (py - c[1])) for px, py in A]; assert all(v.denominator == 1 for p in B for v in p) and (k, c) != (F(-3, 2), (1, 1))
        Bs = [[int(a), int(b)] for a, b in B]
        out.append(sh("new triangle, centre and scale factor", "Describe fully the single transformation that maps triangle A onto triangle B." + tot(15, 2), f"Enlargement, scale factor {fs(k)}, centre ({c[0]}, {c[1]})",
          ms(("B2", f"for enlargement scale factor {fs(k)} and centre ({c[0]}, {c[1]})", "Award no marks if more than one transformation is given"), ("B1", f"for enlargement scale factor {fs(k)} or enlargement centre ({c[0]}, {c[1]})")),
          ["B is on the other side of the centre and upside down: negative scale factor", f"Lengths are × {fs(abs(k))}", "Join matching vertices; the lines meet at the centre"], ["Giving a positive scale factor", "Describing a rotation and an enlargement (two transformations)"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -7, "max": 7}, "y_axis": {"min": -8, "max": 7}, "shapes": [{"label": "A", "vertices": [list(p) for p in A]}, {"label": "B", "vertices": Bs}]}], cw="Describe"))
    return out
U["Q15_U01"] = dict(type="geometry (enlargement, negative scale factor)", method="Find the scale factor from lengths and the centre from lines through matching vertices.", profile={"answer": "negative scale factor and centre"}, gen=q15, orig="enlargement, scale factor −1.5, centre (1, 1)")

# ---------------- Q16 quadratic sequence ----------------
def q16():
    out = []
    for e in [2*n**2 + 3*n + 4, 4*n**2 - n + 6, 3*n**2 + 5*n - 2]:
        terms = [int(e.subs(n, k)) for k in range(1, 6)]; d2 = terms[2] - 2 * terms[1] + terms[0]
        out.append(sh("new sequence", f"Here are the first five terms of a quadratic sequence.\n\n{'   '.join(map(str, terms))}\n\nFind an expression, in terms of n, for the nth term of this sequence." + tot(16, 3), es(e),
          ms(("M1", "for a correct start to a method to find the nth term, eg equal 2nd differences imply a term in n²"), ("M1", f"for working with {d2//2}n²"), ("A1", f"for {es(e)}")),
          [f"Second difference {d2}: {d2//2}n²", f"Subtract {d2//2}n² and find the linear part", es(e)], ["Using the second difference as the coefficient", "Errors in the linear part"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="algebra (quadratic sequences)", method="Half the second difference, then the linear remainder.", profile={"answer": "an² + bn + c"}, gen=q16, orig="3n² + 2n + 5")

# ---------------- Q17 turning point ----------------
def q17():
    out = []
    for a, b in [(7, 11), (15, 2), (4, 13)]:
        out.append(sh("new completed square", f"Write down the coordinates of the turning point on the graph of y = (x + {a})² − {b}\n\n( ____ , ____ )" + tot(17, 1), f"(−{a}, −{b})", ms(("B1", "cao")),
          [f"Turning point of (x + a)² − b is (−a, −b) = (−{a}, −{b})"], [f"({a}, −{b})", f"(−{a}, {b})"], cw="Write down"))
    return out
U["Q17_U01"] = dict(type="algebra (turning points)", method="The turning point of (x + a)² − b is (−a, −b).", profile={"answer": "two negative integers"}, gen=q17, orig="(−12, −7)")

# ---------------- Q18 cone painted ----------------
def q18():
    out = []
    for d, L, s in [(24, 30, 10), (16, 20, 5), (30, 25, 10)]:
        r = F(d, 2); top = L - s; rt = r * F(top, L); un = r * L - rt * top; assert un.denominator == 1 and un != 160
        out.append(sh("new cone and circle", f"The diagram represents a solid cone.\nCurved surface area of cone = πrl\n\nThe cone has a base diameter of {d} cm and a slant height of {L} cm.\nA circle is drawn around the surface of the cone at a slant height of {s} cm above the base.\nThe curved surface of the cone above the circle is painted grey.\n\nWork out the area of the curved surface of the cone that is not painted grey.\nGive your answer as a multiple of π\nYou must show all your working.\n\n____ cm²" + tot(18, 4), f"{un}π",
          ms(("P1", f"for process to find curved surface area of cone, eg π × {fs(r)} × {L} (= {fs(r*L)}π)"), ("P1", f"for process to find the radius of the smaller cone eg {fs(r)} × {top}/{L} (= {fs(rt)})", f"OR uses area scale factor, eg {fs(r*L)}π × ({top}/{L})² (= {fs(rt*top)}π)"),
             ("P1", f"for a complete process, eg {fs(r*L)}π − π × {fs(rt)} × {top}"), ("A1", f"for {un}π", "Award 0 marks for an answer with no supportive working")),
          [f"Whole curved surface = π × {fs(r)} × {L} = {fs(r*L)}π", f"Grey cone: slant {top} cm, radius {fs(r)} × {top}/{L} = {fs(rt)} cm", f"Grey area = π × {fs(rt)} × {top} = {fs(rt*top)}π", f"Not grey = {un}π cm²"], ["Using the diameter as r", f"Using a slant height of {s} for the grey cone", "Scaling the area by the length factor instead of its square"],
          figures=[{"type": "solid_diagram", "description": "cone with a circle drawn round it parallel to the base", "length_labels": {"slant height": f"{L} cm", "base diameter": f"{d} cm", "slant from base to circle": f"{s} cm"}}], cw="Work out"))
    return out
U["Q18_U01"] = dict(type="geometry (similar cones, surface area)", method="Whole curved surface minus the similar top cone's curved surface.", profile={"answer": "integer multiple of π"}, gen=q18, orig="160π")

# ---------------- Q19 iteration ----------------
def q19():
    out = []
    for h0, h1, c, t0 in [(1500, 1290, 30, "10 40"), (900, 774, 18, "14 05"), (2000, 1640, 40, "11 20")]:
        K = F(h1 - c, h0); h2 = K * h1 + c; h3 = K * h2 + c; assert K.denominator in (1, 2, 4, 5, 10, 20, 25, 50, 100) and h3 != F(7884, 10)
        hh, mm_ = map(int, t0.split()); t1 = f"{hh:02d} {mm_+1:02d}"; t3 = f"{hh:02d} {mm_+3:02d}"
        out.append(sh("new heights and constant", f"A hot air balloon is descending.\nThe height of the balloon n minutes after it starts to descend is hₙ metres.\nThe height of the balloon (n + 1) minutes after it starts to descend, hₙ₊₁ metres, is given by\nhₙ₊₁ = K × hₙ + {c} where K is a constant.\n\nThe balloon starts to descend from a height of {h0} metres at {t0}\nAt {t1} the height of the balloon is {h1} metres.\n\nWork out the height of the balloon at {t3}\n\n____ m" + tot(19, 4), dec(h3),
          ms(("P1", f"for substituting values, eg {h1} = K × {h0} + {c}"), ("P1", f"for process to find K, eg ({h1} − {c}) ÷ {h0} (= {dec(K)})"), ("P1", f"for complete process, eg \"{dec(K)}\" × {h1} + {c} (= {dec(h2)}); \"{dec(K)}\" × \"{dec(h2)}\" + {c}"), ("A1", f"for {dec(h3)} or {math.floor(h3)} or {math.ceil(h3)}")),
          [f"{h1} = K × {h0} + {c}, so K = {dec(K)}", f"{t1[:2]}:{int(t1[3:])+1:02d}: {dec(K)} × {h1} + {c} = {dec(h2)}", f"{t3[:2]}:{t3[3:]}: {dec(K)} × {dec(h2)} + {c} = {dec(h3)} m"], ["Stopping one step early", "Forgetting to add the constant", "Using the starting height each time"], cw="Work out"))
    return out
U["Q19_U01"] = dict(type="algebra (iteration, recurrence)", method="Find K from the first step, then iterate twice.", profile={"answer": "decimal height"}, gen=q19, orig="788.4")

# ---------------- Q20 sweets ----------------
Q20 = [(6, F(2, 7), F(1, 2)), (10, F(2, 5), F(2, 3)), (4, F(5, 8), F(11, 20))]
def q20_stem(i):
    yl, claim, both = Q20[i]
    return yl, claim, both, f"There are only red sweets and yellow sweets in a bag.\nThere are n red sweets in the bag.\nThere are {yl} yellow sweets in the bag.\n\nSajid is going to take at random a sweet from the bag and eat it.\nHe says that the probability that the sweet will be red is {claim}\n\n"
def q20a():
    out = []
    for i in range(3):
        yl, claim, both, s = q20_stem(i); nv = claim * yl / (1 - claim); assert nv.denominator > 1 and claim != F(7, 10)
        out.append(sh("new numbers", s + f"(a) Show why the probability cannot be {claim}\n\n(3)", f"n/(n + {yl}) = {claim} gives n = {fs(nv)}, which is not a whole number",
          ms(("M1", f"for n/(n + {yl})", "or starts to work with ratios"), ("M1", f"forms equation and clears fractions, eg {claim.denominator}n = {claim.numerator}(n + {yl})"), ("C1", f"gives the number of red sweets n = {fs(nv)} oe (not an integer)", "OR a complete written argument")),
          [f"P(red) = n/(n + {yl})", f"{claim.denominator}n = {claim.numerator}n + {claim.numerator*yl}", f"n = {fs(nv)}, not a whole number"], ["Not forming an equation", "Stopping without saying why it is impossible"], cw="Show"))
    return out
def q20b():
    out = []
    nn = sp.symbols('n')
    for i in range(3):
        yl, claim, both, s = q20_stem(i)
        eq = sp.expand((nn * (nn - 1)) * both.denominator - both.numerator * (nn + yl) * (nn + yl - 1)); sols = sp.solve(eq, nn)
        pos = [v for v in sols if v.is_integer and v > 1]; assert len(pos) == 1 and pos[0] != 28; v = pos[0]
        co_ = sp.Poly(eq, nn).all_coeffs(); g = math.gcd(*[int(t) for t in co_]); co_ = [int(t) // g for t in co_]
        if co_[0] < 0: co_ = [-t for t in co_]
        qs = f"{'' if co_[0] == 1 else co_[0]}n² {'+' if co_[1] >= 0 else '−'} {abs(co_[1])}n {'+' if co_[2] >= 0 else '−'} {abs(co_[2])} (= 0)"
        out.append(sh("new numbers", s + f"After Sajid has taken the first sweet from the bag and eaten it, he is going to take at random a second sweet from the bag.\n\nGiven that the probability that both the sweets he takes will be red is {both}\n\n(b) work out the number of red sweets in the bag.\nYou must show all your working.\n\n(5)", str(v),
          ms(("P1", f"for n/(n + {yl}) and (n − 1)/(n + {yl - 1}) oe"), ("P1", f"forms an appropriate equation, eg n/(n + {yl}) × (n − 1)/(n + {yl - 1}) = {both}"), ("P1", f"for correctly forming a quadratic ready for solving, eg {qs}"),
             ("P1", "process to solve quadratic equation, ft a 3 term quadratic"), ("A1", "cao", "Award 0 marks for a correct answer with no supportive working")),
          [f"P(both red) = n/(n + {yl}) × (n − 1)/(n + {yl-1})", f"Set equal to {both} and multiply out: {qs}", f"Solve: n = {v} (reject the negative root)"], ["Not reducing the totals for the second sweet", "Keeping the negative root", "Using n + 1 instead of n − 1"], cw="Work out"))
    return out
U["Q20_U01"] = dict(type="algebra (probability, show impossible)", method="Form n/(n + y) = p, solve, show n is not an integer.", profile={"answer": "non-integer n"}, gen=q20a, orig="n = 56/3")
U["Q20_U02"] = dict(type="algebra (probability without replacement, quadratic)", method="Product of two dependent probabilities, form and solve a quadratic.", profile={"answer": "whole number"}, gen=q20b, orig="28")

# ---------------- Q21 graph transformations ----------------
Q21a = [[(-4, 1), (-3, 3), (-1, 0), (0, 2), (2, 1)], [(-3, 0), (-2, -2), (0, 1), (1, 3), (3, 2)], [(-2, 2), (0, 0), (1, 1), (3, -1), (4, 2)]]
def q21a():
    out = []
    for pts in Q21a:
        ref = sorted((-a, b) for a, b in pts)
        out.append(sh("new curve", "The graph of the curve with equation y = f(x) is shown on the grid. It passes through " + ", ".join(f"({a}, {b})" for a, b in pts) + ".\n\n(a) On the grid, sketch the graph of the curve with equation y = f(−x)\n\n(2)", "Reflection in the y-axis: through " + ", ".join(f"({a}, {b})" for a, b in ref),
          ms(("C2", "for graph reflected in the y-axis", "Key points: " + ", ".join(f"({a}, {b})" for a, b in ref)), ("C1", "for a graph reflected in the x-axis or for a correct graph through four of the five key points")),
          ["f(−x) reflects the graph in the y-axis", "(a, b) → (−a, b)"], ["Reflecting in the x-axis", "Translating instead of reflecting"], figures=[{"type": "curve_graph", "points": pts, "smooth": True}], cw="Sketch"))
    return out
def q21b():
    out = []
    for f, p0, p1 in [(x**2 - 4*x + 7, (2, 3), (-1, 3)), (3 + 4*x - x**2, (2, 7), (2, 3)), (x**2 + 2*x + 4, (-1, 3), (2, 5))]:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; g = f.subs(x, x - dx) + dy
        assert f.subs(x, p0[0]) == p0[1] and g.subs(x, p1[0]) == p1[1]
        out.append(sh("new curve and translation", f"The curve C with equation y = {es(f)} is transformed by a translation to give the curve S such that the point {p0} on C is mapped to the point {p1} on S.\n\n(b) Find an equation for S.\n\n(2)".replace("(", "(").replace(", ", ", "), f"y = {es(g)}",
          ms(("C2", f"for y = {es(g)} oe", f"eg y = f(x {'−' if dx > 0 else '+'} {abs(dx)}){' + ' + str(dy) if dy > 0 else (' − ' + str(-dy) if dy < 0 else '')} written out" if dx else f"eg y = {es(f)} {'+' if dy > 0 else '−'} {abs(dy)}"), ("C1", "for a translation in the wrong direction, or the correct translation not expanded, or the expression without y =")),
          [f"Translation by ({dx}, {dy})", ("Replace x by (x " + ('−' if dx > 0 else '+') + f" {abs(dx)})") if dx else "x is unchanged", (f"Add {dy}" if dy > 0 else f"Subtract {-dy}") if dy else "No vertical change", f"y = {es(g)}"], ["Translating in the wrong direction (x + a instead of x − a)", "Changing only the constant"], cw="Find"))
    return out
U["Q21_U01"] = dict(type="algebra (graph transformations: reflection)", method="f(−x) reflects in the y-axis.", profile={"answer": "sketch"}, gen=q21a, orig="reflection in the y-axis")
U["Q21_U02"] = dict(type="algebra (graph transformations: translation)", method="Find the translation vector and replace x by x − a, add b.", profile={"answer": "equation"}, gen=q21b, orig="y = 5 + 2(x − 3) − (x − 3)²")

# ---------------- Q22 circle from tangent ----------------
def q22():
    out = []
    for (px, qy) in [(-10, 5), (30, -10), (-20, -15)]:
        r2 = F(px * px * qy * qy, px * px + qy * qy); assert r2.denominator == 1 and r2 != 80
        mt = F(-qy, px) if px else None; mt = F(qy, -px)
        out.append(sh("new tangent points", f"C is a circle with centre the origin.\nA tangent to C passes through the points ({px}, 0) and (0, {qy})\n\nWork out an equation of C.\nYou must show all your working." + tot(22, 5), f"x² + y² = {r2}",
          ms(("P1", f"for process to find gradient of tangent eg ({qy} − 0)/(0 − {px}) (= {fs(mt)})", f"or for {px}² + {qy}² (= {px*px+qy*qy})"), ("P1", f"for process to find gradient of normal/radius eg −1/{fs(mt)} (= {fs(-1/mt)})", f"or for √{px*px+qy*qy}"),
             ("P1", f"for equation of tangent eg y = {fs(mt)}x {'+' if qy > 0 else '−'} {abs(qy)} or equation of radius y = {fs(-1/mt)}x", "or similar triangles r/" + str(abs(qy)) + f" = {abs(px)}/√{px*px+qy*qy}"), ("P1", "for process to find the point of contact or r"), ("A1", f"x² + y² = {r2} oe")),
          [f"Tangent: y = {fs(mt)}x {'+' if qy > 0 else '−'} {abs(qy)}", f"Radius to the point of contact is perpendicular: y = {fs(-1/mt)}x", "Solve to find the point of contact", f"r² = {r2}"], ["Using the distance between the two points as the radius", "Forgetting that the radius is perpendicular to the tangent"], cw="Work out"))
    return out
U["Q22_U01"] = dict(type="algebra (circles and tangents)", method="Perpendicular from the origin to the tangent gives the radius.", profile={"answer": "x² + y² = integer"}, gen=q22, orig="x² + y² = 80")

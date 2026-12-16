"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2024 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2024_JUNE_1H"
U = {}; SKIP = {}
def mixed(x):
    x = F(x); w = x.numerator // x.denominator; r = x - w
    return f"{w} {fs(r)}" if w and r else (str(w) if not r else fs(r))

# Q01 nth term
def q01():
    out = []
    for seq in ((2, 9, 16, 23), (1, 7, 13, 19), (3, 8, 13, 18)):
        d = seq[1] - seq[0]; c = seq[0] - d; assert all(seq[i+1] - seq[i] == d for i in range(3)) and c < 0 and (d, c) != (4, -3)
        nt = f"{d}n − {-c}"
        out.append(sh("new sequence", f"Here are the first four terms of an arithmetic sequence.\n\n{'     '.join(map(str, seq))}\n\nFind an expression, in terms of n, for the nth term of this sequence.\n\n(Total for Question 1 is 2 marks)", nt,
          ms(("B2", f"for {nt} oe", f"Accept a different variable eg {d}x − {-c}; n = {nt} gets B1 only"), ("(B1", f"for {d}n + k where k ≠ {c} or is absent)")),
          [f"Common difference {d}", f"Zero term {seq[0]} − {d} = {c}", nt], ["Writing n + " + str(d), "Using the first term as the constant (" + f"{d}n + {seq[0]})"]))
    return out
U["Q01_U01"] = dict(type="algebra (nth term)", method="Common difference times n plus the zero term.", profile={"givens": "positive integers", "answer": "dn − c"}, gen=q01, orig="4n − 3")

# Q02(a) subtract mixed numbers
def q02a():
    out = []
    for a, b in ((F(29, 6), F(11, 4)), (F(38, 7), F(7, 3)), (F(34, 9), F(3, 2))):
        r = a - b; fa, fb = a - (a.numerator // a.denominator), b - (b.numerator // b.denominator); assert fa > fb and r > 1 and r != F(32, 15)
        L = math.lcm(a.denominator, b.denominator)
        out.append(sh("new mixed numbers", f"(a) Work out {mixed(a)} − {mixed(b)}\n\n(2)", mixed(r),
          ms(("M1", f"for a method to subtract using a common denominator with at least one fraction correct, eg {a.numerator*L//a.denominator}/{L} − {b.numerator*L//b.denominator}/{L}", "Use of decimals gets no credit unless it leads to a correct fraction"), ("A1", f"for {mixed(r)} oe eg {fs(r)}", "ISW incorrect conversion from improper fraction")),
          [f"Common denominator {L}", f"{fs(a)} − {fs(b)} = {fs(r)}", mixed(r)], ["Subtracting numerators and denominators", "Wrong common denominator"]))
    return out
# Q02(b) find the mistake (wrong numerator converting to a mixed number)
def q02b():
    out = []
    for nm, a, b, wrong in (("Aisha", F(7, 2), F(5, 9), 13), ("Leo", F(9, 4), F(5, 7), 15), ("Maya", F(8, 3), F(5, 7), 17)):
        pr = a*b; w = pr.numerator // pr.denominator; r = pr.numerator - w*pr.denominator; assert w == 1 and r != wrong and pr != F(35, 24)
        out.append(sh("new calculation", f"{nm} was asked to work out {mixed(a)} × {fs(b)}\n\nHere is the working and answer.\n\n{mixed(a)} × {fs(b)} = {fs(a)} × {fs(b)}\n= {pr.numerator}/{pr.denominator}\n= 1 {wrong}/{pr.denominator}\n\n{nm}'s answer is wrong.\n\n(b) What mistake has {nm} made?\n\n(1)", f"Converted {pr.numerator}/{pr.denominator} to a mixed number wrongly: it should be 1 {r}/{pr.denominator}, not 1 {wrong}/{pr.denominator}",
          ms(("C1", f"for explaining that the improper fraction was not converted to the correct mixed number, eg the {wrong} should be {r}, or 1 {wrong}/{pr.denominator} = {pr.denominator + wrong}/{pr.denominator} not {pr.numerator}/{pr.denominator}", "Not: should have used a common denominator; has not simplified; converted the fraction wrongly (with no detail)")),
          [f"{pr.numerator} = {pr.denominator} + {r}", f"Correct: 1 {r}/{pr.denominator}"], ["Saying the multiplication is wrong", "Vague 'converted wrongly' with no detail"]))
    return out
U["Q02_U01"] = dict(type="number (fractions)", method="Convert to improper fractions or split whole/fraction parts; common denominator.", profile={"givens": "mixed numbers", "answer": "mixed number"}, gen=q02a, orig="2 2/15")
U["Q02_U02"] = dict(type="number (fractions, error spotting)", method="Check the improper-to-mixed conversion.", profile={"answer": "explanation"}, gen=q02b, orig="9/24 should be 11/24")

# Q03 L-shaped floor, paint (yes/no flipped), effect of new coverage
Q03P = ((11, 9, 5, 7, 4, F(5, 2), 10, 8), (9, 7, 4, 5, 2, F(5, 2), 10, 12), (12, 9, 6, 7, 4, F(5, 2), 10, 9))
def q03_info(top, left, right, bottom, tins, per, cov, cov2):
    area = top*left - (top - bottom)*(left - right); litres = tins*per; enough = litres*cov >= area; enough2 = litres*cov2 >= area
    return area, litres, enough, enough2
def q03_stem(top, left, right, bottom, tins, per, cov, cov2):
    return f"[Diagram: plan of an L-shaped floor, all corners right angles. Top side {top} m, left side {left} m, right side {right} m, bottom side {bottom} m; the missing corner is at the bottom right]\n\nThe diagram shows a plan of a floor.\n\nPetra is going to cover the floor with paint.\n\nPetra has {tins} tins of paint.\nThere are {dec(per)} litres of paint in each tin.\n\nPetra thinks 1 litre of paint will cover {cov} m² of floor.\n\n"
def q03a():
    out = []
    for prm in Q03P:
        top, left, right, bottom, tins, per, cov, cov2 = prm; area, litres, enough, _ = q03_info(*prm); assert area != 68
        cover = litres*cov
        out.append(sh("new floor and paint; " + ("enough" if enough else "NOT enough (flipped)"), q03_stem(*prm) + "(a) Assuming Petra is correct, does she have enough paint to cover the floor?\nYou must show all your working.\n\n(4)", f"{'Yes' if enough else 'No'}: area {area} m², paint covers {dec(cover)} m² ({dec(litres)} litres; {dec(F(area, cov))} litres needed)",
          ms(("P1", f"for a process to find the area of one shape, eg {top} × {right} (= {top*right}) or {bottom} × {left} (= {bottom*left}) or {top} × {left} (= {top*left})"), ("P1", f"for a complete process to find the total area ({area})"),
             ("P1", f"for a complete process to find the area covered by {tins} tins, eg {tins} × {dec(per)} × {cov} (= {dec(cover)}), or the litres needed {area} ÷ {cov} (= {dec(F(area, cov))})"), ("A1", f"for '{'Yes' if enough else 'No'}' supported by correct figures, eg {area} (m²) and {dec(cover)} (m²)")),
          [f"Split the L-shape: total area {area} m²", f"Paint: {tins} × {dec(per)} = {dec(litres)} litres", f"Covers {dec(litres)} × {cov} = {dec(cover)} m²", f"{'Enough' if enough else 'Not enough'}"], ["Using the perimeter instead of the area", "Multiplying all the lengths together", "Forgetting the number of tins"], cw="Show"))
    return out
def q03b():
    out = []
    for prm in Q03P:
        top, left, right, bottom, tins, per, cov, cov2 = prm; area, litres, enough, enough2 = q03_info(*prm)
        assert enough != enough2
        ans = f"Yes, it affects the answer: {dec(litres)} litres now covers {dec(litres*cov2)} m², which is {'enough' if enough2 else 'not enough'} for {area} m²"
        out.append(sh("coverage change that DOES change the answer (flipped)", q03_stem(*prm) + f"The area of the floor is {area} m².\n\nActually, 1 litre of paint will cover {cov2} m² of floor.\n\n(b) Does this affect whether Petra has enough paint?\nYou must give a reason for your answer.\n\n(1)", ans,
          ms(("C1", f"for 'yes, it affects it' with a reason, eg she will {'now have enough' if enough2 else 'no longer have enough'} paint, or {dec(litres*cov2)} m² {'≥' if enough2 else '<'} {area} m²", "Must include a decision")), [f"New cover {dec(litres)} × {cov2} = {dec(litres*cov2)}", "Compare with the area"], ["Decision with no reason", "Saying 'she will need more paint' without comparing"]))
    return out
U["Q03_U01"] = dict(type="geometry (compound area, problem solving)", method="Split the shape, total area, compare paint coverage.", profile={"givens": "integers and one 1 d.p. value", "answer": "yes/no with figures"}, gen=q03a, orig="Yes (68 m² vs 75 m²)")
U["Q03_U02"] = dict(type="problem solving (effect of a changed assumption)", method="Recompute with the new rate and compare.", profile={"answer": "decision with reason"}, gen=q03b, orig="No effect")

# Q04 Venn diagram: complement and union probability
Q04P = (dict(Po=(21, 24, 27), B=(20,), Qo=(22, 26), out=(23, 25, 28, 29)), dict(Po=(32, 36), B=(30, 34, 38), Qo=(31, 35), out=(33, 37, 39)), dict(Po=(2, 4, 8), B=(6, 12), Qo=(3, 9), out=(1, 5, 7, 10, 11)))
def q04_stem(v):
    return f"[Venn diagram: universal set ξ with two overlapping circles P and Q. P only: {', '.join(map(str, v['Po']))}. P and Q: {', '.join(map(str, v['B']))}. Q only: {', '.join(map(str, v['Qo']))}. Outside both circles: {', '.join(map(str, v['out']))}]\n\nHere is a Venn diagram.\n\n"
def q04a():
    out = []
    for v in Q04P:
        comp = sorted(v['Qo'] + v['out'])
        out.append(sh("new numbers", q04_stem(v) + "(a) Write down the numbers that are in set P′\n\n(1)", ", ".join(map(str, comp)), ms(("B1", "cao")), ["P′ = everything not in P", ", ".join(map(str, comp))], ["Listing P instead of P′", "Leaving out the numbers outside both circles"], figures=[{"type": "venn", **{k: list(x) for k, x in v.items()}}]))
    return out
def q04b():
    out = []
    for v in Q04P:
        n = sum(len(x) for x in v.values()); u = len(v['Po']) + len(v['B']) + len(v['Qo']); p = F(u, n); assert p != F(5, 9)
        out.append(sh("new numbers", q04_stem(v) + "A number is chosen at random from the universal set, ξ\n\n(b) Find the probability that this number is in the set P ∪ Q\n\n(2)", fs(p),
          ms(("M1", f"for identification of {', '.join(map(str, sorted(v['Po'] + v['B'] + v['Qo'])))}, or a/{n} with 1 ≤ a < {n}, or {u}/b with b > {u}, or an incorrect form eg {u} : {n}"), ("A1", f"oe eg {u}/{n}", "Accept any equivalent fraction, decimal or percentage")),
          [f"P ∪ Q has {u} numbers", f"ξ has {n}", f"{u}/{n}"], ["Using P ∩ Q", "Wrong total in the denominator"], figures=[{"type": "venn", **{k: list(x) for k, x in v.items()}}]))
    return out
U["Q04_U01"] = dict(type="probability (Venn diagram notation)", method="Read the complement.", profile={"answer": "list of integers"}, gen=q04a, orig="10, 11, 13, 14, 16, 17")
U["Q04_U02"] = dict(type="probability (Venn diagram)", method="Count the union over the universal set.", profile={"answer": "fraction"}, gen=q04b, orig="5/9")

# Q05 estimation; under/overestimate flipped
Q05P = (("Tom", 487, "1.19", "500", "1.2", "over"), ("Sophie", 623, "0.42", "600", "0.4", "under"), ("Ravi", 296, "0.59", "300", "0.6", "over"))
def q05_stem(nm, d_, c, dr, cr, w):
    return f"{nm} drives a distance of {d_} kilometres on a motorway in France.\n{'He' if nm != 'Sophie' else 'She'} pays {c} euros for every 10 kilometres {'he' if nm != 'Sophie' else 'she'} drives.\n\n"
def q05a():
    out = []
    for prm in Q05P:
        nm, d_, c, dr, cr, w = prm; est = F(dr)/10*F(cr); assert est != 40
        out.append(sh("new distance and rate", q05_stem(*prm) + f"(a) Work out an estimate for the total amount that {nm} pays.\n\n(3)", f"{dec(est)} euros",
          ms(("P1", f"for using a value rounded to 1sf in a calculation eg {dr} ÷ 10 or {dr} × {cr}", f"Accept {c} rounded to {cr}"), ("P1", f"for a full process eg {dr} ÷ 10 × {cr} (= {dec(est)})"), ("A1", f"for a correct answer following through their correct rounded value(s), eg {dec(est)}")),
          [f"{d_} ≈ {dr}", f"{c} ≈ {cr}", f"{dr} ÷ 10 × {cr} = {dec(est)}"], ["Forgetting to divide by 10", "Not rounding (exact calculation)"]))
    return out
def q05b():
    out = []
    for prm in Q05P:
        nm, d_, c, dr, cr, w = prm; est = F(dr)/10*F(cr)
        out.append(sh(("overestimate (flipped)" if w == "over" else "underestimate"), q05_stem(*prm) + f"{nm} works out an estimate of {dec(est)} euros by rounding {d_} to {dr} and {c} to {cr}.\n\n(b) Is this estimate an underestimate or an overestimate?\nGive a reason for your answer.\n\n(1)", f"{w.capitalize()}estimate, as both numbers were rounded {'up' if w == 'over' else 'down'} ({d_} to {dr} and {c} to {cr})",
          ms(("C1", f"{w}estimate as both numbers were rounded {'up' if w == 'over' else 'down'}", "Must relate to the rounding")), ["Compare each rounded value with the actual", f"Both rounded {'up' if w == 'over' else 'down'}"], ["No reason given", "Reason about the answer not the rounding"]))
    return out
U["Q05_U01"] = dict(type="number (estimation)", method="Round to 1 s.f., then calculate.", profile={"givens": "3-digit integer, 2 d.p. money", "answer": "integer euros"}, gen=q05a, orig="40 euros")
U["Q05_U02"] = dict(type="number (estimation, under/over)", method="Direction of rounding.", profile={"answer": "under/over with reason"}, gen=q05b, orig="underestimate")

# Q06 equation of a line from a graph; parallel line
Q06P = ((F(2, 3), 2, [(-3, 0), (0, 2), (3, 4)], 3), (F(4, 3), 1, [(-3, -3), (0, 1), (3, 5)], 7), (F(5, 2), 2, [(-2, -3), (0, 2), (2, 7)], 4))
def q06a():
    out = []
    for m, c, pts, k in Q06P:
        assert all(F(p[1]) == m*p[0] + c for p in pts) and (m, c) != (F(3, 2), 3)
        eq = f"y = ({fs(m)})x + {c}"
        out.append(sh("new line", f"[Grid from −4 to 4 on both axes. Straight line L passes through {', '.join(f'({a}, {b})' for a, b in pts)}]\n\nHere is a straight line L drawn on a grid.\n\n(a) Find an equation for L.\n\n(3)", eq,
          ms(("M1", f"for a correct method to find the gradient, eg ({pts[2][1]} − {pts[1][1]})/({pts[2][0]} − 0) (= {fs(m)}), or identifies {c} as the intercept, or y = {fs(m)}x + c"), ("M1", f"for y = {fs(m)}x (+ c) or y = mx + {c}, m ≠ 0"), ("A1", f"{eq} oe")),
          [f"Gradient = rise/run = {fs(m)}", f"Intercept {c}", eq], ["Gradient as run/rise", "Using the x-intercept as c"], figures=[{"type": "graph", "line": eq, "points": pts}]))
    return out
def q06b():
    out = []
    for m, c, pts, k in Q06P:
        out.append(sh("new line M", f"M is a straight line with equation y = {k}x\n\n(b) Write down the equation of a straight line parallel to M.\n\n(1)", f"y = {k}x + c, c ≠ 0 (eg y = {k}x + 1)", ms(("B1", f"for y = {k}x + c, c ≠ 0 oe")), [f"Parallel ⇒ same gradient {k}"], ["Changing the gradient", "Writing y = " + str(k) + "x (the same line)"]))
    return out
U["Q06_U01"] = dict(type="algebra (equation of a line from a graph)", method="Gradient from two points, read the intercept.", profile={"answer": "y = (a/b)x + c, positive"}, gen=q06a, orig="y = (3/2)x + 3")
U["Q06_U02"] = dict(type="algebra (parallel lines)", method="Same gradient.", profile={"answer": "y = kx + c"}, gen=q06b, orig="y = 5x + c")

# Q07 fraction then linked ratios then percentage
def q07():
    out = []
    for nm, N, f, (a, b), (c, d_) in (("Kasim", 400, F(1, 4), (1, 3), (1, 2)), ("Jade", 320, F(5, 8), (1, 2), (1, 1)), ("Omar", 200, F(7, 10), (2, 3), (1, 1))):
        E = N*f; k = F(b, c); s, m, l = a, b, d_*k; tot = s + m + l; small = E*s/tot; pc = small/N*100
        assert E.denominator == 1 and small.denominator == 1 and pc.denominator == 2 and pc != F(15, 2)
        out.append(sh("new totals and ratios", f"{nm} has some small jars, some medium jars and some large jars.\n{'He' if nm != 'Jade' else 'She'} has a total of {N} jars.\n\n{fs(f)} of the {N} jars are empty.\n\nFor the empty jars,\n\nnumber of small jars : number of medium jars = {a} : {b}\nnumber of medium jars : number of large jars = {c} : {d_}\n\nWork out the percentage of {nm}'s jars that are empty small jars.\n\n(Total for Question 7 is 5 marks)", f"{dec(pc)}%",
          ms(("P1", f"for process to find the number of empty jars eg {f.numerator} ÷ {f.denominator} × {N} (= {E})"), ("P1", f"for start of process to deal with ratios eg {a} : {b} and {c*k} : {d_*k} or {a} : {b} : {dec(l)}"), ("P1", f"for process to find the number of empty small jars eg {a}/{tot} × {E} (= {small})"), ("P1", f"for process to find percentage eg {small}/{N} × 100"), ("A1", f"for {dec(pc)} oe")),
          [f"Empty: {E}", f"Ratio s : m : l = {a} : {b} : {dec(l)}", f"Small empty = {small}", f"{small}/{N} × 100 = {dec(pc)}%"], ["Not making the medium parts match before combining", "Percentage of the empty jars instead of all jars", "Adding the ratios as 1 + 2 + ..."]))
    return out
U["Q07_U01"] = dict(type="ratio (linked ratios, fractions, percentages)", method="Fraction of total; combine ratios through the common term; percentage of the whole.", profile={"answer": "percentage with .5"}, gen=q07, orig="7.5%")

# Q08 combined means
def q08():
    out = []
    for N, A, k, B in ((9, F(7, 2), 4, 3), (7, F(5, 2), 2, F(3, 2)), (12, F(3, 2), 4, F(9, 10))):
        rest = (N*A - k*B)/(N - k); assert (rest*10).denominator == 1 and rest != F(14, 5) and rest > A > B
        out.append(sh("new counts and means", f"Len has {N} parcels.\n\nThe mean weight of the {N} parcels is {dec(A)} kg.\nThe mean weight of {k} of the parcels is {dec(B)} kg.\n\nWork out the mean weight of the other {N - k} parcels.\n\n(Total for Question 8 is 3 marks)", f"{dec(rest)} kg",
          ms(("M1", f"for {N} × {dec(A)} (= {dec(N*A)}) or {k} × {dec(B)} (= {dec(k*B)})"), ("M1", f"for a complete method eg ({dec(N*A)} − {dec(k*B)}) ÷ {N - k}"), ("A1", f"for {dec(rest)} oe")),
          [f"Total = {dec(N*A)}", f"Known total = {dec(k*B)}", f"({dec(N*A)} − {dec(k*B)}) ÷ {N - k} = {dec(rest)}"], ["Averaging the two means", "Dividing by " + str(N) + " instead of " + str(N - k)]))
    return out
U["Q08_U01"] = dict(type="statistics (combined mean)", method="Totals from means; subtract; divide.", profile={"answer": "1 d.p."}, gen=q08, orig="2.8")

# Q09 multiplier to percentage decrease
def q09():
    out = []
    for item, mlt in (("jacket", "0.85"), ("sofa", "0.64"), ("bike", "0.4")):
        R = (1 - F(mlt))*100; assert R != 30 and R.denominator == 1
        out.append(sh("new multiplier", f"In a sale, the normal price of a {item} is reduced by R%\n\nGiven that\n\nsale price = {mlt} × normal price\n\nfind the value of R.\n\n(Total for Question 9 is 1 mark)", str(R), ms(("B1", "cao")), [f"{mlt} = 1 − R/100", f"R = {R}"], ["Giving " + str(int(F(mlt)*100)) + " (the percentage kept)"]))
    return out
U["Q09_U01"] = dict(type="number (percentage multipliers)", method="1 − multiplier as a percentage.", profile={"answer": "integer"}, gen=q09, orig="30")

# Q10 simultaneous equations
def q10():
    out = []
    for (a1, b1, a2, b2), (X, Y) in (((3, -2, 2, -5), (4, -1)), ((4, -3, 3, -2), (2, -5)), ((2, -3, 3, -4), (5, -2))):
        c1, c2 = a1*X + b1*Y, a2*X + b2*Y; assert a1*b2 - a2*b1 != 0 and (X, Y) != (3, -4) and X > 0 > Y
        e = lambda a, b, c: f"{a}x − {-b}y = {c}"
        out.append(sh("new equations", f"Solve the simultaneous equations\n\n{e(a1, b1, c1)}\n{e(a2, b2, c2)}\n\n(Total for Question 10 is 4 marks)", f"x = {X}, y = {Y}",
          ms(("M1", "for a correct method to eliminate either variable or rearrangement of one equation leading to substitution (condone one arithmetic error)"), ("A1", f"for either x = {X} or y = {Y}"), ("M1", "(dep M1) for a correct substitution of found value into one of the equations or a correct method leading to the second value (condone one arithmetic error)"), ("A1", f"for x = {X} and y = {Y}", "Trial and improvement methods score 0 marks unless both x and y are correct")),
          [f"Scale to match coefficients and eliminate", f"x = {X}", f"y = {Y}"], ["Adding when the signs need subtracting", "Sign error with the negative y"]))
    return out
U["Q10_U01"] = dict(type="algebra (simultaneous linear equations)", method="Eliminate one variable by scaling; substitute back.", profile={"answer": "positive integer x, negative integer y"}, gen=q10, orig="x = 3, y = −4")

# Q11 translation then rotation = single rotation
def q11():
    out = []
    import numpy as _np
    for A, t, c, cw in (([(-4, 1), (-3, 1), (-3, 3)], (5, -3), (1, 2), True), ([(1, 3), (3, 3), (1, 4)], (-6, -2), (-5, -2), True), ([(-5, -1), (-4, -1), (-4, 2)], (4, 2), (0, 3), False)):
        R = _np.array([[0, 1], [-1, 0]]) if cw else _np.array([[0, -1], [1, 0]])
        cc = _np.array(c); tt = _np.array(t)
        B = [tuple(int(v) for v in _np.array(p) + tt) for p in A]; C = [tuple(int(v) for v in cc + R @ (_np.array(p) - cc)) for p in B]
        rhs = cc - R @ cc + R @ tt; X = _np.linalg.solve(_np.eye(2) - R, rhs); assert all(abs(v - round(v)) < 1e-9 for v in X)
        X = tuple(int(round(v)) for v in X); assert X != (-4, 1)
        assert all(tuple(int(v) for v in _np.array(X) + R @ (_np.array(p) - _np.array(X))) in C for p in A)
        dirn = "clockwise" if cw else "anticlockwise"
        out.append(sh(f"new triangle, vector and centre; {dirn}", f"[Grid from −6 to 6 on both axes. Triangle A has vertices {', '.join(map(str, A))}]\n\nTriangle A is translated by the vector ({t[0]}, {t[1]}) (column vector) to give triangle B.\n\nTriangle B is rotated 90° {dirn} about the point {c} to give triangle C.\n\nDescribe fully the single transformation that maps triangle A onto triangle C.\n\n(Total for Question 11 is 3 marks)", f"Rotation 90° {dirn}, centre {X}",
          ms(("M1", f"for triangle B drawn at {', '.join(map(str, B))} or triangle C drawn at {', '.join(map(str, C))} or for rotating their B 90° {dirn} about {c}"), ("A2", f"for rotation 90° {dirn} centre {X}", f"Accept 270° {'anticlockwise' if cw else 'clockwise'}"), ("(A1", "for any 2 of the 3 aspects)", "No A marks if other transformations are also described")),
          [f"B: {', '.join(map(str, B))}", f"C: {', '.join(map(str, C))}", f"Find the centre: rotation 90° {dirn} about {X}"], ["Describing two transformations", "Missing the centre or direction"], figures=[{"type": "grid", "range": [-6, 6], "triangle_A": A}]))
    return out
U["Q11_U01"] = dict(type="geometry (combined transformations)", method="Draw B and C, find the single rotation centre.", profile={"answer": "rotation with centre"}, gen=q11, orig="Rotation 90° clockwise, centre (−4, 1)")

# Q12 match equations to graph shapes (letters reshuffled so the answer letter changes)
SHAPES = {"nq": "∩-shaped parabola crossing the y-axis above O and the x-axis twice", "rp": "reciprocal curve in the 1st and 3rd quadrants", "c3": "cubic with three x-intercepts, one at O, rising from bottom left",
          "ln": "straight line with positive gradient and positive y-intercept", "x3": "cubic y = kx³ shape through O, increasing", "mx3": "cubic through O, decreasing (top left to bottom right) with a flat point at O",
          "gn": "straight line through O with negative gradient", "uq": "∪-shaped parabola with its vertex on the negative y-axis", "rn": "reciprocal curve in the 2nd and 4th quadrants"}
ORIG = ["nq", "rp", "c3", "ln", "x3", "mx3", "gn", "uq", "rn"]; LET = "ABCDEFGHJ"
PERMS = (["uq", "c3", "rn", "gn", "mx3", "ln", "x3", "nq", "rp"], ["rn", "x3", "nq", "uq", "rp", "gn", "mx3", "c3", "ln"], ["ln", "mx3", "gn", "rp", "nq", "rn", "uq", "x3", "c3"])
def q12_stem(perm):
    return "Here are some graphs.\n\n" + "\n".join(f"Graph {LET[i]}: {SHAPES[k]}" for i, k in enumerate(perm)) + "\n\nWrite down the letter of the graph that could have the equation\n\n"
def q12(part, key, eqs, origL):
    def g():
        out = []
        for perm, eq in zip(PERMS, eqs):
            L = LET[perm.index(key)]; assert L != origL
            out.append(sh("graphs relabelled; new equation of the same type", q12_stem(perm) + f"({part}) {eq}\n\n(1)", L, ms(("B1", "cao")), [f"{eq} has the shape: {SHAPES[key]}", f"Graph {L}"], ["Confusing y = −x³ with y = x³", "Confusing the two reciprocal quadrants", "Confusing ∪ and ∩ parabolas"], figures=[{"type": "graph_set", "graphs": {LET[i]: SHAPES[k] for i, k in enumerate(perm)}}]))
        letters = [s["answer"] for s in out]; assert len(set(letters)) == 3
        return out
    g.__name__ = f"q12_{part}"; return g
U["Q12_U01"] = dict(type="graphs (recognising quadratic graphs)", method="Match the equation's family and features to the shape.", profile={"answer": "letter"}, gen=q12("i", "uq", ["y = x² − 9", "y = 2x² − 3", "y = x² − 1"], "H"), orig="H")
U["Q12_U02"] = dict(type="graphs (recognising cubic graphs)", method="Match the equation's family and sign to the shape.", profile={"answer": "letter"}, gen=q12("ii", "mx3", ["y = −2x³", "y = −x³", "y = −(1/2)x³"], "F"), orig="F")
U["Q12_U03"] = dict(type="graphs (recognising reciprocal graphs)", method="Sign of k in y = k/x gives the quadrants.", profile={"answer": "letter"}, gen=q12("iii", "rn", ["y = −3/x", "y = −8/x", "y = −1/x"], "J"), orig="J")

# Q13 histogram: frequency densities; estimate fraction in an interval
Q13P = ((120, [(0, 20, 24), (20, 30, 30), (30, 40, 36), (40, 60, 20), (60, 80, 10)], (25, 50)),
        (200, [(0, 5, 15), (5, 15, 54), (15, 20, 40), (20, 40, 72), (40, 50, 19)], (10, 30)),
        (160, [(0, 10, 12), (10, 25, 45), (25, 30, 28), (30, 50, 60), (50, 60, 15)], (15, 40)))
def q13_table(tot, rows):
    return f"The table gives information about the amount of time that each of {tot} people were in a shop.\n\n| Time (t minutes) | Frequency |\n" + "\n".join(f"| {a} < t ≤ {b} | {f} |" for a, b, f in rows) + "\n\n"
def q13a():
    out = []
    for tot, rows, iv in Q13P:
        assert sum(f for *_, f in rows) == tot
        fd = [F(f, b - a) for a, b, f in rows]; fds = ", ".join(dec(x) for x in fd)
        out.append(sh("new table", q13_table(tot, rows) + "(a) On a grid, draw a histogram for this information.\n\n(3)", f"Histogram with frequency densities {fds}",
          ms(("B3", "for fully correct histogram with axes scaled and labelled", f"Relative heights {fds}"), ("(B2", "for 4 correct bars or for frequency ÷ class width for all 5 frequencies and 2 correct bars of different widths)"), ("(B1", "for 2 correct bars of different widths or for frequency ÷ class width for at least 3 frequencies)")),
          ["Frequency density = frequency ÷ class width", fds, "Bars of the class widths with no gaps"], ["Plotting frequency instead of frequency density", "Unequal widths drawn equal"]))
    return out
def q13b():
    out = []
    for tot, rows, iv in Q13P:
        cnt = sum(F(f) * max(0, min(b, iv[1]) - max(a, iv[0])) / (b - a) for a, b, f in rows); assert cnt.denominator == 1
        fr = F(int(cnt), tot); ans = f"{int(cnt)}/{tot}" + (f" = {fs(fr)}" if fr.denominator != tot else "")
        parts = " + ".join(f"{fs(F(max(0, min(b, iv[1]) - max(a, iv[0])), b - a))} × {f}" if (min(b, iv[1]) - max(a, iv[0])) < (b - a) else f"{f}" for a, b, f in rows if min(b, iv[1]) - max(a, iv[0]) > 0)
        out.append(sh("new interval", q13_table(tot, rows) + f"(b) Work out an estimate for the fraction of these {tot} people who were in the shop for between {iv[0]} minutes and {iv[1]} minutes.\n\n(2)", ans,
          ms(("M1", f"for a method to find number of people in interval eg {parts} (= {int(cnt)})"), ("A1", f"for {int(cnt)}/{tot} oe")),
          [f"Proportion of each class inside {iv[0]}–{iv[1]}", f"{parts} = {int(cnt)}", ans], ["Taking whole classes only", "Not dividing by the total"]))
    return out
U["Q13_U01"] = dict(type="statistics (histograms)", method="Frequency density = frequency ÷ width.", profile={"answer": "heights to 1 d.p."}, gen=q13a, orig="heights 2, 3.5, 4.4, 2, 0.8")
U["Q13_U02"] = dict(type="statistics (estimating from a histogram)", method="Proportional parts of classes.", profile={"answer": "fraction"}, gen=q13b, orig="67/150")

# Q14 expand three brackets
x = sp.symbols("x")
def pf_(e): return str(e).replace("**3", "³").replace("**2", "²").replace("*", "").replace(" - ", " − ")
def q14():
    out = []
    for a, b, c in (((4, -1), (2, 1), (1, -2)), ((5, -2), (2, 3), (1, -3)), ((3, -1), (2, 5), (1, -4))):
        fs_ = [((p if p is not x else 1)*x + q) for p, q in (a, b, c)]
        e = sp.expand(fs_[0]*fs_[1]*fs_[2]); co = sp.Poly(e, x).all_coeffs()
        assert [1 if v > 0 else -1 for v in co] == [1, -1, -1, 1] and len(co) == 4, co
        assert e != sp.expand((3*x - 1)*(2*x + 3)*(x - 5))
        br = "".join(f"({pf_(f)})" for f in fs_); p1 = sp.expand(fs_[0]*fs_[1])
        out.append(sh("new brackets", f"Expand and simplify {br}\n\n(Total for Question 14 is 3 marks)", pf_(e),
          ms(("M1", f"for method to find the product of any two linear expressions (3 out of 4 terms correct or 4 correct terms ignoring signs), eg {pf_(p1)}"), ("M1", "for a complete method to obtain all terms, half of which are correct (ft their first product)"), ("A1", "cao")),
          [f"First two: {pf_(p1)}", f"Multiply by ({pf_(fs_[2])})", pf_(e)], ["Sign errors with the negative terms", "Not collecting like terms"]))
    return out
U["Q14_U01"] = dict(type="algebra (expanding triple brackets)", method="Expand two, then multiply by the third, collect.", profile={"answer": "cubic with sign pattern + − − +"}, gen=q14, orig="6x³ − 23x² − 38x + 15")

# Q15 sector area from arc length (non-calculator, in terms of π)
def q15():
    out = []
    for r, arc in ((8, 6), (9, 4), (10, 7)):
        ang = F(arc*360, 2*r); area = F(r*arc, 2); assert ang.denominator == 1 and area.denominator == 1 and area != 15
        out.append(sh("new radius and arc", f"[Diagram: sector OAB of a circle, centre O, OA = OB = {r} cm]\n\nOAB is a sector of a circle with centre O and radius {r} cm.\n\nThe length of the arc AB is {arc}π cm.\n\nWork out, in terms of π, the area of the sector.\nGive your answer in its simplest form.\n\n(Total for Question 15 is 4 marks)", f"{area}π cm²",
          ms(("P2", f"for process to find size of the angle, eg {arc}π × 360 ÷ (2 × π × {r}) (= {ang}), or working with proportion eg {arc}π/{2*r}π (= {fs(F(arc, 2*r))})"), ("(P1", f"for a first step eg x/360 × 2 × π × {r} = {arc}π)"), ("P1", f"(dep on P2) for process to find the area eg {ang}/360 × π × {r}² or {fs(F(arc, 2*r))} × π × {r}²"), ("A1", "cao")),
          [f"Angle = {arc}/{2*r} × 360 = {ang}°", f"Area = {ang}/360 × π × {r*r} = {area}π"], ["Using the diameter", "Leaving the answer as a decimal"]))
    return out
U["Q15_U01"] = dict(type="geometry (sectors, exact)", method="Angle from arc length, then sector area.", profile={"answer": "integer × π"}, gen=q15, orig="15π")

# Q16 algebraic probability without replacement: show that
def q16():
    rows = (("n orange sweets and 2 white sweets", "two orange sweets", "n(n − 1)/((n + 2)(n + 1))", "n/(n + 2) × (n − 1)/(n + 1)"),
            ("n orange sweets and 2 white sweets", "two white sweets", "2/((n + 2)(n + 1))", "2/(n + 2) × 1/(n + 1)"),
            ("n orange sweets and 1 white sweet", "an orange sweet first and then the white sweet", "1/(n + 1)", "n/(n + 1) × 1/n"))
    out = []
    n = sp.symbols("n", positive=True)
    for bag, ev, res, prod in rows:
        expr = sp.sympify(prod.replace("−", "-").replace("×", "*").replace("n(", "n*(").replace(")(", ")*("), locals={"n": n}); target = sp.sympify(res.replace("−", "-").replace("n(", "n*(").replace(")(", ")*("), locals={"n": n}); assert sp.simplify(expr - target) == 0
        out.append(sh("new bag or event", f"There are only {bag} in a bag.\n\nSaira takes at random a sweet from the bag and eats the sweet.\nShe then takes at random another sweet from the bag and eats this sweet.\n\nShow that the probability that Saira eats {ev} is {res}\n\n(Total for Question 16 is 2 marks)", f"shown: {prod} = {res}",
          ms(("M1", f"for the first or second probability, eg {prod.split(' × ')[0]} or {prod.split(' × ')[1]}"), ("A1", f"(dep) for {prod} oe = {res}", "Do not award A1 if errors seen")),
          [f"First: {prod.split(' × ')[0]}", f"Second (one fewer sweet): {prod.split(' × ')[1]}", f"Multiply: {res}"], ["Not reducing the total for the second sweet", "Adding instead of multiplying"], cw="Show that"))
    return out
U["Q16_U01"] = dict(type="probability (algebraic, without replacement)", method="Multiply the conditional probabilities and simplify.", profile={"answer": "algebraic fraction (given)"}, gen=q16, orig="(n − 1)/(n + 1)")

# Q17 surds
def q17a():
    out = []
    for p in (5, 11, 3):
        out.append(sh("new surd", f"(a) Rationalise the denominator of 1/√{p}\n\n(1)", f"√{p}/{p}", ms(("B1", f"for √{p}/{p} or k√{p}/({p}k)")), [f"Multiply top and bottom by √{p}"], ["Multiplying only the denominator"]))
    return out
def q17b():
    out = []
    for big, p in ((72, 2), (108, 3), (175, 7)):
        k = sp.sqrt(F(big, p)); assert k.is_integer; k = int(k); res = k - 1; assert (res, p) != (3, 5)
        out.append(sh("new surds", f"(b) Simplify fully √{big} − √{p}\n\n(2)", f"{res}√{p}", ms(("M1", f"for writing √{big} as √({k*k} × {p}) or √{k*k} × √{p} or {k}√{p}"), ("A1", f"for {res}√{p} or √{res*res*p}")), [f"√{big} = {k}√{p}", f"{k}√{p} − √{p} = {res}√{p}"], ["Subtracting under the root: √" + str(big - p), "Not taking out the largest square factor"]))
    return out
U["Q17_U01"] = dict(type="number (rationalising)", method="Multiply by √p/√p.", profile={"answer": "√p/p"}, gen=q17a, orig="√7/7")
U["Q17_U02"] = dict(type="number (simplifying surds)", method="Largest square factor, then collect.", profile={"answer": "k√p"}, gen=q17b, orig="3√5")

# Q18 recurring decimals sum: show that = m/D
def rec(nonrep, rep):
    """0.<nonrep>(<rep>) as a Fraction"""
    a = int(nonrep + rep) - (int(nonrep) if nonrep else 0); d = (10**len(rep) - 1) * 10**len(nonrep); return F(a, d)
def rtxt(nonrep, rep): return f"0.{nonrep}" + "".join(c + "̇" for c in rep)
def q18():
    out = []
    for (n1, r1), (n2, r2), D in ((("", "18"), ("1", "36"), 22), (("", "36"), ("1", "63"), 55), (("", "03"), ("1", "27"), 165)):
        s = rec(n1, r1) + rec(n2, r2); m = s * D; assert m.denominator == 1 and (int(m), D) != (25, 66)
        a, b = rec(n1, r1), rec(n2, r2)
        out.append(sh("new recurring decimals", f"Show that {rtxt(n1, r1)} + {rtxt(n2, r2)} can be written in the form m/{D} where m is an integer.\n\n(The dots show the recurring digits: {rtxt(n1, r1)} = 0.{n1}{r1*3}... and {rtxt(n2, r2)} = 0.{n2}{r2*3}...)\n\n(Total for Question 18 is 3 marks)", f"shown: {fs(a)} + {fs(b)} = {int(m)}/{D}",
          ms(("M1", f"for start of a method to convert 0.{n1}{r1*2}... or 0.{n2}{r2*2}... to a fraction, eg 100x = {r1}.{r1*2}... or {fs(a)}"), ("M1", f"for a method to convert both to fractions, eg {fs(a)} and {fs(b)}, or for the sum 0.{''.join(str(s.numerator*10**12//s.denominator).zfill(12))[:6]}... with two recurring decimals that subtract to a terminating value"), ("C1", f"for correct working leading to {int(m)}/{D}")),
          [f"{rtxt(n1, r1)} = {fs(a)}", f"{rtxt(n2, r2)} = {fs(b)}", f"Sum = {fs(s)} = {int(m)}/{D}"], ["Multiplying by 10 instead of 100 for a 2-digit repeat", "Treating the mixed recurring decimal as pure recurring"], cw="Show that"))
    return out
U["Q18_U01"] = dict(type="number (recurring decimals to fractions)", method="Multiply by powers of 10 and subtract; add the fractions.", profile={"answer": "m/D (given form)"}, gen=q18, orig="25/66")

# Q19 similar isosceles triangles: AB² = BC × AD
def q19():
    out = []
    for p, q in ((9, 16), (1, 8), (9, 7)):
        AD = p + q; AB = math.isqrt(p*AD); assert AB*AB == p*AD; r = F(AB, AD); rr = f"{r.numerator} : {r.denominator}"; assert rr != "2 : 5"
        out.append(sh("new ratio", f"[Diagram: triangle ABD with C on BD between B and D; triangle ABC is drawn inside]\n\nABC and DAB are similar isosceles triangles.\n\nAB = AC\nAD = BD\n\nBC : CD = {p} : {q}\n\nFind the ratio AB : AD\n\n(Total for Question 19 is 3 marks)", rr,
          ms(("P1", f"for using similar triangles to form an equation, eg AB/BC = AD/AB or AB/{p} = {AD}/AB"), ("P1", f"for process to find AB, eg √({p} × {AD}) (= {AB}), or the scale factor √({AD}/{p})"), ("A1", f"{rr} oe")),
          [f"BD = AD = {p} + {q} = {AD} parts", f"AB² = {p} × {AD} = {p*AD}", f"AB = {AB}", f"AB : AD = {AB} : {AD} = {rr}"], ["Matching the wrong sides in the similar triangles", "Using BC : CD directly"]))
    return out
U["Q19_U01"] = dict(type="geometry (similar triangles, ratio)", method="Corresponding sides: AB/BC = AD/AB.", profile={"answer": "ratio of integers"}, gen=q19, orig="2 : 5")

# Q20 index laws with roots
ROOT = {2: "√", 3: "∛", 4: "∜"}
def q20():
    out = []
    for b, r1, r2, pw, S in ((3, 2, 3, 4, 6), (5, 4, 2, 3, 7), (2, 2, 3, 7, 9)):
        y = F(pw, r2); n = S + F(1, r1) - y; assert n.denominator != 1 and n != F(35, 6) and n > 0
        out.append(sh("new base, roots and sum", NC_ if False else f"{b}^x = {b}^n / {ROOT[r1]}{b}     {b}^y = ({ROOT[r2]}{b})^{pw}\n\nGiven that x + y = {S}\n\nwork out the value of n.\n\n(Total for Question 20 is 3 marks)", f"{mixed(n)} (= {fs(n)})",
          ms(("P1", f"for {b}^x = {b}^(n − 1/{r1}) or {b}^y = {b}^({fs(y)}) or x = n − 1/{r1} or y = {fs(y)}"), ("P1", f"for x + y = n − 1/{r1} + {fs(y)} oe or {fs(S - y)} = n − 1/{r1}"), ("A1", f"oe eg {fs(n)}")),
          [f"{ROOT[r1]}{b} = {b}^(1/{r1}), so x = n − 1/{r1}", f"({ROOT[r2]}{b})^{pw} = {b}^({fs(y)}), so y = {fs(y)}", f"n = {S} + 1/{r1} − {fs(y)} = {fs(n)}"], ["Writing the root as a power of " + str(r1) + " instead of 1/" + str(r1), "Adding instead of subtracting the index when dividing"]))
    return out
U["Q20_U01"] = dict(type="algebra (laws of indices, fractional powers)", method="Write roots as fractional powers; equate indices.", profile={"answer": "mixed number / improper fraction"}, gen=q20, orig="5 5/6")

# Q21 cuboid: volume and surface area -> quadratic in h
def q21():
    out = []
    for L, w, h in ((12, 5, F(3, 2)), (15, 8, F(7, 2)), (24, 6, F(9, 2))):
        V = L*w*h; SA = 2*(L*w + L*h + w*h); assert V.denominator == 1 and SA.denominator == 1 and w > h and h != F(5, 2)
        hs = sp.symbols("h"); wh = V/L; eq = sp.expand((2*L*wh/hs + 2*L*hs + 2*wh - SA)*hs)
        sols = [F(str(s)) for s in sp.solve(eq, hs)]; assert h in sols and len(sols) == 2
        other = [s for s in sols if s != h][0]; assert other > h and abs(F(wh)/other - other) >= 0  # other root is the width
        out.append(sh("new cuboid", f"A solid cuboid has a volume of {V} cm³\nThe cuboid has a total surface area of {SA} cm²\n\nThe length of the cuboid is {L} cm.\nThe width of the cuboid is greater than the height of the cuboid.\n\nWork out the height of the cuboid.\nYou must show all your working.\n\n(Total for Question 21 is 5 marks)", f"{dec(h)} cm",
          ms(("P1", f"for forming an equation using the volume, eg {L}wh = {V} or wh = {dec(wh)}"), ("P1", f"for forming an equation using the surface area, eg 2({L}w + {L}h + wh) = {SA}"), ("P1", f"for eliminating one variable, eg {2*L}h + {dec(2*L*wh)}/h + {dec(2*wh)} = {SA} or a quadratic {pf_(sp.factor(eq))} = 0"),
             ("P1", f"for process to solve the quadratic equation, giving h = {dec(h)} or {dec(other)}"), ("A1", f"for {dec(h)} oe", "Not supported by working with both volume and surface area: A0")),
          [f"wh = {dec(wh)}", f"Surface area: {2*L}(w + h) + {dec(2*wh)} = {SA}", f"w + h = {dec(F(SA - 2*wh, 2*L))}", f"h = {dec(h)} (w = {dec(other)})"], ["Using only the volume", "Choosing the larger root as the height", "Forgetting the factor of 2 in surface area"]))
    return out
U["Q21_U01"] = dict(type="algebra (forming and solving a quadratic, 3D shapes)", method="Volume gives wh; surface area gives w + h; solve the quadratic.", profile={"answer": "decimal .5"}, gen=q21, orig="2.5")

# Q22(a) sketch trig graphs; (b) solve with exact values
def q22a():
    rows = (("y = cos x°", "0 ≤ x ≤ 360", "Starts at (0, 1), crosses at 90, minimum (180, −1), crosses at 270, ends at (360, 1)"),
            ("y = sin x°", "−180 ≤ x ≤ 180", "Starts at (−180, 0), minimum (−90, −1), through O, maximum (90, 1), ends at (180, 0)"),
            ("y = cos x°", "−180 ≤ x ≤ 180", "Starts at (−180, −1), crosses at −90, maximum (0, 1), crosses at 90, ends at (180, −1)"))
    out = []
    for f, rng, desc in rows:
        out.append(sh("new function or range", f"(a) Sketch the graph of {f} for {rng}\n\n(2)", f"Sketch: {desc}", ms(("M1", f"for correct shape for {rng}"), ("A1", "for fully correct sketch with labels at 1 and −1")), [desc], ["Swapping sin and cos", "Wrong range or amplitude"]))
    return out
def q22b():
    rows = (("√2 sin x° = −1", (225, 315), "sin 45 = 1/√2", "sin"), ("2 cos x° = −√3", (150, 210), "cos 30 = √3/2", "cos"), ("2 sin x° = −√3", (240, 300), "sin 60 = √3/2", "sin"))
    out = []
    for eq, sols, key, fn in rows:
        lhs, rhs = eq.split(" = "); val = {"√2 sin x° = −1": -1/math.sqrt(2), "2 cos x° = −√3": -math.sqrt(3)/2, "2 sin x° = −√3": -math.sqrt(3)/2}[eq]
        f = math.sin if fn == "sin" else math.cos
        found = [d for d in range(0, 361) if abs(f(math.radians(d)) - val) < 1e-9]; assert tuple(found) == sols and len(found) == 2
        out.append(sh("new equation", f"(b) Solve the equation {eq} for 0 ≤ x ≤ 360\n\n(2)", f"{sols[0]}, {sols[1]}", ms(("M1", f"for one correct solution or for {key}"), ("A1", "cao")), [f"{fn} x = {'−1/√2' if '√2' in eq else '−√3/2'}", f"Reference angle from {key}", f"x = {sols[0]}, {sols[1]}"], ["Giving the negative angle only", "Only one solution"]))
    return out
U["Q22_U01"] = dict(type="trigonometry (sketching trig graphs)", method="Key points of sin/cos.", profile={"answer": "sketch"}, gen=q22a, orig="y = sin x sketch")
U["Q22_U02"] = dict(type="trigonometry (exact values, solving)", method="Exact value then symmetry of the graph.", profile={"answer": "two angles, negative RHS"}, gen=q22b, orig="210, 330")

# Q23 circle and line: find the y-intercept
def q23():
    out = []
    for (a, b), c in (((9, 8), -1), ((13, 11), -1), ((6, 17), -1)):
        r2 = a*a + b*b; d = math.isqrt(r2 - c*c); assert d*d == r2 - c*c
        yq = -d; g = F(b - yq, a - c); g_other = F(b - d, a - c); k = b - g*a; assert g > 0 and g_other < 0 and k != -5
        out.append(sh("new points", f"C is a circle with centre (0, 0)\nL is a straight line.\n\nThe circle C and the line L intersect at the points P and Q.\nThe coordinates of P are ({a}, {b})\nThe x coordinate of Q is {c}\n\nL has a positive gradient and crosses the y-axis at the point (0, k)\n\nFind the value of k.\n\n(Total for Question 23 is 5 marks)", str(k),
          ms(("P1", f"for x² + y² = {r2} or {a}² + {b}² (= {r2})"), ("P1", f"for process to find y coordinate of Q, eg (±)√({r2} − ({c})²)"), ("P1", f"for selecting −√({r2} − ({c})²) eg y = {yq}"), ("P1", f"(dep P2) for process to find y intercept, eg ({b} − ({yq}))/({a} − ({c})) (= {g}) and substitutes x = {a}, y = {b} in y = {g}x + k"), ("A1", "cao")),
          [f"r² = {r2}", f"Q: y = ±{d}; positive gradient needs y = {yq}", f"Gradient {g}", f"k = {b} − {g} × {a} = {k}"], ["Choosing the positive y for Q", "Using r instead of r²", "Sign errors with the negative coordinates"]))
    return out
U["Q23_U01"] = dict(type="graphs (circle and line, gradient, intercept)", method="Radius² from P; Q's y from the circle, chosen by the gradient sign; line through P and Q.", profile={"answer": "negative integer"}, gen=q23, orig="−5")

# Examiner-report traps (1MA1 1H June 2024 report)
ER = {
 "Q01_U01": ["Answers like dn, dn + 1 using the wrong constant (examiner report)", "n + d or −cn + d (examiner report)"],
 "Q02_U01": ["Errors converting to improper fractions or to a common denominator (examiner report)", "Not using a common denominator (examiner report)"],
 "Q02_U02": ["Saying it should have been simplified, or used a common denominator, or 'keep, flip, change' (examiner report)"],
 "Q03_U01": ["Using the perimeter or multiplying all the lengths (examiner report)", "No decision stated (examiner report)"],
 "Q03_U02": ["No decision made (examiner report)", "Figures given that do not match their area (examiner report)"],
 "Q04_U01": ["Listing the numbers in P instead of P′ (examiner report)"],
 "Q04_U02": ["Giving P(P ∩ Q) instead of P(P ∪ Q) (examiner report)", "Wrong denominator (examiner report)"],
 "Q05_U01": ["Not rounding to 1 s.f., or rounding a decimal to 1 (poor estimate) (examiner report)", "Exact calculation instead of an estimate (examiner report)"],
 "Q05_U02": ["No reason, or a reason not about the rounding (examiner report)"],
 "Q06_U01": ["Wrong gradient (examiner report)", "Using x in place of y in the equation (examiner report)"],
 "Q06_U02": ["Not keeping the same gradient, eg changing the coefficient (examiner report)"],
 "Q07_U01": ["Not scaling one ratio so the medium parts match (examiner report)", "Finding a percentage of the empty jars, not of all jars (examiner report)"],
 "Q08_U01": ["Averaging the two means (examiner report)", "Division errors at the end (examiner report)"],
 "Q09_U01": ["Giving the multiplier as a percentage (the amount kept) or as a decimal (examiner report)"],
 "Q10_U01": ["Arithmetic errors multiplying or subtracting with negatives (examiner report)", "Errors solving for the second variable, eg sign of y (examiner report)"],
 "Q11_U01": ["Giving more than one transformation (examiner report)", "Rotating about the wrong centre (examiner report)"],
 "Q12_U01": ["Choosing a cubic or the ∩ parabola (examiner report)"],
 "Q12_U02": ["Confusing −x³ with x³ (examiner report)"],
 "Q12_U03": ["Choosing the reciprocal in the wrong quadrants (examiner report)"],
 "Q13_U01": ["Plotting frequency, not frequency density (examiner report)", "Axes not scaled and labelled (examiner report)", "Bars in the wrong intervals (examiner report)"],
 "Q13_U02": ["Giving the count instead of a fraction (examiner report)", "Using whole classes only"],
 "Q14_U01": ["Sign errors collecting terms (examiner report)", "Transcription errors (examiner report)"],
 "Q15_U01": ["Arithmetic errors finding the angle (examiner report)", "Assuming a simple fraction of a circle (examiner report)"],
 "Q16_U01": ["Not reducing the total for the second sweet (examiner report)", "Adding the probabilities (examiner report)", "Incorrect algebra after a correct product (examiner report)"],
 "Q17_U01": ["Finding the reciprocal instead of rationalising (examiner report)", "Simplifying √p/p to 1 (examiner report)"],
 "Q17_U02": ["Subtracting under the root (examiner report)", "Not using the largest square factor (examiner report)"],
 "Q18_U01": ["Wrong power of 10 for the mixed recurring decimal (examiner report)", "Arithmetic slips such as 1000x − 10x = 900x (examiner report)"],
 "Q19_U01": ["Using the given ratio directly, eg p : (p + q) (examiner report)", "Not matching corresponding sides (examiner report)"],
 "Q20_U01": ["Not writing roots as fractional indices (examiner report)", "Errors converting to a mixed number (examiner report)"],
 "Q21_U01": ["Assuming four faces are equal (examiner report)", "Dividing the surface area by 6 as if a cube (examiner report)"],
 "Q22_U01": ["Wrong period, or sketching the other trig function (examiner report)"],
 "Q22_U02": ["Only one solution, or negative angles outside the range"],
 "Q23_U01": ["Wrong gradient from choosing the wrong y for Q (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

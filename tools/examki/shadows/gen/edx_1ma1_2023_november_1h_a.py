"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2023 Paper 1H (non-calculator), units Q01_U01 to Q11_U02. 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return str(n).translate(SUP)
def pw(b, n): return str(b) if n == 1 else f"{b}{sup(n)}"
def M(s): return s.replace("-", "−")
def pf(n):
    f = sp.factorint(n); return " × ".join(f"{p}{sup(e) if e > 1 else ''}" for p, e in sorted(f.items()))
def lt(a, b): return f"({'' if a == 1 else a}x {'+' if b >= 0 else '−'} {abs(b)})"
def mx(k): return "" if k == 1 else f"{k} × "
def ex(a, b): return f"{'' if a == 1 else a}x {'+' if b >= 0 else '−'} {abs(b)}"

SKIP["Q02_U01"] = "1-mark recall: a^0 = 1 for every base, so no shadow can have a different answer"
SKIP["Q05_U01"] = "Ruler-and-compass construction on a printed line; cannot be described or marked in text"

# Q01 decimal multiplication
def q01():
    out = []
    for a, b in ((F(47, 10), F(36, 10)), (F(58, 10), F(23, 10)), (F(72, 10), F(26, 10))):
        p = a*b; digs = str(int(a*10*b*10))
        assert terminates(p) and int(p*100) % 10 != 0 and not is_int(p*10) and p != F(1512, 100)
        out.append(sh("new numbers", f"Work out {dec(a)} × {dec(b)}\n\n(Total for Question 1 is 3 marks)", dec(p),
          ms(("M1", f"for a complete method with relative place value correct including an intention to add all the appropriate elements of the calculation, eg {int(a*10)} × {int(b*10)} or a grid or column method", f"Condone one arithmetic error"), ("A1", f"for digits {digs}"), ("A1", f"(dep on M1) for correct placement of the decimal point into their final answer", f"If the answer is wrong, the digits {digs} with the point placed for 2 d.p. score A1 only if the M1 is earned")),
          [f"{int(a*10)} × {int(b*10)} = {digs}", "One decimal place in each number so two in the answer", f"{dec(p)}"], ["Misplacing the decimal point", "Missing a partial product", "Place value errors in the column method"]))
    return out
U["Q01_U01"] = dict(type="number (decimal multiplication)", method="Multiply as integers, place the decimal point.", profile={"givens": "1 d.p.", "answer": "2 d.p. decimal"}, gen=q01, orig="15.12")

# Q02 negative index
def q02b():
    out = []
    for b, n in ((5, 3), (2, 5), (4, 2)):
        v = F(1, b**n); assert terminates(v) and v != F(1, 25)
        out.append(sh("new base and power", f"Write down the value of {pw(b, -n)}\n\n(1)", f"1/{b**n}",
          ms(("B1", f"for 1/{b**n} oe", f"Accept {dec(v)}")), [f"{pw(b, -n)} = 1/{pw(b, n)}", f"= 1/{b**n}"], [f"Giving −{b**n}", f"Giving −{b*n} or {b}/{n}", "Giving the reciprocal of the base only"]))
    return out
U["Q02_U02"] = dict(type="indices (negative power)", method="a^-n = 1/a^n.", profile={"answer": "unit fraction"}, gen=q02b, orig="1/25")

def q02c():
    out = []
    for base, (a, b, c) in ((2, (6, 5, 4)), (3, (8, 4, 3)), (5, (7, 2, 5))):
        n = a + b - c; assert n != 6 and n > 0
        out.append(sh("new base and powers", f"(b) Write ({pw(base, a)} × {pw(base, b)})/{pw(base, c)} in the form {base}{chr(0x207F)} where n is an integer.\n\n(2)".replace(chr(0x207F), "ⁿ"), pw(base, n),
          ms(("M1", f"for a correct first step using a rule of indices, eg {pw(base, a + b)} (= {base}^{a + b}) or {pw(base, a - c)} or {pw(base, b - c)}", f"or for {' × '.join([str(base)]*(a + b - c))} or {base**n}"), ("A1", f"for {pw(base, n)}", f"Accept n = {n}")),
          [f"Multiply: {pw(base, a)} × {pw(base, b)} = {pw(base, a + b)}", f"Divide: {pw(base, a + b)} ÷ {pw(base, c)} = {pw(base, n)}"], [f"Multiplying the bases to get {base*base}{sup(a + b)}", f"Subtracting when multiplying or adding when dividing", "Dividing the powers instead of subtracting"]))
    return out
U["Q02_U03"] = dict(type="indices (multiply and divide powers)", method="Add powers, subtract powers.", profile={"answer": "single power of the base"}, gen=q02c, orig="2^6")

# Q03 prime factors, HCF
Q03P = ((140, 210), (198, 165), (180, 150))
def q03a():
    out = []
    for a, b in Q03P:
        assert pf(a) != "2² × 3 × 13"
        out.append(sh("new numbers", f"(a) Write {a} as a product of its prime factors.\n\n(2)", pf(a),
          ms(("M1", f"for a complete method to find prime factors, eg a factor tree with no more than one error, or division by prime factors, or for the primes {', '.join(str(p) for p in sorted(sp.factorint(a) for _ in [0])[0] for p in [p] * sp.factorint(a)[p])} (1 allowed)"), ("A1", f"for {pf(a)} oe", "Accept the factors written out in full")),
          [f"Divide by primes: {a} = {' × '.join(str(p) for p, e in sorted(sp.factorint(a).items()) for _ in range(e))}"], ["Stopping at a composite factor", "Writing a sum or a list instead of a product", "Counting 1 as prime"]))
    return out
def q03b():
    out = []
    for a, b in Q03P:
        h = math.gcd(a, b); assert h != 26 and h > 1
        fa, fb = sp.factorint(a), sp.factorint(b); common = [p for p in fa if p in fb]
        out.append(sh("new numbers", f"(b) Find the highest common factor (HCF) of {a} and {b}\n\n(2)", str(h),
          ms(("M1", f"for a correct factor tree for {b} (or {a} if not credited in part (a)) with no more than one arithmetic error, or listing factors of {a} or {b} with at least 4 correct for either, or the prime factors of {b} ({', '.join(str(p) for p in sorted(fb) for _ in range(fb[p]))}), or identifies a common factor other than 1 (eg {min(common)})"), ("A1", "cao")),
          [f"{a} = {pf(a)}", f"{b} = {pf(b)}", f"Common: {' × '.join(str(p) for p in sorted(common) for _ in range(min(fa[p], fb[p])))} = {h}"], ["Giving a common factor that is not the highest", "Giving the lowest common multiple", "Missing a repeated prime from the overlap"]))
    return out
def _f(n): return ', '.join(str(p) for p, e in sorted(sp.factorint(n).items()) for _ in range(e))
def q03a():
    out = []
    for a, b in Q03P:
        assert pf(a) != "2² × 3 × 13"
        out.append(sh("new numbers", f"(a) Write {a} as a product of its prime factors.\n\n(2)", pf(a),
          ms(("M1", f"for a complete method to find prime factors, eg a complete factor tree with no more than one error, or division by prime factors with no more than one error, or for {_f(a)} (1 allowed)"), ("A1", f"for {pf(a)} or {' × '.join(_f(a).split(', '))} oe")),
          [f"Divide by primes: {a} = {' × '.join(_f(a).split(', '))}", f"= {pf(a)}"], ["Stopping at a composite factor", "Writing a sum or a list instead of a product", "Counting 1 as prime"]))
    return out
U["Q03_U01"] = dict(type="number (prime factors)", method="Factor tree / repeated division.", profile={"answer": "product of primes in index form"}, gen=q03a, orig="2² × 3 × 13")
U["Q03_U02"] = dict(type="number (HCF)", method="Common prime factors.", profile={"answer": "integer"}, gen=q03b, orig="26")

# Q04 mean of the others
Q04N = ("Imran", "Chloe", "Dev")
Q04P = (("ropes", "length", "m", F(36, 10), 8, 3), ("parcels", "mass", "kg", F(54, 10), 9, 17), ("leaves", "length", "cm", F(64, 10), 10, 4))
def q04a():
    out = []
    for nm, (things, qty, u, m, v, _) in zip(Q04N, Q04P):
        tot = 5*m; r = (tot - v)/4; assert terminates(r) and r == F(int(r*10), 10) and r != F(35, 10) and r > 0 and v < tot
        out.append(sh("new context and numbers", f"The mean {qty} of 5 {things} is {dec(m)} {u}.\n\n{nm} measured the {qty} of one of the {things} as {v} {u}.\n\n(a) Work out the mean {qty} of the other 4 {things}.\n\n(3)", f"{dec(r)} {u}",
          ms(("P1", f"for a process to find the total {qty} of the 5 {things}, eg {dec(m)} × 5 (= {dec(tot)}), or for forming an equation, eg ({v} + 4x)/5 = {dec(m)}"), ("P1", f"for a complete process to find the mean of the other 4, eg ({dec(tot)} − {v}) ÷ 4"), ("A1", "oe")),
          [f"Total = {dec(m)} × 5 = {dec(tot)}", f"Other 4: {dec(tot)} − {v} = {dec(tot - v)}", f"Mean = {dec(tot - v)} ÷ 4 = {dec(r)}"], ["Dividing by 5 instead of 4 in the last step", f"Arithmetic errors dividing {dec(tot - v)} by 4", f"Subtracting {v} from {dec(m)}"]))
    return out
def q04b():
    out = []
    for nm, (things, qty, u, m, v, act) in zip(Q04N, Q04P):
        tot = 5*m; r = (tot - v)/4; r2 = (tot - act)/4; d = r2 - r; assert d != 0 and r2 > 0 and abs(d) == F(abs(act - v), 4)
        word = "increases" if d > 0 else "decreases"; amt = abs(d)
        out.append(sh("new context" + (" (mean increases)" if d > 0 else " (mean decreases)"), f"The mean {qty} of 5 {things} is {dec(m)} {u}.\n\n{nm} measured the {qty} of one of the 5 {things} as {v} {u}. {nm} used this to work out that the mean {qty} of the other 4 {things} is {dec(r)} {u}.\n\n{nm} made a mistake.\nThe {qty} of the {things[:-1] if things.endswith('s') else things} that {nm} measured was not {v} {u}.\nIt was {act} {u}.\nThe mean {qty} of all 5 {things}, {dec(m)} {u}, is correct.\n\nHow does this affect {nm}'s mean {qty} of the other 4 {things}?\n\n(1)", f"The mean {word} (by {dec(amt)} {u}), to {dec(r2)} {u}",
          ms(("C1", f"for explanation", f"Acceptable examples: it {word[:-1]}s the mean; my answer will be {'more' if d > 0 else 'less'}; the answer will be {dec(r2)}; it will be {dec(amt)} {'more' if d > 0 else 'less'}", f"Not acceptable examples: the mean will be {'less' if d > 0 else 'more'}; my answer will change; it would {'increase' if d > 0 else 'decrease'} the {qty}s of the other {things}")),
          [f"The measured {qty} is really {act} {u}, which is {'less' if act < v else 'more'} than {v} {u}", f"The total of all 5 is {dec(tot)} {u}, so the other 4 total {dec(tot - act)} {u} instead of {dec(tot - v)} {u}", f"The mean {word} to {dec(r2)}"], ["Saying the mean goes the wrong way", f"Describing what happens to the {qty}s of the other {things} instead of the mean", "Saying only that the answer changes"]))
    return out
U["Q04_U01"] = dict(type="averages (mean of the rest)", method="Total = mean x n, subtract, divide by n - 1.", profile={"givens": "1 d.p.", "answer": "1 d.p. decimal"}, gen=q04a, orig="3.5 cm")
U["Q04_U02"] = dict(type="averages (effect of changing a value)", method="Compare totals.", profile={"answer": "direction of change"}, gen=q04b, orig="Reduces the mean")

def cf(k):
    return '' if k == 1 else str(k)

# Q06 isosceles triangle with a ratio
Q06P = (((4, 1), "ABD", "ABC"), ((5, 2), "PQS", "PQR"), ((7, 4), "KLN", "KLM"))
def q06():
    out = []
    for (p, q), tri, line in Q06P:
        parts = 2*p + q; assert 180 % parts == 0 and p > q
        y = F(180, parts) * q; x = F(180, parts) * p; w = 180 - y; assert 2*x + y == 180 and w != 144 and is_int(w) and is_int(x) and is_int(y)
        A, B, D = tri; C = line[2]; unit = F(180, parts)
        out.append(sh("new ratio" + ("" if tri == "ABD" else " and labels"), f"[Diagram: isosceles triangle {tri}. The straight line {line} passes through {A}, {B} and {C} in that order, so {B} lies between {A} and {C}.\nAngle {B}{A}{D} = x°, angle {A}{B}{D} = y°, angle {D}{B}{C} = w°.]\n\n{B}{A} = {B}{D}\nx : y = {p} : {q}\n\nWork out the value of w.\n\n(Total for Question 6 is 4 marks)", f"w = {w}",
          ms(("P1", f"for using the ratio, eg x = {fs(F(p, q))}y or {p}y... ".replace("... ", "") if False else f"for using the ratio, eg x = {cf(p)}k and y = {cf(q)}k, or {p} + {p} + {q} (= {2*p + q}) (parts)", f"The first two marks may be awarded in either order", f"Award P2 for x = {x} or y = {y}"), ("P1", f"for using angle facts to give an equation, eg x + x + y = 180 or {cf(p)}k + {cf(p)}k + {cf(q)}k = 180 or y + w = 180", f"or for 180 ÷ {parts} (= {unit})"), ("P1", f"for a complete process, eg 180 − ({q} × {unit}) or 180 − {y}"), ("A1", "cao")),
          [f"Base angles of the isosceles triangle are equal: both are x", f"{p} + {p} + {q} = {parts} parts, so 1 part = 180 ÷ {parts} = {unit}", f"y = {q} × {unit} = {y}", f"w = 180 − {y} = {w}"], [f"Treating x and y as the angles in the ratio and assuming x + y = 180 (x = {F(180*p, p + q)})", "Giving y or x as the answer", "Forgetting the second equal base angle"]))
    return out
U["Q06_U01"] = dict(type="angles (isosceles triangle with a ratio)", method="Angle sum with the ratio, then angles on a line.", profile={"answer": "integer degrees"}, gen=q06, orig="144")

# Q07 shelves
Q07N = ("Tariq", "Elena", "Kwame")
Q07P = ((9, (2, 3), (3, -4), 250, "books"), (12, (4, 1), (1, -3), 400, "tins of paint"), (7, (3, 2), (2, -1), 350, "bags of flour"))
def q07():
    out = []
    for nm, (x, (a, b), (c, d), per, what) in zip(Q07N, Q07P):
        B = a*x + b; C = c*x + d; T = x + B + C; k = 1 + a + c; sb = b + d; assert (T - sb) == k*x and C > 0 and x != 8 and per*x != 2400
        out.append(sh("new expressions and context", f"{nm} has three shelves of {what}.\nThere are x {what} on shelf A.\nThere are {lt(a, b)} {what} on shelf B.\nThere are {lt(c, d)} {what} on shelf C.\nThere is a total of {T} {what} on the three shelves.\nAll the {what} have the same mass.\nThe {what} on shelf B have a total mass of {B*per} g.\n\nWork out the total mass of the {what} on shelf A.\n\n(Total for Question 7 is 5 marks)", f"{x*per} g",
          ms(("P1", f"for setting up an equation in x, eg x + {lt(a, b)} + {lt(c, d)} = {T} or {ex(k, sb)} = {T} or x = {T - sb} ÷ {k} (= {x})"), ("P1", f"for substituting \"{x}\" into either {lt(a, b)} or {lt(c, d)}, eg {mx(a)}\"{x}\" {'+' if b >= 0 else '−'} {abs(b)} (= {B}) or {mx(c)}\"{x}\" {'+' if d >= 0 else '−'} {abs(d)} (= {C})"), ("P1", f"for finding the mass of one item, eg {B*per} ÷ \"{B}\" (= {per})"), ("P1", f"for finding the mass of the {what} on shelf A, eg \"{per}\" × \"{x}\""), ("A1", "cao")),
          [f"{ex(k, sb)} = {T}, so x = {x}", f"Shelf B has {B} {what}", f"Mass of one = {B*per} ÷ {B} = {per} g", f"Shelf A: {x} × {per} = {x*per} g"], ["Stopping at the mass of one item", "Not forming a correct equation for the total", f"Using {x} as the number on shelf B", "Dealing with the − sign in the shelf C expression incorrectly"]))
    return out
U["Q07_U01"] = dict(type="algebra (form and solve an equation, then use it)", method="Equation for total, number on B, mass of one, mass of A.", profile={"answer": "integer grams"}, gen=q07, orig="2400")

# Q08 reverse percentage
def q08():
    out = []
    for pc, sale, item in ((25, 630, "sofa"), (35, 780, "winter coat"), (45, 495, "television")):
        orig = F(sale*100, 100 - pc); assert is_int(orig) and orig != 1100
        out.append(sh("new percentage and price", f"The normal price of a {item} is reduced by {pc}% in a sale.\nThe price of the {item} in the sale is £{sale}\n\nWork out the normal price of the {item}.\n\n(Total for Question 8 is 2 marks)", f"£{orig}",
          ms(("M1", f"for a complete method to find the original cost, eg {sale} ÷ (100 − {pc}) × 100 or {sale} ÷ {dec(F(100 - pc, 100))} oe"), ("A1", "cao")),
          [f"{100 - pc}% = £{sale}", f"1% = £{dec(F(sale, 100 - pc))}", f"100% = £{orig}"], [f"Finding {pc}% of £{sale} and adding it on", f"Adding {pc}% of £{sale} gives £{sale + F(pc*sale, 100)}", "Treating the sale price as 100%"]))
    return out
U["Q08_U01"] = dict(type="percentages (reverse percentage)", method="Sale price is (100 - p)%, find 1% then 100%.", profile={"answer": "integer £"}, gen=q08, orig="1100")

# Q09 ratio graph
Q09P = ((("pancake batter", "cups of flour", "cups of milk", "milk", "flour", 4, 7, 10, 14), "number of cups of milk needed for each cup of flour"), (("a paint mix", "litres of white paint", "litres of blue paint", "blue paint", "white paint", 5, 2, 10, 4), "number of litres of blue paint needed for each litre of white paint"), (("porridge", "cups of oats", "cups of milk", "milk", "oats", 5, 8, 10, 16), "number of cups of milk needed for each cup of oats"))
def q09a():
    out = []
    for (ctx, xn, yn, yw, xw, p, q, xm, ym), meaning in Q09P:
        assert (p, q) != (4, 5)
        out.append(sh("new context and ratio", f"To make {ctx}\nthe number of {xn} (x) : the number of {yn} (y) = {p} : {q}\n\n(a) Use this information to draw a graph to show the relationship between the number of {xn} and the number of {yn} needed to make {ctx}.\n[Grid: x-axis, {xn}, from 0 to {xm}; y-axis, {yn}, from 0 to {ym}.] Describe your line by giving the points it passes through.\n\n(2)", f"A straight line through (0, 0), ({p}, {q}) and ({2*p}, {2*q}); y = ({fs(F(q, p))})x",
          ms(("B2", f"for a correct line drawn, or described as a single straight line through the origin and ({p}, {q}), eg through (0, 0), ({p}, {q}) and ({2*p}, {2*q}), or y = ({fs(F(q, p))})x with points stated"), ("(B1", f"for stating or plotting at least 2 points on the line, eg (0, 0) and ({p}, {q}) or ({p}, {q}) and ({2*p}, {2*q}), or giving the equation of the line, eg y = ({fs(F(q, p))})x")),
          [f"{p} : {q} gives the point ({p}, {q})", f"Doubling gives ({2*p}, {2*q}); the origin (0, 0) is also on the line", "Join with a single straight line from the origin"], [f"Plotting ({q}, {p}) instead of ({p}, {q})", "A line that does not go through the origin", "Points not joined in a single straight line"],
          figures=[{"type": "grid", "x_label": xn, "y_label": yn, "x_range": [0, xm], "y_range": [0, ym]}]))
    return out
def q09b():
    out = []
    for (ctx, xn, yn, yw, xw, p, q, xm, ym), meaning in Q09P:
        g = F(q, p); assert g != F(5, 4) and terminates(g)
        out.append(sh("new ratio", f"To make {ctx}\nthe number of {xn} (x) : the number of {yn} (y) = {p} : {q}\n\nA straight line has been drawn through (0, 0), ({p}, {q}) and ({2*p}, {2*q}) to show this relationship.\n\n(b)(i) Find the gradient of the line.\n\n(1)", f"{dec(g)}",
          ms(("B1", f"for {dec(g)} oe", f"Accept answers in the form a/b where a and b are integers, eg {q}/{p}; or ft their line")),
          [f"Gradient = change in y ÷ change in x = {q} ÷ {p}", f"= {dec(g)}"], [f"Finding {p} ÷ {q}, change in x ÷ change in y", "Using a triangle with misread values"]))
    return out
def q09c():
    out = []
    for (ctx, xn, yn, yw, xw, p, q, xm, ym), meaning in Q09P:
        g = F(q, p)
        out.append(sh("new context", f"To make {ctx}\nthe number of {xn} (x) : the number of {yn} (y) = {p} : {q}\n\nA straight line through the origin has been drawn to show this relationship. The gradient of the line is {dec(g)}\n\n(b)(ii) Write down what the gradient represents in this context.\n\n(1)", f"The {meaning}",
          ms(("C1", "for explanation", f"Acceptable examples: the {meaning}; every 1 of {xn} needs {dec(g)} of {yn}; for every {p} {xn} there are {q} {yn}", "Not acceptable examples: y ÷ x on its own; the gradient represents the steepness of the line; the ratio or proportionality with no context")),
          [f"Gradient = y ÷ x = {yn} per {xn[:-1] if xn.endswith('s') else xn}".replace("cups of flour", "cup of flour"), f"y per 1 x: {dec(g)}"], ["Referring only to steepness", f"Swapping the quantities: the number of {xw} for each unit of {yw}", "Not mentioning the context"]))
    return out
U["Q09_U01"] = dict(type="ratio (draw a graph of a ratio)", method="Plot (0,0) and a scaled point from the ratio.", profile={"answer": "straight line through the origin"}, gen=q09a, orig="Line through (0, 0) and (4, 5)")
U["Q09_U02"] = dict(type="graphs (gradient of a line)", method="Change in y over change in x.", profile={"answer": "terminating decimal"}, gen=q09b, orig="1.25")
U["Q09_U03"] = dict(type="graphs (meaning of the gradient)", method="Interpret y per unit x in context.", profile={"answer": "words"}, gen=q09c, orig="The number of cups of water per cup of rice")

# Q10 area of circle from circumference
def q10():
    out = []
    for C, u in ((14, "cm"), (6, "m"), (16, "mm")):
        r = F(C, 2); area = r*r; assert area != 25 and is_int(r)
        out.append(sh("new circumference and unit", f"The circumference of a circle is {C} {u}.\n\nWork out the area of the circle.\nGive your answer in terms of π.\n\n(Total for Question 10 is 3 marks)", f"{area.numerator}/π {u}²",
          ms(("P1", f"for showing πd = {C} or 2πr = {C} or r = {C}/(2π) or d = {C}/π"), ("P1", f"(dep P1) for using r = {C}/(2π) (= {r}/π) or d = {C}/π in πr², eg π × ({r}/π)²"), ("A1", f"for {area}/π oe", "Need not be simplified but needs to show a single value of π")),
          [f"2πr = {C}, so r = {C}/(2π) = {r}/π", f"Area = π × ({r}/π)² = π × {r**2}/π²", f"= {area}/π {u}²"], [f"Writing r = {C/2}π instead of dividing by π", "Omitting brackets when squaring r", "Leaving π in the numerator and denominator", f"Using C = πr²"]))
    return out
U["Q10_U01"] = dict(type="circles (area from circumference, in terms of pi)", method="Find r from 2 pi r, then pi r squared.", profile={"answer": "fraction over pi"}, gen=q10, orig="25/π")

# Q11 box plot
Q11P = (dict(who="Ben", ctx="number of visitors to a museum", unit="visitors", N=60, least=150, lq=340, med=420, uq=560, rng=500, xr=(100, 700), name="Number of visitors", ph="there were {c} {uq} visitors"),
        dict(who="Priya", ctx="number of minutes it took to walk to school", unit="minutes", N=100, least=12, lq=26, med=31, uq=42, rng=38, xr=(10, 55), name="Time (minutes)", ph="the walk took {c} {uq} minutes"),
        dict(who="Jo", ctx="number of customers in a cafe", unit="customers", N=48, least=80, lq=215, med=260, uq=380, rng=360, xr=(50, 500), name="Number of customers", ph="there were {c} {uq} customers"))
def _chk(p):
    assert p['least'] < p['lq'] < p['med'] < p['uq'] < p['least'] + p['rng'] and p['uq'] != 1200 and p['N'] % 4 == 0
def q11a():
    out = []
    for p in Q11P:
        _chk(p); mx = p['least'] + p['rng']
        out.append(sh("new data", f"{p['who']} recorded the {p['ctx']} on each of {p['N']} days.\n\nThe incomplete table and the incomplete box plot give information about the results.\n\nLeast number: {p['least']}\nLower quartile: (blank)\nMedian: {p['med']}\nUpper quartile: (blank)\nRange: {p['rng']}\n\n[Box plot on a horizontal axis, {p['name']}, from {p['xr'][0]} to {p['xr'][1]}: a rectangle is drawn from {p['lq']} to {p['uq']} with no median line and no whiskers.]\n\n(a)(i) Use the information in the table to complete the box plot.\n(ii) Use the information in the box plot to complete the table.\nGive the end points of each whisker and the position of the median line, and the two missing values.\n\n(3)",
          f"Median line at {p['med']}; whiskers from {p['least']} to {p['lq']} and from {p['uq']} to {mx}. Lower quartile {p['lq']}, upper quartile {p['uq']}",
          ms(("B2", f"for fully correct box plot, with median at {p['med']}, lower whisker from {p['least']} to {p['lq']} and upper whisker from {p['uq']} to {mx}", "Accept ends that are marked (eg line, cross, dot) or defined by the end of the whiskers if clear"), ("(B1", f"for median plotted at {p['med']} or whiskers plotted finishing at {p['least']} and {mx}"), ("B1", f"for {p['lq']} and {p['uq']} correctly placed in the table")),
          [f"Greatest = least + range = {p['least']} + {p['rng']} = {mx}", f"Median line at {p['med']}", f"Lower quartile = left end of the box = {p['lq']}; upper quartile = right end = {p['uq']}"], ["Not using the range to find the greatest value, so one whisker is missing", f"Drawing median lines at both {p['med']} and {p['uq']}", "Misreading the scale for the quartiles"],
          figures=[{"type": "table", "columns": ["", p['name']], "rows": [["Least number", str(p['least'])], ["Lower quartile", ""], ["Median", str(p['med'])], ["Upper quartile", ""], ["Range", str(p['rng'])]]}, {"type": "box_plot", "axis": list(p['xr']), "box": [p['lq'], p['uq']]}]))
    return out
def q11b():
    out = []
    for p in Q11P:
        _chk(p); n = F(3, 4)*p['N']; assert is_int(n) and n != 60
        ph = p['ph'].format(c=('less than' if p['unit'] == 'minutes' else 'fewer than'), uq=p['uq'])
        out.append(sh("new data", f"{p['who']} recorded the {p['ctx']} on each of {p['N']} days.\n\nFrom the box plot, the least number was {p['least']}, the lower quartile {p['lq']}, the median {p['med']}, the upper quartile {p['uq']}, and the range {p['rng']}\n\nOn some of these {p['N']} days {ph}.\n\n(b) Work out an estimate for the number of days on which {ph}.\n\n(2)", f"{n}",
          ms(("M1", f"for a complete method, eg 3/4 × {p['N']} oe"), ("A1", "cao")),
          [f"{p['uq']} is the upper quartile, so 3/4 of the days are below it", f"3/4 × {p['N']} = {n}"], [f"Dividing {p['uq']} by {p['N']}", "Using 1/4 or 1/2 of the days instead of 3/4", "Not realising box plots split the data into four equal parts"]))
    return out
U["Q11_U01"] = dict(type="statistics (box plot and table)", method="Greatest = least + range; read quartiles from the box.", profile={"answer": "box plot and two values"}, gen=q11a, orig="Median at 900, whiskers 300 to 780 and 1200 to 1300; 780 and 1200")
U["Q11_U02"] = dict(type="statistics (estimate from the upper quartile)", method="3/4 of N lie below Q3.", profile={"answer": "integer"}, gen=q11b, orig="60")

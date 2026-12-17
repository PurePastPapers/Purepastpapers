"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2024 Paper 3H (calculator). 3 shadows per unit."""
from common import *
P = "EDX_1MA1_2024_JUNE_3H"
U = {}; SKIP = {}
def s3(v): return f"{float(v):#.3g}"
def sf(m, e): return f"{dec(m)} × 10^{e}".replace("^-", "^−")

# Q01 HCF
def q01():
    out = []
    for a, b in ((84, 140), (90, 126), (99, 165)):
        h = math.gcd(a, b); assert h != 21 and h not in (a, b)
        out.append(sh("new pair", f"Find the highest common factor (HCF) of {a} and {b}\n\n(Total for Question 1 is 2 marks)", str(h),
          ms(("M1", f"for a complete factor tree for {a} or {b} with no more than one arithmetic error", f"or for listing at least 4 correct factors of {a} or {b}", f"or for the prime factors of {a} or {b}"), ("A1", "cao")),
          [f"Prime factors of {a} and {b}", "Multiply the common prime factors", f"HCF = {h}"], ["Giving the LCM", "Giving only one common prime factor", "Listing common factors but not choosing the highest"]))
    return out
U["Q01_U01"] = dict(type="number (HCF)", method="Prime factorise and take common factors.", profile={"answer": "integer"}, gen=q01, orig="21")

# Q02 standard form
def q02a():
    out = []
    for m, e in ((F(68, 10), 5), (F(29, 10), 3), (F(41, 10), 6)):
        v = m*10**e; assert is_int(v)
        out.append(sh("new number", f"(a) (i) Write {sf(m, e)} as an ordinary number.\n\n(1)", str(v), ms(("B1", "cao")), [f"Move the digits {e} places left (multiply by 10^{e})"], ["Wrong number of zeros", "Moving the decimal point the wrong way"], cw="Write"))
    return out
def q02b():
    out = []
    for m, e in ((F(36, 10), -4), (F(82, 10), -6), (F(59, 10), -3)):
        v = m*F(10)**e
        out.append(sh("new number", f"(a) (ii) Write {sf(m, e)} as an ordinary number.\n\n(1)", dec(v), ms(("B1", "cao")), [f"Divide by 10^{-e}"], ["Wrong number of zeros after the decimal point", "Giving a negative number"], cw="Write"))
    return out
def q02c():
    out = []
    for (m1, e1), (m2, e2) in (((F(86, 10), 5), (F(375, 100), 6)), ((F(68, 10), 4), (F(135, 100), 5)), ((F(79, 10), 8), (F(256, 100), 9))):
        v = m1*10**e1 + m2*10**e2; e = len(str(int(v))) - 1; m = F(v, 10**e)
        assert 1 <= m < 10 and (m*100).denominator == 1 and (m, e) != (F(342, 100), 7)
        out.append(sh("new numbers", f"(b) Calculate the value of {sf(m1, e1)} + {sf(m2, e2)}\nGive your answer in standard form.\n\n(2)", sf(m, e),
          ms(("M1", f"for {int(m1*10**e1)} + {int(m2*10**e2)} (= {int(v)}), or {dec(m)} × 10^n (n ≠ {e}) oe, or a correct answer in an incorrect form, eg {dec(m*10)} × 10^{e - 1}, or both in a form ready for addition"), ("A1", "cao")),
          [f"Write both with 10^{e2}: {dec(m1/10)} × 10^{e2} + {dec(m2)} × 10^{e2}", f"= {sf(m, e)}"], ["Adding the powers", "Adding the numbers without matching the powers", f"Answer not in standard form, eg {dec(m*10)} × 10^{e - 1}"]))
    return out
U["Q02_U01"] = dict(type="standard form (to ordinary, positive power)", method="Multiply by the power of 10.", profile={"answer": "integer"}, gen=q02a, orig="53000")
U["Q02_U02"] = dict(type="standard form (to ordinary, negative power)", method="Divide by the power of 10.", profile={"answer": "decimal"}, gen=q02b, orig="0.000074")
U["Q02_U03"] = dict(type="standard form (addition)", method="Match powers or convert, add, rewrite.", profile={"answer": "standard form, 3 s.f."}, gen=q02c, orig="3.42 × 10^7")

# Q03 prism: side elevation error, plan
Q03P = (("Sam", 5, 8, 6), ("Ellie", 5, 6, 8), ("Kofi", 3, 4, 9))  # equal sides, base, length
def q03a():
    out = []
    for nm, s, b, L in Q03P:
        h = math.sqrt(s*s - (b/2)**2); ht = str(int(h)) if h == int(h) else f"√{s*s - (b//2)**2} (≈ {h:.2f})"
        out.append(sh("new prism", f"[A solid triangular prism. The triangular cross-section is isosceles, with two sides of {s} cm and a base of {b} cm. The length of the prism is {L} cm. An arrow points at the {L} cm by {s} cm sloping face, from the side]\n\n{nm} is trying to draw the side elevation of the solid prism from the direction of the arrow.\n\nHere is {'his' if nm in ('Kofi',) else 'her'} answer on a centimetre grid: a rectangle {L} cm by {s} cm.\n\n(a) Explain why {nm}'s side elevation is not correct.\n\n(1)", f"The height of the rectangle should be the perpendicular height of the triangle, {ht} cm, not the sloping side of {s} cm",
          ms(("C1", "for explanation", f"Acceptable: the height of the rectangle should be less than {s} cm; the {s} cm sides are too long; the height should be {ht}; she has drawn the slanted height, not the perpendicular height", "Not acceptable: it should be smaller; it should be on a slant; the rectangle should be wider")),
          ["The side elevation of a prism lying on its base shows its perpendicular height", f"Height = √({s}² − {b//2}²) = {ht}"], ["Saying the rectangle should be wider", "Saying it should be drawn on a slant", "Vague 'it should be smaller'"]))
    return out
def q03b():
    out = []
    for nm, s, b, L in Q03P:
        out.append(sh("new prism", f"[A solid triangular prism. The triangular cross-section is isosceles, with two sides of {s} cm and a base of {b} cm. The length of the prism is {L} cm]\n\n(b) On a centimetre grid, draw a plan of the solid prism.\n\n(2)", f"A {L} cm by {b} cm rectangle with a line along its length, {b//2} cm from each long side (the top edge of the prism)",
          ms(("M1", f"for a {L} cm by {b} cm rectangle, or for a {L} cm by n cm or m cm by {b} cm rectangle and a dividing line parallel to the {L} cm or the m cm side"), ("A1", "for a fully correct plan", "Accept any orientation; accept a freehand drawing")),
          ["Plan = view from above", f"Rectangle {L} by {b}", "The ridge shows as a line down the middle"], ["Drawing the triangle", "Missing the ridge line", f"Using {s} instead of {b} for the width"]))
    return out
U["Q03_U01"] = dict(type="3D (elevations, explain error)", method="Elevation shows perpendicular height, not slant length.", profile={"answer": "explanation"}, gen=q03a, orig="height should be √7, not 4 cm")
U["Q03_U02"] = dict(type="3D (plan)", method="View from above: rectangle with ridge line.", profile={"answer": "drawing"}, gen=q03b, orig="7 by 6 rectangle with a centre line")

# Q04 compound growth
Q04P = (("A town has", "people", "The number of people increases", 14000, 7), ("A charity has", "members", "The number of members increases", 26000, 3), ("A website has", "users", "The number of users increases", 45000, 8))
def q04():
    out = []
    for a, noun, inc, n0, r in Q04P:
        v = n0*F(100 + r, 100)**3; fv = float(v); acc = sorted({math.floor(fv), math.ceil(fv), int(float(f"{fv:.4g}")), int(float(f"{fv:.3g}"))})
        assert not is_int(v) and fv != 29775.4
        out.append(sh("new numbers and rate", f"{a} {n0} {noun}.\n{inc} at a rate of {r}% per year for 3 years.\n\nCalculate the total number of {noun} at the end of the 3 years.\n\n(Total for Question 4 is 4 marks)", str(math.floor(fv)),
          ms(("P1", f"for evidence of using a correct first step, eg {n0} × 0.{r:02d} (= {n0*r//100}) or {n0} × 1.{r:02d} (= {dec(n0*F(100 + r, 100))})"), ("P1", f"for evidence of a compound interest process, eg {n0} × 1.{r:02d}^t, t ≥ 2"), ("P1", f"for a complete process, eg {n0} × 1.{r:02d}³ (= {fv:.4f})"), ("A1", "for " + " or ".join(map(str, acc)), f"SCB1 for {3*n0*r//100} or {n0 + 3*n0*r//100} seen if P0 scored")),
          [f"Multiplier 1.{r:02d}", f"{n0} × 1.{r:02d}³ = {fv:.2f}", f"About {math.floor(fv)} {noun}"], ["Simple growth: adding the same amount each year", "Using 1.r instead of 1.0r", "Giving only the increase"]))
    return out
U["Q04_U01"] = dict(type="percentages (compound growth)", method="Multiply by the multiplier to the power of the years.", profile={"answer": "integer (rounded)"}, gen=q04, orig="29775")

# Q05 density with a container
Q05P = (("Ruth", "rice", "sugar", 450, F(5, 10), 600), ("Dev", "oats", "sand", 840, F(7, 10), 900), ("Maya", "flour", "salt", 960, F(6, 10), 1200))
def q05():
    out = []
    for nm, m1, m2, mass, d1, gap in Q05P:
        V = mass/d1; v2 = V - gap; d2 = mass/v2; assert is_int(V) and v2 > 0 and d2 != 2 and terminates(d2)
        pr = "He" if nm == "Dev" else "She"
        out.append(sh("new masses and densities", f"{nm} has two identical tins.\n\n{pr} puts {mass} grams of {m1} into one of the tins.\nThe {m1} fills the tin completely.\nThe density of the {m1} is {dec(d1)} g/cm³\n\n{nm} puts {mass} grams of {m2} into the other tin.\nThe {m2} does not fill the tin completely.\nThe volume of the space in the tin that is not filled with {m2} is {gap} cm³\n\nWork out the density of the {m2}.\nYou must show all your working.\n\n(Total for Question 5 is 4 marks)", f"{dec(d2)} g/cm³",
          ms(("P1", f"for process to find volume of tin, eg {mass} ÷ {dec(d1)} (= {V})"), ("P1", f"for process to find volume of {m2}, eg \"{V}\" − {gap} (= {v2})"), ("P1", f"for a process to find density of the {m2}, eg {mass} ÷ \"{v2}\""), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Tin volume = {mass} ÷ {dec(d1)} = {V} cm³", f"{m2.capitalize()} volume = {V} − {gap} = {v2} cm³", f"Density = {mass} ÷ {v2} = {dec(d2)}"], [f"Dividing by the empty volume {gap}", "Multiplying mass by density", "Inverting the density formula"]))
    return out
U["Q05_U01"] = dict(type="compound measures (density)", method="Volume from mass ÷ density, subtract the gap, density = mass ÷ volume.", profile={"answer": "decimal"}, gen=q05, orig="2")

# Q06 tree diagram
Q06P = (("Ava", "spinner", "spinner", "lands on red", F(4, 10), F(65, 100)), ("Leo", "coin", "dice", "lands on six (dice) / heads (coin)", F(8, 10), F(35, 100)), ("Zara", "biased dice", "biased coin", "", F(2, 10), F(85, 100)))
Q06T = (("spinner A", "spinner B", "red", "not red", "spinners"), ("counter A", "counter B", "white", "not white", "two-coloured counters"), ("coin A", "coin B", "tails", "not tails", "coins"))
def q06a():
    out = []
    for (nm, _, _, _, p, q), (A, B, ev, nev, pl) in zip(Q06P, Q06T):
        out.append(sh("new probabilities", f"{nm} has two biased {pl}, {A} and {B}.\n\nThe probability that {A} will land on {ev} is {dec(p)}\nThe probability that {B} will land on {ev} is {dec(q)}\n\n(a) Complete the probability tree diagram.\n[Tree: first branches for {A}: {ev} ({dec(p)}), {nev} (....); second branches for {B} after each: {ev} ({dec(q)} given on the top pair), {nev} (....), {ev} (....), {nev} (....)]\n\n(2)", f"{dec(1 - p)}; then {dec(1 - q)}, {dec(q)}, {dec(1 - q)}",
          ms(("B1", f"for {dec(1 - p)} in correct position"), ("B1", f"for the correct probabilities for {B} in the correct place on the branches", "Accept equivalent fractions or percentages")),
          ["Each pair of branches adds to 1", f"{B}'s probabilities are the same on both sets of branches"], ["Changing B's probabilities depending on A", "Branches not adding to 1"], figures=[{"type": "tree", "first": {ev: dec(p), nev: None}, "second": {ev: dec(q), nev: None}}]))
    return out
def q06b():
    out = []
    for (nm, _, _, _, p, q), (A, B, ev, nev, pl) in zip(Q06P, Q06T):
        r = p*q; assert r != F(33, 100) and len(dec(r)) <= 4
        out.append(sh("new probabilities", f"{nm} has two biased {pl}, {A} and {B}.\nThe probability that {A} will land on {ev} is {dec(p)}\nThe probability that {B} will land on {ev} is {dec(q)}\n\n{nm} throws {A} once and {B} once.\n\n(b) Work out the probability that both land on {ev}.\n\n(2)", dec(r),
          ms(("M1", f"for a correct method, eg {dec(p)} × {dec(q)} only"), ("A1", f"for {dec(r)} oe")), [f"Independent: multiply {dec(p)} × {dec(q)}"], ["Adding the probabilities", f"Writing {dec(r)}/1"]))
    return out
U["Q06_U01"] = dict(type="probability (tree diagram)", method="Complements on each pair of branches.", profile={"answer": "decimals"}, gen=q06a, orig="0.4; 0.45, 0.55, 0.45")
U["Q06_U02"] = dict(type="probability (independent, AND)", method="Multiply along the branches.", profile={"answer": "2 d.p. decimal"}, gen=q06b, orig="0.33")

# Q07 filling a cylinder
Q07P = (("A water tank", 80, 25, 200), ("A fish pond", 90, 35, 250), ("A paddling pool", 60, 25, 100))
def q07():
    out = []
    for what, r, h, rate in Q07P:
        V = math.pi*r*r*h; t = V/rate; m = t/60; assert abs(m - round(m)) < 0.4 and round(m) != 63
        out.append(sh("new size and rate", f"{what} is in the shape of a cylinder.\n\nIt has radius {r} cm.\nIt has depth {h} cm.\n\nIt is empty.\nIt is then filled with water at a rate of {rate} cm³ per second.\n\nWork out the number of minutes it takes to fill it completely.\nGive your answer correct to the nearest minute.\nYou must show all your working.\n\n(Total for Question 7 is 4 marks)", f"{round(m)} minutes",
          ms(("P1", f"for process to find volume, eg π × {r}² × {h} (= {r*r*h}π or {V:.1f})"), ("P1", f"for process to find time in seconds, eg \"{V:.1f}\" ÷ {rate} (= {t:.1f}), or for converting rate to minutes, eg {rate} × 60 (= {rate*60})"), ("P1", f"for complete process, eg \"{t:.1f}\" ÷ 60"), ("A1", f"for answer in the range {math.floor(m)} to {math.ceil(m)}", "A correct answer with no supportive working gets 0 marks")),
          [f"V = π × {r}² × {h} = {V:.1f} cm³", f"Time = {V:.1f} ÷ {rate} = {t:.1f} s", f"÷ 60 = {m:.2f} ≈ {round(m)} minutes"], ["Using diameter as radius", "Forgetting to convert seconds to minutes", "Using 2πr instead of πr²"]))
    return out
U["Q07_U01"] = dict(type="volume (cylinder, rate)", method="Volume ÷ rate, convert to minutes.", profile={"answer": "integer (nearest minute)"}, gen=q07, orig="63")

# Q08 draw a vector
Q08P = (((2, 1), (-3, 5), 2, 1), ((4, 1), (-2, 3), 2, 1), ((5, 1), (-1, 3), 1, 2))
def q08():
    out = []
    for a, b, ka, kb in Q08P:
        r = (ka*a[0] + kb*b[0], ka*a[1] + kb*b[1]); expr = f"{'' if ka == 1 else ka}a + {'' if kb == 1 else kb}b"
        assert r != (5, 8) and all(0 < abs(v) <= 9 for v in r)
        out.append(sh("new vectors", f"a = ({a[0]}, {a[1]}) as a column vector    b = ({b[0]}, {b[1]}) as a column vector\n\nOn a centimetre grid, draw and label the vector {expr}\n\n(Total for Question 8 is 3 marks)".replace("-", "−"), f"The column vector ({r[0]}, {r[1]}) drawn with an arrow: {r[0]} right, {r[1]} up".replace("-", "−"),
          ms(("M1", f"for {ka} × {a[0]} + {kb} × {b[0]} (= {r[0]}) or {ka} × {a[1]} + {kb} × {b[1]} (= {r[1]}) seen, or one component correct, or a or b (or a multiple) drawn".replace("-", "−")), ("M1", f"for ({r[0]}, {r[1]}), or ({r[0]}, {r[1]}) drawn with no or incorrect arrow".replace("-", "−")), ("A1", "cao", "The drawn vector must include an arrow showing direction")),
          [f"{expr} = ({r[0]}, {r[1]})".replace("-", "−"), "Draw from any point, with an arrow"], ["Adding the wrong components", "Missing the arrow", "Drawing a and b separately only"]))
    return out
U["Q08_U01"] = dict(type="vectors (column vectors, draw)", method="Scale and add components; draw with an arrow.", profile={"answer": "vector drawing"}, gen=q08, orig="(5, 8)")

# Q09 pyramid height from equal volumes
def q09():
    out = []
    for c, b in ((5, 10), (3, 4), (10, 16)):
        h = F(3*c**3, b*b); assert terminates(h) and not is_int(h) and h != F(81, 8)
        out.append(sh("new sizes", f"[A cube of side {c} cm and a square-based pyramid with base {b} cm by {b} cm and perpendicular height h cm]\n\nThe volume of the cube is equal to the volume of the pyramid.\n\nWork out the perpendicular height, h cm, of the pyramid.\n\n(Total for Question 9 is 3 marks)", dec(h),
          ms(("P1", f"for process to find volume of at least one of the cube or the pyramid, eg {c} × {c} × {c} (= {c**3}) or ⅓ × {b} × {b} × h"), ("P1", f"for process to form an equation, eg {c**3} = ⅓ × {b*b} × h, or to find h, eg {c**3} × 3 ÷ {b}²"), ("A1", f"for {dec(h)} oe")),
          [f"Cube volume {c**3}", f"Pyramid volume ⅓ × {b*b} × h", f"h = 3 × {c**3} ÷ {b*b} = {dec(h)}"], ["Forgetting the ⅓", "Using ½ instead of ⅓", "Using the slant height"]))
    return out
U["Q09_U01"] = dict(type="volume (pyramid and cube)", method="Equate volumes, solve for h.", profile={"answer": "terminating decimal"}, gen=q09, orig="10.125")

# Q10 algebraic ratio show-that
Q10P = ((2, 7, F(1, 3), "a third of"), (4, 5, F(1, 3), "a third of"), (5, 3, F(1, 4), "a quarter of"))
def fx(v): return f"{v}x" if is_int(v) else f"({fs(v)})x"
def q10():
    out = []
    for p, q, f, ft in Q10P:
        A = F(p + q, p); B = A*f; T = A + B; assert is_int(T) and T != 4
        out.append(sh("new ratio and fraction", f"There are only red counters and yellow counters in bag A.\n\nnumber of red counters : number of yellow counters = {p} : {q}\n\nThere are only green counters and blue counters in bag B.\nThe number of counters in bag B is {ft} the number of counters in bag A.\n\nGiven that there are x red counters in bag A,\n\nuse algebra to show that the total number of counters in bag A and bag B is {T}x\n\n(Total for Question 10 is 3 marks)", f"Yellow = {fx(F(q, p))}, bag A = {fx(A)}, bag B = {fx(B)}, total = {fx(A)} + {fx(B)} = {T}x",
          ms(("M1", f"for method to find the number of yellow counters in bag A, eg x ÷ {p} × {q} (= {fx(F(q, p))}), or the total in bag A, eg x ÷ {p} × {p + q} (= {fx(A)}), or starting with algebra, eg {p}y, {q}y"), ("M1", f"(dep) for method to find the total number of counters in bag B, eg {fx(A)} × {fs(f)} (= {fx(B)})"), ("C1", f"for complete method showing the total is {T}x, eg {fx(A)} + {fx(B)} = {T}x", "Only accept values shown as exact fractions")),
          [f"Yellow = {q}/{p} of x", f"Bag A = {fx(A)}", f"Bag B = {fs(f)} × {fx(A)} = {fx(B)}", f"Total {T}x"], ["Using x as the total in bag A", "Rounding fractions to decimals", f"Taking {fs(f)} of the red counters only"], cw="Show that"))
    return out
U["Q10_U01"] = dict(type="ratio (algebraic, show that)", method="Express each part in x; combine.", profile={"answer": "kx"}, gen=q10, orig="4x")

# Q11 box plots: draw from a summary, compare
Q11P = (("Ben records the times, in minutes, that some students take to travel to school on Monday", "Time (minutes)", "Monday", "Thursday", (22, 38, 46, 14, 42), (25, 34, 41, 45, 60), "times"),
        ("Ali records the masses, in kg, of some dogs at a show on Saturday", "Mass (kg)", "Saturday", "Sunday", (28, 40, 47, 10, 30), (20, 32, 43, 49, 65), "masses"),
        ("Jo records the speeds, in mph, of some cars on a road on Tuesday", "Speed (mph)", "Tuesday", "Saturday", (15, 30, 36, 16, 47), (24, 35, 44, 49, 60), "speeds"))
def q11five(t):
    lo, lq, med, iqr, rng = t; return (lo, lq, med, lq + iqr, lo + rng)
def q11a():
    out = []
    for ctx, lab, d1, d2, t, other, noun in Q11P:
        f5 = q11five(t); assert f5[-1] <= 70 and f5[0] >= 10 and list(f5) == sorted(f5)
        out.append(sh("new summary values", f"{ctx}.\nThe information is in this table.\n\nLowest | {t[0]}\nLower quartile | {t[1]}\nMedian | {t[2]}\nInterquartile range | {t[3]}\nRange | {t[4]}\n\n(a) On a grid with {lab} from 10 to 70, draw a box plot to show the information in the table.\n\n(3)", "Box plot with whiskers at " + f"{f5[0]} and {f5[4]}, box from {f5[1]} to {f5[3]}, median line at {f5[2]}",
          ms(("M1", f"for method to find UQ ({f5[3]}) or greatest value ({f5[4]}) from the table"), ("M1", f"for showing a box and at least 3 correctly plotted values from {', '.join(map(str, f5))}"), ("A1", "for a fully correct box plot", "Ends can be lines, crosses or dots, or defined by the whiskers")),
          [f"UQ = {t[1]} + {t[3]} = {f5[3]}", f"Highest = {t[0]} + {t[4]} = {f5[4]}", "Draw the box (LQ to UQ), median line and whiskers"], ["Plotting the IQR or range as values", "Missing the median line"], figures=[{"type": "table", "rows": [["Lowest", t[0]], ["Lower quartile", t[1]], ["Median", t[2]], ["Interquartile range", t[3]], ["Range", t[4]]]}]))
    return out
def q11b():
    out = []
    for ctx, lab, d1, d2, t, o, noun in Q11P:
        f5 = q11five(t); m1, m2 = f5[2], o[2]; i1, i2 = f5[3] - f5[1], o[3] - o[1]; r1, r2 = f5[4] - f5[0], o[4] - o[0]
        assert m1 != m2 and (i1 - i2)*(r1 - r2) > 0
        hi = "higher" if m1 > m2 else "lower"; sp = "more spread out (larger IQR and range)" if i1 > i2 else "less spread out (smaller IQR and range)"
        out.append(sh("new data; " + f"{d1} median {hi}, {d1} {'more' if i1 > i2 else 'less'} spread", f"[{ctx}. {d1}: lowest {f5[0]}, LQ {f5[1]}, median {f5[2]}, UQ {f5[3]}, highest {f5[4]}]\n\nThe same is recorded on {d2}, shown by a box plot: lowest {o[0]}, LQ {o[1]}, median {o[2]}, UQ {o[3]}, highest {o[4]}.\n\n(b) Compare the distribution of the {noun} on {d1} with the distribution of the {noun} on {d2}.\n\n(2)",
          f"The median of the {noun} on {d1} ({m1}) is {hi} than on {d2} ({m2}), so {noun} were generally {hi} on {d1}; the {noun} on {d1} are {sp}: IQR {i1} v {i2}, range {r1} v {r2}",
          ms(("C1", f"ft a correct comparison of medians, eg the median on {d1} ({m1}) is {hi} than on {d2} ({m2}), in context", "Simply quoting values is insufficient"), ("C1", f"ft a correct comparison of spread (IQR or range), eg the IQR on {d1} ({i1}) is {'larger' if i1 > i2 else 'smaller'} than on {d2} ({i2})", "At least one comparison must be in context")),
          ["Compare a average (median)", "Compare a spread (IQR or range)", "Write each in context"], ["Quoting values without comparing", "Comparing the highest values only", "No context"]))
    return out
U["Q11_U01"] = dict(type="statistics (box plot from summary)", method="Find UQ and highest from IQR and range; draw.", profile={"answer": "drawing"}, gen=q11a, orig="box plot 25, 35, 40, 47, 62")
U["Q11_U02"] = dict(type="statistics (compare distributions)", method="Compare median and spread in context.", profile={"answer": "two comparisons"}, gen=q11b, orig="Friday lower median, smaller spread")

# Q12 enlargement, negative scale factor
Q12P = ((((2, 1), (4, 1), (2, 2)), -2), (((-2, 1), (-1, 1), (-1, 3)), -2), (((1, 1), (2, 1), (1, 2)), -3))
def q12():
    out = []
    for T, k in Q12P:
        img = [(k*x, k*y) for x, y in T]; f = lambda P: ", ".join(f"({x}, {y})" for x, y in P).replace("-", "−")
        assert all(abs(v) <= 8 for p in img for v in p) and img != [(-2, -4), (-2, -6), (-6, -4)]
        out.append(sh("new triangle and scale factor", f"[Triangle T is drawn on a grid with x and y from −8 to 8. Its vertices are {f(T)}]\n\nEnlarge triangle T by scale factor {k} with centre of enlargement (0, 0)\n\n(Total for Question 12 is 2 marks)".replace("-", "−"), f"Triangle with vertices {f(img)}",
          ms(("B2", f"for correct enlargement {f(img)}"), ("(B1", "for correct size and orientation but incorrect position, or 2 out of 3 vertices correctly placed)")),
          [f"Multiply each coordinate by {k}".replace("-", "−"), "The image is on the opposite side of the centre and upside down"], ["Enlarging by the positive factor", "Rotating but not enlarging", "Measuring from the wrong centre"]))
    return out
U["Q12_U01"] = dict(type="transformations (negative enlargement)", method="Multiply position vectors from the centre by k.", profile={"answer": "drawing"}, gen=q12, orig="(−2, −4), (−2, −6), (−6, −4)")

# Q13 number of pairs
Q13P = (("There are 24 players in a chess club.\nEvery player plays one game against every other player.", 24, "Work out the number of games that are played."), ("There are 18 students in a group.\nA teacher is going to choose at random 2 of the students.", 18, "Work out the number of different pairs of students that the teacher can choose."), ("There are 40 people at a meeting.\nEach person shakes hands once with every other person.", 40, "Work out the number of handshakes."))
def q13():
    out = []
    for stem, n, ask in Q13P:
        a = n*(n - 1)//2; assert a != 435
        out.append(sh("new number and context", f"{stem}\n\n{ask}\n\n(Total for Question 13 is 2 marks)", str(a),
          ms(("M1", f"for start to method, eg {n} × {n - 1} (= {n*(n - 1)}) or {n} × {n - 1} ÷ 2, or clear intention to sum the integers from 1 to {n - 1}"), ("A1", "cao")),
          [f"{n} × {n - 1} ordered pairs", f"Each pair counted twice: ÷ 2 = {a}"], [f"{n} × {n - 1} without halving", f"{n} × {n}", "Probability 1/n × 1/(n − 1)"]))
    return out
U["Q13_U01"] = dict(type="counting (product rule, pairs)", method="n(n − 1)/2.", profile={"answer": "integer"}, gen=q13, orig="435")

# Q14 reverse compound interest with withdrawals
Q14P = (("Leon", 6000, F(25, 10), 900, 1200), ("Amira", 3500, F(4), 600, 800), ("Kim", 8400, F(15, 10), 1500, 2000))
def q14():
    out = []
    for nm, P0, r, w1, w2 in Q14P:
        m = 1 + r/100; e1 = P0*m - w1; e2 = e1*m - w2; assert (e2*100).denominator == 1 and P0 != 4400
        pr = "he" if nm == "Leon" else "she"
        out.append(sh("new rate, withdrawals and final amount", f"At the start of 2022 {nm} invested some money in a savings account.\nThe account paid {dec(r)}% compound interest each year.\n\nAt the end of 2022\n    interest was added to the account then {nm} took £{w1} from the account.\n\nAt the end of 2023\n    interest was added to the account then {nm} took £{w2} from the account.\n\nThere was then £{e2:.2f} in the account.\n\nWork out how much money {nm} invested at the start of 2022\nYou must show all your working.\n\n(Total for Question 14 is 4 marks)", f"£{P0}",
          ms(("P1", f"for start, eg {float(e2):.2f} + {w2} (= {float(e2 + w2):.2f}), or algebra, eg P × {dec(m)} − {w1}"), ("P1", f"for amount at the start of 2023 after the first withdrawal, eg \"{float(e2 + w2):.2f}\" ÷ {dec(m)} (= {dec(e1)}), or a complete equation, eg (P × {dec(m)} − {w1}) × {dec(m)} − {w2} = {float(e2):.2f}"), ("P1", f"for complete process, eg (\"{dec(e1)}\" + {w1}) ÷ {dec(m)}"), ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Add back £{w2}: {float(e2 + w2):.2f}", f"÷ {dec(m)} = {dec(e1)}", f"Add back £{w1}: {dec(e1 + w1)}", f"÷ {dec(m)} = {P0}"], [f"Multiplying by {dec(1 - r/100)} (taking off {dec(r)}%) instead of dividing by {dec(m)}", "Subtracting the withdrawals instead of adding them back", "Working forwards without an equation"]))
    return out
U["Q14_U01"] = dict(type="percentages (reverse compound interest)", method="Undo in reverse order: add back, divide by multiplier.", profile={"answer": "integer (£)"}, gen=q14, orig="£4400")

# Q15 algebraic fractions and factorising
def q15a():
    out = []
    for v, c, d in (("m", 4, 3), ("y", 2, 7), ("t", 6, 4)):
        assert (v, c, d) != ("a", 3, 5)
        out.append(sh("new letter and numbers", f"(a) Simplify fully ({v} − {c})² / {d}({v} − {c})\n\n(1)", f"({v} − {c})/{d}", ms(("B1", f"for ({v} − {c})/{d} oe")), [f"Cancel one factor of ({v} − {c})"], [f"Cancelling to ({v} − {c})²/{d}", f"Cancelling to 1/{d}", f"Writing {v} − {c}/{d} without a bracket"]))
    return out
def q15b():
    out = []
    for a, p, q in ((2, 1, 3), (5, 2, 4), (3, 2, 3)):  # (a k - p)(k + q)
        b = a*q - p; c = -p*q; assert b > 0 and c < 0 and (a, b, c) != (3, 11, -4)
        out.append(sh("new quadratic", f"(b) Factorise {a}k² + {b}k − {-c}\n\n(2)", f"({a}k − {p})(k + {q})".replace("(1k", "(k").replace(" 1)", " 1)"),
          ms(("M1", f"for ({a}k ± {p})(k ± {q}) oe, or for brackets which when expanded give 2 out of 3 terms correct", f"Accept {a}k(k + {q}) − {p}(k + {q})"), ("A1", "cao")),
          [f"ac = {a*c}: find two numbers that multiply to {a*c} and add to {b}: {a*q} and {-p}", f"{a}k² + {a*q}k − {p}k − {-c}", f"{a}k(k + {q}) − {p}(k + {q}) = ({a}k − {p})(k + {q})"], ["Signs the wrong way round", "Brackets that give the wrong middle term", f"Taking out {a} as a common factor"]))
    return out
def q15c():
    out = []
    for a, b in ((3, 5), (4, 2), (1, 6)):  # (a^2 - x^2)/(x^2 + b x) ÷ (x + a)/(x + b) = (a - x)/x
        assert (a, b) != (2, 3) and a != b
        out.append(sh("new expressions", f"(c) Simplify fully ({a*a} − x²)/(x² + {b}x) ÷ (x + {a})/(x + {b})\n\n(3)", f"({a} − x)/x",
          ms(("M1", f"for factorisation, eg ({a*a} − x²) = ({a} − x)({a} + x) and (x² + {b}x) = x(x + {b}), or for inversion and multiplication, eg ({a*a} − x²)/(x² + {b}x) × (x + {b})/(x + {a})"), ("M1", f"for factorisation of both quadratics and inversion and multiplication, eg ({a} − x)({a} + x)/(x(x + {b})) × (x + {b})/(x + {a})", "Allow sign errors in one bracket"), ("A1", f"for ({a} − x)/x or {a}/x − 1")),
          [f"{a*a} − x² = ({a} − x)({a} + x)", f"x² + {b}x = x(x + {b})", "Flip the second fraction and multiply", f"Cancel (x + {a}) and (x + {b}): ({a} − x)/x"], ["Not flipping the second fraction", f"Factorising {a*a} − x² as (x − {a})(x + {a}) and losing the sign", "Cancelling terms instead of factors"]))
    return out
U["Q15_U01"] = dict(type="algebraic fractions (cancel common factor)", method="Cancel a common bracket.", profile={"answer": "algebraic fraction"}, gen=q15a, orig="(a − 3)/5")
U["Q15_U02"] = dict(type="factorising (non-monic quadratic)", method="Split the middle term or inspection.", profile={"answer": "two brackets", "signs": "+ middle, − constant"}, gen=q15b, orig="(3k − 1)(k + 4)")
U["Q15_U03"] = dict(type="algebraic fractions (divide)", method="Factorise, invert and multiply, cancel.", profile={"answer": "(a − x)/x"}, gen=q15c, orig="(2 − x)/x")

# Q16 functions
Q16P = ((20, 3, 8, 3, -5, 3, 6), (18, 2, 6, 5, -8, 1, 4), (15, 4, 9, 2, -7, 4, 4))  # f=k/(x+c), g=p-qx, a-value, fg input, g^-1 value
def q16fg(k, c, p, q): return f"f(x) = {k}/(x + {c}) and g(x) = {p} − {q}x"
def q16a():
    out = []
    for k, c, p, q, xa, t, v in Q16P:
        r = F(k, xa + c); assert is_int(r) and r < 0 and r != -6
        out.append(sh("new functions", f"The functions f and g are given by\n\n{q16fg(k, c, p, q)}\n\n(a) Find f({xa})".replace("(-", "(−"), str(r).replace("-", "−"), ms(("B1", "cao")), [f"{k} ÷ ({xa} + {c}) = {k} ÷ {xa + c}".replace("-", "−")], ["Sign error with the negative input", f"Using {xa} − {c} in the denominator".replace("-", "−")]))
    return out
def q16b():
    out = []
    for k, c, p, q, xa, t, v in Q16P:
        gt = p - q*t; r = F(k, gt + c); assert is_int(r) and r > 0 and r != 4 and gt + c != 0
        out.append(sh("new functions", f"The functions f and g are given by\n\n{q16fg(k, c, p, q)}\n\n(b) Find fg({t})", str(r),
          ms(("M1", f"for g({t}) = {p} − {q} × {t} (= {gt}) and a clear intention to find f(\"{gt}\"), or for {k}/({p} − {q} × {t} + {c}), or for stating fg, eg {k}/({p} − {q}x + {c})".replace("(= -", "(= −").replace('"-', '"−')), ("A1", "cao")),
          [f"g({t}) = {gt}".replace("-", "−"), f"f({gt}) = {k}/({gt} + {c}) = {r}".replace("(-", "(−")], ["Working out gf instead of fg", "Multiplying f(t) by g(t)"]))
    return out
def q16c():
    out = []
    for k, c, p, q, xa, t, v in Q16P:
        r = F(p - v, q); assert not is_int(r) and r != F(1, 3)
        out.append(sh("new functions", f"The functions f and g are given by\n\n{q16fg(k, c, p, q)}\n\n(c) Find g⁻¹({v})", fs(r),
          ms(("M1", f"for g⁻¹ as ({p} − x)/{q} oe, or for {p} − {q}x = {v}, or g({fs(r)}) = {v}"), ("A1", f"for {fs(r)} oe")),
          [f"Solve {p} − {q}x = {v}", f"x = ({p} − {v})/{q} = {fs(r)}"], ["Finding g(v) instead", f"Finding 1/g({v})", "Sign error when rearranging"]))
    return out
U["Q16_U01"] = dict(type="functions (evaluate)", method="Substitute.", profile={"answer": "negative integer"}, gen=q16a, orig="−6")
U["Q16_U02"] = dict(type="functions (composite)", method="Apply g then f.", profile={"answer": "positive integer"}, gen=q16b, orig="4")
U["Q16_U03"] = dict(type="functions (inverse)", method="Solve g(x) = v.", profile={"answer": "fraction"}, gen=q16c, orig="1/3")

# Q17 iteration: bounce heights
Q17P = ((5, F(6, 10)), (10, F(45, 100)), (12, F(35, 100)))
def q17():
    out = []
    for h1, r in Q17P:
        h4 = h1*r**3; ex = dec(h4); from decimal import Decimal, ROUND_HALF_UP
        def rsf(x, n):
            d = Decimal(x.numerator)/Decimal(x.denominator); e = d.adjusted()
            return str(d.quantize(Decimal(1).scaleb(e - n + 1), rounding=ROUND_HALF_UP))
        acc = sorted({ex, rsf(h4, 3), rsf(h4, 2)}, key=len, reverse=True)
        assert h4 != F(1331, 1000)
        out.append(sh("new start and ratio", f"A ball is thrown upwards and reaches a maximum height.\nThe ball then falls and bounces repeatedly.\n\nAfter the nth bounce, the ball reaches a height of hₙ\nAfter the next bounce, the ball reaches a height given by hₙ₊₁ = {dec(r)}hₙ\n\nAfter the 1st bounce, the ball reaches a height of {h1} metres.\n\nWhat height does the ball reach after the 4th bounce?\n\n(Total for Question 17 is 3 marks)", f"{ex} metres",
          ms(("M1", f"for method to find height after 2nd bounce, eg {dec(r)} × {h1} (= {dec(h1*r)})"), ("M1", f"for method to find height after 3rd bounce, eg {dec(r)} × \"{dec(h1*r)}\" (= {dec(h1*r*r)}), or {dec(r)}³ × {h1}", f"Award for {dec(r)}ⁿ × {h1} where n > 1"), ("A1", "for " + ", accept ".join(acc) + " oe")),
          [f"h₂ = {dec(h1*r)}", f"h₃ = {dec(h1*r*r)}", f"h₄ = {ex}"], [f"Using {dec(r)}⁴ (one step too many)", "Counting the 1st bounce as h₀", "Subtracting instead of multiplying"]))
    return out
U["Q17_U01"] = dict(type="sequences (iteration)", method="Apply the rule repeatedly.", profile={"answer": "decimal"}, gen=q17, orig="1.331")

# Q18 area via sine rule across two triangles
Q18P = ((15, 40, 60, 52, 61), (20, 30, 75, 45, 64), (12, 38, 40, 55, 50))  # AB, angle BAC, area ABC, angle ACD, angle ADC
def q18():
    out = []
    for ab, A1, area, C, D in Q18P:
        r = math.radians; AC = area/(0.5*ab*math.sin(r(A1))); AD = AC*math.sin(r(C))/math.sin(r(D)); CAD = 180 - C - D
        CD = AC*math.sin(r(CAD))/math.sin(r(D)); ar = 0.5*AC*AD*math.sin(r(CAD)); a = s3(ar)
        lo = f"{math.floor((ar - 0.1)*10)/10:.1f}"; hi = f"{max(math.ceil((ar + 0.02)*100)/100, float(a) + 0.02):.2f}"
        assert a != "52.5" and not a.endswith("0") and float(lo) <= float(a) <= float(hi)
        out.append(sh("new lengths and angles", f"[ABCD is a quadrilateral, with diagonal AC. AB = {ab} cm, angle BAC = {A1}°, angle ACD = {C}°, angle ADC = {D}°]\n\nThe area of triangle ABC is {area} cm²\n\nCalculate the area of triangle ACD.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 18 is 5 marks)", f"{a} cm²",
          ms(("P1", f"for start of process to find AC, eg ½ × {ab} × AC × sin {A1} = {area}, or AC = {area} ÷ (½ × {ab} × sin {A1}) (= {AC:.3f}...)"), ("P1", f"for start of process to find AD or CD, eg AD/sin {C} = \"{AC:.3f}\"/sin {D}, or CD/sin \"{CAD}\" = \"{AC:.3f}\"/sin {D}"), ("P1", f"for complete process to find AD or CD, eg AD = \"{AC:.3f}\"/sin {D} × sin {C} (= {AD:.2f}...) or CD = \"{AC:.3f}\"/sin {D} × sin \"{CAD}\" (= {CD:.2f}...)"), ("P1", f"for process to find area of triangle ACD, eg ½ × \"{AC:.3f}\" × \"{AD:.2f}\" × sin \"{CAD}\" or ½ × \"{AC:.3f}\" × \"{CD:.2f}\" × sin {C}"), ("A1", f"for answer in the range {lo} to {hi}")),
          [f"AC = {area} ÷ (½ × {ab} × sin {A1}) = {AC:.3f}", f"Angle CAD = 180 − {C} − {D} = {CAD}", f"AD = {AC:.3f} × sin {C} ÷ sin {D} = {AD:.3f}", f"Area = ½ × {AC:.3f} × {AD:.3f} × sin {CAD} = {ar:.3f}"], ["Using the wrong angle with the sides in ½ab sin C", "Pairing the wrong side and angle in the sine rule", "Rounding AC too early"]))
    return out
U["Q18_U01"] = dict(type="trigonometry (area, sine rule, multi-step)", method="½ab sin C to find a side, sine rule, then ½ab sin C again.", profile={"answer": "3 s.f."}, gen=q18, orig="52.5")

# Q19 bounds of a quotient
Q19P = ((F(635, 100), 9, F(28, 10), 6), (F(912, 100), 8, F(53, 10), 5), (F(486, 100), 7, F(32, 10), 4))
def q19():
    out = []
    for pm, pe, qm, qe in Q19P:
        plb = (pm - F(5, 1000))*10**pe; qub = (qm + F(5, 100))*10**qe; v = float(plb/qub)
        assert 0.15 < v - math.floor(v) < 0.85 and round(v) != 1610
        out.append(sh("new values", f"R = P/Q\n\nP = {dec(pm)} × 10^{pe} correct to 3 significant figures.\nQ = {dec(qm)} × 10^{qe} correct to 2 significant figures.\n\nWork out the lower bound for R.\nGive your answer as an ordinary number correct to the nearest integer.\nYou must show all your working.\n\n(Total for Question 19 is 3 marks)", str(round(v)),
          ms(("B1", f"for {dec(pm - F(5, 1000))} × 10^{pe} or {dec(pm + F(5, 1000))} × 10^{pe} or {dec(qm - F(5, 100))} × 10^{qe} or {dec(qm + F(5, 100))} × 10^{qe}"), ("M1", f"for method to find lower bound, LB ÷ UB, eg ({dec(pm - F(5, 1000))} × 10^{pe}) ÷ ({dec(qm + F(5, 100))} × 10^{qe})"), ("A1", f"for answer in range {math.floor(v)} – {math.ceil(v)} from correct working")),
          [f"Lower bound of P: {dec(pm - F(5, 1000))} × 10^{pe}", f"Upper bound of Q: {dec(qm + F(5, 100))} × 10^{qe}", f"LB of R = {v:.2f} ≈ {round(v)}"], ["Dividing lower bound by lower bound", "Using the wrong place value for the bounds", "Not converting to an ordinary number"]))
    return out
U["Q19_U01"] = dict(type="bounds (quotient, standard form)", method="Lower bound ÷ upper bound.", profile={"answer": "integer"}, gen=q19, orig="1610")

# Q20 arithmetic and geometric sequences with the same expressions
Q20P = ((-3, 3, 4), (-2, 5, 1), (-1, 6, 4))  # v + p, v + q, 3v + s
def q20e(v, p, q, s): return f"{v} − {-p}, {v} + {q} and 3{v} + {s}"
def q20a():
    out = []
    for p, q, s in Q20P:
        x = F(2*q - p - s, 2); assert x.denominator == 2 and x != F(7, 2)
        out.append(sh("new expressions", f"{q20e('x', p, q, s)} are three consecutive terms of an arithmetic sequence.\n\n(a) Find the value of x.\n\n(2)", dec(x),
          ms(("P1", f"for process to find the common differences, eg (3x + {s}) − (x + {q}) and (x + {q}) − (x − {-p}), or a correct equation, eg 2x + {s - q} = {q - p}".replace("+ -", "− ")), ("A1", f"for {dec(x)} oe")),
          [f"Differences equal: (3x + {s}) − (x + {q}) = (x + {q}) − (x − {-p})", f"2x + {s - q} = {q - p}".replace("+ -", "− "), f"x = {dec(x)}"], ["Setting the terms equal instead of the differences", "Sign error subtracting a bracket"]))
    return out
def q20b():
    out = []
    for p, q, s in Q20P:
        a, b, c = 2, s + 3*p - 2*q, p*s - q*q; D = b*b - 4*a*c; r = math.isqrt(D); assert r*r == D
        ys = sorted([F(-b - r, 2*a), F(-b + r, 2*a)]); assert ys != [F(-1, 2), 8]
        quad = f"2y² {'−' if b < 0 else '+'} {abs(b)}y {'−' if c < 0 else '+'} {abs(c)} = 0"
        out.append(sh("new expressions", f"{q20e('y', p, q, s)} are three consecutive terms of a geometric sequence.\n\n(b) Find the possible values of y.\n\n(5)", f"{dec(ys[0])}, {dec(ys[1])}".replace("-", "−"),
          ms(("P1", f"for process to write a correct equation in terms of the common ratio and y, eg r(y − {-p}) = y + {q} or r(y + {q}) = 3y + {s}"), ("P1", f"for process to write a correct equation in y, eg (3y + {s})/(y + {q}) = (y + {q})/(y − {-p}) oe"), ("P1", f"for process to write a correct equation without fractions, eg (3y + {s})(y − {-p}) = (y + {q})² oe"), ("P1", f"for process of writing a correct simplified equation, eg {quad}"), ("A1", "cao")),
          [f"Ratios equal: (y + {q})/(y − {-p}) = (3y + {s})/(y + {q})", f"(y + {q})² = (y − {-p})(3y + {s})", quad, f"y = {dec(ys[0])} or y = {dec(ys[1])}".replace("-", "−")], ["Using differences (arithmetic) instead of ratios", "Expanding (y + q)² as y² + q²", "Giving only one value"]))
    return out
U["Q20_U01"] = dict(type="sequences (arithmetic, algebraic terms)", method="Equal differences.", profile={"answer": "decimal (half)"}, gen=q20a, orig="3.5")
U["Q20_U02"] = dict(type="sequences (geometric, algebraic terms)", method="Equal ratios; quadratic.", profile={"answer": "two values: negative half, positive integer"}, gen=q20b, orig="−0.5, 8")

# Q21 bounding pi with inscribed and circumscribed regular polygons
Q21P = (("squares", 4, 4, "2√2 < π < 4", "2√2", "4", "r sin 45 (= (√2/2)r)", "r tan 45 (= r)", "4 × 2r sin 45 (= 4√2 r)", "4 × 2r tan 45 (= 8r)"),
        ("equilateral triangles", 3, 3, "3√3/2 < π < 3√3", "3√3/2", "3√3", "r sin 60 (= (√3/2)r)", "r tan 60 (= √3 r)", "3 × 2r sin 60 (= 3√3 r)", "3 × 2r tan 60 (= 6√3 r)"),
        ("a square and a regular hexagon", 4, 6, "2√2 < π < 2√3", "2√2", "2√3", "r sin 45 (= (√2/2)r)", "r tan 30 (= (√3/3)r)", "4 × 2r sin 45 (= 4√2 r)", "6 × 2r tan 30 (= 4√3 r)"))
def q21():
    out = []
    for desc, ni, no, res, lo, hi, hi_in, hi_out, per_in, per_out in Q21P:
        lov = ni*math.sin(math.pi/ni); hiv = no*math.tan(math.pi/no); assert lov < math.pi < hiv and res != "3 < π < 2√3"
        if desc.startswith("a square"):
            setup = "The diagram shows a circle, radius r cm, a square and a regular hexagon.\n\nEach side of the regular hexagon is a tangent to the circle.\nEach side of the square is a chord of the circle."
        else:
            setup = f"The diagram shows a circle, radius r cm, and two {desc}.\n\nEach side of the larger one is a tangent to the circle.\nEach side of the smaller one is a chord of the circle."
        out.append(sh("new polygons", f"[Diagram: {setup.splitlines()[0][18:].rstrip(".")}, one inside and one outside the circle]\n\n{setup}\n\nBy considering perimeters, show that\n\n{res}\n\n(Total for Question 21 is 4 marks)", f"Inner perimeter {per_in} < 2πr < outer perimeter {per_out}; divide by 2r: {res}",
          ms(("P1", f"for process to find the length of half a side, a side or the perimeter of the inner polygon, eg half side = {hi_in}, or perimeter = {per_in} oe"), ("P1", f"for process to find the length of half a side, a side or the perimeter of the outer polygon, eg half side = {hi_out}, or perimeter = {per_out} oe"), ("P1", "(dep P2) for process of forming a correct inequality, eg inner perimeter < 2πr < outer perimeter"), ("C1", f"(dep P2) correct algebra leading to the given result, {res}")),
          ["Split each polygon into isosceles triangles at the centre", "Use exact trig values for half a side", "Perimeters bound the circumference", f"Divide by 2r to get {res}"], ["Using decimals instead of exact values", "Using the circle's area instead of perimeter", "Mixing up which polygon gives the lower bound"], cw="Show that"))
    return out
U["Q21_U01"] = dict(type="geometry (bounding π with polygons, proof)", method="Inner perimeter < circumference < outer perimeter, exact trig.", profile={"answer": "given inequality"}, gen=q21, orig="3 < π < 2√3")

# Examiner report (1MA1 3H June 2024) common errors, added in front of each shadow's own list
ER = {
 "Q01_U01": ["Giving the LCM instead of the HCF (examiner report)", "Giving the common primes separately, eg 3 and 7 (examiner report)", "Listing multiples instead of factors (examiner report)"],
 "Q02_U02": ["Wrong number of zeros with a negative power (examiner report)"],
 "Q02_U03": ["Adding the numbers without matching the powers of ten (examiner report)", "Getting the ordinary number but not writing it in standard form (examiner report)"],
 "Q03_U01": ["Thinking the arrow shows the front so the view is a triangle or trapezium (examiner report)", "Ambiguous 'it should be smaller' or 'slanted' with no reference to the height (examiner report)"],
 "Q03_U02": ["Drawing a 3-D shape, net or several views (examiner report)", "Missing the solid line down the middle (examiner report)", "Wrong width (examiner report)"],
 "Q04_U01": ["Using simple interest (examiner report)", "Wrong multiplier, eg 1.006 (examiner report)", "Leaving a decimal number of people (examiner report)"],
 "Q05_U01": ["Not subtracting the empty volume (examiner report)", "Writing mass ÷ volume but inverting the answer (examiner report)"],
 "Q06_U01": ["Treating the second object's probabilities as conditional (examiner report)"],
 "Q06_U02": ["Adding instead of multiplying (examiner report)", "Spoiling the product, eg × 2 or 1 − it (examiner report)"],
 "Q07_U01": ["Radius × height, surface area, or squaring π (examiner report)", "Dividing the volume by 3 (examiner report)", "Stopping at the time in seconds (examiner report)", "No working shown (scores 0) (examiner report)"],
 "Q08_U01": ["Squaring a vector instead of doubling it (examiner report)", "Missing the arrow (examiner report)", "Drawing the two vectors but not the resultant (examiner report)"],
 "Q09_U01": ["Using the wrong fraction for the pyramid volume (not ⅓) (examiner report)", "Giving a rounded answer instead of the exact terminating decimal (examiner report)"],
 "Q10_U01": ["Taking the number of red counters as the ratio part times x (examiner report)", "Substituting a number for x (not algebra) (examiner report)", "Using rounded decimals instead of fractions (examiner report)", "Losing the x on bag B's total (examiner report)"],
 "Q11_U01": ["Not finding the UQ and the highest value (examiner report)"],
 "Q11_U02": ["Using 'average', 'mean' or 'spread' instead of naming median, range or IQR (examiner report)", "Quoting values without comparing (examiner report)", "No context (examiner report)", "Reading a larger spread as higher values (examiner report)"],
 "Q12_U01": ["Ignoring the negative, or treating it as a fraction (examiner report)", "Wrong centre of enlargement (examiner report)"],
 "Q13_U01": ["n × (n − 1) without halving (examiner report)", "n × 2 or n × n (examiner report)"],
 "Q14_U01": ["Adding both withdrawals before dividing by the multiplier squared (examiner report)", "Multiplying by the multiplier, or using 1 − r, instead of dividing (examiner report)"],
 "Q15_U01": ["Expanding the brackets (examiner report)"],
 "Q15_U02": ["Factorising only the first two terms, eg k(ak + b) − c (examiner report)", "Sign errors in the brackets (examiner report)"],
 "Q15_U03": ["Expanding instead of factorising (examiner report)", "Factorising a² − x² as (x + a)(x − a) (examiner report)"],
 "Q16_U02": ["Multiplying f(t) by g(t) (examiner report)"],
 "Q16_U03": ["Substituting into g, or taking the reciprocal of g (examiner report)", "Sign error in the inverse, eg (x − p)/q (examiner report)"],
 "Q17_U01": ["Doing extra iterations (examiner report)", "Treating the subscript as a power (examiner report)"],
 "Q18_U01": ["Treating triangle ABC as right-angled or isosceles (examiner report)", "Premature rounding (examiner report)"],
 "Q19_U01": ["Dividing lower bound by lower bound (examiner report)", "Wrong upper bound, eg ending in 4 or 49 (examiner report)", "Final answer in standard form (examiner report)"],
 "Q20_U01": ["Adding or multiplying terms (Fibonacci-like) instead of equal differences (examiner report)", "Missing brackets (examiner report)"],
 "Q20_U02": ["Using an arithmetic approach again (examiner report)", "Expansion or sign errors (examiner report)"],
 "Q21_U01": ["Calculating areas instead of perimeters (examiner report)", "Working backwards from the result (examiner report)", "Unlabelled lengths (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

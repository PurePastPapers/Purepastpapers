"""ExamKI shadows for Edexcel GCSE Maths 1MA1 Nov 2022 Paper 3H (calculator), units Q01_U01 to Q13_U01. 3 shadows per unit."""
from common import *
from decimal import Decimal
import sympy as sp
P = "EDX_1MA1_2022_NOVEMBER_3H"
U = {}; SKIP = {}
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return str(n).translate(SUP)
def tx(m, e): return f"{m} × 10{sup(e)}"
def lin(a, b, v="x"):
    s = ("" if abs(a) == 1 else str(abs(a))) + v
    s = ("−" if a < 0 else "") + s
    return s + (f" + {b}" if b > 0 else f" − {-b}")
def poly(a, b, c):
    s = ("" if a == 1 else str(a)) + "x²"
    s += (" + " if b > 0 else " − ") + ("" if abs(b) == 1 else str(abs(b))) + "x"
    return s + (f" + {c}" if c > 0 else f" − {-c}")

# Q01 rearrange p = k a - c
def q01():
    out = []
    for v, ps, k, c in (("a", "p", 4, 6), ("t", "v", 5, 11), ("n", "c", 6, 14)):
        x, y = sp.symbols("x y"); sol = sp.solve(sp.Eq(y, k*x - c), x)[0]
        assert sp.simplify(sol - (y + c)/k) == 0 and (k, c) != (3, 9)
        out.append(sh("new formula and letters", f"Make {v} the subject of the formula {ps} = {k}{v} − {c}\n\n(Total for Question 1 is 2 marks)", f"{v} = ({ps} + {c})/{k}",
          ms(("M1", f"for correct first step to rearrange, eg {ps} + {c} = {k}{v} − {c} + {c}, or dividing every term by {k}", "May be seen in different equivalent forms but must be carried out, not just intention seen", f"or answer ambiguously shown eg {v} = {ps} + {c} ÷ {k}"), ("A1", f"{v} = ({ps} + {c})/{k} oe", f"{v} = {ps}/{k} + {c}/{k}")),
          [f"Add {c} to both sides: {ps} + {c} = {k}{v}", f"Divide by {k}: {v} = ({ps} + {c})/{k}"], [f"Adding {c} to only one side or subtracting {c}", f"Dividing only {ps} by {k}: {v} = {ps}/{k} + {c}"], cw="Make"))
    return out
U["Q01_U01"] = dict(type="algebra (rearranging a formula)", method="Add the constant to both sides, then divide by the coefficient.", profile={"answer": "algebraic fraction", "negatives": "subtracted constant"}, gen=q01, orig="a = (p + 9)/3")

# Q02 explain error in dividing in a ratio
def q02():
    out = []
    for nm, tot, a, b in (("Rob", 150, 2, 3), ("Tia", 180, 4, 5), ("Ali", 210, 7, 2)):
        assert tot % a == 0 and tot % b == 0 and a + b != 8
        out.append(sh("new total, ratio and name", f"{nm} has been asked to divide {tot} in the ratio {a} : {b}\n\nHere is the working.\n\n{tot} ÷ {a} = {tot//a}     {tot} ÷ {b} = {tot//b}\n\n{nm}'s working is not correct.\n\nDescribe what {nm} has done wrong.\n\n(Total for Question 2 is 1 mark)",
          f"{nm} should have divided by {a + b} (the sum of the parts), not by {a} and {b} separately",
          ms(("C1", "Identifies a mistake in the working", f"Acceptable: {nm} should divide by {a + b}; he should have added the {a} and {b} first; he divided {tot} by {a} and {b} instead of {a + b}", f"Not acceptable: the answer should be {tot*a//(a+b)} : {tot*b//(a+b)}; they do not add up to {tot}; {tot//a} + {tot//b} does not equal {tot}")),
          [f"Total parts = {a} + {b} = {a + b}", f"One part = {tot} ÷ {a + b}", f"Shares {F(tot*a, a+b)} : {F(tot*b, a+b)}"], ["Saying the totals do not add up without saying why", "Giving the correct answer without describing the error"], cw="Describe"))
    return out
U["Q02_U01"] = dict(type="ratio (explain an error)", method="Add the parts of the ratio first, then divide.", profile={"answer": "description"}, gen=q02, orig="Rob should divide by 8 (3 + 5)")

# Q03 two-way table
Q03P = ((150, 70, 55, "Italian", 62, 30, "Latin", 14, "language"), (180, 95, 64, "Mandarin", 71, 38, "Japanese", 21, "language"), (120, 65, 40, "swimming", 58, 36, "athletics", 17, "sport"))
def q03():
    out = []
    for n, b, s, f_nm, f, fb, g_nm, gg, kind in Q03P:
        g = n - f - s; gb = g - gg; sb = b - fb - gb; girls = n - b
        assert g > 0 and gb >= 0 and 0 < sb < s and fb < f and s - sb >= 0 and f - fb + s - sb + gg == girls and sb != 22
        sn = {"language": "Spanish", "sport": "tennis"}[kind]; sn = sn if kind == "language" else "tennis"
        names = (f_nm, sn, g_nm) if kind == "language" else (f_nm, sn, g_nm)
        verb = "to study" if kind == "language" else "to play"
        out.append(sh("new totals and groups", f"{n} students chose one {kind} {verb}.\nEach student chose one {kind} from {names[0]} or {names[1]} or {names[2]}.\nOf the {n} students,\n{b} are boys and the rest of the students are girls\n{s} chose {names[1]}\n{fb} of the {f} students who chose {names[0]} are boys\n{gg} girls chose {names[2]}.\n\nWork out how many boys chose {names[1]}.\n\n(Total for Question 3 is 3 marks)", str(sb),
          ms(("P1", f"for process to find total {names[2]}, eg {n} − {f} − {s} (= {g}), or girls choosing {names[0]}, eg {f} − {fb} (= {f - fb}), or girls total, eg {n} − {b} (= {girls})"), ("P1", f"for complete process to find boys choosing {names[1]}, eg {b} − ({fb} + ({g} − {gg})), or {s} − ({girls} − {f - fb} − {gg})"), ("A1", "cao")),
          [f"{names[2]} total = {n} − {f} − {s} = {g}", f"Boys choosing {names[2]} = {g} − {gg} = {gb}", f"Boys choosing {names[1]} = {b} − {fb} − {gb} = {sb}"], ["Giving the girls figure instead of the boys", "Not finding the total for the third group first", "Subtracting the wrong totals from 90"],
          figures=[{"type": "table", "columns": ["", names[0], names[1], names[2], "Total"], "rows": [["Boys", fb, "?", gb, b], ["Girls", f - fb, s - sb, gg, girls], ["Total", f, s, g, n]]}]))
    return out
U["Q03_U01"] = dict(type="probability and statistics (two-way table)", method="Fill a two-way table from the totals.", profile={"answer": "integer"}, gen=q03, orig="22")

# Q04 cylinders, ratio by volume, enough?
Q04P = (("Mia", 3, 60, 120, 80, F(12), "weedkiller", "No"), ("Joe", 6, 50, 90, 50, F(21), "cleaning concentrate", "Yes"), ("Sana", 4, 70, 140, 120, F(17), "plant feed", "No"))
def q04():
    out = []
    for nm, n, d, h, r, L, what, verdict in Q04P:
        v1 = math.pi*(d/2)**2*h; need = n*v1/(r + 1)/1000
        assert (need <= float(L)) == (verdict == "Yes") and 0.93 < need/float(L) < 1.06 and (n, d, h) != (4, 80, 160)
        mix_ok = float(L)*1000*(r + 1)/ (n*v1)
        out.append(sh("new tank size, ratio and amount; " + ("enough" if verdict == "Yes" else "NOT enough"), f"{nm} has {n} tanks on a trailer.\nEach tank is a cylinder with diameter {d} cm and height {h} cm.\n\nThe {n} tanks are to be filled completely with a mixture of {what} and water.\nThe {what} has to be mixed with water in the ratio 1 : {r} by volume.\n{nm} has {int(L)} litres of {what}.\n1 litre = 1000 cm³\n\nHas {nm} got enough {what} for the {n} tanks?\nYou must show how you get your answer.\n\n(Total for Question 4 is 4 marks)",
          f"{verdict} ({need:.1f} litres needed, {int(L)} litres available)",
          ms(("P1", f"for a process to find the volume of 1 tank, eg π × {d//2}² × {h} (= {v1:.1f}… or {v1/1000:.1f}… litres)", "Values can be truncated or rounded"), ("P1", f"for complete process to find the volume of {n} tanks, eg π × {d//2}² × {h} × {n} (= {n*v1:.0f})", f"or for process to find the volume of {what} available per tank, eg {int(L)} × 1000 ÷ {n} (= {F(int(L)*1000, n)})"),
             ("P1", f"for a process to find the volume of {what} needed, eg [volume of {n} tanks] ÷ {r + 1} (= {n*v1/(r+1):.0f}), or [volume of 1 tank] ÷ {r + 1} (= {v1/(r+1):.0f})", f"OR for process to find the volume of mixture that {int(L)} litres will make, eg {int(L)*1000} × {r + 1} (= {int(L)*1000*(r+1)}) or {int(L)} × {r + 1}"),
             ("C1", f"for {verdict} supported by correct figures shown", f"eg a comparable figure {need:.1f} litres with {int(L)} litres, or {need*1000:.0f} cm³ with {int(L)*1000} cm³")),
          [f"Volume of 1 tank = π × {d//2}² × {h} = {v1:.0f} cm³", f"Volume of {n} tanks = {n*v1:.0f} cm³", f"{what.capitalize()} needed = {n*v1:.0f} ÷ {r + 1} = {n*v1/(r+1):.0f} cm³ = {need:.2f} litres", f"{need:.1f} litres {'<' if verdict == 'Yes' else '>'} {int(L)} litres so {verdict}"],
          ["Using the diameter as the radius", "Dividing by " + str(r) + " instead of " + str(r + 1), "Not converting cm³ to litres", "Not giving a conclusion"], figures=[{"type": "cylinder", "diameter_cm": d, "height_cm": h}]))
    return out
U["Q04_U01"] = dict(type="mensuration and ratio (cylinder volume, enough?)", method="Cylinder volume, divide by (1 + r), convert to litres, compare.", profile={"answer": "yes/no with figures", "margin": "close (1 to 5 per cent)"}, gen=q04, orig="Yes (31.85 litres needed, 32 available)")

# Q05 similar triangles
Q05P = ((6, 24, 7, 34), (3, 15, 4, 27), (4, 24, 3, 39))  # AC, DF, BC, DE
def q05a():
    out = []
    for ac, df, bc, de in Q05P:
        k = F(df, ac); ef = bc*k; ab = F(de)/k
        assert k.denominator == 1 and ef != 16 and not is_int(ab) and terminates(ab) and ab != F(11, 2) or ab == F(13, 2)
        out.append(sh("new lengths", f"[Triangle ABC and triangle DEF are similar. In triangle ABC, BC = {bc} cm and AC = {ac} cm. In triangle DEF, DE = {de} cm and DF = {df} cm. Angle B = angle E and angle C = angle F. Diagram not drawn accurately]\n\n(a) Work out the length of EF.\n\n(2)", f"{ef} cm",
          ms(("M1", f"for a ratio of {df}/{ac} or {ac}/{df} or {ef}/{bc} or {k} or {1/k} oe", "BC corresponds to EF and AC corresponds to DF"), ("A1", "cao")), [f"AC = {ac} corresponds to DF = {df}: scale factor {df} ÷ {ac} = {k}", f"EF = {bc} × {k} = {ef}"], ["Matching AC with DE", "Adding instead of multiplying"],
          figures=[{"type": "similar triangles", "small": {"BC": bc, "AC": ac}, "large": {"DE": de, "DF": df}}]))
    return out
def q05b():
    out = []
    for ac, df, bc, de in Q05P:
        k = F(df, ac); ab = F(de)/k
        out.append(sh("new lengths", f"[Triangle ABC and triangle DEF are similar. In triangle ABC, BC = {bc} cm and AC = {ac} cm. In triangle DEF, DE = {de} cm and DF = {df} cm. Angle B = angle E and angle C = angle F. Diagram not drawn accurately]\n\n(b) Work out the length of AB.\n\n(2)", f"{dec(ab)} cm",
          ms(("M1", f"for {de} × {1/k} or {de} ÷ {k} oe, or ratio {de}/{ac}... eg {ac}/{df} = AB/{de}"), ("A1", "oe")), [f"AB corresponds to DE; scale factor {k}", f"AB = {de} ÷ {k} = {dec(ab)}"], ["Multiplying by the scale factor, not dividing", "Matching AB with DF"],
          figures=[{"type": "similar triangles", "small": {"BC": bc, "AC": ac}, "large": {"DE": de, "DF": df}}]))
    return out
U["Q05_U01"] = dict(type="similar shapes (missing length, enlargement)", method="Scale factor from a matching pair, multiply.", profile={"scale factor": "integer", "answer": "integer"}, gen=q05a, orig="16")
U["Q05_U02"] = dict(type="similar shapes (missing length, reduction)", method="Divide by the scale factor.", profile={"answer": "terminating decimal (1 d.p.)"}, gen=q05b, orig="5.5")

# Q06 tree diagram
def art(w): return ('an ' if w[0] in 'aeiou' else 'a ') + w
Q06P = (("Patel", "history quiz", "science quiz", F(7, 10), F(45, 100)), ("Okafor", "film quiz", "geography quiz", F(1, 2), F(25, 100)), ("Lewis", "food quiz", "art quiz", F(1, 10), F(65, 100)))
def q06desc(fam, a, b, p, q):
    return f"[Probability tree diagram with two stages. First stage ({a}): a branch to 'win' labelled {dec(p)} and a branch to 'do not win' with its probability blank. Second stage ({b}): from 'win' there is a branch to 'win' labelled {dec(q)} and a branch to 'do not win' with its probability blank; from 'do not win' there is a branch to 'win' labelled {dec(q)} and a branch to 'do not win' with its probability blank]"
def q06a():
    out = []
    for fam, a, b, p, q in Q06P:
        assert (p, q) != (F(3, 10), F(35, 100))
        out.append(sh("new probabilities and quizzes", f"One weekend the {fam} family is going to do {art(a)} and {art(b)}.\n\nThe probability that the family will win the {a} is {dec(p)}\nThe probability that the family will win the {b} is {dec(q)}\n\n{q06desc(fam, a, b, p, q)}\n\n(a) Complete the probability tree diagram.\n\n(2)", f"{dec(1 - p)} on the first 'do not win' branch; {dec(1 - q)} and {dec(1 - q)} on the second-stage 'do not win' branches",
          ms(("B1", f"for {dec(1 - p)} on the first 'do not win' branch", "Accept equivalent fractions or percentages for probabilities"), ("B1", f"for {dec(1 - q)}, {dec(1 - q)} on the second 'do not win' branches")), [f"1 − {dec(p)} = {dec(1 - p)}", f"1 − {dec(q)} = {dec(1 - q)} on both second branches"], ["Giving the two second-stage branches different probabilities", "Writing probabilities that do not add to 1"], cw="Complete"))
    return out
def q06b():
    out = []
    for fam, a, b, p, q in Q06P:
        v = p*q
        out.append(sh("new probabilities and quizzes", f"One weekend the {fam} family is going to do {art(a)} and {art(b)}.\n\nThe probability that the family will win the {a} is {dec(p)}\nThe probability that the family will win the {b} is {dec(q)}\n\n(b) Work out the probability that the {fam} family will win both the {a} and the {b}.\n\n(2)", dec(v),
          ms(("M1", f"for {dec(p)} × {dec(q)}"), ("A1", "oe")), [f"P(win both) = {dec(p)} × {dec(q)} = {dec(v)}"], ["Adding the probabilities", "Using 1 − p"]))
        assert v != F(105, 1000) and len(dec(v)) == 5
    return out
U["Q06_U01"] = dict(type="probability (complete a tree diagram)", method="Subtract from 1.", profile={"answer": "decimals"}, gen=q06a, orig="0.7, 0.65, 0.65")
U["Q06_U02"] = dict(type="probability (independent events, both)", method="Multiply the two probabilities.", profile={"answer": "decimal, 3 d.p."}, gen=q06b, orig="0.105")

# Q07 units
def q07a():
    out = []
    for v in (3000, 72000, 5600):
        a = F(v, 10**6); assert a != F(8, 1000)
        out.append(sh("new volume", f"(a) Change {v} cm³ to m³\n\n(1)", f"{dec(a)} m³", ms(("B1", f"for {dec(a)} or {v//1000 if v % 1000 == 0 else dec(F(v, 1000))} × 10{sup(-3)}")), ["1 m³ = 1 000 000 cm³", f"{v} ÷ 1 000 000 = {dec(a)}"], ["Dividing by 100 or 1000", "Dividing by 100 000"], cw="Change"))
    return out
def q07b():
    out = []
    for kmh in (108, 126, 72):
        ms_ = F(kmh*1000, 3600); assert ms_.denominator == 1 and ms_ != 50
        out.append(sh("new speed", f"(b) Change a speed of {kmh} kilometres per hour to metres per second.\n\n(3)", f"{ms_} metres per second",
          ms(("M1", f"for conversion from km to m eg {kmh} × 1000 (= {kmh*1000}), or from hours to seconds eg {kmh} ÷ (60 × 60) (= {dec(F(kmh, 3600))}), or from km per hour to metres per second eg 1000 ÷ (60 × 60)", "May be awarded at any stage"), ("M1", f"for a complete process eg {kmh} × 1000 ÷ 3600"), ("A1", "cao")),
          [f"{kmh} km = {kmh*1000} m", "1 hour = 3600 seconds", f"{kmh*1000} ÷ 3600 = {ms_}"], ["Dividing by 60 once, not twice", "Multiplying by 3.6 instead of dividing"], cw="Change"))
    return out
U["Q07_U01"] = dict(type="units (volume conversion)", method="Divide by 100³.", profile={"answer": "small decimal"}, gen=q07a, orig="0.008")
U["Q07_U02"] = dict(type="units (speed conversion)", method="Multiply by 1000, divide by 3600.", profile={"answer": "integer"}, gen=q07b, orig="50")

# Q08 combined mean
Q08P = ((35, 15, 164, 178, "gym"), (20, 30, 159, 176, "sports club"), (45, 15, 162, 180, "running club"))
def q08():
    out = []
    for nw, nm, w, m, pl in Q08P:
        n = nw + nm; mean = F(nw*w + nm*m, n); assert nw*w + nm*m == mean*n and mean != 167.6 and w != 158 and w < mean < m
        out.append(sh("new group sizes and means", f"There are {nw} women and {nm} men at a {pl}.\nThe mean height of all {n} people is {dec(mean)} cm\nThe mean height of the {nm} men is {m} cm\n\nWork out the mean height of the {nw} women.\n\n(Total for Question 8 is 3 marks)", f"{w} cm",
          ms(("P1", f"for a first step in the process, eg {n} × {dec(mean)} (= {dec(n*mean)}) or {nm} × {m} (= {nm*m})"), ("P1", f"for a complete process, eg ({n} × {dec(mean)} − {nm} × {m}) ÷ {nw}, or {dec(n*mean - nm*m)} ÷ {nw}"), ("A1", "cao")),
          [f"Total height of all = {n} × {dec(mean)} = {dec(n*mean)}", f"Total height of men = {nm} × {m} = {nm*m}", f"Women: {dec(n*mean - nm*m)} ÷ {nw} = {w}"], [f"Taking {dec(mean)} as the mean of the women's and men's means: {2*mean - m}", "Dividing by the wrong number of people"]))
    return out
U["Q08_U01"] = dict(type="statistics (combined mean)", method="Total heights, subtract men's total, divide by number of women.", profile={"answer": "integer", "givens": "1 d.p. overall mean"}, gen=q08, orig="158")

# Q09 standard form
def q09a():
    out = []
    for m, e in (("3.84", -3), ("8.2", -5), ("5.07", -4)):
        d = Decimal(m).scaleb(e); s = format(d, "f"); assert s != "0.000675"
        out.append(sh("new number", f"(a) Write {tx(m, e)} as an ordinary number.\n\n(1)", s, ms(("B1", "cao")), [f"Move the decimal point {-e} places to the left"], ["Wrong number of zeros", "Giving a negative number"], cw="Write"))
    return out
def stdform(x):
    x = F(x); e = 0
    while x >= 10: x /= 10; e += 1
    while x < 1: x *= 10; e -= 1
    return x, e
def q09b():
    out = []
    for (a, m), (b, n), (c, p) in ((("3.84", 6), ("5.15", -3), ("1.6", -2)), (("2.75", 7), ("3.14", -4), ("2.5", -2)), (("4.8", 5), ("2.45", -3), ("1.6", -2))):
        a, b, c = F(a), F(b), F(c); num = a*b; top = a*10**m*b*10**n; val = top/(c*F(10)**p); mant, ex = stdform(val); assert terminates(mant) and ex > 0 and mant != F(6592, 1000)
        t1 = tx(dec(a), m); t2 = tx(dec(b), n); t3 = tx(dec(c), p)
        numm, nex = stdform(a*b*F(10)**(m+n)); 
        out.append(sh("new numbers", f"(b) Work out ({t1} × {t2}) ÷ ({t3})\nGive your answer in standard form.\n\n(2)", tx(dec(mant), ex),
          ms(("M1", f"for {dec(a*b)} × 10{sup(m+n)} oe (numerator), or a correct non-standard form, eg {dec(mant*10)} × 10{sup(ex-1)} or {dec(mant/10)} × 10{sup(ex+1)}, or for {dec(mant)} × 10ⁿ where n ≠ {ex}, or for the ordinary number {dec(val)}", "If the answer (for 2 marks) is seen in working and then rounded or truncated, award full marks"), ("A1", "cao")),
          [f"Numerator: {dec(a)} × {dec(b)} = {dec(a*b)} and powers {m} + ({n}) = {m+n}", f"Divide: {dec(a*b/c)} × 10{sup(m+n-p)}", f"Standard form: {tx(dec(mant), ex)}"], ["Adding the powers in the denominator instead of subtracting", "Answer not in standard form", "Wrong sign of the power"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="number (standard form to ordinary number)", method="Move the decimal point.", profile={"answer": "decimal, negative power"}, gen=q09a, orig="0.000675")
U["Q09_U02"] = dict(type="number (standard form calculation)", method="Combine mantissas and powers, rewrite in standard form.", profile={"answer": "standard form, positive power"}, gen=q09b, orig="6.592 × 10⁵")

# Q10 explain error subtracting brackets
Q10P = (((1, 4, 7), (1, -5, -2)), ((2, 6, 1), (1, -3, -8)), ((3, 2, 6), (1, -4, -5)))
def q10():
    out = []
    for A, B in Q10P:
        a1, b1, c1 = A; a2, b2, c2 = B; assert b2 < 0 and c2 < 0
        wrong = (a1 - a2, b1 + b2, c1 + c2); right = (a1 - a2, b1 - b2, c1 - c2)
        def pl(a, b, c):
            s = ""
            if a: s += ("" if a == 1 else str(a)) + "x²"
            for co, v in ((b, "x"), (c, "")):
                s += (" + " if co > 0 else " − ") + (("" if abs(co) == 1 or v == "" and False else "") + (str(abs(co)) if (abs(co) != 1 or v == "") else "") + v)
            s = s.strip()
            if s.startswith("+ "): s = s[2:]
            elif s.startswith("− "): s = "−" + s[2:]
            return s
        second = f"{poly(a1, b1, c1)} − {'' if a2 == 1 else a2}x² {'−' if b2 < 0 else '+'} {abs(b2)}x {'−' if c2 < 0 else '+'} {abs(c2)}"
        wr = pl(*wrong).replace("0x²", "").strip(); rt = pl(*right)
        out.append(sh("new expressions", f"Gareth has to subtract ({poly(*B)}) from ({poly(*A)})\n\nHere is his working\n\n({poly(*A)}) − ({poly(*B)})\n= {second}\n= {wr}\n\nExplain what is wrong with Gareth's working.\n\n(Total for Question 10 is 1 mark)",
          f"He should have + {abs(b2)}x and + {abs(c2)} on the second line (subtracting a negative gives a positive); the correct answer is {rt}",
          ms(("C1", "for full explanation indicating the problem with the negative signs", f"Acceptable: he should have +{abs(b2)}x + {abs(c2)} on the second line; he should have done − − {abs(c2)} and − − {abs(b2)}x; two minuses make a plus which he didn't account for", "Not acceptable: he has not expanded the brackets; he did not collect the terms")),
          [f"− (−{abs(b2)}x) = +{abs(b2)}x", f"− (−{abs(c2)}) = +{abs(c2)}", f"Correct answer: {rt}"], ["Saying he has not expanded the brackets", "Not saying which terms have the wrong sign"], cw="Explain"))
    return out
U["Q10_U01"] = dict(type="algebra (explain an error with negatives)", method="Subtracting a negative term gives a positive.", profile={"answer": "explanation"}, gen=q10, orig="He should have +2x and +4 on the second line")

# Q11 integer values with constraints
Q11P = ((5, 10, 3, 9, 15), (2, 7, 5, 11, 14), (6, 12, 2, 8, 16))
def q11():
    out = []
    for xl, xh, yl, yh, s in Q11P:
        xs = [x for x in range(xl + 1, xh) if yl < s - x < yh]; assert len(xs) == 3 and xs != [5, 6, 7] and len(range(xl + 1, xh)) in (4, 5)
        out.append(sh("new inequalities and sum", f"x and y are integers such that\n\n{xl} < x < {xh}\n{yl} < y < {yh}\nand x + y = {s}\n\nFind all the possible values of x.\n\n(Total for Question 11 is 2 marks)", ", ".join(map(str, xs)),
          ms(("M1", f"for identification of possible values of x ({', '.join(str(v) for v in range(xl+1, xh))}) or of y ({', '.join(str(v) for v in range(yl+1, yh))})", "Could be shown on a number line or using a Venn diagram", f"This mark can be awarded for an answer of {', '.join(str(v) for v in range(xl+1, xh))}"), ("A1", "cao", "Answers may be given in any order")),
          [f"x can be {', '.join(str(v) for v in range(xl+1, xh))}", f"y can be {', '.join(str(v) for v in range(yl+1, yh))}", f"x = {s} − y, so x is {', '.join(map(str, xs))}"], ["Listing all integers satisfying only the first inequality", "Treating < as ≤", "Giving pairs only"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="inequalities (integer values with a constraint)", method="List the integers for each inequality, apply the sum.", profile={"answer": "three integers"}, gen=q11, orig="5, 6, 7")

# Q12 error interval from truncation
def q12():
    out = []
    for dg, ex in (("4.6", 1), ("0.83", 2), ("7.3", 1)):
        lo = Decimal(dg); hi = lo + Decimal(1).scaleb(-ex); assert lo != Decimal("1.2")
        out.append(sh("new truncated value", f"Idris used his calculator to work out the value of a number P.\nHe wrote down the first two digits of the answer on his calculator.\nHe wrote down {dg}\n\nComplete the error interval for P.\n\n............ ≤ P < ............\n\n(Total for Question 12 is 2 marks)", f"{lo} ≤ P < {hi}",
          ms(("B1", f"for {lo} in the correct position"), ("B1", f"for {hi} in the correct position", f"Accept {hi - Decimal(1).scaleb(-ex-1)}99… (9 recurring)")), [f"Truncated to {ex} d.p., so the true value is at least {lo}", f"and less than {lo} + {Decimal(1).scaleb(-ex)} = {hi}"], ["Using half the place value (rounding bounds)", "Using ≤ with the upper bound", "Writing the bounds in the wrong order"], cw="Complete"))
    return out
U["Q12_U01"] = dict(type="number (error interval, truncation)", method="Lower bound is the written value; upper bound adds one unit of the last digit.", profile={"answer": "interval with ≤ and <"}, gen=q12, orig="1.2 ≤ P < 1.3")

# Q13 spot the errors in a cumulative frequency graph
Q13P = (("the time taken by an operator at a call centre to answer each of 80 calls", "Time (t seconds)", "t", 10, (6, 30, 62, 78, 80), "mid", "horizontal"),
        ("the time that each of 120 customers waited in a queue", "Waiting time (w minutes)", "w", 5, (9, 38, 84, 111, 120), "low", "vertical"),
        ("the journey time of each of 60 buses", "Journey time (t minutes)", "t", 10, (5, 19, 41, 55, 60), "mid", "vertical"))
def q13():
    out = []
    for what, lab, v, w, cf, kind, miss in Q13P:
        n = cf[-1]; assert all(cf[i] < cf[i + 1] for i in range(4))
        rows = "\n".join(f"0 < {v} ≤ {w*(i + 1)} | {c}" for i, c in enumerate(cf))
        xs = [w*(i + 1) - w//2 for i in range(5)] if kind == "mid" else [w*i for i in range(5)]
        pts = ", ".join(f"({x}, {c})" for x, c in zip(xs, cf))
        pos = "halfway along each class interval (the midpoints)" if kind == "mid" else "the start of each class interval (the lower ends)"
        axis = "The horizontal axis is numbered 0 to " + str(w*5) + " but has no label." if miss == "horizontal" else "The vertical axis is numbered 0 to " + str(((n + 19)//20)*20) + " but has no label."
        start = ' starting at (0, 0)' if kind == 'mid' else ''
        miss_txt = "label missing on the horizontal axis" if miss == "horizontal" else "label missing on the vertical (cumulative frequency) axis"
        err2 = f"points plotted at the midpoints of the class intervals (at {', '.join(str(x) for x in xs)}) instead of at the upper ends ({', '.join(str(w*(i+1)) for i in range(5))})" if kind == "mid" else f"points plotted at the lower ends of the class intervals (at {', '.join(str(x) for x in xs)}) instead of at the upper ends ({', '.join(str(w*(i+1)) for i in range(5))})"
        out.append(sh("new data; " + miss_txt, f"Dmitri has this information about {what}.\n\n{lab} | Cumulative frequency\n{rows}\n\nDmitri draws a cumulative frequency graph for the information in the table.\nHe plots the points {pts} and joins them with a smooth curve{start}. Each point is plotted at {pos}.\n{axis}\n\nWrite down two different things that are wrong with this graph.\n\n1 ....................\n2 ....................\n\n(Total for Question 13 is 2 marks)",
          f"{miss_txt.capitalize()}; {err2}",
          ms(("C1", f"Makes reference to the fact that the {'horizontal' if miss == 'horizontal' else 'vertical'} axis has no label"), ("C1", f"Makes reference to the fact that the points have not been plotted at the top end of the class intervals, eg plotted at {'midpoints' if kind == 'mid' else 'the lower ends'}")),
          ["Check each axis for a label", "Cumulative frequency points go at the upper class boundaries"], ["Saying the curve should be straight lines", "Saying the graph should start at the first point", "Only identifying one error"],
          figures=[{"type": "table", "columns": [lab, "Cumulative frequency"], "rows": [[f"0 < {v} ≤ {w*(i+1)}", c] for i, c in enumerate(cf)]}], cw="Write down"))
    return out
U["Q13_U01"] = dict(type="statistics (cumulative frequency graph errors)", method="Check axis labels and that points are at upper class boundaries.", profile={"answer": "two statements"}, gen=q13, orig="Horizontal axis label missing; points plotted at midpoints, not the upper ends")

"""ExamKI shadows for EDX_1MA1_2023_NOVEMBER_3H, units Q01_U01 to Q13_U04 (calculator). 3 shadows per unit."""
from common import *
import random, math
from decimal import Decimal
U = {}; SKIP = {}
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return str(n).translate(SUP)
def mn(n): return str(n).replace("-", "−")
def grp(n): return f"{n:,}".replace(",", " ")
def art(w): return 'an' if w[0] in 'aeiou' else 'a'
def s3(v): return f"{float(v):#.3g}".rstrip(".")

def dl(x):
    x = F(x); t = x * 10000
    return dec(x) if t.denominator == 1 else f"{math.floor(t) / 10000:.4f}..."
# ---------- Q01 standard form
def q01a():
    out = []
    for digs, ex in (("725", 4), ("613", 6), ("294", 5)):
        n = int(digs) * 10 ** (ex - 2); assert n != 468000 and len(digs) == 3
        m = f"{digs[0]}.{digs[1:]}"
        out.append(sh("new number", f"(a) Write {grp(n)} in standard form.\n\n(1)", f"{m} × 10{sup(ex)}", ms(("B1", f"cao {m} × 10{sup(ex)}")), [f"Move the decimal point {ex} places to get {m}", f"{m} × 10{sup(ex)}"], [f"Including the whole number, eg {digs} × 10{sup(ex - 2)}", "Using the wrong power of 10"], cw="Write"))
    return out
U["Q01_U01"] = dict(type="number (standard form, large number)", method="Place the decimal point after the first non-zero digit; count places.", profile={"answer": "a × 10^n, n > 0, 3 s.f."}, gen=q01a, orig="4.68 × 10⁵")
def q01b():
    out = []
    for m, e in (("3.206", 3), ("8.11", 4), ("6.274", 3)):
        d = Decimal(m).scaleb(-e); ans = format(d, "f"); assert ans != "0.0005037" and ans.startswith("0.00")
        out.append(sh("new number", f"(b) Write {m} × 10{sup(-e)} as an ordinary number.\n\n(1)", ans, ms(("B1", f"cao {ans}")), [f"Move the decimal point {e} places to the left", ans], ["Moving the decimal point the wrong way", f"Moving the decimal point one place too few, eg {format(Decimal(m).scaleb(-e + 1), 'f')}"], cw="Write"))
    return out
U["Q01_U02"] = dict(type="number (standard form to ordinary number, negative power)", method="Move the decimal point to the left.", profile={"answer": "decimal with leading zeros"}, gen=q01b, orig="0.0005037")

# ---------- Q02 expected number
def q02():
    out = []
    cfg = (("Here is a biased spinner.\n\nThe table shows the probabilities that when the spinner is spun it will land on A, on B, on C and on D.", ["A", "B", "C", "D"], ["0.22", "0.35", "0.18", "0.25"], "Zara", 300, 1, "spin"),
           ("A biased game spinner has four colours.\n\nThe table shows the probabilities that when the spinner is spun it will land on each colour.", ["Red", "Blue", "Green", "Yellow"], ["0.31", "0.24", "0.17", "0.28"], "Kofi", 250, 3, "spin"),
           ("Here is a biased four-sided dice.\n\nThe table shows the probabilities that when the dice is rolled it will land on each number.", ["1", "2", "3", "4"], ["0.06", "0.19", "0.42", "0.33"], "Imran", 150, 2, "roll"))
    for intro, labs, ps, who, n, k, verb in cfg:
        assert sum(F(p) for p in ps) == 1
        v = F(ps[k]) * n; assert v.denominator == 1 and v != 80
        tgt = "the dice" if verb == "roll" else "the spinner"
        tab = "| " + " | ".join(["Outcome"] + labs) + " |\n| " + " | ".join(["Probability"] + ps) + " |"
        out.append(sh("new probabilities and number of trials", f"{intro}\n\n{tab}\n\n{who} will {verb} {tgt} {n} times.\n\nWork out an estimate for the number of times {tgt} will land on {labs[k]}.\n\n(Total for Question 2 is 2 marks)", str(v),
          ms(("M1", f"for complete method, eg {n} × {ps[k]}", f"or for {n} for the answer"), ("A1", "cao")), [f"Expected number = number of trials × probability", f"{n} × {ps[k]} = {v}"], [f"Dividing {n} by {ps[k]} instead of multiplying", "Giving the answer as a percentage or decimal"], cw="Work out"))
    return out
U["Q02_U01"] = dict(type="probability (expected number of outcomes)", method="Multiply number of trials by probability.", profile={"answer": "integer"}, gen=q02, orig="80")

# ---------- Q03 grouped data (shared by U01, U02)
Q03C = (("Elena records the time, T minutes, taken by each of 40 students to complete a puzzle.", "T", "minutes", [5, 10, 15, 20, 25, 30], 40, 3, "Tomas", "time"),
        ("A courier company weighs 60 parcels. The table gives information about the mass, m kg, of each parcel.", "m", "kg", [0, 2, 4, 6, 8, 10], 60, 1, "Jonas", "mass"),
        ("Priya works at a call centre. The table gives information about the length, L minutes, of each of 50 phone calls she took on Monday.", "L", "minutes", [0, 10, 20, 30, 40, 50], 50, 3, "Hana", "length"))
def q03data(i):
    ctx, v, unit, b, N, medcls, who, noun = Q03C[i]; rng = random.Random(100 + i); mids = [F(b[j] + b[j + 1], 2) for j in range(5)]
    for _ in range(200000):
        fr = [rng.randint(3, N // 2) for _ in range(4)]; fr.append(N - sum(fr))
        if fr[4] < 3: continue
        tot = sum(f * m for f, m in zip(fr, mids)); mean = tot / N
        if (mean * 10).denominator != 1 or (mean * 10) % 10 == 0 or mean == F("24.6") or mean == mids[2]: continue
        cum = 0; cls = None
        for j, f in enumerate(fr):
            cum += f
            if cum >= F(N + 1, 2): cls = j; break
        lo_c = sum(fr[:cls]); hi_c = lo_c + fr[cls]
        if cls == medcls and lo_c <= N // 2 - 2 and hi_c >= N // 2 + 2: return dict(ctx=ctx, v=v, unit=unit, b=b, N=N, fr=fr, mids=mids, tot=tot, mean=mean, cls=cls, who=who, noun=noun)
    raise AssertionError("no data")
def q03tab(d):
    b, v = d["b"], d["v"]
    return f"| {v} | Frequency |\n" + "\n".join(f"| {b[j]} < {v} ≤ {b[j + 1]} | {d['fr'][j]} |" for j in range(5))
def q03a():
    out = []
    for i in range(3):
        d = q03data(i); assert sum(d["fr"]) == d["N"]; prods = [f * m for f, m in zip(d["fr"], d["mids"])]
        out.append(sh("new data", f"{d['ctx']}\n\n{q03tab(d)}\n\n(a) Calculate an estimate for the mean {d['noun']}.\n\n(3)", f"{float(d['mean']):.1f} {d['unit']}",
          ms(("M1", "for finding 5 products within intervals (including end points) with not more than one error, may be seen near table", "eg " + ", ".join(f"{f} × {dec(m)} (= {dec(p)})" for f, m, p in zip(d["fr"], d["mids"], prods)), f"or for {dec(d['tot'])}"),
             ("M1", "for Σfx ÷ Σf", "Σfx must come from 5 products, fx within intervals (including end points)", f"eg {dec(d['tot'])} ÷ {d['N']}"), ("A1", f"for {float(d['mean']):.1f} oe")),
          ["Use the midpoint of each class", "Multiply each midpoint by its frequency and add: Σfx = " + dec(d["tot"]), f"Divide by Σf = {d['N']}: {float(d['mean']):.1f}"], ["Using the class boundaries or the class widths instead of midpoints", "Dividing by the number of classes (5) instead of the total frequency", "Adding the midpoints without multiplying by frequency"], cw="Calculate"))
    return out
def q03b():
    out = []
    for i in range(3):
        d = q03data(i); j = d["cls"]; assert j != 2; mid2 = dec(d["mids"][2]); assert d["mean"] != d["mids"][2]; assert sum(d["fr"][:j]) < F(d["N"], 2) and sum(d["fr"][:j + 1]) >= F(d["N"], 2) + 1; pos = dec(F(d["N"] + 1, 2)); b = d["b"]; v = d["v"]
        cl = f"{b[j]} < {v} ≤ {b[j + 1]}"
        out.append(sh(f"same data as part (a); median class {'above' if j > 2 else 'below'} the middle class", f"{d['ctx']}\n\n{q03tab(d)}\n\n{d['who']} says,\n\n\"The median {d['noun']} is {mid2} {d['unit']} because {mid2} is the middle number in the middle group.\"\n\n(b) Is {d['who']} correct?\nGive a reason for your answer.\n\n(1)",
          f"No, the median is in the class {cl}", ms(("C1", "for No and reason", f"Acceptable: No, the median is in the interval {cl}; No, the median is in the group containing the {pos}th {d['noun']}; No, the frequencies are not the same for each group / frequency not taken into account", f"Not acceptable: No, the median is {dec(d['mids'][j])}; No, the median is {'higher' if j > 2 else 'lower'} than {mid2}; {cl} on its own; Yes, ...")),
          [f"Total frequency {d['N']}, so the median is the {pos}th value", f"Cumulative frequencies: {', '.join(str(sum(d['fr'][:k + 1])) for k in range(5))}", f"The {pos}th value is in {cl}, not the middle class"], ["Assuming the median is in the middle class", "Not using the frequencies", "Saying No because of the value only"]))
    return out
U["Q03_U01"] = dict(type="statistics (mean from grouped table)", method="Midpoints x frequencies, sum, divide by total.", profile={"answer": "1 d.p. mean, not ending 0"}, gen=q03a, orig="24.6")
U["Q03_U02"] = dict(type="statistics (critique a median claim)", method="Locate the median class using (n+1)/2.", profile={"answer": "No with reason"}, gen=q03b, orig="No, the median is in the interval 25 < T ≤ 30")

# ---------- Q04 inequalities
def ineq(tlo, li, thi, hi_i, v="x"):
    return f"{mn(tlo)} {'≤' if li else '<'} {v} {'≤' if hi_i else '<'} {mn(thi)}"
Q04A = ((("Omar", -4, True, 2, False), (-4, False, 3, False)), (("Aisha", -2, False, 3, True), (-2, True, 2, True)), (("Dev", -3, True, 1, False), (-2, True, 1, True)))
def q04a():
    out = []
    for (nm, tlo, tli, thi, thi_i), (jlo, jls, jhi, jhs) in Q04A:
        ms_ = []
        for end, t, ti, j, js in (("start", tlo, tli, jlo, jls), ("end", thi, thi_i, jhi, jhs)):
            if t != j: ms_.append(f"The line {'starts' if end == 'start' else 'ends'} at {mn(j)} but it should {'start' if end == 'start' else 'end'} at {mn(t)}")
            elif ti != js: ms_.append(f"The circle at {mn(t)} should be {'solid (filled in)' if ti else 'open (empty)'}")
        # circles: type errors where positions are right; if position wrong the type must be right
        for end, t, ti, j, js in (("start", tlo, tli, jlo, jls), ("end", thi, thi_i, jhi, jhs)):
            if t != j: assert ti == js
        assert len(ms_) == 2
        cd = lambda s: "solid" if s else "open"
        out.append(sh("new inequality and mistakes", f"{nm} is asked to show the inequality {ineq(tlo, tli, thi, thi_i)} on a number line.\n\n[Number line marked with whole numbers from −5 to 5. Here is the answer: {art(cd(jls))} {cd(jls)} circle at {mn(jlo)}, {art(cd(jhs))} {cd(jhs)} circle at {mn(jhi)}, and a straight line joining the two circles.]\n\n(a) Write down two mistakes in this answer.\n\n(2)", "1. " + ms_[0] + "; 2. " + ms_[1],
          ms(("C2", "for two different correct explanations", "Acceptable: " + "; ".join(ms_), "Not acceptable: both circles should be solid; one circle should be filled in (without saying which); no mistakes"), ("(C1", "for one correct mistake described)")),
          [f"Compare the answer with {ineq(tlo, tli, thi, thi_i)}", "< means an open circle, ≤ means a solid circle", "Check each end is at the correct number"], ["Not saying which circle is wrong", "Describing the circle type but not the position (or the other way round)"],
          figures=[{"type": "number_line", "min": -5, "max": 5, "ends": [{"at": jlo, "circle": cd(jls)}, {"at": jhi, "circle": cd(jhs)}]}], cw="Write down"))
    return out
U["Q04_U01"] = dict(type="algebra (inequalities on a number line, spot mistakes)", method="Compare circle types and end points with the inequality.", profile={"answer": "two explained mistakes (one position, one circle type)"}, gen=q04a, orig="Starts at -2 not -3; circle at 4 should be solid")
def q04b():
    out = []
    for a, b, c in ((3, 4, 16), (4, 7, 40), (3, 2, 30)):
        crit = F(c + b, a); ans = crit.numerator // crit.denominator; assert crit.denominator != 1 and crit - ans >= F(55, 100) and ans != 4 and a*ans - b < c < a*(ans + 1) - b
        out.append(sh("new coefficients", f"(b) Work out the greatest integer that satisfies the inequality\n\n{a}y − {b} < {c}\n\n(2)", str(ans),
          ms(("M1", f"for a correct first step, eg adding {b} to both sides {a}y − {b} + {b} < {c} + {b}, or dividing throughout by {a}", f"or for showing {fs(crit)} (= {float(crit):.2f}…) as the critical value", f"or for {a} × {ans} − {b} with {a*ans - b} seen", "Allow any inequality or an equation for the first mark"), ("A1", f"for {ans} or y = {ans} with no incorrect working", "An answer of " + str(ans) + " from incorrect working scores 1 mark at most")),
          [f"{a}y < {c + b}", f"y < {fs(crit)} = {float(crit):.2f}…", f"The greatest integer less than {float(crit):.2f}… is {ans}"], [f"Rounding {float(crit):.2f}… up to {ans + 1}", "Giving the critical value instead of an integer"], cw="Work out"))
    return out
U["Q04_U02"] = dict(type="algebra (linear inequality, greatest integer)", method="Solve to a non-integer critical value; take the integer below.", profile={"answer": "integer; critical value fraction > .5"}, gen=q04b, orig="4")

# ---------- Q05 common multiples
def q05():
    out = []
    for a, b, na, nb, ctx, who, pr in ((12, 16, "packs of paper plates", "packs of paper cups", ("paper plates", "paper cups", "pack", "pack"), "Mei", "she"), (21, 14, "boxes of screws", "bags of washers", ("screws", "washers", "box", "bag"), "Tomas", "he"), (35, 40, "bags of beads", "tubs of buttons", ("beads", "buttons", "bag", "tub"), "Chloe", "she")):
        L = math.lcm(a, b); x, y = L // a, L // b; assert (x, y) != (4, 5) and math.gcd(x, y) == 1
        n1, n2, u1, u2 = ctx
        out.append(sh("new pack sizes", f"{who} buys {na} and {nb}.\nThere are {a} {n1} in each {u1}.\nThere are {b} {n2} in each {u2}.\n\n{who} buys exactly the same number of {n1} and {n2}.\n\nWork out how many {na} and how many {nb} {pr} could have bought.\nYou must show all your working.\n\n(Total for Question 5 is 3 marks)", f"{x} {na} and {y} {nb} (or any multiple of this pairing)",
          ms(("P1", f"for start of a process to find common multiples of {a} and {b}, eg writes down at least 3 multiples of {a} and at least 3 multiples of {b}, or draws factor trees for both with no more than 1 error in total"), ("P1", f"for identifying a common multiple, eg {L}", "Any common multiple may be used"), ("A1", f"for {x} {na} and {y} {nb} or any multiple of this pairing, eg {2*x}, {2*y}", "Award 0 marks for a correct answer without correct supportive working")),
          [f"Multiples of {a}: {', '.join(str(a*k) for k in range(1, 4))}, ...", f"Multiples of {b}: {', '.join(str(b*k) for k in range(1, 4))}, ...", f"A common multiple is {L}", f"{L} ÷ {a} = {x}; {L} ÷ {b} = {y}"], [f"Giving the common multiple ({L}) as the number of items instead of the number of {u1}s", "Adding or subtracting instead of finding a common multiple", "Writing the numbers of packs and boxes the wrong way round"], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="number (common multiples, LCM in context)", method="Find a common multiple of the two pack sizes and divide.", profile={"answer": "two integers (smallest pairing)"}, gen=q05, orig="4 packs and 5 boxes")

# ---------- Q06 inverse proportion
def q06():
    out = []
    for t1, n1, t2, ctx in ((48, 3, 8, ("A farmer needs to pick all the apples in an orchard.", "It would take {t1} hours to pick all the apples using {n1} workers.", "How many workers are needed to pick all the apples in {t2} hours?")),
                            (24, 5, 8, ("A company prints a large order of leaflets.", "It would take {t1} hours to print all the leaflets using {n1} printers.", "How many printers are needed to print all the leaflets in {t2} hours?")),
                            (60, 4, 15, ("A builder is going to lay a patio.", "It would take {t1} hours to lay the patio using {n1} builders.", "How many builders are needed to lay the patio in {t2} hours?"))):
        n2 = F(t1 * n1, t2); assert n2.denominator == 1 and n2 != 20 and n2 > n1
        a, b, c = ctx
        out.append(sh("new context and values", f"{a}\n{b.format(t1=t1, n1=n1)}\n\n{c.format(t2=t2)}\n\n(Total for Question 6 is 2 marks)", str(n2),
          ms(("M1", f"for {t1} × {n1} ÷ {t2} oe, or {t1} × {n1} (= {t1*n1}) seen"), ("A1", "cao")), [f"Total work = {t1} × {n1} = {t1*n1} worker-hours", f"{t1*n1} ÷ {t2} = {n2}"], [f"Using direct proportion, giving {fs(F(n1*t2, t1))}", f"Giving {t1} ÷ {t2} × ... or another wrong operation"], cw="How many"))
    return out
U["Q06_U01"] = dict(type="ratio and proportion (inverse proportion)", method="Total time x workers is constant; divide by the new time.", profile={"answer": "integer"}, gen=q06, orig="20")

# ---------- Q07 speed, distance, time
def q07():
    out = []
    for who, m1, d, s, m2, pm, ph in (("Sofia", "bus", 156, 48, "train", 4, 30), ("Dev", "train", 187, 85, "boat", 6, 25), ("Omar", "coach", 261, 58, "train", 3, 10)):
        t = F(d, s); mins = t * 60; assert mins.denominator == 1 and t.denominator != 1 and terminates(t)
        tot = int(mins) + pm * 60 + ph; H, M = divmod(tot, 60); assert ph + int(mins) % 60 < 60 and (H, M) != (7, 56)
        out.append(sh("new distance, speed and times", f"{who} travelled by {m1} and by {m2}.\nHe travelled {d} miles by {m1} at an average speed of {s} miles per hour.\n{who} then travelled for {pm} hours and {ph} minutes by {m2}.\n\nWork out, in hours and minutes, {who}'s total travelling time.\n\n(Total for Question 7 is 3 marks)".replace("Sofia's", "Sofia's").replace("He travelled", "She travelled" if who in ("Sofia",) else "He travelled"), f"{H} hours {M} minutes",
          ms(("P1", f"for process to begin to work with speed, eg {d} ÷ {s} (= {dec(t)})", "May work in minutes or hours and minutes"), ("P1", f"for process to work in minutes, eg {dec(t)} × 60 (= {int(mins)} mins) and {pm} × 60 + {ph} (= {pm*60 + ph} mins), or for {tot} (mins)", f"or for process to work in hours, eg {dec(t)} and {pm} + {ph}/60 or for {dl(F(tot, 60))}"), ("A1", "cao")),
          [f"Time by {m1} = {d} ÷ {s} = {dec(t)} hours = {int(mins)} minutes", f"Time by {m2} = {pm*60 + ph} minutes", f"Total = {tot} minutes = {H} hours {M} minutes"], [f"Treating {dec(t)} hours as {int(t)} hours {dec(t - int(t))} minutes", "Adding hours and minutes in the wrong units", "Using speed ÷ distance"], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="ratio and proportion (speed, distance, time with mixed units)", method="Time = distance ÷ speed; convert to minutes; add.", profile={"answer": "hours and minutes; no carry in minutes"}, gen=q07, orig="7 hours 56 minutes")

# ---------- Q08 pressure and surface area (show that)
def q08():
    out = []
    for p, face, T, less, who in ((F(9, 2), 100, 620, True, "a solid cube placed on a horizontal table"), (F(4), 169, 1000, False, "a solid cube resting on a horizontal floor"), (F(6), 81, 500, True, "a solid cube standing on a horizontal shelf")):
        Fo = p * face; sa = 6 * face; assert Fo.denominator == 1 and (sa < T) == less and abs(sa - T) / T < 0.05 and math.isqrt(face) ** 2 == face and sa != 864
        cmpw = "less" if less else "greater"; unit = "newtons/cm²"
        face_t = fs(face); other = F(T, 6)
        ans = f"Face area = {Fo} ÷ {dec(p)} = {face} cm², total surface area = 6 × {face} = {sa} cm², which is {cmpw} than {T} cm²"
        out.append(sh("new force, pressure and limit" + ("" if less else "; greater than (flipped)"), f"The diagram shows {who}.\n[Diagram: a cube resting on one of its faces, which is in contact with the horizontal surface.]\n\npressure = force ÷ area\n\nThe pressure on the surface due to the cube is {dec(p)} {unit}.\nThe force exerted by the cube on the surface is {Fo} newtons.\n\nShow that the total surface area of the cube is {cmpw} than {T} cm².\n\n(Total for Question 8 is 3 marks)".replace("the surface due", "the surface due"), ans,
          ms(("M1", f"for substitution to find the area of a face, eg {dec(p)} = {Fo} ÷ area or {dec(p)} × area = {Fo} or area = {Fo} ÷ {dec(p)} (= {face})", f"or for working from the surface area, eg {T} ÷ 6 (= {dec(other) if other.denominator in (1, 2, 3, 6) and terminates(other) else f'{float(other):.2f}'})"),
             ("M1", f"for method to find comparable figures, eg {face} × 6 (= {sa}) or {dec(other) if terminates(other) else f'{float(other):.2f}'} × {dec(p)} or {Fo} ÷ {dec(other) if terminates(other) else f'{float(other):.2f}'}", f"or for {face} and {T} ÷ 6"), ("C1", f"for correct comparable figures, eg {sa} (and {T})", "Condone incorrect units")),
          [f"Area of one face = force ÷ pressure = {Fo} ÷ {dec(p)} = {face} cm²", f"Total surface area = 6 × {face} = {sa} cm²", f"{sa} is {cmpw} than {T}"], ["Using the area of one face as the total surface area", "Multiplying force by pressure", "Using 4 faces instead of 6", f"Not comparing with {T}"], figures=[{"type": "cube", "note": "Not drawn accurately"}], cw="Show that"))
    return out
U["Q08_U01"] = dict(type="mensuration and compound measures (pressure, cube surface area, show that)", method="Area of a face = force ÷ pressure; x6; compare.", profile={"face area": "integer square", "answer": "comparison"}, gen=q08, orig="Shown: face 144, surface 864 < 900")

# ---------- Q09 equation of a line from two points
def lineq(m, c): return f"y = {'' if m == 1 else ('−' if m == -1 else mn(m))}x {'+' if c > 0 else '−'} {abs(c)}"
def q09():
    out = []
    for m, c, x2 in ((-3, 2, 1), (-4, 5, 1), (-1, 4, 3)):
        y2 = m * x2 + c; assert m < 0 and c > 0 and (m, c) != (-2, 3) and abs(y2) <= 5 and c != 0
        out.append(sh("new line", f"[The line L is drawn on a coordinate grid. L crosses the y-axis at (0, {c}) and passes through the point ({x2}, {mn(y2)}).]\n\nFind an equation for L.\n\n(Total for Question 9 is 3 marks)", lineq(m, c),
          ms(("M1", f"for a correct method to find the gradient of the line, eg ({mn(y2)} − {c}) ÷ ({x2} − 0) (= {mn(m)})", f"or uses {c} as the intercept in y = mx + c, eg y = mx + {c}"), ("M1", f"for y = [{mn(m)}]x + c, c ≠ 0, where [{mn(m)}] is identifiable as their gradient", f"or for {c} − {abs(m) if m != -1 else ''}x", "or uses their gradient and a point on the line"), ("A1", f"for {lineq(m, c)} oe", "Any correct equation gets 3 marks")),
          [f"Gradient = change in y ÷ change in x = ({mn(y2)} − {c}) ÷ ({x2} − 0) = {mn(m)}", f"y-intercept = {c}", lineq(m, c)], ["Finding the gradient with the wrong sign", "Using change in x ÷ change in y", "Giving the equation without y = or without the intercept"], figures=[{"type": "line", "points": [[0, c], [x2, y2]], "label": "L"}], cw="Find"))
    return out
U["Q09_U01"] = dict(type="graphs (equation of a straight line)", method="Gradient from two points, intercept, y = mx + c.", profile={"gradient": "negative integer", "intercept": "positive integer"}, gen=q09, orig="y = −2x + 3")

# ---------- Q10 change the subject
def q10():
    out = []
    for (k, p, m), a, b in ((("k", "p", "m"), 3, 4), (("r", "q", "m"), 5, 8), (("T", "a", "m"), 4, 9)):
        wrongb = f"{b}({k} − {p}) ÷ {a}"
        ans = f"{m} = {b}({k} − {p})/{a}"
        out.append(sh("new letters and fraction", f"Make {m} the subject of\n\n{k} = {p} + ({a}{m})/{b}\n\n(Total for Question 10 is 3 marks)", ans,
          ms(("M1", f"for a correct first step, eg {k} − {p} = ({a}{m})/{b} or {b}{k} = {b}{p} + {a}{m}", "Steps must be carried out, not just intention seen"), ("M1", f"for a correct statement isolating {a}{m}, eg {b}({k} − {p}) = {a}{m} or {b}{k} − {b}{p} = {a}{m}", f"or {m}/{b} = {k}/{a} − {p}/{a}"),
             ("A1", f"for {m} = {b}({k} − {p})/{a} oe", f"Accept {b}({k} − {p})/{a} = {m}, or {m} = ({b}{k} − {b}{p})/{a}")),
          [f"Subtract {p}: {k} − {p} = ({a}{m})/{b}", f"Multiply by {b}: {b}({k} − {p}) = {a}{m}", f"Divide by {a}: {ans}"], [f"Multiplying by {b} but not multiplying {p} by {b}", f"Dividing by {a} but not multiplying by {b}", f"Inverting the fraction, giving {a}({k} − {p})/{b}"], cw="Make"))
    return out
U["Q10_U01"] = dict(type="algebra (rearranging a formula)", method="Subtract, multiply by the denominator, divide by the coefficient.", profile={"answer": "algebraic fraction"}, gen=q10, orig="m = 5(k − p)/2")

# ---------- Q11 scale and area
def q11():
    out = []
    for k, a, ctx in ((40, 125, "The floor plan of a house is drawn using a scale of 1 : {k}\nOn the plan, a living room has a floor area of {a} cm²."), (25, 96, "A plan of a school hall is drawn using a scale of 1 : {k}\nOn the plan, the stage has an area of {a} cm²."), (20, 350, "The plan of a garden is drawn using a scale of 1 : {k}\nOn the plan, the lawn has an area of {a} cm².")):
        asf = k * k; cm2 = a * asf; m2 = F(cm2, 10000); assert m2.denominator == 1 and m2 != 12
        thing = "room" if "house" in ctx else ("stage" if "hall" in ctx else "lawn")
        out.append(sh("new scale and area", ctx.format(k=k, a=a) + f"\n\nWork out the real area of the {'floor of this room' if thing == 'room' else 'real ' + thing if False else 'real ' + thing}.\nGive your answer in m²\n\n(Total for Question 11 is 3 marks)".replace("the real area of the floor of this room", "the real area of the floor of this room").replace("the real area of the real", "the real area of the"), f"{m2} m²",
          ms(("P1", f"for process of working with area scale factor, eg area SF = {k}² (= {asf}) or {a} × {k} × {k} (= {cm2})", "or for a process which uses 1 m² = 10 000 cm²"), ("P1", f"for complete process, eg {cm2} ÷ 10 000 or {dec(F(asf, 10000))} × {a}"), ("A1", "cao")),
          [f"Area scale factor = {k}² = {asf}", f"Real area = {a} × {asf} = {cm2} cm²", f"{cm2} ÷ 10 000 = {m2} m²"], [f"Multiplying the area by {k} instead of {k}²", "Dividing by 100 instead of 10 000 to change cm² to m²", f"Leaving the answer in cm² ({cm2})"], cw="Work out"))
    return out
U["Q11_U01"] = dict(type="ratio and proportion (scale on a plan, area)", method="Area scale factor = k²; convert cm² to m².", profile={"answer": "integer m²"}, gen=q11, orig="12")

# ---------- Q12 sector angle from area (reflex)
def q12():
    out = []
    for r, xt in ((F(74, 10), 252), (F(58, 10), 237), (F(91, 10), 268)):
        area = F(round(math.pi * float(r) ** 2 * xt / 360 * 10), 10); x = float(area) * 360 / (math.pi * float(r) ** 2)
        assert x > 180 and abs(x - xt) < 2 and not s3(x).endswith("0") and abs(float(s3(x)) - x) < 0.5 and x != int(x) and s3(x) != "246"
        lo, hi = int(x), int(x) + 1; un = 360 - x; ulo = int(un); 
        out.append(sh("new radius and area", f"[Diagram: a shaded sector POQ of a circle with centre O and radius {dec(r)} cm. The angle x is the reflex angle POQ at O inside the shaded sector; the unshaded part is the smaller sector.]\n\nThe area of the shaded sector is {dec(area)} cm²\n\nCalculate the size of angle x.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 12 is 2 marks)", f"{s3(x)}°",
          ms(("P1", f"for start of process to find the angle inside the sector, eg x/360 × π × {dec(r)}² = {dec(area)} or {dec(area)} ÷ (π × {dec(r)}²) × 360", f"or for an answer in the range {ulo} to {ulo + 1} for the size of the angle in the unshaded sector"), ("A1", f"for answer in the range {lo} to {hi}", "If an answer is shown in the range in working and then incorrectly rounded, award full marks")),
          [f"Area of whole circle = π × {dec(r)}² = {math.pi * float(r) ** 2:.2f} cm²", f"Fraction shaded = {dec(area)} ÷ {math.pi * float(r) ** 2:.2f} = {area and float(area) / (math.pi * float(r) ** 2):.4f}", f"x = fraction × 360 = {x:.2f}, so {s3(x)}°"], ["Giving the unshaded angle (" + f"{un:.1f}" + ") instead of the reflex angle", "Using the circumference formula or the diameter", "Using 180 instead of 360"], figures=[{"type": "sector", "radius": dec(r), "angle": "reflex x", "note": "Not drawn accurately"}], cw="Calculate"))
    return out
U["Q12_U01"] = dict(type="geometry (sector area, find the angle, reflex)", method="x/360 x pi r^2 = area; rearrange.", profile={"answer": "3 s.f., reflex angle"}, gen=q12, orig="246")

# ---------- Q13 cumulative frequency
Q13 = ((dict(N=60, h0=0, hmax=100, lq=30, med=45, uq=70, thr=85, tail=5, ctx="Maya grew 60 seedlings of the same type outside.", unit="cm", var="Height", noun="heights", what="plants", other="inside", oiqr=32, ostem="Maya also grew seedlings of the same type inside.\nThe interquartile range of the heights of these seedlings is 32 cm.", g1="the seedlings grown inside", g0="the seedlings grown outside"),),
       (dict(N=120, h0=0, hmax=250, lq=60, med=90, uq=135, thr=200, tail=11, ctx="A shop manager timed 120 customers at the checkout on Saturday. The cumulative frequency graph shows the times, in seconds, that they spent being served.", unit="seconds", var="Time", noun="times", what="customers", other="at the self-service tills", oiqr=90, ostem="The manager also timed customers at the self-service tills.\nThe interquartile range of these times is 90 seconds.", g1="the customers at the self-service tills", g0="the customers at the checkout"),),
       (dict(N=80, h0=40, hmax=200, lq=90, med=120, uq=155, thr=175, tail=10, ctx="Sam grew 80 sunflowers of the same type in his garden.", unit="cm", var="Height", noun="heights", what="sunflowers", other="in a greenhouse", oiqr=80, ostem="Sam also grew 80 sunflowers of the same type in a greenhouse.\nThe interquartile range of their heights is 80 cm.", g1="the sunflowers grown in the greenhouse", g0="the sunflowers grown in the garden"),))
def q13pts(c):
    N = c["N"]; an = {c["h0"]: 0, c["lq"]: N // 4, c["med"]: N // 2, c["uq"]: 3 * N // 4, c["thr"]: N - c["tail"], c["hmax"]: N}
    assert N % 4 == 0 and list(an.values()) == sorted(an.values())
    ks = sorted(an); hs = sorted(set(range(c["h0"], c["hmax"] + 1, 10)) | set(ks)); pts = []
    for h in hs:
        if h in an: pts.append((h, an[h])); continue
        lo = max(k for k in ks if k < h); hi = min(k for k in ks if k > h)
        pts.append((h, int(an[lo] + (an[hi] - an[lo]) * (h - lo) / (hi - lo) + 0.5)))
    assert all(pts[i][1] <= pts[i + 1][1] for i in range(len(pts) - 1))
    for q in (N // 4, N // 2, 3 * N // 4): assert sum(1 for h, v in pts if v == q) == 1
    assert sum(1 for h, v in pts if v == N - c["tail"]) == 1 and c["tail"] != 6
    return pts
def q13ctx(c):
    pts = q13pts(c); pl = ", ".join(f"({h}, {v})" for h, v in pts)
    first = c["ctx"] if "cumulative frequency graph" in c["ctx"] else c["ctx"] + f"\nThe cumulative frequency graph shows information about the {c['noun']}, in {c['unit']}, of these {c['what']}."
    return f"{first}\n\n[The cumulative frequency graph is a smooth curve through these points ({c['var'].lower()} in {c['unit']}, cumulative frequency): {pl}.]\n\n"
def q13a():
    out = []
    for (c,) in Q13:
        N, t, th = c["N"], c["tail"], c["thr"]; cf = N - t; assert F(t, N) != F(6, 80)
        out.append(sh("new graph and threshold", q13ctx(c) + f"One of the {c['what']} is chosen at random.\n\n(a) Find an estimate for the probability that this one will have a {c['var'].lower()} greater than {th} {c['unit']}.\n\n(2)", f"{t}/{N}" + (f" (= {fs(F(t, N))})" if F(t, N).numerator != t else ""),
          ms(("M1", f"for correct method using the graph at {th} {c['unit']}, eg {N} − {cf} (= {t})", f"Accept {N} − {cf + 1} (= {t - 1})"), ("A1", f"for {t}/{N} oe", f"accept {t - 1}/{N} oe", f"accept decimal ({t/N:.3f}) or percentage ({100*t/N:.1f}%)")),
          [f"Cumulative frequency at {th} is {cf}", f"Number above {th} = {N} − {cf} = {t}", f"Probability = {t}/{N}"], [f"Giving {cf}/{N}, the probability of a {c['var'].lower()} less than {th}", f"Stopping at {cf}, the number below {th}", f"Reading {cf} and not subtracting from {N}"], cw="Find"))
    return out
def q13b():
    out = []
    for (c,) in Q13:
        out.append(sh("new graph", q13ctx(c) + f"(b) Use the graph to find an estimate for the median {c['var'].lower()}.\n\n(1)", f"{c['med']} {c['unit']}", ms(("B1", f"for answer in the range {c['med'] - 1.5:g} to {c['med'] + 1.5:g}")), [f"Median is at cumulative frequency {c['N']}/2 = {c['N']//2}", f"Read across to the curve and down: {c['med']}"], ["Reading at cumulative frequency (n + 1)/2 or using the wrong value", f"Reading {c['N']//2} as the answer, not the {c['var'].lower()}"], cw="Use"))
    return out
def q13c():
    out = []
    for (c,) in Q13:
        N = c["N"]; iqr = c["uq"] - c["lq"]
        out.append(sh("new graph", q13ctx(c) + f"(c) Use the graph to find an estimate for the interquartile range of the {c['noun']}.\n\n(2)", f"{iqr} {c['unit']}",
          ms(("M1", f"for UQ = {c['uq']} or LQ = {c['lq']}", f"Allow UQ in range {c['uq'] - 1} to {c['uq'] + 1}", f"Allow LQ in range {c['lq'] - 1} to {c['lq'] + 1}", "Value(s) may be seen on the graph"), ("A1", f"for answer in the range {iqr - 1} to {iqr + 1} or ft acceptable readings from the graph")),
          [f"Lower quartile at cumulative frequency {N//4}: {c['lq']}", f"Upper quartile at cumulative frequency {3*N//4}: {c['uq']}", f"IQR = {c['uq']} − {c['lq']} = {iqr}"], ["Giving the range instead", "Reading the quartiles at the wrong cumulative frequencies", "Adding the quartiles"], cw="Use"))
    return out
def q13d():
    out = []
    for (c,) in Q13:
        iqr = c["uq"] - c["lq"]; larger = c["oiqr"] > iqr; assert c["oiqr"] != iqr and c["oiqr"] != 30
        stem_o = c['ostem']
        ans = f"The IQR for {c['g1']} ({c['oiqr']} {c['unit']}) is {'greater' if larger else 'smaller'} than the IQR for {c['g0']} ({iqr} {c['unit']}), so the {c['noun']} for {c['g1']} are {'more' if larger else 'less'} spread out (varied)"
        out.append(sh("new graph and IQR" + ("; other group more spread" if larger else "; other group less spread"), q13ctx(c) + f"{stem_o}\n\n(d) Give one comparison between the distribution of the {c['noun']} of {c['g1']} with the distribution of the {c['noun']} of {c['g0']}.\n\n(1)", ans,
          ms(("C1", "(ft) for a correct comparison of the IQRs", "The comparison must include some context (eg refers to " + c["noun"] + f" or {c['unit']})", f"eg the {c['noun']} of {c['g1']} are {'more' if larger else 'less'} varied than for {c['g0']}, or the IQR for {c['g1']} is {c['oiqr']} {c['unit']} but for {c['g0']} it is {iqr} {c['unit']}", "Ignore any additional information provided if there is no contradiction")),
          [f"IQR from the graph = {iqr} {c['unit']}", f"IQR for {c['g1']} = {c['oiqr']} {c['unit']}", "A larger IQR means more spread"], ["Comparing without mentioning the context", "Saying the larger IQR is the more consistent group", "Comparing medians when no median is given"], cw="Give"))
    return out
U["Q13_U01"] = dict(type="statistics (probability from a cumulative frequency graph)", method="Read cf at the value; subtract from total; divide.", profile={"answer": "fraction out of total"}, gen=q13a, orig="6/80")
U["Q13_U02"] = dict(type="statistics (median from a cumulative frequency graph)", method="Read at cf = n/2.", profile={"answer": "integer estimate"}, gen=q13b, orig="60")
U["Q13_U03"] = dict(type="statistics (IQR from a cumulative frequency graph)", method="UQ - LQ read at 3n/4 and n/4.", profile={"answer": "integer estimate"}, gen=q13c, orig="35")
U["Q13_U04"] = dict(type="statistics (compare spread using IQR)", method="Compare IQRs in context.", profile={"answer": "comparison in context"}, gen=q13d, orig="Outside plants more varied (35 vs 30)")

"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2023 Paper 2H (calculator), units Q01_U01 to Q12_U01. Part a."""
from common import *
import sympy as sp
P = "EDX_1MA1_2023_NOVEMBER_2H"
U = {}; SKIP = {}
SUP = {2: "²", 3: "³"}

def lin(a, b, v):
    s = ("" if a == 1 else str(a)) + v
    return s + (f" + {b}" if b > 0 else f" − {-b}" if b < 0 else "")
def poly(cs, v="x"):
    n = len(cs) - 1; parts = []
    for i, c in enumerate(cs):
        e = n - i
        if c == 0: continue
        body = (("" if abs(c) == 1 and e > 0 else str(abs(c))) + (v if e > 0 else "") + (SUP.get(e, "") if e > 1 else ""))
        parts.append(("−" if c < 0 else "+", body))
    s = ("−" if parts[0][0] == "−" else "") + parts[0][1]
    for sg, b in parts[1:]: s += f" {sg} {b}"
    return s
def gbp(x):
    x = F(x); return f"£{x.numerator}" if x.denominator == 1 else f"£{float(x):.2f}"
def rnd(x, dp=0):
    x = F(x) * 10**dp; r = int(x + F(1, 2)); return F(r, 10**dp)

# Q01(a) expand and simplify two brackets
def q01a():
    out = []
    for p, q, r, s, t, v in ((3, 4, 6, 5, 3, "y"), (5, 2, 3, 4, 2, "x"), (2, 5, 7, 6, 1, "p")):
        A = p*q + s; B = s*t - p*r; assert B < 0 and B != -1 and A != 13
        e = f"{p}({lin(q, -r, v)}) + {s}({lin(1, t, v)})"
        out.append(sh("new numbers", f"(a) Expand and simplify {e}\n\n(2)", lin(A, B, v),
          ms(("M1", f"for method to expand one bracket or collect like terms, eg {p} × {q}{v} − {p} × {r} (= {p*q}{v} − {p*r}) or {s} × {v} + {s} × {t} (= {s}{v} + {s*t}) or {p*q}{v} + {s}{v}", f"May be implied by {A}{v} or {B}"), ("A1", "oe")),
          [f"{p*q}{v} − {p*r} + {s}{v} + {s*t}", f"Collect {v} terms: {A}{v}", f"Collect numbers: {B}", lin(A, B, v)], ["Multiplying only the first term in a bracket", "Sign error with the negative term"], cw="Expand and simplify"))
    return out
U["Q01_U01"] = dict(type="algebra (expand and simplify two brackets)", method="Expand both brackets, collect like terms.", profile={"givens": "integers", "answer": "linear, negative constant"}, gen=q01a, orig="13y − 1")

# Q01(b) factorise fully
def q01b():
    out = []
    for k, m, n, v in ((4, 3, 2, "x"), (5, 2, 7, "y"), (7, 2, 3, "p")):
        assert sp.gcd(k*m, k*n) == k and sp.gcd(m, n) == 1 and k > 1 and m > 1 and (k, m, n) != (3, 2, 5)
        e = f"{k*m}{v}² + {k*n}{v}"; ans = f"{k}{v}({lin(m, n, v)})"
        out.append(sh("new expression", f"(b) Factorise fully {e}\n\n(2)", ans,
          ms(("B2", "oe"), ("(B1", f"for {k}({m*1}{v}² + {n}{v}) or {v}({k*m}{v} + {k*n}) or {k}{v}(a{v} + b) where a, b are integers)")),
          [f"Highest common factor of {k*m} and {k*n} is {k}", f"Common {v} term", ans], ["Only taking out part of the common factor", "Leaving the expression with a common factor inside the bracket"], cw="Factorise fully"))
    return out
U["Q01_U02"] = dict(type="algebra (factorise fully, common factor with letter)", method="Take out the highest common factor including the letter.", profile={"answer": "factorised form k x(ax + b)"}, gen=q01b, orig="3x(2x + 5)")

# Q01(c) change the subject
def q01c():
    out = []
    for a, b, f, g in ((3, 11, "f", "g"), (4, 9, "m", "k"), (5, 6, "t", "s")):
        pass
    for a, b, f, g in ((4, 9, "m", "k"), (5, 6, "t", "s"), (2, 13, "w", "h")):
        assert (a, b) != (3, 11)
        ans = f"{g} = ({f} − {b})/{a}"
        out.append(sh("new formula", f"(c) Make {g} the subject of the formula {f} = {a}{g} + {b}\n\n(2)", ans,
          ms(("M1", f"for correct first step to rearrange, eg {f} − {b} = {a}{g} + {b} − {b} or {f} − {b} = {a}{g} or {f}/{a} = {g} + {b}/{a} or −{a}{g} = {b} − {f}", "May be seen in different equivalent forms or answer ambiguously shown, eg g = f − b ÷ a"), ("A1", f"({f} − {b})/{a} oe")),
          [f"Subtract {b} from both sides: {f} − {b} = {a}{g}", f"Divide both sides by {a}", ans], [f"Dividing only {f} by {a}", "Adding instead of subtracting the constant"], cw="Make"))
    return out
U["Q01_U03"] = dict(type="algebra (rearranging a formula)", method="Subtract the constant, divide by the coefficient.", profile={"answer": "(f − b)/a"}, gen=q01c, orig="g = (f − 11)/3")

# Q02 percentage profit
def q02():
    out = []
    for name, ev, costs, n, pr, pct in (("Omar", "a quiz night for a school fundraiser", (("prizes", 90), ("room hire", 100), ("refreshments", 50)), 40, F(15, 2), 25),
                                         ("Leila", "a concert for a hospice", (("sound equipment", 160), ("hall", 140), ("posters", 60)), 116, F(9, 2), 45),
                                         ("Dev", "a film night for a youth club", (("the film licence", 150), ("a venue", 170), ("snacks", 100)), 84, F(13, 2), 30)):
        C = sum(c for _, c in costs); inc = n*pr; prof = inc - C; p = prof/C*100
        assert p == pct and p != 35 and inc.denominator <= 2
        lines = "\n".join(f"{gbp(c)} on {w}" for w, c in costs)
        out.append(sh("new context and numbers", f"{name} is organising {ev}.\nShe spends\n{lines}\n\n{name} sells {n} tickets.\nEach ticket costs {gbp(pr)}\n\nWork out the percentage profit {name} makes.\n\n(Total for Question 2 is 4 marks)".replace("She spends", "They spend" if False else ("He spends" if name in ("Omar", "Dev") else "She spends")).replace(f"{name} sells", f"{'He' if name in ('Omar', 'Dev') else 'She'} sells"), f"{pct}%",
          ms(("P1", f"for process to find income and outgoings, eg {dec(pr)} × {n} (= {dec(inc)}) and {' + '.join(str(c) for _, c in costs)} (= {C})"), ("P1", f"for process to find the profit, eg \"{dec(inc)}\" − \"{C}\" (= {dec(prof)}) or \"{dec(inc)}\" ÷ \"{C}\" (= {dec(inc/C)}) or \"{dec(inc)}\" ÷ \"{C}\" × 100 (= {dec(inc/C*100)})"), ("P1", f"for a full process to find percentage profit, eg (\"{dec(prof)}\" ÷ \"{C}\") × 100 or (\"{dec(inc/C)}\" − 1) × 100 or \"{dec(inc/C*100)}\" − 100"), ("A1", "cao")),
          [f"Income = {dec(pr)} × {n} = {gbp(inc)}", f"Costs = {gbp(C)}", f"Profit = {gbp(prof)}", f"Percentage profit = {dec(prof)} ÷ {C} × 100 = {pct}%"], ["Dividing the profit by the income instead of the costs", "Stopping at the profit in pounds"], cw="Work out"))
    return out
U["Q02_U01"] = dict(type="ratio and proportion (percentage profit)", method="Income minus costs, divide by costs, × 100.", profile={"givens": "money with pence", "answer": "integer percentage"}, gen=q02, orig="35")

# Q03 compound interest
def q03():
    out = []
    for who, P0, r in (("Priya", 6200, "2.9"), ("Mr Okafor", 3800, "4.6"), ("Hannah", 7500, "2.3")):
        mult = 1 + F(r)/100; y1 = P0*mult; v = P0*mult*mult; ans = rnd(v, 2)
        assert (v*100).denominator != 1 and ans != F("4811.20")
        out.append(sh("new numbers", f"{who} invests £{P0} in a savings account for 2 years.\nThe account pays compound interest at a rate of {r}% per year.\n\nCalculate how much {who} has in this savings account at the end of the 2 years.\n\n(Total for Question 3 is 2 marks)", f"£{float(ans):.2f}",
          ms(("M1", f"for a full method for one year, eg {P0} × {dec(mult, 3)} (= {dec(y1)}) oe, or for a full method for 2 years, eg {P0} × {dec(mult, 3)}²", f"Can be implied by {dec(y1)} or {dec(y1*mult - 0, 2) if False else dec(P0 + (y1 - P0)*2, 2)}"), ("A1", f"for {float(ans):.2f}", f"Accept {float(v):.3f} and {float(ans + F(1, 100)):.2f}")),
          [f"Multiplier = 1 + {r}/100 = {dec(mult, 3)}", f"After 2 years: {P0} × {dec(mult, 3)}² = {float(v):.4f}", f"£{float(ans):.2f}"], ["Using simple interest (adding the same interest twice)", "Using 1.0xx incorrectly for the percentage"], cw="Calculate"))
    return out
U["Q03_U01"] = dict(type="ratio and proportion (compound interest)", method="Multiply by the multiplier twice.", profile={"givens": "1 d.p. rate", "answer": "money, 2 d.p., rounding needed"}, gen=q03, orig="4811.20")

# Q04 linear equation unknown both sides
def q04():
    out = []
    for x, a, d, b, v in ((9, 6, 2, 10, "x"), (7, 4, 1, 13, "y"), (12, 8, 1, 20, "x")):
        c = (a + d)*x - b; assert c > 0 and (a, d, b, c) != (5, 1, 14, 52)
        eq = f"{a}{v} − {b} = {c} − {'' if d == 1 else d}{v}"
        out.append(sh("new numbers", f"Solve {eq}\n\n{v} = ......\n\n(Total for Question 4 is 3 marks)", f"{v} = {x}",
          ms(("M1", f"for one correct step to isolate {v} term or constant term on one side, eg adds {'' if d == 1 else d}{v} to both sides to get {a}{v} − {b} + {'' if d == 1 else d}{v} = {c} − {'' if d == 1 else d}{v} + {'' if d == 1 else d}{v} or adds {b} to both sides to get {a}{v} − {b} + {b} = {c} − {'' if d == 1 else d}{v} + {b} oe", f"Must be carried out, not just intention seen. Can be implied by eg {a + d}{v} − {b} = {c} or {a}{v} + {'' if d == 1 else d}{v} = {c + b} or {a + d}{v} = {b + c}"),
              ("M1", f"for both correct steps to isolate terms in {v} on one side and constant term on one side, eg {a + d}{v} = {b + c} oe"), ("A1", "cao")),
          [f"Add {'' if d == 1 else d}{v} to both sides: {a + d}{v} − {b} = {c}", f"Add {b} to both sides: {a + d}{v} = {b + c}", f"Divide by {a + d}: {v} = {x}"], ["Sign error when moving a term across", "Subtracting the variable terms instead of adding"], cw="Solve"))
    return out
U["Q04_U01"] = dict(type="algebra (solve linear equation, unknown on both sides)", method="Collect x terms, collect constants, divide.", profile={"answer": "positive integer"}, gen=q04, orig="11")

# Q05 ratio redistributed
def q05():
    out = []
    for (names, ra, rb, rc, nr, D, extra) in ((("Aiden", "Bella", "Carlos"), 5, 4, 3, (2, 5, 3), 160, "pounds"), (("Maya", "Nikhil", "Owen"), 4, 3, 5, (2, 3, 5), 90, ""), (("Rhys", "Sana", "Tess"), 5, 2, 3, (3, 5, 4), 120, "")):
        c, d, e = names; p, q, r = nr; u = F(D, rb); assert u.denominator == 1; u = int(u)
        T = (ra + rb + rc)*u; S = p + q + r; assert T % S == 0; n = T // S
        c0, e0 = ra*u, rc*u; c1, d1, e1 = p*n, q*n, r*n
        assert c1 < c0 and d1 > D and e1 > e0 and c0 - c1 == (d1 - D) + (e1 - e0) and S != ra + rb + rc
        ans = e1 - e0; assert ans != 21 and (e1 - e0) != (c0 - c1)
        out.append(sh("new names and ratios", f"{c}, {d} and {e} share some money in the ratio {ra} : {rb} : {rc}\n{d} gets £{D}\n{c} then gives some of {'his' if c in ('Aiden', 'Rhys') else 'her'} share to {d} and some of {'his' if c in ('Aiden', 'Rhys') else 'her'} share to {e}.\nThe money that {c}, {d} and {e} each have is now in the ratio {p} : {q} : {r}\n\nHow much money did {c} give to {e}?\n\n£......\n\n(Total for Question 5 is 4 marks)", f"£{ans}",
          ms(("P1", f"for process to work correctly with initial ratio, eg {D} ÷ {rb} × {ra + rb + rc} (= {T}) or {c0} + {D} + {e0} (= {T})", f"Can be implied by {c0} : {D} : {e0} or by a second ratio that totals {T}"), ("P1", f"for process to find the value of 1 part in the new ratio, eg \"{T}\" ÷ ({p} + {q} + {r}) (= {n})"), ("P1", f"for complete process to find both values for {e}, eg \"{n}\" × {r} (= {e1}) and {D} ÷ {rb} × {rc} (= {e0})"), ("A1", "cao")),
          [f"1 part = {D} ÷ {rb} = {u}, so total = {T}", f"1 new part = {T} ÷ {S} = {n}", f"{e} now has {e1}, before had {e0}", f"{e1} − {e0} = {ans}"], [f"Subtracting the wrong way round ({e0} − {e1})", f"Working out how much {c} lost instead"], cw="How much"))
    return out
U["Q05_U01"] = dict(type="ratio and proportion (redistributing a total)", method="Find total, new part value, subtract Errol's amounts.", profile={"givens": "integers", "answer": "integer money"}, gen=q05, orig="21")

# Q06 back bearing
def q06():
    out = []
    for b, x, y in ((68, "harbour H", "boat B"), (124, "lighthouse L", "ship S"), (163, "port P", "port Q")):
        a = b + 180; assert 0 < b < 180 and a != 327 and a < 360
        out.append(sh("new bearing and places", f"The bearing of {y} from {x} is {b:03d}°\n\nWork out the bearing of {x} from {y}.\n\n.......... °\n\n(Total for Question 6 is 2 marks)", f"{a}°",
          ms(("M1", f"for {b} + 180 or for 360 − (180 − {b}) or for drawing a suitable diagram with {b} in the correct position and with the bearing of {x} from {y} indicated", "Diagram can be a sketch"), ("A1", "cao")),
          [f"Back bearing = {b} + 180 = {a}"], [f"Subtracting 180 to get {b - 180 if b > 180 else 180 - b}", "Using the angle between the line and north-south without measuring clockwise"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="geometry (bearings, back bearing)", method="Add 180 to the bearing.", profile={"answer": "3-figure bearing over 180"}, gen=q06, orig="327")

# Q07 cylinder fill time
def q07():
    out = []
    for r, h, rt, thing in ((12, 38, F(36, 100), "fish tank"), (18, 45, F(73, 100), "water butt"), (25, 40, F(83, 100), "paddling pool")):
        V = math.pi*r*r*h; L = V/1000; t = L/float(rt); fr = t - int(t); R = int(t + 0.5)
        assert 0.6 < fr < 0.9 and R != 65 and abs(t - round(t)) > 0.1
        lo = math.floor(t*10)/10
        out.append(sh("new dimensions and rate", f"A {thing} is in the shape of a cylinder. It is empty.\nThe cylinder has radius {r} cm and height {h} cm.\n\nWater flows into the {thing} at a rate of {dec(rt)} litres per minute.\n\nCalculate the number of minutes it will take to completely fill the {thing}.\nGive your answer correct to the nearest minute.\n\n.......... minutes\n\n(Total for Question 7 is 4 marks)", f"{R} minutes",
          ms(("P1", f"for a full process to find the volume of the container, eg π × {r}² × {h} (= {V:.1f}…)", f"Accept {r*r*h}π"), ("P1", f"for a process to convert between cm³ and litres, eg \"{V:.1f}\" ÷ 1000 (= {L:.2f}…) or [volume] ÷ 1000 or {dec(rt)} × 1000 (= {rt*1000})", f"Accept ({fs(F(r*r*h, 1000))})π"), ("P1", f"for a process to find the time taken, eg [volume] ÷ {dec(rt)} or [volume] ÷ \"{rt*1000}\"", "[volume] can be any value they believe to be the volume that might have been incorrectly converted (or not at all)"), ("A1", f"answer in the range {lo} to {R}", "If an answer is given in the range in working and then rounded incorrectly award full marks")),
          [f"Volume = π × {r}² × {h} = {V:.1f} cm³", f"{V:.1f} cm³ = {L:.3f} litres", f"Time = {L:.3f} ÷ {dec(rt)} = {t:.2f}", f"{R} minutes"], ["Not converting between cm³ and litres", "Using the diameter as the radius or forgetting to square", "Rounding down instead of to the nearest minute"], cw="Calculate", figures=[{"type": "cylinder", "radius_cm": r, "height_cm": h}]))
    return out
U["Q07_U01"] = dict(type="mensuration (volume of cylinder, rate of flow)", method="Volume in cm³, convert to litres, divide by rate.", profile={"givens": "integers, rate 2 d.p.", "answer": "integer minutes, rounded up"}, gen=q07, orig="65")

# Q08 error interval
def q08():
    out = []
    for s, sf in (("4.7", F(47, 10)), ("0.38", F(38, 100)), ("8.2", F(82, 10))):
        half = F(5, 100) if s in ("4.7", "8.2") else F(5, 1000)
        lo, hi = sf - half, sf + half; assert lo != F("1.85")
        out.append(sh("new value", f"A number x is written correct to 2 significant figures.\nThe result is {s}\n\nComplete the error interval for x.\n\n.......... ≤ x < ..........\n\n(Total for Question 8 is 2 marks)", f"{dec(lo)} ≤ x < {dec(hi)}",
          ms(("B1", f"for {dec(lo)} in correct position"), ("B1", f"for {dec(hi)} in correct position", f"Accept {dec(hi)[:-1]}{int(dec(hi)[-1]) - 1}9̇ or {dec(hi - F(1, 10**6))}…")),
          [f"Half of the last place value: {dec(half)}", f"Lower bound {dec(sf)} − {dec(half)} = {dec(lo)}", f"Upper bound {dec(sf)} + {dec(half)} = {dec(hi)}"], ["Using ≤ at the upper bound", "Using the whole place value instead of half"], cw="Complete"))
    return out
U["Q08_U01"] = dict(type="number (error interval, 2 s.f.)", method="Subtract and add half the place value; ≤ lower, < upper.", profile={"givens": "decimal to 2 s.f.", "answer": "interval with ≤ and <"}, gen=q08, orig="1.85 ≤ x < 1.95")

# Q09 expand three brackets
def cf(k):
    return '' if k == 1 else str(k)

def sq(v):
    return f"{v}²" if v >= 0 else f"({v})²".replace('-', '−')

def q09():
    out = []
    x = sp.symbols("x")
    for a, b, c in ((5, 3, 2), (6, 1, 4), (8, 3, 2)):
        e = sp.expand((x + a)*(x - b)*(x + c)); cs = [int(e.coeff(x, k)) for k in (3, 2, 1, 0)]
        q1 = [1, a - b, -a*b]; assert cs[1] > 0 and cs[3] < 0 and all(cs) and cs != [1, 8, 1, -42]
        full = " + ".join(f"{k}" for k in ())  # unused
        ans = poly(cs)
        t1 = f"x² + {cf(c)}x − {cf(b)}x − {b*c}"
        out.append(sh("new constants", f"Expand and simplify (x + {a})(x − {b})(x + {c})\n\n(Total for Question 9 is 3 marks)", ans,
          ms(("M1", f"for a method to find the product of two linear expressions (3 out of 4 terms correct or 4 correct terms ignoring signs), eg x² − {cf(b)}x + {cf(a)}x − {a*b} or x² + {cf(c)}x − {cf(b)}x − {b*c} or x² + {cf(a)}x + {cf(c)}x + {a*c}", f"Note that eg {poly(q1)} is regarded as 3 correct terms"),
              ("M1", f"for a complete method to obtain all terms, half of which are correct (ft their first product), eg x³ + {cf(a - b)}x² − {cf(a*b)}x + {cf(c)}x² + {cf(c*(a - b))}x − {a*b*c}", "First product must be quadratic with at least 3 terms but need not be simplified or may be simplified incorrectly"), ("A1", "cao")),
          [f"(x + {a})(x − {b}) = {poly(q1)}", f"Multiply by (x + {c}): {poly(q1)} times (x + {c})", ans], ["Sign error with the negative bracket", "Missing terms when multiplying a quadratic by a bracket"], cw="Expand and simplify"))
    return out
U["Q09_U01"] = dict(type="algebra (expand three brackets)", method="Expand two brackets, then multiply by the third, collect.", profile={"givens": "integers", "answer": "cubic, negative constant"}, gen=q09, orig="x³ + 8x² + x − 42")

# Q10 tree diagram
Q10P = (("Imani", "two fitness checks", "pass", "fail", "0.78", "0.92", "0.67"), ("Tomas", "two inspections of his workshop", "pass", "fail", "0.91", "0.85", "0.58"), ("Wei", "two driving theory practice tests", "pass", "fail", "0.64", "0.97", "0.82"))
def q10ctx(nm, what, p1, p2, p3):
    return f"{nm} has to complete {what}.\n{'He' if nm in ('Tomas', 'Wei') else 'She'} can either pass or fail each one.\n\nThe probability that {'he' if nm in ('Tomas', 'Wei') else 'she'} will pass the first is {p1}\n\nIf {'he' if nm in ('Tomas', 'Wei') else 'she'} passes the first the probability {'he' if nm in ('Tomas', 'Wei') else 'she'} will pass the second is {p2}\nIf {'he' if nm in ('Tomas', 'Wei') else 'she'} fails the first the probability {'he' if nm in ('Tomas', 'Wei') else 'she'} will pass the second is {p3}\n\n"
def q10a():
    out = []
    for nm, what, _, _, p1, p2, p3 in Q10P:
        a, b, c = F(p1), F(p2), F(p3); f1, f2, f3 = 1 - a, 1 - b, 1 - c
        assert a != F("0.87") and f1 != F("0.13") and {b, c} != {F("0.94"), F("0.73")}
        vals = [dec(f1), dec(b), dec(f2), dec(c), dec(f3)]
        out.append(sh("new probabilities", q10ctx(nm, what, p1, p2, p3) + f"(a) Complete the probability tree diagram for this information.\n\n[Tree diagram. First test branches: pass (probability {p1}) and fail (probability ......). From the pass branch, second test branches: pass (probability ......) and fail (probability ......). From the fail branch, second test branches: pass (probability ......) and fail (probability ......).]\n\n(2)",
          f"fail first: {vals[0]}; pass then pass: {vals[1]}; pass then fail: {vals[2]}; fail then pass: {vals[3]}; fail then fail: {vals[4]}",
          ms(("B2", "for all values correctly placed", f"First fail {vals[0]}; after pass: {vals[1]}, {vals[2]}; after fail: {vals[3]}, {vals[4]}"), ("(B1", "for at least 2 correct values placed)")),
          [f"1 − {p1} = {vals[0]}", f"1 − {p2} = {vals[2]}", f"1 − {p3} = {vals[4]}"], ["Not making each pair of branches add to 1", "Putting the probabilities on the wrong second-test branches"], cw="Complete",
          figures=[{"type": "tree_diagram", "first": {"pass": p1, "fail": None}, "second_after_pass": {"pass": None, "fail": None}, "second_after_fail": {"pass": None, "fail": None}}]))
    return out
def q10b():
    out = []
    for nm, what, _, _, p1, p2, p3 in Q10P:
        a, b, c = F(p1), F(p2), F(p3); f1, f2, f3 = 1 - a, 1 - b, 1 - c
        pp, pf, fp, ff = a*b, a*f2, f1*c, f1*f3; ans = pp + pf + fp; assert ans == 1 - ff and ans != F("0.9649") and (ans*10000).denominator == 1 and int(ans*10000) % 10 != 0
        out.append(sh("new probabilities", q10ctx(nm, what, p1, p2, p3) + f"(b) Work out the probability that {nm} passes at least one of the tests.\n\n(3)", dec(ans, 4),
          ms(("M1", f"(ft their diagram) for one correct product, eg {p1} × {p2} (= {dec(pp, 4)}) or {p1} × {dec(f2)} (= {dec(pf, 4)}) or {dec(f1)} × {p3} (= {dec(fp, 4)}) or {dec(f1)} × {dec(f3)} (= {dec(ff, 4)})", "Allow values that are truncated or rounded as long as the intention is clear"), ("M1", f"for a full method, eg \"{dec(pp, 4)}\" + \"{dec(pf, 4)}\" + \"{dec(fp, 4)}\" or 1 − \"{dec(ff, 4)}\""), ("A1", f"for {dec(ans, 4)}, {float(ans*100):.2f}% or {int(ans*10000)}/10000")),
          [f"P(fail both) = {dec(f1)} × {dec(f3)} = {dec(ff, 4)}", f"P(at least one pass) = 1 − {dec(ff, 4)} = {dec(ans, 4)}"], ["Only finding the probability of passing both", "Adding the probabilities on the branches instead of multiplying"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="probability (complete tree diagram)", method="Each pair of branches sums to 1.", profile={"givens": "2 d.p. probabilities", "answer": "5 values"}, gen=q10a, orig="0.13, 0.94, 0.06, 0.73, 0.27")
U["Q10_U02"] = dict(type="probability (at least one, tree diagram)", method="1 minus P(fail both), or add the three routes.", profile={"givens": "2 d.p.", "answer": "4 d.p. decimal"}, gen=q10b, orig="0.9649")

# Q11 match graphs
SHAPES = {"x²": "a curve that starts at O, is shallow at first and gets steeper and steeper as x increases", "x": "a straight line through O sloping upwards", "1/x": "a curve that starts very high near the y-axis and falls, getting less steep, getting closer to the x-axis but never touching either axis", "√x": "a curve that starts at O, rises steeply at first and then gets less steep as x increases"}
def q11pts(t):
    xs = [0.5*i for i in range(1, 9)]
    f = {"x²": lambda x: x*x/4, "x": lambda x: x, "1/x": lambda x: 2/x, "√x": lambda x: 2*math.sqrt(x)}[t]
    return [[x, round(f(x), 2)] for x in xs]
def q11():
    out = []
    orig = {"x²": "D", "x": "A", "1/x": "B", "√x": "C"}
    for lay, order in ((("1/x", "x²", "x", "√x"), ("x²", "x", "1/x", "√x")), (("√x", "x", "x²", "1/x"), ("x", "√x", "1/x", "x²")), (("x²", "√x", "1/x", "x"), ("1/x", "x", "√x", "x²"))):
        m = {t: "ABCD"[i] for i, t in enumerate(lay)}; assert m["x²"] != "D" and m["x"] != "A" and m["1/x"] != "B" and m["√x"] != "C" and len(set(m.values())) == 4
        desc = "\n".join(f"Graph {'ABCD'[i]}: {SHAPES[t]}." for i, t in enumerate(lay))
        tbl = "Type of proportionality | Graph\n" + "\n".join(f"y ∝ {'1/x' if t == '1/x' else t} | " for t in order)
        ans = ", ".join(f"y ∝ {t}: {m[t]}" for t in order)
        out.append(sh("new arrangement of graphs", f"[Four sketch graphs of y against x, each drawn for x ≥ 0 with axes meeting at O.]\n{desc}\n\nThe graphs of y against x represent four different types of proportionality.\n\nMatch each type of proportionality in the table to the correct graph.\n\n{tbl}\n\n(Total for Question 11 is 2 marks)", ans,
          ms(("B2", "for all correct", ans), ("(B1", "for at least 2 correct)")),
          [f"y ∝ x is the straight line through O: Graph {m['x']}", f"y ∝ x² gets steeper: Graph {m['x²']}", f"y ∝ √x rises then flattens: Graph {m['√x']}", f"y ∝ 1/x falls and never reaches the axes: Graph {m['1/x']}"], ["Confusing the graphs of y ∝ √x and y ∝ x²", "Not recognising the reciprocal graph"], cw="Match",
          figures=[{"type": "four_sketch_graphs", "graphs": {"ABCD"[i]: {"relation": t, "points": q11pts(t)} for i, t in enumerate(lay)}}]))
    assert len({o["answer"] for o in out}) == 3
    return out
U["Q11_U01"] = dict(type="algebra (graphs of proportionality)", method="Recognise y ∝ x, x², 1/x, √x graph shapes.", profile={"answer": "4 letters"}, gen=q11, orig="x²: D, x: A, 1/x: B, √x: C")

# Q12 distance between midpoints
def q12():
    out = []
    for nm, (A, B, C) in (("A", ((5, 14), (-3, 22), (13, 26))), ("B", ((12, 5), (-6, 11), (4, 23))), ("C", ((3, 18), (-7, 6), (15, 24)))):
        M = (F(A[0] + B[0], 2), F(A[1] + B[1], 2)); N = (F(B[0] + C[0], 2), F(B[1] + C[1], 2))
        assert M[0].denominator == 1 and M[1].denominator == 1 and N[0].denominator == 1 and N[1].denominator == 1
        dx, dy = N[0] - M[0], N[1] - M[1]; d2 = dx*dx + dy*dy; v = math.sqrt(d2); r1 = round(v, 1); hi = math.ceil(v*100)/100
        assert v != int(v) and 0 <= v - r1 < 0.05 and r1 != 6.4 and B[0] < 0
        f = lambda p: f"({p[0]}, {p[1]})".replace("-", "−")
        out.append(sh("new coordinates", f"A is the point with coordinates {f(A)}\nB is the point with coordinates {f(B)}\nC is the point with coordinates {f(C)}\n\nM is the midpoint of AB.\nN is the midpoint of BC.\n\nWork out the distance between M and N.\nGive your answer correct to 1 decimal place.\n\n..........\n\n(Total for Question 12 is 3 marks)", dec(r1, 1),
          ms(("P1", f"for a suitable start to the process, eg M = (({A[0]} + {B[0]})/2, ({A[1]} + {B[1]})/2) (= {f((int(M[0]), int(M[1])))}) or N = (({B[0]} + {C[0]})/2, ({B[1]} + {C[1]})/2) (= {f((int(N[0]), int(N[1])))})", "Condone missing brackets on coordinates. Ignore units throughout"),
              ("P1", f"(dep on P1) for a correct first step using Pythagoras, eg (\"{str(N[0]).replace('-', '−')}\" − \"{str(M[0]).replace('-', '−')}\")² + (\"{str(N[1]).replace('-', '−')}\" − \"{str(M[1]).replace('-', '−')}\")² (= {d2})"), ("A1", f"for answer in the range {dec(r1, 1)} to {dec(hi, 2)}", "If an answer is given in the range in working and then rounded incorrectly award full marks")),
          [f"M = {f((int(M[0]), int(M[1])))}, N = {f((int(N[0]), int(N[1])))}", f"MN² = {sq(dx)} + {sq(dy)} = {d2}", f"MN = √{d2} = {v:.3f}, so {dec(r1, 1)}"], ["Stopping after finding the midpoints", "Averaging the wrong coordinates (using A and C)", "Finding the gradient or midpoint of MN instead of its length"], cw="Work out", figures=[{"type": "points", "A": list(A), "B": list(B), "C": list(C)}]))
    return out
U["Q12_U01"] = dict(type="geometry (midpoints and distance)", method="Find both midpoints, Pythagoras, round.", profile={"givens": "integer coordinates with a negative", "answer": "1 d.p., rounding needed"}, gen=q12, orig="6.4")

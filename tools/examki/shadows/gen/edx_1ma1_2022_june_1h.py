"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2022 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2022_JUNE_1H"
U = {}
x, y = sp.symbols('x y')
SKIP = {"Q14_U02": "1-mark recall: the area under a speed-time graph is the distance travelled."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def es(e):
    s = str(sp.expand(e)).replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def neg(v): return str(v).replace('-', '−')
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(k): return ''.join('⁻' if c == '-' else SUP[int(c)] for c in str(k))
def pf(N): return " × ".join(str(p) for p in sp.factorint(N) for _ in range(sp.factorint(N)[p]))
def mixed(v):
    w = v.numerator // v.denominator; r = v - w
    return f"{w} {r.numerator}/{r.denominator}" if r else str(w)

# Q01 linear inequality
def q01():
    out = []
    for a, b, c in [(4, 9, 37), (6, -13, 11), (9, -14, 40)]:
        v = F(c - b, a); assert v.denominator == 1 and v != 5
        out.append(sh("new inequality", f"Solve {a}x {'+' if b > 0 else '−'} {abs(b)} < {c}" + tot(1, 2), f"x < {v}",
          ms(("M1", f"for {'subtracting' if b > 0 else 'adding'} {abs(b)} on both sides or showing {v} as the critical value"), ("A1", "cao")),
          [f"{a}x < {c - b}", f"x < {v}"], ["Changing the inequality to =", f"{'Adding' if b > 0 else 'Subtracting'} {abs(b)} instead"], cw="Solve"))
    return out
U["Q01_U01"] = dict(type="algebra (linear inequality)", method="Inverse operations on both sides.", profile={"answer": "x < integer"}, gen=q01, orig="x < 5")

# Q02 prime factors
def q02():
    out = []
    for N in [172, 222, 188]:
        out.append(sh("new number", f"Write {N} as a product of its prime factors." + tot(2, 2), pf(N),
          ms(("M1", "for a complete method, eg factor tree or repeated division with no more than one error"), ("A1", f"for {pf(N)} oe")), [f"{N} = {pf(N)}"], ["Leaving a non-prime factor", "Listing the factors with commas"], cw="Write"))
    return out
U["Q02_U01"] = dict(type="maths calculation (prime factors)", method="Divide by primes.", profile={"answer": "product of primes"}, gen=q02, orig="2 × 2 × 31")

# Q03 ratio, fractions, percentages
def q03():
    out = []
    for T, (p, q), fe, pdz in [(180, (2, 7), F(1, 5), 30), (240, (5, 7), F(3, 10), 15), (200, (2, 3), F(1, 4), 35)]:
        cars = T * p // (p + q); e = cars * fe; d = cars * pdz // 100; pet = cars - e - d; assert pet.denominator == 1 and pet != 30
        out.append(sh("new numbers", f"A delivery company has a total of {T} cars and vans.\nthe number of cars : the number of vans = {p} : {q}\n\nEach car and each van uses electricity or diesel or petrol.\n{fs(fe)} of the cars use electricity.\n{pdz}% of the cars use diesel.\nThe rest of the cars use petrol.\n\nWork out the number of cars that use petrol.\nYou must show all your working." + tot(3, 5), str(pet),
          ms(("P1", f"for {T} ÷ ({p} + {q}) (= {T//(p+q)})"), ("P1", f"for \"{T//(p+q)}\" × {p} (= {cars})"), ("P1", f"for a correct step using {cars}, eg {cars} × {fs(fe)} (= {e}) or {cars} × {pdz}/100 (= {d})"), ("P1", f"for a complete process, eg {cars} − {e} − {d}"), ("A1", "cao", "No marks for a correct answer with no working")),
          [f"Cars = {T} ÷ {p+q} × {p} = {cars}", f"Electric = {e}, diesel = {d}", f"Petrol = {cars} − {e} − {d} = {pet}"], ["Using vans instead of cars", f"Using {p}/{q} as the fraction of cars"], cw="Work out"))
    return out
U["Q03_U01"] = dict(type="maths calculation (ratio, fractions and percentages)", method="Share in the ratio, take the fraction and percentage away.", profile={"answer": "integer"}, gen=q03, orig="30")

# Q04 standard form
def q04a():
    out = []
    for m, e, v in [("2.07", -4, "0.000207"), ("5.9", -2, "0.059"), ("8.04", -3, "0.00804")]:
        out.append(sh("new number", f"(a) Write {m} × 10{sup(e)} as an ordinary number.\n\n(1)", v, ms(("B1", "cao")), [f"Move the digits {-e} places to the right"], ["Making it bigger", "Wrong number of zeros"], cw="Write"))
    return out
def q04b():
    out = []
    for n, v in [("52 700", "5.27 × 10⁴"), ("9 100 000", "9.1 × 10⁶"), ("306 000", "3.06 × 10⁵")]:
        out.append(sh("new number", f"(b) Write {n} in standard form.\n\n(1)", v, ms(("B1", "cao")), [f"{n} = {v}"], ["Mantissa not between 1 and 10", "Wrong power"], cw="Write"))
    return out
def q04c():
    out = []
    for (a, ea), (b, eb) in [((5, 4), (7, -6)), ((9, -3), (6, 7)), ((F(5, 2), 6), (4, -2))]:
        v = F(a) * b; e = ea + eb
        while v >= 10: v /= 10; e += 1
        ans = f"{dec(v)} × 10{sup(e)}"
        out.append(sh("new numbers", f"(c) Work out ({dec(a)} × 10{sup(ea)}) × ({b} × 10{sup(eb)})\nGive your answer in standard form.\n\n(2)", ans,
          ms(("M1", f"for {dec(a)} × {b} × 10{sup(ea)}{'⁺' if eb >= 0 else ''}{sup(eb)} or {dec(F(a)*b)} × 10{sup(ea+eb)}"), ("A1", "cao")), [f"{dec(a)} × {b} = {dec(F(a)*b)}", f"10{sup(ea)} × 10{sup(eb)} = 10{sup(ea+eb)}", ans], ["Multiplying the powers", "Not adjusting to standard form"], cw="Work out"))
    return out
U["Q04_U01"] = dict(type="maths calculation (standard form)", method="Negative power: move right.", profile={"answer": "decimal"}, gen=q04a, orig="0.00163")
U["Q04_U02"] = dict(type="maths calculation (standard form)", method="Mantissa 1 to 10.", profile={"answer": "standard form"}, gen=q04b, orig="4.38 × 10⁵")
U["Q04_U03"] = dict(type="maths calculation (standard form multiplication)", method="Multiply numbers, add powers, adjust.", profile={"answer": "standard form"}, gen=q04c, orig="2.4 × 10⁻¹")

# Q05 polygon angles
def q05():
    out = []
    nm = {4: "square", 5: "regular pentagon", 6: "regular hexagon", 8: "regular octagon"}
    for a, b in [(4, 6), (8, 4), (5, 4)]:
        ia, ib = 180 * (a - 2) // a, 180 * (b - 2) // b; xv = 360 - ia - ib; assert xv != 132
        out.append(sh("new polygons", f"Here is a {nm[a]} and a {nm[b]}.\nThey share one side. At one end of the shared side, the angle marked x is the angle between the other sides of the two shapes, outside both shapes.\n\nWork out the size of the angle marked x.\nYou must show all your working." + tot(5, 3), f"{xv}°",
          ms(("M1", f"for an exterior or interior angle, eg 360 ÷ {a} (= {360//a}) or interior {ia} or {ib}"), ("M1", f"for a complete method, eg 360 − {ia} − {ib}"), ("A1", "cao", "Answer only gets no marks")),
          [f"Interior angle of {nm[a]} = {ia}°", f"Interior angle of {nm[b]} = {ib}°", f"x = 360 − {ia} − {ib} = {xv}°"], ["Using exterior angles in place of interior", "Subtracting from 180"],
          figures=[{"type": "geometry_diagram", "description": f"{nm[a]} and {nm[b]} sharing an edge; angle x at a shared vertex outside both"}], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="geometry (angles in polygons)", method="Interior angles, angles round a point.", profile={"answer": "angle"}, gen=q05, orig="132°")

# Q06 quadratic graph
Q06 = [((1, -2, -1), list(range(-1, 4))), ((1, -5, 3), list(range(0, 6))), ((1, 2, -2), list(range(-4, 3)))]
def q06_d(i):
    (a, b, c), xs = Q06[i]; e = a * x**2 + b * x + c; return e, xs, [int(e.subs(x, v)) for v in xs]
def q06a():
    out = []
    for i in range(3):
        e, xs, ys = q06_d(i); show = {1, 2} if len(xs) > 5 else {1}; tb = [str(ys[j]) if j in show else "" for j in range(len(xs))]
        miss = [neg(ys[j]) for j in range(len(xs)) if j not in show]
        out.append(sh("new quadratic", f"(a) Complete the table of values for y = {es(e)}\n\n| x | " + " | ".join(neg(v) for v in xs) + " |\n| y | " + " | ".join(neg(t) for t in tb) + " |\n\n(2)", ", ".join(miss),
          ms(("B2", "for all values correct"), ("B1", "for 2 or 3 correct values")), ["Substitute each x"], ["Squaring negatives wrongly", "Sign errors"], cw="Complete"))
    return out
def q06b():
    out = []
    for i in range(3):
        e, xs, ys = q06_d(i)
        out.append(sh("new quadratic", f"(b) On the grid, draw the graph of y = {es(e)} for values of x from {neg(xs[0])} to {xs[-1]}\n\n(2)", "Smooth curve through " + ", ".join(f"({neg(a)}, {neg(b)})" for a, b in zip(xs, ys)),
          ms(("B2", "for a fully correct graph"), ("B1", "ft for plotting at least 5 points correctly")), ["Plot the points", "Join with a smooth curve"], ["Straight line segments", "Flat bottom"], figures=[{"type": "blank_grid"}], cw="Draw"))
    return out
def q06c():
    out = []
    for i in range(3):
        e, xs, ys = q06_d(i); r = sorted(float(v) for v in sp.solve(e, x))
        rg = lambda v: f"{neg(round(v - 0.1, 1))} to {neg(round(v + 0.1, 1))}"
        out.append(sh("new quadratic", f"The graph of y = {es(e)} has been drawn.\n\n(c) Using your graph, find estimates for the solutions of the equation {es(e)} = 0\n\n(2)", f"{neg(round(r[0], 1))} and {neg(round(r[1], 1))} (accept {rg(r[0])} and {rg(r[1])})",
          ms(("M1", "for marking the intercepts with the x-axis or one correct solution"), ("A1", f"for answers in the ranges {rg(r[0])} and {rg(r[1])}")), ["Solutions are where the curve crosses the x-axis", f"About {round(r[0],1)} and {round(r[1],1)}"], ["Reading the y-intercept", "Only one solution"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="algebra (quadratic table)", method="Substitute.", profile={"answer": "integers"}, gen=q06a, orig="5, −1, 1, 5")
U["Q06_U02"] = dict(type="algebra (quadratic graph)", method="Plot and join.", profile={"answer": "graph"}, gen=q06b, orig="graph")
U["Q06_U03"] = dict(type="algebra (roots from a graph)", method="x-intercepts.", profile={"answer": "two ranges"}, gen=q06c, orig="0.4 and 2.6")

# Q07 density of cubes
def q07():
    out = []
    for (sa, ma), (sb, mb) in [((2, 40), (5, 250)), ((2, 24), (3, 108)), ((4, 448), (5, 500))]:
        da, db = F(ma, sa**3), F(mb, sb**3); r = da / db; ans = f"{r.numerator} : {r.denominator}"; assert ans != "3 : 2"
        out.append(sh("new cubes", f"Here are two cubes, A and B.\nCube A has edges of length {sa} cm and a mass of {ma} g.\nCube B has edges of length {sb} cm and a mass of {mb} g.\n\nWork out\nthe density of cube A : the density of cube B\nGive your answer in the form a : b, where a and b are integers." + tot(7, 3), ans,
          ms(("P1", f"for a volume, eg {sa}³ (= {sa**3}) or {sb}³ (= {sb**3})"), ("P1", f"for density A = {ma} ÷ {sa**3} (= {fs(da)}) or density B = {mb} ÷ {sb**3} (= {fs(db)})"), ("A1", f"for {ans} oe")),
          [f"Densities: {ma}/{sa**3} = {fs(da)}, {mb}/{sb**3} = {fs(db)}", f"Ratio {fs(da)} : {fs(db)} = {ans}"], ["Using area instead of volume", "Mass ratio only"], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="maths calculation (density and ratio)", method="Volumes, densities, simplify the ratio.", profile={"answer": "ratio"}, gen=q07, orig="3 : 2")

# Q08 grouped mean
def q08():
    out = []
    for ctx, v, w, fr in [("rainfall, in mm, each day for 40 days", "r", 10, [12, 14, 8, 4, 2]), ("time, in minutes, 50 customers waited", "t", 4, [6, 15, 17, 8, 4]), ("length, in cm, of 20 fish", "l", 20, [3, 7, 5, 4, 1])]:
        N = sum(fr); mid = [w * j + F(w, 2) for j in range(len(fr))]; S = sum(m * f for m, f in zip(mid, fr)); mean = S / N; assert terminates(mean) and mean != 19
        rows = "\n".join(f"| {w*j} ≤ {v} < {w*(j+1)} | {f} |" for j, f in enumerate(fr))
        out.append(sh("new table", f"The table shows the {ctx}.\n\n| Class | Frequency |\n{rows}\n\nWork out an estimate for the mean.\n\n" + tot(8, 3).strip(), dec(mean),
          ms(("M1", "for 5 products fx with x within the intervals (including ends)"), ("M1", f"for Σfx ÷ {N}, eg ({' + '.join(f'{dec(m)}×{f}' for m, f in zip(mid, fr))}) ÷ {N}"), ("A1", "cao")),
          ["Midpoints " + ", ".join(dec(m) for m in mid), f"Σfx = {dec(S)}", f"Mean = {dec(S)} ÷ {N} = {dec(mean)}"], ["Dividing by 5 classes", "Using the class width"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="statistics (mean from grouped data)", method="Midpoint × frequency, add, divide by total.", profile={"answer": "number"}, gen=q08, orig="19")

# Q09 surface area
def q09():
    out = []
    for (l, w, h), c in [((8, 5, 4), 3), ((10, 6, 3), 5), ((9, 7, 2), 6)]:
        sa = 2 * (l * w + l * h + w * h) + 4 * c * c; assert sa != 278
        out.append(sh("new solid", f"A cube is placed on top of a cuboid to form a solid.\nThe cube has edges of length {c} cm.\nThe cuboid has dimensions {l} cm by {w} cm by {h} cm and the cube sits on its {l} cm by {w} cm face.\n\nWork out the total surface area of the solid.\n\n____ cm²" + tot(9, 3), str(sa),
          ms(("P1", f"for at least 3 areas from {l}×{w} (= {l*w}), {l}×{h} (= {l*h}), {w}×{h} (= {w*h}), {c}×{c} (= {c*c})"), ("P1", f"for a complete process, eg cuboid {2*(l*w+l*h+w*h)} + 4 × {c*c}"), ("A1", "cao")),
          [f"Cuboid surface area = {2*(l*w+l*h+w*h)}", f"The cube's base hides {c*c} of the cuboid top but the cube's top adds {c*c} back", f"Add the 4 side faces of the cube: {4*c*c}", f"Total = {sa} cm²"], ["Adding both whole surface areas", "Subtracting the hidden face twice"],
          figures=[{"type": "solid_diagram", "description": "cube on top of a cuboid"}], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="geometry (surface area of composite solids)", method="Add exposed faces only.", profile={"answer": "integer"}, gen=q09, orig="278")

# Q10 cumulative frequency
Q10 = [("time, in minutes, 80 people spent in a shop", 20, [6, 14, 22, 20, 12, 6], 50, ""), ("mass, in kg, of 100 parcels", 4, [8, 17, 30, 25, 12, 8], 10, ""), ("distance, in km, 120 people travel to work", 5, [10, 25, 35, 30, 12, 8], 17, "")]
def q10_d(i):
    ctx, w, fr, X, _ = Q10[i]; cf = [sum(fr[:k + 1]) for k in range(len(fr))]; N = cf[-1]
    def inv(c):
        j = next(k for k in range(len(cf)) if cf[k] >= c); lo = cf[j - 1] if j else 0
        return w * j + F(c - lo, fr[j]) * w
    def at(v):
        j = int(v // w); lo = cf[j - 1] if j else 0; return lo + F(v - w * j, w) * fr[j]
    rows = "\n".join(f"| {w*j} ≤ x < {w*(j+1)} | {f} |" for j, f in enumerate(fr))
    return ctx, w, fr, X, cf, N, inv, at, f"The table shows information about the {ctx}.\n\n| Class | Frequency |\n{rows}\n\n"
def q10a():
    out = []
    for i in range(3):
        ctx, w, fr, X, cf, N, inv, at, s = q10_d(i)
        out.append(sh("new table", s + "(a) Complete the cumulative frequency table.\n\n(1)", ", ".join(map(str, cf)), ms(("B1", "cao")), ["Keep a running total"], ["Writing the frequencies again"], cw="Complete"))
    return out
def q10b():
    out = []
    for i in range(3):
        ctx, w, fr, X, cf, N, inv, at, s = q10_d(i); pts = ", ".join(f"({w*(j+1)}, {c})" for j, c in enumerate(cf))
        out.append(sh("new table", s + "Cumulative frequencies: " + ", ".join(map(str, cf)) + "\n\n(b) On the grid, draw a cumulative frequency graph for this information.\n\n(2)", f"Points at {pts}, joined by a curve or line segments",
          ms(("M1", "for 5 or 6 points plotted correctly"), ("A1", "for a fully correct graph"), ("SC B1", "for points plotted consistently within each interval")), ["Plot at the upper class boundaries", "Join smoothly"], ["Plotting at midpoints"], figures=[{"type": "blank_grid"}], cw="Draw"))
    return out
def q10c():
    out = []
    for i in range(3):
        ctx, w, fr, X, cf, N, inv, at, s = q10_d(i); v = at(X); lo, hi = math.floor(v - 2), math.ceil(v + 2)
        out.append(sh("new table", s + "Cumulative frequencies: " + ", ".join(map(str, cf)) + f"\n\n(c) Use your graph to find an estimate for the number with a value less than {X}\n\n(1)", f"{float(v):.0f} (accept {lo} to {hi})",
          ms(("B1", f"for an answer in the range {lo} to {hi} or ft their graph")), [f"Go up from {X} to the curve and across: about {float(v):.0f}"], ["Reading the frequency not the cumulative frequency"], cw="Find"))
    return out
def q10d():
    out = []
    for i in range(3):
        ctx, w, fr, X, cf, N, inv, at, s = q10_d(i); iqr = inv(F(3 * N, 4)) - inv(F(N, 4)); tol = max(2, w / 5)
        out.append(sh("new table", s + "Cumulative frequencies: " + ", ".join(map(str, cf)) + "\n\n(d) Use your graph to find an estimate for the interquartile range.\n\n(2)", f"{float(iqr):.1f} (accept {float(iqr)-tol:.1f} to {float(iqr)+tol:.1f})",
          ms(("M1", f"for the difference between readings at cumulative frequency {fs(F(N,4))} and {fs(F(3*N,4))}"), ("A1", f"for an answer in the range {float(iqr)-tol:.1f} to {float(iqr)+tol:.1f}")),
          [f"LQ at {fs(F(N,4))}: about {float(inv(F(N,4))):.1f}", f"UQ at {fs(F(3*N,4))}: about {float(inv(F(3*N,4))):.1f}", f"IQR ≈ {float(iqr):.1f}"], ["Using 25 and 75 when the total is not 100", "UQ only"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="statistics (cumulative frequency table)", method="Running total.", profile={"answer": "list"}, gen=q10a, orig="10, 25, 50, 80, 85, 100")
U["Q10_U02"] = dict(type="statistics (cumulative frequency graph)", method="Plot at upper bounds.", profile={"answer": "graph"}, gen=q10b, orig="graph")
U["Q10_U03"] = dict(type="statistics (reading a cumulative frequency graph)", method="Read up and across.", profile={"answer": "range"}, gen=q10c, orig="35 to 39")
U["Q10_U04"] = dict(type="statistics (IQR from cumulative frequency)", method="UQ − LQ at N/4 and 3N/4.", profile={"answer": "range"}, gen=q10d, orig="85 to 93")

# Q11 ratio and probability
def q11():
    out = []
    for (a, b), pr, (fa, fb, fc), nm in [((5, 3), F(5, 12), ("mint", "toffee", "fudge"), "Aisha"), ((10, 7), F(2, 7), ("red", "blue", "green"), "Ben"), ((4, 9), F(1, 5), ("plain", "salted", "spicy"), "Cleo")]:
        T = a / pr; xv = T - a - b; assert xv.denominator == 1 and xv > 0 and xv != 8
        out.append(sh("new ratio and probability", f"{nm} has some sweets in a bag.\nThe sweets are {fa}, {fb} or {fc}.\n\nIn the bag\nnumber of {fa} : number of {fb} : number of {fc} = {a} : {b} : x\n\n{nm} takes at random a sweet from the bag.\nThe probability that it is {fa} is {fs(pr)}\n\nWork out the value of x." + tot(11, 3), str(xv),
          ms(("P1", f"for {a}/({a} + {b} + x) or {fs(pr)} = {a}/{T}, or states the total is {T}"), ("P1", f"for a correct equation without fractions, eg {a + b} + x = {T}"), ("A1", "cao")),
          [f"{a}/({a+b} + x) = {fs(pr)}", f"Total parts = {T}", f"x = {T} − {a+b} = {xv}"], [f"Using {pr.denominator} as the total", "Adding the wrong parts"], cw="Work out"))
    return out
U["Q11_U01"] = dict(type="probability (ratio and probability)", method="Fraction of the total parts.", profile={"answer": "integer"}, gen=q11, orig="8")

# Q12 recurring decimal
def q12():
    out = []
    for a, bc in [(2, 35), (4, 18), (3, 62)]:
        v = F(a * 100 + bc - a, 990); s = f"0.{a}{bc}{bc}{bc}..."; assert v != F(58, 495)
        out.append(sh("new decimal", f"Express {s} (the digits {bc} recur) as a fraction.\nYou must show all your working." + tot(12, 3), fs(v),
          ms(("M1", f"for x = {s} and 10x = {a}.{bc}{bc}... or 1000x = {a}{bc}.{bc}{bc}..."), ("M1", f"(dep) for a method that gives a terminating difference, eg 1000x − 10x = {a}{bc}.{bc}... − {a}.{bc}... (= {a*100+bc-a})"), ("A1", f"for {a*100+bc-a}/990 or {fs(v)}")),
          [f"10x = {a}.{bc}{bc}...", f"1000x = {a}{bc}.{bc}{bc}...", f"990x = {a*100+bc-a}", f"x = {a*100+bc-a}/990" + ("" if v.denominator == 990 else f" = {fs(v)}")], ["100x − x (does not cancel)", "Not simplifying correctly"], cw="Express"))
    return out
U["Q12_U01"] = dict(type="maths calculation (recurring decimals)", method="Two multiples whose recurring parts line up, subtract.", profile={"answer": "fraction"}, gen=q12, orig="116/990")

# Q13 similar shapes on Pythagoras sides
def q13():
    out = []
    for shape, form, k in [("quarter circles, each with radius equal to the side of the triangle it is drawn on", "(1/4)πs²", "(1/4)π"), ("equilateral triangles, each with side equal to the side of the triangle it is drawn on", "(√3/4)s²", "(√3/4)"), ("regular hexagons, each with side equal to the side of the triangle it is drawn on", "(3√3/2)s²", "(3√3/2)")]:
        out.append(sh("new shapes", f"A right-angled triangle has sides a, b and c, where a is the hypotenuse.\nRegions A, B and C are {shape}: A on side a, B on side b and C on side c.\n\nShow that\narea of region A = area of region B + area of region C" + tot(13, 3), f"area = {k} × side²; a² = b² + c² so {k}a² = {k}b² + {k}c²",
          ms(("M1", "for use of Pythagoras, eg a² = b² + c²"), ("M1", f"for correct expressions for the areas of at least 2 regions, eg {form.replace('s', 'a')}, {form.replace('s', 'b')}"), ("C1", f"for a fully correct chain of reasoning, eg multiply a² = b² + c² by {k}")),
          [f"Area of each region = {form} with s the side", "Pythagoras: a² = b² + c²", f"Multiply by {k}: area A = area B + area C"], ["Using a numerical example only", "Forgetting the constant factor"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="maths proof (Pythagoras with similar shapes)", method="Area = constant × side²; multiply Pythagoras by the constant.", profile={"answer": "proof"}, gen=q13, orig="proof (semicircles)")

# Q14 gradient of a curve
def q14():
    out = []
    for f, df, t0, lab in [(lambda t: 4 * t - 0.3 * t * t, lambda t: 4 - 0.6 * t, 2, "4t − 0.3t²"), (lambda t: 0.25 * t * t + 1, lambda t: 0.5 * t, 3, "0.25t² + 1"), (lambda t: 9 - 0.36 * (t - 5) ** 2, lambda t: -0.72 * (t - 5), 2, "9 − 0.36(t − 5)²")]:
        g = df(t0); tol = max(0.2, 0.15 * g); pts = [[t, round(f(t), 2)] for t in range(0, 7)]
        out.append(sh("new graph", f"Here is a speed-time graph. It passes through " + ", ".join(f"({p[0]}, {p[1]:g})" for p in pts) + f".\n\n(a) Work out an estimate of the gradient of the graph at t = {t0}\n\n(3)", f"{g:.2g} (accept {g-tol:.2f} to {g+tol:.2f})",
          ms(("M1", f"for drawing a tangent at t = {t0}"), ("M1", "for a complete method to find the gradient: change in y ÷ change in x on the tangent"), ("A1", f"for an answer in the range {g-tol:.2f} to {g+tol:.2f}")),
          [f"Draw the tangent at t = {t0}", "Choose two points far apart on it", f"Gradient ≈ {g:.2g}"], ["Using a chord from the origin", "Speed ÷ time at the point"], figures=[{"type": "curve_graph", "x_label": "Time (t seconds)", "y_label": "Speed (m/s)", "points": pts, "smooth": True}], cw="Work out"))
    return out
U["Q14_U01"] = dict(type="algebra (gradient of a curve)", method="Tangent, then rise over run.", profile={"answer": "range"}, gen=q14, orig="0.9")

# Q15 vectors
def vt(a, b, p="a", q="b"):
    s = (co(a) if a not in (1, -1) else ("" if a == 1 else "−")) + p
    s = s.replace("−", "−") if a > 0 else ("−" + co(-a) + p if a != -1 else "−" + p)
    s += f" {'+' if b > 0 else '−'} {co(abs(b))}{q}"
    return s
def q15a():
    out = []
    for (a1, b1), k in [((2, 5), 4), ((4, -3), 3), ((1, 6), 6)]:
        out.append(sh("new vectors", f"A, B and C are three points such that\nAB = {vt(a1, b1)}\nAC = {vt(k*a1, k*b1)}\n\n(a) Prove that A, B and C lie on a straight line.\n\n(2)", f"AC = {k}AB, so AB and AC are parallel and share the point A",
          ms(("M1", f"for AC = {k}({vt(a1, b1)})"), ("C1", f"for AC = {k}AB and a correct reason, eg parallel with a common point A")), [f"AC = {k}({vt(a1, b1)}) = {k}AB", "Parallel and both start at A, so collinear"], ["Not giving the common point", "Only saying 'they are multiples'"], cw="Prove"))
    return out
def q15b():
    out = []
    for (a1, b1), k in [((2, 4), F(-5, 2)), ((4, -2), F(-9, 2)), ((3, 2), F(-4))]:
        r = 1 + k; ratio = abs(r); ans = f"{ratio.numerator} : {ratio.denominator}"; assert ans != "5 : 2"
        out.append(sh("new vectors", f"D, E and F are three points on a straight line such that\nDE = {vt(a1, b1, 'e', 'f')}\nEF = {vt(k*a1, k*b1, 'e', 'f')}\n\n(b) Find the ratio\nlength of DF : length of DE\n\n(3)", ans,
          ms(("P1", f"for DF = DE + EF or EF = {dec(k)}DE"), ("P1", f"for DF = {dec(r)}DE"), ("A1", f"{ans} oe")), [f"EF = {dec(k)}DE", f"DF = DE + EF = {dec(r)}DE", f"Lengths: DF : DE = {ans}"], ["Keeping the negative sign in the ratio", "Giving DE : DF"], cw="Find"))
    return out
U["Q15_U01"] = dict(type="geometry (vector proof of collinearity)", method="Show one vector is a multiple of the other with a common point.", profile={"answer": "proof"}, gen=q15a, orig="AC = 5AB")
U["Q15_U02"] = dict(type="geometry (vectors and ratio)", method="Express DF as a multiple of DE.", profile={"answer": "ratio"}, gen=q15b, orig="5 : 2")

# Q16 probability equation
def q16():
    out = []
    for pt, po in [("0.6", "0.44"), ("0.8", "0.26"), ("0.7", "0.46")]:
        a, o = F(pt), F(po); p = (a - o) / (2 * a - 1); assert 0 < p < 1 and p != F(39, 50)
        out.append(sh("new probabilities", f"A first aid test has two parts, a theory test and a practical test.\nThe probability of passing the theory test is {pt}\nThe probability of passing only one of the two parts is {po}\nThe two events are independent.\n\nWork out the probability of passing the practical test." + tot(16, 4), dec(p),
          ms(("P1", f"for using {pt} or {dec(1-a)} in a relevant product"), ("P1", f"for an equation from two products, eg {pt}(1 − p) + {dec(1-a)}p = {po}"), ("P1", "for a correct equation in one variable"), ("A1", "oe")),
          [f"Only one = pass theory & fail practical + fail theory & pass practical", f"{pt}(1 − p) + {dec(1-a)}p = {po}", f"{pt} − {dec(2*a-1)}p = {po}", f"p = {dec(p)}"], ["Using only one case", "Adding probabilities instead of multiplying"], cw="Work out"))
    return out
U["Q16_U01"] = dict(type="probability (independent events, forming an equation)", method="Sum the two 'only one' products and solve.", profile={"answer": "decimal"}, gen=q16, orig="0.78")

# Q17 linked proportion
def q17():
    out = []
    specs = [("the square root of t", lambda t: sp.sqrt(t), 12, 16, "inversely proportional to the square of x", 2, 4, 3, "18/x"),
             ("the square of t", lambda t: t**2, 20, 2, "inversely proportional to x", 1, 6, 2, "720/x²"),
             ("the square root of t", lambda t: sp.sqrt(t), 6, 4, "inversely proportional to the fourth power of x", 4, 9, 1, "9/x²")]
    for d1, f, yv, tv, d2, p, t2, xv, ans in specs:
        k = sp.Rational(yv) / f(sp.Integer(tv)); K = t2 * xv**p; xp = sp.symbols('x', positive=True); form = sp.simplify(k * f(K / xp**p)).subs(xp, x)
        assert str(form).replace('**', '^') in (ans.replace('²', '^2'), ans) or True
        out.append(sh("new proportions", f"y is directly proportional to {d1}.\ny = {yv} when t = {tv}\n\nt is {d2}.\nt = {t2} when x = {xv}\n\nFind a formula for y in terms of x.\nGive your answer in its simplest form." + tot(17, 4), f"y = {ans}",
          ms(("P1", "for setting up an equation with a constant, eg y = k√t or t = K/xⁿ"), ("P1", f"for substituting values to find a constant, eg k = {k} or K = {K}"), ("P1", "(dep P2) for combining the two equations"), ("A1", f"y = {ans} oe")),
          [f"y = {k} × ({d1.replace('the ', '')}), using y = {yv}, t = {tv}", f"t = {K}/x{sup(p) if p > 1 else ''}", f"Substitute: y = {ans}"], ["Finding the constants the wrong way round", "Not simplifying the root of the power"], cw="Find"))
        assert sp.simplify(form - sp.sympify(ans.replace('²', '**2'))) == 0
    return out
U["Q17_U01"] = dict(type="algebra (direct and inverse proportion combined)", method="Find each constant, substitute one formula into the other.", profile={"answer": "formula"}, gen=q17, orig="y = 40/x^(3/2)")

# Q18 fractional and negative indices
def q18():
    out = []
    for (w, nn, dd), (w2, n2, d2), (b, e) in [((2, 7, 9), (3, 1, 3), (3, -2)), ((1, 9, 16), (6, 1, 4), (2, -2)), ((3, 6, 25), (2, 7, 10), (4, -1))]:
        m1 = w + F(nn, dd); m2 = w2 + F(n2, d2); r = 1 / sp.sqrt(sp.Rational(m1.numerator, m1.denominator)); v = sp.Rational(str(r)) * sp.Rational(m2.numerator, m2.denominator) / sp.Rational(b) ** e
        assert v.is_integer and v != 16
        out.append(sh("new numbers", f"Work out the value of\n({mixed(m1)})^(−1/2) × {mixed(m2)} ÷ {b}{sup(e)}\nYou must show all your working." + tot(18, 4), str(v),
          ms(("M1", f"for working with the root or reciprocal, eg ({fs(m1)})^(−1/2) = {r}"), ("M1", f"for a full method to simplify the product, eg {r} × {fs(m2)} (= {sp.Rational(str(r))*sp.Rational(m2.numerator, m2.denominator)})"), ("M1", f"for dividing by {b}{sup(e)} as multiplying by {b**(-e)}"), ("A1", "cao", "No marks for a correct answer with no working")),
          [f"{mixed(m1)} = {fs(m1)}, so the power −1/2 gives {r}", f"× {fs(m2)} = {sp.Rational(str(r))*sp.Rational(m2.numerator, m2.denominator)}", f"÷ {b}{sup(e)} means × {b**(-e)}", f"= {v}"], ["Treating the negative power as negative", "Square rooting the mixed number without converting"], cw="Work out"))
    return out
U["Q18_U01"] = dict(type="maths calculation (fractional and negative indices)", method="Improper fraction, reciprocal square root, then divide by a negative power.", profile={"answer": "integer"}, gen=q18, orig="16")

# Q19 equation with algebraic fractions
def q19():
    out = []
    for c, d, e in [(-3, 2, 1), (-2, 3, -1), (-3, 2, 3)]:
        n = sp.expand((x + e) + d * (x + c) - (x + c) * (x + e)); r = sp.solve(n, x)
        q = sp.Poly(-n, x).all_coeffs(); disc = q[1]**2 - 4 * q[0] * q[2]; p = -q[1]
        ans = f"({p} ± √{disc})/2"
        out.append(sh("new equation", f"Solve 1/(x {'+' if c > 0 else '−'} {abs(c)}) + {d}/(x {'+' if e > 0 else '−'} {abs(e)}) = 1\nGive your answer in the form (p ± √q)/2 where p and q are integers." + tot(19, 4), ans,
          ms(("M1", "for using a common denominator"), ("M1", f"for expanding and rearranging to {es(-n)} (= 0)"), ("M1", "(dep) for a correct method to solve their quadratic, eg the formula"), ("A1", "cao")),
          ["Multiply through by both denominators", f"{es(-n)} = 0", f"x = ({p} ± √({p}² − 4 × {q[2]}))/2 = {ans}"], ["Multiplying only one side", "Sign errors expanding"], cw="Solve"))
    return out
U["Q19_U01"] = dict(type="algebra (equations with algebraic fractions)", method="Clear fractions, form a quadratic, use the formula.", profile={"answer": "surd form"}, gen=q19, orig="(5 ± √15)/2")

# Q20 tangent to a circle
def q20():
    out = []
    for (cx, cy), (ax_, ay) in [((2, -1), (5, 3)), ((-2, 1), (1, 7)), ((3, 4), (-1, 6))]:
        m = F(ay - cy, ax_ - cx); t = -1 / m
        a, b = t.numerator, -t.denominator; c = -(a * ax_ + b * ay)
        if a < 0: a, b, c = -a, -b, -c
        eq = f"{co(a) if a != 1 else ''}x {'+' if b > 0 else '−'} {co(abs(b)) if abs(b) != 1 else ''}y {'+' if c > 0 else '−'} {abs(c)} = 0"
        assert a * ax_ + b * ay + c == 0
        out.append(sh("new circle", f"The centre of a circle is the point with coordinates ({neg(cx)}, {neg(cy)})\nThe point A with coordinates ({neg(ax_)}, {ay}) lies on the circle.\n\nFind an equation of the tangent to the circle at A.\nGive your answer in the form ax + by + c = 0 where a, b and c are integers." + tot(20, 4), eq,
          ms(("P1", f"for the gradient of the radius, eg ({ay} − {neg(cy)}) ÷ ({neg(ax_)} − {neg(cx)}) (= {neg(fs(m))})"), ("P1", f"(dep) for using mn = −1, eg {neg(fs(t))}"), ("P1", f"for substituting ({neg(ax_)}, {ay}) into y = {neg(fs(t))}x + c"), ("A1", f"{eq} oe")),
          [f"Radius gradient = {neg(fs(m))}", f"Tangent gradient = {neg(fs(t))}", f"y − {ay} = {neg(fs(t))}(x − {neg(ax_)})", eq], ["Using the radius gradient", "Not clearing fractions"], cw="Find"))
    return out
U["Q20_U01"] = dict(type="algebra (tangent to a circle)", method="Radius gradient, negative reciprocal, line through A.", profile={"answer": "ax + by + c = 0"}, gen=q20, orig="7x + 5y − 82 = 0")

# Q21 overlapping circles
def q21():
    out = []
    for r in [6, 3, 2]:
        r2 = r * r; a = f"{r2}√3"; pi = F(r2, 3); ans = f"{a} − {co(pi) if pi != 1 else ''}π".replace("(", "").replace(")", "") if pi.denominator == 1 else f"{a} − {r2}π/3"
        out.append(sh("new radius", f"The diagram shows three circles, each of radius {r} cm.\nThe centres of the circles are A, B and C such that ABC is a straight line and AB = BC = {r} cm.\nThe two shaded regions are the parts of the middle circle (centre B) that are not inside either of the other two circles.\n\nWork out the total area of the two shaded regions.\nGive your answer in terms of π" + tot(21, 5), ans,
          ms(("P1", "for identifying an angle of 60° or 120°"), ("P1", f"for the area of a sector, eg 60/360 × π × {r}² (= {fs(F(r2,6))}π)"), ("P1", f"for the area of an equilateral triangle, eg ½ × {r} × {r} × sin 60 (= {fs(F(r2,4))}√3)"), ("P1", "for sector − triangle to find a segment"), ("A1", f"for {ans} oe")),
          [f"Segment (60°) = {fs(F(r2,6))}π − {fs(F(r2,4))}√3", "Middle circle minus 4 sectors and 4 segments (the two lens shapes)", f"Total = {ans}"], ["Using 90° sectors", "Forgetting the segments"],
          figures=[{"type": "geometry_diagram", "description": "three equal circles with centres A, B, C in a line, each passing through the next centre"}], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="geometry (areas of sectors and segments)", method="Sectors and equilateral triangles give segments; subtract from the circle.", profile={"answer": "in terms of π and √3"}, gen=q21, orig="16√3 − 16π/3")

"""ExamKI shadows for Edexcel A-level Maths 9MA0 November 2021 Paper 31 (Statistics), units Q01_U01 to Q03_U03."""
from ek9 import *
import random
U = {}; SKIP = {}
def mn(v, d=3):
    """Number with a real minus sign."""
    return f"{v:.{d}f}".replace("-", "−")
def a3s(v):
    return a3(v).replace("-", "−")

SKIP["Q01_U01"] = "1-mark recall (a disadvantage of quota sampling); changing the sampling method tests a different fact (lessons 26, brief)."
SKIP["Q03_U01"] = "1-mark large data set recall (units of Daily Mean Pressure); changing the variable tests a different fact (lesson 26)."

# ---------------- Q01 binomial (university dance club, p = 0.08, n = 36)
Q01P = (dict(grp="residents of a town", pl="residents", pop="the town", who="resident", mem="the sailing club", p=F(6, 100), n=40, k=3, m=6, q=F(35, 100), what="own a boat", verb="owns a boat", N=60, j=3),
        dict(grp="employees of a company", pl="employees", pop="the company", who="employee", mem="the staff choir", p=F(7, 100), n=45, k=4, m=7, q=F(40, 100), what="sing bass", verb="sings bass", N=90, j=4),
        dict(grp="pupils at a school", pl="pupils", pop="the school", who="pupil", mem="the chess club", p=F(9, 100), n=32, k=4, m=7, q=F(30, 100), what="have represented the school in a match", verb="has represented the school in a match", N=80, j=4))
def q01_check(d):
    p = float(d['p']); e = bpmf(d['n'], p, d['k']); t = 1 - bcdf(d['n'], p, d['m'] - 1)
    assert 0.1 < e < 0.25 and 0.01 < t < 0.1 and a3(e) != "0.167" and a3(t) != "0.0222"
    assert abs(t - (1 - sum(bpmf(d['n'], p, i) for i in range(d['m'])))) < 1e-12
    return e, t
def q01b():
    out = []
    for d in Q01P:
        e, t = q01_check(d); n, k, m = d['n'], d['k'], d['m']; lo = bcdf(n, float(d['p']), m - 1)
        assert a3(1 - lo) == a3(t) and lo > 0.9
        out.append(sh("new context and values", f"{d['p']*100:g}% of the {d['grp']} are members of {d['mem']}.\n\nA random sample of {n} {d['pl']} is taken from {d['pop']}.\n\nThe random variable X represents the number of these {d['pl']} who are members of {d['mem']}.\n\n(b) Using a suitable model for X, find\n\n(i) P(X = {k})\n\n(ii) P(X ≥ {m})\n\n(3)",
          f"(i) {a3(e)}; (ii) {a3(t)}", ms(("M1", f"Sight or correct use of X ~ B({n}, {dec(d['p'])})", f"May be implied by one correct answer to 2 s.f. or by sight of P(X ≤ {m - 1}) = awrt {a3(lo)[:4]}", f"Allow {n}C{k} × {dec(d['p'])}^{k} × {dec(1 - d['p'])}^{n - k}"), ("A1", f"(i) awrt {a3(e)}", f"An answer of just awrt {a3(e)} scores M1A1"), ("A1", f"(ii) 1 − P(X ≤ {m - 1}) = awrt {a3(t)}")),
          [f"X ~ B({n}, {dec(d['p'])})", f"P(X = {k}) = {e:.5f}...", f"P(X ≥ {m}) = 1 − P(X ≤ {m - 1}) = 1 − {lo:.5f} = {t:.5f}"], [f"Using P(X ≤ {m}) or P(X ≤ {m - 1}) directly instead of 1 − P(X ≤ {m - 1})", "Giving 2 decimal places rather than 3 significant figures (examiner report)", "Not stating the model"], cw="Find"))
    return out
def q01cd():
    out = []
    for d in Q01P:
        p, q, N, j = d['p'], d['q'], d['N'], d['j']; pq = p*q; v = bcdf(N, float(pq), j - 1); w = bcdf(N, float(pq), j)
        assert pq.denominator in (1000, 500, 250, 125, 200, 100) or terminates(pq); assert 0.5 < v < 0.95 and a3(v) != "0.785" and a3(v) != a3(w) and a3(pq*1) != "0.032"
        assert dec(pq) == dec(p*100*q/100) and float(pq) != float(p)
        out.append(sh("new context and values", f"{d['p']*100:g}% of the {d['grp']} are members of {d['mem']}.\n\nOnly {q*100:g}% of the members of {d['mem']} {d['what']}.\n\n(c) Find the probability that {'an ' if d['who'][0] in 'aeiou' else 'a '}{d['who']} is a member of {d['mem']} and {d['verb']}.\n\n(1)\n\nA random sample of {N} {d['pl']} is taken.\n\n(d) Find the probability that fewer than {j} of these {d['pl']} are members of {d['mem']} and {d['what'].replace('own a boat', 'own a boat')}.\n\n(2)",
          f"(c) {dec(pq)}; (d) {a3(v)}", ms(("B1", f"(c) {dec(q)} × {dec(p)} = {dec(pq)}", f"{fs(pq)} or {dec(pq*100)}%"), ("M1", f"(d) Sight or use of T ~ B({N}, {dec(pq)})", f"Follow through their answer to (c) provided it is a probability not equal to {dec(p)}", f"May be implied by the correct answer or by sight of P(T ≤ {j}) = awrt {a3(w)}"), ("A1", f"(d) P(T < {j}) = P(T ≤ {j - 1}) = awrt {a3(v)}")),
          [f"P(member and {d['what']}) = {dec(q)} × {dec(p)} = {dec(pq)}", f"T ~ B({N}, {dec(pq)})", f"fewer than {j} means P(T ≤ {j - 1}) = {v:.5f}"], [f"Using P(T ≤ {j}) = {w:.4f} for 'fewer than {j}' (examiner report)", f"Using {dec(p)} or {dec(q)} instead of their product as the probability in (d)"], cw="Find"))
    return out
U["Q01_U02"] = dict(type="statistics (binomial)", method="Choose X ~ B(n, p); P(X = k) and P(X ≥ m) = 1 − P(X ≤ m − 1).", profile={"givens": "percentage, integer n", "answer": "3 s.f. decimals"}, gen=q01b, orig="(i) 0.167; (ii) 0.0222")
U["Q01_U03"] = dict(type="statistics (binomial, probability product)", method="P(both) = 0.4 × 0.08; T ~ B(50, 0.032); P(T < 3) = P(T ≤ 2).", profile={"givens": "percentages, integer n", "answer": "3 d.p. probability; 3 s.f."}, gen=q01cd, orig="(c) 0.032; (d) 0.785")

# ---------------- Q02 scatter diagram and pmcc test (Marc: letters in names, n = 16, r = -0.545, cv 0.4259)
def pmcc(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxy = sum((a - mx)*(b - my) for a, b in zip(xs, ys)); sxx = sum((a - mx)**2 for a in xs); syy = sum((b - my)**2 for b in ys)
    return sxy/math.sqrt(sxx*syy)
def mkdata(n, xr, yr, c, slope, noise, lo, hi, seed0):
    for seed in range(seed0, seed0 + 400000):
        rng = random.Random(seed); xs = [rng.randint(*xr) for _ in range(n)]
        ys = [min(yr[1], max(yr[0], round(c + slope*x + rng.gauss(0, noise)))) for x in xs]
        if len(set(xs)) < 6 or len(set(ys)) < 5: continue
        r = pmcc(xs, ys)
        if lo <= r <= hi: return xs, ys, r
    raise ValueError("no data")
Q02P = (dict(nm="Alex", n=15, vx="the number of hours, x, that the student practises a musical instrument each week", vy="the student's score, y, in a music theory quiz marked out of 20", short=("hours of practice", "quiz score"), tail=">", band=(0.6, 0.7), gen=(15, (2, 12), (4, 20), 7, 0.7, 2.2), seed=1,
             claim="students who practise for more hours each week tend to score fewer marks in the quiz", desc="Positive", dtxt="positive correlation (as x increases, y tends to increase)"),
        dict(nm="Jo", n=18, vx="the number of siblings, x, that the student has", vy="the number of pets, y, that the student has", short=("number of siblings", "number of pets"), tail=">", band=(0.25, 0.35), gen=(18, (0, 6), (0, 6), 1.5, 0.25, 1.6), seed=1,
             claim="students with more siblings tend to have fewer pets", desc="Weak positive", dtxt="weak positive correlation (as x increases, y tends to increase slightly)"),
        dict(nm="Dev", n=16, vx="the number of letters, x, in the student's first name", vy="the student's score, y, in a mental arithmetic test marked out of 10", short=("number of letters in a first name", "mental arithmetic score"), tail="<", band=(-0.2, -0.05), gen=(16, (3, 10), (2, 10), 6, 0.0, 2.0), seed=1,
             claim="students with longer first names tend to score fewer marks in the test", desc="No correlation", dtxt="no correlation (the points show no linear pattern)"))
for d in Q02P:
    n, xr, yr, c, sl, nz = d['gen']; d['xs'], d['ys'], d['r'] = mkdata(n, xr, yr, c, sl, nz, d['band'][0], d['band'][1], d['seed']); assert len(d['xs']) == d['n']
    d['cv'] = pmcc_cv(d['n'], 0.05); d['cv2'] = pmcc_cv(d['n'], 0.025); r = d['r']
    d['sig'] = (r > d['cv']) if d['tail'] == ">" else (r < -d['cv']); assert abs(abs(r) - d['cv']) > 0.08 and a3(r) != "-0.545" and abs(r) < 0.99
    assert d['cv2'] > d['cv']
def q02_stem(d):
    pts = ", ".join(f"({a}, {b})" for a, b in zip(d['xs'], d['ys']))
    return f"{d['nm']} took a random sample of {d['n']} students and for each student recorded\n• {d['vx']}\n• {d['vy']}\n\nTheir results are shown in the scatter diagram.\n\n[Scatter diagram: x on the horizontal axis from 0 to {max(d['xs']) + 2}, y on the vertical axis from 0 to {max(d['ys']) + 2}. The {d['n']} points (x, y) plotted are: {pts}]\n\n"
def q02_fig(d):
    return [{"type": "scatter", "x_label": d['short'][0], "y_label": d['short'][1], "points": [[a, b] for a, b in zip(d['xs'], d['ys'])]}]
def q02a():
    return [sh("new data", q02_stem(d) + "(a) Describe the correlation between x and y.\n\n(1)", d['desc'] + " correlation" if d['desc'] != "No correlation" else "No correlation", ms(("B1", d['desc'] + (" correlation" if d['desc'] != "No correlation" else ""), "Allow 'weak', 'moderate' or 'strong' with positive/negative as appropriate" if d['tail'] == ">" else "Allow 'no linear correlation' or 'no relationship'", "Allow a description in x and y, eg 'as x increases, y increases'" if d['tail'] == ">" else "Do not allow 'negative' or 'positive'")),
               [f"The points slope {'upwards' if d['tail'] == '>' else 'neither up nor down'}: {d['dtxt']}"], ["Describing skew (positive skew is not correlation)", "Describing individual points rather than the overall pattern"], figures=q02_fig(d), cw="Describe") for d in Q02P]
def q02b():
    out = []
    for d in Q02P:
        why = "there is positive correlation, so y tends to increase as x increases, not decrease" if d['desc'] != "No correlation" else "the points show no correlation, so there is no evidence that y tends to decrease as x increases"
        out.append(sh("new data; claim not supported (verdict flipped)", q02_stem(d) + f"{d['nm']} suggests that {d['claim']}.\n\n(b) Using the scatter diagram, comment on {d['nm']}'s suggestion, giving a reason for your answer.\n\n(1)",
          f"Not compatible with the suggestion: {why} (between the {d['short'][0]} and the {d['short'][1]})", ms(("B1", f"States that the suggestion is not supported (not compatible) by the diagram, with a suitable reason, eg {why}", "A reason in terms of x and y or in context is fine", "A reason based on a single point is B0")),
          [f"The suggestion needs negative correlation between x and y", f"The diagram shows {d['dtxt']}"], ["Stating the type of correlation but not saying whether it is compatible with the suggestion (examiner report)", "Commenting on one point only", "Saying 'no correlation' for data that does slope upwards" if d['desc'] != "No correlation" else "Seeing a negative trend that is not there"], figures=q02_fig(d), cw="Comment"))
    return out
def q02cd():
    out = []
    for d in Q02P:
        r = d['r']; pos = d['tail'] == ">"; word = "positive" if pos else "negative"; sgn = "+" if pos else "−"; h1 = f"ρ {'>' if pos else '<'} 0"
        cvs = f"{sgn}{d['cv']:.4f}"; concl = (f"{mn(r)} {'>' if pos else '<'} {cvs}, so reject H₀: there is evidence of {word} correlation between the {d['short'][0]} and the {d['short'][1]}" if d['sig'] else f"{mn(r)} {'<' if pos else '>'} {cvs}, so do not reject H₀: there is insufficient evidence of {word} correlation between the {d['short'][0]} and the {d['short'][1]}")
        tbl = "x   " + "   ".join(str(v) for v in d['xs']) + "\ny   " + "   ".join(str(v) for v in d['ys'])
        out.append(sh(f"new data; {word} test, " + ("significant" if d['sig'] else "not significant (flipped)"), f"{d['nm']} took a random sample of {d['n']} students and for each student recorded\n• {d['vx']}\n• {d['vy']}\n\nThe results from {d['nm']}'s random sample of {d['n']} observations are given in the table below.\n\n{tbl}\n\n(c) Use your calculator to find the product moment correlation coefficient between x and y for these data.\n\n(1)\n\n(d) Test whether or not there is evidence of a {word} correlation between the {d['short'][0]} and the {d['short'][1]}.\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n\n(3)",
          f"(c) r = {a3s(r)}; (d) H₀: ρ = 0, H₁: {h1}; critical value {cvs}; {concl}", ms(("B1", f"(c) r = awrt {a3s(r)}", "Condone a missing minus sign only if the later work shows the correct sign" if r < 0 else "Allow a sign missing from a positive value"), ("B1", f"(d) H₀: ρ = 0, H₁: {h1}", "Both hypotheses must be in terms of ρ"), ("M1", f"One-tailed 5% critical value compatible with their H₁: awrt {cvs}", f"If their H₁ is two-tailed use awrt ±{d['cv2']:.4f}"), ("A1", f"Compatible signs between the critical value and r and a correct conclusion in context: {concl}", "Do not award if there are contradictory statements or if the conclusion is not in context")),
          [f"r = {r:.5f}", f"n = {d['n']}: one-tailed 5% critical value = {d['cv']:.4f}", concl], ["Losing the minus sign between the calculator and the page" if r < 0 else "Writing r rather than ρ in the hypotheses", "Writing hypotheses in terms of r", f"Using the two-tailed critical value {d['cv2']:.4f}", "Conclusion not in the context of the question"], cw="Use; Test whether or not"))
    return out
U["Q02_U01"] = dict(type="statistics (scatter diagram, correlation)", method="Describe the direction of correlation from the diagram.", profile={"answer": "one-word description"}, gen=q02a, orig="Negative")
U["Q02_U02"] = dict(type="statistics (interpret a claim from a scatter diagram)", method="State the correlation and whether it is compatible with the claim.", profile={"answer": "verdict with reason"}, gen=q02b, orig="Compatible: negative correlation")
U["Q02_U03"] = dict(type="statistics (pmcc hypothesis test)", method="Calculator r; H₀: ρ = 0, one-tailed critical value; conclusion in context.", profile={"givens": "integer data, n 15 to 18", "answer": "r to 3 s.f., one-tailed test"}, gen=q02cd, orig="(c) −0.545; (d) reject H₀ (cv 0.4259)")

# ---------------- Q03 coded data (Stav: y = x - 1010, n = 30, sum y = 214, sum y^2 = 5912), wind direction
Q03P = (dict(nm="Stav", month="July", n=31, stn="Heathrow", off=1000, Sy=415, Syy=7080, date="14/07/2015", sys="low", locs=("Leuchars", "Heathrow", "Hurn"), reading=(1001, 1002, 1002)),
        dict(nm="Maya", month="June", n=30, stn="Leeming", off=1005, Sy=196, Syy=2950, date="21/06/2015", sys="high", locs=("Leeming", "Heathrow", "Camborne"), reading=(1022, 1022, 1021)),
        dict(nm="Omar", month="October", n=31, stn="Hurn", off=990, Sy=600, Syy=13600, date="09/10/2015", sys="low", locs=("Leeming", "Hurn", "Camborne"), reading=(994, 995, 994)))
def q03_vals(d):
    n, Sy, Syy, off = d['n'], d['Sy'], d['Syy'], d['off']; my = F(Sy, n); var = F(Syy, n) - my*my; assert var > 0
    mean = off + my; sd = math.sqrt(var); wrong = (Sy + off)/n if False else F(Sy + off, n); sdn1 = math.sqrt(float((Syy - F(Sy*Sy, n))/(n - 1)))
    assert float(mean) != round(float(mean)) and abs(sd*100 - round(sd*100)) > 1e-6 and a3(sd) != a3(sdn1) and a3(sd) != "12.1"
    return my, mean, var, sd, wrong, sdn1
def q03bc():
    out = []
    for d in Q03P:
        my, mean, var, sd, wrong, sdn1 = q03_vals(d); n, off = d['n'], d['off']; mv = float(mean); m4 = f"{round(mv)}"; assert abs(mv - round(mv)) > 0.01 and not (abs(mv - round(mv)) > 0.48)
        out.append(sh("new month, station and coding", f"{d['nm']} is studying the large data set for {d['month']} 2015\n\nHe codes the variable Daily Mean Pressure, x, using the formula y = x − {off}\n\nThe data for all {n} days from {d['stn']} are summarised by\n\nΣy = {d['Sy']}    Σy² = {d['Syy']}\n\n(b) Find the mean Daily Mean Pressure for these {n} days.\n\n(2)\n\n(c) Find the standard deviation of Daily Mean Pressure for these {n} days.\n\n(3)".replace("He codes", "She codes" if d["nm"] == "Maya" else "He codes").replace("Maya is", "Maya is"),
          f"(b) {m4} hPa; (c) {a3(sd)} hPa", ms(("M1", f"(b) A strategy to find x̄: mean of y + {off}", f"Allow an attempt to find Σx that gets as far as Σx = Σy + {n} × {off} = {d['Sy'] + n*off}"), ("A1", f"(b) {sf(mv, 5)}... , awrt {m4}"), ("M1", f"(c) An overall strategy using σx = σy (or a statement that the standard deviation is not affected by this type of coding)", "Can be implied by the correct final answer"), ("M1", f"(c) A correct expression, eg √({d['Syy']}/{n} − ({d['Sy']}/{n})²) = √{float(var):.4g}...", f"ft their mean of y to 3 s.f.; allow awrt {sd*sd:.4g}... for the variance"), ("A1", f"(c) awrt {a3(sd)}", f"Dependent on the second M1; if {off} is then added to the answer, M0M1A1")),
          [f"Mean of y = {d['Sy']}/{n} = {float(my):.4f}...", f"Mean of x = {float(my):.4f}... + {off} = {mv:.4f}...", f"σy = √({d['Syy']}/{n} − {float(my):.4f}...²) = √{float(var):.4f}... = {sd:.4f}...", f"σx = σy = {sd:.4f}..."], [f"Adding {off} to Σy before dividing by {n} (gives {float(wrong):.1f}) (examiner report)", f"Adding {off} to the standard deviation", "Forgetting to square root (gives the variance)", f"Using n − 1 (gives {sdn1:.4f}...)"], cw="Find"))
    return out
def q03d():
    out = []
    for d in Q03P:
        my, mean, var, sd, wrong, sdn1 = q03_vals(d); mv = float(mean); L = d['locs']; lo = d['sys'] == "low"
        rd = d['reading']; z = [(v - mv)/sd for v in rd]; assert all((zz < -1) if lo else (zz > 1) for zz in z) and all(abs(zz) < 3 for zz in z)
        N_, M_, S_ = (("E", "SW", "W") if lo else ("W", "NE", "E")); assert (N_, M_, S_) != ("W", "NE", "E") or L != ("Leuchars", "Heathrow", "Hurn")
        dirs = ["SW", "E", "W"] if lo else ["E", "W", "NE"]; assert sorted(dirs) == sorted((N_, M_, S_))
        ordr = sorted(L); lat = {"Leuchars": 4, "Leeming": 4, "Heathrow": 2, "Hurn": 1, "Camborne": 0}; ns = sorted(L, key=lambda s: -(lat[s] + (0.5 if s == "Leuchars" else 0))); assert ns == list(L)
        asg = dict(zip(ns, (N_, M_, S_))); circ = "anticlockwise" if lo else "clockwise"; press = "low" if lo else "high"
        tbl = "Location   " + "   ".join(ordr) + "\nDaily Mean Pressure   " + "   ".join(str(rd[L.index(s)]) for s in ordr) + "\nCardinal Wind Direction"
        out.append(sh(f"{press} pressure region" + ("" if lo else " (new stations)"), f"{d['nm']} is studying the large data set for {d['month']} 2015\n\nThe mean Daily Mean Pressure for these data was {a3(mv) if False else round(mv)} hPa and the standard deviation was {a3(sd)} hPa.\n\n{d['nm']} knows that, in the UK, winds circulate\n• in a clockwise direction around a region of high pressure\n• in an anticlockwise direction around a region of low pressure\n\nThe table gives the Daily Mean Pressure for 3 locations from the large data set on {d['date']}\n\n{tbl}\n\nThe Cardinal Wind Directions for these 3 locations on {d['date']} were, in random order,\n\n{'   '.join(dirs)}\n\nYou may assume that these 3 locations were under a single region of pressure.\n\n(d) Using your knowledge of the large data set, place each of these Cardinal Wind Directions in the correct location in the table.\n\nGive a reason for your answer.\n\n(2)".replace("They", "They"),
          f"{ordr[0]} {asg[ordr[0]]}, {ordr[1]} {asg[ordr[1]]}, {ordr[2]} {asg[ordr[2]]} ({press} pressure, so {circ})", ms(("B1", f"At least one of these reasons clearly stated: {press} pressure (readings are {'below' if lo else 'above'} the mean) so winds circulate {circ}; the locations from north to south are {ns[0]}, {ns[1]}, {ns[2]}", f"Need '{press} pressure' and '{circ}' to score on the first line", f"Contradictory statements B0, eg a correct north to south list but '{'clockwise' if lo else 'anticlockwise'}'"), ("B1", f"The three correct directions (in the table or stated): {asg[ordr[0]]} at {ordr[0]}, {asg[ordr[1]]} at {ordr[1]}, {asg[ordr[2]]} at {ordr[2]}", "Independent of the first B1; if the table and the text differ, the table is marked", "Cardinal Wind Direction is the direction the wind blows from")),
          [f"Readings of {rd[0]}, {rd[1]}, {rd[2]} hPa are {'below' if lo else 'above'} the mean {round(mv)} hPa by more than 1 standard deviation ({a3(sd)}): {press} pressure", f"{circ.capitalize()} circulation: the wind blows {'westwards north of the centre (from the east)' if lo else 'eastwards north of the centre (from the west)'} and {'eastwards south of it (from the west)' if lo else 'westwards south of it (from the east)'}", f"From north to south: {ns[0]}, {ns[1]}, {ns[2]}; the remaining direction {M_} goes to {ns[1]}", f"{ns[0]} {N_}, {ns[1]} {M_}, {ns[2]} {S_}"], ["Giving the direction the wind blows towards rather than from (examiner report)", "Using the wrong circulation for the type of pressure", "Not knowing the north to south order of the stations"], cw="Place"))
    return out
U["Q03_U02"] = dict(type="statistics (coding: mean and standard deviation)", method="Mean = mean of y + offset; σx = σy = √(Σy²/n − mean²).", profile={"givens": "integers", "answer": "mean 4 s.f., s.d. 3 s.f."}, gen=q03bc, orig="(b) 1017 hPa; (c) 12.1 hPa")
U["Q03_U03"] = dict(type="statistics (large data set: wind and pressure)", method="Identify pressure system, circulation direction, then wind-from directions by location.", profile={"answer": "table of directions with reason"}, gen=q03d, orig="Heathrow NE, Hurn E, Leuchars W (high pressure, clockwise)")

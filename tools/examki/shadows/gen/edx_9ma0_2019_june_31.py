"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2019 Paper 31 (Statistics). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2019_JUNE_31"
U = {}
SKIP = {"Q02_U02": "Large data set recall: which month of the Beijing data the outliers come from (lesson 26)",
        "Q02_U05": "Large data set recall: naming LDS variables not suited to a normal model (lesson 26)"}
def Phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
def invPhi(p):
    lo, hi = -8.0, 8.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if Phi(mid) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def z4(p): return round(invPhi(p), 4)

# Q01 three bags tree diagram
Q01P = (("marble", "red", "green", (1, 7), (1, 5), (1, 3), "Kemi"),
        ("counter", "blue", "yellow", (1, 4), (1, 3), (1, 1), "Tom"),
        ("bead", "red", "green", (2, 8), (1, 4), (1, 2), "Priya"))
def q01_info(o):
    it, c1, c2, A, B, C, who = o
    pa, pb, pc = (F(b[0], sum(b)) for b in (A, B, C))
    ggg = (1 - pa) * (1 - pb) * (1 - pc)
    each = (1 - pa) * pb + (1 - pa) * (1 - pb) * pc
    red = 1 - ggg; fromB = (1 - pa) * pb / red
    return pa, pb, pc, ggg, each, red, fromB
def q01_stem(o):
    it, c1, c2, A, B, C, who = o
    pl = lambda n, w: f"{n} {w}{'s' if n != 1 else ''}"
    s = f"Three bags, A, B and C, each contain some {c1} {it}s and some {c2} {it}s.\n\n"
    for nm, b in (("A", A), ("B", B), ("C", C)):
        s += f"Bag {nm} contains {pl(b[0], c1 + ' ' + it)} and {pl(b[1], c2 + ' ' + it)} only\n"
    s += (f"\n{who} selects at random one {it} from bag A.\nIf it is {c1}, {who} stops selecting.\nIf it is {c2}, {who} continues by selecting at random one {it} from bag B.\n"
          f"If it is {c1}, {who} stops selecting.\nIf it is {c2}, {who} continues by selecting at random one {it} from bag C.\n\n")
    return s
def q01abc():
    out = []
    for o in Q01P:
        it, c1, c2, A, B, C, who = o; pa, pb, pc, ggg, each, red, fromB = q01_info(o)
        assert ggg != F(12, 25) and each != F(21, 50)
        out.append(sh("new bags", q01_stem(o) + f"(a) Draw a tree diagram to represent this information.\n\n(2)\n\n(b) Find the probability that {who} selects 3 {c2} {it}s.\n\n(2)\n\n(c) Find the probability that {who} selects at least 1 {it} of each colour.\n\n(2)",
          f"(a) A: {c1} {fs(pa)}, {c2} {fs(1-pa)}; then B: {c1} {fs(pb)}, {c2} {fs(1-pb)}; then C: {c1} {fs(pc)}, {c2} {fs(1-pc)} (branches stop after {c1}); (b) {fs(ggg)}; (c) {fs(each)}",
          ms(("B1", f"(a) Correct tree shape: a {c1} branch ends, a {c2} branch continues, for A then B then C"), ("dB1", f"(a) Correct probabilities on all branches: {fs(pa)}, {fs(1-pa)}; {fs(pb)}, {fs(1-pb)}; {fs(pc)}, {fs(1-pc)}"),
             ("M1", f"(b) {fs(1-pa)} × {fs(1-pb)} × {fs(1-pc)}"), ("A1", f"(b) {fs(ggg)} oe"),
             ("M1", f"(c) {fs(1-pa)} × {fs(pb)} + {fs(1-pa)} × {fs(1-pb)} × {fs(pc)} (or 1 − {fs(pa)} − {fs(ggg)})"), ("A1", f"(c) {fs(each)} oe")),
          ["Draw the tree: stop after the first " + c1, f"(b) multiply the three {c2} branches", f"(c) {c2} then {c1} from B, or {c2}, {c2} then {c1} from C"],
          [f"Drawing branches after a {c1} {it}", f"(c) Including the path {c1} from A (only one colour)", "Adding instead of multiplying along branches"], cw="Find"))
    return out
def q01d():
    out = []
    for o in Q01P:
        it, c1, c2, A, B, C, who = o; pa, pb, pc, ggg, each, red, fromB = q01_info(o)
        assert fromB != F(9, 26)
        out.append(sh("new bags", q01_stem(o) + f"(d) Given that {who} selects a {c1} {it}, find the probability that it was selected from bag B.\n\n(2)", fs(fromB),
          ms(("M1", f"P(B and {c1}) / P({c1}) = ({fs(1-pa)} × {fs(pb)}) / (1 − {fs(ggg)})"), ("A1", f"{fs(fromB)} oe")),
          [f"P({c1}) = 1 − {fs(ggg)} = {fs(red)}", f"P({c1} from B) = {fs((1-pa)*pb)}", f"Divide: {fs(fromB)}"],
          ["Using P(red from B) without dividing", f"Using P({c1} from bag B alone) = {fs(pb)}"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="statistics (tree diagrams)", method="Tree with stopping branches; multiply along, add across.", profile={"answer": "fractions"}, gen=q01abc, orig="(b) 12/25; (c) 21/50")
U["Q01_U02"] = dict(type="statistics (conditional probability)", method="P(B ∩ red)/P(red).", profile={"answer": "fraction"}, gen=q01d, orig="9/26")

# Q02 box plot outliers, sd from Sxx, normal interpercentile range
Q02P = (("daily maximum air temperature, °C, recorded at a weather station", "°C", "low", F("14.2"), F("18.0"), F("22.0"), [F("1.4"), F("2.1"), F("3.1")], F("30.6"), 150, F("3203.418")),
        ("daily maximum wind gust, in knots, recorded at a coastal weather station", "knots", "high", F(18), F(23), F(29), [F(44), F(47), F(52)], F(6), 120, F("6844.812")),
        ("daily mean air temperature, °C, recorded at a mountain weather station", "°C", "low", F("10.4"), F("13.1"), F("16.2"), [F("0.8"), F("1.6"), F("2.4")], F("23.9"), 160, F("2617.25")))
def q02_info(o):
    what, un, side, q1, med, q3, ext, other, n, sxx = o
    iqr = q3 - q1; lo = q1 - F(3, 2) * iqr; hi = q3 + F(3, 2) * iqr
    if side == "low":
        outl = [e for e in ext if e < lo]; wh = min(e for e in ext if e >= lo); assert other < hi
        whis = (wh, other)
    else:
        outl = [e for e in ext if e > hi]; wh = max(e for e in ext if e <= hi); assert other > lo
        whis = (other, wh)
    assert 1 <= len(outl) <= 2
    sd = math.sqrt(sxx / n)
    return iqr, lo, hi, outl, whis, sd
def q02a():
    out = []
    for o in Q02P:
        what, un, side, q1, med, q3, ext, other, n, sxx = o; iqr, lo, hi, outl, whis, sd = q02_info(o)
        ex = ", ".join(f"{dec(e)}" for e in ext)
        txt = (f"A partially completed box plot shows the distribution of the {what}, over {n} days. The box shows the lower quartile {dec(q1)}, the median {dec(med)} and the upper quartile {dec(q3)}. The whiskers have not been drawn.\n\n"
               f"An outlier is defined as a value\nmore than 1.5 × IQR below Q₁ or\nmore than 1.5 × IQR above Q₃\n\n"
               + (f"The three lowest values in the data set are {ex}\nThe highest value in the data set is {dec(other)}\n\n" if side == "low" else f"The three highest values in the data set are {ex}\nThe lowest value in the data set is {dec(other)}\n\n")
               + "(a) Complete the box plot, showing clearly any outliers.\n\n(4)")
        fence = lo if side == "low" else hi
        out.append(sh("new data" + (" (outliers at the top)" if side == "high" else ""), txt,
          f"IQR = {dec(iqr)}; fences {dec(lo)} and {dec(hi)}; outliers {', '.join(dec(e) for e in outl)}; whiskers from {dec(whis[0])} to {dec(whis[1])}",
          ms(("B1", f"IQR = {dec(q3)} − {dec(q1)} = {dec(iqr)}"), ("M1", f"{dec(q1)} − 1.5 × {dec(iqr)} = {dec(lo)} or {dec(q3)} + 1.5 × {dec(iqr)} = {dec(hi)}"),
             ("A1", f"Whiskers drawn to {dec(whis[0])} and {dec(whis[1])}"), ("A1", f"Plotting {' and '.join(dec(e) for e in outl)} as the only outlier{'s' if len(outl) > 1 else ''}")),
          ["IQR = Q₃ − Q₁", "Find both fences", f"Values beyond {dec(fence)} are outliers; whisker goes to the most extreme value that is not an outlier"],
          ["Drawing the whisker to the fence instead of to a data value", "Missing an outlier", "Plotting a value inside the fence as an outlier"], cw="Complete"))
    return out
def q02c():
    out = []
    for o in Q02P:
        what, un, side, q1, med, q3, ext, other, n, sxx = o; iqr, lo, hi, outl, whis, sd = q02_info(o)
        out.append(sh("new data", f"For the {what}, over {n} days, the following summary statistics are produced.\n\nn = {n}    Sₓₓ = {dec(sxx)}\n\n(c) Show that, to 3 significant figures, the standard deviation is {sg(sd)} {un}\n\n(1)",
          f"σ = √({dec(sxx)}/{n}) = {sd:.4f}… = {sg(sd)} (shown)",
          ms(("B1", f"√({dec(sxx)}/{n}) = {sd:.4f}… seen, leading to {sg(sd)}")), ["σ = √(Sₓₓ/n)"], ["Dividing by n − 1 without showing the given answer", "Not showing an unrounded value"], cw="Show"))
    return out
def q02d():
    out = []
    for o in Q02P:
        what, un, side, q1, med, q3, ext, other, n, sxx = o; iqr, lo, hi, outl, whis, sd = q02_info(o)
        mu = med + F(1, 2); s3 = float(sg(sd)); r = 2 * 1.2816 * s3; assert sg(r) != "13.3"
        out.append(sh("new data", f"The {what} is modelled with the random variable\n\nT ~ N({dec(mu)}, {sg(sd)}²)\n\n(d) Using this model, calculate the 10th to 90th interpercentile range.\n\n(3)", f"{sg(r)} {un}",
          ms(("B1", f"z = ±1.2816 (or P₉₀ = {float(mu) + 1.2816*s3:.3f}…, P₁₀ = {float(mu) - 1.2816*s3:.3f}…)"), ("M1", f"2 × 1.2816 × {sg(sd)} or P₉₀ − P₁₀"), ("A1", f"awrt {sg(r)}")),
          ["P₁₀ and P₉₀ are 1.2816σ either side of the mean", f"Range = 2 × 1.2816 × {sg(sd)}"], ["Using z = 1.6449 or 1.96", "Giving P₉₀ only", "Using σ² instead of σ"], cw="Calculate"))
    return out
U["Q02_U01"] = dict(type="statistics (box plots and outliers)", method="IQR, 1.5 × IQR fences, whisker to last non-outlier.", profile={"answer": "1 d.p. values"}, gen=q02a, orig="outliers 7.6, 8.1; whisker 9.1 to 32.5")
U["Q02_U03"] = dict(type="statistics (standard deviation from Sxx)", method="σ = √(Sxx/n).", profile={"answer": "given 3 s.f."}, gen=q02c, orig="5.19 shown")
U["Q02_U04"] = dict(type="statistics (normal percentiles)", method="2 × 1.2816σ.", profile={"answer": "3 s.f."}, gen=q02d, orig="13.3")

# Q03 PMCC test, log coding, y = ax^n
CV1 = {18: 0.4000, 22: 0.3598, 24: 0.3438, 30: 0.3061}
Q03P = (("Kofi", "the population, x thousand, and the number of shops, y,", "towns", 30, F("0.352"), F("-2.35"), F("0.94"), F("0.927")),
        ("Leah", "the body mass, x kg, and the daily food intake, y grams,", "mammal species", 18, F("0.371"), F("1.48"), F("0.72"), F("0.958")),
        ("Sam", "the area, x km², and the number of fish species, y,", "lakes", 22, F("0.401"), F("0.63"), F("0.27"), F("0.874")))
def q03_stem(o):
    who, vars_, things, n, r, c0, c1, rc = o
    return f"{who} is investigating the relationship between {vars_} for different {things}.\n\n{who} takes a random sample of {n} {things} and finds the product moment correlation coefficient between x and y to be {dec(r)}\n\n"
def q03a():
    out = []
    for o in Q03P:
        who, vars_, things, n, r, c0, c1, rc = o; cv = CV1[n]; sig = r > cv
        out.append(sh("new context" + ("" if sig else " (flipped: not significant)"), q03_stem(o) + "(a) Stating your hypotheses clearly, test, at the 5% level of significance, whether or not the product moment correlation coefficient for the population is greater than zero.\n\n(3)",
          f"H₀: ρ = 0, H₁: ρ > 0; critical value {cv:.4f}; {dec(r)} {'>' if sig else '<'} {cv:.4f} so {'reject H₀: evidence that ρ > 0' if sig else 'do not reject H₀: insufficient evidence that ρ > 0'}",
          ms(("B1", "H₀: ρ = 0, H₁: ρ > 0"), ("M1", f"Critical value {cv:.4f}"), ("A1", f"{'Reject H₀' if sig else 'Do not reject H₀'}: there is {'' if sig else 'in'}sufficient evidence that the pmcc for the population is greater than 0 (in context)")),
          [f"One-tailed 5%, n = {n}: cv = {cv:.4f}", f"Compare {dec(r)} with {cv:.4f}"], ["Two-tailed critical value", "Hypotheses in terms of r"], cw="Test"))
    assert sum(o[4] > CV1[o[3]] for o in Q03P) == 2
    return out
def q03b():
    out = []
    for o in Q03P:
        who, vars_, things, n, r, c0, c1, rc = o
        out.append(sh("new context", q03_stem(o) + f"{who} believes that a non-linear model would be a better fit to the data. {who} codes the data using m = log₁₀x and c = log₁₀y and finds that the product moment correlation coefficient between c and m is {dec(rc)}\n\n(b) Explain how this value supports {who}'s belief.\n\n(1)",
          f"{dec(rc)} is closer to 1 than {dec(r)}, so there is a stronger linear relationship between c and m (log y and log x), so a model y = axⁿ fits better",
          ms(("B1", f"{dec(rc)} is closer to 1 than {dec(r)} / stronger (linear) correlation for the coded data, so the non-linear model is a better fit")), ["Compare the two correlation coefficients"], ["Only saying 'strong positive correlation' without comparing"], cw="Explain"))
    return out
def q03c():
    out = []
    for o in Q03P:
        who, vars_, things, n, r, c0, c1, rc = o; a = 10 ** float(c0)
        out.append(sh("new context", q03_stem(o) + f"{who} codes the data using m = log₁₀x and c = log₁₀y and obtains the model c = {dec(c0).replace('-', '−')} + {dec(c1)}m\n\n(c) Show that the relationship between y and x can be written in the form y = axⁿ where a and n are constants to be found.\n\n(5)",
          f"y = {sg(a)}x^{dec(c1)} (a = {sg(a)}, n = {dec(c1)})",
          ms(("M1", f"log₁₀y = {dec(c0).replace('-', '−')} + {dec(c1)}log₁₀x"), ("M1", f"Uses log laws: log₁₀y = log₁₀(10^{dec(c0).replace('-', '−')}) + log₁₀(x^{dec(c1)})"), ("M1", f"y = 10^{dec(c0).replace('-', '−')} × x^{dec(c1)}"), ("A1", f"a = awrt {sg(a)}"), ("A1", f"n = {dec(c1)}")),
          ["Substitute m and c", "Write the constant as log₁₀(10^c₀)", "Combine logs and remove them"], ["a = " + dec(c0).replace('-', '−') + " (forgetting to raise 10 to the power)", "n = 10^" + dec(c1)], cw="Show"))
    return out
U["Q03_U01"] = dict(type="statistics (hypothesis test for correlation)", method="One-tailed PMCC test.", profile={"answer": "conclusion"}, gen=q03a, orig="reject H₀ (0.446 > 0.3438)")
U["Q03_U02"] = dict(type="statistics (coded data)", method="Compare correlation coefficients.", profile={"answer": "explanation"}, gen=q03b, orig="0.882 closer to 1 than 0.446")
U["Q03_U03"] = dict(type="statistics (log models)", method="Undo log coding to y = axⁿ.", profile={"answer": "a 3 s.f., n given"}, gen=q03c, orig="a = 0.0151, n = 0.89")

# Q04 cloud cover binomial model
Q04P = (("a weather station in Cornwall", 120, F("0.7"), [0, 0, 2, 6, 15, 31, 36, 23, 7], [0, 0, 0, 0, 1, 1, 1, 2, 2], True, False),
        ("a weather station in Norfolk", 150, F("0.6"), [0, 2, 7, 15, 30, 38, 26, 24, 8], [0, 0, 0, 1, 1, 1, 2, 2, 1], False, False),
        ("a weather station in Cumbria", 200, F("0.8"), [0, 0, 1, 2, 9, 30, 58, 67, 33], [0, 0, 0, 1, 2, 4, 10, 11, 5], True, True))
def bp(n, p, k): p = float(p); return math.comb(n, k) * p**k * (1 - p)**(n - k)
def q04_info(o):
    where, N, p, fr, nxt, fits, indep = o
    assert sum(fr) == N and sum(nxt) == fr[8]
    pt = F(sum(fr[6:]), N); pm = sum(bp(8, p, k) for k in (6, 7, 8)); e7 = N * bp(8, p, 7)
    assert (abs(e7 - fr[7]) < 2) == fits
    pn = sum(nxt[6:]) / sum(nxt); assert (abs(pn - pm) < 0.05) == indep
    return pt, pm, e7, pn
def tbl(fr): return "Daily mean total cloud cover (oktas): 0 1 2 3 4 5 6 7 8\nFrequency (number of days):           " + " ".join(str(f) for f in fr)
def q04_stem(o):
    where, N, p, fr, nxt, fits, indep = o
    return f"Magda is studying the daily mean total cloud cover, in oktas, at {where}. The daily mean total cloud cover for {N} days is summarised below.\n\n{tbl(fr)}\n\nOne of the {N} days is selected at random.\n\n"
def q04a():
    out = []
    for o in Q04P:
        pt, pm, e7, pn = q04_info(o)
        out.append(sh("new data", q04_stem(o) + "(a) Find the probability that it has a daily mean total cloud cover of 6 or greater.\n\n(1)", f"{fs(pt)} = {float(pt):.3f}",
          ms(("B1", f"{fs(pt)} or awrt {float(pt):.3f}")), [f"Add the frequencies for 6, 7, 8 and divide by {o[1]}"], ["Including 5", "Using frequency of 6 only"], cw="Find"))
    return out
def q04b():
    out = []
    for o in Q04P:
        where, N, p, fr, nxt, fits, indep = o; pt, pm, e7, pn = q04_info(o)
        out.append(sh("new data" + ("" if fits else " (flipped: model does not fit)"), q04_stem(o) + f"Magda models the daily mean total cloud cover with the random variable X ~ B(8, {dec(p)})\n\nUsing Magda's model,\n\n(b) (i) find P(X ⩾ 6)\n\n(2)\n\n(ii) find, to 1 decimal place, the expected number of days in a sample of {N} days with a daily mean total cloud cover of 7\n\n(2)\n\n(c) Explain whether or not your answers to part (b) support the use of Magda's model.\n\n(1)",
          f"(i) {pm:.3f}; (ii) {e7:.1f}; (c) " + (f"Yes: {e7:.1f} is close to the observed {fr[7]} days with 7 oktas (and {pm:.3f} is close to {float(pt):.3f})" if fits else f"No: {e7:.1f} is not close to the observed {fr[7]} days with 7 oktas, so the model may not be suitable"),
          ms(("M1", f"(b)(i) 1 − P(X ⩽ 5) or P(6) + P(7) + P(8)"), ("A1", f"(b)(i) awrt {pm:.3f}"), ("M1", f"(b)(ii) {N} × P(X = 7) [= {N} × {bp(8, p, 7):.4f}…]"), ("A1", f"(b)(ii) awrt {e7:.1f}"),
             ("B1ft", f"(c) {'Supports' if fits else 'Does not support'}: compares {e7:.1f} with {fr[7]} (or {pm:.3f} with {float(pt):.3f})")),
          ["Binomial cumulative probabilities", f"Expected number = {N} × P(X = 7)", "Compare model with observed frequencies"],
          ["P(X > 6) instead of P(X ⩾ 6)", "Rounding before multiplying", "No comparison with the data"], cw="Find"))
    return out
def q04d():
    out = []
    for o in Q04P:
        where, N, p, fr, nxt, fits, indep = o; pt, pm, e7, pn = q04_info(o)
        out.append(sh("new data" + (" (flipped: independence is supported)" if indep else ""), q04_stem(o) + f"Magda models the daily mean total cloud cover with the random variable X ~ B(8, {dec(p)}), so that P(X ⩾ 6) = {pm:.3f}\n\nThere were {fr[8]} days that had a daily mean total cloud cover of 8. For these {fr[8]} days the daily mean total cloud cover for the following day is shown below.\n\n{tbl(nxt)}\n\n(d) Find the proportion of these days when the daily mean total cloud cover was 6 or greater.\n\n(1)\n\n(e) Comment on Magda's model in light of your answer to part (d).\n\n(2)",
          f"(d) {fs(F(sum(nxt[6:]), sum(nxt)))} = {pn:.3f}; (e) " + (f"{pn:.3f} is close to {pm:.3f}, so the cloud cover on a day seems independent of the day before; this supports the model" if indep else f"{pn:.3f} is much higher than {pm:.3f}: a very cloudy day is more likely to follow a very cloudy day, so days are not independent and the model may not be suitable"),
          ms(("B1", f"(d) awrt {pn:.3f}"), ("B1", f"(e) Compares {pn:.3f} with {pm:.3f}: {'similar' if indep else 'much higher'}"), ("dB1", f"(e) {'Days appear independent, so the model is supported' if indep else 'Days are not independent, so the (binomial) model may not be suitable'}")),
          ["Proportion from the second table", "Binomial needs independent trials"], ["Comparing with the wrong probability", "No conclusion about the model"], cw="Comment"))
    return out
U["Q04_U01"] = dict(type="statistics (probability from a table)", method="Relative frequency.", profile={"answer": "3 d.p."}, gen=q04a, orig="0.717")
U["Q04_U02"] = dict(type="statistics (binomial model)", method="P(X ⩾ 6); expected frequency; compare.", profile={"answer": "3 d.p.; 1 d.p."}, gen=q04b, orig="0.703; 51.7; supports")
U["Q04_U03"] = dict(type="statistics (model assumptions)", method="Proportion; independence check.", profile={"answer": "3 d.p.; comment"}, gen=q04d, orig="0.821; not independent")

# Q05 normal: sigma from percentage, k, normal approximation, test
Q05P = (("bags of sugar", "g", 1000, F("994.6"), F("0.2"), F("0.47"), 100, 50, 4, 25, F("998.8")),
        ("cartons of juice", "ml", 500, F("496.8"), F("0.1"), F("0.46"), 150, 75, F("1.5"), 16, F("499.3")),
        ("bottles of olive oil", "ml", 750, F("741.2"), F("0.05"), F("0.48"), 300, 150, F("2.4"), 12, F("748.6")))
def q05_info(o):
    it, un, mu, lo, q, r, n, half, s2, ns, xb = o
    zq = z4(1 - float(q)); sd = (mu - float(lo)) / zq
    zk = z4(float(q + r)); k = mu + zk * sd
    m = n * float(r); v = m * (1 - float(r)); pw = Phi((half - 0.5 - m) / math.sqrt(v))
    z = (float(xb) - mu) / (s2 / math.sqrt(ns)); pz = Phi(z); sig = z < -1.6449
    assert abs(abs(z) - 1.6449) > 0.02
    return zq, sd, zk, k, m, v, pw, z, pz, sig
def q05_stem(o):
    it, un, mu, lo, q, r, n, half, s2, ns, xb = o
    return f"A machine fills {it}. The amount put into each, D {un}, follows a normal distribution with mean {mu} {un}\n\nGiven that {int(q*100)}% of {it.split(' ')[0]} contain less than {dec(lo)} {un}\n\n"
def q05a():
    out = []
    for o in Q05P:
        it, un, mu, lo, q, r, n, half, s2, ns, xb = o; zq, sd, zk, k, m, v, pw, z, pz, sig = q05_info(o)
        out.append(sh("new context", q05_stem(o) + f"(a) find, to 2 decimal places, the value of k such that P({dec(lo)} < D < k) = {dec(r)}\n\n(5)", f"σ = {sd:.3f}; k = {k:.2f}",
          ms(("M1", f"({dec(lo)} − {mu})/σ = −{zq:.4f}"), ("A1", f"σ = awrt {sd:.3f}"), ("B1", f"P(D < k) = {dec(q + r)} or P(D > k) = {dec(1 - q - r)}"), ("M1", f"(k − {mu})/σ = {zk:.4f}"), ("A1", f"k = awrt {k:.2f}")),
          [f"z for the lower {int(q*100)}%: −{zq:.4f}, so σ = {sd:.4f}", f"P(D < k) = {dec(q)} + {dec(r)} = {dec(q + r)}", f"k = {mu} + {zk:.4f}σ"],
          ["Using P(D < k) = " + dec(r), "Sign error in the standardisation", "Wrong z value from the table"], cw="Find"))
    return out
def q05b():
    out = []
    for o in Q05P:
        it, un, mu, lo, q, r, n, half, s2, ns, xb = o; zq, sd, zk, k, m, v, pw, z, pz, sig = q05_info(o)
        out.append(sh("new context", q05_stem(o) + f"The value k is such that P({dec(lo)} < D < k) = {dec(r)}\n\nA random sample of {n} {it.split(' ')[0]} is taken.\n\n(b) Using a normal approximation, find the probability that fewer than half of these contain between {dec(lo)} {un} and k {un}\n\n(3)",
          f"{pw:.3f}",
          ms(("B1", f"Y ~ B({n}, {dec(r)}) → W ~ N({dec(m)}, {dec(round(v, 4))})"), ("M1", f"P(Y < {half}) = P(Y ⩽ {half - 1}) ≈ P(W < {half - 0.5:g}) and standardises"), ("A1", f"awrt {pw:.3f}")),
          [f"Mean np = {dec(m)}, variance np(1 − p) = {dec(round(v, 4))}", f"Continuity correction: W < {half - 0.5:g}"], ["No continuity correction or using " + f"{half + 0.5:g}", "Using variance as the standard deviation"], cw="Find"))
    return out
def q05c():
    out = []
    for o in Q05P:
        it, un, mu, lo, q, r, n, half, s2, ns, xb = o; zq, sd, zk, k, m, v, pw, z, pz, sig = q05_info(o)
        cvx = mu - 1.6449 * s2 / math.sqrt(ns)
        out.append(sh("new context" + ("" if sig else " (flipped: not significant)"), q05_stem(o).split("\n\nGiven")[0] + f"\n\nThe machine is adjusted so that the standard deviation of the amount is now {dec(s2)} {un}\n\nFollowing the adjustments, Hannah believes that the mean amount put in each is less than {mu} {un}\n\nShe takes a random sample of {ns} {it.split(' ')[0]} and finds the mean amount to be {dec(xb)} {un}\n\n(c) Test Hannah's belief at the 5% level of significance. You should state your hypotheses clearly.\n\n(5)",
          f"H₀: μ = {mu}, H₁: μ < {mu}; P(D̄ < {dec(xb)}) = {pz:.4f} {'<' if sig else '>'} 0.05 (or critical value {cvx:.3f}); {'reject H₀: sufficient evidence to support Hannah' if sig else 'do not reject H₀: insufficient evidence to support Hannah'}'s belief",
          ms(("B1", f"H₀: μ = {mu}, H₁: μ < {mu}"), ("M1", f"D̄ ~ N({mu}, {dec(s2)}²/{ns})"), ("A1", f"P(D̄ < {dec(xb)}) = awrt {pz:.4f} (z = {z:.3f}) or critical value {cvx:.3f}"), ("M1", f"Compares {pz:.4f} with 0.05 (or {dec(xb)} with {cvx:.3f})"), ("A1", f"There is {'' if sig else 'in'}sufficient evidence to support Hannah's belief")),
          [f"Standard error {dec(s2)}/√{ns}", f"z = {z:.3f}", "One-tailed 5%"], ["Using σ instead of σ/√n", "Two-tailed test", "Conclusion not in context"], cw="Test"))
    assert sum(q05_info(o)[-1] for o in Q05P) == 2
    return out
U["Q05_U01"] = dict(type="statistics (normal, finding σ and a percentile)", method="Inverse normal twice.", profile={"answer": "2 d.p."}, gen=q05a, orig="σ = 0.357, k = 25.09")
U["Q05_U02"] = dict(type="statistics (normal approximation to binomial)", method="N(np, np(1−p)) with continuity correction.", profile={"answer": "3 s.f."}, gen=q05b, orig="0.912")
U["Q05_U03"] = dict(type="statistics (test for a normal mean)", method="One-tailed z-test with σ/√n.", profile={"answer": "conclusion"}, gen=q05c, orig="p = 0.0468, reject H₀")
fixall(U)

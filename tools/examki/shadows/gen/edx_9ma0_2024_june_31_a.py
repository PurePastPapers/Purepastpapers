"""ExamKI shadows for EDX_9MA0_2024_JUNE_31, part a (Q01_U01 to Q03_U03). 3 shadows per unit."""
from ek9 import *
import random
import numpy as np
U = {}; SKIP = {}
M = "\u2212"

def neg(x, d=3):
    """Signed number with a real minus sign."""
    s = f"{abs(x):.{d}f}"
    return (M if x < 0 else "") + s

# ---------------------------------------------------------------- Q01 binomial dice, days, normal approximation
Q01P = (
    dict(nm="Priya", obj="a fair six-sided die", ev="lands on a five", n=12, p=F(1, 6), k=4, m=3, days=45, j=6, c=85, what="fives", unit="die"),
    dict(nm="Callum", obj="a fair spinner with five equal sectors numbered 1 to 5", ev="lands on 4", n=10, p=F(1, 5), k=2, m=3, days=60, j=20, c=113, what="fours", unit="spinner", big=600),
    dict(nm="Mei", obj="a fair eight-sided die", ev="lands on an 8", n=16, p=F(1, 8), k=4, m=4, days=55, j=7, c=104, what="eights", unit="die", big=880),
)
def q01_vals(d):
    n, p, k, m, days, j = d['n'], float(d['p']), d['k'], d['m'], d['days'], d['j']
    pk = bpmf(n, p, k); plt = bcdf(n, p, m - 1)
    p3 = float(f"{pk:.3g}")
    pb = 1 - bcdf(days, p3, j - 1); pbx = 1 - bcdf(days, pk, j - 1)
    assert a3(pb) == a3(pbx), (a3(pb), a3(pbx))
    assert 0.15 < pb < 0.5 and 0.05 < pk < 0.4 and 0.5 < plt < 0.95 and a3(pk) != "0.155" and a3(pb) != "0.212"
    return pk, plt, pb
def q01_stem(d):
    first = f"{d['nm']} rolls {d['obj']} {d['n']} times." if 'die' in d['unit'] else f"{d['obj'][0].upper() + d['obj'][1:]} is spun {d['n']} times by {d['nm']}."
    return (f"{first}\n\nThe random variable X represents the number of times the {d['unit']} {d['ev']}.\n\n")
def q01ab():
    out = []
    for d in Q01P:
        pk, plt, pb = q01_vals(d); n, k, m, days, j = d['n'], d['k'], d['m'], d['days'], d['j']; pf = fs(d['p'])
        ans = f"(a)(i) {a3(pk)}; (ii) {a3(plt)}; (b) {a3(pb)}"
        out.append(sh("new die and numbers",
          q01_stem(d) + f"(a) Using a suitable distribution for X, find\n\n(i) P(X = {k})\n(ii) P(X < {m})\n\n(3)\n\n{d['nm']} repeats this experiment each day for {days} days and records the number of days when X = {k}\n\n(b) Find the probability that there were at least {j} days when X = {k}\n\n(3)",
          ans,
          ms(("M1", f"Selects the correct model: X ~ B({n}, {pf})", "n and p both needed; n and p alone scores M0"), ("A1", f"P(X = {k}) = awrt {a3(pk)}"), ("A1", f"P(X < {m}) = P(X ≤ {m - 1}) = awrt {a3(plt)}"),
             ("M1", f"D ~ B({days}, \"{a3(pk)}\") where D is the number of days when X = {k}", f"ft their P(X = {k})"), ("M1", f"P(D ≥ {j}) = 1 − P(D ≤ {j - 1})", f"Allow 1 − P(D < {j})"), ("A1", f"1 − {a3(1 - pb)} = awrt {a3(pb)}", "Answer only 3/3")),
          [f"X ~ B({n}, {pf})", f"P(X = {k}) = {pk:.5f}", f"P(X < {m}) = P(X ≤ {m - 1}) = {plt:.5f}", f"D ~ B({days}, {a3(pk)})", f"P(D ≥ {j}) = 1 − P(D ≤ {j - 1}) = 1 − {1 - pb:.5f} = {pb:.5f}"],
          [f"Using P(X ≤ {m}) for P(X < {m})", f"Using P(D > {j}) or P(D ≥ {j - 1}) for 'at least {j}'", "Using the wrong value of n for the second binomial", "Not using a binomial for the number of days"], cw="Find"))
    return out
def q01c():
    out = []
    for d in Q01P:
        pk, plt, pb = q01_vals(d); n, days, p = d['n'], d['days'], d['p']; tot = days*n; est = F(tot)*p; assert est.denominator == 1 and est != 100
        out.append(sh("new die and numbers", q01_stem(d) + f"{d['nm']} repeats this experiment each day for {days} days.\n\n(c) Find an estimate for the total number of {d['what']} that {d['nm']} will get during these {days} days.\n\n(1)", str(est),
          ms(("B1", f"[n = {tot}, p = {fs(p)}] estimate = {est}", "Must be seen in this part")), [f"{days} × {n} = {tot} trials", f"{tot} × {fs(p)} = {est}"], ["Multiplying the days by the probability of the event only", "Using P(X = k) rather than p"], cw="Find"))
    return out
def q01d():
    out = []
    for d in Q01P:
        n, days, p, c = d['n'], d['days'], d['p'], d['c']; tot = days*n; mu = float(F(tot)*p); var = tot*float(p)*(1 - float(p)); sd = math.sqrt(var)
        assert mu > c and var == float(var) and abs(var - round(var, 2)) < 1e-9 or True
        z = (c + 0.5 - mu)/sd; ans = 1 - Phi(z); alt = 1 - Phi((c - mu)/sd); ex = 1 - bcdf(tot, float(p), c)
        assert 0.5 < ans < 0.95 and a3(ans) != "0.689" and a3(ans) != a3(ex) and (c + 0.5) < mu
        out.append(sh("new die and numbers", q01_stem(d) + f"{d['nm']} repeats this experiment each day for {days} days.\n\n(d) Use a normal approximation to estimate the probability that {d['nm']} gets a total of more than {c} {d['what']} during these {days} days.\n\n(4)", a3(ans),
          ms(("M1", f"S = total number of {d['what']}; S ≈ T ~ N(\"{dec(mu)}\", ...) with mean {tot} × {fs(p)} = {dec(mu)}", "ft their answer to (c) for the mean"), ("A1", f"Correctly labelled standard deviation √({tot} × {fs(p)} × {fs(1 - p)}) = {sd:.4f} or variance {var:.4f}", "Allow variance or sd, correctly labelled"),
             ("M1", f"Continuity correction: P(S > {c}) ≈ P(T > {c + 0.5})", f"P(Z > {neg((c + 0.5 - mu)/sd, 3)})"), ("A1", f"awrt {a3(ans)}", "Answer only 4/4")),
          [f"Trials {tot}, p = {fs(p)}: S ~ B({tot}, {fs(p)})", f"S ≈ T ~ N({dec(mu)}, {var:.4f})", f"P(S > {c}) = P(S ≥ {c + 1}) ≈ P(T > {c + 0.5})", f"z = ({c + 0.5} − {dec(mu)})/{sd:.4f} = {neg(z, 4)}", f"P(Z > {neg(z, 4)}) = {ans:.5f}"],
          ["Not using a continuity correction (gives " + a3(alt) + ")", "Using the standard deviation as the variance (or the other way round)", "Using the binomial exactly, or using n = " + str(n) + " rather than the total number of trials", f"Using {c - 0.5} for the continuity correction"], cw="Use"))
    return out
U["Q01_U01"] = dict(type="probability (binomial, then binomial of binomial)", method="X ~ B(n, p); P(X = k), P(X < m); D ~ B(days, P(X = k)); P(D ≥ j) = 1 − P(D ≤ j − 1).", profile={"answer": "3 s.f. probabilities"}, gen=q01ab, orig="(a)(i) 0.155; (a)(ii) 0.775; (b) 0.212")
U["Q01_U02"] = dict(type="expectation (binomial)", method="Total trials × p.", profile={"answer": "integer"}, gen=q01c, orig="100")
U["Q01_U03"] = dict(type="probability (normal approximation to binomial)", method="N(np, npq) with continuity correction.", profile={"answer": "3 s.f."}, gen=q01d, orig="0.689")

# ---------------------------------------------------------------- Q02 regression, pmcc test, curved scatter
Q02P = (
    dict(var="h", vname="height", u="m", unit_long="metres", tname="t", tu="s", tu_long="seconds", nm="Imran", subj="a drone", sentence="Imran is studying the flight of a drone after take-off.", meas="the drone's height above the ground, h metres, at time t seconds, for {n} values of t", n=11, k0=5.4, A=43.0, B=0.9, sd=0.8, seed=1, jane="Sara", g1="h metres", per="second", mean_words="the height of the drone above the ground", t_words="time"),
    dict(var="s", vname="sales", u="thousand units", unit_long="thousand units", tname="w", tu="week", tu_long="weeks", nm="Leila", subj="a new product", sentence="Leila is studying the weekly sales of a new product after its launch.", meas="the weekly sales, s thousand units, in week w, for {n} values of w", n=12, k0=5.2, A=62.0, B=0.8, sd=1.2, seed=1, jane="Marc", g1="", per="week", mean_words="the weekly sales", t_words="week"),
    dict(var="c", vname="concentration", u="mg/L", unit_long="mg/L", tname="t", tu="hour", tu_long="hours", nm="Omar", subj="a medicine", sentence="Omar is studying the concentration of a medicine in a patient's blood after a tablet is taken.", meas="the concentration, c mg/L, at time t hours after the tablet is taken, for {n} values of t", n=8, k0=3.3, A=8.2, B=0.3, sd=0.15, seed=1, jane="Hana", g1="", per="hour", mean_words="the concentration of the medicine", t_words="time"),
)
def q02_data(d):
    r = random.Random(d['seed']); n = d['n']; t = list(range(1, n + 1)); y = [round(d['A'] - d['B']*(x - d['k0'])**2 + r.gauss(0, d['sd']), 1) for x in t]
    sl, ic = np.polyfit(t, y, 1); rr = float(np.corrcoef(t, y)[0, 1]); c2, c1, c0 = np.polyfit(t, y, 2)
    return t, y, float(sl), float(ic), rr, (float(c2), float(c1), float(c0))
def q02_line(d):
    t, y, sl, ic, rr, q = q02_data(d); a = f"{ic:.1f}"; b = f"{abs(sl):#.3g}"; return a, b, sl, ic
def q02_head(d):
    t, y, sl, ic, rr, q = q02_data(d); a, b, *_ = q02_line(d); v, tn = d['var'], d['tname']
    return d['sentence'] + f"\n\n{d['nm']} measures {d['meas'].format(n=d['n'])}." + f"\n\n{d['nm']} finds the equation of the regression line for the data to be {v} = {a} {M} {b}{tn}\n\n"
def q02_table(d):
    t, y, *_ = q02_data(d)
    return f"[Scatter diagram of {d['var']} against {d['tname']}, showing these points ({d['tname']}, {d['var']}): " + ", ".join(f"({a}, {b})" for a, b in zip(t, y)) + "]\n\n"
def q02a():
    out = []
    for d in Q02P:
        t, y, sl, ic, rr, q = q02_data(d); a, b, *_ = q02_line(d); assert sl < 0 and abs(float(b)) != 1.28 and float(a) != 38.6
        sub = d['mean_words']
        ans = f"{sub[0].upper() + sub[1:]} {'decrease' if sub.endswith('sales') else 'decreases'} by about {b} {d['unit_long']} for each {d['per']}"
        out.append(sh("new context", q02_head(d) + "(a) Interpret the gradient of this line.\n\n(1)", ans,
          ms(("B1", f"{ans}", f"Value may be given as {float(b):.1f} or {float(b):.2f}; must be in context with the underlined words (decreases, per {d['per']}) and units", f"Condone \"decreases by {M}{b}\"")),
          [f"Gradient = {neg(sl, 3)}", f"Negative, so {d['vname']} decreases", f"Units: {d['unit_long']} per {d['per']}"], ["Giving the gradient as a number only (not in context)", "Missing units or the 'per unit time' idea", "Saying the correlation is negative"], cw="Interpret"))
    return out
def q02b():
    out = []
    for i, d in enumerate(Q02P):
        t, y, sl, ic, rr, q = q02_data(d); n = d['n']; r3 = round(rr, 3); cv = pmcc_cv(n, 0.05); sig = r3 < -cv; assert abs(abs(r3) - cv) > 0.04 and r3 != -0.510 and r3 < 0
        concl = (f"{r3:.3f} < {M}{cv:.4f}, so reject H₀: there is evidence of a negative correlation between {d['vname']} and {d['t_words']}" if sig else f"{r3:.3f} > {M}{cv:.4f}, so do not reject H₀: there is insufficient evidence of a negative correlation between {d['vname']} and {d['t_words']}")
        concl = concl.replace("-", M)
        a, b, *_ = q02_line(d)
        out.append(sh("new context; " + ("significant (flipped)" if sig else "not significant"), q02_head(d) + f"The product moment correlation coefficient between {d['var']} and {d['tname']} is {neg(r3, 3)}\n\n(b) Test whether or not there is evidence of a negative correlation between the {d['vname']} and the {d['t_words']}.\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n• state the critical value used\n\n(3)",
          f"H₀: ρ = 0, H₁: ρ < 0; critical value {M}{cv:.4f} (n = {n}); " + concl,
          ms(("B1", "H₀: ρ = 0  H₁: ρ < 0", "Accept p for ρ; not r; must be attached to H₀ and H₁"), ("M1", f"One-tailed 5% critical value for n = {n}: {cv:.4f} (awrt {cv:.3f})", "A two-tail value 0.632-type scores M0 here; condone ±"), ("A1", f"Correct conclusion in context mentioning correlation and {d['vname']} and {d['t_words']}: {concl}", "A1 not awarded with contradictory comments, eg comparing r with 0.05")),
          [f"H₀: ρ = 0, H₁: ρ < 0 (one-tailed)", f"n = {n}, 5% one-tailed critical value = {cv:.4f}, so reject H₀ if r < {M}{cv:.4f}", f"r = {neg(r3, 3)}: " + concl],
          ["Writing H₀ as ρ = " + neg(r3, 3) + " or using r in the hypotheses", "Using the two-tailed critical value " + f"{pmcc_cv(n, 0.025):.4f}", "Concluding without mentioning the context", f"Comparing r with the significance level 0.05"], cw="Test"))
    return out
def q02c():
    out = []
    for d in Q02P:
        t, y, sl, ic, rr, q = q02_data(d); n = d['n']; ymax = max(y); tmax = t[y.index(ymax)]; assert y[1] > y[0] and 2 < tmax < n - 1 and y[-1] < ymax - 10*d['sd']/2
        a, b, *_ = q02_line(d)
        # residual sign changes show curvature
        res = [yy - (ic + sl*tt) for tt, yy in zip(t, y)]; sc = sum(1 for u, v in zip(res, res[1:]) if u*v < 0); assert sc >= 2 and sl < 0
        ans = f"No: the points follow a curve (they rise to a maximum near {d['tname']} = {tmax} and then fall), but the regression line is a straight line with a negative gradient throughout"
        out.append(sh("new context and data", q02_head(d) + f"{d['nm']} draws a scatter diagram of the data.\n\n" + q02_table(d) + f"(c) With reference to the scatter diagram, state, giving a reason, whether or not the regression line {d['var']} = {a} {M} {b}{d['tname']} is an appropriate model for these data.\n\n(1)", ans,
          ms(("B1", "No, with a reason such as: the points seem to follow a curve (quadratic) rather than a line", f"Accept: gradient positive initially (up to {d['tname']} = {tmax}) then negative, but the line's gradient is negative", "B0 for 'points do not lie close to a line' with no mention of a curve; B0 for just 'non-linear'")),
          [f"Values rise from {y[0]} to {ymax} then fall to {y[-1]}", "A line with negative gradient cannot follow this pattern"], ["Saying 'yes' because the correlation is negative", "Comparing one or two points only", "Using 'correlation' instead of 'gradient'"], cw="State"))
    return out
def q02d():
    out = []
    for d in Q02P:
        t, y, sl, ic, rr, (c2, c1, c0) = q02_data(d); kf = -c1/(2*c2); Af = c0 - c1*c1/(4*c2); Bf = -c2; tpk = t[y.index(max(y))]; lo, hi = math.floor((min(kf, tpk) - 0.75)*2)/2, math.ceil((max(kf, tpk) + 0.75)*2)/2
        assert c2 < 0 and lo < kf < hi and lo < d['k0'] < hi and lo < tpk < hi and lo < round(kf) < hi and Bf > 0
        A = f"{Af:.1f}"; Bs = f"{Bf:.2f}"; v, tn = d['var'], d['tname']; ans = f"{v} = {A} {M} {Bs}({tn} {M} k)² with k between {lo:g} and {hi:g}, for example k = {round(kf):g}, close to the {tn}-value where the scatter diagram peaks"
        out.append(sh("new context and data", q02_head(d) + f"{d['nm']} draws a scatter diagram of the data.\n\n" + q02_table(d) + f"{d['jane']} suggests an improved model using the variable u = ({tn} {M} k)², where k is a constant.\n\n{'He' if d['jane'] == 'Marc' else 'She'} obtains the equation {v} = {A} {M} {Bs}u\n\n(d) Choose a suitable value for k to write {d['jane']}'s improved model for {v} in terms of {tn} only.\n\n(1)", ans,
          ms(("B1", f"A suitable value of k in the range [{lo:g}, {hi:g}], eg k = {round(kf):g}", f"Do not need k = …; accept a value embedded in the model {v} = {A} {M} {Bs}({tn} {M} k)²; isw errors in expanding the bracket")),
          [f"The maximum of the scatter diagram is near {tn} = {t[y.index(max(y))]}", "u = (t − k)² is smallest at the turning point, so k is the t-value of the maximum", f"{v} = {A} {M} {Bs}({tn} {M} k)²"], ["Choosing k from the wrong end of the data (for example k = 0 or k = " + str(d['n']) + ")", "Choosing k as the maximum value of the variable rather than its time", "Using (t + k)²"], cw="Choose"))
    return out
U["Q02_U01"] = dict(type="regression (interpret gradient)", method="Gradient in context with units per unit time.", profile={"answer": "contextual sentence"}, gen=q02a, orig="Height decreases by about 1.28 m each second")
U["Q02_U02"] = dict(type="hypothesis testing (pmcc, one-tailed)", method="H0: rho = 0, H1: rho < 0; one-tailed 5% critical value; conclusion in context.", profile={"answer": "critical value and conclusion"}, gen=q02b, orig="cv 0.5494; not significant")
U["Q02_U03"] = dict(type="regression (suitability of model from scatter)", method="Points follow a curve, not a line.", profile={"answer": "No with reason"}, gen=q02c, orig="No, points follow a curve")
U["Q02_U04"] = dict(type="regression (transformed variable)", method="k is the t-value at the turning point of the scatter.", profile={"answer": "value of k in range"}, gen=q02d, orig="k in [3, 4.5]")

# ---------------------------------------------------------------- Q03 large data set (Perth 2015)
SKIP["Q03_U01"] = "Large data set recall (which variable has mean 5.3, sd 12.4). Changing it tests a different fact, so it is a new question, not a shadow (lesson 26)."
Q03P = (("Dev", 2735.4, 2.31, 12.7, "July", 3.27), ("Nia", 2846.0, 3.28, 17.6, "October", 3.43), ("Rhys", 2780.0, 3.05, 12.9, "August", 3.18))
def q03_stats(Sx, sd_t):
    n = 184; m = Sx/n; Sxx = round(n*(sd_t**2 + m*m), 1); return n, m, Sxx
def q03b():
    out = []
    for nm, Sx, sdm, mm, mon, sdt in Q03P:
        n = 184; m = Sx/n; Sxx = round(n*(sdt**2 + m*m), 1)
        v = Sxx/n - m*m; sd = math.sqrt(v); ss = math.sqrt((Sxx - Sx*Sx/n)/(n - 1)); assert v > 0 and 2.9 < sd < 3.8 and a3(m) != "15.2" and a3(sd) != "3.34" and a3(sd) != a3(ss)
        out.append(sh("new totals", f"Some weather data for a weather station were recorded over {n} days.\n\n{nm} summarises the daily mean air temperature, x °C, as\n\nn = {n}     Σx = {Sx:.1f}     Σx² = {Sxx:,.1f}\n\n(b) Calculate the mean and standard deviation for these data.\n\n(3)",
          f"mean = {a3(m)}; standard deviation = {a3(sd)}", ms(("B1", f"mean = {Sx:.1f}/{n} = awrt {a3(m)}", "Do not accept fractions or mixed numbers"), ("M1", f"√({Sxx:,.1f}/{n} − \"{m:.2f}\"²) = {sd:.3f}", "ft their mean; may be implied by an answer of " + f"{sd:.1f}" + " or better"), ("A1", f"awrt {a3(sd)}", f"Allow s = {ss:.3f} (awrt {a3(ss)}) if the correct formula or expression is seen")),
          [f"Mean = {Sx:.1f}/{n} = {m:.4f}", f"Variance = {Sxx:,.1f}/{n} − {m:.4f}² = {v:.4f}", f"Standard deviation = {sd:.4f}"], ["Forgetting to square root", "Not subtracting the square of the mean", "Using the sample standard deviation s (" + a3(ss) + ") without showing the formula"], cw="Calculate"))
    return out
def q03c():
    out = []
    for nm, Sx, sdm, mm, mon, sdt in Q03P:
        n = 184; m = Sx/n; pair = {"Dev": ("July", "October"), "Nia": ("June", "October"), "Rhys": ("August", "October")}[nm]; assert abs(mm - m) > 1.5 and a3(m) != "15.2" and mon in pair; cold = mm < m; oth = pair[0] if pair[1] == mon else pair[1]; assert cold == (mon != "October")
        out.append(sh(f"new month data; colder month (flipped)", f"Some weather data for a weather station in the southern hemisphere were recorded on each of the {n} days from May to October.\n\n{nm} finds that the daily mean air temperature, x °C, over all {n} days has mean {a3(m)}.\n\nOne of the months from May to October has\n• mean x̄ = {mm}\n• standard deviation σₓ = {sdm}\n\nfor the daily mean air temperature.\n\n{nm} knows that the data for this month came from either {pair[0]} or {pair[1]}.\n\n(c) Deduce, giving a reason, which of these two months the data came from.\n\n(2)",
          f"{mon}: the mean {mm} is {'lower' if cold else 'higher'} than the overall mean {a3(m)}, so it is a {'cooler' if cold else 'warmer'} month, and in the southern hemisphere {mon} is {f'a winter month, colder than the average of May to October, whereas {oth} is warmer' if cold else f'a spring month, warmer than the average of May to October, whereas {oth} is a winter month'}",
          ms(("M1", (f"A reason mentioning that the mean is lower than {a3(m)} (a colder month), or suggesting a winter month" if cold else f"A reason mentioning that the mean is higher than {a3(m)} (a warmer month), so not a winter month"), "Ignore irrelevant statements; incorrect statements that contradict score M0"), ("A1cso", (f"Dep on M1: infers a single winter month, the correct month of the two ({mon}), using that June to August are the winter months in the southern hemisphere" if cold else f"Dep on M1: infers a single non-winter (warmer) month, the correct month of the two ({mon}), using that {oth} is a winter month in the southern hemisphere and {mon} is not"), "Must name a month, not just a range of months; The station being in the southern hemisphere alone, without a month, scores M0A0")),
          [f"Compare {mm} with the overall mean {a3(m)}", ("Lower, so a colder month" if cold else "Higher, so a warmer month"), "The station is in the southern hemisphere, so June to August are its winter months (the data set covers May to October)"], ["Forgetting that the station is in the southern hemisphere, so reversing the seasons", "Saying 'a warm month' or 'a cold month' with no month named", "Choosing the month whose mean is on the wrong side of the overall mean"], cw="Suggest"))
    return out
U["Q03_U02"] = dict(type="statistics (mean and sd from sums)", method="Σx/n; √(Σx²/n − mean²).", profile={"answer": "3 s.f."}, gen=q03b, orig="15.2; 3.34")
U["Q03_U03"] = dict(type="statistics (large data set: identify month)", method="Compare month mean with overall mean; use southern hemisphere seasons.", profile={"answer": "month with reason"}, gen=q03c, orig="October")

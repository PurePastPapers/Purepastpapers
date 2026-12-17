"""ExamKI shadows for EDX_9MA0_2020_OCTOBER_31 Paper 31 Statistics, units Q01_U01 to Q03_U03."""
from ek9 import *
import random
U = {}; SKIP = {}

# ---------- Q01 Venn diagram with four events ----------
# roles: L = left circle, M = middle ellipse, R = right circle, I = small circle inside L (not touching M)
Q01 = (
    dict(mp=dict(M="D", I="A", R="B", L="C"), PM=F(5, 10), PL=F(3, 10), ab=F(15, 100), b0=F(15, 100), a1=F(10, 100), c=F(6, 10)),
    dict(mp=dict(M="B", I="C", R="A", L="D"), PM=F(6, 10), PL=F(3, 10), ab=F(18, 100), b0=F(27, 100), a1=F(8, 100), c=F(4, 10)),
    dict(mp=dict(M="A", I="D", R="C", L="B"), PM=F(4, 10), PL=F(5, 10), ab=F(20, 100), b0=F(8, 100), a1=F(20, 100), c=F(6, 10)))
ORIG_PAIRS = {frozenset("AC"), frozenset("BD"), frozenset("CD")}
def q01_calc(d):
    PM, PL, ab, b0, a1, c = d['PM'], d['PL'], d['ab'], d['b0'], d['a1'], d['c']
    assert ab == PL*PM
    p = PM - ab - b0; q = PL - a1 - ab; r = c*p/(1 - c); s = 1 - (PL + b0 + p + r)
    assert all(v > 0 for v in (p, q, r, s)) and (p, q, r, s) != (F(9, 100), F(2, 10), F(16, 100), F(8, 100))
    assert all(v != w for v, w in zip((p, q, r, s), (F(9, 100), F(2, 10), F(16, 100), F(8, 100))))
    assert all(terminates(v) and len(dec(v)) <= 5 for v in (p, q, r, s))
    mp = d['mp']; pairs = {frozenset((mp['I'], mp['M'])), frozenset((mp['I'], mp['R'])), frozenset((mp['L'], mp['R']))}
    assert len(pairs) == 3 and pairs != ORIG_PAIRS
    return p, q, r, s, pairs
def q01_stem(d):
    mp = d['mp']; L, M, R, I = mp['L'], mp['M'], mp['R'], mp['I']
    return (f"The Venn diagram shows the probabilities associated with four events, A, B, C and D\n\n[Venn diagram: a rectangle containing circle {L} on the left, ellipse {M} in the middle and circle {R} on the right. "
            f"{L} and {M} overlap, and {M} and {R} overlap, but {L} and {R} do not overlap. A small circle {I} is drawn completely inside {L}; it does not touch {M}. "
            f"Probabilities: in {L} but not in {I} or {M}: {dec(d['a1'])}; in both {L} and {M}: {dec(d['ab'])}; in {M} only: {dec(d['b0'])}; in both {M} and {R}: p; in {R} only: r; in {I}: q; outside all the circles: s.]\n\n")
def q01a():
    out = []
    for d in Q01:
        p, q, r, s, pairs = q01_calc(d); lst = sorted("".join(sorted(x)) for x in pairs); ex = lst[0]
        out.append(sh("new diagram; different mutually exclusive pairs", q01_stem(d) + "(a) Write down any pair of mutually exclusive events from A, B, C and D\n\n(1)",
            "Any of: " + ", ".join(f"{x[0]} and {x[1]}" for x in lst),
            ms(("B1", f"One correct pair, eg {ex[0]} and {ex[1]}", "If more than one pair is given they must all be correct", f"Condone P({ex[0]} ∩ {ex[1]}) = 0 or {ex[0]} ∩ {ex[1]} = ∅", "'P(A) and P(C) are mutually exclusive' alone is B0")),
            ["Mutually exclusive events have no overlap in the Venn diagram", "Name the pairs of events that are in separate regions with no shared area"], ["Giving the probabilities rather than the events", "Naming an overlapping pair"], cw="Write down"))
    return out
def q01b():
    out = []
    for d in Q01:
        p, q, r, s, pairs = q01_calc(d); mp = d['mp']; L, M, R = mp['L'], mp['M'], mp['R']; PM, PL, ab, b0, a1, c = d['PM'], d['PL'], d['ab'], d['b0'], d['a1'], d['c']
        stem = (q01_stem(d) + f"Given that P({M}) = {dec(PM)}\n\n(b) find the value of p\n\n(1)\n\nGiven also that {L} and {M} are independent\n\n(c) find the value of q\n\n(2)\n\n"
                f"Given further that P({M}′ | {R}) = {dec(c)}\n\n(d) find\n\n(i) the value of r\n\n(ii) the value of s\n\n(4)")
        out.append(sh("new diagram and values", stem, f"p = {dec(p)}, q = {dec(q)}, r = {dec(r)}, s = {dec(s)}",
            ms(("B1", f"p = {dec(PM)} − {dec(ab)} − {dec(b0)} = {dec(p)}"),
               ("M1", f"Independence: P({L} ∩ {M}) = P({L}) × P({M}), so {dec(ab)} = P({L}) × {dec(PM)}"), ("A1cso", f"P({L}) = {dec(PL)} so q = {dec(PL)} − {dec(a1)} − {dec(ab)} = {dec(q)}", f"Using P({L}) = 1 − P({M}) scores M0A0"),
               ("M1", f"r/(r + p) = {dec(c)} with p = {dec(p)}, giving a correct equation in r"), ("A1", f"r = {dec(r)}", "Follow through their p if 0 < p < 1"),
               ("M1", f"Total probability = 1: {dec(PL)} + {dec(b0)} + {dec(p)} + {dec(r)} + s = 1", "Follow through their values"), ("A1", f"s = {dec(s)}")),
            [f"p = P({M}) − (the two other parts of {M})", f"Independence gives P({L}) = {dec(ab)}/{dec(PM)} = {dec(PL)}", f"q = P({L}) − the rest of {L}", f"P({M}′ | {R}) = r/(r + p), so r = {dec(c)}(r + p), r = {dec(r)}", f"The probabilities sum to 1, so s = {dec(s)}"],
            [f"Using P({L}) = 1 − P({M}) for independence", f"Using P({M}′ ∩ {R}) = {dec(c)} rather than a conditional probability", "Forgetting that the denominator of the conditional probability is r + p"], cw="find"))
    return out
U["Q01_U01"] = dict(type="probability (Venn diagram)", method="Mutually exclusive events do not overlap.", profile={"answer": "pair of events"}, gen=q01a, orig="A and C, or B and D, or C and D")
U["Q01_U02"] = dict(type="probability (independence, conditional)", method="p from P(B); P(A) from independence; r from conditional probability; s from total 1.", profile={"answer": "2 d.p. probabilities"}, gen=q01b, orig="p = 0.09, q = 0.2, r = 0.16, s = 0.08")

# ---------- Q02 scatter diagram, large data set, pmcc test ----------
def q02_data(seed, xr, f, ny, lo_r, hi_r, ycap, xd=1, yd=1):
    rnd = random.Random(seed)
    for _ in range(5000):
        xs = sorted(round(rnd.uniform(*xr), xd) for _ in range(15)); ys = [round(f(x) + rnd.gauss(0, ny), yd) for x in xs]
        if min(ys) < ycap[0] or max(ys) > ycap[1]: continue
        r = pearson(xs, ys)
        if lo_r <= r <= hi_r: return xs, ys, r
    raise AssertionError("no data")
def pearson(xs, ys):
    n = len(xs); mx, my = sum(xs)/n, sum(ys)/n
    return sum((x - mx)*(y - my) for x, y in zip(xs, ys))/math.sqrt(sum((x - mx)**2 for x in xs)*sum((y - my)**2 for y in ys))
def q02a():
    cfg = (("Daily Mean Temperature (°C)", "Daily Total Sunshine (hours)", 11, (11, 22), lambda x: 0.7*x - 5, 1.6, 0.8, 0.97, (0, 14), "positive"),
           ("Daily Mean Temperature (°C)", "Daily Mean Wind Speed (knots)", 12, (8, 19), lambda x: 8.0, 2.0, -0.12, 0.12, (0, 20), "no"),
           ("Daily Mean Cloud Cover (oktas)", "Daily Total Sunshine (hours)", 14, (1, 8), lambda x: 11.5 - 1.2*x, 1.2, -0.95, -0.7, (0, 14), "negative"))
    out = []
    for xn, yn, seed, xr, f, ny, lo, hi, cap, kind in cfg:
        xd = 0 if "oktas" in xn else 1; yd = 1
        xs, ys, r = q02_data(seed, xr, f, ny, lo, hi, cap, xd, yd)
        if xd == 0: assert all(1 <= x <= 8 for x in xs)
        pts = "; ".join(f"({x:g}, {y:g})" for x, y in zip(xs, ys)); assert len(xs) == 15
        r2 = pearson([float(f"{x:g}") for x in xs], [float(f"{y:g}") for y in ys])
        assert abs(r2 - r) < 1e-9
        assert (kind == "positive" and r2 > 0.5) or (kind == "no" and abs(r2) < 0.15) or (kind == "negative" and r2 < -0.5)
        if kind == "no": ans, row, note = "No correlation", "No correlation (or zero correlation, or no linear relationship)", "Do not accept 'negative' or 'positive'"
        else:
            w = "Positive" if kind == "positive" else "Negative"
            ans, row, note = (w + " (strong)" if kind == "negative" else w), w, f"Allow 'strong {w.lower()}' / '{w.lower()} correlation'"
        sc = ms(("B1", row, note, "'Positive skew' and 'negative skew' are B0"))
        out.append(sh("new scatter data; " + kind + " correlation" if kind != "no" else "new scatter data; no correlation", f"A random sample of 15 days is taken from some weather data for a weather station.\n\nThe scatter diagram in Figure 1 displays the values of two of the variables for these 15 days.\n\n[Figure 1: scatter diagram with x = {xn} on the horizontal axis and y = {yn} on the vertical axis. The 15 points (x, y) are: {pts}.]\n\n(a) Describe the correlation.\n\n(1)",
            ans, sc, ["Look at how y changes as x increases for the 15 points", f"Points are {'rising from lower left to upper right' if kind == 'positive' else 'falling from upper left to lower right' if kind == 'negative' else 'scattered with no pattern'}"], ["Describing the shape of a distribution (skew) instead of correlation", "Reading the axes the wrong way round"], cw="Describe"))
    return out
U["Q02_U01"] = dict(type="statistics (scatter diagram)", method="Describe the correlation from the scatter diagram.", profile={"answer": "word"}, gen=q02a, orig="Negative")
SKIP["Q02_U02"] = "Large data set recall (which variable and its units for Perth). Changing it tests a different fact, so it is a new question, not a shadow (lesson 26)."

def q02cd():
    cfg = (("Kiran", "Daily Mean Cloud Cover", "Daily Total Sunshine", 25, -0.431, "On a random day at Heathrow the Daily Mean Cloud Cover was 7 oktas", "the number of hours of sunshine", "lower", "high cloud cover and r < 0 (more cloud, less sunshine)"),
           ("Maya", "Daily Mean Temperature", "Daily Total Sunshine", 20, 0.468, "On a random day at Heathrow the Daily Mean Temperature was 21 °C", "the number of hours of sunshine", "higher", "high temperature and r > 0 (warmer days tend to be sunnier)"),
           ("Joe", "Daily Mean Cloud Cover", "Daily Maximum Relative Humidity", 40, 0.352, "On a random day at Heathrow the Daily Mean Cloud Cover was 8 oktas", "the Daily Maximum Relative Humidity", "higher", "high cloud cover and r > 0 (more cloud, higher humidity)"))
    out = []
    for nm, v1, v2, n, r, day, what, dirn, why in cfg:
        cv = pmcc_cv(n, 0.025); assert abs(r) > cv and cv != 0.361
        sg = "−" if r < 0 else ""
        stem = (f"{nm} believes that there is a correlation between {v1} and {v2} at Heathrow.\n\n{'She' if nm == 'Maya' else 'He'} calculates the product moment correlation coefficient between these two variables for a random sample of {n} days and obtains r = {r:.3f}\n\n"
                f"(c) Carry out a suitable test to investigate {nm}'s belief at a 5% level of significance.\nState clearly\n• your hypotheses\n• your critical value\n\n(3)\n\n{day}\n\n(d) Comment on {what} you would expect on that day, giving a reason for your answer.\n\n(1)")
        concl = f"r = {r:.3f} {'<' if r < 0 else '>'} {'−' if r < 0 else ''}{cv:.4f}, so reject H₀: there is evidence of a correlation between {v1} and {v2}"
        out.append(sh("new variables; two-tailed; " + ("negative r" if r < 0 else "positive r"), stem,
            f"(c) H₀: ρ = 0, H₁: ρ ≠ 0; critical value ±{cv:.4f}; {concl}. (d) Expect {dirn} than average: {why}",
            ms(("B1", "H₀: ρ = 0, H₁: ρ ≠ 0", "Hypotheses in words 'no correlation' / 'there is correlation' are acceptable as two-tailed"),
               ("M1", f"Critical value ±{cv:.4f}", f"Allow +{cv:.4f} or −{cv:.4f}; if their hypotheses are one-tailed allow the one-tailed value {pmcc_cv(n, 0.05):.4f}"),
               ("A1", f"Correct conclusion in context: {concl}", "Condone an incorrect inequality if H₀ is rejected; do not accept contradictory statements"),
            ("B1", f"(d) {dirn.capitalize()} {what.replace('the ', '')} than average", f"Reason: {why}")),
            [f"Two-tailed: 'believes there is a correlation'", f"Critical value for n = {n} at 5% (two-tailed) is {cv:.4f}", f"|r| = {abs(r):.3f} > {cv:.4f}, so significant", f"Use the sign of r to comment: {why}"],
            ["Using a one-tailed test because of the sign of r (examiner report)", "Not giving the conclusion in context", "Commenting without referring to the sign of r or the given value"], cw="Carry out; Comment"))
    return out
U["Q02_U03"] = dict(type="hypothesis testing (pmcc)", method="Two-tailed pmcc test; then interpret sign of r for a given value.", profile={"answer": "hypotheses, critical value 4 d.p., conclusion, comment"}, gen=q02cd, orig="H0: rho = 0, H1: rho ≠ 0; cv ±0.361; significant; sunshine low")

# ---------- Q03 box plot, summary statistics ----------
Q03 = (dict(n=25, who="a group of 25 people", act="assembling a flat-pack shelf", nm="Priya", pair=("Sam", "Dev"), mn=9, q1=17, med=24, q3=31, wh=47, outs=(56, 71), k=2, cnt=2, seed=3),
       dict(n=29, who="a group of 29 people", act="solving a jigsaw puzzle", nm="Omar", pair=("Lucy", "Raj"), mn=12, q1=21, med=27, q3=36, wh=55, outs=(60, 66), k=3, cnt=0, seed=4),
       dict(n=23, who="a group of 23 people", act="completing an online quiz", nm="Ines", pair=("Tom", "Zoe"), mn=7, q1=12, med=15, q3=18, wh=24, outs=(28, 30, 34), k=2, cnt=1, seed=5))
_cache = {}
def q03_build(i):
    if i in _cache: return _cache[i]
    d = Q03[i]; n = d['n']; rnd = random.Random(d['seed']); no = len(d['outs'])
    pq1, pm, pq3, pw = -(-n//4), (n + 1)//2, -(-3*n//4), n - no
    fixed = {1: d['mn'], pq1: d['q1'], pm: d['med'], pq3: d['q3'], pw: d['wh']}
    for j, o in enumerate(d['outs']): fixed[pw + 1 + j] = o
    pos = sorted(fixed); assert [fixed[p] for p in pos] == sorted(fixed.values())
    iqr = d['q3'] - d['q1']; assert d['wh'] <= d['q3'] + 1.5*iqr < min(d['outs']) and d['mn'] >= d['q1'] - 1.5*iqr
    vis = set(fixed.values())
    for _ in range(400000):
        xs = []
        for a, b in zip(pos, pos[1:]):
            xs.append(fixed[a]); xs += sorted(rnd.randrange(int(fixed[a]*2), int(fixed[b]*2) + 1)/2 for _ in range(b - a - 1))
        xs.append(fixed[pos[-1]]); assert len(xs) == n
        S = sum(F(x) for x in xs); mean = S/n
        if (mean*10).denominator != 1: continue
        mu = float(mean); Sxx = sum(F(x)*F(x) for x in xs); var = float(Sxx/n - mean*mean); sd = math.sqrt(var)
        if not (mu - d["med"] >= 1.0 and sd > mu - d['med'] and 0 < var): continue
        if xs[pm] == xs[pm - 1]: continue
        thr = mu + d['k']*sd; cnt = sum(1 for x in xs if x > thr)
        if cnt != d['cnt'] or any(abs(x - thr) < 0.5 for x in xs): continue
        if cnt != sum(1 for x in vis if x > thr): continue
        if (d['k'] == 3 and a3(sd) == "12.1") or float(mean) == 22.5: continue
        break
    else: raise AssertionError("no dataset")
    mu = float(mean); Sx = F(S); Sxx = sum(F(x)*F(x) for x in xs)
    cands = [b/2 for b in range(int(2*d['med']) + 1, int(2*mu)) if (2*mu - b/2) > b/2 and abs(2*mu - b/2 - mu) < sd and abs(b/2 - mu) < sd]
    assert cands; b = cands[len(cands)//2]; a = round(2*mu - b, 6)
    assert b > d['med'] and a > b and abs(a + b - 2*mu) < 1e-9 and abs(a - mu) < sd and abs(b - mu) < sd and (a, b) != (24, 21)
    _cache[i] = (d, xs, Sx, Sxx, mean, mu, sd, thr, cnt, a, b); return _cache[i]
def q03_ctx(d):
    no = len(d['outs']); ol = " and ".join(str(o) for o in d['outs']) if no == 2 else ", ".join(str(o) for o in d['outs'][:-1]) + " and " + str(d['outs'][-1])
    return (f"Each member of {d['who']} was timed when {d['act']}.\n\nThe time taken, x minutes, for each member of the group was recorded.\n\nThese times are summarised in the following box and whisker plot.\n\n"
            f"[Box and whisker plot of Time (x minutes) on an axis from 0 to 80: the left whisker starts at {d['mn']}; the lower quartile is {d['q1']}; the median is {d['med']}; the upper quartile is {d['q3']}; the right whisker ends at {d['wh']}; the {no} outliers are marked with a cross at {ol}.]\n\n")
def q03a():
    out = []
    for i, _ in enumerate(Q03):
        d = Q03[i]; q03_build(i); rg = max(d['outs']) - d['mn']; assert rg != 61 and rg != d['wh'] - d['mn']
        out.append(sh("new box plot", q03_ctx(d) + "(a) Find the range of the times.\n\n(1)", f"{rg} minutes", ms(("B1", f"{max(d['outs'])} − {d['mn']} = {rg}", f"{rg} only; {d['wh'] - d['mn']} (ignoring the outliers) is B0")),
            [f"Highest value = {max(d['outs'])} (the highest outlier)", f"Lowest value = {d['mn']}"], [f"Using the end of the whisker ({d['wh']}) and ignoring the outliers (examiner report: a common error)"], cw="Find"))
    return out
def q03b():
    out = []
    for i, _ in enumerate(Q03):
        d = Q03[i]; q03_build(i); iq = d['q3'] - d['q1']; assert iq != 11
        out.append(sh("new box plot", q03_ctx(d) + "(b) Find the interquartile range of the times.\n\n(1)", f"{iq} minutes", ms(("B1", f"{d['q3']} − {d['q1']} = {iq}")),
            [f"IQR = upper quartile − lower quartile"], ["Using the range or the median", "Subtracting the whisker ends"], cw="Find"))
    return out
def q03c():
    out = []
    for i, _ in enumerate(Q03):
        d, xs, Sx, Sxx, mean, mu, sd, thr, cnt, a, b = q03_build(i); n = d['n']; k = d['k']; m = d['med']; p1, p2 = d['pair']; z = xs[(n + 1)//2]; assert n % 2 == 1 and z > m and xs[(n + 1)//2 - 1] == m
        vals_above = [x for x in sorted(set(d['outs'] + (d['wh'],))) if x > thr]
        if cnt == 0: why = f"No outliers: the largest value is {max(d['outs'])}, which is not more than {thr:.1f}"
        else: why = f"{cnt} outlier{'s' if cnt > 1 else ''}: {' and '.join(str(v) for v in vals_above)} {'is' if cnt == 1 else 'are'} more than {thr:.1f}, and no other value is"
        stem = (q03_ctx(d) + f"For these {n} people Σx = {dec(Sx)} and Σx² = {dec(Sxx)}\n\n(c) calculate the mean time taken to complete the task,\n\n(1)\n\n(d) calculate the standard deviation of the times taken to complete the task.\n\n(2)\n\n"
                f"{d['nm']} defines an outlier as a value more than {k} standard deviations above the mean.\n\n(e) State how many outliers {d['nm']} would say there are in these data, giving a reason for your answer.\n\n(1)\n\n"
                f"{p1} and {p2} also completed the task in a minutes and b minutes respectively, where a > b.\nThe median of the other {n} times is {dec(m)} minutes and the next largest time after the median is {dec(z)} minutes.\nWhen their times are included with the data of the other {n} people\n• the median time increases\n• the mean time does not change\n\n"
                f"(f) Suggest a possible value for a and a possible value for b, explaining how your values satisfy the above conditions.\n\n(3)\n\n(g) Without carrying out any further calculations, explain why the standard deviation of all {n + 2} times will be lower than your answer to part (d).\n\n(1)")
        ans = f"(c) {dec(mean)}; (d) {a3(sd)}; (e) {why[0].upper() + why[1:]}; (f) e.g. a = {dec(a)}, b = {dec(b)}; (g) both new values are within 1 standard deviation of the mean"
        sdn = math.sqrt(float(Sxx - Sx*Sx/n)/(n - 1))
        out.append(sh("new data; " + f"outlier rule {k}σ gives {cnt}", stem, ans,
            ms(("B1", f"(c) {dec(mean)}", f"Allow exact equivalent"),
            ("M1", f"(d) √({dec(Sxx)}/{n} − {dec(mean)}²) = √{float(Sxx/n - mean*mean):.4f}", "A correct expression including the square root; allow awrt " + f"{float(Sxx/n - mean*mean):.1f} or better; ft their mean"), ("A1", f"(d) awrt {a3(sd)}", f"Allow use of s = {a3(sdn)}"),
            ("B1ft", f"(e) {dec(mean)} + {k} × {a3(sd)} = {thr:.1f} gives {cnt} outlier{'s' if cnt != 1 else ''}; {why}", "ft their mean and standard deviation, compatible conclusion"),
            ("M1", f"(f) The new median is the smaller of {dec(z)} and b, so the median increases only if b > {dec(m)}; both values must be greater than {m}"), ("M1", f"(f) Mean unchanged, so a + b = 2 × {dec(mean)} = {dec(2*mean)}"), ("A1", f"(f) A valid pair, eg a = {dec(a)}, b = {dec(b)}, with some attempt to explain", f"Both greater than {m} and sum {dec(2*mean)}; values need not be integers"),
            ("B1", f"(g) Both values are less than 1 standard deviation ({a3(sd)}) from the mean ({dec(mean)}), so the standard deviation decreases", "'Close to the mean' alone is B0")),
            [f"Mean = {dec(Sx)}/{n} = {dec(mean)}", f"Standard deviation = √({dec(Sxx)}/{n} − {dec(mean)}²) = {sd:.4f}", f"Outlier boundary: {dec(mean)} + {k} × {sd:.4f} = {thr:.3f}", f"New median is the smaller of {dec(z)} and b: it increases only if both new values are above {m}", f"Mean unchanged: a + b = {dec(2*mean)}", f"Choose a = {dec(a)}, b = {dec(b)}: both within {sd:.1f} of the mean {dec(mean)}"],
            [f"Using the median ({m}) instead of the mean in the outlier boundary", "Forgetting to square the mean or take the square root", "Choosing values with the right sum but one of them below the median", "Saying the new values are 'close to the mean' without comparing with the standard deviation"], cw="calculate; State; Suggest"))
    return out
U["Q03_U01"] = dict(type="statistics (box plot)", method="Range = highest outlier − lowest value.", profile={"answer": "integer"}, gen=q03a, orig="61")
U["Q03_U02"] = dict(type="statistics (box plot)", method="IQR = Q3 − Q1.", profile={"answer": "integer"}, gen=q03b, orig="11")
U["Q03_U03"] = dict(type="statistics (summary statistics, outliers, adding data)", method="Mean, sd from sums; outlier rule; add two values keeping the mean and raising the median.", profile={"givens": "decimals to 0.5", "answer": "mean 1 d.p., sd 3 s.f."}, gen=q03c, orig="22.5; 12.1; 1 outlier; a = 24, b = 21")

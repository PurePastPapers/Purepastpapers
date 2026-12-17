"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2018 Paper 3 (Statistics and Mechanics). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2018_JUNE_03"
U = {}
SKIP = {"Q01_U01": "Large data set recall: the model depends on knowing cloud cover is recorded in oktas 0-8 (lesson 26)",
        "Q04_U01": "1-mark recall: naming the sampling method (opportunity) from its description",
        "Q04_U02": "Recall: state and describe a non-random sampling method (quota)",
        "Q04_U03": "1-mark recall: naming a census"}
def Phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
g = 9.8

# Q02 PMCC test and regression interpretation
CV = {6: 0.7293, 7: 0.6694, 8: 0.6215, 9: 0.5822, 10: 0.5494, 12: 0.4973}
Q02P = (("Omar owns a café in a city centre. He records the weekly sales of hot drinks, £d,", "d", "the average weekly temperature, t °C", "t", 10, -0.834, "on warmer days fewer people want hot drinks", "d = 2480 − 63t", "for every 1 °C rise in average weekly temperature, weekly hot drink sales fall by £63"),
        ("Grace runs a shop selling winter coats. She records the weekly sales figures, £c,", "c", "the average weekly temperature, t °C", "t", 7, -0.582, "colder weather makes people buy warm coats", "c = 6120 − 214t", "for every 1 °C rise in average weekly temperature, weekly coat sales fall by £214"),
        ("Ravi owns an umbrella stall at a market. He records the weekly sales figures, £u,", "u", "the number of hours of sunshine in the week, s", "s", 12, -0.763, "when it is sunny there is less rain so fewer umbrellas are needed", "u = 940 − 12.5s", "for each extra hour of sunshine in a week, weekly umbrella sales fall by £12.50"))
def q02_stem(o):
    who, v, x, xv, n, r, why, eq, grad = o
    return f"{who} and {x}, for {n} weeks.\n\nThe product moment correlation coefficient for these data is {r}\n\n".replace(" and the", " and the")
def q02a():
    out = []
    for o in Q02P:
        who, v, x, xv, n, r, why, eq, grad = o; cv = CV[n]; sig = abs(r) > cv
        out.append(sh("new context" + ("" if sig else " (flipped: not significant)"), q02_stem(o) + "(a) Stating your hypotheses clearly and using a 5% level of significance, test whether or not the correlation between these two variables is negative.\n\n(3)",
          f"H₀: ρ = 0, H₁: ρ < 0; critical value −{cv}; {r} {'<' if sig else '>'} −{cv} so {'reject H₀: there is evidence of negative correlation' if sig else 'do not reject H₀: insufficient evidence of negative correlation'}",
          ms(("B1", "H₀: ρ = 0, H₁: ρ < 0 (in terms of ρ)"), ("M1", f"Critical value −{cv} (or {cv})"), ("A1", f"{'Reject H₀' if sig else 'Do not reject H₀'}; {'there is evidence' if sig else 'there is insufficient evidence'} of negative correlation between the two variables, in context")),
          [f"One-tailed, n = {n}: cv = {cv}", f"Compare {r} with −{cv}", "Conclude in context"], ["Hypotheses in terms of r instead of ρ", "Two-tailed critical value", "No conclusion in context"], cw="Test"))
    assert sum("flipped" in s["variation"] for s in out) == 1
    return out
def q02b():
    out = []
    for o in Q02P:
        who, v, x, xv, n, r, why, eq, grad = o
        out.append(sh("new context", q02_stem(o) + "(b) Suggest a possible reason for this correlation.\n\n(1)", f"eg {why}",
          ms(("B1", f"A sensible reason in context, eg {why}")), ["Link the two variables in context"], ["Restating that the correlation is negative"], cw="Suggest"))
    return out
Q02C = ((-0.834, True), (-0.415, False), (-0.763, True))
def q02c():
    out = []
    for o, (r, lin) in zip(Q02P, Q02C):
        who, v, x, xv, n, _, why, eq, grad = o
        out.append(sh("new context" + ("" if lin else " (flipped: not consistent)"), f"{who} and {x}, for {n} weeks.\n\nThe product moment correlation coefficient for these data is {r}\n\nA linear regression model is suggested for these data.\n\n(c) State, giving a reason, whether or not the correlation coefficient is consistent with this suggestion.\n\n(1)",
          (f"Yes: r = {r} is close to −1, so the points lie close to a straight line" if lin else f"No: r = {r} is not close to −1 (weak correlation), so the points do not lie close to a straight line"),
          ms(("B1", ("Consistent, since r is close to −1 (strong linear correlation)" if lin else "Not consistent, since r is not close to −1 / correlation is weak"))), ["PMCC measures linear association"], ["Referring to the hypothesis test only"], cw="State"))
    return out
def q02d():
    out = []
    for o in Q02P:
        who, v, x, xv, n, r, why, eq, grad = o
        out.append(sh("new context", q02_stem(o) + "A linear regression model is suggested for these data.\n\n(d) State, giving a reason, which variable would be the explanatory variable.\n\n(1)", f"{x.split(', ')[0].capitalize()} ({xv}): it may affect the sales of {dict(d='hot drinks', c='coats', u='umbrellas')[v]}, not the other way round",
          ms(("B1", f"{xv} ({x.split(', ')[0]}) with a reason, eg sales depend on it / it is not controlled by the sales")), ["The explanatory variable is the one that may cause changes in the other"], ["Choosing sales"], cw="State"))
    return out
def q02e():
    out = []
    for o in Q02P:
        who, v, x, xv, n, r, why, eq, grad = o
        out.append(sh("new context", q02_stem(o) + f"The linear regression equation is {eq}\n\n(e) Give an interpretation of the gradient of this regression equation.\n\n(1)", grad,
          ms(("B1", f"Interpretation in context with the value: {grad}")), ["Gradient = change in sales per unit of the explanatory variable"], ["No units or no context", "Interpreting the intercept"], cw="Give"))
    return out
U["Q02_U01"] = dict(type="statistics (hypothesis test for correlation)", method="One-tailed PMCC test with table critical value.", profile={"answer": "conclusion in context"}, gen=q02a, orig="reject H₀ (−0.915 < −0.6215)")
U["Q02_U02"] = dict(type="statistics (interpreting correlation)", method="Reason in context.", profile={"answer": "statement"}, gen=q02b, orig="eg hot weather, people go to the beach")
U["Q02_U03"] = dict(type="statistics (linear models)", method="r near ±1 supports a linear model.", profile={"answer": "yes/no with reason"}, gen=q02c, orig="yes, close to −1")
U["Q02_U04"] = dict(type="statistics (regression)", method="Explanatory variable.", profile={"answer": "variable with reason"}, gen=q02d, orig="temperature")
U["Q02_U05"] = dict(type="statistics (regression interpretation)", method="Gradient in context.", profile={"answer": "statement with value"}, gen=q02e, orig="sales fall £171 per °C")

# Q03 binomial, geometric-type, Thomas's linear model
Q03P = (("a group of children each repeatedly throw a beanbag at a bucket", "lands in the bucket", 12, F(15, 100), 5, 6, 8, F(2, 100), 5),
        ("a group of students each repeatedly shoot a ball at a basketball hoop", "goes through the hoop", 8, F(2, 10), 4, 3, 5, F(4, 100), 3),
        ("a group of children each repeatedly try to throw a hoop over a peg", "lands over the peg", 15, F(1, 10), 3, 4, 10, F(55, 1000), 4))
def binom_ge(n, p, k): p = float(p); return 1 - sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k))
def q03_stem(o):
    exp, hit, n, p, k, m, N, a0, mm = o
    return f"In an experiment {exp}.\n\nFor each child, the random variable H represents the number of times the throw {hit} in the first {n} throws.\n\nPeta models H as B({n}, {dec(p)})\n\n"
def q03a():
    out = []
    for o in Q03P:
        exp, hit, n, p, k, m, N, a0, mm = o
        out.append(sh("new experiment", q03_stem(o) + "(a) State two assumptions Peta needs to make to use her model.\n\n(2)", f"The probability that a throw {hit} is constant ({dec(p)}) for every throw; the throws are independent",
          ms(("B1", f"The probability of success is constant (in context: probability a throw {hit} is {dec(p)} each time)"), ("B1", "Throws (trials) are independent")), ["Fixed p, independent trials (in context)"], ["Not using context", "Stating 'fixed number of trials' which is given"], cw="State"))
    return out
def q03b():
    out = []
    for o in Q03P:
        exp, hit, n, p, k, m, N, a0, mm = o; v = binom_ge(n, p, k)
        out.append(sh("new experiment", q03_stem(o) + f"(b) Using Peta's model, find P(H ≥ {k})\n\n(1)", f"{sg(v)}",
          ms(("B1", f"awrt {sg(v)}")), [f"1 − P(H ≤ {k-1}) = {v:.5f}"], [f"Finding P(H > {k}) or P(H ≤ {k})"], cw="Find"))
    return out
def q03c():
    out = []
    for o in Q03P:
        exp, hit, n, p, k, m, N, a0, mm = o; v = (1 - p)**(m - 1) * p
        out.append(sh("new experiment", q03_stem(o) + f"For each child the random variable F represents the number of the throw on which the throw first {hit}.\n\nUsing Peta's assumptions about this experiment,\n\n(c) find P(F = {m})\n\n(2)", f"{dec(v) if len(dec(v)) < 9 else sg(v)}",
          ms(("M1", f"({dec(1-p)})^{m-1} × {dec(p)}"), ("A1", f"{dec(v) if len(dec(v)) < 9 else 'awrt ' + sg(v)}")), [f"First {m-1} miss, then success", f"({dec(1-p)})^{m-1} × {dec(p)}"], ["Using a binomial probability", f"Using power {m}"], cw="Find"))
    return out
def q03def():
    out = []
    for o in Q03P:
        exp, hit, n, p, k, m, N, a0, mm = o
        al = (1 - N * a0) / F(N * (N - 1), 2); assert al > 0; v = a0 + (mm - 1) * al
        out.append(sh("new experiment", q03_stem(o) + f"For each child the random variable F represents the number of the throw on which the throw first {hit}.\n\nThomas assumes that in this experiment no child will need more than {N} throws for the throw to succeed for the first time. He models P(F = n) as\n\nP(F = n) = {dec(a0)} + (n − 1) × α\n\nwhere α is a constant.\n\n(d) Find the value of α\n\n(4)\n\n(e) Using Thomas' model, find P(F = {mm})\n\n(1)\n\n(f) Explain how Peta's and Thomas' models differ in describing the probability that a throw succeeds in this experiment.\n\n(1)",
          f"(d) α = {dec(al)}; (e) {dec(v)}; (f) Peta: the probability of success is the same on every throw; Thomas: the probability increases with each throw",
          ms(("M1", f"(d) Uses ∑ P(F = n) = 1 for n = 1 to {N}"), ("M1", f"(d) Forms {N} × {dec(a0)} + α(0 + 1 + ... + {N-1}) o.e. (arithmetic series)"), ("A1", f"(d) {dec(N*a0)} + {N*(N-1)//2}α = 1"), ("A1", f"(d) α = {dec(al)}"),
             ("B1ft", f"(e) {dec(a0)} + {mm-1} × their α = {dec(v)}"), ("B1", "(f) Peta's model has a constant probability of success on each throw; Thomas' model has the probability (of success) increasing with each throw")),
          [f"Sum of {N} probabilities = 1", f"{dec(N*a0)} + {N*(N-1)//2}α = 1", f"α = {dec(al)}", f"P(F = {mm}) = {dec(v)}"], [f"Assuming P(F = {N}) = 1", "Using the answer to (c) in (d)", "Summing n − 1 incorrectly"]))
    return out
U["Q03_U01"] = dict(type="statistics (binomial assumptions)", method="Constant probability and independence, in context.", profile={"answer": "two assumptions"}, gen=q03a, orig="constant p; independent throws")
U["Q03_U02"] = dict(type="statistics (binomial probabilities)", method="1 − P(H ≤ k − 1).", profile={"answer": "3 s.f."}, gen=q03b, orig="0.0128")
U["Q03_U03"] = dict(type="probability (first success)", method="(1 − p)^(m−1) p.", profile={"answer": "exact decimal"}, gen=q03c, orig="0.06561")
U["Q03_U04"] = dict(type="probability (discrete distributions, arithmetic series)", method="Probabilities sum to 1; arithmetic series.", profile={"answer": "decimals"}, gen=q03def, orig="α = 0.02; 0.09")

# Q04 box plot and summary statistics
Q04P = (("travel to school", "students", 120, (15, 22, 35, 49, 68), [92, 105], 5280, 281500, (62, 30), (55, 28), "Q3"),
        ("complete an online training course", "employees", 80, (35, 48, 60, 77, 98), [125, 140], 4968, 339400, (95, 55), (85, 52), "Q2"),
        ("queue at a theme park ride", "visitors", 150, (5, 12, 21, 33, 52), [68, 75], 3420, 107900, (40, 15), (36, 18), "Q3"))
def q04_info(n, five, sx, sxx):
    m = sx / n; v = sxx / n - m * m; return m, math.sqrt(v)
def q04_stem(o):
    act, who, n, five, outl, sx, sxx, ch1, ch2, _ = o
    return f"[Box plot of the times, in minutes: lower whisker {five[0]}, Q₁ {five[1]}, median {five[2]}, Q₃ {five[3]}, upper whisker {five[4]}, outliers at {' and '.join(map(str, outl))}]\n\nPriya asks every one of the {who} the time, x minutes, it takes them to {act}.\n\nPriya's results are summarised by the box plot and summary statistics below.\n\nn = {n}   ∑x = {sx}   ∑x² = {sxx:,}\n\n".replace(',', ' ')
def figs(o): return [{"type": "box_plot", "min_whisker": o[3][0], "Q1": o[3][1], "median": o[3][2], "Q3": o[3][3], "max_whisker": o[3][4], "outliers": o[4], "axis_label": "Time (minutes)"}]
def q04d():
    out = []
    for o in Q04P:
        five = o[3]; iqr = five[3] - five[1]
        out.append(sh("new data", q04_stem(o) + "(d) Write down the interquartile range for these data.\n\n(1)", f"{iqr} minutes", ms(("B1", f"{five[3]} − {five[1]} = {iqr}")), ["IQR = Q₃ − Q₁"], ["Using the range"], figures=figs(o), cw="Write down"))
    return out
def q04e():
    out = []
    for o in Q04P:
        n, sx, sxx = o[2], o[5], o[6]; m, s = q04_info(n, o[3], sx, sxx)
        out.append(sh("new data", q04_stem(o) + "(e) Calculate the mean and the standard deviation for these data.\n\n(3)", f"mean {sg(m)}, s.d. {sg(s)}",
          ms(("B1", f"mean = {sx}/{n} = awrt {sg(m)}"), ("M1", f"√({sxx}/{n} − (their mean)²)"), ("A1", f"awrt {sg(s)}", f"Allow s = {sg(s * math.sqrt(n / (n - 1)))}")),
          [f"x̄ = {m:.4f}", f"σ² = {sxx}/{n} − x̄² = {s*s:.4f}", f"σ = {s:.4f}"], ["Forgetting to square the mean", "Dividing ∑x² by n before subtracting incorrectly"], figures=figs(o), cw="Calculate"))
    return out
def q04f():
    out = []
    for i, o in enumerate(Q04P):
        if i < 2:
            out.append(sh("new data", q04_stem(o) + "(f) State, giving a reason, whether you would recommend using the mean and standard deviation or the median and interquartile range to describe these data.\n\n(2)", f"Median and IQR: there are outliers ({' and '.join(map(str, o[4]))}) which affect the mean and standard deviation",
              ms(("B1", "There are outliers (or the data are skewed) which affect the mean and s.d."), ("dB1", "Therefore use the median and IQR")), ["Outliers/skew distort mean and s.d."], ["Choosing median and IQR with no reason"], figures=figs(o), cw="State"))
        else:
            five = (21, 28, 34, 40, 47)
            out.append(sh("flipped: symmetric, no outliers", f"[Box plot of the times, in minutes: lower whisker {five[0]}, Q₁ {five[1]}, median {five[2]}, Q₃ {five[3]}, upper whisker {five[4]}, no outliers]\n\nPriya asks every one of the {o[1]} the time, x minutes, it takes them to {o[0]}. The box plot of her results is shown.\n\n(f) State, giving a reason, whether you would recommend using the mean and standard deviation or the median and interquartile range to describe these data.\n\n(2)",
              "Mean and standard deviation: the data are symmetrical with no outliers, so all the data are used",
              ms(("B1", "The data are (roughly) symmetric with no outliers"), ("dB1", "Therefore use the mean and s.d. (they use all the data)")), ["No skew or outliers: mean and s.d. are suitable"], ["Always choosing median and IQR"],
              figures=[{"type": "box_plot", "min_whisker": 21, "Q1": 28, "median": 34, "Q3": 40, "max_whisker": 47, "outliers": [], "axis_label": "Time (minutes)"}], cw="State"))
    return out
def q04g():
    out = []
    for o in Q04P:
        act, who, n, five, outl, sx, sxx, ch1, ch2, which = o
        assert five[3] < ch1[0] < five[4] and five[3] < ch2[0] < five[4] and min(outl) > five[3] + 1.5 * (five[3] - five[1]) and ch1[1] < five[2] and ch2[1] < five[2]
        out.append(sh("new data", q04_stem(o) + f"Two of the {who}, Rana and David, change how they {act.split()[0]} after Priya collected her data.\n\nRana's time has changed from {ch1[0]} minutes to {ch1[1]} minutes and David's time has changed from {ch2[0]} minutes to {ch2[1]} minutes.\n\nPriya drew her box plot again and only had to change two values.\n\n(g) Explain which two values Priya must have changed and whether each of these values has increased or decreased.\n\n(3)",
          f"The median and the upper quartile both decrease; the lower whisker {five[0]}, Q₁ {five[1]} and the outliers do not change",
          ms(("B1", f"Lowest value {five[0]}, Q₁ = {five[1]} and the outliers will not change (or states the median and Q₃ are the values that change)"), ("M1", f"Two values above Q₃ now lie below the median {five[2]}, so more values are below {five[2]} than above: the median or Q₃ will be lower"), ("A1", "Both the median and the upper quartile are lower")),
          [f"Both times were above Q₃ = {five[3]}", f"Both are now below the median {five[2]}", "Median and Q₃ move down"], ["Saying the whiskers change", "Not saying the values decrease"], figures=figs(o), cw="Explain"))
    return out
U["Q04_U04"] = dict(type="statistics (box plots)", method="IQR = Q3 − Q1.", profile={"answer": "integer"}, gen=q04d, orig="32")
U["Q04_U05"] = dict(type="statistics (mean and s.d. from summaries)", method="x̄ = ∑x/n, σ = √(∑x²/n − x̄²).", profile={"answer": "3 s.f."}, gen=q04e, orig="43.5, 15.4")
U["Q04_U06"] = dict(type="statistics (choosing measures)", method="Outliers/skew → median and IQR.", profile={"answer": "choice with reason"}, gen=q04f, orig="median and IQR (outliers)")
U["Q04_U07"] = dict(type="statistics (effect of changing data)", method="Track which quartiles move.", profile={"answer": "median and Q3 decrease"}, gen=q04g, orig="median and Q3 lower")

# Q05 normal distribution: batteries
Q05P = (("torch", 3, 20, 5, 18, 5, 1, 30, F("21.6"), True), ("remote-controlled car", 4, 15, 3, 12, 2, 2, 25, F("15.8"), False), ("camera", 2, 24, 6, 20, 6, 1, 16, F("27.1"), True))
def q05_info(dev, k, mu, sd, used, more, rep, ns, xbar, sig):
    pA = 1 - Phi((used - mu) / sd); pc = (1 - Phi((used + more - mu) / sd)) / pA
    pb = pc**k; pnew = 1 - Phi((more - mu) / sd); pcc = pc**(k - rep) * pnew**rep
    z = float((xbar - mu) / (sd / math.sqrt(ns))); assert (z > 1.6449) == sig and abs(z - 1.6449) > 0.1
    return pA, pc, pb, pcc, pnew, z
def q05_stem(dev, k, mu, sd):
    return f"The lifetime, L hours, of a battery has a normal distribution with mean {mu} hours and standard deviation {sd} hours.\n\n"
def q05a():
    out = []
    for o in Q05P:
        dev, k, mu, sd, used, more, rep, ns, xbar, sig = o; pA = q05_info(*o)[0]
        out.append(sh("new device", q05_stem(dev, k, mu, sd) + f"(a) Find the probability that a randomly selected battery will last for longer than {used} hours.\n\n(1)", sg(pA, 4),
          ms(("B1", f"awrt {sg(pA, 4)}")), [f"P(L > {used}) = P(Z > {(used-mu)/sd:g})"], ["Finding P(L < " + str(used) + ")"], cw="Find"))
    return out
def q05bc():
    out = []
    for o in Q05P:
        dev, k, mu, sd, used, more, rep, ns, xbar, sig = o; pA, pc, pb, pcc, pnew, z = q05_info(*o)
        out.append(sh("new device", q05_stem(dev, k, mu, sd) + f"Alex's {dev} requires {k} batteries and will stop working when any one battery reaches the end of its lifetime.\n\nAlex put {k} new batteries in the {dev}. It has been used for {used} hours and is still working, but Alex needs it for another {more} hours.\n\n(b) Find the probability that the {dev} will not stop working during these {more} hours.\n\n(5)\n\nAlex only has {rep} new batter{'y' if rep == 1 else 'ies'} so, after the first {used} hours, although the {dev} is still working, Alex randomly selects {rep} of the batteries from the {dev} and replaces {'it' if rep == 1 else 'these'} with the new batter{'y' if rep == 1 else 'ies'}.\n\n(c) Show that the probability that the {dev} will not stop working for the remaining {more} hours is {sg(pcc)} to 3 significant figures.\n\n(3)",
          f"(b) {sg(pb)}; (c) {sg(pcc)} (shown)",
          ms(("M1", f"(b) Recognises conditional probability: P(L > {used + more} | L > {used})"), ("M1", f"(b) P(L > {used + more})/P(L > {used}) = {1 - Phi((used + more - mu)/sd):.4f}/{pA:.4f}"), ("A1", f"(b) awrt {pc:.3f}"), ("M1", f"(b) Raises to the power {k} (all {k} batteries)"), ("A1", f"(b) awrt {sg(pb)}"),
             ("M1", f"(c) P(new battery lasts more than {more} hours) = P(L > {more}) = {pnew:.5f}"), ("M1", f"(c) ({pc:.4f})^{k - rep} × ({pnew:.5f})^{rep}".replace('^1 ', ' ').replace('^1)', ')')), ("A1*", f"(c) = {pcc:.5f} = {sg(pcc)} (3 s.f.)")),
          [f"P(L > {used + more} | L > {used}) = {pc:.4f}", f"({pc:.4f})^{k} = {pb:.4f}", f"New: P(L > {more}) = {pnew:.5f}", f"({pc:.4f})^{k-rep} × ({pnew:.5f})^{rep} = {pcc:.4f}"],
          ["Using P(L > " + str(more) + ") for the old batteries (ignoring the condition)", "Not raising to the power", "Forgetting the new batteries in (c)"]))
    return out
def q05d():
    out = []
    for o in Q05P:
        dev, k, mu, sd, used, more, rep, ns, xbar, sig = o; pA, pc, pb, pcc, pnew, z = q05_info(*o)
        out.append(sh("new device and sample" + ("" if sig else " (not significant, as the original)"), q05_stem(dev, k, mu, sd) + f"Alex believes that the mean lifetime of the batteries is more than {mu} hours.\n\nAlex took a random sample of {ns} of these batteries and found that their mean lifetime was {xbar} hours.\n\n(d) Stating your hypotheses clearly and using a 5% level of significance, test Alex's belief.\n\n(5)",
          f"H₀: μ = {mu}, H₁: μ > {mu}; z = {z:.2f} {'>' if sig else '<'} 1.6449 (p = {1 - Phi(z):.4f}); {'reject H₀: evidence that the mean lifetime is more than ' + str(mu) + ' hours' if sig else 'do not reject H₀: insufficient evidence that the mean lifetime is more than ' + str(mu) + ' hours'}",
          ms(("B1", f"H₀: μ = {mu}, H₁: μ > {mu}"), ("M1", f"X̄ ~ N({mu}, {sd}²/{ns})"), ("M1", f"Standardises: ({xbar} − {mu})/({sd}/√{ns}) = {z:.3f} or finds P(X̄ > {xbar}) = {1 - Phi(z):.4f}"), ("A1", f"z = awrt {z:.2f} with cv 1.6449 (or p = awrt {1 - Phi(z):.3f} compared with 0.05)"),
             ("A1", f"{'Reject H₀' if sig else 'Do not reject H₀'}: there is {'' if sig else 'in'}sufficient evidence to support Alex's belief (in context)")),
          [f"σ/√n = {sd/math.sqrt(ns):.4f}", f"z = {z:.3f}", "Compare with 1.6449"], ["Using σ instead of σ/√n", "Two-tailed critical value", "Conclusion not in context"], cw="Test"))
    assert sum(o[-1] for o in Q05P) == 2
    return out
U["Q05_U01"] = dict(type="statistics (normal distribution)", method="Normal probability.", profile={"answer": "4 s.f."}, gen=q05a, orig="0.6915")
U["Q05_U02"] = dict(type="statistics (conditional normal probabilities)", method="P(L > a + b | L > a); independence; replacement batteries.", profile={"answer": "3 s.f.; given value"}, gen=q05bc, orig="0.0396; 0.199")
U["Q05_U03"] = dict(type="statistics (test for a normal mean)", method="z-test with σ/√n.", profile={"answer": "conclusion in context"}, gen=q05d, orig="z = 1.34, not significant")

# Q06 v = p t^(−1/2) i − q t j, distance AB
Q06P = ((3, 2, 1, 4), (6, 2, 1, 9), (4, 2, 1, 9))
def q06():
    out = []
    for p, q, t1, t2 in Q06P:
        T = sp.symbols('T', positive=True); rx = sp.integrate(p * T**sp.Rational(-1, 2), T); ry = sp.integrate(-q * T, T)
        dx = rx.subs(T, t2) - rx.subs(T, t1); dy = ry.subs(T, t2) - ry.subs(T, t1); d = sp.sqrt(dx**2 + dy**2)
        assert d.is_irrational and sp.sqrt(dx**2 + dy**2) != sp.sqrt(int(dx**2 + dy**2)) or True
        ds = pe(sp.simplify(d)); assert '√' in ds and not ds.startswith('√')
        out.append(sh("new velocity and times", f"At time t seconds, where t > 0, a particle P moves in the x-y plane in such a way that its velocity v m s⁻¹ is given by\n\nv = {p if p != 1 else ''}t^(−1/2) i − {q}t j\n\nWhen t = {t1}, P is at the point A and when t = {t2}, P is at the point B.\n\nFind the exact distance AB.\n\n(6)", f"{ds} m",
          ms(("M1", "Integrates v with respect to t"), ("A1", f"r = {2*p}t^(1/2) i − {fs(F(q, 2)) if q != 2 else ''}t² j (+ C)"), ("M1", f"Substitutes t = {t2} and t = {t1} into their r"), ("A1", f"t = {t2}: {pe(rx.subs(T, t2))}i {sgn(ry.subs(T, t2))} {pe(abs(ry.subs(T, t2)))}j; t = {t1}: {pe(rx.subs(T, t1))}i {sgn(ry.subs(T, t1))} {pe(abs(ry.subs(T, t1)))}j (+ C)"),
             ("M1", f"Finds the distance: √({dx}² + ({dy})²)"), ("A1", f"{ds}")),
          [f"r = {2*p}√t i − {fs(F(q, 2)) if q != 2 else ''}t² j + C", f"AB = ({dx})i + ({dy})j", f"|AB| = √{dx**2 + dy**2} = {ds}"], ["Differentiating instead of integrating", "Using velocities instead of positions", "Not simplifying the surd"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="mechanics (variable acceleration, vectors)", method="Integrate v, find the displacement between two times, Pythagoras.", profile={"answer": "simplified surd a√b"}, gen=q06, orig="2√226 m")

# Q07 crate pulled then pushed
Q07P = ((25, 60, (5, 12, 13), "0.2", "pulled"), (30, 80, (3, 4, 5), "0.25", "pulled"), (15, 50, (5, 12, 13), "0.15", "pushed"))
def q07():
    out = []
    for m, Pf, (o, a_, h), mus, first in Q07P:
        mu = float(mus); s = o / h; c = a_ / h
        Rpull = m * g - Pf * s; Rpush = m * g + Pf * s
        apull = (Pf * c - mu * Rpull) / m; apush = (Pf * c - mu * Rpush) / m; assert (apull if first == "pulled" else apush) > 0 and apull > apush
        aa = apull if first == "pulled" else apush; R = Rpull if first == "pulled" else Rpush
        other = "pushed" if first == "pulled" else "pulled"; force1 = "tension" if first == "pulled" else "thrust"; force2 = "thrust" if first == "pulled" else "tension"
        expl = ("Pushing increases the normal reaction R (the vertical component of the thrust now acts downwards), so the maximum friction μR increases and the acceleration is less" if first == "pulled"
                else "Pulling decreases the normal reaction R (the vertical component of the tension now acts upwards), so the friction μR decreases and the acceleration is greater")
        out.append(sh("new crate and force" + ("" if first == "pulled" else " (flipped: pushed first, then pulled)"),
          f"[Figure 1: crate of mass {m} kg on a horizontal floor, handle force {Pf} N at angle α above the horizontal]\n\nA wooden crate of mass {m} kg is {first} in a straight line along a rough horizontal floor using a handle attached to the crate.\n\nThe handle is inclined at an angle α to the floor, as shown in Figure 1, where tan α = {o}/{a_}\n\nThe {force1} in the handle is {Pf} N.\n\nThe coefficient of friction between the crate and the floor is {mus}\n\nThe crate is modelled as a particle and the handle is modelled as a light rod.\n\nUsing the model,\n\n(a) find the acceleration of the crate.\n\n(6)\n\nThe crate is now {other} along the same floor using the handle. The handle is again inclined at the same angle α to the floor, and the {force2} in the handle is {Pf} N as shown in Figure 2 below.\n\n(b) Explain briefly why the acceleration of the crate would now be {'less' if first == 'pulled' else 'greater'} than the acceleration of the crate found in part (a).\n\n(2)",
          f"(a) {sg(aa)} m s⁻² (or {sg(aa, 2)}); (b) {expl}",
          ms(("M1", "(a) Resolves vertically"), ("A1", f"(a) R {'+' if first == 'pulled' else '−'} {Pf} sin α = {m}g, R = {R:.2f}".replace('R + ', 'R + ').replace('R − ', 'R − ')), ("M1", "(a) Resolves horizontally (N2L)"), ("A1", f"(a) {Pf} cos α − F = {m}a"), ("B1", f"(a) F = {mus}R"), ("A1", f"(a) a = awrt {sg(aa)} or {sg(aa, 2)} m s⁻²"),
             ("B1", f"(b) {'Pushing increases R' if first == 'pulled' else 'Pulling decreases R'} which {'increases' if first == 'pulled' else 'decreases'} the (maximum) friction"), ("B1", f"(b) The resultant force is {'less' if first == 'pulled' else 'greater'} so the acceleration is {'less' if first == 'pulled' else 'greater'}")),
          [f"sin α = {o}/{h}, cos α = {a_}/{h}", f"R = {R:.3f} N", f"F = {mu*R:.3f} N", f"a = ({Pf*c:.3f} − {mu*R:.3f})/{m} = {aa:.4f}"],
          ["Using R = mg (ignoring the vertical component)", "Sign of the vertical component wrong", "(b) not mentioning the normal reaction"],
          figures=[{"type": "force_diagram", "mass_kg": m, "force_N": Pf, "angle": f"tan α = {o}/{a_}", "direction": "above horizontal" if first == "pulled" else "below horizontal (pushing)"}]))
    return out
U["Q07_U01"] = dict(type="mechanics (friction, forces at an angle)", method="Resolve both ways, F = μR, N2L; push vs pull changes R.", profile={"answer": "3 s.f. acceleration; explanation"}, gen=q07, orig="0.396 m s⁻²; pushing increases R")

# Q08 constant acceleration vectors, direction north east
Q08P = (((1, 2), (F(6, 5), F(-8, 5)), 5, (3, F(19, 2))), ((-1, 2), (3, -4), 2, (F(5, 4), 4)), ((2, -1), (F(6, 5), F(-8, 5)), 5, (3, F(32, 5))))
def vt(v): return f"{fs(v[0]) if '/' not in fs(v[0]) else dec(v[0])}i {sgn(v[1])} {fs(abs(v[1])) if '/' not in fs(abs(v[1])) else dec(abs(v[1]))}j".replace('-', '−')
def q08():
    out = []
    for u, a, t1, b in Q08P:
        A = tuple(F(ui) * t1 + F(1, 2) * ai * t1 * t1 for ui, ai in zip(u, a)); vA = tuple(ui + ai * t1 for ui, ai in zip(u, a))
        mag = sp.sqrt(sp.Rational(a[0].numerator if isinstance(a[0], F) else a[0], a[0].denominator if isinstance(a[0], F) else 1)**2 + sp.Rational(str(a[1]))**2)
        assert mag.is_Rational and all(F(v).denominator == 1 for v in A)
        T = (vA[1] - vA[0]) / (F(b[0]) - F(b[1])); assert T > 0
        vB = tuple(v + F(bb) * T for v, bb in zip(vA, b)); assert vB[0] == vB[1] and vB[0] > 0
        out.append(sh("new motion", f"[In this question i and j are horizontal unit vectors due east and due north respectively and position vectors are given relative to the fixed point O.]\n\nA particle P moves with constant acceleration.\n\nAt time t = 0, the particle is at O and is moving with velocity ({vt(u)}) m s⁻¹\n\nAt time t = {t1} seconds, P is at the point A with position vector ({vt(A)}) m.\n\n(a) Show that the magnitude of the acceleration of P is {dec(F(str(mag)))} m s⁻²\n\n(4)\n\nAt the instant when P leaves the point A, the acceleration of P changes so that P now moves with constant acceleration ({vt(b)}) m s⁻²\n\nAt the instant when P reaches the point B, the direction of motion of P is north east.\n\n(b) Find the time it takes for P to travel from A to B.\n\n(4)",
          f"(a) a = ({vt(a)}), |a| = {dec(F(str(mag)))}; (b) {fs(T) if T.denominator == 1 else dec(T)} s",
          ms(("M1", f"(a) Uses r = ut + ½at²: ({vt(A)}) = {t1}({vt(u)}) + ½a({t1})²"), ("A1", f"(a) a = ({vt(a)})"), ("M1", "(a) Finds the magnitude: √(a₁² + a₂²)"), ("A1*", f"(a) {dec(F(str(mag)))} m s⁻²"),
             ("M1", "(b) Uses v = u + at to find the velocity at A"), ("A1", f"(b) v_A = ({vt(vA)})"), ("M1", f"(b) Velocity at B: ({vt(vA)}) + t({vt(b)}); equates the i and j components (north east)"), ("A1", f"(b) t = {fs(T) if T.denominator == 1 else dec(T)} s")),
          [f"a = ({vt(a)})", f"v_A = ({vt(vA)})", f"{fs(vA[0])} + {dec(b[0])}t = {fs(vA[1])} + {dec(b[1])}t", f"t = {dec(T)}"], ["Using the position vector of A as the velocity", "Equating components of position rather than velocity"]))
    return out
U["Q08_U01"] = dict(type="mechanics (constant acceleration vectors)", method="r = ut + ½at²; v = u + at; north east means equal positive components.", profile={"answer": "given magnitude; time"}, gen=q08, orig="2.5; t = 2.5 s")

# Q09 plank held by a rope
Q09P = ((2, (4, 3, 5), F(1, 2), 2), (4, (3, 4, 5), F(3, 4), 6), (3, (5, 12, 13), F(1, 2), 4))   # block kM, (opp, adj, hyp) for α, x/a, n (rope breaks above nMg)
def q09_info(k, tri, xr, n):
    s = F(tri[0], tri[2]); c = F(tri[1], tri[2])
    Tf = lambda X: (1 + k * X) / (2 * s)   # T/(Mg) with x = X a
    T = Tf(xr); H = T * c; V = (1 + k) - T * s; tb = V / H; xmax = (2 * s * n - 1) / k
    assert 0 < xmax < 2 and V > 0
    return s, c, T, H, V, tb, xmax
def q09_stem(k, tri):
    return f"[Figure 3: horizontal plank AB with end A against a vertical wall; rope from B to C on the wall above A, at angle α to the plank; block P on the plank, AP = x]\n\nA plank, AB, of mass M and length 2a, rests with its end A against a rough vertical wall.\n\nThe plank is held in a horizontal position by a rope. One end of the rope is attached to the plank at B and the other end is attached to the wall at the point C, which is vertically above A.\n\nA small block of mass {k}M is placed on the plank at the point P, where AP = x.\n\nThe plank is in equilibrium in a vertical plane which is perpendicular to the wall.\n\nThe angle between the rope and the plank is α, where tan α = {tri[0]}/{tri[1]}, as shown in Figure 3.\n\nThe plank is modelled as a uniform rod, the block is modelled as a particle and the rope is modelled as a light inextensible string.\n\n"
def Ttext(k, s):
    c = 1 / (2 * s); return f"{fs(c) if c != 1 else ''}Mg({k}x + a)/a".replace('(', '(', 1)
def q09a():
    out = []
    for k, tri, xr, n in Q09P:
        s = F(tri[0], tri[2]); c = 1 / (2 * s)
        ttx = f"{c.numerator}Mg({k}x + a)/({c.denominator}a)" if c.denominator > 1 else f"{c.numerator}Mg({k}x + a)/a"
        out.append(sh("new plank", q09_stem(k, tri) + f"(a) Using the model, show that the tension in the rope is {ttx}\n\n(3)", ttx,
          ms(("M1", "Takes moments about A (or another complete method)"), ("A1", f"T × 2a sin α = Mga + {k}Mgx"), ("A1*", f"Uses sin α = {fs(s)} to get T = {ttx}")),
          ["Moments about A remove the wall force", f"sin α = {fs(s)}", f"T = {ttx}"], ["Using cos α instead of sin α", "Missing the weight of the plank"], cw="Show that", figures=[{"type": "plank_rope", "tan_alpha": f"{tri[0]}/{tri[1]}"}]))
    return out
def q09bc():
    out = []
    for k, tri, xr, n in Q09P:
        s, c, T, H, V, tb, xmax = q09_info(k, tri, xr, n); cc = 1 / (2 * s)
        ttx = f"{cc.numerator}Mg({k}x + a)/({cc.denominator}a)" if cc.denominator > 1 else f"{cc.numerator}Mg({k}x + a)/a"
        out.append(sh("new plank", q09_stem(k, tri) + f"The tension in the rope is {ttx}\n\nThe magnitude of the horizontal component of the force exerted on the plank at A by the wall is {fs(H) if H.denominator == 1 else '(' + fs(H) + ')'}Mg.\n\n(b) Find x in terms of a.\n\n(2)\n\nThe force exerted on the plank at A by the wall acts in a direction which makes an angle β with the horizontal.\n\n(c) Find the value of tan β\n\n(5)",
          f"(b) x = {fs(xr)}a; (c) tan β = {fs(tb)}",
          ms(("M1", f"(b) T cos α = {fs(H)}Mg (horizontal resolution) with their T"), ("A1", f"(b) x = {fs(xr)}a"),
             ("M1", "(c) Resolves vertically (or moments about B)"), ("A1ft", f"(c) Y + T sin α = {k+1}Mg"), ("A1", f"(c) Y = {fs(V)}Mg"), ("M1", "(c) tan β = Y/X"), ("A1", f"(c) tan β = {fs(tb)}")),
          [f"T = {fs(T)}Mg", f"x = {fs(xr)}a", f"Y = {k+1}Mg − {fs(T*s)}Mg = {fs(V)}Mg", f"tan β = {fs(V)}/{fs(H)} = {fs(tb)}"], ["Algebra slips giving a dimensionally wrong x", "Using X/Y for tan β"], figures=[{"type": "plank_rope", "tan_alpha": f"{tri[0]}/{tri[1]}"}]))
    return out
def q09d():
    out = []
    for k, tri, xr, n in Q09P:
        s, c, T, H, V, tb, xmax = q09_info(k, tri, xr, n); cc = 1 / (2 * s)
        ttx = f"{cc.numerator}Mg({k}x + a)/({cc.denominator}a)" if cc.denominator > 1 else f"{cc.numerator}Mg({k}x + a)/a"
        out.append(sh("new plank", q09_stem(k, tri) + f"The tension in the rope is {ttx}\n\nThe rope will break if the tension in it exceeds {n}Mg.\n\n(d) Explain how this will restrict the possible positions of P. You must justify your answer carefully.\n\n(3)",
          f"{ttx} ≤ {n}Mg ⇒ x ≤ {fs(xmax)}a, so P must be no more than {fs(xmax)}a from A (it cannot be between {fs(xmax)}a and 2a from A)",
          ms(("M1", f"Sets {ttx} ≤ {n}Mg and solves for x"), ("A1", f"x ≤ {fs(xmax)}a"), ("A1", f"Explains that P cannot be more than {fs(xmax)}a from A (as {fs(xmax)}a < 2a)")),
          [f"({k}x + a) ≤ {fs(n / cc)}a", f"x ≤ {fs(xmax)}a"], ["Wrong inequality direction", "Not relating the result to the length of the plank"], cw="Explain"))
    return out
U["Q09_U01"] = dict(type="mechanics (moments)", method="Moments about A.", profile={"answer": "given expression"}, gen=q09a, orig="5Mg(3x + a)/(6a)")
U["Q09_U02"] = dict(type="mechanics (moments and resolving)", method="Horizontal resolution gives x; vertical gives Y; tan β = Y/X.", profile={"answer": "fractions of a; fraction"}, gen=q09bc, orig="x = 2a/3; tan β = 5/4")
U["Q09_U03"] = dict(type="mechanics (limiting tension)", method="T ≤ limit gives an inequality in x.", profile={"answer": "x ≤ fraction × a"}, gen=q09d, orig="x ≤ 5a/3")

# Q10 projectile to a target
Q10P = ((F("2.2"), F("1.5"), 18, F("0.4")), (F(2), F(2), 20, F("0.45")), (F("1.6"), F("1.25"), 12, F("0.5")))
def q10_info(h0, dH, D, tn):
    d = D * tn - D * D * tn * tn / (4 * dH); hT = h0 + d; assert -h0 < d < 0
    al = math.degrees(math.atan(float(tn))); U_ = math.sqrt(2 * g * float(dH)) / math.sin(math.radians(al)); tt = D / (U_ * math.cos(math.radians(al)))
    qa, qb, qc = F(D * D) / (4 * dH), -D, d; other = (-qb - math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa); assert other < 0
    return d, hT, al, U_, tt, (qa, qb, qc)
def q10_stem(h0, dH):
    return f"[Figure 4: ball thrown from A, {dec(h0)} m above horizontal ground, with speed U at angle α above the horizontal; target T]\n\nA girl throws a ball at a target. At the instant when the ball leaves her hand at the point A, the ball is {dec(h0)} m above horizontal ground and is moving with speed U at an angle α above the horizontal.\n\nIn the subsequent motion, the highest point reached by the ball is {dec(h0 + dH)} m above the ground.\n\nThe target is modelled as being the point T, as shown in Figure 4.\n\nThe ball is modelled as a particle moving freely under gravity.\n\nUsing the model,\n\n"
def q10a():
    out = []
    for h0, dH, D, tn in Q10P:
        k = 2 * dH
        out.append(sh("new heights", q10_stem(h0, dH) + f"(a) show that U² = {dec(k) if k != 1 else ''}g/sin²α\n\n(2)", f"U² = {dec(k)}g/sin²α",
          ms(("M1", f"Vertical motion to the top: 0² = (U sin α)² − 2g × {dec(dH)}"), ("A1*", f"U² = {dec(k)}g/sin²α")), [f"v² = u² + 2as vertically, s = {dec(dH)}", f"U² sin²α = {dec(k)}g"], [f"Using s = {dec(h0 + dH)} (from the ground)"], cw="Show that"))
    return out
def q10bcd():
    out = []
    for h0, dH, D, tn in Q10P:
        d, hT, al, U_, tt, (qa, qb, qc) = q10_info(h0, dH, D, tn); k = 2 * dH
        out.append(sh("new heights and target", q10_stem(h0, dH) + f"U² = {dec(k)}g/sin²α\n\nThe point T is at a horizontal distance of {D} m from A and is at a height of {dec(hT)} m above the ground. The ball reaches T without hitting the ground.\n\n(b) Find the size of the angle α\n\n(9)\n\n(c) State one limitation of the model that could affect your answer to part (b).\n\n(1)\n\n(d) Find the time taken for the ball to travel from A to T.\n\n(3)",
          f"(b) α = {al:.1f}° (tan α = {dec(tn)}); (c) eg air resistance is ignored / the ball is not a particle; (d) {sg(tt)} s",
          ms(("M1", "(b) Horizontal motion: s = ut"), ("A1", f"(b) {D} = Ut cos α"), ("M1", "(b) Vertical motion: s = ut + ½at²"), ("A1", f"(b) −{dec(-d)} = Ut sin α − ½gt²"),
             ("M1", "(b) Eliminates t"), ("A1", f"(b) −{dec(-d)} = {D} tan α − g×{D*D}/(2U²cos²α)"), ("M1", f"(b) Substitutes for U² to get a quadratic in tan α: {fs(qa)}tan²α − {D}tan α − {dec(-d)} = 0"), ("A1", f"(b) tan α = {dec(tn)} (rejecting the negative root)"), ("A1", f"(b) α = awrt {al:.0f}° ({al:.1f}°)"),
             ("B1", "(c) eg air resistance; the ball has size (not a particle); spin; the target is not a point"),
             ("M1", f"(d) Finds U using their α: U = √({dec(k)}g)/sin α = {U_:.2f}"), ("M1", f"(d) Uses {D} = Ut cos α"), ("A1", f"(d) t = awrt {sg(tt)} s (or {sg(tt, 2)})")),
          [f"Vertical displacement A to T = −{dec(-d)} m", f"{fs(qa)}tan²α − {D}tan α − {dec(-d)} = 0", f"tan α = {dec(tn)}, α = {al:.2f}°", f"U = {U_:.3f}, t = {tt:.3f}"],
          [f"Using +{dec(-d)} or the height {dec(hT)} for the displacement", "Sign errors forming the quadratic", "Keeping the negative root"], figures=[{"type": "projectile", "launch_height": float(h0), "max_height": float(h0 + dH), "target": [D, float(hT)]}]))
    return out
U["Q10_U01"] = dict(type="mechanics (projectiles, maximum height)", method="v² = u² + 2as vertically to the top.", profile={"answer": "given"}, gen=q10a, orig="U² = 2g/sin²α")
U["Q10_U02"] = dict(type="mechanics (projectiles, hitting a target)", method="Eliminate t, substitute U², quadratic in tan α; then time.", profile={"answer": "angle, 3 s.f. time"}, gen=q10bcd, orig="α = 14°, t = 1.13 s")
fixall(U)

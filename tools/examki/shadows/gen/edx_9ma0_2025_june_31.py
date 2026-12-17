"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2025 Paper 31 (Statistics). 3 shadows per unit. S1 reuses the approved pilot shadow where one exists."""
import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
from common import *
P = "EDX_9MA0_2025_JUNE_31"
U = {}; SKIP = {}
_PIL = {o["original_question_id"]: o for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "approved-examples", "pilot-edexcel-shadows.json")))}
def pilot(uid):
    o = _PIL[f"{P}_{uid}"]; s = dict(o["shadows"][0]); s["variation"] = s.get("variation", "") + " (approved pilot shadow)"
    return {k: s[k] for k in ("variation", "command_word", "question_text", "figures", "answer", "mark_scheme", "method_steps", "common_errors") if k in s}
def Phi(z): return 0.5*(1 + math.erf(z/math.sqrt(2)))
def invPhi(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi)/2
        if Phi(mid) < p: lo = mid
        else: hi = mid
    return (lo + hi)/2
def bpmf(n, p, k): return math.comb(n, k) * p**k * (1 - p)**(n - k)
def bcdf(n, p, k): return sum(bpmf(n, p, i) for i in range(0, k + 1))
def a3(v): return f"{v:#.3g}" if v < 0.1 else f"{v:.3f}"

# Q01 tree diagram, unknown probability, at least one, conditional
def q01():
    out = []
    for (r, y, g), pyy in (((3, 5, 2), F(3, 10)), ((6, 3, 6), F(1, 12)), ((2, 7, 5), F(7, 20))):
        T = r + y + g; pA = (F(r, T), F(y, T), F(g, T)); p = pyy / pA[1]; assert 0 < p < 1 and p != F(9, 16)
        X = pA[1] + (1 - pA[1]) * p; WX = pA[2] * p; c = WX / X; assert (X, c) != (F(17, 24), F(27, 136))
        out.append(sh("new bag contents", f"Bag A contains {r} red, {y} yellow and {g} green beads.\n\nBag B only contains red and yellow beads.\n\nA bead is selected at random from bag A and a second bead is selected at random from bag B\n\nGiven that the probability that both beads selected are yellow is {fs(pyy)}\n\n(a) (i) find the probability of selecting a yellow bead from bag B\n\n(2)\n\n(ii) Hence complete the tree diagram by finding the probability on each branch.\n\n(2)\n\n(b) Find the exact probability that at least one of the two beads selected is yellow.\n\n(3)\n\nThe event X is that at least one of the beads selected is yellow.\nThe event W is that a green bead is selected.\n\n(c) Find the exact value of P(W | X)\n\n(2)",
          f"(a)(i) {fs(p)}; (ii) A: red {fs(F(r, T))}, yellow {fs(F(y, T))}, green {fs(F(g, T))}; B (each branch): red {fs(1 - p)}, yellow {fs(p)}; (b) {fs(X)}; (c) {fs(c)}",
          ms(("M1", f"(a)(i) {y}/{T} × p = {fs(pyy)}"), ("A1", f"(a)(i) p = {fs(p)}", f"Allow {float(p):.4g}"), ("B1", f"(a)(ii) Bag A column {r}/{T}, {y}/{T}, {g}/{T}"), ("B1ft", f"(a)(ii) Bag B column red {fs(1 - p)}, yellow {fs(p)} on every pair"),
             ("M1", "(b) All correct cases, eg P(RY) + P(Y) + P(GY) or 1 − P(RR) − P(GR)"), ("A1ft", f"(b) Correct expression, eg {r}/{T} × {fs(p)} + {y}/{T} + {g}/{T} × {fs(p)}"), ("A1", f"(b) {fs(X)}", "Exact; a recurring decimal must show the recurring digits"),
             ("M1", f"(c) P(W ∩ X)/P(X) = ({g}/{T} × {fs(p)})/{fs(X)}"), ("A1", f"(c) {fs(c)}", f"awrt {float(c):.3g} implies M1")),
          [f"p = {fs(pyy)} ÷ {y}/{T} = {fs(p)}", f"P(X) = {y}/{T} + ({r + g}/{T}) × {fs(p)} = {fs(X)}", f"P(W ∩ X) = {g}/{T} × {fs(p)} = {fs(WX)}", f"P(W | X) = {fs(c)}"],
          ["Missing a case for at least one yellow", "Using P(W) instead of P(W ∩ X)", "Not giving an exact answer"], figures=[{"type": "tree", "stage1": ["red", "yellow", "green"], "stage2": ["red", "yellow"], "probabilities": "to be completed by the student"}]))
    return out
U["Q01_U01"] = dict(type="probability (tree diagrams, conditional)", method="Product rule for the unknown branch; sum cases; conditional = intersection / given.", profile={"givens": "fractions", "answer": "fractions"}, gen=q01, orig="9/16; 17/24; 27/136")

# Q02 summary statistics; which group more likely to provide the fastest (two-way flipped)
def q02():
    out = []
    for ctx, n, m, s, nB, sB in (("50 m freestyle swim", 100, F(314, 10), F(15, 10), 90, F(21, 10)), ("100 m sprint", 200, F(126, 10), F(9, 10), 150, F(6, 10)), ("2000 m rowing time trial", 300, F(4125, 10), F(84, 10), 120, F(6))):
        Sx = n*m; Sxx = n*(s*s + m*m); assert Sx.denominator == 1 and Sxx.denominator == 1
        win = "B" if sB > s else "A"
        out.append(sh(f"new data; fastest more likely from coach {win}" + (" (flipped)" if win == "A" else ""), f"Athletes in a club can train with either coach A or coach B for the {ctx}.\n\nCoach A trains {n} athletes and records the best time, x seconds, for each athlete.\n\nThe results are summarised by the following statistics\n\nΣx = {Sx}     Σx² = {Sxx}\n\n(a) Calculate the mean of the best times for the athletes trained by coach A\n\n(1)\n\n(b) Calculate the standard deviation of the best times for the athletes trained by coach A\n\n(2)\n\nThe mean and standard deviation for the best times of the {nB} athletes trained by coach B are {dec(m)} seconds and {float(sB):.1f} seconds respectively.\n\nA race consists of equal numbers of the fastest athletes trained by coach A and by coach B\n\n(c) State, giving a reason, which coach is more likely to have trained the winner.\n\n(2)",
          f"(a) {dec(m)}; (b) {dec(s)}; (c) Coach {win}: larger standard deviation ({float(max(s, sB)):.1f} > {float(min(s, sB)):.1f}) with the same mean, so more extreme (faster) times",
          ms(("B1", f"(a) {dec(m)}"), ("M1", f"(b) √({Sxx}/{n} − {dec(m)}²) or √{dec(s*s)}"), ("A1", f"(b) {dec(s)}", "Allow s (n − 1 divisor) awrt " + f"{math.sqrt(float(s*s)*n/(n - 1)):.3g}"),
             ("B1", f"(c) Coach {win} with a comparison of standard deviations, eg {float(max(s, sB)):.1f} > {float(min(s, sB)):.1f}"), ("dB1", f"(c) Reason: greater spread so more extreme values (faster times) for coach {win}")),
          [f"Mean = {Sx}/{n} = {dec(m)}", f"Variance = {Sxx}/{n} − {dec(m)}² = {dec(s*s)}", f"s.d. = {dec(s)}", f"Means equal; compare s.d.s: coach {win}"],
          ["Choosing by mean when the means are equal", "Choosing the smaller spread", "Forgetting the square root"], cw="Calculate; State"))
    return out
U["Q02_U01"] = dict(type="statistics (mean, s.d., interpretation)", method="Mean = Σx/n; s.d. = √(Σx²/n − mean²); compare spreads.", profile={"givens": "integer sums", "answer": "1 d.p. values; choice with reason"}, gen=q02, orig="55.1; 2.2; coach B")

# Q03 binomial probabilities; two-tailed binomial test (pilot S1; S2/S3 significant = flipped)
def q03a():
    out = []
    for ctx, pc, n, k, m in (("light bulbs", 2, 40, 1, 2), ("phone screens", 4, 30, 3, 4), ("bottle caps", 3, 45, 2, 4)):
        p = pc/100; e = bpmf(n, p, k); g = 1 - bcdf(n, p, m); assert a3(e) != "0.0848"
        out.append(sh("new context and values", f"A factory makes {ctx}.\n\nOn average {pc}% of the {ctx} made are defective.\n\n(a) Using a suitable model, find the probability that in a random sample of {n} {ctx} there are\n\n(i) exactly {k} defective {ctx},\n\n(ii) more than {m} defective {ctx}.\n\n(3)", f"(i) {a3(e)}; (ii) {a3(g)}",
          ms(("M1", f"Selects B({n}, {p})", "Not 'calculator speak' such as N = " + str(n) + ", p = " + str(p)), ("A1", f"(i) awrt {a3(e)}"), ("A1", f"(ii) 1 − P(D ≤ {m}) = awrt {a3(g)}")),
          [f"D ~ B({n}, {p})", f"P(D = {k}) = {e:.5f}", f"P(D > {m}) = 1 − P(D ≤ {m}) = {g:.5f}"], ["Using P(D ≥ " + str(m) + ") instead of P(D > " + str(m) + ")", "Poisson approximation", "Calculator notation instead of B(n, p)"]))
    return out
def q03b():
    out = [pilot("Q03_U02")]
    for ctx, what, word, p, n, obs, tail in (("parcels delivered late", "A courier records whether parcels are delivered late.\n\nOn average 2% of parcels are delivered late.", "delivered late", 0.02, 300, 12, "upper"), ("eggs that are cracked", "A farm packs eggs into boxes.\n\nOn average 4% of the eggs are cracked.", "cracked", 0.04, 200, 2, "lower")):
        if tail == "upper": pv = 1 - bcdf(n, p, obs - 1); ev = f"P(X ≥ {obs})"
        else: pv = bcdf(n, p, obs); ev = f"P(X ≤ {obs})"
        sig_ = pv < 0.025; assert sig_
        # critical region for this tail
        if tail == "upper":
            c = next(c for c in range(n) if 1 - bcdf(n, p, c - 1) <= 0.025); cr = f"X ≥ {c}"
        else:
            c = max(c for c in range(n) if bcdf(n, p, c) <= 0.025); cr = f"X ≤ {c}"
        concl = f"significant: there is evidence that the proportion of {ctx} has changed"
        out.append(sh("new context; result significant (flipped)", f"{what}\n\nOnce a year, a test is carried out to see whether this proportion has changed, using hypotheses H₀: p = {p} and H₁: p ≠ {p}\n\nA random sample of {n} {ctx.split()[0]} is taken and {obs} are found to be {word}.\n\n(b) Using a 5% level of significance, complete the test.\n\n(3)", f"{ev} = {pv:.4f} < 0.025, {concl}",
          ms(("M1", f"Sight of B({n}, {p})", f"May be implied by awrt {pv:.3g} or the critical region"), ("A1", f"{ev} = awrt {pv:.3g}", f"Or the correct critical region in this tail, {cr}"), ("A1", f"dep on M1A1: correct conclusion in context, eg {concl}", "Comparison must be with 0.025; 'reject H₀' alone is not in context")),
          [f"X ~ B({n}, {p}) under H₀", f"Expected {n*p:g}, observed {obs}: {tail} tail", f"{ev} = {pv:.4f}", "Two-tailed: compare with 0.025", concl],
          ["Comparing with 0.05 in a two-tailed test", "Using P(X = " + str(obs) + ") instead of the cumulative probability", "Conclusion not in context"], cw="Complete the test"))
    return out
U["Q03_U01"] = dict(type="probability (binomial)", method="Model B(n, p); point and cumulative probabilities.", profile={"givens": "percentage, integers", "answer": "3 s.f. probabilities"}, gen=q03a, orig="0.0848; 0.00203")
U["Q03_U02"] = dict(type="hypothesis testing (two-tailed binomial)", method="Tail probability vs 2.5%; conclusion in context.", profile={"answer": "probability to 3 s.f. and conclusion"}, gen=q03b, orig="0.0441, not significant")

# Q04 large data set (Edexcel weather data, May to October, 1987 and 2015)
SKIP["Q04_U02"] = "Large data set recall (which variable has 'tr' entries to clean). Changing the variable changes the fact being tested, so it is a new question, not a shadow (same rule as science recall)."
Q04P = (dict(name="Sam", st="Heathrow", yr=2015, xv="Daily Total Sunshine", xu="hours", yv="Daily Mean Temperature", yu="°C", a="11.2", b="0.384", claim="the greater the amount of sunshine in a day, the higher the mean temperature", cons=True, r="0.162", H1="ρ > 0", pval="0.014", sig=True,
             samp="Sam uses the 20 days that appear on the first page of the printed data set, because they are the easiest to get", tech="Opportunity (or convenience) sampling", ylab="mean temperature", xlab="sunshine"),
         dict(name="Priya", st="Hurn", yr=1987, xv="Daily Mean Relative Humidity", xu="%", yv="Daily Mean Visibility", yu="decametres (dam)", a="4250", b="−31.6", claim="the higher the relative humidity, the greater the visibility", cons=False, r="0.054", H1="ρ > 0", pval="0.23", sig=False,
             samp="Priya numbers the days from 1 to 184 and uses a random number generator to choose 15 different days", tech="Simple random sampling", ylab="visibility", xlab="relative humidity"),
         dict(name="Tom", st="Camborne", yr=2015, xv="Daily Mean Total Cloud Cover", xu="oktas", yv="Daily Mean Temperature", yu="°C", a="17.9", b="−0.452", claim="the more cloud cover in a day, the lower the mean temperature", cons=True, r="−0.247", H1="ρ < 0", pval="0.0004", sig=True,
             samp="Tom splits the days by month and randomly selects a number of days from each month in proportion to the number of days in that month", tech="Stratified (random) sampling", ylab="mean temperature", xlab="cloud cover"))
def q04_stem(d):
    return f"{d['name']} is studying the variables {d['xv']} (x) and {d['yv']} (y) from the large data set for {d['st']} in {d['yr']}\n\n"
def q04a():
    out = []
    for d in Q04P:
        out.append(sh("new sampling description", q04_stem(d) + f"{d['samp']}.\n\n(a) State the name of the sampling technique {d['name']} uses.\n\n(1)", d['tech'],
          ms(("B1", d['tech'], "If two techniques are given, the final answer is marked")), [f"Identify how days are chosen", d['tech']], ["Calling every k-th day 'random'", "Confusing stratified with quota sampling"]))
    return out
def q04c():
    out = []
    for d in Q04P:
        yb = d['yu'].split(' (')[0] if '(' in d['yu'] else d['yu']
        un = f"{d['yu'].split('(')[-1].rstrip(')') if '(' in d['yu'] else d['yu']} per {d['xu'].rstrip('s') if d['xu'] == 'hours' else d['xu']}"
        un = un.replace("per hour", "per hour").replace("per oktas", "per okta")
        out.append(sh("new variables", q04_stem(d) + f"The equation of the regression line of y on x is y = {d['a']} + {d['b']}x\n\n(c) Using your knowledge of the large data set,\n\n(i) state the units of the gradient of the regression line,\n\n(ii) give an interpretation of the y-intercept of the regression line.\n\n(2)".replace("+ −", "− "), f"(i) {un}; (ii) when the {d['xlab']} is zero the {d['ylab']} is (on average) {d['a']} {d['yu'].split('(')[-1].rstrip(')')}",
          ms(("B1", f"(i) {un} o.e."), ("B1", f"(ii) The idea of the {d['ylab']} when there is no {d['xlab']} (x = 0)", "Do not accept 'minimum " + d['ylab'] + "'")),
          [f"Gradient units = y units per x unit", f"Intercept = y when x = 0"], ["Giving the units of y only", "Interpreting the intercept as a minimum"]))
    return out
def q04d():
    out = []
    for d in Q04P:
        pos = not d['b'].startswith("−")
        ans = ("Consistent: the gradient " + d['b'] + (" is positive" if pos else " is negative") + " so as x increases y " + ("increases" if pos else "decreases")) if d['cons'] else ("Not consistent: the gradient " + d['b'] + (" is positive" if pos else " is negative") + " so as x increases y " + ("increases" if pos else "decreases"))
        out.append(sh("new claim; " + ("claim consistent (flipped)" if d['cons'] else "claim not consistent"), q04_stem(d) + f"The equation of the regression line {d['name']} finds is y = {d['a']} + {d['b']}x\n\n{d['name']}'s teacher claimed that {d['claim']}.\n\n(d) State, giving a reason, whether the teacher's claim is true for {d['name']}'s data.\n\n(1)".replace("+ −", "− "), ans,
          ms(("B1", f"States {'consistent / true' if d['cons'] else 'not consistent / false'} with a reason based on the sign of the gradient")), ["Read the sign of the gradient", "Compare with the claim"], ["Using the size of the intercept", "No reason given"]))
    return out
def q04e():
    out = []
    for d in Q04P:
        concl = (f"p-value {d['pval']} < 0.05, significant: there is evidence to support the teacher's claim" if d['sig'] else f"p-value {d['pval']} > 0.05, not significant: there is insufficient evidence to support the teacher's claim")
        out.append(sh("new test; " + ("significant" if d['sig'] else "not significant (flipped)"), q04_stem(d) + f"{d['name']}'s teacher claimed that {d['claim']}.\n\nThe teacher used all the data for these variables from the large data set for {d['st']} in {d['yr']}, as a sample.\nThe teacher calculated the product moment correlation coefficient for x and y to be {d['r']}\n\nIn a suitable test to determine whether there is evidence to support the teacher's claim, the p-value was {d['pval']}\n\n(e) Using a 5% level of significance, state the hypotheses and conclusion for this test.\n\n(2)", f"H₀: ρ = 0, H₁: {d['H1']}; {concl}",
          ms(("B1", f"Both hypotheses in terms of ρ: H₀: ρ = 0, H₁: {d['H1']}"), ("B1", f"Correct conclusion in context: {concl}", "A comparison, if given, must be " + d['pval'] + (" < " if d['sig'] else " > ") + "0.05")),
          ["One-tailed: direction from the claim", "Compare the p-value with 0.05", concl], ["Two-tailed H₁", "Hypotheses in terms of r or p", "Conclusion not in context"]))
    return out
def q04f():
    out = []
    for d in Q04P:
        out.append(sh("new station and year", q04_stem(d) + f"The teacher used all the data for these variables from the large data set for {d['st']} in {d['yr']}, as a sample, for a test of correlation.\n\n(f) For this test describe\n\n(i) the sample,\n\n(ii) a possible population.\n\n(2)", f"(i) The {d['xlab']} and {d['ylab']} data for {d['st']} for May to October {d['yr']}; (ii) eg {d['st']} for the whole of {d['yr']}, or {d['st']} May to October in other years, or May to October in the UK",
          ms(("B1", f"(i) All the days of these variables for {d['st']} in {d['yr']} (May to October)", f"Not just '{d['st']} in {d['yr']}' (could be the population)"), ("B1", "(ii) A suitable population that contains the sample, eg the whole year, other years or other UK locations")),
          ["Sample: what was actually used", "Population: a larger set it represents"], ["Describing the population as the sample", "A population that does not contain the sample"]))
    return out
U["Q04_U01"] = dict(type="statistics (sampling techniques)", method="Identify the technique from the description.", profile={"answer": "name of technique"}, gen=q04a, orig="systematic")
U["Q04_U03"] = dict(type="statistics (regression interpretation, large data set)", method="Units = y per x; intercept = y when x = 0.", profile={"answer": "units; interpretation"}, gen=q04c, orig="mm/h; rain when no sunshine")
U["Q04_U04"] = dict(type="statistics (regression vs claim)", method="Sign of gradient vs claim.", profile={"answer": "consistent / not with reason"}, gen=q04d, orig="not consistent")
U["Q04_U05"] = dict(type="hypothesis testing (correlation, p-value)", method="One-tailed hypotheses in ρ; compare p-value with 5%.", profile={"answer": "hypotheses and conclusion"}, gen=q04e, orig="H₁: ρ < 0; support")
U["Q04_U06"] = dict(type="statistics (sample and population)", method="Sample = data used; population = larger set containing it.", profile={"answer": "descriptions"}, gen=q04f, orig="Leeming May–Oct 2015; e.g. other years")

# Q05 normal distribution: probabilities; find μ and σ from two percentages; independent events
Q05P = (("fish of species A", "fish of species B", "lengths", "cm", 42, 3.6, 45, (38, 44), (0.30, 40), (0.20, 46)),
        ("boys in a school", "girls in the school", "heights", "cm", 160, 6.2, 168, (152, 165), (0.25, 152), (0.10, 165)),
        ("apples from orchard A", "apples from orchard B", "masses", "g", 150, 12, 170, (138, 165), (0.35, 140), (0.30, 152)))
def q05_info(gA, gB, var, u, mu, sd, a1, rng, lo, hi):
    pa = 1 - Phi((a1 - mu)/sd); pb = Phi((rng[1] - mu)/sd) - Phi((rng[0] - mu)/sd)
    z1 = invPhi(lo[0]); z2 = invPhi(1 - hi[0]); s2 = (hi[1] - lo[1])/(z2 - z1); m2 = lo[1] - z1*s2
    pF = 1 - lo[0] - hi[0]; pM = Phi((hi[1] - mu)/sd) - Phi((lo[1] - mu)/sd)
    return pa, pb, z1, z2, s2, m2, pF, pM
def q05a():
    out = []
    for prm in Q05P:
        gA, gB, var, u, mu, sd, a1, rng, lo, hi = prm; pa, pb, *_ = q05_info(*prm); assert f"{pa:.3f}" != "0.270"
        out.append(sh("new context", f"The {var} of {gA} are normally distributed with a mean of {mu} {u} and a standard deviation of {sd} {u}.\n\nOne of these is selected at random.\n\n(a) Find the probability that its {var[:-1] if not var.endswith('sses') else 'mass'} is\n\n(i) more than {a1} {u},\n\n(ii) between {rng[0]} {u} and {rng[1]} {u}.\n\n(2)", f"(i) {a3(pa)}; (ii) {a3(pb)}",
          ms(("B1", f"(i) awrt {a3(pa)}"), ("B1", f"(ii) awrt {a3(pb)}")), [f"X ~ N({mu}, {sd}²)", f"P(X > {a1}) = {pa:.4f}", f"P({rng[0]} < X < {rng[1]}) = {pb:.4f}"], ["Using the variance as the standard deviation", "Lower tail instead of upper"]))
    return out
def q05bc():
    out = []
    for prm in Q05P:
        gA, gB, var, u, mu, sd, a1, rng, lo, hi = prm; pa, pb, z1, z2, s2, m2, pF, pM = q05_info(*prm); both = pF*pM
        assert f"{s2:.3g}" != "3.88" and f"{both:.2g}" != "0.021"
        out.append(sh("new context", f"The {var} of {gA} are normally distributed with a mean of {mu} {u} and a standard deviation of {sd} {u}.\n\nThe {var} of {gB} are normally distributed with a mean of μ {u} and a standard deviation of σ {u}.\n\nGiven that {round(lo[0]*100)}% of {gB} are less than {lo[1]} {u} and {round(hi[0]*100)}% are more than {hi[1]} {u},\n\n(b) find the value of μ and the value of σ\nShow your working clearly.\n\n(5)\n\nOne of the {gA.replace(" a ", " the ")} and one of the {gB} are selected at random.\n\n(c) Find the probability that both have {var} between {lo[1]} {u} and {hi[1]} {u}.\n\n(3)", f"(b) σ = {s2:.3g}, μ = {m2:.3g}; (c) {both:.2g}",
          ms(("M1", f"(b) ({lo[1]} − μ)/σ = {z1:.4f}"), ("M1", f"(b) ({hi[1]} − μ)/σ = {z2:.4f}"), ("M1", f"(b) Solves: {hi[1] - lo[1]} = σ({z2:.4f} − ({z1:.4f}))"), ("A1", f"(b) σ = awrt {s2:.3g}"), ("A1", f"(b) μ = awrt {m2:.3g}", f"({m2:.4f})"),
             ("M1", f"(c) P({lo[1]} < B < {hi[1]}) = {pF:.2f} or P({lo[1]} < A < {hi[1]}) = {pM:.3g}"), ("A1ft", f"(c) {pF:.2f} × {pM:.3g}"), ("A1", f"(c) awrt {both:.2g}")),
          [f"z for {lo[0]:.2f} below: {z1:.4f}", f"z for {hi[0]:.2f} above: {z2:.4f}", f"σ = {s2:.4f}, μ = {m2:.4f}", f"P(B in range) = 1 − {lo[0]} − {hi[0]} = {pF:.2f}", f"P(A in range) = {pM:.4f}", f"Product = {both:.4f}"],
          ["Wrong sign on the z value", f"Using z for {hi[0]:.2f} instead of {1 - hi[0]:.2f}", "Adding instead of multiplying for both"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="probability (normal distribution)", method="Normal probabilities by calculator.", profile={"answer": "3 d.p. probabilities"}, gen=q05a, orig="0.270; 0.607")
U["Q05_U02"] = dict(type="probability (normal, unknown μ and σ)", method="Inverse normal for two z values; simultaneous equations; independent product.", profile={"answer": "3 s.f. parameters; 2 s.f. probability"}, gen=q05bc, orig="σ = 3.88, μ = 171; 0.021")

# Q06 discrete distribution P(R = r) = r/k on an arithmetic set; discriminant condition
def q06():
    out = []
    for c, n, (lo, lo_inc, hi, hi_inc), (a, b) in ((3, 15, (12, True, 24, False), (6, 11)), (2, 25, (20, False, 30, True), (5, 16)), (4, 12, (16, True, 28, True), (9, 45))):
        vals = [c*i for i in range(1, n + 1)]; k = sum(vals); kf = F(c*n*(n + 1), 2); assert k == kf
        inb = [v for v in vals if (v > lo or (lo_inc and v == lo)) and (v < hi or (hi_inc and v == hi))]; pb = F(sum(inb), k)
        noreal = [g for g in vals if g*g - 4*(a*g - b) < 0]; pc = F(sum(noreal), k)
        r1, r2 = sorted(sp_roots := [2*a - math.sqrt(4*a*a - 4*b), 2*a + math.sqrt(4*a*a - 4*b)]); assert r1 == int(r1) and (pb, pc) != (F(5, 21), F(3, 70))
        kt = {2: "n(n + 1)", 3: "3n(n + 1)/2", 4: "2n(n + 1)"}[c]
        lsym = "≤" if lo_inc else "<"; hsym = "≤" if hi_inc else "<"
        out.append(sh(f"multiples of {c}", f"The discrete random variable R takes values that are multiples of {c} from {c} to {c}n inclusive.\n\nThe probability distribution of R is given by\n\nP(R = r) = r/k     r = {c}, {2*c}, {3*c}, ..., {c}n\n\nwhere k is a constant.\n\n(a) Show that k = {kt}\n\n(4)\n\nWhen n = {n}\n\n(b) find the exact value of P({lo} {lsym} R {hsym} {hi})\n\n(2)\n\nWhen n = {n}, a random value g of R is taken and the quadratic equation in x\n\nx² + gx + {a}g = {b}\n\nis formed.\n\n(c) Find the exact probability that the equation has no real roots.\n\n(5)", f"(a) shown; (b) {fs(pb)}; (c) {fs(pc)}",
          ms(("M1", f"(a) Sum of probabilities = 1: (1/k)({c} + {2*c} + ... + {c}n) = 1"), ("M1", f"(a) Arithmetic series or Σr for n terms, eg (n/2)[{2*c} + {c}(n − 1)] or {c} × n(n + 1)/2"), ("A1", "(a) Correct equation in k and n"), ("A1*", f"(a) k = {kt} cso"),
             ("M1", f"(b) Correct values of R: {', '.join(map(str, inb))}"), ("A1", f"(b) {sum(inb)}/{k} = {fs(pb)}"),
             ("M1", f"(c) Discriminant: g² − 4({a}g − {b}) < 0"), ("M1", f"(c) Critical values: g² − {4*a}g + {4*b} = 0 ⇒ g = {int(r1)}, {int(r2)}"), ("M1", f"(c) Inside region {int(r1)} < g < {int(r2)}"), ("dM1", f"(c) g = {', '.join(map(str, noreal))} only"), ("A1", f"(c) {sum(noreal)}/{k} = {fs(pc)}")),
          [f"Σ = {c}n(n + 1)/2 = k", f"k = {k} when n = {n}", f"(b) {sum(inb)}/{k}", f"(c) {int(r1)} < g < {int(r2)}: g ∈ {{{', '.join(map(str, noreal))}}}", f"P = {sum(noreal)}/{k} = {fs(pc)}"],
          ["Summing to " + str(c) + "n terms instead of n", "Including the boundary values where the discriminant is 0", "Outside region instead of inside", "Wrong values at the ends of the interval in (b)"], cw="Show that; Find"))
    return out
U["Q06_U01"] = dict(type="probability (discrete distributions, series, discriminant)", method="Sum of probabilities = 1 with an arithmetic series; list values; discriminant < 0 gives an interval of g.", profile={"answer": "exact fractions"}, gen=q06, orig="5/21; 3/70")

# Examiner-report traps (9MA0 31 June 2025 report)
ER = {
 "Q01_U01": ["Overlooking a case in 'at least one' (examiner report)", "Using P(W) instead of P(W ∩ X), ie missing that only green then yellow is needed (examiner report)", "Non-exact answers (examiner report)"],
 "Q02_U01": ["Choosing a coach by the mean or by the sample size instead of the spread (examiner report)", "Not linking a larger s.d. to more extreme (faster) times (examiner report)"],
 "Q03_U01": ["Truncating instead of rounding (examiner report)", "Misreading 'more than' as 'at least' (examiner report)", "Calculator notation instead of B(n, p)"],
 "Q03_U02": ["Using P(X = x) instead of the cumulative tail (examiner report)", "Comparing with 0.05 in a two-tailed test (examiner report)", "Critical region with only one tail (examiner report)"],
 "Q04_U01": ["Naming the wrong technique, eg stratified or quota (examiner report)"],
 "Q04_U03": ["Wrong units for the gradient (examiner report)", "Interpreting the intercept as a minimum (examiner report)"],
 "Q04_U04": ["No reason linked to the sign of the gradient (examiner report)"],
 "Q04_U05": ["Wrong direction for H₁ (examiner report)", "Comparing the coefficient instead of the p-value with 0.05 (examiner report)", "Conclusion not in context (examiner report)"],
 "Q04_U06": ["Imprecise sample description (examiner report)", "A population that does not contain the sample (examiner report)"],
 "Q05_U01": ["Continuity correction or treating the variable as discrete (examiner report)"],
 "Q05_U02": ["Sign errors in the z values (examiner report)", "Standardising with the probability instead of the z value (examiner report)", "z values not accurate enough, losing σ accuracy (examiner report)", "Adding instead of multiplying in (c) (examiner report)"],
 "Q06_U01": ["Wrong number of terms in the series (examiner report)", "Wrong values listed for the interval (examiner report)", "Wrong critical region, eg g < a and g < b (examiner report)", "Including values where the discriminant is 0"],
}
def _wrap(g, errs):
    def w():
        out = g()
        for s in out:
            if "approved pilot" not in s["variation"]: s["common_errors"] = errs
        return out
    w.__name__ = g.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)

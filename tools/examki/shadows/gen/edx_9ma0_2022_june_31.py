"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2022 Paper 31 (Statistics). 3 shadows per unit."""
from ek9 import *
import random
P = "EDX_9MA0_2022_JUNE_31"
U = {}; SKIP = {}

# Q01 binomial point + tail; normal approximation
def q01a():
    out = []
    for who, act, n, p, k, m in (("Priya", "takes a penalty kick and scores", 20, 0.35, 4, 6), ("Tomasz", "shoots a free throw and scores", 12, 0.62, 5, 8), ("Ella", "fires an arrow and hits the gold ring", 18, 0.27, 6, 3)):
        e = bpmf(n, p, k); g = 1 - bcdf(n, p, m - 1); assert (a3(e), a3(g)) != ("0.0197", "0.920") and 0.05 < g < 0.98
        out.append(sh("new context and values", f"{who} {act.split(' and ')[0].replace('takes', 'takes').strip()} {n} times.\n\nEach time, the probability that {who} {act.split(' and ')[1]} is {p}\n\nThe random variable X represents the number of times {who} {act.split(' and ')[1].split(' ')[0]} in {n} attempts.\n\n(a) Find\n\n(i) P(X = {k})\n\n(ii) P(X ≥ {m})\n\n(3)",
          f"(i) {a3(e)}; (ii) {a3(g)}",
          ms(("M1", f"Writing or using B({n}, {p})", f"May be implied by one correct answer to 3 s.f. or by P(X ≤ {m-1}) = awrt {a3(bcdf(n, p, m-1))}"), ("A1", f"(i) awrt {a3(e)}"), ("A1", f"(ii) 1 − P(X ≤ {m-1}) = awrt {a3(g)}")),
          [f"X ~ B({n}, {p})", f"P(X = {k}) = {n}C{k} × {p}^{k} × {round(1-p, 2)}^{n-k} = {e:.5f}", f"P(X ≥ {m}) = 1 − P(X ≤ {m-1}) = {g:.5f}"],
          [f"Using 1 − P(X ≤ {m}) for P(X ≥ {m})", "Miscopying the calculator value", "Using calculator notation instead of B(n, p)"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="probability (binomial)", method="Model B(n, p); point probability and an inclusive upper tail via 1 − P(X ≤ m − 1).", profile={"givens": "integer n, 2 d.p. p", "answer": "3 s.f. probabilities"}, gen=q01a, orig="0.0197; 0.920")

def q01b():
    out = []
    for who, act, p, n, t in (("Priya", "scores", 0.35, 300, 95), ("Tomasz", "scores", 0.62, 200, 115), ("Ella", "hits the gold ring", 0.27, 400, 98)):
        mu = n*p; var = n*p*(1-p); assert t < mu
        pr = 1 - Phi((t + 0.5 - mu)/math.sqrt(var)); nocc = 1 - Phi((t - mu)/math.sqrt(var)); assert a3(pr) != a3(nocc) and a3(pr) != "0.885"
        out.append(sh("new values", f"Each time {who} takes a shot, the probability that {who} {act} is {p}\n\n{who} now takes {n} shots.\n\n(b) Use a normal approximation to calculate the probability that {who} {act} more than {t} times.\n\n(3)",
          f"{a3(pr)}",
          ms(("B1", f"Correct normal model N({mu:g}, {var:g})", f"Or in words: normal with mean {mu:g} and variance {var:g} (sd awrt {math.sqrt(var):.3g})"), ("M1", f"Continuity correction: P(Y > {t + 0.5})", f"Allow {t - 0.5} or {t + 1.5}; may be seen in standardisation"), ("A1", f"awrt {a3(pr)}", f"Dependent on sight of {t + 0.5}; no correction gives {a3(nocc)}, which is M0; the exact binomial value scores M0A0")),
          [f"Y ~ N(np, np(1 − p)) = N({mu:g}, {var:g})", f"P(X > {t}) ≈ P(Y > {t + 0.5})", f"z = ({t + 0.5} − {mu:g})/√{var:g} = {(t + 0.5 - mu)/math.sqrt(var):.4f}", f"Probability = {pr:.5f}"],
          ["No continuity correction (examiner report)", "Using the standard deviation as the variance in N(μ, σ²)", "Using the exact binomial instead of the approximation"], cw="Use a normal approximation"))
    return out
U["Q01_U02"] = dict(type="probability (normal approximation to binomial)", method="N(np, np(1 − p)) with continuity correction.", profile={"answer": "3 s.f. probability above 0.5"}, gen=q01b, orig="0.885")

# Q02 normal: show sigma; between; expected profit; binomial batch acceptance
Q02P = (dict(item="wooden dowels", var="length", u="cm", mu=12, sd=F(8, 100), pct="2.5%", tail=0.025, lo=F(1188, 100), hi=F(1210, 100), N=500, cost=15, scrap=4, sell=40, extra=8),
        dict(item="glass tiles", var="width", u="mm", mu=150, sd=F(12, 100), pct="1%", tail=0.01, lo=F(14985, 100), hi=F(15020, 100), N=800, cost=30, scrap=10, sell=75, extra=12),
        dict(item="steel bolts", var="length", u="mm", mu=45, sd=F(15, 100), pct="5%", tail=0.05, lo=F(4480, 100), hi=F(4518, 100), N=600, cost=12, scrap=3, sell=35, extra=6))
def q02_vals(d):
    z = invPhi(d['tail']); a = round(d['mu'] + z*float(d['sd']), 3); s = (a - d['mu'])/z
    plo = Phi((float(d['lo']) - d['mu'])/float(d['sd'])); phi_ = 1 - Phi((float(d['hi']) - d['mu'])/float(d['sd'])); pm = 1 - plo - phi_
    pr = (d['sell'] - d['cost'])*pm + (d['scrap'] - d['cost'])*plo + (d['sell'] - d['cost'] - d['extra'])*phi_
    return z, a, s, plo, phi_, pm, pr
def q02a():
    out = []
    for d in Q02P:
        z, a, s, *_ = q02_vals(d); assert round(s, 2) == float(d['sd']) and abs(s - float(d['sd'])) > 1e-6
        out.append(sh(f"new context, {d['pct']} lower tail", f"A manufacturer uses a machine to make {d['item']}.\n\nThe {d['var']} of a {d['item'][:-1]}, L {d['u']}, is normally distributed with\n\n• a mean of {d['mu']} {d['u']}\n• a standard deviation of x {d['u']}\n\nGiven that the proportion of {d['item']} less than {a:.3f} {d['u']} in {d['var']} is {d['pct']}\n\n(a) show that x = {float(d['sd']):.2f} to 2 decimal places.\n\n(2)",
          f"x = ({a:.3f} − {d['mu']})/({z:.4f}) = {s:.5f}… = {float(d['sd']):.2f} (2 d.p.)",
          ms(("M1", f"P(L < {a:.3f}) = {d['tail']} ⇒ ({a:.3f} − {d['mu']})/x = {z:.4f}", f"Allow σ for x and awrt ±{abs(z):.3g}"), ("A1cso*", f"x = {float(d['sd']):.2f} with a correct expression and no incorrect working", f"SC B1 (M0A1) for verifying: ({a:.3f} − {d['mu']})/{float(d['sd']):.2f} = {(a - d['mu'])/float(d['sd']):.4f} ≈ {z:.3f}")),
          [f"z-value for the lower {d['pct']} is {z:.4f}", f"({a:.3f} − {d['mu']})/x = {z:.4f}", f"x = {s:.5f} = {float(d['sd']):.2f} (2 d.p.)"],
          ["Using +z and fudging the sign later (examiner report)", "Stating the z value to too few figures"], cw="Show that"))
    return out
def q02bc():
    out = []
    for d in Q02P:
        z, a, s, plo, phi_, pm, pr = q02_vals(d); tot = d['N']*pr/100; it = f"{d['item'][:-1]}"
        assert round(tot) != 122 and abs(tot - round(tot)) > 0.05
        out.append(sh("new context and prices", f"A manufacturer uses a machine to make {d['item']}.\n\nThe {d['var']} of a {it}, L {d['u']}, is normally distributed with mean {d['mu']} {d['u']} and standard deviation {float(d['sd']):.2f} {d['u']}.\n\n(b) Calculate the proportion of {d['item']} that are between {float(d['lo']):g} {d['u']} and {float(d['hi']):g} {d['u']} in {d['var']}.\n\n(1)\n\nThe cost of producing a single {it} is {d['cost']}p\n\nA {it}\n\n• where L < {float(d['lo']):g} is sold for scrap for {d['scrap']}p\n• where {float(d['lo']):g} ≤ L ≤ {float(d['hi']):g} is sold for {d['sell']}p\n• where L > {float(d['hi']):g} is trimmed for an extra cost of {d['extra']}p and then sold for {d['sell']}p\n\n(c) Calculate the expected profit per {d['N']} of the {d['item']}.\nGive your answer to the nearest pound.\n\n(5)",
          f"(b) {a3(pm)}; (c) £{round(tot)}",
          ms(("B1", f"(b) awrt {a3(pm)}"), ("B1", f"(c) P(L < {float(d['lo']):g}) = awrt {a3(plo)} or P(L > {float(d['hi']):g}) = awrt {a3(phi_)}"), ("B1", f"(c) Both awrt {a3(plo)} and awrt {a3(phi_)}"),
             ("M1", f"(c) Expected profit per {it} = {d['sell'] - d['cost']} × {a3(pm)} + ({d['scrap'] - d['cost']}) × {a3(plo)} + {d['sell'] - d['cost'] - d['extra']} × {a3(phi_)}", "Or income for all three groups with at least two correct and no extras"),
             ("M1d", f"(c) × {d['N']} (or their total income − {d['N']} × {d['cost']}p)", "Must be consistent in pence or pounds"), ("A1", f"(c) awrt £{round(tot)}", "Using integer numbers of items is A0")),
          [f"P(middle) = {pm:.5f}", f"P(L < {float(d['lo']):g}) = {plo:.5f}, P(L > {float(d['hi']):g}) = {phi_:.5f}", f"Profits: {d['sell'] - d['cost']}p, {d['scrap'] - d['cost']}p, {d['sell'] - d['cost'] - d['extra']}p", f"Expected profit per {it} = {pr:.4f}p", f"× {d['N']} = {d['N']*pr:.1f}p = £{tot:.2f} ≈ £{round(tot)}"],
          ["Using the limit from (a) instead of the stated lower limit (examiner report)", "Rounding probabilities to 2 s.f. (examiner report)", "Forgetting to subtract the production cost or the extra cost", "Rounding the numbers of items to integers"], cw="Calculate"))
    return out
U["Q02_U01"] = dict(type="probability (normal, show σ)", method="Standardise with the inverse-normal z value and solve for σ.", profile={"givens": "3 d.p. boundary", "answer": "show σ to 2 d.p."}, gen=q02a, orig="x = 0.05")
U["Q02_U02"] = dict(type="probability (normal, expected value in context)", method="Three normal probabilities; expected profit = Σ profit × probability; scale up; nearest pound.", profile={"answer": "3 s.f. probability; whole pounds"}, gen=q02bc, orig="0.849; £122")

def q02d():
    out = []
    for item, p, n, k, aim in (("light switches", 0.02, 150, 7, 95), ("pens", 0.035, 120, 6, 90), ("memory cards", 0.01, 250, 4, 90)):
        acc = bcdf(n, p, k - 1); ok = acc > aim/100
        concl = f"likely to achieve its aim since {acc:.4f} {'>' if ok else '<'} {aim/100:.2f}"
        if not ok: concl = "un" + concl
        out.append(sh("new context; aim " + ("achieved (flipped)" if ok else "not achieved"), f"A manufacturer makes {item} in large batches.\n\nThe {item} each have a probability of {p} of having a fault.\n\nA random sample of {n} {item} is taken from each batch and the batch is accepted if fewer than {k} {item} are faulty.\n\nThe manufacturer's aim is for {aim}% of batches to be accepted.\n\n(d) Explain whether the manufacturer is likely to achieve its aim.\n\n(4)",
          f"P(X ≤ {k-1}) = {acc:.4f}: the manufacturer is {concl}",
          ms(("M1", f"Selecting X ~ B({n}, {p})", f"Allow B({n}, {round(1-p, 3)}) or Po({n*p:g})"), ("M1", f"Writing or using P(X ≤ {k-1}) (or P(X ≥ {k}))", f"Do not accept P(X ≤ {k}) unless P(X ≤ {k-1}) is found"), ("A1", f"awrt {acc:.4f} (or {1-acc:.4f})", "2 d.p. or better"), ("A1ft", f"Correct conclusion with a comparison: {concl}")),
          [f"X = number of faulty {item}, X ~ B({n}, {p})", f"Accepted if X < {k}, ie X ≤ {k-1}", f"P(X ≤ {k-1}) = {acc:.5f}", f"Compare with {aim/100:.2f}"],
          [f"Finding P(X ≤ {k}) instead of P(X < {k}) (examiner report)", "Using a normal approximation when p is very small (examiner report)", "A conclusion with no comparison"], cw="Explain"))
    return out
U["Q02_U03"] = dict(type="probability (binomial, judging an aim)", method="B(n, p); P(X ≤ k − 1); compare with the target proportion.", profile={"answer": "probability to 4 d.p. and conclusion"}, gen=q02d, orig="0.9176 < 0.95, unlikely")

# Q03 large data set rainfall
SKIP["Q03_U01"] = "Large data set recall (how trace rainfall is recorded). Changing it tests a different fact, so it is a new question, not a shadow (lesson 26)."
def q03bc():
    out = []
    for name, st, mon, yr, n, Sr, Srr, other, omean, belief, supports in (
            ("Kofi", "Hurn", "July", 2015, 31, F(568, 10), F(41293, 100), "Leeming", F(296, 100), "the mean Daily Total Rainfall in July is less in the South of the UK than in the North of the UK", True),
            ("Megan", "Leuchars", "June", 1987, 30, F(1023, 10), F(186147, 100), "Heathrow", F(412, 100), "the mean Daily Total Rainfall in June is greater in the North of the UK than in the South of the UK", False),
            ("Aisha", "Camborne", "September", 2015, 30, F(429, 10), F(31762, 100), "Leuchars", F(258, 100), "the mean Daily Total Rainfall in September is less in the South of the UK than in the North of the UK", True)):
        m = Sr/n; v = Srr/n - m*m; s = math.sqrt(v); assert v > 0; ss = math.sqrt(float(Srr - Sr*Sr/n)/(n - 1))
        south_is = st if st in ("Hurn", "Camborne", "Heathrow") else other
        less_south = (m < omean) if st == south_is else (omean < m)
        ok = ("less in the South" in belief and less_south) or ("greater in the North" in belief and less_south)
        assert ok == supports
        word = "provides evidence to support" if ok else "does not provide evidence to support"
        reason = f"{st if st != south_is else other} is in the North and {south_is} is in the South; the mean for {south_is} ({float(m if st == south_is else omean):.2f}) is {'smaller' if less_south else 'larger'} than for {other if st == south_is else st} ({float(omean if st == south_is else m):.2f})"
        out.append(sh("new station and month; " + ("supports the belief (flipped)" if ok else "does not support"), f"{name} uses the large data set to investigate the Daily Total Rainfall, r mm, for {st}.\n\n{name} uses the data for the {n} days of {mon} {yr} for {st} and calculates the following statistics\n\nn = {n}     Σr = {float(Sr):g}     Σr² = {float(Srr):g}\n\n(b) Use these statistics to calculate\n\n(i) the mean of the Daily Total Rainfall in {st} for {mon} {yr},\n\n(ii) the standard deviation of the Daily Total Rainfall in {st} for {mon} {yr}.\n\n(3)\n\n{name} believes that {belief}.\n\nThe mean Daily Total Rainfall in {other} for {mon} {yr} is {float(omean):.2f} mm to 2 decimal places.\n\n(c) State, giving a reason, whether this {word.split(' ')[0] if False else 'provides'} evidence to support {name}'s belief.\n\n(2)",
          f"(b)(i) {a3(float(m))} mm; (ii) {a3(s)} mm; (c) This {word} {name}'s belief: {reason}",
          ms(("B1", f"(b)(i) awrt {a3(float(m))}"), ("M1", f"(b)(ii) √({float(Srr):g}/{n} − mean²)", "ft their mean"), ("A1", f"(b)(ii) awrt {a3(s)}", f"Allow s = awrt {a3(ss)}; correct answers with no working score M1A1"),
             ("M1", f"(c) Stating that {other if st == south_is else st} is North of {south_is} (or {south_is} is further south)"), ("A1ft", f"(c) Correct comparison of the means and conclusion: this {word} the belief", "M1 must be awarded")),
          [f"Mean = {float(Sr):g}/{n} = {float(m):.4f}", f"Variance = {float(Srr):g}/{n} − {float(m):.4f}² = {float(v):.4f}", f"s.d. = {s:.4f}", f"Locations: {south_is} is in the South", f"Compare the means: {reason}"],
          ["Rounding the mean to 2 s.f. without a more accurate value (examiner report)", "Not knowing where the large data set stations are (examiner report)", "Forgetting the square root"], cw="Calculate; State"))
    return out
U["Q03_U02"] = dict(type="statistics (summary statistics, large data set)", method="Mean and s.d. from Σr and Σr²; use station locations to compare means with a belief.", profile={"givens": "1 d.p. and 2 d.p. sums", "answer": "3 s.f. values; conclusion"}, gen=q03bc, orig="5.64; 9.05; no evidence")

def q03d():
    out = []
    for setup, ans in (
            ("Ben uses the large data set to estimate the proportion of days with no rain in Hurn for the whole of May to October 2015 to be 0.41 to 2 decimal places.\n\n(d) Explain why the distribution B(10, 0.41) might not be a reasonable model for the number of days without rain for a 10‑day festival in Hurn in early May.", "The proportion of dry days varies through May to October, so 0.41 for the whole period may not be the probability for early May (p not constant)"),
            ("Jas uses the large data set to estimate the proportion of days with no rain in Camborne for 1987 to be 0.29 to 2 decimal places.\n\n(d) Explain why the distribution B(7, 0.29) might not be a reasonable model for the number of days without rain at Heathrow during a 7‑day cricket festival in 1987.", "The estimate is from Camborne, a different location (and climate) from Heathrow, so the probability of a dry day at Heathrow may be different"),
            ("Ola uses the large data set to estimate the proportion of days with no rain in Leeming for 2015 to be 0.35 to 2 decimal places.\n\n(d) Explain why the distribution B(21, 0.35) might not be a reasonable model for the number of days without rain during a 21‑day building project in Leeming, which runs on 21 consecutive days.", "Weather on consecutive days is not independent (a dry day is more likely to follow a dry day), so the trials are not independent")):
        out.append(sh("new setting; different model condition fails", setup + "\n\n(1)", ans, ms(("B1", f"A correct reason in context: {ans}", "Must be about why the binomial conditions fail here (independence or constant probability), in context")), ["List the binomial conditions", "Decide which one fails in this setting"], ["Saying 'n is too small'", "No context"], cw="Explain"))
    return out
U["Q03_U03"] = dict(type="statistics (critique a binomial model, large data set)", method="State which binomial condition (independence or constant p) fails, in context.", profile={"answer": "reason in context"}, gen=q03d, orig="p unlikely to be constant / days not independent")

# Q04 two-tailed binomial critical region
def q04():
    out = []
    for ctx, who, pct, n, obs, of_, did in (("A bus company knows from past records that 15% of its buses arrive late.", "A new timetable manager", 15, 40, 1, "of its buses", "arrived late"), ("A garage knows from past records that 20% of the cars it services need new tyres.", "A new mechanic", 20, 60, 15, "of the cars it services", "needed new tyres"), ("A library knows from past records that 25% of books borrowed are returned late.", "A new librarian", 25, 30, 13, "of the books borrowed", "were returned late")):
        p = pct/100; c1, c2 = crit_two(n, p); assert c1 is not None and c1 >= 0
        pl = bcdf(n, p, c1); pu = 1 - bcdf(n, p, c2 - 1); act = pl + pu
        inr = obs <= c1 or obs >= c2
        lo_txt = f"X = 0" if c1 == 0 else f"X ≤ {c1}"
        concl = (f"{obs} is in the critical region, so there is evidence of a change in the proportion" if inr else f"{obs} is not in the critical region, so there is no evidence of a change in the proportion")
        noun = ctx.split(' that ')[1]
        out.append(sh("new context; " + ("in the critical region" if inr else "not in the critical region (flipped)"), f"{ctx}\n\n{who} believes that there has been a change in this proportion.\n\nA random sample of {n} {of_} is taken.\n\n(a) Write down\n\n• a null hypothesis corresponding to no change in the proportion\n• an alternative hypothesis corresponding to the belief\n\n(1)\n\n(b) Using a 5% level of significance, find the critical region for a two-tailed test of the null hypothesis in (a)\n\nYou should state the probability of rejection in each tail, which should be less than 0.025\n\n(3)\n\n(c) Find the actual level of significance of the test based on your critical region from part (b)\n\n(1)\n\nIn the sample, {obs} of the {n} {did}.\n\n(d) With reference to part (b), comment on the belief.\n\n(1)",
          f"(a) H₀: p = {p}, H₁: p ≠ {p}; (b) {lo_txt} or X ≥ {c2} (P = {pl:.4f}, {pu:.4f}); (c) {act:.4f}; (d) {concl}",
          ms(("B1", f"(a) H₀: p = {p}  H₁: p ≠ {p}", "In terms of p or π; condone " + str(pct) + "% but not " + str(pct)), ("M1", f"(b) Use of X ~ B({n}, {p})", f"Implied by one of awrt {pl:.4f}, {1 - pu:.4f} or {pu:.4f}"), ("A1", f"(b) One tail correct: {lo_txt} or X ≥ {c2}"), ("A1", f"(b) Both: {lo_txt} and X ≥ {c2} with P = awrt {pl:.4f} and awrt {pu:.4f}", "SC M0A1A0 for both regions with no probabilities and no distribution"),
             ("B1ft", f"(c) awrt {act:.4f}", "ft the sum of their two tail probabilities"), ("B1ft", f"(d) {concl}", "Compatible statement about " + str(obs) + " and their CR, in context; no contradictions")),
          [f"X ~ B({n}, {p}) under H₀", f"Lower tail: P(X ≤ {c1}) = {pl:.4f} < 0.025, P(X ≤ {c1 + 1}) = {bcdf(n, p, c1 + 1):.4f} > 0.025", f"Upper tail: P(X ≥ {c2}) = {pu:.4f} < 0.025, P(X ≥ {c2 - 1}) = {1 - bcdf(n, p, c2 - 2):.4f} > 0.025", f"Actual significance = {act:.4f}", concl],
          ["Giving only one tail (one-tailed test)", "Stating P(X = c) as the critical region", "Using the probability just above 0.025 for the boundary"], cw="Write down; Find; Comment"))
    return out
U["Q04_U01"] = dict(type="hypothesis testing (two-tailed binomial critical region)", method="B(n, p) tails each < 0.025; actual significance = sum; compare observation.", profile={"answer": "critical regions, 4 d.p. probabilities, conclusion"}, gen=q04, orig="X = 0 or X ≥ 10; 0.0297; evidence of change")

# Q05 two-way table, Venn diagram, conditional probability
Q05P = (dict(org="A hospital has {T} staff.", grp="staff", cls=("doctors", "nurses", "porters"), cl="doctor", areas=("A", "B"), tab=((420, 180), (600, 240), (90, 70)), pct=(55, 30, 10), wf="work night shifts", Fw="a doctor", Hw="works night shifts", Rw="lives in area A"),
        dict(org="A university has {T} students.", grp="students", cls=("science", "arts", "business"), cl="science student", areas=("A", "B"), tab=((960, 540), (420, 380), (300, 200)), pct=(45, 20, 60), wf="live in university halls", Fw="a science student", Hw="lives in university halls", Rw="studies at campus A"),
        dict(org="A council has {T} employees.", grp="employees", cls=("managers", "clerical", "manual"), cl="manager", areas=("A", "B"), tab=((300, 140), (500, 260), (380, 220)), pct=(80, 35, 15), wf="have a company car", Fw="a manager", Hw="has a company car", Rw="works in area A"))
def q05_vals(d):
    tab = d['tab']; T = sum(a + b for a, b in tab); ps = [F(x, 100) for x in d['pct']]
    FHR = ps[0]*tab[0][0]; FHRn = ps[0]*tab[0][1]; FnHR = tab[0][0] - FHR; FnHRn = tab[0][1] - FHRn
    HR = ps[1]*tab[1][0] + ps[2]*tab[2][0]; HRn = ps[1]*tab[1][1] + ps[2]*tab[2][1]
    Ronly = tab[1][0] + tab[2][0] - HR; out_ = tab[1][1] + tab[2][1] - HRn
    v = dict(T=T, FHR=FHR, FHRn=FHRn, FnHR=FnHR, FnHRn=FnHRn, HR=HR, HRn=HRn, Ronly=Ronly, out=out_)
    assert all(F(x).denominator == 1 and x > 0 for x in v.values()); assert sum(v[k] for k in v if k != 'T') == T
    return v
def q05_stem(d, v, full=False):
    rows = "\n".join(f"{c.capitalize():<14} {a:>5} {b:>5}" for c, (a, b) in zip(d['cls'], d['tab']))
    s = d['org'].format(T=v['T']) + f"\n\nThe {d['grp']} are classified as {d['cls'][0]}, {d['cls'][1]} or {d['cls'][2]}.\n\nThe following table shows\n• the number of {d['grp']} in each classification\n• the two areas, A or B, for the {d['grp']}\n\n{'':<14} {'A':>5} {'B':>5}\n{rows}\n\nOne of the {d['grp']} is chosen at random.\n\n"
    if full:
        s += "".join(f"• {pc}% of {c} in both area A and area B {d['wf']}\n" for c, pc in zip(d['cls'], d['pct']))
        s += f"• Event F is that the person is {d['Fw']}\n• Event H is that the person {d['Hw']}\n• Event R is that the person {d['Rw']}\n\n"
    return s
def fr3(x): x = F(x); return f"{fs(x)} (awrt {a3(float(x))})"
def q05a():
    out = []
    for d in Q05P:
        v = q05_vals(d); p = F(sum(d['tab'][1]), v['T']); assert p != F(1, 5)
        out.append(sh("new table", q05_stem(d, v) + f"Find the probability that this person\n\n(a) is classified as {d['cls'][1]}.\n\n(1)", fr3(p), ms(("B1", f"{sum(d['tab'][1])}/{v['T']} or {fr3(p)}", "Allow equivalent")), [f"{sum(d['tab'][1])}/{v['T']} = {fs(p)}"], ["Using one area only"], cw="Find"))
    return out
def q05b():
    out = []
    for d in Q05P:
        v = q05_vals(d); num = d['tab'][1][1] + d['tab'][2][1]; p = F(num, v['T'])
        out.append(sh("new table", q05_stem(d, v) + f"Find the probability that this person\n\n(b) is in area B and is not classified as {d['cls'][0]}.\n\n(1)", fr3(p), ms(("B1", f"{num}/{v['T']} or {fr3(p)}", "Allow equivalent")), [f"({d['tab'][1][1]} + {d['tab'][2][1]})/{v['T']} = {fs(p)}"], [f"Treating it as conditional: {num}/{sum(t[1] for t in d['tab'])} (examiner report)", "Multiplying probabilities as if independent (examiner report)"], cw="Find"))
    return out
def q05cef():
    out = []
    for d in Q05P:
        v = q05_vals(d); pe = F(v['FnHRn'] + v['out'], v['T']); H = v['FHR'] + v['FHRn'] + v['HR'] + v['HRn']; pf = F(v['FHR'] + v['FHRn'], H)
        assert (pe, pf) != (F(263, 1825), F(728, 891))
        fig = [{"type": "venn3", "sets": ["H", "R", "F"], "note": "F overlaps H and R; F is not a subset", "given_regions": {"H ∩ R ∩ F′": int(v['HR']), "R only": int(v['Ronly']), "H ∩ F ∩ R′": int(v['FHRn']), "F only": int(v['FnHRn'])}, "to_complete": ["H ∩ R ∩ F", "R ∩ F ∩ H′", "H only", "outside"]}]
        out.append(sh("new table and percentages", q05_stem(d, v, True) + f"(c) Using this information, complete the Venn diagram.\n\n[Venn diagram: circles H, R and F. Given: H ∩ R ∩ F′ = {int(v['HR'])}, R only = {int(v['Ronly'])}, H ∩ F ∩ R′ = {int(v['FHRn'])}, F only = {int(v['FnHRn'])}]\n\n(4)\n\n(e) Find P([H ∪ R]′)\n\n(1)\n\n(f) Find P(F | H)\n\n(2)",
          f"(c) H ∩ R ∩ F = {int(v['FHR'])}, R ∩ F ∩ H′ = {int(v['FnHR'])}, H only = {int(v['HRn'])}, outside = {int(v['out'])}; (e) {fr3(pe)}; (f) {fr3(pf)}",
          ms(("M1", f"(c) Correct method for one missing value, eg {d['pct'][0]}% × {d['tab'][0][0]} = {int(v['FHR'])} or {d['pct'][1]}% × {d['tab'][1][1]} + {d['pct'][2]}% × {d['tab'][2][1]} = {int(v['HRn'])}"), ("B1", "(c) One of the four missing values correct"), ("B1", "(c) A second missing value correct"), ("A1", f"(c) Fully correct: {int(v['FHR'])}, {int(v['FnHR'])}, {int(v['HRn'])}, {int(v['out'])}"),
             ("B1ft", f"(e) ({int(v['FnHRn'])} + {int(v['out'])})/{v['T']} = {fr3(pe)}", "ft their outside value"), ("M1", f"(f) ({int(v['FHRn'])} + {int(v['FHR'])})/({int(v['FHRn'])} + {int(v['FHR'])} + {int(v['HR'])} + {int(v['HRn'])})", "n/(sum of their four values in H)"), ("A1", f"(f) {fr3(pf)}")),
          [f"F ∩ H ∩ R = {d['pct'][0]}% × {d['tab'][0][0]} = {int(v['FHR'])}; F ∩ R ∩ H′ = {int(v['FnHR'])}", f"H only = {d['pct'][1]}% × {d['tab'][1][1]} + {d['pct'][2]}% × {d['tab'][2][1]} = {int(v['HRn'])}", f"Outside = {d['tab'][1][1] + d['tab'][2][1]} − {int(v['HRn'])} = {int(v['out'])}", f"(e) {int(v['FnHRn']) + int(v['out'])}/{v['T']}", f"(f) {int(v['FHR'] + v['FHRn'])}/{int(H)}"],
          ["Leaving the region outside all circles empty (examiner report)", "Using P(F ∩ H)/P(F) instead of /P(H)", "Missing the F only value in [H ∪ R]′"], cw="Complete; Find"))
    return out
def q05d():
    out = []
    for d in Q05P:
        v = q05_vals(d); p = F(d['tab'][0][1], v['T']); assert p != F(76, 365)
        out.append(sh("new table", q05_stem(d, v) + f"• Event F is that the person is {d['Fw']}\n• Event R is that the person {d['Rw']}\n\n(d) Find P(R′ ∩ F)\n\n(1)", fr3(p), ms(("B1", f"{d['tab'][0][1]}/{v['T']} or {fr3(p)}")), [f"R′ ∩ F = {d['cls'][0]} in area B = {d['tab'][0][1]}", f"{d['tab'][0][1]}/{v['T']}"], ["Using R ∩ F", "Dividing by the number in area B"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="probability (two-way table)", method="Row total / grand total.", profile={"answer": "fraction or 3 s.f."}, gen=q05a, orig="1/5")
U["Q05_U02"] = dict(type="probability (two-way table, joint)", method="Sum the cells / grand total (not conditional).", profile={"answer": "fraction or 3 s.f."}, gen=q05b, orig="34/365")
U["Q05_U03"] = dict(type="probability (Venn diagram, conditional)", method="Percentages of table cells fill the Venn regions; complement of union; conditional = intersection / given.", profile={"givens": "integer counts, whole %", "answer": "integer regions; fractions"}, gen=q05cef, orig="481, 259, 40, 130; 263/1825; 728/891")
U["Q05_U04"] = dict(type="probability (two-way table, set notation)", method="Read R′ ∩ F from the table.", profile={"answer": "fraction or 3 s.f."}, gen=q05d, orig="76/365")

# Q06 scatter, PMCC test, log-log model. Data made in code; r and line from the data.
Q06P = (dict(who="Callum", desc="the time, t minutes, each person takes to run 1 km and the number of hours, w, each person spent training in the last month", X="w", Y="t", xr=(4, 60), a=7.2, k=-0.11, noise=0.018, n=17, unit="people", seed=3, ctx_inc="hours of training", ctx_dec="time to run 1 km", rng=(-0.99, -0.8)),
        dict(who="Leah", desc="the light intensity, I lux, measured at each position and the distance, d cm, of that position from a lamp", X="d", Y="I", xr=(20, 200), a=60000, k=-1.96, noise=0.03, n=12, unit="positions", seed=5, ctx_inc="distance from the lamp", ctx_dec="light intensity", rng=(-0.999, -0.95)),
        dict(who="Imran", desc="the time, s seconds, each person takes to type a set passage and the number of minutes, v, each person spent practising typing in the last week", X="v", Y="s", xr=(10, 300), a=95, k=-0.19, noise=0.05, n=14, unit="people", seed=11, ctx_inc="minutes practising", ctx_dec="time to type the passage", rng=(-0.85, -0.65)))
def q06_data(d):
    rng = random.Random(d['seed'])
    for _ in range(5000):
        xs = sorted(round(math.exp(rng.uniform(math.log(d['xr'][0]), math.log(d['xr'][1])))) for _ in range(d['n']))
        ys = [d['a']*x**d['k']*10**rng.gauss(0, d['noise']) for x in xs]
        ys = [round(y, 1) if y < 100 else round(y) for y in ys]
        lx = [math.log10(x) for x in xs]; ly = [math.log10(y) for y in ys]; mx = sum(lx)/len(lx); my = sum(ly)/len(ly)
        sxy = sum((a - mx)*(b - my) for a, b in zip(lx, ly)); sxx = sum((a - mx)**2 for a in lx); syy = sum((b - my)**2 for b in ly)
        r = sxy/math.sqrt(sxx*syy); b = sxy/sxx; c = my - b*mx
        if d['rng'][0] < r < d['rng'][1]: return xs, ys, round(r, 3), round(b, 2 if abs(b) >= 0.1 else 3), round(c, 2)
    raise ValueError("no data")
def q06_stem(d): return f"{d['who']} is investigating a relationship. {d['who']} takes a random sample of {d['n']} {d['unit']} and records {d['desc']}.\n\n"
def q06a():
    out = []
    for d in Q06P:
        xs, ys, r, b, c = q06_data(d); weak = abs(r) < 0.6
        ans = f"As {d['X']} (the {d['ctx_inc']}) increases, {d['Y']} (the {d['ctx_dec']}) " + ("tends to decrease, but the relationship is weak" if weak else "decreases, with each extra unit having less effect (the curve flattens)")
        out.append(sh("new context", q06_stem(d) + f"The results are shown on the scatter diagram.\n\n(a) Interpret the nature of the relationship between {d['Y']} and {d['X']}\n\n(1)", ans,
          ms(("B1", f"Idea that as {d['X']} increases {d['Y']} decreases, in context ({d['ctx_inc']}, {d['ctx_dec']})", "Do not allow 'negative correlation' with no context")), ["Look at the overall trend", "Describe it in context"], ["'Negative correlation' with no context (examiner report)"],
          figures=[{"type": "scatter", "x_label": d['X'], "y_label": d['Y'], "points": [[x, y] for x, y in zip(xs, ys)]}], cw="Interpret"))
    return out
def q06b():
    out = []
    for d in Q06P:
        xs, ys, r, b, c = q06_data(d); cv = pmcc_cv(d['n'], 0.05); sig = r < -cv
        concl = ("reject H₀: there is evidence of a negative correlation between x and y" if sig else "do not reject H₀: there is insufficient evidence of a negative correlation between x and y")
        out.append(sh("new data; " + ("significant" if sig else "not significant (flipped)"), q06_stem(d) + f"{d['who']} codes the data using the formulae\n\nx = log₁₀ {d['X']}\ny = log₁₀ {d['Y']}\n\nThe product moment correlation coefficient between x and y is {r}\n\n(b) Test whether or not there is significant evidence of a negative correlation between x and y\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n• state the critical value used\n\n(3)",
          f"H₀: ρ = 0, H₁: ρ < 0; critical value −{cv:.4f}; {r} {'<' if sig else '>'} −{cv:.4f}, {concl}",
          ms(("B1", "H₀: ρ = 0  H₁: ρ < 0", "In terms of ρ (allow p)"), ("M1", f"Critical value −{cv:.4f} (allow ±)", f"Or any cv with {cv - 0.1:.1f} < |cv| < {cv + 0.1:.1f}"), ("A1", f"Correct conclusion: {concl}", f"If +{cv:.4f} is given, the comparison {cv:.4f} {'<' if sig else '>'} {abs(r)} must be seen; contradictions score A0")),
          [f"n = {d['n']}, one-tailed 5%: cv = −{cv:.4f}", f"Compare {r} with −{cv:.4f}", concl],
          ["Comparing the positive critical value with the negative r (examiner report)", "Using r instead of ρ in the hypotheses (examiner report)", "Two-tailed critical value"], cw="Test"))
    return out
def q06c():
    out = []
    for d in Q06P:
        xs, ys, r, b, c = q06_data(d); a = 10**c; assert (b, c) != (-0.05, 1.92)
        out.append(sh("new line of best fit", q06_stem(d) + f"{d['who']} codes the data using the formulae\n\nx = log₁₀ {d['X']}\ny = log₁₀ {d['Y']}\n\nThe equation of the line of best fit of y on x is\n\ny = {b}x + {c}\n\n(c) Use the equation of the line of best fit of y on x to find a model for {d['Y']} on {d['X']} in the form\n\n{d['Y']} = a{d['X']}ᵏ\n\nwhere a and k are constants to be found.\n\n(5)",
          f"{d['Y']} = {sf(a)}{d['X']}^({b})  (a = 10^{c} = {sf(a)}, k = {b})",
          ms(("M1", f"Substitutes: log₁₀ {d['Y']} = {b} log₁₀ {d['X']} + {c}"), ("M1", f"Power law: log₁₀ {d['Y']} = log₁₀ {d['X']}^({b}) + {c} (or making {d['Y']} the subject)"), ("M1", f"Combining or separating logs, eg {d['Y']} = 10^{c} × 10^({b} log₁₀ {d['X']})"), ("M1", f"Removes logs: {d['Y']} = 10^{c} {d['X']}^({b}), or log₁₀ a = {c} and k = {b}"), ("A1", f"{d['Y']} = awrt {sf(a)}{d['X']}^({b}) or {d['Y']} = 10^{c} {d['X']}^({b})", f"a = awrt {sf(a)} and k = {b} scores 5/5")),
          [f"log₁₀ {d['Y']} = {b} log₁₀ {d['X']} + {c}", f"{d['Y']} = 10^{c} × {d['X']}^({b})", f"a = {a:.4f}, k = {b}"],
          ["Keeping a + between the terms after taking powers of 10 (examiner report)", "Errors with the laws of indices (examiner report)", f"Taking a = {c} instead of 10^{c}"], cw="Use; find"))
    return out
U["Q06_U01"] = dict(type="statistics (interpret a scatter diagram)", method="Describe the relationship in context.", profile={"answer": "description in context"}, gen=q06a, orig="as m increases h decreases")
U["Q06_U02"] = dict(type="hypothesis testing (PMCC, one-tailed)", method="H₁: ρ < 0; table critical value for n; compare.", profile={"givens": "3 d.p. r", "answer": "cv to 4 d.p.; conclusion"}, gen=q06b, orig="cv −0.3887; evidence of negative correlation")
U["Q06_U03"] = dict(type="statistics (log-log regression to power law)", method="Substitute logs, combine, remove logs: a = 10^c, k = gradient.", profile={"givens": "2 d.p. coefficients", "answer": "a to 3 s.f., k exact"}, gen=q06c, orig="h = 83.2m^(−0.05)")

"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2023 Paper 31 (Statistics). 3 shadows per unit."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2023_JUNE_31"
U = {}; SKIP = {}

# Q01 Venn diagram, B and C independent (A and C disjoint)
Q01P = ((F(22, 100), F(18, 100), F(12, 100), F(10, 100), F(40, 100)), (F(6, 100), F(10, 100), F(20, 100), F(45, 100), F(75, 100)), (F(8, 100), F(36, 100), F(20, 100), F(24, 100), F(80, 100)))
def q01_vals(a, ab, b, bc, PB):
    assert ab + b + bc == PB; p = bc/PB - bc; q = 1 - (a + ab + b + bc + p); assert p > 0 and q > 0; return p, q
def q01_stem(a, ab, b, bc, PB):
    return f"[Venn diagram: events A, B and C. A and C do not overlap. A only: {dec(a)}; A ∩ B: {dec(ab)}; B only: {dec(b)}; B ∩ C: {dec(bc)}; C only: p; outside all three: q]\n\nThe Venn diagram, where p and q are probabilities, shows the three events A, B and C and their associated probabilities.\n\n"
def q01a(): return [sh("new diagram", q01_stem(*pr) + "(a) Find P(A)\n\n(1)", dec(pr[0] + pr[1]), ms(("B1", dec(pr[0] + pr[1]))), [f"{dec(pr[0])} + {dec(pr[1])}"], ["Including B only"], cw="Find") for pr in Q01P]
def q01b():
    out = []
    for pr in Q01P:
        p, q = q01_vals(*pr); a, ab, b, bc, PB = pr; assert (p, q) != (F(2, 10), F(7, 100))
        out.append(sh("new diagram", q01_stem(*pr) + "The events B and C are independent.\n\n(b) Find the value of p and the value of q\n\n(3)", f"p = {dec(p)}, q = {dec(q)}",
          ms(("M1", f"P(B ∩ C) = P(B) × P(C): {dec(bc)} = {dec(PB)} × ({dec(bc)} + p)"), ("A1", f"p = {dec(p)}"), ("B1ft", f"q = {dec(q)}", "ft their p: q = " + dec(1 - a - ab - b - bc) + " − p")),
          [f"P(B) = {dec(PB)}", f"{dec(bc)} = {dec(PB)}({dec(bc)} + p) ⇒ p = {dec(p)}", f"q = 1 − (sum) = {dec(q)}"], ["Using P(B ∩ C) = P(B) + P(C)", "Forgetting B ∩ C is part of C"], cw="Find"))
    return out
def q01c():
    out = []
    for pr in Q01P:
        p, q = q01_vals(*pr); a, ab, b, bc, PB = pr; r = a/(1 - PB); assert r != F(13, 40)
        out.append(sh("new diagram", q01_stem(*pr) + f"The events B and C are independent, so p = {dec(p)} and q = {dec(q)}\n\n(c) Find P(A | B′)\n\n(2)", f"{fs(r)} = {dec(r) if terminates(r) else sf(float(r))}",
          ms(("M1", f"P(A ∩ B′)/P(B′) = {dec(a)}/{dec(1 - PB)}"), ("A1", f"{fs(r)} or {dec(r) if terminates(r) else 'awrt ' + sf(float(r))}")), [f"P(A ∩ B′) = {dec(a)}", f"P(B′) = {dec(1 - PB)}"], ["Using P(A ∩ B′)/P(A)", "Using P(A) instead of P(A ∩ B′)"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="probability (Venn diagram)", method="Add the regions in A.", profile={"answer": "2 d.p."}, gen=q01a, orig="0.38")
U["Q01_U02"] = dict(type="probability (independence)", method="P(B ∩ C) = P(B)P(C); total 1.", profile={"answer": "2 d.p."}, gen=q01b, orig="p = 0.2, q = 0.07")
U["Q01_U03"] = dict(type="probability (conditional)", method="P(A ∩ B′)/P(B′).", profile={"answer": "fraction / 3 s.f."}, gen=q01c, orig="0.325")

# Q02 binomial: packets in boxes; test claim p < p0
Q02P = (dict(item="cereal boxes", cont="a free toy", box="cases", n=30, p=F(1, 6), k=7, m=3, B=6, j=1, N=120, obs=12, cond="each cereal box contains a toy independently of the other boxes in the case"),
        dict(item="seed packets", cont="a voucher", box="cartons", n=25, p=F(1, 5), k=4, m=2, B=8, j=1, N=90, obs=11, cond="the probability that a seed packet contains a voucher is the same (constant) for every packet"),
        dict(item="chocolate bars", cont="a golden ticket", box="crates", n=50, p=F(1, 8), k=5, m=3, B=4, j=2, N=150, obs=13, cond="every crate contains exactly 50 bars (a fixed number of trials) and bars contain a ticket independently"))
def q02_txt(d):
    if d['item'] == 'cereal boxes': return f"A factory fills cereal boxes and {fs(d['p'])} of the boxes contain a free toy."
    return f"A machine wraps {d['item']} and {fs(d['p'])} of the {d['item']} contain {d['cont']}." if d['cont'] != "cracked" else f"Eggs are packed into trays and {fs(d['p'])} of the eggs are cracked."
def q02a():
    out = []
    for d in Q02P:
        word = "are cracked" if d['cont'] == "cracked" else f"contain {d['cont']}"
        out.append(sh("new context; different condition", q02_txt(d) + f"\n\nThe {d['item']} are placed in {d['box']}, with {d['n']} in each.\n\nThe random variable T represents the number of {d['item']} in a {d['box'][:-1]} that {word}.\n\n(a) State a condition needed for T to be modelled by B({d['n']}, {fs(d['p'])})\n\n(1)", d['cond'], ms(("B1", f"A suitable condition in context, eg {d['cond']}", "Must be in context")), ["Binomial conditions: fixed n, independence, constant p, two outcomes"], ["No context", "'Large n'"], cw="State"))
    return out
def q02bc():
    out = []
    for d in Q02P:
        n, p, k, m, B, j = d['n'], float(d['p']), d['k'], d['m'], d['B'], d['j']; e = bpmf(n, p, k); lo = bcdf(n, p, m - 1); kk = bpmf(B, lo, j)
        word = "cracked eggs" if d['cont'] == "cracked" else f"{d['item']} containing {d['cont']}"
        out.append(sh("new context and values", q02_txt(d) + f"\n\nThe {d['item']} are placed in {d['box']}, with {d['n']} in each, and T ~ B({n}, {fs(d['p'])}) represents the number of {word} in a {d['box'][:-1]}.\n\nA {d['box'][:-1]} is selected at random.\n\n(b) Find\n\n(i) the probability that the {d['box'][:-1]} has exactly {k} {word},\n\n(ii) the probability that the {d['box'][:-1]} has fewer than {m} {word}.\n\n(2)\n\nA shop buys {B} of these {d['box']}.\n\n(c) Find the probability that exactly {j} of these {B} {d['box']} have fewer than {m} {word}.\n\n(2)",
          f"(b)(i) {a3(e)}; (ii) {a3(lo)}; (c) {a3(kk)}", ms(("B1", f"(b)(i) awrt {a3(e)}"), ("B1", f"(b)(ii) P(T ≤ {m - 1}) = awrt {a3(lo)}"), ("M1", f"(c) K ~ B({B}, {a3(lo)})"), ("A1", f"(c) awrt {a3(kk)}")),
          [f"P(T = {k}) = {e:.5f}", f"P(T < {m}) = P(T ≤ {m - 1}) = {lo:.5f}", f"K ~ B({B}, {lo:.5f}), P(K = {j}) = {kk:.5f}"], [f"Using P(T ≤ {m}) for fewer than {m}", "Not setting up a second binomial for the boxes"], cw="Find"))
    return out
def q02d():
    out = []
    for d in Q02P:
        N, p, obs = d['N'], float(d['p']), d['obs']; pv = bcdf(N, p, obs); sig = pv < 0.05
        word = "eggs that are cracked" if d['cont'] == "cracked" else f"{d['item']} containing {d['cont']}"
        concl = (f"{pv:.4f} < 0.05, reject H₀: there is evidence to support the claim that the proportion of {word} is less than {fs(d['p'])}" if sig else f"{pv:.4f} > 0.05, do not reject H₀: there is insufficient evidence to support the claim that the proportion of {word} is less than {fs(d['p'])}")
        out.append(sh("new claim; " + ("significant" if sig else "not significant (flipped)"), q02_txt(d) + f"\n\nA shopkeeper claims that the proportion of {word} is less than {fs(d['p'])}\n\nA random sample of {N} {d['item']} is taken and {obs} {'are cracked' if d['cont'] == 'cracked' else 'contain ' + d['cont']}.\n\n(d) Use a suitable test to assess the shopkeeper's claim.\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n\n(4)",
          f"H₀: p = {fs(d['p'])}, H₁: p < {fs(d['p'])}; X ~ B({N}, {fs(d['p'])}); P(X ≤ {obs}) = {pv:.4f}; {concl}", ms(("B1", f"H₀: p = {fs(d['p'])}  H₁: p < {fs(d['p'])}"), ("M1", f"X ~ B({N}, {fs(d['p'])})"), ("A1", f"P(X ≤ {obs}) = awrt {pv:.3f}", "Or the correct critical region with its probability"), ("A1", f"Conclusion in context: {concl}", "No contradictory statements")),
          [f"Under H₀ X ~ B({N}, {fs(d['p'])})", f"P(X ≤ {obs}) = {pv:.5f}", "One-tailed: compare with 0.05", concl], [f"Using P(X = {obs})", "Two-tailed hypotheses", "Normal approximation without continuity correction"], cw="Use a suitable test"))
    return out
U["Q02_U01"] = dict(type="probability (binomial conditions)", method="State a binomial condition in context.", profile={"answer": "condition in context"}, gen=q02a, orig="independence / constant p")
U["Q02_U02"] = dict(type="probability (binomial within binomial)", method="B(n, p) probabilities; second binomial for boxes.", profile={"answer": "3 s.f."}, gen=q02bc, orig="0.173; 0.0616; 0.0313")
U["Q02_U03"] = dict(type="hypothesis testing (one-tailed binomial)", method="Lower-tail probability vs 5%.", profile={"answer": "probability and conclusion"}, gen=q02d, orig="0.0383, supports claim")

# Q03 large data set summary statistics; May-October bias
SKIP["Q03_U01"] = "Large data set recall (how to clean 'tr' entries). Changing it tests a different fact, so it is a new question, not a shadow (lesson 26)."
def q03b():
    out = []
    for nm, st, yr, var, u, Sx, Sxx in (("Asha", "Hurn", 2015, "Daily Total Rainfall", "mm", 341, 3122), ("Kai", "Camborne", 1987, "Daily Total Rainfall", "mm", 512, 5893), ("Lena", "Leuchars", 2015, "Daily Total Rainfall", "mm", 287, 2391)):
        n = 184; m = F(Sx, n); v = F(Sxx, n) - m*m; s = math.sqrt(v); ss = math.sqrt(float(F(Sxx) - F(Sx*Sx, n))/(n - 1)); assert v > 0 and a3(float(m)) != "2.12"
        out.append(sh("new station and year", f"{nm} is studying the {var}, x {u}, in {st} for {yr}\n\nUsing all 184 values from the large data set, {nm} estimates Σx = {Sx} and Σx² = {Sxx}\n\n(b) Calculate estimates for\n\n(i) the mean {var},\n\n(ii) the standard deviation of the {var}.\n\n(3)",
          f"(i) {a3(float(m))} {u}; (ii) {a3(s)} {u}", ms(("B1", f"(i) awrt {a3(float(m))}"), ("M1", f"(ii) √({Sxx}/184 − mean²)"), ("A1", f"(ii) awrt {a3(s)}", f"s gives {a3(ss)}, also allowed with correct use")),
          [f"Mean = {Sx}/184 = {float(m):.4f}", f"Variance = {Sxx}/184 − {float(m):.4f}² = {float(v):.4f}", f"s.d. = {s:.4f}"], ["Using n = 155 (examiner report)", "Forgetting the square root"], cw="Calculate"))
    return out
def q03c():
    out = []
    for nm, st, yr, var, exp_ in (("Ravi", "Heathrow", 2015, "Daily Mean Temperature", ("higher", "the winter months (November to April), which are missing, are colder")), ("Jo", "Hurn", 1987, "Daily Total Rainfall", ("lower", "the missing winter months (November to April) are usually wetter")), ("Mia", "Perth", 2015, "Daily Mean Temperature", ("lower", "Perth is in the southern hemisphere, so May to October is its winter and the missing months are warmer"))):
        out.append(sh("new variable and station; " + exp_[0], f"{nm} uses all the data for {st} in {yr} from the large data set to calculate the mean {var}.\n\n{nm} suggests using this to estimate the annual mean {var} in {st} for {yr}\n\n(c) Using your knowledge of the large data set,\n\n(i) give a reason why these data would not be suitable,\n\n(ii) state, giving a reason, how you would expect the estimate to differ from the actual annual mean {var} in {st} for {yr}\n\n(2)",
          f"(i) The large data set only covers May to October, so it is not representative of the whole year; (ii) the estimate would be {exp_[0]}, because {exp_[1]}", ms(("B1", "(i) Data only from May to October"), ("B1", f"(ii) {exp_[0].capitalize()}, with reason: {exp_[1]}")), ["Large data set: May to October only", "Compare the missing months with the included ones"], ["Forgetting that Perth's seasons are reversed" if st == "Perth" else "Saying the estimate is the same", "No reason"], cw="Give; State"))
    return out
U["Q03_U02"] = dict(type="statistics (mean and s.d. from sums)", method="Σx/n; √(Σx²/n − mean²).", profile={"answer": "3 s.f."}, gen=q03b, orig="2.12; 4.37")
U["Q03_U03"] = dict(type="statistics (large data set: sample bias)", method="Only May-October; compare with missing months.", profile={"answer": "direction with reason"}, gen=q03c, orig="estimate lower (winter wetter)")

# Q04 normal proportion; z-test for a mean, two-tailed; p-value
Q04P = (("women from town A", "heights", "cm", 162.3, 6.1, 168, "town B", 40, 164.4), ("apples from orchard A", "masses", "g", 152.0, 14.5, 170, "orchard B", 36, 147.1), ("bolts from machine A", "lengths", "mm", 48.20, 0.35, 48.5, "machine B", 60, 48.27))
def q04a():
    out = []
    for g_, var, u, mu, sd, c, g2, n, xb in Q04P:
        pr = 1 - Phi((c - mu)/sd); assert a3(pr) != "0.249"
        out.append(sh("new context", f"A study was made of {g_}.\n\nIt was found that their {var} were normally distributed with a mean of {mu:g} {u} and standard deviation {sd:g} {u}.\n\n(a) Find the proportion of these that are more than {c:g} {u}.\n\n(1)", a3(pr), ms(("B1", f"awrt {a3(pr)}")), [f"P(X > {c:g}) = {pr:.5f}"], ["Using the lower tail"], cw="Find"))
    return out
def q04bc():
    out = []
    for g_, var, u, mu, sd, c, g2, n, xb in Q04P:
        se = sd/math.sqrt(n); z = (xb - mu)/se; one = 1 - Phi(abs(z)); sig = one < 0.025; pval = 2*one
        concl = (f"{one:.4f} < 0.025, reject H₀: there is evidence that the mean for {g2} is different" if sig else f"{one:.4f} > 0.025, do not reject H₀: there is insufficient evidence that the mean for {g2} is different")
        tail = ">" if xb > mu else "<"
        out.append(sh("new context; " + ("significant (flipped)" if sig else "not significant"), f"A study was made of {g_}.\nTheir {var} are normally distributed with a mean of {mu:g} {u} and standard deviation {sd:g} {u}.\n\nA student claimed that the mean of the {var} of {g2.split(' ')[0] if False else ''}{g_.split(' from ')[0]} from {g2} is different from the mean for {g_.split(' from ')[1]}.\n\nA random sample of {n} {g_.split(' from ')[0]} from {g2} had a mean of {xb:g} {u}\n\nThe student assumed that the standard deviation is {sd:g} {u} for both.\n\n(b) Use a suitable test to assess the student's claim.\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n\n(4)\n\n(c) Find the p-value for the test in part (b)\n\n(1)",
          f"(b) H₀: μ = {mu:g}, H₁: μ ≠ {mu:g}; P(X̄ {tail} {xb:g}) = {one:.4f}; {concl}; (c) p-value = {pval:.4f}", ms(("B1", f"H₀: μ = {mu:g}  H₁: μ ≠ {mu:g}"), ("M1", f"X̄ ~ N({mu:g}, {sd:g}²/{n})"), ("A1", f"P(X̄ {tail} {xb:g}) = awrt {one:.3f}", f"Or z = {z:.3f} compared with ±1.96"), ("A1", f"Conclusion in context: {concl}", "Use of N(" + f"{xb:g}" + ", …) scores A0"), ("B1ft", f"(c) awrt {pval:.3f} (2 × their probability)")),
          [f"Standard error = {sd:g}/√{n} = {se:.4f}", f"z = {z:.4f}", f"One tail = {one:.5f}; two-tailed: compare with 0.025", concl, f"p-value = {pval:.5f}"], ["One-tailed hypotheses", "Using σ instead of σ/√n", "Forgetting to double for the p-value"], cw="Use a suitable test; Find"))
    return out
U["Q04_U01"] = dict(type="probability (normal)", method="Upper tail probability.", profile={"answer": "3 s.f."}, gen=q04a, orig="0.249")
U["Q04_U02"] = dict(type="hypothesis testing (normal mean, two-tailed)", method="X̄ ~ N(μ, σ²/n); compare tail with 0.025; double for p-value.", profile={"answer": "probability, conclusion, p-value"}, gen=q04bc, orig="0.0281 not significant; 0.0563")

# Q05 spinner game: P(S | X = x) = k/x, joint probabilities equal
Q05P = (((10, 40, 60, 90), (2, 1), "Ola", 90, F(2, 10)), ((25, 50, 75, 100), (3, 1), "Ben", 75, F(4, 10)), ((30, 45, 60, 120), (2, 1), "Tara", 120, F(4, 10)))
def q05_stem(xs, nm):
    return f"{nm} is playing a game with a ball, a cup and a spinner.\n\nThe random variable X represents the number the spinner lands on when it is spun.\n\nThe probability distribution of X is given in the following table\n\nx          {xs[0]}   {xs[1]}   {xs[2]}   {xs[3]}\nP(X = x)    a    b    c    d\n\nwhere a, b, c and d are probabilities.\n\nTo play the game\n• the spinner is spun to obtain a value of x\n• {nm} then stands x cm from the cup and tries to throw the ball into the cup\n\nThe event S represents the event that {nm} successfully throws the ball into the cup.\n\nTo model this game {nm} assumes that\n• P(S | {{X = x}}) = k/x where k is a constant\n• P(S ∩ {{X = x}}) should be the same whatever value of x is obtained from the spinner\n\n"
def q05a():
    out = []
    for xs, (i, j), nm, dist, rate in Q05P:
        L = "abcd"; ratio = F(xs[i], xs[j]); assert ratio != F(8, 5)
        out.append(sh("new spinner values", q05_stem(xs, nm) + f"Using {nm}'s model,\n\n(a) show that {L[i]} = {'(' + fs(ratio) + ')' if ratio.denominator != 1 else fs(ratio)}{L[j]}\n\n(2)", f"{L[i]} = {'(' + fs(ratio) + ')' if ratio.denominator != 1 else fs(ratio)}{L[j]}", ms(("M1", f"P(S ∩ {{X = x}}) = P(X = x) × k/x, so {L[j]}k/{xs[j]} = {L[i]}k/{xs[i]}"), ("A1*", f"{L[i]} = {'(' + fs(ratio) + ')' if ratio.denominator != 1 else fs(ratio)}{L[j]}")), ["Joint = P(X = x) × k/x", "Equal for all x"], ["Multiplying by x instead of dividing"], cw="Show that"))
    return out
def q05b():
    out = []
    for xs, (i, j), nm, dist, rate in Q05P:
        T = sum(xs); ps = [F(v, T) for v in xs]; assert ps != [F(2, 25), F(1, 5), F(8, 25), F(2, 5)]
        out.append(sh("new spinner values", q05_stem(xs, nm) + f"Using {nm}'s model,\n\n(b) find the probability distribution of X\n\n(5)", ", ".join(f"P(X = {v}) = {fs(p)}" for v, p in zip(xs, ps)),
          ms(("M1", "At least one other relationship between the probabilities"), ("A1", "A second correct relationship"), ("M1", "Uses sum of probabilities = 1"), ("A1", f"One correct probability, eg {fs(ps[0])}"), ("A1", "All correct: " + ", ".join(fs(p) for p in ps))),
          ["P(X = x) ∝ x", f"Total {T}", "Divide each value by the total"], ["Making the probabilities inversely proportional to x"], cw="Find"))
    return out
def q05c():
    out = []
    for xs, (i, j), nm, dist, rate in Q05P:
        k = rate*dist; bad = k/xs[0]; assert bad > 1
        out.append(sh("new player data", q05_stem(xs, nm) + f"Nav tries, a large number of times, to throw the ball into the cup from a distance of {dist} cm.\nHe successfully gets the ball in the cup {int(rate*100)}% of the time.\n\n(c) State, giving a reason, why {nm}'s model of this game is not suitable to describe Nav playing the game for all values of X\n\n(1)", f"k = {dec(k)}, so P(S | X = {xs[0]}) = {dec(k)}/{xs[0]} = {dec(bad)} > 1, which is impossible",
          ms(("B1", f"Deduces k = {dec(k)} and shows a probability > 1, eg P(S | X = {xs[0]}) = {dec(bad)}", f"Or an equivalent valid contradiction, eg k ≤ {xs[0]} (so P(S | X = {xs[0]}) ≤ 1) forces P(S | X = {dist}) ≤ {fs(F(xs[0], dist))}, below {int(rate*100)}%")), [f"k/{dist} = {dec(rate)} ⇒ k = {dec(k)}", f"At x = {xs[0]}: {dec(bad)} > 1"], ["A reason not based on the model's probabilities"], cw="State"))
    return out
U["Q05_U01"] = dict(type="probability (conditional model)", method="P(S ∩ X = x) = P(X = x)k/x equal for all x.", profile={"answer": "ratio relation"}, gen=q05a, orig="c = (8/5)b")
U["Q05_U02"] = dict(type="probability (discrete distribution)", method="Probabilities ∝ x; sum to 1.", profile={"answer": "fractions"}, gen=q05b, orig="2/25, 1/5, 8/25, 2/5")
U["Q05_U03"] = dict(type="probability (model criticism)", method="Find k; show a probability > 1.", profile={"answer": "reason with value"}, gen=q05c, orig="k = 30, P = 1.5 > 1")

# Q06 histogram, normal model, frequency curve y = k x e^(−a x)
Q06P = (dict(ctx="A shop manager is studying the time, T minutes, that a customer spends in the shop.", unit="minutes", scale=10, a=F(1, 2), X=8, N=120, edges=[0, 10, 20, 30, 40, 60, 80], c=(20, 40), xname="tens of minutes"),
        dict(ctx="A call centre is studying the length, T minutes, of phone calls.", unit="minutes", scale=1, a=F(2), X=3, N=150, edges=[0, F(1, 2), 1, F(3, 2), 2, 3], c=(F(1, 2), F(3, 2)), xname="minutes"),
        dict(ctx="A librarian is studying the number of days, T, that a book is kept by a borrower.", unit="days", scale=1, a=F(1, 3), X=12, N=200, edges=[0, 2, 4, 6, 8, 12], c=(2, 8), xname="days"))
def I_(a, n): a = float(a); return (1 - (a*n + 1)*math.exp(-a*n))/a**2
def q06_vals(d):
    a, X, N, sc = d['a'], d['X'], d['N'], d['scale']; k = N/I_(a, X)
    ed = [float(e)/sc for e in d['edges']]; fr = [k*(I_(a, ed[i + 1]) - I_(a, ed[i])) for i in range(len(ed) - 1)]
    f = [round(v) for v in fr]; f[f.index(max(f))] += N - sum(f); assert sum(f) == N and all(v > 0 for v in f)
    w = [float(d['edges'][i + 1] - d['edges'][i]) for i in range(len(f))]; fd = [v/ww for v, ww in zip(f, w)]
    mids = [float(d['edges'][i] + d['edges'][i + 1])/2 for i in range(len(f))]; mean = sum(m*v for m, v in zip(mids, f))/N; sd = math.sqrt(sum(m*m*v for m, v in zip(mids, f))/N - mean**2)
    c1, c2 = d['c']; inside = sum(v for i, v in enumerate(f) if d['edges'][i] >= c1 and d['edges'][i + 1] <= c2)
    pn = Phi((float(c2) - round(mean, 1))/round(sd, 1)) - Phi((float(c1) - round(mean, 1))/round(sd, 1)); K = round(k)
    pc = K*(I_(a, float(c2)/sc) - I_(a, float(c1)/sc))/N
    return k, K, f, fd, mean, sd, inside, pn, pc
def q06_hist(d):
    k, K, f, fd, *_ = q06_vals(d); return [{"type": "histogram", "x_label": f"Time ({d['unit']})", "y_label": "Frequency density", "bars": [[dec(d['edges'][i]), dec(d['edges'][i + 1]), round(fd[i], 2)] for i in range(len(f))]}]
def q06_htxt(d):
    k, K, f, fd, *_ = q06_vals(d); return "[Histogram: " + "; ".join(f"{dec(d['edges'][i])}–{dec(d['edges'][i + 1])}: frequency density {fd[i]:g}" for i in range(len(f))) + "]"
def q06a():
    out = []
    for d in Q06P:
        k, K, f, fd, mean, sd, inside, pn, pc = q06_vals(d); c1, c2 = d['c']; pr = F(inside, d['N'])
        out.append(sh("new data", d['ctx'] + f"\n\nThe histogram summarises the results for a random sample of {d['N']}.\n\n" + q06_htxt(d) + f"\n\n(a) Use the histogram to estimate P({dec(c1)} < T < {dec(c2)})\n\n(2)", (f"{inside}/{d['N']} = {fs(pr)}" if pr.denominator != d['N'] else f"{inside}/{d['N']}") + f" (≈ {sf(float(pr))})",
          ms(("M1", "Frequency = frequency density × class width for the classes inside the range"), ("A1", f"{fs(pr)} or awrt {sf(float(pr), 2)}")), [f"Frequencies: {', '.join(str(v) for v in f)}", f"Inside: {inside}", f"{inside}/{d['N']}"], ["Using frequency densities as frequencies", "Dividing by the wrong total"], figures=q06_hist(d), cw="Use"))
    return out
def q06b():
    out = []
    for i, d in enumerate(Q06P):
        if i == 1:
            fr = [4, 14, 30, 32, 15, 5]; mids = [i + 0.5 for i in range(6)]; NN = sum(fr); mean = sum(m*v for m, v in zip(mids, fr))/NN; sd = math.sqrt(sum(m*m*v for m, v in zip(mids, fr))/NN - mean**2)
            d = dict(d, ctx="A sports scientist is studying the reaction time, T tenths of a second, of athletes.", N=NN, unit="tenths of a second")
            hist = "[Histogram, class width 1: " + "; ".join(f"{i}–{i + 1}: frequency density {v}" for i, v in enumerate(fr)) + "; roughly symmetric]"
            ans = "Could be suitable: the histogram is roughly symmetric (bell-shaped) about the mean, like a normal distribution"; var = "symmetric data: suitable (flipped)"
        else:
            k, K, f, fd, mean, sd, *_ = q06_vals(d); hist = q06_htxt(d); ans = "Not suitable: the histogram is positively skewed (not symmetric), but a normal distribution is symmetric"; var = "skewed data"; ans = ans + f" (the times in {d['unit']} have a long tail to the right)"
        out.append(sh(var, d['ctx'] + f"\n\nThe histogram summarises the results for a random sample of {d['N']}.\n\n{hist}\n\nThe sample has a mean of {round(mean, 1)} {d['unit']} and a standard deviation of {round(sd, 1)} {d['unit']}.\n\nTomas suggests that T can be modelled by N({round(mean, 1)}, {round(sd, 1)}²)\n\n(b) With reference to the histogram, state, giving a reason, whether or not Tomas' model could be suitable.\n\n(1)", ans,
          ms(("B1", ans, "A comment based on (lack of) symmetry or bell shape")), ["Look at the shape", "Normal is symmetric"], ["'Even distribution' or a diagram alone"], cw="State"))
    return out
def q06c():
    out = []
    for d in Q06P:
        a = d['a']; a_ = sp.Rational(a.numerator, a.denominator); xx, nn = sp.symbols('x n', positive=True)
        res = sp.simplify(sp.integrate(xx*sp.exp(-a_*xx), (xx, 0, nn))); tgt = (1 - (a_*nn + 1)*sp.exp(-a_*nn))/a_**2; assert sp.simplify(res - tgt) == 0
        ax = lambda v: f"({fs(a)}){v}" if a.denominator != 1 else f"{fs(a)}{v}"; ex = f"e^(−{ax('x')})"; rhs = f"{fs(1/a**2) if (1/a**2).denominator == 1 else '(' + fs(1/a**2) + ')'}[1 − ({ax('n')} + 1)e^(−{ax('n')})]"
        rhs = rhs if a.denominator == 1 or True else rhs
        out.append(sh("new frequency curve", d['ctx'] + f"\n\nA frequency polygon for the data could be modelled by a curve with equation y = kx{ex}, where x is measured in {d['xname']} and k is a constant.\n\n(c) Use algebraic integration to show that\n\n∫ from 0 to n of x{ex} dx = {rhs}\n\n(4)", f"∫ x{ex} dx = {rhs}",
          ms(("M1", f"Integration by parts with u = x, dv = {ex}"), ("A1", f"−{fs(1/a)}x{ex} + ∫ {fs(1/a)}{ex} dx"), ("dM1", "Completes the integration and uses both limits"), ("A1cso*", rhs)),
          [f"∫ x{ex} dx = −{fs(1/a)}x{ex} − {fs(1/a**2)}{ex}", f"Limits 0 and n", rhs], ["Parts the wrong way round", "Sign errors with the negative exponent", "Forgetting the lower limit gives a non-zero term"], cw="Show that"))
    return out
def q06d():
    out = []
    for d in Q06P:
        k, K, *_ = q06_vals(d); a = d['a']; ax = lambda v: f"({fs(a)}){v}" if a.denominator != 1 else f"{fs(a)}{v}"; ex = f"e^(−{ax('x')})"; assert abs(k - K) < 0.5 and K != 99
        out.append(sh("new frequency curve", d['ctx'] + f"\n\nThe results for a random sample of {d['N']} are modelled by a curve with equation\n\ny = kx{ex}     0 ≤ x ≤ {d['X']}\n\nwhere x is measured in {d['xname']} and k is a constant.\n\nYou may use ∫ from 0 to n of x{ex} dx = {fs(1/a**2) if (1/a**2).denominator == 1 else '(' + fs(1/a**2) + ')'}[1 − ({ax('n')} + 1)e^(−{ax('n')})]\n\n(d) Show that k = {K} to the nearest integer.\n\n(3)", f"k = {k:.4f} = {K} to the nearest integer",
          ms(("M1", f"Area under the curve = {d['N']}"), ("M1", f"Uses the result with n = {d['X']}: k × {I_(a, d['X']):.5f} = {d['N']}"), ("A1cso*", f"k = {K} (awrt {k:.1f})")), [f"∫ from 0 to {d['X']} = {I_(a, d['X']):.5f}", f"k = {d['N']}/{I_(a, d['X']):.5f} = {k:.4f}"], ["Setting the area equal to 1 instead of the sample size"], cw="Show that"))
    return out
def q06e1():
    out = []
    for d in Q06P:
        k, K, f, fd, mean, sd, inside, pn, pc = q06_vals(d); c1, c2 = d['c']
        out.append(sh("new data", d['ctx'] + f"\n\nTomas models T by N({round(mean, 1)}, {round(sd, 1)}²)\n\n(e) Estimate P({dec(c1)} < T < {dec(c2)}) using\n\n(i) Tomas' model\n\n(1)", a3(pn), ms(("B1", f"awrt {a3(pn)}")), [f"P({dec(c1)} < T < {dec(c2)}) = {pn:.5f}"], ["Using the variance as the standard deviation"], cw="Estimate"))
    return out
def q06e2():
    out = []
    for d in Q06P:
        k, K, f, fd, mean, sd, inside, pn, pc = q06_vals(d); c1, c2 = d['c']; a = d['a']; ax = lambda v: f"({fs(a)}){v}" if a.denominator != 1 else f"{fs(a)}{v}"; ex = f"e^(−{ax('x')})"; sc = d['scale']; x1, x2 = F(c1)/sc, F(c2)/sc
        out.append(sh("new frequency curve", d['ctx'] + f"\n\nThe results for a random sample of {d['N']} are modelled by the curve y = {K}x{ex}, 0 ≤ x ≤ {d['X']}, where x is measured in {d['xname']}.\n\nYou may use ∫ from 0 to n of x{ex} dx = {fs(1/a**2) if (1/a**2).denominator == 1 else '(' + fs(1/a**2) + ')'}[1 − ({ax('n')} + 1)e^(−{ax('n')})]\n\n(e) (ii) Estimate P({dec(c1)} < T < {dec(c2)}) using this curve.\n\n(2)", a3(pc),
          ms(("M1", f"Uses the result with n = {dec(x2)} and n = {dec(x1)}: {K}[I({dec(x2)}) − I({dec(x1)})]", f"Number ≈ {K*(I_(a, float(x2)) - I_(a, float(x1))):.2f}"), ("A1", f"÷ {d['N']}: awrt {a3(pc)}")), [f"x limits {dec(x1)} and {dec(x2)} ({d['xname']})", f"Number = {K*(I_(a, float(x2)) - I_(a, float(x1))):.3f}", f"Probability = {pc:.5f}"], [f"Not converting {d['unit']} to {d['xname']}" if sc != 1 else "Forgetting to divide by " + str(d['N']), "Using limits in the wrong order"], cw="Estimate"))
    return out
def q06f():
    out = []
    for d in Q06P:
        top = d['X']*d['scale']; ans = f"The model only covers 0 ≤ x ≤ {d['X']}, so it gives no probability for times over {top} {d['unit']}; some may take longer than {top} {d['unit']}"
        out.append(sh("new context", d['ctx'] + f"\n\nThe results are modelled by a curve y = kx e^(−({fs(d['a'])})x), 0 ≤ x ≤ {d['X']}, where x is measured in {d['xname']}.\n\nThe curve is used to model P(a < T < b)\n\n(f) State one limitation of this model.\n\n(1)", ans, ms(("B1", f"Comment in context about the upper limit, eg times could be longer than {top} {d['unit']}")), ["Check the range of x"], ["A generic comment with no context"], cw="State"))
    return out
U["Q06_U01"] = dict(type="statistics (histogram)", method="Frequency = fd × width.", profile={"answer": "fraction"}, gen=q06a, orig="0.538")
U["Q06_U02"] = dict(type="statistics (normal model suitability)", method="Symmetry of the histogram.", profile={"answer": "judgement"}, gen=q06b, orig="not suitable: skewed")
U["Q06_U03"] = dict(type="integration (by parts, definite)", method="Parts; limits.", profile={"answer": "given result"}, gen=q06c, orig="1 − (n + 1)e^(−n)")
U["Q06_U04"] = dict(type="modelling (calibrate with area)", method="Area = sample size.", profile={"answer": "integer k"}, gen=q06d, orig="99")
U["Q06_U05"] = dict(type="probability (normal)", method="Normal probability between limits.", profile={"answer": "3 s.f."}, gen=q06e1, orig="0.649")
U["Q06_U06"] = dict(type="modelling (probability from a frequency curve)", method="Area between limits / total.", profile={"answer": "3 s.f."}, gen=q06e2, orig="0.590")
U["Q06_U07"] = dict(type="modelling (limitation)", method="Upper limit of the model.", profile={"answer": "comment in context"}, gen=q06f, orig="stays longer than 40 hours")

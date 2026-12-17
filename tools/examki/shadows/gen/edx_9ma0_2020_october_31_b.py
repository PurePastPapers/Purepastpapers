"""ExamKI shadows for Edexcel 9MA0 October 2020 Paper 31 (Statistics), part b: Q04_U01 to Q05_U04."""
from ek9 import *
P = "EDX_9MA0_2020_OCTOBER_31"
U = {}; SKIP = {}

# ---------- Q04 discrete P(D = d) = k/d ----------
Q04P = (dict(v="V", vals=(8, 12, 20, 30, 40), s=60, thr=65, Q="R"),
        dict(v="W", vals=(12, 20, 24, 30, 40), s=60, thr=55, Q="S"),
        dict(v="N", vals=(12, 16, 24, 32, 40), s=48, thr=60, Q="T"))
def q04k(d):
    tot = sum(F(1, x) for x in d['vals']); k = 1/tot; return k, tot
def q04_table(d):
    return f"{d['v']}      " + "   ".join(str(x) for x in d['vals']) + f"\nP({d['v']} = {d['v'].lower()})   " + "   ".join(f"k/{x}" for x in d['vals'])
def q04a():
    out = []
    for d in Q04P:
        k, tot = q04k(d); assert k != F(600, 137) and not is_int(k) and k.denominator > 1
        terms = " + ".join(f"k/{x}" for x in d['vals'])
        out.append(sh("new values", f"The discrete random variable {d['v']} has the following probability distribution\n\n{q04_table(d)}\n\nwhere k is a constant.\n\n(a) Show that the value of k is {fs(k)}\n\n(2)", f"k = {fs(k)}",
          ms(("M1", f"Sum of probabilities = 1 with all terms: {terms} = 1, so k × {fs(tot)} = 1"), ("A1cso*", f"k = {fs(k)}", "Must show k × " + fs(tot) + " = 1 or an equivalent step before the given answer")),
          [f"Sum of probabilities = 1", f"k({' + '.join('1/' + str(x) for x in d['vals'])}) = 1", f"k × {fs(tot)} = 1, so k = {fs(k)}"], ["Not showing every term in the sum", "Starting from the answer without verifying it"], cw="Show that"))
    return out
def q04_ordered(d):
    return [(x, y) for x in d['vals'] for y in d['vals'] if x + y == d['s']]
def q04b():
    out = []
    for d in Q04P:
        k, _ = q04k(d); prs = q04_ordered(d); assert len(prs) == 3 and sum(1 for x, y in prs if x == y) == 1
        a, b = [p for p in prs if p[0] < p[1]][0]; c = [p for p in prs if p[0] == p[1]][0][0]
        pr = 2*(k/a)*(k/b) + (k/c)**2; assert pr == sum((k/x)*(k/y) for x, y in prs) and a3(float(pr)) != "0.0376"
        v = d['v']
        out.append(sh("new values", f"The discrete random variable {v} has the following probability distribution\n\n{q04_table(d)}\n\nwhere k = {fs(k)}\n\nThe random variables {v}₁ and {v}₂ are independent and each have the same distribution as {v}.\n\n(b) Find P({v}₁ + {v}₂ = {d['s']})\nGive your answer to 3 significant figures.\n\n(3)", f"{a3(float(pr))} (exact value {fs(pr)})",
          ms(("M1", f"Selects at least 2 of the cases: {v}₁ = {a}, {v}₂ = {b}; {v}₁ = {b}, {v}₂ = {a}; {v}₁ = {c}, {v}₂ = {c}", "Labels not required"), ("M1", f"Correct expressions for two different probabilities: (k/{a})(k/{b}) × 2 + (k/{c})²", "May use k or its value"), ("A1", f"awrt {a3(float(pr))}", f"Exact value {fs(pr)}")),
          [f"Cases: ({a}, {b}), ({b}, {a}), ({c}, {c})", f"P = 2 × ({fs(k/a)}) × ({fs(k/b)}) + ({fs(k/c)})²", f"= {float(pr):.5f}"], [f"Forgetting that ({a}, {b}) and ({b}, {a}) are different cases (factor 2)", "Omitting the case where both equal " + str(c), "Adding probabilities of the single values"], cw="Find"))
    return out
def q04c():
    out = []
    for d in Q04P:
        k, _ = q04k(d); thr = d['thr']; v = d['v']
        a_of = lambda x: 90 - F(3, 2)*x
        for x in d['vals']: assert a_of(x) > 0 and a_of(x) != thr and a_of(x) + 3*x < 180
        good = [x for x in d['vals'] if a_of(x) > thr]; assert len(good) == 2
        pr = sum(k/x for x in good); assert pr.denominator >= 7 and pr < 1
        near = [x for x in d['vals'] if x not in good][0]
        out.append(sh("new values", f"The discrete random variable {v} has the following probability distribution\n\n{q04_table(d)}\n\nwhere k = {fs(k)}\n\nA single observation of {v} is made.\n\nThe value obtained, {v.lower()}, is the common difference of an arithmetic sequence.\n\nThe first 4 terms of this arithmetic sequence are the angles, measured in degrees, of quadrilateral {d['Q']}\n\n(c) Find the exact probability that the smallest angle of {d['Q']} is more than {thr}°\n\n(5)", f"{fs(pr)}",
          ms(("M1", f"Angles are a, a + {v.lower()}, a + 2{v.lower()}, a + 3{v.lower()}"), ("M1", "Angles of a quadrilateral sum to 360°", "Allow for a trial value of the common difference"), ("A1", f"2a + 3{v.lower()} = 180 (o.e.), so a = 90 − 1.5{v.lower()}"),
            ("M1", "Examines the cases for smallest angle a > " + str(thr) + ": " + ", ".join(f"{v.lower()} = {x} gives a = {dec(a_of(x))}" for x in d['vals'])), ("A1", f"P({v} = {good[0]} or {good[1]}) = {fs(k/good[0])} + {fs(k/good[1])} = {fs(pr)}", "Exact fraction or equivalent")),
          [f"4a + 6{v.lower()} = 360, so a = 90 − 1.5{v.lower()}", "Smallest angle is a (the common difference is positive)", f"a > {thr} for {v.lower()} = {good[0]}, {good[1]} only (a = {dec(a_of(good[0]))}, {dec(a_of(good[1]))}; {v.lower()} = {near} gives {dec(a_of(near))})", f"Probability = {fs(pr)}"], ["Using the largest angle or the middle angles", "Including a case where a is not above " + str(thr), "Giving a decimal instead of the exact probability"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="probability (discrete distribution, normalising)", method="Sum of probabilities = 1.", profile={"answer": "fraction (given)"}, gen=q04a, orig="k = 600/137")
U["Q04_U02"] = dict(type="probability (sum of two independent discrete variables)", method="List the ordered pairs with the given sum; multiply and add.", profile={"answer": "3 s.f."}, gen=q04b, orig="0.0376")
U["Q04_U03"] = dict(type="probability (arithmetic sequence with discrete model)", method="2a + 3d = 180; a > threshold cases; add probabilities.", profile={"answer": "exact fraction"}, gen=q04c, orig="90/137")

# ---------- Q05 normal models ----------
Q05P = (dict(c1="A physiotherapy clinic", w1="a physiotherapist", o1="patient", m=12, s=5, c=20, n=25, xb=13.9, c2="a sports therapist", w2="sports therapist", mu=6, sg=4.5, cut=2),
        dict(c1="A pharmacy", w1="a pharmacist", o1="customer", m=8, s=3, c=12, n=16, xb=8.9, c2="a pharmacy technician", w2="pharmacy technician", mu=4, sg=2.8, cut=1.5),
        dict(c1="A veterinary practice", w1="a vet", o1="pet owner", m=15, s=6, c=25, n=30, xb=17.2, c2="a vet nurse", w2="vet nurse", mu=9, sg=6, cut=3))
def q05_first(d): return f"{d['c1']} claims that the time {d['w1']} spends with a {d['o1']} can be modelled by a normal distribution with a mean of {d['m']} minutes and a standard deviation of {d['s']} minutes."
def q05_second(d): return f"The {d['c1'].split(' ', 1)[1].replace('practice', 'practice').strip()} also claims that the time {d['c2']} spends with a {d['o1']} during a routine appointment, T minutes, can be modelled by the normal distribution where T ~ N({dec(d['mu'])}, {dec(d['sg'])}²)"
def q05a():
    out = []
    for d in Q05P:
        pr = 1 - Phi((d['c'] - d['m'])/d['s']); assert a3(pr) != "0.106"
        out.append(sh("new context and values", q05_first(d) + f"\n\n(a) Using this model, find the probability that the time spent with a randomly selected {d['o1']} is more than {d['c']} minutes.\n\n(1)", a3(pr), ms(("B1", f"awrt {a3(pr)}", "Allow as a percentage")), [f"X ~ N({d['m']}, {d['s']}²)", f"P(X > {d['c']}) = {pr:.5f}"], ["Using the lower tail", "Using the variance as the standard deviation"], cw="Find"))
    return out
def q05b():
    out = []
    for i, d in enumerate(Q05P):
        se = d['s']/math.sqrt(d['n']); z = (d['xb'] - d['m'])/se; p = 1 - Phi(z); sig = p < 0.05; assert abs(p - 0.05) > 0.01 and sig == (i != 1)
        concl = (f"{p:.4f} < 0.05, so there is evidence to support the complaint that the mean time {d['w1']} spends with a {d['o1']} is more than {d['m']} minutes" if sig else f"{p:.4f} > 0.05, so there is insufficient evidence to support the complaint that the mean time is more than {d['m']} minutes")
        out.append(sh("new context; " + ("significant" if sig else "not significant (flipped)"), q05_first(d) + f"\n\nSome {d['o1']}s complain that the mean time {d['w1']} spends with a {d['o1']} is more than {d['m']} minutes.\n\nA random sample of {d['n']} {d['o1']}s is taken and the mean time {d['w1']} spends with a {d['o1']} is found to be {d['xb']} minutes.\n\n(b) Stating your hypotheses clearly and using a 5% significance level, test whether or not there is evidence to support the {d['o1']}s' complaint.\n\n(4)",
          f"H₀: μ = {d['m']}, H₁: μ > {d['m']}; X̄ ~ N({d['m']}, {d['s']}²/{d['n']}); P(X̄ > {d['xb']}) = {p:.4f}; {concl}",
          ms(("B1", f"H₀: μ = {d['m']}  H₁: μ > {d['m']}"), ("M1", f"X̄ ~ N({d['m']}, {d['s']}²/{d['n']})"), ("A1", f"P(X̄ > {d['xb']}) = awrt {p:.3f}", f"Or z = awrt {z:.2f} compared with 1.645 (critical value) or critical region X̄ > {d['m'] + 1.6449*se:.2f}"), ("A1", f"Conclusion in context: {concl}", "Must mention the complaint or the time being more than " + str(d['m']) + " minutes")),
          [f"Standard error = {d['s']}/√{d['n']} = {se:.4f}", f"z = {z:.4f}", f"P(X̄ > {d['xb']}) = {p:.5f}; compare with 0.05", concl], ["Two-tailed hypotheses", "Using X̄ ~ N(μ, σ²) without dividing the variance by n", "Conclusion not in context"], cw="Test"))
    return out
def q05c():
    out = []
    for d in Q05P:
        mu, sg, cut = d['mu'], d['sg'], d['cut']; p2 = ncdf(cut, mu, sg); p0 = ncdf(0, mu, sg); pos = 1 - p0; pc = (p2 - p0)/pos
        assert 0.05 < p0 < 0.1 and a3(p2) != "0.196" and a3(pc) != "0.129" and a3(pc) != a3(p2)
        out.append(sh("new context and values", q05_second(d) + f"\n\n(c) Using this model,\n\n(i) find the probability that a routine appointment with the {d['w2']} takes less than {dec(cut)} minutes\n\n(1)\n\n(ii) find P(T < {dec(cut)} | T > 0)\n\n(3)\n\n(iii) hence explain why this normal distribution may not be a good model for T.\n\n(1)",
          f"(i) {a3(p2)}; (ii) {a3(pc)}; (iii) The model gives a non-negligible probability ({a3(p0)}) that T < 0, which is impossible",
          ms(("B1", f"(i) awrt {a3(p2)}"), ("M1", f"(ii) Correct probability ratio, P(0 < T < {dec(cut)})/P(T > 0)"), ("A1", f"Both probabilities correct: {p2 - p0:.4f}/{pos:.4f} (or truncated to 2 d.p.)"), ("A1", f"awrt {a3(pc)}"), ("B1", f"(iii) The model gives a significant probability (P(T < 0) = awrt {a3(p0)}) of negative times, which is impossible", "Or the difference between P(T < " + dec(cut) + " | T > 0) and P(T < " + dec(cut) + ") is too big")),
          [f"P(T < {dec(cut)}) = {p2:.5f}", f"P(0 < T < {dec(cut)}) = {p2 - p0:.5f}; P(T > 0) = {pos:.5f}", f"Ratio = {pc:.5f}", f"P(T < 0) = {p0:.4f}, which is not negligible"], ["Forgetting to divide by P(T > 0)", f"Giving P(T < {dec(cut)}) for part (ii)", "Not mentioning that times cannot be negative"], cw="Find; explain"))
    return out
def q05d():
    out = []
    for d in Q05P:
        mu, sg, cut = d['mu'], d['sg'], d['cut']; p2 = ncdf(cut, mu, sg); upper = 1 - p2; target = upper/2; zt = invPhi(1 - target); t = mu + sg*zt
        zr = round(zt, 4); t2 = mu + sg*zr; assert f"{t:.1f}" == f"{t2:.1f}" and abs((t*10) % 1 - 0.5) > 0.08 and f"{t:.1f}" != "5.9" and t > cut
        out.append(sh("new context and values", q05_second(d) + f"\n\nThe {d['w2']} believes that she cannot complete a routine appointment in less than {dec(cut)} minutes.\n\nShe suggests that a refined model only including values of T > {dec(cut)} should be used.\n\n(d) Find the median time for a routine appointment using this new model, giving your answer correct to one decimal place.\n\n(5)", f"{t:.1f} minutes",
          ms(("M1", f"Conditional probability statement P(T > t | T > {dec(cut)}) = 0.5 (or P(T < t | T > {dec(cut)}) = 0.5, or 0.5 × P(T > {dec(cut)}))"), ("M1", f"Correct ratio, eg P(T > t)/P(T > {dec(cut)}) = 0.5"), ("A1ft", f"P(T > t) = 0.5 × {upper:.4f} = {target:.4f} (ft their P(T < {dec(cut)}) from the model), or P(T < t) = {1 - target:.4f}"), ("M1", f"Standardises with the model and finds z = awrt {zr:.4f}: (t − {dec(mu)})/{dec(sg)} = {zr:.4f}"), ("A1", f"awrt {t:.1f}", f"{t:.3f} or {t2:.3f} depending on rounding of z")),
          [f"P(T > {dec(cut)}) = 1 − {p2:.4f} = {upper:.4f}", f"Median t: P(T > t) = 0.5 × {upper:.4f} = {target:.4f}", f"z = {zt:.4f}", f"t = {dec(mu)} + {dec(sg)} × {zt:.4f} = {t:.3f}, so {t:.1f}"], ["Using the median of the original distribution", f"Solving P(T > t) = 0.5 without conditioning on T > {dec(cut)}", f"Using 0.5 × P(T < {dec(cut)}) instead of 0.5 × P(T > {dec(cut)})"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="probability (normal)", method="Upper-tail normal probability.", profile={"answer": "3 s.f."}, gen=q05a, orig="0.106")
U["Q05_U02"] = dict(type="hypothesis testing (normal mean, one-tailed)", method="X̄ ~ N(μ, σ²/n); compare tail with 0.05.", profile={"answer": "probability and conclusion"}, gen=q05b, orig="0.0468, evidence of complaint")
U["Q05_U03"] = dict(type="probability (conditional normal, model critique)", method="P(0 < T < c)/P(T > 0); negative times.", profile={"answer": "3 s.f. and comment"}, gen=q05c, orig="0.196; 0.129; negative times")
U["Q05_U04"] = dict(type="probability (median of truncated normal)", method="P(T > t) = 0.5 P(T > c); inverse normal.", profile={"answer": "1 d.p."}, gen=q05d, orig="5.9")

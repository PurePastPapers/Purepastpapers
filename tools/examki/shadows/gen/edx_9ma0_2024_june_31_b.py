"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2024 Paper 31 (Statistics), units Q04_U01 to Q06_U03. 3 shadows per unit."""
from ek9 import *
U = {}; SKIP = {}

# ---------- Q04 two-tailed binomial critical region ----------
Q04P = (dict(p=F(8, 100), n=46, obs=6, who="Dev", grp="men under the age of 25", sub="men", trait="are colour-blind", pre="The proportion of men in a country who are colour-blind is 8%", bel="Dev believes that the proportion of colour-blind men under the age of 25 in this country is different from 8%", samp="a random sample of 46 men under the age of 25 from this country to investigate his belief", ctxs="men under the age of 25 who are colour-blind", hyp="the proportion of colour-blind men under the age of 25"),
        dict(p=F(12, 100), n=30, obs=7, who="Mira", grp="bulbs from a new supplier", sub="bulbs", trait="produce red flowers", pre="A gardener knows that 12% of tulip bulbs from her usual supplier produce red flowers", bel="Mira believes that the proportion of bulbs from a new supplier that produce red flowers is different from 12%", samp="a random sample of 30 bulbs from the new supplier to investigate her belief", ctxs="bulbs from the new supplier that produce red flowers", hyp="the proportion of bulbs from the new supplier that produce red flowers"),
        dict(p=F(6, 100), n=62, obs=8, who="Karl", grp="parcels delivered in December", sub="parcels", trait="are delivered late", pre="A courier company states that 6% of its parcels are delivered late", bel="Karl believes that the proportion of parcels delivered late in December is different from 6%", samp="a random sample of 62 parcels delivered in December to investigate his belief", ctxs="parcels delivered late in December", hyp="the proportion of parcels delivered late in December"))
def q04():
    out = []
    for d in Q04P:
        n, p, obs = d['n'], d['p'], d['obs']; pf = float(p); c1, c2 = crit_two(n, pf)
        assert c1 == 0 and c2 > n*pf + 2 and obs < c2 and obs > 0
        lo = bcdf(n, pf, 0); hi = 1 - bcdf(n, pf, c2 - 1); beyond = 1 - bcdf(n, pf, c2 - 2)
        assert lo <= 0.025 and hi <= 0.025 and beyond > 0.025 and bcdf(n, pf, 1) > 0.025
        sig = lo + hi; assert not (n == 40 and p == F(1, 10))
        lo4, hi4, sg4 = f"{lo:.4f}", f"{hi:.4f}", f"{sig:.4f}"; assert float(sg4) <= 0.05
        pc = dec(p); hyps = f"H₀: p = {pc}, H₁: p ≠ {pc}"
        txt = (f"{d['pre']}.\n\n{d['bel']}.\n\nHe takes {samp_fix(d)}.\n\n(a) Find the critical region for a suitable test to assess the belief.\n\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n• state the probability of rejection in each tail\n\n(4)\n\n"
               f"(b) Write down the actual significance level of your test in part (a)\n\n(1)\n\nIn the sample, {obs} {d['sub']} {'were' if d['sub'] != 'bulbs' else 'produced red flowers' if False else ''}".rstrip())
        txt = txt.replace(f"In the sample, {obs} {d['sub']} ", f"In the sample, {obs} {d['sub']} ")
        verb = {"men": "were colour-blind", "bulbs": "produced red flowers", "parcels": "were delivered late"}[d['sub']]
        txt = txt.rsplit("In the sample,", 1)[0] + f"In the sample, {obs} {d['sub']} {verb}.\n\n(c) With reference to your answer in part (a) comment on the belief.\n\n(1)"
        txt = txt.replace("He takes", "She takes" if d['who'] in ("Mira",) else "He takes")
        txt = txt.replace("investigate his belief", "investigate her belief" if d['who'] == "Mira" else "investigate his belief")
        cr = f"X = 0 or X ≥ {c2}"
        concl = f"{obs} is not in the critical region, so there is insufficient evidence to support the belief that {d['hyp']} is different from {pc}"
        out.append(sh("new context and values", txt, f"(a) {hyps}; X ~ B({n}, {pc}); P(X = 0) = {lo4}, P(X ≥ {c2}) = {hi4}; critical region {cr}; (b) {sg4}; (c) {concl}",
          ms(("B1", f"{hyps}", "Both in terms of p, labelled H₀ and H₁ (allow a percentage)"), ("M1", f"Uses X ~ B({n}, {pc}): at least one tail probability to 2 s.f. or better, eg P(X = 0) = {lo4}", "Allow any letter for X"),
             ("A1", f"One correct probability with its statement: P(X = 0) = awrt {lo4} or P(X ≥ {c2}) = 1 − P(X ≤ {c2 - 1}) = awrt {hi4}"), ("A1", f"Both probabilities and the critical region {cr} (o.e.)", "Not inside probability statements")),
          [f"Two-tailed, so aim for at most 0.025 in each tail", f"P(X = 0) = {lo:.5f} ≤ 0.025 and P(X ≤ 1) = {bcdf(n, pf, 1):.5f} > 0.025", f"P(X ≥ {c2}) = 1 − P(X ≤ {c2 - 1}) = {hi:.5f} ≤ 0.025 but P(X ≥ {c2 - 1}) = {beyond:.5f} > 0.025", f"Critical region: {cr}", f"Actual significance level = {lo:.5f} + {hi:.5f} = {sig:.5f}", concl],
          ["Truncating P(X = 0) instead of rounding (calculator tables truncate)", f"Finding P(X ≥ {c2 - 1}) or P(X ≥ {c2 + 1}) by mis-using the cumulative table", "Leaving X = 0 out of the critical region", "Giving the significance level as 0.05 or double one tail", f"Comparing {obs}/{n} with the tail probabilities", "Saying not significant means the belief is correct", "One-tailed hypotheses"], cw="Find")); 
        # extra rows kept outside the first 4 marks
        out[-1]['mark_scheme'] += ms(("B1ft", f"(b) {sg4} (awrt {float(sg4):.3f}) or the correct sum of their two tail probabilities", "Each probability must be less than 0.5"), ("B1", f"(c) {concl}", "Needs a context comment; B0 for contradictory statements"))
    return out
def samp_fix(d): return d['samp']
U["Q04_U01"] = dict(type="hypothesis testing (two-tailed binomial critical region)", method="Two tails of at most 0.025 under B(n, p); sum for the actual significance level; compare the observation with the critical region.", profile={"answer": "critical region, 4 d.p. probabilities, conclusion in context"}, gen=q04, orig="H₀: p = 0.1, H₁: p ≠ 0.1; X = 0 or X ≥ 9; 0.0303; insufficient evidence")

# ---------- Q05 normal distributions ----------
Q05P = (dict(club="athletics club", H="J", hn="distance", hu="m", hm=F(245, 10), hs=F(39, 10), hc=30, hw="javelin", hwhat="throw the javelin", hverb="throwing", T="T", tw="800 metres", tm=170, ts=14, tmin=F(5, 2), tdesc="run 800 metres in less than 2.5 minutes"),
        dict(club="athletics club", H="L", hn="distance", hu="m", hm=F(52, 10), hs=F(55, 100), hc=6, hw="long jump", hwhat="jump in the long jump", hverb="jumping", T="T", tw="3000 metres", tm=780, ts=55, tmin=12, tdesc="run 3000 metres in less than 12 minutes"),
        dict(club="athletics club", H="S", hn="distance", hu="m", hm=F(101, 10), hs=F(13, 10), hc=12, hw="shot put", hwhat="put the shot", hverb="putting the shot", T="T", tw="1000 metres", tm=230, ts=18, tmin=F(7, 2), tdesc="run 1000 metres in less than 3.5 minutes"))
def q05vals(d):
    pa = 1 - Phi((d['hc'] - float(d['hm']))/float(d['hs'])); tl = d['tmin']*60; pt = Phi((float(tl) - d['tm'])/d['ts']); return pa, pt, pa*pt, tl
def q05_stem1(d):
    return (f"The records for a school {d['club']} show that the {d['hn']}, {d['H']} metres, achieved by students in the {d['hw']} is normally distributed with mean {dec(d['hm'])} metres and standard deviation {dec(d['hs'])} metres.\n\n")
def q05a():
    out = []
    for d in Q05P:
        pa, pt, pr, tl = q05vals(d); assert 0.05 < pa < 0.2 and a3(pa) != "0.0912"
        out.append(sh("new context", q05_stem1(d) + f"(a) Find the proportion of these students achieving a distance of more than {d['hc']} metres.\n\n(1)", a3(pa), ms(("B1", f"awrt {a3(pa)}")), [f"P({d['H']} > {d['hc']}) = {pa:.5f}", f"z = ({d['hc']} − {dec(d['hm'])})/{dec(d['hs'])} = {(d['hc'] - float(d['hm']))/float(d['hs']):.4f}"], ["Giving the lower tail", "Using the variance as the standard deviation"], cw="Find"))
    return out
def q05bc():
    out = []
    for d in Q05P:
        pa, pt, pr, tl = q05vals(d); assert 0.05 < pt < 0.25 and a3(pr) != "0.0113" and tl == int(tl)
        mn = dec(d['tmin'])
        out.append(sh("new context", q05_stem1(d) + f"The records also show that the time, {d['T']} seconds, to run {d['tw']} is normally distributed with mean {d['tm']} seconds and standard deviation {d['ts']} seconds.\n\nThe school's Head would like to use these distributions to estimate the proportion of students from the school {d['club']} who can {d['hwhat']} more than {d['hc']} metres and can {d['tdesc']}.\n\n(b) State a necessary assumption about {d['H']} and {d['T']} for the Head to calculate an estimate of this proportion.\n\n(1)\n\n(c) Find the Head's estimate of this proportion.\n\n(3)",
          f"(b) {d['H']} and {d['T']} are independent; (c) {a3(pr)}", ms(("B1", f"(b) {d['H']} and {d['T']} are independent", "Or the events {" + f"{d['H']} > {d['hc']}" + "} and {" + f"{d['T']} < {int(tl)}" + "} are independent. B0 for 'not affected by each other' or 'not mutually exclusive'"), ("M1", f"(c) Uses the model for {d['T']} to find P({d['T']} < {int(tl)}) = awrt {a3(pt)}", f"Converts {mn} minutes to {int(tl)} seconds; no continuity correction"), ("M1", f"Multiplies their two probabilities: {a3(pa)} × {a3(pt)}"), ("A1", f"awrt {a3(pr)}")),
          [f"Independence is needed to multiply the probabilities", f"{mn} minutes = {int(tl)} seconds", f"P({d['T']} < {int(tl)}) = {pt:.5f}", f"P({d['H']} > {d['hc']}) = {pa:.5f}", f"Product = {pr:.5f}"], [f"Using {mn} instead of {int(tl)} seconds", f"Using a continuity correction ({int(tl) - 0.5})", "Writing 'the events are not mutually exclusive'"], cw="State; Find"))
    return out
Q05D = (dict(w="cricket ball", pl=F(30, 100), pu=F(10, 100), mu=41, sd=8, vars="the distance, in metres, that a student can throw a cricket ball"),
        dict(w="shot", pl=F(20, 100), pu=F(5, 100), mu=F(89, 10), sd=F(16, 10), vars="the distance, in metres, that a student can put the shot"),
        dict(w="javelin", pl=F(35, 100), pu=F(15, 100), mu=F(335, 10), sd=F(55, 10), vars="the distance, in metres, that a student can throw the javelin"))
def q05d():
    out = []
    for d in Q05D:
        z1 = invPhi(float(d['pl'])); z2 = invPhi(1 - float(d['pu']))
        a = round(float(d['mu']) + z1*float(d['sd']), 1); b = round(float(d['mu']) + z2*float(d['sd']), 1)
        sd = (b - a)/(z2 - z1); mu = a - z1*sd; assert z1 < 0 < z2 and sd > 0
        def rng(v):
            r = float(a3(v)); dp = 3 - math.floor(math.log10(abs(v))); t = math.floor(v*10**dp)/10**dp; u = math.ceil(v*10**dp)/10**dp
            lo, hi = (r, max(u, round(v, dp))) if r <= v else (t, r)
            lo, hi = round(lo, 6), round(hi, 6); assert lo < hi and lo <= v <= hi, (v, lo, hi); return lo, hi, r
        mlo, mhi, mr = rng(mu); slo, shi, sr = rng(sd)
        assert abs(sr - 7.03) > 1e-9
        pl, pu = dec(d['pl']), dec(d['pu']); z1s, z2s = f"{z1:.4f}", f"{z2:.4f}"
        out.append(sh("new context and probabilities", f"The random variable D ~ N(μ, σ²) represents {d['vars']}.\n\nGiven that P(D < {dec(a)}) = {pl} and P(D > {dec(b)}) = {pu}\n\n(d) calculate the value of μ and the value of σ\n\n(5)", f"σ = {sr:g}, μ = {mr:g}" if False else f"σ = {a3(sd)}, μ = {a3(mu)}",
          ms(("M1", f"Standardises {dec(a)} and sets equal to z with 0.5 < |z| < 1: ({dec(a)} − μ)/σ = {z1s}", "Allow any z consistent with the probability (use of 4 d.p.)"), ("M1", f"Standardises {dec(b)}: ({dec(b)} − μ)/σ = {z2s}", "Correct sign of each z value"), ("M1", "Solves their two linear equations to reach an equation in one variable", "Dependent on one of the first two M1 marks"), ("A1", f"σ = awrt {a3(sd)}"), ("A1", f"μ in [{mlo:g}, {mhi:g}] (shown as {a3(mu)})", "Must see z values to 4 d.p. used or the correct answer")),
          [f"P(Z < z) = {pl} gives z = {z1s}", f"P(Z > z) = {pu} gives z = {z2s}", f"{dec(b)} − {dec(a)} = σ({z2s} − ({z1s})) so σ = {sd:.4f}", f"μ = {dec(a)} − ({z1s})σ = {mu:.4f}"], ["Missing the minus sign on the lower z value", "Assigning the z values the wrong way round", "Using z values to only 2 d.p.", "Giving the upper tail probability as the cumulative probability"], cw="Calculate"))
    return out
U["Q05_U01"] = dict(type="probability (normal tail)", method="Standardise and find the upper tail.", profile={"answer": "3 s.f. probability"}, gen=q05a, orig="0.0912")
U["Q05_U02"] = dict(type="probability (independent normal variables)", method="State independence; P(T < threshold in seconds) × P(H > c).", profile={"answer": "statement; 3 s.f. probability"}, gen=q05bc, orig="independent; 0.0113")
U["Q05_U03"] = dict(type="normal distribution (find μ and σ from two tails)", method="Inverse normal for each tail; solve the simultaneous equations.", profile={"answer": "σ 3 s.f., μ 3 s.f."}, gen=q05d, orig="σ = 7.03, μ = 20.0")

# ---------- Q06 Venn diagram ----------
Q06V = (dict(L="C", M="A", R="B", W="D", k=F(1, 2), ab=3, bc=21, c=17, d=12),
        dict(L="A", M="C", R="D", W="B", k=F(1, 2), ab=5, bc=16, c=13, d=11),
        dict(L="D", M="A", R="C", W="B", k=F(2, 5), ab=2, bc=16, c=25, d=9))
def q06vals(v):
    h = lambda n: F(n, 100)
    ab, bc, c, d, k = h(v['ab']), h(v['bc']), h(v['c']), h(v['d']), v['k']
    PC = bc + c + d; PB = bc/PC; p = PB - ab - bc; q = 1 - ab - (p + bc)/k; r = 1 - (q + ab + p + bc + c + d); s = q + r
    assert PB.denominator <= 100 and (PB*100).denominator == 1 and p > 0 and q > 0 and r > 0 and r >= F(4, 100) and s > q
    g = s/(1 - PB); assert terminates(g) and g != F(2, 5) and (p + bc)/(1 - q - ab) == k and PC - bc == c + d
    return dict(ab=ab, bc=bc, c=c, d=d, PC=PC, PB=PB, p=p, q=q, r=r, s=s, g=g, k=k, e=c + d)
def q06_stem(v, target=None):
    L, M, R, W = v['L'], v['M'], v['R'], v['W']; x = q06vals(v)
    lab = {'q': "q", 'p': "p", 'r': "r"}
    if target: lab[target[0]] = target[1]
    return (f"The Venn diagram, where p, q and r are probabilities, shows the events {L}, {M}, {R} and {W} and associated probabilities.\n\n"
            f"[Venn diagram inside a rectangle. Circles {L} and {M} overlap, and circles {M} and {R} overlap, but {L} and {R} do not overlap. Circle {W} is a small circle wholly inside {R}; it does not overlap {M} or {L}.\n"
            f"In {L} only: {lab['q']}; in both {L} and {M} only: {dec(x['ab'])}; in {M} only: {lab['p']}; in both {M} and {R} only: {dec(x['bc'])}; in {R} but not in {M} and not in {W}: {dec(x['c'])}; in {W}: {dec(x['d'])}; outside all the circles: {lab['r']}]\n\n"), x
def q06_pairs(v):
    L, M, R, W = v['L'], v['M'], v['R'], v['W']; return [tuple(sorted(t)) for t in ((L, R), (L, W), (M, W))]
def q06a():
    out = []
    for v in Q06V:
        st, x = q06_stem(v); pr = q06_pairs(v); ans = "; ".join(f"{a} and {b}" for a, b in sorted(pr)); assert set(pr) != {("A", "C"), ("A", "D"), ("B", "D")}
        out.append(sh("new diagram and event letters", st + "(a) State any pair of mutually exclusive events from A, B, C and D\n\n(1)", ans, ms(("B1", "Any correct pair: " + ", ".join(f"{a}, {b}" for a, b in sorted(pr)), "If more than one pair is given all must be correct; condone A ∩ B = ∅")),
          ["Mutually exclusive circles do not overlap", "Check each pair of circles"], ["Naming circles that overlap", "Writing P(A) and P(B) or P(A ∩ B) = 0 without the events"], cw="State"))
    return out
def q06b():
    out = []
    for v in Q06V:
        L, M, R, W = v['L'], v['M'], v['R'], v['W']; st, x = q06_stem(v); k = x['k']
        kq = dec(k)
        ans = f"(b) p = {dec(x['p'])}; (c) {dec(x['g'])}; (d) q = {dec(x['q'])}, r = {dec(x['r'])}; (e) {dec(x['e'])}"
        rows = ms(("M1", f"(b) P({R}) = {dec(x['PC'])}, P({M}) = p + {dec(x['ab'] + x['bc'])} and P({M} ∩ {R}) = {dec(x['bc'])}, or {dec(x['bc'])} = (p + {dec(x['ab'] + x['bc'])}) × {dec(x['PC'])}"), ("A1", f"(b) p = {dec(x['p'])}"),
          ("M1", f"(c) P({L} | {M}′) = q/(q + r + {dec(x['c'] + x['d'])}) or q/{dec(1 - x['PB'])}", "ft their p"), ("M1", f"(c) q + r = 1 − {dec(x['ab'] + x['bc'] + x['c'] + x['d'])} − p = {dec(x['s'])}", "ft their p"), ("A1", f"(c) Since r ≥ 0 the greatest q is {dec(x['s'])}, so P({L} | {M}′) = {dec(x['g'])}", "0.4-type answer alone is not enough without working"),
          ("M1", f"(d) P({M} | {L}′) = ({dec(x['bc'])} + {dec(x['p'])})/(1 − (q + {dec(x['ab'])})) = {kq}, or ({dec(x['bc'])} + {dec(x['p'])})/({dec(x['PC'])} + {dec(x['p'])} + r) = {kq}", "May be in stages; can ft their p"), ("A1", f"(d) r = {dec(x['r'])} or q = {dec(x['q'])}"), ("A1ft", f"(d) r = {dec(x['r'])} and q = {dec(x['q'])}", "Or values with q + r = " + dec(x['s']) + " where both are probabilities"),
          ("B1", f"(e) {dec(x['e'])}"))
        steps = [f"P({R}) = {dec(x['c'])} + {dec(x['bc'])} + {dec(x['d'])} = {dec(x['PC'])}", f"P({M}) = {dec(x['bc'])}/{dec(x['PC'])} = {dec(x['PB'])}, so p = {dec(x['PB'])} − {dec(x['ab'] + x['bc'])} = {dec(x['p'])}", f"q + r = {dec(x['s'])}; greatest P({L} | {M}′) = {dec(x['s'])}/{dec(1 - x['PB'])} = {dec(x['g'])}", f"P({M} | {L}′): {dec(x['bc'] + x['p'])}/(1 − q − {dec(x['ab'])}) = {kq} gives q = {dec(x['q'])}", f"r = {dec(x['s'])} − {dec(x['q'])} = {dec(x['r'])}", f"P(({L} ∪ {M})′ ∩ {R}) = {dec(x['c'])} + {dec(x['d'])} = {dec(x['e'])}"]
        out.append(sh("new diagram and values", st + f"The events {M} and {R} are independent.\n\n(b) Find the value of p\n\n(2)\n\n(c) Find the greatest possible value of P({L} | {M}′)\n\n(3)\n\nGiven that P({M} | {L}′) = {kq}\n\n(d) find the value of q and the value of r\n\n(3)\n\n(e) Find P(({L} ∪ {M})′ ∩ {R})\n\n(1)", ans, rows, steps,
          [f"Leaving {dec(x['d'])} out of P({R})", f"Using P({L} | {M}′) = P({L})/P({M}′) or taking r > 0", f"Taking P({L} ∩ {M}′) = P({L}) × P({M}′)", "Invisible brackets in the conditional probability", f"Using P({L}) = q + {dec(x['ab'])} instead of P({L}′) = 1 − (q + {dec(x['ab'])})"], cw="Find"))
    return out
def q06f():
    out = []
    spec = ((("q", "t"), lambda v: (f"{v['L']} ∩ {v['M']}′", f"{v['L']} ∩ {v['M']}′, {v['L']} ∩ ({v['M']} ∪ {v['R']})′", "the event {L} only")),
            (("r", "t"), lambda v: (f"({v['L']} ∪ {v['M']} ∪ {v['R']})′", f"({v['L']} ∪ {v['M']} ∪ {v['R']})′, {v['L']}′ ∩ {v['M']}′ ∩ {v['R']}′", "outside all circles")),
            (("c", "t"), lambda v: (f"{v['R']} ∩ {v['M']}′ ∩ {v['W']}′", f"{v['R']} ∩ ({v['M']} ∪ {v['W']})′, ({v['R']} ∩ {v['W']}′) ∩ {v['M']}′", "in R but not M, not W")))
    for v, (tg, f) in zip(Q06V, spec):
        L, M, R, W = v['L'], v['M'], v['R'], v['W']; ans, acc, _ = f(v)
        if tg[0] == "c":
            st, x = q06_stem(v); st = st.replace(f"in {R} but not in {M} and not in {W}: {dec(x['c'])}", f"in {R} but not in {M} and not in {W}: t")
        else: st, x = q06_stem(v, tg)
        if tg[0] == "c": pass
        if tg[0] == "c": txt = st + "(f) Use set notation to write an expression for the event with probability t\n\n(1)"
        else: txt = st + "(f) Use set notation to write an expression for the event with probability t\n\n(1)"
        keep = [l for l in "pqr" if l != tg[0]] + ["t"]
        txt = txt.replace("where p, q and r are probabilities", "where " + ", ".join(keep[:-1]) + " and " + keep[-1] + " are probabilities")
        assert ans != "B ∩ (A ∪ C)′"
        out.append(sh("different region", txt, ans, ms(("B1", f"Any correct expression, eg {ans}", "Also " + acc)), ["Identify the region from the circles it lies in and outside", "Write it as an intersection with complements"], ["Writing P(…) or a probability instead of an event", "Using ∪ where ∩ is needed", "Omitting a complement, so another region is included"], cw="Use"))
    return out
U["Q06_U01"] = dict(type="probability (mutually exclusive events)", method="Mutually exclusive events are circles that do not overlap.", profile={"answer": "pairs of events"}, gen=q06a, orig="A, C or A, D or B, D")
U["Q06_U02"] = dict(type="probability (Venn diagram, independence, conditional)", method="P(M)P(R) = P(M ∩ R); conditional probabilities from the diagram; totals sum to 1.", profile={"givens": "2 d.p.", "answer": "decimals"}, gen=q06b, orig="p = 0.13; 0.4; q = 0.15, r = 0.07; 0.33")
U["Q06_U03"] = dict(type="probability (set notation)", method="Describe a region with intersections and complements.", profile={"answer": "set expression"}, gen=q06f, orig="B ∩ (A ∪ C)′")

"""ExamKI shadows for Edexcel 9MA0 November 2021 Paper 31 (Statistics), part b: Q04_U01 to Q06_U01."""
from ek9 import *
P = "EDX_9MA0_2021_NOVEMBER_31"
U = {}; SKIP = {}
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
def sub(n): return str(n).translate(_SUB)
def h(n): return F(n, 100)
def d2(x): return f"{float(x):.2f}".rstrip('0').rstrip('.') if float(x) * 10 % 1 else f"{float(x):.1f}"

# ---------- Q04 Venn diagram, three events ----------
# x = first event, y = second, z = third; hundredths. g1 = X only, ge = X and Y only, e2 = Y only, s1 = Z only
Q04P = (dict(intro="A large college produces three magazines. One magazine is about music, one is about film and one is about travel. A student at the college is selected at random and the events M, F and T are defined as follows\n\nM is the event that the student reads the music magazine\nF is the event that the student reads the film magazine\nT is the event that the student reads the travel magazine",
             x="M", y="F", z="T", g1=h(7), ge=h(6), e2=h(10), s1=h(30), PG=h(26), num=3, den=7, rr=h(12)),
        dict(intro="A large company runs three staff clubs. One is a chess club, one is a running club and one is a drama club. An employee of the company is selected at random and the events C, R and D are defined as follows\n\nC is the event that the employee belongs to the chess club\nR is the event that the employee belongs to the running club\nD is the event that the employee belongs to the drama club",
             x="C", y="R", z="D", g1=h(9), ge=h(4), e2=h(8), s1=h(28), PG=h(27), num=3, den=5, rr=h(18)),
        dict(intro="A large school has three ensembles. One is an orchestra, one is a band and one is a choir. A student at the school is selected at random and the events O, B and H are defined as follows\n\nO is the event that the student plays in the orchestra\nB is the event that the student plays in the band\nH is the event that the student sings in the choir",
             x="O", y="B", z="H", g1=h(6), ge=h(7), e2=h(11), s1=h(34), PG=h(30), num=2, den=5, rr=h(12)))
def q04_vals(d):
    g1, ge, e2, s1, PG, rr = d['g1'], d['ge'], d['e2'], d['s1'], d['PG'], d['rr']
    p = F(0); q = PG - g1 - ge - p
    assert q > 0 and q != h(12)
    ratio = rr / (rr + ge + e2 + p); assert ratio == F(d['num'], d['den']) and ratio != F(5, 12)
    t = 1 - (g1 + ge + e2 + p + q + rr + s1); assert 0 < t < h(30) and t != h(20) and rr != h(10)
    pse = s1 + q; prod = pse * PG; assert prod != q            # not independent (original: independent, flipped)
    assert abs(prod - q) < h(5)
    return p, q, rr, t, pse, prod
def q04_venn(d):
    x, y, z = d['x'], d['y'], d['z']
    return (f"The Venn diagram, where p, q, r and t are probabilities, gives the probability for each subset. The diagram has three overlapping circles {x}, {y} and {z} inside a rectangle. "
            f"The probabilities of the regions are as follows.\n"
            f"In {x} only: {dec(d['g1'])}\nIn {x} and {y} only: {dec(d['ge'])}\nIn {y} only: {dec(d['e2'])}\nIn {z} only: {dec(d['s1'])}\n"
            f"In all three circles: p\nIn {x} and {z} only: q\nIn {y} and {z} only: r\nOutside all three circles: t")
def q04a():
    out = []
    for d in Q04P:
        ans = d['g1'] + d['e2'] + d['s1']; assert ans != h(53) and ans < 1
        x, y, z = d['x'], d['y'], d['z']
        out.append(sh("new context and values", d['intro'] + "\n\n" + q04_venn(d) + f"\n\n(a) Find the proportion of the group who are in exactly one of the events {x}, {y} and {z}\n\n(1)",
          dec(ans), ms(("B1", f"{dec(d['g1'])} + {dec(d['e2'])} + {dec(d['s1'])} = {dec(ans)}", "Allow as a percentage or exact fraction")),
          [f"Exactly one event means {x} only, {y} only and {z} only", f"{dec(d['g1'])} + {dec(d['e2'])} + {dec(d['s1'])} = {dec(ans)}"],
          [f"Including the overlap regions such as {x} and {y} only", "Adding all the given values"], cw="Find"))
    return out
def q04b():
    out = []
    for d in Q04P:
        x, y, z = d['x'], d['y'], d['z']; p, q, rr, t, pse, prod = q04_vals(d)
        g1, ge, e2, s1, PG = d['g1'], d['ge'], d['e2'], d['s1'], d['PG']
        ratio = F(d['num'], d['den']); eq_r = f"(r + p)/(r + p + {dec(ge)} + {dec(e2)}) = {fs(ratio)}"
        text = (d['intro'] + "\n\n" + q04_venn(d) + f"\n\nNo one is in all three circles and P({x}) = {dec(PG)}\n\n"
                f"(b) Find\n(i) the value of p\n(ii) the value of q\n\n(3)\n\nGiven that P({z} | {y}) = {fs(ratio)}\n\n(c) find\n(i) the value of r\n(ii) the value of t\n\n(4)\n\n"
                f"(d) Determine whether or not the events ({z} ∩ {y}′) and {x} are independent.\nShow your working clearly.\n\n(3)")
        tot_y = rr + ge + e2
        ans = (f"(b)(i) p = 0; (ii) q = {dec(q)}; (c)(i) r = {dec(rr)}; (ii) t = {dec(t)}; (d) P({z} ∩ {y}′) = {dec(pse)}; P({z} ∩ {y}′) × P({x}) = {dec(prod)} but P(({z} ∩ {y}′) ∩ {x}) = {dec(q)}, which are not equal, so the events are not independent")
        out.append(sh("new context and values; verdict flipped (not independent)", text, ans,
          ms(("B1", "(b)(i) p = 0", "May be placed in the Venn diagram"),
             ("M1", f"(b)(ii) Linear equation for q: {dec(g1)} + {dec(ge)} + q + p = {dec(PG)}", "ft letter p or their p"), ("A1", f"q = {dec(q)}"),
             ("M1", f"(c)(i) Ratio of probabilities with r on numerator and denominator: P({z} | {y}) = (r + p)/(r + p + {dec(ge)} + {dec(e2)})", "Numerator < denominator"),
             ("A1ft", f"Correct ratio: {eq_r}"), ("A1", f"r = {dec(rr)}"),
             ("B1ft", f"(c)(ii) t = {dec(t)} (from the total of all regions = 1)"),
             ("B1ft", f"(d) P({z} ∩ {y}′) = {dec(s1)} + {dec(q)} = {dec(pse)}", "Label needed; ft their q"),
             ("M1", f"Attempts P(({z} ∩ {y}′) ∩ {x}) = q = {dec(q)} and P({x}) = {dec(PG)}, and compares with the product P({z} ∩ {y}′) × P({x}) = {dec(pse)} × {dec(PG)} = {dec(prod)}"),
             ("A1", f"{dec(prod)} ≠ {dec(q)} so not independent", "No ft deduction")),
          [f"No one in all three circles, so p = 0", f"{dec(g1)} + {dec(ge)} + q = {dec(PG)}, so q = {dec(q)}", f"r/(r + {dec(ge + e2)}) = {fs(ratio)}, so {d['den']}r = {d['num']}r + {d['num']} × {dec(ge + e2)}, so r = {dec(rr)}",
           f"All regions sum to 1: t = {dec(t)}", f"P({z} ∩ {y}′) = {dec(pse)}; {dec(pse)} × {dec(PG)} = {dec(prod)} ≠ {dec(q)}"],
          [f"Wasting time looking for two equations in p and q instead of using p = 0", f"Using P({z} | {y}) = r/P({z}) or r/(r + {dec(ge)} + {dec(e2)}) without the p term mistakes", f"Taking ({z} ∩ {y}′) as {z} only (forgetting the {x} and {z} region q)", "Testing independence by P(A ∩ B) = P(A) + P(B)"], cw="Find; Determine"))
    return out
U["Q04_U01"] = dict(type="probability (Venn diagram, exactly one)", method="Add the three single-event regions.", profile={"answer": "2 d.p. decimal"}, gen=q04a, orig="0.53")
U["Q04_U02"] = dict(type="probability (Venn diagram, conditional and independence)", method="p = 0; q from P(G); r from conditional ratio; t from total 1; independence test.", profile={"answer": "decimals and verdict"}, gen=q04b, orig="p = 0, q = 0.12, r = 0.10, t = 0.20, independent")

# ---------- Q05 normal distribution ----------
Q05A = (dict(who="The heights of males from a country are normally distributed with", what="males", m=177.4, s=6.8, pc=2, un="cm"),
        dict(who="The heights of adult females from a country are normally distributed with", what="females", m=158.7, s=5.9, pc=3, un="cm"),
        dict(who="The heights of males from a different country are normally distributed with", what="males", m=172.3, s=6.4, pc=1, un="cm"))
def q05a():
    out = []
    for d in Q05A:
        z = invPhi(d['pc']/100); k = d['m'] + z*d['s']; k1 = round(k, 1); az = abs(z); lo = math.floor(az*10)/10; hi = lo + 0.1
        assert lo < az < hi and f"{k:.1f}" != "152.3" and abs(k - k1) > 0.0005 and abs(k - k1) < 0.05 and k < d['m']
        out.append(sh("new context and values", f"{d['who']}\n• a mean of {d['m']} cm\n• a standard deviation of {d['s']} cm\n\nGiven that {d['pc']}% of {d['what']} from this country are shorter than k cm,\n\n(a) find the value of k\n\n(2)", f"k = {k1}",
          ms(("M1", f"Standardises with k, {d['m']} and {d['s']} and sets equal to a z value with {lo:.1f} < |z| < {hi:.1f}: (k − {d['m']})/{d['s']} = {z:.4f}", "Allow + for the standardisation"), ("A1", f"k = {k1} (awrt {k1})", f"Answer only 2/2; accept {k:.2f} or the 3 s.f. value {sf(k)}")),
          [f"P(H < k) = {d['pc']/100:.2f}, so z = {z:.4f} (inverse normal)", f"(k − {d['m']})/{d['s']} = {z:.4f}", f"k = {d['m']} − {abs(z):.4f} × {d['s']} = {k:.3f}, so {k1}"],
          [f"Using {d['pc']/10:g}% or 0.{d['pc']} instead of 0.{d['pc']:02d} (wrong power of ten)", "Using +z instead of −z (giving a value above the mean)", "Using the variance instead of the standard deviation"], cw="Find"))
    return out
Q05B = (dict(who="The heights of males from a country are normally distributed with", what="males", m=178.0, s=7.0, lo=160, hi=188, x=170),
        dict(who="The heights of adult females from a country are normally distributed with", what="females", m=164.2, s=5.8, lo=150, hi=172, x=158),
        dict(who="The heights of boys aged 16 in a region are normally distributed with", what="boys aged 16", m=172.4, s=6.6, lo=156, hi=181, x=166))
def q05_data(d):
    m, s = d['m'], d['s']; pb = ncdf(d['hi'], m, s) - ncdf(d['lo'], m, s); pn = ncdf(d['hi'], m, s) - ncdf(d['x'], m, s); pc = pn / pb
    assert a3(pb) != "0.915" and a3(pc) != "0.847" and a3(pb) != a3(pc) and 0.8 < pb < 0.97 and 0.7 < pc < 0.95 and pn < pb and d['lo'] < d['x'] < m < d['hi']
    return pb, pn, pc
def q05b():
    out = []
    for d in Q05B:
        pb, pn, pc = q05_data(d); m, s = d['m'], d['s']; lo, hi, x = d['lo'], d['hi'], d['x']
        out.append(sh("new context and values", f"{d['who']}\n• a mean of {m} cm\n• a standard deviation of {s} cm\n\n(b) Find the proportion of {d['what']} with heights between {lo} cm and {hi} cm\n\n(1)\n\nA person is chosen at random from those {d['what']} with heights between {lo} cm and {hi} cm\n\n(c) Find the probability that the height is more than {x} cm\n\n(4)",
          f"(b) {a3(pb)}; (c) {a3(pc)}",
          ms(("B1", f"(b) awrt {a3(pb)}"), ("M1", f"(c) Interprets as the conditional probability P(H > {x} | {lo} < H < {hi})"), ("M1", f"Correct ratio of expressions: P({x} < H < {hi})/P({lo} < H < {hi}) (can ft their (b) on the denominator)"), ("A1ft", f"Correct ratio of probabilities: {pn:.4f}/{pb:.4f} (can ft their (b) to 3 s.f.)"), ("A1", f"awrt {a3(pc)}")),
          [f"(b) P({lo} < H < {hi}) = {pb:.5f}", f"(c) P(H > {x} | {lo} < H < {hi}) = P({x} < H < {hi})/P({lo} < H < {hi})", f"= {pn:.5f}/{pb:.5f} = {pc:.5f}"],
          [f"Giving P(H > {x}) = {1 - ncdf(x, m, s):.3f} without conditioning", f"Dividing by P(H > {x}) or by 1 rather than by the answer to (b)", f"Using P({x} < H < {hi}) alone (the numerator)"], cw="Find"))
    return out
Q05C = (dict(who="The heights of males from a different country are normally distributed with a standard deviation of 7.8 cm", what="males", sd=7.8, n=40, m0=178.0, xb=176.4, nm="Priya", pl="males", ctx="height"),
        dict(who="The masses of eggs from a farm are normally distributed with a standard deviation of 4.2 g", what="eggs", sd=4.2, n=45, m0=62.0, xb=61.2, nm="Ben", pl="eggs", ctx="mass"),
        dict(who="The volumes of paint in tins from a factory are normally distributed with a standard deviation of 6.5 ml", what="tins", sd=6.5, n=60, m0=750, xb=749.0, nm="Aisha", pl="tins", ctx="volume"))
def q05c():
    out = []
    for d in Q05C:
        se = d['sd']/math.sqrt(d['n']); z = (d['xb'] - d['m0'])/se; p = Phi(z); cvx = d['m0'] - 1.6449*se; un = {"height": "cm", "mass": "g", "volume": "ml"}[d['ctx']]
        assert 0.06 < p < 0.15 and a3(p) != "0.0347" and d['xb'] < d['m0'] and d['xb'] > cvx
        mean_of = {"height": f"the mean height of {d['pl']} from this country", "mass": "the mean mass of the eggs from this farm", "volume": "the mean volume of paint in the tins from this factory"}[d['ctx']]
        sample = {"height": f"a random sample of {d['n']} {d['pl']} from this country", "mass": f"a random sample of {d['n']} eggs from this farm", "volume": f"a random sample of {d['n']} tins from this factory"}[d['ctx']]
        concl = f"{p:.4f} > 0.05 so not significant, there is insufficient evidence to support {d['nm']}'s belief that {mean_of} is less than {dec(d['m0'])} {un}"
        out.append(sh("new context; not significant (verdict flipped)", f"{d['who']}\n\n{d['nm']} believes that {mean_of} is less than {dec(d['m0'])} {un}\n\n{d['nm']} takes {sample} and finds the mean of the sample is {dec(d['xb'])} {un}\n\n(d) Carry out a suitable test to assess {d['nm']}'s belief.\nYou should\n• state your hypotheses clearly\n• use a 5% level of significance\n\n(4)",
          f"H₀: μ = {dec(d['m0'])}, H₁: μ < {dec(d['m0'])}; X̄ ~ N({dec(d['m0'])}, {d['sd']}²/{d['n']}); P(X̄ < {dec(d['xb'])}) = {p:.4f}; {concl}",
          ms(("B1", f"H₀: μ = {dec(d['m0'])}  H₁: μ < {dec(d['m0'])}"), ("M1", f"Selects the correct model: X̄ ~ N({dec(d['m0'])}, {d['sd']}²/{d['n']})", "Need not use X̄ if implied by standardisation or the A1"), ("A1", f"P(X̄ < {dec(d['xb'])}) = awrt {p:.3f}", f"Or z = awrt {z:.2f} with critical value −1.6449 (allow −1.64), or critical region X̄ < {cvx:.1f} (awrt)"),
             ("dA1", f"Correct inference in context: {concl}", "Must mention the belief or the mean " + d['ctx'])),
          [f"H₀: μ = {dec(d['m0'])}, H₁: μ < {dec(d['m0'])} (one-tailed)", f"X̄ ~ N({dec(d['m0'])}, {d['sd']}²/{d['n']}); standard error = {se:.4f}", f"z = {z:.4f}; P(X̄ < {dec(d['xb'])}) = {p:.4f}", f"{p:.4f} > 0.05, so do not reject H₀"],
          ["Using N(μ, σ²) without dividing the variance by n", "Two-tailed hypotheses (comparing with 0.025)", "Using X ~ N(sample mean, …)", f"Conclusion not in context, or saying 'accept H₀' only"], cw="Carry out"))
    return out
U["Q05_U01"] = dict(type="probability (normal, inverse)", method="Lower percentile: z from inverse normal, k = μ + zσ.", profile={"answer": "1 d.p. decimal"}, gen=q05a, orig="152.3")
U["Q05_U02"] = dict(type="probability (normal, conditional)", method="Interval probability; conditional ratio.", profile={"answer": "3 s.f."}, gen=q05b, orig="0.915; 0.847")
U["Q05_U03"] = dict(type="hypothesis testing (normal mean, one-tailed lower)", method="X̄ ~ N(μ, σ²/n); P(X̄ < x̄) compared with 0.05.", profile={"answer": "probability and conclusion"}, gen=q05c, orig="0.0347, evidence supports Mia's belief")

# ---------- Q06 logarithmic distribution ----------
Q06P = ((30, (2, 3, 5)), (42, (2, 3, 7)), (105, (3, 5, 7)))
def q06():
    out = []
    for N, (a, b, c) in Q06P:
        assert a*b*c == N and 1 < a < b < c
        trip = [(i, j, k) for i in range(2, N) for j in range(i + 1, N) for k in range(j + 1, N) if i*j*k == N]
        assert trip == [(a, b, c)] and N != 36 and (a, b, c) != (2, 3, 6)
        pa, pb_, pc_ = (math.log(v)/math.log(N) for v in (a, b, c)); assert abs(pa + pb_ + pc_ - 1) < 1e-12 and all(0 < v < 1 for v in (pa, pb_, pc_))
        ans_b = pa**2 + pb_**2 + pc_**2; assert a3(ans_b) != "0.381"
        L = f"log{sub(N)}"; fac = sympy_factors(N)
        text = (f"The discrete random variable X has the following probability distribution\n\nx      a      b      c\nP(X = x)   {L} a   {L} b   {L} c\n\nwhere\n• a, b and c are distinct integers (a < b < c)\n• all the probabilities are greater than zero\n\n(a) Find\n(i) the value of a\n(ii) the value of b\n(iii) the value of c\nShow your working clearly.\n\n(5)\n\n"
                f"The independent random variables X{sub(1)} and X{sub(2)} each have the same distribution as X\n\n(b) Find P(X{sub(1)} = X{sub(2)})\n\n(2)")
        out.append(sh(f"new base ({N})", text, f"a = {a}, b = {b}, c = {c}; P(X{sub(1)} = X{sub(2)}) = {a3(ans_b)}",
          ms(("M1", f"(a) Sum of probabilities = 1: {L} a + {L} b + {L} c = 1"), ("A1", f"{L}(abc) = 1 so abc = {N}", "Must follow from their equation"), ("B1", "Each probability > 0, so a, b and c are each greater than 1", "May be implied by three integers all > 1 in the next line"),
             ("dM1", f"Writes {N} as a product of prime factors ({fac}), or three values with product {N} and none equal to 1"), ("A1", f"a = {a}, b = {b}, c = {c}", "Distinct, so this is the only possibility"),
             ("M1", f"(b) Correct expression: ({L} {a})² + ({L} {b})² + ({L} {c})²", "ft their integers; condone invisible brackets"), ("A1", f"awrt {a3(ans_b)}", f"Terms {pa**2:.4f} + {pb_**2:.4f} + {pc_**2:.4f} = {ans_b:.4f}")),
          [f"Sum of probabilities is 1: {L} a + {L} b + {L} c = {L}(abc) = 1, so abc = {N}", f"Probabilities positive, so a, b, c > 1", f"{N} = {fac}, so the distinct integers are {a}, {b}, {c}", f"P(X{sub(1)} = X{sub(2)}) = ({L} {a})² + ({L} {b})² + ({L} {c})² = {ans_b:.4f}"],
          ["Not seeing that the sum of logarithms becomes the log of the product", "Not stating that each integer must be greater than 1 (so that 1 × ... is ruled out)", "Giving a, b, c that are not distinct, or not in order", "Squaring the sum, or adding the three probabilities for (b)"], cw="Find"))
    return out
def sympy_factors(N):
    import sympy; f = sympy.factorint(N); return " × ".join(str(p) for p in sorted(f) for _ in range(f[p]))
U["Q06_U01"] = dict(type="probability (discrete distribution with logarithms)", method="Sum of log probabilities = 1 gives abc = base; factorise; sum of squares for P(X1 = X2).", profile={"answer": "integers and 3 s.f."}, gen=q06, orig="a = 2, b = 3, c = 6; 0.381")

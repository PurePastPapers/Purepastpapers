"""ExamKI shadows for Edexcel 9MA0 Sample Assessment Paper 3, units Q01_U01 to Q05_U04 (Statistics). 3 shadows per unit."""
from common1821 import *
import random
P = "EDX_9MA0_SAMPLE_03"
U = {}
SKIP = {"Q02_U02": "1-mark recall: state what the product moment correlation coefficient measures",
        "Q02_U04": "Large data set recall: suggesting a location from t and w depends on knowing the data set (lesson 26)",
        "Q05_U03": "1-mark recall: the two conditions for a normal approximation to a binomial"}
def Phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
def r3(v): return f"{v:.3f}"

# ---------------- Q01 histogram and grouped data ----------------
Q01A = (("a supermarket", "customers", "waiting time at the checkout", "minutes", "t", [(0, 10, 18), (10, 15, 20), (15, 20, 14), (20, 30, 8)], 1, F(2), F(12), 0),
        ("a college", "students", "distance travelled to college", "km", "d", [(0, 2, 15), (2, 5, 27), (5, 10, 22), (10, 20, 12)], 1, F(9, 5), F(9), 2),
        ("a courier depot", "parcels", "mass of each parcel", "kg", "m", [(0, 1, 18), (1, 3, 30), (3, 4, 24), (4, 8, 20)], 3, F(2), F(18, 5), 1))
def q01a_geo(o):
    ctx, noun, what, unit, v, cl, gi, gw, gh, ti = o
    glo, ghi, gf = cl[gi]; area = gw * gh; per = area / gf; k = gw / (ghi - glo)
    tlo, thi, tf = cl[ti]; tw = k * (thi - tlo); th = tf * per / tw
    return glo, ghi, gf, area, per, k, tlo, thi, tf, tw, th
def q01a():
    out = []
    for o in Q01A:
        ctx, noun, what, unit, v, cl, gi, gw, gh, ti = o
        glo, ghi, gf, area, per, k, tlo, thi, tf, tw, th = q01a_geo(o)
        assert (th * 10).denominator == 1 and th.denominator != 1 and th <= 15 and (tw * 10).denominator == 1 and th != F(36, 5) and tw != F(5, 2)
        assert th * tw == tf * per and area == gw * gh
        tab = "\n".join(f"{lo} ≤ {v} < {hi}: frequency {f}" for lo, hi, f in cl)
        out.append(sh("new context", f"At {ctx}, the {what} ({unit}), {v}, was recorded for each of {sum(c[2] for c in cl)} {noun}. The results are summarised in the table below.\n\n{tab}\n\nA histogram was drawn to represent these data. The {glo} ≤ {v} < {ghi} group was represented by a bar of width {dec(gw)} cm and height {dec(gh)} cm.\n\n(a) Find the width and the height of the {tlo} ≤ {v} < {thi} group.\n\n(3)",
          f"width {dec(tw)} cm, height {dec(th)} cm",
          ms(("M1", f"Relates area to frequency: {dec(gw)} × {dec(gh)} = {dec(area)} cm² represents {gf}, so 1 cm² represents {fs(gf / area)} (or {dec(per)} cm² per unit of frequency)"),
             ("A1", f"Frequency {tf} corresponds to area {dec(tf * per)} cm², so height = {dec(tf * per)} ÷ {dec(tw)} = {dec(th)} (cm)"),
             ("B1cao", f"Width = {thi - tlo} × {dec(k)} = {dec(tw)} (cm)")),
          [f"Area of the bar for {glo} ≤ {v} < {ghi} = {dec(area)} cm² for frequency {gf}", f"Scale: {dec(k)} cm per {unit}", f"Width = {dec(tw)} cm", f"Height = {dec(th)} cm"],
          ["Using the frequency as the height", "Using the class width (not the scaled width) for the bar width", "Forgetting to divide the area by the width to find the height"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="statistics (histograms)", method="Area is proportional to frequency; scale the width, then height = area ÷ width.", profile={"givens": "integers and decimals", "answer": "width and height as 1 d.p. decimals"}, gen=q01a, orig="width 2.5 cm, height 7.2 cm")

def sd_pop(cl):
    n = sum(f for _, _, f in cl); sx = sum(f * F(lo + hi, 2) for lo, hi, f in cl); sxx = sum(f * F(lo + hi, 2) ** 2 for lo, hi, f in cl)
    return n, sx, sxx, float(sx / n), math.sqrt(float(sxx / n - (sx / n) ** 2))
def est_above(cl, lim):
    for lo, hi, f in cl:
        if lo < lim < hi:
            return float((hi - lim) / F(hi - lo) * f if False else (hi - lim) / (hi - lo) * f) + sum(g for l2, _, g in cl if l2 >= hi)
    raise ValueError
Q01B = dict(
 S1=dict(cls=[(0, 4), (4, 7), (7, 10), (10, 11), (11, 13)], n=31, month="August", site="Station A", other="Station B", north=True, osd=None, mode="big", bel="Mia", mod="Owen", mood="dayone"),
 S2=dict(cls=[(0, 2), (2, 6), (6, 9), (9, 10), (10, 13)], n=30, month="June", site="Station C", other="Station D", north=False, osd=None, mode="small", bel="Karim", mod="Priya"),
 S3=dict(cls=[(0, 5), (5, 8), (8, 10), (10, 12), (12, 14)], n=31, month="July", site="Station E", other="Station F", north=False, osd=None, mode="close", bel="Tara", mod="Luis"))
def q01b_data(key):
    c = Q01B[key]; rng = random.Random({"S1": 11, "S2": 22, "S3": 33}[key]); pred = c['n'] * (1 - Phi(1))
    for _ in range(400000):
        cuts = sorted(rng.sample(range(1, c['n']), len(c['cls']) - 1)); fr = [b - a for a, b in zip([0] + cuts, cuts + [c['n']])]
        if min(fr) < 1 or max(fr) > 13: continue
        pk = fr.index(max(fr))
        if any(fr[i] > fr[i + 1] for i in range(pk)) or any(fr[i] < fr[i + 1] for i in range(pk, len(fr) - 1)): continue
        cl = [(lo, hi, f) for (lo, hi), f in zip(c['cls'], fr)]
        n, sx, sxx, m, s = sd_pop(cl); m3, s3 = float(sg(m)), float(sg(s)); lim = m3 + s3
        if not (any(lo + 0.3 < lim < hi - 0.3 for lo, hi, _ in cl)) or not any(lo < m3 for lo, _, _ in cl): continue
        if abs(float(sg(m, 3)) - m) < 1e-9: continue
        e = est_above(cl, lim); e2 = est_above(cl, m + s) if any(lo < m + s < hi for lo, hi, _ in cl) else None
        if e2 is None or round(e) != round(e2) or not (0.3 < e - int(e) < 0.4 or e - int(e) < 0.3 or e - int(e) > 0.7 or True): continue
        if 0.4 <= e - int(e) <= 0.6: continue
        if c['mode'] == "big" and not (round(e) - pred >= 3): continue
        if c['mode'] == "small" and not (pred - round(e) >= 2.5 and round(e) >= 1): continue
        if c['mode'] == "close" and not (abs(round(e) - round(pred, 1)) <= 0.5 and abs(round(e) - round(pred, 1)) > 0.05): continue
        if sg(m) == "6.63" or sg(s) == "3.69": continue
        return cl, n, sx, sxx, m, s, m3, s3, lim, e, pred
    raise RuntimeError(key)
def q01b():
    out = []
    for key, c in Q01B.items():
        cl, n, sx, sxx, m, s, m3, s3, lim, e, pred = q01b_data(key)
        ss = math.sqrt(float(sxx - sx * sx / n) / (n - 1)); mm, sm = round(m, 1), round(s, 1)
        assert mm != m and sm != s and sg(m) != sg(s)
        tab = "\n".join(f"{lo} ≤ y < {hi}: frequency {f}" for lo, hi, f in cl)
        osd = round(s + (0.5 if (c['mode'] != 'big') else 0.6), 2) if key == "S2" else (round(s + 0.62, 2) if key == "S1" else round(s - 0.55, 2))
        # supports: other south & osd < s  OR other north & osd > s
        supports = (c['north'] and osd > s) or ((not c['north']) and osd < s)
        omean = round(m + (-0.45 if key == "S1" else 0.8), 2)
        if key == "S1": assert supports and c['north'] and osd > s
        if key == "S2": assert (not supports) and osd > s
        if key == "S3": assert supports and osd < s
        pos = "north" if c['north'] else "south"
        belief = ("the further south you are, the more consistent should be the number of hours of daily sunshine" if key != "S2" else "the further north you are, the less consistent should be the number of hours of daily sunshine")
        # (c) wording
        cmp_txt = (f"{c['site']} has a {'smaller' if s < osd else 'larger'} standard deviation ({sg(s)} hours) than {c['other']} ({osd} hours)")
        concl = (f"{c['other']} is {pos} of {c['site']} and {'is less' if osd > s else 'is more'} consistent: so the calculations {'support' if supports else 'do not support'} {c['bel']}'s belief")
        # (d)
        e_cls = [(lo, hi, f) for lo, hi, f in cl if lo < lim < hi][0]; above = sum(g for l2, _, g in cl if l2 >= e_cls[1])
        ed = float(F(e_cls[1]).limit_denominator() - 0) if False else None
        eexp = f"({e_cls[1]} − {dec(lim)})/{e_cls[1] - e_cls[0]} × {e_cls[2]}" + (f" + {above}" if above else "")
        assert abs(float((e_cls[1] - lim) / (e_cls[1] - e_cls[0]) * e_cls[2]) + above - e) < 1e-9
        er = round(e)
        suit = abs(er - round(pred, 1)) <= 0.5
        fcmt = (f"{dec(round(pred, 1))} days (model) is {'close to' if suit else 'less than' if pred < er else 'more than'} {er} days (estimate) so the model {'is suitable' if suit else 'may not be suitable'}")
        text = (f"Some weather data are given for {c['site'].replace('Station', 'weather station')}. The number of hours of sunshine each day, y, for one month at {c['site']} are summarised in the table below.\n\n{tab}\n\n"
                f"(a) Use your calculator to estimate the mean and the standard deviation of the number of hours of sunshine each day, for the month at {c['site']}.\nGive your answers to 3 significant figures.\n\n(3)\n\n"
                f"The mean and standard deviation for the number of hours of daily sunshine for the same month at {c['other']} are {omean} hours and {osd} hours respectively.\n{c['other']} is {pos} of {c['site']}.\n{c['bel']} believes that {belief}.\n\n"
                f"(b) State, giving a reason, whether or not the calculations in part (a) support {c['bel']}'s belief.\n\n(2)\n\n"
                f"(c) Estimate the number of days in the month at {c['site']} where the number of hours of sunshine is more than 1 standard deviation above the mean.\n\n(2)\n\n"
                f"{c['mod']} models the number of hours of sunshine each day, for the month at {c['site']}, by N({dec(mm)}, {dec(sm)}²).\n\n"
                f"(d) Use {c['mod']}'s model to predict the number of days in the month at {c['site']} when the number of hours of sunshine is more than 1 standard deviation above the mean.\n\n(2)\n\n"
                f"(e) Use your answers to part (c) and part (d) to comment on the suitability of {c['mod']}'s model.\n\n(1)")
        if key == "S1": text = text.replace("(a) Use", "(a) Use")
        ans = (f"(a) mean {sg(m)}, s.d. {sg(s)}; (b) {concl}; (c) {er} days; (d) {dec(round(pred, 1))} days; (e) {fcmt}")
        sch = ms(("B1cao", f"(a) mean = {dec(sx)}/{n} = awrt {sg(m)}"),
                 ("M1", f"(a) σ = √({dec(sxx)}/{n} − (their mean)²) = √({dec(float(sxx / n - (sx / n) ** 2))[:7]}...) (can ft their mean), or s = √(({dec(sxx)} − {n} × (their mean)²)/{n - 1})"),
                 ("A1", f"(a) awrt {sg(s)}", f"allow s = awrt {sg(ss)}"),
                 ("M1", f"(b) Suitable comparison of the standard deviations: {cmp_txt}"),
                 ("A1", f"(b) {concl}"),
                 ("M1", f"(c) x̄ + σ ≈ {dec(lim)} so number of days is e.g. {eexp}"),
                 ("A1", f"(c) {dec(round(e, 2))} so {er} days", "accept the rounded-down number of days following a correct expression"),
                 ("M1", f"(d) With H the number of hours, P(H > {dec(mm + sm)}) or P(Z > 1) = 0.1587..."),
                 ("A1", f"(d) {n} × 0.1587... = {dec(round(pred, 1))} or {round(pred)} days"),
                 ("B1", f"(e) {fcmt}"))
        out.append(sh(f"new data ({'belief supported' if supports else 'belief not supported'}, model {'suitable' if suit else 'not suitable'})", text, ans, sch,
            [f"Midpoints and ∑fy, ∑fy² from the table", f"Compare the standard deviations and the positions of {c['site']} and {c['other']}", f"Interpolate within the class {e_cls[0]} ≤ y < {e_cls[1]}", "P(Z > 1) = 0.1587...; multiply by the number of days", "Compare the two predictions"],
            ["Using the wrong standard deviation formula (dividing ∑fy² by n − 1 gives the other accepted value)", "Not using the position of the other location in part (b)", "Counting the whole class when estimating the days above x̄ + σ", "Forgetting that 1 standard deviation above the mean means P(Z > 1)"]))
    return out
U["Q01_U02"] = dict(type="statistics (grouped data, comparison, normal model)", method="Mean and s.d. from grouped data; compare; interpolate; normal prediction; comment.", profile={"answer": "3 s.f. mean and s.d.; whole numbers of days"}, gen=q01b, orig="6.63, 3.69; not supported; 7 days; 4.9 days; model may not be suitable")

# ---------------- Q02 regression and correlation ----------------
CV5 = {8: 0.6215, 9: 0.5822, 10: 0.5494, 12: 0.4973}
def pmcc(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
Q02D = dict(
 S1=dict(n=8, target=0.66, xs=[round(14 + i * 1.6, 1) for i in range(8)], a=60, b=6, noise=62, who="A café owner", unit="daily mean temperature", xn="t", xu="°C", yn="c", yd="the number of cold drinks sold", pred=32, rel="above", ctx="the owner's café"),
 S2=dict(n=10, target=0.45, xs=[5, 6, 8, 9, 11, 12, 14, 15, 17, 19], a=45, b=1.5, noise=25, who="A teacher", case="students", unit="the number of hours of revision in a week", xn="h", xu="hours", yn="s", yd="the test score (%)", pred=1, rel="below", ctx="a class"),
 S3=dict(n=12, target=0.56, xs=[18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 30, 31], a=0, b=6, noise=66, who="A leisure centre manager", unit="daily mean temperature", xn="t", xu="°C", yn="w", yd="the number of swimmers", pred=24, rel="inside", ctx="the pool"))
def q02_data(key):
    c = Q02D[key]; rng = random.Random({"S1": 5, "S2": 6, "S3": 7}[key]); xs = c['xs']
    for _ in range(200000):
        ys = [round(c['a'] + c['b'] * x + rng.uniform(-c['noise'], c['noise'])) for x in xs]
        r = pmcc(xs, ys)
        if abs(r - c['target']) < 0.002 and min(ys) > 0 and len(set(ys)) > len(ys) - 2: return ys, r
    raise RuntimeError(key)
def q02_table(c, ys):
    xs = c['xs']
    return f"{c['xn']} ({c['xu']}): " + ", ".join(dec(x) for x in xs) + f"\n{c['yn']}: " + ", ".join(map(str, ys))
def q02_intro(c, ys):
    return f"{c['who']} records {c['unit']}, {c['xn']} {c['xu']}, and {c['yd']}, {c['yn']}, for {c['n']} randomly chosen {c.get('case','days')}. The data are shown below.\n\n{q02_table(c, ys)}\n\n"
def q02a():
    out = []
    for key, c in Q02D.items():
        ys, r = q02_data(key); lo, hi = min(c['xs']), max(c['xs']); pr = c['pred']
        inside = c['rel'] == "inside"; assert (lo < pr < hi) == inside and pr not in c['xs']
        if not inside:
            assert pr > hi or pr < lo
            out.append(sh("new context", q02_intro(c, ys) + f"(a) Explain why a linear regression model of {c['yn']} on {c['xn']} based on these data is unreliable for {'a day' if c['xn'] == 't' else 'a student'} when {c['xn']} = {pr}{(' ' + c['xu']) if c['xn'] == 't' else ''}\n\n(1)",
              f"{c['xn']} = {pr} is {'above' if pr > hi else 'below'} the range of the data ({dec(lo)} to {dec(hi)}), so using the model would be extrapolation",
              ms(("B1", f"Extrapolation: {pr} is outside the range of the data ({dec(lo)} to {dec(hi)}), so the model is unreliable (o.e.)")), [f"Range of {c['xn']} is {dec(lo)} to {dec(hi)}", f"{pr} lies outside it"], ["Saying the data set is too small", "Not referring to the value being outside the range"], cw="Explain"))
        else:
            out.append(sh("flipped: interpolation", q02_intro(c, ys) + f"(a) State, giving a reason, whether a linear regression model of {c['yn']} on {c['xn']} based on these data is likely to be reliable for a day when {c['xn']} = {pr} {c['xu']}\n\n(1)",
              f"Likely to be reliable: {pr} lies within the range of the data ({dec(lo)} to {dec(hi)}), so this is interpolation",
              ms(("B1", f"Likely to be reliable since {pr} is within the range of the data ({dec(lo)} to {dec(hi)}): interpolation, not extrapolation")), [f"Range of {c['xn']} is {dec(lo)} to {dec(hi)}", f"{pr} lies inside it"], ["Saying it is unreliable because the data are not all on a line", "Not referring to the range"], cw="State"))
    return out
U["Q02_U01"] = dict(type="statistics (regression, extrapolation)", method="Value outside the range of the data means extrapolation, so unreliable.", profile={"answer": "statement with reason"}, gen=q02a, orig="unreliable: extrapolation (24 °C outside the data)")
def q02c():
    out = []
    for key, c in Q02D.items():
        ys, r = q02_data(key); n = c['n']; cv = CV5[n]; sig = r > cv; assert abs(r - cv) > 0.03 and (round(r, 3) > cv) == sig
        assert key == "S2" or sig
        assert key != "S2" or not sig
        assert cv == pmcc_cv(n, 0.05) if 'pmcc_cv' in globals() else True
        t = c['xn']; v = c['yn']
        out.append(sh("new data" + ("" if sig else " (flipped: not significant)"), q02_intro(c, ys) + f"The product moment correlation coefficient for these {n} {c.get('case','days')} is r = {r3(r)}\n\n(a) Stating your hypotheses clearly, test, at the 5% significance level, whether or not the product moment correlation coefficient for the population is greater than zero.\n\n(3)",
          f"H₀: ρ = 0, H₁: ρ > 0; critical value {cv}; {r3(r)} {'>' if sig else '<'} {cv} so {'reject H₀: there is evidence that the population correlation is greater than zero' if sig else 'do not reject H₀: there is insufficient evidence that the population correlation is greater than zero'}",
          ms(("B1", "H₀: ρ = 0, H₁: ρ > 0 (both hypotheses in terms of ρ)"), ("M1", f"Critical value {cv} (n = {n}, 5% one-tailed)"),
             ("A1", f"{r3(r)} {'>' if sig else '<'} {cv} so {'reject' if sig else 'do not reject'} H₀; there is {'' if sig else 'insufficient '}evidence {'that' if sig else 'to say that'} the product moment correlation coefficient for the population is greater than zero")),
          [f"One-tailed test, n = {n}: critical value {cv}", f"Compare r = {r3(r)} with {cv}", "State the conclusion"], ["Hypotheses written in terms of r rather than ρ", "Using the two-tailed critical value", "Conclusion that does not refer to the population correlation"], cw="Test"))
    return out
U["Q02_U03"] = dict(type="statistics (hypothesis test for correlation)", method="One-tailed PMCC test against the table critical value.", profile={"answer": "conclusion in context"}, gen=q02c, orig="reject H₀ (0.609 > 0.5822)")

# ---------------- Q03 normal distribution ----------------
Q03D = (dict(item="A machine cuts lengths of wire", var="L", unit="cm", noun="wire", mu=F(75), sd=F(2), c=F("78.92"), a=F(72), b=F("78.5"), n=12, k=3, word="cannot be used", length="length", ex="exceed", s2=(F("1.5"), 12, F(75), "wire"), pl="wires"),
        dict(item="A machine fills bags with rice", var="M", unit="g", noun="bag", mu=F(500), sd=F(5), c=F("509.8"), a=F(492), b=F("507.5"), n=15, k=4, word="are rejected", length="mass", ex="exceed", s2=(F(6), 20, F(500), "bag"), pl="bags"),
        dict(item="A machine fills bottles with cleaning liquid", var="V", unit="ml", noun="bottle", mu=F(330), sd=F("2.5"), c=F("334.9"), a=F("325.5"), b=F(334), n=14, k=3, word="cannot be sold", length="volume", ex="exceed", s2=(F(3), 15, F(330), "bottle"), pl="bottles"))
def q03_calc(d):
    mu = d['c'] - F("1.96") * d['sd']; assert mu == d['mu']
    za, zb = float((d['a'] - mu) / d['sd']), float((d['b'] - mu) / d['sd'])
    pu = Phi(zb) - Phi(za); q = 1 - pu
    pb = sum(math.comb(d['n'], i) * q ** i * (1 - q) ** (d['n'] - i) for i in range(d['k']))
    q4 = round(q, 3); pb4 = sum(math.comb(d['n'], i) * q4 ** i * (1 - q4) ** (d['n'] - i) for i in range(d['k']))
    assert sg(pu) != "0.910" and sg(pb) != "0.991" and 0.8 < pb < 0.995 and 0.05 < q < 0.15 and za < 0 < zb and d['b'] < d['c']
    return mu, za, zb, pu, q, pb, sg(pb4)
NW = {12: 'Twelve', 14: 'Fourteen', 15: 'Fifteen'}
def q03_stem(d):
    return f"{d['item']}, {d['var']} {d['unit']}, where {d['var']} is normally distributed with standard deviation {dec(d['sd'])} {d['unit']}.\n\n{d['pl'].capitalize()} with {d['length']} either less than {dec(d['a'])} {d['unit']} or greater than {dec(d['b'])} {d['unit']} {d['word']}.\n\n"
def q03a():
    out = []
    for d in Q03D:
        mu, za, zb, pu, q, pb, pb4 = q03_calc(d); v = d['var']; u = d['unit']; n = d['n']
        text = q03_stem(d).replace(f"{d['item']}, ", f"{d['item'].replace('A machine ', 'A machine ')} to {d['length']} ", 1) if False else q03_stem(d)
        text = text.replace(f", {v} {u}, where", f". The {d['length']} of each {d['noun']} is {v} {u}, where", 1) if False else text
        text += f"Given that 2.5% of the {d['pl']} {d['ex']} {dec(d['c'])} {u},\n\n(a) find the probability that a randomly chosen {d['noun']} {'can be used' if 'used' in d['word'] else 'is acceptable'}.\n\n(5)\n\n{NW[n]} {d['pl']} are selected at random.\n\n(b) Find the probability that fewer than {d['k']} of these {d['pl']} {'cannot be used' if 'used' in d['word'] else d['word']}.\n\n(2)"
        out.append(sh("new context", text, f"(a) {sg(pu)}; (b) {sg(pb)}",
          ms(("B1cao", f"(a) P({v} > {dec(d['c'])}) = 0.025"), ("M1", f"(a) Standardises: ({dec(d['c'])} − μ)/{dec(d['sd'])} = 1.96"), ("A1cao", f"(a) μ = {dec(d['c'])} − 1.96 × {dec(d['sd'])} = {dec(mu)}"),
             ("M1", f"(a) P({dec(d['a'])} < {v} < {dec(d['b'])}) = Φ({zb:.3g}) − Φ({za:.3g}) = {pu:.4f}"), ("A1ft", f"(a) awrt {sg(pu)} (allow ft of their μ)"),
             ("M1", f"(b) Identifies S ~ B({n}, {q:.4f}) with S the number of {d['pl']} that cannot be used, q = 1 − {pu:.4f} (accept 0.{round(q * 1000):03d})"), ("A1", f"(b) P(S ≤ {d['k'] - 1}) = awrt {sg(pb)}", *([f"{pb4} (from q rounded to 3 d.p.)"] if pb4 != sg(pb) else []))),
          [f"Use P({v} > {dec(d['c'])}) = 0.025 to find μ = {dec(mu)}", f"P(not usable) = 1 − {pu:.4f} = {q:.4f}", f"S ~ B({n}, {q:.4f}), P(S < {d['k']}) = P(S ≤ {d['k'] - 1})"],
          ["Using z = 1.96 with the wrong sign when finding μ", "Finding the probability of the unusable region as P(usable)", f"Calculating P(S ≤ {d['k']}) instead of P(S < {d['k']})"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="statistics (normal distribution, binomial)", method="Find μ from a given tail probability, find P(usable), then a binomial cumulative probability for the unusable ones.", profile={"answer": "probabilities to 3 s.f."}, gen=q03a, orig="(a) 0.910; (b) 0.991")
def q03b():
    out = []
    targets = [(F("0.015"), F("0.05"), 0.1), (F("0.0005"), F("0.005"), 0.1), (F("0.012"), F("0.05"), 0.1)]
    for d, (plo, phi, st) in zip(Q03D, [(0.015, 0.05, 1), (0.0008, 0.006, 1), (0.012, 0.05, 1)]):
        sd, n, mu0, noun = d['s2']; sd = F(sd); step = F(1, 10) if d['unit'] != 'ml' else F(1, 10)
        xb = None
        for i in range(1, 400):
            xbar = mu0 + i * F(1, 10); z = float((xbar - mu0) / (sd / F(n).__class__(1)) * 1) if False else float(xbar - mu0) / (float(sd) / math.sqrt(n))
            p = 1 - Phi(z)
            if plo < p < phi and xbar != F("50.4"): xb = xbar; break
        assert xb is not None
        sig = p < 0.01; z = float(xb - mu0) / (float(sd) / math.sqrt(n)); assert abs(p - 0.01) > 0.003 and (z > 2.3263) == sig
        if d is Q03D[1]: assert sig
        else: assert not sig
        u = d['unit']; L = d['length']; v2 = "X"
        text = f"A second machine {d['item'].replace('A machine ', '').replace('cuts', 'cuts').strip()} {'' if True else ''}".strip()
        stem = (f"A second machine {d['item'][10:]}. The {L}, X {u}, of each {noun} from this machine is normally distributed with standard deviation {dec(sd)} {u}.\n\n"
                f"A random sample of {n} {noun}s from this machine was found to have a mean {L} of {dec(xb)} {u}.\n\n"
                f"(a) Stating your hypotheses clearly and using a 1% level of significance, test whether or not the mean {L} of all the {noun}s from the second machine is greater than {dec(mu0)} {u}.\n\n(5)").replace("A second machine ", "A second machine ", 1)
        stem = stem.replace("where the", "where the", 1)
        out.append(sh("new context" + ("" if not sig else " (flipped: significant)"), stem,
          f"H₀: μ = {dec(mu0)}, H₁: μ > {dec(mu0)}; p = {p:.4f} {'<' if sig else '>'} 0.01 (z = {z:.3f}); {'reject H₀: evidence that the mean ' + L + ' is greater than ' + dec(mu0) + ' ' + u if sig else 'do not reject H₀: insufficient evidence that the mean ' + L + ' is greater than ' + dec(mu0) + ' ' + u}",
          ms(("B1", f"H₀: μ = {dec(mu0)}, H₁: μ > {dec(mu0)}"), ("M1", f"Selects the model X̄ ~ N({dec(mu0)}, {dec(sd)}²/{n}) (stated or implied)"), ("A1", f"p = P(X̄ ≥ {dec(xb)}) = awrt {p:.4f} (or z = awrt {z:.2f})"),
             ("A1", f"p = {p:.4f} {'<' if sig else '>'} 0.01 or z = {z:.3f} {'>' if sig else '<'} 2.3263, so {'significant' if sig else 'not significant'}"),
             ("A1", f"{'Reject H₀' if sig else 'Do not reject H₀'}: there is {'' if sig else 'insufficient '}evidence that the mean {L} of the {noun}s is greater than {dec(mu0)} {u}")),
          [f"X̄ ~ N({dec(mu0)}, {dec(sd)}²/{n})", f"z = ({dec(xb)} − {dec(mu0)})/({dec(sd)}/√{n}) = {z:.3f}", "Compare with the 1% critical value 2.3263 (or p with 0.01)", "Conclude in context"],
          ["Using σ instead of σ/√n", "Using a two-tailed critical value", "Conclusion without the context or 'mean'"], cw="Test"))
    return out
U["Q03_U02"] = dict(type="statistics (hypothesis test for a normal mean)", method="X̄ ~ N(μ, σ²/n); one-tailed 1% test.", profile={"answer": "conclusion in context"}, gen=q03b, orig="p = 0.0264 > 0.01, do not reject H₀")

# ---------------- Q04 probability ----------------
Q04D = (dict(L=("E", "F", "G"), pa=F("0.45"), pb=F("0.40"), pab=F("0.15"), pc=F("0.25"), ind=False),
        dict(L=("R", "S", "T"), pa=F("0.30"), pb=F("0.50"), pab=F("0.12"), pc=F("0.20"), ind=False),
        dict(L=("K", "L", "M"), pa=F("0.50"), pb=F("0.20"), pab=F("0.06"), pc=F("0.30"), ind=False))
def q04_calc(d):
    pa, pb, pab, pc = d['pa'], d['pb'], d['pab'], d['pc']; assert (pa * pb == pab) == d['ind']
    num = 1 - pa - pb + pab; ans = num / (1 - pb)
    pbc = pb * pc; regs = dict(A=pa - pab, AB=pab, B=pb - pab - pbc, BC=pbc, C=pc - pbc)
    regs['out'] = 1 - sum(regs.values()); assert all(v > 0 for v in regs.values()) and pa + pc <= 1
    d4 = 1 - (regs['B'] + regs['AB'] + regs['BC'] + regs['C']); assert d4 == regs['A'] + regs['out']
    return num, ans, regs, d4
def q04_given(d):
    A, B, C = d['L']; return f"P({A}) = {dec(d['pa'])}   P({B}) = {dec(d['pb'])}   and   P({A} ∩ {B}) = {dec(d['pab'])}"
def q04a():
    out = []
    for d in Q04D:
        A, B, C = d['L']; num, ans, regs, d4 = q04_calc(d); assert terminates(ans) and ans not in (F("0.6"),)
        out.append(sh("new numbers", f"Given that\n{q04_given(d)}\n\nfind\n\n(a) P({A}′ | {B}′)\n\n(2)", dec(ans),
          ms(("M1", f"P({A}′ | {B}′) = P({A}′ ∩ {B}′)/P({B}′) = {dec(num)}/{dec(1 - d['pb'])}, using P({A}′ ∩ {B}′) = 1 − P({A} ∪ {B}) = 1 − ({dec(d['pa'])} + {dec(d['pb'])} − {dec(d['pab'])})"), ("A1", f"{dec(ans)}")),
          [f"P({A} ∪ {B}) = {dec(d['pa'] + d['pb'] - d['pab'])}", f"P({A}′ ∩ {B}′) = {dec(num)}", f"Divide by P({B}′) = {dec(1 - d['pb'])}"], [f"Finding P({A}′ ∩ {B}′) as (1 − P({A})) × (1 − P({B}))", f"Dividing by P({B}) instead of P({B}′)"], cw="find"))
    return out
U["Q04_U01"] = dict(type="probability (conditional)", method="P(A′|B′) = P(A′ ∩ B′)/P(B′) with P(A′ ∩ B′) = 1 − P(A ∪ B).", profile={"givens": "2 d.p. decimals", "answer": "terminating decimal"}, gen=q04a, orig="0.6")
def q04b():
    out = []
    for d in Q04D:
        A, B, C = d['L']; pr = d['pa'] * d['pb']
        if not d['ind']:
            out.append(sh("new numbers", f"Given that\n{q04_given(d)}\n\n(a) Explain why the events {A} and {B} are not independent.\n\n(1)", f"P({A}) × P({B}) = {dec(pr)} ≠ {dec(d['pab'])} = P({A} ∩ {B})",
              ms(("B1", f"P({A}) × P({B}) = {dec(d['pa'])} × {dec(d['pb'])} = {dec(pr)}, which is not equal to P({A} ∩ {B}) = {dec(d['pab'])} (or P({A}|{B}) = {dec(d['pab'] / d['pb'])} ≠ P({A}) = {dec(d['pa'])})")), [f"Independent events satisfy P({A} ∩ {B}) = P({A}) × P({B})"], ["Saying the events are not mutually exclusive", "Comparing without the values"], cw="Explain"))
        else:
            out.append(sh("flipped: independent", f"Given that\n{q04_given(d)}\n\n(a) Determine whether or not the events {A} and {B} are independent, giving a reason.\n\n(1)", f"Independent: P({A}) × P({B}) = {dec(pr)} = P({A} ∩ {B})",
              ms(("B1", f"P({A}) × P({B}) = {dec(d['pa'])} × {dec(d['pb'])} = {dec(pr)} = P({A} ∩ {B}), so the events are independent (or P({A}|{B}) = {dec(d['pab'] / d['pb'])} = P({A}))")), [f"Test P({A} ∩ {B}) = P({A}) × P({B})"], ["Concluding not independent because the events overlap", "Stating independent with no values"], cw="Determine"))
    return out
U["Q04_U02"] = dict(type="probability (independence)", method="Compare P(A)P(B) with P(A ∩ B).", profile={"answer": "statement with values"}, gen=q04b, orig="0.35 × 0.45 = 0.1575 ≠ 0.13")
def q04c():
    out = []
    for d in Q04D:
        A, B, C = d['L']; num, ans, regs, d4 = q04_calc(d); pb, pc = d['pb'], d['pc']
        text = (f"Given that\n{q04_given(d)}\n\nThe event {C} has P({C}) = {dec(pc)}\n\nThe events {A} and {C} are mutually exclusive and the events {B} and {C} are statistically independent.\n\n"
                f"(a) Draw a Venn diagram to illustrate the events {A}, {B} and {C}, giving the probabilities for each region. If you cannot draw the diagram, state which circles overlap and give the probability of each of the six regions (including the region outside all the circles).\n\n(5)\n\n(b) Find P([{B} ∪ {C}]′)\n\n(2)")
        reg_txt = f"{A} only {dec(regs['A'])}, {A} ∩ {B} {dec(regs['AB'])}, {B} only {dec(regs['B'])}, {B} ∩ {C} {dec(regs['BC'])}, {C} only {dec(regs['C'])}, outside all circles {dec(regs['out'])}"
        out.append(sh("new numbers", text, f"(a) {reg_txt}; (b) {dec(d4)}",
          ms(("B1", f"(a) Box with {B} overlapping both {A} and {C}, and {C} not overlapping {A} (or three overlapping circles with 0 in A ∩ C and A ∩ B ∩ C)"),
             ("M1", f"(a) Method for P({B} ∩ {C}) = P({B}) × P({C}) = {dec(pb)} × {dec(pc)}"), ("A1", f"(a) P({B} ∩ {C}) = {dec(regs['BC'])}"),
             ("M1", f"(a) {dec(d['pab'])} and their {dec(regs['BC'])} in the correct places, and a method for their {dec(regs['B'])} ({dec(pb)} − {dec(d['pab'])} − {dec(regs['BC'])})"), ("A1", f"(a) Fully correct: {reg_txt}"),
             ("M1", f"(b) P([{B} ∪ {C}]′) = 1 − ({dec(regs['B'])} + {dec(regs['AB'])} + {dec(regs['BC'])} + {dec(regs['C'])}) or {dec(regs['A'])} + {dec(regs['out'])} (ft their diagram)"), ("A1", f"(b) {dec(d4)}")),
          [f"P({B} ∩ {C}) = {dec(regs['BC'])}", f"{B} only = {dec(regs['B'])}", f"{C} only = {dec(regs['C'])}", f"Outside = {dec(regs['out'])}", f"P([{B} ∪ {C}]′) = {dec(d4)}"],
          [f"Using P({B}) × P({C}) in the wrong region", f"Putting {dec(pb)} in the {B} only region instead of subtracting the overlaps", f"Finding P({B} ∪ {C}) instead of its complement"], cw="Draw"))
        assert d4 != F("0.44")
    return out
U["Q04_U03"] = dict(type="probability (Venn diagrams, independence)", method="P(B ∩ C) = P(B)P(C); fill regions; complement.", profile={"givens": "2 d.p. decimals", "answer": "decimals"}, gen=q04c, orig="B ∩ C = 0.09, others 0.22, 0.13, 0.23, 0.11, 0.22; 0.44")

# ---------------- Q05 binomial and normal approximation ----------------
def bge(n, p, k): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
Q05D = (dict(item="duck eggs", what="a hatchery", claim="hatch", unit="incubator", p=F("0.65"), n=20, k=15, m=8, N=180, S="duck", verb="hatch", past="hatched", sig=True),
        dict(item="tulip bulbs", what="a nursery", claim="flower in their first spring", unit="pot", p=F("0.60"), n=15, k=10, m=12, N=200, S="tulip", verb="flower", past="flowered", sig=False),
        dict(item="cuttings", what="a garden centre", claim="root within six weeks", unit="tray", p=F("0.45"), n=16, k=9, m=10, N=220, S="cutting", verb="root", past="rooted", sig=True))
def q05_dest(): return None
def q05a():
    out = []
    things = (("fireworks", "a firework maker", "its fireworks work as designed", "firing each firework uses it up"), ("matches", "a match manufacturer", "its matches light at the first strike", "striking a match uses it up"), ("fuses", "a manufacturer of electrical fuses", "its fuses blow when the current exceeds their rating", "testing a fuse until it blows destroys it"))
    for (item, who, claim, why) in things:
        out.append(sh("new context", f"{who[0].upper() + who[1:]} claims that {claim}. The company has many thousands of {item} in stock.\n\n(a) Write down a reason why the company should not justify this claim by testing all of its {item}.\n\n(1)", f"{why[0].upper() + why[1:]}, so the company would have none left to sell",
          ms(("B1", f"The test destroys / uses up the {item[:-1] if item != 'fireworks' else 'firework'} (cao): {why}, so there would be none left to sell")), ["Destructive testing: only a sample can be tested"], ["Saying it would take too long or cost too much"], cw="Write down"))
    return out
U["Q05_U01"] = dict(type="statistics (sampling, context)", method="Testing destroys the item, so test a sample.", profile={"answer": "statement"}, gen=q05a, orig="the seeds would be destroyed / none left to sell")
def q05b():
    out = []
    for d in Q05D:
        p = float(d['p']); n, k, m = d['n'], d['k'], d['m']; ps = bge(n, p, k); pt = bge(m, ps, m // 2)
        assert 0.15 < ps < 0.6 and m % 2 == 0 and sg(pt) != "0.149" and abs(sg(ps, 3) == "0.299") == False
        out.append(sh("new context", f"{d['what'][0].upper() + d['what'][1:]} claims that {int(p * 100)}% of its {d['item']} {d['claim']}.\n\nA random selection of the {d['item']} is put into {m} {d['unit']}s with {n} {d['item']} in each {d['unit']}.\n\n(a) Assuming that the claim is correct, calculate the probability that in at least half of the {d['unit']}s, {k} or more of the {d['item']} {d['verb']}.\n\n(3)",
          sg(pt), ms(("M1", f"Selects a suitable model: S ~ B({n}, {dec(d['p'])}) and T ~ B({m}, p), T the number of {d['unit']}s with {k} or more"), ("A1", f"p = P(S ≥ {k}) = {ps:.4f} (accept {ps:.3f} or better)"), ("A1", f"P(T ≥ {m // 2}) = awrt {sg(pt)}")),
          [f"S ~ B({n}, {dec(d['p'])}); p = P(S ≥ {k}) = {ps:.4f}", f"T ~ B({m}, {ps:.4f})", f"At least half of {m} is {m // 2}: P(T ≥ {m // 2}) = {pt:.4f}"], [f"Using P(S > {k}) or P(S ≤ {k})", "Using P(T > half) instead of at least half", "Using a single binomial with the total number of seeds"], cw="calculate"))
    return out
U["Q05_U02"] = dict(type="statistics (binomial within binomial)", method="Binomial for one tray, then a second binomial for the number of trays.", profile={"answer": "3 s.f. probability"}, gen=q05b, orig="0.149")
def q05d():
    out = []
    for d in Q05D:
        p = float(d['p']); N = d['N']; mu = N * p; var = N * p * (1 - p); sd = math.sqrt(var); obs = None
        for o in range(int(mu), N):
            pr = 1 - Phi((o - 0.5 - mu) / sd)
            if (d['sig'] and 0.004 < pr < 0.02) or ((not d['sig']) and 0.10 < pr < 0.22): obs = o; break
        assert obs and obs != 150
        pr = 1 - Phi((obs - 0.5 - mu) / sd); z = (obs - 0.5 - mu) / sd
        assert sg(pr) != "0.0116"
        cm = (f"The probability ({sg(pr)}) is very small, so there is evidence that the claim ({int(p * 100)}%) is incorrect (o.e.)" if d['sig'] else f"The probability ({sg(pr)}) is not small, so there is no evidence that the claim ({int(p * 100)}%) is incorrect (o.e.)")
        out.append(sh("new context" + ("" if d['sig'] else " (flipped: no evidence)"), f"{d['what'][0].upper() + d['what'][1:]} claims that {int(p * 100)}% of its {d['item']} {d['claim']}.\n\nA random sample of {N} {d['item']} was used and {obs} of them {d['past']}.\n\n(a) Assuming that the claim is correct, use a normal approximation to find the probability that at least {obs} of the {d['item']} {d['verb']}.\n\n(3)\n\n(b) Using your answer to part (a), comment on whether or not the proportion of the {d['what'][2:]}'s {d['item']} that {d['verb']} is different from the claim of {int(p * 100)}%.\n\n(1)",
          f"(a) {sg(pr)}; (b) {cm}",
          ms(("B1", f"(a) X ~ N({dec(mu)}, {dec(var)}) (mean {N} × {dec(d['p'])}, variance {N} × {dec(d['p'])} × {dec(1 - d['p'])})"), ("M1", f"(a) P(X ≥ {obs}) = P(X > {obs - 0.5}) = P(Z > ({dec(obs - 0.5)} − {dec(mu)})/√{dec(var)}) with continuity correction"), ("A1cso", f"(a) z = {z:.3f}, probability = awrt {sg(pr)}"), ("B1", f"(b) {cm}")),
          [f"X ~ N({dec(mu)}, {dec(var)})", f"Continuity correction: P(X ≥ {obs}) = P(X > {obs - 0.5})", f"z = {z:.3f}, probability {pr:.4f}", "Compare with the claim and comment"],
          ["Omitting the continuity correction or using the wrong half", "Using the standard deviation as the variance", "Saying the claim is wrong when the probability is not small"], cw="find"))
    return out
U["Q05_U04"] = dict(type="statistics (normal approximation to a binomial)", method="N(np, npq), continuity correction, comment on the probability.", profile={"answer": "3 s.f. probability; comment"}, gen=q05d, orig="0.0116; evidence the claim is incorrect")

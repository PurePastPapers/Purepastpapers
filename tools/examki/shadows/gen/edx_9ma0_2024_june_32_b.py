"""ExamKI shadows for EDX_9MA0_2024_JUNE_32 (part b: Q05_U01 to Q06_U01). g = 9.8."""
from common import *
P = "EDX_9MA0_2024_JUNE_32"
U = {}; SKIP = {}
g = F(98, 10)
def art(w): return "an" if w[0].lower() in "aeiou" else "a"
def sq(x): return f"({x})²"
def coef(c): return f"({fs(c)})" if F(c).denominator != 1 else str(c)

# ---------- Q05 projectile ----------
Q05P = (("stone", 14, (4, 3)), ("pebble", 21, (3, 4)), ("ball", 28, (4, 3)))  # (obj, V, (sin-ish num, cos-ish num)) -> tan = a/b
def q05_vals(V, t):
    a, b = t; tan = F(a, b); h = F(math.isqrt(a*a + b*b)); assert h*h == a*a + b*b
    cos = F(b)/h; sin = F(a)/h; u = V*cos; w = V*sin
    c2 = (g/2)/(u*u)
    OA = tan/c2; H = w*w/(2*g)
    assert tan*(OA/2) - c2*(OA/2)**2 == H            # (c) via x = OA/2
    assert OA*tan - c2*OA*OA == 0
    assert (OA/2) == F(w*u)/g                         # suvat check
    return tan, u, w, c2, OA, H
def q05_stem(obj, V, t):
    a, b = t
    return (f"[Figure: the path of a {obj} projected from a point O on horizontal ground, rising and then landing at a point A on the same horizontal ground, with the angle α marked between the initial velocity and OA.]\n\n"
            f"At time t = 0, {art(obj)} small {obj} is projected with velocity {V} m s⁻¹ from a point O on horizontal ground.\n\nThe {obj} is projected at an angle α to the horizontal, where tan α = {a}/{b}\n\n"
            f"In a model\n\n• the {obj} is modelled as a particle P moving freely under gravity\n• the {obj} hits the ground at the point A\n\n"
            f"For the motion of P from O to A\n\n• at time t seconds, the horizontal distance of P from O is x metres\n• at time t seconds, the vertical distance of P above the ground is y metres\n\n")
def q05a():
    out = []
    for obj, V, t in Q05P:
        tan, u, w, c2, OA, H = q05_vals(V, t); a, b = t
        assert len(dec(OA).split(".")[-1]) <= 1 and len(dec(H).split(".")[-1]) <= 1 and (OA, H) != (120, F(45, 2)) and OA != 120
        eq = f"y = ({a}/{b})x − ({fs(c2)})x²"
        txt = (q05_stem(obj, V, t) + f"(a) Using the model, show that\n\n{eq}\n\n(6)\n\n(b) Use the answer to (a), or otherwise, to find the length OA.\n\n(2)\n\n"
               f"Using the model, the greatest height of the {obj} above the ground is found to be H metres.\n\n(c) Use the answer to (a), or otherwise, to find the value of H.\n\n(2)")
        out.append(sh("new speed, angle and context", txt, f"(a) {eq} shown; (b) OA = {dec(OA)} m; (c) H = {dec(H)} m",
          ms(("M1", f"(a) Horizontal motion: x = {V} cos α × t, with {V} resolved", "Condone sin/cos confusion and sign errors"),
             ("A1", f"x = {dec(u)}t (cos α = {b}/{int(sp_h(a,b))} used)"),
             ("M1", f"Vertical motion: y = {V} sin α × t − ½gt², with {V} resolved", "Condone sin/cos confusion and sign errors"),
             ("A1", f"y = {dec(w)}t − 4.9t²"),
             ("dM1", f"Eliminate t: y = {dec(w)} × x/{dec(u)} − 4.9(x/{dec(u)})²", "Dependent on the previous two M marks"),
             ("A1*", f"{eq}", "Need to see g = 9.8 (or 4.9 for ½g) and the values of sin α and cos α used; no marks if the given equation is just quoted"),
             ("M1", f"(b) Put y = 0: 0 = ({a}/{b})x − ({fs(c2)})x² and solve for x (or use a complete suvat method)"),
             ("A1", f"OA = {dec(OA)}"),
             ("M1", f"(c) Use x = ½ × OA = {dec(OA/2)} in the equation of the path (or complete the square, or dy/dx = 0)"),
             ("A1", f"H = {dec(H)}", "Accept the exact decimal value only")),
          [f"x = {dec(u)}t, y = {dec(w)}t − 4.9t²", f"Eliminate t = x/{dec(u)}: y = ({a}/{b})x − 4.9x²/{dec(u*u)} = ({a}/{b})x − ({fs(c2)})x²",
           f"y = 0: x = {a}/{b} ÷ {fs(c2)} = {dec(OA)}", f"Greatest height at x = {dec(OA/2)}: H = {dec(H)}"],
          ["Not resolving the speed into components", "Quoting the equation of the path without deriving it (no marks)", "Using g = 10 or leaving g out", "Finding OA but giving the half-range, or substituting the full range for H"], cw="Show that"))
    return out
def sp_h(a, b): return math.isqrt(a*a + b*b)
U["Q05_U01"] = dict(type="mechanics (projectile: trajectory equation, range, height)", method="Resolve; eliminate t; y = 0 for OA; x = OA/2 for H.", profile={"givens": "integer speed, tan as ratio of integers", "answer": "1 d.p. lengths"}, gen=q05a, orig="OA = 120; H = 22.5")

def q05b():
    V, a, b = 28, 3, 4
    rows = (
     ("gravity varies with height", f"The model is refined so that the acceleration due to gravity decreases as the {{o}} rises above the ground.", "K is greater: the downward acceleration is smaller higher up, so it rises further (the vertical speed decreases more slowly)."),
     ("raised release point", "The model is refined so that the {o} is projected, with the same speed and the same angle, from a point 1.8 m vertically above the ground at O.", "K is greater: it starts 1.8 m higher, so its greatest height above the ground is increased by 1.8 m."),
     ("larger launch speed", "The model is refined so that the speed of projection of the {o} is {v2} m s⁻¹ (the angle is unchanged).", "K is greater: the vertical component of the initial velocity is larger, so it rises further before it stops moving upwards."))
    out = []
    for (var, ref, ans), (obj, ctx) in zip(rows, (("stone", ""), ("ball", ""), ("pebble", ""))):
        v2 = V + 3
        txt = (f"At time t = 0, {art(obj)} {obj} is projected with velocity {V} m s⁻¹ from a point O on horizontal ground, at an angle α to the horizontal where tan α = {a}/{b}\n\n"
               f"In an initial model the {obj} is modelled as a particle moving freely under gravity.\n\nUsing the initial model, the greatest height of the {obj} above the ground is found to be H metres.\n\n"
               + ref.format(o=obj, v2=v2) + f"\n\nUsing this refined model, the greatest height of the {obj} above the ground is found to be K metres.\n\n(d) State which is greater, H or K, justifying your answer.\n\n(1)")
        out.append(sh(var, txt, ans, ms(("B1", ans.split(":")[0] + " with a valid justification", "B0 for a justification about the initial speed or direction only unless the refinement changes it", "Ignore extras")),
          ["Decide how the refinement changes the vertical motion", "Compare the greatest heights"], ["Assuming H is always greater because 'a refined model is more realistic'", "Justifying with the horizontal motion"], cw="State"))
    return out
U["Q05_U02"] = dict(type="mechanics (model refinement: compare heights)", method="Judge the effect of a refinement on greatest height.", profile={"answer": "K greater, with reason"}, gen=q05b, orig="H greater (air resistance slows the particle)")
SKIP["Q05_U03"] = "1-mark recall of one limitation of a refined model; any answer from a fixed list, so a shadow would test a different fact"

# ---------- Q06 rod against smooth peg ----------
Q06P = (("rod", (3, 4), F(12, 10), "ladder"), ("pole", (5, 12), F(14, 10), ""), ("plank", (8, 15), F(18, 10), ""))
def q06_vals(t, c):
    a, b = t; h = F(math.isqrt(a*a + b*b)); assert h*h == a*a + b*b
    sin, cos = F(a)/h, F(b)/h
    S = cos/c                                    # M(A): S*c*a = Mg*a*cos
    Fr = S*sin; R = 1 - S*cos; mu = Fr/R
    assert S*c == cos and Fr + 0 == S*sin and mu != F(8, 19) and 0 < mu < 1 and c < 2 and S != F(2, 5)
    return sin, cos, S, Fr, R, mu
def q06():
    out = []
    for obj, t, c, _ in Q06P:
        a, b = t; sin, cos, S, Fr, R, mu = q06_vals(t, c); h = math.isqrt(a*a + b*b)
        Sg = f"{coef(S)}Mg"; mu3 = f"{float(mu):.3g}"; assert abs(float(mu) - float(mu3)) < 0.005
        txt = (f"[Figure: a uniform {obj} AB leaning at angle θ to the horizontal ground, with end A on the ground and the {obj} touching a small fixed horizontal peg P at the point C, where C lies between A and B.]\n\n"
               f"A uniform {obj} AB has mass M and length 2a.\n\n• the {obj} has its end A on rough horizontal ground\n• the {obj} rests in equilibrium against a small smooth fixed horizontal peg P\n"
               f"• the point C on the {obj}, where AC = {dec(c)}a, is the point of contact between the {obj} and the peg\n• the {obj} is at an angle θ to the ground, where tan θ = {a}/{b}\n\n"
               f"The {obj} lies in a vertical plane perpendicular to the peg.\n\nThe magnitude of the normal reaction of the peg on the {obj} at C is S.\n\n(a) Show that S = {Sg}\n\n(3)\n\n"
               f"The coefficient of friction between the {obj} and the ground is μ.\n\nGiven that the {obj} is in limiting equilibrium,\n\n(b) find the value of μ.\n\n(6)")
        out.append(sh("new angle, contact point and context", txt, f"(a) S = {Sg} shown; (b) μ = {fs(mu)} = {mu3} (2 s.f. or better)",
          ms(("M1", f"(a) Take moments about A, with correct number of terms", "Condone sin/cos confusion and sign errors; allow a different letter for the angle"),
             ("A1", f"S × {dec(c)}a = Mg × a cos θ, with cos θ = {b}/{h} (cos θ may or may not be replaced)"),
             ("A1*", f"S = {Sg}", "Need to see cos θ = " + f"{b}/{h} used; A0 if S is missing"),
             ("M1", "(b) Resolve horizontally: correct number of terms, dimensionally correct"),
             ("A1", f"F = S sin θ (= {coef(Fr)}Mg)"),
             ("M1", "Resolve vertically: correct number of terms, dimensionally correct"),
             ("A1", f"R = Mg − S cos θ (= {coef(R)}Mg)"),
             ("dM1", "F = μR and two of their equations used to solve for μ", "Dependent on the previous two M marks"),
             ("A1", f"μ = {fs(Fr)}/{fs(R)} = {fs(mu)} = {mu3}...", f"Accept {mu3} or better, as Mg cancels")),
          [f"M(A): S × {dec(c)}a = Mg × a × ({b}/{h}), so S = {Sg}", f"→: F = S sin θ = {coef(S)}Mg × {a}/{h} = {coef(Fr)}Mg", f"↑: R = Mg − S cos θ = Mg − {coef(S)}Mg × {b}/{h} = {coef(R)}Mg", f"μ = F/R = {fs(mu)}"],
          ["Omitting the vertical component of S from the vertical equation", "Taking the weight to act at C, or taking moments with the wrong distance", "Using F = S cos θ for the horizontal equation", "Assuming R = Mg"], cw="Show that"))
    return out
U["Q06_U01"] = dict(type="mechanics (statics: rod against smooth peg, limiting friction)", method="Moments about A for S; resolve both ways; F = μR.", profile={"givens": "tan as ratio of integers, AC to 1 d.p. times a", "answer": "fraction S; fraction mu < 1"}, gen=q06, orig="S = 2/5 Mg; mu = 8/19")

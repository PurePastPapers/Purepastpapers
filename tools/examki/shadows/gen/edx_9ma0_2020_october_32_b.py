"""ExamKI shadows for EDX_9MA0_2020_OCTOBER_32, part b (Q04_U01 to Q05_U04). 3 shadows per unit. g = 9.8."""
from ek9 import *
import sympy as sp
U = {}
SKIP = {"Q05_U03": "1-mark recall: with air resistance the new value of U is always larger; identical answer in any setting",
        "Q05_U04": "1-mark generic model refinement (wind, spin, size/shape of ball): any shadow's answer would be identical"}
g = F(98, 10)

# Q04 ladder resting on a smooth rail: (sin alpha, ladder length /a, rail height /a, names A,B,C, object)
Q04P = ((F(3, 5), 10, 4, ("A", "B", "C"), "ladder"), (F(4, 5), 8, 3, ("P", "Q", "R"), "ladder"), (F(3, 5), 12, 6, ("D", "E", "G"), "plank"))
def q04_vals(s, L, H):
    c = sp.sqrt(1 - sp.Rational(s.numerator, s.denominator)**2); c = F(int(c.p), int(c.q))
    AC = H / s; assert AC < L
    N = F(L, 2) * c / AC          # N in units of Mg
    Fr = N * s; R = 1 - N * c; mu = Fr / R
    assert 0 < mu < 1 and R > 0 and N != F(9, 25) and mu != F(18, 49)
    return c, AC, N, Fr, R, mu
def fa(x):
    x = F(x)
    return f"{x.numerator}a" if x.denominator == 1 else f"{x.numerator}a/{x.denominator}"
def mg(x):
    x = F(x)
    return f"{x.numerator}Mg/{x.denominator}" if x.numerator != 1 else f"Mg/{x.denominator}"
def q04_stem(p, part_b):
    s, L, H, (A, B, C), ob = p; c = q04_vals(s, L, H)[0]
    t = (f"[Figure 1: a uniform {ob} {A}{B} leans against a horizontal rail at {C}, with end {A} on horizontal ground and the {ob} making an angle α with the ground. {A}{B} = {L}a and the vertical height of {C} above the ground is {H}a. The vertical plane containing {A}{B} is perpendicular to the rail.]\n\n"
         f"A {ob} {A}{B} has mass M and length {L}a.\n\nThe end {A} of the {ob} is on rough horizontal ground.\n\nThe {ob} rests against a fixed smooth horizontal rail at the point {C}.\n\n"
         f"The point {C} is at a vertical height {H}a above the ground.\n\nThe vertical plane containing {A}{B} is perpendicular to the rail.\n\nThe {ob} is inclined to the horizontal at an angle α, where sin α = {fs(s)}, as shown in Figure 1.\n\n"
         f"The coefficient of friction between the {ob} and the ground is μ.\n\nThe {ob} rests in limiting equilibrium.\n\nThe {ob} is modelled as a uniform rod.\n\nUsing the model,\n\n")
    return t
def q04a():
    out = []
    for p in Q04P:
        s, L, H, (A, B, C), ob = p; c, AC, N, Fr, R, mu = q04_vals(s, L, H)
        out.append(sh("new angle, length and rail height", q04_stem(p, False) + f"(a) show that the magnitude of the force exerted on the {ob} by the rail at {C} is {mg(N)}\n\n(3)", f"{mg(N)}",
          ms(("M1", f"Take moments about {A}: equation in N and Mg only, using the perpendicular distance, eg {A}{C} = {H}a ÷ sin α = {fa(AC)}", "M0 if no a in the equation; M0 for 5a sin α-type distances or anything using tan α"),
             ("A1", f"N × ({H}a ÷ sin α) = Mg × {fs(F(L, 2))}a × cos α", "Trig need not be substituted"),
             ("A1*", f"N = {mg(N)} correctly obtained")),
          [f"M({A}): N × ({H}a ÷ sin α) = Mg × {fs(F(L, 2))}a × cos α", f"{A}{C} = {H}a ÷ sin α = {H}a ÷ {fs(s)} = {fa(AC)}, and cos α = {fs(c)}", f"N = Mg × ({fs(F(L, 2))}a × {fs(c)}) ÷ ({fa(AC)}) = {mg(N)}"],
          ["Using the length of the ladder instead of the distance AC for the moment of N", "Taking the weight to act at the top or using the wrong perpendicular distance", "Taking the rail force as vertical or horizontal instead of perpendicular to the ladder"], cw="Show that"))
    return out
def q04b():
    out = []
    for p in Q04P:
        s, L, H, (A, B, C), ob = p; c, AC, N, Fr, R, mu = q04_vals(s, L, H); m3 = sf(float(mu), 3)
        txt = (q04_stem(p, True) + f"It has been shown that the magnitude of the force exerted on the {ob} by the rail at {C} is {mg(N)}\n\n(b) Hence, or otherwise, find the value of μ.\n\n(7)")
        out.append(sh("new angle, length and rail height", txt.replace("(3)\n\n(b)", "(3)\n\n(b)"), f"μ = {fs(mu)} (= {m3})",
          ms(("M1", "(b) Resolve horizontally: equation in F and N (3 terms or fewer), condone sin/cos confusion"), ("A1", f"F = {mg(N)} × sin α = {mg(Fr)}", "N must be substituted; trig need not be"),
             ("M1", "Resolve vertically: equation in R, N and Mg"), ("A1", f"R + {mg(N)} × cos α = Mg, so R = {mg(R)}", "Any two independent equations (resolving or moments) earn the first four marks"),
             ("M1", f"F = μR used with their F and R; M0 if F = μ × {mg(N)}"), ("M1", "Eliminate R and F and solve for μ (needs all three previous M marks)"), ("A1", f"μ = {fs(mu)} (awrt {sf(float(mu), 2)})", "Accept 2 s.f. or better")),
          [f"(→) F = N sin α = {mg(Fr)}", f"(↑) R + N cos α = Mg, so R = {mg(R)}", f"Limiting: F = μR, μ = {fs(Fr)} ÷ {fs(R)} = {fs(mu)} = {m3}"],
          [f"Using F = μN with the rail force N = {mg(N)} instead of the ground reaction R", "Drawing the rail force vertical, or friction pointing the wrong way", "Leaving the rail force out of the vertical equation, giving R = Mg", "Forgetting that N acts perpendicular to the ladder"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="mechanics (statics: moments, ladder on a smooth rail)", method="Moments about the foot using the perpendicular distance to the rail contact.", profile={"givens": "integer lengths, 3-4-5 triangle trig", "answer": "fraction of Mg"}, gen=q04a, orig="9Mg/25")
U["Q04_U02"] = dict(type="mechanics (statics: limiting friction, ladder)", method="Resolve horizontally and vertically with the rail force; F = μR.", profile={"givens": "integer lengths", "answer": "fraction below 1, also given to 2 s.f."}, gen=q04b, orig="18/49 = 0.37")

# Q05 ball projected at 45 degrees from the top of a cliff, lands on the ground at horizontal distance X
Q05P = (("A small ball", "projected", "quarry wall", 21, 60, 20), ("A stone", "thrown", "tower", 14, 30, 15), ("A small rock", "launched", "cliff", 35, 150, 30))
def q05_vals(U_, X, D):
    # -D = X - g X^2 / (U^2 cos^2 45 * 2)  with cos^2 45 = 1/2  ->  U^2 = gX^2/(X + D)
    U2 = g * X * X / (X + D); assert U2 == U_ * U_ and U_ != 28
    h = U_ * U_ / 2 / (2 * g); Hh = D + h; assert Hh != 45
    t2 = F(X * X * 2) / U2
    return U2, h, Hh
def q05_stem(obj, verb, gr, U_, X, D, known_U):
    n = obj.split()[-1]
    return (f"[Figure 2: the path of the {n} from the point O at the top of a vertical {gr}, down to the point A on horizontal ground. O is {D} m vertically above the point N on the ground and AN = {X} m. The {n} leaves O at 45° above the horizontal with speed " + ("U m s⁻¹" if not known_U else f"{U_} m s⁻¹") + "]\n\n"
            f"{obj} is {verb} with speed " + ("U m s⁻¹" if not known_U else f"{U_} m s⁻¹") + f" from a point O at the top of a vertical {gr}.\n\nThe point O is {D} m vertically above the point N which is on horizontal ground.\n\n"
            f"The {n} is {verb} at an angle of 45° above the horizontal.\n\nThe {n} hits the ground at a point A, where AN = {X} m, as shown in Figure 2.\n\nThe motion of the {n} is modelled as that of a particle moving freely under gravity.\n\nUsing this initial model,\n\n")
def q05a():
    out = []
    for obj, verb, gr, U_, X, D in Q05P:
        U2, h, Hh = q05_vals(U_, X, D); n = obj.split()[-1]
        out.append(sh("new speed, cliff height and distance", q05_stem(obj, verb, gr, U_, X, D, False) + f"(a) show that U = {U_}\n\n(6)", f"U = {U_}",
          ms(("M1", "Horizontal motion: complete method to give an equation in U and t only, condone sin/cos confusion"), ("A1", f"U cos 45° × t = {X}"),
             ("M1", "Vertical motion: complete method to give an equation in U and t only, condone sign errors"), ("A1", f"U sin 45° × t − ½gt² = −{D}", "g need not be substituted"),
             ("M1", "Eliminate t and solve for U"), ("A1*", f"U = {U_} (exact; no wrong working or premature approximation, eg g = 9.81)", f"eg {D} = ... gives U² = {dec(U2)} = {U_}²")),
          [f"Horizontal: U cos 45° × t = {X}, so t = {X}√2/U", f"Vertical: −{D} = U sin 45° × t − 4.9t²", f"−{D} = {X} − 9.8 × {X}²/U² (cos 45° = sin 45°)", f"U² = 9.8 × {X*X}/{X + D} = {dec(U2)}, U = {U_}"],
          ["Using the cliff height as a positive displacement", "Using sin and cos the wrong way round (harmless at 45° but not in general)", "Using g = 9.81 and not getting the exact printed value"], cw="Show that"))
    return out
def q05b():
    out = []
    for obj, verb, gr, U_, X, D in Q05P:
        U2, h, Hh = q05_vals(U_, X, D); n = obj.split()[-1]
        out.append(sh("new speed, cliff height and distance", q05_stem(obj, verb, gr, U_, X, D, True) + f"It has been shown that U = {U_}\n\n(b) find the greatest height of the {n} above the horizontal ground NA.\n\n(3)", f"{dec(Hh)} m",
          ms(("M1", "Vertical motion for the greatest height h above O: equation in h only (allow if U is not substituted), condone sin/cos confusion and sign errors"), ("A1", f"0 = ({U_} sin 45°)² − 2gh", "A0 if U is used instead of the given value"), ("A1", f"Greatest height = {dec(Hh)} m ({dec(h)} + {D})", "cao")),
          [f"0 = ({U_} sin 45°)² − 2 × 9.8 × h, so h = {dec(U2/2)}/19.6 = {dec(h)}", f"Height above the ground = {dec(h)} + {D} = {dec(Hh)}"],
          [f"Giving only the height above O, {dec(h)} m", "Using the full speed instead of its vertical component", "Using the horizontal distance instead of the cliff height for the extra height"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="mechanics (projectiles: speed from landing point)", method="Horizontal and vertical motion; eliminate t.", profile={"givens": "integers, 45°", "answer": "integer speed"}, gen=q05a, orig="U = 28")
U["Q05_U02"] = dict(type="mechanics (projectiles: greatest height)", method="v² = u² − 2gh with vertical component; add the cliff height.", profile={"answer": "decimal height, 2 d.p. exact"}, gen=q05b, orig="45")

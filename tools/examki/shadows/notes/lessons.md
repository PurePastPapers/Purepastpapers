# ExamKI shadow questions: lessons list

Every problem found while making or checking shadows, so later runs avoid it. Newest last.

## Pilot, 12 Dec (AQA GCSE Maths 2H June 2025, AQA GCSE Physics 1H June 2025)

1. **Where the images are.** Question and scheme crops are not in `assets/`. They are base64 WebP inside `data/<pack>-assets/<paper_id>.json` (e.g. `data/aqagcsemaths-assets/AQA_8300_2025_JUNE_2H.json`). Decode, then convert to PNG to view.
2. **Examiner reports.** `data/reports/<pack>/<paper>.json` holds only headings and a `source_url`; fetch that PDF and `pdftotext` it to find the common errors to keep as traps.
3. **Exact arithmetic.** A float percentage gave 7.000000000000001 and failed an equality check. Use `fractions.Fraction` for every exact answer.
4. **SymPy coefficients.** `expr.coeff(x)` returns 0 on an unexpanded product like `a*(8*x+3)`; call `sp.expand` first.
5. **Mark scheme rows.** Keep SC marks as their own row, not inside the A1 accept list, or the scheme reads as if SC belongs to A1 (found by the blind checker).
6. **Two-way answers** (who is quicker, which is bigger): flip which option wins in the shadow, otherwise the answer can still be remembered.
7. **Graph reading tolerance.** When the read-off value moves, move the scheme's tolerance band with it and keep the original's width.
8. **Diagram coordinates.** Compute figure coordinates from the stated lengths and angles so the drawing is consistent, even when captioned "Not drawn accurately".

## William's rulings on the first pilot (12 Dec, 23:23)

9. **No shadows for 6-mark practical plans** (e.g. AQA Physics Q02.2). Mark them skipped.
10. **Keeping a fixed constant** (e.g. water's 4200 J/kg °C) and changing only the measured value is enough change for a practical shadow.
11. **Two-way answers:** always flip which option wins (confirmed).
12. **Next after the pilots:** Edexcel GCSE and A-level Maths. Do not start the full set until William says he has the usage.

## Edexcel Maths pilot, 12 Dec

13. **Edexcel mark codes.** GCSE 1MA1 uses P (process) and C (communication) marks as well as M/A/B; A-level uses dM/ddM and A1* for given answers. Copy the board's codes, not the generic M1/A1/B1 from the brief.
14. **Pearson examiner reports** are at `qualifications.pearson.com` (the `source_url` in `data/reports/...`) and download without trouble.
15. **Same number of solutions in trig equations.** A first attempt at the 9MA0 Q14 shadow gave 2 solutions in range instead of the original's 3. Check the count in code before writing the question.
16. **Proof questions:** C1 / A1* wording must accept every valid starting form (e.g. 2n − 1, 2n + 1 gives 8n, not 8n + 8), as the blind checker found.
17. **Approved examples (William, 12 Dec 23:31):** both pilots were approved. Copies are in `approved-examples/`; read the ones for the same board and question type before making new shadows, and match them.

## Full June 2025 run, 13 Dec (Edexcel 1MA1 1H/2H/3H, 9MA0 P1/P2/P31/P32)

18. **build.py overwrites the out file.** After any rebuild, run `merge_blind.py` again or the blind-check results are lost.
19. **Bracket inline fractions and numerators.** "4 − x²/(4 + x²)²" was read as 4 − (x²/…) by the blind checker; write "(4 − x²)/(4 + x²)²". Same for long denominators (use [ ]).
20. **"Show the error" questions** must actually contain the wrong line in the stem, consistent with the scheme.
21. **Equality checks in code:** compare with `Fraction`, never floats, and never sympy floats against Fractions.
22. **3 s.f. with trailing zeros:** use `f"{v:#.3g}"` (0.390, 0.0110), not `:.3g`, which drops the zero and changes the stated accuracy.
23. **Headline answers from unrounded values.** When an earlier part gives a rounded value, compute the final answer from the exact value and accept the range from both.
24. **Statistics context must be realistic.** A quoted r and p-value must agree for the sample size (r = 0.412 over 184 days gives p far below 0.003); check with t = r√(n − 2)/√(1 − r²).
25. **Every shadow answer must differ from the original, including 1-mark interpretation parts.** Where the original's answer is fixed by the topic (e.g. "it decelerates"), change the setting so the correct description changes (smooth plane, slope).
26. **Large data set recall** (e.g. which variable has "tr" entries) is skipped like science recall: changing it tests a different fact.
27. **Blind checker hygiene:** tell the checker to write answers.json once, before opening schemes, and never edit it afterwards. Never write a marking file on the checker's behalf; if its write fails, rerun the check.

## Independent QA of the June 2025 set, 13 Dec (thread "Quality check maths shadow questions")

Verdict: approved after fixes. All 7 generators re-run cleanly and reproduce the out files; every answer is computed in code; ~25 units across all 7 papers were checked by hand against the original question and scheme. Problems found (13 shadows fixed, plus formatting in 2 units):

28. **Rounding degree is part of the number profile.** 3H Q05 rounds to 1 d.p.; two shadows used "2 decimal places" and "the nearest 10". Keep the same rounding instruction in the givens, not just in the answer.
29. **Don't introduce a sign the original doesn't have.** 3H Q11 S2 had answer −4 for an original answer of 2. A variation label like "(negative answer)" is a red flag: only do it if the original has a negative at that point.
30. **Count solutions in every shadow, not just S1** (lesson 15 again). 9MA0 P1 Q14 S3 had 2 solutions (0°, 81.8°) against the original's 3. Put an assert on the number of solutions in range inside each generator loop.
31. **Same inequality direction.** 9MA0 P2 Q12(b) S3 used a decreasing g, flipping gf(x) ≥ … to ≤. The brief says a range keeps the same signs.
32. **Keep the sign pattern of key features.** 3H Q22 S2 had a negative tangent gradient and all-positive coordinates; the original has a positive gradient and a negative coordinate. Assert the signs.
33. **Check the printed answer still has the original's decimal places.** 2H Q11(b) S2 came out 0.3 (really 0.30) against 0.29. Choose givens so the answer doesn't end in 0.
34. **No hints that give the reasoning away.** 9MA0 P32 Q02(b) S2 said "(so μ < tan 30°)" in the stem, which is the point the student has to realise.
35. **Never show SymPy syntax to students.** 1H Q10 and Q17 had `8*n`, `4*n**2` in answers and schemes. `build.py` now runs `tidy()` on every student-facing field (also turns ASCII hyphens into minus signs); still write coefficients as (2/5)x, not 2/5x.
36. **a/an** when a context noun is inserted ("a exam", "a audition" in 2H Q11).
37. **build.py now keeps blind results** for shadows whose text and answer did not change, and prints the ids that did change. Every id it prints needs a new blind solve before handover (replaces the merge step in lesson 18 for rebuilds).
38. **Scope:** the June 2025 pack also has Foundation papers 1F/2F/3F, which were not shadowed. Check with William whether Foundation is wanted before doing other years.
39. **Alternative partial marks need a bracket.** Write the fall-back marks as "(B1", "(B2", "(M1", "(C1" as the board does. Writing "B1" makes the scheme total more than the question's marks (found in 10 units, 14 Dec). Check: sum of unbracketed, non-SC marks = question marks.
40. **When a claim is varied by swapping words, check it is still wrong.** Nov 2024 1H Q11(a) S2 swapped sum/product and made Ana accidentally right.
41. **Non-calculator exact-angle questions** (30/45/60) cannot have 3 different new answers when the original is one of them. Make 2 shadows and say so in the profile rather than repeat an answer.
42. **Use the real minus sign** in standard form and powers (10^−13, k^−8), not a hyphen, in question text as well as answers.
43. **The blind checker drops marks when its working is thin** (algebraic probability, bounds, "no working = 0" questions). Check the answers agree before treating a low score as a fault.
44. **Read figures, not just squeezed PDF text.** pdftotext drops roots, fraction bars and superscripts (√(2e/f) came out as "2e f"; 18x⁴ as "18x4"). Look at the crop image for any formula, and map every sympy power (including **4) to a superscript.
45. **Describe diagrams fully in the stem** (which sides are parallel, where points sit, what the axes show, bar heights in squares when there is no scale). The blind checker cannot see figures, and neither can a student on a text-only card.
46. **Keep figures inside their grid** and keep every plotted value on the axis range given.
47. **Flip claims and choices** ("Is Sam correct?", "Which shop is cheaper?") so the shadow's verdict differs from the original.
48. **Bracket nested division** (a ÷ (b × c)) and never run `.replace(",", " ")` over a whole stem to space thousands: format only the number, or real commas vanish.
49. **Context words must match what is asked** (scores vs times, "the lake" after "a lake"); re-read each stem as a student would.
50. **3 s.f. accept ranges** must contain the 3 s.f. answer itself: centre them on the rounded value, not on the unrounded one.
51. **Fraction tidy-up can break surd denominators** (9MA0 2018-2020): a regex that turns "7/2x" into "(7/2)x" also turns "c/2√5" into "(c/2)√5". Always write a surd denominator in brackets, c/(2√5).
52. **Asset crops are dicts** ({"sha256", "base64"}) in data/maths-assets/<paper>.json; several 2019 Paper 31/32 question PDFs are scanned with no text, so read the crop images.
53. **Box-plot shadows:** any changed or extra data value must sit where the question says (inside the whiskers, or beyond the 1.5 × IQR fence for an outlier). Check it in code.
54. **Mark schemes that use a rounded intermediate** (k to 3 d.p., n to 3 s.f., an angle given to 3 s.f.) must also accept the answer from the unrounded value, and vice versa.
55. **"Show that" with a fixed result** (dr/dt = −k/r², proof of a standard identity) cannot be shadowed by changing numbers: change the shape or quantity (surface area, a cube) so the result differs, or skip it.
56. **Time-of-day answers:** keep the decimal minute away from .5, and follow the original scheme on which minute is accepted.
57. **scipy is not installed**; use math.erf for Φ and bisection for its inverse, rounded to the 4 d.p. table values the scheme quotes.
58. **Inequality direction can flip** when a coefficient changes sign (dividing by a negative); keep the original's sign pattern and check the direction in code (2022 P1 Q07).
59. **Surd answers keep their form:** if the original simplifies (2√5, 2√6), the shadow must simplify too (k√m); if it does not (√58), neither should the shadow. Assert it with sympy (is_Mul).
60. **Answers that equal the original by symmetry** (eg a quadratic model's height at t = 2T₀ equals the start height) must still differ: change the start value.
61. **Keep a shadow's context consistent across its parts** (eg one histogram for (a) and (b)) and realistic (no "1/6 of eggs cracked").
62. **pdftotext loses symbols** (√, fractions, ½ in derivatives): rebuild each question from the mark scheme before writing its generator (2023 P1 Q04 was f′(x) = 2x + ½cos x).

## Lessons from the 2020-2024 and specimen batch (22 papers, Dec 2026)

Found by blind checks and the separate quality-check thread; each was passed to every generator as it was found.

63. **Every number in a scheme comes from code**, never typed by hand; assert every intermediate value quoted, not just the answer.
64. **Pupils see text and the drawn figure only.** No scheme mark may need a drawing a text answer cannot show; give curves as data and accept tangent/chord estimates. Don't hand over a step the original makes the pupil do (a tangent's two points).
65. **Accuracy ranges** run from the unrounded value truncated to one more d.p. up to the rounded answer (as Pearson does). Assert lo < hi and that the unrounded value is inside; never "x to x"; cover every root of a multi-root answer.
66. **Flipped verdicts keep the trap** (the person still quotes a number without the right method); bounds keep a 1 s.f. agreement trap if the original has one; a median class must not sit on a class boundary.
67. **Keep the method and the hard step**: same sign pattern, same consecutive terms, same fractional power; scheme alternatives must still work for the new numbers.
68. **No near copies**: no shadow is the original (or another shadow) with signs flipped or roots negated, no shared root or answer with the original, every name, object and sentence changed.
69. **Typesetting**: a/an checked by code; no long decimals (4-5 s.f. then "..."); decimals not fractions for measurements; explicit × in substitutions; no trailing "217."; bracket (3x)², (−8)², (3√2)², (9/2)x²; no coefficient 1; no "t + −2"; no ASCII hyphen in powers.
70. **Real facts and real scale**: real densities, sports records, tides in hours; contexts that make sense; define every variable; one story, one noun and one setting per shadow index across all its parts; the story matches the model's start value.
71. **Never present invented numbers as the large data set**: no real station names or dates on made-up data ("Some weather data for a weather station..."); LDS-recall units stay skipped.
72. **Check statistics against the printed data**, after any reordering; never shuffle after computing a check value.
73. **Later parts say "It has been shown that ..."**, not "(a) show that"; whenever f or g changes, recompute every composition from scratch.
74. **Read every stem aloud once**: template capitals, pronouns, double spaces, leftovers from the original (stone vs pebble) in captions and figure specs.
75. **Diagrams are part of finishing a paper**: one figure module per paper (or part paper), values read from each shadow's own text or `figures` and asserted; never draw what the pupil must draw or find; tables already printed from the text go in `NO_FIGURE` with a reason. Blind-check files (`*.blind-*.json`) sit beside the shadows and are skipped by the publish scripts.
76. **Scatter data have no repeated points**: every point must show as its own cross, so a pupil counting crosses finds the stated n.
77. **Figure marks mean something**: a midpoint is one small tick across its side; ticks on every half-side say all the halves are equal. Units in figures are upright (`$U$ m s$^{-1}$`).

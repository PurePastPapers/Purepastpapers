# ExamKI shadow questions: June 2025 Edexcel maths (full set)

Made 13 Dec following `../examki-shadow-question-brief.md` and the approved examples in `../approved-examples/`. 3 shadows per question unit.

| Paper | Units | Shadows | Skipped | Blind check (marks) |
|---|---|---|---|---|
| GCSE 1MA1 Jun 2025 Paper 1H | 28 | 81 | 1 (1-mark recall) | 237/237 |
| GCSE 1MA1 Jun 2025 Paper 2H | 30 | 90 | 0 | 240/240 |
| GCSE 1MA1 Jun 2025 Paper 3H | 28 | 84 | 0 | 237/240 |
| A-level 9MA0 Jun 2025 Paper 1 | 24 | 72 | 0 | 294/300 |
| A-level 9MA0 Jun 2025 Paper 2 | 24 | 72 | 0 | 287/300 |
| A-level 9MA0 Jun 2025 Paper 31 (Statistics) | 13 | 36 | 1 (large data set recall) | 147/147 |
| A-level 9MA0 Jun 2025 Paper 32 (Mechanics) | 16 | 48 | 0 | 150/150 |
| **Total** | **163** | **483** | **2** | |

All marks lost in the blind checks were traced: either the checker's own slip (units, not naming a theorem) or a wording problem that was then fixed (noted in each shadow's `verification.notes`).

## Files
- `out/<paper>.json`: the shadows, one entry per original question unit, with mark scheme, method steps, common errors (examiner-report traps), figures and verification block.
- `out/<paper>.blind-answers.json` / `.blind-marking.json`: the separate blind checker's solutions (made before it saw the schemes) and its marking.
- `sample-for-review.md`: stratified human-review sample, about 1 in 10 (48 shadows across all 7 papers).
- `gen/`: the generator code for each paper (every answer is recomputed in code; `python3 build.py <module> <pack/paper_id>`).
- `../lessons.md`: lessons 18–27 were added from this run.

S1 for 9MA0 P1 Q04/Q11/Q13/Q14, P31 Q03(b) and P32 Q03(b)(c) is the approved pilot shadow.

## QA, 13 Dec (separate thread)
Approved after fixes. Scripted checks over all 483 shadows plus a hand check of ~25 units against the original papers. 13 shadows were changed (rounding degree, sign, solution count, inequality direction, 2 d.p. answer, a hint in the stem, grammar) and re-solved; SymPy formatting removed from 1H Q10/Q17. Each changed shadow says why in `verification.notes`. Details: lessons 28–38 in `../lessons.md`. The 3H Q20 3/4 blind scores are the checker not naming a circle theorem; the shadows are fine.

## 1MA1 Higher 2023-2024 (14 Dec)
Done: June 2024 1H/2H/3H, Nov 2024 1H/2H/3H, June 2023 1H (629 shadows, all blind-checked, all answers agree). Details, quality check and what is left: progress-1ma1-2023-2024.md. Review sample: sample-for-review-1ma1-2023-2024.md. Stopped on William's instruction; June 2023 2H/3H and Nov 2023 not started.

## 1MA1 Higher 2019-2022 (14 Dec)
Done: June 2019, Nov 2020, Nov 2021, June 2022 (1H/2H/3H each). 1,035 shadows, 23 units skipped (1-mark recall/explanations, numberless proofs, mismatched schemes; reasons in each generator SKIP dict), all blind-checked: 2776/2796 marks; every shortfall is the checker's own slip or thin working (noted in verification.notes). Stopped on William's instruction; Nov 2022 not started. Details: progress-1ma1-2019-2022.md.

| Paper | Units | Shadows | Skipped | Blind check (marks) |
|---|---|---|---|---|
| GCSE 1MA1 June 2019 Paper 1H | 32 | 96 | 0 | 240/240 |
| GCSE 1MA1 June 2019 Paper 2H | 29 | 87 | 2 | 228/234 |
| GCSE 1MA1 June 2019 Paper 3H | 29 | 87 | 0 | 234/240 |
| GCSE 1MA1 November 2020 Paper 1H | 29 | 87 | 1 | 237/237 |
| GCSE 1MA1 November 2020 Paper 2H | 29 | 87 | 2 | 234/234 |
| GCSE 1MA1 November 2020 Paper 3H | 31 | 93 | 2 | 234/234 |
| GCSE 1MA1 November 2021 Paper 1H | 27 | 81 | 2 | 234/234 |
| GCSE 1MA1 November 2021 Paper 2H | 33 | 99 | 1 | 237/237 |
| GCSE 1MA1 November 2021 Paper 3H | 25 | 75 | 6 | 211/213 |
| GCSE 1MA1 June 2022 Paper 1H | 29 | 87 | 1 | 237/237 |
| GCSE 1MA1 June 2022 Paper 2H | 28 | 84 | 3 | 231/231 |
| GCSE 1MA1 June 2022 Paper 3H | 24 | 72 | 3 | 219/225 |
| **Total** | **345** | **1035** | **23** | 2776/2796 |

## A-level 9MA0 2018-2020 (14 Dec)
Done: June 2018 Papers 1, 2, 3 (2018 Paper 3 is combined Statistics + Mechanics), June 2019 Papers 1, 2, 31, 32, October 2020 Papers 1 and 2. 579 shadows, 12 units skipped (large data set recall, 1-mark sampling recall, generic model refinements/limitations, bookwork proof, a "write down" step; reasons in each generator's SKIP dict). All blind-checked by a separate model: 2321/2333 marks. Every shortfall is a checker slip or a rounding/wording point that was fixed in the scheme (noted in `verification.notes`). Stopped on William's instruction (14 Dec); October 2020 Papers 31/32 and November 2021 not started. Generators use `gen/common1821.py` (extra helpers; common.py untouched). Review sample: `sample-for-review-9ma0-2018-2020.md` (58 shadows).

| Paper | Units | Shadows | Skipped | Blind check (marks) |
|---|---|---|---|---|
| A-level 9MA0 June 2018 Paper 1 | 25 | 75 | 0 | 299/300 |
| A-level 9MA0 June 2018 Paper 2 | 29 | 87 | 0 | 300/300 |
| A-level 9MA0 June 2018 Paper 3 (Stats + Mech) | 28 | 72 | 4 | 269/273 |
| A-level 9MA0 June 2019 Paper 1 | 20 | 60 | 0 | 297/300 |
| A-level 9MA0 June 2019 Paper 2 | 22 | 63 | 1 | 297/297 |
| A-level 9MA0 June 2019 Paper 31 (Statistics) | 16 | 42 | 2 | 141/141 |
| A-level 9MA0 June 2019 Paper 32 (Mechanics) | 13 | 30 | 3 | 138/138 |
| A-level 9MA0 October 2020 Paper 1 | 24 | 69 | 1 | 293/294 |
| A-level 9MA0 October 2020 Paper 2 | 28 | 81 | 1 | 287/288 |
| **Total** | **205** | **579** | **12** | 2321/2333 |


## A-level 9MA0 2022-2023 (thread "Make A-level maths shadows 2022 to 2024", 14 Dec)
Done: June 2022 Papers 1, 2, 31, 32 and June 2023 Papers 1, 31, 32. 456 shadows, 4 units skipped (large data set recall x2, bookwork proof, staircase drawing on a printed diagram). Stopped on William's instruction (14 Dec 08:25): June 2023 Paper 2, all of 2024 and the specimen papers NOT started. Generators: `gen/edx_9ma0_2022_june_*.py`, `gen/edx_9ma0_2023_june_*.py`, helpers `gen/ek9.py` (needs scipy). Log: `PROGRESS-9MA0-2022-2024.md`.
All blind-checked by a separate model (1448/1479 marks). Every shortfall is a checker slip or incomplete working (answers match), explained in `verification.notes`. QA pass (14 Dec): one shadow per unit of the 2023 papers reviewed against the brief (`out/QA-BRIEF-REVIEW-2023-14DEC.json`): 9 problems found and fixed (unrealistic context, surd type not matched, answer equal to the original, a rounding range, a wording slip); all 28 edited shadows re-solved blind, 82/82 (`out/QA-RECHECK-14DEC.*`).

| Paper | Units | Shadows | Skipped | Blind check (marks) |
|---|---|---|---|---|
| A-level 9MA0 June 2022 Paper 1 | 30 | 87 | 1 | 279/291 |
| A-level 9MA0 June 2022 Paper 2 | 24 | 72 | 0 | 300/300 |
| A-level 9MA0 June 2022 Paper 31 (Statistics) | 16 | 45 | 1 | 147/147 |
| A-level 9MA0 June 2022 Paper 32 (Mechanics) | 15 | 45 | 0 | 150/150 |
| A-level 9MA0 June 2023 Paper 1 | 34 | 99 | 1 | 282/297 |
| A-level 9MA0 June 2023 Paper 31 (Statistics) | 21 | 60 | 1 | 140/144 |
| A-level 9MA0 June 2023 Paper 32 (Mechanics) | 16 | 48 | 0 | 150/150 |
| **Total** | **156** | **456** | **4** | 1448/1479 |

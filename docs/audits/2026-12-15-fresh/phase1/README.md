# Phase 1 follow-up

This follow-up uses the 66 flagged IDs in [the original priority queue](../automation/priority.csv) on PR #646 at `35a9a275ee86adcd2eeb0d4a5a3255f2d159b255`. The [pinned sample](../sample/draw.json) and [full review ledger](../ledger.csv) retain their original scope. This round focuses on the flagged dimensions and the four requested bank families. The [launch log](launches.json) records model assignments.

## All 66 priority flags investigated

| Outcome | IDs |
| --- | ---: |
| Verified publisher URL replacement | 35 |
| Source access recovered on repeat checks | 4 |
| Marking crop repaired | 5 |
| Scheme flag cleared against the official document | 21 |
| Publisher tariff conflict with explicit notice | 1 |
| Total | 66 |

Seven corrected URLs cover 35 flagged IDs. A second Luna reviewer verified 131 exposed source references across the 39 document-access flags. The extended scan corrected four more URLs across three OCR Geography papers with 65 question IDs. [Per-ID results](priority-results.csv) · [Publisher evidence](document-access.json) · [Browser route evidence](source-link-browser-retests.json) · [Extended OCR scan](ocr-extension.jsonl)

Two Luna reviewers separately checked the 27 marking flags against official PDFs and decoded baseline crops. A third Luna reviewer adjudicated the two clipped AS Further Maths schemes and the documented specimen tariff conflict. The third reviewer also checked current source boundaries for all ten repaired marking items. [First review](scheme-review-a.jsonl) · [Second review](scheme-review-b.jsonl) · [Scheme retests](scheme-retests.jsonl)

Pearson’s 9FM0 specimen Paper 4F Q7(b–c) gives two and five marks on the question paper, then three and four in the scheme. Pearson’s 2023 correction note covers other questions. The displayed discrepancy and manual scoring caps follow the question paper.

The repaired AS Further Maths 8FM0/23 June 2018 Q3(b) now includes the later awards and notes on pages 7–8. Paper 8FM0/28 June 2022 Q1(b) now begins with its row-reduction B1 and excludes the preceding matrix. Edexcel 4PM1 June 2023 Paper 2 Q6(b) uses the correct rows from page 17 and excludes the next question on page 18. Two GCSE Physics 1PH0 June 2023 2F Q4(a) crops exclude the neighbouring answer. Three sibling AS Further Maths crops and one International GCSE Further Pure Maths shared scheme were also corrected. A separate recheck removed the trailing table heading below the five-mark rubric in 9MA0/01 June 2019 Q3, mark scheme page 9.

## Deeper bank screen

| Bank family | Packs | Scored IDs | Focus |
| --- | ---: | ---: | --- |
| OCR GCSE Geography A and B | 19 | 411 | Paper, booklet and scheme links and crop references |
| Eduqas GCSE Geography A and B | 21 | 573 | Resource folders and their display in practice and custom tests |
| Edexcel Maths 9MA0 and 8MA0 | 60 | 1,122 | Earlier results, context and marking rows |
| Edexcel Further Maths 9FM0 and 8FM0 | 152 | 2,763 | Earlier results, context and marking rows |
| Edexcel International GCSE Further Pure Maths 4PM1 | 42 | 1,096 | Earlier results, context and marking rows |

[The reusable structural check](scan-banks.py) scans all 5,965 IDs. It checks whether each catalogue reference and declared dependency resolves and whether the recorded question regions have usable bounds. It also identifies interleaved scheme candidates and insert references recorded at paper level only. Semantic checks use source pages and displayed assets.

- The Eduqas resource panel makes Resource Folders visible in individual practice, custom-test preview and the running test. It covers 294 parts with paper-level insert references across 12 question packs. The summer 2024 Geography A component 3 cover names the Resource Folder. Folder C111U30-1A contains the corresponding rainfall graph on page 2. Browser regressions cover all three learner views.
- Edexcel 4PM1 November 2021 Paper 2 Q9(d) needed the condition BD = 6 cm from official question paper page 26. The isolated part now prints that condition above the selected prompt. The qualification, mark cap and dependency edges are preserved. This item was found in a 14-item visual shortlist. A separate pass over the checksum-matched question papers found three additional omitted givens in Edexcel 9MA0. These include the initial and five-second values in the balloon question, a probability in the Venn diagram exercise, and the target number of car sales. [Source pages and IDs](restored-givens.json)
- For six previously disputed AQA Geography 7037/1 November 2021 parts and eight more with unverified reports, the marking panel links to the exact pages of AQA's tagged PDF. The eight prompts now use the official task wording, with neutral descriptions of the inline photos. Figure 5 includes its legend and a table of approximate locations and categories. The publisher PDF provides a text route for the scanned rubric. The official assessment inventory lists question papers, schemes and inserts for November 2021. An examiner report for that series remains unavailable in the inventory. [AQA assessment resources](https://www.aqa.org.uk/subjects/geography/a-level/geography-7037/assessment-resources)

The Biology timer fix is scoped to the wide timed scrolling view. Both Q8 parts in 9BN0/02 June 2017 are clear at 1366 px. The mixed Biology test at 820 px and touch pause/resume at 390 px still exercise their existing layouts.

The [learner flow records](learner-flow-replays.json) cover all four restored Maths conditions at desktop and iPad widths. The snapshot replay checked 267 changed IDs and 274 prior versions. Marks, dependencies, IDs and AI eligibility matched across 484 IDs in the 21 changed question packs.

Run the bank screen with `python3 -B docs/audits/2026-12-15-fresh/phase1/scan-banks.py` from the repository root. The [snapshot replay](replay-snapshots.mjs) compares repaired packs with the former PR head, checks the previously pinned prompt and scheme fingerprints, and verifies individual mark caps.


## Independent retests and checkpoint

The Maths and History retest covered all 31 previously repaired IDs and the four newly restored givens. It exercised Individual Questions, Build a Test, answering, marking and review at desktop width. The initial retest found the trailing 2019 Maths scheme heading and a second retest passed after repair. An October 2020 Maths scheme note ends mid-sentence in Pearson's source as well as the app. No missing continuation was inferred. [Maths and History retest records](maths-history-retests.jsonl)

The original sample manifest still hashes to `03607c850a6ac0599afbf64a4112752b86d7156d71742e14c5f781f1a8d204e7`. The 66 priority outcomes and supporting retests are separate from the 105 full pairs in the original ledger. The November 2021 AQA figure disclosures now show both the legend and the location examples. The browser regression opens and checks both by keyboard. Earlier source and rendering observations remain in the [AQA retest records](aqa-geography-retests.jsonl). The reporting and review ledger remains resumable from the same PR.

### Biology follow-up retest repairs

The fresh 9BN0 June 2022 Paper 3 Q6(c)(i) retest found unnecessary answer space and the dotted percentage line in the selected prompt on page 19. The replayable crop plan retains the exact original prompt and printed two-mark tariff, including their pixels. The adjoining graph still loads separately as unscored context. A fresh browser flow and both prior saved versions passed. [Answer-space crop plan](../../../../data/imports/biology/answer-space/june-2022-paper-3-q6ci.json)

The June 2018 9BN0/03 retest identified printed Examiner Tips displayed as comments on example responses. The extractor now uses the printed tip logo and source-box boundaries in the checksum-matched report to classify all 20 boxes in that edition. The page 25 tip also retains its last printed value. The change reaches 19 IDs, including six in the sample. [Examiner tip evidence](biology-tip-boxes.json)

A further Luna reviewer at max was launched during CI to recheck the Biology report and scheme repairs. This brings the Phase 1 count to nine Luna launches and two Terra launches.

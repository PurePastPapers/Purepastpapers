# A-level STEM bank audit and evidence repairs

## Qualification selection and runtime coverage

Baseline is `main` at `7ff3e9472fd7541f1a1dfb09c9aa87340fbfd9a4`, audited on 3 December 2026. The production subject, pack and examiner-report indexes matched that checkout byte for byte. One released question pack from each listed qualification also matched. The table uses the repository’s student Practice and examiner-report loaders and excludes AS. Paper records include official samples where shown, and AQA Physics Paper 3 common and option sections count as separate displayed components. Practice counts are scored parts before grouping. The feedback column counts parts with a matched examiner section, including a linked page or broader labelled scope when available. A paper PDF or a general examiner report by itself does not count as part feedback.

| Subject | Awarding body and code | June 2026 cohort | Listed components (samples) | Complete timed components | Practice parts (sample parts) | Parts with scoped feedback after repair |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mathematics | Edexcel 9MA0 | 79,068 | 35 (3) | 35 | 733 (75) | 733 |
| Mathematics | AQA 7357 | 15,743 | 24 | 24 | 959 | 953 |
| Further Mathematics | Edexcel 9FM0 | 14,294 | 80 (10) | 80 | 1,733 (203) | 1,363 |
| Further Mathematics | OCR B (MEI) H645 | 2,198 | 62 | 28 | 854 | 767 |
| Biology | AQA 7402 | 39,361 | 27 | 19 | 903 | 903 |
| Biology | OCR A H420 | 21,192 | 30 (3) | 14 | 688 | 621 (+3) |
| Chemistry | AQA 7405 | 29,125 | 27 | 27 | 1,314 | 1,284 |
| Chemistry | OCR A H432 | 25,359 | 30 (3) | 30 | 1,218 (124) | 1,023 |
| Physics | AQA 7408 | 22,804 | 72 | 72 | 1,744 | 1,543 |
| Physics | OCR A H556 | 13,895 | 30 (3) | 15 | 659 | 601 |
| Computer Science | OCR H446 | 13,974 | 12 (2) | 12 | 491 (81) | 345 |
| Computer Science | AQA 7517 | 5,357 | 12 | 9 | 408 | 300 |

The cohorts are June 2026 A-level results from [AQA](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf), [Cambridge OCR](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf) and [Pearson UK](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf). For board ranking, OCR has both Maths A and B (13,236), Further Maths A and B (4,049), Biology A and B (21,244), Chemistry A and B (27,152), and Physics A and B (14,206). The chosen OCR specification has the larger cohort within each selected combination. Edexcel Biology A 9BN0 and Physics 9PH0 remain reference implementations alongside the selected pairs.

## Repaired evidence

| Published part | Source check and result |
| --- | --- |
| AQA 7357 June 2025 Paper 1 Q9(b)(iii) | The formula stated in (b)(i) on question PDF page 8 now appears as unscored context. The linked (b)(ii) and (b)(iii) remain two marks each. The full original question remains separately available. |
| AQA 7408 June 2018 Paper 3 Astrophysics Q01.3 | Question PDF pages 2–3 show that the prompt explicitly uses the eyepiece calculated in Q01.2. Practice and Build a Test offer 01.2 then 01.3 for six marks. Q01.1 remains independent. The source stem is shared once. |
| AQA 7405 June 2019 Paper 2 Q02.3 | Page 13 holds the one-mark row in full. The page 14 yield calculation belongs to Q02.4. |
| AQA 7405 November 2020 Paper 2 Q02.3 | Page 14 holds the three-mark row, both product diagrams and the guidance. Page 15 begins Q02.4. The publisher’s scheme uses the June 2020 running header. |
| AQA 7405 June 2023 Paper 3 Q01.3 | Page 12 holds the four-mark row and all alternatives. Page 13 starts Q01.4. |
| AQA 7402 June 2025 Paper 3 Q01.2 | Question PDF pages 4–5 contain the experiment, graph, baseline and arithmetic direction. Q01.2 is an independent two-mark part. Q01.1 asks for a description of binary fission. |
| OCR H645 June 2025 Y436 | Attached the original blank axes to Q1(a)(i), Q1(f), Q3(a)(iii) and Q3(b) from the checksum-pinned printed answer booklet, physical pages 2, 6 and 12. The question tariff is unchanged. The official booklet PDF remains available on the paper page. |
| OCR H645 examiner reports | Added stable section IDs to all 24 2023–2025 page-only reports that lacked them, in both the importer output and public bundles. Distinct matched comments now render once each in linked cards. Y436 has no examiner report in these series’ publisher listings. |
| OCR H420 Autumn 2020 Paper 2 | Matched published comments to Q4 (PDF page 4), Q17(b)(ii) (page 5) and Q22(c)(ii) (pages 10–11). The general report remains at page 3. Q22(c)(i) has no verified direct section. |

The sampled visual comparison checked each Chemistry row against its original scheme, the isolated Maths formula against the printed formula, the Biology two-page graph and continuation against the original booklet, and the three MEI axes for Q1(a)(i) against the answer booklet. Question IDs, scored-part tariffs, paper choice rules and the set of admitted papers remain stable. The independent Biology card increases the count of selectable entries by one and the Physics dependency reduces it by one.

## Archive and media gaps

- OCR H420 offers 14 complete timed papers across 27 released papers and three specimen downloads. The June 2017 Paper 1, Autumn 2020 Paper 2 and June 2025 Paper 1 contain 1, 4 and 50 eligible parts respectively. The other ten 2017–2020 papers and the specimens remain downloads. The publisher removed the stimulus for June 2025 Paper 1 Q9. The 2020 Paper 2 report repair applies to its four active cards.
- OCR H556 offers 15 complete timed papers across 27 released papers and three specimens. The only scored older archive is June 2018 Paper 2, with two verified marks. The other eleven 2017–2020 papers and three specimens remain downloads pending unit-aligned review.
- OCR H645 offers 28 complete timed components. Its 34 older catalogue components have publisher download links and require question-level review. The source inventory records nine sample components outside the published catalogue. The Autumn 2020 inventory has no recorded Y436 component. Source catalogue coverage is 62 dated components and nine samples.
- AQA 7402 lists all 27 dated components. Eight remain partial due to removed publisher media or excluded parts: 2020 Paper 1 and 3, 2021 Paper 1, 2022 Paper 1 and 3, 2024 Paper 1 and 3, and 2025 Paper 1.
- AQA 7517 exposes nine timed papers from 12 publicly inventoried 2020–2025 components. Paper 1 in 2023, 2024 and 2025 contains 50/100, 54/100 and 58/100 available marks respectively. Official language-specific starter resources are missing for the other parts. June 2017–2019 full papers are outside the verified source inventory. AQA 7517 and OCR H446 assessed programming projects are non-paper work.
- OCR H446 has ten verified dated booklets for 2021–2025 and two official samples. June 2017–2019 and November 2020 are outside the verified public inventory. The registered A-level archive and this audit exclude separately identified H046 AS.
- No restricted 2026 question papers were added. Physics option reports and historical source links have separate availability from examination booklets. The table counts available matches and does not claim exhaustive examiner comment for every card.

## Verification and integration

`node --test tests/stem-evidence-repairs.test.mjs` exercises the relevant runtime grouping and report matching, scope and asset integrity. `npm run validate` returned zero errors and 98 existing partial-content warnings. With the site running locally, `node tools/browser-stem-evidence-repairs.cjs` checks the Individual Questions formula, standalone Biology card, Chemistry scheme and OCR report pages. It completes a Physics Build a Test, self-marks the linked parts and verifies a saved 5/6 review. It opens the Y436 paper, checks the official answer-booklet link and checks that the axes render in the session.

The source-pack and pixel audit passed seven complete repaired booklets, covering 255 scored units. The strict catalogue equality check on OCR H420 Autumn 2020 Paper 2 flags the additional pre-existing, unreferenced review crops. All four active OCR Biology prompt and scheme crops passed separate source-pixel comparison against the checksum-pinned PDFs.

The existing entry in `data/reports/index.json` for `OCR_H420_2020_NOVEMBER_02` needs its `sections` value changed from `0` to `3` in integration. The path remains `ocrbiology/OCR_H420_2020_NOVEMBER_02.json`. The loader already opens the same report path and the browser smoke above succeeds with the existing index. The offline report audit checks the section count and requires the index update. The subject catalogue and question pack index require no entries.

For saved pre-repair question-set selections, integration can add this retired group entry at the existing `retiredGroups` map in `js/engine/linked-parts.js`:

```js
['LINKED_AQA_7402_2025_JUNE_03_Q01_1', [
  'AQA_7402_2025_JUNE_03_Q01_1',
  'AQA_7402_2025_JUNE_03_Q01_2',
]],
```

OCR MEI data has section IDs now. A shared defensive refinement for older id-less report formats is to use the section object as a fallback map key inside `groupSections` in `js/engine/examiner-report.js`. A regression should include two different id-less direct scopes and one genuine shared scope. It should assert that the second direct section remains visible and that only repeat appearances of the same section get a cross-reference.

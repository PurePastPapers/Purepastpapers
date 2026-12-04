# AQA GCSE Combined Science Trilogy June 2025 pilot

The pilot preserves the 8464 double-award qualification, its Chemistry, Biology and Physics paper scopes and the standard Foundation and Higher forms for June 2025. The separate AQA Synergy 8465 specification assesses different paper and topic scopes. AQA recorded 383,446 Trilogy entries and 5,619 Synergy entries in June 2025. [Trilogy specification](https://www.aqa.org.uk/subjects/science/gcse/science-8464/specification/specification-at-a-glance) · [Synergy specification](https://www.aqa.org.uk/subjects/science/gcse/science-8465/specification/specification-at-a-glance) · [AQA entries](https://www.aqa.org.uk/files/e2f8f88f-b232-4b35-b91a-daa0ef573b49/52656e2c438aedaf39a7059ee62c3b16f51ee0f6.pdf#page=5)

Pearson Edexcel 1SC0 remains the separate control. Its own paper codes put the number ahead of the discipline, its papers have 60 marks each and its topic divisions and inserts follow the Pearson specification. AQA 8464 papers have 70 marks each and an allowed time of 75 minutes. [Pearson 1SC0 specification](https://qualifications.pearson.com/content/dam/pdf/GCSE/Science/2016/Specification/gcse-combinedscience-spec.pdf#page=8)

## Verified scope

| Forms | Candidate parts | Available marks |
| --- | ---: | ---: |
| B1F / B1H | 31 / 19 | 57 / 41 |
| B2F / B2H | 23 / 24 | 42 / 59 |
| C1F / C1H | 46 / 36 | 70 / 70 |
| C2F / C2H | 39 / 36 | 70 / 70 |
| P1F / P1H | 37 / 28 | 70 / 70 |
| P2F / P2H | 37 / 21 | 61 / 61 |

All 432 printed parts across the 12 standard forms reconcile to 840 original marks. The candidate contains 377 parts and 741 marks. Fifty-five parts are held across eight parent questions to keep credited images and related full context out of the pilot. The PDF copies remain with AQA, and each paper retains its official question paper, mark scheme and report links. Chemistry and Physics also link the exact standard insert from the public catalogue. Each held label and its reason is recorded in `data/imports/aqatrilogy/june-2025-coverage.json`. [Public catalogue](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources) · [June 2025 copyright acknowledgement booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

The acknowledgements give Figure 12 for the Higher Physics Paper 2 dog-sled photo. The exact released Higher paper shows that photo as Figure 1 in Q01. Both tiers' respective parent questions are held. Partial coverage keeps the six affected forms out of the full timed paper runner. The official mark cap remains 70, and the learner-facing partial display reports the actual available marks.

Thirty-six public catalogue records for modified formats remain held for variant comparison, including MQP18A4, MQP24A3, MQP24A4 and MQP36A3. The pilot keeps each standard tier's own question numbers and attributions. A both-tier equivalence review is outstanding. Earlier series remain outside the June 2025 pilot. AQA schedules public release of June 2026 exam papers, mark schemes and reports for 9 July 2027. [AQA publication schedule](https://www.aqa.org.uk/exams-administration/exams/whats-available-when)

## Reproduction and checks

Run from the worktree root with Python, PyMuPDF and Pillow.

```sh
python -B -m tools.aqatrilogy.sources
python -B -m tools.aqatrilogy.build
python -B -m tools.aqatrilogy.audit
python -B -m tools.aqatrilogy.preview --fragments data/imports/aqatrilogy --port 5484
```

In the preview's network namespace, run `node tools/aqatrilogy/browser-qa.cjs` with Playwright installed. Set `CHROME_PATH` for a separately installed browser. The fixture uses a local demo account, blocks external traffic, and exercises native Individual Questions and Build a Test and the saved self-marking review. The preview overlays the three bank registration fragments in memory. For sparse checkouts it reads the committed report index from Git.

The 44 standard source PDFs are kept in a sibling cache beyond the served worktree. The source register stores official filenames, SHA-1, SHA-256 and catalogue release metadata. The source audit verifies each scored crop's question label and cap, its scheme's printed part identity, official links, topic IDs, link order, third-party holds and the 989 image digests. The 12 asset files total 19,279,707 bytes and the largest file is 2,308,905 bytes. Pilot crops have `source_aligned` provenance pending independent source review. Reports contain page links only. There is no AI activation in this pilot.

Release requires independent crop checks and coordination on the shared registry and packaging. Local changes cover only the 8464 tools, content and handoff fragments.

## Visually reviewed overlay

The broader internal candidate includes evidence awaiting item-level review. The reviewed overlay contains exactly four attemptable parts. It is the input for independent review and limited integration evaluation.

| Paper | Part | Marks | Official specification reference |
| --- | --- | ---: | --- |
| 8464/C/1F | 01.1 | 1 | 5.1.1.3 |
| 8464/C/1F | 01.4 | 1 | 5.1.1.4 |
| 8464/C/1F | 01.5 | 3 | 5.1.1.6 |
| 8464/P/1H | 01.1 | 2 | 6.1.2.1 |

The printed Chemistry 01.4 crop now includes its last option and all three checkbox borders. Chemistry 01.5 has the shared question stem and its own complete isotope table and formula. It is an independent calculation. The source-aligned candidate had inferred a dependency from its rounding instruction, and that dependency is absent from the reviewed overlay.

Generate the review-only overlay with `python -B -m tools.aqatrilogy.reviewed_subset`. Use the emitted folder's `data/imports/aqatrilogy` fragment directory in the preview command and set `PPP_TRILOGY_REVIEWED=1` when running the browser fixture. Use `reviewed-artifact-sha256.txt` from the original worktree to check the emitted JSON files from the overlay root.

The local Chromium check passed Individual Questions on each reviewed part at 390 px and 1,360 px, including question and scheme crops, official links, full context and correct inserts. Build a Test selected Chemistry 01.4 and 01.5 once each and saved separate marks of 1/1 and 2/3. The Chemistry paper showed 5 of 70 marks with the full timed paper held. The preview loaded four attemptable parts and the fresh-main client evidence gate returned zero AI marking candidates. No provider request was part of this check.

The two boards now use the existing `gcse-combined-science-double-award` course key and `Combined Science` picker family. Trilogy remains in the AQA specification notes and paper titles. The local course and tier check confirmed the Edexcel preference stays attached to the Edexcel specification, and the new AQA route asks for a tier before showing practice. Run `node tools/aqatrilogy/course-qa.cjs` with the reviewed overlay preview running to reproduce it.

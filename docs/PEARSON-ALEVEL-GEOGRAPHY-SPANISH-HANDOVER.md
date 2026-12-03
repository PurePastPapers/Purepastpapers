# Pearson Edexcel A-level Geography and Spanish

Draft integration branch `alevel-edexcel-geography-spanish`, [PR #196](https://github.com/PurePastPapers/Purepastpapers/pull/196). The review branch registers both qualifications, their verified publisher links, eligible Practice and question-scoped reports. It preserves the current AQA Geography and Spanish registrations.

## Board selection

Both are the second-largest awarding-body cohort by published June 2026 A-level candidates. This comparison uses full A-level outcomes and cash-ins, excludes AS and International A Level, and keeps WJEC’s Wales and Eduqas specifications separate. Their combined counts also place below Pearson’s.

| Board | Geography | Spanish |
| --- | ---: | ---: |
| AQA | 13,074 (7037) | 6,243 (7692) |
| Pearson Edexcel | 12,689 (9GE0) | 1,259 (9SP0) |
| Cambridge OCR | 4,639 (H481) | — |
| CCEA | 1,761 (A3914) | 416 (A5754) |
| Eduqas | 1,123 | 697 |
| WJEC | 975 | 125 |

Sources: [AQA June 2026 A-level results](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf), [Pearson June 2026 A-level results](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf), [Cambridge OCR June 2026 Level 3 results](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf), [CCEA summer 2026 cash-ins](https://ccea.org.uk/downloads/docs/ccea-asset/Statistics/CCEA%20GCE%20Results%20-%20Summer%202026.xlsx), [Eduqas June 2026 A-level results](https://www.eduqas.co.uk/media/b2sjrr2n/gce-eduqas-a-level-provisional-results-june-2026.pdf), [WJEC June 2026 A-level results](https://www.wjec.co.uk/media/we2gzyjn/gce-a-level-provisional-results-june-2026.pdf).

## Release scope

| Qualification | Public written live papers | Written official samples | Resource-only rows | Live written reports linked | Reports with scoped comments |
| --- | ---: | ---: | ---: | ---: | ---: |
| Geography 9GE0 | 24 | 3 | 6 | 24 | 22 covering 318 sections |
| Spanish 9SP0 | 16 | 2 | 7 | 16 | 16 covering 436 sections |

Geography has 411 scoring units across 27 written packs, with comments matched to 325 units. Spanish has 830 scoring units across 18 written packs, with comments matched to 699 units. The 459 Paper 2 writing candidates are included in the Spanish total. The coverage and report fragments retain each paper’s counts.

The eight live series are June 2018, June 2019, October 2020, November 2021 and June 2022–2025. Pearson’s secure June 2026 records and secure Spanish specimen revision remain provenance-only in the inventory. They were never fetched. Accessibility-format ZIPs are inventoried separately. The alternative June 2019 Geography Paper 1 has the same questions and differently worded figure captions in the resource pages. The standard catalogue copy includes the locations and is the primary source. Spanish uses the published results scheme where Pearson lists a second June 2019 Paper 2 scheme. [Pearson past paper access rules](https://support.pearson.com/uk/articles/en_US/Knowledge/Exams-Past-Papers).

### 9GE0 Geography

- Papers 1 and 2 are each 105 marks, and Paper 3 is 70. Resource booklets are appended to the verified question-paper PDFs. The paper view links to the booklet’s opening page as well as to the entire source. Paper 4 is the 70-mark independent investigation. Its archive rows link to public examiner reports and the fieldwork guide.
- Issue 6 is first assessed in June 2026. Historical papers carry that status. The specification tree is the December 2024 revision, which includes the correction for 4B.3b. Case-study choices and data refer to their original series. A task that asks for a student’s own local or contrasting place keeps that instruction.
- `data/imports/edexcel-geography/coverage.json` lists which written papers can be practised interactively and which are source-only. The complete June 2018 Paper 2 option routes each score 105. Its weighted table and required earlier calculation are unscored context for the dependent assessment card, while the two scored parts retain their individual 4- and 12-mark tariffs.
- The broader resources include third-party photographs and other reproduced material. The release review should confirm the owner’s permission covers the relevant embedded resources. The 2025 Paper 1 review records the original credits for its four affected figures. [Pearson current Geography specification and source links](https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/geography-2016.html).

### 9SP0 Spanish

- Paper 1 is 80 marks, made up of 30 listening, 30 reading and 20 translation into English. All eight public series have verified source audio. The sample includes a browser-playable MP3 made from Pearson’s WAV in its original ZIP. Its archival media, original and converted checksums, and provenance are recorded on the paper. Transcripts are review resources. Some link into the relevant transcript pages of the official scheme. Full live recordings are available for all series. June 2022 and June 2023 include verified passage offsets. Other sittings offer the complete recording. Sample listening questions offer the official WAV download in Individual Questions and the MP3 in the paper view. Source reading and translation passages stay in the question or its unscored source context.
- Paper 2 is 120 marks. It requires the compulsory 20-mark translation into Spanish and two 50-mark essays on different works. The two allowed routes are two texts or one text and one film. Nine sets contain 459 practice candidates, including 450 essay alternatives. The registered interactive sitting retains the translation and both selected essay parts. Across all nine booklets, the regression checks every essay pair and rejects repeated works or two films. Publisher PDFs remain available from the archive and choice dialog.
- Paper 3 is a 72-mark speaking assessment with five minutes of preparation during a 21–23 minute session. The resource rows preserve the candidate and examiner materials separately wherever Pearson issued them separately, and link to the independent research project form. The learner develops their own research project. No synthetic speaking questions or coursework scores are created.
- Examiner comments follow the publisher’s heading scope. Some reports only discuss the whole question or a broader part. Spanish extracts also capture sentences that explicitly identify the printed part number. Where scope is unresolved, the original report link is the available fallback. [Pearson Spanish specification and source links](https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/spanish-2016.html).

## Integration files

- `data/imports/edexcel-geography/` and `data/imports/edexcel-spanish/` each contain `subject.json`, `pack-index.json`, `report-index.json`, `coverage.json` and the hashed publisher source inventory.
- `data/papers/EDX_ALEVEL_GEOG_9GE0.json` and `data/papers/EDX_ALEVEL_SPAN_9SP0.json` are the app’s source archives. The matching `data/questions/` files initialise the loader. The paper-specific packs under `data/packs/edexcelgeography/` and `data/packs/edexcelspanish/` provide the scored questions. The matching `data/*-assets/` files provide their lossless source crops.
- Reports are under `data/reports/edexcelgeography/` and `data/reports/edexcelspanish/`. Match each report index entry by paper ID. Add the subject declarations to the common catalogue and the fragments to the pack and report indexes in the integration branch. The supplied fragment includes Spanish Paper 2 candidates for review. To activate the tested interactive Paper 2 route, review `paper-two-choice.patch` for the two shared files and merge the nine paper patches in `paper-two-choice.json` into the Spanish Paper 2 pack rows.
- With the official assets cached beside the worktree, run the `inventory.py`, `catalogue.py`, `specification.py`, and `reports.py` builders in `tools/edexcel-humanities/`, each with `--cache ../edexcel-geography-spanish-sources`. Rebuild the integration fragments with `python3 -B tools/edexcel-humanities/integration.py`. Review and rebuild one source bank at a time using the relevant builders and checked manifests.

## Acceptance evidence and remaining work

- `node --test tests/edexcel-humanities.test.mjs` checks native paper and asset IDs, source PDF coverage, secure scope, transcript gating, official tags, asset hashes, dependency and choice totals, and a scoped examiner report.
- `node tools/edexcel-humanities/browser.cjs` runs Chromium against an isolated local instance of the actual app. It uses the actual registered catalogue and indexes. Passed Individual Questions and Build a Test rendering, self-marking and review for both subjects. The sample Spanish question PDF and playable audio both loaded through the paper view. Also passed the Geography June 2018 Paper 2 option routes with 105 total marks, Spanish June 2018 Paper 1 with 80 marks and a transcript link during marking only, and Spanish June 2018 Paper 2 with its 120-mark interactive sitting and invalid essay-pair checks.
- Sampled visual checks reproduced original prompt boundaries, including the two-page Geography 2018 Paper 2 Question 3(a)(ii) scheme and its complete level descriptors, and the Spanish 2025 Paper 2 Question 26(b) indicative scheme without 26(a). The per-paper review inputs record additional samples and judgement calls. Browser tests exercise representative paths.
- `coverage.json` lists every paper and exact counts. All released written booklets have packs. Spanish’s three-bullet listening summaries and one shared reading scheme are grouped at their published tariff. Some Geography tables also group their printed joint tariff. The archive includes scoped comments where the extract matches published question headings and original report links for the remaining written components. Figure and literary extract reuse remains subject to the owner’s applicable permission. The Spanish speaking and Geography coursework resources remain independent assessment guidance.

### Geography figure reuse checkpoint

The recorded board-wide Pearson permission covers public Pearson source material. The source reviews identify seven papers whose embedded third-party photographs, maps or figures require a separate scope check. Keep the publisher question papers, schemes and any available examiner reports linked. This branch keeps their local crop and pack files outside the deployment asset list and keeps their packs out of Practice:

- 2019 June Paper 1 and 2022 June Paper 1 (resource-booklet photographs and figures).
- 2021 November Paper 1 (credited figures and photographs 2b and 3b).
- 2022 June Paper 2 (third-party and public data figure credits).
- 2024 June Papers 1 and 2 (photograph, Crown and Ordnance Survey credits).
- 2025 June Paper 1 (Figures 2a, 2b, 3a and 3b).

This leaves all 27 written Geography booklets in the catalogue and 20 indexed Practice packs with 288 scored units. The 18 Spanish written packs retain all 830 units. Speaking and fieldwork resources remain separate.

# Question bank audit · 15 December 2026

[Phase 1 follow-up](phase1/README.md) records work on the priority flags and the deeper bank checks.

The [new draw](sample/draw.json) stays pinned to `2261aef5153f4a1741d1eac4a62526f9ad67f8d1`. All **11,400 IDs** have automated screening. **105 IDs** have two accepted independent reviews. The two counts measure different things.

## Existing blind reviews

[All 157 subject and board groups](subject-board.csv) and the [breakdown by qualification](coverage.csv) include automated counts, risks, individual defect categories, unresolved decisions and follow-up priorities. An ID can have several issues. The reviewed rows below are ordered by the share with the most serious findings first. The limited benchmark batches cannot establish bank-wide rates.

| Subject and board | Sample | Dual | Full pass | Affected IDs | Defect instances by category | Locally repaired and checked | Independent final retest |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Mathematics · Edexcel | 311 | 21 | 0 | 21 | 1 visual, 3 structure, 1 scheme, 1 metadata, 21 delivery | 21 | 0 |
| Geography · AQA | 123 | 29 | 10 | 5 | 4 visual, 4 delivery | 5 | 0 |
| Biology · Edexcel | 185 | 45 | 15 | 30 | 10 scheme, 20 report, 7 delivery | 28 | 0 |
| History · Edexcel | 243 | 10 | 0 | 10 | 4 visual, 8 delivery | 10 | 0 |
| Other 153 groups | 10,538 | 0 | 0 | 0 | No paired findings | 0 | 0 |
| Total | 11,400 | 105 | 25 | 66 | 84 across 43 printed questions and 20 patterns | 64 | 0 |

The [ledger](ledger.csv) has 210 accepted reviews. The 105 pairs comprise 25 passes, 66 affected IDs, 8 unverified-only IDs and 6 disputes. Three affected IDs also have unverified dimensions. The six disputes concern the November 2021 AQA 7037/1 report for 5.1, 5.4, 5.5, 6.1, 6.2 and 6.5. Improvements to the figures leave those decisions open.

Three more IDs have one private submission each. Of the 11,292 without a usable submission, 24 have assignments and 11,268 have none. [Receipts](receipts.json) store hashes for interrupted work. Do not count a receipt as an accepted review. Preserve the private copy until the other reviewer has submitted.

## Automated screening

The [structural scan](automation/summary.json), [image decode](decode.json) and [additional screening](automation/triage.json) reuse the same manifest. The checks cover identities, marks, tags and tier consistency, prerequisite order, references to earlier work, source roles, region boundaries, resource links and examiner-report scope. All 28,419 referenced catalogue images decoded across 11,338 IDs. The other 62 require separate display checks. Image quality, task completeness, resource identity and topic accuracy still require examination of the source and learner views.

The [high-priority queue](automation/priority.csv) holds **66 unreviewed IDs**, disjoint from the 66 reviewed IDs with confirmed defects. Start with the 12 OCR Geography A November 2021 component 03 IDs where the insert and scheme requests both failed. Then check the rest of the access cases and the boundaries of the following marking rows.

| Risk | IDs | What needs verification |
| --- | ---: | --- |
| Document access | 39 | OCR Geography A 18, Applied Business 3, Religious Studies 3 and Law 1. WJEC Eduqas Geography A 11 and B 3. Verify the exact document and the app link from a learner session. |
| Potentially interleaved marking regions | 26 | Edexcel Further Mathematics 12, Further Pure Mathematics 6, Mathematics 6 and Physics 2. Compare each rendered row with the corresponding printed part. |
| Published tariff conflict | 1 | Edexcel 9FM0 sample 4F Q7(b), paper p. 20 gives 2 and scheme p. 10 gives 3. The existing notice and two-mark cap remain in place. |

Another 1,125 IDs have lower-priority flags and 10,209 have no additional flag. [Per-ID details](automation/triage.csv) include 411 broad report candidates, 336 linked parts, 315 broader schemes, 77 crop edges, 25 reused prompt IDs and 6 earlier-part references with context to verify. Flags overlap. The first prerequisite search also caught 13 formatting or response instructions. The Statistics 1ST0 June 2024 1H Q2(b)(ii) reference to (b)(i) has shared stem text. Check how it appears to a learner.

[URL observations](automation/links.csv) cover 4,741 distinct links after fragment removal. Responses included 4,543 PDF headers, 28 ZIP headers, 159 other responses including landing pages, two HTTP 403s, six 406s, one 502 and two unreachable destinations. Nine unsuccessful document requests affect 39 IDs, and two unsuccessful report requests affect seven more. Access failures are unverified. A successful response cannot identify the right insert. The cache matched publisher source hashes for 301 ID-to-paper references, 274 schemes and 29 inserts. The [paper index](automation/papers.csv) separates 3,640 IDs with indexed reports, 5,422 link-only, 67 listed unavailable and 2,271 with no indexed source. These states do not establish whether an examiner commented on a part.

## Repairs and verification

- In Edexcel 9MA0/32 June 2024 Q5(c–e), page 12, later tasks needed the changed model and height definitions. The displayed setup now follows the printed order without earlier answers. The [repair notes](README.md) also cover the formula booklet, diagrams, scheme boundaries and examiner examples.
- Edexcel 9BN0/03 June 2018 Q5(a) lacked the scheme column headings on page 17. The importer restores [309 whole-question and 224 part headers](biology-headings.json) in 43 papers, retaining 737,802,879 existing pixels. Q7(j–l), pages 26–27, now opens on the relevant marking row with the complete context available. Saved versions were checked against the existing caps for 1,342 affected IDs, including 101 sampled.
- AQA 7037/1 November 2021 Q2.2 now includes the June to September detail in Figure 3b on insert page 4. Q6.2 now presents Figure 11 from page 9 upright. Changes include accessible text and saved-version checks. No content was inferred from withheld material.
- [Local checks](local-retests.json) rendered question and scheme components in Chromium for all 66 affected IDs and decoded 357 image uses. Marks, part and paper mappings, dependencies, custom pool and AI candidate states matched the pin. Seven selected IDs were exercised at widths 1366 and 820 through Individual Questions, Build a Test, the runner, marking and review. [Earlier checks](iteration-checks.json) cover other repairs.
- Local repairs cover 82 of the 84 confirmed instances. The two low-severity timer overlaps in June 2017 9BN0/02 Q8(c)(i–ii), paper pages 20–22, remain open. Adjacent scroll positions reveal both studies. Keep the timed controls accessible when testing a layout correction.
- The [independent retest queue](retest-queue.csv) includes shared changes touching 559 sampled IDs and 5,214 outside. This counts the reach of fixes, including earlier work. It does not establish a defect for every ID or certify a final retest.

## Resume

Use [progress.json](progress.json) and the [frozen manifest](sample/manifest.csv) on the audit branch. Run `python3 -B docs/audits/2026-12-15-fresh/ledger.py` at the repository root to validate evidence and regenerate counts. Reuse the existing assignments and receipts. No new agents were launched for the budget-limited resumption. The account meter was unavailable, so neither consumption nor a five-point limit could be verified. The historical count remains a lower bound.

The [screening script](screen.py) runs in the detached catalogue checkout, using its absolute script path on the audit branch and two arguments for the external PDF and probe caches. It reads saved response states by default. Add `--probe` only for links without a completed observation. The PDF cache is needed to reproduce local match counts. Keep source files and private submissions out of Git.

The [Worker notes and storage proposal](../2026-12-14-stratified/builds-and-assets.md) record the observed production branch and settings to apply with authenticated access. No Cloudflare settings, deployment workflows or bulk storage were changed.

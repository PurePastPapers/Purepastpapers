# New stratified draw · 15 December 2026

**[Audit results and resume checkpoint](STATUS.md)** · Automated screening complete, independent review partial. This sample supersedes the request to recover the previous list. The [earlier checkpoint](../2026-12-14-stratified/README.md) records separate targeted work, existing fixes and [build and asset findings](../2026-12-14-stratified/builds-and-assets.md). No earlier review credit carries over.

## Scope

The [frozen manifest](sample/manifest.csv) has 11,400 distinct eligible question or scored-part IDs from 118,523 eligible IDs in 214 banks. They cover 6,457 distinct printed questions in 1,608 papers. The selection unit is the question ID used by the app. Parent, card, part label, series and paper identifiers remain separate. The catalogue includes the fixes in 2261aef5.

| Pin | Value |
| --- | --- |
| Catalogue commit | `2261aef5153f4a1741d1eac4a62526f9ad67f8d1` |
| New seed | `PPP-stratified-fresh-2026-12-15-v1` |
| Eligible inventory SHA-256 | `47a0633f07a347f16de56d5685b7ca93372306c595585d8211125bba6fd3320f` |
| Manifest SHA-256 | `03607c850a6ac0599afbf64a4112752b86d7156d71742e14c5f781f1a8d204e7` |

[Draw metadata](sample/draw.json) pins the pack index, [counts](sample/counts.json) and [stratum allocations](sample/strata.csv). The four A-level benchmark samples are Edexcel Maths 9MA0 (72), Edexcel Biology 9BN0 (111), Edexcel History 9HI0 (10) and AQA Geography 7037 (29).

The draw gives each of the 2,950 populated combinations of bank, subject, board, level, qualification, paper component, tier, format and mark band at least one place. The remaining allocation uses the largest shortfalls from proportional quotas, with deterministic SHA-256 ties. Within each cell the draw takes a circular interval in hashed paper and printed-question order, with a shared starting fraction across mark bands. This clusters related items for source reuse. Raw rates describe the sample. For estimates across the catalogue, account for each cell's population and allocation and the clustering by paper.

## Reproduction

Use Node 24 and Python 3.10 or newer. From this branch, choose an unused temporary directory outside the repository with space for a detached checkout. The inventory records HEAD, so regenerate it in the pinned checkout. The draw refuses an unexpected fingerprint. The ledger rebuild reads the versioned evidence in this directory.

```sh
audit="$PWD/docs/audits/2026-12-15-fresh"
tmp="$(mktemp -d)"
git worktree add --detach "$tmp/src" 2261aef5153f4a1741d1eac4a62526f9ad67f8d1
(
  cd "$tmp/src" &&
  node docs/audits/2026-12-14-stratified/inventory.mjs "$tmp/catalogue" &&
  python3 -B "$audit/draw.py" "$tmp/catalogue" "$tmp/replay" &&
  diff -rq "$audit/sample" "$tmp/replay" &&
  python3 -B "$audit/scan.py" "$tmp/catalogue" "$tmp/refs" "$tmp/automation" &&
  diff "$audit/automation/by-id.csv" "$tmp/automation/by-id.csv" &&
  diff "$audit/automation/papers.csv" "$tmp/automation/papers.csv" &&
  diff "$audit/automation/summary.json" "$tmp/automation/summary.json" &&
  python3 -B "$audit/decode.py" "$tmp/refs/asset-refs.jsonl" "$tmp/decode.json" &&
  diff "$audit/decode.json" "$tmp/decode.json"
)
python3 -B "$audit/ledger.py"
```

## Automated triage

All 11,400 IDs were checked against their catalogue fields. The [per-ID checks](automation/by-id.csv), [pack paths and source states](automation/papers.csv) and [summary](automation/summary.json) are separate from review decisions. The asset checker verified headers, dimensions and hashes for 28,419 referenced WebP entries across 1,618 catalogues serving 11,338 sampled IDs. The other 62 IDs have no key in that check. A [separate RGB decode](decode.json) succeeded on all 28,419 sampled entries. The first scan checked URL syntax. [Subsequent probes](automation/links.csv) record response types separately from source verification in review packets. Local source PDFs received a header check. The 79 archive rows and three combined-document rows require verification within the source.

No structural scanner errors remained. Triage includes 411 potential broad report mappings, 336 linked items, 25 IDs with a reused prompt path and 22 potentially interleaved scheme regions. A flag is a reason to inspect a rendering. An empty flag field carries no review credit.

## Review and resumption

[Progress](progress.json) and the [item ledger](ledger.csv) report only this draw. The [launch log](launches.json) is append-only for assignments. Count new launches exactly, with the old total recorded as a lower bound because retired runs cannot be enumerated. The user limit is 300 concurrent agents. This environment supports six subagents alongside the lead. Use GPT-6 Luna at max for every agent. The lead's model cannot be independently verified from the chat.

Use the same [checklist](review.md), pinned source documents and rendered application for each blind reviewer. Keep individual submissions private until both are available. Accept only two distinct, evidence-backed reviews per ID. Record any unresolved source or rendering gaps explicitly. Preserve the two accounts and send disagreements to a third independent reviewer before recording the decision. A confirmed fix requires a separate reviewer on the eventual final branch. Keep publisher PDFs and screenshot images outside version control.

Resume on `audit/stratified-2026-12-14`. Validate the ledger first, then reconcile outstanding assignments before taking new pending IDs. Keep the frozen catalogue and manifest unchanged. Keep changes together on the same audit branch and PR.

### How to read the records

[Coverage by subject, board and qualification](coverage.csv) splits banks serving multiple qualifications. Printing totals count a parent question once even when several sampled parts share it. Defect instances are grouped by dimension. Only reconciled findings are included. An unresolved disagreement stays open. The [fingerprints](evidence.json) cover public PDF files and available private browser captures for active packets. The local browser harness filters the pack to the target eligible item, with complete groups required for linked items. It exercises the real UI and local marking and review, without testing production connectivity or the full catalogue search. A missing pack or source is a gap to resolve.

After each actual launch, use `python3 -B "$audit/register.py" "$packet_dir" AGENT:PACKET:ROLE` with a newline-delimited `PACKET.txt` of sampled IDs. This operation only logs a launch. Rebuild the ledger after registering each pair. The evidence recorder expects local source files under `sources/` and UI output under `fresh/screens/` or `fresh/tablet/` in its working directory. Use `python3 -B "$audit/evidence.py" "$work"` from the pinned checkout. It preserves previous fingerprints and rejects replacement evidence.

Use `python3 -B "$audit/receipts.py" "$work/fresh/blind"` to log private IDs and line digests without revealing findings. A received record remains uncredited until the pair is checked. Durably accepted evidence belongs in reviews.jsonl. The reviewer field is the launch name without the /root/ prefix. Local screenshot locations are relative to the private evidence folder.

### Findings in progress

The [blind evidence](reviews.jsonl), [third reviews](adjudications.jsonl) and [decisions](decisions.jsonl) retain conflicts and reopened decisions. The progress file is the authoritative count. Count `pass` only after evidence reconciliation. Neither a local repair nor a browser run counts as an independent retest.

The first confirmed issue concerns Pearson Edexcel 9BN0/03 June 2023. Q6(b)(i), Q8(a) and Q8(b) had sentence endings in general feedback which belonged under the corresponding example comments on report pages 39, 56 and 57. Two were reopened when a pattern check contradicted both reviewers. A third reviewer verified all three against the report and screens. The extractor previously treated a short lowercase line as fresh prose even when it was on the next line of the same indented example. The correction joins adjacent lines only with matching position, font, weight, page and paragraph spacing. It retains the printed words in order. Neither marks nor source links change.

The [automated continuation scan](example-summary.json) covers report sections with text paragraphs. The [candidate list](example-candidates.csv) uses zero-based paragraph positions from the pinned display files. A flag identifies a continuation beginning with a lowercase letter or a pair of line numbers after an unfinished example or tip. Candidate counts are distinct from review findings. Each source PDF is matched by SHA-256. A layout match requires exact text in the old extraction, an exact single example in the new extraction, the same paper and page, and a unique matching pair with adjacent bounding boxes. The affected IDs come from the app's section matcher for enabled packs. Disabled or unavailable material is excluded from repairs. The table separates sampled and other eligible IDs. Multiple positions can affect the same ID.

For 9MA0/01 June 2019 Q3, a table header appears below the five-mark total on the official mark scheme's page 9. The third reviewer confirmed the next question's rows on page 10 do not appear. Both methods and the complete rubric remain visible. The source boundary was retained.

The [local browser records](iteration-checks.json) cover the first four benchmark subjects with the later test builder on upstream f2a44361, and a separate test of the three corrected Biology panels. Both ran at 1366 and 820 CSS pixels. The checks exercised the builder, test, manual scoring and review. For the correction, the browser also expanded the comments and checked the PDF link destinations. Publisher documents were verified separately. Final-head validation remains outstanding.

### Packet and repair checks

[Worklists](packets.csv) partition the manifest by paper and keep sampled members of a linked question together. The lists describe planned work. Only the launch log assigns agents. Run `python3 -B "$audit/packets.py" "$packet_dir"` to regenerate the text worklists and verify that existing blind assignments still match them.

The source comparison accepted 848 of 1,447 candidate joins in 563 sections of 36 Pearson Biology and Physics reports. The section matcher associates those sections with 73 sampled IDs and 528 other eligible IDs. The remaining 599 candidates were left unchanged. Those include ambiguous cases and false alarms. Run `node "$audit/check-joins.mjs"` from the repository root to replay the [recorded joins](report-joins.json) against the pinned report files, including all unchanged fields. This is an automated integrity check.

[Viewport checks](viewport-checks.json) supplement full-page screenshots. A sticky bar in a stitched capture can appear to cover a prompt or a mark control that is accessible while scrolling. These checks use the browser's hit testing at several scroll positions and record the saved score. They cannot establish that the content itself is correct.

### Edexcel Maths checks

For June 2024 9MA0/31 Q2(d), page 6 gives the scatter diagram needed to estimate the model parameter. The standalone prompt previously required opening the full question to see it. The restored unscored context shows the diagram before the new model and excludes (a)–(c). The one-mark Q6(f) scheme on page 11 now ends with the marking note. Its old crop also showed the whole-question 11-mark total and page 12's footer. The [browser runs](iteration-checks.json) at widths 1366 and 820 loaded the new crops and saved 1/1 for both items. Exact snapshot revisions preserve older attempts. The original item IDs, inputs to scoring and mark ceilings are unchanged.

The reviewer on Q4 reconsidered the original concern about combined responses after checking the app's explicit whole-question rule. The original and revised judgments remain in the adjudication record. This case is a six-mark scoring unit. The printed 4+1+1 tariffs and complete rubric are visible in the app.

[Pattern checks](statistics-patterns.json) cover all 1,117 eligible IDs in the Edexcel AS and A-level Mathematics bank, including 110 samples. The first test looks for a large area shown to a previous part and absent from an independently offered later part. The second looks for unusually sparse lower halves in multi-page part schemes. Run `python3 -B "$audit/statistics-patterns.py" "$tmp/catalogue/inventory.jsonl" "$tmp/statistics-patterns.json"` inside the pinned checkout. The checks flag possible issues for source comparison. A large area can be relevant only to the earlier part, and a sparse page can contain marking instructions.

### Additional repairs and retests

For the sparse endings, direct inspection of the Pearson PDFs confirmed twelve footer-only pages. One was the sampled Q6(f) above. The [other eleven](scheme-footers.json) were outside this sample. Each keeps every earlier rubric pixel and the full-question link. October 2020 9MA0/02 Q7 was a false alarm. Page 15 contains worked examples and remains unchanged. Run `python3 -B "$audit/check-footers.py"` at the repository root to compare the retained pixels, IDs, part labels, marks and source regions to 2261aef5.

The [retest queue](retest-queue.csv) covers the earlier 83 repaired IDs, all enabled IDs affected by the report joins, and the Maths repairs. The [counts](retest-counts.json) distinguish prior from current work. Run `python3 -B "$audit/retest-queue.py"` to rebuild the list of changes requiring a final check. The queue records pending work. Its entries grant no blind review credit, and the earlier checkpoint's local retests do not attest the eventual final branch.

### Evidence quality and follow-up

One eight-item Geography submission contradicted the official paper on several prompts. Q3.1 on page 16 concerns the service economy and Q3.4 on page 19 concerns recycling. We excluded the entire submission and retained only [its receipt hashes and rejection reason](rejected.json) in the audit. The launch stays in the count. A different reviewer received the same pinned packet without seeing the other findings. Rejected records cannot satisfy the assignment or count toward a pass.

The local integration tree combining 6f220676 with 853823ee loaded twelve additional browser flows across the four benchmarks at widths 1366 and 820, including the two corrected Statistics crops. No image failed to load or caused horizontal overflow. All twelve saved one mark against the expected ceiling. The production cache command with a separate local output directory generated 689 files and 215 subject packs with all 236 availability entries. The AI marking catalogue check succeeded. No production deploy or preview was requested.

For 9BN0/02 June 2017 Q3, the [source note](../../../data/packs/biology/EDX_9BN0_2017_JUNE_02.json) explains Pearson's discrepancy. The question paper gives 9 on page 7, the scheme prints 8 on page 10, and the five separate awards are 3, 1, 1, 1 and 3. All five parts retain the original scans and scores. Four IDs are sampled, and 3(b)(iii) is an additional application outside the draw. The note appears only with the scheme and is bound to both source checksums in the importer.

### Marking and Geography checks

In a single-question test, the sticky Save results bar could cover the score buttons for June 2017 9BN0/02 Q3(b)(i) and (ii). Eight History responses also showed overlap with the rubric while scrolling. The single marking card now ends above Save results. Multi-card tests retain the sticky tally. The browser regression checks both layouts at 1366 and 820 CSS pixels. The retest queue includes the ten reported cases. The layout rule applies to any single-card test. That wider scope has not received per-ID checks.

The [AQA Geography scan](geography-patterns.json) checked 605 eligible IDs across 26 AS and A-level papers. It compared each question region with the right margin and each available insert region with the lower right corner. It flagged 29 of 56 sampled IDs and 259 of 549 other IDs for possible overlaps. These are text bounding boxes. A partial box can contain only whitespace. Confirm the actual pixels against the source before changing any crop. To replay, run `python3 -B "$audit/geography-patterns.py" "$work" "$tmp/geography-patterns.json"` inside the pinned checkout with the recorded source files available.

On a second pass through 1,627 reports, we found six more continuations starting with a ligature or Greek letter. A separate search found 33 short paragraphs starting with a digit. Only three completed an explicit reference to lines in a candidate response. Both reviewers saw this on 9BN0/03 June 2022 Q4(b)(ii), report pp. 34–36. The other case was outside the sample on 9BN0/03 June 2023 Q8(i), p. 66. The extractor now accepts those line references only when the preceding line ends in “lines” and the same layout checks succeed. All nine additions are included in the totals above. The remaining 30 numeric starts were excluded from that rule.

Reopening a resource check preserves the accepted blind pair and its earlier conclusions. A disputed item receives no pass credit. The supplemental column records an independent check of a reopened dimension. The launch log retains the earlier adjudicators for all unrelated disputes.

### UK Edexcel Maths booklet

The [source record](booklet.json) contains the exact publisher URL and SHA-256 for Pearson booklet P54458A and the four specifications. The June 2024 9MA0/32 paper cover requires the Green booklet. The June 2019 9MA0/01 cover also specifies the booklet. Page 1 of P54458A identifies 8MA0, 9MA0, 8FM0 and 9FM0. Their assessment instructions confirm that the booklet is provided. The existing paper links opened the exam questions without this separate resource. The app now links to Pearson next to the question, during test building, sitting, marking and review, and from the paper page. It shares one link across repeated or mixed papers. No files were republished and no scoring or eligibility changed.

Run `node "$audit/check-booklet.mjs"` to check the resource helper against all 212 pack papers and both paper catalogues. The rendering scope includes 3,880 eligible IDs, of which 385 are sampled and 3,495 are outside this draw. The queue carries all 3,880 for independent verification. The five historical-only records remain excluded from the eligible set. This mapping check and the shared UI correction do not assign defects or pass credit to those IDs.

The reviewed-flow regression on 9MA0/01 October 2020 opens an individual question and a two-question test, verifies one booklet link at each stage, saves marks and reopens both feedback scopes. The 9BN0/02 June 2017 single-card regression still verifies access to the score controls on both desktop and tablet. These are local checks.

### Source checks after the first 59 pairs

The [resource adjudications](resource-checks.jsonl) confirm the missing paper aid for the twelve earlier Maths items. For example, 9MA0/31 June 2024 Q2(b), QP p. 6, asks for a correlation critical value. The table is on printed booklet p. 37, PDF page 41. References to numbered pages within the booklet use printed numbers. The specification checks in booklet.json use PDF page indices.

For AQA Geography 7037/2 June 2023, the [third reviewer](adjudications.jsonl) confirmed right-margin fragments at 3.2, 3.3 and 5.2, QP pp. 17, 18 and 33. The revised crops retain the right border and tariffs. Figures 6b and 9b now end below the full panel on insert pp. 7 and 9. The image fixes do not resolve separate screen-reader issues with those items, Figure 5 and question 5.5.

In Edexcel 9HI0/1H June 2025 Q3, scheme p. 8, the crop started inside the repeated table header. The revised image starts at the Q3 top border. The 905 × 2104 crop loses only three rows and keeps all 1,901,405 remaining pixels. The [History scan](history-edges.json) compares the first 18 pixel rows of each indicative region with the vertical table rules. It flagged four sampled IDs and 62 other IDs among 117 published schemes across 27 packs. No clear first border was detected on 30 schemes. Compare flags to the source before any other repair. Replay with `python3 -B "$audit/history-edges.py" "$work" "$tmp/history-edges.json"` from the pinned checkout.

The separate check for a list item immediately after an examiner example found eight such transitions. Only one followed an unfinished MP number and started with an en dash plus a line reference in the source. On 9BN0/03 June 2022 Q5(b)(iii), p. 41, that reference belongs to the marked example. The parser now retains the dash and its text together with MP3. The [repair record](report-joins.json) includes this as a separate list continuation, in addition to the 848 paragraph joins. Together they affect 74 sampled IDs and 528 other eligible IDs. Replaying the records verifies the entire updated report JSON and the marked-up examples.

### Geography text alternatives and local checks

For June 2023 7037/2, the alternatives use the exact questions on pp. 17, 18, 33 and 36. The first three also expose their required insert material before the question. Figure 5 on insert p. 6 has 36 country rows. Figure 6a has a neutral photograph description and 6b has its six text blocks from p. 7. Figures 9a and 9b on p. 9 have 34 and 73 graph readings respectively. Each table labels the readings as approximate. Positions on the stacked graphs represent the upper boundaries of the coloured areas. They are measured from the published paths without interpreting trends or supplying a model answer. Run `python3 -B "$audit/check-geography-text.py" "$work/sources"` to verify the source hashes, prompts, transcript and 143 measurements. The labels and photograph description require independent visual review. No excluded AQA question or withheld figure was restored.

The [browser evidence](iteration-checks.json) includes 24 additional local flows. At 1366 and 820 pixels the four Geography items saved scores, with the table and transcript controls keyboard-tested in Individual Questions, the timed test and review. The other eight cases at each width checked three Biology report repairs, June 2025 1H Q3 and one example from each of the four UK Maths specifications. All had the required screens and no image failure or horizontal overflow. These checks do not assess actual speech output from a screen reader. An AQA Further Maths browser test timed out while the capture task was running. Its isolated rerun passed all four tests. Data validation on this iteration reported 236 subjects, 7,194 papers, 119,856 questions, no errors and 795 warnings.

The [additional History decisions](edge-checks.jsonl) distinguish three clipped header remnants from the ordinary table rules on October 2020 2H Q5. The ten completed History pairs cover the whole History sample. The balance of the 117 published schemes received the automated boundary check only.

### Wider History repair

The [66 boundary corrections](history-trims.json) cover four sampled IDs and 62 others. The original example is included in those four. The scan initially found ink before a horizontal border in 85 of 117 schemes. Nineteen contained only vertical lines continuous with the table below. In the remaining 66 cases, the official PDF places “Question Indicative content” above the target row and the matching question number below. The first full border matched the same row in the PDF and the existing asset for all 66. Small differences between PDF renderer versions elsewhere made a fresh rasterisation unsuitable for preserving pixels. The repair keeps the earlier images, removing only the band immediately above the complete border. The per-source corrections in the History importer use exact document checksums.

Run `python3 -B "$audit/check-history-trims.py" --sources "$work/sources"` to compare all 17 modified packs with the pin, replay the importer against the official PDFs and verify every retained pixel. All 140,544,916 retained RGB pixels matched. Omitting the source directory runs only the local asset and pack checks. The checks verify unchanged grade inputs, group choices, IDs, other materials and region boundaries. Per-item independent final retests remain outstanding.

### Reading the progress tables

[Subject and board](subject-board.csv) aggregates qualifications. The [bank breakdown](coverage.csv) keeps qualifications and levels separate. Both tables count one affected item per ID, one printed question per parent, and one defect instance per confirmed dimension within that ID. An affected item may also have an unverified dimension. Only accepted pairs contribute to these counts. Disputed, missing or superseded submissions give no pass credit.

Priority is provisional. For each affected ID, count only its most severe confirmed defect, then compare the shares of dual-reviewed IDs at each severity, starting with critical, then high, medium and low. A tie at one severity is resolved by the next. Groups without confirmed defects are unranked. This is a way to prioritise follow-up. It cannot estimate population rates from a partially reviewed, clustered sample. The confirmed pattern count in progress.json groups related findings by cause and does not count implementation changes.

### Additional source checks

The [AQA Geography figure inventory](geography-alternatives.json) covers all 605 eligible 7036 and 7037 items. Of 181 image references in 115 items, five have a dedicated text alternative after the first fixes. Thirteen references in seven sampled items and 163 references in 105 other items have a label only. A question can provide the same information elsewhere. Check the complete task, all linked sources and publication permission before preparing an alternative. No other bank uses the added table or transcript fields on its question figures in this checkout.

Run `python3 -B "$audit/geography-alternatives.py" "$tmp/catalogue/inventory.jsonl"` to reproduce the list.

The [Mechanics instructions](mechanics.json) cover 18 Edexcel AS and A-level Maths components with 26 sampled and 217 other eligible items, including statistics items in combined papers. Standalone Mechanics covers give the rule on page 1. The combined papers give it at the start of Section B. The 2019 9MA0/32 cover required visual inspection. Each source's original hash matches the pack. Run `python3 -B "$audit/check-mechanics.py" "$work/sources" "$work/fresh/as-al-maths-further-sams.zip"` to recheck the hashes and extractable text. The sample PDF page numbers refer to the files inside Pearson's official archive. The staged browser results cover four items in two viewport sizes. A pass in these local checks gives no independent reviewer or final retest credit.

### Integrated repairs and boundaries

The June 2024 9MA0/32 question paper defines the original maximum height H on page 12, before Q5(c). The model changes to include air resistance before the definition of K. The two independent one-mark tasks now carry the needed statements in print order. Q5(d) shows both definitions and the changed model. Q5(e) shows the change to the model. No earlier answer or additional scored item appears. The three-mark equilibrium task on page 2 retains 8.4 and 8.6 and now includes 8.3 for weight. Its textbook association points to Forces and acceleration. The [browser records](iteration-checks.json) include the scores, viewport widths and checksums for the staged files.

For June 2018 9BN0/03 Q7(b), the examiner tip wraps after “e.g.” on page 57. The report panel showed its short ending as a sentence on its own. The extractor now accepts this abbreviation within the same indented example, subject to the existing font, position, size and spacing tests. A separate scan across 1,627 reports found three short candidates after “e.g.” or “i.e.”. The Biology source produced the one matching join. An Edexcel Geography and a Spanish candidate failed the exact layout match and remain unchanged. The cumulative [join record](report-joins.json) covers 850 text joins mapped to 75 sampled items and 528 other eligible items across 36 reports.

### Biology whole-question scheme boundaries

On June 2022 9BN0/03 Q7, the nine-mark rubric ends on mark scheme page 20. The packaged image continued into the column titles and start of Q8(a) on page 21. The importer now discards a terminal region only when the next question starts on a new table, the fragment has just the recognised column headings above the row, and no earlier text or diagram is detected there. It leaves same-page transitions, continuations and uncertain matches alone.

All 52 Biology A packs were compared with matching publisher documents, including the five verified page extractions from the two sample assessment books. [Boundary checks](biology-trims.json) identified 273 whole-question images in 43 packs. Of 1,106 associated IDs, 84 are sampled and 1,022 are outside. Only 17 use the image as their default scheme (two sampled, 15 outside). The other 1,089 have separate part schemes and offer the affected image as expanded context. The count of IDs sharing one asset is distinct from the count of paired defects.

Run `python3 -B "$audit/check-biology-trims.py" --sources "$work/sources"` to replay the affected sources, verify the original and new asset hashes and compare all retained pixels with the pinned catalogue. Without `--sources` the local comparisons still run. The evidence records the first removed pixel row and a comparison of the printed area on the excluded page. Some older encodings use different greys. For these, the page dimensions, white join and text layout were checked against the source, with a second comparison of the non-white area for borderline ink matches. Only the region following the retained content and its inter-page separator was removed.

A saved-test regression first exposed six overlapping History repairs. The compatibility table now recognises both the earlier published versions and their intervening repaired versions. The replay checked 70 changed History and Geography items, three Mechanics items and all 1,106 Biology IDs against their earlier fingerprints and mark caps. Saved-test checks require exact prior and current fingerprints and any changed crop hashes. No scoring limit, question ID or eligibility rule changed. The wider list in [the final retest queue](retest-queue.csv) overlaps across repairs and includes earlier checkpoint fixes.

The local Biology image check compared 531,196,514 retained pixels. The 390-pixel Practice regression exposed 95 pixels of horizontal overflow from the Pearson booklet button. Allowing its long label to wrap restored the original viewport width in Practice, Build a Test and the runner. The six resource and student-flow tests passed together after the adjustment. The earlier desktop and tablet screenshot hashes predate that button style change.

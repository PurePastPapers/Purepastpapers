# AQA Trilogy Physics Paper 2, June 2025

This local review covers the two standard GCSE Combined Science Trilogy 8464 Physics Paper 2 forms. Both use the official 75-minute, 70-mark paper. The candidate exposes all eligible parts for practice, with a separate Foundation or Higher equations sheet, exact source and examiner-report links, visible diagrams and mark schemes, and its nine-mark hold on each partial Past Papers page.

| Paper | Printed parts | Available for practice | Held |
| --- | ---: | --- | --- |
| [8464/P/2F](P2F/coverage.json) | 43 | 37 parts, 61 marks | Question 6 in full, six parts and nine marks |
| [8464/P/2H](P2H/coverage.json) | 27 | 21 parts, 61 marks | Question 1 in full, six parts and nine marks |

AQA’s acknowledgement on physical page 34 names the same dog-sled photograph for both forms. Decoded RGB comparison locates it as Foundation Figure 12 on physical page 26 and Higher Figure 1 on physical page 2, despite the booklet listing Figure 12 for both. The builder excludes all question crops from Foundation pages 26–29 and Higher pages 2–5 and all scheme crops from Foundation page 16 and Higher page 7. Coverage files link to the relevant official paper, scheme and report pages. [Official assessment catalogue](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources), [acknowledgement evidence](acknowledgement-evidence.json).

All 58 part IDs and printed caps reconcile against the exact AQA marking tables and the existing Trilogy pilot. Foundation 07.2 and Higher 02.2 use their official six-mark level bands. Higher 06.2 includes all three marking approaches across physical scheme pages 17–19. Higher 03.4 and 05.4 each supply the information needed for their own calculation. The Higher report has a misplaced 06.1 placeholder on page 18, so 06.1 links to the actual discussion on page 20. Report records contain physical page links and empty excerpt fields.

## Checks and reproduction

The printed cap ledger independently reconciled both forms and found every eligible part present. Static QA verified the 58 exact report part anchors, 161 crop digests, and the native topic tags against the printed references. Chromium used the learner catalogue, selected the AQA board, tier, Physics and exact Paper 2 form, then opened the source context, question and scheme crops, report and equations-sheet links. A full-pool practice test reached 61 marks per tier and produced a saved self-marked review. The Past Papers pages showed 61 of 70 available marks and the named hold with the full-sitting buttons unavailable.

The builder uses the source inventory, subject specification, and native pilot part IDs from Git commit `1324ac562fc56cac66fb6d0a0d14e728ea9e1160`. Use a local public source cache with the named question paper, mark scheme, examiner report and equations sheet PDFs for each form and the official `acknowledgements.pdf`. Each form’s coverage file records the exact source URL and digest. [Output digests](digests.json).

```sh
PYTHONDONTWRITEBYTECODE=1 python -m tools.aqatrilogy.p2_review --sources SOURCE_CACHE_PATH
node tools/aqatrilogy/check_p2_review.mjs data/imports/aqa-trilogy-8464-june-2025-p2 P2F
node tools/aqatrilogy/check_p2_review.mjs data/imports/aqa-trilogy-8464-june-2025-p2 P2H
```

The browser replay intercepts requests with the review data locally. Set `PPP_CHROME_PATH` or `PPP_CHROME_MODULE` to use a compatible Chromium installation. Set `PPP_SKIP_BROWSER=1` for static checks.

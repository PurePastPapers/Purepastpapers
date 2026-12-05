# AQA GCSE Mathematics June 2025 Paper 1

This review package covers the standard 8300 non-calculator Paper 1. Foundation has 40 scored parts across 26 printed questions and Higher has 32 parts across 25 questions. Each form has all 80 marks. Each has its own June 2025 formulae sheet, question paper, mark scheme, examiner report and source coordinates. The report bundles link to the official pages and contain empty paragraph arrays. They do not reproduce report text.

| Paper | Tier | Duration | Scored parts | Marks |
| --- | --- | ---: | ---: | ---: |
| `AQA_8300_2025_JUNE_1F` | Foundation | 90 minutes | 40 | 80/80 |
| `AQA_8300_2025_JUNE_1H` | Higher | 90 minutes | 32 | 80/80 |

The two forms retain their own printed identities, mark schemes and topic/tier attribution. Alternate methods on one scheme remain choices within a single part cap. Linked dependencies use only parts from their printed form, in order. A shared graph or figure can appear as context without adding a scored part. The source checks include the two separate Higher Question 12 scheme pages, Foundation Question 4's graph axis and Higher Question 17's probability tree.

Other June components, November papers, other series and modified editions are outside this review. Draft #229 remains the pinned record of the earlier partial slices. This archive sits under the deployment exclusion in `.assetsignore`. The registry files included in the overlay are proposed fragments. They do not update a school mapping or live selection. AI marking requires a separate source-evidence and calibration decision.

## Reproduce the review

- `official-sources.json` lists the eight publisher documents with exact URLs and SHA-256 digests. Keep downloaded PDFs in a separate, local source directory.
- `node data/imports/aqa-8300-june-paper1-review/qa/materialize.mjs` verifies the overlay files. Pass a separate disposable app checkout to place the same bytes at their original paths. This leaves shared registry files untouched.
- Run `qa/check-source-parts.py SOURCE_PDF_DIR OVERLAY/data/packs/aqagcsemaths official-sources.json` with PyMuPDF. It compares every printed label and tariff, scheme-label coordinates and both source hashes, and checks the report page references and the tier-specific formulae sheet links.
- The independent crop reconstruction uses `audit_gcse.py` from #220 with `--paper AQA_8300_2025_JUNE_1F --paper AQA_8300_2025_JUNE_1H aqagcsemaths` in the disposable checkout. Review data for exact crops and alternative mark paths is inside the overlay.
- In the materialized app checkout with Playwright installed, run `node tools/aqagcsemaths/june-smoke.mjs`. The test uses a disposable demo account and intercepts the proposed registry responses. It tests both tiers through the individual, complete timed-paper and custom test routes, then saves and reloads a custom test review for each tier. `qa/browser-checks.txt` records the independent local result.

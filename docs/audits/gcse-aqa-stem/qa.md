# QA evidence

Baseline `e469910bda0e3fbb0e7f19c3adabe9691d21e67d` on 4 December 2026. The audit changes are confined to this directory, `tools/aqa-gcse-source-audit/` and its focused synthetic test. The internal files are outside the deployed asset set. There are no AQA STEM additions to the public course, paper, pack or report registries.

## Inventory and series coverage

Recreate and compare the publisher-link snapshot and derived series coverage from the repository root. A fresh snapshot can change with publisher listings. The source fetch requests public assessment catalogue HTML. It records AQA's document URLs and publisher hashes.

```sh
audit=docs/audits/gcse-aqa-stem
tools=tools/aqa-gcse-source-audit
python3 "$tools/discover.py" --as-of 2026-12-04 |
    diff -u "$audit/official-resources.json" -
python3 "$tools/coverage.py" "$audit/official-resources.json" "$audit/release-holds.json" |
    diff -u "$audit/series-coverage.json" -
git diff --check e469910bda0e3fbb0e7f19c3adabe9691d21e67d HEAD
```

The snapshot records 2,163 catalogue associations covering 2,154 unique public document URLs across the six candidate specifications and the separate Synergy comparison. The June 2025 catalogue identifies all 34 expected standard target forms and eight Synergy forms, with question paper, marking scheme and report coverage. Computer Science shares Paper 1 schemes and reports across three language variants. Component and series checks identify redactions, gaps and catalogue/filename disagreements. The subject notes record the subset checked against PDF covers, parts, source pages or publisher checksums. No third-party question assets are packaged.

A two-pass HEAD check verified all 2,154 retained URLs as HTTP 200 PDF at their canonical AQA routes. The initial sweep found 1,207 accessible PDFs, 59 access-denied redirects and 947 rate-limited requests. The lower-rate second pass verified the remaining public links. Neither pass followed redirects or read PDF bodies. The review also verified 63 additional official supporting links. The nine repeated URL associations belong to eight shared documents. They preserve each catalogue qualification, including 8462, 8464 and 8465 for the common sample periodic table. The 8525 Paper 2 specimen pairs retain independent edition keys.

## Synthetic import preflight

```sh
node --test tests/aqa-gcse-import-validation.test.mjs
node tools/aqa-gcse-source-audit/validate-import.mjs path/to/staged-import.json
```

The preflight consumes staged native `packs`, their specification trees in `specs`, and independently verified `documents` and `reviews`. The executable synthetic fixture shows the format. A source document has a full-file URL, checksum, page count and explicit qualification, series, component, edition and variant applicability. Reviews match the paper and scheme, printed part caps, prompt and scheme pages, earlier diagram or context pages, dependencies and examiner-report scope. Paper references carry their own kind and applicability. Linked cards reuse the app's grouping in the synthetic check. An optional shared-asset group checks reviewed prompt, scheme and context digests across two tiers of a single specification while preserving both occurrence IDs. Separate and Combined Science question assets cannot share that group. The metadata preflight reads no source PDFs and creates no runtime assets or registrations. It is one gate for a later authorised import alongside source-pixel, licence and student-mode checks.

## Student entry point checks

From a complete checkout with repository Playwright and a Chrome or Chromium executable, run `npm start` in one terminal. In another terminal, run:

```sh
export AUDIT_URL=http://localhost:5173
for suite in gcsemaths-bank gcsebio-bank gcsechem-bank gcsephys-bank gcsecs-bank \
    test-builder-topics stem-evidence-repairs
do
    node "tools/browser-$suite.cjs" || break
done
```

| Existing control | Local Chromium result |
| --- | --- |
| Edexcel 1MA1 | 60 booklets and 2,138 unit records, both tier filters, question and mark-scheme pixels |
| Edexcel 1BI0 | 24 booklets and 1,239 unit records, both tiers and source images |
| Edexcel 1CH0 | 24 booklets and 1,253 unit records, both tiers and source images |
| Edexcel 1PH0 | 24 booklets and 1,185 unit records, both tiers and source images |
| Edexcel 1SC0 | 72 booklets and 2,221 unit records, both tiers and source images across the three science controls |
| OCR J277 | 10 booklets and 282 unit records, code listing, shared context, official schemes and the paper route |

All six passed their existing checks at 320, 390, 768 and 1440 CSS pixels using isolated browser sessions. The Build a Test topic checklist retained per-test edits. The existing A-level Physics comparison passed linked prerequisite ordering, self-marking and saved review at 5/6. The existing OCR MEI full-paper check displayed the official answer booklet link and axes. The production `/data/subjects.json` request returned HTTP 200 and contained all six baseline controls. The six proposed AQA banks have no production or test entries, so their interactive modes, per-part rendering, scoring, report resolver and saved review require a future permitted pilot.

The Edexcel A-level Maths reference passed its existing Chromium check. The raw Edexcel A-level Biology script expects 1,950 groups from its pack records, while the existing eligibility gate returns 1,939. All 11 omitted units are `EDX_9BN0_2025_JUNE_03_Q08_U01` through `Q08_U11`, with the required article recorded as restricted. A follow-up ran the same browser assertions with expected counts based on the existing `testPool` eligibility rule. It passed qualification and content-year filtering, source and scheme images, saved zero after reload, available article context, and all four viewports. The shipped comparison script and learner code were left intact.

## Repository controls

- `npm test` passed 998 of 999 tests with one skip and zero failures after hydrating tracked checkout assets and supplying pinned Chrome for Testing.
- `npm run validate` checked 62 subjects, 2,414 papers and 38,079 questions with zero errors and 197 baseline warnings.
- The nine targeted GCSE bank, tier, report and deployment test files passed all 58 checks.
- `node --test tests/site-size.test.mjs` passed both checks with the complete checkout. The deployment contained 6,587 eligible asset files. The largest was 10,400,789 bytes, under the existing 25 MiB cap.

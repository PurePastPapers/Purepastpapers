# OCR Psychology H567 reviewed Practice

Apply `data/imports/ocrpsychology/reviewed-practice-fragment.json` after the H567 archive from PR #191. Set the named qualification's Practice modes from the fragment, add its four pack entries to the active pack index, and add the four report entries to the active report index. Keep the archive entries and their official PDF fallbacks. The original candidate index still has all 18 packs disabled; the reviewed fragment lists the only four additions approved here.

| Official live paper | Scored parts offered | Marks per sitting | Report question headings | Report entries including overviews |
| --- | ---: | ---: | ---: | ---: |
| June 2023 H567/02 Core studies | 20 | 105 | 20 | 23 |
| June 2024 H567/03 Applied psychology | 19 | 105 | 18 | 24 |
| June 2025 H567/01 Research methods | 35 | 90 | 19 | 22 |
| June 2025 H567/03 Applied psychology | 19 | 105 | 19 | 25 |

The two Applied papers offer all four options, with two selected per sitting. The 19 offered parts become 13 scored parts in any sitting. The report records contain 186 scoped passages across 94 entries, including 76 question headings. When OCR discusses two parts together, the site shows shared feedback. Candidate scripts and some exemplar-specific commentary stay in the original PDFs. The indexed excerpts preserve printed section, option and part boundaries.

## Verification

- Compared all 93 staged question and scheme images with the original OCR papers, including the shared article and data tables, available exemplars, and option rubrics. Rechecked repaired images against the source. Corrections include June 2023 Q4(b)(i) and Q6(b) continuations, June 2025 Research methods prompt bleed in 12 schemes, the June 2024 and 2025 Applied Q8(c) appendix boundaries, and the June 2025 Applied Q3 table border.
- Verified that June 2023 Q7(f), June 2024 Applied Q3(b), and June 2025 Research methods Q26(b) depend on the learner's answer to the specified earlier part. Other siblings use source context without adding marks. June 2024 Q3(b)'s official tariff includes the same-treatment condition.
- Local Chromium loaded the regular application with the exact reviewed fragment. Individual Questions exercised all three linked groups and an independently scoped sibling with its full source context. Build a Test recorded and displayed self-marked results. Each complete paper ran from the official-paper page through the countdown, ordered answer fields and exact total, then self-marking and Review. Each Applied run rejected one option and accepted two. The validator checked all six option pairs. The two article-redacted papers retained their official PDFs in the preview.
- `node tools/ocrhum/validate_h567.mjs .` checks the 93 reviewed parts against the explicit manifest and validates schemas, source provenance, WebP digests, report targets, dependencies, and all paper permutations. The 373 other staged question units retain their existing review status. The 12 article-dependent parts remain excluded.

June 2024 H567/01 remains outside this tranche. Its audit found Q26's missing plotting grid, incomplete or overlapping scheme guidance around Q24–26, Q29(a) and Q30, next-prompt text on Q21(a), Q22, Q29(b) and Q31(a), and a misassigned Q32(b) scheme. The earlier H567 papers and the remaining examiner-report scopes still need complete verification. No production deployment was performed from this branch.

Rebuild from the verified official source cache with `python -m tools.ocrhum.inspect_h567 CACHE/sources --output AUDIT.json --private-review-packets PACKETS`, then `python -m tools.ocrhum.build_h567 CACHE/sources PACKETS --reviewed --output STAGE`. To rerun the browser exercise, serve the worktree with `node tools/serve.mjs` and run `OCR_REVIEWED=1 AUDIT_URL=http://localhost:5173 node tools/ocrhum/browser.cjs H567` with Playwright Chromium installed.

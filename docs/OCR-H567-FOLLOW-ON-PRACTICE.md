# OCR H567 Practice follow-on

Apply `data/imports/ocrpsychology/reviewed-practice-follow-on-fragment.json` after the five-paper activation from PR #204. The follow-on fragment lists five additional live-paper packs and their report entries. Existing archives and the original PDF links remain available.

| OCR live paper | Scored parts offered | Marks per sitting | Report entries |
| --- | ---: | ---: | ---: |
| June 2022 H567/01 Research methods | 40 | 90 | 43 |
| June 2022 H567/02 Core studies | 22 | 105 | 25 |
| June 2022 H567/03 Applied psychology | 20 | 105 | 21 |
| June 2023 H567/01 Research methods | 38 | 90 | 41 |
| June 2023 H567/03 Applied psychology | 18 | 105 | 20 |
| Total | 138 | | 150 |

The 150 report entries include 137 question headings and contain 222 source-backed paragraphs. Publisher PDF links cover candidate scripts and exemplar commentary beyond the excerpts. The global report index updates only the counts for these five already indexed files.

## Source verification

- June 2022 Research methods restores the published gesture table, the expected-frequency table and the complete critical-values extract. The exact scheme includes the alternative Q28 pie charts across three pages and the answer for Q33(b). June 2022 Core studies restores Q6(e) and Q7(b) continuation guidance and assigns each Q7(c) scoring band its own crop with the shared notes.
- June 2023 Research methods restores all ten shared ratings and rankings and removes next-prompt content from 16 schemes. Its genuine answer dependencies follow the printed prompts for Q24, Q27–28, and Q30. The full runner preserves the original paper order and the practice group exposes prerequisite answers where needed.
- Both Applied papers retain four routes with two selected per sitting. Repaired part (c) images include the matching question row and shared Appendix 3. Some seams retain small fragments of printed page headers. The source comparisons verified the complete rubric text and level bands.

## Acceptance

Local Chromium opened Individual Questions, displayed required context and linked answers, and verified scheme and feedback panels. It completed Build a Test self-marking and review, and all five official timed sittings through saved marks. It rejected an invalid one-option Applied selection and checked the scored IDs and marks for a valid pair. The H567 validator checks all six Applied pairs, provenance, asset digests and report scopes. The global report-index test verifies all registered files with the existing assertion.

The original 12 H567 parts requiring publisher-redacted source articles stay excluded. The 195 other staged parts outside these two reviewed rollouts require complete source and browser review.

Rebuild with `python -m tools.ocrhum.inspect_h567 CACHE/sources --output AUDIT.json --private-review-packets PACKETS` followed by `python -m tools.ocrhum.build_h567 CACHE/sources PACKETS --follow-on --output STAGE`. Run the browser smoke with `OCR_FOLLOW_ON=1 AUDIT_URL=http://localhost:5173 node tools/ocrhum/browser.cjs H567` while the worktree is served locally with Playwright Chromium available.

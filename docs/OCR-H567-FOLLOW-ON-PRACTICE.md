# OCR H567 Practice follow-on

Apply `data/imports/ocrpsychology/reviewed-practice-follow-on-fragment.json` after the five-paper activation from PR #204. The follow-on fragment lists ten additional live-paper packs and their available report entries. Existing archives and the original PDF links remain available.

| OCR live paper | Scored parts offered | Marks per sitting | Report entries |
| --- | ---: | ---: | ---: |
| Autumn 2021 H567/01 Research methods | 40 | 90 | 0 |
| Autumn 2021 H567/02 Core studies | 24 | 105 | 0 |
| Autumn 2021 H567/03 Applied psychology | 19 | 105 | 0 |
| June 2022 H567/01 Research methods | 40 | 90 | 43 |
| June 2022 H567/02 Core studies | 22 | 105 | 25 |
| June 2022 H567/03 Applied psychology | 20 | 105 | 21 |
| June 2023 H567/01 Research methods | 38 | 90 | 41 |
| June 2023 H567/03 Applied psychology | 18 | 105 | 20 |
| June 2024 H567/02 Core studies | 18 | 70 available of 105 | 20 |
| June 2025 H567/02 Core studies | 15 | 70 available of 105 | 17 |
| Total | 254 | | 187 |

The 187 report entries include 170 question headings and contain 296 source-backed paragraphs. The public autumn 2021 archive supplies no verified examiner reports. Publisher PDF links cover candidate scripts and exemplar commentary beyond the excerpts. The report index updates five section counts. The two partial-paper reports keep their original counts.

## Source verification

- The autumn 2021 Research methods scheme crops retain the exact final rows, and the shared results table includes its complete printed border and data. Core studies restores six incomplete schemes and shows OCR’s official wording correction directly on Q7(e). Links to prerequisites preserve the candidate’s prior answers. The other context notes name the printed study for Q1 and Q3 without requiring an answer to another part.
- The available June 2024 and 2025 Core studies questions total 70 marks in each paper. OCR’s public PDFs omit the articles for 2024 Q11(a)–(f) and 2025 Q10(a)–(f). Those twelve slots and associated report entries are excluded. Each official paper and scheme remains downloadable, and the archive displays the incomplete total. The timed interactive sitting remains unavailable for each incomplete paper.
- June 2022 Research methods restores the published gesture table, the expected-frequency table and the complete critical-values extract. The exact scheme includes the alternative Q28 pie charts across three pages and the answer for Q33(b). June 2022 Core studies restores Q6(e) and Q7(b) continuation guidance and assigns each Q7(c) scoring band its own crop with the shared notes.
- June 2023 Research methods restores all ten shared ratings and rankings and removes next-prompt content from 16 schemes. Its genuine answer dependencies follow the printed prompts for Q24, Q27–28, and Q30. The full runner preserves the original paper order and the practice group exposes prerequisite answers where needed.
- All three Applied papers retain four routes with two selected per sitting. Repaired part (c) images include the matching question row and shared Appendix 3. Some seams retain small fragments of printed page headers. The source comparisons verified the complete rubric text and level bands.

## Acceptance

Local Chromium opened Individual Questions, displayed required context and linked answers, and verified scheme and feedback panels. It completed Build a Test self-marking and review, and all eight complete timed sittings through saved marks. It also verified the two 70-mark partial-paper displays and the official download fallbacks. It rejected an invalid one-option Applied selection and checked the scored IDs and marks for a valid pair. The H567 validator checks all six Applied pairs, provenance, asset digests and report scopes. The global report-index test verifies all registered files with the existing assertion.

Together with PR #204, these packs cover all 387 verifiable live-paper question units in the source inventory. The 79 official specimen parts remain staged. Research methods Q25 needs its required design features and Q32 needs the original experiment context and an exact scheme. Core studies Q12(d) and Q13(b)–(d) need their missing scheme continuations. Applied psychology part (c) crops need their exact appendix boundaries. A separate specimen activation needs visual rechecks and the same browser tests.

Rebuild with `python -m tools.ocrhum.inspect_h567 CACHE/sources --output AUDIT.json --private-review-packets PACKETS` followed by `python -m tools.ocrhum.build_h567 CACHE/sources PACKETS --follow-on --output STAGE`. Run the browser smoke with `OCR_FOLLOW_ON=1 AUDIT_URL=http://localhost:5173 node tools/ocrhum/browser.cjs H567` while the worktree is served locally with Playwright Chromium available.

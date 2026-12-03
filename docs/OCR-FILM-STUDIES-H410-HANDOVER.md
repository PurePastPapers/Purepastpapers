# OCR A-level Film Studies H410

OCR H410 (603/1120/4) had 573 June 2026 A-level candidates and Eduqas Film Studies had 6,839 in the official provisional results. This adds the separate OCR route alongside the established Eduqas offer. The qualification has two 105-mark written papers, each two hours and 35% of H410. Making Short Film H410/03 or H410/04 is the remaining 30% and is non-exam assessment. AS H010 is a separate qualification and is outside these counts. [OCR results](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf) · [Eduqas results](https://www.eduqas.co.uk/media/b2sjrr2n/gce-eduqas-a-level-provisional-results-june-2026.pdf) · [OCR H410 specification](https://www.ocr.org.uk/Images/316666-specification-accredited-a-level-gce-film-studies-h410.pdf)

## Coverage

| Public source | Components | Scored alternatives | Reports | Question-specific feedback |
| --- | ---: | ---: | ---: | ---: |
| October 2021 and June 2022–2025 | 10 | 85 | 8 | 68 |
| Official samples | 3 | 27 | 0 | 0 |
| Total | 13 | 112 | 8 | 68 |

The expected post-reform archive contains 16 written components across the evidenced live sittings through June 2026. OCR’s public assessment tab provides 10 of those components and 3 samples. The 2021 public catalogue says November, while official covers, page footers and the modified booklet names say October. The two paired schemes are titled November 2021 and reproduce those October papers’ questions. June 2019, November 2020 and June 2026 have evidence of live sittings, but their paired OCR question papers and schemes were not on the public assessment tab. Only third-party copies surfaced for the two older series, and a publisher-hosted or authenticated archive set was not verified. June 2020 and June 2021 regular exams were cancelled. Public October 2021 examiner reports were not listed. The primary inventory lists these gaps and checksum-bound public sources. Four modified ZIPs contain 16 reflowed A4 18-point and 24-point copies of the same sittings. All 16 were compared against the corresponding standard-paper prompts and link from their papers. The three matching annotated sample presentations and four public Making Short Film moderators’ reports also have official source links. [OCR public assessment catalogue](https://www.ocr.org.uk/qualifications/as-and-a-level/film-studies-h010-h410-from-2017/assessment/) · [OCR grade boundaries archive](https://www.ocr.org.uk/administration/grade-boundaries/grade-boundaries-archive/grade-boundaries-archive.aspx)

Paper 1 requires Q1, Q2 and Q5 plus one from Q3–4 and one from Q6–7. Paper 2 requires one from Q1–2, one from Q3–4 and one from the studied ideology theme’s pair (Q5–6, Q7–8 or Q9–10). All choice routes count exactly 105 marks. The bank has single-tariff essays or responses, with no genuine dependent subparts. It displays the original print crop, the unscored set-film table applicable to the prompt, and the original paper link. Standalone practice and custom tests use each selected response’s original tariff. The full-paper chooser preserves the official optional routes.

The historical Film History list changes from Birth of a Nation to Wings for assessment from June 2023. Critical Approaches changes the contemporary and ideology lists for first teaching in 2026 and first assessment in 2028. Each source preserves its own printed lists. The pre-2028 and revised Paper 2 samples have overlapping prompts but different prescribed film context and are distinct official sample versions. Both samples are explicitly labelled. The Paper 1 sample supplied today uses Wings. Each response retains the constraints for the exact number, period, country or group of films in the printed prompt and source rubric. Study films are expected prior viewing. No third-party films, stills or candidate script images are hosted. Exam questions and schemes are owner-authorized public OCR content, with film and archived script material referenced only through original documents.

## Marking and feedback

Lossless WebP images reproduce the paper wording and mark tariffs, scoped indicative guidance, and complete applicable grids, including genuinely shared grids. The scheme clips stop at the boundary of the next option on same-page spreads. In-app links point to the original indicative content and grid pages. The normal source-PDF path provides a fallback. Reports preserve the OCR headings and scope. Section-wide commentary is labelled as such, and example script images link to OCR’s PDF. Reviewed spec tags are the printed sections in 2c and 2d, with the three named ideology routes separately searchable within 2d C. The bank has no inferred textbook mappings or teaching-year assignments. Difficulty labels reflect the assessment demand and are editorial metadata. Teacher review was outside this import.

## Integration

Append the entry in `data/imports/ocrfilm/catalogue-fragment.json` to the subject catalogue and seed source. Add the 13 subject entries in `pack-index-fragment.json` to `data/packs/index.json` and merge the eight keyed `report-index-fragment.json` entries into `data/reports/index.json`. The bank branch does not edit these shared indexes. The base arrays in `data/papers` and `data/questions` are load prerequisites. Scope rules, timed and untimed entry points, assets and exports use the existing app. The assets are lazy per booklet under `data/ocrfilm-assets`. The downloader uses public OCR URLs in `inventory.json`, verifies the recorded digest and refuses revised sources until the coordinates and text have been reviewed.

```sh
python3 tools/ocrfilm/build.py --cache /path/to/ocr-cache --fetch
python3 tools/ocrfilm/reports.py --cache /path/to/ocr-cache --fetch
node --test tests/ocrfilm/bank.test.mjs
```

Extraction uses PyMuPDF and Pillow, and the download option uses curl. The `--output` argument supports building into a parallel directory for bytewise review. Keep PDF downloads in the external cache and commit only the question packs, asset bundles, scoped feedback and reproducible inventory.

## Verification evidence

- The five OCR tests plus three existing Eduqas Film tests passed. Across all 13 OCR papers there are 192 selectable full-paper routes and every route totals exactly 105 marks. All 271 lossless images are verified by digest and each question resolves to its own exact report scope, where published.
- The repository’s full data validator ran with the declarative registration overlay. It checked 50 subjects, 1,965 papers and 33,373 questions with zero errors and 98 warnings about partial coverage elsewhere in the repository. Neither of these two subjects emitted a warning.
- Side-by-side inspection covered June 2024 H410/02 Q8 (PDF page 5) for the number, comparison wording and tariff, June 2023 H410/01 Q3 for the Q4 boundary on scheme PDF page 13 and continuation of the shared grid on pages 15–16, the revised H410/02 sample British and US table on PDF page 4, and June 2024 H410/02 Q9 examiner feedback starting after Q8 on PDF page 18.
- The final crop-coordinate check verified all 348 scheme regions against text coordinates. No in-page words were clipped at a horizontal crop edge.
- Chromium exercised the original-pixel question, set-film table and exact Q8 scheme and feedback, and saved 7/35. It downloaded a question-only PDF and a combined PDF and checked the opt-in scheme section using `pdftotext`. It started, self-marked and saved a timed test review. For June 2024 Paper 2 it checked the official PDF links and that the full-paper chooser kept Q2, Q3 and Q8. It confirmed that Fine Art opens OCR resources with no written test and existing Eduqas Film paper cards load. Use `OCR_FILM_PREVIEW=1 node tools/ocrfilm/browser.cjs` before integration, or omit the flag once the shared entries are activated.

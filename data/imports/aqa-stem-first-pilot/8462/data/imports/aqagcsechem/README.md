# AQA GCSE Chemistry 8462 June 2025 pilot

The pilot covers Question 1 in the four standard-print June 2025 papers. It contains 24 scored parts and 37 marks.

| Component | Tier | Scored parts | Available marks | Full paper marks |
| --- | --- | ---: | ---: | ---: |
| 8462/1F | Foundation | 4 | 7 | 100 |
| 8462/1H | Higher | 7 | 9 | 100 |
| 8462/2F | Foundation | 7 | 10 | 100 |
| 8462/2H | Higher | 6 | 11 | 100 |

Each part has the correct paper and tier, printed mark cap, board-specific specification references, prompt and scheme crops, and full Question 1 context. Practical 7 and 8 references are recorded where printed. The exact paper's version 6 periodic table, full question paper, mark scheme and examiner report point to AQA. Report files contain page links and empty excerpt fields. [AQA assessment catalogue](https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/assessment-resources), [specification](https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/specification).

## Coverage and held material

Question 2 onward for all four components, all other sittings, and modified formats remain outside this pilot. Seven later level-style scheme rows need geometric review. The acknowledgements identify third-party figures in 8462/1H Question 7 and 8462/2F Question 9. The 8462/2H acknowledgement names Figure 8 for a butane image. The published booklet labels the relevant hydrocarbon model Figure 2. Both Questions 2 and 8 remain held pending reconciliation. The June 2026 papers, schemes and reports are scheduled for public release on 9 July 2027. [June 2025 acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF), [publication schedule](https://www.aqa.org.uk/exams-administration/exams/whats-available-when).

Visual QA restored the sentence below the choice box on 8462/2F part 01.7, corrected matching and tick-box boundaries, and retained the complete preceding Table 1 for 8462/2H parts 01.5 and 01.6. Part 01.5 supplies the masses and equation, so its score is independent of 01.4. The four complete source booklets reconciled to their printed 100-mark totals.

## Replay

Use a local unpublished checkout and a cache outside Git. [Source and coverage inventory](pilot-coverage.json), [integration fragments](integration-fragments.json), [deterministic file digests](local-replay-digests.json).

```sh
PYTHONDONTWRITEBYTECODE=1 python -m tools.aqagcsechem.pilot --fetch --sources PATH_TO_CACHE --output .
node tools/aqagcsechem/verify-pilot.mjs
node tools/aqagcsechem/browser-pilot.mjs
```

The builder uses PyMuPDF and Pillow. The Playwright check accepts `PPP_CHROME_PATH` or `PPP_CHROME_MODULE` for an existing Chromium installation. It applies the integration fragments through in-memory requests and leaves shared registry files untouched.

Static QA found 63 checksum-matched lossless crops, 24 exact part-level report links, zero schema errors and the four expected partial-coverage warnings. Chromium passed the catalogue's AQA and Foundation selection, Individual Questions tier counts (11 and 13), example question and mark-scheme crops, periodic table and report links, Build a Test through self-marking and completed review, and the partial Past Papers screen. AI marking and production integration remain unverified. The source PDFs and generated crop bundles are outside this local checkpoint.

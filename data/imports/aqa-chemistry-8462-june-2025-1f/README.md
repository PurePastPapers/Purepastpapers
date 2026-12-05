# AQA GCSE Chemistry 8462 June 2025 Paper 1 Foundation

Staging package for `AQA_8462_2025_JUNE_1F`. Questions 1–10 are complete, with 60 scored parts and 100 total marks. All four original Question 1 records and their crop bytes match the #229 checkpoint. This package retains the original paper and part IDs.

Every scored part matches its exact official question and mark scheme. Printed question totals match both sources. The level-of-response schemes for 07.2 and 09.3 are pinned to physical scheme pages 20 and 26, with maxima of six and four marks. All 60 examiner report links use the correct printed part and physical page. The original version 6 periodic table is linked. The 158 crop files are packaged as a single lossless WebP catalogue. [Official assessment catalogue](https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/assessment-resources).

Visual review restored the image-only fifth answer choice in 07.1, restored prompt continuations and tick or matching boxes below the printed tariff, and attached the aluminium electrolysis introduction to its own context. Part 04.5 supplies all data needed for its mean calculation. Its four marks are independent of the method improvement asked in 04.4. The official QP, MS, insert and report hashes and URLs are in [coverage.json](coverage.json). [Output file checksums](digests.json).

The other June 2025 components remain partial. 1H Question 7 and 2F Question 9 have identified third-party images. The credited 2F Figure 8 on physical page 30 and 2H Figure 2 on physical page 6 contain the same embedded butane raster (digest `1008087ef194681b06826f284edfa044`, 1557×1144 pixels). The distinct 2H Figure 8 on physical page 24 is a plotted image despite the acknowledgement's figure-number discrepancy. The confirmed 2H Question 2 hold prevents full coverage. Further review of 2H, including Question 8, is outside this package. [AQA June 2025 copyright acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF).

## QA and reproduction

The separate reconstruction passed with zero findings across 60 question crops, 60 scheme crops, 46 stem references and 158 decoded assets. The local app passed Foundation enrolment, Individual Questions and its source controls, a Build a Test preview of 60 distinct parts at 100 attainable marks, self-marked completed review, and the ordinary complete Past Paper route. This package contains source page links with no copied report prose. Runtime registries remain with the integrator.

Run in a local checkout. `PILOT_DATA_PATH` is the Chemistry data directory inside #229, staged under `data/imports/aqa-stem-first-pilot/8462/data` at commit `67a2e9ec46c2e98f75a63fb5c4c6ce82fcc5bdc3`. `SOURCE_CACHE_PATH` contains the four SHA-256-pinned official PDFs under `8462/` and `ack-jun25.pdf` at its root. Their exact URLs and filenames are in `coverage.json`, with the acknowledgement linked above.

```sh
PYTHONDONTWRITEBYTECODE=1 python -m tools.aqagcsechem.full_1f --sources SOURCE_CACHE_PATH --pilot PILOT_DATA_PATH
PPP_CHEM_PILOT=PILOT_DATA_PATH node tools/aqagcsechem/check_full_1f.mjs
```

The browser replay uses in-memory integration fragments. Set `PPP_CHROME_PATH` or `PPP_CHROME_MODULE` for an existing compatible Chromium, or `PPP_SKIP_BROWSER=1` for deterministic checks only.

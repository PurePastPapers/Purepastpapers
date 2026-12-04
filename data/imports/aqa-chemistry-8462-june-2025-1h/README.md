# AQA GCSE Chemistry 8462 June 2025 Paper 1 Higher

This partial staging package covers all 43 eligible parts of `AQA_8462_2025_JUNE_1H`, worth 89 of the paper's 100 marks. The four official parts of Question 7 total 11 marks and are held in full. Their identities, caps, and official source links are recorded in [coverage.json](coverage.json). The original AQA question paper, mark scheme, examiner report, and version 6 periodic table remain linked. [Official assessment catalogue](https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/assessment-resources), [June 2025 acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF).

The seven existing Question 1 records and their crop bytes match the earlier staged Higher pilot. Questions 2–6 and 8–9 retain their own printed part marks, exact Higher paper attribution, and physical-page question, scheme and report links. The level-of-response marking bands in 02.3 and 09.1 are pinned to their printed caps of four and six. The five-mark 09.2 scheme includes the additional marking approach on physical page 30. That calculation supplies its own measurements and equation, so it is scored independently of 09.1. The 119 crops are lossless WebP images. The report artifact contains page links and empty excerpt fields.

The package exposes a partial mark total and no interactive full-paper sitting. The held question has no scored records or packaged paper, scheme, stem, or report-content crops. The builder rejects any generated question region on physical question pages 20–22 and any scheme region on physical scheme pages 21–23. The official external links lead to the publisher's documents. [Output hashes](digests.json).

## QA and reproduction

The independent printed ledger found 47 official parts and 100 marks, including 4 held parts and 11 held marks, with 43 parts and 89 marks available. Independent reconstruction found zero issues across all 43 question crops, 43 scheme crops, 31 stem references and 119 decoded assets. Visual checks covered every eligible parent and its marking guidance. Static QA found zero schema errors and one expected partial-coverage warning. Chromium verified Higher enrolment, 43 results in Individual Questions, official question and scheme crops and source links, a Build a Test preview with 43 unique parts and 89 possible marks, self-marked review, and Past Papers showing the specific hold and no full-sitting action.

Run in a local checkout. `PILOT_DATA_PATH` is the Chemistry data directory inside #229, staged at `data/imports/aqa-stem-first-pilot/8462/data` at commit `67a2e9ec46c2e98f75a63fb5c4c6ce82fcc5bdc3`. `SOURCE_CACHE_PATH` contains the SHA-256-pinned public PDFs under `8462/` and the official `ack-jun25.pdf` at its root.

```sh
PYTHONDONTWRITEBYTECODE=1 python -m tools.aqagcsechem.review_1h --sources SOURCE_CACHE_PATH --pilot PILOT_DATA_PATH
PPP_CHEM_PILOT=PILOT_DATA_PATH node tools/aqagcsechem/check_review_1h.mjs
```

The browser check applies integration fragments in memory. Set `PPP_CHROME_PATH` or `PPP_CHROME_MODULE` for a compatible local Chromium. Set `PPP_SKIP_BROWSER=1` to replay the static checks alone.

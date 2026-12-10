# June 2025 AQA Trilogy Biology staging review

This package contains **96 assessed parts** from the four standard GCSE Combined Science: Trilogy Biology papers. Each form keeps its original 70-mark total, 75-minute duration, exact AQA paper ID and tier. All four are partial in the learner app. [AQA assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

| AQA component | Reviewed parts and available marks | Copyright hold | Separate content hold |
| --- | --- | --- | --- |
| 8464/B/1F | 31 parts · 57/70 | Q02, Figure 6 · 9 parts, 13 marks | — |
| 8464/B/1H | 19 parts · 41/70 | Q05, Figure 6, and Q06, Figure 7 · 10 parts, 29 marks | — |
| 8464/B/2F | 23 parts · 42/70 | Q02, Figure 2, and Q04, Figure 5 · 18 parts, 28 marks | — |
| 8464/B/2H | 23 parts · 55/70 | Q05, Figure 5 · 6 parts, 11 marks | 04.1 · 4 marks, practical genetic engineering |

The acknowledgements booklet’s page 34 identifies the credited figures under the printed 8464 component codes. The source ledger records each caption’s exact question-paper page. Every credited group is held whole. On Higher Paper 2, region guards also exclude 04.1 and its required practical-engineering material. Parts 04.2–04.5 remain independent of the held item. The standard-form cap accounting assigns every one of the 140 printed parts to review or a stated hold. Modified-format papers are outside this stage. [Copyright acknowledgements booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF#page=34) · [Coverage ledger](data/imports/aqatrilogy/biology-coverage.json)

Foundation Paper 1 part 04.3 uses the original heart-rate graph and can be answered independently of 04.2. Part 04.5 links to its plotting grid in the original PDF. Higher Paper 1 part 03.1 keeps all four cylinder choices, and 03.2 uses the original apparatus, method and graph. Foundation Paper 2 keeps 03.5 and 03.6 in order because AQA allows error carried forward from the mean in 03.5. Both retain their individual caps and share Table 2. The Paper 2 genetic and fieldwork variants retain their printed figure numbers, tier-specific prompts and schemes.

There are 93 exact part-level examiner report links. The Foundation Paper 1 report omits separate headings for 03.6, 03.7 and 04.6. Those use the official whole-question headings on pages 10, 10 and 11 respectively. Study reports carry only link metadata. The official question paper, mark scheme and complete report remain accessible from the paper record. [Pinned official source register](../../../tools/aqatrilogybiology/sources.json)

## Reproduce the review

The branch is based directly on `891daba6251189ed44595f3dbf9860ba7e46b435`. Its nested paths follow the native format and are excluded from deployment alongside the board-only review tools. The package uses the same `AQA_GCSE_COMBSCI_8464` subject and exact common specification as the existing Trilogy Chemistry review. Integration should combine the papers and report entries by exact ID under that subject. This preview supplies the Biology fragments in isolation.

The existing source cache contains the 12 verified standard Biology question papers, mark schemes and examiner reports and the official acknowledgement booklet. The source tool validates the publisher SHA-1, reviewed SHA-256, file size, component and document cover before processing. All package material stays under the excluded directory.

```sh
python -m tools.aqatrilogybiology.build --cache /path/to/verified-trilogy-source-cache
python -m tools.aqatrilogybiology.check_geometry --cache /path/to/verified-trilogy-source-cache
node tools/aqatrilogybiology/check-pilot.mjs
sha256sum -c data/imports/aqa-trilogy-8464-june-2025-biology/SHA256SUMS
python tools/boards/preview.py --fragments data/imports/aqa-trilogy-8464-june-2025-biology/data/imports/aqatrilogy --port 5195
```

Run `node tools/aqatrilogybiology/browser-pilot.cjs` in a second terminal. The browser test uses a local demo profile and loopback requests. It checks the filtered Individual Questions view, scheme and context pixels, exact examiner report pages, the linked Foundation pair, partial-paper detail, Build a Test, self-marking and saved review for all four forms. Set `CHROME_PATH` and `PLAYWRIGHT_MODULE` for a separately installed browser. Include the baseline catalogue, pack and report indexes and curriculum files when using a sparse checkout.

The read-only geometry check reconstructs 235 lossless WebP assets and confirms the exact prompt labels, tariffs and scheme rows. Final checks passed for all four native schemas, the expected partial-coverage warnings and every staged digest. [Artifact checksums](SHA256SUMS)

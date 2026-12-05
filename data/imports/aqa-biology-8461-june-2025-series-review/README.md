# AQA GCSE Biology 8461 · June 2025 staged review

This review bundles **108 scored parts across four partial forms**. Each official form retains its 100-mark cap, 105-minute duration, exact tier and source links. The staged marks appear in Individual Questions and Build a Test. The learner app disables full sittings for each form. [AQA Biology assessment resources](https://www.aqa.org.uk/subjects/biology/gcse/biology-8461/assessment-resources)

| Form | Reviewed questions and marks | Credited question groups | Other holds or deferred marks |
| --- | --- | --- | --- |
| 8461/1F | Q01–04, Q06–08 · 45 parts · 84/100 | Q05, Figure 8 · 16 marks | — |
| 8461/1H | Q01–05, eligible parts of Q07–08 · 42 parts · 85/100 | Q06, Figure 8 · 9 marks | 07.3, 07.4 and 08.4 · 6 marks held for content review |
| 8461/2F | Q02 and Q06 · 13 parts · 20/100 | Q01, Q03, Q08 and Q09, Figures 1, 6, 13 and 14 · 38 marks | Q04, Q05, Q07 and Q10 · 42 marks awaiting review |
| 8461/2H | Q03 and Q05 · 8 parts · 22/100 | Q01, Q02, Q06 and Q08, Figures 1, 2, 6 and 8 · 48 marks | Q04, Q07 and Q09 · 30 marks awaiting review |

AQA’s acknowledgements identify the credited figures. Every credited question group is held together with its question and scheme images. On 1H, the separate part holds cover the antibody-production diagram and prompt and the bacterial culture counting question. The reviewed 08.3 context uses the results graph. The manifest records each part’s disposition, cap and original component. [June 2025 copyright acknowledgements, page 33](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF#page=33) · [Coverage manifest](data/imports/aqagcsebio/coverage.json)

The 2F crops preserve the reflex arc, matching choices, reaction-time method and data, food web, biomass-pyramid choices, and tally table. The 2H crop for 03.2 includes all printed equipment illustrations and the full levels-based scheme. The app puts its linked 03.3 and 03.4 together in order, supplies their common context once, and carries both one-mark caps into saved review. The 2H peat-bog response retains the local and global criteria in the six-mark scheme. The source crop for 1H 01.7 retains the mark scheme’s printed Figure 9 reference and gives the learner **Figure 1** from the Higher question paper. The schemes, report anchors and artwork in both tiers preserve each printed assessment’s identity.

There are 106 exact part-level examiner report anchors. The 1F report omits a separate heading for 04.5 and the 1H report omits one for 07.7. Those two parts use the correctly labelled whole-question headings on pages 7 and 13 respectively. The fragments contain only report link metadata for active parts and their parent questions. [Pinned source and report URLs and digests](../../../tools/aqagcsebiojune25/pilot.json)

## Staging and verification

This package is based directly on `891daba6251189ed44595f3dbf9860ba7e46b435`. Its nested `data/` files follow the app’s native structure. The package directory and its board-only tools are excluded by confirmed-main `.assetsignore`. The 1F pack and report match #237 byte for byte. The #237 Foundation crop catalogue is now included here as `data/aqagcsebio-assets/AQA_8461_2025_JUNE_1F.json`, so this package stands alone and supersedes #237 and #238. Its SHA-256 is `1c7a89316053da0f5c3337996b793f64ba39d01bec1ca0af6116ebe36e537602`. The builder reconstructs that catalogue in temporary scratch storage and verifies the hash. The 16 Q04–05 records and all 39 previously reviewed 1H crop streams match #238 byte for byte.

```sh
python -m tools.aqagcsebiojune25.build --cache /path/to/qp-ms-cache
python -m tools.aqagcsebiojune25.check_geometry --cache /path/to/qp-ms-cache --foundation-assets /path/to/reviewed/1F/catalogue.json
node tools/aqagcsebiojune25/check-pilot.mjs
sha256sum -c data/imports/aqa-biology-8461-june-2025-series-review/SHA256SUMS
python -m tools.aqagcsebiojune25.preview --foundation-assets /path/to/reviewed/1F/catalogue.json
```

Open a second terminal and run `node tools/aqagcsebiojune25/browser-pilot.cjs`. The test uses a disposable local demo profile and loopback requests. It covers distinct tier and paper filters, source context and scheme pixels, report pages, linked-part order, both learner flows, partial-paper controls and saved self-marking. For sparse local checkouts, include the main catalogue, pack and report indexes and the curriculum files. When using a separately installed browser, set `CHROME_PATH` and `PLAYWRIGHT_MODULE`.

The geometry check reads each printed label and tariff, confirms the matching scheme row or level band, and reconstructs 263 lossless assets including the externally supplied 108-crop Foundation control. The official mark total reconciles across all 199 parts. [Checksums](SHA256SUMS)

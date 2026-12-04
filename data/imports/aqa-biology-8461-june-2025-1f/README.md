# AQA GCSE Biology 8461 · June 2025 staging review

This staging branch is based directly on `891daba6251189ed44595f3dbf9860ba7e46b435`. Its nested `data/` tree follows native runtime paths. All ten native files match the locally reviewed commit `bcef893a12d30d6841fc61592e77d27d716e3fe9` byte for byte. `.assetsignore` excludes `/data/imports/*` and `tools` from Cloudflare’s static deployment. The staging tree and its board-only QA tools fall under those exclusions.

Paper 1 Foundation has 45 practice parts across Questions 01–04 and 06–08. The available parts account for **84 of the original 100 marks**. Q05 carries the other 16 marks and is held because AQA credits a third-party figure. Paper 1 Higher and both Paper 2 tiers have official PDF links and resource-only entries. The local preview supplies the catalogue, pack and report registries from isolated fragments.

## Rebuild and check

```sh
python -m tools.aqagcsebio.build --cache ../aqa-8461-pilot-work/sources
python -m tools.aqagcsebio.check_geometry --cache ../aqa-8461-pilot-work/sources
node tools/aqagcsebio/check-pilot.mjs
sha256sum -c data/imports/aqa-biology-8461-june-2025-1f/SHA256SUMS
python tools/boards/preview.py --fragments data/imports/aqa-biology-8461-june-2025-1f/data/imports/aqagcsebio --port 5192
```

Run `node tools/aqagcsebio/browser-pilot.cjs` with the repository’s development Playwright in another terminal. Set `CHROME_PATH` if Chromium is supplied separately. In a sparse checkout, include the baseline catalogue, pack and report indexes, and the curriculum data used by Practice. The browser test uses a disposable demo profile and loopback requests. It checks Individual Questions, the supplied context and paper aids, exact and whole-question report links, four viewport widths, and Build a Test through self-marking and saved review.

The geometry check reads the pinned source regions to confirm all 45 printed part labels and tariffs, the corresponding scheme rows and available context. It reconstructs all 108 lossless WebP assets and matches their stored bytes and SHA-256. All eight original Q01 part records and 17 crop byte streams match the prior checkpoint, `236f2c9`, byte for byte.

## Source coverage and holds

The 12 public June 2025 question paper, mark scheme and examiner report files are pinned to publisher SHA-1 and checked SHA-256. Each form has 100 marks and lasts 105 minutes. All 199 printed parts reconcile to their matching scheme rows. For the two published 1F extended responses, the crops preserve the full mark ranges and the indicative content on the continuation page. The public question papers and mark schemes are linked at their official URLs. [AQA assessment resources](https://www.aqa.org.uk/subjects/biology/gcse/biology-8461/assessment-resources)

| Component | Reviewed marks | Question groups held for credited third-party figures | Marks held | Other marks awaiting visual review |
| --- | ---: | --- | ---: | ---: |
| 8461/1F | 84 | Q05, Figure 8 | 16 | 0 |
| 8461/1H | 0 | Q06, Figure 8 | 9 | 91 |
| 8461/2F | 0 | Q01, Q03, Q08, Q09, Figures 1, 6, 13 and 14 | 38 | 62 |
| 8461/2H | 0 | Q01, Q02, Q06, Q08, Figures 1, 2, 6 and 8 | 48 | 52 |

The 1F crops preserve the relevant diagrams, matching and choice boxes, table rules and graph grids. The measurement part 03.2 links to the original page for printing at actual size. The plotting part 07.2 links to the original grid and carries the source data table. Q02.4 carries its required source table and can be attempted independently. [AQA copyright acknowledgements, June 2025 page 33](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF#page=33)

The coverage manifest records 44 part-specific examiner report links. The official report has a whole-question heading for Q04 on page 7 and omits a separate heading for 04.5. The learner app labels the page 7 link as feedback on the whole question. The scored-study report index contains 44 active part links and seven whole-question links. The complete official PDF remains linked at paper level. This staging package contains review data for local self-marking QA. Release review is pending. [AQA June 2025 Foundation Paper 1 examiner report, page 7](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL4kzK/fe75d21560fe0ed665f81619d9553f50e5678d03.pdf#page=7)

# AQA GCSE Biology 8461 · June 2025 Higher Paper 1

This staging review contains **16 scored parts worth 32 of the official 100 marks**. Each of Questions 04 and 05 contributes eight parts and 16 marks. The source paper keeps its 105-minute duration and partial status. Its official question paper, mark scheme and report remain linked. [AQA assessment resources](https://www.aqa.org.uk/subjects/biology/gcse/biology-8461/assessment-resources)

| Scope | Marks | Disposition |
| --- | ---: | --- |
| 8461/1H Q04–05 | 32 | Reviewed for Individual Questions and Build a Test |
| 8461/1H Q06 | 9 | Entire group held for the credited Figure 8 on source pages 25–27 |
| 8461/1H Q01–03, Q07–08 | 59 | Outside this review. Official-paper links remain available |

The 39 lossless WebP assets preserve the 16 labelled prompts, 16 exact scheme rows, and seven distinct unscored contexts. The Higher pondweed question retains its own apparatus, five-row table, significant-figure instruction and unit field. Its rate calculation uses the earlier table independently. The Higher red-cell calculation uses the supplied diameter and magnification, with no physical measurement required. The heart diagram is available to both 05.3 and 05.4 without the neighbouring scored parts. The exercise graph retains its plotted lines, axes and key. The original 05.3 scheme uses the publisher’s “Figure X” placeholder in its table heading. The linked question and source diagram show Figure 6 with all vessel labels. [AQA copyright acknowledgements, June 2025 page 33](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF#page=33)

All 16 active parts link to the corresponding Higher examiner report heading on pages 8–11. The report data contains page metadata, including the two whole-question headings. The exact caps, topic references, report pages and held scopes are recorded in [coverage.json](data/imports/aqagcsebio/coverage.json).

## Staging and review

The isolated branch is based directly on `891daba6251189ed44595f3dbf9860ba7e46b435`. The nested `data/` paths are native overlay inputs. The staged directory and the board-only `tools/aqagcsebiohigher/` files match deployment exclusions in the confirmed-main `.assetsignore`. The local preview mounts this Higher overlay dynamically. Integration should preserve the Foundation scored pack from #237 and its independent tier coverage. The standalone Higher preview’s resource-only Foundation row is a preview fallback. When integrating both, pair the two scored pack and report entries by paper ID and retain the two Paper 2 resource-only rows.

```sh
python -m tools.aqagcsebiohigher.build --cache ../aqa-8461-pilot-work/sources
python -m tools.aqagcsebiohigher.check_geometry --cache ../aqa-8461-pilot-work/sources
node tools/aqagcsebiohigher/check-pilot.mjs
sha256sum -c data/imports/aqa-biology-8461-june-2025-1h/SHA256SUMS
python tools/boards/preview.py --fragments data/imports/aqa-biology-8461-june-2025-1h/data/imports/aqagcsebio --port 5193
```

From a second terminal, run `node tools/aqagcsebiohigher/browser-pilot.cjs`. Set `CHROME_PATH` and `PLAYWRIGHT_MODULE` for an existing local toolchain if needed. In a sparse checkout include the main catalogue, pack and report indexes and curriculum data. The browser test starts a local demo profile. It exercises Individual Questions, Higher-specific source and scheme pixels, exact examiner report links, four viewport widths, the 32-mark partial-paper detail, the absence of full-sitting actions, and Build a Test through saved self-marking and review.

The source builder verifies the supplied SHA-1, SHA-256, source year, qualification, tier, paper cover and official tariffs. The geometry check reads the labelled regions and reconstructs all 39 stored WebP payloads from the pinned cached question and scheme PDFs. The [checksum manifest](SHA256SUMS) identifies every nested data file. Source PDFs are read from scratch storage or the publisher and remain outside the staging package.

# OCR MEI H645 June 2022 archive

Six June 2022 Further Mathematics B components are staged as complete Practice and timed papers. All marked parts are available with their original numbering and tariff. There is no optional question selection within these six components. H645 module routes still govern which papers students see.

| Component | Scored parts | Marks | Official feedback headings | Parts with linked feedback |
| --- | ---: | ---: | ---: | ---: |
| Y420 Core Pure | 40 | 144 | 40 | 40 |
| Y422 Statistics Major | 41 | 120 | 41 | 41 |
| Y431 Mechanics Minor | 18 | 60 | 18 | 18 |
| Y432 Statistics Minor | 23 | 60 | 23 | 23 |
| Y434 Numerical Methods | 31 | 60 | 15 | 26 |
| Y435 Extra Pure | 23 | 60 | 23 | 23 |
| **Total** | **176** | **504** | **160** | **171** |

With Core Pure, these components supply seven qualification combinations already defined in the H645 specification. Route B has Y422 plus one of Y431, Y434 or Y435. Route C has any three of Y431, Y432, Y434 and Y435. At the previous coverage audit's baseline, integration would take H645 from 28 to 34 complete components across the 62 dated catalogue entries.

## Source and review

Each paper uses the matching [OCR assessment release](https://www.ocr.org.uk/qualifications/as-and-a-level/further-mathematics-b-mei-h635-h645-from-2017/assessment/). The four source PDFs for each staged component were downloaded directly from OCR and checked against the SHA-256 values in `data/imports/ocrfmaths/inventory.json`. The official answer booklet and formulae booklet remain linked from the paper.

The review maps at `data/imports/ocrfmaths/june-2022/Y*.json` record prompt, context, scheme and answer-booklet regions in original PDF coordinates. They distinguish prior results that earn marks from printed material included as unscored context. Each paper's asset catalogue contains lossless source crops and tags mapped to the existing H645 specification. The ten parts that require printed answer-booklet figures or tables include those source crops.

Visual checks included Core Pure 10(b)'s continuation and 11(a)(i)'s official Argand axes, Statistics Major 5(b)'s printed answer table and 8(c)'s Spearman scheme, Mechanics Minor 4(c) and 5(c)'s context and scheme row divisions, Statistics Minor 3(d)'s spreadsheet and 6(b)'s alternative method, Numerical Methods 4(c)(ii)'s spreadsheet and 7(d)'s writable table, and Extra Pure 2(a)'s alternative and 5(c)'s two figures. The publisher-source audit verifies scored identities, tariffs and native crop pixels against the official PDFs.

Feedback opens the official report at the published heading's page. One page can carry multiple headings. Shared Y434 headings retain their grouped scope. OCR provides no separate commentary under Y434 3(e), 4(c)(i), 4(c)(ii), 6(c) or 6(e), so those parts have paper-level report access.

## Activation and verification

Append `pack_index_add` from `data/imports/ocrfmaths/june-2022/activation.json` to `data/packs/index.json` under `packs`. Copy the six files in `report_runtime_copy` from its values to its keys. Merge the six `report_index_add` entries into `data/reports/index.json` under `papers` in the same change. Each pack overlays the existing catalogue ID and sets `resources_only` to false. The existing site paths cover the six component assets and runtime reports. The activation can be applied alongside PRs #198 and #200, which touch different paper IDs and source paths.

To reproduce the assets, put the four inventoried OCR PDFs per component in one directory using their `file_name` values, then run:

```sh
python -B tools/ocrfmaths/import_june_2022.py /path/to/ocr-pdfs
```

The browser check uses the activation fragment as an in-browser overlay. Start the regular site server and run `node tools/ocrfmaths/browser-june-2022.cjs`. It opens a scheme and page-scoped feedback in Individual Questions for each component, checks the official paper and answer-booklet URLs, starts each full timed session and checks its answer slots. It also exercises Route B filtering and self-marks a linked six-mark Y431 question through saved review.

## Remaining June 2022 components

- **Y421 Mechanics Major:** official paper, scheme, answer booklet and report hashes verified. The structural extractor matches 20 of 35 scheme references. The other 15 require manual source review.
- **Y433 Modelling with Algorithms:** all four official sources verified. The extractor matches 16 of 29 scheme references. The other 13 require manual source review.
- **Y436 Further Pure with Technology:** official paper, scheme and answer booklet hashes verified. The extractor matches 4 of 24 scheme references. The official OCR assessment listing has no June 2022 Y436 examiner report.

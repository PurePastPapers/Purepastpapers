# OCR A-level science archive checkpoint

This checkpoint builds already registered OCR Biology A H420 and Physics A H556 archives from the published publisher PDFs. The first cohort came from the twelve released components per qualification across June 2017–2019 and Autumn 2020. It prioritised source sets with staged tariff reconciliation, available diagrams and schemes, and enough information to verify individual responses. The source inventory and checksums are in the corresponding `data/imports/ocrbiology/inventory.json` and `data/imports/ocrphysics/inventory.json` files. [OCR Biology assessment archive](https://www.ocr.org.uk/qualifications/as-and-alevel/biology-a-h020-h420-from-2015/assessment/) · [OCR Physics assessment archive](https://www.ocr.org.uk/qualifications/as-and-alevel/physics-a-h156-h556-from-2015/assessment/)

| Component | Reviewed parts | Scorable marks | Full timed | Examiner report sections | Parts matching feedback |
| --- | ---: | ---: | --- | ---: | ---: |
| H420/01 June 2017 | 49 | 100/100 | Yes | 34 | 49 |
| H420/01 June 2018 | 46 | 97/100 | No | 40 | 46 |
| H420/03 Autumn 2020 | 37 | 70/70 | Yes | 28 | 31 |
| H556/03 June 2018 | 28 | 70/70 | Yes | 28 | 28 |
| H556/03 June 2019 | 29 | 70/70 | Yes | 26 | 28 |
| H556/03 Autumn 2020 | 27 | 70/70 | Yes | 22 | 23 |
| **Total** | **216** | **477** | **5** | **178** | **205** |

One June 2017 Biology part was already published, so the net Practice gain is 215 parts. Examiner feedback counts include parent and whole-question scopes where OCR published them at that level. The scoped links open the physical PDF page containing the relevant heading. The report itself remains available in full.

## Source decisions

- **H420 June 2017 Paper 1.** Preserves the existing Q1 ID. The source-scale image for Q3 links to the official printed page, Q20(a) includes the official correction, and Table 19 and Fig. 20 are available where the later parts require them. Comments embedded under whole-question headings retain that scope.
- **H420 June 2018 Paper 1.** Restores the missing table for Q22(b) and the two neighbouring rubric scopes in Question 19. The Q23 insert is required for the three-mark Q23(a). The OCR insert explicitly requests contact for reuse and credits a third-party image. That part and its insert crop remain outside Practice pending confirmation of the separate reuse scope. Q23(b), (c)(i) and (c)(ii) have self-contained prompts and remain available. The PDF source continues to cover the full paper.
- **H420 Autumn 2020 Paper 3.** Extends the heart diagram for Q2(b) and restores the explicit explanation and interpretation links in Q3(a)(iii) and Q5(b)(ii). Q6(a)(ii) includes the original full graph in context and links directly to the printable graph page.
- **H556 June 2018 Paper 3.** Corrects the spurious numbered subpart in Q3(a)(ii), restores the graphs for Question 4 and Q5(a)(ii), and shows source-given earlier data as unscored context.
- **H556 June 2019 Paper 3.** Restores Fig. 2.2 and ties real earlier-answer dependencies to the correct numbered parts. A figure-only reuse retains its own tariff and avoids a forced sibling where OCR accepts using the graph directly.
- **H556 Autumn 2020 Paper 3.** Tightens the capacitor expression and brings forward its stated relation, the earlier given force, solar data and orbital speed as context where needed. Q2(b)(iii) genuinely uses the graph and the result in Q2(b)(ii). The linked group totals six marks. The candidate's period is required for Q4(d), while Q4(c) uses the stated speed. Q5(b) uses the earlier calculated frequency.

All six packs retain original PDF and full scheme download paths. Reviewed source regions, part IDs, specification topic assignments and approved context appear in `tools/ocrbiology/source-reviews.json` and `tools/ocrphysics/source-reviews.json`. The archive publisher stages the OCR build in a temporary directory and promotes eligible units with verified prerequisite closure. It checks old active IDs and writes only assets referenced by the eligible units. To rebuild a complete component with checksum-matched sources at their inventory filenames:

```sh
python -m tools.boards.ocr.archive_release tools/ocrphysics/config.json \
  --paper OCR_H556_2020_NOVEMBER_03 --sources /path/to/verified-ocr-cache
```

The sole partial promotion, H420 June 2018 Paper 1, uses the Biology config and `--allow-partial`.

## Verification and activation

The independent pack audit passed all six packs with registered identities, 216 tariffs, cropped prompt and scheme comparison, dependencies and report-page integrity checks. The focused archive regression tests passed. Data validation reported 0 errors and 98 partial-content warnings. Chromium loaded an original PDF link and a Practice crop for every complete component, then opened each full timed session with all expected answer fields. It confirmed that the partial Biology paper remains Practice only and saved a 5/6 review for the linked H556 Autumn 2020 graph question in Build a Test. Re-run with `node tools/browser-ocr-science-archives.cjs` against the local site.

The six packs already have registry and pack-index entries. This branch applies [the integration fragment](../data/imports/ocr-science-archive-activation.json). It removes the five exact asset exclusions from `.assetsignore` and updates three existing report section counts. The separate Autumn 2020 Biology Paper 2 report entry retains its three sections from the STEM repairs. The June 2017 Biology catalogue is already public because it has an existing Practice part.

Of the original 24 older released components, five are now complete in this branch, three are partial, and sixteen remain download-only. H420 June 2019 Paper 1 has two publisher-removed stimuli. H556 Autumn 2020 Paper 2 remains download-only because the current direct public PDF retrieval returned HTTP 403 and the exact verified files were absent from the local source cache. Other older source sets still need per-unit scope, stimulus and scheme review. The six specimens and the already-partial H420 June 2025 Paper 1 lie outside this checkpoint.

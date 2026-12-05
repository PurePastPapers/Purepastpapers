# AQA GCSE Computer Science 8525/1B, June 2025

The complete Python form contains 37 scored units across 11 printed questions, worth 90 of 90 marks. The paper remains staged locally with its registration fragment outside the shared indexes. This coverage applies to the single June 2025 Python form.

| Source form | June 2025 coverage |
| --- | --- |
| 8525/1A, C# | Public question paper and shared Paper 1 scheme and report identified. Extraction and review pending. |
| 8525/1B, Python | 37 scored units, 90 marks, 37 prompt crops, 37 scheme crops and 11 unscored stems. |
| 8525/1C, VB.NET | Public question paper and shared Paper 1 scheme and report identified. Extraction and review pending. |
| 8525/2, common | Public question paper, scheme and report identified. Extraction and review pending. |

The official Paper 1 scheme cover identifies 1A, 1B and 1C. Eight scheme entries need language-specific selection. Their crops contain the common rubric and Python guidance from the corresponding printed row. The other two Paper 1 question papers and the common Paper 2 remain separate forms. There is no cross-language deduplication. [Paper 1B question paper](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9J6SDB/d5a1bd4a1e4a206710d017ef563cfecba3038d22.pdf) · [Shared Paper 1 mark scheme](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ256Y/8423d8fb627ea22a22cf6ee62644bd633375472f.pdf)

| Local source | SHA-256 |
| --- | --- |
| Python question paper, 40 PDF pages | `8dda7b2bff0fee7e3ca1840bcda2dbaf95147c59b3820a54db64fc1d9eac41cb` |
| Shared mark scheme, 35 PDF pages | `b23e9ab84263c50f5142c5e76feb25c0d8c6cd9df911178fed0195e41425c3db` |
| Shared examiner report, 8 PDF pages | `0ba4c9f5e6c2b5b34e7d4b4465b5493b56974fe245bb682567ec69b3256cc845` |

The published standard form requires no insert. The June 2025 acknowledgement booklet contains no entry for 8525. The examiner report bundle is page-link metadata only, with 23 scoped entries and a whole-question link for every printed question. It identifies the 01.4 trace-table discussion on page 4 and the 11.5 discussion on pages 6–7. The report was checked against the existing independent QA cache. [Publisher acknowledgement booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF) · [Shared Paper 1 examiner report](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9aLZ/11c00c5c58807aae8845810449a3acc9f2e380ba.pdf)

The prompt and scheme provenance links open the first scored source page. The full-question link starts at the earlier stem where one is required. The full scheme link opens the complete official PDF. Original Python indentation, AQA pseudocode, diagrams, trace tables and continuation grids are preserved. Question 04.5 carries Figure 3 from the previous part without its scored prompt. Question 10.2 carries both record figures without requiring the answer to 10.1. Question 11.5 keeps the shared subroutine and the on-page starter program. The 37 units need no earlier scored answer.

## Reproduce and check

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs/build_pilot.py SOURCES
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs/verify_pilot.py SOURCES EXISTING_REPORT_PDF
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs/render_visual_review.py PRIVATE_VISUAL_DIR
sha256sum -c data/imports/aqagcsecs/SHA256SUMS
```

`SOURCES` contains the verified question paper and scheme. `EXISTING_REPORT_PDF` is the separately cached report. The generator checks each printed question label, bracketed tariff and exact maximum from the scheme's marks column. The verifier reconstructs all 85 WebPs at PDFium 2× using the recorded CropBox coordinates and 12-pixel joins. The [visual review manifest](visual-review.json) gives the checksum and part IDs for each of the 28 private contact sheets. The local review sheets show each selected prompt, mark-scheme row and required unscored context. The output is model-reviewed.

Serve the repo with `node tools/serve.mjs 5317` and run `node tools/browser-aqa-gcsecs-pilot.cjs`. The browser overlays the registration fragment within its disposable local profile and blocks external requests. The check covers the 37-part listing, original 04.6 flowchart and 11.5 starter code, Python scheme pixels, scoped report links, responsive layouts, topic and difficulty selection in Build a Test, a saved self-marked result of 3/4, and full-paper availability.

## Activation hold

The pack and its report metadata are staged locally. Independent integrated route and AI-marking checks are separate from this self-marking verification. The report bundle contains no reproduced report body. There are no source PDFs, shared registration changes or remote publication in this branch.

# June 2025 AQA GCSE Computer Science 8525/1B pilot

Local handoff from `891daba6251189ed44595f3dbf9860ba7e46b435`. June 2025 Paper 1B, Python, pre-2027 syllabus. The picker exposes the paper version and the student views use the existing AQA decimal part labels. The local fragment remains outside both shared registries pending coordinated review.

## Coverage and sources

| Source form | June 2025 status |
| --- | --- |
| 8525/1A, C# | Public question paper and shared Paper 1 scheme and report identified in the source audit. Extraction pending. |
| 8525/1B, Python | Six reviewed parts, 14 of 90 marks. All 37 printed source tariffs reconcile to 90. Remaining 31 parts and 76 marks require extraction and QA. |
| 8525/1C, VB.NET | Public question paper and shared Paper 1 scheme and report identified in the source audit. Extraction pending. |
| 8525/2, common | Public question paper, scheme and report identified in the source audit. Extraction pending. |

The [Paper 1B question paper](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9J6SDB/d5a1bd4a1e4a206710d017ef563cfecba3038d22.pdf) and [Paper 1 scheme](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ256Y/8423d8fb627ea22a22cf6ee62644bd633375472f.pdf) match the published file hashes. The covers confirm 1B and the scheme's combined scope of 1A, 1B and 1C. The 36-page [June 2025 copyright acknowledgement booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF) contains no 8525 or Computer Science entries. The public [Paper 1 examiner report](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9aLZ/11c00c5c58807aae8845810449a3acc9f2e380ba.pdf) uses PDF page 3 for Question 1 general feedback. It links Question 01.4 to the trace-table discussion that starts on PDF page 4 and links Question 2 and part 02.2 to that same page. No report body is included.

The Q01 parts share the original unscored Python listing. Q02.1 retains its original problem statement and code listing. Q02.2 is self-contained and preserves its indentation grid. The last two scheme crops combine the relevant common rules and Python guidance from the matching part. Q01.4 retains the complete printed table. The provenance links open the first scored prompt and scheme pages. The full-question link opens the shared stem when the prompt needs earlier context. The full scheme link opens the complete PDF. These six items require no earlier scored answer. Future forms must retain separate component and variant identities. Verify equivalent prompt, context, mark cap and selected scheme before grouping across variants for test selection.

## Reproduce and verify

Run `python3 tools/aqagcsecs/build_pilot.py SOURCES`, where `SOURCES` contains the two named official PDFs with the verified hashes. The builder refuses changed PDFs and produces the pack, specification tree, empty base catalogues, lazy WebP catalogue, registration fragment and coverage manifest. The source PDFs stay outside the checkout.

Serve the checkout using `node tools/serve.mjs 5317`. Run `node tools/browser-aqa-gcsecs-pilot.cjs` with repository Playwright and Chrome or Chromium. The browser test overlays the registration fragment for that disposable profile and blocks external requests. It verified the Individual Questions stem and Python scheme, layout at 320, 390, 768 and 1440 CSS pixels, Build a Test topic and difficulty selection, a saved self-marking review of 3/4, and official links on the partial paper page. The bundle schema returned zero errors and one expected partial-paper warning. All fourteen lazy WebP asset hashes matched.

Reconstruct the exact source pixels and verify the report links with `python3 tools/aqagcsecs/verify_pilot.py SOURCES EXISTING_REPORT_PDF`. Each asset matches its recorded publisher regions pixel-for-pixel at PDFium 2× CropBox scale. The renderer rounds normalized bounds against the full-page raster and uses 12 white pixels between regions. The initial independent comparator tried full-page PDFium at 1.5× and 1.6×, which is why its 2× PyMuPDF fallback only matched some images. The crop catalogue is byte-identical to the original pilot. Prompt citations and report anchors add source navigation while question IDs and marks stay the same. No source PDF was added to the repository.

## Integration hold

The following exact IDs would be prospective server AI-marking candidates if registered.

```
AQA_8525_2025_JUNE_1B_Q01_P1
AQA_8525_2025_JUNE_1B_Q01_P2
AQA_8525_2025_JUNE_1B_Q01_P3
AQA_8525_2025_JUNE_1B_Q01_P4
AQA_8525_2025_JUNE_1B_Q02_P1
AQA_8525_2025_JUNE_1B_Q02_P2
```

Independent AI route QA still needs to confirm the exact prompt and scheme pixels and any shared context reach the server with the right component and mark cap. It also needs to exercise code indentation, the printed trace table, response treatment, and private saved review behavior on those IDs. The browser run used self-marking only and made no external requests. The existing shared registration and AI marking configuration are untouched.

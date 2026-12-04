# AQA GCSE Mathematics 8300 pilot

The isolated branch packages Question 1 from June and November 2025 Paper 1 in both tiers. All four past-paper cards retain the official 80-mark, 90-minute non-calculator identity and are marked partial. The source input and assessment-resource links match each exact series and tier.

| Sitting | Paper | Included | Marks |
| --- | --- | --- | --- |
| June 2025 | 8300/1F | Q1(a)–(d) | 4 |
| June 2025 | 8300/1H | Q1 | 3 |
| November 2025 | 8300/1F | Q1(a)–(c) | 3 |
| November 2025 | 8300/1H | Q1(a)–(b) | 2 |

These ten scored units have distinct source IDs, exact part crops, matching final-scheme table crops, and official formula-sheet links. Question parts are independently answerable and the full original Q1 is available for the multipart ones. The report data contains verified page links only. June reports and November 1F are linked at the whole-question heading. November 1H has distinct Q1(a) and Q1(b) headings on the same physical PDF page. The four AQA crop catalogues use the existing lossless WebP format. [AQA assessment catalogue](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/assessment-resources)

The official June 2025 copyright acknowledgements PDF has no 8300 entries. The AQA public acknowledgement page had no November 2025 booklet link. The included November questions and matching scheme rows were inspected as self-contained calculations with no third-party extracts, datasets or illustrations. [AQA copyright acknowledgement catalogue](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy/copyright-acknowledgement-booklets) · [June 2025 acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

## Replay

Run from the repository root with PyMuPDF, Pillow and Node. The source manifest pins all sixteen original publisher documents by SHA-1, SHA-256 and byte count. The builder can fetch those public URLs directly or accept a local cache with the original filenames.

```sh
python3 -B -m tools.aqagcsemaths.pilot --cache /path/to/public-pdf-cache
node tools/aqagcsemaths/smoke.mjs --static-only
PPP_TEST_CHROMIUM=/path/to/chrome node tools/aqagcsemaths/smoke.mjs
python3 -B -m tools.aqagcsemaths.preflight --cache /path/to/public-pdf-cache
```

The smoke check loads the proposed registry fragments into an in-memory local HTTP overlay. Shared subject, pack and report registries are owned by integration. The candidate base paths and index fragments live alongside the subject-specific assets. Existing Pearson Edexcel 1MA1 remains the control for tier selection and source-pixel presentation.

## QA result

The deterministic replay produced an identical SHA-256 digest for every pilot data file. The digest manifest also lists source and catalogue byte counts. The local browser passed both tiers, source and scheme crops, the official report and formula-sheet links, the partial paper card, and the higher-tier Build a Test flow. It saved and reopened the three review marks as 0/1, 0/1 and 2/3 in the isolated demo profile.

## Remaining coverage

The four standard question papers have 147 printed tariffs and reconcile to 320 official marks. The structural preflight matches 131 scheme labels and simple mark-code sums covering 275 marks before crop and teaching-topic review. It flags 16 parts for review of alternative methods or scheme label boundaries. The match by itself does not qualify a question for release. See `data/imports/aqagcsemaths/tariff-preflight.json` for exact parts and PDF pages.

All questions after Q1, the three unrepresented specification domains and other 8300 components and series remain outside this scored pilot. Diagrams, dependent parts and larger cross-tier overlap have no pilot coverage. No AI-marking evidence or activation is present. Test the exact data and intended delivery path independently before integrating the fragments.

The source-branch smoke command overlays unregistered fragments. Once the
pilot is integrated, run the student Browse, Add/Edit and saved Build a
Test review regression against the registered course.

```sh
node --test tests/gcse-aqa-maths-pilot-browser.test.mjs
```

# AQA GCSE Mathematics June 2025 Higher Paper 2

Standard calculator component `8300/2H` is complete at 80 marks with 25 printed questions, 32 scored units and a 90-minute duration. The overlay uses its own official June 2025 question paper, final scheme, examiner report and Paper 2 Higher formulae sheet. The examiner-report data links to the 32 official question or part headings and contains no report prose. The June copyright acknowledgement booklet has no 8300 entries. [AQA assessment catalogue](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/assessment-resources) · [June copyright acknowledgement booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

Higher Question 19 preserves the source page 18 histogram as required unscored context and the separately printed page 19 prompt and tariff as one four-mark question. Higher Question 25 includes the scheme's page 29 continuation guidance. The two dependent groups keep the earlier scored work in source order for Question 3's time series and Question 8's sector comparison. Question 21(b) uses the common circle and tangent diagram independently of the answer to 21(a). The exact Foundation Calculator and [Paper 1 reviews](https://github.com/PurePastPapers/Purepastpapers/pull/235) keep separate source attribution and are separate packages. Other AQA components and sittings remain outside this review.

The existing `.assetsignore` rule excludes all files here from deployment. The nested overlay contains generated WebP crops, pack data, source coordinates, a specification tree that retains the reviewed Paper 1 and Foundation Paper 2 points, and official report links. Raw publisher PDFs, runtime registries, course maps, school state and AI-marking settings are outside this package. [Proposed registry entries](overlay/index-fragment.json) · [AQA specification](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/specification)

## Rebuild and verify

The [official source inventory](official-sources.json) pins the four publisher documents by exact URLs, publisher SHA-1, SHA-256 and byte length. It also pins the June acknowledgement booklet. Use the recorded filenames in a local cache. Set `APP` to a disposable main app checkout with Playwright installed, `PAPER1` to the [Paper 1 review](https://github.com/PurePastPapers/Purepastpapers/pull/235)'s nested `overlay` directory, and `CACHE` to the official cache. The builder pins both prerequisite importer modules and writes into a new directory. Python needs PyMuPDF and Pillow.

```sh
REVIEW=data/imports/aqa-8300-june-paper2h-review
OUTPUT=/path/to/new-review-rebuild
python3 -B "$REVIEW/build.py" --app "$APP" --paper1 "$PAPER1" --cache "$CACHE" --output "$OUTPUT"
diff -rq "$REVIEW/overlay" "$OUTPUT"
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1" --static-only
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1"
```

A separate replay reproduced all six generated files plus their digest file byte for byte. The visual review checked all 32 question and 32 scheme crops and the five shared stems. The learner browser loaded the Higher Question 19 histogram, prompt, scheme and correct official links. It opened the timed paper at 80 marks and 32 scored units. Build a Test selected all 32 units under the 80-mark cap, kept Questions 3 and 8 in source order, and reopened all 32 exact marks after reload. [Part-level evidence](overlay/review-evidence.json) · [Output digests](overlay/generated-digests.json)

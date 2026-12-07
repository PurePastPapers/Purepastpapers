# AQA GCSE Mathematics June 2025 Foundation Paper 2

Standard calculator component `8300/2F` is complete. It has 26 printed questions, 44 scored units, 80 marks and a 90-minute duration. The overlay uses its own official June 2025 question paper, final mark scheme, examiner report and Paper 2 Foundation formulae sheet. The report file provides official links at all 26 printed question headings. The June copyright acknowledgement booklet has no 8300 entries. [AQA assessment catalogue](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/assessment-resources) · [June copyright acknowledgement booklet](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

Questions 9(b), 13(b) and 17 keep all official scheme continuation pages. Alternative scheme methods each reconcile to the printed cap. The Question 20 time-series graph and Question 25 sector comparison keep their earlier scored parts in order. Question 19(b) independently uses the printed spinner probabilities from the shared stem. The overlay keeps the calculator form separate from the non-calculator forms in [review #235](https://github.com/PurePastPapers/Purepastpapers/pull/235). Higher Paper 2, the earlier November pilot and remaining components stay outside this review.

The existing `.assetsignore` rule excludes this entire review directory from deployment. Its nested overlay is a candidate review package. It holds rendered WebP crops and text-free report metadata. The raw official PDFs, runtime registries, course maps, school state and AI-marking settings are outside the package. The pack and report proposals are in [the index fragment](overlay/index-fragment.json). The added tags use the 8300 subject content. [Official AQA specification](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/specification)

## Rebuild and verify

The source inventory pins each of the four AQA files by publisher SHA-1, SHA-256 and byte length, plus the official June copyright acknowledgement booklet. Place these files in a local source directory using the recorded filenames. Set `APP` to a disposable fresh-main app checkout with Playwright installed, `PAPER1` to [#235](https://github.com/PurePastPapers/Purepastpapers/pull/235)'s nested `overlay` directory, and `CACHE` to the official source cache. The builder uses the pinned Paper 1 extraction and cover checks. It writes only into the new output directory. Python needs PyMuPDF and Pillow.

```sh
REVIEW=data/imports/aqa-8300-june-paper2f-review
OUTPUT=/path/to/new-review-rebuild
python3 -B "$REVIEW/build.py" --app "$APP" --paper1 "$PAPER1" --cache "$CACHE" --output "$OUTPUT"
diff -rq "$REVIEW/overlay" "$OUTPUT"
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1" --static-only
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1"
```

The visual pass covered every question and scheme crop in contact sheets and all eight distinct shared stems. The independent audit reconstructed 44 question crops, 44 schemes and 16 stem references and decoded all 109 assets with zero findings. The separate source check matched all 44 printed labels and tariffs, the 80-mark cap, all examiner-report question heading pages and the component-specific formulae sheet. [Part-level evidence](overlay/review-evidence.json) · [Output digests](overlay/generated-digests.json)

The independent local rebuild reproduced all six generated files and the digest file byte for byte. The learner replay selected Foundation Paper 2, decoded its shared scale drawing, question and scheme crops, and checked its original paper, scheme, report and formulae-sheet links. It opened the full timed paper at 80 marks with 44 unique scored units. Build a Test kept Question 20 and Question 25's scored dependencies in print order, saved an exact mark for each of the 44 units, and reopened all 44 with the same 80-mark cap after reload.

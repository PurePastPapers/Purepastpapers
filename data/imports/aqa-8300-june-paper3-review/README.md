# AQA GCSE Mathematics June 2025 Paper 3

Both standard calculator forms are complete. Each lasts 90 minutes and retains its own official question paper, final mark scheme, examiner report and component-specific formulae sheet.

| Standard component | Pack ID | Printed questions | Scored parts | Marks |
| --- | --- | ---: | ---: | ---: |
| 8300/3F Foundation | `AQA_8300_2025_JUNE_3F` | 24 | 37 | 80 |
| 8300/3H Higher | `AQA_8300_2025_JUNE_3H` | 24 | 32 | 80 |

The official June copyright acknowledgement booklet has no 8300 entries. The report data links to all 24 printed question numbers in each tier, with 36 Foundation headings and 32 Higher headings. The Foundation report discusses both parts of Question 14 under one heading and the overlay links each part to that heading. [AQA assessment catalogue](https://www.aqa.org.uk/subjects/mathematics/gcse/mathematics-8300/assessment-resources) · [June 2025 copyright acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

- Foundation Question 2 preserves the mark scheme's coordinate-reversal special case across both parts. Questions 3 and 14 preserve the scheme's follow-through on earlier student work. Question 7(b) shows the earlier printed Plan A cost as unscored context.
- Higher Question 13 keeps the cumulative-frequency table, graph and graph reading in source order. The two-page scheme ranges retain all alternative methods for Foundation Question 18 and Higher Questions 5 and 21. Each alternative reconciles to the cap for its question.
- Source coordinates, per-part caps, exact report pages, generated WebP crops and the registry fragments are nested under the existing `.assetsignore` deployment exclusion. The proposed subject specification includes the reviewed Paper 1 and Paper 2 points. Raw PDFs, report prose, shared registries, school choices and AI settings are outside the review package. Earlier Paper 1 and Paper 2 reviews remain separate. [Paper 1 review](https://github.com/PurePastPapers/Purepastpapers/pull/235) · [Foundation Paper 2 review](https://github.com/PurePastPapers/Purepastpapers/pull/242) · [Higher Paper 2 review](https://github.com/PurePastPapers/Purepastpapers/pull/244)

## Replay

Use a disposable main app checkout with Playwright, and Python with PyMuPDF and Pillow. `PAPER1` is the nested overlay from #235. `PAPER2` is the nested overlay from #244. `CACHE` contains the eight official PDFs and the June copyright acknowledgement PDF with the recorded filenames. The builder pins the prerequisite Paper 1 source-reader modules and Paper 2 specification tree.

```sh
REVIEW=data/imports/aqa-8300-june-paper3-review
OUTPUT=/path/to/new-paper3-rebuild
python3 -B "$REVIEW/build.py" --app "$APP" --paper1 "$PAPER1" --paper2 "$PAPER2" --cache "$CACHE" --output "$OUTPUT"
diff -rq "$REVIEW/overlay" "$OUTPUT"
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1" --static-only
node "$REVIEW/smoke.mjs" "$APP" "$REVIEW/overlay" "$PAPER1"
```

## Verification

All 69 question crops, 69 scheme crops, nine shared stems and the earlier printed Foundation Plan A cost were visually reviewed. The independent source audit reconstructed the question and scheme crops and checked all 166 image assets. Its source-coordinate check matched both form identities, all 69 labels and tariffs, both 80-mark caps, the formula sheets and the examiner-report pages. A fresh replay reproduced all nine generated files and the digest manifest byte for byte.

The browser selected each exact tier and form through Individual Questions, decoded the displayed crops and context, and checked the official links. Each timed full paper and its corresponding Build a Test session had an 80-mark cap. The Foundation custom test saved 37 individual marks and the Higher test saved 32. Reloading preserved every score, both caps and all linked part identities. [Official sources](official-sources.json) · [Coverage and mark evidence](overlay/review-evidence.json) · [Output digests](overlay/generated-digests.json)

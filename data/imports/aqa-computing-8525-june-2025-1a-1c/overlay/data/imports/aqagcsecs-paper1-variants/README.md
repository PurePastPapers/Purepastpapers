# AQA GCSE Computer Science 8525/1A and 8525/1C, June 2025

This review covers the standard C# and VB.NET forms. Each has 37 scored units, 90 marks and 120 minutes. Paper 1B Python and the common Paper 2 are the pinned regression controls from #234 and #243.

## Official sources and coverage

| Source | Physical pages | SHA-256 |
| --- | ---: | --- |
| [C# question paper, 8525/1A](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9J6LRf/589b490e7e84867913b1173e30d6cf9431a6cb92.pdf) | 40 | `73bf65e045a737ff600a5bf2434716a30a27cd11d84ce7adf11eece38bccada3` |
| [VB.NET question paper, 8525/1C](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9fyv/6e38a52f8c26d17d26169527ceff671d9ebc5619.pdf) | 40 | `df586b66c6aef9baf7761768a0981f95a1347a4ac80997315bda8012447cd82e` |
| [Final mark scheme, all Paper 1 forms](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ256Y/8423d8fb627ea22a22cf6ee62644bd633375472f.pdf) | 35 | `b23e9ab84263c50f5142c5e76feb25c0d8c6cd9df911178fed0195e41425c3db` |
| [Examiner report, all Paper 1 forms](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL9aLZ/11c00c5c58807aae8845810449a3acc9f2e380ba.pdf) | 8 | `0ba4c9f5e6c2b5b34e7d4b4465b5493b56974fe245bb682567ec69b3256cc845` |

The standard covers specify no additional materials. The 2022–2026 programming topics and official pseudocode notation apply. Each question keeps its printed language, mark cap and original source page. The reusable figures, examples and starter programs have their own unscored source regions. Each form has 29 common scheme crops and eight with the designated language's examples and applicable shared marking rules. No question needs the learner's answers to any earlier scored part. [AQA assessment index](https://www.aqa.org.uk/subjects/computer-science/gcse/computer-science-8525/assessment-resources) · [AQA pseudocode guide](https://filestore.aqa.org.uk/resources/computing/AQA-8525-NG-PC.PDF)

## Independent QA

- The source census matched all 37 printed prompt labels and mark caps per form. Both forms total 90 marks. The final check found zero cut word boxes in the prompt and context regions.
- The independent #220 audit reconstructed 74 prompts, 74 schemes and 54 contextual references from the exact official PDFs. There are 170 unique image assets. Its audit of the exact final data and two report bundles had zero findings. The local verifier also reproduced every image with independent PDFium rendering and RGB-byte comparison. `visual-review.json` indexes 48 reproducible review sheets.
- The [June 2025 AQA copyright acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF) had no entry for 8525. The shared examiner-report cover and SHA-256 were checked against the existing authorized cache. Each form's link-only bundle contains 29 scoped parts and 11 question-heading fallbacks. Question 1.4 opens at page 4 and Question 11.5 at page 6.
- Independent Chromium on the exact main baseline produced a 24-part Build a Test for each selected form and verified that the saved synthetic 1/40 result survived reload. Both whole-paper sittings displayed the official 90-mark cap and all 37 answer IDs in printed order. The packaged replay also saved and reloaded a synthetic 2/2 result for each form, loaded every crop, and verified the exact bytes at each original-size image link. The Python and common Paper 2 controls remained at 37 and 44 practice entries. Native schema validation passed across all four forms and 156 scored units.

## Release hold

The exact Paper filter isolates each language in both Individual Questions and Build a Test. The current `Any paper` pool accepts 37 C# units, 37 Python units, 37 VB.NET units and 45 common Paper 2 units. The Individual Questions screen shows 155 entries because the two linked Paper 2 parts occupy one entry. Hold unfiltered live registration until language selection and the handling of corresponding variants are agreed. `variant-alignment.json` identifies counterparts for integration review while keeping the distinct publisher forms and IDs. Paper 2 remains one shared form.

## Reproduce the review

Use a disposable native QA checkout with the pinned Python and Paper 2 inputs and scope the package overlay to that checkout. Set `VARIANT_QP_DIR` to the two existing authorized standard QP files named `AQA-85251A-QP-JUN25.PDF` and `AQA-85251C-QP-JUN25.PDF`. Use the existing shared `AQA-85251-MS-JUN25.PDF` and previously authorized exact local examiner-report cache as `PAPER1_MS` and `PAPER1_REPORT`. The review scripts read local source files.

```sh
sha256sum -c data/imports/aqagcsecs-paper1-variants/SHA256SUMS
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs-paper1-variants/build.py \
  "$VARIANT_QP_DIR" "$PAPER1_MS" "$PAPER1_REPORT"
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs-paper1-variants/verify.py \
  "$VARIANT_QP_DIR" "$PAPER1_MS" "$PAPER1_REPORT" --visual-output "$(mktemp -d)"
sha256sum -c data/imports/aqagcsecs-paper1-variants/SHA256SUMS
```

Serve the pinned runtime with `node "$AUDIT_RUNTIME_ROOT/tools/serve.mjs" 5327`, then run `AUDIT_RUNTIME_ROOT="$AUDIT_RUNTIME_ROOT" node tools/browser-aqa-gcsecs-paper1-variants.cjs` with local Playwright and Chromium. The replay injects the four paper registrations only in its disposable browser context. It covers the exact language selector, question and scheme rendering, saved manual review, complete untimed sitting and whole-paper marking. The browser reads official URLs as link attributes and blocks external requests.

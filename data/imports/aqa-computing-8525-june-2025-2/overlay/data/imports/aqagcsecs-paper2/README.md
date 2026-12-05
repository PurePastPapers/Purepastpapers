# AQA GCSE Computer Science 8525/2, June 2025

Completed review of the standard common Paper 2, Computing concepts. AQA uses it for entry options 8525A, 8525B and 8525C. The standard paper has 45 scored parts, 90 marks and 105 minutes. Its cover lists no additional materials. This review covers one series and one component. The Paper 1 C# and VB.NET forms remain outside this batch.

## Official source inventory

| Resource | PDF pages | SHA-256 |
| --- | ---: | --- |
| [Question paper](https://www.aqa.org.uk/files/daa321b9-5341-4451-bf85-45daa3246979/19cf14ec3ae2a621a92bc60083d50c28d8f70a95.pdf) | 32 | `8cfe29cad50dff289f66c54a3902c7bb61306d7926603a6c331c1ba72a547b42` |
| [Final mark scheme](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ2KT0/d1d1873b506156a3c8c9d8e3690de08a27c1d812.pdf) | 22 | `f26d85cecf85035cf551478090e9b8b4e04b5c7961bf1666e991e506e2cead45` |
| [Examiner report](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvQ2KzE/d23f43d69122a6dda6d88e39ff54cf6685608234.pdf) | 11 | `eda51cbcf483e74d5b9db2690a3652106200b822cb2b3cbee42cbe1170d798f9` |

All three covers and components were matched to the public [AQA assessment resources](https://www.aqa.org.uk/subjects/computer-science/gcse/computer-science-8525/assessment-resources). The [June 2025 copyright acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF) have no entry for 8525. The report was checked in memory and is represented by publisher page links for all 45 parts. Its joint discussion of Q18.1 and Q18.2 starts on physical PDF page 8. Feedback specific to Q18.2 starts on page 9.

## Coverage and review

- All 45 printed tariffs and corresponding mark-scheme rows reconcile to 90 marks. Every unit has physical PDF page citations for its exact prompt and first scheme region. Q14 retains the scheme continuation on page 16. Full paper and full mark scheme links are provided.
- Four shared assets contain Figure 1 for Q07, the two bitmap figures for Q08 and the database tables for Q20. The question crops themselves retain all other circuit diagrams, tables and question-specific code. `visual-review.json` records the SHA-256 hashes and coverage of the 25 independently reproducible local contact sheets.
- Q18.2 depends on the response to Q18.1. The two parts stay in order and contribute one mark each. Shared figures carry no additional marks.
- The topic tree uses the AQA version first examined in 2022 and keeps the previous Paper 1 topic IDs and order. It applies through 2026, including the FTP item in this form. [AQA specification version 1.2](https://www.aqa.org.uk/files/6189ed54-1e03-48a0-8c41-0f590610864d/15f5a15d9ab5ac838e929ca0d4eb5c8b15382b99.pdf)

## Replay

Run from an isolated native app checkout with the review package overlay, project dependencies, PyMuPDF, PDFium and Pillow. Set `PAPER2_SOURCES` to a directory containing the two authorized exact QP/MS files named `AQA-85252-QP-JUN25.pdf` and `AQA-85252-MS-JUN25.PDF`.

```sh
sha256sum -c data/imports/aqagcsecs-paper2/SHA256SUMS
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs-paper2/build.py "$PAPER2_SOURCES"
PYTHONDONTWRITEBYTECODE=1 python3 tools/aqagcsecs-paper2/verify.py "$PAPER2_SOURCES" \
  --visual-output "$(mktemp -d)" \
  --visual-manifest data/imports/aqagcsecs-paper2/visual-review.json
sha256sum -c data/imports/aqagcsecs-paper2/SHA256SUMS
```

The verifier reconstructs all 94 crops with independent full-page PDFium rendering, then compares exact RGB bytes. The browser replay uses disposable guest demo state and intercepts only the local registry reads with the three registration entries. Start `node tools/serve.mjs 5319` and run `node tools/browser-aqa-gcsecs-paper2.cjs` against it using local Playwright Chromium. The replay covers Individual Questions, a strict-topic Build a Test with saved 2/2 work, the full untimed sitting, marking and four viewport widths. The release index, host settings and live rollout require separate review.

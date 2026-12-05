# AQA GCSE Physics June 2025 Foundation Paper 1

This snapshot adds the complete 8463/1F paper for isolated integration and review. It was tested against the Physics pilot pinned in #229. The staged files leave the live catalogue untouched.

| Scope | Coverage |
| --- | --- |
| AQA GCSE Physics 8463/1F, June 2025 | 58 scored parts across questions 01–10, all 100 marks, 105 minutes |
| Examiner report | All 58 parts link to their exact official pages in the 10-page report |
| Images | 142 lossless crops, including all printed diagrams and options, exact prompts and both levels-based schemes |
| 8463/1H, June 2025 | Existing parts 03.2 and 03.3 remain a 5-mark pilot |
| 8463/2F and 8463/2H, June 2025 | Await source and part review |
| June 2026 papers | AQA schedules public release for 9 July 2027 |

The Foundation paper keeps its original 02.4 and 02.5 records and crop bytes. For 03.3, the official scheme's error-carried-forward rule establishes a prerequisite on 03.2. Practice shows the two in order, with one graph and separate one-mark schemes. The overall paper still counts both parts once. Other shared illustrations and equation instructions are unscored context. The Foundation LED parts 10.2 and 10.3 retain their official references and Figure 19 numbering. The Higher pilot keeps its own 03.2 and 03.3 identities and Figure 6 numbering.

The existing [June 2025 assessment sources](https://www.aqa.org.uk/subjects/physics/gcse/physics-8463/assessment-resources) and [official release calendar](https://www.aqa.org.uk/exams-administration/exams/whats-available-when) govern availability. The source digests and exact board links are in [coverage.json](data/imports/aqagcsephysics/coverage.json) and the pinned pilot source manifest. The report bundle contains page metadata and links.

## Reproduce the checks

Apply the Physics pilot from commit `67a2e9ec46c2e98f75a63fb5c4c6ce82fcc5bdc3` in an isolated review checkout. Then apply the native path overlay listed in [overlays.json](overlays.json). Compare each replacement with its recorded pilot preimage before applying it. The overlay was tested at `19d4cee702c30f538b9ac90ede7a4b1ab49b6f94`.

```sh
python3 -B tools/aqagcsephysics/build_foundation.py --scratch /path/to/verified-physics-sources
node tools/aqagcsephysics/check-pilot.mjs --data-only
node tools/aqagcsephysics/check-pilot.mjs
```

The source scratch format is the one documented with the original pilot. The builder checks the official paper totals, all 58 printed tariffs, each exact scheme row or upper band, report headings, and SHA-256 pins. Only the two existing Foundation parts are carried forward directly from the pilot. The browser check uses a local demo profile and supports `PLAYWRIGHT_MODULE` and `PPP_TEST_CHROMIUM` for an existing local toolchain.

The [independent source audit](independent-audit.json) reports zero findings across both pilot tiers following the Foundation expansion. The [browser output](browser-checks.txt) covers Individual Questions, Build a Test and saved Review, and the completed timed Foundation paper with a saved review at 1/100. The partial Higher paper continued to offer no full-paper sitting.

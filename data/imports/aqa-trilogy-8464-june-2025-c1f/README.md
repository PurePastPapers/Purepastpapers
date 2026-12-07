# AQA Trilogy Chemistry Paper 1 Foundation review

This review package contains the standard June 2025 AQA 8464/C/1F form. It includes 46 scored parts, 70 marks, 113 crop assets, the exact Chemistry periodic table link and 46 examiner-report page links. Its fresh-main parent is `891daba6251189ed44595f3dbf9860ba7e46b435`. The deployed site excludes this package under `/data/imports/*` in `.assetsignore`.

The native JSON keeps its existing paths below this directory. The seven-file checksum list is `data/imports/aqatrilogy/c1f-whole-artifact-sha256.txt`. The `june-2025-c1f-release-scope.json` file in the same directory records the exact official PDF links, source digests, part IDs and format holds. The part ledger records a separate tag rationale for each question.

## Verify and preview

From this directory, run:

```sh
sha256sum --check data/imports/aqatrilogy/c1f-whole-artifact-sha256.txt
```

From a runtime checkout at this base, pass this package's `data/imports/aqatrilogy` directory to the native loopback preview:

```sh
python -B tools/boards/preview.py --fragments /absolute/path/to/package/data/imports/aqatrilogy --port 5485
```

The source builder, part-review rationale and Chromium fixture are carried over from the scoped worker commit `cf7d60a481066f362c303ed5c0eee66f7a13d6c9`. Source reconstruction uses that checkout and its verified cache. The native overlay here is ready to preview independently. See [reproduction and QA](data/imports/aqatrilogy/c1f-whole.md) for the worker commands and browser checks.

Independent audit #220 reconstructed each prompt, visible context and marking row from the exact AQA PDFs and decoded all 113 assets with zero findings. Local Chromium verified Individual Questions, Build a Test through saved self-marking, and the complete timed paper. The reviewed data returned zero candidates from the client and offline server marking gates. Q06.3 retains the published scheme's Table 1 wording alongside the question's original Table 5 context.

The scope is one standard Trilogy form. Modified variants, other series, other Trilogy papers and the separate 8465 Synergy, 8462 Chemistry and Pearson 1SC0 qualifications sit outside this package. [AQA assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

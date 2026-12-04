# AQA Trilogy Chemistry Paper 2 review

This deployment-excluded package contains the two complete standard June 2025 forms `8464/C/2F` and `8464/C/2H`. Foundation has 39 parts and Higher has 36. Each has 70 marks and an official time of 75 minutes. Each keeps its own original IDs, board and specification attribution, prompts, schemes, periodic-table insert, report and tier. The paper-specific resource links and hashes are in the scope manifest.

The Foundation source preserves the complete gas-results table, checkbox choices, recycling statements and original viscosity graph. The Higher source preserves the equilibrium equation and conditions, the magnesium gas-collection method and the original instantaneous-rate graph. The common viscosity and atmosphere tasks keep their exact tier-specific figure and table references. The two rounded calculations contain their own inputs and have no assessed prerequisite. Each report link opens the original official page for the printed part label. [AQA assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

## Verify and preview

From this package directory, run:

```sh
sha256sum --check data/imports/aqatrilogy/c2-whole-artifact-sha256.txt
```

The ten native JSON documents retain their normal runtime-relative paths below this directory. To preview the pair, run the repository's `tools/boards/preview.py` from a runtime checkout with `--fragments /absolute/path/to/package/data/imports/aqatrilogy`. The worker builder in `tools/aqatrilogy/c2_whole.py` reproduces the pair with the verified PDF cache and existing Trilogy extraction tools. Run it as `python -B -m tools.aqatrilogy.c2_whole --paper-one-controls /path/to/C1F/overlay /path/to/C1H/overlay` to generate the separate four-form preview. Start that preview on port 5487 and use `node tools/aqatrilogy/c2-browser-qa.cjs` for the paired browser check.

Independent audit #220 reconstructed 75 question prompts, 75 contexts and 75 mark schemes, decoded all 189 crop assets and returned zero findings. Chromium verified Individual Questions and saved self-marking in Build a Test for both Paper 2 forms, plus both full timed sessions with every original answer ID once in printed order. The Foundation and Higher Paper 1 controls confirmed the course's paper and tier filters and exact inserts. Offline client and server evidence gates returned zero marking candidates.

The rights register contains no corresponding third-party credit for these two standard forms. Modified variants, the two previously reviewed Paper 1 controls and other Trilogy forms remain outside this package. It has no raw PDFs. The existing `.assetsignore` rule for `/data/imports/*` excludes every file in this directory.

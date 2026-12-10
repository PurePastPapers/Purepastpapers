# AQA Trilogy Chemistry Paper 1 Higher review

This deployment-excluded review package contains the complete standard June 2025 AQA Trilogy `8464/C/1H` form. It includes 36 independently reviewed parts, 70 marks, 94 crops, 36 examiner-report page links and the exact Higher periodic-table insert link. The official time is 75 minutes. The package is an additive change from `891daba6251189ed44595f3dbf9860ba7e46b435`.

The Higher prompts preserve the original alpha scattering and dot-and-cross diagrams, complete option boxes, graph grid and units. The context restores the printed Particle X counts, electrolysis apparatus, extraction equation and printed data tables. It also restores the magnesium quantities, equations and model graph needed to compare the two reactions. Official question, scheme, report, insert and acknowledgement URLs are in the scope manifest. No standard part was held. Four modified-format records remain outside the scope, as do other series and qualifications. [AQA Trilogy assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

## Verify the package

Run from this directory:

```sh
sha256sum --check data/imports/aqatrilogy/c1h-whole-artifact-sha256.txt
```

The native JSON retains its runtime-relative paths under this directory. To read the Higher form in isolation, start the repository’s `tools/boards/preview.py` from a runtime checkout and pass `--fragments /absolute/path/to/package/data/imports/aqatrilogy`. The paired loopback test uses `tools/aqatrilogy/c1h_whole.py --foundation-control /path/to/C1F/overlay` as a module in the worker checkout, then points the same preview at the emitted paired fragments and runs `node tools/aqatrilogy/c1h-browser-qa.cjs`. Reconstruction uses the existing Trilogy extraction tools and cached source PDFs. The individual review and exact source and hold manifest sit next to the checksum file.

Independent audit #220 reconstructed all 36 prompts, 36 stems and 36 matching mark-scheme crops and decoded all 94 assets with zero findings. The independent printed tally found the seven parent caps 9, 10, 12, 11, 9, 11 and 8, in that order. The local browser test proved the Foundation and Higher routes have separate IDs, exact resources and source-specific tables. It opened the Higher shell diagram in Individual Questions, built a Higher test with two specification selections, stored 2/2 and 2/3 self-marks separately and opened the full 36-part timed Higher paper.

The C1F control is outside this package. Its parallel electrolysis prompt names Table 5 while C1H names Table 1. Each uses its own official paper, report, marks and periodic table. Offline marking eligibility checks returned zero AI candidates. Every file in this directory is covered by the existing `/data/imports/*` deployment exclusion.

# AQA GCSE Chemistry 8462 June 2025 Paper 2 review

This local review package covers the two standard Paper 2 forms. Each form has 91 of 100 attainable marks, and all eligible printed parts are present. The affected parent question is held in full on each form. The partial Paper page links the official PDF and displays the exact hold. Individual Questions and Build a Test include every eligible part.

| Official form | Printed parts | Eligible parts | Held parts | Coverage and source inventory |
| --- | ---: | ---: | --- | --- |
| `AQA_8462_2025_JUNE_2F` | 64 | 57 | Question 9, 7 parts and 9 marks | [Foundation](2F/coverage.json) |
| `AQA_8462_2025_JUNE_2H` | 51 | 44 | Question 2, 7 parts and 9 marks | [Higher](2H/coverage.json) |

The acknowledgements describe a third-party butane image and cite Figure 8 in both tiers. Foundation Figure 8 on PDF page 30 is identical to Higher Figure 2 on PDF page 6. The actual Higher Figure 8 on PDF page 24 shows the results for catalyst A and has a distinct raster. This establishes why the Higher hold is on Question 2 and why Question 8 remains eligible. The evidence includes physical page links, the raster fingerprints, and the source PDF hashes. [Official June 2025 acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF), [figure comparison](acknowledgement-evidence.json).

The pack retains each tier's official periodic table link, prior Question 1 part IDs and crop bytes, new part and scheme images, where-needed source context, and optional full-question and full-scheme views. Each held question has its own official paper and scheme links in the coverage ledger. The examiner-report records link to 57 Foundation parts and 44 Higher parts on physical PDF pages, with whole-question links where published and empty excerpt fields. The manifest records both Higher topic-tag decisions where the specification reference was missing or had no matching staged leaf. [Official AQA assessment catalogue](https://www.aqa.org.uk/subjects/chemistry/gcse/chemistry-8462/assessment-resources), [output digests](digests.json).

## Verification

- An independent printed ledger reconciled both official 100-mark papers and both nine-mark holds with zero eligible parts missing.
- Independent #220 reconstruction found zero issues across 101 question images, 101 mark-scheme images and 76 source-context references. It decoded all 271 assets and checked both examiner-report bundles.
- Chromium replay verified board and tier enrolment from the demo catalogue, both exact Paper 2 filters, diagram and level-of-response images, scheme and examiner-report views, and the tier-specific periodic table link. Build a Test produced 57 Foundation parts or 44 Higher parts for 91 marks, and the replay saved a self-marked test and opened its review. Each Past Papers page showed 91 of 100 marks, the relevant nine-mark hold, and no start action for a full sitting.
- The package lives under the deployment-excluded `data/imports/` path. The browser replay loads its candidate data through request interception.

## Reproduction

Use the Chemistry pilot data from commit `67a2e9ec46c2e98f75a63fb5c4c6ce82fcc5bdc3` in `data/imports/aqa-stem-first-pilot/8462/data` for `PILOT_DATA_PATH`. The source cache holds the four pinned public PDFs for each form in its `8462/` directory, with the official acknowledgements at `ack-jun25.pdf`. The two coverage files list each document's original filename, public URL, and SHA-256.

```sh
PYTHONDONTWRITEBYTECODE=1 python -m tools.aqagcsechem.review_paper2 --sources SOURCE_CACHE_PATH --pilot PILOT_DATA_PATH
PPP_CHEM_PILOT=PILOT_DATA_PATH node tools/aqagcsechem/check_review_paper2.mjs data/imports/aqa-chemistry-8462-june-2025-paper2 2F
PPP_CHEM_PILOT=PILOT_DATA_PATH node tools/aqagcsechem/check_review_paper2.mjs data/imports/aqa-chemistry-8462-june-2025-paper2 2H
```

Set `PPP_CHROME_PATH` or `PPP_CHROME_MODULE` to use a compatible local Chromium, or `PPP_SKIP_BROWSER=1` to run static checks only.

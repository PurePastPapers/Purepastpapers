# AQA GCSE STEM independent pilot handoff

This draft packages only the bounded source-backed slices that passed both the owning learner replay and the independent source audit. The exact paper and part counts, original local checkpoint IDs and every file SHA-256 are recorded in the [review manifest](../../../data/imports/aqa-stem-first-pilot/manifest.json). The original [source and synthetic work](https://github.com/PurePastPapers/Purepastpapers/pull/219) and [independent QA runner](https://github.com/PurePastPapers/Purepastpapers/pull/220) are the controls.

Candidate native files retain their original paths beneath the per-specification folders under `data/imports/aqa-stem-first-pilot/`. The site's existing packaging excludes this subtree, so the draft is suitable for inspection while the integration team reviews registrations, school mapping and release eligibility.

From the draft checkout, validate the staged files or copy a single qualification to a separate disposable app checkout:

```sh
node tools/boards/qa/materialize-aqa-stem-pilot.mjs all
node tools/boards/qa/materialize-aqa-stem-pilot.mjs 8300 /path/to/disposable/app-checkout
```

The materializer preserves the reviewed bytes, rejects conflicting destination files, and leaves live registries and school choices intact. Each candidate includes its subject-owned reproduction and local learner QA instructions. Use its browser overlay to exercise the exact staged data in an isolated profile. School-lock checks continue to use synthetic access responses.

The candidate paper views explicitly record partial coverage. Scope outside the reviewed parts is held. Examiner report artifacts contain links and page metadata. The marking catalogue and provider configuration remain at baseline. Independent review of the exact evidence and integration approval are required before activating any new learner or AI marking route.

## First qualified slices

| Specification | Paper forms | Scored parts | Available marks |
| --- | --- | ---: | ---: |
| 8300 Maths | June 2025 1F and 1H, November 2025 1F and 1H | 10 | 12 |
| 8461 Biology | June 2025 1F | 8 | 12 |
| 8462 Chemistry | June 2025 1F, 1H, 2F and 2H | 24 | 37 |
| 8463 Physics | June 2025 1F and 1H | 4 | 9 |
| 8464 Combined Science Trilogy | June 2025 C1F and P1H | 4 | 7 |
| 8525 Computer Science | June 2025 1B Python | 6 | 14 |

The independent audits decoded 141 checksum-verified cropped assets and reconstructed the recorded question, scheme and required context regions. A disposable checkout reproduced each file byte-for-byte. The proposed course keys match the six current control courses. The school-course and packaging checks passed on the draft. The synthetic school-lock controls and unchanged current course choices remain the release gate for a later active registration.

Computer Science passed pixel-by-pixel reconstruction with the source renderer's 2× PDFium settings. Its report links use previously verified local source evidence. The Trilogy subset covers four reviewed units, including the corrected Chemistry choice and the independent isotope calculation. Its proposed registration uses the existing Combined Science (Double Award) course key and keeps Trilogy in its specification notes. The broader source-aligned candidate remains outside this package. The eight Biology parts and six Computer Science parts would qualify for the current marking catalogue if indexed. Review those candidate routes separately before enabling either a learner registration or AI marking.

## Part citations and marking evidence

The Computer Science 01.4 examiner-report link opens physical PDF page 4. The six Computer Science prompts and schemes carry exact first-page links and retain the separate links to the full paper and scheme.

The [review-only marking pins](../../../data/imports/aqa-stem-first-pilot/marking-evidence-review.json) record the exact official source revision, part cap and crop SHA-256s for the eight Biology and six Computer Science candidates. This offline verification uses the existing server resolver with a local-only fetch stub and rejects a stale digest.

```sh
node tools/boards/qa/check-aqa-pilot-marking-evidence.mjs --check
```

Calibration and any enrollment or marking activation remain outside the draft. Independent QA should validate representative correct, partial, incorrect and incomplete answers against their published caps before enabling any route.

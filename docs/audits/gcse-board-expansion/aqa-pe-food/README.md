# AQA GCSE PE and Food learner release candidate

This candidate starts at main commit `36e0386921862d3464b73b773015181fcc3aedb7` and uses the independently verified runtime files from review commit `1ee6ee871d2e38eaf4197631326f3f0c6d7026dd`. The learner app and public browse pages load the active subject, pack and report registries. The audit files here are excluded from deployment.

| Subject | Scored written papers | Scored parts | Available marks | Images | Official report files |
| --- | ---: | ---: | ---: | ---: | ---: |
| AQA GCSE PE 8582 | 8 | 238 | 624 | 493 | 8 |
| AQA GCSE Food Preparation & Nutrition 8585 | 4 | 143 | 392 | 290 | 4 |
| Total | 12 | 381 | 1,016 | 783 | 12 |

The written papers cover June 2022–2025. PE has six further official resource routes and Food has three. Practical work remains assessment-only. June 2022 Food displays 92 of 100 marks. The eight-mark Q03.5 contains a third-party quotation and is held. The complete official paper and scheme stay linked, and the partial form cannot start a whole-paper timed sitting.

The 47 repaired Food crops retain exact source pixels for all marking guidance. All 42 newly deployable files match the verified review, including the 12 report records moved to `data/reports/`. The 12 crop bundles total 15,781,051 bytes. The largest is 1,689,631 bytes. The asset check counted 6,862 deployable files, up from 6,820 on the base.

- [Source inventory](sources.json)
- [Coverage ledger](coverage.json)
- [Food scheme crop repair manifest](scheme-tail-repair.json)
- [Release SHA-256 manifest](SHA256SUMS)

## Validation

Chromium loaded the real registries locally. The public subject and paper listings led into the two new board options. All 21 paper routes passed. Individual Questions passed on all 12 scored papers. The 50-mark PE and Food tests and a 15-mark test scoped to the partial Food paper kept selected IDs, scores and denominators after the Review page reloaded. Browser tests decoded the repaired scheme images and verified official report links. At 320 CSS pixels, attachment and marking worked. The shared one-pixel overflow also reproduced on legacy OCR PE.

The school browser tests used mocked account responses and the real release catalogue. The locked profile kept OCR PE and Eduqas Food selected. The dual-board profile could add AQA while preserving both incumbent enrolments, target grades and existing scores. In a disposable in-memory PostgreSQL transaction the exact migration ran twice, added only the two expected course mappings, and preserved every existing school choice and class. Existing trigger logic rejected both locked-board inserts and updates. Incumbent, dual-board and open-course operations passed. Rollback restored the original fixture.

Public-page generation, the site-size checks and the school-course tests passed. Data validation reported zero errors. The validator records the intentional June 2022 Food partial-coverage warning. The 381 units remain gated for live AI marking.

## Preview and release

1. Serve this exact tree locally with `npm start`. Check `/subjects/`, `/papers/`, Individual Questions, Build a Test and the 92/100 Food paper without a registry overlay.
2. After separate approval for a hosted preview, use an isolated preview with synthetic accounts and a disposable staged database. Exercise incumbent-only locks and a dual-board changeover before reviewing the same tree against the SHA-256 manifest.
3. The proposed two-row migration uses the existing course-map release process. Confirm the mappings before exposing the new board options to school users. A front-end preview cannot confirm the production course map. Keep deployment gated on exact-tree review and the normal release checks.

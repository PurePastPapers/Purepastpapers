# AQA GCSE Business, Physical Education and Food scored candidate

Ten June 2024 and June 2025 external written components are staged for integration. Business 8132 has 107 scored parts and 360 marks, Physical Education 8582 has 119 parts and 312 marks, and Food Preparation & Nutrition 8585 has 72 parts and 200 marks. The construction uses the public AQA question papers, corresponding mark schemes and the series acknowledgement booklets. The source cache stays outside the repository. The checksum-pinned source inventory covers the official assessment links and other series.

The candidate uses three new AQA registrations and preserves the original course options. All components are untiered. Business includes its in-paper case studies as unscored context. PE and Food preserve applicable figures and tables. PE practical performance and Food investigation and preparation stay assessment-only. Remaining November 2020–2021, June 2022–2023 and specimen rows remain catalogue resources pending part, stimulus, rights and topic review. The older Food scheme-only and uncatalogued sittings remain explicitly recorded. June 2026 changes to Business six-mark questions and summer 2027 PE updates are outside the candidate.

Official examiner report entries contain page targets and empty excerpt arrays. The two Business June 2024 public report links were unverified. The [source inventory](sources.json), [coverage](coverage.json) and [registry fragment](registry-fragment.json) identify the exact records. The integrator may copy the reported files from `data/imports/aqa-applied-scored/reports/` to their declared runtime paths when updating the report index.

## Rebuild and verify

Use `tools/boards/aqa/discover.py` to fill a local source cache with the records from the three public assessment pages. Save AQA's public June copyright acknowledgement booklets in the same cache as `ack-24.pdf` and `ack-25.pdf`. Their decoded contents are checked for the inspected qualification codes, and the published files are kept in the verified source cache only.

```sh
PYTHONPATH=. python -B tools/aqa-applied/build.py --sources /path/to/public-aqa-cache
node --experimental-strip-types tools/aqa-applied/verify.mjs
npm run validate
PORT=5297 npm start
# With the local server running:
node tools/aqa-applied/browser.cjs
```

The authored topic assignments are model-reviewed. Source checks reconcile every printed tariff, crop identity and asset fingerprint. The browser replay temporarily overlays the staged registrations in a guest profile. The live AI marking eligibility gate remains closed on the scored records. The local verifier resolves three isolated, self-contained evidence fixtures through the existing marking service resolver with an in-memory review signal and checks the exact official crop pairs and caps. No marking API request is made. Per-part evidence and the existing user access restrictions need review before marking is enabled. The proposed subject-to-course additions for #224 and #225 are in [school-course-map-evidence.json](school-course-map-evidence.json).

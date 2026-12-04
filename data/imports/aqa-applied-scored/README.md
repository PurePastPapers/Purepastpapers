# AQA GCSE Business, Physical Education and Food scored candidate

Twenty external written papers across June 2022–2025 are staged for integration. Business 8132 has 208 scored parts and 720 marks across eight papers. Physical Education 8582 has 238 parts and 624 marks across eight papers. Food Preparation & Nutrition 8585 has 143 parts and 392 marks across four papers. The construction uses the public AQA question papers, corresponding mark schemes and the series acknowledgement booklets. The source cache stays outside the repository. The checksum-pinned source inventory covers the official assessment links and other series. The twenty bundled crop files total 27,328,431 bytes. The largest bundle is 1,691,891 bytes.

The candidate uses three new AQA registrations and preserves the original course options. All components are untiered. Business includes its in-paper case studies A–E and the printed 2022 booking and cash-flow lead-ins as unscored context. PE and Food preserve applicable figures and tables, including all rows of the June 2022 Food Q04.5 and June 2025 Food Q02.1 tables. PE practical performance and Food investigation and preparation stay assessment-only. Nineteen staged papers reconcile to the complete official maximum. Food June 2022 has 92 of its official 100 marks. Question 03.5 contains a third-party quotation, so its entire 8-mark part is held and the application suppresses whole-paper timed mode. The complete official paper remains linked. The November 2020–2021 acknowledgement booklets were absent from the publisher’s public booklet index at review. Those paired PDFs and the specimens remain catalogue resources. The older Food scheme-only and uncatalogued sittings remain explicitly recorded. June 2026 changes to Business six-mark questions and summer 2027 PE updates are outside the candidate.

Official examiner report entries contain page targets and empty excerpt arrays. Eighteen of the twenty candidates have verified official report links. A public report matching either June 2024 Business component could not be verified. The [source inventory](sources.json), [coverage](coverage.json) and [registry fragment](registry-fragment.json) identify the exact records. The integrator may copy the reported files from `data/imports/aqa-applied-scored/reports/` to their declared runtime paths when updating the report index.

## Rebuild and verify

Use `tools/boards/aqa/discover.py` to fill a local source cache with the records from the three public assessment pages. Save AQA's [public June copyright acknowledgement booklets](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy/copyright-acknowledgement-booklets) in the same cache as `ack-22.pdf`, `ack-23.pdf`, `ack-24.pdf` and `ack-25.pdf`. Their decoded contents are checked for the inspected qualification codes, and the published files are kept in the verified source cache only.

```sh
PYTHONPATH=. python -B tools/aqa-applied/build.py --sources /path/to/public-aqa-cache
node --experimental-strip-types tools/aqa-applied/verify.mjs
npm run validate
PORT=5297 npm start
# With the local server running:
node tools/aqa-applied/browser.cjs
```

The authored topic assignments are model-reviewed. Source checks reconcile every printed tariff, crop identity and asset fingerprint. A source-page pass checked substantive rows between recorded parts across all twenty papers. The June 2022 Food review also checked the held quotation’s source coordinates against every other question and context crop.

Chromium replay covered a paper listing and representative picker case for each of the twenty written papers at widths of 320, 390, 768 and 1440 pixels. It checked full paper links, question and scheme crops, score caps and report routes. It saved an Individual Questions attempt for each case and a Build a Test attempt through Review for each subject. It checked the exact order and separate marks of the linked PE June 2022 Question 07.2 and 07.3 parts, and verified the banner and timed-mode hold for the partial Food paper. The replay temporarily overlays the staged registrations in a fresh demo account.

## AI marking evidence

The staged records remain outside live AI eligibility. Under an in-memory simulated source-review signal, the existing server resolver verified the exact crops, caps, any prerequisite images, image limits and digests of 477 parts. Business had 96 resolver-ready parts, PE 238 and Food 143. The remaining 112 Business parts hit the existing additional-source guard because they have official case-study links. Their case context is available for self-marking. Clear these cases only through an independently reviewed, exact case-evidence allowance. Six linked PE parts passed the exact offline prerequisite check. No marking API request was made.

The [additive school course mapping evidence](school-course-map-evidence.json) records the proposals for #224 and #225. Integration owns the shared registration, report and AI allowlists and any mapping changes.

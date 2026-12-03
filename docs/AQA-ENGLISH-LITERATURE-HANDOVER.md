# AQA A-level English Literature

This branch covers two separate specifications, Literature A (7712) and Literature B (7717). In June 2026 AQA had 12,842 A-level English Literature entries (6,893 for 7712 and 5,949 for 7717), compared with 9,971 for the existing Pearson Edexcel 9ET0 bank. These are awarding-body results figures. AS and English Language and Literature are outside those counts.

- [AQA results statistics](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf)
- [Pearson results statistics](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf)
- [7712 specification and assessment](https://www.aqa.org.uk/subjects/english/a-level/english-7712/specification/specification-at-a-glance)
- [7717 specification and assessment](https://www.aqa.org.uk/subjects/english/a-level/english-7717/specification/specification-at-a-glance)

## Checkpoint

The public AQA catalogue supplied 140 verified resources, including 42 exam and seven specimen booklets. June 2022–2025 and November 2020–2021 are included. Across both qualifications the assets record 567 printed 25-mark alternatives, of which 548 have verifiable source context for Practice. Of the 49 booklets, 28 have an official examiner report and 185 question alternatives have located report passages. Each spending total is 75 marks over three essays. The 7712 Paper 2 choice groups require all three answers to come from the same printed option.

Literary extracts and AQA’s indicative schemes are presented through the official, page-scoped PDFs. Approved question crops stop at the printed mark tariff. Third-party extracts missing from a public AQA edition are recorded as unavailable. For any paper without its compulsory extract, the original public PDF and scheme remain accessible and the full-paper practice session is disabled. AQA's separate licensing for third-party extracts is documented in the [copyright policy](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy/copyright-policy-for-centres).

June 2017–2019 are outside the verified official catalogue. The historical AQA filestore candidate URLs checked returned 404. June 2026 is absent from public assessment resources and Centre Services is outside this import. AS and the coursework component are outside this bank. AQA’s supplementary indicative-content resources for the 2027 texts supplement existing questions and do not represent complete specimen booklets. [AQA 2027 text additions](https://www.aqa.org.uk/news/new-optional-texts-alevel-english-lit-spec).

## Build and integrate

Run tools/boards/aqa/discover.py once per qualification, with its public assessment resources URL and a common source destination. Then run:

```sh
python tools/aqaenglit/build.py --sources /path/to/source-cache
```

The source cache holds raw PDFs. Committed inventories in data/imports/aqaenglit/7712 and data/imports/aqaenglit/7717 record URLs and checksums. Integration must merge catalogue-fragment.json into data/subjects.json, pack-index-fragment.json into data/packs/index.json and report-index-fragment.json into data/reports/index.json. This checkpoint leaves shared registries to the integration branch. Acceptance testing and source checks are in progress.

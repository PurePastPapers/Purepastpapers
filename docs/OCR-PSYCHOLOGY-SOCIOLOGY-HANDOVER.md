# OCR A-level Psychology and Sociology

## Qualification selection

Use the June 2026 A-level results, comparing each board's total candidates examined or sat. AQA is already represented in the site.

| Subject | AQA | OCR | Comparable alternatives |
| --- | ---: | ---: | --- |
| Psychology | 66,392 (7182) | 4,627 (H567) | Pearson 4,013 (9PS0) |
| Sociology | 36,957 (7192) | 3,166 (H580) | Eduqas 1,705 |

[AQA June 2026 results, p. 4](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf#page=4) · [OCR June 2026 results, p. 2](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf#page=2) · [Pearson June 2026 results, p. 8](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf#page=8) · [Eduqas provisional results reproduction](https://examstats.gradewing.com/results/eduqas-a-level/sociology/?session=june&year=2026)

## Specifications and archive checkpoint

| Code | Specification issue | Verified live papers | Verified specimens | Verified reports |
| --- | --- | ---: | ---: | ---: |
| H567 | v1.5, April 2026 | 15 | 3 | 12 |
| H580 | v2.1, July 2026 | 15 | 3 | 12 |
| H569 | v1.0, April 2026 | 0 | 3 | 0 |
| H583 | v1.0, October 2026 | 0 | 3 | 0 |

H567 ends with the June 2028 assessment. OCR published separate H569 and H583 specifications for first teaching in September 2027 and first assessment in summer 2029. H580's revised specimens illustrate accessibility and wording changes from June 2027 within H580. H582 was a draft, superseded by accredited H583. The AS qualifications have separate codes and are outside these A-level counts.

[H567 transition announcement](https://www.ocr.org.uk/administration/support-and-tools/subject-updates/alevel-psychology-update-757969/) · [H569 assessment](https://www.ocr.org.uk/qualifications/as-and-a-level/psychology-h569-from-2027/assessment/) · [H580 sample paper revision](https://www.ocr.org.uk/administration/support-and-tools/subject-updates/asal-sociology-question-papers-751898/) · [H583 qualification](https://www.ocr.org.uk/qualifications/as-and-a-level/sociology-h183-h583-from-2027/)

Both active qualifications have all three September 2015 specification components for November 2021 and June 2022–2025. For each, OCR's current public assessment page has no complete June 2017–2019, autumn 2020 or June 2026 set. The summer 2020 and 2021 exam series were cancelled. No report is listed for the six November 2021 components. Public earlier publisher archives remain a source discovery gap. Accessibility ZIPs remain unverified for distinct questions. The H567 November 2021 component 02 post-exam correction is a separate source in the inventory. Every verified paper has its matching scheme. Sample paper and scheme downloads open their respective pages in the official combined document.

## Integration

Each of `data/imports/ocrpsychology`, `data/imports/ocrsociology`, `data/imports/ocrpsychologynew` and `data/imports/ocrsociologynew` has an `inventory.json`, `subject.json` and `archive-fragment.json`. The archive records are download-only. Keep them in the qualification paper list until the matching pack is accepted, then use the pack's paper record for that paper ID. The subject fragments leave Practice disabled at this checkpoint. No shared registry or school enrolment was modified.

Rebuild with `python -m tools.ocrhum.sources CACHE`. The script reuses OCR's assessment-page importer and checks downloaded PDF headers, cover scope, printed maximum and question/mark-scheme page offsets. The source inventory records the publisher URLs and SHA-256 values. The cache and source PDFs are external to the branch.

Practice extraction, question tagging, scoped feedback and browser acceptance remain in progress.

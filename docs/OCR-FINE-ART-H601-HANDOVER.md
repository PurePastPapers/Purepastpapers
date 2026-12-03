# OCR A-level Art & Design: Fine Art H601

H601 is Fine Art within OCR’s Art and Design A-level suite, qualification number 601/5088/9. The June 2026 provisional counts for the exact Fine Art endorsements are AQA 7202 (6,796), OCR H601 (2,264), Pearson 9FA0 (2,117) and Eduqas Fine Art (1,785). The figures concern A-level Fine Art, rather than the broader Art and Design suite. [AQA](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf) · [OCR](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf) · [Pearson](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf) · [Eduqas](https://www.eduqas.co.uk/media/b2sjrr2n/gce-eduqas-a-level-provisional-results-june-2026.pdf)

| Component | Assessment | Weight |
| --- | --- | ---: |
| H601/01 Personal investigation | Practical portfolio and related written study of at least 1,000 words | 60% |
| H601/02 Externally set task | One OCR theme or starting point, preparatory work and 15 hours of supervised response | 40% |

Both are internally assessed and externally moderated non-exam assessments. Their A-level assessment objectives are AO1–AO4. OCR has separate specification and assessment grid versions for the cohort completing by June 2027 and first teaching from September 2026. H201 is the separate AS Fine Art specialism. [OCR specification overview](https://www.ocr.org.uk/qualifications/as-a-level-gce/art-and-design-h200-h600-from-2015/specification-at-a-glance/)

The subject has zero written papers, zero scored bank questions and zero Build a Test entries. The released externally set task briefs and sample are authentic common resources for H600–H606, including H601. The assessment inventory records the sample, three released briefs, the 2025 presentation, two specifications, two grids and four moderators’ reports. Documents stay on OCR’s website. This preserves the whole briefs, including third-party artwork and references, without copying those assets into the repository. Other historic briefs and secure resources are outside the verified public archive. [OCR assessment resources](https://www.ocr.org.uk/qualifications/as-and-a-level/art-and-design-h200-h600-from-2015/assessment/)

## Integration

Append the subject from `data/imports/ocrfineart/catalogue-fragment.json` to the runtime catalogue and its seed source. `data/specs/OCR_ALEVEL_ART_H601.json` supplies official section and assessment-objective navigation metadata. The base papers and questions files are intentionally empty arrays required by `getBundle()`. There is no pack index entry. The existing no-written UI gives the OCR assessment catalogue link. It returns before rendering `assessment_references` on the past papers view, so individual reference links need the integration lead’s shared UI wiring to appear directly in-app. Every link remains available through the existing official landing-page entry point. The AQA 7202 entry is independent.

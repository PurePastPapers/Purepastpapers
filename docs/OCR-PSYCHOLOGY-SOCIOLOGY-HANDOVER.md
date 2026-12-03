# OCR A-level Psychology and Sociology

## Qualification selection

Use the June 2026 A-level results, comparing each board's total candidates examined or sat. AQA is already represented in the site.

| Subject | AQA | OCR | Comparable alternatives |
| --- | ---: | ---: | --- |
| Psychology | 66,392 (7182) | 4,627 (H567) | Pearson 4,013 (9PS0), Eduqas 2,011 |
| Sociology | 36,957 (7192) | 3,166 (H580) | Eduqas 1,705 |

[AQA June 2026 results, p. 4](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf#page=4) · [OCR June 2026 results, p. 2](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf#page=2) · [Pearson June 2026 results, p. 8](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf#page=8) · [Eduqas June 2026 results](https://www.eduqas.co.uk/media/b2sjrr2n/gce-eduqas-a-level-provisional-results-june-2026.pdf)

## Specifications and archive checkpoint

| Code | Specification issue | Verified live papers | Verified specimens | Verified reports |
| --- | --- | ---: | ---: | ---: |
| H567 | v1.5, April 2026 | 15 | 3 | 12 |
| H580 | v2.1, July 2026 | 15 | 3 | 12 |
| H569 | v1.0, April 2026 | 0 | 3 | 0 |
| H583 | v1.0, October 2026 | 0 | 3 | 0 |

H567 ends with the June 2028 assessment. OCR published separate H569 and H583 specifications for first teaching in September 2027 and first assessment in summer 2029. H580's revised specimens illustrate accessibility and wording changes from June 2027 within H580. The final H580 assessment date remains unconfirmed in OCR's public materials. H582 was a draft, superseded by accredited H583. The AS qualifications have separate codes and are outside these A-level counts.

[H567 transition announcement](https://www.ocr.org.uk/administration/support-and-tools/subject-updates/alevel-psychology-update-757969/) · [H569 assessment](https://www.ocr.org.uk/qualifications/as-and-a-level/psychology-h569-from-2027/assessment/) · [H580 sample paper revision](https://www.ocr.org.uk/administration/support-and-tools/subject-updates/asal-sociology-question-papers-751898/) · [H583 qualification](https://www.ocr.org.uk/qualifications/as-and-a-level/sociology-h183-h583-from-2027/)

Both active qualifications have all three September 2015 specification components for November 2021 and June 2022–2025. For each, OCR's current public assessment page has no complete June 2017–2019, autumn 2020 or June 2026 set. The summer 2020 and 2021 exam series were cancelled. No report is listed for the six November 2021 components. OCR still publicly serves the H567 June 2017 research-methods question paper and the June 2018 H567 schemes. Complete matched off-list sets remain a source discovery gap. The modified-format lists record the verified download bytes and qualification-specific members in each `modified-archive-evidence.json`. These list large-print versions and separate inserts. The H580 June 2024 ZIP also contains files for H573. Full question-content parity across the modified PDFs remains unverified. The H567 November 2021 component 02 post-exam correction is a separate source in the inventory. Every verified paper has its matching scheme. Sample paper and scheme downloads open their respective pages in the official combined document.

## Integration

Each of `data/imports/ocrpsychology`, `data/imports/ocrsociology`, `data/imports/ocrpsychologynew` and `data/imports/ocrsociologynew` has an `inventory.json`, `subject.json` and `archive-fragment.json`. The archive records provide the PDF fallback. Keep them in the qualification paper list and load the corresponding scored packs through the pack index. The content repository takes the scored pack’s paper metadata when both share a paper ID. The H567 Psychology fragment has Practice disabled. The integration checkpoint registers the four official archives. H580, H583 and H569 use their scored pack fragments. H567 uses publisher PDFs and available report URLs from its archive records, while its local pack, crop and scoped-report directories stay outside deployment.

Rebuild with `python -m tools.ocrhum.sources CACHE`. The script reuses OCR's assessment-page importer and checks downloaded PDF headers, cover scope, printed maximum and question/mark-scheme page offsets. The source inventory records the publisher URLs and SHA-256 values. The cache and source PDFs are external to the branch.

## Sociology Practice

| Qualification | Scored papers | Individual questions | Reports | Scoped report entries |
| --- | ---: | ---: | ---: | ---: |
| H580 | 15 live, 3 specimens | 180 | 12 | 144 |
| H583 | 3 specimens | 30 | 0 | 0 |

The choice runner offers all three options on components 01 and 03. Every candidate sits the compulsory work and one complete option. Component 02 is compulsory. The approved source for each referenced A/B stimulus is cropped and attached without adding marks. Current-spec H580 essay evidence includes the exact assessment-objective appendix pages named by each option. H583 keeps its own qualification identity, eligibility, question numbering and raw-mark scale.

- Packs and image catalogues live in `data/packs/ocrsociology{,new}/` and `data/ocrsociology{,new}-assets/`.
- Specification trees live in `data/specs/OCR_ALEVEL_SOC_H580.json` and `data/specs/OCR_ALEVEL_SOC_H583.json`. Topic tags point to the matching OCR key question within its module. The paper/section prefix disambiguates OCR's locally numbered prompts.
- The per-qualification `pack-index-fragment.json` and `report-index-fragment.json` live under `data/imports/ocrsociology{,new}/`. The report data in `data/reports/ocrsociology/` links to the relevant official report pages and preserves the publisher's question scope.
- Rebuild from the verified public PDFs with `python -m tools.ocrhum.build_sociology CACHE/sources --code H580` and repeat for `H583`.
- `node --test tests/ocr-humanities-sources.test.mjs tests/ocr-sociology-bank.test.mjs` validates official identity, all choice permutations, the question/paper schemas, lossless asset hashes, and report targets.
- `tools/ocrhum/browser.cjs` loads the ordinary app with the staged catalogue and confirms source/scheme images, Build a Test marking and review, and the full-paper option total. The browser uses a local demo profile.
- Manually compared H580 June 2022 Paper 2 Q1 Source A (axes, legend, values and attribution), June 2022 Paper 1 Q7 (number and tariff), June 2025 Paper 1 Q5 (indicative content and the three AO levels in Appendix 2), and June 2025 Paper 3 Q6 (continued answer row and Appendix 3) with the respective OCR originals.

## H569 Psychology specimens

All three official specimens are scored, with 34, 19 and 23 units respectively. No live examination has taken place under H569. The assessed options in Paper 3 are Child psychology, Environmental psychology, and Sport and exercise psychology. Criminal psychology and mental health are compulsory. Each complete option produces the same 80-mark paper total.

- The H569 subject, pack-index and report-index fragments live under `data/imports/ocrpsychologynew/`. Scored records and source media live in `data/packs/ocrpsychologynew/` and `data/ocrpsychologynew-assets/`; `data/specs/OCR_ALEVEL_PSYCH_H569.json` uses H569’s numbered official specification points.
- `python -m tools.ocrhum.build_psychology_specimen CACHE/sources` builds the exact prompt and scheme images and reviewed source contexts. The research scenarios travel with the specific parts that use them. The original question is expandable as unscored context.
- `node --test tests/ocr-psychology-specimen.test.mjs` checks all choice totals, identity, source crop digests and the link between research-methods parts 26(b) and 26(c). 26(a) and the two courtroom subparts 6(b)(i) and 6(b)(ii) remain individually selectable.
- Chromium exercised the paper links, Individual Questions, linked calculation parts, Build a Test marking and review, and the full Applied psychology specimen option selection.
- Compared the printed multiple-choice scheme for Research methods Q3, the critical-value table and tariff on Q26(c), the Core studies rubric for 13(b)(ii), and the Applied psychology 6(b)(ii) crop to their PDF originals.

## H567 Psychology

H567 has 15 live papers and three specimens with verified downloads. The staged review packs contain 466 scored candidates, covering 387 live parts and 79 specimen parts. All six combinations of the four Applied psychology options reconcile to 105 marks on each applicable paper.

OCR's public H567 June 2024 Paper 2 removes the source needed for Q11(a)–(f). June 2025 Paper 2 likewise removes the source for Q10(a)–(f). Both papers retain 70 marks of scored candidates. The publisher source links remain available. The reviewed source configuration includes the exact November 2021 7(e) correction and its dependency on 7(d).

- `data/imports/ocrpsychology/practice-preflight.json` records 478 printed candidate parts, the 12 withheld parts, and checksums and scope counts for the 12 examiner reports.
- The candidate `pack-index-fragment.json` entries are disabled pending the final source review. The candidate `report-index-fragment.json` has 293 official page links to eligible question/part scopes. The candidate report files live in `data/imports/ocrpsychology/reports/`. Leave these files and fragments outside the runtime indexes until the remaining per-unit review is accepted. The verified downloads can be integrated independently from `archive-fragment.json`.
- Candidate packs and WebP catalogues live under `data/packs/ocrpsychology/` and `data/ocrpsychology-assets/`. Use `python -m tools.ocrhum.inspect_h567 CACHE/sources --output AUDIT --private-review-packets DIR`, followed by `python -m tools.ocrhum.build_h567 CACHE/sources DIR --output STAGE` for a fresh private replay.
- `node tools/ocrhum/validate_h567.mjs .` verifies source and image checksums, schemas, compulsory and choose-two totals, 12 withheld parts, and linked-part behavior. The Chromium overlay exercises source and scheme rendering, Build a Test marking and review, and a full two-option paper. It confirms June 2025 Paper 2 Q1(a) opens its feedback on page 5 and excludes Q1(b)'s page 6 link.
- The source comparisons found and corrected a shared scatter diagram for 2021 Research methods 3(b), the one-mark 2024 Research methods Q33 rows, research-design continuation grids, and the separately printed applied-option level grids. Final source review still needs to check any remaining legacy rubric continuations, scenario links and topic assignments before Practice activation.

## Registered browser check

Run `OCR_REGISTERED=1 node tools/ocrhum/browser.cjs` against the local site. Chromium replayed all three scored qualifications through Individual Questions, Build a Test self-marking and saved review, and a full-paper option choice. The current H567 qualification opened an official specimen and a live paper with its matching publisher question paper, scheme and examiner report. It offered no interactive written sitting. H569 and H583 remain separately identified future specifications with specimen papers only.

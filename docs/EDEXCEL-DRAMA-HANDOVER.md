# Pearson Edexcel A-level Drama and Theatre 9DR0

## Selection and written coverage

The June 2026 published qualification cohorts put Pearson Edexcel 9DR0 first with 2,686 candidates and AQA 7262 second with 2,086. Eduqas reported 1,559, WJEC's Wales specification reported 593 and Cambridge OCR H459 reported 495. These are specification-specific provisional results. The Welsh WJEC and Eduqas entries refer to separate assessments. The source URLs and figures are in `data/imports/edxdrama/inventory.json`. Keep the existing Eduqas enrolment and school text choices.

The Pearson [Issue 6 specification](https://qualifications.pearson.com/content/dam/pdf/A%20Level/Drama-and-Theatre/2016/Specification%20and%20sample%20assessments/a-level-drama-spec.pdf) defines one written examination, 9DR0/03 Theatre Makers in Practice, worth 80 marks and 150 minutes. Component 1, Devising, is a devised performance and portfolio internally assessed and externally moderated. Component 2, Text in Performance, is externally assessed practical performance. Those practical components have no written test-builder entries. AS 8DR0 is outside this bank.

| Written source | Status |
| --- | --- |
| June 2018, June 2019, October 2020, November 2021, June 2022–25 | 8 released papers, 48 numbered questions, 256 selectable question/text combinations |
| Official Issue 2 sample assessment | 1 source, 6 numbered questions, 32 selectable question/text combinations |
| June 2026 and additional specimen | Pearson catalogue marks the documents as secure. Excluded. |
| Modified paper ZIPs | Official alternate formats of the same assessment. Linked for the five catalogued released series. The June 2025 ZIP also contains unrelated 9DT0 material as published. |
| November 2021 examiner report | Pearson published a notice that entries were insufficient for detailed feedback. No question feedback assigned. |

Pearson lists 2020 as October, while the recycled question paper and source booklet retain the June cover date. Use the Pearson exam-series classification. Use the printed paper reference and date as source evidence when the public filename differs. The public question-paper PDF includes the Section B source booklet. The 2020 standalone booklet is available as an additional link. The question-paper-only sample duplicates the collated sample. Source PDFs and candidate-response scans stay on Pearson.

## Routes and marking

Each Component 3 sitting has 216 legal combinations. Each combines one Section A live-production question (20 marks), two independently assessable Section B questions for the same one of six set texts (18 + 18 marks), and one Section C directing question for one of nine texts (24 marks). The selected paper is four answers and 80 marks. Individual Questions and Build a Test can use either Section B question on its own with the shared source booklet passage. Section C uses the printed named passage and the candidate's clean copy. Alternate editions of the same play are included in the passage reference and share one assessed response.

Section A uses the student's eligible production and theatre evaluation notes under the board's rules. Section B provides an unseen extract and expects work as a performer and as a designer, with reference to the whole play. Section C expects a chosen prescribed practitioner different from the one studied in Component 1, a production concept for a contemporary audience and knowledge of the original performance conditions. The specification tree identifies the prescribed playwrights, editions and practitioners. Its skill IDs refer to printed component sections because Pearson does not number the prose bullets individually.

Question and mark-scheme crops are lossless WebP from the released source PDFs. The Section C scheme combines the selected text's guidance, the question's common guidance and its levels. Section B's third-party play extracts link to the official pages. Context images and links add no marks. Seven examiner reports include 59 indexed sections, comprising 38 question headings and 21 labelled section headings. Feedback is attached to the printed question or its whole section where reported. Report examples remain available through the source PDF.

## Reproduce and validate

```sh
python -m tools.drama.edexcel_sources --cache /path/to/cache --refresh
python -m tools.drama.edexcel_build --cache /path/to/cache
python -m tools.drama.edexcel_reports --cache /path/to/cache
node --test tests/edexcel-alevel-drama.test.mjs
```

All 26 subject tests passed after generation. They cover source digests, original numbering, the nine booklets, all 216 routes per booklet, runtime Practice eligibility, independent Section B items, exact asset references and examiner-report matching. Manual visual samples matched each displayed item to its source for June 2018 Q1, June 2025 Q4, June 2025 Q5's Hedda Gabler scheme row and the official sample Q6. The June 2025 report comparison on PDF page 8 verified the Q4 paragraph boundary and separated the following Section B summary. The source-layout review remains sampled. The staged June 2025 paper passed actual Chromium checks for Individual Questions, set-text choices and examiner feedback, independently selected Build a Test questions, self-marking and review, a full-paper 80-mark route, 390px layout and the combined PDF download. The temporary catalogue merge passed data validation with zero errors and 98 existing warnings.

## Integration

- Add `data/imports/edxdrama/subject.json` to `data/subjects.json`.
- Merge `data/imports/edxdrama/pack-index.json` and `data/imports/edxdrama/report-index.json` into the existing pack and report indexes. Copy the staged reports from `data/imports/edxdrama/reports/` to `data/reports/edxdrama/` when enabling the bank.
- Register the entry from `data/imports/edxdrama/set-texts.json` in `js/config/set-texts.config.js`. Keep Reach's fixed subject data.
- The paper records carry `choice_group_labels` and `choice_option_labels`. The shared paper modal needs to use these optional labels before its existing fallback. With the baseline modal, several Pearson choices print the same question numbers because the original paper reuses those numbers across texts. The existing selection engine already enforces the correct route and total.
- Run `tools/drama/browser-alevel-drama.cjs` against a local site server with Playwright. It loads staged data through the app's real Practice and paper routes. The hosted site requires the integration commit.

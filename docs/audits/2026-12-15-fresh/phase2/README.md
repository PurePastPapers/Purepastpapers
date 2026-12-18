# Six-paper follow-up

The review baseline is merge commit `33166de9cbd5a1878ad9fec9a9baccd2df7afd6d`.
This is a targeted follow-up to PR #646. It covers every scored item on the six
selected papers. The 11,400-ID audit uses its separate pinned manifest.

[Manifest](manifest.csv) · [Official sources and hashes](official-sources.json) ·
[Reviewer assignments](assignments.json) · [Per-item baseline verdicts](baseline-verdicts.jsonl) ·
[Coverage counts](coverage.json)

## Baseline coverage

| Paper | Scored IDs | Two reviews | Both passed every dimension | At least one defect verdict | At least one unverified dimension |
|---|---:|---:|---:|---:|---:|
| OCR GCSE Geography A J383/03, November 2021 | 25 | 25 | 0 | 15 | 25 |
| OCR GCSE Geography B J384/03, June 2022 | 14 | 14 | 0 | 9 | 14 |
| Eduqas GCSE Geography A Component 3, Summer 2019 | 24 | 24 | 0 | 24 | 12 |
| Eduqas GCSE Geography B Component 3, Summer 2018 | 24 | 24 | 0 | 24 | 24 |
| Edexcel AS Further Maths 8FM0/23, June 2018 | 13 | 13 | 12 | 1 | 0 |
| Edexcel A-level Further Maths 9FM0/01, June 2024 | 22 | 22 | 22 | 0 | 0 |
| **Total** | **122** | **122** | **34** | **73** | **75** |

Two different GPT-6 Luna instances at max reasoning reviewed each item.
There are 244 verdict rows. The defect and unverified columns count distinct
items and can overlap. Defect flags describe the pinned baseline before
adjudication and repairs. The audit retained distinct examiner-report verdicts
where reviewers judged full-PDF access differently. The remediation ledger
identifies the observed result independently of those labels. Sixty-six
submitted rows lacked one or more proposed fixes. A later Luna pass supplied
89 proposals, identified in the ledger as remediation annotations. It did
not change the original evidence, status or severity.

## Baseline defect flags by dimension

Each cell counts distinct scored IDs with at least one defect verdict in that
dimension. The same ID can appear in several columns. These figures include
disagreements that were resolved or left open through adjudication.

| Paper | Visuals | Structure | Mark scheme | Examiner report | Metadata | Delivery |
|---|---:|---:|---:|---:|---:|---:|
| OCR J383/03, November 2021 | 3 | 0 | 1 | 0 | 12 | 1 |
| OCR J384/03, June 2022 | 3 | 0 | 1 | 0 | 7 | 1 |
| Eduqas Geography A Component 3, Summer 2019 | 6 | 5 | 4 | 24 | 6 | 7 |
| Eduqas Geography B Component 3, Summer 2018 | 5 | 5 | 14 | 24 | 12 | 9 |
| Edexcel 8FM0/23, June 2018 | 1 | 0 | 0 | 0 | 0 | 0 |
| Edexcel 9FM0/01, June 2024 | 0 | 0 | 0 | 0 | 0 | 0 |

## Repairs

- Eduqas Geography B Summer 2018 Component 3. Corrected shifted or
  overextended mark scheme rows, including Q3(a)(iii) and Q3(b) on scheme
  PDF page 12. Restored the Q3(b) response table and the Graph 3.1 context
  for Q3(c), using the original insert as required. Kept distinct content
  and spelling, punctuation and grammar rubrics for the one Q3(f) essay.
- OCR November 2021 J383/03 Q5 and June 2022 J384/03 Q4. Restored the
  complete 11- and 15-mark schemes, including continuation levels and
  Appendix 1 spelling, punctuation and grammar criteria on PDF pages 14–16
  and 17–20 respectively. Corrected verified duplicate lead-in crops and
  geography mappings in the reviewed papers.
- Eduqas Geography A Summer 2019 Component 3. Restored both printed
  choice tables from question PDF pages 4 and 8, removed following-part
  material, widened fieldwork rubrics and moved the complete floodplain
  diagram into its own 3(b)(ii) card. Linked the separate writing-quality
  criterion to its Q3(e) essay response and retained the two mark limits.
- Added exact official examiner-report page links for all 62 scored IDs on
  the two Eduqas papers and the June 2022 OCR paper. The links include
  the continuation page where needed and keep the original feedback in
  the publisher PDF. The November 2021 OCR paper's report remains
  unverified. OCR's public series listing links the paper, mark scheme
  and booklet but does not list an examiner report for that component.
- Edexcel AS Further Maths 8FM0/23 June 2018 Q4. Kept the complete
  contingency tables and seven-mark prompt from question PDF page 14
  and removed the unused answer scan. The scheme uses the same source
  bytes as the baseline.

The [OCR pattern screen](ocr-pattern-screen.json) covers the other packs in
the two OCR Geography banks. A single recorded scheme page was a review
flag, with publisher PDF inspection required to confirm an omission.

## Independent retests and remaining scope

The final diff affects 81 sampled IDs and three out-of-sample IDs. It changes
content, crops, scoring presentation or metadata for 64 sampled IDs and the
three added OCR marking cases. It maps examiner report pages for 62 sampled
IDs, with overlap between these counts.

The out-of-sample marking repairs are OCR J383/03 June 2022 Q5 and OCR J384
November 2021 component 01 Q5 and component 03 Q4. Each was checked against
the hash-matched official PDF and independently retested in the app. The
J384/03 rubric follows the source, whose separate SPaG grid has a zero-mark row.

The per-ID browser evidence records the result at the scored identity. Linked
subparts can share a dashboard card or the essay response. Exact mark limits
continue to apply to each ID. The saved-test replay verified the affected
fingerprints against the old release and checked the part caps. The follow-up
branch incorporates the main branch's answer editor from `44daa8da`, with
both separate essay criteria exercised on the combined code. Earlier
exports that had incomplete question material use the existing revised-prompt
notice. PDF and browser screenshots remain in the local audit checkpoint.

[Changed item scope](follow-up-retest-scope.json) ·
[Saved-test replays](snapshot-replays.json) ·
[Source adjudications](geography-adjudication.jsonl) ·
[Independent examiner-report and Further Maths retests](report-further-retest.jsonl) ·
[Independent OCR retests](ocr-retest.jsonl) ·
[Independent OCR extension retests](ocr-extension-retest.jsonl) ·
[Eduqas A initial retests](eduqas-a-retest.jsonl) ·
[Eduqas A final retests](eduqas-a-final-retest.jsonl) ·
[Eduqas B retests](eduqas-b-retest.jsonl) ·
[Eduqas B final crop retest](eduqas-b-final-retest.jsonl)

The verified Geography issues point to additional work on multi-page OCR
extended-response schemes and Eduqas crop boundaries at page and tariff
transitions. The remaining known gaps include the OCR November 2021 examiner
report and finer-grained trade and resource topic mapping in the OCR spec tree.
The other papers in these banks were outside the dual-reviewed six-paper
batch.

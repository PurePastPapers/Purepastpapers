# AQA A-level History 7042

The subject ID is `AQA_ALEVEL_HIST_7042`. AQA ranks first by June 2026 A-level History cohort, with 19,640 candidates. Edexcel 9HI0 had 13,506 and OCR H505 had 10,025. The three account for 43,171 of the reported UK total of 46,960. Edexcel Route H remains a separate bank. [AQA results](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf) · [Pearson results](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf) · [OCR results](https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf) · [Royal Historical Society, reporting the JCQ total](https://royalhistsoc.org/history-a-level-numbers-2026/)

## Verified archive

All 231 written booklets from the official assessment-resources listing have matched, downloaded and hashed question papers and schemes. The inventory records all 561 listed documents, including one NEA report kept in the separate Historical Investigation record. The copyright basis is the owner's board permission and the public editions supplied by AQA. The public PDFs pass AQA's published file size and SHA-1 and have recorded SHA-256 digests. [AQA assessment resources](https://www.aqa.org.uk/subjects/history/a-level/history-7042/assessment-resources)

| Public sitting | Booklets | Original questions | Playable questions | Complete sittings | Report PDFs | Question-specific report links |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| November 2020 | 28 | 112 | 102 | 18 | 0 | 0 |
| November 2021 | 23 | 92 | 82 | 13 | 0 | 0 |
| June 2022 | 30 | 120 | 110 | 20 | 27 | 99 |
| June 2023 | 30 | 120 | 106 | 16 | 27 | 96 |
| June 2024 | 30 | 120 | 106 | 16 | 27 | 95 |
| June 2025 | 30 | 120 | 105 | 15 | 17 | 60 |
| Official specimens, Sets 1 and 2 | 60 | 240 | 216 | 36 | 0 | 0 |
| **Total** | **231** | **924** | **827** | **134** | **98** | **350** |

The 97 partial booklets have a stimulus that AQA identifies as withheld and retain all three independently answerable essays. A full paper offers Q01 and exactly two of Q02–Q04, for 80 marks. Partial booklets offer 50 of 80 marks under the same essay choice and link to the publisher copy. The sum of marks per available sitting is 15,570 after applying the choice limit to every booklet. Build a Test can select individually answerable essays across papers and uses the 45-minute essay and 60-minute evaluation timings published by AQA. [Scheme of assessment](https://www.aqa.org.uk/subjects/history/a-level/history-7042/specification/scheme-of-assessment)

Published variants include the June 2025 replacement with printed code `7042/1LR` under option 1L. The November 2020 and November 2021 archives include PDFs prepared for June. The public June 2023 1E question paper is large print and keeps its original layout. The 2P Set 2 Q02 source omits the printed tariff and its paired scheme confirms 25. That crop preserves the omission, and the unit records the scheme as tariff provenance.

The archive covers all 11 breadth and 19 depth options. Option 1K has 24 playable essays across eight booklets. AQA withholds required Q01 material in every listed 1K edition, leaving full-paper sittings available in the other 29 options. November 2020 lists no 2C or 2T. November 2021 lists no 1B, 1E, 1F, 2C, 2K, 2M or 2T. The current AQA listing supplies no June 2017–2019 or June 2026 written booklets. AS 7041 is a separate qualification and outside this delivery. Historical Investigation `7042/C` is 40 marks of NEA with a separate report and no written paper. No separate stimulus insert was listed for these written booklets. The Q01 images preserve Extracts A–C for breadth or Sources A–C for depth as grouped, unscored context, including printed attributions.

Examiner feedback links use a printed, question-specific heading or the publisher's explicit inline question label. They link to the relevant pages of each full PDF. Pages shared by two questions may also contain adjacent commentary. No report is listed for the dated November sittings or the specimen sets. In 2022–2024 the archive has no reports for 1E, 2C and 2T. In 2025 the missing options are 1A, 1B, 1C, 1D, 1E, 1H, 2B, 2C, 2E, 2N, 2O, 2S and 2T. Unavailable Q01 units do not acquire a practice feedback entry.

## Integration

Use these fragments from `data/imports/aqahist/`.

- Merge `subject-registry-fragment.json` as one qualification entry in `data/subjects.json`.
- Append `pack-index-fragment.json` entries to the runtime pack index, and merge the paper IDs in `report-index-fragment.json` into the runtime report index. Preserve independent entries for existing boards.
- The qualification uses `data/specs/AQA_ALEVEL_HIST_7042.json` and the existing per-subject base paper and question paths. It resolves the lazy lossless assets through `data/aqahist-assets/`.
- The shared route engine can scope these records to one of 99 legal breadth/depth pairs. There is exactly one AQA-designated British option per pair. The pairs 1C + 2C and 1D + 2F are excluded. The shared chooser currently uses Further Maths copy including “Core Pure”, and renders route cards in a single list. Adapt copy and option affordances with the integration lead before launch. The draft supplies declarative options and keeps the shared UI outside the branch.
- Topic tags reference the official specification v1.5. The PDF's chronological headings and bullets are authored in order. AQA does not number each bullet, so the generated reference identifies its option, heading position and bullet position, with its source page. The questions have 176 provisional bullet tags, 550 chronological-topic tags and 101 wider option tags. The broad tags stay broad where the dates or wording do not support tighter matching. Individual subject-expert review of bullet assignments and component-specific notional grade boundaries remain open. No textbook edition or teaching-year mapping was supplied.

## Reproduction and checks

Run from the repository root. Keep publisher PDFs in the private source cache.

```sh
R=../aqa-7042-research
python3 tools/boards/aqa/discover.py 7042 \
  --page https://www.aqa.org.uk/subjects/history/a-level/history-7042/assessment-resources \
  --dest "$R"
curl -fL https://cdn.sanity.io/files/p28bar15/green/2c896bdee6a0bd2c11452368cac03109175832d3.pdf \
  -o "$R/spec.pdf"
PYTHONDONTWRITEBYTECODE=1 python3 -m tools.aqa_history.build "$R/7042" "$R/spec.pdf"
node --test tests/aqa-history-bank.test.mjs
node tools/browser-aqa-history.mjs
```

The coverage inventory identifies publisher URLs, source hashes, sitting and option, missing extracts and scoped report targets. The builder checks the paper–scheme stem match, printed marks, the correct assessment objective, all five mark levels and the indicative content boundary. Specs, route scope, three choose-two combinations per paper, full versus partial behavior, asset hashes and report identities are checked in the Node test. Manual source comparison sampled June 2025 1A Q01 across pages 2–3, June 2025 2R Q02 scheme across pages 9–11, June 2025 1LR Q03, June 2023 1E Q04 large print, and Set 2 2P Q02. The local Chromium smoke selected and saved 1A + 2A through the route chooser, checked both prohibited pairs, and passed Individual Questions, scoped report links, opt-in Build a Test PDF download, explicit zero self-marking and saved review. It also passed an original choose-two sitting, saved the result out of 80, and verified the partial paper PDF fallback. It applies the three integration fragments inside its isolated browser session. The existing runtime index passed data validation with zero errors. The wider suite in the sparse worktree had 772 passes, 101 failures and one skip. The output includes missing assets and the report index for existing subjects.

Draft branch `alevel-aqa-history` is for integration review. Production verification belongs to the integrated release. [Draft PR #192](https://github.com/PurePastPapers/Purepastpapers/pull/192)

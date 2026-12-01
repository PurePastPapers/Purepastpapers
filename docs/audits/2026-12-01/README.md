# PurePastPapers question-bank audit, 1 December 2026

The main audit fixes merged in [PR #155](https://github.com/PurePastPapers/Purepastpapers/pull/155). The two June 2019 AQA GCSE Psychology examiner reports merged in [PR #159](https://github.com/PurePastPapers/Purepastpapers/pull/159).

The inventory covered 40 registered subjects, 52 qualification and board rows, 1,659 catalogue records and 25,711 question lookup records. There are 25,358 eligible practice units. Every eligible unit has a stored scheme crop, inline scheme or official scheme link.

The local browser walkthroughs reached scoring for all 50 populated Individual Questions rows, reopened all 50 Build a Test reviews and reopened all 48 rows offering full sittings. The two Applied Science rows have partial specimen practice. The two Art rows have no written exam. These are representative named-question journeys per qualification row. Structural and asset checks cover the complete indexed corpus.

The current [GitHub verification](https://github.com/PurePastPapers/Purepastpapers/actions/runs/46694728875) ran 821 tests. It passed 819 with two optional skips and zero failures. The validator reported zero errors and 83 partial-extraction warnings. The scan decoded 70,682 assets across 1,048 catalogues, checked 34,782 source-coordinate pairs and checked 2,976 external document URLs.

The [machine-readable ledger](findings.json) records the repaired issue groups, affected counts and IDs where available, committed regression/source references, source ambiguities and release blockers. The [CSV](bank-coverage.csv) contains all 52 rows.

## Release and evidence limits

Production replay remains pending. The latest direct release fingerprint check at 16:42 UTC matched zero of eleven release-specific files. Subsequent verification needs access to the workspace or an authenticated Cloudflare deployment history.

Six additional OCR PE reports for 2018, 2019 and Autumn 2020 were source-checked and implemented in local commits `faebdca8` and `2cf9b289`. Workspace access ended before these changes could be pushed. Finding B01 lists the exact papers and source identifiers.

The full per-record inventory, screenshots, workbook and evidence ZIP were generated in the workspace. Their export is blocked by the unavailable environment. This repository delivery preserves the recorded results and stable code, tests and report sources.

## Coverage by qualification

The columns show the furthest local step verified in a named sample. Production verification is pending for this release. Device coverage uses desktop, phone-sized and iPad-sized Chromium emulation.

| Subject | Level | Board | Specification | Individual Questions | Build a Test | Past Paper Practice |
| --- | --- | --- | --- | --- | --- | --- |
| Mathematics | A-Level | Edexcel | 9MA0 | Scored | Scored, review reopened | Scored, review reopened |
| Mathematics | AS | Edexcel | 8MA0 | Scored | Scored, review reopened | Scored, review reopened |
| Further Mathematics | A-Level | Edexcel | 9FM0 | Scored | Scored, review reopened | Scored, review reopened |
| Further Mathematics | AS | Edexcel | 8FM0 | Scored | Scored, review reopened | Scored, review reopened |
| Biology | A-Level | Edexcel | 9BN0 | Scored | Scored, review reopened | Scored, review reopened |
| Biology | AS | Edexcel | 8BN0 | Scored | Scored, review reopened | Scored, review reopened |
| Chemistry | A-Level | OCR | H432 | Scored | Scored, review reopened | Scored, review reopened |
| Chemistry | AS | OCR | H032 | Scored | Scored, review reopened | Scored, review reopened |
| Physics | A-Level | Edexcel | 9PH0 | Scored | Scored, review reopened | Scored, review reopened |
| Physics | AS | Edexcel | 8PH0 | Scored | Scored, review reopened | Scored, review reopened |
| Computer Science | A-Level | OCR | H446 | Scored | Scored, review reopened | Scored, review reopened |
| Computer Science | AS | OCR | H046 | Scored | Scored, review reopened | Scored, review reopened |
| Geography | A-Level | AQA | 7037 | Scored | Scored, review reopened | Scored, review reopened |
| Geography | AS | AQA | 7036 | Scored | Scored, review reopened | Scored, review reopened |
| History | A-Level | Edexcel | 9HI0 | Scored | Scored, review reopened | Scored, review reopened |
| Government & Politics | A-Level | AQA | 7152 | Scored | Scored, review reopened | Scored, review reopened |
| English Literature | A-Level | Edexcel | 9ET0 | Scored | Scored, review reopened | Scored, review reopened |
| English Literature | AS | Edexcel | 8ET0 | Scored | Scored, review reopened | Scored, review reopened |
| Psychology | A-Level | AQA | 7182 | Scored | Scored, review reopened | Scored, review reopened |
| Psychology | AS | AQA | 7181 | Scored | Scored, review reopened | Scored, review reopened |
| Sociology | A-Level | AQA | 7192 | Scored | Scored, review reopened | Scored, review reopened |
| Sociology | AS | AQA | 7191 | Scored | Scored, review reopened | Scored, review reopened |
| Film Studies | A-Level | WJEC Eduqas | A670QS | Scored | Scored, review reopened | Scored, review reopened |
| Drama and Theatre | A-Level | WJEC Eduqas | A690QS | Scored | Scored, review reopened | Scored, review reopened |
| Spanish | A-Level | AQA | 7692 | Scored | Scored, review reopened | Scored, review reopened |
| Art & Design: Fine Art | A-Level | AQA | 7202 | No written exam | No written exam | No written exam |
| Applied Business | Level 3 | OCR | Cambridge Technical | Scored | Scored, review reopened | Scored, review reopened |
| IT: Data Analytics | Level 3 | OCR | H119 | Scored | Scored, review reopened | Scored, review reopened |
| IT: Data Analytics | Level 3 | OCR | H019 | Scored | Scored, review reopened | Scored, review reopened |
| Sport | Level 3 | OCR | Cambridge Technical | Scored | Scored, review reopened | Scored, review reopened |
| Applied Science | Level 3 | OCR | H151 | Scored | Scored, review reopened | Partial specimen detail |
| Applied Science | Level 3 | OCR | H051 | Scored | Scored, review reopened | Partial specimen detail |
| Mathematics | GCSE | Edexcel | 1MA1 | Scored | Scored, review reopened | Scored, review reopened |
| Combined Science (Double Award) | GCSE | Edexcel | 1SC0 | Scored | Scored, review reopened | Scored, review reopened |
| Biology (Triple / Separate Science) | GCSE | Edexcel | 1BI0 | Scored | Scored, review reopened | Scored, review reopened |
| Chemistry (Triple / Separate Science) | GCSE | Edexcel | 1CH0 | Scored | Scored, review reopened | Scored, review reopened |
| Physics (Triple / Separate Science) | GCSE | Edexcel | 1PH0 | Scored | Scored, review reopened | Scored, review reopened |
| Computer Science | GCSE | OCR | J277 | Scored | Scored, review reopened | Scored, review reopened |
| English Language | GCSE | AQA | 8700 | Scored | Scored, review reopened | Scored, review reopened |
| English Literature | GCSE | WJEC Eduqas | C720QS | Scored | Scored, review reopened | Scored, review reopened |
| Geography | GCSE | AQA | 8035 | Scored | Scored, review reopened | Scored, review reopened |
| History | GCSE | OCR | J411 | Scored | Scored, review reopened | Scored, review reopened |
| Religious Studies (RE) | GCSE | AQA | 8062 | Scored | Scored, review reopened | Scored, review reopened |
| Spanish | GCSE | Edexcel | 1SP1 | Scored | Scored, review reopened | Scored, review reopened |
| Business | GCSE | Edexcel | 1BS0 | Scored | Scored, review reopened | Scored, review reopened |
| Psychology | GCSE | AQA | 8182 | Scored | Scored, review reopened | Scored, review reopened |
| Drama | GCSE | WJEC Eduqas | C690QS | Scored | Scored, review reopened | Scored, review reopened |
| Physical Education (PE) | GCSE | OCR | J587 | Scored | Scored, review reopened | Scored, review reopened |
| Sport Studies (Cambridge National) | GCSE | OCR | J829 | Scored | Scored, review reopened | Scored, review reopened |
| Sport Science (Cambridge National) | GCSE | OCR | J828 | Scored | Scored, review reopened | Scored, review reopened |
| Food Preparation & Nutrition | GCSE | WJEC Eduqas | C560P1 | Scored | Scored, review reopened | Scored, review reopened |
| Art & Design | GCSE | AQA | 8201 | No written exam | No written exam | No written exam |

## Principal repairs

- Restored 290 OCR GCSE PE scored parts from 101 grouped records across 18 papers, with inline schemes and 202 saved-test compatibility checks.
- Preserved true prerequisites, independently selectable siblings and correct card tariffs. Repaired Next at page boundaries.
- Corrected Film tasks, set-film lists and scheme page targets, Drama paired tasks and extracts, Food graphs, Religious Studies instructions, English Literature order and OCR IT tariffs.
- Repaired source context and crops in Maths, Further Maths, Biology, Physics and Geography. Kept the Maths Q11 comment split and the documented Further Maths Q7 source discrepancy.
- Restored paper choices and instructions, accurate partial-paper controls, saved reviews and the latest entered duration at immediate Start or Export.
- Recovered seven older OCR Chemistry report components and both June 2019 AQA GCSE Psychology reports, with feedback scope recorded in the data.

Exact affected files and regression references are linked in the findings ledger. The four ambiguous report targets retain their recorded PDF fallback and documented scope.

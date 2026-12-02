# PurePastPapers question-bank audit evidence

Audit date **1 December 2026**. Regenerated source revision `68c3c00e974f5a5c839e795a419e0fa8ec657e9f`.

The original local exports were unavailable. The recorded 52-row browser ledger and grouped findings come from the published audit record. The per-record, asset and coverage outputs in this bundle are newly generated. Fresh browser screenshots are evidence of the replay and carry its time and scope.

The six archived OCR GCSE PE reports merged in [PR #162](https://github.com/PurePastPapers/Purepastpapers/pull/162) at `532009842c175e407b6678b8a2624556088ddc80`. The four June reports provide question, shared or section page targets. The two Autumn 2020 sources are paper-wide. Across the six reports, 121 scored units have page-targeted feedback and 83 have no individually targeted comment.

GitHub checked **825** tests, with **823** passing, **0** failing and **2** optional skips. The final local suite passed **824** of **825**, with **1** optional skip. The data validator reported **0** errors and **83** coverage warnings. [GitHub verification](https://github.com/PurePastPapers/Purepastpapers/actions/runs/46757301679).

## Corpus coverage

| Corpus measure | Count |
| --- | --- |
| Registered subjects | 40 |
| Qualification and board rows | 52 |
| Enabled content packs | 1,053 |
| Paper lookup records | 1,659 |
| Visible paper records | 1,092 |
| Question lookup IDs | 25,711 |
| Eligible scored units | 25,358 |
| Eligible units with a scheme representation | 25,358 |
| Eligible cards | 24,093 |
| Retained historical OCR PE parent IDs | 101 |

Qualification rows can overlap for shared assessments. Unique question units are counted once in corpus totals. One linked card can contain several scored units. All eligible units have an extract, inline marking, or a link to the official scheme. `scheme.declared_scope` records part, parent part, whole question, full-question context, or undeclared metadata.

## Examiner reports

| Population | Papers | Scored units | Verified published | Verified unpublished | Searched without a verified source | Open availability |
| --- | --- | --- | --- | --- | --- | --- |
| practice | 945 | 23,141 | 874 | 34 | 37 | 0 |
| samples | 110 | 2,217 | 35 | 0 | 75 | 0 |
| catalogue | 37 | 0 | 5 | 0 | 0 | 32 |

| Strongest matching examiner feedback | Eligible units |
| --- | --- |
| availability unverified | 2,248 |
| exact inline | 3,279 |
| full pdf | 4 |
| paper inline | 559 |
| parent inline | 78 |
| question inline | 1,144 |
| section inline | 24 |
| shared inline | 231 |
| targeted page | 15,278 |
| unmentioned | 1,495 |
| verified unpublished | 1,018 |

Practice refers to administered papers with eligible practice units. Official specimens and catalogue-only papers have their own populations. The coverage tool validates index entries, stored report metadata, page bounds and runtime matching. An unlocated source remains unresolved. A unit classified as unmentioned has no individually scoped feedback in a reviewed report. A paper-wide overview may still be available.

## Browser walkthroughs

The preserved local audit reached scoring in all **50** applicable Individual Questions rows, reopened reviews in **50** Build a Test rows and **48** full-sitting rows. Two Applied Science rows have partial specimen practice. Two Art rows have no written exam. These counts represent named local walkthroughs per applicable qualification and reflect desktop, phone-sized and iPad-sized Chromium emulation.

On the public site, 15 of 15 ordinary and 15 of 15 cache-busted files matched the pre-PE release baseline `1275cb21`. Six targeted Chromium journeys passed across five qualification rows. They covered the split Mathematics Q11 comments, the PE Q22 parts, Film set lists and scheme links, GCSE Psychology archive feedback, Next across a results page, and start and export with the immediate custom duration.

After PR #162 merged, Cloudflare Workers Builds succeeded at 22:24:15 UTC. The report loader, index and six report files matched the merge in all eight ordinary and eight cache-busted requests at 22:25 UTC. A subsequent live Chromium replay opened all six archived PE reports and exercised their question-level and paper-wide controls.

## Assets and source references

The fresh scan decoded **70,682** crops across **1,048** catalogues and checked **1,173** separate report images. It found **0** catalogue asset issues and **0** unresolved recorded asset paths. The coordinate inventory logged **120,844** observations, with the field and coordinate conventions recorded in its summary.

The fresh test enumerated **3,074** stored HTTP(S) URLs. The earlier ledger records a separate **2,976**-URL HTTP check with **2,934** PDF signatures. Fresh source probes include only the named source documents listed in their results.

## Audit records

The [52-row CSV](bank-coverage.csv) contains the recorded local outcomes, fresh structural counts and named live checks. The [findings ledger](findings.json) records all 28 issue groups and links their source evidence, test files and patch diffs. The exported evidence bundle contains the full corpus inventories, checksums and targeted replay artefacts.

The initial repairs merged in [PR #155](https://github.com/PurePastPapers/Purepastpapers/pull/155). The June 2019 AQA GCSE Psychology examiner reports merged in [PR #159](https://github.com/PurePastPapers/Purepastpapers/pull/159).

## Coverage by qualification

| Subject | Level | Board | Specification | Individual Questions | Build a Test | Past Paper Practice | Eligible units | With scheme | Verified reports | Administered papers | Live evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mathematics | A-Level | Edexcel | 9MA0 | Scored | Scored, review reopened | Scored, review reopened | 733 | 733 | 32 | 32 | Separate Q11(a) and Q11(b) feedback |
| Mathematics | AS | Edexcel | 8MA0 | Scored | Scored, review reopened | Scored, review reopened | 377 | 377 | 23 | 23 | No targeted live replay |
| Further Mathematics | A-Level | Edexcel | 9FM0 | Scored | Scored, review reopened | Scored, review reopened | 1733 | 1733 | 62 | 70 | No targeted live replay |
| Further Mathematics | AS | Edexcel | 8FM0 | Scored | Scored, review reopened | Scored, review reopened | 1030 | 1030 | 59 | 63 | No targeted live replay |
| Biology | A-Level | Edexcel | 9BN0 | Scored | Scored, review reopened | Scored, review reopened | 1167 | 1167 | 27 | 27 | No targeted live replay |
| Biology | AS | Edexcel | 8BN0 | Scored | Scored, review reopened | Scored, review reopened | 773 | 773 | 17 | 20 | No targeted live replay |
| Chemistry | A-Level | OCR | H432 | Scored | Scored, review reopened | Scored, review reopened | 1218 | 1218 | 27 | 27 | No targeted live replay |
| Chemistry | AS | OCR | H032 | Scored | Scored, review reopened | Scored, review reopened | 797 | 797 | 18 | 20 | No targeted live replay |
| Physics | A-Level | Edexcel | 9PH0 | Scored | Scored, review reopened | Scored, review reopened | 1102 | 1102 | 27 | 27 | No targeted live replay |
| Physics | AS | Edexcel | 8PH0 | Scored | Scored, review reopened | Scored, review reopened | 692 | 692 | 18 | 20 | No targeted live replay |
| Computer Science | A-Level | OCR | H446 | Scored | Scored, review reopened | Scored, review reopened | 491 | 491 | 10 | 10 | No targeted live replay |
| Computer Science | AS | OCR | H046 | Scored | Scored, review reopened | Scored, review reopened | 233 | 233 | 8 | 8 | No targeted live replay |
| Geography | A-Level | AQA | 7037 | Scored | Scored, review reopened | Scored, review reopened | 318 | 318 | 10 | 12 | No targeted live replay |
| Geography | AS | AQA | 7036 | Scored | Scored, review reopened | Scored, review reopened | 287 | 287 | 8 | 10 | No targeted live replay |
| History | A-Level | Edexcel | 9HI0 | Scored | Scored, review reopened | Scored, review reopened | 117 | 117 | 23 | 27 | No targeted live replay |
| Government & Politics | A-Level | AQA | 7152 | Scored | Scored, review reopened | Scored, review reopened | 137 | 137 | 11 | 17 | No targeted live replay |
| English Literature | A-Level | Edexcel | 9ET0 | Scored | Scored, review reopened | Scored, review reopened | 89 | 89 | 27 | 27 | No targeted live replay |
| English Literature | AS | Edexcel | 8ET0 | Scored | Scored, review reopened | Scored, review reopened | 53 | 53 | 16 | 18 | No targeted live replay |
| Psychology | A-Level | AQA | 7182 | Scored | Scored, review reopened | Scored, review reopened | 447 | 447 | 18 | 18 | No targeted live replay |
| Psychology | AS | AQA | 7181 | Scored | Scored, review reopened | Scored, review reopened | 206 | 206 | 7 | 9 | No targeted live replay |
| Sociology | A-Level | AQA | 7192 | Scored | Scored, review reopened | Scored, review reopened | 126 | 126 | 17 | 18 | No targeted live replay |
| Sociology | AS | AQA | 7191 | Scored | Scored, review reopened | Scored, review reopened | 65 | 65 | 8 | 10 | No targeted live replay |
| Film Studies | A-Level | WJEC Eduqas | A670QS | Scored | Scored, review reopened | Scored, review reopened | 126 | 126 | 12 | 14 | Film choice lists and scheme targets |
| Drama and Theatre | A-Level | WJEC Eduqas | A690QS | Scored | Scored, review reopened | Scored, review reopened | 163 | 163 | 6 | 8 | No targeted live replay |
| Spanish | A-Level | AQA | 7692 | Scored | Scored, review reopened | Scored, review reopened | 529 | 529 | 7 | 12 | No targeted live replay |
| Art & Design: Fine Art | A-Level | AQA | 7202 | No written exam | No written exam | No written exam | 0 | 0 | 0 | 0 | No written exam |
| Applied Business | Level 3 | OCR | Cambridge Technical | Scored | Scored, review reopened | Scored, review reopened | 427 | 427 | 18 | 18 | No targeted live replay |
| IT: Data Analytics | Level 3 | OCR | H119 | Scored | Scored, review reopened | Scored, review reopened | 49 | 49 | 0 | 0 | No targeted live replay |
| IT: Data Analytics | Level 3 | OCR | H019 | Scored | Scored, review reopened | Scored, review reopened | 26 | 26 | 0 | 0 | No targeted live replay |
| Sport | Level 3 | OCR | Cambridge Technical | Scored | Scored, review reopened | Scored, review reopened | 400 | 400 | 17 | 18 | No targeted live replay |
| Applied Science | Level 3 | OCR | H151 | Scored | Scored, review reopened | Partial specimen | 49 | 49 | 0 | 0 | No targeted live replay |
| Applied Science | Level 3 | OCR | H051 | Scored | Scored, review reopened | Partial specimen | 34 | 34 | 0 | 0 | No targeted live replay |
| Mathematics | GCSE | Edexcel | 1MA1 | Scored | Scored, review reopened | Scored, review reopened | 2138 | 2138 | 60 | 60 | No targeted live replay |
| Combined Science (Double Award) | GCSE | Edexcel | 1SC0 | Scored | Scored, review reopened | Scored, review reopened | 2221 | 2221 | 72 | 72 | No targeted live replay |
| Biology (Triple / Separate Science) | GCSE | Edexcel | 1BI0 | Scored | Scored, review reopened | Scored, review reopened | 1239 | 1239 | 22 | 24 | No targeted live replay |
| Chemistry (Triple / Separate Science) | GCSE | Edexcel | 1CH0 | Scored | Scored, review reopened | Scored, review reopened | 1253 | 1253 | 20 | 24 | No targeted live replay |
| Physics (Triple / Separate Science) | GCSE | Edexcel | 1PH0 | Scored | Scored, review reopened | Scored, review reopened | 1185 | 1185 | 18 | 24 | No targeted live replay |
| Computer Science | GCSE | OCR | J277 | Scored | Scored, review reopened | Scored, review reopened | 282 | 282 | 8 | 8 | No targeted live replay |
| English Language | GCSE | AQA | 8700 | Scored | Scored, review reopened | Scored, review reopened | 85 | 85 | 19 | 19 | No targeted live replay |
| English Literature | GCSE | WJEC Eduqas | C720QS | Scored | Scored, review reopened | Scored, review reopened | 48 | 48 | 18 | 18 | No targeted live replay |
| Geography | GCSE | AQA | 8035 | Scored | Scored, review reopened | Scored, review reopened | 676 | 676 | 18 | 18 | No targeted live replay |
| History | GCSE | OCR | J411 | Scored | Scored, review reopened | Scored, review reopened | 153 | 153 | 14 | 19 | No targeted live replay |
| Religious Studies (RE) | GCSE | AQA | 8062 | Scored | Scored, review reopened | Scored, review reopened | 450 | 450 | 18 | 18 | Next across pages and immediate duration |
| Spanish | GCSE | Edexcel | 1SP1 | Scored | Scored, review reopened | Scored, review reopened | 52 | 52 | 0 | 0 | No targeted live replay |
| Business | GCSE | Edexcel | 1BS0 | Scored | Scored, review reopened | Scored, review reopened | 414 | 414 | 14 | 14 | No targeted live replay |
| Psychology | GCSE | AQA | 8182 | Scored | Scored, review reopened | Scored, review reopened | 86 | 86 | 4 | 4 | Both June 2019 archive reports |
| Drama | GCSE | WJEC Eduqas | C690QS | Scored | Scored, review reopened | Scored, review reopened | 76 | 76 | 7 | 8 | No targeted live replay |
| Physical Education (PE) | GCSE | OCR | J587 | Scored | Scored, review reopened | Scored, review reopened | 603 | 603 | 14 | 16 | Independent Q22 parts and all six archived reports |
| Sport Studies (Cambridge National) | GCSE | OCR | J829 | Scored | Scored, review reopened | Scored, review reopened | 133 | 133 | 4 | 4 | No targeted live replay |
| Sport Science (Cambridge National) | GCSE | OCR | J828 | Scored | Scored, review reopened | Scored, review reopened | 124 | 124 | 4 | 4 | No targeted live replay |
| Food Preparation & Nutrition | GCSE | WJEC Eduqas | C560P1 | Scored | Scored, review reopened | Scored, review reopened | 206 | 206 | 7 | 8 | No targeted live replay |
| Art & Design | GCSE | AQA | 8201 | No written exam | No written exam | No written exam | 0 | 0 | 0 | 0 | No written exam |

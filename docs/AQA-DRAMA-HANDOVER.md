# AQA A-level Drama and Theatre 7262

## Written assessment and coverage

The [official specification](https://www.aqa.org.uk/subjects/drama/a-level/drama-7262/specification/specification-at-a-glance) identifies one written paper, 7262/W, worth 80 marks and three hours. Section A is one 25-mark List A question. Section B is three parts totalling 30 marks on one List B play. Section C is one 25-mark live-production question. Components 7262/C and 7262/X are practical NEA and have no written test-builder records. AS is outside this bank.

The [AQA assessment catalogue](https://www.aqa.org.uk/subjects/drama/a-level/drama-7262/assessment-resources) listed 29 relevant resources. Their publisher SHA-1 and local SHA-256 values were verified. The register at `data/imports/aqadrama/assessment-sources.json` records official URLs, titles, source dates, sizes and digests.

| Source | Units | Eligible | Full-paper access |
| --- | ---: | ---: | --- |
| November 2020 | 36 | 33 | Official PDF; Q18 extract omitted |
| November 2021 | 36 | 30 | Official PDF; Q16 and Q18 extracts omitted |
| June 2022 | 36 | 36 | Interactive or official PDF |
| June 2023 | 36 | 36 | Interactive or official PDF |
| June 2024 | 42 | 39 | Official PDF; Q18 extract omitted |
| June 2025 | 42 | 42 | Interactive or official PDF |
| Official specimen | 36 | 18 | Official PDF; Sections A and C available individually |
| Total | 264 | 234 | 3 complete interactive and 4 partial sources |

The 2018 and 2019 question papers, mark schemes, inserts and reports were absent from the current public AQA catalogue. Previously published AQA Filestore URLs could not be retrieved with the available public access. No third-party mirror, restricted 2026 material or unverified modified variant was imported. Catalogue labels and filenames for 2020 and 2021 say November. The 2020 paper is dated Friday 5 June 2020 and the 2021 paper, insert and scheme carry June identifiers. The records follow AQA's catalogue series and preserve the conflicting source labels.

## Prompts, marking and report scope

Full-paper options enforce the source year's combination restrictions. The papers through 2024 and the specimen exclude Jerusalem with Brontë. The 2025 paper also excludes Jerusalem with The Convert or Three Sisters. Section C requires a different play from Sections A and B. The candidate supplies the live production. AQA's current specification requires a production of at least 50 minutes (excluding intervals) with dialogue, at least two actors and a range of production values. The permitted live, digital and streamed alternatives are described in the specification.

Each Section B part has the source prompt, visible shared introduction, the page-scoped official insert link and expandable full-question context. Individual parts remain independently scored. The linked third-party play extracts stay on the publisher site. The unavailable extract flag gates 30 units from Practice and the test builder. The fully released remaining alternatives retain their original marks and schemes.

Question schemes show the official question-specific indicative content and the corresponding section's printed level descriptors. Four written reports for June 2022–25 include 1,013 feedback paragraphs across 162 published headings. Of these, 156 are question or part-specific and six are shared text-level headings. Some unbulleted remarks are omitted. The app links to the complete official report. A visual comparison of June 2025 Q15.1 and Q15.2 on report PDF page 12 confirmed the sampled boundary.

## Reproduce and verify

Use the maintained AQA catalogue discovery command in `tools/boards/aqa/discover.py` with the public 7262 assessment page and save the resolved source files under a private research directory. Rebuild the question and scheme candidate JSON using `tools/drama/aqa_extract.py` and `tools/drama/aqa_scheme_index.py`. The compiler checks those candidates against the publisher source digests.

```sh
python -m tools.drama.aqa_build RESEARCH/sources/7262
python -m tools.drama.aqa_reports RESEARCH/sources/7262
node tools/drama/aqa_verify.mjs
```

The structural check verifies all seven sources and 264 units against native IDs, source links, assets and checksums, total marks and pairing rules. Representative visual comparisons covered the 2025 Q1 and Q15.1 prompts, 2024 Q17.3 and Q18.2/Q18.3 scheme boundaries, and the 2025 Q15.1/Q15.2 scheme scope and continuation. The source-layout review remains sampled. The AQA pack provenance retains that status.

The temporary merged catalogue passed the repository validator with zero errors and 98 existing warnings. The staged June 2025 paper passed actual Chromium checks for prompt and scheme images, official references and feedback, 390px layout, test self-marking and review, an 80-mark full-paper route, and opt-in combined PDF download. Chromium also verified the staged set-text choices, all three parts displayed as unscored full-question context, and the official 2024 PDF fallback. This was a local preview.

## Integration

Copy the staged reports from `data/imports/aqadrama/reports/` to `data/reports/aqadrama/` when enabling the bank. Merge the subject, set texts, pack index and report index fragments from `data/imports/aqadrama/`. The exact filenames are `subject.json`, `set-texts.json`, `pack-index-fragment.json` and `report-index.json`. The combined A/B full-paper choices have source-specific labels in `choice_option_labels`, with group headings in `choice_group_labels`. The shared paper modal needs to consume these optional labels to expose the text names in each choice. The existing engine enforces the saved valid combinations and marks. Do not alter Reach's Eduqas enrolment or text choices.

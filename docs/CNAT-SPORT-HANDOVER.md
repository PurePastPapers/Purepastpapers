# OCR Cambridge Nationals Sport: Sport Studies (J829) and Sport Science (J828) question banks

William (29 November 2026): "we dont do GCSE PE, we need CNAT Sport", then chose **both**
Cambridge Nationals Level 1/2 Sport Studies and Sport Science. They are two new site
subjects (`OCR_GCSE_SPORT_J829`, `OCR_GCSE_SPORT_J828`). GCSE PE J587 is unchanged.

Only the externally examined unit of each qualification is a question bank. The NEA units
(Sport Studies R185-R187, Sport Science R181-R183) are moderated coursework, not exam questions.

## Coverage on 29 November 2026

| Subject | Exam unit | Papers | Scored parts | Marks |
| --- | --- | ---: | ---: | ---: |
| Sport Studies | R184 Contemporary issues in sport (70, 1 h 15) | Sample, Jan and Jun 2024, Jan and Jun 2025 | 133 | 350 of 350 |
| Sport Science | R180 Reducing the risk of sports injuries and dealing with common medical conditions (70, 1 h 15) | Sample, Jan and Jun 2024, Jan and Jun 2025 | 124 | 350 of 350 |

- The 2022 specification was first examined in January 2024, so there are no earlier live
  papers. January and June 2026 are not yet on OCR's public pages.
- OCR's January 2024 Sport Studies series also lists the last legacy paper (R051, J803/J813).
  It is not the current specification and is not used (`not_used` in the inventory).
- The sample assessment material is one PDF holding paper then scheme; it is shown as
  "Official sample" (`is_official_sample: true`).
- Every paper reconciles to its printed total: one scored unit per printed tariff.
- Modified papers and Teach Cambridge (login) resources were not used.

## Spec, tags and grades

- Spec trees (`tools/seed/specs/gcse-humanities.mjs`): unit, topic area TA1-TA5, then the
  numbered content points as leaves (R184: 16, R180: 15). Every leaf has questions.
- Tags are model-reviewed (`reviewer_type: model`): keyword scoring of question and scheme
  text, then 68 hand corrections in `tools/cnat/tag-overrides.json` after reading every unit.
- New grade scheme `cnat` (Level 2 Distinction* to Level 1 Pass) in `js/config/app.config.js`.
  Bands are indicative; OCR sets boundaries each series.
- No dependency links: no part needs an earlier part's answer.

## Rebuild

Sources are OCR's two public assessment pages (saved as
`sport-studies-level-1-2-j829.html` and `sport-science-level-1-2-j828.html`) and every PDF
they link, in a private research directory (not committed). `data/imports/cnat/inventory.json`
pins every URL and SHA-256.

```sh
python3 tools/cnat/inventory.py RESEARCH/sources
python3 tools/cnat/extract.py data/imports/cnat/inventory.json --sources RESEARCH/sources --output RESEARCH/candidates
python3 tools/cnat/tags.py RESEARCH            # draft tags + tools/cnat/tag-overrides.json corrections
python3 tools/cnat/build.py --research RESEARCH
python3 tools/cnat/finalize.py --research RESEARCH --activate
python3 tools/assets/compact.py --slug cnatsportst
python3 tools/assets/compact.py --slug cnatsportsci
node tools/public/build.mjs
node --test tests/cnat-bank.test.mjs tests/site-size.test.mjs && npm run validate && npm test
```

The tools are copies of `tools/ctec` with these layout changes: repeated question numbers
before parts ("3 (b)" in the samples), dotted table cells "(a) ....." are not part labels,
SAMPLE watermark letters are ignored, footnotes stay with the part above, and scheme rows
are split by ruled lines that cover most of the table width (nested answer tables do not
split a row).

## Known limits

- Some crops keep a footer fragment ("Turn over", "© OCR 2025").
- June 2025 R180 3(c): OCR's scheme circles "Coughing" across a page break, so the first
  circle sits on the previous page's edge. The crop shows both pieces as printed.
- Sample R180 Q15's scheme heading words the task slightly differently from the question
  (same topic); kept as OCR printed it.

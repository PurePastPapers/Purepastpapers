# AQA GCSE STEM source and release audit

Audit date 4 December 2026. This handoff covers six proposed board registrations and an independent Combined Science Synergy comparison. Each remains held for interactive publication. The official link inventory is for source review and is excluded from the production asset set by the existing `.assetsignore` rules for `docs` and `tools`.

| AQA specification | Forms in a standard examined series | Existing comparison | Scope notes |
| --- | ---: | --- | --- |
| Mathematics 8300 | 6 | Edexcel 1MA1 | [8300](8300.md) |
| Combined Science Trilogy 8464 | 12 | Edexcel 1SC0 | [8464](8464.md) |
| Biology 8461 | 4 | Edexcel 1BI0 | [8461](8461.md) |
| Chemistry 8462 | 4 | Edexcel 1CH0 | [8462](8462.md) |
| Physics 8463 | 4 | Edexcel 1PH0 | [8463](8463.md) |
| Computer Science 8525 | 4 | OCR J277 | [8525](8525.md) |
| Combined Science Synergy 8465 | 8 | Trilogy 8464 and Edexcel 1SC0 | [Separate comparison in the Combined Science notes](8464.md) |

## Source and release evidence

[Official resource inventory](official-resources.json) records public catalogue metadata and direct publisher links. Labels, file identities, assessment series and publication dates require separate fields because the AQA catalogue can mislabel a sitting. A listed document is evidence of a publicly advertised link. Representative cover or PDF checks are recorded in the individual scope notes. A set of linked papers does not establish interactive coverage. The [series coverage matrix](series-coverage.json) lists standard forms and exact component gaps for each examined sitting. The [release hold manifest](release-holds.json) is the integration handoff. No catalogue, report-index, course, enrolment, route or pack changes are needed to apply these holds.

AQA permits linking to its publicly available documents. Its published policy restricts third-party reproduction and AI-produced third-party works which contain AQA materials. The original question-bank brief and several repository handovers record prior owner-confirmed AQA permissions for other imports. The available records did not establish that those permissions cover this set of GCSE specifications, AI-assisted production, the requested deployment format and any third-party stimuli within the papers. A written grant or documented prior grant covering those uses is the remaining publication dependency. [AQA copyright and intellectual property policy](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy), [AQA terms and conditions](https://www.aqa.org.uk/terms-and-conditions), [existing AQA Sociology permission record](../../SOCIOLOGY-HANDOVER.md), [existing AQA Spanish permission record](../../SPANISH-HANDOVER.md).

The public release calendar gives 9 July 2027 for summer 2026 question papers, mark schemes and reports. Historical, withdrawn, credited and redacted documents require independent treatment. Use a subject's official assessment page to find the public source rather than following Centre Services or unverified third-party copies. [AQA release calendar](https://www.aqa.org.uk/exams-administration/exams/whats-available-when).

## Integration and question-level QA

The rollout references are [A-level integration PR #199](https://github.com/PurePastPapers/Purepastpapers/pull/199), [PR #202](https://github.com/PurePastPapers/Purepastpapers/pull/202), [reviewed OCR H567 activation PR #213](https://github.com/PurePastPapers/Purepastpapers/pull/213), and [GCSE and full-site question delivery audit PR #155](https://github.com/PurePastPapers/Purepastpapers/pull/155). The original v3 and audit briefs describe piloting a single source paper with the existing Edexcel A-level Maths and Biology controls and using the same identities through every pupil route.

- Match the publisher, specification version, sitting, paper, tier or language, and printed scored part before attaching a scheme or report. Verify each part tariff against the source and reconcile paper marks. Keep valid suppressed or missing items in coverage, and keep language-specific resources on their exact variant.
- Check each crop and report target against the official source page. Preserve full stems, figures and inserts, and inherit earlier context when it is needed. Add prerequisite answers only where the later task needs the pupil's earlier answer. Keep prerequisites in printed order and count each score once across picker, builder, sitting and review.
- Share an identical Foundation/Higher asset only after checking both published versions, all required context, the scheme and the tariff. Preserve both source identities, printed numbers, tiers and applicable examiner links. A report or variant match alone does not establish asset equality.
- Keep report scopes at the published part, question, section or paper level. Preserve paper-specific formula, equation and data sheet editions and specify each aid's availability per sitting.
- The first interactive pilot requires one permitted matched question-and-scheme pair, pixel and tariff QA, and an end-to-end check in Individual Questions and Build a Test through saved review. The held AQA qualifications have zero questions, crops and reviewed scoring flows in this branch.

See [QA evidence](qa.md) for commands, baseline controls and limitations.

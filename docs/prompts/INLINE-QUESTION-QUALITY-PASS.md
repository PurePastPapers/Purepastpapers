# PurePastPapers inline question repair brief

Use this brief to repair already indexed Practice cards that show a label or a link in place of the question. It adapts the v3 question-bank brief to a repair of the active banks. Read `docs/QUESTION-BANK-PITFALLS.md` and `docs/PART-DISPLAY.md` before changing crops or scoring units. Use Edexcel A-level Maths and Biology as the display reference.

## Run scope

| Level | Board | Qualification |
| --- | --- | --- |
| A-level | Eduqas | Film Studies A670QS, Drama and Theatre A690QS |
| GCSE | AQA | Religious Studies 8062, Psychology 8182 |
| GCSE | Pearson Edexcel | Spanish 1SP1, Foundation and Higher |
| GCSE | Eduqas | Drama C690QS, Food Preparation & Nutrition C560P1 |
| GCSE | OCR | Physical Education J587 |

Use the active pack index and Practice eligibility on current main. Work on the papers, samples, tiers and options already in those banks. Record separate coverage gaps. Preserve scoring IDs, marks, option groups, spec tags and dependencies during the display repair. Keep independent subject changes in separate worktrees.

## Source and presentation acceptance criteria

1. Verify the board, qualification, series, component and revision of each PDF against the recorded source. Use the recorded subject permissions. Keep separately credited, removed or unverified material at an exact available source link. If required material is unavailable, exclude the affected unit with a reason.
2. Pilot a recent paper against the rendered Maths or Biology card, then test a different year and a sample before batching. Reuse the existing source parsers, maps and shared card renderer. Use source hashes, page boundaries and tariff checks to keep mechanical work reproducible.
3. Show the complete prompt for the scored unit on the card. Include answer choices and the minimum needed source, instructions, graph or table. For an existing grouped unit keep every scored part visible and respect the existing choice rule. Avoid blank regions, neighbouring questions, answer keys, duplicate context and avoidable page furniture. Preserve fidelity with reviewed text or a lossless crop. Contact sheets must cover each changed layout family. Check each packaged crop for dimensions, ink and a matching asset hash.
4. Retain the matching scheme and its scope. Keep existing part-level scheme crops. Where the existing scheme is a PDF link, retain the most precise verified link and report that the student opens a PDF. Verify the selected unit's marks and scheme label agree. Drama's supplied extract links should open at the printed page, including separately printed continuations. For older papers without the extract, keep the exact edition or candidate-copy instructions. Spanish listening cards must retain the correct tier recording and question timestamp.
5. Keep verified content on the same shared question and scheme renderer used by Maths and Biology. Check Find Questions, paper and topic filters, tier or option selection, mark-scheme controls, source image loading, and Build a Test. Check representative layouts at 320, 390, 768 and 1440 pixels, with readable crops and no horizontal overflow or page errors.

## Integration and release

- Compare scoring fields and the active subject and pack identities against the base. A presentation-only pass requires no retagging. Report any content that could not be reviewed or made inline.
- Run the focused content tests, the full suite, data validation and public output checks. Verify the current Cloudflare Workers limits with the site's asset fixture. Regenerate public pages only if the generator reports a difference.
- Verify the exact candidate in the release PR, then check deployed pack data and representative question and scheme flows on purepastpapers.com. In the handover, record counts, named exceptions, checks, release commit and the commands for any new rendering steps.

A bank passes the prompt check when every eligible card contains its actual question text or a readable source crop, with the required context present or explicitly linked. Record full-route grouped cards, PDF-only schemes and separately linked source material as such in the release report.

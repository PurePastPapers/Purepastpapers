# AI questions: lessons learnt

Last updated 18 Dec 2026. Agents: add to this file when you finish a subject (see "Keeping this doc up to date").

## Summary

AI questions on PurePastPapers pass when they are indistinguishable in format from the real board’s paper, every fact and number has been checked, and a separate checker has found no errors. Three sets are live or approved by December 2026: Edexcel GCSE and A-level Maths shadow questions (over 20 papers), Edexcel A-level History 9HI0 (108 questions, Practice > AI questions) and AQA A-level Politics 7152 (105 questions in 15 papers, Practice > AI questions).

The ten rules that caught the most mistakes:

1. Copy the board’s format exactly: stems, marks, rubric lines, word counts, caps in the mark scheme.
2. Compute every number in code and assert it; never type an answer by hand.
3. Check every fact, especially small details and anything after mid-2025; give the status of anything still changing.
4. Never put invented words in the mouth of a real person, or of an author or outlet so thinly disguised that only one real one fits.
5. The source’s date must make every claim in it possible.
6. Don’t repeat a real paper: same spec point, same angle and same dates counts as a repeat even in new words.
7. Every question ships with a full mark scheme in the board’s style, fact-checked like the question.
8. Draw every diagram before review; a question with a missing drawing is left out.
9. A separate checker, who did not write the questions, re-solves and fact-checks them, and each mistake becomes a general rule.
10. Label everything as AI-written practice, never official or teacher-reviewed, and get William’s approval on screenshots before it goes live.

## Writing the questions

A question is right when a student could not tell it from one on a real paper from that board, tier and year.

**Format**

- Use the board’s exact stems and command words (“Explain and analyse three ways…”, “How far…”, “Work out…”). Copy rubric lines word for word per paper.
- Keep fixed: marks, mark split, tier, calculator or not, difficulty, section order, number of parts and how they link.
- Read the specification’s assessment rules first (word counts, periods, number of sources, enquiries). History 9HI0: Paper 1 Section A covers at least 10 years; Paper 3 Section C covers change over at least 100 years.
- Count words; don’t estimate. The first History draft claimed 150–230 word sources that were really 145–159.
- Date ranges must start and end on breaks the spec prints for that bullet (1931–45 is valid for 9HI0 1H 1.1; 1931–51 is not).

**Originality**

- List the real questions already set for that spec point before writing. Reject a question whose spec bullet, factor and dates all match a real one, even in new words.
- Swapping the factor or theory is fine practice, but say so; don’t call it a new angle.
- Shadows (maths and science) must change every memorisable detail: numbers, names, objects, setting, and the answer. No shadow may share an answer with the original or another shadow. Flip two-way verdicts (“Is Sam correct?”).
- Say which real papers you could actually check against; gaps hide repeats.

**Fairness and accuracy**

- No circular stems, no mixed scales (a ten-year factor inside a sixty-year frame), and the factor must sit inside the period.
- No hints that give the reasoning away, in stems or in labels.
- Stay inside the spec and tier: a Foundation question never needs a Higher-only skill.
- Contexts must be realistic: real densities, believable speeds, yields under 100%, one consistent story across all parts.
- Check coverage clause by clause within each spec bullet, not just bullet by bullet.
- Re-read every stem as a student would: a/an, pronouns, leftover words from the original, template capitals.

## Mark schemes

Every question needs its own mark scheme in the board’s style, checked as hard as the question. The first History draft claimed schemes it did not contain.

**Points-marked questions (maths, science)**

- Use the board’s own mark codes: Edexcel GCSE 1MA1 has P and C marks; A-level has dM, ddM and A1\* for given answers. Keep SC marks as their own row.
- Bracket fall-back marks as the board does (“(B1”, “(M1”). Check: unbracketed, non-SC marks add up to the question total.
- Every number in a scheme comes from code, including each intermediate value quoted.
- Accuracy ranges run from the unrounded value truncated to one more decimal place up to the rounded answer. Assert low < high and that the unrounded value is inside. A 3 s.f. range must contain the 3 s.f. answer.
- When a step uses a rounded value, accept the answer from the unrounded value too, and vice versa.
- Proof and “show that” marks must accept every valid starting form.
- No mark may need a drawing that a typed answer cannot show.

**Levels-marked questions (essays, sources, extracts)**

- Give the levels grid with its bands (9HI0: 1–3, 4–7, 8–12, 13–16, 17–20), in your own words, not the board’s text.
- Add indicative content covering both sides, and a “Candidates are expected to reach a judgement on…” line.
- Copy the board’s caps, not just its bands. AQA Politics: no synoptic points caps essays at Level 4; Paper 3 essays without thinkers cap at Level 2; an extract answer that ignores the extracts’ arguments caps at Level 2. Don’t add caps the board doesn’t use.
- 9-markers that ask for three ways: “Credit the best three ways only”.
- Write the generic grid once per paper and point to it; only the indicative content changes per question.
- Facts in schemes go stale. Check them against today’s date as well as the source date (Senedd closed-list voting from 2026; a bill introduced is not yet law).

## Diagrams, sources and extracts

**Diagrams and graphs**

- Draw every diagram before the review sample, with the existing matplotlib kit (`tools/examki/publish/figlib.py`, one `figures/bNN.py` module per batch). How-to: `docs/AI-QUESTIONS-HOW-TO-MIMIC.md` on branch `claude/project-thread-h8c7ne`.
- A question whose figure isn’t drawn is left out of the paper.
- Compute coordinates from the stated lengths, angles and values, even when captioned “not drawn accurately”. Read values from the question’s own text and assert they agree.
- Keep every plotted value inside the axes; scatter graphs have no repeated points, so a student counting crosses finds n.
- Figure marks mean something: one tick marks a midpoint; ticks on every half-side say all halves are equal.
- Never draw what the student must draw or find. Describe every figure fully in words and alt text, because a text-only card and the checker can’t see it.
- House style: greyscale, no titles above graphs, no legends, no gridlines on sketches. Look at the rendered figures, not just the code.

**Sources and extracts (essay subjects)**

- Never invent words for a real, named person. Thin anonymity counts: “a senior Boston minister, October 1692” can only be Increase Mather. Real people may be mentioned in the third person.
- Same for outlets and organisations: “a weekly centre-right current affairs magazine” means The Spectator. Use generic outlets (a regional newspaper, a political blog), and don’t invent real-sounding organisation names.
- The provenance date must make every claim possible: check each “now” and “this week” against what had happened by then.
- Write labels like the board’s, with one neutral context sentence, and add “(AI-written practice source, not a real document.)”. Never state the argument in the label.
- Give paired sources real contrast in provenance and purpose: insider and outsider, supporter and critic, primary and secondary.
- The author must plausibly hold the view, and use the period’s vocabulary (US sources: gasoline, jail, fall; Pearson anglicises spelling only).
- Real public-domain texts are allowed where William approves them (e.g. Communist Manifesto, Moore 1888, for Politics Paper 3): quote exactly from a checked copy and label as real text adapted for practice.
- Build extra length into the argument; no tacked-on summary paragraph.

## Checking and review

The writer’s own checks were never enough: every set so far needed a separate checker to find its real mistakes. The process that worked:

1. **Pilot first.** Write one question per question type, then stop for William’s review. Carry every correction forward before making the full set.
2. **Writer’s checks.** Recompute every answer in code (exact fractions, SymPy), assert the number types, count words, and list every factual claim with where it was checked.
3. **Blind re-solve (maths and science).** A separate run sees only the question, writes its answers once, then marks them with the scheme. Every mark must be reachable. A thin-working low score is not always a fault: check the answers agree first.
4. **Independent quality check.** A different session, with its own brief, re-solves or fact-checks everything and reports problems only. It never edits the writer’s files. Each finding is marked must fix or suggestion, with evidence.
5. **Turn each mistake into a general rule.** Send it to the writer as a rule, not just a fix for one question, and add it to the subject’s lessons file. Maths used lettered rules A to BE; History used R1 to R11.
6. **Re-check the fixes.** Verify each fix at a named commit or file version.
7. **Review sample for William.** A few screenshots per paper as the site shows them, mostly diagram questions, smaller than 1 in 10. No change goes live until William approves the screenshots.

Honest reporting matters as much as the checks. Summaries must match the file: counts, word counts and “validated” claims must be things actually checked. Never link files that only exist on one machine (e.g. `C:/Users/…`).

## Lessons by subject

Each subject keeps its own lessons file; the general rules above apply to all of them.

| Subject | Status (Dec 2026) | Lessons file | Mistakes that came up most |
| --- | --- | --- | --- |
| Maths shadows (Edexcel 1MA1, 9MA0) | Over 20 papers made; blind-checked and QA’d | `tools/examki/shadows/notes/lessons.md` (77 lessons), brief and `approved-examples/` in the same folder | Wrong number of solutions; sign or inequality flipped; accuracy ranges not containing the answer; SymPy syntax shown to students; invented numbers on real large-data-set stations; statistics not matching printed data |
| History 9HI0 (1H, 2H.2, option 33) | 108 questions live in Practice > AI questions | `/mnt/project-files/history-9hi0-ai/lessons-for-question-generator.md` | Date ranges off the spec’s breaks; sources too short; invented words for real people; labels giving away the argument; small factual errors in detail; no mark schemes |
| Politics 7152 (Papers 1–3) | 105 questions in 15 papers live in Practice > AI questions | `/mnt/project-files/politics-7152-ai/lessons.md`, plus `writer-brief.md` and `qa-brief.md` | Missing AQA caps; outlets thinly disguised; fast-moving 2026 facts (bills, court cases) stated wrongly; reused thinker pairings |
| Sociology 7192 (Papers 1–3, Reach Free route) | 90 questions across 15 sets (all 30 Reach Free leaves) built for Practice > AI questions | `tools/sociology/ai/lessons.md` (`S1`–`S16`), `grids.md`, `build_ai_questions.mjs` | Wrong Paper 2 Item letters (Beliefs uses I/J, not G/H); missing `Read Item X below...` lead-in; essay Items too short (47–57w vs 65–83w real); answer-giving 10m Items; MiC naming a design (`longitudinal studies`) instead of a data-collection method; template leftovers (`(active)`); 2-column `.xms-levels` table triggering CSS nowrap overflow |
| Psychology 7182 (Version 1.4 / June 2027, Reach Free route) | 112 questions across Papers 1–3 (all 84 Reach Free leaves) built for Practice > AI questions | `tools/psychology/ai/lessons.md` (`P1`–`P15`), `grids.md`, `verify_math.mjs`, `build_ai_questions.mjs` | Missed AQA v1.4 Summary-of-Changes removals/renames (`thematic analysis`, `confounding variables`, `classification / reliability & validity` in schizophrenia diagnosis, `top-down`/`bottom-up` → `typology`/`data-driven`); off-spec `epigenetics`; missing AQA caps (6m no-application max 1 / single-concept max 3; 4m distinguish no-explicit-difference max 1); revision-site study myths (`Zeanah 22%`, `Moscovici 32×4=128+44=172`, `Gazzaniga 1996`, `Baillargeon 1987`, `Stirling n=18`, `Tienari`, `Eysenck 2,442`, `Shapland 2007/2008/MoJ 2010`) |
| Science shadows | Pilot only (AQA GCSE Physics) | Maths lessons file, science section of the brief | Recall questions can’t be shadowed; 6-mark practical plans are skipped; keep the board’s data-sheet constants |

**Maths specifics worth repeating**

- Use `fractions.Fraction` for exact answers; `sp.expand` before `coeff`; `f"{v:#.3g}"` keeps trailing zeros.
- Bracket inline fractions and surd denominators: (4 − x²)/(4 + x²)², c/(2√5).
- Read the crop images, not pdftotext: it drops roots, fraction bars and powers.
- Use the real minus sign (−) and superscripts; no `8*n` or `**` ever reaches students.
- Never present invented numbers as the large data set.

**Essay specifics worth repeating**

- Quote laws, Acts and named works exactly, and give the year a change took effect, not when it was announced.
- Credit famous phrases to their real speaker in the third person.
- Re-check anything after mid-2025 by web search, and give the status “as at” publication.

## Publishing on the site

- Label every question as AI-written practice. Never call it official, and never call tags or questions teacher-reviewed (they are model-reviewed).
- Maths shadows go in `data/packs/examki-ai/` as AI past papers. History and Politics went into Practice as AI questions by spec point, built by `tools/<subject>/build_ai_questions.py` from markdown into `data/packs/<subject>-ai/`. Edit the markdown, rebuild, run `--check`.
- William chose Practice by spec point over mock papers for History; Politics followed the same route.
- Before the PR: `npm test`, `npm run validate`, `tests/site-size.test.mjs`, and `tools/assets/compact.py` if images were added (revert other subjects’ files it rewrites).
- Show before and after screenshots of the question, scheme, filters, dark mode and mobile; merge only after William approves them.
- After merging, check the “Workers Builds: purepastpapers” check, not just GitHub tests.
- Fast-moving facts in schemes (e.g. Burnham as PM from July 2026, the votes-at-16 bill, April 2026 paternity leave / Best Start Family Hubs, Operation Olympos) need re-checking before each publish.
- For any revised specification (e.g. 2025–27), read the board's **Summary of Changes PDF** (not just the spec bullet list) so removed and renamed terms are caught and blocked in the builder.
- Copy **every** board mark-scheme cap (not just the level bands) and assert them in the builder; and always have a genuinely independent check from a different model/session before merging (a model checking its own work can miss its own blind spots).

## Keeping this doc up to date

Every AI agent that finishes a subject’s AI questions must add to this doc before it hands over. The repo copy is `docs/AI-QUESTIONS-LESSONS.md`; edit it in the same PR as the questions.

- Add a row for the subject to the table in “Lessons by subject”: status, where its lessons file is, and the mistakes that came up most.
- Add any new general rule to the section it belongs in (writing, mark schemes, diagrams and sources, checking, publishing). Write it as a rule for every subject, with one short example.
- Don’t repeat a rule already here; sharpen the existing one instead.
- Update the agent brief below if the process changed.
- Keep subject-only detail in that subject’s own lessons file, and link it.

## Instructions for an AI agent

Copy the brief below into a new thread or agent and fill in the three lines in square brackets. It works for any subject: it tells the agent which rules apply to points-marked subjects (maths, sciences, economics calculations) and which to levels-marked subjects (history, politics, English, RS, geography essays), and where each subject’s lessons are kept.

```markdown
# Brief: write AI practice questions for PurePastPapers

Subject and board: [e.g. AQA A-level Sociology 7192]
Papers, options, tiers, routes: [e.g. Papers 1-3, all compulsory topics; Higher only]
How many: [e.g. one practice paper per component as a pilot]

You are writing new practice questions that look exactly like real papers from this board, with full mark schemes. They will be labelled "AI-written practice" on the site. Accuracy matters more than speed.

## Before you write
1. Read docs/AI-QUESTIONS-LESSONS.md (the lessons-learnt doc), then the closest subject's lessons file:
   - Maths and science shadows: tools/examki/shadows/notes/ (brief, lessons.md, approved-examples/)
   - Essay subjects: /mnt/project-files/history-9hi0-ai/lessons-for-question-generator.md and /mnt/project-files/politics-7152-ai/lessons.md
   - Diagrams: docs/AI-QUESTIONS-HOW-TO-MIMIC.md (branch claude/project-thread-h8c7ne)
2. Confirm board, spec code, papers, options, tiers and AS papers with William in ONE message. Never assume "all options". Keep working on anything not blocked.
3. Read the specification's assessment section and at least the last three real papers and mark schemes from the board's own public site. Note: exact stems, command words, marks, rubric lines, section order, source and extract word counts, date or period rules, and every cap in the levels grids.
4. List the real questions already set for each spec point (preview_text in data/packs/<subject>/*.json), and which real papers you could and could not check.

## Writing rules (all subjects)
- Same command word, marks, mark split, tier, difficulty, section order and part structure as a real question of that type.
- Tag each question to exactly one real spec point id from data/specs/.
- Don't repeat a real paper: same spec point, angle and dates is a repeat even in new words. Swapping the factor is practice, not a new angle; say so.
- Stay inside the spec and tier. No hints that give the reasoning away. Realistic contexts.
- Check every fact, name, date and number, especially small details and anything after mid-2025. Use web search; give the status "as at" today for anything still changing.

## Extra rules for points-marked questions (maths, sciences, calculations)
- Solve the original first; pick the answer, then build the givens backwards.
- Compute every answer and every scheme value in code (fractions.Fraction, SymPy) and assert the number types, signs, number of solutions and rounding.
- Change every memorisable detail, including the answer. Flip two-way verdicts.
- Skip recall-only questions and 6-mark practical plans; say why.
- Use the board's mark codes and data-sheet constants. Bracket fall-back marks; marks must add up.
- Draw every diagram with the figlib kit and describe it fully in words. Unfinished drawing = leave the question out.

## Extra rules for levels-marked questions (essays, sources, extracts)
- Count words in every source and extract against the board's rule.
- Never invent words for a real person, or for an author or outlet so thinly disguised that only one real one fits. Use generic authors and outlets; no invented real-sounding organisations.
- The source date must make every claim possible. Board-style provenance, one neutral context sentence, and "(AI-written practice source, not a real document.)". Never put the argument in the label.
- Paired sources need real contrast in provenance and purpose.
- Real public-domain texts only if William agrees: quote exactly from a checked copy and label them.
- Schemes: own-words levels grid with bands, the board's caps, indicative content for both sides, and a "Candidates are expected to reach a judgement on..." line.

## Process
1. Pilot: one question per question type, with schemes. Stop and ask William for review.
2. Apply feedback as general rules to everything after.
3. Write the full set in batches.
4. Ask for a separate quality-check pass by a different session, which reports problems only (must fix / suggestion, with evidence) and never edits your files.
5. Fix, and add each mistake as a general rule to the subject's lessons file.
6. Review sample for William: a few screenshots per paper as the site shows them, mostly diagram or source questions.
7. Publish only after William approves the screenshots. Label as AI-written; never "official" or "teacher-reviewed".
8. When the subject is done, add to docs/AI-QUESTIONS-LESSONS.md in the same PR: a row in "Lessons by subject" and any new general rule in the right section (see "Keeping this doc up to date").

## Report
Files written; a table of question to spec point; word counts; what you checked and how; anything you were unsure of. Every number in your summary must be one you actually checked.
```

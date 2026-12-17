# ExamKI shadow questions (not real exam questions)

**Everything in this folder is made up.** A *shadow* is a new question written by Claude
that tests the same method as a real past paper question, with new numbers and a new
context. Shadows are **not** Pearson/Edexcel questions and must never be shown or labelled
as real exam content. Each one links to the real question it shadows through
`original_question_id` (which points to `data/packs/...`).

These files are **not on the live site** (`/data/examki/` is in `.assetsignore`). They are
stored here for ExamKI (FSRS review of methods) and are the source of the **AI practice
papers**: `tools/examki/publish/build.py` typesets them (exam-style HTML, diagrams, mark
schemes) into `data/packs/examki-ai/<PAPER>_AI.json` (three AI versions, A/B/C, of each
paper, `paper_type`/`source_type` `ai_past_paper`) and `data/examki-assets/<PAPER>.json`
(the diagrams). On the site they are labelled AI-written everywhere, listed under AI practice
papers (`/ai-papers`), and enter Practice only when a student chooses the AI question source.
See `tools/examki/publish/README.md`.

## What is here

`shadows/<PAPER_ID>.json`: one file per paper, a list with one entry per original question
unit (`status` is `ok`, or `skipped` with a `skip_reason`). Each `ok` unit has the method
summary, number profile and usually 3 shadows; each shadow has `question_text`, `figures`,
`answer`, `mark_scheme`, `method_steps`, `common_errors` (examiner-report traps) and a
`verification` block (code result plus the separate blind solve and blind marking scores).

| Set | Papers | Made |
|---|---|---|
| Edexcel GCSE Maths 1MA1 Higher | Jun 2019, Nov 2020, Nov 2021, Jun 2022, Jun 2023 1H, Jun 2024, Nov 2024, Jun 2025 (22 papers) | 13-14 Dec 2026 |
| Edexcel A-level Maths 9MA0 | Jun 2018, Jun 2019, Oct 2020 P1/P2, Jun 2022, Jun 2023 P1/31/32, Jun 2025 (20 papers) | 13-14 Dec 2026 |

Totals: 42 papers, 1,102 question units, 3,182 shadows, 41 units skipped (1-mark recall,
large data set recall, bookwork proofs and similar; reasons are in each file).

Not made: Foundation (left out on purpose), GCSE Jun 2023 2H/3H, Nov 2022, Nov 2023;
A-level Oct 2020 31/32, Nov 2021, Jun 2023 P2, 2024, specimens. Work paused 14 Dec 2026 on
William's instruction.

## How they were made and checked

Brief, approved examples, lessons and per-batch progress/QA notes: `tools/examki/shadows/`.
Generators: `tools/examki/shadows/gen/` (every answer is computed in code; needs
`sympy` and `scipy`). Rebuild one paper from the repo root with, for example:

    cd tools/examki/shadows/gen && python3 build.py edx_1ma1_2025_june_1h gcsemaths/EDX_1MA1_2025_JUNE_1H

`build.py` writes to `data/examki/shadows/` and keeps earlier blind-check results for any
shadow whose text and answer did not change. The blind-check scratch files are not kept in
the repo; their scores are in each shadow's `verification` block.

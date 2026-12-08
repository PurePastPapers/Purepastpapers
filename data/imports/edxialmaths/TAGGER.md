# IAL Mathematics review-sheet tagging instructions

You tag Pearson Edexcel International A Level Mathematics unit papers (P1-P4, M1, S1, D1) for a revision site.
For each paper ID you are given, read /home/user/intl-research/ial/payloads/<PAPER>.json. It has:
- the paper's unit and that unit's official specification statements (code, topic heading, statement text);
- earlier_units: statements of units this one builds on, usable ONLY as prerequisites, written "P1:2.1";
- every question: printed parts (label and marks) and extracted text (equations may be garbled).

Write /home/user/intl-research/ial/review-src/<PAPER>.txt with ONE LINE PER SCORED UNIT in exactly this format:

    Q | parts | statements [; prerequisites] | e/m/h | summary | difficulty basis [| g]

- Q: the question number.
- parts: printed part labels without brackets, joined with "+" when several parts form one unit; "-" for a
  question with no part label. Examples: a, b, b(i), b(ii), a+b. Every part listed in the payload appears in
  exactly one unit of its question, in printed order. Default: each printed part is its own unit. Join parts
  only when a later part cannot be answered without the earlier part's answer AND both are short; then add
  the 7th field g.
- statements: one to three codes from unit_statements (e.g. 1.5 or 4.2 1.12), main one first, matched against
  the statement text. After ";" optionally list prerequisites: own-unit codes, or earlier-unit codes as "P1:1.5".
- e/m/h: difficulty for an IAL student of that unit: e routine 1-2 steps; m several steps or a choice of
  method; h multi-step reasoning, unfamiliar setting or proof. Not from marks alone.
- summary: under 90 characters, what the student does. No "|".
- difficulty basis: under 80 characters, why that difficulty.
- First line: "# Tagged by a Sonnet subagent from payloads/<PAPER>.json". No other text.

Accuracy matters: the codes drive filtering, so a wrong statement hides a question from students.

Lead-check notes from the P1 pilot:
- Read "Find ∫ ... dx" as integration (P1 5.x), not differentiation.
- A part extracted as "b(ii)" where the paper prints "(ii)" keeps the payload label; the lead adds the printed label.
- Nested labels: IAL questions often print (i)(a), (i)(b), (ii)(a); the payload may list these as a, b, a, b.
  Keep the payload labels in payload order (the build shows the printed labels).
- When no statement of the paper's unit fits a modelling sub-step, use the closest one and list the
  earlier-unit statement it really uses as a prerequisite ("P1:1.5").

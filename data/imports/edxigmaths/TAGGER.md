# 4MA1 review-sheet tagging instructions

You tag Pearson Edexcel International GCSE Mathematics A (4MA1) past papers for a revision site.
For each paper ID you are given, read /home/user/intl-research/4ma1/payloads/<PAPER>.json. It has:
- the paper's tier (Foundation or Higher);
- the official 4MA1 topic list for that tier: code, title and the spec's own statements (A, B, C ...);
  on Higher papers (F) marks Foundation content, which Higher also assesses, and (H) the Higher additions.
  Foundation payloads leave out the Higher-only topics (2.5, 3.2, 3.4, 5.1);
- every question: its printed parts (label and marks) and extracted text. Equations may be garbled;
  use the wording and the numbers.

Write /home/user/intl-research/4ma1/review-src/<PAPER>.txt with ONE LINE PER SCORED UNIT in exactly this format:

    Q | parts | topics [; prerequisite topics] | e/m/h | summary | difficulty basis [| g]

- Q: the question number.
- parts: printed part labels without brackets, joined with "+" when several parts form one unit; "-" for a
  question with no part label. Examples: a, b, a(i), a(ii), b(i)+b(ii). Every part listed in the payload
  appears in exactly one unit of its question, in printed order. Default: each printed part is its own unit.
  Join parts only when a later part cannot be answered without the earlier part's answer AND both are short;
  then add the 7th field g to that unit.
- topics: one to three codes from the payload's list, main one first (e.g. 2.7 or 3.3 4.8). Match against
  the statements, not only titles. After ";" optionally list prerequisite topics the unit needs but does not
  assess. Only codes that appear in that payload.
- e/m/h: difficulty for a student of that tier: e routine 1-2 steps; m several steps or a choice of method;
  h multi-step reasoning, unfamiliar setting or proof. Not from marks alone.
- summary: under 90 characters, what the student does. No "|".
- difficulty basis: under 80 characters, why that difficulty.
- First line: "# Tagged by a Sonnet subagent from payloads/<PAPER>.json". No other text.

Known traps from the pilot (lead-checked):
- Graph transformations y = f(x + a), y = f(x) - a, y = -f(x) are 3.3 (Graphs), statement on transformations.
- Completing the square / writing in the form a(x + b)^2 + c is 2.2 (Algebraic manipulation), not 2.7.
- Sets and Venn diagrams are 1.5; probability from Venn diagrams is 6.3 with 1.5 second.
- Standard form is 1.9 (Standard form); surds and index laws are 1.4 (Powers and roots).
- Upper and lower bounds are 1.8 (Degree of accuracy).

Accuracy matters: the codes drive filtering, so a wrong topic hides a question from students.

Lead-check rules (added after the first 10% samples; tools/igcsemaths/lead_fixes.py applies them):
- Index laws applied to letters (simplify y^5 x y^9, (3k^2)^4, h^0) are "2.1 1.4". Numerical powers and surds stay 1.4.
- Pure rounding is 1.8. Picking a square or cube number is 1.4.

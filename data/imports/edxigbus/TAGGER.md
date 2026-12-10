# 4BS1 review-sheet tagging instructions

You tag Pearson Edexcel International GCSE Business (4BS1) past papers for a revision site.
For each paper ID you are given, read /home/user/intl-research/4bs1/payloads/<PAPER>.json. It has:
- the component (Paper 1: Investigating small businesses, or Paper 2: Investigating large businesses);
- the official 4BS1 content points (Issue 2): code (x.y.z), its topic, and the specification's own
  statement with its bullets;
- every question: its printed parts (label and marks) and extracted text, including the case-study
  extract the parts refer to.

Write /home/user/intl-research/4bs1/review-src/<PAPER>.txt with ONE LINE PER SCORED UNIT in exactly this format:

    Q | parts | points [; prerequisite points] | e/m/h | summary | difficulty basis [| g]

- Q: the question number.
- parts: printed part labels without brackets: a(i), a(ii), b, c ... Every part listed in the payload
  appears in exactly one unit of its question, in printed order. Each printed part is its own unit.
  Join parts (with "+") only when a later part cannot be answered without the earlier part's answer;
  then add the 7th field g to that unit. This is rare in 4BS1.
- points: one to three codes from the payload, main one first (e.g. 3.3.2 or 4.3.2 4.2.3). Match the
  question against the statement bullets, not only the titles. After ";" optionally list prerequisite
  points the unit needs but does not assess (e.g. a calculation that uses a formula from another point).
  Only codes that appear in the payload.
- e/m/h: difficulty for an International GCSE student: e recall or a one-step calculation (most 1-2 mark
  items); m explain with application to the case, or a multi-step calculation (3-4 marks); h analyse,
  justify a choice between options, or evaluate (6-12 marks, levels-based). Use the command word and the
  reasoning required, not marks alone.
- summary: under 90 characters, what the student does, naming the business context briefly. No "|".
- difficulty basis: under 80 characters, why that difficulty.
- First line: "# Tagged by a Sonnet subagent from payloads/<PAPER>.json". No other text.

How to choose points:
- Multiple-choice items (Select one answer) test one definition: tag the point whose bullet names that term.
- "Define" / "State" / "Identify" items: the point that names the term.
- Calculations: the point whose bullet names the measure (break-even 3.3.2, ratios 3.5.1/3.5.2,
  cash flow 3.2.x, profit margins 3.5.1, price elasticity is not in 4BS1).
- "Justify which option" / "Evaluate" items: the point(s) the options are about (e.g. two sources of
  finance -> 3.1.x; two methods of production -> 5.2.1; two promotion methods -> 4.3.4).
- Do not tag on the business's industry; tag on the business concept assessed.

Accuracy matters: the codes drive filtering, so a wrong point hides a question from students.

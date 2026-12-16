# ExamKI shadow question brief

Dec 12, 2026 · @William Burdis

## Instructions for the AI reading this

**You are being given this document as your instructions. Follow every section of it.** Your task is to write shadow questions for real maths and science past paper questions from PurePastPapers, so they can be used in ExamKI. Do not write shadows for essay subjects.

Work in this order:

1. **Read this whole document first.** Every rule in it applies to your work.
2. **Get the questions.** Use the question units you have been given. If you have access to the purepastpapers repository, read them from `data/packs/<pack>/<paper>.json`. If you have been given neither, ask which subject, board and papers to start with, and do nothing else until you get an answer.
3. **Sort the questions by type** (for example maths calculation, algebra show-that, geometry with a diagram, statistics, science calculation, data or graph analysis, apply an idea, required practical). Mark recall questions as skipped (see "Questions not to shadow").
4. **Pilot, then stop.** Pick one real question of each type. Make exactly ONE shadow for each, with its full mark scheme and verification, following "Verification steps" and "Output format". Then stop and ask for a review. Do not make any more shadows until the review is done.
5. **Apply the feedback.** Fix the pilot shadows and carry every correction forward to all later questions.
6. **Make the full set.** Only after approval, make 3 to 5 shadows for each question, in batches by paper. Return them in the JSON from "Output format", with a stratified sample of about 1 in 10 in a separate file for review.
7. **Keep a lessons list.** Every problem found during review or verification goes in a lessons file so it isn't repeated.

If a rule here is unclear, or a question doesn't fit any rule, ask rather than guess.

## How ExamKI works

Your job is to write shadow questions: new versions of real past paper questions that test the same method with different surface details. This brief tells you how to make them accurate and how to hand them back.

ExamKI is a revision tool built on PurePastPapers (PPP), a site that splits real UK exam papers (GCSE, A-level, vocational) into single questions tagged to spec points. ExamKI schedules review with FSRS, a spaced-repetition algorithm, so each question comes back just before a student would forget it.

The problem it solves: if a student sees the same real question every review, they memorise the answer ("it's 42 N") instead of the method. A shadow question fixes that. At each review the student gets a fresh version, so the only thing that carries over between reviews is the method.

A good shadow question:

- Tests the same skill, method and spec point as the original.
- Uses the same command word, mark total, mark split and difficulty.
- Changes the surface: numbers, context, names, objects and the setting of the question.
- Could sit on a real paper from the same board and tier without looking out of place.
- Is fully correct, with a mark scheme in the board's style.

You only make shadow questions, and only for maths and science. How ExamKI schedules them is out of scope.

## What you are given

Each job is one real question unit from a PPP question pack (`data/packs/<pack>/<paper>.json` in the purepastpapers repo). The question and its mark scheme are stored as cropped images, not text, so read them from the images or the source PDF regions.

| Input | Where it is in the pack record | Why you need it |
| --- | --- | --- |
| Question image | `content.question_image_url`, plus `context.stem_image_url` for any shared stem | The exact wording, layout and data to shadow |
| Mark scheme image | `content.mark_scheme_image_url`, full scheme in `context.full_scheme_pdf_url` | The method, mark split and accepted answers |
| Board, level, tier, paper | `board`, `level`, `tier`, `paper_code`, `calculator` | Sets what is in scope and the house style |
| Marks and difficulty | `marks`, `difficulty`, `estimated_minutes` | The shadow must match these |
| Spec points | `primary_spec_points`, `crossover_spec_points` | The shadow is tagged to these, unchanged |
| Formula and data sheets | `context.official_resources` | Constants, equations and data the student would have |
| Examiner report (if available) | Board website, same series | Common errors to keep as traps |
| Source PDFs | `provenance.question_source_url`, `scheme_source_url`, with page and bbox regions | Fallback when a crop is unclear |

If a question has parts that depend on earlier parts (`parent_question_id`, shared stem), shadow the whole question together so the parts stay consistent.

## Rules for every shadow question

These apply to every subject. The maths, science and essay sections below add to them.

1. **Solve the original first.** Write out the full method from the mark scheme, step by step, before you change anything. The shadow must follow that same sequence of steps.
2. **Keep fixed:** command word, number of marks, mark split (method vs accuracy vs explanation marks), tier, calculator or non-calculator, difficulty, spec points and question structure (number of parts and how they link).
3. **Change:** every detail a student could memorise. That means numbers, names, contexts, units where the method allows, the order the information is given in, and which given value is unknown where the method allows. Never change the knowledge being tested.
4. **Make several shadows per question,** normally 3 to 5, each different from the others as well as from the original. Vary them in different ways: one with new numbers only, one with a new context, one with a different unknown.
5. **Stay inside the spec.** Use nothing beyond the tier and course. A Foundation shadow must not need a Higher-only skill.
6. **Be self-contained.** If the original has a diagram, graph or table, build a new one from data you choose. Never reuse the original image. Describe every figure as structured data (see Output format) so it can be drawn.
7. **Keep it realistic.** No 3 kg people, no 300% yields, no negative masses, no 14th-century smartphones.
8. **Keep the traps.** If the examiner report names a common error, the shadow should be just as easy to get wrong in the same way. Do not make the shadow easier by removing the trap.
9. **Match the wording style of the board.** Same phrasing habits, same "Give your answer to 3 significant figures" style instructions, same answer-line units.
10. **Never copy an answer that also fits the original.** If a shadow's answer equals the original's answer, change it.

## Maths (GCSE, A-level, Further Maths, Statistics)

In maths the method is the whole question, so the shadow changes numbers and context and keeps the algebra identical.

### Match the number types of the original

Before choosing numbers, look at the original's **given values, every line of the working and the final answer**, and record what kind of numbers appear at each stage. The shadow must use the same kinds at the same stages.

| Check | Example in the original | What the shadow must do |
| --- | --- | --- |
| Integers only | Givens 12, 30; answer 18 | Givens, working and answer all whole numbers |
| Negatives | x = −3 is a root | Include a negative at the same point |
| Decimals | 2.5 m, answer 7.35 | Same number of decimal places in givens; same rounding in the answer |
| Fractions | Answer 5/12 | Answer is a non-integer fraction in simplest form; do not let it cancel to a whole number |
| Mixed numbers | 2 3/4 | Mixed numbers, not improper fractions or decimals |
| Surds | 3√2 | Answer is a simplifiable surd of the same form (a√b, or a + b√c) |
| π or exact form | 16π cm² | Leave in terms of π if the original does |
| Percentages | 12.5% increase | Same kind of percentage (whole or decimal, increase or decrease, above or below 100%) |
| Standard form | 3.2 × 10⁻⁴ | Same sign of the power, similar size |
| Rounding | Answer to 3 s.f. or 1 d.p. | Same rounding instruction, and the unrounded value must actually need rounding |
| Ratio and money | £4.80, ratio 3:5 | Money to 2 d.p.; ratio shares come out exact if they did in the original |
| Angles and trig | Exact values like sin 30° | Use angles that give the same kind of value (exact if exact, decimal if decimal) |

Also check the **in-between values**. If the original's working stays in integers until the last step, so must the shadow's. If a non-calculator question is designed so the arithmetic is mental, the shadow's arithmetic must be just as manageable.

### Other maths rules

- **Pick answers first, then build the question backwards.** Choose the answer and key intermediate values, then derive the givens. This is how you guarantee clean numbers.
- **Same number of roots, solutions or cases.** A quadratic with two distinct roots stays two distinct roots; a repeated root stays repeated. Simultaneous equations keep the same kind of solution.
- **Same "shape" of answer.** If the answer is "show that", the shadow is a "show that" with a new target. If the answer is a range (e.g. −2 < x < 5), keep it a range with the same inequality signs.
- **Different unknown, same method.** One shadow can rearrange the same relationship for a different variable (find the radius from the area instead of the area from the radius) only if the original's mark scheme would still give the same marks for the same steps. Otherwise keep the same unknown.
- **Geometry and graphs.** Keep diagrams "not drawn accurately" where the original says so. Check that lengths can make a real triangle, angles add up and coordinates lie on the stated line or curve.
- **Statistics.** Generate the data set with code so the mean, median, quartiles or test statistic come out with the same number types as the original. Keep sample sizes in the same range.
- **Calculator vs non-calculator.** A non-calculator shadow must not need a calculator. A calculator shadow should not collapse to simple mental arithmetic.

## Science (Physics, Chemistry, Biology, Combined, Environmental Science)

Only shadow a science question when it has a method to practise: a calculation, a data or graph skill, applying an idea to a new situation, or a practical method. Recall questions are not shadowed, because changing what they ask about makes an entirely new question, not a shadow.

Use this test on every science question: **could a student who learnt the original's method, and nothing new, answer the shadow?** If they would also need a different fact, it is not a shadow, so skip it.

| Question type | Shadow it? | What changes | What stays |
| --- | --- | --- | --- |
| Calculation (physics equations, moles, rates, magnification) | Yes | Numbers, the object or substance, the context | Equation, rearrangement, unit conversions, number of steps |
| Data and graph analysis | Yes | The data set and its setting | The skill: reading values, gradients, trends, anomalies, judging a conclusion |
| Apply an idea to a new situation (2 marks or more) | Yes | The scenario only, e.g. a different falling object or a different solution being diluted | The science idea and the number of linked marking points |
| Required practical: method, errors, evaluation | Yes, carefully | Values and readings | The same practical, equipment, variables, controls and safety points |
| 1-mark recall (name, state, give, identify, label) | No | Nothing | Keep the real question as it is |
| Recall-based describe or explain (e.g. "Describe the structure of a plant cell") | No | Nothing | Changing the content would make a new question |
| Multiple choice | Only if it is a calculation or data question | Numbers, with distractors built from the same errors | One correct answer |
| 6-mark extended response | Only if it tests a method (plan an investigation, compare data) | Values and setting | Levels structure and type of indicative content |

### Accuracy rules for science

- **Keep the science content the same.** The shadow tests the same fact, law or process as the original. Only the numbers, object or scenario around it change.
- **Real facts only.** Use real substances, real reactions and real material properties. Balanced equations must balance; state symbols must be right.
- **Board data first.** Take constants, equations, relative atomic masses and units from the board's own data, formula or equations sheet for that specification (e.g. g = 9.8 N/kg on Edexcel GCSE Physics, the board's periodic table for Ar values). Never use a more precise textbook value if the board uses a rounded one.
- **Same number types,** as in the maths section. Keep the same significant figures in the givens and the answer, the same use of standard form and the same unit prefixes (kJ, mA, µm) unless changing a prefix is the point of the step.
- **Unit conversions stay.** If the original makes students convert grams to kilograms or cm³ to dm³, the shadow must need the same conversion.
- **Physically possible numbers.** Speeds, masses, temperatures, concentrations and yields must be believable, and a percentage yield must be under 100%. Check results for absurd values (a car at 900 m/s, a 40 mol/dm³ solution).
- **Required practicals stay on the spec list.** Only use practicals and equipment named in the specification. Do not invent a new practical.
- **Invented data must be consistent.** Generate tables and graphs with code from a real relationship plus small, believable scatter. Include an anomaly only if the original did.
- **Tier rules.** Keep Higher-only content (e.g. moles at GCSE Higher, rearranging equations where the spec says Higher only) out of Foundation shadows.

## Questions not to shadow

Shadows are for maths and science only. Essay subjects (History, Politics, English and similar) are out of scope, so make no shadows for them.

Within maths and science, set `"status": "skipped"` with a one-line `skip_reason` for:

- Recall questions, as in the science table.
- Any question where the only possible change is to the knowledge being tested.
- Questions so short that changing the numbers leaves nothing to practise (e.g. "Write 0.7 as a percentage" can be shadowed; "What is the unit of force?" cannot).

## Verification steps

No shadow is handed back until it passes all of these. Record the result of each check in the output.

1. **Recompute with code.** For every numerical answer, write a short Python script (SymPy for algebra, exact fractions with `fractions.Fraction`, surds with `sympy.sqrt`) that computes the answer and every mark-scheme step from the givens. The script's result must equal the stated answer exactly, or to the stated rounding. Save the script with the shadow.
2. **Check number types with code.** The same script asserts the number-type profile from the maths section: integers where the original had integers, a negative where it had one, the same decimal places and the same rounding need.
3. **Blind re-solve.** A second, separate model run gets only the shadow question (no answer, no scheme) and solves it. Its answer must match. If it doesn't, find out whether the question is ambiguous or the answer is wrong, and fix it.
4. **Mark scheme check.** The second run then marks its own answer with your scheme. Every mark must be reachable, and the marks must add up to the question total.
5. **Fact check (science).** List every factual claim the shadow and its scheme rely on, and confirm each against the specification, the board's data sheet or a reliable source. Remove anything you cannot confirm.
6. **Spec and tier check.** Confirm the shadow needs nothing outside its spec points and tier.
7. **Difference check.** Confirm no shadow's answer equals the original's or another shadow's, and no shadow is a near copy of another.
8. **Human sample.** Before a batch goes live, William checks a stratified sample (at least 1 in 10, spread across subjects, papers and question types). Write the sample to a single file for him.

Add every problem found to a lessons file (like `question-creation-lessons.md` for imports) so later runs avoid it.

## Output format

Return one JSON object per original question, holding all its shadows. Maths uses LaTeX inside `$...$` for expressions.

```json
{
  "original_question_id": "AQA_8300_2025_JUNE_1F_Q04_U02",
  "subject_id": "AQA_GCSE_MATH_8300",
  "board": "AQA", "level": "GCSE", "tier": "Foundation", "calculator": false,
  "primary_spec_points": ["AQA_GCSE_MATH_A14"],
  "crossover_spec_points": ["AQA_GCSE_MATH_R10"],
  "method_summary": "Read two values from a conversion graph and add them.",
  "number_profile": { "givens": "integers", "working": "integers", "answer": "integer", "negatives": false, "rounding": null },
  "status": "ok",
  "shadows": [
    {
      "shadow_id": "AQA_8300_2025_JUNE_1F_Q04_U02_S1",
      "variation": "new numbers",
      "marks": 2,
      "command_word": "Work out",
      "question_text": "...",
      "figures": [ { "type": "line_graph", "x_label": "...", "y_label": "...", "points": [[0,0],[10,25]], "caption": "Not drawn accurately" } ],
      "answer": "35 litres",
      "mark_scheme": [
        { "mark": "M1", "criterion": "Reads 15 from the graph", "accept": ["14.5 to 15.5"] },
        { "mark": "A1", "criterion": "35", "accept": ["ft their reading + 20"] }
      ],
      "method_steps": ["Read the value at x = 6", "Add the two volumes"],
      "common_errors": ["Reads the wrong axis"],
      "verification": {
        "code": "...python...",
        "code_result": "35",
        "number_profile_match": true,
        "blind_solve_answer": "35",
        "blind_solve_match": true,
        "facts_checked": [],
        "notes": ""
      }
    }
  ]
}
```

Field rules:

- `shadow_id` is the original's `question_id` plus `_S1`, `_S2` and so on.
- `primary_spec_points` and `crossover_spec_points` are copied unchanged from the original. Every shadow must be linked to a spec point; never add one that is not in the pack.
- `mark_scheme` uses the board's own mark codes: M1/A1/B1 for AQA and Edexcel maths, B/M/A or numbered marking points for OCR, and level descriptors plus indicative content for levels-marked questions.
- `method_steps` is the short method line shown with the answer, so the student reviews the steps, not just the number.
- `figures` holds data, never an image, so the site can draw it.
- For a skipped question, set `"status": "skipped"` or `"needs_rule"`, leave `shadows` empty and add `"skip_reason"`.

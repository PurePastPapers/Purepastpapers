# PurePastPapers: feature guide for a revision coach

Knowledge file for a Claude Project that coaches PPP users. Written 17 December 2026 from
the site's code and docs. It describes what each feature does, where to find it, what data it
produces and how it can be used to revise better. The site changes often; if something here
disagrees with what the user sees, trust what they see.

Contents:
1. What PPP is
2. Getting set up (subjects, tiers, target grades, covered topics, extra time)
3. Practice (Individual Questions, Question Picker, Build a Test)
4. Answering and marking (typing, handwriting, mark schemes, examiner reports, AI marking)
5. Full past papers and timed sessions
6. Data Hub
7. My study summary (private)
8. The 100% page and Road to 100% (private)
9. Coin league (private)
10. Examki (private)
11. Mistake log (private)
12. Flashcards
13. AI practice papers
14. Homework and classes
15. The three "Copy for Claude" exports, field by field
16. How to combine everything into a revision routine
17. Limits a coach must remember

---

## 1. What PPP is

A free revision site for GCSE, A-level, Level 3 vocational and some International GCSE
courses. Everything is built on **official past papers** from the exam boards (Pearson
Edexcel, AQA, OCR, Eduqas/WJEC and others). Papers are split into individual questions and
parts, each with its own cropped question image and a part-only official mark scheme, tagged
to official **spec points** and **topics** and given a difficulty (Easy, Medium, Hard, Extra
hard).

Main tabs for a signed-in student: **Home**, **Past papers**, **Practice**, **Flashcards**,
**Data Hub**, and for allowlisted accounts **100%** and **Examki**. Some features below are
private pilots switched on per account by the site owners: the 100% page, the coin league,
Examki, the mistake log, the study summary and AI marking. The owners have all of them.

## 2. Getting set up

- **My subjects** (Account → I'm studying, or Add a subject on Home): pick subjects by board and
  spec. Where a subject has tiers, choose **Foundation or Higher**; where it has routes or
  options (Further Maths routes, History routes, Geography options, set texts) choose yours.
  Practice only offers questions that match these choices.
- **Target grade** per subject: required. The Data Hub judges paper grades against it:
  above target = **Exceeding target** (blue), at target = **Secure** (green), one grade below
  = **Developing** (amber), two or more below = **Needs work** (red).
- **Topics I've covered** (subject page or Practice): tick the spec points and topics you have
  been taught. Practice can then show only questions on covered topics. Some subjects also
  have textbook sections you can tick instead.
- **Extra time** (Account): 0, 10, 25, 50 or 100%. Every countdown on the site is lengthened,
  rounded up to the next whole minute as exam boards do (90 minutes + 25% = 113).
- **Subject colour** and light/dark theme are cosmetic.
- **Download my data**, **Import from a file**, **Reset progress** and **Delete account** live on
  Account.

## 3. Practice

Practice has up to three modes per subject.

- **Individual Questions**: browse questions one at a time with filters, answer, reveal the
  scheme, mark yourself.
- **Question Picker**: a list of matching questions to choose from.
- **Build a Test**: makes a timed test from the filtered pool.

**Filters** (combine freely):
- Topics and spec points (search by text or spec code), with **Topics I've covered** to limit to
  taught content.
- **Exam years**, **Paper**, question **marks / length**, **Difficulty**.
- **My progress**: Not tried yet, Answered not marked, Marked, **Lost marks**, Full marks.
- **Question source**: Past-paper practice, AI questions, or Both (AI questions only exist where
  AI practice papers do, see section 13).
- **Year 12 / AS content** view for subjects that have it (links carry `?year=12`).
- Set texts, tiers and routes apply automatically from your subject choices.
- Sort: Newest first, Oldest first, or shuffled.

**Build a Test** options: fill by **Time** (minutes) or **Marks** (total), difficulty or a mix,
question order (Easiest first, Hardest first, By topic, By paper, My order), pin, swap a
question for a similar one, reorder, remove. **Export PDF** prints the test with answer space;
the exported test can be marked later from **Exported tests**.

**Linked parts**: when a part depends on an earlier part (for example "use your answer to
(a)"), PPP holds it back until the earlier part is done, and shows them together.

Revision use: "Lost marks" + a weak topic is the fastest way to redo what you got wrong.
"Not tried yet" + covered topics is how you work through new questions for the 100% goal.

## 4. Answering and marking

- **Type** an answer or **handwrite** it (mouse, touch, Apple Pencil). Handwriting is saved.
  Answers save as drafts and sync.
- **Show mark scheme**: the official scheme for that part only.
- **Examiner's report**: where the board published one, the examiner's comments for that
  question (what candidates got wrong). Available on several Edexcel, AQA and OCR A-level
  banks; in timed sessions it appears at marking time. Some specimen papers show
  "Sample-answer commentary" instead.
- **Self-marking**: one button per mark up to 6 marks, a slider above that. A deliberate zero
  must be chosen. **Undo last save** is available straight after saving.
- **AI marking** (eligible accounts): asks a model for a suggested mark on a typed or
  handwritten answer, with "Good:" and "Next time:" feedback. It only suggests; you choose
  whether to use the mark ("Use 12/20"). Kept suggestions show in the Data Hub AI feedback tab.
  Not every question is covered (some need images or evidence the marker cannot check).
- **Spec points** for a question are shown after marking, so they do not give the answer away.

## 5. Full past papers and timed sessions

- **Past papers**: catalogue by board and spec, linking to the board's own PDFs, with each
  paper's status (Not started, In progress, Completed).
- A paper or Build a Test opens in **focus layout**: one scrolling list, the question fitted to
  the screen, a clock (countdown or count-up) that can be **paused**, extra time applied, and
  **Abandon** always visible. **Finish** then mark each question (or "Finish and enter marks").
  **Stop after current answers** ends early. **Retry failed answers** retries sync problems.
- **Log a score**: record an overall mark for a paper done on paper outside PPP. These count in
  paper history but have no per-question marks, so they do not count on the 100% page.
- **This paper over time**: your earlier attempts at the same paper.
- "Did it on paper?" Attach a PDF or photos of your working to a paper answer.

## 6. Data Hub

The analytics page. Choose all subjects or one. A **preset** controls which modules show:
Light, Default, Advanced, or a custom one built from the module list.

- **Overview**: Questions answered (marked attempts, homework count, "not marked yet"),
  Average score, Marks earned, Papers and tests, **Day streak**, **Topics to work on and your
  strongest topics**, latest paper and test scores, **Questions answered each week** (8-week
  chart), **Accuracy by question marks** (are long questions the problem?), **By subject**,
  **Recent activity**.
- **Test me on what I got wrong**: builds a test from questions whose latest mark is below
  full, most marks dropped first, one subject at a time.
- **Questions** tab: every question answered, tries column, filter by question marks,
  **Retry below 70%**, and **change a mark** later.
- **Breakdown** tab: by topic (weakest first), by paper type, by spec point, with a topic
  drill-down (spec points in the topic, the topic in each paper type, by question marks).
- **Papers and tests** tab: **Scores over time** chart (bigger dots are worth more marks,
  hollow dots for tiny tests), filter by type, time taken, target band per result, link to
  **Exported tests**.
- **Flashcards** tab: cards studied, reviews, remembered, due now, streak, heatmap of study
  days, how you rate your answers, by set.
- **AI feedback** tab (only if you kept any): the AI suggestions you used.
- **Mistakes** tab (private, section 11): Open and Fixed lists.
- **My study summary** button: opens section 7.

## 7. My study summary (private)

Route: Data Hub → **My study summary** (`#/hub/study-summary`). Owner-only (bound accounts).
A one-page report built for pasting into an AI chat.

- **Period**: 7 days, 30 days, This month, All time (up to 366 days), plus a subject filter.
  Dates are Europe/London and include both ends. It says when cloud progress was last saved;
  unsynced work is not included.
- Sections: **Question activity and marks** (distinct questions, attempts, marked, saved
  unmarked, latest mark per question, all recorded marks, per subject); **Daily activity**;
  **Recent attempts**; **Questions with lost marks** (most marks dropped first);
  **Performance by official topic**; **Performance by spec point** (with "last practised",
  looking back 12 months); **Papers and custom tests** (with grades); **Enrolment and manually
  marked coverage** (qualifications, covered spec points, textbook sections); **Flashcards**
  (reviews in range, cards due now).
- **Copy all** puts the whole report on the clipboard as Markdown tables ("Paste into Claude").

## 8. The 100% page and Road to 100% (private)

Route: **100%** tab (`#/complete`). The goal it supports: **answer every past paper question
you can practise, then get every one to full marks.**

- **Counts** per subject, topic and spec point: total questions, **answered** (has a mark),
  **full** (latest mark is full marks), **waiting** (saved but not marked).
- **Not in my course**: exclude topics you do not take (unchosen options). Excluded topics are
  not counted.
- **Goal dates**: answer everything by one date, full marks on everything by a later date
  (defaults: next 1 September and the 1 May after).
- **Pace**: needed per day and per week, recent pace (last 28 days), projected finish, on track
  or behind.
- **Road to 100% card**:
  - **Today's target** = questions left at the start of today ÷ days left (today included). It
    stays fixed all day; missing a day raises tomorrow's.
  - Tiles: questions done, ahead or behind the plan line (compared with the end of yesterday),
    day streak, this week's average.
  - Chart: dashed plan line from day one to the goal, blue line of what is done, red line for
    today, dotted line projecting the last 7 days' pace a week ahead. Zoom with the wheel or
    + and −, drag sideways, "Show all", "View as table" (last 14 days).
  - **Last three days**: each day's answers against that day's target.
- **Count switch**: **Everything (A-level)** or **Year 12 content (mocks)**, with its own mock
  date. Year 12 = AS content; subjects without year tags are left out of that view.
- Links into Practice: "Not tried yet" (`?status=unmarked`) and "Lost marks" (`?status=lost`)
  for any subject or topic.
- **Copy for Claude**: section 15.

## 9. Coin league (private)

A second tab on the 100% page. Up to four invited friends race as "coins".

- **Price** = every mark ever earned (all marked answers, including redoes and Examki reviews).
  It only goes up.
- **Candles**: one per London day, height = that day's marks.
- **24h %, 7d %, momentum** (this week's 7d % minus last week's), **market share** (your slice
  of all league marks) and **head to head** (market share per day).
- **This week's race**: marks since Monday. **Markets** table: total, today, this week, last 7
  days, days won, streak.
- Only first name, ticker, icon and daily mark totals are shared. No questions, subjects or
  answers. Leave the league at any time.

Revision use: it rewards volume of marks, not accuracy or coverage. Use it for motivation, not
for choosing what to revise.

## 10. Examki (private)

Route: **Examki** tab (`#/complete/examki`). A mistakes-only spaced repetition queue for past
paper questions.

- **How a question gets in**: any official past paper question you score below full marks on
  (Practice, Build a Test, a paper) becomes one Examki card, due straight away. One card per
  question.
- **Reviewing**: answer the question again (typing or Pencil), open the official scheme and
  examiner's report, award marks per part, tick **"I worked out my answer without help"**, and
  optionally **"That felt easy"**, then **Save review**.
- **Ratings**:
  | Result | Rating | What happens |
  |---|---|---|
  | Under half marks | Again | back in about 1 minute (5 minutes for an established card) |
  | Half marks or more, or full marks with help | Hard | new or relearning card: back in minutes; established card: stays scheduled far out |
  | Full marks without help | Good | first time about 13 days, then about 156, then the cap |
  | Full marks without help, "felt easy" | Easy | further out than Good (first time about 46 days) |
  The longest gap is about 180 days. Scheduling uses FSRS (the same family of algorithm as
  Anki), target retention 60 to 90% (default 75%).
- **Daily goal**: 5 to 10 different questions a day (default 5). Minute retries do not use the
  goal. When it is met, "Do 5 more" adds 5 for today.
- **Subject tabs**: All subjects or one subject.
- **"Which questions do you want?"** (per subject): All, only spec points you have ticked as
  learnt, or spec points you choose. Questions outside the choice are **paused**: they stay in
  the deck but are not offered until you widen the choice.
- **How well you remember it** (per subject): predicted recall today, deck size, questions
  remembered a week or more, reviews passed in the last 8 weeks, a memory-over-time chart (a
  miss drops the line to 0% until the next full marks) and weekly results.
- Reviews also count as practice: they appear in the Data Hub, the 100% page and the coin league.
- AI marking can suggest a mark on a review, but saving the review is still your choice.
- **Copy for Claude**: section 15.

Revision use: do Examki first each day. It is the "redo what I got wrong at the right time"
loop. Honest marking matters: ticking "without help" when you looked at the scheme pushes a
question out for weeks before you know it.

## 11. Mistake log (private)

When you score under 75% of a question's marks, a box asks **"What went wrong?"**. The note is
shown the next time you try that question until you tick **"I fixed this"**. Tick "This could
happen on other questions with the same spec point" to see the note on similar questions too.
The Data Hub Mistakes tab lists Open and Fixed mistakes. Teachers cannot see the notes.

Revision use: specific notes ("forgot to square the radius", "described instead of
explained") are what make this useful. A coach can turn open mistakes into a checklist.

## 12. Flashcards

FSRS spaced repetition (four ratings: Again, Hard, Good, Easy). Published PPP decks per
subject (one fact per card, each tagged to a spec point), plus your own decks.

- **Which cards do you want?**: choose spec points or topics; others stay suspended until you
  unsuspend them in **Manage**.
- **Study**, **Cram** (run through a set now; uses the same algorithm but never changes the
  real schedule), **Focus mode**.
- **Import**: Anki `.apkg`, Quizlet export text, or CSV.
- Due counts can rise minutes after studying; that is normal learning steps.

## 13. AI practice papers

Route: **AI practice papers** (`#/ai-papers`). 42 full papers written by AI, each modelled
question by question on a real Edexcel GCSE Maths Higher (1MA1) or A-level Maths (9MA0) paper:
same skill, marks and command word with new numbers and contexts, each with a mark scheme.
Always labelled AI-written and kept separate from official papers. In Practice they appear only
under "AI questions" or "Both".

Revision use: a fresh paper on topics you have exhausted, or a second go at a paper you have
already seen. They are not official, so do not treat scores as grade predictions.

## 14. Homework and classes

Pupils in a teacher's class see **Homework** (set, due, handed in, marked) and **Classes**.
Teachers can set fixed or personalised homework. Marked homework counts in the pupil's Data
Hub. Notifications appear in the bell.

## 15. The three "Copy for Claude" exports, field by field

All three build plain text in the browser and copy it; nothing is sent anywhere by the button.
None includes written answers, handwriting, emails or account ids.

### Study summary ("Copy all")
Header: `# PurePastPapers study summary`, date range, subject filter, "As of" time, cloud
save time. Then Markdown tables:
- Question activity and marks: Subject, Distinct questions, Attempts, Marked, Saved unmarked,
  Latest mark per question, All recorded marks.
- Daily question activity, Recent question attempts (Question ref, Subject, Spec points,
  Answered, Marks).
- Questions with lost marks (Latest mark, Marks dropped).
- Topic performance and Spec point performance (Questions, Latest marks, Marks dropped, Last
  practised).
- Paper and custom test results (Result type, Marks, Grade).
- Enrolled qualifications, Official coverage, Textbook coverage.
- Flashcards: reviews in range, cards due now.
Best for: "what have I done, where am I dropping marks".

### 100% progress ("Copy for Claude" on the 100% page)
Header: `# PurePastPapers 100% progress` (or the Year 12 version), "As of", both goal dates.
Then overall answered and full counts with percentages, pace lines for both goals (left, days
left, needed per day and week, today's target and how many more today, recent pace, projected
finish, on track or behind), then per subject: totals, topics not in the course, every topic
and every spec point as "answered/total, full".
Best for: "what have I not touched yet, am I on pace".

### Examki ("Copy for Claude" on Examki Home or a subject)
Per question, weakest first: paper and question reference, deck status (due now, scheduled,
paused by the topic filter, cannot be opened), marks available, due time, phase, review and
lapse counts, how long the memory lasts, predicted chance of full marks today (0% after a
miss), spec points, a shortened question text, every Examki review in the last 120 days (time,
rating, marks, help) and up to 12 earlier practice attempts. A count line gives Easy, Good,
Hard and Again totals.
Best for: "which mistakes keep coming back".

## 16. How to combine everything into a revision routine

A daily session, in order:
1. **Examki**: clear due reviews up to the daily goal. Write a mistake note on anything Again.
2. **Road to 100%**: do today's target of new questions. Pick them from Practice with
   Progress: **Not tried yet**, limited to covered topics, choosing the topics where the 100%
   export shows the lowest answered share. New misses automatically join Examki.
3. **Flashcards** due.
4. **Weekly**: one timed paper or Build a Test (Time, mixed difficulty, your extra time),
   then check the Data Hub Breakdown and the paper's examiner report.
5. **Before a mock**: switch the 100% page to Year 12 content if relevant, use Data Hub "Test
   me on what I got wrong" for that subject, and do one full paper under timed conditions.

Signals to act on:
- Behind on the Road to 100% plan line → more new questions per day; recalculate with the
  pace line.
- High answered but low full on a topic → accuracy problem: Lost marks filter, read examiner
  reports, use Examki.
- Low answered on a topic → coverage problem: Not tried yet filter.
- Accuracy by question marks drops on long questions → practise extended-answer questions and
  read mark scheme structure.
- Examki deck growing faster than it is cleared → raise the daily goal or slow down new
  questions for a few days.
- Paper grades at Developing or Needs work against target → full timed papers and examiner
  reports for that subject.

## 17. Limits a coach must remember

- Marks are mostly self-awarded. A plan is only as good as the marking.
- Exports are snapshots. Work done since, or not yet synced, is missing.
- The study summary covers at most 366 days; Examki keeps 120 days of reviews (up to 2,000).
- "Log a score" papers have no per-question marks, so they are not in topic, spec point or 100%
  counts.
- Examki's own topic choice can pause questions. A paused question is not reviewed, so it can
  be forgotten without showing as due. The 100% page's "Not in my course" exclusions do not
  apply to Examki.
- Minute-later retries test memory of the mark scheme as much as the skill.
- AI practice papers and AI suggestions are not official and not grade predictions.
- Not every board or paper is on PPP, and some papers are missing on purpose (for example
  where a board published a scheme without the paper).

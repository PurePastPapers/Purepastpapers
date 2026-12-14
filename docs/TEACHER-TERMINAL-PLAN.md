# Teacher terminal plan and implementation

**All four phases are implemented on the review branch.** The public launch flag is off.
Approved staff open `#/teacher`. Invited testers use `#/join/<code>` or enter a
code at `#/join`. Their memberships and revocable sharing controls live at
`#/classes`. Operator provisioning, revocation and rollback are in
[the phase 1 runbook](teacher-phase1-admin.md).

## Teacher version and the administrators' view switch (14 Dec 2026)

`js/ui/view-mode.js` decides which version of the site a signed-in account sees.

- **Pupils** (not staff): the student version, unchanged.
- **Teachers** (staff, not site owners): the teacher version, always. The top bar is only
  Classes (`#/teacher`), Past papers and Build a test (`#/practice`). Home (`#/`) opens
  `#/teacher`. Past papers and Build a test list the subjects the teacher teaches (Account >
  Subjects I teach), not a pupil's subjects. The Account page drops study level, extra time,
  progress counts, reset and the roadmap. No streaks, Data Hub, flashcards or "Soon" items.
- **Administrators** (site owners: William, Aaron and Mimanshak) get a "View as Student |
  Teacher" switch in the top bar (inside the account menu on narrow screens). Student view is
  exactly a pupil's; Teacher view is exactly a teacher's, including the teacher's "Set as
  homework" buttons in place of starting. This replaces the 3 Dec rule that administrators
  get both buttons at once. The choice is remembered per device and starts on Student view.
  Teacher requests sit in the account menu in Teacher view.

Teachers can set a fixed paper or built test with a deadline for a class, group or individual.
Each assigned pupil gets a subject-specific snapshot. Opening a scheme first saves a locked
copy of the typed answer and handwriting. Submitted results include self marks, time
from start to submission (including breaks), late status and topic/spec-point losses.

For topic practice and mistakes homework, teachers select specification points and a
question count. The database pins each pupil's eligible questions against that pupil's
own progress and the teacher's question pool. Reopening homework preserves the selection.

Teacher review opens only submitted questions from the teacher's own class, including
the locked typed answer and attached handwriting. A teacher can revise a mark and add
short feedback. The pupil sees it on reopening the homework. Class results use the
reviewed mark when available, preserving the original self mark.

## Who decides

**The PurePastPapers founders own the website and have final say** over its ideas, systems
and implementation, including the teacher terminal. PurePastPapers is being **gifted** to the
school; the school does not own or direct it.

- The school's PRD and teachers' requests are **input to weigh, not instructions**. Teachers
  know their subjects; the founders are students using revision methods day to day and decide
  what the site does and how.
- **Where the school's PRD and the founders disagree, the founders win.** Do not change the
  design, revision methods or features because the school or a teacher asked; take it to the
  founders.
- AI agents (including Claude) also defer to the founders on revision methods and product
  direction, and should flag concerns rather than overrule them.
- This does not change legal duties: data protection rules for pupil data (privacy notice,
  any contract the school needs as data controller) still apply whoever owns the software.

## Why

A school has agreed to roll PurePastPapers out to its year groups for homework and revision.
The school is expected to send a PRD for a "teacher terminal". The founders authorised implementation of all four phases on 1 December 2026.
School requirements remain input for their review. The founders also approved
locking typed answers and handwriting when a pupil opens a homework mark scheme.

## Decisions the owner has made

| Topic | Decision |
| --- | --- |
| What teachers see | Homework results always. The rest of a student's Data Hub only if **the student chooses** to share it, and they can turn sharing off again. |
| Teacher accounts | **The owner adds teachers by hand** to a staff list in Supabase (same pattern as `site_owners`, `ppp_ai_private.pilot_tester`, `ppp_study_private.extra_owner`). No self-service teacher sign-up. |
| Students joining | **Class join code.** The teacher posts a short code in Teams or Google Classroom; students enter it once. |
| Homework types | All of: **a past paper**, **a built test** (Build a Test, same questions for the class), **topic practice** (teacher picks spec points), **each student's mistakes** (their own "got wrong" set). Teachers can set **different homework for different pupils** (whole class, a group, or one pupil). |
| Marking | **Self-marking** as now. **AI marking is off for homework** until the cost per class is known. For humanities, **teachers look over answers** (a teacher review screen). Later: students may use AI marking for STEM homework. |
| Pilot | **1 or 2 teachers, 1 subject** with a full question bank (for example GCSE Maths or A-level Biology). |
| Data protection | The school says it will provide its paperwork / requirements soon. Not received yet. |

## Suggested build order

1. **Classes and accounts.** Staff list, classes, join codes, class membership, and the student
   "share my Data Hub with my teacher" switch.
2. **Set a past paper or built test** for a class, group or pupil, with a due date. **Teacher
   results view:** who has done it, marks per question, class weak topics. Recommended to ship
   these two homework types first: everyone gets the same questions, so results compare.
3. **Topic practice** and **each student's mistakes** homework (different questions per pupil).
4. **Teacher review screen** for humanities: read typed or handwritten answers and set the mark.

## Design notes for whoever builds it

- **Keep `public.user_progress` owner-only.** Its RLS limits each account to its own row
  (`supabase/migrations/20261116180000_user_progress.sql`). Do not give teachers read access
  to it. Write homework results to separate tables, readable by the class's teacher, only
  when the student submits that homework.
- **Opt-in Data Hub sharing** should be a narrow, revocable grant (for example a
  security-definer RPC that checks an active share row), not a broad policy on progress.
- **Sessions belong to one subject** (`createSession` in `js/data/sessions.js`,
  `startQuestionSet` in `js/ui/student.js`). Homework that spans subjects needs one session per
  subject.
- **Reusable pieces:** Build a Test (`js/engine/test-builder.js`), test snapshots
  (`js/engine/test-snapshot.js`), Data Hub analytics (`js/engine/analytics.js`), study summary
  maths including spec points and lost marks (`js/engine/study-summary.js`), and the
  "Test me on what I got wrong" flow in `js/ui/views/hub.js`.
- **Self-marked scores** must be labelled as self-marked in every teacher view.
- **SQL tests:** follow `supabase/tests/*.sql` with synthetic identities, including two-teacher
  and two-student isolation. Note: `tools/flashcards/sql-tests.mjs` currently fails every test
  because `supabase/migrations/20261128191434_lockdown_import_staging.sql` alters tables that
  only exist in production. Fix that or skip that file locally.

## Related ideas discussed, not decided

- **Lock the answer once the mark scheme is opened.** Today, in tests the answer box stays
  editable beside the mark scheme and "Go back" hides it again (`js/ui/views/session.js`,
  `data-unreveal`); in Practice the answer box stays editable too (`js/ui/views/practice.js`).
  The AI marking beta marks the answer box, so a student can paste the scheme in. Proposed:
  opening the scheme freezes that answer and records when it was opened. Founders approved this for homework only;
  it fits naturally into the homework work.
- **Locking students into the tab.** Not possible from a website: browsers do not let a page
  block other tabs or apps. Feasible instead: hide the site's navigation during a test,
  fullscreen on start ([Fullscreen API](https://developer.mozilla.org/en-US/docs/Web/API/Fullscreen_API),
  not available for normal pages on iPhone), and log when a student leaves the page
  ([Page Visibility API](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API)).
  Real lockdown needs school-managed devices (for example [Safe Exam Browser](https://safeexambrowser.org/)).
- **Share-a-test link** (teacher posts a link, everyone gets the same questions): deferred to
  the teacher terminal. The link must carry question IDs, because the builder personalises
  each test to the student's history.

## Rollout risks to raise before a school-wide launch

- The current privacy policy is at `/privacy/` and agreements are recorded in `public.privacy_acceptances`. Founders must review teacher access, consent wording, school paperwork, retention and deletion before inviting real pupils. The ICO Children's Code covers
  services likely to be used by under-18s
  ([ICO](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/likely-to-be-accessed-by-children/)).
  If teachers see pupil data, the school will likely treat PurePastPapers as its processor,
  which needs a written contract under UK GDPR Article 28
  ([ICO](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/contracts-and-liabilities-between-controllers-and-processors-multi/what-needs-to-be-included-in-the-contract/);
  see also the [ICO edtech guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/the-children-s-code-and-education-technologies-edtech/)
  and [DfE guidance on procuring edtech](https://www.gov.uk/guidance/data-protection-in-schools/procuring-educational-technology-edtech)).
- **Sign-up email limits.** Email confirmation is required and goes through Resend SMTP.
  Supabase's default with custom SMTP is about 30 new users per hour, adjustable under
  Authentication > Rate Limits
  ([Supabase](https://supabase.com/docs/guides/deployment/going-into-prod)); Resend's free plan is
  100 emails a day ([Resend](https://resend.com/docs/knowledge-base/account-quotas-and-limits)).
  A class signing up in one lesson can stall.
- **Content gaps.** Check the school's exam boards per subject against
  `docs/BUILD-A-TEST-COVERAGE.md`. Several subjects have no questions; each bank covers one board.
- **AI marking coverage.** Verified school accounts and an explicit developer binding
  can access eligible A-level STEM and humanities marking. Class homework defaults
  to self-marking. The reserved class AI setting does not enable a provider.

## Owner's other context

- The owner and one friend use the private study summary (`/study-summary/`), with the
  friend on `ppp_study_private.owner_binding` and the owner on `extra_owner`. Do not remove
  either binding.
- Other students on the live site are paying clients. Changes that affect every student need
  the owner's explicit go-ahead before merging.

## Class data hub

`#/teacher/class/<id>/hub` (js/ui/views/class-hub.js, maths in js/engine/class-hub.js). Tabs: Overview,
Mistakes, Spec points, Questions, Pupils. Data comes from `teacher_class_hub(class)`
(supabase/migrations/20261202090000_class_data_hub.sql): submitted homework marks for current members
(teacher review marks replace self marks) and, only while a pupil shares their Data Hub with the class,
their revision marks in the class subject. No answer text is returned. The class average is the mean of
each pupil's score on their latest attempt at each question. `teacher_class_hub_summary` feeds the
classroom overview tile.

The AI summary of common mistakes is the `class-mistakes` Edge Function. It runs only when the teacher
presses the button, only while the class AI setting is on, and at most once every 10 minutes per class.
It reads typed homework answers on the lowest-scoring questions (never revision answers), labels pupils
P1, P2 and never sends names. It uses the same OpenAI key as AI marking (`PPP_AI_MARKING_OPENAI_API_KEY`)
and must be deployed by hand after merging, like the other functions.

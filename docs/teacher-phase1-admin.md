# Teacher classes: phase 1 operator notes

The migration installs an empty staff list and does not alter the existing progress or handwriting policies. The owner authorized the production migration after local tests. Real pupil use and launch still depend on the school privacy arrangements. Classes use 10-character codes; keep codes within the intended class, because anyone signed in who knows a code can join. A code is an invitation, not a verified school identity. Monitor membership and remove unexpected accounts. There is currently no code rotation or join rate limit.

Provision an existing authenticated user manually in a privileged SQL session. Resolve the account independently; do not put actual identifiers or addresses in source control or logs. Substitute the account UUID into the placeholder locally:

```sql
insert into ppp_teacher_private.staff (user_id)
values ('<teacher-user-uuid>'::uuid)
on conflict do nothing;
```

Alternatively, in psql, set the `teacher_email` variable privately in the local session and use the following statement. First run the select and verify that exactly one confirmed account is the intended teacher. Then run the insert in the same session. Do not record the email in the repository.

```sql
select id from auth.users
where lower(email) = lower(:'teacher_email') and email_confirmed_at is not null;

insert into ppp_teacher_private.staff (user_id)
select id from auth.users
where lower(email) = lower(:'teacher_email') and email_confirmed_at is not null
on conflict do nothing
returning user_id;
```

Since the schools migration (`20261203120000_schools.sql`), every teacher has a school and a role. A teacher approved through the sign-up page gets the school from their request automatically. A hand-added teacher has no school until you set one, and cannot be made SLT before that. Use the school id from `ppp_teacher_private.schools` (Reach Free School is `reach`):

```sql
update ppp_teacher_private.staff set school_id = 'reach' where user_id = '<teacher-user-uuid>'::uuid;
```

To add another school, give it a short lowercase id and its email domain:

```sql
insert into ppp_teacher_private.schools (id, name, domain) values ('<school-id>', '<School name>', '<domain>');
```

Only site owners make someone SLT (senior leadership), through `public.owner_set_staff_role(user_id, 'slt')`, and `'teacher'` changes them back. Removing a teacher's staff row also removes their SLT role.

## Adding a new school (since `20261214120000_school_onboarding.sql`)

Two pipelines, kept apart:

1. **School asks.** The landing page's **For schools → Get in touch** and the sign-up form's **Ask us to add your school** send an enquiry. It is stored in `site_feedback` with `page = 'school-enquiry'`, so the feedback email alerts fire.
2. **A site owner adds the school** on `#/teacher-requests` → **Schools** → name and staff email domain (`public.owner_add_school`). Personal email providers (Gmail, Outlook and so on) and a domain another school already uses are refused. The school then appears on the teacher sign-up form at once (`public.partner_schools`). No deploy or SQL is needed. A new school has no exam boards chosen, so every board is open until its SLT choose.
3. **The school's first senior leader** signs up with their school email and asks. Site owners get the bell, and the request has **Approve as senior leader**. Approve only this one person per school.
4. **From then on, the school runs itself.** New requests from that school ring its SLT's bell, not the site owners'. They are listed on `#/teacher-requests` under *Answered by the school's senior leaders*, where an owner can still step in if asked. SLT approve or decline on `#/teacher/school/progress?tab=staff`, and on the same tab use **Make SLT / Make teacher** (`public.slt_set_staff_role`) and **Remove access** (`public.slt_remove_teacher`). SLT can only act on staff at their own school, never on themselves and never on a site owner. Removal works like `owner_remove_teacher`: classes and homework are kept but closed.

Rollback: `docs/school-onboarding-rollback.md`.

SLT choose their school's exam boards (`#/teacher/school`) and see whole-school progress (`#/teacher/school/progress`): every pupil linked to the school who has agreed to the 3 December 2026 privacy policy, with homework and practice marks in every subject, grouped by department, by pupil and by spec point. Marks only, never answers. Site owners can open any school from the same page. Pupils who have not yet agreed are counted but not shown; they appear once they next sign in and agree. See `docs/slt-school-progress-rollback.md`.

Since the school isolation migration (`20261203130000_school_isolation.sql`), a teacher only works with classes at their own school, and a pupil belongs to the school of the first class they join. Joining a class at another school is refused. Site owners work across all schools. To move a pupil to another school, take them out of their old school's classes, then change their school:

```sql
delete from ppp_teacher_private.members m using ppp_teacher_private.classes c
  where m.class_id = c.id and m.student_id = '<pupil-user-uuid>'::uuid and c.school_id is distinct from '<new-school-id>';
update ppp_teacher_private.school_pupils set school_id = '<new-school-id>' where user_id = '<pupil-user-uuid>'::uuid;
```

Changing a teacher's `school_id` moves them too: they lose their old school's classes at once (the classes and pupils stay for the other teachers).

Revoke teacher access immediately by deleting its staff row (classes and membership persist for possible restoration; all teacher-class operations require current staff status):

```sql
delete from ppp_teacher_private.staff where user_id = '<teacher-user-uuid>'::uuid;
```

Account deletion cascades to owned classes, their memberships and groups. Pupil departure or teacher removal deletes the membership and its group links; joining again starts with sharing off. A pupil can separately revoke sharing without leaving. The summary contains counts of attempts, saved answers, papers and flashcard reviews, plus timestamped activity and bounded score totals. It does not provide answers, handwriting or raw progress. Existing progress remains owner-only. Counts represent stored activity, not verified performance.

The class AI flag defaults to false and is only a setting; this migration does not enable any marking provider or grant access to one. Classroom UI and any future homework implementation must enforce their own authorization and honour the flag. Scores shown in teacher views must clearly identify self-marked results.

Run `node tools/flashcards/sql-tests.mjs supabase/tests/teacher_phase1_isolation.sql` only against a disposable local PostgreSQL instance; the runner creates and drops a database. The local runner supplies synthetic staging relations needed by the existing staging-lockdown migration. Never run the tests against production. Tests use fabricated accounts and roll back.

The activity projection counts timestamped question attempts and saved answers over all time and the past seven days; per-subject scores aggregate valid attempts and identify self-marked and AI-marked provenance separately. Legacy marks without a provenance field are treated as self-marked, matching the app. Counts and marks are not independently verified, and sums may include repeat attempts. Subject breakdowns only include the catalogue allowlist in the migration; update it from data/subjects.json when the catalogue changes. Spec-point attribution requires question-bank metadata and is not inferred from student-supplied text.

For a reviewed rollback, first remove any later features that depend on these objects. Run the following in a transaction in a privileged SQL session. This destroys all phase 1 class, group, membership and sharing records; export any required data under an approved retention process first. It leaves the schema itself and all existing progress untouched:

```sql
begin;
drop function public.teacher_student_summary(uuid,uuid);
drop function public.teacher_set_ai(uuid,boolean);
drop function public.teacher_delete_group(uuid);
drop function public.teacher_set_group_member(uuid,uuid,boolean);
drop function public.teacher_create_group(uuid,text);
drop function public.teacher_leave_class(uuid);
drop function public.teacher_remove_member(uuid,uuid);
drop function public.teacher_class(uuid);
drop function public.teacher_set_sharing(uuid,boolean);
drop function public.teacher_my_classes();
drop function public.teacher_join_class(text);
drop function public.teacher_classes();
drop function public.teacher_create_class(text);
drop function public.teacher_status();
drop function ppp_teacher_private.is_teacher(uuid);
drop table ppp_teacher_private.group_members;
drop table ppp_teacher_private.groups;
drop table ppp_teacher_private.members;
drop table ppp_teacher_private.classes;
drop table ppp_teacher_private.staff;
commit;
```

## Joining a class (pupil join page)

`#/join/<code>` works signed out. It shows the class, teacher and subject (`class_join_preview`) and exactly what the teacher can see, and lets the pupil choose Data Hub sharing before joining. Pupils without an account sign up on that page through the `class-signup` Edge Function, which makes an already-confirmed account (no confirmation email) only for a live class code with joining switched on. Limits: 60 class-link accounts per class per day, 150 per network per hour (`class_signup_check`). Deploy with `supabase functions deploy class-signup` after the migration (`verify_jwt = false` is set in config.toml because pupils are signed out). Optional secret `CLASS_SIGNUP_SALT` salts the network hash; without it the service key is used. Emails from this route are not verified, so a mistyped email cannot reset its password.

# SLT whole-school progress rollback

This change lets a school's senior leaders (SLT) see revision marks for every pupil at their school, in every subject, on `#/teacher/school/progress`.

- **Privacy policy** (`privacy/index.html`, version 3 December 2026): new "Your school" section. `PRIVACY_POLICY_VERSION` in `js/config/privacy.config.js` is `2026-12-03`, so everyone is asked to agree again; `PRIVACY_WHATS_CHANGED` is the one line returning users see in the popup.
- **Database** (`supabase/migrations/20261204150000_slt_school_progress.sql`):
  - `public.slt_school_summary(p_school)` and `public.slt_school_subject(p_subject, p_school)`: SLT of that school, or site owners, only. Marks only, never answer text.
  - Only pupils linked to the school (`school_pupils`) who agreed to policy `2026-12-03` or later are included. Homework from the school's classes, and practice from the pupil's own Data Hub in every subject (the class "Share my Data Hub" switch is about class teachers, not SLT).
  - Trigger `member_left_school`: a pupil who leaves their last class at a school is unlinked from it. Links made by a site owner (`joined_via = 'admin'`) or by email stay. When applied, pupils who had already left every class at their school were unlinked once.
- **Browser**: `js/ui/views/school-progress.js`, `js/engine/school-progress.js`, links from the teacher home and the Exam boards page, and a line about SLT on the join-class "what your teacher sees" panel.

To stop SLT seeing anything, run this on the project after checking its migration history. It deletes no pupil data:

```sql
begin;
drop function if exists public.slt_school_summary(text);
drop function if exists public.slt_school_subject(text, text);
drop function if exists ppp_teacher_private.school_records(text, text);
drop function if exists ppp_teacher_private.slt_school_for_call(text);
drop function if exists ppp_teacher_private.school_consented(uuid);
commit;
```

The page then says it could not load. To also stop unlinking pupils when they leave a class:

```sql
begin;
drop trigger if exists member_left_school on ppp_teacher_private.members;
drop function if exists ppp_teacher_private.member_left_school();
commit;
```

Unlinked pupils are not put back by this. A pupil is linked again the next time they join a class at a school. To relink everyone still in a school's class now:

```sql
insert into ppp_teacher_private.school_pupils(user_id, school_id, joined_via)
select distinct on (m.student_id) m.student_id, c.school_id, 'class'
from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
where c.school_id is not null
  and not exists (select 1 from ppp_teacher_private.staff s where s.user_id = m.student_id)
order by m.student_id, m.joined_at
on conflict do nothing;
```

If SLT access is removed, the privacy policy must be changed back too (it tells pupils SLT can see their marks). Publishing a corrected policy needs a new version date, so everyone agrees again. Do not set the version back to `2026-11-30`: people who agreed to the 3 December wording would not be asked about the change.

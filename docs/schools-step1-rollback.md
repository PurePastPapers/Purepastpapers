# Schools step 1 rollback

Step 1 (`supabase/migrations/20261203120000_schools.sql`) only adds structure: the schools table (renamed from `partner_schools`), each teacher's school and role, each class's school, and the `school_pupils` list. No existing check uses them yet, so undoing it changes nothing teachers or pupils see.

Before rolling back, check that no later schools migration depends on these columns. This SQL permanently removes SLT roles, school links for staff and classes, and the school pupil list. Take an approved backup first if they must be kept. Run only after checking the target project and migration history. Do not run it on a live project as part of local testing.

```sql
begin;
drop function if exists public.owner_set_staff_role(uuid, text);
drop function if exists ppp_teacher_private.my_school();
drop function if exists ppp_teacher_private.is_slt();
drop trigger if exists member_school on ppp_teacher_private.members;
drop function if exists ppp_teacher_private.member_school();
drop table if exists ppp_teacher_private.school_pupils;
drop trigger if exists class_school_from_teacher on ppp_teacher_private.classes;
drop function if exists ppp_teacher_private.class_school_from_teacher();
alter table ppp_teacher_private.classes drop column if exists school_id;
drop trigger if exists staff_school_from_request on ppp_teacher_private.staff;
drop function if exists ppp_teacher_private.staff_school_from_request();
alter table ppp_teacher_private.staff drop constraint if exists staff_slt_has_school,
  drop column if exists role, drop column if exists school_id;
alter table ppp_teacher_private.schools rename to partner_schools;
commit;
```

After the rename back, re-run the original definitions of `ppp_teacher_private.application_json`, `public.teacher_apply` (from `20261202100000_teacher_signup.sql`) and `public.owner_teachers` (from `20261202190000_remove_teacher_access.sql`). Until then they still name `schools` and fail. Coordinate the migration history with the deployment system before applying the step again.

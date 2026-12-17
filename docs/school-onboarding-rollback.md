# School onboarding rollback

`supabase/migrations/20261214120000_school_onboarding.sql` added:

- `public.partner_schools()`: the school list for the teacher sign-up form (anyone can call it).
- `public.owner_add_school(name, domain)`: site owners add a school.
- `public.slt_set_staff_role(user, role)` and `public.slt_remove_teacher(user, note)`: senior leaders manage staff at their own school.
- `ppp_teacher_private.school_has_slt` and `ppp_teacher_private.slt_staff_target`: private helpers.
- Replaced `public.teacher_apply` (site owners are only notified when the school has no SLT) and `public.owner_teacher_requests` (adds `user_id` and `school_has_slt`).

To stop SLT managing staff and site owners adding schools in the app, run this in a privileged SQL session after checking the migration history. It deletes no data. Schools already added stay, and the sign-up form falls back to Reach only:

```sql
begin;
drop function if exists public.slt_set_staff_role(uuid, text);
drop function if exists public.slt_remove_teacher(uuid, text);
drop function if exists ppp_teacher_private.slt_staff_target(uuid);
drop function if exists public.owner_add_school(text, text);
drop function if exists public.partner_schools();
commit;
```

To notify site owners about every request again, re-run the `teacher_apply` definition from `20261203120000_schools.sql` (section 6). `owner_teacher_requests` can stay as it is: the extra fields are harmless. Leave `school_has_slt` in place while either replacement exists, because both call it.

Teachers removed by SLT are logged in `ppp_teacher_private.removals` (`removed_by` is the senior leader). To restore one, a site owner approves them again or re-adds their `staff` row.

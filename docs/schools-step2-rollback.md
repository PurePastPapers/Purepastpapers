# Schools step 2 rollback

Step 2 (`supabase/migrations/20261203130000_school_isolation.sql`) adds the same-school rule. It stores no new data, so rolling back only removes the checks: teachers could again work with classes at another school if they are added to one, and pupils could join classes at more than one school.

Run only after checking the target project and migration history. Do not run it on a live project as part of local testing. The statements restore the step 1 and earlier definitions:

```sql
begin;
create or replace function ppp_teacher_private.is_teacher(p_class uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (
    select 1 from ppp_teacher_private.class_teachers t join ppp_teacher_private.staff s on s.user_id = t.teacher_id
    where t.class_id = p_class and t.teacher_id = auth.uid())
$$;
commit;
```

Then re-run, from their original migrations:

- `ppp_teacher_private.member_school` from `20261203120000_schools.sql`
- `public.teacher_add_teacher`, `public.teacher_answer_invite` and `public.teacher_invites` from `20261202100000_shared_classes.sql`

Finally, `drop function ppp_teacher_private.same_school(uuid);` once nothing calls it. Coordinate the migration history with the deployment system before applying the step again.

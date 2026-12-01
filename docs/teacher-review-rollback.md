# Teacher review rollback

Phase 4 is additive. Disable the phase 4 route and adapter first, so clients stop calling these RPCs. Fixed and personalised homework can then continue using their self marks. The following SQL removes teacher reviews and feedback permanently; take an approved backup first if they must be retained. Run only after verifying the target project and migration history. Do not run it on a live project as part of local testing.

```sql
begin;
drop function if exists public.teacher_homework_review_grades(uuid);
drop function if exists public.student_homework_reviews(uuid);
drop function if exists public.teacher_save_homework_review(uuid, uuid, text, integer, text);
drop function if exists public.teacher_review_homework(uuid, uuid);
drop table if exists ppp_homework_private.personalised_review;
drop table if exists ppp_homework_private.review;
commit;
```

This does not remove homework submissions or change owner-only personal progress. Coordinate the migration history with the deployment system before attempting to apply the phase again.

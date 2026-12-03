# Schools step 3 rollback

Step 3 (`supabase/migrations/20261203140000_school_courses.sql`) adds the course map, each school's exam board choices, and the functions behind the Exam boards page (`#/teacher/school`). Nothing outside that page reads them yet.

Rolling back permanently deletes every school's exam board choices. Take an approved backup first if they must be kept. Remove the page route from `js/main.js` first so browsers stop calling the functions. Run only after checking the target project and migration history. Do not run it on a live project as part of local testing.

```sql
begin;
drop function if exists public.slt_set_course(text, text[], text);
drop function if exists public.school_courses(text);
drop function if exists public.my_school();
drop function if exists ppp_teacher_private.school_for_call(text);
drop function if exists ppp_teacher_private.account_school();
drop table if exists ppp_teacher_private.school_courses;
drop table if exists ppp_teacher_private.course_subjects;
commit;
```

Coordinate the migration history with the deployment system before applying the step again.

## Adding a subject later

When a subject is added to `data/subjects.json`, `tests/school-courses.test.mjs` fails until the database's course map is updated. Generate a new migration and apply it like any other:

```bash
node tools/schools/course-subjects.mjs > supabase/migrations/<timestamp>_course_subjects_sync.sql
```

# Schools step 4 rollback

Step 4 makes exam board choices take effect.

- **Database** (`supabase/migrations/20261203150000_school_boards_enforced.sql`): a trigger refuses a class subject its school has not ticked. It stores no data.
- **Browser** (`js/data/school-boards.js` and its callers in `js/ui/enrol.js`, `js/ui/views/subjects.js`, `js/ui/views/subject.js` and `js/ui/views/teacher-terminal.js`): pupils only add ticked boards, are asked to switch an off-board subject, and the class subject pickers only list ticked boards.

To stop classes being checked, run this on the project after checking its migration history. It changes no classes and loses no data:

```sql
begin;
drop trigger if exists class_subject_follows_school_boards on ppp_teacher_private.classes;
drop function if exists ppp_teacher_private.class_follows_school_boards();
drop function if exists ppp_teacher_private.board_allowed(text, text);
commit;
```

The browser side can stay: with no choices returned it allows everything. To remove it, revert the step 4 commit. Clearing a school's choices on the Exam boards page also opens every course again without any rollback.

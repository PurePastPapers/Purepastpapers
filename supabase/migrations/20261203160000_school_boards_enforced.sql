-- Schools step 4 (founders approved 2026-12-03): classes follow their school's exam boards.
--
-- A class's subject must be one its school allows for that course (school_courses, step 3).
-- A course the school has not set is open, and a subject that is in no course
-- (course_subjects) is open too. Checked by a trigger on classes, so creating a class and
-- changing its subject are both covered whatever function does it. Existing classes are
-- left as they are: the check runs only when a class is made or its subject or school changes.
-- Pupils' subject lists follow the same rule in the browser (js/data/school-boards.js); a
-- pupil's own progress is theirs, so the database does not refuse their enrolments.
-- Rollback: docs/schools-step4-rollback.md.

create function ppp_teacher_private.board_allowed(p_school text, p_subject text) returns boolean
language sql stable security definer set search_path = '' as $$
  select p_school is null or p_subject is null
    or exists (select 1 from ppp_teacher_private.school_courses where school_id = p_school and subject_id = p_subject)
    or not exists (
      select 1 from ppp_teacher_private.course_subjects mine
      join ppp_teacher_private.course_subjects other on other.course = mine.course
      join ppp_teacher_private.school_courses sc on sc.subject_id = other.subject_id and sc.school_id = p_school
      where mine.subject_id = p_subject)
$$;
revoke all on function ppp_teacher_private.board_allowed(text, text) from public, anon, authenticated;

create function ppp_teacher_private.class_follows_school_boards() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'UPDATE' and new.subject_id is not distinct from old.subject_id and new.school_id is not distinct from old.school_id then
    return new; end if;
  if not ppp_teacher_private.board_allowed(new.school_id, new.subject_id) then
    raise sqlstate 'PT409' using message = 'Your school uses a different exam board for this course. Ask your senior leaders, or choose the board they picked.'; end if;
  return new;
end $$;
revoke all on function ppp_teacher_private.class_follows_school_boards() from public, anon, authenticated;

-- Triggers of the same kind run in name order: class_school_from_teacher (step 1) fills in the
-- school first, then this one checks the subject against it.
create trigger class_subject_follows_school_boards before insert or update of subject_id, school_id on ppp_teacher_private.classes
  for each row execute function ppp_teacher_private.class_follows_school_boards();

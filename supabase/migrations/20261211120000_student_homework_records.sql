-- The pupil's own Data Hub counts teacher-set homework once it has a mark.
-- Returns only the caller's own submitted homework (fixed and personalised), marks only:
-- the pupil's mark, or the teacher's mark where the teacher has reviewed the answer
-- (this is also how AI-marked homework reaches the pupil, after the teacher's check).
-- Homework from classes the pupil has since left still counts: it is their own work.
create function public.student_homework_records() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object(
    'homework_id', x.homework_id, 'homework_title', x.title, 'personalised', x.personalised,
    'subject_id', x.subject_id, 'question_id', x.question_id,
    'marks_awarded', least(x.mark, x.max_marks), 'max_marks', x.max_marks,
    'timestamp', x.submitted_at, 'marked_by', x.marked_by, 'feedback', x.feedback)
    order by x.submitted_at), '[]'::jsonb)
  from (
    select r.homework_id, h.title, false as personalised, h.snapshot->>'subjectId' as subject_id, a.question_id,
      coalesce(v.mark, a.mark) as mark, (p.part->>'maxMarks')::integer as max_marks, r.submitted_at,
      case when v.mark is not null then 'teacher' else 'self' end as marked_by, nullif(v.feedback, '') as feedback
    from ppp_homework_private.recipient r
    join ppp_homework_private.homework h on h.id = r.homework_id
    cross join lateral ppp_homework_private.parts(h.snapshot) as p(part)
    join ppp_homework_private.answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
    left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
    where r.student_id = auth.uid() and r.submitted_at is not null
      and coalesce(v.mark, a.mark) is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
      and (p.part->>'maxMarks') ~ '^[0-9]{1,4}$' and (p.part->>'maxMarks')::integer >= 1
    union all
    select r.homework_id, h.title, true, h.subject_id, a.question_id,
      coalesce(v.mark, a.mark), (p.part->>'maxMarks')::integer, r.submitted_at,
      case when v.mark is not null then 'teacher' else 'self' end, nullif(v.feedback, '')
    from ppp_homework_private.personalised_recipient r
    join ppp_homework_private.personalised h on h.id = r.homework_id
    cross join lateral ppp_homework_private.parts(r.snapshot) as p(part)
    join ppp_homework_private.personalised_answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
    left join ppp_homework_private.personalised_review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
    where r.student_id = auth.uid() and r.submitted_at is not null and r.snapshot is not null
      and coalesce(v.mark, a.mark) is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
      and (p.part->>'maxMarks') ~ '^[0-9]{1,4}$' and (p.part->>'maxMarks')::integer >= 1
  ) x
  where x.mark >= 0
$$;
revoke all on function public.student_homework_records() from public, anon;
grant execute on function public.student_homework_records() to authenticated;

-- Whole-class data hub. Read-only views over marks the class teacher may already see:
-- submitted homework marks (with any teacher review) for every current member, and
-- revision marks from a pupil's own Data Hub only while that pupil shares it with the class.
-- No answer text is returned here; the AI mistakes summary reads answers server-side only.

create table ppp_teacher_private.class_ai_summary (
  class_id uuid primary key references ppp_teacher_private.classes(id) on delete cascade,
  summary jsonb not null,
  answers integer not null check (answers >= 0),
  created_at timestamptz not null default now()
);
alter table ppp_teacher_private.class_ai_summary enable row level security;
revoke all on ppp_teacher_private.class_ai_summary from public, anon, authenticated;

-- A class's subject. Uses classes.subject_id once classroom settings add it, otherwise the
-- subject most of the class's homework is set in.
create function ppp_teacher_private.class_subject(p_class uuid) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce(
    (select nullif(to_jsonb(c)->>'subject_id', '') from ppp_teacher_private.classes c where c.id = p_class),
    (select s.subject_id from (
       select h.snapshot->>'subjectId' as subject_id, h.created_at from ppp_homework_private.homework h where h.class_id = p_class
       union all
       select p.subject_id, p.created_at from ppp_homework_private.personalised p where p.class_id = p_class) s
     where s.subject_id is not null
     group by s.subject_id order by count(*) desc, max(s.created_at) desc limit 1))
$$;

-- Every mark the class teacher may see, one row per answer.
create function ppp_teacher_private.class_hub_records(p_class uuid) returns table (
  student_id uuid, question_id text, marks_awarded integer, max_marks integer, answered_at timestamptz,
  source text, marked_by text, homework_id uuid, feedback text, typed_answer text)
language sql stable security definer set search_path = '' as $$
  -- Fixed homework (past paper or built test), submitted only.
  select r.student_id, a.question_id, coalesce(v.mark, a.mark), (p.part->>'maxMarks')::integer,
    r.submitted_at, 'homework', case when v.mark is not null then 'teacher' else 'self' end,
    r.homework_id, nullif(v.feedback, ''), a.typed_answer
  from ppp_homework_private.homework h
  join ppp_homework_private.recipient r on r.homework_id = h.id and r.submitted_at is not null
  join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
  cross join lateral ppp_homework_private.parts(h.snapshot) as p(part)
  join ppp_homework_private.answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
  left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
  where h.class_id = p_class and a.mark is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
  union all
  -- Personalised homework (topic practice or each pupil's mistakes), submitted only.
  select r.student_id, a.question_id, coalesce(v.mark, a.mark), (p.part->>'maxMarks')::integer,
    r.submitted_at, 'homework', case when v.mark is not null then 'teacher' else 'self' end,
    r.homework_id, nullif(v.feedback, ''), a.typed_answer
  from ppp_homework_private.personalised h
  join ppp_homework_private.personalised_recipient r on r.homework_id = h.id and r.submitted_at is not null and r.snapshot is not null
  join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
  cross join lateral ppp_homework_private.parts(r.snapshot) as p(part)
  join ppp_homework_private.personalised_answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
  left join ppp_homework_private.personalised_review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
  where h.class_id = p_class and a.mark is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
  union all
  -- Revision in the pupil's own Data Hub, only while they share it, and only in the class subject.
  -- Marks only: answer text from personal progress is never returned or summarised.
  select m.student_id, e.entry->>'question_id', (e.entry->>'marks_awarded')::integer, (e.entry->>'max_marks')::integer,
    coalesce(ppp_study_private.study_time(e.entry->>'timestamp'), ppp_study_private.study_time(e.entry->>'answered_at')),
    'practice', case when e.entry->>'marked_by' = 'ai-suggested' then 'ai' else 'self' end, null, null, null
  from ppp_teacher_private.members m
  join public.user_progress u on u.user_id = m.student_id
  cross join lateral ppp_study_private.items(u.progress->'question_attempts') as e(entry)
  where m.class_id = p_class and m.sharing
    and e.entry->>'subject_id' = ppp_teacher_private.class_subject(p_class)
    and e.entry->>'question_id' ~ '^[A-Za-z0-9_.-]{1,160}$'
    and jsonb_typeof(e.entry->'marks_awarded') = 'number' and jsonb_typeof(e.entry->'max_marks') = 'number'
    and (e.entry->>'marks_awarded') ~ '^\d{1,4}$' and (e.entry->>'max_marks') ~ '^\d{1,4}$'
    and (e.entry->>'max_marks')::integer between 1 and 1000
    and (e.entry->>'marks_awarded')::integer <= (e.entry->>'max_marks')::integer
$$;

create function public.teacher_class_hub(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not coalesce(ppp_teacher_private.is_teacher(p_class_id), false) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
  select * into c from ppp_teacher_private.classes where id = p_class_id;
  return jsonb_build_object(
    'class_id', c.id, 'name', c.name, 'subject_id', ppp_teacher_private.class_subject(c.id), 'ai_enabled', c.ai_enabled,
    'pupils', coalesce((select jsonb_agg(jsonb_build_object('student_id', m.student_id,
        'display_name', coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'), 100), ''), nullif(left(btrim(u.raw_user_meta_data->>'name'), 100), ''), 'Student'),
        'sharing', m.sharing) order by m.joined_at, m.student_id)
      from ppp_teacher_private.members m join auth.users u on u.id = m.student_id where m.class_id = c.id), '[]'::jsonb),
    'records', coalesce((select jsonb_agg(jsonb_build_object('student_id', r.student_id, 'question_id', r.question_id,
        'marks_awarded', r.marks_awarded, 'max_marks', r.max_marks, 'timestamp', r.answered_at, 'source', r.source,
        'marked_by', r.marked_by, 'homework_id', r.homework_id, 'feedback', r.feedback))
      from ppp_teacher_private.class_hub_records(c.id) r), '[]'::jsonb),
    'ai_summary', (select s.summary || jsonb_build_object('answers', s.answers, 'updated_at', s.created_at)
      from ppp_teacher_private.class_ai_summary s where s.class_id = c.id and c.ai_enabled));
end $$;

-- Small figures for the classroom overview tile: the class average (mean of each pupil's
-- score on their latest attempt at every question) and the weakest homework spec point.
create function public.teacher_class_hub_summary(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_average numeric; v_weakest text;
begin
  if not coalesce(ppp_teacher_private.is_teacher(p_class_id), false) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
  with latest as (
    select distinct on (r.student_id, r.question_id) r.*
    from ppp_teacher_private.class_hub_records(p_class_id) r
    order by r.student_id, r.question_id, r.answered_at desc nulls last
  ), pupils as (
    select sum(marks_awarded)::numeric / nullif(sum(max_marks), 0) * 100 as pct from latest group by student_id
  )
  select round(avg(pct), 1) into v_average from pupils;
  -- Spec point labels are frozen into homework snapshots; practice has none, so the weakest
  -- point is judged on homework only. Needs at least two pupils.
  with labelled as (
    select a.student_id, sp->>'label' as label, coalesce(v.mark, a.mark) as mark, (p.part->>'maxMarks')::integer as max_marks
    from ppp_homework_private.homework h
    join ppp_homework_private.recipient r on r.homework_id = h.id and r.submitted_at is not null
    join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
    cross join lateral ppp_homework_private.parts(h.snapshot) as p(part)
    cross join lateral jsonb_array_elements(case when jsonb_typeof(p.part->'specPoints') = 'array' then p.part->'specPoints' else '[]'::jsonb end) as sp
    join ppp_homework_private.answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
    left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
    where h.class_id = p_class_id and a.mark is not null and jsonb_typeof(p.part->'maxMarks') = 'number' and jsonb_typeof(sp->'label') = 'string'
  ), per_pupil as (
    select label, student_id, sum(mark)::numeric / nullif(sum(max_marks), 0) as pct from labelled group by label, student_id
  )
  select label into v_weakest from per_pupil group by label having count(*) >= 2 order by avg(pct), label limit 1;
  return jsonb_build_object('average_pct', v_average, 'weakest', v_weakest);
end $$;

-- The AI mistakes summary. The Edge Function calls these with the teacher's own token:
-- the first hands it the lowest-scoring typed homework answers (never personal revision
-- answers, never pupil names), the second stores the validated summary. Both require the
-- class AI setting to be on, and a new summary at most every 10 minutes per class.
create function public.teacher_class_mistake_answers(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(ppp_teacher_private.is_teacher(p_class_id), false) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
  if not (select ai_enabled from ppp_teacher_private.classes where id = p_class_id) then raise sqlstate 'PT403' using message = 'AI marking is off for this class'; end if;
  if exists (select 1 from ppp_teacher_private.class_ai_summary where class_id = p_class_id and created_at > now() - interval '10 minutes') then
    raise sqlstate 'PT429' using message = 'A summary was made in the last 10 minutes'; end if;
  return (with homework as (
      select r.*, dense_rank() over (order by r.student_id) as pupil
      from ppp_teacher_private.class_hub_records(p_class_id) r
      where r.source = 'homework' and r.typed_answer is not null and length(btrim(r.typed_answer)) >= 3
    ), questions as (
      select question_id, avg(marks_awarded::numeric / max_marks) as score
      from homework group by question_id having count(*) >= 2 and avg(marks_awarded::numeric / max_marks) < 0.7
      order by 2 limit 12
    ), picked as (
      select h.*, row_number() over (partition by h.question_id order by h.marks_awarded::numeric / h.max_marks, h.pupil) as n
      from homework h join questions q using (question_id)
    )
    select coalesce(jsonb_agg(jsonb_build_object('question_id', question_id, 'pupil', 'P' || pupil,
      'mark', marks_awarded, 'max_marks', max_marks, 'answer', left(typed_answer, 1500)) order by question_id, n), '[]'::jsonb)
    from picked where n <= 8);
end $$;

create function public.teacher_save_class_mistakes(p_class_id uuid, p_summary jsonb, p_answers integer) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
begin
  if not coalesce(ppp_teacher_private.is_teacher(p_class_id), false) then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
  if not (select ai_enabled from ppp_teacher_private.classes where id = p_class_id) then raise sqlstate 'PT403' using message = 'AI marking is off for this class'; end if;
  if jsonb_typeof(p_summary->'points') is distinct from 'array' or jsonb_array_length(p_summary->'points') > 6
     or octet_length(p_summary::text) > 12000 or p_answers is null or p_answers not between 0 and 1000 then
    raise sqlstate 'PT400' using message = 'Invalid summary'; end if;
  insert into ppp_teacher_private.class_ai_summary(class_id, summary, answers) values (p_class_id, jsonb_build_object('points', p_summary->'points'), p_answers)
  on conflict (class_id) do update set summary = excluded.summary, answers = excluded.answers, created_at = now();
  return jsonb_build_object('saved', true);
end $$;

revoke all on function ppp_teacher_private.class_subject(uuid), ppp_teacher_private.class_hub_records(uuid) from public, anon, authenticated;
revoke all on function public.teacher_class_hub(uuid), public.teacher_class_hub_summary(uuid),
  public.teacher_class_mistake_answers(uuid), public.teacher_save_class_mistakes(uuid, jsonb, integer) from public, anon;
-- The AI functions are called by the Edge Function with the teacher's own token, so the same
-- class checks apply. A teacher calling them directly sees only answers they can already
-- review, and can only change the summary of their own class.
grant execute on function public.teacher_class_hub(uuid), public.teacher_class_hub_summary(uuid),
  public.teacher_class_mistake_answers(uuid), public.teacher_save_class_mistakes(uuid, jsonb, integer) to authenticated;

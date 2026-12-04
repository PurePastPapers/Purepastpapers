-- Whole-school progress for senior leaders (SLT).
--
-- A school's SLT (and site owners) can see revision marks for every pupil linked to the
-- school, in every subject, so they can see how the school is doing on each spec point.
--
-- Limits, all enforced here and not in the browser:
--  * Only pupils linked to the school (school_pupils) who have agreed to privacy policy version
--    2026-12-03 or later, which tells them their school's senior leaders see this. Pupils who
--    have not agreed yet are counted but never named or included.
--  * Marks only. Typed answers, handwriting and teacher feedback are never returned.
--  * Homework marks come from classes at the school. Practice marks come from the pupil's own
--    Data Hub in every subject (the per-class "Share my Data Hub" switch is about class
--    teachers; the 2026-12-03 policy tells pupils SLT see practice marks in every subject).
--  * SLT see their own school only. Site owners may name any school.
--  * A pupil is unlinked from a school when they leave their last class there.

-- 1. Who has agreed to the policy that describes this.
create function ppp_teacher_private.school_consented(p_user uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.privacy_acceptances a
                 where a.user_id = p_user and a.policy_version >= '2026-12-03')
$$;

-- 2. The school a whole-school call is about. SLT get their own school; site owners may name
-- any school. Everyone else, and SLT naming another school, is refused.
create function ppp_teacher_private.slt_school_for_call(p_school text) returns text
language plpgsql stable security definer set search_path = '' as $$
declare v_school text;
begin
  if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
  v_school := ppp_teacher_private.school_for_call(p_school);
  if v_school is null or not (ppp_teacher_private.is_admin() or exists (select 1 from ppp_teacher_private.staff s
       where s.user_id = auth.uid() and s.role = 'slt' and s.school_id = v_school)) then
    raise sqlstate 'PT403' using message = 'Only your school’s senior leaders can see whole-school progress'; end if;
  return v_school;
end $$;

-- 3. Every mark SLT may see, one row per answer. Marks only.
create function ppp_teacher_private.school_records(p_school text, p_subject text default null) returns table (
  student_id uuid, subject_id text, question_id text, marks_awarded integer, max_marks integer,
  answered_at timestamptz, source text, marked_by text)
language sql stable security definer set search_path = '' as $$
  with pupils as (
    select sp.user_id from ppp_teacher_private.school_pupils sp
    where sp.school_id = p_school and ppp_teacher_private.school_consented(sp.user_id)
  )
  -- Fixed homework set to classes at the school, submitted only.
  select r.student_id, h.snapshot->>'subjectId', a.question_id, coalesce(v.mark, a.mark), (p.part->>'maxMarks')::integer,
    r.submitted_at, 'homework', case when v.mark is not null then 'teacher' else 'self' end
  from ppp_homework_private.homework h
  join ppp_teacher_private.classes c on c.id = h.class_id and c.school_id = p_school
  join ppp_homework_private.recipient r on r.homework_id = h.id and r.submitted_at is not null
  join pupils on pupils.user_id = r.student_id
  join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
  cross join lateral ppp_homework_private.parts(h.snapshot) as p(part)
  join ppp_homework_private.answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
  left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
  where a.mark is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
    and (p_subject is null or h.snapshot->>'subjectId' = p_subject)
  union all
  -- Personalised homework at the school, submitted only.
  select r.student_id, h.subject_id, a.question_id, coalesce(v.mark, a.mark), (p.part->>'maxMarks')::integer,
    r.submitted_at, 'homework', case when v.mark is not null then 'teacher' else 'self' end
  from ppp_homework_private.personalised h
  join ppp_teacher_private.classes c on c.id = h.class_id and c.school_id = p_school
  join ppp_homework_private.personalised_recipient r on r.homework_id = h.id and r.submitted_at is not null and r.snapshot is not null
  join pupils on pupils.user_id = r.student_id
  join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
  cross join lateral ppp_homework_private.parts(r.snapshot) as p(part)
  join ppp_homework_private.personalised_answer a on a.homework_id = r.homework_id and a.student_id = r.student_id and a.question_id = p.part->>'id'
  left join ppp_homework_private.personalised_review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
  where a.mark is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
    and (p_subject is null or h.subject_id = p_subject)
  union all
  -- Practice from the pupil's own Data Hub, in every subject. Marks only: the answer is never read.
  select pupils.user_id, e.entry->>'subject_id', e.entry->>'question_id', (e.entry->>'marks_awarded')::integer, (e.entry->>'max_marks')::integer,
    coalesce(ppp_study_private.study_time(e.entry->>'timestamp'), ppp_study_private.study_time(e.entry->>'answered_at')),
    'practice', case when e.entry->>'marked_by' = 'ai-suggested' then 'ai' else 'self' end
  from pupils
  join public.user_progress u on u.user_id = pupils.user_id
  cross join lateral ppp_study_private.items(u.progress->'question_attempts') as e(entry)
  where (p_subject is null or e.entry->>'subject_id' = p_subject)
    and e.entry->>'subject_id' ~ '^[A-Za-z0-9_.-]{1,200}$'
    and e.entry->>'question_id' ~ '^[A-Za-z0-9_.-]{1,160}$'
    and jsonb_typeof(e.entry->'marks_awarded') = 'number' and jsonb_typeof(e.entry->'max_marks') = 'number'
    and (e.entry->>'marks_awarded') ~ '^\d{1,4}$' and (e.entry->>'max_marks') ~ '^\d{1,4}$'
    and (e.entry->>'max_marks')::integer between 1 and 1000
    and (e.entry->>'marks_awarded')::integer <= (e.entry->>'max_marks')::integer
$$;

-- 4. The school at a glance. Per included pupil and subject: marks on their latest attempt at
-- each question, how many answers in total, when they last answered and how many in the last
-- 7 days. Also the school's classes, so results can be split by class and teacher.
create function public.slt_school_summary(p_school text default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_school_for_call(p_school); v_rows jsonb;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  with recs as materialized (
    select * from ppp_teacher_private.school_records(v_school)
  ), latest as (
    select distinct on (r.student_id, r.subject_id, r.question_id) r.*
    from recs r order by r.student_id, r.subject_id, r.question_id, r.answered_at desc nulls last
  ), totals as (
    select student_id, subject_id, count(*) as questions, sum(marks_awarded) as marks, sum(max_marks) as max
    from latest group by student_id, subject_id
  ), counts as (
    select student_id, subject_id, count(*) as answers, max(answered_at) as last_at,
      count(*) filter (where answered_at > now() - interval '7 days') as week,
      count(*) filter (where source = 'homework') as homework
    from recs group by student_id, subject_id
  )
  select coalesce(jsonb_agg(jsonb_build_object('student_id', t.student_id, 'subject_id', t.subject_id,
      'questions', t.questions, 'marks', t.marks, 'max', t.max, 'answers', c.answers, 'homework', c.homework,
      'last_at', c.last_at, 'week', c.week) order by t.subject_id, t.student_id), '[]'::jsonb)
  into v_rows
  from totals t join counts c on c.student_id = t.student_id and c.subject_id = t.subject_id;

  return jsonb_build_object(
    'school_id', v_school,
    'school', (select name from ppp_teacher_private.schools where id = v_school),
    'linked', (select count(*) from ppp_teacher_private.school_pupils where school_id = v_school),
    'waiting', (select count(*) from ppp_teacher_private.school_pupils sp
                where sp.school_id = v_school and not ppp_teacher_private.school_consented(sp.user_id)),
    'pupils', coalesce((select jsonb_agg(jsonb_build_object('student_id', sp.user_id,
        'display_name', ppp_teacher_private.account_name(sp.user_id),
        'classes', coalesce((select jsonb_agg(m.class_id order by m.class_id) from ppp_teacher_private.members m
          join ppp_teacher_private.classes c on c.id = m.class_id
          where m.student_id = sp.user_id and c.school_id = v_school), '[]'::jsonb))
        order by lower(ppp_teacher_private.account_name(sp.user_id)), sp.user_id)
      from ppp_teacher_private.school_pupils sp
      where sp.school_id = v_school and ppp_teacher_private.school_consented(sp.user_id)), '[]'::jsonb),
    'classes', coalesce((select jsonb_agg(jsonb_build_object('class_id', c.id, 'name', c.name,
        'subject_id', ppp_teacher_private.class_subject(c.id),
        'teachers', coalesce((select jsonb_agg(ppp_teacher_private.account_name(t.teacher_id) order by t.added_at)
          from ppp_teacher_private.class_teachers t where t.class_id = c.id), '[]'::jsonb))
        order by c.name, c.id)
      from ppp_teacher_private.classes c where c.school_id = v_school), '[]'::jsonb),
    'rows', v_rows);
end $$;

-- 5. One subject in detail: each included pupil's latest mark on every question they have
-- answered, for the spec point breakdown. Compact, as a school can have many pupils:
-- 'pupils' lists student ids and each record is [pupil index, question id, marks, max marks,
-- 'h' for homework or 'p' for practice].
create function public.slt_school_subject(p_subject text, p_school text default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_school_for_call(p_school); v_result jsonb;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if p_subject is null or p_subject !~ '^[A-Za-z0-9_.-]{1,200}$' then raise sqlstate 'PT400' using message = 'Choose a subject'; end if;
  with latest as (
    select distinct on (x.student_id, x.question_id) x.*
    from ppp_teacher_private.school_records(v_school, p_subject) x
    order by x.student_id, x.question_id, x.answered_at desc nulls last
  ), pupils as (
    select student_id, (row_number() over (order by student_id) - 1)::integer as i
    from (select distinct student_id from latest) d
  )
  select jsonb_build_object(
    'pupils', coalesce((select jsonb_agg(p.student_id order by p.i) from pupils p), '[]'::jsonb),
    'records', coalesce((select jsonb_agg(jsonb_build_array(p.i, l.question_id, l.marks_awarded, l.max_marks,
        case when l.source = 'homework' then 'h' else 'p' end))
      from latest l join pupils p on p.student_id = l.student_id), '[]'::jsonb))
  into v_result;
  return jsonb_build_object('school_id', v_school, 'subject_id', p_subject) || v_result;
end $$;

-- 6. Leaving the last class at a school unlinks the pupil from it, so that school's SLT no
-- longer sees them and they can join another school's classes. Links made by a site owner
-- or by email domain stay.
create function ppp_teacher_private.member_left_school() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  delete from ppp_teacher_private.school_pupils sp
  where sp.user_id = old.student_id and sp.joined_via = 'class'
    and not exists (select 1 from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
                    where m.student_id = old.student_id and c.school_id = sp.school_id);
  return null;
end $$;
create trigger member_left_school after delete on ppp_teacher_private.members
  for each row execute function ppp_teacher_private.member_left_school();

-- Pupils who left every class at their school before this trigger existed are unlinked now.
delete from ppp_teacher_private.school_pupils sp
where sp.joined_via = 'class'
  and not exists (select 1 from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
                  where m.student_id = sp.user_id and c.school_id = sp.school_id);

revoke all on function ppp_teacher_private.school_consented(uuid), ppp_teacher_private.slt_school_for_call(text),
  ppp_teacher_private.school_records(text, text), ppp_teacher_private.member_left_school() from public, anon, authenticated;
revoke all on function public.slt_school_summary(text), public.slt_school_subject(text, text) from public, anon;
grant execute on function public.slt_school_summary(text), public.slt_school_subject(text, text) to authenticated;

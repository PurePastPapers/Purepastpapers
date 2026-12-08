-- Senior leaders' school tools (8 Dec 2026).
--
-- 1. slt_school_staff: the school's teachers (role, subjects, classes) and every class at the
--    school with its pupil and homework counts, plus teacher requests from the school.
-- 2. slt_decide_teacher_request: SLT approve or decline teacher requests from their own school
--    (site owners still can, for any school, with owner_decide_teacher_request).
-- 3. A new teacher request also rings the bell for the SLT at that school.
-- 4. slt_pupil: one pupil's marks in every subject, their classes and homework at the school.
--
-- Same limits as whole-school progress (20261204150000_slt_school_progress.sql): SLT see their
-- own school only (site owners may name any), only pupils linked to the school who agreed to the
-- 2026-12-03 privacy policy, and marks only, never answers or feedback.

-- 0. Homework the teacher marks (pupils give no mark of their own) was left out of school figures
--    because only answers with a pupil mark counted. Count the teacher's mark too.
create or replace function ppp_teacher_private.school_records(p_school text, p_subject text default null) returns table (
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
  where coalesce(v.mark, a.mark) is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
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
  where coalesce(v.mark, a.mark) is not null and jsonb_typeof(p.part->'maxMarks') = 'number'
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

-- 1. Staff and classes.
create function public.slt_school_staff(p_school text default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_school_for_call(p_school);
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  return jsonb_build_object(
    'school_id', v_school,
    'school', (select name from ppp_teacher_private.schools where id = v_school),
    'teachers', coalesce((select jsonb_agg(jsonb_build_object(
        'user_id', s.user_id, 'name', ppp_teacher_private.account_name(s.user_id),
        'email', (select u.email from auth.users u where u.id = s.user_id),
        'role', s.role, 'subjects', to_jsonb(coalesce(s.subjects, '{}')),
        'is_me', s.user_id = auth.uid(),
        'classes', coalesce((select jsonb_agg(t.class_id order by t.added_at) from ppp_teacher_private.class_teachers t
          join ppp_teacher_private.classes c on c.id = t.class_id where t.teacher_id = s.user_id and c.school_id = v_school), '[]'::jsonb))
      order by s.role <> 'slt', lower(ppp_teacher_private.account_name(s.user_id)))
      from ppp_teacher_private.staff s where s.school_id = v_school), '[]'::jsonb),
    'classes', coalesce((select jsonb_agg(jsonb_build_object(
        'class_id', c.id, 'name', c.name, 'subject_id', ppp_teacher_private.class_subject(c.id), 'archived', c.archived,
        'teachers', coalesce((select jsonb_agg(ppp_teacher_private.account_name(t.teacher_id) order by t.added_at)
          from ppp_teacher_private.class_teachers t where t.class_id = c.id), '[]'::jsonb),
        'pupils', (select count(*) from ppp_teacher_private.members m where m.class_id = c.id),
        'homework', (select count(*) from ppp_homework_private.homework h where h.class_id = c.id)
          + (select count(*) from ppp_homework_private.personalised h where h.class_id = c.id),
        'last_set', greatest((select max(h.created_at) from ppp_homework_private.homework h where h.class_id = c.id),
          (select max(h.created_at) from ppp_homework_private.personalised h where h.class_id = c.id)))
      order by c.archived, lower(c.name))
      from ppp_teacher_private.classes c where c.school_id = v_school), '[]'::jsonb),
    'requests', coalesce((select jsonb_agg(ppp_teacher_private.application_json(a) || jsonb_build_object(
        'account_name', ppp_teacher_private.account_name(a.user_id),
        'decided_by_name', case when a.decided_by is not null then ppp_teacher_private.account_name(a.decided_by) end)
      order by a.status <> 'pending', coalesce(a.decided_at, a.created_at) desc)
      from ppp_teacher_private.applications a
      where a.school_id = v_school
        and (a.status = 'pending' or (a.status in ('approved', 'declined') and a.decided_at > now() - interval '30 days'))), '[]'::jsonb));
end $$;

-- 2. SLT decide requests from their own school.
create function public.slt_decide_teacher_request(p_id uuid, p_decision text, p_reason text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_row ppp_teacher_private.applications%rowtype; v_reason text := nullif(left(btrim(coalesce(p_reason, '')), 300), '');
begin
  select * into v_row from ppp_teacher_private.applications where id = p_id;
  if not found then raise sqlstate 'PT404' using message = 'Request not found'; end if;
  perform ppp_teacher_private.slt_school_for_call(v_row.school_id);
  if v_row.user_id = auth.uid() then raise sqlstate 'PT403' using message = 'You cannot answer your own request'; end if;
  if p_decision not in ('approved', 'declined') then raise sqlstate 'PT400' using message = 'Invalid decision'; end if;
  update ppp_teacher_private.applications set status = p_decision, decided_by = auth.uid(), decided_at = now(),
      decline_reason = case when p_decision = 'declined' then v_reason end
    where id = p_id and status = 'pending' returning * into v_row;
  if not found then raise sqlstate 'PT409' using message = 'That request has already been answered'; end if;
  if p_decision = 'approved' then
    insert into ppp_teacher_private.staff(user_id) values (v_row.user_id) on conflict do nothing;
  end if;
  perform ppp_teacher_private.notify(v_row.user_id, 'teacher_' || p_decision,
    case when v_reason is null or p_decision = 'approved' then '{}'::jsonb else jsonb_build_object('note', v_reason) end, 'tdec:' || v_row.id);
  return public.slt_school_staff(v_row.school_id);
end $$;

-- 3. Ring the bell for the school's SLT too (site owners are told by teacher_apply already).
create function ppp_teacher_private.notify_slt_of_request() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform ppp_teacher_private.notify(s.user_id, 'teacher_request',
      jsonb_build_object('applicant_id', new.user_id, 'applicant_name', new.full_name,
        'school', (select name from ppp_teacher_private.schools where id = new.school_id), 'slt', true), 'treq:' || new.id)
    from ppp_teacher_private.staff s
    where s.school_id = new.school_id and s.role = 'slt' and s.user_id <> new.user_id
      and not exists (select 1 from public.site_owners o where o.user_id = s.user_id);
  return new;
end $$;
create trigger applications_notify_slt after insert on ppp_teacher_private.applications
  for each row when (new.status = 'pending') execute function ppp_teacher_private.notify_slt_of_request();

-- 4. One pupil: marks in every subject, classes and homework at the school.
create function public.slt_pupil(p_student uuid, p_school text default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_school text := ppp_teacher_private.slt_school_for_call(p_school);
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not exists (select 1 from ppp_teacher_private.school_pupils sp where sp.user_id = p_student and sp.school_id = v_school)
     or not ppp_teacher_private.school_consented(p_student) then
    raise sqlstate 'PT404' using message = 'Pupil unavailable'; end if;
  return jsonb_build_object(
    'student_id', p_student, 'display_name', ppp_teacher_private.account_name(p_student), 'school_id', v_school,
    'classes', coalesce((select jsonb_agg(jsonb_build_object('class_id', c.id, 'name', c.name,
        'subject_id', ppp_teacher_private.class_subject(c.id),
        'teachers', coalesce((select jsonb_agg(ppp_teacher_private.account_name(t.teacher_id) order by t.added_at)
          from ppp_teacher_private.class_teachers t where t.class_id = c.id), '[]'::jsonb)) order by lower(c.name))
      from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id = m.class_id
      where m.student_id = p_student and c.school_id = v_school), '[]'::jsonb),
    -- Marks only: [subject_id, question_id, marks, max, answered_at, 'h' homework | 'p' practice, marked_by].
    'records', coalesce((select jsonb_agg(jsonb_build_array(r.subject_id, r.question_id, r.marks_awarded, r.max_marks, r.answered_at,
        case when r.source = 'homework' then 'h' else 'p' end, r.marked_by) order by r.answered_at desc)
      from ppp_teacher_private.school_records(v_school) r where r.student_id = p_student), '[]'::jsonb),
    'homework', coalesce((select jsonb_agg(x.item order by x.due_at desc) from (
        select h.due_at, jsonb_build_object('title', h.title, 'class_name', c.name, 'subject_id', h.snapshot->>'subjectId',
          'due_at', coalesce(r.due_at, h.due_at), 'submitted_at', r.submitted_at, 'started_at', r.started_at,
          'marks', case when r.submitted_at is not null then (select sum(coalesce(v.mark, a.mark)) from ppp_homework_private.answer a
              left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
              where a.homework_id = h.id and a.student_id = r.student_id) end,
          'max_marks', (select sum((p.part->>'maxMarks')::numeric) from ppp_homework_private.parts(h.snapshot) as p(part)
              where jsonb_typeof(p.part->'maxMarks') = 'number')) as item
        from ppp_homework_private.homework h
        join ppp_teacher_private.classes c on c.id = h.class_id and c.school_id = v_school
        join ppp_homework_private.recipient r on r.homework_id = h.id and r.student_id = p_student
        union all
        select h.due_at, jsonb_build_object('title', h.title, 'class_name', c.name, 'subject_id', h.subject_id,
          'due_at', coalesce(r.due_at, h.due_at), 'submitted_at', r.submitted_at, 'started_at', r.started_at,
          'marks', case when r.submitted_at is not null then (select sum(coalesce(v.mark, a.mark)) from ppp_homework_private.personalised_answer a
              left join ppp_homework_private.personalised_review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
              where a.homework_id = h.id and a.student_id = r.student_id) end,
          'max_marks', case when r.snapshot is not null then (select sum((p.part->>'maxMarks')::numeric) from ppp_homework_private.parts(r.snapshot) as p(part)
              where jsonb_typeof(p.part->'maxMarks') = 'number') end)
        from ppp_homework_private.personalised h
        join ppp_teacher_private.classes c on c.id = h.class_id and c.school_id = v_school
        join ppp_homework_private.personalised_recipient r on r.homework_id = h.id and r.student_id = p_student) x), '[]'::jsonb));
end $$;

revoke all on function public.slt_school_staff(text), public.slt_decide_teacher_request(uuid, text, text), public.slt_pupil(uuid, text) from public, anon;
grant execute on function public.slt_school_staff(text), public.slt_decide_teacher_request(uuid, text, text), public.slt_pupil(uuid, text) to authenticated;
revoke all on function ppp_teacher_private.notify_slt_of_request() from public, anon, authenticated;

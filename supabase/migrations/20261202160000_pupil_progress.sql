-- Teacher "Progress" page for one pupil (approved by William, 1-2 December 2026).
-- Read-only. A class teacher sees, for the class subject only:
--  * always: the pupil's homework for this class (status and marks), as before;
--  * only while the pupil shares their Data Hub with this class: question marks,
--    spec points they ticked as learned, papers and tests, and flashcard progress.
-- Never returned: email, other subjects, or the text of practice answers.
-- Needs ppp_teacher_private.class_subject from 20261202090000_class_data_hub.sql.

-- Shared Data Hub items for one pupil in one subject. Returns nothing unless the pupil is a
-- member of the class and is sharing. Only allowlisted fields are copied out of each entry.
create function ppp_teacher_private.shared_progress_items(p_class uuid, p_student uuid, p_subject text)
returns table (kind text, item jsonb)
language sql stable security definer set search_path = '' as $$
  with doc as (
    select u.progress from public.user_progress u
    join ppp_teacher_private.members m on m.student_id = u.user_id and m.class_id = p_class and m.sharing
    where u.user_id = p_student
  ), attempts as (
    select e.entry from doc cross join lateral ppp_study_private.items(doc.progress->'question_attempts') as e(entry)
    where e.entry->>'subject_id' = p_subject
      and e.entry->>'question_id' ~ '^[A-Za-z0-9_.:-]{1,160}$'
      and jsonb_typeof(e.entry->'marks_awarded') = 'number' and jsonb_typeof(e.entry->'max_marks') = 'number'
      and (e.entry->>'max_marks')::numeric between 1 and 1000
      and (e.entry->>'marks_awarded')::numeric between 0 and (e.entry->>'max_marks')::numeric
  ), papers as (
    select e.entry from doc cross join lateral ppp_study_private.items(doc.progress->'paper_attempts') as e(entry)
    where e.entry->>'subject_id' = p_subject
      and jsonb_typeof(e.entry->'marks_awarded') = 'number' and jsonb_typeof(e.entry->'max_marks') = 'number'
  )
  select 'question', jsonb_build_object(
      'question_id', a.entry->>'question_id', 'subject_id', p_subject,
      'marks_awarded', (a.entry->>'marks_awarded')::numeric, 'max_marks', (a.entry->>'max_marks')::numeric,
      'difficulty', left(a.entry->>'difficulty', 40),
      'marked_by', case when a.entry->>'marked_by' = 'ai-suggested' then 'ai-suggested' else 'self' end,
      'timestamp', coalesce(ppp_study_private.study_time(a.entry->>'timestamp'), ppp_study_private.study_time(a.entry->>'answered_at')))
  from attempts a
  union all
  select 'paper', jsonb_build_object(
      'paper_id', left(p.entry->>'paper_id', 200), 'paper_type', left(p.entry->>'paper_type', 40),
      'title', left(p.entry->>'title', 200), 'subject_id', p_subject,
      'marks_awarded', (p.entry->>'marks_awarded')::numeric, 'max_marks', (p.entry->>'max_marks')::numeric,
      'percentage', case when jsonb_typeof(p.entry->'percentage') = 'number' then (p.entry->>'percentage')::numeric end,
      'grade', left(p.entry->>'grade', 10),
      'timestamp', ppp_study_private.study_time(p.entry->>'timestamp'))
  from papers p
  union all
  -- Spec points the pupil ticked as learned. The page keeps only ids in the class subject.
  select 'learned', to_jsonb(l.id #>> '{}')
  from doc cross join lateral jsonb_array_elements(ppp_study_private.ids(doc.progress->'learned_spec_points')) as l(id)
$$;
revoke all on function ppp_teacher_private.shared_progress_items(uuid, uuid, text) from public, anon, authenticated;

create function public.teacher_pupil_progress(p_class_id uuid, p_student_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_class ppp_teacher_private.classes%rowtype; v_subject text; v_sharing boolean; v_name text; v_result jsonb;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not coalesce(ppp_teacher_private.is_teacher(p_class_id), false) then
    raise sqlstate 'PT404' using message = 'Pupil unavailable'; end if;
  select m.sharing into v_sharing from ppp_teacher_private.members m where m.class_id = p_class_id and m.student_id = p_student_id;
  if not found then raise sqlstate 'PT404' using message = 'Pupil unavailable'; end if;
  select * into v_class from ppp_teacher_private.classes where id = p_class_id;
  v_subject := ppp_teacher_private.class_subject(p_class_id);
  select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'), 100), ''), nullif(left(btrim(u.raw_user_meta_data->>'name'), 100), ''), 'Student')
    into v_name from auth.users u where u.id = p_student_id;

  v_result := jsonb_build_object('student_id', p_student_id, 'display_name', v_name, 'class_id', p_class_id,
    'class_name', v_class.name, 'subject_id', v_subject, 'sharing', v_sharing,
    -- This class's homework for the pupil. Always visible to the class teacher.
    'homework', coalesce((select jsonb_agg(x.item order by x.due_at desc, x.title) from (
      select h.title, coalesce((to_jsonb(r)->>'due_at')::timestamptz, h.due_at) as due_at, jsonb_build_object(
        'homework_id', h.id, 'personalised', false, 'title', h.title, 'kind', h.kind,
        'due_at', coalesce((to_jsonb(r)->>'due_at')::timestamptz, h.due_at),
        'started_at', r.started_at, 'submitted_at', r.submitted_at,
        'marks', case when r.submitted_at is not null then (select sum(coalesce(v.mark, a.mark)) from ppp_homework_private.answer a
            left join ppp_homework_private.review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
            where a.homework_id = h.id and a.student_id = r.student_id) end,
        'max_marks', (select sum((p.part->>'maxMarks')::numeric) from ppp_homework_private.parts(h.snapshot) as p(part)
            where jsonb_typeof(p.part->'maxMarks') = 'number')) as item
      from ppp_homework_private.homework h
      join ppp_homework_private.recipient r on r.homework_id = h.id and r.student_id = p_student_id
      where h.class_id = p_class_id
      union all
      select h.title, coalesce((to_jsonb(r)->>'due_at')::timestamptz, h.due_at), jsonb_build_object(
        'homework_id', h.id, 'personalised', true, 'title', h.title, 'kind', h.kind,
        'due_at', coalesce((to_jsonb(r)->>'due_at')::timestamptz, h.due_at),
        'started_at', r.started_at, 'submitted_at', r.submitted_at,
        'marks', case when r.submitted_at is not null then (select sum(coalesce(v.mark, a.mark)) from ppp_homework_private.personalised_answer a
            left join ppp_homework_private.personalised_review v on v.homework_id = a.homework_id and v.student_id = a.student_id and v.question_id = a.question_id
            where a.homework_id = h.id and a.student_id = r.student_id) end,
        'max_marks', case when r.snapshot is not null then (select sum((p.part->>'maxMarks')::numeric) from ppp_homework_private.parts(r.snapshot) as p(part)
            where jsonb_typeof(p.part->'maxMarks') = 'number') end)
      from ppp_homework_private.personalised h
      join ppp_homework_private.personalised_recipient r on r.homework_id = h.id and r.student_id = p_student_id
      where h.class_id = p_class_id) x), '[]'::jsonb));

  if not v_sharing or v_subject is null then return v_result; end if;

  return v_result || jsonb_build_object(
    'question_attempts', coalesce((select jsonb_agg(item) from ppp_teacher_private.shared_progress_items(p_class_id, p_student_id, v_subject) where kind = 'question'), '[]'::jsonb),
    'paper_attempts', coalesce((select jsonb_agg(item) from ppp_teacher_private.shared_progress_items(p_class_id, p_student_id, v_subject) where kind = 'paper'), '[]'::jsonb),
    'learned_spec_points', coalesce((select jsonb_agg(item) from ppp_teacher_private.shared_progress_items(p_class_id, p_student_id, v_subject) where kind = 'learned'), '[]'::jsonb),
    -- Flashcards: only sets from the site catalogue for the class subject; pupils' own sets
    -- have no subject and stay private.
    'flashcards', (with decks as (
        select d.id, d.title from public.flashcard_decks d
        join public.flashcard_catalogue c on c.id = d.catalogue_id
        where d.user_id = p_student_id and d.catalogue_active and c.subject_id = v_subject
      ), cards as (
        select k.deck_id, coalesce(s.revision, 0) > 0 as studied,
          coalesce(s.revision, 0) > 0 and s.state->>'state' = 'Review' as known
        from public.flashcard_cards k join decks on decks.id = k.deck_id
        left join public.flashcard_states s on s.user_id = k.user_id and s.card_id = k.id
        where k.user_id = p_student_id and not k.suspended
      ), reviews as (
        select r.reviewed_at from public.flashcard_reviews r join decks on decks.id = r.deck_id where r.user_id = p_student_id
      )
      select jsonb_build_object(
        'studied', (select count(*) filter (where studied) from cards),
        'known', (select count(*) filter (where known) from cards),
        'reviews', (select count(*) from reviews),
        'days_last_30', (select count(distinct (reviewed_at at time zone 'Europe/London')::date) from reviews where reviewed_at >= statement_timestamp() - interval '30 days'),
        'last_review', (select max(reviewed_at) from reviews),
        'sets', coalesce((select jsonb_agg(jsonb_build_object('title', d.title, 'total', t.total, 'known', t.known) order by lower(d.title))
          from decks d join (select deck_id, count(*) as total, count(*) filter (where known) as known from cards group by deck_id) t on t.deck_id = d.id), '[]'::jsonb))));
end $$;
revoke all on function public.teacher_pupil_progress(uuid, uuid) from public, anon;
grant execute on function public.teacher_pupil_progress(uuid, uuid) to authenticated;

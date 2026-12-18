-- Examki exam dates (docs/EXAMKI.md, "Exam dates").
--
-- A pupil can give each subject several dates: a topic test, a mock or the real exam. For each
-- review the Edge Function aims at the next date that counts and pulls the due time in so the
-- question comes back before it (js/examki/exam.js). This migration adds:
--   * ppp_examki_private.exam_date, one row per pupil, subject and date (private, no policies);
--   * examki_set_exam_dates(subject, dates), which replaces a subject's dates and pulls in the
--     due time of that subject's existing cards, using the same rules as exam.js;
--   * exam_dates in examki_queue(), and exams in prepare_review, so the page and the Edge
--     Function see the dates;
--   * a server check in commit_review: while a date counts for a review, nothing may be
--     scheduled later than 12 hours before that day starts.
--
-- Kinds and how far ahead each starts to count (the same numbers as EXAM_KINDS in exam.js):
-- 'test' 14 days, 'mock' 42 days, 'exam' always.
--
-- Access is unchanged: only enabled pilot members, only their own rows. Deploying this
-- activates nobody. The page tolerates a server without it (no exam_dates, no dates form).
-- Rollback: re-run account_queue (20261212140000), prepare_review and commit_review
-- (20261210230023), then drop the table and the functions added here. Dues already pulled in
-- stay earlier; they are ordinary due times.

create table ppp_examki_private.exam_date (
  user_id uuid not null references ppp_examki_private.member(user_id) on delete cascade,
  subject_id text not null check (length(subject_id) between 1 and 100),
  exam_on date not null,
  kind text not null check (kind in ('test', 'mock', 'exam')),
  primary key (user_id, subject_id, exam_on)
);
alter table ppp_examki_private.exam_date enable row level security;
revoke all on ppp_examki_private.exam_date from public, anon, authenticated, service_role;

-- The same arithmetic as shapeDueForExam in js/examki/exam.js, for one date. Used only to pull in
-- cards that already exist when dates are saved; every later review is shaped by the JavaScript.
create function ppp_examki_private.exam_shaped_due(p_due timestamptz, p_reviewed timestamptz, p_exam_on date)
returns timestamptz language sql immutable set search_path = '' as $$
  with t as (
    select p_reviewed as reviewed,
      (p_exam_on::timestamp at time zone 'UTC') as deadline,
      (p_exam_on::timestamp at time zone 'UTC') - interval '12 hours' as latest
  ), s as (
    select reviewed, latest,
      reviewed + greatest(interval '2 days', (deadline - reviewed) / 2) as step
    from t
  )
  select case
    when p_exam_on is null or reviewed >= latest then p_due
    else date_trunc('milliseconds', least(
      p_due,
      case when latest - step < interval '2 days' then latest else step end,
      latest))
  end
  from s
$$;

-- The same choice as examTarget in exam.js: the earliest date that still has room for a review
-- and is inside its lead window.
create function ppp_examki_private.exam_target(p_user_id uuid, p_subject_id text, p_reviewed timestamptz)
returns date language sql stable set search_path = '' as $$
  select e.exam_on
  from ppp_examki_private.exam_date e
  where e.user_id = p_user_id and e.subject_id = p_subject_id
    and p_reviewed < (e.exam_on::timestamp at time zone 'UTC') - interval '12 hours'
    and ((e.exam_on::timestamp at time zone 'UTC') - p_reviewed <= case e.kind
      when 'test' then interval '14 days'
      when 'mock' then interval '42 days'
      else interval '100 years' end)
  order by e.exam_on
  limit 1
$$;

create function ppp_examki_private.set_exam_dates(p_subject_id text, p_dates jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
  v_today date := (statement_timestamp() at time zone 'UTC')::date;
  v_item jsonb;
  v_on text;
  v_kind text;
  v_seen text[] := '{}';
  v_reshaped integer := 0;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not ppp_examki_private.allowed(v_user) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  if p_subject_id is null or length(p_subject_id) not between 1 and 100 then
    raise sqlstate 'PT400' using message = 'Choose a subject';
  end if;
  if jsonb_typeof(p_dates) is distinct from 'array' or jsonb_array_length(p_dates) > 10 then
    raise sqlstate 'PT400' using message = 'Send up to 10 dates';
  end if;

  for v_item in select * from jsonb_array_elements(p_dates) loop
    v_on := case when jsonb_typeof(v_item->'exam_on') = 'string' then v_item->>'exam_on' end;
    v_kind := case when jsonb_typeof(v_item->'kind') = 'string' then v_item->>'kind' end;
    if v_on is null or v_on !~ '^\d{4}-\d{2}-\d{2}$' or not pg_input_is_valid(v_on, 'date')
      or v_on::date < v_today or v_on::date > v_today + 1100
      or v_kind is null or v_kind not in ('test', 'mock', 'exam')
      or v_on = any(v_seen) then
      raise sqlstate 'PT400' using message = 'Check the dates and try again';
    end if;
    v_seen := v_seen || v_on;
  end loop;

  -- Serialise with reviews so a review cannot commit a due time these changes are replacing.
  perform 1 from ppp_examki_private.member where user_id = v_user for no key update;
  if (select count(*) from ppp_examki_private.exam_date where user_id = v_user and subject_id <> p_subject_id)
    + jsonb_array_length(p_dates) > 60 then
    raise sqlstate 'PT400' using message = 'Too many dates';
  end if;

  delete from ppp_examki_private.exam_date where user_id = v_user and subject_id = p_subject_id;
  insert into ppp_examki_private.exam_date (user_id, subject_id, exam_on, kind)
  select v_user, p_subject_id, (d->>'exam_on')::date, d->>'kind' from jsonb_array_elements(p_dates) d;

  with shaped as (
    select c.question_id,
      ppp_examki_private.exam_shaped_due(
        c.due_at,
        ppp_examki_private.mark_time(c.state->>'last_review'),
        ppp_examki_private.exam_target(v_user, p_subject_id, ppp_examki_private.mark_time(c.state->>'last_review'))
      ) as new_due
    from ppp_examki_private.card c
    where c.user_id = v_user and c.subject_id = p_subject_id
      and c.state is not null and ppp_examki_private.mark_time(c.state->>'last_review') is not null
  ), moved as (
    update ppp_examki_private.card c
    set due_at = s.new_due,
        revision = c.revision + 1,
        state = jsonb_set(c.state, '{due}', to_jsonb(to_char(s.new_due at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')))
    from shaped s
    where c.user_id = v_user and c.question_id = s.question_id and s.new_due < c.due_at
    returning 1
  )
  select count(*) into v_reshaped from moved;
  return jsonb_build_object('subject_id', p_subject_id, 'dates', p_dates, 'reshaped', v_reshaped);
end
$$;

create or replace function ppp_examki_private.account_queue() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not ppp_examki_private.allowed(v_user) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  return jsonb_build_object(
    'retention', (select retention from ppp_examki_private.member where user_id = v_user),
    'as_of', statement_timestamp(),
    'exam_dates', coalesce((
      select jsonb_object_agg(g.subject_id, g.dates)
      from (
        select e.subject_id,
          jsonb_agg(jsonb_build_object('exam_on', e.exam_on, 'kind', e.kind) order by e.exam_on) as dates
        from ppp_examki_private.exam_date e where e.user_id = v_user
        group by e.subject_id
      ) g
    ), '{}'::jsonb),
    'cards', coalesce((
      select jsonb_agg(jsonb_build_object(
        'question_id', c.question_id, 'subject_id', c.subject_id, 'max_marks', c.max_marks,
        'revision', c.revision, 'due_at', c.due_at, 'enrolled_at', c.enrolled_at,
        'phase', c.state->>'state',
        'stability', case when jsonb_typeof(c.state->'stability') = 'number' then c.state->'stability' end,
        'reps', case when jsonb_typeof(c.state->'reps') = 'number' then c.state->'reps' end,
        'lapses', case when jsonb_typeof(c.state->'lapses') = 'number' then c.state->'lapses' end,
        'last_review', ppp_examki_private.mark_time(c.state->>'last_review')
      ) order by c.due_at, c.question_id)
      from ppp_examki_private.card c
      where c.user_id = v_user
    ), '[]'::jsonb),
    'reviews', coalesce((
      select jsonb_agg(jsonb_build_object(
        'question_id', r.question_id, 'marks', r.marks,
        'max_marks', r.result->'max_marks', 'rating', r.result->>'rating',
        'unaided', r.unaided, 'reviewed_at', r.reviewed_at
      ) order by r.reviewed_at, r.request_id)
      from (
        select a.question_id, a.marks, a.result, a.unaided, a.reviewed_at, a.request_id
        from ppp_examki_private.review_attempt a
        where a.user_id = v_user and a.reviewed_at >= statement_timestamp() - interval '120 days'
        order by a.reviewed_at desc
        limit 2000
      ) r
    ), '[]'::jsonb)
  );
end
$$;

-- prepare_review and commit_review are the 20261210230023 definitions with the exam dates added
-- (marked "exam dates" below).
create or replace function ppp_examki_private.prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean
) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_card ppp_examki_private.card%rowtype;
  v_attempt ppp_examki_private.review_attempt%rowtype;
  v_reviewed_at timestamptz := date_trunc('milliseconds', statement_timestamp());
begin
  if not ppp_examki_private.allowed(p_user_id) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  if p_request_id is null or p_marks is null or p_marks < 0 or p_unaided is null
    or p_expected_revision is null or p_expected_revision < 0 then
    raise sqlstate 'PT400' using message = 'Invalid review';
  end if;
  select * into v_attempt from ppp_examki_private.review_attempt
    where user_id = p_user_id and request_id = p_request_id;
  if found then
    if (v_attempt.question_id, v_attempt.previous_revision, v_attempt.marks, v_attempt.unaided)
      is distinct from (p_question_id, p_expected_revision, p_marks, p_unaided) then
      raise sqlstate 'PT409' using message = 'Review request already used';
    end if;
    return v_attempt.result;
  end if;

  select * into v_card from ppp_examki_private.card
    where user_id = p_user_id and question_id = p_question_id;
  if not found then raise sqlstate 'PT404' using message = 'Question unavailable'; end if;
  if p_marks > v_card.max_marks then raise sqlstate 'PT400' using message = 'Mark exceeds the available marks'; end if;
  if v_card.revision <> p_expected_revision then return jsonb_build_object('status', 'conflict'); end if;
  if v_card.due_at > statement_timestamp() then
    return jsonb_build_object('status', 'not_due', 'due_at', v_card.due_at);
  end if;

  return jsonb_build_object(
    'status', 'ready',
    'reviewed_at', v_reviewed_at,
    'retention', (select retention from ppp_examki_private.member where user_id = p_user_id),
    'rating', case when p_marks = v_card.max_marks and p_unaided then 'Good' else 'Again' end,
    'max_marks', v_card.max_marks,
    'state', v_card.state,
    -- exam dates: this subject's dates, soonest first, as [{exam_on, kind}]
    'exams', coalesce((select jsonb_agg(jsonb_build_object('exam_on', e.exam_on, 'kind', e.kind) order by e.exam_on)
      from ppp_examki_private.exam_date e
      where e.user_id = p_user_id and e.subject_id = v_card.subject_id), '[]'::jsonb)
  );
end
$$;

create or replace function ppp_examki_private.commit_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_reviewed_at timestamptz, p_retention integer,
  p_scheduler text, p_state jsonb
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_prepared jsonb;
  v_due timestamptz;
  v_result jsonb;
  v_target date;
begin
  perform 1 from ppp_examki_private.member where user_id = p_user_id for no key update;
  v_prepared := ppp_examki_private.prepare_review(
    p_user_id, p_question_id, p_request_id, p_expected_revision, p_marks, p_unaided
  );
  if v_prepared->>'status' <> 'ready' then return v_prepared; end if;
  if p_retention is distinct from (v_prepared->>'retention')::integer then
    return jsonb_build_object('status', 'conflict');
  end if;

  v_due := ppp_examki_private.mark_time(p_state->>'due');
  if p_reviewed_at is null or p_reviewed_at > statement_timestamp()
    or p_reviewed_at < statement_timestamp() - interval '5 minutes'
    or p_reviewed_at < (
      select date_trunc('milliseconds', c.due_at) from ppp_examki_private.card c
      where c.user_id = p_user_id and c.question_id = p_question_id
    )
    or p_scheduler is null or length(p_scheduler) not between 1 and 128
    or v_due is null or v_due <= p_reviewed_at
    or ppp_examki_private.mark_time(p_state->>'last_review') is distinct from p_reviewed_at
    or jsonb_typeof(p_state) is distinct from 'object'
    or coalesce(p_state->>'state', '') not in ('Learning', 'Review', 'Relearning') then
    raise sqlstate 'PT400' using message = 'Invalid review schedule';
  end if;

  -- exam dates: while a date counts for this review, nothing may be scheduled later than 12 hours
  -- before that day starts (UTC). The Edge Function already shapes the due time; this refuses a
  -- state that was not shaped.
  v_target := ppp_examki_private.exam_target(p_user_id,
    (select c.subject_id from ppp_examki_private.card c where c.user_id = p_user_id and c.question_id = p_question_id),
    p_reviewed_at);
  if v_target is not null
    and v_due > (v_target::timestamp at time zone 'UTC') - interval '12 hours' then
    raise sqlstate 'PT400' using message = 'Invalid review schedule';
  end if;

  update ppp_examki_private.card
    set state = p_state, due_at = v_due, revision = revision + 1
    where user_id = p_user_id and question_id = p_question_id and revision = p_expected_revision;
  if not found then return jsonb_build_object('status', 'conflict'); end if;

  v_result := jsonb_build_object(
    'status', 'saved', 'rating', v_prepared->>'rating', 'due_at', v_due,
    'revision', p_expected_revision + 1, 'marks', p_marks, 'max_marks', v_prepared->'max_marks'
  );
  insert into ppp_examki_private.review_attempt
    (user_id, request_id, question_id, marks, unaided, previous_revision, reviewed_at, retention, scheduler, result)
  values (p_user_id, p_request_id, p_question_id, p_marks, p_unaided, p_expected_revision,
    p_reviewed_at, p_retention, p_scheduler, v_result);
  return v_result;
end
$$;

create function public.examki_set_exam_dates(p_subject_id text, p_dates jsonb) returns jsonb
language sql set search_path = '' as $$ select ppp_examki_private.set_exam_dates(p_subject_id, p_dates) $$;

-- create or replace keeps existing grants; the new functions get the same lockdown as the rest.
revoke all on function ppp_examki_private.exam_shaped_due(timestamptz, timestamptz, date),
  ppp_examki_private.exam_target(uuid, text, timestamptz),
  ppp_examki_private.set_exam_dates(text, jsonb), public.examki_set_exam_dates(text, jsonb)
from public, anon, authenticated, service_role;
grant execute on function ppp_examki_private.set_exam_dates(text, jsonb), public.examki_set_exam_dates(text, jsonb)
  to authenticated;

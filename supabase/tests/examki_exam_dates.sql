-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Checks 20261214120000_examki_exam_dates.sql: several dates per subject (topic test, mock,
-- exam), which one a review aims at, pulling in existing cards, the server limit on new reviews,
-- and who can see or change a date.
begin;

insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000021', 'e-one@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000022', 'e-two@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000023', 'e-three@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000024', 'e-four@example.invalid', now());
insert into public.site_owners (user_id)
select id from auth.users where email like 'e-%@example.invalid';

create function pg_temp.examki_mark(question text, id text, marks integer, marked_at timestamptz)
returns jsonb language sql as $$
  select jsonb_build_object('question_id', question, 'attempt_id', id, 'subject_id', 'test-subject',
    'source_type', 'real_past_paper', 'marks_awarded', marks, 'max_marks', 4, 'timestamp', marked_at)
$$;

insert into public.user_progress (user_id, progress) values
  ('00000000-0000-4000-8000-000000000021', jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.examki_mark('far', 'f1', 0, now() - interval '3 days'),
    pg_temp.examki_mark('fresh', 'f2', 1, now() - interval '2 days')))),
  ('00000000-0000-4000-8000-000000000022', jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.examki_mark('other', 'o1', 0, now() - interval '2 days'))));

select ppp_examki_private.activate(array[
  '00000000-0000-4000-8000-000000000021', '00000000-0000-4000-8000-000000000022',
  '00000000-0000-4000-8000-000000000023']::uuid[]);

-- The shaping arithmetic matches js/examki/exam.js (tests/examki-exam.test.mjs pins the same cases).
do $$
declare
  exam date := (statement_timestamp() at time zone 'UTC')::date + 100;
  deadline timestamptz := exam::timestamp at time zone 'UTC';
  reviewed timestamptz := deadline - interval '40 days';
  far timestamptz := deadline + interval '300 days';
begin
  if ppp_examki_private.exam_shaped_due(far, reviewed, null) is distinct from far then
    raise exception 'A card with no exam date was changed';
  end if;
  if ppp_examki_private.exam_shaped_due(far, reviewed, exam) is distinct from reviewed + interval '20 days' then
    raise exception 'The half-way rule is wrong: %', ppp_examki_private.exam_shaped_due(far, reviewed, exam);
  end if;
  if ppp_examki_private.exam_shaped_due(reviewed + interval '1 day', reviewed, exam) is distinct from reviewed + interval '1 day' then
    raise exception 'A short interval was lengthened';
  end if;
  if ppp_examki_private.exam_shaped_due(far, deadline - interval '3 days', exam)
    is distinct from deadline - interval '12 hours' then
    raise exception 'The final slot rule is wrong';
  end if;
  if ppp_examki_private.exam_shaped_due(far, deadline - interval '6 hours', exam) is distinct from far then
    raise exception 'A review inside the last 12 hours was shaped';
  end if;
end $$;

-- Which date a review aims at: the earliest one that has room and is inside its lead window.
-- (Inserted directly as the test owner; the same cases are in tests/examki-exam.test.mjs.)
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000021';
  base date := (statement_timestamp() at time zone 'UTC')::date;
  at0 timestamptz := (base::timestamp at time zone 'UTC') + interval '9 hours';
begin
  insert into ppp_examki_private.exam_date (user_id, subject_id, exam_on, kind) values
    (one, 'window-subject', base + 100, 'exam'),
    (one, 'window-subject', base + 30, 'mock'),
    (one, 'window-subject', base + 31, 'test');
  -- A topic test 31 days away is ignored; the mock 30 days away counts.
  if ppp_examki_private.exam_target(one, 'window-subject', at0) is distinct from base + 30 then
    raise exception 'The mock should be the target 30 days out: %', ppp_examki_private.exam_target(one, 'window-subject', at0);
  end if;
  -- 20 days on, the mock is 10 days away and the topic test 11: the mock is still first.
  if ppp_examki_private.exam_target(one, 'window-subject', at0 + interval '20 days') is distinct from base + 30 then
    raise exception 'The earliest date should win';
  end if;
  -- Once the mock is inside its last 12 hours it no longer counts; the topic test takes over.
  if ppp_examki_private.exam_target(one, 'window-subject', (((base + 30)::timestamp at time zone 'UTC') - interval '6 hours'))
    is distinct from base + 31 then
    raise exception 'The next date should take over after the mock';
  end if;
  -- After everything but the exam, the exam is the target. Before the mock window it is the only one.
  if ppp_examki_private.exam_target(one, 'window-subject', (((base + 31)::timestamp at time zone 'UTC') + interval '1 day'))
    is distinct from base + 100 then
    raise exception 'The exam should be the last target';
  end if;
  delete from ppp_examki_private.exam_date where subject_id = 'window-subject';
  insert into ppp_examki_private.exam_date (user_id, subject_id, exam_on, kind) values
    (one, 'window-subject', base + 60, 'test');
  if ppp_examki_private.exam_target(one, 'window-subject', at0) is not null then
    raise exception 'A topic test two months away should not count yet';
  end if;
  delete from ppp_examki_private.exam_date where subject_id = 'window-subject';
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  today date := (statement_timestamp() at time zone 'UTC')::date;
  good jsonb := jsonb_build_array(jsonb_build_object('exam_on', today + 10, 'kind', 'exam'));
begin
  if public.examki_queue()->'exam_dates' <> '{}'::jsonb then raise exception 'Exam dates should start empty'; end if;
  begin perform public.examki_set_exam_dates('test-subject', jsonb_build_array(jsonb_build_object('exam_on', today - 1, 'kind', 'exam')));
    raise exception 'A past date was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', jsonb_build_array(jsonb_build_object('exam_on', today + 1101, 'kind', 'exam')));
    raise exception 'A date beyond the horizon was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', jsonb_build_array(jsonb_build_object('exam_on', today + 5, 'kind', 'quiz')));
    raise exception 'An unknown kind was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', jsonb_build_array(
      jsonb_build_object('exam_on', today + 5, 'kind', 'test'), jsonb_build_object('exam_on', today + 5, 'kind', 'mock')));
    raise exception 'A repeated date was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', jsonb_build_array(jsonb_build_object('exam_on', 'next tuesday', 'kind', 'exam')));
    raise exception 'A date that is not a date was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', (select jsonb_agg(jsonb_build_object('exam_on', today + g, 'kind', 'test')) from generate_series(1, 11) g));
    raise exception 'More than 10 dates were accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('test-subject', '{"exam_on": "2030-01-01"}'::jsonb);
    raise exception 'A non-list was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_dates('', good); raise exception 'An empty subject was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform * from ppp_examki_private.exam_date; raise exception 'A browser role could read exam dates directly';
  exception when insufficient_privilege then null; end;
  begin perform ppp_examki_private.exam_shaped_due(now(), now(), today); raise exception 'The shaping helper was exposed';
  exception when insufficient_privilege then null; end;
  begin perform ppp_examki_private.exam_target(auth.uid(), 'test-subject', now()); raise exception 'The target helper was exposed';
  exception when insufficient_privilege then null; end;
  if public.examki_queue()->'exam_dates' <> '{}'::jsonb then raise exception 'A refused save changed something'; end if;
end $$;

-- Give "far" a long interval before any date exists, through the trusted review path.
reset role;
set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000021';
  request_id uuid := gen_random_uuid();
  action jsonb;
  review_time timestamptz;
begin
  action := public.examki_prepare_review(one, 'far', request_id, 0, 4, true);
  if action->>'status' <> 'ready' or action->'exams' <> '[]'::jsonb then
    raise exception 'Prepare should report no dates: %', action;
  end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  if public.examki_commit_review(one, 'far', request_id, 0, 4, true, review_time, 75, 'test',
    jsonb_build_object('last_review', review_time, 'due', review_time + interval '150 days', 'state', 'Review'))->>'status'
    <> 'saved' then raise exception 'Without a date a long interval must be accepted'; end if;
end $$;

-- Saving dates pulls in the long interval (aiming at the topic test, the only date in its
-- window), leaves the never-reviewed card alone, and is private.
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  today date := (statement_timestamp() at time zone 'UTC')::date;
  dates jsonb := jsonb_build_array(
    jsonb_build_object('exam_on', today + 60, 'kind', 'exam'),
    jsonb_build_object('exam_on', today + 20, 'kind', 'mock'),
    jsonb_build_object('exam_on', today + 5, 'kind', 'test'));
  saved jsonb := public.examki_set_exam_dates('test-subject', dates);
  queue jsonb := public.examki_queue();
  far jsonb := (select c from jsonb_array_elements(queue->'cards') c where c->>'question_id' = 'far');
  fresh jsonb := (select c from jsonb_array_elements(queue->'cards') c where c->>'question_id' = 'fresh');
  due timestamptz := (far->>'due_at')::timestamptz;
begin
  if (saved->>'reshaped')::int <> 1 then raise exception 'Unexpected result: %', saved; end if;
  if jsonb_array_length(queue->'exam_dates'->'test-subject') <> 3
    or queue->'exam_dates'->'test-subject'->0->>'kind' <> 'test'
    or queue->'exam_dates'->'test-subject'->2->>'kind' <> 'exam' then
    raise exception 'Queue exam_dates wrong or not soonest first: %', queue->'exam_dates';
  end if;
  if due <= now() or due > now() + interval '5 days' then
    raise exception 'The long interval was not pulled in before the topic test: %', due;
  end if;
  if (far->>'revision')::int <> 2 then raise exception 'Reshaping must bump the revision'; end if;
  if (fresh->>'due_at')::timestamptz > now() + interval '1 minute' or (fresh->>'revision')::int <> 0 then
    raise exception 'A card with no schedule was changed';
  end if;
  if (public.examki_set_exam_dates('test-subject', dates)->>'reshaped')::int <> 0 then raise exception 'Saving twice reshaped again'; end if;
end $$;

-- The stored schedule state follows the column.
reset role;
do $$
begin
  if ppp_examki_private.mark_time((select state->>'due' from ppp_examki_private.card
      where user_id = '00000000-0000-4000-8000-000000000021' and question_id = 'far'))
    is distinct from (select date_trunc('milliseconds', due_at) from ppp_examki_private.card
      where user_id = '00000000-0000-4000-8000-000000000021' and question_id = 'far') then
    raise exception 'state.due and due_at disagree after reshaping';
  end if;
end $$;

-- New reviews: prepare reports the dates, commit refuses an unshaped due time.
set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000021';
  request_id uuid := gen_random_uuid();
  action jsonb;
  review_time timestamptz;
begin
  action := public.examki_prepare_review(one, 'fresh', request_id, 0, 4, true);
  if jsonb_array_length(action->'exams') <> 3 or action->'exams'->0->>'kind' <> 'test' then
    raise exception 'Prepare did not report the dates soonest first: %', action;
  end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  begin
    perform public.examki_commit_review(one, 'fresh', request_id, 0, 4, true, review_time, 75, 'test',
      jsonb_build_object('last_review', review_time, 'due', review_time + interval '10 days', 'state', 'Review'));
    raise exception 'A due time after the topic test was accepted';
  exception when sqlstate 'PT400' then null; end;
  if public.examki_commit_review(one, 'fresh', request_id, 0, 4, true, review_time, 75, 'test',
    jsonb_build_object('last_review', review_time, 'due', review_time + interval '2 days', 'state', 'Review'))->>'status'
    <> 'saved' then raise exception 'A due time before the topic test was refused'; end if;
end $$;

-- Another pilot sees nothing of it; a non-member cannot set one; clearing works.
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000022', true);
set local role authenticated;
do $$
begin
  if public.examki_queue()->'exam_dates' <> '{}'::jsonb then raise exception 'One pilot can see another pilot''s dates'; end if;
end $$;
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000024', true);
set local role authenticated;
do $$
begin
  begin
    perform public.examki_set_exam_dates('test-subject', jsonb_build_array(jsonb_build_object(
      'exam_on', (statement_timestamp() at time zone 'UTC')::date + 10, 'kind', 'exam')));
    raise exception 'An unlisted account set an exam date';
  exception when sqlstate 'PT404' then null; end;
end $$;
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  cleared jsonb := public.examki_set_exam_dates('test-subject', '[]'::jsonb);
  queue jsonb;
begin
  queue := public.examki_queue();
  if queue->'exam_dates' <> '{}'::jsonb then
    raise exception 'Clearing the dates failed: %', queue->'exam_dates';
  end if;
end $$;
reset role;
set local role anon;
do $$
begin
  begin perform public.examki_set_exam_dates('test-subject', '[]'::jsonb); raise exception 'Anonymous set an exam date';
  exception when insufficient_privilege then null; end;
end $$;

rollback;

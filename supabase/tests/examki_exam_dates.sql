-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Checks 20261214120000_examki_exam_dates.sql: saving and clearing an exam date, pulling in the
-- due time of existing cards, the server limit on new reviews, and who can see or change a date.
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

-- The arithmetic matches js/examki/exam.js (tests/examki-exam.test.mjs pins the same cases).
do $$
declare
  exam date := (statement_timestamp() at time zone 'UTC')::date + 100;
  deadline timestamptz := exam::timestamp at time zone 'UTC';
  reviewed timestamptz := deadline - interval '40 days';
  far timestamptz := deadline + interval '300 days';
begin
  -- No date: unchanged.
  if ppp_examki_private.exam_shaped_due(far, reviewed, null) is distinct from far then
    raise exception 'A card with no exam date was changed';
  end if;
  -- 40 days left: half is 20 days.
  if ppp_examki_private.exam_shaped_due(far, reviewed, exam) is distinct from reviewed + interval '20 days' then
    raise exception 'The half-way rule is wrong: %', ppp_examki_private.exam_shaped_due(far, reviewed, exam);
  end if;
  -- A short FSRS interval is never lengthened.
  if ppp_examki_private.exam_shaped_due(reviewed + interval '1 day', reviewed, exam) is distinct from reviewed + interval '1 day' then
    raise exception 'A short interval was lengthened';
  end if;
  -- 3 days left: the next step would leave under 2 days before the last slot, so it lands there.
  if ppp_examki_private.exam_shaped_due(far, deadline - interval '3 days', exam)
    is distinct from deadline - interval '12 hours' then
    raise exception 'The final slot rule is wrong';
  end if;
  -- Too late to fit another review before the exam: unchanged.
  if ppp_examki_private.exam_shaped_due(far, deadline - interval '6 hours', exam) is distinct from far then
    raise exception 'A review inside the last 12 hours was shaped';
  end if;
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  today date := (statement_timestamp() at time zone 'UTC')::date;
begin
  if public.examki_queue()->'exam_dates' <> '{}'::jsonb then raise exception 'Exam dates should start empty'; end if;
  begin perform public.examki_set_exam_date('test-subject', today - 1); raise exception 'A past date was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_date('test-subject', today + 1101); raise exception 'A date beyond the horizon was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform public.examki_set_exam_date('', today + 10); raise exception 'An empty subject was accepted';
  exception when sqlstate 'PT400' then null; end;
  begin perform * from ppp_examki_private.exam_date; raise exception 'A browser role could read exam dates directly';
  exception when insufficient_privilege then null; end;
  begin perform ppp_examki_private.exam_shaped_due(now(), now(), today); raise exception 'The shaping helper was exposed';
  exception when insufficient_privilege then null; end;
end $$;

-- Give "far" a long interval before any exam date exists, through the trusted review path.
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
  if action->>'status' <> 'ready' or action->'exam_on' <> 'null'::jsonb then
    raise exception 'Prepare should report no exam date: %', action;
  end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  if public.examki_commit_review(one, 'far', request_id, 0, 4, true, review_time, 75, 'test',
    jsonb_build_object('last_review', review_time, 'due', review_time + interval '150 days', 'state', 'Review'))->>'status'
    <> 'saved' then raise exception 'Without a date a long interval must be accepted'; end if;
end $$;

-- Saving a date pulls in the long interval, leaves the never-reviewed card alone, and is private.
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  exam date := (statement_timestamp() at time zone 'UTC')::date + 60;
  saved jsonb := public.examki_set_exam_date('test-subject', exam);
  queue jsonb := public.examki_queue();
  far jsonb := (select c from jsonb_array_elements(queue->'cards') c where c->>'question_id' = 'far');
  fresh jsonb := (select c from jsonb_array_elements(queue->'cards') c where c->>'question_id' = 'fresh');
  due timestamptz := (far->>'due_at')::timestamptz;
begin
  if (saved->>'reshaped')::int <> 1 or saved->>'exam_on' <> exam::text then raise exception 'Unexpected result: %', saved; end if;
  if queue->'exam_dates' <> jsonb_build_object('test-subject', exam) then raise exception 'Queue exam_dates wrong: %', queue->'exam_dates'; end if;
  if due < now() + interval '25 days' or due > now() + interval '31 days' then
    raise exception 'The long interval was not pulled in to about half the time left: %', due;
  end if;
  if (far->>'revision')::int <> 2 then raise exception 'Reshaping must bump the revision'; end if;
  if (fresh->>'due_at')::timestamptz > now() + interval '1 minute' or (fresh->>'revision')::int <> 0 then
    raise exception 'A card with no schedule was changed';
  end if;
  -- Saving the same date again changes nothing.
  if (public.examki_set_exam_date('test-subject', exam)->>'reshaped')::int <> 0 then raise exception 'Saving twice reshaped again'; end if;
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

-- New reviews: prepare reports the date, commit refuses an unshaped due time.
set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000021';
  request_id uuid := gen_random_uuid();
  action jsonb;
  review_time timestamptz;
  exam date := (statement_timestamp() at time zone 'UTC')::date + 60;
begin
  action := public.examki_prepare_review(one, 'fresh', request_id, 0, 4, true);
  if action->>'exam_on' <> exam::text then raise exception 'Prepare did not report the exam date: %', action; end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  begin
    perform public.examki_commit_review(one, 'fresh', request_id, 0, 4, true, review_time, 75, 'test',
      jsonb_build_object('last_review', review_time, 'due', review_time + interval '70 days', 'state', 'Review'));
    raise exception 'A due time after the exam was accepted';
  exception when sqlstate 'PT400' then null; end;
  if public.examki_commit_review(one, 'fresh', request_id, 0, 4, true, review_time, 75, 'test',
    jsonb_build_object('last_review', review_time, 'due', review_time + interval '25 days', 'state', 'Review'))->>'status'
    <> 'saved' then raise exception 'A due time before the exam was refused'; end if;
end $$;

-- Another pilot sees nothing of it; a non-member cannot set one; clearing works.
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000022', true);
set local role authenticated;
do $$
begin
  if public.examki_queue()->'exam_dates' <> '{}'::jsonb then raise exception 'One pilot can see another pilot''s exam date'; end if;
end $$;
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000024', true);
set local role authenticated;
do $$
begin
  begin
    perform public.examki_set_exam_date('test-subject', (statement_timestamp() at time zone 'UTC')::date + 10);
    raise exception 'An unlisted account set an exam date';
  exception when sqlstate 'PT404' then null; end;
end $$;
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000021', true);
set local role authenticated;
do $$
declare
  cleared jsonb := public.examki_set_exam_date('test-subject', null);
  queue jsonb;
begin
  queue := public.examki_queue();
  if cleared->>'exam_on' is not null or queue->'exam_dates' <> '{}'::jsonb then
    raise exception 'Clearing the exam date failed: %', queue->'exam_dates';
  end if;
end $$;
reset role;
set local role anon;
do $$
begin
  begin perform public.examki_set_exam_date('test-subject', current_date + 5); raise exception 'Anonymous set an exam date';
  exception when insufficient_privilege then null; end;
end $$;

rollback;

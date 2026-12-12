-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Checks the planner fields added to examki_queue() by 20261212140000_examki_planner_queue.sql.
begin;

insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000011', 'p-one@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000012', 'p-two@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000013', 'p-three@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000014', 'p-four@example.invalid', now());
insert into public.site_owners (user_id)
select id from auth.users where email like 'p-%@example.invalid';

create function pg_temp.examki_mark(question text, id text, marks integer, marked_at timestamptz)
returns jsonb language sql as $$
  select jsonb_build_object('question_id', question, 'attempt_id', id, 'subject_id', 'test-subject',
    'source_type', 'real_past_paper', 'marks_awarded', marks, 'max_marks', 4, 'timestamp', marked_at)
$$;

insert into public.user_progress (user_id, progress) values
  ('00000000-0000-4000-8000-000000000011', jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.examki_mark('miss-one', 'm1', 1, now() - interval '3 days'),
    pg_temp.examki_mark('miss-two', 'm2', 0, now() - interval '2 days')))),
  ('00000000-0000-4000-8000-000000000012', jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.examki_mark('other-miss', 'o1', 0, now() - interval '2 days'))));

select ppp_examki_private.activate(array[
  '00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000012',
  '00000000-0000-4000-8000-000000000013']::uuid[]);

-- A fresh card has no schedule yet: the new fields are present and null, never invented.
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000011', true);
set local role authenticated;
do $$
declare
  queue jsonb := public.examki_queue();
  card jsonb := queue->'cards'->0;
begin
  if jsonb_array_length(queue->'cards') <> 2 or jsonb_typeof(queue->'reviews') <> 'array'
    or jsonb_array_length(queue->'reviews') <> 0 then
    raise exception 'The planner queue shape is wrong: %', queue;
  end if;
  if card->>'enrolled_at' is null or card ? 'phase' is false or card->'stability' <> 'null'::jsonb
    or card->'last_review' <> 'null'::jsonb or card->'lapses' <> 'null'::jsonb then
    raise exception 'A new card reported a schedule it does not have: %', card;
  end if;
end $$;

-- Review one card through the trusted path used by the Edge function.
reset role;
set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000011';
  request_id uuid := gen_random_uuid();
  action jsonb := public.examki_prepare_review(one, 'miss-one', request_id, 0, 3, true);
  review_time timestamptz := (action->>'reviewed_at')::timestamptz;
  state jsonb := jsonb_build_object(
    'last_review', to_char(review_time at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
    'due', to_char((review_time + interval '1 day') at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
    'state', 'Review', 'stability', 0.79, 'difficulty', 7.1, 'reps', 2, 'lapses', 1
  );
begin
  if action->>'rating' <> 'Again' then raise exception 'One mark off must still be Again'; end if;
  if public.examki_commit_review(one, 'miss-one', request_id, 0, 3, true, review_time, 75, 'test', state)->>'status' <> 'saved' then
    raise exception 'The review did not save';
  end if;
end $$;

-- An old review is kept in the table but is outside the planner's window.
reset role;
insert into ppp_examki_private.review_attempt
  (user_id, request_id, question_id, marks, unaided, previous_revision, reviewed_at, retention, scheduler, result)
values ('00000000-0000-4000-8000-000000000011', gen_random_uuid(), 'miss-two', 0, true, 0,
  now() - interval '200 days', 75, 'test', '{"status":"saved","rating":"Again","max_marks":4}');

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000011', true);
set local role authenticated;
do $$
declare
  queue jsonb := public.examki_queue();
  card jsonb := (select value from jsonb_array_elements(queue->'cards') where value->>'question_id' = 'miss-one');
  review jsonb := queue->'reviews'->0;
begin
  if card->>'phase' <> 'Review' or (card->>'stability')::numeric <> 0.79 or (card->>'reps')::integer <> 2
    or (card->>'lapses')::integer <> 1 or (card->>'last_review')::timestamptz is null then
    raise exception 'The reviewed card did not report its schedule: %', card;
  end if;
  if jsonb_array_length(queue->'reviews') <> 1 then
    raise exception 'The review window is wrong: %', queue->'reviews';
  end if;
  if review->>'question_id' <> 'miss-one' or (review->>'marks')::integer <> 3 or (review->>'max_marks')::integer <> 4
    or review->>'rating' <> 'Again' or (review->>'unaided')::boolean is not true or review->>'reviewed_at' is null then
    raise exception 'The review summary is wrong: %', review;
  end if;
end $$;

-- Another pilot member sees none of it; a non-member and anon still cannot read the queue.
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000012', true);
do $$
declare
  queue jsonb := public.examki_queue();
begin
  if jsonb_array_length(queue->'reviews') <> 0 or jsonb_array_length(queue->'cards') <> 1
    or queue#>>'{cards,0,question_id}' <> 'other-miss' then
    raise exception 'One pilot member could see another member''s reviews or cards: %', queue;
  end if;
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000014', true);
do $$
begin
  perform public.examki_queue();
  raise exception 'A non-member could read the planner queue';
exception when sqlstate 'PT404' then null;
end $$;

reset role;
set local role anon;
do $$
begin
  perform public.examki_queue();
  raise exception 'An anonymous visitor could read the planner queue';
exception when insufficient_privilege then null;
end $$;

reset role;
do $$
begin
  if not exists (select 1 from pg_indexes where schemaname = 'ppp_examki_private' and indexname = 'examki_reviews_by_time') then
    raise exception 'The review time index is missing';
  end if;
  if has_function_privilege('anon', 'ppp_examki_private.account_queue()', 'execute')
    or not has_function_privilege('authenticated', 'ppp_examki_private.account_queue()', 'execute') then
    raise exception 'Replacing the queue function changed its grants';
  end if;
end $$;

rollback;

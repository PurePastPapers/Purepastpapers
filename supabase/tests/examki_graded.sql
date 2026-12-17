-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
-- Four-level Examki rating: Again, Hard, Good, Easy (20261214170000_examki_graded_rating.sql).
begin;

insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000001', 'one@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000002', 'two@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000003', 'three@example.invalid', now());
insert into public.site_owners (user_id) select id from auth.users;

create function pg_temp.mark(question text, id text, marks integer, max_marks integer)
returns jsonb language sql as $$
  select jsonb_build_object('question_id', question, 'attempt_id', id, 'subject_id', 'test-subject',
    'source_type', 'real_past_paper', 'marks_awarded', marks, 'max_marks', max_marks,
    'timestamp', now() - interval '3 days')
$$;

-- One card per question; each is a miss, so each is due at once. max 4, plus a 3, a 1 and a 2.
insert into public.user_progress (user_id, progress) values ('00000000-0000-4000-8000-000000000001',
  jsonb_build_object('question_attempts', jsonb_build_array(
    pg_temp.mark('q-full-unaided', 'a1', 0, 4), pg_temp.mark('q-easy', 'a2', 0, 4),
    pg_temp.mark('q-full-help', 'a3', 0, 4), pg_temp.mark('q-half', 'a4', 0, 4),
    pg_temp.mark('q-under-half', 'a5', 0, 4), pg_temp.mark('q-zero', 'a6', 0, 4),
    pg_temp.mark('q-three-of-four', 'a7', 0, 4),
    pg_temp.mark('q-two-of-three', 'a8', 0, 3), pg_temp.mark('q-one-of-three', 'a9', 0, 3),
    pg_temp.mark('q-one-mark', 'a10', 0, 1), pg_temp.mark('q-legacy', 'a11', 0, 4),
    pg_temp.mark('q-commit', 'a12', 0, 4), pg_temp.mark('q-commit-good', 'a13', 0, 4),
    pg_temp.mark('q-commit-one', 'a14', 0, 1)
  )));

select ppp_examki_private.activate(array[
  '00000000-0000-4000-8000-000000000001',
  '00000000-0000-4000-8000-000000000002',
  '00000000-0000-4000-8000-000000000003'
]::uuid[]);

-- Browser roles cannot call the trusted RPCs, in either signature.
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000001', true);
set local role authenticated;
do $$
begin
  begin
    perform public.examki_prepare_review('00000000-0000-4000-8000-000000000001', 'q-easy', gen_random_uuid(), 0, 4, true, true);
    raise exception 'A browser role could call the graded scheduler RPC';
  exception when insufficient_privilege then null;
  end;
end $$;

set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000001';
  two uuid := '00000000-0000-4000-8000-000000000002';
  expected_case record;
  got text;
begin
  -- Four-level path: p_easy is sent (true or false). Columns: expected rating, question, marks, unaided, easy.
  for expected_case in
    select * from (values
      ('Good',  'q-full-unaided', 4, true,  false),
      ('Easy',  'q-easy',         4, true,  true),
      ('Hard',  'q-full-help',    4, false, false),
      ('Hard',  'q-half',         2, false, false),
      ('Again', 'q-under-half',   1, false, false),
      ('Again', 'q-zero',         0, false, false),
      ('Hard',  'q-three-of-four',3, false, false),
      ('Hard',  'q-two-of-three', 2, false, false),
      ('Again', 'q-one-of-three', 1, false, false),
      ('Again', 'q-one-mark',     0, false, false)
    ) as t(expected, question, marks, unaided, easy)
  loop
    got := public.examki_prepare_review(one, expected_case.question, gen_random_uuid(), 0,
      expected_case.marks, expected_case.unaided, expected_case.easy)->>'rating';
    if got is distinct from expected_case.expected then
      raise exception 'Expected % for % (marks %, unaided %, easy %), got %', expected_case.expected,
        expected_case.question, expected_case.marks, expected_case.unaided, expected_case.easy, got;
    end if;
  end loop;

  -- A partial mark with the unaided box ticked is still Hard, never Good.
  if public.examki_prepare_review(one, 'q-three-of-four', gen_random_uuid(), 0, 3, true, false)->>'rating' <> 'Hard' then
    raise exception 'A partial mark must not be Good';
  end if;

  -- Easy needs full marks without help.
  begin
    perform public.examki_prepare_review(one, 'q-easy', gen_random_uuid(), 0, 4, false, true);
    raise exception 'Easy was accepted with help';
  exception when sqlstate 'PT400' then null;
  end;
  begin
    perform public.examki_prepare_review(one, 'q-easy', gen_random_uuid(), 0, 3, true, true);
    raise exception 'Easy was accepted without full marks';
  exception when sqlstate 'PT400' then null;
  end;

  -- Callers that predate the four-level rating send no p_easy and keep Good or Again.
  if public.examki_prepare_review(one, 'q-legacy', gen_random_uuid(), 0, 4, true)->>'rating' <> 'Good'
    or public.examki_prepare_review(one, 'q-legacy', gen_random_uuid(), 0, 4, false)->>'rating' <> 'Again'
    or public.examki_prepare_review(one, 'q-legacy', gen_random_uuid(), 0, 3, true)->>'rating' <> 'Again' then
    raise exception 'The older Good-or-Again path changed';
  end if;

  -- Another account cannot review this card, with p_easy or without.
  begin
    perform public.examki_prepare_review(two, 'q-easy', gen_random_uuid(), 0, 4, true, true);
    raise exception 'A second pilot could review the first pilot''s card';
  exception when sqlstate 'PT404' then null;
  end;
end $$;

-- Commit stores the graded rating and the Easy attestation, once.
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000001';
  request_id uuid := gen_random_uuid();
  action jsonb;
  saved jsonb;
  review_time timestamptz;
  state jsonb;
  review_case record;
begin
  action := public.examki_prepare_review(one, 'q-commit', request_id, 0, 4, true, true);
  if action->>'status' <> 'ready' or action->>'rating' <> 'Easy' then raise exception 'Easy was not prepared'; end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  state := jsonb_build_object('last_review', review_time, 'due', review_time + interval '46 days', 'state', 'Review');

  saved := public.examki_commit_review(one, 'q-commit', request_id, 0, 4, true, review_time, 75, 'test', state, true);
  if saved->>'status' <> 'saved' or saved->>'rating' <> 'Easy' or saved->>'revision' <> '1' then
    raise exception 'An Easy review did not persist';
  end if;
  if public.examki_commit_review(one, 'q-commit', request_id, 0, 4, true, review_time, 75, 'test', state, true)
    is distinct from saved then raise exception 'An identical Easy request did not return the same review'; end if;

  -- The same request ID cannot be replayed as a different rating.
  begin
    perform public.examki_prepare_review(one, 'q-commit', request_id, 0, 4, true, false);
    raise exception 'The same request ID was accepted with Easy switched off';
  exception when sqlstate 'PT409' then null;
  end;
  begin
    perform public.examki_prepare_review(one, 'q-commit', request_id, 0, 4, true);
    raise exception 'The same request ID was accepted by an older caller';
  exception when sqlstate 'PT409' then null;
  end;

  -- A Hard review is stored with easy = false.
  request_id := gen_random_uuid();
  action := public.examki_prepare_review(one, 'q-commit-good', request_id, 0, 2, false, false);
  if action->>'rating' <> 'Hard' then raise exception 'Half marks must be Hard'; end if;
  review_time := (action->>'reviewed_at')::timestamptz;
  state := jsonb_build_object('last_review', review_time, 'due', review_time + interval '2 minutes', 'state', 'Learning');
  saved := public.examki_commit_review(one, 'q-commit-good', request_id, 0, 2, false, review_time, 75, 'test', state, false);
  if saved->>'rating' <> 'Hard' then raise exception 'A Hard review did not persist'; end if;

  -- Use the same explicit Easy flag as the Edge Function, including a zero with both flags off.
  for review_case in select * from (values
    ('q-one-mark', 0, false, 'Again', 'Learning', interval '1 minute'),
    ('q-commit-one', 1, true, 'Good', 'Review', interval '13 days')
  ) as cases(question_id, marks, unaided, rating, phase, delay)
  loop
    request_id := gen_random_uuid();
    action := public.examki_prepare_review(
      one, review_case.question_id, request_id, 0, review_case.marks, review_case.unaided, false
    );
    if action->>'status' is distinct from 'ready' or action->>'rating' is distinct from review_case.rating then
      raise exception 'Could not prepare %: %', review_case.question_id, action;
    end if;
    review_time := (action->>'reviewed_at')::timestamptz;
    state := jsonb_build_object('last_review', review_time, 'due', review_time + review_case.delay, 'state', review_case.phase);
    saved := public.examki_commit_review(
      one, review_case.question_id, request_id, 0, review_case.marks, review_case.unaided, review_time, 75, 'test', state, false
    );
    if saved->>'status' is distinct from 'saved' or saved->>'rating' is distinct from review_case.rating
      or saved->>'revision' is distinct from '1' then
      raise exception 'Could not save %: %', review_case.question_id, saved;
    end if;
    if public.examki_prepare_review(
      one, review_case.question_id, request_id, 0, review_case.marks, review_case.unaided, false
    ) is distinct from saved then raise exception 'Retry did not return the original result for %', review_case.question_id; end if;
  end loop;
end $$;

reset role;
do $$
begin
  if (select count(*) from ppp_examki_private.review_attempt) <> 4 then raise exception 'Reviews did not commit exactly once'; end if;
  if (select count(*) from ppp_examki_private.card where question_id in ('q-one-mark', 'q-commit-one') and revision = 1) <> 2 then
    raise exception 'A one-mark card did not advance exactly once';
  end if;
  if (select easy from ppp_examki_private.review_attempt where question_id = 'q-commit') is not true
    or (select result->>'rating' from ppp_examki_private.review_attempt where question_id = 'q-commit') <> 'Easy' then
    raise exception 'The Easy attestation was not stored';
  end if;
  if (select easy from ppp_examki_private.review_attempt where question_id = 'q-commit-good') is not false then
    raise exception 'A non-Easy review was stored as Easy';
  end if;
end $$;

-- The pupil's own queue shows the graded ratings.
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000001', true);
set local role authenticated;
do $$
declare
  ratings text[] := (select array_agg(r->>'rating' order by r->>'rating') from jsonb_array_elements(public.examki_queue()->'reviews') r);
begin
  if ratings is distinct from array['Again', 'Easy', 'Good', 'Hard'] then raise exception 'The queue did not return the graded ratings: %', ratings; end if;
end $$;

rollback;

-- Run in a disposable local PostgreSQL/Supabase database after the migrations.
begin;

insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000001', 'one@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000002', 'two@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000003', 'three@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000004', 'four@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000005', 'five@example.invalid', now());
insert into public.site_owners (user_id)
select id from auth.users where email in ('one@example.invalid', 'two@example.invalid', 'three@example.invalid', 'four@example.invalid');

create function pg_temp.examki_mark(
  question text, id text, marks integer, marked_at timestamptz,
  source text default 'real_past_paper'
) returns jsonb language sql as $$
  select jsonb_build_object('question_id', question, 'attempt_id', id, 'subject_id', 'test-subject',
    'source_type', source, 'marks_awarded', marks, 'max_marks', 4, 'timestamp', marked_at)
$$;

insert into public.user_progress (user_id, progress)
values (
  '00000000-0000-4000-8000-000000000001',
  jsonb_build_object(
    'question_attempts', jsonb_build_array(
      pg_temp.examki_mark('corrected', 'old-miss', 1, now() - interval '5 days'),
      pg_temp.examki_mark('corrected', 'new-full', 4, now() - interval '4 days'),
      pg_temp.examki_mark('old-partial', 'partial', 2, now() - interval '3 days'),
      pg_temp.examki_mark('old-partial', 'invalid', 5, now() - interval '2 days'),
      pg_temp.examki_mark('old-zero', 'zero', 0, now() - interval '3 days'),
      pg_temp.examki_mark('already-full', 'full', 4, now() - interval '2 days'),
      pg_temp.examki_mark('legacy', null, 1, now() - interval '2 days', null) - 'attempt_id' - 'source_type',
      pg_temp.examki_mark('same-time', 'same-miss', 0, now() - interval '2 days'),
      pg_temp.examki_mark('same-time', 'same-full', 4, now() - interval '2 days'),
      pg_temp.examki_mark('generated', 'generated-miss', 0, now() - interval '2 days', 'ai_generated')
    ),
    'saved_answers', jsonb_build_array(pg_temp.examki_mark('unmarked', 'waiting', 0, now())),
    'paper_attempts', jsonb_build_array(pg_temp.examki_mark('whole-paper', 'paper-total', 0, now()))
  )
), (
  '00000000-0000-4000-8000-000000000004',
  jsonb_build_object('question_attempts', jsonb_build_array(pg_temp.examki_mark('other-owner', 'other-miss', 0, now())))
);

do $$
declare
  cohort uuid[] := array[
    '00000000-0000-4000-8000-000000000001',
    '00000000-0000-4000-8000-000000000002',
    '00000000-0000-4000-8000-000000000003'
  ]::uuid[];
  before_progress jsonb := (select progress from public.user_progress where user_id = cohort[1]);
begin
  if exists (select 1 from ppp_examki_private.member) then
    raise exception 'Installation activated Examki';
  end if;
  begin
    perform ppp_examki_private.activate(cohort || '00000000-0000-4000-8000-000000000004'::uuid);
    raise exception 'A fourth pilot member was accepted';
  exception when invalid_parameter_value then null;
  end;
  if ppp_examki_private.activate(cohort) <> 3 then raise exception 'Unexpected historical seed count'; end if;
  if ppp_examki_private.activate(cohort) <> 0 then raise exception 'Activation seeded twice'; end if;
  if (select array_agg(question_id order by question_id) from ppp_examki_private.card)
    is distinct from array['legacy','old-partial','old-zero'] then
    raise exception 'Historical seed included corrected, generated, or ungraded work';
  end if;
  if (select progress from public.user_progress where user_id = cohort[1]) is distinct from before_progress then
    raise exception 'Activation changed regular progress';
  end if;
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000001', true);
set local role authenticated;
do $$
begin
  if public.examki_status() is distinct from '{"enabled":true,"retention":75}'::jsonb then
    raise exception 'The default pilot status is wrong';
  end if;
  if jsonb_array_length(public.examki_queue()->'cards') <> 3 then raise exception 'The owner cannot read the seed'; end if;
  perform public.examki_set_retention(60);
  perform public.examki_set_retention(90);
  begin
    perform public.examki_set_retention(91);
    raise exception 'An invalid retention was accepted';
  exception when sqlstate 'PT400' then null;
  end;
  begin
    perform public.examki_prepare_review(
      '00000000-0000-4000-8000-000000000001', 'old-zero', gen_random_uuid(), 0, 4, true
    );
    raise exception 'A browser role could call the trusted scheduler RPC';
  exception when insufficient_privilege then null;
  end;
  begin
    perform * from ppp_examki_private.card;
    raise exception 'A browser role could read the underlying cards';
  exception when insufficient_privilege then null;
  end;
end $$;

-- Same normal RLS role and writes used by Practice, Build a Test and exported-test marking.
update public.user_progress set progress = jsonb_set(progress, '{question_attempts}',
  progress->'question_attempts' || jsonb_build_array(
    pg_temp.examki_mark('first-full', 'new-full', 4, clock_timestamp()),
    pg_temp.examki_mark('fresh-zero', 'fresh-zero', 0, clock_timestamp()),
    pg_temp.examki_mark('fresh-partial', 'fresh-partial', 3, clock_timestamp()),
    pg_temp.examki_mark('historical-import', 'brought-back', 0, now() - interval '1 day')
  ))
where user_id = auth.uid();

update public.user_progress set progress = jsonb_set(progress, '{question_attempts}',
  progress->'question_attempts' || jsonb_build_array(
    pg_temp.examki_mark('first-full', 'later-miss', 1, clock_timestamp()),
    pg_temp.examki_mark('fresh-zero', 'later-full', 4, clock_timestamp()),
    pg_temp.examki_mark('fresh-partial', 'fresh-partial', 3, clock_timestamp())
  ))
where user_id = auth.uid();

update public.user_progress set progress = jsonb_set(
  jsonb_set(progress, '{question_attempts,5,marks_awarded}', '3'),
  '{question_attempts,5,edited_at}', to_jsonb(clock_timestamp())
)
where user_id = auth.uid();

-- A second pilot has independent settings and gets only its own newly graded work.
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000002', true);
insert into public.user_progress (user_id, progress) values (
  auth.uid(), jsonb_build_object('question_attempts', jsonb_build_array(pg_temp.examki_mark('other-pilot', 'other-pilot-miss', 0, clock_timestamp())))
);
do $$
begin
  if public.examki_status() is distinct from '{"enabled":true,"retention":75}'::jsonb
    or jsonb_array_length(public.examki_queue()->'cards') <> 1
    or public.examki_queue()#>>'{cards,0,question_id}' <> 'other-pilot' then
    raise exception 'One pilot account can see another account’s cards or settings';
  end if;
end $$;

select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000004', true);
update public.user_progress set progress = jsonb_set(progress, '{question_attempts}',
  progress->'question_attempts' || jsonb_build_array(pg_temp.examki_mark('other-owner', 'new-other-miss', 0, clock_timestamp())))
where user_id = auth.uid();
do $$
begin
  if public.examki_status() is distinct from '{"enabled":false,"retention":null}'::jsonb then
    raise exception 'Generic site ownership enabled Examki';
  end if;
  begin
    perform public.examki_queue();
    raise exception 'An unlisted account could access Examki';
  exception when sqlstate 'PT404' then null;
  end;
  begin
    perform public.examki_set_retention(80);
    raise exception 'An unlisted account could change Examki settings';
  exception when sqlstate 'PT404' then null;
  end;
end $$;

reset role;
set local role anon;
do $$
begin
  begin
    perform public.examki_status();
    raise exception 'An anonymous account could access Examki';
  exception when insufficient_privilege then null;
  end;
end $$;

reset role;
do $$
begin
  if (select array_agg(question_id order by question_id) from ppp_examki_private.card
    where user_id = '00000000-0000-4000-8000-000000000001') is distinct from
      array['already-full','first-full','fresh-partial','fresh-zero','legacy','old-partial','old-zero'] then
    raise exception 'New capture missed an edited or newly missed question, or restored old marks';
  end if;
  if exists (select 1 from ppp_examki_private.card where user_id = '00000000-0000-4000-8000-000000000004') then
    raise exception 'An unlisted site owner was enrolled';
  end if;
end $$;

set local role service_role;
do $$
declare
  one uuid := '00000000-0000-4000-8000-000000000001';
  two uuid := '00000000-0000-4000-8000-000000000002';
  request_id uuid := gen_random_uuid();
  action jsonb;
  saved jsonb;
  review_time timestamptz;
  state jsonb;
begin
  begin
    perform public.examki_prepare_review(two, 'old-zero', gen_random_uuid(), 0, 0, true);
    raise exception 'A second pilot could review the first pilot’s card';
  exception when sqlstate 'PT404' then null;
  end;
  begin
    perform public.examki_prepare_review(one, 'old-zero', gen_random_uuid(), 0, 5, true);
    raise exception 'An out-of-range mark was accepted';
  exception when sqlstate 'PT400' then null;
  end;

  if public.examki_prepare_review(one, 'old-zero', gen_random_uuid(), 0, 4, true)->>'rating' <> 'Good'
    or public.examki_prepare_review(one, 'old-zero', gen_random_uuid(), 0, 4, false)->>'rating' <> 'Again' then
    raise exception 'Full marks must be unaided for a Good review';
  end if;
  action := public.examki_prepare_review(one, 'old-zero', request_id, 0, 3, true);
  if action->>'status' <> 'ready' or action->>'rating' <> 'Again' or action->>'retention' <> '90' then
    raise exception 'The scheduler did not receive the partial mark and persisted retention';
  end if;

  review_time := (action->>'reviewed_at')::timestamptz;
  state := jsonb_build_object('last_review', review_time, 'due', review_time + interval '1 minute', 'state', 'Learning');
  if public.examki_commit_review(one, 'old-zero', request_id, 0, 3, true, review_time, 75, 'test', state)->>'status'
    <> 'conflict' then raise exception 'Outdated scheduler settings were accepted'; end if;
  begin
    perform public.examki_commit_review(one, 'old-zero', request_id, 0, 3, true, review_time, 90, 'test', state - 'due');
    raise exception 'An invalid schedule was accepted';
  exception when sqlstate 'PT400' then null;
  end;

  saved := public.examki_commit_review(one, 'old-zero', request_id, 0, 3, true, review_time, 90, 'test', state);
  if saved->>'status' <> 'saved' or saved->>'rating' <> 'Again' or saved->>'revision' <> '1' then
    raise exception 'A graded review did not persist';
  end if;
  if public.examki_commit_review(one, 'old-zero', request_id, 0, 3, true, review_time, 90, 'test', state)
    is distinct from saved then raise exception 'An identical request did not return the same review'; end if;
  if public.examki_prepare_review(one, 'old-zero', gen_random_uuid(), 0, 3, true)->>'status' <> 'conflict' then
    raise exception 'A stale revision was accepted';
  end if;
  if public.examki_prepare_review(one, 'old-zero', gen_random_uuid(), 1, 3, true)->>'status' <> 'not_due' then
    raise exception 'A future review was accepted';
  end if;
  begin
    perform public.examki_prepare_review(one, 'old-zero', request_id, 0, 2, true);
    raise exception 'The same request ID was accepted with another grade';
  exception when sqlstate 'PT409' then null;
  end;
end $$;

reset role;
do $$
begin
  if (select count(*) from ppp_examki_private.review_attempt) <> 1
    or (select revision from ppp_examki_private.card where question_id = 'old-zero') <> 1 then
    raise exception 'Review grading and schedule did not commit exactly once';
  end if;
end $$;

-- Withdrawing access keeps the pilot member's cards and immediately closes the RPCs.
update ppp_examki_private.member set enabled = false where user_id = '00000000-0000-4000-8000-000000000001';
select set_config('request.jwt.claim.sub', '00000000-0000-4000-8000-000000000001', true);
set local role authenticated;
do $$
begin
  if (public.examki_status()->>'enabled')::boolean then raise exception 'Disabled account stayed active'; end if;
end $$;

rollback;

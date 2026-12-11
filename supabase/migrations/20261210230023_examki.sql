-- Examki is an independent, allowlisted pilot. Deploying this migration activates nobody.
create schema ppp_examki_private;
revoke all on schema ppp_examki_private from public, anon, authenticated, service_role;
grant usage on schema ppp_examki_private to authenticated, service_role;

create table ppp_examki_private.member (
  user_id uuid primary key references auth.users(id) on delete cascade,
  activated_at timestamptz not null,
  enabled boolean not null default true,
  retention integer not null default 75 check (retention between 60 and 90)
);

create table ppp_examki_private.card (
  user_id uuid not null references ppp_examki_private.member(user_id) on delete cascade,
  question_id text not null,
  subject_id text not null,
  max_marks integer not null check (max_marks between 1 and 1000),
  enrollment_attempt_id text not null,
  enrolled_at timestamptz not null,
  due_at timestamptz not null,
  revision integer not null default 0 check (revision >= 0),
  state jsonb,
  primary key (user_id, question_id)
);
create index examki_cards_by_due on ppp_examki_private.card (user_id, due_at, question_id);

create table ppp_examki_private.review_attempt (
  user_id uuid not null,
  request_id uuid not null,
  question_id text not null,
  marks integer not null,
  unaided boolean not null,
  previous_revision integer not null,
  reviewed_at timestamptz not null,
  retention integer not null,
  scheduler text not null,
  result jsonb not null,
  primary key (user_id, request_id),
  foreign key (user_id, question_id) references ppp_examki_private.card(user_id, question_id) on delete cascade
);
create index examki_reviews_by_card on ppp_examki_private.review_attempt (user_id, question_id);

alter table ppp_examki_private.member enable row level security;
alter table ppp_examki_private.card enable row level security;
alter table ppp_examki_private.review_attempt enable row level security;
revoke all on all tables in schema ppp_examki_private from public, anon, authenticated, service_role;

-- The normal progress write stays the source of practice marks. Project only the fields
-- that Examki needs and accept the stable legacy ID used by the current Data Hub.
create function ppp_examki_private.mark_time(value text) returns timestamptz
language sql stable set search_path = '' as $$
  select case when length(value) between 20 and 48
    and value ~ '^\d{4}-\d{2}-\d{2}T.*(Z|[+-]\d{2}:\d{2})$'
    and pg_input_is_valid(value, 'timestamp with time zone') then value::timestamptz end
$$;

create function ppp_examki_private.graded_attempts(attempts jsonb)
returns table (
  question_id text, subject_id text, attempt_id text, official boolean, marks integer,
  max_marks integer, marked_at timestamptz, changed_at timestamptz, attempt_order bigint
)
language sql stable set search_path = '' as $$
  with projected as (
    select entry->>'question_id' as question_id,
      case when jsonb_typeof(entry->'subject_id') = 'string' and length(entry->>'subject_id') between 1 and 100
        then entry->>'subject_id' end as subject_id,
      coalesce(nullif(entry->>'attempt_id', ''), 'att_' || (entry->>'question_id') || '_' || (entry->>'timestamp')) as attempt_id,
      coalesce(entry->>'source_type' = 'real_past_paper', true) as official,
      case when jsonb_typeof(entry->'marks_awarded') = 'number' and entry->>'marks_awarded' ~ '^\d{1,4}$'
        then (entry->>'marks_awarded')::integer end as marks,
      case when jsonb_typeof(entry->'max_marks') = 'number' and entry->>'max_marks' ~ '^\d{1,4}$'
        then (entry->>'max_marks')::integer end as max_marks,
      ppp_examki_private.mark_time(entry->>'timestamp') as marked_at,
      ppp_examki_private.mark_time(entry->>'edited_at') as edited_at,
      ordinal
    from jsonb_array_elements(case when jsonb_typeof(attempts) = 'array' then attempts else '[]'::jsonb end)
      with ordinality as items(entry, ordinal)
    where jsonb_typeof(entry->'question_id') = 'string' and length(entry->>'question_id') between 1 and 256
  )
  select question_id, subject_id, attempt_id, official, marks, max_marks, marked_at,
    greatest(marked_at, edited_at), ordinal
  from projected
  where marked_at is not null and length(attempt_id) between 1 and 512
    and max_marks between 1 and 1000 and marks between 0 and max_marks
$$;

create function ppp_examki_private.allowed(p_user_id uuid) returns boolean
language sql stable set search_path = '' as $$
  select exists (
    select 1 from ppp_examki_private.member m
    join auth.users u on u.id = m.user_id
    where m.user_id = p_user_id and m.enabled
      and u.email_confirmed_at is not null and not u.is_anonymous
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
  )
$$;

-- Calls are made in the SQL editor after independent identity verification. The lock
-- closes the gap where an existing score write could otherwise commit during backfill
-- before seeing that its owner had been activated.
create function ppp_examki_private.activate(p_verified_user_ids uuid[]) returns integer
language plpgsql set search_path = '' as $$
declare
  v_activated_at timestamptz;
  v_seeded integer;
begin
  if cardinality(p_verified_user_ids) is distinct from 3 or (
    select count(*) from auth.users u
    join public.site_owners o on o.user_id = u.id
    where u.id = any(p_verified_user_ids)
      and u.email_confirmed_at is not null and not u.is_anonymous
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
  ) <> 3 then
    raise exception 'Exactly three verified, confirmed account IDs are required' using errcode = '22023';
  end if;

  lock table public.user_progress in share row exclusive mode;
  if exists (select 1 from ppp_examki_private.member where user_id <> all(p_verified_user_ids)) then
    raise exception 'An account outside the verified cohort already exists' using errcode = '22023';
  end if;
  v_activated_at := clock_timestamp();

  with activated as (
    insert into ppp_examki_private.member (user_id, activated_at)
    select unnest(p_verified_user_ids), v_activated_at
    on conflict do nothing
    returning user_id
  ), latest as (
    select distinct on (u.user_id, a.question_id) u.user_id, a.*
    from activated m
    join public.user_progress u on u.user_id = m.user_id
    cross join lateral ppp_examki_private.graded_attempts(u.progress->'question_attempts') a
    order by u.user_id, a.question_id, a.marked_at desc, a.attempt_order desc
  )
  insert into ppp_examki_private.card
    (user_id, question_id, subject_id, max_marks, enrollment_attempt_id, enrolled_at, due_at)
  select user_id, question_id, subject_id, max_marks, attempt_id, v_activated_at, v_activated_at
  from latest where official and subject_id is not null and marks < max_marks
  on conflict do nothing;
  get diagnostics v_seeded = row_count;
  return v_seeded;
end
$$;

create function ppp_examki_private.capture_progress() returns trigger
language plpgsql security definer set search_path = '' as $$
declare
  v_previous jsonb;
  v_current jsonb := new.progress->'question_attempts';
  v_activated_at timestamptz;
  v_enrolled_at timestamptz := clock_timestamp();
begin
  if tg_op = 'UPDATE' then v_previous := old.progress->'question_attempts'; end if;
  if v_current is null or v_current is not distinct from v_previous then return new; end if;
  if not ppp_examki_private.allowed(new.user_id) then return new; end if;
  select activated_at into v_activated_at from ppp_examki_private.member where user_id = new.user_id;

  with previous as materialized (
    select question_id, attempt_id, marks, max_marks
    from ppp_examki_private.graded_attempts(v_previous)
  ), missed as (
    select distinct on (a.question_id) a.*
    from ppp_examki_private.graded_attempts(v_current) a
    where a.official and a.subject_id is not null and a.marks < a.max_marks
      and a.changed_at >= v_activated_at
      and not exists (
        select 1 from previous p
        where (p.question_id, p.attempt_id, p.marks, p.max_marks) =
              (a.question_id, a.attempt_id, a.marks, a.max_marks)
      )
    order by a.question_id, a.changed_at desc, a.attempt_order desc
  )
  insert into ppp_examki_private.card
    (user_id, question_id, subject_id, max_marks, enrollment_attempt_id, enrolled_at, due_at)
  select new.user_id, question_id, subject_id, max_marks, attempt_id, v_enrolled_at, v_enrolled_at
  from missed
  on conflict do nothing;
  return new;
end
$$;

create trigger examki_capture_progress
  after insert or update of progress on public.user_progress
  for each row execute function ppp_examki_private.capture_progress();

create function ppp_examki_private.account_status() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
  v_retention integer;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if ppp_examki_private.allowed(v_user) then
    select retention into v_retention from ppp_examki_private.member where user_id = v_user;
  end if;
  return jsonb_build_object('enabled', v_retention is not null, 'retention', v_retention);
end
$$;

create function ppp_examki_private.account_queue() returns jsonb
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
    'cards', coalesce((
      select jsonb_agg(jsonb_build_object(
        'question_id', question_id, 'subject_id', subject_id, 'max_marks', max_marks,
        'revision', revision, 'due_at', due_at
      ) order by due_at, question_id)
      from ppp_examki_private.card where user_id = v_user
    ), '[]'::jsonb)
  );
end
$$;

create function ppp_examki_private.set_retention(p_retention integer) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not ppp_examki_private.allowed(v_user) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  if p_retention is null or p_retention not between 60 and 90 then
    raise sqlstate 'PT400' using message = 'Choose a retention from 60 to 90';
  end if;
  update ppp_examki_private.member set retention = p_retention where user_id = v_user and enabled;
  if not found then raise sqlstate 'PT404' using message = 'Examki unavailable'; end if;
  return jsonb_build_object('retention', p_retention);
end
$$;

-- Only the Edge function can prepare or commit a review under a verified identity.
-- The score and unaided attestation are the review attempt. Its rating is derived here.
create function ppp_examki_private.prepare_review(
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
    'state', v_card.state
  );
end
$$;

create function ppp_examki_private.commit_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_reviewed_at timestamptz, p_retention integer,
  p_scheduler text, p_state jsonb
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_prepared jsonb;
  v_due timestamptz;
  v_result jsonb;
begin
  -- Serialize commits per pilot account, including two concurrent uses of a request ID
  -- across different questions, and hold the same retention until both writes commit.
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

-- Exposed wrappers are security invoker. The only privileged functions are in the
-- unexposed schema, and each entry point grants only its intended role.
create function public.examki_status() returns jsonb
language sql stable set search_path = '' as $$ select ppp_examki_private.account_status() $$;
create function public.examki_queue() returns jsonb
language sql stable set search_path = '' as $$ select ppp_examki_private.account_queue() $$;
create function public.examki_set_retention(p_retention integer) returns jsonb
language sql set search_path = '' as $$ select ppp_examki_private.set_retention(p_retention) $$;

create function public.examki_prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean
) returns jsonb language sql stable set search_path = '' as $$
  select ppp_examki_private.prepare_review(p_user_id, p_question_id, p_request_id,
    p_expected_revision, p_marks, p_unaided)
$$;

create function public.examki_commit_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_reviewed_at timestamptz, p_retention integer,
  p_scheduler text, p_state jsonb
) returns jsonb language sql set search_path = '' as $$
  select ppp_examki_private.commit_review(p_user_id, p_question_id, p_request_id,
    p_expected_revision, p_marks, p_unaided, p_reviewed_at, p_retention, p_scheduler, p_state)
$$;

revoke all on all functions in schema ppp_examki_private from public, anon, authenticated, service_role;
grant execute on function ppp_examki_private.account_status(), ppp_examki_private.account_queue(),
  ppp_examki_private.set_retention(integer) to authenticated;
grant execute on function ppp_examki_private.prepare_review(uuid,text,uuid,integer,integer,boolean),
  ppp_examki_private.commit_review(uuid,text,uuid,integer,integer,boolean,timestamptz,integer,text,jsonb) to service_role;

revoke all on function public.examki_status(), public.examki_queue(), public.examki_set_retention(integer),
  public.examki_prepare_review(uuid,text,uuid,integer,integer,boolean),
  public.examki_commit_review(uuid,text,uuid,integer,integer,boolean,timestamptz,integer,text,jsonb)
from public, anon, authenticated, service_role;
grant execute on function public.examki_status(), public.examki_queue(), public.examki_set_retention(integer) to authenticated;
grant execute on function public.examki_prepare_review(uuid,text,uuid,integer,integer,boolean),
  public.examki_commit_review(uuid,text,uuid,integer,integer,boolean,timestamptz,integer,text,jsonb) to service_role;

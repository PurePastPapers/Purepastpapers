-- Private, service-role-only reservations and metering for AI marking.
-- Payloads are AES-GCM ciphertext produced by the Edge Function. No raw answers
-- or model output are stored here. Developer bindings start empty by design.

create schema if not exists ppp_ai_private;
revoke all on schema ppp_ai_private from public, anon, authenticated;
grant usage on schema ppp_ai_private to service_role;

create table ppp_ai_private.developer_binding (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  created_at timestamptz not null default now(),
  constraint developer_binding_email_normalized check (email = lower(btrim(email)))
);
alter table ppp_ai_private.developer_binding enable row level security;
revoke all on ppp_ai_private.developer_binding from public, anon, authenticated, service_role;

create table ppp_ai_private.daily_usage (
  usage_day date not null,
  user_id uuid not null references auth.users(id) on delete cascade,
  claims integer not null default 0,
  reserved_input_tokens integer not null default 0,
  reserved_output_tokens integer not null default 0,
  actual_input_tokens integer not null default 0,
  actual_output_tokens integer not null default 0,
  request_count integer not null default 0,
  marked_count integer not null default 0,
  transcribed_count integer not null default 0,
  abstained_count integer not null default 0,
  failure_count integer not null default 0,
  total_elapsed_ms bigint not null default 0,
  primary key (usage_day, user_id)
);
create table ppp_ai_private.daily_global_usage (
  usage_day date primary key,
  claims integer not null default 0,
  reserved_input_tokens integer not null default 0,
  reserved_output_tokens integer not null default 0,
  actual_input_tokens integer not null default 0,
  actual_output_tokens integer not null default 0,
  request_count integer not null default 0,
  marked_count integer not null default 0,
  transcribed_count integer not null default 0,
  abstained_count integer not null default 0,
  failure_count integer not null default 0,
  total_elapsed_ms bigint not null default 0
);
create table ppp_ai_private.reservation (
  user_id uuid not null references auth.users(id) on delete cascade,
  request_key text not null check (request_key ~ '^[0-9a-f]{64}$'),
  claim_id uuid not null,
  state text not null check (state in ('busy','complete','failed')),
  created_at timestamptz not null default now(),
  lease_until timestamptz,
  cache_until timestamptz,
  retry_after timestamptz,
  attempts smallint not null default 1 check (attempts between 1 and 2),
  encrypted_payload text check (encrypted_payload is null or octet_length(encrypted_payload) <= 131072),
  primary key (user_id, request_key)
);
create index reservation_expiry_idx on ppp_ai_private.reservation (lease_until, cache_until);

-- Called by the optional pg_cron operator job. It is intentionally not granted
-- to service_role or browser roles; the job runs under its scheduling owner.
create or replace function ppp_ai_private.cleanup_expired() returns void
language plpgsql security definer set search_path = '' as $$
declare
  now_at timestamptz := statement_timestamp();
  today date := (statement_timestamp() at time zone 'UTC')::date;
begin
  update ppp_ai_private.reservation set state='failed', encrypted_payload=null,
    cache_until=null, retry_after=now_at
    where state='complete' and cache_until <= now_at;
  delete from ppp_ai_private.reservation
    where (state='busy' and lease_until < now_at - interval '1 day')
       or (state<>'busy' and coalesce(cache_until,retry_after,created_at) < now_at - interval '1 day');
  delete from ppp_ai_private.daily_usage where usage_day < today - 30;
  delete from ppp_ai_private.daily_global_usage where usage_day < today - 30;
end
$$;
revoke all on function ppp_ai_private.cleanup_expired() from public, anon, authenticated, service_role;

revoke all on ppp_ai_private.daily_usage, ppp_ai_private.daily_global_usage,
  ppp_ai_private.reservation from public, anon, authenticated, service_role;

create or replace function public.ai_marking_can_access(
  p_user_id uuid, p_email text, p_session_id uuid
) returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.role() is not distinct from 'service_role' and exists (
    select 1
    from auth.users u
    join auth.sessions s on s.user_id = u.id and s.id = p_session_id
    where u.id = p_user_id
      and lower(btrim(u.email)) = lower(btrim(p_email))
      and u.email_confirmed_at is not null
      and coalesce((to_jsonb(u)->>'is_anonymous')::boolean, false) = false
      and nullif(to_jsonb(u)->>'deleted_at', '') is null
      and (u.banned_until is null or u.banned_until <= statement_timestamp())
      and (s.not_after is null or s.not_after > statement_timestamp())
      and coalesce(to_jsonb(u)->>'email_change', '') = ''
      and (
        lower(btrim(u.email)) ~ '^[^@[:space:]]+@reachfree[.]co[.]uk$'
        or exists (
          select 1 from ppp_ai_private.developer_binding b
          where b.user_id = u.id and b.email = lower(btrim(u.email))
        )
      )
  )
$$;
revoke all on function public.ai_marking_can_access(uuid,text,uuid) from public, anon, authenticated;
grant execute on function public.ai_marking_can_access(uuid,text,uuid) to service_role;

create or replace function public.ai_marking_reserve(
  p_user_id uuid, p_email text, p_session_id uuid, p_key text
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  now_at timestamptz := statement_timestamp();
  today date := (statement_timestamp() at time zone 'UTC')::date;
  r ppp_ai_private.reservation%rowtype;
  user_claims integer;
  global_claims integer;
  claim uuid := gen_random_uuid();
begin
  if auth.role() is distinct from 'service_role' then return jsonb_build_object('status','unavailable'); end if;
  if not public.ai_marking_can_access(p_user_id,p_email,p_session_id) then
    return jsonb_build_object('status','unavailable');
  end if;
  if p_key is null or p_key !~ '^[0-9a-f]{64}$' then
    return jsonb_build_object('status','unavailable');
  end if;

  -- Serialize daily caps globally so concurrent requests cannot oversubscribe.
  perform pg_advisory_xact_lock(hashtextextended('ppp-ai-marking-daily-cap',0));
  delete from ppp_ai_private.daily_usage where usage_day < today - 30;
  delete from ppp_ai_private.daily_global_usage where usage_day < today - 30;
  update ppp_ai_private.reservation set state='failed', encrypted_payload=null,
    cache_until=null, retry_after=now_at
    where state='complete' and cache_until <= now_at;
  delete from ppp_ai_private.reservation
    where (state = 'busy' and lease_until < now_at - interval '1 day')
       or (state <> 'busy' and coalesce(cache_until,retry_after,created_at) < now_at - interval '1 day');

  select * into r from ppp_ai_private.reservation
    where user_id = p_user_id and request_key = p_key for update;
  if found then
    if r.state = 'complete' and r.cache_until > now_at then
      return jsonb_build_object('status','cached','payload',r.encrypted_payload);
    elsif r.state = 'busy' and r.lease_until > now_at then
      return jsonb_build_object('status','busy');
    elsif r.state = 'failed' and r.retry_after > now_at then
      return jsonb_build_object('status','busy');
    elsif r.attempts >= 2 then
      return jsonb_build_object('status','quota');
    end if;
  end if;

  insert into ppp_ai_private.daily_usage (usage_day,user_id) values (today,p_user_id)
    on conflict do nothing;
  insert into ppp_ai_private.daily_global_usage (usage_day) values (today)
    on conflict do nothing;
  select claims into user_claims from ppp_ai_private.daily_usage where usage_day=today and user_id=p_user_id for update;
  select claims into global_claims from ppp_ai_private.daily_global_usage where usage_day=today for update;
  if user_claims >= 5 or global_claims >= 100 then return jsonb_build_object('status','quota'); end if;
  if exists (select 1 from ppp_ai_private.daily_usage where usage_day=today and user_id=p_user_id
      and (reserved_input_tokens >= 60000 or reserved_output_tokens >= 10000))
     or exists (select 1 from ppp_ai_private.daily_global_usage where usage_day=today
      and (reserved_input_tokens >= 1200000 or reserved_output_tokens >= 200000)) then
    return jsonb_build_object('status','quota');
  end if;

  update ppp_ai_private.daily_usage set claims=claims+1,
    reserved_input_tokens=reserved_input_tokens+12000,
    reserved_output_tokens=reserved_output_tokens+2000 where usage_day=today and user_id=p_user_id;
  update ppp_ai_private.daily_global_usage set claims=claims+1,
    reserved_input_tokens=reserved_input_tokens+12000,
    reserved_output_tokens=reserved_output_tokens+2000 where usage_day=today;
  if r.user_id is null then
    insert into ppp_ai_private.reservation(user_id,request_key,claim_id,state,lease_until)
      values (p_user_id,p_key,claim,'busy',now_at+interval '60 seconds');
  else
    update ppp_ai_private.reservation set claim_id=claim,state='busy',created_at=now_at,
      lease_until=now_at+interval '60 seconds',cache_until=null,retry_after=null,
      attempts=attempts+1,encrypted_payload=null
      where user_id=p_user_id and request_key=p_key;
  end if;
  return jsonb_build_object('status','ready','claim',claim);
end
$$;
revoke all on function public.ai_marking_reserve(uuid,text,uuid,text) from public, anon, authenticated;
grant execute on function public.ai_marking_reserve(uuid,text,uuid,text) to service_role;

create or replace function public.ai_marking_complete(
  p_user_id uuid, p_key text, p_claim uuid, p_payload text,
  p_input_tokens integer, p_output_tokens integer, p_elapsed_ms integer, p_outcome text
) returns boolean
language plpgsql security definer set search_path = '' as $$
declare
  now_at timestamptz := statement_timestamp();
  today date;
  reserved_at timestamptz;
  success boolean := p_outcome in ('marked','transcribed','abstained')
    and p_payload is not null and octet_length(p_payload) between 1 and 131072
    and p_input_tokens between 0 and 12000 and p_output_tokens between 0 and 2000
    and p_elapsed_ms between 0 and 120000;
  changed integer;
begin
  if auth.role() is distinct from 'service_role' or p_key !~ '^[0-9a-f]{64}$' then return false; end if;
  update ppp_ai_private.reservation set state=case when success then 'complete' else 'failed' end,
    encrypted_payload=case when success then p_payload else null end,
    cache_until=case when success then now_at+interval '15 minutes' else null end,
    retry_after=case when success then null else now_at+interval '60 seconds' end,
    lease_until=null
    where user_id=p_user_id and request_key=p_key and claim_id=p_claim
      and state='busy' and lease_until > now_at
    returning created_at into reserved_at;
  get diagnostics changed = row_count;
  if changed = 0 then return false; end if;
  today := (reserved_at at time zone 'UTC')::date;
  update ppp_ai_private.daily_usage set
    actual_input_tokens=actual_input_tokens+case when success then p_input_tokens else greatest(0,least(coalesce(p_input_tokens,0),12000)) end,
    actual_output_tokens=actual_output_tokens+case when success then p_output_tokens else greatest(0,least(coalesce(p_output_tokens,0),2000)) end,
    request_count=request_count+1,
    marked_count=marked_count+case when p_outcome='marked' and success then 1 else 0 end,
    transcribed_count=transcribed_count+case when p_outcome='transcribed' and success then 1 else 0 end,
    abstained_count=abstained_count+case when p_outcome='abstained' and success then 1 else 0 end,
    failure_count=failure_count+case when success then 0 else 1 end,
    total_elapsed_ms=total_elapsed_ms+greatest(0,least(coalesce(p_elapsed_ms,0),120000))
    where usage_day=today and user_id=p_user_id;
  update ppp_ai_private.daily_global_usage set
    actual_input_tokens=actual_input_tokens+case when success then p_input_tokens else greatest(0,least(coalesce(p_input_tokens,0),12000)) end,
    actual_output_tokens=actual_output_tokens+case when success then p_output_tokens else greatest(0,least(coalesce(p_output_tokens,0),2000)) end,
    request_count=request_count+1,
    marked_count=marked_count+case when p_outcome='marked' and success then 1 else 0 end,
    transcribed_count=transcribed_count+case when p_outcome='transcribed' and success then 1 else 0 end,
    abstained_count=abstained_count+case when p_outcome='abstained' and success then 1 else 0 end,
    failure_count=failure_count+case when success then 0 else 1 end,
    total_elapsed_ms=total_elapsed_ms+greatest(0,least(coalesce(p_elapsed_ms,0),120000)) where usage_day=today;
  return success;
end
$$;
revoke all on function public.ai_marking_complete(uuid,text,uuid,text,integer,integer,integer,text) from public, anon, authenticated;
grant execute on function public.ai_marking_complete(uuid,text,uuid,text,integer,integer,integer,text) to service_role;

create or replace function public.ai_marking_cached(p_user_id uuid, p_key text) returns text
language plpgsql security definer set search_path = '' as $$
declare result text;
begin
  if auth.role() is distinct from 'service_role' or p_key !~ '^[0-9a-f]{64}$' then return null; end if;
  update ppp_ai_private.reservation set state='failed', encrypted_payload=null,
    cache_until=null, retry_after=statement_timestamp()
    where user_id=p_user_id and request_key=p_key and state='complete'
      and cache_until <= statement_timestamp();
  select encrypted_payload into result from ppp_ai_private.reservation
   where user_id=p_user_id and request_key=p_key and state='complete'
     and cache_until > statement_timestamp();
  return result;
end
$$;
revoke all on function public.ai_marking_cached(uuid,text) from public, anon, authenticated;
grant execute on function public.ai_marking_cached(uuid,text) to service_role;

-- Give an approved account enough requests to mark a typical complete test,
-- including handwriting transcription. Preserve the shared daily budget.

create or replace function public.ai_marking_reserve(
  p_user_id uuid, p_email text, p_session_id uuid, p_key text
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  now_at timestamptz := statement_timestamp();
  today date := (statement_timestamp() at time zone 'UTC')::date;
  r ppp_ai_private.reservation%rowtype;
  user_request_limit constant integer := 50;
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
      return jsonb_build_object('status','unavailable');
    end if;
  end if;

  insert into ppp_ai_private.daily_usage (usage_day,user_id) values (today,p_user_id)
    on conflict do nothing;
  insert into ppp_ai_private.daily_global_usage (usage_day) values (today)
    on conflict do nothing;
  select claims into user_claims from ppp_ai_private.daily_usage where usage_day=today and user_id=p_user_id for update;
  select claims into global_claims from ppp_ai_private.daily_global_usage where usage_day=today for update;
  if user_claims >= user_request_limit or global_claims >= 100 then return jsonb_build_object('status','quota'); end if;
  if exists (select 1 from ppp_ai_private.daily_usage where usage_day=today and user_id=p_user_id
      and (reserved_input_tokens >= user_request_limit * 12000 or reserved_output_tokens >= user_request_limit * 2000))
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

-- Reserve the expanded output budget for extended essays. The original
-- reservation still performs authorisation, deduplication, and base metering.
create function public.ai_marking_reserve(
  p_user_id uuid, p_email text, p_session_id uuid, p_key text, p_output_token_limit integer
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (statement_timestamp() at time zone 'UTC')::date;
  reservation jsonb;
begin
  if auth.role() is distinct from 'service_role' or p_output_token_limit is distinct from 5000 then
    return jsonb_build_object('status', 'unavailable');
  end if;
  reservation := public.ai_marking_reserve(p_user_id, p_email, p_session_id, p_key);
  if reservation->>'status' = 'ready' then
    update ppp_ai_private.daily_usage set reserved_output_tokens = reserved_output_tokens + (p_output_token_limit - 2000)
      where usage_day = today and user_id = p_user_id;
    update ppp_ai_private.daily_global_usage set reserved_output_tokens = reserved_output_tokens + (p_output_token_limit - 2000)
      where usage_day = today;
  end if;
  return reservation;
end
$$;
revoke all on function public.ai_marking_reserve(uuid,text,uuid,text,integer) from public, anon, authenticated;
grant execute on function public.ai_marking_reserve(uuid,text,uuid,text,integer) to service_role;

-- Measure the full Responses API output budget, including reasoning tokens.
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
    and p_input_tokens between 0 and 12000 and p_output_tokens between 0 and 5000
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
    actual_output_tokens=actual_output_tokens+case when success then p_output_tokens else greatest(0,least(coalesce(p_output_tokens,0),5000)) end,
    request_count=request_count+1,
    marked_count=marked_count+case when p_outcome='marked' and success then 1 else 0 end,
    transcribed_count=transcribed_count+case when p_outcome='transcribed' and success then 1 else 0 end,
    abstained_count=abstained_count+case when p_outcome='abstained' and success then 1 else 0 end,
    failure_count=failure_count+case when success then 0 else 1 end,
    total_elapsed_ms=total_elapsed_ms+greatest(0,least(coalesce(p_elapsed_ms,0),120000))
    where usage_day=today and user_id=p_user_id;
  update ppp_ai_private.daily_global_usage set
    actual_input_tokens=actual_input_tokens+case when success then p_input_tokens else greatest(0,least(coalesce(p_input_tokens,0),12000)) end,
    actual_output_tokens=actual_output_tokens+case when success then p_output_tokens else greatest(0,least(coalesce(p_output_tokens,0),5000)) end,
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

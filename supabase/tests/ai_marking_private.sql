-- Run after the AI marking migration in a disposable/local Supabase database.
-- Every insert, setting and function call is rolled back at the end.
begin;

insert into auth.users (id,email,email_confirmed_at,is_anonymous,banned_until)
values ('00000000-0000-4000-8000-000000000031','fixture@reachfree.co.uk',now(),false,null),
       ('00000000-0000-4000-8000-000000000032','fixture@outside.example',now(),false,null),
       ('00000000-0000-4000-8000-000000000033','fixture@reachfree.co.uk',null,false,null);
insert into auth.sessions (id,user_id,not_after) values
  ('00000000-0000-4000-8000-000000000041','00000000-0000-4000-8000-000000000031',null),
  ('00000000-0000-4000-8000-000000000042','00000000-0000-4000-8000-000000000032',null),
  ('00000000-0000-4000-8000-000000000043','00000000-0000-4000-8000-000000000033',null);

create function pg_temp.service_claims() returns void language sql as $$
  select set_config('request.jwt.claim.role','service_role',true)
$$;
create function pg_temp.school_id() returns uuid language sql as $$
  select '00000000-0000-4000-8000-000000000031'::uuid
$$;
create function pg_temp.session_id() returns uuid language sql as $$
  select '00000000-0000-4000-8000-000000000041'::uuid
$$;

-- Browser roles cannot invoke any privileged RPC or read private state.
set local role anon;
do $$ begin
  assert not has_function_privilege(current_user,'public.ai_marking_can_access(uuid,text,uuid)','execute');
  assert not has_function_privilege(current_user,'public.ai_marking_reserve(uuid,text,uuid,text)','execute');
  assert not has_function_privilege(current_user,'public.ai_marking_complete(uuid,text,uuid,text,integer,integer,integer,text)','execute');
  assert not has_function_privilege(current_user,'public.ai_marking_cached(uuid,text)','execute');
  assert not has_schema_privilege(current_user,'ppp_ai_private','usage');
end $$;
reset role;

select pg_temp.service_claims();
do $$ begin
  assert public.ai_marking_can_access(pg_temp.school_id(),'FIXTURE@REACHFREE.CO.UK',pg_temp.session_id());
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@outside.example',pg_temp.session_id());
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@reachfree.co.uk','00000000-0000-4000-8000-000000000042');
  assert not public.ai_marking_can_access('00000000-0000-4000-8000-000000000033','fixture@reachfree.co.uk','00000000-0000-4000-8000-000000000043');
  assert not public.ai_marking_can_access(pg_temp.school_id(),'reachfree.co.uk',pg_temp.session_id());
end $$;

-- No unconfirmed/pending-email/banned/deleted identity, wrong session, or lookalike domain.
update auth.users set email='fixture@subreachfree.co.uk' where id=pg_temp.school_id();
do $$ begin
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@subreachfree.co.uk',pg_temp.session_id());
end $$;
update auth.users set email='fixture@reachfree.co.uk@outside.example' where id=pg_temp.school_id();
do $$ begin
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@reachfree.co.uk@outside.example',pg_temp.session_id());
end $$;
update auth.users set email='fixture@reachfree.co.uk' where id=pg_temp.school_id();
update auth.users set email_change='replacement@reachfree.co.uk' where id=pg_temp.school_id();
do $$ begin
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id());
end $$;
update auth.users set email_change='' where id=pg_temp.school_id();
update auth.users set banned_until=now()+interval '1 day' where id=pg_temp.school_id();
do $$ begin
  assert not public.ai_marking_can_access(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id());
end $$;
update auth.users set banned_until=null where id=pg_temp.school_id();

-- A legacy developer binding grants no role. Staff removal takes effect on the same session.
insert into ppp_ai_private.developer_binding(user_id,email)
values ('00000000-0000-4000-8000-000000000032','fixture@outside.example');
do $$ begin
  assert not public.ai_marking_can_access('00000000-0000-4000-8000-000000000032','fixture@outside.example','00000000-0000-4000-8000-000000000042');
  insert into ppp_teacher_private.staff(user_id) values ('00000000-0000-4000-8000-000000000032');
  assert public.ai_marking_can_access('00000000-0000-4000-8000-000000000032',' FIXTURE@OUTSIDE.EXAMPLE ','00000000-0000-4000-8000-000000000042');
  delete from ppp_teacher_private.staff where user_id='00000000-0000-4000-8000-000000000032';
  assert not public.ai_marking_can_access('00000000-0000-4000-8000-000000000032','fixture@outside.example','00000000-0000-4000-8000-000000000042');
  assert not public.ai_marking_can_access('00000000-0000-4000-8000-000000000032','other@outside.example','00000000-0000-4000-8000-000000000042');
end $$;

-- Only a current role counts. Owners are also granted Teacher Terminal staff
-- by the existing owner trigger, so remove the fixture's staff row to isolate the owner check.
insert into public.site_owners(user_id) values ('00000000-0000-4000-8000-000000000032');
delete from ppp_teacher_private.staff where user_id = '00000000-0000-4000-8000-000000000032';
do $$ begin
  assert public.ai_marking_can_access('00000000-0000-4000-8000-000000000032','fixture@outside.example','00000000-0000-4000-8000-000000000042');
end $$;
delete from public.site_owners where user_id = '00000000-0000-4000-8000-000000000032';
do $$ begin
  assert not public.ai_marking_can_access('00000000-0000-4000-8000-000000000032','fixture@outside.example','00000000-0000-4000-8000-000000000042');
end $$;

-- HMAC-like fixture key and ciphertext fixture (never plaintext answer/model text).
do $$
declare
  k text := repeat('a',64);
  c uuid;
  result jsonb;
begin
  result := public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k);
  assert result->>'status' = 'ready';
  c := (result->>'claim')::uuid;
  assert public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k)->>'status' = 'busy';
  assert public.ai_marking_complete(pg_temp.school_id(),k,c,'AES-GCM:synthetic-ciphertext',600,150,420,'marked');
  assert public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k)->>'status' = 'cached';
  assert public.ai_marking_cached(pg_temp.school_id(),k) = 'AES-GCM:synthetic-ciphertext';
  assert not public.ai_marking_complete(pg_temp.school_id(),k,gen_random_uuid(),'AES-GCM:wrong-claim',1,1,1,'marked');
  assert (select claims=1 and request_count=1 and marked_count=1 and actual_input_tokens=600
    from ppp_ai_private.daily_usage where user_id=pg_temp.school_id());
  assert (select claims=1 and request_count=1 and actual_output_tokens=150
    from ppp_ai_private.daily_global_usage);
  update ppp_ai_private.reservation set cache_until=now()-interval '1 second'
    where user_id=pg_temp.school_id() and request_key=k;
  insert into ppp_ai_private.daily_usage(usage_day,user_id)
    values ((now() at time zone 'UTC')::date-31,pg_temp.school_id());
  insert into ppp_ai_private.daily_global_usage(usage_day)
    values ((now() at time zone 'UTC')::date-31);
  perform ppp_ai_private.cleanup_expired();
  assert public.ai_marking_cached(pg_temp.school_id(),k) is null;
  assert (select encrypted_payload is null and state='failed'
    from ppp_ai_private.reservation where user_id=pg_temp.school_id() and request_key=k);
  assert not exists (select 1 from ppp_ai_private.daily_usage
    where user_id=pg_temp.school_id() and usage_day < (now() at time zone 'UTC')::date-30);
  assert not exists (select 1 from ppp_ai_private.daily_global_usage
    where usage_day < (now() at time zone 'UTC')::date-30);
end $$;

-- Failed call stores no payload, respects cool-down and only permits one retry.
do $$
declare
  k text := repeat('b',64);
  c uuid;
  result jsonb;
begin
  result := public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k);
  assert result->>'status' = 'ready';
  c := (result->>'claim')::uuid;
  assert not public.ai_marking_complete(pg_temp.school_id(),k,c,null,0,0,500,'failure');
  assert public.ai_marking_cached(pg_temp.school_id(),k) is null;
  assert public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k)->>'status' = 'busy';
end $$;

-- Simulate the first failure cooldown expiring; retry gets a fresh claim and old claims cannot finish it.
update ppp_ai_private.reservation set retry_after=now()-interval '1 second'
where request_key=repeat('b',64);
do $$
declare k text:=repeat('b',64); old_claim uuid; new_claim uuid; result jsonb;
begin
  select claim_id into old_claim from ppp_ai_private.reservation where request_key=k;
  result:=public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k);
  assert result->>'status'='ready';
  new_claim:=(result->>'claim')::uuid;
  assert new_claim<>old_claim;
  assert not public.ai_marking_complete(pg_temp.school_id(),k,old_claim,'AES-GCM:stale',1,1,1,'marked');
  assert public.ai_marking_complete(pg_temp.school_id(),k,new_claim,null,0,0,100,'failure') is false;
  update ppp_ai_private.reservation set retry_after=now()-interval '1 second' where request_key=k;
  assert public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k)->>'status'='unavailable';
end $$;

-- Requests beyond the former per-user daily cap remain available and metered.
do $$
declare n integer; k text; result jsonb;
begin
  for n in 1..48 loop
    k:=lpad(to_hex(n),64,'0');
    result:=public.ai_marking_reserve(pg_temp.school_id(),'fixture@reachfree.co.uk',pg_temp.session_id(),k);
    assert result->>'status'='ready';
  end loop;
  assert (select claims=51 from ppp_ai_private.daily_usage where user_id=pg_temp.school_id());
end $$;

-- The former shared daily cap also does not block an eligible user, and the
-- global counter still records the claim.
insert into ppp_teacher_private.staff(user_id) values ('00000000-0000-4000-8000-000000000032');
update ppp_ai_private.daily_global_usage set claims=100 where usage_day=(now() at time zone 'UTC')::date;
do $$ begin
  assert public.ai_marking_reserve('00000000-0000-4000-8000-000000000032',
    'fixture@outside.example','00000000-0000-4000-8000-000000000042',repeat('c',64))->>'status'='ready';
  assert (select claims=101 from ppp_ai_private.daily_global_usage where usage_day=(now() at time zone 'UTC')::date);
end $$;

rollback;

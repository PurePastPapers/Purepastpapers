-- Use a throwaway database and synthetic identities.
begin;
insert into auth.users (id, email, email_confirmed_at) values
  ('00000000-0000-4000-8000-000000000001', 'summary-owner@example.invalid', now()),
  ('00000000-0000-4000-8000-000000000002', 'summary-other@example.invalid', now());
insert into public.user_progress (user_id, progress) values
('00000000-0000-4000-8000-000000000001', '{
  "enrolled_subjects":["biology"],
  "question_attempts":[{"question_id":"q1","timestamp":"2026-04-13T18:00:00Z","marks_awarded":1,"max_marks":5,"answer":"SECRET_ANSWER"}]
}'),
('00000000-0000-4000-8000-000000000002', '{"enrolled_subjects":["OTHER_PRIVATE"]}');

create function pg_temp.header(value text) returns text language sql as $$
  select set_config('request.headers', case when value is null then '{}' else jsonb_build_object('x-summary-key', value)::text end, true)
$$;
create function pg_temp.denied() returns void language plpgsql as $$
begin
  perform public.study_summary_by_key('2026-04-13', '2026-04-13');
  raise exception 'Expected access denial';
exception when sqlstate 'PT404' then
  assert sqlerrm = 'Study summary unavailable';
end
$$;

-- API roles reach only the keyed RPC; the key table, issuer and projection stay private.
do $$ begin
  assert has_function_privilege('anon', 'public.study_summary_by_key(date,date)', 'execute');
  assert not has_function_privilege('anon', 'ppp_study_private.issue_read_key()', 'execute');
  assert not has_function_privilege('authenticated', 'ppp_study_private.issue_read_key()', 'execute');
  assert not has_function_privilege('service_role', 'ppp_study_private.issue_read_key()', 'execute');
  assert not has_function_privilege('authenticated', 'ppp_study_private.summary_for(uuid,date,date)', 'execute');
  assert not has_function_privilege('service_role', 'ppp_study_private.summary_for(uuid,date,date)', 'execute');
  assert not has_table_privilege('authenticated', 'ppp_study_private.read_key', 'select');
  assert not has_table_privilege('service_role', 'ppp_study_private.read_key', 'select');
end $$;

-- No binding: a key cannot be issued.
do $$ begin
  perform ppp_study_private.issue_read_key();
  raise exception 'Expected issue to fail without a binding';
exception when raise_exception then
  assert sqlerrm like 'Activate the owner binding first%';
end $$;

insert into ppp_study_private.owner_binding (user_id,email_salt,email_fingerprint)
select id, id, sha256(convert_to(id::text || ':' || email,'UTF8'))
from auth.users where email = 'summary-owner@example.invalid';
create temp table issued as select ppp_study_private.issue_read_key() as k;
grant select on issued to anon;
do $$ begin
  assert (select k ~ '^[0-9a-f]{64}$' from issued);
  assert (select key_hash = sha256(convert_to((select k from issued), 'UTF8')) from ppp_study_private.read_key);
  assert (select count(*) = 1 from ppp_study_private.read_key);
end $$;

set local role anon;
select pg_temp.header(null); select pg_temp.denied();
select pg_temp.header('not-a-key'); select pg_temp.denied();
select pg_temp.header(repeat('a', 64)); select pg_temp.denied();
select pg_temp.header(upper((select k from issued))); select pg_temp.denied();
select pg_temp.header((select k from issued));
do $$
declare
  summary jsonb := public.study_summary_by_key('2026-04-13', '2026-04-13');
begin
  assert current_setting('response.headers') like '%private, no-store%';
  assert summary->'enrolled' = '["biology"]';
  assert jsonb_array_length(summary->'activity') = 1;
  assert summary->'activity'->0->>'question_id' = 'q1';
  assert summary::text not like '%SECRET%' and summary::text not like '%OTHER_PRIVATE%';
  -- Same date validation as the signed-in summary.
  begin
    perform public.study_summary_by_key('2026-04-13', '2026-04-12');
    raise exception 'Expected range error';
  exception when sqlstate 'PT400' then null;
  end;
end $$;
reset role;
do $$ begin
  assert (select last_used_at is not null from ppp_study_private.read_key);
end $$;

-- An email change on the bound account stops the key.
update auth.users set email = 'changed@example.invalid' where id = '00000000-0000-4000-8000-000000000001';
set local role anon;
select pg_temp.denied();
reset role;
update auth.users set email = 'summary-owner@example.invalid' where id = '00000000-0000-4000-8000-000000000001';

-- A banned or unconfirmed owner is refused.
update auth.users set banned_until = now() + interval '1 day' where id = '00000000-0000-4000-8000-000000000001';
set local role anon; select pg_temp.denied(); reset role;
update auth.users set banned_until = null, email_confirmed_at = null where id = '00000000-0000-4000-8000-000000000001';
set local role anon; select pg_temp.denied(); reset role;
update auth.users set email_confirmed_at = now() where id = '00000000-0000-4000-8000-000000000001';

-- Issuing a new key revokes the old one.
create temp table replaced as select ppp_study_private.issue_read_key() as k;
grant select on replaced to anon;
set local role anon;
select pg_temp.denied();
select pg_temp.header((select k from replaced));
do $$ begin assert public.study_summary_by_key('2026-04-13', '2026-04-13') is not null; end $$;
reset role;

-- Deleting the binding revokes the key.
delete from ppp_study_private.owner_binding;
set local role anon; select pg_temp.denied(); reset role;
rollback;

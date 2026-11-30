-- OPTIONAL OPERATOR STEP. Run in Supabase SQL Editor only when enabling the
-- AI marking beta. The application migration does not install pg_cron or
-- schedule background work. This named schedule is safe to rerun.

create extension if not exists pg_cron with schema pg_catalog;

do $$
declare function_owner text;
begin
  select pg_get_userbyid(proowner) into function_owner
  from pg_catalog.pg_proc
  where oid = 'ppp_ai_private.cleanup_expired()'::regprocedure;
  if current_user <> function_owner then
    raise exception 'Run this setup as the owner of ppp_ai_private.cleanup_expired() (Supabase SQL Editor uses postgres).';
  end if;
end
$$;

select cron.schedule(
  'ppp-ai-marking-retention',
  '*/5 * * * *',
  'select ppp_ai_private.cleanup_expired();'
);

-- Verify exactly one active job exists and is owned by the SQL Editor role.
select jobid, jobname, schedule, command, database, username, active
from cron.job
where jobname = 'ppp-ai-marking-retention';

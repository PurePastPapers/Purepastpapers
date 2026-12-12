-- Defence in depth: enable RLS on the 4 remaining ppp_*_private tables
-- so every table in ppp_*_private has RLS enabled with zero policies.
-- All callers are security definer RPCs or service_role, which bypass RLS.
alter table ppp_ai_private.daily_global_usage enable row level security;
alter table ppp_ai_private.daily_usage enable row level security;
alter table ppp_ai_private.reservation enable row level security;
alter table ppp_study_private.owner_binding enable row level security;

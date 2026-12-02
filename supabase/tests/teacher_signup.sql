-- Disposable database only. Synthetic identities; everything rolls back.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at,email_confirmed_at) values
 ('00000000-0000-4000-8000-000000000501','authenticated','authenticated','owner@example.invalid','{}','{"display_name":"Owner"}',now(),now(),now()),
 ('00000000-0000-4000-8000-000000000502','authenticated','authenticated','Teacher@ReachFree.co.uk','{}','{"display_name":"Priya"}',now(),now(),now()),
 ('00000000-0000-4000-8000-000000000503','authenticated','authenticated','personal@example.invalid','{}','{}',now(),now(),now()),
 ('00000000-0000-4000-8000-000000000504','authenticated','authenticated','unconfirmed@reachfree.co.uk','{}','{}',now(),now(),null);
insert into public.site_owners(user_id) values ('00000000-0000-4000-8000-000000000501');
-- Records notifications so the test can see them (the real push lives in the notifications migration).
create schema if not exists ppp_notify_private;
create table if not exists ppp_notify_private.test_sent(user_id uuid, kind text, data jsonb, dedupe text);
create or replace function ppp_notify_private.push(p_user uuid, p_kind text, p_data jsonb, p_dedupe text default null, p_refresh boolean default false) returns text
language sql security definer set search_path = '' as $$ insert into ppp_notify_private.test_sent values (p_user, p_kind, p_data, p_dedupe) returning 'sent' $$;
grant usage on schema ppp_notify_private to authenticated;
grant select on ppp_notify_private.test_sent to authenticated;

set local role authenticated;
-- A pupil with a personal email cannot ask, and cannot read the owners' list.
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000503',true);
do $$ begin
 begin perform public.teacher_apply('{"full_name":"X","school_id":"reach","school_email":"personal@example.invalid","teaching":[{"level":"GCSE"}]}'); raise exception 'Wrong domain accepted'; exception when sqlstate 'PT400' then null; end;
 begin perform public.teacher_apply('{"full_name":"X","school_id":"reach","school_email":"someone@reachfree.co.uk","teaching":[{"level":"GCSE"}]}'); raise exception 'Someone else''s school email accepted'; exception when sqlstate 'PT403' then null; end;
 begin perform public.teacher_apply('{"full_name":"X","school_id":"nowhere","school_email":"a@reachfree.co.uk","teaching":[{"level":"GCSE"}]}'); raise exception 'Non-partner school accepted'; exception when sqlstate 'PT400' then null; end;
 begin perform public.owner_teacher_requests(); raise exception 'Pupil can list requests'; exception when sqlstate 'PT403' then null; end;
 begin perform * from ppp_teacher_private.applications; raise exception 'Applications table exposed'; exception when insufficient_privilege then null; end;
end $$;
-- An unconfirmed school email does not count.
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000504',true);
do $$ begin
 begin perform public.teacher_apply('{"full_name":"U","school_id":"reach","school_email":"unconfirmed@reachfree.co.uk","teaching":[{"level":"GCSE"}]}'); raise exception 'Unconfirmed email accepted'; exception when sqlstate 'PT403' then null; end;
end $$;
-- A Reach teacher asks, teaching two levels.
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000502',true);
do $$ declare r jsonb; begin
 r := public.teacher_apply('{"full_name":" Ms Patel ","school_id":"reach","school_email":"teacher@reachfree.co.uk","teaching":[{"level":"GCSE","subjects":"Psychology"},{"level":"A-level","subjects":"Psychology, Sociology"}]}');
 if r->>'status' <> 'pending' or r->>'full_name' <> 'Ms Patel' or jsonb_array_length(r->'teaching') <> 2 or not (r->>'email_checked')::boolean then raise exception 'Bad application %', r; end if;
 if (public.teacher_application_status()->>'id') <> r->>'id' then raise exception 'Status does not return the request'; end if;
 begin perform public.teacher_apply('{"full_name":"Again","school_id":"reach","school_email":"teacher@reachfree.co.uk","teaching":[{"level":"GCSE"}]}'); raise exception 'Second pending request accepted'; exception when sqlstate 'PT409' then null; end;
 if not exists (select 1 from ppp_notify_private.test_sent where user_id = '00000000-0000-4000-8000-000000000501' and kind = 'teacher_request') then raise exception 'Owner not notified'; end if;
 if (public.teacher_status()->>'is_teacher')::boolean then raise exception 'Teacher before approval'; end if;
end $$;
-- The owner sees it and approves.
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000501',true);
do $$ declare list jsonb; id uuid; begin
 list := public.owner_teacher_requests();
 if jsonb_array_length(list) <> 1 or list->0->>'account_name' <> 'Priya' then raise exception 'Owner list wrong %', list; end if;
 id := (list->0->>'id')::uuid;
 list := public.owner_decide_teacher_request(id, 'approved');
 if list->0->>'status' <> 'approved' or list->0->>'decided_by_name' <> 'Owner' then raise exception 'Not approved %', list; end if;
 begin perform public.owner_decide_teacher_request(id, 'declined', 'x'); raise exception 'Answered twice'; exception when sqlstate 'PT409' then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000502',true);
do $$ begin
 if not (public.teacher_status()->>'is_teacher')::boolean then raise exception 'Approval did not make a teacher'; end if;
 if not exists (select 1 from ppp_notify_private.test_sent where user_id = '00000000-0000-4000-8000-000000000502' and kind = 'teacher_approved') then raise exception 'Teacher not notified'; end if;
 begin perform public.teacher_apply('{"full_name":"Again","school_id":"reach","school_email":"teacher@reachfree.co.uk","teaching":[{"level":"GCSE"}]}'); raise exception 'Staff can ask again'; exception when sqlstate 'PT409' then null; end;
end $$;
rollback;

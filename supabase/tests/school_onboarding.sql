-- Disposable database only. Synthetic identities; everything rolls back.
-- New schools and the two pipelines: site owners add a school and approve its first senior
-- leader; that school's SLT then approve, promote and remove their own staff, and nobody else's.
begin;
insert into auth.users(id,aud,role,email,email_confirmed_at,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('18000000-0000-4000-8000-000000000001','authenticated','authenticated','owner@example.invalid',now(),'{}','{"display_name":"Owner"}',now(),now()),
 ('18000000-0000-4000-8000-000000000002','authenticated','authenticated','reach.slt@example.invalid',now(),'{}','{"display_name":"Reach SLT"}',now(),now()),
 ('18000000-0000-4000-8000-000000000003','authenticated','authenticated','reach.teacher@example.invalid',now(),'{}','{"display_name":"Reach Teacher"}',now(),now()),
 ('18000000-0000-4000-8000-000000000004','authenticated','authenticated','head@elm.example.invalid',now(),'{}','{"display_name":"Elm Head"}',now(),now()),
 ('18000000-0000-4000-8000-000000000005','authenticated','authenticated','teacher@elm.example.invalid',now(),'{}','{"display_name":"Elm Teacher"}',now(),now()),
 ('18000000-0000-4000-8000-000000000006','authenticated','authenticated','pupil@example.invalid',now(),'{}','{"display_name":"Pupil"}',now(),now());
insert into public.site_owners(user_id) values ('18000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.staff(user_id, school_id, role) values
 ('18000000-0000-4000-8000-000000000002','reach','slt'),('18000000-0000-4000-8000-000000000003','reach','teacher');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
create function pg_temp.bells(u text) returns integer language sql security definer as $$
  select count(*)::integer from ppp_notify_private.notification where user_id = u::uuid and kind = 'teacher_request' $$;
grant execute on function pg_temp.bells(text) to authenticated;
set local role authenticated;

-- Only site owners add schools; personal email providers and taken domains are refused.
select pg_temp.claim('18000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.owner_add_school('Elm Academy','elm.example.invalid'); raise exception 'SLT added a school'; exception when sqlstate 'PT403' then null; end;
end $$;
select pg_temp.claim('18000000-0000-4000-8000-000000000001');
do $$ declare l jsonb; begin
 begin perform public.owner_add_school('Gmail School','gmail.com'); raise exception 'Personal provider accepted'; exception when sqlstate 'PT400' then null; end;
 begin perform public.owner_add_school('Copy of Reach','reachfree.co.uk'); raise exception 'Taken domain accepted'; exception when sqlstate 'PT409' then null; end;
 begin perform public.owner_add_school('','elm.example.invalid'); raise exception 'Empty name accepted'; exception when sqlstate 'PT400' then null; end;
 l := public.owner_add_school('Elm Academy','@WWW.Elm.Example.Invalid');
 if not l @> '[{"id":"elm-academy","name":"Elm Academy","domain":"elm.example.invalid"}]' then raise exception 'School not added: %', l; end if;
 l := public.owner_add_school('Elm Academy','elm2.example.invalid');
 if not l @> '[{"id":"elm-academy-2"}]' then raise exception 'Same name did not get a new id: %', l; end if;
end $$;

-- Anyone, signed in or not, can read the list for the sign-up form.
-- The site owner also teaches at Elm, so the "never a site owner" rule is tested on its own.
reset role;
update ppp_teacher_private.staff set school_id = 'elm-academy' where user_id = '18000000-0000-4000-8000-000000000001';
set local role anon;
do $$ begin
 if not public.partner_schools() @> '[{"id":"reach"},{"id":"elm-academy"}]' then raise exception 'Anon school list wrong'; end if;
end $$;
reset role; set local role authenticated;

-- Elm has no senior leader yet: its head's request rings the site owner's bell.
select pg_temp.claim('18000000-0000-4000-8000-000000000004');
select set_config('test.head', (public.teacher_apply('{"full_name":"Ms Head","school_id":"elm-academy","school_email":"head@elm.example.invalid","teaching":[{"level":"GCSE"}]}')->>'id'), true);
do $$ begin
 if pg_temp.bells('18000000-0000-4000-8000-000000000001') <> 1 then raise exception 'Owner not told about first Elm request'; end if;
end $$;

-- Reach's SLT cannot answer an Elm request; the site owner approves the head and makes them SLT.
select pg_temp.claim('18000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.slt_decide_teacher_request(current_setting('test.head')::uuid,'approved'); raise exception 'Reach SLT approved at Elm'; exception when sqlstate 'PT403' then null; end;
end $$;
select pg_temp.claim('18000000-0000-4000-8000-000000000001');
do $$ declare r jsonb; begin
 r := public.owner_teacher_requests();
 if not r @> jsonb_build_array(jsonb_build_object('id', current_setting('test.head'), 'school_has_slt', false)) then raise exception 'First request should need the owner: %', r; end if;
 perform public.owner_decide_teacher_request(current_setting('test.head')::uuid,'approved');
 perform public.owner_set_staff_role('18000000-0000-4000-8000-000000000004','slt');
end $$;
reset role;
do $$ begin
 if not exists (select 1 from ppp_teacher_private.staff where user_id = '18000000-0000-4000-8000-000000000004' and school_id = 'elm-academy' and role = 'slt') then
   raise exception 'Head is not Elm SLT'; end if;
end $$;
set local role authenticated;

-- Elm now has SLT: the next request rings the Elm head, not the site owner.
select pg_temp.claim('18000000-0000-4000-8000-000000000005');
select set_config('test.teacher', (public.teacher_apply('{"full_name":"Mr Teacher","school_id":"elm-academy","school_email":"teacher@elm.example.invalid","teaching":[{"level":"A-level","subjects":"Biology"}]}')->>'id'), true);
do $$ begin
 if pg_temp.bells('18000000-0000-4000-8000-000000000001') <> 1 then raise exception 'Owner told about a request Elm SLT handle'; end if;
 if pg_temp.bells('18000000-0000-4000-8000-000000000004') <> 1 then raise exception 'Elm SLT not told'; end if;
 if pg_temp.bells('18000000-0000-4000-8000-000000000002') <> 0 then raise exception 'Reach SLT told about Elm'; end if;
end $$;
select pg_temp.claim('18000000-0000-4000-8000-000000000001');
do $$ begin
 if not public.owner_teacher_requests() @> jsonb_build_array(jsonb_build_object('id', current_setting('test.teacher'), 'school_has_slt', true)) then
   raise exception 'Second request should show as handled by the school'; end if;
end $$;

-- The Elm head approves their teacher, who joins Elm as a teacher.
select pg_temp.claim('18000000-0000-4000-8000-000000000004');
do $$ declare s jsonb; begin
 s := public.slt_decide_teacher_request(current_setting('test.teacher')::uuid,'approved');
 if not s->'teachers' @> '[{"user_id":"18000000-0000-4000-8000-000000000005","role":"teacher"}]' then raise exception 'Teacher not at Elm: %', s; end if;
end $$;

-- The new teacher is not SLT, so has no staff powers.
select pg_temp.claim('18000000-0000-4000-8000-000000000005');
do $$ begin
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000004','teacher'); raise exception 'Teacher demoted SLT'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_remove_teacher('18000000-0000-4000-8000-000000000004'); raise exception 'Teacher removed SLT'; exception when sqlstate 'PT403' then null; end;
end $$;

-- Elm SLT: promote and demote their own staff; never themselves, Reach staff or a site owner.
select pg_temp.claim('18000000-0000-4000-8000-000000000004');
do $$ declare s jsonb; begin
 s := public.slt_set_staff_role('18000000-0000-4000-8000-000000000005','slt');
 if not s->'teachers' @> '[{"user_id":"18000000-0000-4000-8000-000000000005","role":"slt"}]' then raise exception 'Promotion failed: %', s; end if;
 s := public.slt_set_staff_role('18000000-0000-4000-8000-000000000005','teacher');
 if not s->'teachers' @> '[{"user_id":"18000000-0000-4000-8000-000000000005","role":"teacher"}]' then raise exception 'Demotion failed: %', s; end if;
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000005','owner'); raise exception 'Bad role accepted'; exception when sqlstate 'PT400' then null; end;
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000004','teacher'); raise exception 'Changed own role'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000003','slt'); raise exception 'Promoted Reach teacher'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_remove_teacher('18000000-0000-4000-8000-000000000003'); raise exception 'Removed Reach teacher'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000001','teacher'); raise exception 'Changed a site owner'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_remove_teacher('18000000-0000-4000-8000-000000000006'); raise exception 'Removed a non-teacher'; exception when sqlstate 'PT404' then null; end;
end $$;

-- Reach SLT cannot touch Elm staff.
select pg_temp.claim('18000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000005','slt'); raise exception 'Reach SLT promoted at Elm'; exception when sqlstate 'PT403' then null; end;
 begin perform public.slt_remove_teacher('18000000-0000-4000-8000-000000000005'); raise exception 'Reach SLT removed at Elm'; exception when sqlstate 'PT403' then null; end;
end $$;

-- A pupil has no staff powers and cannot add schools.
select pg_temp.claim('18000000-0000-4000-8000-000000000006');
do $$ begin
 begin perform public.slt_set_staff_role('18000000-0000-4000-8000-000000000005','slt'); raise exception 'Pupil promoted'; exception when sqlstate 'PT403' then null; end;
 begin perform public.owner_add_school('Pupil School','pupil.example.invalid'); raise exception 'Pupil added a school'; exception when sqlstate 'PT403' then null; end;
end $$;

-- The Elm head removes their teacher: access gone, removal logged, teacher told.
select pg_temp.claim('18000000-0000-4000-8000-000000000004');
do $$ declare s jsonb; begin
 s := public.slt_remove_teacher('18000000-0000-4000-8000-000000000005', 'Left Elm');
 if s->'teachers' @> '[{"user_id":"18000000-0000-4000-8000-000000000005"}]' then raise exception 'Teacher still listed: %', s; end if;
end $$;
reset role;
do $$ begin
 if exists (select 1 from ppp_teacher_private.staff where user_id = '18000000-0000-4000-8000-000000000005') then raise exception 'Still staff'; end if;
 if not exists (select 1 from ppp_teacher_private.removals where user_id = '18000000-0000-4000-8000-000000000005' and note = 'Left Elm') then raise exception 'Removal not logged'; end if;
 if not exists (select 1 from ppp_notify_private.notification where user_id = '18000000-0000-4000-8000-000000000005' and kind = 'teacher_removed') then raise exception 'Teacher not told'; end if;
 if not exists (select 1 from ppp_teacher_private.staff where user_id = '18000000-0000-4000-8000-000000000003' and school_id = 'reach') then raise exception 'Reach teacher affected'; end if;
end $$;

-- Browser roles cannot call the private helpers.
set local role authenticated;
select pg_temp.claim('18000000-0000-4000-8000-000000000004');
do $$ begin
 begin perform ppp_teacher_private.slt_staff_target('18000000-0000-4000-8000-000000000003'); raise exception 'private helper callable'; exception when insufficient_privilege then null; end;
 begin perform ppp_teacher_private.school_has_slt('reach'); raise exception 'private helper callable'; exception when insufficient_privilege then null; end;
end $$;
reset role;
rollback;

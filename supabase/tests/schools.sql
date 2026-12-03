-- Schools step 1: rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('13000000-0000-4000-8000-000000000001','owner@example.invalid','{"display_name":"Owner"}'),
 ('13000000-0000-4000-8000-000000000002','reach.teacher@example.invalid','{"display_name":"Reach Teacher"}'),
 ('13000000-0000-4000-8000-000000000003','oak.teacher@example.invalid','{"display_name":"Oak Teacher"}'),
 ('13000000-0000-4000-8000-000000000004','pupil@example.invalid','{"display_name":"Pupil"}'),
 ('13000000-0000-4000-8000-000000000005','loose.staff@example.invalid','{"display_name":"No School"}');
insert into ppp_teacher_private.schools(id, name, domain) values ('oak', 'Oak Test School', 'oak.example.invalid');

-- The rename kept Reach and the applications link; the old name is gone.
do $$ begin
 assert (select name from ppp_teacher_private.schools where id = 'reach') = 'Reach Free School';
 assert to_regclass('ppp_teacher_private.partner_schools') is null;
end $$;

-- A teacher's school comes from their approved request. Staff with no request have none.
insert into ppp_teacher_private.applications(user_id, full_name, school_id, school_email, teaching, email_checked, status, decided_at) values
 ('13000000-0000-4000-8000-000000000002','Reach Teacher','reach','t@reachfree.co.uk','[{"level":"GCSE"}]',true,'approved',now()),
 ('13000000-0000-4000-8000-000000000003','Oak Teacher','oak','t@oak.example.invalid','[{"level":"GCSE"}]',true,'approved',now());
insert into public.site_owners(user_id) values ('13000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.staff(user_id) values
 ('13000000-0000-4000-8000-000000000002'),('13000000-0000-4000-8000-000000000003'),('13000000-0000-4000-8000-000000000005');
do $$ begin
 assert (select school_id from ppp_teacher_private.staff where user_id = '13000000-0000-4000-8000-000000000002') = 'reach';
 assert (select school_id from ppp_teacher_private.staff where user_id = '13000000-0000-4000-8000-000000000003') = 'oak';
 assert (select school_id from ppp_teacher_private.staff where user_id = '13000000-0000-4000-8000-000000000005') is null;
 assert (select school_id from ppp_teacher_private.staff where user_id = '13000000-0000-4000-8000-000000000001') is null;
 assert (select bool_and(role = 'teacher') from ppp_teacher_private.staff);
 -- SLT always has a school, even if written directly.
 begin update ppp_teacher_private.staff set role = 'slt' where user_id = '13000000-0000-4000-8000-000000000005';
   raise exception 'SLT without a school'; exception when check_violation then null; end;
 begin update ppp_teacher_private.staff set role = 'head' where user_id = '13000000-0000-4000-8000-000000000002';
   raise exception 'Unknown role stored'; exception when check_violation then null; end;
end $$;

create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;

-- Classes take their creator's school.
select pg_temp.claim('13000000-0000-4000-8000-000000000002');
do $$ declare c jsonb; begin
 c := public.teacher_create_class('Reach class', 'GCSE_MATHS');
 perform set_config('test.reach_code', c->>'join_code', true);
 perform set_config('test.reach_class', c->>'id', true);
end $$;
select pg_temp.claim('13000000-0000-4000-8000-000000000003');
do $$ declare c jsonb; begin
 c := public.teacher_create_class('Oak class', 'GCSE_MATHS');
 perform set_config('test.oak_code', c->>'join_code', true);
 perform set_config('test.oak_class', c->>'id', true);
 -- A teacher cannot join another school's class (school isolation, step 2).
 begin perform public.teacher_join_class(current_setting('test.reach_code')); raise exception 'teacher joined another school''s class';
   exception when sqlstate 'PT409' then null; end;
end $$;

-- A pupil's first class sets their school. A second school's class is refused (step 2).
select pg_temp.claim('13000000-0000-4000-8000-000000000004');
do $$ begin
 perform public.teacher_join_class(current_setting('test.reach_code'));
 begin perform public.teacher_join_class(current_setting('test.oak_code')); raise exception 'pupil joined a second school';
   exception when sqlstate 'PT409' then null; end;
end $$;

-- Browser roles cannot read the tables or call the private helpers.
do $$ begin
 begin perform * from ppp_teacher_private.schools; raise exception 'schools exposed'; exception when insufficient_privilege then null; end;
 begin perform * from ppp_teacher_private.school_pupils; raise exception 'school_pupils exposed'; exception when insufficient_privilege then null; end;
 begin perform ppp_teacher_private.my_school(); raise exception 'my_school callable'; exception when insufficient_privilege then null; end;
 begin perform ppp_teacher_private.is_slt(); raise exception 'is_slt callable'; exception when insufficient_privilege then null; end;
 -- Only owners set roles.
 begin perform public.owner_set_staff_role('13000000-0000-4000-8000-000000000002', 'slt'); raise exception 'pupil set a role';
   exception when sqlstate 'PT403' then null; end;
end $$;
select pg_temp.claim('13000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.owner_set_staff_role('13000000-0000-4000-8000-000000000002', 'slt'); raise exception 'teacher made themselves SLT';
   exception when sqlstate 'PT403' then null; end;
end $$;
reset role;
set local role anon;
do $$ begin
 assert not has_function_privilege(current_user, 'public.owner_set_staff_role(uuid,text)', 'execute');
end $$;
reset role;

do $$ begin
 assert (select school_id from ppp_teacher_private.classes where id = current_setting('test.reach_class')::uuid) = 'reach';
 assert (select school_id from ppp_teacher_private.classes where id = current_setting('test.oak_class')::uuid) = 'oak';
 assert (select school_id from ppp_teacher_private.school_pupils where user_id = '13000000-0000-4000-8000-000000000004') = 'reach';
 assert (select joined_via from ppp_teacher_private.school_pupils where user_id = '13000000-0000-4000-8000-000000000004') = 'class';
 assert not exists (select 1 from ppp_teacher_private.school_pupils where user_id = '13000000-0000-4000-8000-000000000003');
end $$;

-- The owner makes the Reach teacher SLT and back; school-less staff and pupils cannot be SLT.
set local role authenticated;
select pg_temp.claim('13000000-0000-4000-8000-000000000001');
do $$ declare r jsonb; begin
 r := public.owner_set_staff_role('13000000-0000-4000-8000-000000000002', 'slt');
 assert (select t->>'role' from jsonb_array_elements(r->'teachers') t where t->>'user_id' = '13000000-0000-4000-8000-000000000002') = 'slt';
 assert (select t->>'school' from jsonb_array_elements(r->'teachers') t where t->>'user_id' = '13000000-0000-4000-8000-000000000002') = 'Reach Free School';
 begin perform public.owner_set_staff_role('13000000-0000-4000-8000-000000000005', 'slt'); raise exception 'SLT without school';
   exception when sqlstate 'PT409' then null; end;
 begin perform public.owner_set_staff_role('13000000-0000-4000-8000-000000000004', 'slt'); raise exception 'pupil made SLT';
   exception when sqlstate 'PT404' then null; end;
 begin perform public.owner_set_staff_role('13000000-0000-4000-8000-000000000002', 'head'); raise exception 'bad role';
   exception when sqlstate 'PT400' then null; end;
end $$;

-- The helpers report the caller's own school and role.
reset role;
select pg_temp.claim('13000000-0000-4000-8000-000000000002');
do $$ begin
 assert ppp_teacher_private.my_school() = 'reach';
 assert ppp_teacher_private.is_slt();
end $$;
select pg_temp.claim('13000000-0000-4000-8000-000000000003');
do $$ begin
 assert ppp_teacher_private.my_school() = 'oak';
 assert not ppp_teacher_private.is_slt();
end $$;
select pg_temp.claim('13000000-0000-4000-8000-000000000004');
do $$ begin
 assert ppp_teacher_private.my_school() is null;
 assert not ppp_teacher_private.is_slt();
end $$;

-- Back to teacher.
set local role authenticated;
select pg_temp.claim('13000000-0000-4000-8000-000000000001');
select public.owner_set_staff_role('13000000-0000-4000-8000-000000000002', 'teacher');
reset role;
do $$ begin
 assert (select role from ppp_teacher_private.staff where user_id = '13000000-0000-4000-8000-000000000002') = 'teacher';
end $$;
rollback;

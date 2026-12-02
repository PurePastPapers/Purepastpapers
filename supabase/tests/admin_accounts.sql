-- Administrator accounts: rollback-only synthetic accounts. Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('12000000-0000-4000-8000-000000000001','admin@example.invalid','{"display_name":"Admin"}'),
 ('12000000-0000-4000-8000-000000000002','teacher@example.invalid','{"display_name":"Ms Teacher"}'),
 ('12000000-0000-4000-8000-000000000003','pupil@example.invalid','{"display_name":"Pupil"}');
-- Adding a site owner makes them staff too; an ordinary teacher is staff by approval.
insert into public.site_owners(user_id) values ('12000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.staff(user_id) values ('12000000-0000-4000-8000-000000000002');
do $$ begin
 assert exists (select 1 from ppp_teacher_private.staff where user_id = '12000000-0000-4000-8000-000000000001');
 assert not exists (select 1 from ppp_teacher_private.staff where user_id = '12000000-0000-4000-8000-000000000003');
end $$;
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;

set local role authenticated;

-- The admin is a teacher: makes a class.
select pg_temp.claim('12000000-0000-4000-8000-000000000001');
do $$ declare c jsonb; begin
 assert (public.teacher_status()->>'is_teacher')::boolean;
 c := public.teacher_create_class('Admin test class', 'GCSE_MATHS');
 perform set_config('test.admin_class', c->>'id', true);
 perform set_config('test.admin_code', c->>'join_code', true);
end $$;

-- An ordinary teacher makes a class and cannot join it as a pupil.
select pg_temp.claim('12000000-0000-4000-8000-000000000002');
do $$ declare c jsonb; begin
 assert (public.teacher_status()->>'is_teacher')::boolean;
 c := public.teacher_create_class('Teacher class', 'GCSE_MATHS');
 perform set_config('test.teacher_code', c->>'join_code', true);
 begin perform public.teacher_join_class(c->>'join_code'); raise exception 'teacher joined own class'; exception when sqlstate 'PT404' then null; end;
end $$;

-- The admin is also a pupil: joins their own class and another teacher's class,
-- and both show in My classes. Their own class lists them as a member.
select pg_temp.claim('12000000-0000-4000-8000-000000000001');
do $$ declare mine jsonb; begin
 assert public.teacher_join_class(current_setting('test.admin_code'))->>'name' = 'Admin test class';
 assert public.teacher_join_class(current_setting('test.teacher_code'))->>'name' = 'Teacher class';
 mine := public.teacher_my_classes();
 assert jsonb_array_length(mine) = 2, mine::text;
 assert jsonb_array_length(public.teacher_class(current_setting('test.admin_class')::uuid)->'members') = 1;
 perform public.teacher_set_sharing(current_setting('test.admin_class')::uuid, true);
end $$;

-- A pupil is still only a pupil.
select pg_temp.claim('12000000-0000-4000-8000-000000000003');
do $$ begin
 assert not (public.teacher_status()->>'is_teacher')::boolean;
 begin perform public.teacher_create_class('Nope', 'GCSE_MATHS'); raise exception 'pupil made a class'; exception when sqlstate 'PT403' then null; end;
 assert public.teacher_join_class(current_setting('test.admin_code'))->>'name' = 'Admin test class';
end $$;

-- A pupil and an ordinary teacher cannot see or remove teachers.
do $$ begin
 begin perform public.owner_teachers(); raise exception 'pupil listed teachers'; exception when sqlstate 'PT403' then null; end;
end $$;
select pg_temp.claim('12000000-0000-4000-8000-000000000002');
do $$ begin
 begin perform public.owner_remove_teacher('12000000-0000-4000-8000-000000000001'); raise exception 'teacher removed admin'; exception when sqlstate 'PT403' then null; end;
end $$;

-- The admin sees both teachers, can't remove an admin, and removes the teacher.
select pg_temp.claim('12000000-0000-4000-8000-000000000001');
do $$ declare r jsonb; begin
 r := public.owner_teachers();
 assert jsonb_array_length(r->'teachers') = 2, r::text;
 assert (r->'teachers'->0->>'is_admin')::boolean and (r->'teachers'->0->>'is_me')::boolean;
 assert (r->'teachers'->1->>'classes')::int = 1;
 begin perform public.owner_remove_teacher('12000000-0000-4000-8000-000000000001'); raise exception 'admin removed'; exception when sqlstate 'PT400' then null; end;
 r := public.owner_remove_teacher('12000000-0000-4000-8000-000000000002', '  Left the school  ');
 assert jsonb_array_length(r->'teachers') = 1 and r->'removed'->0->>'note' = 'Left the school', r::text;
 assert r->'removed'->0->>'removed_by_name' = 'Admin';
 begin perform public.owner_remove_teacher('12000000-0000-4000-8000-000000000002'); raise exception 'removed twice'; exception when sqlstate 'PT409' then null; end;
end $$;

-- The removed teacher is a pupil again: no teacher features, their class is closed to new pupils.
select pg_temp.claim('12000000-0000-4000-8000-000000000002');
do $$ begin
 assert not (public.teacher_status()->>'is_teacher')::boolean;
 assert public.teacher_classes() = '[]'::jsonb;
 assert public.class_join_preview(current_setting('test.teacher_code')) is null;
end $$;
reset role;
do $$ begin
 assert exists (select 1 from ppp_notify_private.notification where user_id = '12000000-0000-4000-8000-000000000002' and kind = 'teacher_removed');
 assert exists (select 1 from ppp_teacher_private.classes where teacher_id = '12000000-0000-4000-8000-000000000002');
end $$;
rollback;

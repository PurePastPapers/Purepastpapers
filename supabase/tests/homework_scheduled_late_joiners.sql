-- Disposable database only. Synthetic identities; everything rolls back.
-- Scheduled whole-class homework with late joiners, set while most of the class has not joined:
-- hidden until it appears, then given to the pupil already in the class, to pupils who join
-- before it appears and to pupils who join after; extensions, hand-in and teacher marking.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('70000000-0000-4000-8000-000000000001','authenticated','authenticated','teacher@example.invalid','{}','{}',now(),now()),
 ('70000000-0000-4000-8000-000000000002','authenticated','authenticated','pupil-a@example.invalid','{}','{}',now(),now()),
 ('70000000-0000-4000-8000-000000000003','authenticated','authenticated','pupil-b@example.invalid','{}','{}',now(),now()),
 ('70000000-0000-4000-8000-000000000004','authenticated','authenticated','pupil-c@example.invalid','{}','{}',now(),now()),
 ('70000000-0000-4000-8000-000000000005','authenticated','authenticated','pupil-d@example.invalid','{}','{}',now(),now()),
 ('70000000-0000-4000-8000-000000000006','authenticated','authenticated','pupil-e@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.schools(id, name, domain) values ('lj', 'Late Join Test School', 'lj.example.invalid');
insert into ppp_teacher_private.staff(user_id, school_id) values ('70000000-0000-4000-8000-000000000001','lj');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('71000000-0000-4000-8000-000000000001','70000000-0000-4000-8000-000000000001','Year 12 Politics','EEEEEEEEEE');
-- Only pupil A is in the class when the homework is set.
insert into ppp_teacher_private.members(class_id,student_id) values
 ('71000000-0000-4000-8000-000000000001','70000000-0000-4000-8000-000000000002');
create function pg_temp.claim(p uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub',p::text,true) $$;
create function pg_temp.mine() returns jsonb language sql as $$
 select x from jsonb_array_elements(public.student_list_homework()) x where x->>'title'='Next lesson' $$;
set local role authenticated;

-- The teacher sets it to appear in an hour, due in a week, whole class, late joiners on, teacher marks.
select pg_temp.claim('70000000-0000-4000-8000-000000000001');
do $$ declare snap jsonb := '{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3},{"id":"q2","maxMarks":2}]}]}'; h uuid; i jsonb; begin
 h := public.teacher_create_homework_scheduled('71000000-0000-4000-8000-000000000001','Next lesson','questions',
   now()+interval '7 days',snap,true,null,'teacher','each',null,null,now()+interval '1 hour',true);
 perform set_config('test.hw',h::text,true);
 i := public.teacher_homework_manage_info(h,false);
 assert (i->>'late_joiners')::boolean and i->>'visible_at' is not null, 'scheduled settings kept';
 assert jsonb_array_length(i->'recipients')=1, 'pupil already in the class is a recipient';
end $$;

-- Before it appears: pupil A cannot see or start it.
select pg_temp.claim('70000000-0000-4000-8000-000000000002');
do $$ begin
 assert pg_temp.mine() is null, 'hidden before it appears';
 begin perform public.student_start_homework(current_setting('test.hw')::uuid); raise exception 'started early';
 exception when insufficient_privilege then null; end;
end $$;

-- Pupil B joins with the class code before it appears: gets it, still hidden.
select pg_temp.claim('70000000-0000-4000-8000-000000000003');
do $$ begin
 perform public.teacher_join_class('EEEEEEEEEE');
 assert pg_temp.mine() is null, 'hidden for early joiner';
end $$;
reset role;
do $$ begin
 assert (select count(*) from ppp_homework_private.recipient where homework_id=current_setting('test.hw')::uuid)=2, 'early joiner is a recipient';
end $$;

-- The appear time passes.
update ppp_homework_private.homework set visible_at=now()-interval '1 minute' where id=current_setting('test.hw')::uuid;
set local role authenticated;

select pg_temp.claim('70000000-0000-4000-8000-000000000002');
do $$ begin assert pg_temp.mine() is not null, 'pupil A sees it once it appears'; end $$;
select pg_temp.claim('70000000-0000-4000-8000-000000000003');
do $$ begin assert pg_temp.mine() is not null, 'pupil B sees it once it appears'; end $$;

-- Pupil C joins with the code after it appears; pupil D signs up from the class link.
select pg_temp.claim('70000000-0000-4000-8000-000000000004');
do $$ begin
 perform public.teacher_join_class('EEEEEEEEEE');
 assert pg_temp.mine() is not null, 'late joiner sees it straight away';
 assert (pg_temp.mine()->>'due_at')::timestamptz > now()+interval '6 days', 'late joiner gets the class due date';
 assert pg_temp.mine()->>'marking'='teacher' and pg_temp.mine()->>'scheme_visibility'='each';
end $$;
reset role;
set local role service_role;
select public.class_signup_complete('71000000-0000-4000-8000-000000000001','70000000-0000-4000-8000-000000000005',repeat('a',64),false,'v1');
set local role authenticated;
select pg_temp.claim('70000000-0000-4000-8000-000000000005');
do $$ begin assert pg_temp.mine() is not null, 'class-link sign-up gets it'; end $$;
-- Joining twice does not break anything.
select pg_temp.claim('70000000-0000-4000-8000-000000000004');
do $$ begin perform public.teacher_join_class('EEEEEEEEEE'); assert pg_temp.mine() is not null; end $$;

-- Pupil E joins and the teacher gives them an extension.
select pg_temp.claim('70000000-0000-4000-8000-000000000006');
do $$ begin perform public.teacher_join_class('EEEEEEEEEE'); end $$;
select pg_temp.claim('70000000-0000-4000-8000-000000000001');
do $$ declare h uuid := current_setting('test.hw')::uuid; r jsonb; begin
 perform public.teacher_extend_homework(h,false,array['70000000-0000-4000-8000-000000000006'::uuid],date_trunc('minute',now()+interval '10 days'));
 r := public.teacher_homework_results(h);
 assert jsonb_array_length(r->'students')=5, 'teacher sees all five pupils';
end $$;
select pg_temp.claim('70000000-0000-4000-8000-000000000006');
do $$ begin
 assert (pg_temp.mine()->>'extended')::boolean and (pg_temp.mine()->>'due_at')::timestamptz > now()+interval '9 days', 'extension shown';
end $$;

-- Pupils answer and hand in (teacher marks, so no self marks).
select pg_temp.claim('70000000-0000-4000-8000-000000000002');
do $$ declare h uuid := current_setting('test.hw')::uuid; begin
 perform public.student_start_homework(h);
 perform public.student_reveal_homework_answer(h,'q1','first',null);
 perform public.student_reveal_homework_answer(h,'q2','second',null);
 assert public.student_submit_homework(h,null)->>'submitted_at' is not null, 'pupil A hands in';
end $$;
select pg_temp.claim('70000000-0000-4000-8000-000000000004');
do $$ declare h uuid := current_setting('test.hw')::uuid; begin
 perform public.student_start_homework(h);
 perform public.student_reveal_homework_answer(h,'q1','late a',null);
 perform public.student_reveal_homework_answer(h,'q2','late b',null);
 assert public.student_submit_homework(h,null)->>'submitted_at' is not null, 'late joiner hands in';
 assert pg_temp.mine()->>'submitted_at' is not null;
end $$;

-- The teacher marks both, and the pupils see their marks.
select pg_temp.claim('70000000-0000-4000-8000-000000000001');
do $$ declare h uuid := current_setting('test.hw')::uuid; r jsonb; begin
 r := public.teacher_homework_results(h);
 assert (select count(*) from jsonb_array_elements(r->'students') s where s->>'submitted_at' is not null)=2, 'two hand-ins shown';
 perform public.teacher_review_homework(h,'70000000-0000-4000-8000-000000000004');
 perform public.teacher_save_homework_review(h,'70000000-0000-4000-8000-000000000002','q1',3,'Good');
 perform public.teacher_save_homework_review(h,'70000000-0000-4000-8000-000000000002','q2',1,'');
 perform public.teacher_save_homework_review(h,'70000000-0000-4000-8000-000000000004','q1',2,'Nearly');
 perform public.teacher_save_homework_review(h,'70000000-0000-4000-8000-000000000004','q2',2,'');
end $$;
select pg_temp.claim('70000000-0000-4000-8000-000000000004');
do $$ begin
 assert jsonb_array_length(public.student_homework_reviews(current_setting('test.hw')::uuid))=2, 'late joiner sees marks';
 assert (pg_temp.mine()->>'reviewed')::int=2;
end $$;
rollback;

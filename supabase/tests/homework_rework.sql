-- Disposable database only. Synthetic identities; everything rolls back.
-- Homework rework: chosen pupils, marking method, mark scheme access, instructions.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('50000000-0000-4000-8000-000000000001','authenticated','authenticated','teacher@example.invalid','{}','{}',now(),now()),
 ('50000000-0000-4000-8000-000000000002','authenticated','authenticated','pupil-a@example.invalid','{}','{}',now(),now()),
 ('50000000-0000-4000-8000-000000000003','authenticated','authenticated','pupil-b@example.invalid','{}','{}',now(),now()),
 ('50000000-0000-4000-8000-000000000004','authenticated','authenticated','outsider@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('50000000-0000-4000-8000-000000000001');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('51000000-0000-4000-8000-000000000001','50000000-0000-4000-8000-000000000001','Year 13','CCCCCCCCCC');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('51000000-0000-4000-8000-000000000001','50000000-0000-4000-8000-000000000002'),
 ('51000000-0000-4000-8000-000000000001','50000000-0000-4000-8000-000000000003');
create function pg_temp.claim(p uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub',p::text,true) $$;
set local role authenticated;
select pg_temp.claim('50000000-0000-4000-8000-000000000001');
do $$ declare snap jsonb := '{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3},{"id":"q2","maxMarks":2}]}]}'; cid uuid := '51000000-0000-4000-8000-000000000001'; h uuid; begin
 -- Self-marking needs the mark scheme.
 begin perform public.teacher_create_homework(cid,'X','test',now()+interval '1 day',snap,true,null,'self','never'); raise exception 'self + never accepted'; exception when invalid_parameter_value then null; end;
 -- AI marking only when the class allows it.
 begin perform public.teacher_create_homework(cid,'X','test',now()+interval '1 day',snap,true,null,'ai','after_submit'); raise exception 'AI accepted while class AI is off'; exception when invalid_parameter_value then null; end;
 -- Chosen pupils must be current members, and the list cannot be empty.
 begin perform public.teacher_create_homework(cid,'X','test',now()+interval '1 day',snap,false,array['50000000-0000-4000-8000-000000000004'::uuid],'self','each'); raise exception 'outsider accepted'; exception when invalid_parameter_value then null; end;
 begin perform public.teacher_create_homework(cid,'X','test',now()+interval '1 day',snap,false,'{}'::uuid[],'self','each'); raise exception 'empty pupil list accepted'; exception when invalid_parameter_value then null; end;
 begin perform public.teacher_create_homework(cid,'X','test',now()+interval '1 day',snap,true,null,'teacher','each',repeat('x',2001)); raise exception 'long instructions accepted'; exception when invalid_parameter_value then null; end;
 begin perform public.teacher_create_homework(cid,'X','nonsense',now()+interval '1 day',snap,true,null,'self','each'); raise exception 'unknown kind accepted'; exception when invalid_parameter_value then null; end;
 h := public.teacher_create_homework(cid,'Teacher marked','questions',now()+interval '1 day',snap,false,array['50000000-0000-4000-8000-000000000002'::uuid],'teacher','after_submit','  Use your notes.  ',15);
 perform set_config('test.teacher_hw',h::text,true);
 assert jsonb_array_length(public.teacher_homework_results(h)->'students')=1;
 assert public.teacher_homework_results(h)->>'marking'='teacher';
 assert (public.teacher_list_homework(cid)->0->>'whole_class')::boolean = false;
 h := public.teacher_create_homework(cid,'Whole class','test',now()+interval '1 day',snap,true,array['50000000-0000-4000-8000-000000000004'::uuid],'self','after_submit');
 assert jsonb_array_length(public.teacher_homework_results(h)->'students')=2; -- whole class ignores the list
 perform set_config('test.self_hw',h::text,true);
end $$;
reset role;
update ppp_teacher_private.classes set ai_enabled=true where id='51000000-0000-4000-8000-000000000001';
set local role authenticated;
select pg_temp.claim('50000000-0000-4000-8000-000000000001');
do $$ declare h uuid; begin
 h := public.teacher_create_homework('51000000-0000-4000-8000-000000000001','AI','test',now()+interval '1 day','{"subjectId":"s","groups":[{"parts":[{"id":"q1","maxMarks":3}]}]}',true,null,'ai','never');
 assert public.teacher_homework_results(h)->>'marking'='ai';
end $$;

-- A pupil sees the settings and the trimmed instructions.
select pg_temp.claim('50000000-0000-4000-8000-000000000002');
do $$ declare row jsonb; r jsonb; h uuid := current_setting('test.teacher_hw')::uuid; begin
 select x into row from jsonb_array_elements(public.student_list_homework()) x where x->>'homework_id'=h::text;
 assert row->>'marking'='teacher' and row->>'scheme_visibility'='after_submit' and row->>'instructions'='Use your notes.';
 assert (row->>'suggested_minutes')::integer=15 and (row->>'question_count')::integer=2 and row->>'class_name'='Year 13';
 perform public.student_start_homework(h);
 perform public.student_reveal_homework_answer(h,'q1','first',null);
 begin perform public.student_submit_homework(h,null); raise exception 'hand-in with a missing answer accepted'; exception when invalid_parameter_value then null; end;
 perform public.student_reveal_homework_answer(h,'q2','second',null);
 r := public.student_submit_homework(h,null);
 assert r->>'submitted_at' is not null;
 assert not exists(select 1 from jsonb_array_elements(r->'answers') a where a->>'mark' is not null);
 -- Self-marked homework still needs every mark.
 h := current_setting('test.self_hw')::uuid;
 perform public.student_start_homework(h);
 perform public.student_reveal_homework_answer(h,'q1','a',null);
 perform public.student_reveal_homework_answer(h,'q2','b',null);
 begin perform public.student_submit_homework(h,'{}'); raise exception 'self-marked hand-in without marks accepted'; exception when invalid_parameter_value then null; end;
 assert public.student_submit_homework(h,'{"q1":2,"q2":1}')->>'submitted_at' is not null;
end $$;

-- The teacher sees unmarked answers waiting for marking, then marks one.
select pg_temp.claim('50000000-0000-4000-8000-000000000001');
do $$ declare r jsonb; h uuid := current_setting('test.teacher_hw')::uuid; begin
 r := public.teacher_homework_results(h);
 assert r->'students'->0->>'marks_source'='teacher_pending';
 assert r->'students'->0->'answers'->0->'mark'='null'::jsonb;
 perform public.teacher_save_homework_review(h,'50000000-0000-4000-8000-000000000002','q1',2,'Good');
 assert public.teacher_homework_review_grades(h)->0->>'mark'='2';
end $$;

-- Personalised homework takes the same settings.
do $$ declare h uuid; begin
 h := public.teacher_create_personalised_homework('51000000-0000-4000-8000-000000000001','Mine','mistakes','s','["p"]',2,now()+interval '1 day',true,null,
   '[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','teacher','never','Do your best');
 assert public.teacher_personalised_results(h)->>'marking'='teacher';
 assert jsonb_array_length(public.teacher_personalised_results(h)->'recipients')=2;
 begin perform public.teacher_create_personalised_homework('51000000-0000-4000-8000-000000000001','Bad','topic','s','["p"]',2,now()+interval '1 day',true,null,
   '[{"subjectId":"s","groups":[{"parts":[{"id":"a","maxMarks":4}]}]}]','self','never'); raise exception 'personalised self + never accepted'; exception when invalid_parameter_value then null; end;
end $$;
select pg_temp.claim('50000000-0000-4000-8000-000000000003');
do $$ declare row jsonb; begin
 select x into row from jsonb_array_elements(public.student_list_personalised_homework()) x where x->>'title'='Mine';
 assert row->>'marking'='teacher' and row->>'instructions'='Do your best';
end $$;
rollback;

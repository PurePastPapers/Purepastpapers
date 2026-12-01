-- Disposable database only. Synthetic identities; everything rolls back.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('00000000-0000-4000-8000-000000000201','authenticated','authenticated','teacher-a@example.invalid','{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000202','authenticated','authenticated','teacher-b@example.invalid','{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000203','authenticated','authenticated','student-a@example.invalid','{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000204','authenticated','authenticated','student-b@example.invalid','{}','{}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('00000000-0000-4000-8000-000000000201'),('00000000-0000-4000-8000-000000000202');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('00000000-0000-4000-8000-000000000211','00000000-0000-4000-8000-000000000201','A','AAAAAAAAAA'),
 ('00000000-0000-4000-8000-000000000212','00000000-0000-4000-8000-000000000202','B','BBBBBBBBBB');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('00000000-0000-4000-8000-000000000211','00000000-0000-4000-8000-000000000203'),
 ('00000000-0000-4000-8000-000000000211','00000000-0000-4000-8000-000000000204'),
 ('00000000-0000-4000-8000-000000000212','00000000-0000-4000-8000-000000000204');
insert into ppp_teacher_private.groups(id,class_id,name) values ('00000000-0000-4000-8000-000000000221','00000000-0000-4000-8000-000000000211','Group');
insert into ppp_teacher_private.group_members(group_id,class_id,student_id) values ('00000000-0000-4000-8000-000000000221','00000000-0000-4000-8000-000000000211','00000000-0000-4000-8000-000000000203');
set local role authenticated;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000201',true);
select set_config('test.homework_id',public.teacher_create_homework('00000000-0000-4000-8000-000000000211','Test','test',now()+interval '1 day','{"subjectId":"maths","groups":[{"parts":[{"id":"q1","maxMarks":2,"topics":["algebra"],"specPoints":["A1"]},{"id":"q2","maxMarks":1}]}],"choices":[]}'::jsonb,'group','00000000-0000-4000-8000-000000000221')::text,true);
select set_config('test.class_id',public.teacher_create_homework('00000000-0000-4000-8000-000000000211','Class','paper',now()+interval '1 day','{"subjectId":"maths","groups":[{"parts":[{"id":"q1","maxMarks":2}]}]}'::jsonb,'class',null)::text,true);
select set_config('test.student_id',public.teacher_create_homework('00000000-0000-4000-8000-000000000211','Individual','test',now()+interval '1 day','{"subjectId":"maths","groups":[{"parts":[{"id":"q1","maxMarks":2}]}]}'::jsonb,'student','00000000-0000-4000-8000-000000000203')::text,true);
do $$ begin
 if jsonb_array_length(public.teacher_homework_results(current_setting('test.class_id')::uuid)->'students') <> 2 or jsonb_array_length(public.teacher_homework_results(current_setting('test.student_id')::uuid)->'students') <> 1 then raise exception 'Class or individual target incorrect'; end if;
 if jsonb_array_length(public.teacher_homework_results(current_setting('test.homework_id')::uuid)->'students') <> 1 then raise exception 'Group target incorrect'; end if;
 begin perform * from ppp_homework_private.answer; raise exception 'Private answers exposed'; exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000202',true);
do $$ begin
 begin perform public.teacher_homework_results(current_setting('test.homework_id')::uuid); raise exception 'Other teacher can view results'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_create_homework('00000000-0000-4000-8000-000000000211','X','test',now(),'{}','class',null); raise exception 'Other teacher can assign'; exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000204',true);
do $$ begin
 if jsonb_array_length(public.student_list_homework()) <> 1 then raise exception 'Untargeted student sees group or individual assignment'; end if;
 begin perform public.student_start_homework(current_setting('test.homework_id')::uuid); raise exception 'Untargeted student started assignment'; exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000203',true);
select public.student_start_homework(current_setting('test.homework_id')::uuid);
do $$ begin
 begin perform public.student_reveal_homework_answer(current_setting('test.homework_id')::uuid,'q1','invalid','{}'); raise exception 'Invalid ink accepted'; exception when invalid_parameter_value then null; end;
end $$;
select public.student_reveal_homework_answer(current_setting('test.homework_id')::uuid,'q1','original','{"schemaVersion":1,"sections":[{"width":1000,"height":360,"strokes":[{"width":3,"color":"black","tool":"pen","points":[{"x":3,"y":4,"pressure":0.5}]}]}]}'::jsonb);
do $$ declare a jsonb; begin
 a:=public.student_reveal_homework_answer(current_setting('test.homework_id')::uuid,'q1','replacement',null);
 if a->>'typed_answer' <> 'original' or a->'ink' <> '{"schemaVersion":1,"sections":[{"width":1000,"height":360,"strokes":[{"width":3,"color":"black","tool":"pen","points":[{"x":3,"y":4,"pressure":0.5}]}]}]}'::jsonb then raise exception 'Reveal was not immutable'; end if;
 begin perform public.student_submit_homework(current_setting('test.homework_id')::uuid,'{"q1":2,"q2":1}'); raise exception 'Incomplete submission accepted'; exception when invalid_parameter_value then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000201',true);
do $$ declare r jsonb; begin
 r:=public.teacher_homework_results(current_setting('test.homework_id')::uuid);
 if r::text like '%original%' or r::text like '%strokes%' or jsonb_array_length(r->'students'->0->'answers') <> 0 then raise exception 'Draft answer leaked'; end if;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000203',true);
select public.student_reveal_homework_answer(current_setting('test.homework_id')::uuid,'q2','',null);
do $$ declare r jsonb; begin
 begin perform public.student_submit_homework(current_setting('test.homework_id')::uuid,'{"q1":3,"q2":1}'); raise exception 'Out-of-range mark accepted'; exception when invalid_parameter_value then null; end;
 r:=public.student_submit_homework(current_setting('test.homework_id')::uuid,'{"q1":1,"q2":0}');
 if r is distinct from public.student_submit_homework(current_setting('test.homework_id')::uuid,'{"q1":2,"q2":1}') then raise exception 'Submission retry changed result'; end if;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000201',true);
do $$ declare r jsonb; begin
 r:=public.teacher_homework_results(current_setting('test.homework_id')::uuid);
 if r::text like '%original%' or r::text like '%strokes%' or r->'students'->0->>'marks_source' <> 'self_marked'
 or r->'students'->0->'answers'->0->>'question_id' is null then raise exception 'Incorrect results or answer leaked'; end if;
end $$;
select public.teacher_remove_member('00000000-0000-4000-8000-000000000211','00000000-0000-4000-8000-000000000203');
do $$ begin
 if jsonb_array_length(public.teacher_homework_results(current_setting('test.homework_id')::uuid)->'students') <> 0 then raise exception 'Removed member appears in results'; end if;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000203',true);
do $$ begin
 begin perform public.student_start_homework(current_setting('test.homework_id')::uuid); raise exception 'Removed member retains access'; exception when insufficient_privilege then null; end;
end $$;
select public.teacher_join_class('AAAAAAAAAA');
do $$ begin
 if public.student_start_homework(current_setting('test.homework_id')::uuid)->>'submitted_at' is null then raise exception 'Rejoining lost submission'; end if;
end $$;
rollback;

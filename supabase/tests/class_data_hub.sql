-- Disposable database only. Synthetic identities; everything rolls back.
-- Whole-class data hub: homework marks for members, revision only while shared, no answer
-- text or other classes, and the AI mistakes summary gated on the class AI setting.
begin;
insert into auth.users(id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at) values
 ('00000000-0000-4000-8000-000000000501','authenticated','authenticated','teacher-a@example.invalid','{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000502','authenticated','authenticated','teacher-b@example.invalid','{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000503','authenticated','authenticated','student-a@example.invalid','{}','{"display_name":"Ann"}',now(),now()),
 ('00000000-0000-4000-8000-000000000504','authenticated','authenticated','student-b@example.invalid','{}','{"display_name":"Bob"}',now(),now());
insert into ppp_teacher_private.staff(user_id) values ('00000000-0000-4000-8000-000000000501'),('00000000-0000-4000-8000-000000000502');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('00000000-0000-4000-8000-000000000511','00000000-0000-4000-8000-000000000501','A','AAAAAAAAA5'),
 ('00000000-0000-4000-8000-000000000512','00000000-0000-4000-8000-000000000502','B','BBBBBBBBB5');
insert into ppp_teacher_private.members(class_id,student_id,sharing) values
 ('00000000-0000-4000-8000-000000000511','00000000-0000-4000-8000-000000000503',true),
 ('00000000-0000-4000-8000-000000000511','00000000-0000-4000-8000-000000000504',false),
 ('00000000-0000-4000-8000-000000000512','00000000-0000-4000-8000-000000000504',true);
insert into public.user_progress(user_id,progress) values
 ('00000000-0000-4000-8000-000000000503','{"question_attempts":[
   {"question_id":"p1","subject_id":"maths","timestamp":"2026-11-30T10:00:00Z","marks_awarded":3,"max_marks":4,"marked_by":"ai-suggested","answer":"secret practice answer"},
   {"question_id":"x1","subject_id":"physics","timestamp":"2026-11-30T10:00:00Z","marks_awarded":1,"max_marks":4},
   {"question_id":"bad","subject_id":"maths","timestamp":"2026-11-30T10:00:00Z","marks_awarded":9,"max_marks":4}]}'),
 ('00000000-0000-4000-8000-000000000504','{"question_attempts":[
   {"question_id":"p2","subject_id":"maths","timestamp":"2026-11-30T10:00:00Z","marks_awarded":0,"max_marks":4}]}');
set local role authenticated;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000501',true);
select set_config('test.hw',public.teacher_create_homework('00000000-0000-4000-8000-000000000511','Hub','test',now()+interval '1 day',
 '{"subjectId":"maths","groups":[{"parts":[{"id":"q1","maxMarks":2,"specPoints":[{"id":"A1","label":"A1 Algebra"}]},{"id":"q2","maxMarks":1,"specPoints":[{"id":"B1","label":"B1 Geometry"}]}]}],"choices":[]}'::jsonb,true,null,'self','each')::text,true);
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000503',true);
select public.student_start_homework(current_setting('test.hw')::uuid);
select public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q1','ann algebra answer',null);
select public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q2','ann geometry answer',null);
select public.student_submit_homework(current_setting('test.hw')::uuid,'{"q1":0,"q2":1}');
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000504',true);
select public.student_start_homework(current_setting('test.hw')::uuid);
select public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q1','bob algebra answer',null);
select public.student_reveal_homework_answer(current_setting('test.hw')::uuid,'q2','bob geometry answer',null);
select public.student_submit_homework(current_setting('test.hw')::uuid,'{"q1":2,"q2":1}');
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000501',true);
select public.teacher_save_homework_review(current_setting('test.hw')::uuid,'00000000-0000-4000-8000-000000000504','q1',1,'Show the working');
do $$ declare h jsonb; r jsonb; s jsonb; begin
 h:=public.teacher_class_hub('00000000-0000-4000-8000-000000000511');
 if h->>'subject_id' <> 'maths' or jsonb_array_length(h->'pupils') <> 2 then raise exception 'Wrong class subject or pupils: %', h; end if;
 if h::text like '%answer%' or h::text like '%example.invalid%' then raise exception 'Answer text or email leaked: %', h; end if;
 -- 4 homework answers + Ann's one valid maths practice attempt. Bob does not share; physics and invalid marks are dropped.
 if jsonb_array_length(h->'records') <> 5 then raise exception 'Wrong records: %', h->'records'; end if;
 if exists (select 1 from jsonb_array_elements(h->'records') x where x->>'question_id' in ('p2','x1','bad')) then raise exception 'Unshared or invalid practice included'; end if;
 select x into r from jsonb_array_elements(h->'records') x where x->>'question_id'='q1' and x->>'student_id'='00000000-0000-4000-8000-000000000504';
 if (r->>'marks_awarded')::int <> 1 or r->>'marked_by' <> 'teacher' or r->>'feedback' <> 'Show the working' then raise exception 'Review not applied: %', r; end if;
 select x into r from jsonb_array_elements(h->'records') x where x->>'question_id'='p1';
 if r->>'source' <> 'practice' or r->>'marked_by' <> 'ai' then raise exception 'Practice provenance wrong: %', r; end if;
 s:=public.teacher_class_hub_summary('00000000-0000-4000-8000-000000000511');
 -- Ann: (0+1+3)/(2+1+4)=57.1%; Bob: (1+1)/3=66.7% -> 61.9. Weakest: A1 (Ann 0%, Bob 50%).
 if (s->>'average_pct')::numeric <> 61.9 or s->>'weakest' <> 'A1 Algebra' then raise exception 'Summary wrong: %', s; end if;
 begin perform public.teacher_class_mistake_answers('00000000-0000-4000-8000-000000000511'); raise exception 'AI summary allowed with AI off'; exception when sqlstate 'PT403' then null; end;
 begin perform public.teacher_class_hub('00000000-0000-4000-8000-000000000512'); raise exception 'Other class readable'; exception when sqlstate 'PT404' then null; end;
end $$;
select public.teacher_set_ai('00000000-0000-4000-8000-000000000511',true);
do $$ declare a jsonb; h jsonb; begin
 a:=public.teacher_class_mistake_answers('00000000-0000-4000-8000-000000000511');
 -- Only q1 averages below 70% (Ann 0, Bob 50%); q2 is full marks for both.
 if jsonb_array_length(a) <> 2 or a::text like '%0000-4000%' or a::text not like '%ann algebra answer%' or a::text like '%geometry%' or a::text like '%practice%' then raise exception 'Mistake answers wrong: %', a; end if;
 begin perform public.teacher_save_class_mistakes('00000000-0000-4000-8000-000000000511','{"points":"x"}',2); raise exception 'Invalid summary saved'; exception when sqlstate 'PT400' then null; end;
 perform public.teacher_save_class_mistakes('00000000-0000-4000-8000-000000000511','{"points":[{"title":"T","detail":"D","pupils":2,"question_ids":["q1"]}]}',2);
 h:=public.teacher_class_hub('00000000-0000-4000-8000-000000000511');
 if h->'ai_summary'->'points'->0->>'title' <> 'T' or (h->'ai_summary'->>'answers')::int <> 2 then raise exception 'Summary not returned: %', h->'ai_summary'; end if;
 begin perform public.teacher_class_mistake_answers('00000000-0000-4000-8000-000000000511'); raise exception 'Summary not rate limited'; exception when sqlstate 'PT429' then null; end;
end $$;
-- Turning sharing off removes revision at once; turning AI off hides the saved summary.
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000503',true);
select public.teacher_set_sharing('00000000-0000-4000-8000-000000000511',false);
do $$ begin
 begin perform public.teacher_class_hub('00000000-0000-4000-8000-000000000511'); raise exception 'Pupil can read class hub'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_class_mistake_answers('00000000-0000-4000-8000-000000000511'); raise exception 'Pupil can read class answers'; exception when sqlstate 'PT404' then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000501',true);
select public.teacher_set_ai('00000000-0000-4000-8000-000000000511',false);
do $$ declare h jsonb; begin
 h:=public.teacher_class_hub('00000000-0000-4000-8000-000000000511');
 if jsonb_array_length(h->'records') <> 4 or h->'ai_summary' <> 'null'::jsonb and h->'ai_summary' is not null then raise exception 'Sharing or AI switch ignored: %', h; end if;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000502',true);
do $$ begin
 begin perform public.teacher_class_hub_summary('00000000-0000-4000-8000-000000000511'); raise exception 'Other teacher reads summary'; exception when sqlstate 'PT404' then null; end;
 begin perform public.teacher_save_class_mistakes('00000000-0000-4000-8000-000000000511','{"points":[]}',0); raise exception 'Other teacher saves summary'; exception when sqlstate 'PT404' then null; end;
 begin perform * from ppp_teacher_private.class_ai_summary; raise exception 'Summary table exposed'; exception when insufficient_privilege then null; end;
end $$;
rollback;

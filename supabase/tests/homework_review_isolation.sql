-- Disposable database only. All users and work are synthetic and rolled back.
begin;
insert into auth.users(id,aud,role,email,encrypted_password,email_confirmed_at,raw_app_meta_data,raw_user_meta_data,created_at,updated_at)
select id::uuid,'authenticated','authenticated',id||'@example.invalid','',now(),'{}','{}',now(),now()
from unnest(array['00000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000203','00000000-0000-4000-8000-000000000204']) id;
insert into ppp_teacher_private.staff(user_id) values ('00000000-0000-4000-8000-000000000201'),('00000000-0000-4000-8000-000000000202');
insert into ppp_teacher_private.classes(id,teacher_id,name,join_code) values
 ('10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000201','Class A','AAAAAAAAAA'),
 ('10000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000202','Class B','BBBBBBBBBB');
insert into ppp_teacher_private.members(class_id,student_id) values
 ('10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203'),
 ('10000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000204');
insert into ppp_homework_private.homework(id,class_id,teacher_id,title,kind,due_at,snapshot) values
 ('20000000-0000-4000-8000-000000000201','10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000201','Review test','test',now(),'{"subjectId":"test","groups":[{"parts":[{"id":"q1","maxMarks":3}]}]}');
insert into ppp_homework_private.recipient(homework_id,class_id,student_id,started_at,submitted_at) values
 ('20000000-0000-4000-8000-000000000201','10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203',now(),now());
insert into ppp_homework_private.answer(homework_id,student_id,question_id,typed_answer,ink,mark) values
 ('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1','synthetic answer','[{"id":"s","width":100,"height":100,"strokes":[]}]',1);
insert into ppp_homework_private.personalised(id,class_id,teacher_id,title,kind,subject_id,spec_points,question_count,due_at) values
 ('20000000-0000-4000-8000-000000000202','10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000201','Personalised','topic','test','["a"]',1,now());
insert into ppp_homework_private.personalised_recipient(homework_id,class_id,student_id,snapshot,pinned_at,started_at,submitted_at) values
 ('20000000-0000-4000-8000-000000000202','10000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','{"subjectId":"test","groups":[{"parts":[{"id":"q2","maxMarks":2}]}]}',now(),now(),now());
insert into ppp_homework_private.personalised_answer(homework_id,student_id,question_id,typed_answer,ink,mark) values
 ('20000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000203','q2','personalised answer',null,1);
set local role authenticated;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000201',true);
do $$ begin
 if public.teacher_review_homework('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203')->'answers'->0->>'typed_answer' <> 'synthetic answer' then raise exception 'Teacher cannot see submission'; end if;
 if public.teacher_review_homework('20000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000203')->'answers'->0->>'typed_answer' <> 'personalised answer' then raise exception 'Teacher cannot see personalised submission'; end if;
 perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000202','00000000-0000-4000-8000-000000000203','q2',2,'Personalised feedback');
 perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1',2,'First');
 perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1',3,'Changed');
 if public.teacher_homework_review_grades('20000000-0000-4000-8000-000000000201') <> '[{"student_id":"00000000-0000-4000-8000-000000000203","question_id":"q1","mark":3}]'::jsonb then raise exception 'Batch grades wrong or contain private data'; end if;
 if public.teacher_homework_review_grades('20000000-0000-4000-8000-000000000202')->0->>'mark' <> '2' then raise exception 'Personalised grades unavailable'; end if;
 begin perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1',4,'Bad'); raise exception 'Out-of-range mark accepted'; exception when sqlstate '22023' then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000202',true);
do $$ begin
 begin perform public.teacher_homework_review_grades('20000000-0000-4000-8000-000000000201'); raise exception 'Other teacher read grades'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_review_homework('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203'); raise exception 'Other teacher read answer'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1',1,'Bad'); raise exception 'Other teacher wrote review'; exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000204',true);
do $$ begin
 begin perform public.student_homework_reviews('20000000-0000-4000-8000-000000000201'); raise exception 'Other pupil read review'; exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000203',true);
do $$ declare reviews jsonb; begin
 reviews := public.student_homework_reviews('20000000-0000-4000-8000-000000000202');
 if reviews->0->>'feedback' <> 'Personalised feedback' then raise exception 'Personalised feedback unavailable'; end if;
 reviews := public.student_homework_reviews('20000000-0000-4000-8000-000000000201');
 if reviews->0->>'mark' <> '3' or reviews->0->>'feedback' <> 'Changed' then raise exception 'Pupil did not see changed review'; end if;
end $$;
reset role;
update ppp_homework_private.recipient set submitted_at=null where student_id='00000000-0000-4000-8000-000000000203';
set local role authenticated;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000201',true);
do $$ begin
 if jsonb_array_length(public.teacher_homework_review_grades('20000000-0000-4000-8000-000000000201')) <> 0 then raise exception 'Draft grades leaked'; end if;
 begin perform public.teacher_review_homework('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203'); raise exception 'Teacher read draft'; exception when insufficient_privilege then null; end;
 begin perform public.teacher_save_homework_review('20000000-0000-4000-8000-000000000201','00000000-0000-4000-8000-000000000203','q1',1,'Bad'); raise exception 'Teacher wrote draft review'; exception when insufficient_privilege then null; end;
end $$;
reset role;
delete from ppp_teacher_private.members where class_id='10000000-0000-4000-8000-000000000201' and student_id='00000000-0000-4000-8000-000000000203';
set local role authenticated;
select set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000203',true);
do $$ begin
 begin perform public.student_homework_reviews('20000000-0000-4000-8000-000000000201'); raise exception 'Former pupil accessed review'; exception when insufficient_privilege then null; end;
end $$;
rollback;

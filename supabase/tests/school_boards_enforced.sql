-- Schools step 4, classes follow the school's exam boards: rollback-only synthetic accounts.
-- Run in a disposable local database.
begin;
insert into auth.users(id,email,raw_user_meta_data) values
 ('16000000-0000-4000-8000-000000000001','reach.slt@example.invalid','{"display_name":"Reach SLT"}'),
 ('16000000-0000-4000-8000-000000000002','reach.teacher@example.invalid','{"display_name":"Reach Teacher"}'),
 ('16000000-0000-4000-8000-000000000003','oak.teacher@example.invalid','{"display_name":"Oak Teacher"}'),
 ('16000000-0000-4000-8000-000000000004','loose.teacher@example.invalid','{"display_name":"No School"}');
insert into ppp_teacher_private.schools(id, name, domain) values ('oak', 'Oak Test School', 'oak.example.invalid');
insert into ppp_teacher_private.staff(user_id, school_id, role) values
 ('16000000-0000-4000-8000-000000000001','reach','slt'),('16000000-0000-4000-8000-000000000002','reach','teacher'),
 ('16000000-0000-4000-8000-000000000003','oak','teacher'),('16000000-0000-4000-8000-000000000004',null,'teacher');
create function pg_temp.claim(id text) returns text language sql as $$ select set_config('request.jwt.claim.sub',id,true) $$;
set local role authenticated;

-- Before Reach chooses, any Physics board is fine.
select pg_temp.claim('16000000-0000-4000-8000-000000000002');
do $$ declare c jsonb; begin
 c := public.teacher_create_class('Old Edexcel physics', 'EDX_ALEVEL_PHYS_9PH0');
 perform set_config('test.old_class', c->>'id', true);
end $$;

-- Reach's SLT picks AQA Physics and both OCR Psychology specs.
select pg_temp.claim('16000000-0000-4000-8000-000000000001');
select public.slt_set_course('a-level-physics', array['AQA_ALEVEL_PHYS_7408']);
select public.slt_set_course('a-level-psychology', array['OCR_ALEVEL_PSYCH_H567','OCR_ALEVEL_PSYCH_H569']);

select pg_temp.claim('16000000-0000-4000-8000-000000000002');
do $$ declare old uuid := current_setting('test.old_class')::uuid; begin
 -- The chosen board, either changeover spec, an unset course and a subject in no course all work.
 perform public.teacher_create_class('AQA physics', 'AQA_ALEVEL_PHYS_7408');
 perform public.teacher_create_class('Y13 psychology', 'OCR_ALEVEL_PSYCH_H567');
 perform public.teacher_create_class('Y12 psychology', 'OCR_ALEVEL_PSYCH_H569');
 perform public.teacher_create_class('Biology', 'OCR_ALEVEL_BIO_H420');
 perform public.teacher_create_class('Maths', 'GCSE_MATHS');
 -- Another Physics board is refused, and so is an unticked Psychology spec.
 begin perform public.teacher_create_class('Edexcel physics', 'EDX_ALEVEL_PHYS_9PH0'); raise exception 'other board accepted';
   exception when sqlstate 'PT409' then null; end;
 begin perform public.teacher_create_class('AQA psychology', 'AQA_ALEVEL_PSYCH_7182'); raise exception 'unticked spec accepted';
   exception when sqlstate 'PT409' then null; end;
 -- A class made before the choice keeps its board, and can still be renamed.
 perform public.teacher_update_class(old, p_name => 'Renamed');
 assert (select public.teacher_class(old)->>'name') = 'Renamed';
 -- It cannot move to another unticked board, but can move to the chosen one.
 begin perform public.teacher_update_class(old, p_subject_id => 'OCR_ALEVEL_PHYS_H556'); raise exception 'class moved to other board';
   exception when sqlstate 'PT409' then null; end;
 perform public.teacher_update_class(old, p_subject_id => 'AQA_ALEVEL_PHYS_7408');
end $$;
reset role;

do $$ begin
 assert not ppp_teacher_private.board_allowed('reach', 'EDX_ALEVEL_PHYS_9PH0');
 assert ppp_teacher_private.board_allowed('reach', 'AQA_ALEVEL_PHYS_7408');
 assert ppp_teacher_private.board_allowed('oak', 'EDX_ALEVEL_PHYS_9PH0');
 assert ppp_teacher_private.board_allowed(null, 'EDX_ALEVEL_PHYS_9PH0');
 assert ppp_teacher_private.board_allowed('reach', 'NOT_IN_ANY_COURSE');
end $$;
-- Moving an Oak class with an off-board subject into Reach is refused.
insert into ppp_teacher_private.classes(id, teacher_id, name, join_code, subject_id) values
 ('26000000-0000-4000-8000-000000000001','16000000-0000-4000-8000-000000000003','Oak edexcel','ABCDEF7001','EDX_ALEVEL_PHYS_9PH0');
do $$ begin
 assert (select school_id from ppp_teacher_private.classes where id = '26000000-0000-4000-8000-000000000001') = 'oak';
 begin update ppp_teacher_private.classes set school_id = 'reach' where id = '26000000-0000-4000-8000-000000000001';
   raise exception 'class moved into a school with another board'; exception when sqlstate 'PT409' then null; end;
end $$;

-- Oak has not chosen, so its teacher can use any board; so can a teacher with no school.
set local role authenticated;
select pg_temp.claim('16000000-0000-4000-8000-000000000003');
select public.teacher_create_class('Oak edexcel 2', 'EDX_ALEVEL_PHYS_9PH0');
select pg_temp.claim('16000000-0000-4000-8000-000000000004');
select public.teacher_create_class('Loose edexcel', 'EDX_ALEVEL_PHYS_9PH0');
reset role;
rollback;

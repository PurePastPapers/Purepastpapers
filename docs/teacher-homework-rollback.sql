-- Local/operator rollback for phase 2 only. THIS DELETES HOMEWORK, ANSWERS AND MARKS.
-- Stop all homework traffic and back up/export data first. Roll back phases 4 and 3
-- before this file: their objects depend on the phase 2 schema and helpers.
-- Deliberately no CASCADE: unexpected dependencies stop and roll back the transaction.
begin;
do $$ begin
 if to_regclass('ppp_homework_private.review') is not null
 or to_regclass('ppp_homework_private.personalised') is not null then
  raise exception 'Roll back phase 4 and phase 3 first';
 end if;
end $$;
drop function public.teacher_list_homework(uuid);
drop function public.teacher_homework_results(uuid);
drop function public.teacher_create_homework(uuid,text,text,timestamptz,jsonb,text,uuid);
drop function public.student_submit_homework(uuid,jsonb);
drop function public.student_reveal_homework_answer(uuid,text,text,jsonb);
drop function public.student_start_homework(uuid);
drop function public.student_list_homework();
drop function ppp_homework_private.valid_ink(jsonb);
drop function ppp_homework_private.valid_snapshot(jsonb);
drop function ppp_homework_private.parts(jsonb);
drop table ppp_homework_private.answer;
drop table ppp_homework_private.recipient;
drop table ppp_homework_private.homework;
drop schema ppp_homework_private;
commit;

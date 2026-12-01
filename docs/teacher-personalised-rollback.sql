-- Local/operator rollback for phase 3. THIS DELETES PERSONALISED HOMEWORK,
-- ANSWERS AND MARKS. Stop traffic and back up/export data first. Roll back phase 4
-- first; it depends on these tables. No CASCADE: unexpected dependencies abort.
begin;
do $$ begin
 if to_regclass('ppp_homework_private.personalised_review') is not null then
  raise exception 'Roll back phase 4 first';
 end if;
end $$;
drop function public.teacher_personalised_results(uuid);
drop function public.student_submit_personalised_homework(uuid,jsonb);
drop function public.student_reveal_personalised_answer(uuid,text,text,jsonb);
drop function public.student_pin_personalised_homework(uuid);
drop function public.student_list_personalised_homework();
drop function public.teacher_list_personalised_homework(uuid);
drop function public.teacher_create_personalised_homework(uuid,text,text,text,jsonb,integer,timestamptz,uuid[],jsonb);
drop function ppp_homework_private.pupil_homework_scores(uuid,text);
drop function ppp_homework_private.progress_timestamp(text);
drop table ppp_homework_private.personalised_answer;
drop table ppp_homework_private.personalised_recipient;
drop table ppp_homework_private.personalised;
commit;

-- AI marking feedback kept with a teacher's homework review ("AI marked, you check").
-- The teacher's screen asks for an AI suggestion; when the teacher saves their mark the
-- suggestion's "Good" / "Next time" points are stored with it. Pupils see them only once
-- the teacher has saved the review, through student_homework_reviews as before.
alter table ppp_homework_private.review add column ai_feedback jsonb
  check (ai_feedback is null or (jsonb_typeof(ai_feedback) = 'object' and octet_length(ai_feedback::text) <= 16000));
alter table ppp_homework_private.personalised_review add column ai_feedback jsonb
  check (ai_feedback is null or (jsonb_typeof(ai_feedback) = 'object' and octet_length(ai_feedback::text) <= 16000));

drop function public.teacher_save_homework_review(uuid,uuid,text,integer,text);
create function public.teacher_save_homework_review(p_homework_id uuid,p_student_id uuid,p_question_id text,p_mark integer,p_feedback text,p_ai_feedback jsonb default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare maximum integer; result jsonb; personalised boolean := false;
begin
 select (p->>'maxMarks')::integer into maximum
 from ppp_homework_private.homework h join ppp_homework_private.recipient r on r.homework_id=h.id
 join ppp_homework_private.answer a on a.homework_id=r.homework_id and a.student_id=r.student_id
 cross join lateral ppp_homework_private.parts(h.snapshot) p
 where h.id=p_homework_id and r.student_id=p_student_id and r.submitted_at is not null
 and a.question_id=p_question_id and p->>'id'=p_question_id
 and ppp_teacher_private.is_teacher(h.class_id)
 and exists(select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id);
 if maximum is null then
  select (p->>'maxMarks')::integer into maximum
  from ppp_homework_private.personalised h join ppp_homework_private.personalised_recipient r on r.homework_id=h.id
  join ppp_homework_private.personalised_answer a on a.homework_id=r.homework_id and a.student_id=r.student_id
  cross join lateral ppp_homework_private.parts(r.snapshot) p
  where h.id=p_homework_id and r.student_id=p_student_id and r.submitted_at is not null
   and a.question_id=p_question_id and p->>'id'=p_question_id and ppp_teacher_private.is_teacher(h.class_id)
   and exists(select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id);
  personalised := maximum is not null;
 end if;
 if maximum is null then raise exception 'Submission unavailable' using errcode='42501'; end if;
 if p_mark is null or p_mark < 0 or p_mark > maximum or p_feedback is null or char_length(p_feedback)>1000
   or (p_ai_feedback is not null and (jsonb_typeof(p_ai_feedback) <> 'object' or octet_length(p_ai_feedback::text) > 16000)) then
   raise exception 'Invalid review' using errcode='22023'; end if;
 if personalised then
 insert into ppp_homework_private.personalised_review(homework_id,student_id,question_id,teacher_id,mark,feedback,ai_feedback)
 values(p_homework_id,p_student_id,p_question_id,auth.uid(),p_mark,p_feedback,p_ai_feedback)
 on conflict(homework_id,student_id,question_id) do update set teacher_id=excluded.teacher_id,mark=excluded.mark,feedback=excluded.feedback,ai_feedback=excluded.ai_feedback,updated_at=clock_timestamp()
 returning jsonb_build_object('question_id',question_id,'mark',mark,'feedback',feedback,'ai_feedback',ai_feedback,'updated_at',updated_at) into result;
 else
 insert into ppp_homework_private.review(homework_id,student_id,question_id,teacher_id,mark,feedback,ai_feedback)
 values(p_homework_id,p_student_id,p_question_id,auth.uid(),p_mark,p_feedback,p_ai_feedback)
 on conflict(homework_id,student_id,question_id) do update set teacher_id=excluded.teacher_id,mark=excluded.mark,feedback=excluded.feedback,ai_feedback=excluded.ai_feedback,updated_at=clock_timestamp()
 returning jsonb_build_object('question_id',question_id,'mark',mark,'feedback',feedback,'ai_feedback',ai_feedback,'updated_at',updated_at) into result;
 end if;
 return result;
end $$;

create or replace function public.teacher_review_homework(p_homework_id uuid, p_student_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare result jsonb;
begin
 select jsonb_build_object('homework_id',h.id,'title',h.title,'snapshot',h.snapshot,'submitted_at',r.submitted_at,'marking',h.marking,
 'answers', coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'typed_answer',a.typed_answer,
 'ink',a.ink,'mark',a.mark,'review',case when v.question_id is null then null else jsonb_build_object('mark',v.mark,'feedback',v.feedback,'ai_feedback',v.ai_feedback,'updated_at',v.updated_at) end))
 from ppp_homework_private.answer a left join ppp_homework_private.review v using(homework_id,student_id,question_id)
 where a.homework_id=h.id and a.student_id=r.student_id),'[]'::jsonb)) into result
 from ppp_homework_private.homework h join ppp_homework_private.recipient r on r.homework_id=h.id
 where h.id=p_homework_id and r.student_id=p_student_id and r.submitted_at is not null
 and ppp_teacher_private.is_teacher(h.class_id)
 and exists(select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id);
 if result is null then
  select jsonb_build_object('homework_id',h.id,'title',h.title,'snapshot',r.snapshot,'submitted_at',r.submitted_at,'marking',h.marking,
   'answers',coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'typed_answer',a.typed_answer,'ink',a.ink,'mark',a.mark,
     'review',case when v.question_id is null then null else jsonb_build_object('mark',v.mark,'feedback',v.feedback,'ai_feedback',v.ai_feedback,'updated_at',v.updated_at) end))
    from ppp_homework_private.personalised_answer a left join ppp_homework_private.personalised_review v using(homework_id,student_id,question_id)
    where a.homework_id=h.id and a.student_id=r.student_id),'[]'::jsonb)) into result
  from ppp_homework_private.personalised h join ppp_homework_private.personalised_recipient r on r.homework_id=h.id
  where h.id=p_homework_id and r.student_id=p_student_id and r.submitted_at is not null
   and ppp_teacher_private.is_teacher(h.class_id)
   and exists(select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id);
 end if;
 if result is null then raise exception 'Submission unavailable' using errcode='42501'; end if;
 return result;
end $$;

create or replace function public.student_homework_reviews(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare result jsonb;
begin
 if not exists(select 1 from ppp_homework_private.recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=p_homework_id and r.student_id=auth.uid() and r.submitted_at is not null)
 and not exists(select 1 from ppp_homework_private.personalised_recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=p_homework_id and r.student_id=auth.uid() and r.submitted_at is not null) then
   raise exception 'Submission unavailable' using errcode='42501'; end if;
 select coalesce(jsonb_agg(jsonb_build_object('question_id',v.question_id,'mark',v.mark,'feedback',v.feedback,'ai_feedback',v.ai_feedback,'updated_at',v.updated_at)), '[]'::jsonb) into result
 from (select question_id,mark,feedback,ai_feedback,updated_at from ppp_homework_private.review where homework_id=p_homework_id and student_id=auth.uid()
 union all select question_id,mark,feedback,ai_feedback,updated_at from ppp_homework_private.personalised_review where homework_id=p_homework_id and student_id=auth.uid()) v;
 return result;
end $$;

revoke all on function public.teacher_save_homework_review(uuid,uuid,text,integer,text,jsonb) from public, anon;
grant execute on function public.teacher_save_homework_review(uuid,uuid,text,integer,text,jsonb) to authenticated;

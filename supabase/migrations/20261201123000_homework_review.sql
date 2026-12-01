-- Reviews are separate from pupil self marks and from personal progress.
create table ppp_homework_private.review (
 homework_id uuid not null,
 student_id uuid not null,
 question_id text not null,
 teacher_id uuid not null references auth.users(id),
 mark integer not null check (mark >= 0),
 feedback text not null check (char_length(feedback) <= 1000),
 updated_at timestamptz not null default clock_timestamp(),
 primary key (homework_id, student_id, question_id),
 foreign key (homework_id, student_id, question_id)
   references ppp_homework_private.answer(homework_id, student_id, question_id) on delete cascade
);
alter table ppp_homework_private.review enable row level security;
revoke all on ppp_homework_private.review from public, anon, authenticated;
create table ppp_homework_private.personalised_review (
 homework_id uuid not null, student_id uuid not null, question_id text not null,
 teacher_id uuid not null references auth.users(id), mark integer not null check(mark >= 0),
 feedback text not null check(char_length(feedback) <= 1000), updated_at timestamptz not null default clock_timestamp(),
 primary key(homework_id,student_id,question_id),
 foreign key(homework_id,student_id,question_id) references ppp_homework_private.personalised_answer(homework_id,student_id,question_id) on delete cascade
);
alter table ppp_homework_private.personalised_review enable row level security;
revoke all on ppp_homework_private.personalised_review from public, anon, authenticated;


create function public.teacher_review_homework(p_homework_id uuid, p_student_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare result jsonb;
begin
 select jsonb_build_object('homework_id',h.id,'title',h.title,'snapshot',h.snapshot,'submitted_at',r.submitted_at,
 'answers', coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'typed_answer',a.typed_answer,
 'ink',a.ink,'mark',a.mark,'review',case when v.question_id is null then null else jsonb_build_object('mark',v.mark,'feedback',v.feedback,'updated_at',v.updated_at) end))
 from ppp_homework_private.answer a left join ppp_homework_private.review v using(homework_id,student_id,question_id)
 where a.homework_id=h.id and a.student_id=r.student_id),'[]'::jsonb)) into result
 from ppp_homework_private.homework h join ppp_homework_private.recipient r on r.homework_id=h.id
 where h.id=p_homework_id and r.student_id=p_student_id and r.submitted_at is not null
 and ppp_teacher_private.is_teacher(h.class_id)
 and exists(select 1 from ppp_teacher_private.members m where m.class_id=h.class_id and m.student_id=r.student_id);
 if result is null then
  select jsonb_build_object('homework_id',h.id,'title',h.title,'snapshot',r.snapshot,'submitted_at',r.submitted_at,
   'answers',coalesce((select jsonb_agg(jsonb_build_object('question_id',a.question_id,'typed_answer',a.typed_answer,'ink',a.ink,'mark',a.mark,
     'review',case when v.question_id is null then null else jsonb_build_object('mark',v.mark,'feedback',v.feedback,'updated_at',v.updated_at) end))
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

create function public.teacher_save_homework_review(p_homework_id uuid,p_student_id uuid,p_question_id text,p_mark integer,p_feedback text) returns jsonb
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
 if p_mark is null or p_mark < 0 or p_mark > maximum or p_feedback is null or char_length(p_feedback)>1000 then
   raise exception 'Invalid review' using errcode='22023'; end if;
 if personalised then
 insert into ppp_homework_private.personalised_review(homework_id,student_id,question_id,teacher_id,mark,feedback)
 values(p_homework_id,p_student_id,p_question_id,auth.uid(),p_mark,p_feedback)
 on conflict(homework_id,student_id,question_id) do update set teacher_id=excluded.teacher_id,mark=excluded.mark,feedback=excluded.feedback,updated_at=clock_timestamp()
 returning jsonb_build_object('question_id',question_id,'mark',mark,'feedback',feedback,'updated_at',updated_at) into result;
 else
 insert into ppp_homework_private.review(homework_id,student_id,question_id,teacher_id,mark,feedback)
 values(p_homework_id,p_student_id,p_question_id,auth.uid(),p_mark,p_feedback)
 on conflict(homework_id,student_id,question_id) do update set teacher_id=excluded.teacher_id,mark=excluded.mark,feedback=excluded.feedback,updated_at=clock_timestamp()
 returning jsonb_build_object('question_id',question_id,'mark',mark,'feedback',feedback,'updated_at',updated_at) into result;
 end if;
 return result;
end $$;

create function public.student_homework_reviews(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare result jsonb;
begin
 if not exists(select 1 from ppp_homework_private.recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=p_homework_id and r.student_id=auth.uid() and r.submitted_at is not null)
 and not exists(select 1 from ppp_homework_private.personalised_recipient r join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id where r.homework_id=p_homework_id and r.student_id=auth.uid() and r.submitted_at is not null) then
   raise exception 'Submission unavailable' using errcode='42501'; end if;
 select coalesce(jsonb_agg(jsonb_build_object('question_id',v.question_id,'mark',v.mark,'feedback',v.feedback,'updated_at',v.updated_at)), '[]'::jsonb) into result
 from (select question_id,mark,feedback,updated_at from ppp_homework_private.review where homework_id=p_homework_id and student_id=auth.uid()
 union all select question_id,mark,feedback,updated_at from ppp_homework_private.personalised_review where homework_id=p_homework_id and student_id=auth.uid()) v;
 return result;
end $$;
revoke all on function public.teacher_review_homework(uuid,uuid), public.teacher_save_homework_review(uuid,uuid,text,integer,text), public.student_homework_reviews(uuid) from public, anon;
grant execute on function public.teacher_review_homework(uuid,uuid), public.teacher_save_homework_review(uuid,uuid,text,integer,text), public.student_homework_reviews(uuid) to authenticated;

-- Batch results expose review grades only. Answers, ink and feedback stay in the
-- individual review RPC. The same class and current-membership checks apply.
create function public.teacher_homework_review_grades(p_homework_id uuid) returns jsonb
language plpgsql security definer set search_path = pg_catalog, ppp_homework_private as $$
declare cid uuid; grades jsonb;
begin
 select h.class_id into cid from ppp_homework_private.homework h where h.id=p_homework_id;
 if cid is null then select h.class_id into cid from ppp_homework_private.personalised h where h.id=p_homework_id; end if;
 if cid is null or not coalesce(ppp_teacher_private.is_teacher(cid),false) then
  raise exception 'Homework unavailable' using errcode='42501';
 end if;
 select coalesce(jsonb_agg(jsonb_build_object('student_id',x.student_id,'question_id',x.question_id,'mark',x.mark)), '[]'::jsonb) into grades
 from (
  select v.student_id,v.question_id,v.mark from ppp_homework_private.review v
  join ppp_homework_private.recipient r on r.homework_id=v.homework_id and r.student_id=v.student_id
  join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id
  where v.homework_id=p_homework_id and r.class_id=cid and r.submitted_at is not null
  union all
  select v.student_id,v.question_id,v.mark from ppp_homework_private.personalised_review v
  join ppp_homework_private.personalised_recipient r on r.homework_id=v.homework_id and r.student_id=v.student_id
  join ppp_teacher_private.members m on m.class_id=r.class_id and m.student_id=r.student_id
  where v.homework_id=p_homework_id and r.class_id=cid and r.submitted_at is not null
 ) x;
 return grades;
end $$;
revoke all on function public.teacher_homework_review_grades(uuid) from public, anon;
grant execute on function public.teacher_homework_review_grades(uuid) to authenticated;

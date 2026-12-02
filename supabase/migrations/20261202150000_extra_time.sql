-- Extra time for pupils with exam access arrangements, and an optional time limit on homework.
-- * A teacher sets extra time per pupil per class (0 to 100 percent).
-- * Fixed homework (paper, test, question set) can have a time limit in minutes.
--   Each pupil's limit is the time limit plus their extra time, rounded up to whole minutes.
-- New functions only, so the homework functions from the rework stay unchanged.

alter table ppp_teacher_private.members
 add column if not exists extra_time_pct smallint not null default 0 check (extra_time_pct between 0 and 100);
alter table ppp_homework_private.homework
 add column if not exists time_limit_minutes integer check (time_limit_minutes is null or time_limit_minutes between 1 and 600);

create or replace function public.teacher_set_extra_time(p_class_id uuid,p_student_id uuid,p_pct integer) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 if p_pct is null or p_pct not between 0 and 100 then raise exception 'Extra time must be 0 to 100 percent' using errcode='22023'; end if;
 update ppp_teacher_private.members set extra_time_pct=p_pct where class_id=p_class_id and student_id=p_student_id;
 if not found then raise exception 'Pupil unavailable' using errcode='42501'; end if;
end $$;

create or replace function public.teacher_class_extra_time(p_class_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
 if not coalesce(ppp_teacher_private.is_teacher(p_class_id),false) then raise exception 'Class unavailable' using errcode='42501'; end if;
 return coalesce((select jsonb_object_agg(m.student_id::text,m.extra_time_pct) from ppp_teacher_private.members m where m.class_id=p_class_id),'{}'::jsonb);
end $$;

create or replace function public.teacher_set_homework_time_limit(p_homework_id uuid,p_minutes integer) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if p_minutes is not null and p_minutes not between 1 and 600 then raise exception 'Time limit must be 1 to 600 minutes' using errcode='22023'; end if;
 update ppp_homework_private.homework h set time_limit_minutes=p_minutes
 where h.id=p_homework_id and h.teacher_id=auth.uid() and coalesce(ppp_teacher_private.is_teacher(h.class_id),false);
 if not found then raise exception 'Homework unavailable' using errcode='42501'; end if;
end $$;

-- The teacher of the homework sees every pupil's extra time; a pupil sees only their own.
create or replace function public.homework_timing(p_homework_id uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare h ppp_homework_private.homework%rowtype; v_pct integer; v_started timestamptz;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select * into h from ppp_homework_private.homework where id=p_homework_id;
 if not found then raise exception 'Homework unavailable' using errcode='42501'; end if;
 if h.teacher_id=auth.uid() and coalesce(ppp_teacher_private.is_teacher(h.class_id),false) then
  return jsonb_build_object('time_limit_minutes',h.time_limit_minutes,'extra',coalesce((select jsonb_object_agg(m.student_id::text,m.extra_time_pct)
   from ppp_teacher_private.members m join ppp_homework_private.recipient r on r.student_id=m.student_id and r.homework_id=h.id where m.class_id=h.class_id),'{}'::jsonb));
 end if;
 select m.extra_time_pct,r.started_at into v_pct,v_started from ppp_homework_private.recipient r
  join ppp_teacher_private.members m on m.class_id=h.class_id and m.student_id=r.student_id
  where r.homework_id=h.id and r.student_id=auth.uid();
 if not found then raise exception 'Homework unavailable' using errcode='42501'; end if;
 return jsonb_build_object('time_limit_minutes',h.time_limit_minutes,'extra_time_pct',v_pct,'started_at',v_started);
end $$;

revoke all on function public.teacher_set_extra_time(uuid,uuid,integer), public.teacher_class_extra_time(uuid),
 public.teacher_set_homework_time_limit(uuid,integer), public.homework_timing(uuid) from public, anon;
grant execute on function public.teacher_set_extra_time(uuid,uuid,integer), public.teacher_class_extra_time(uuid),
 public.teacher_set_homework_time_limit(uuid,integer), public.homework_timing(uuid) to authenticated;

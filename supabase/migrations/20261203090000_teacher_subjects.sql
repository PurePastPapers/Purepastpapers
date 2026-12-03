-- Subjects a teacher teaches, chosen on the Account page (#/account).
-- Site subject ids from data/subjects.json. They put the teacher's own subjects
-- first when making a class; existing classes keep their own subject.
-- Additive: one column and two functions.

alter table ppp_teacher_private.staff add column if not exists subjects text[] not null default '{}';
alter table ppp_teacher_private.staff
  drop constraint if exists staff_subjects_check,
  add constraint staff_subjects_check check (
    cardinality(subjects) <= 60
    and array_to_string(subjects, ',') ~ '^([A-Z0-9_]{3,60}(,|$))*$');

-- The caller's subjects, plus what they wrote on their approved teacher request
-- (free text per level) so the page can suggest subjects until they choose.
create or replace function public.teacher_my_subjects() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_subjects text[];
begin
  select s.subjects into v_subjects from ppp_teacher_private.staff s where s.user_id = auth.uid();
  if not found then raise sqlstate 'PT403' using message = 'Only teachers can do this'; end if;
  return jsonb_build_object('subjects', to_jsonb(v_subjects),
    'applied', coalesce((select a.teaching from ppp_teacher_private.applications a
      where a.user_id = auth.uid() and a.status = 'approved' order by a.created_at desc limit 1), '[]'::jsonb));
end $$;

create or replace function public.teacher_set_subjects(p_subjects text[]) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_clean text[];
begin
  select coalesce(array_agg(distinct x order by x), '{}') into v_clean
    from unnest(coalesce(p_subjects, '{}')) x where x is not null;
  if cardinality(v_clean) > 60 or exists (select 1 from unnest(v_clean) x where x !~ '^[A-Z0-9_]{3,60}$') then
    raise sqlstate 'PT400' using message = 'Invalid subject'; end if;
  update ppp_teacher_private.staff set subjects = v_clean where user_id = auth.uid();
  if not found then raise sqlstate 'PT403' using message = 'Only teachers can do this'; end if;
  return public.teacher_my_subjects();
end $$;

revoke all on function public.teacher_my_subjects(), public.teacher_set_subjects(text[]) from public, anon;
grant execute on function public.teacher_my_subjects(), public.teacher_set_subjects(text[]) to authenticated;

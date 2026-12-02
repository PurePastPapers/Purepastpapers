-- Joining a class (pupil join page, js/ui/views/join-class.js).
-- 1. class_join_preview: shows a code's class, subject and teacher BEFORE joining, signed out too,
--    so the page can say exactly what the teacher will see. Nothing about pupils is returned.
-- 2. Pupils who sign up from a class link get an account without a confirmation email (the
--    class-signup Edge Function). These service-role-only functions check the code, apply the
--    sign-up limits and add the new account to the class.
-- 3. teacher_join_class respects "let new pupils join"; teacher_my_classes names the teacher
--    and subject for the pupil's My classes page.

-- Shared with the classroom settings migration, which may land first or second.
alter table ppp_teacher_private.classes add column if not exists subject_id text;
alter table ppp_teacher_private.classes add column if not exists joining_open boolean not null default true;

-- One row per account made from a class link. Used for the sign-up limits; ip_hash is a salted
-- hash made by the Edge Function, never the address itself. Kept 30 days.
create table ppp_teacher_private.class_signups (
  user_id uuid primary key references auth.users(id) on delete cascade,
  class_id uuid not null references ppp_teacher_private.classes(id) on delete cascade,
  ip_hash text not null check (ip_hash ~ '^[a-f0-9]{64}$'),
  created_at timestamptz not null default now()
);
create index class_signups_class_time on ppp_teacher_private.class_signups (class_id, created_at);
create index class_signups_ip_time on ppp_teacher_private.class_signups (ip_hash, created_at);
alter table ppp_teacher_private.class_signups enable row level security;
revoke all on table ppp_teacher_private.class_signups from public, anon, authenticated;

create function ppp_teacher_private.teacher_name(p_teacher uuid) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),
    nullif(left(btrim(u.raw_user_meta_data->>'full_name'),100),''),
    nullif(left(btrim(u.raw_user_meta_data->>'name'),100),''), 'Your teacher')
  from auth.users u where u.id = p_teacher
$$;
revoke all on function ppp_teacher_private.teacher_name(uuid) from public, anon, authenticated;

-- A live class for a code: its teacher must still be staff and the class not archived (the
-- archived column comes from the classroom settings migration, so it is checked only if present).
create function ppp_teacher_private.class_for_code(p_code text) returns ppp_teacher_private.classes
language plpgsql stable security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
  if p_code is null or upper(btrim(p_code)) !~ '^[A-F0-9]{10}$' then return null; end if;
  select * into c from ppp_teacher_private.classes where join_code = upper(btrim(p_code));
  if not found or not exists (select 1 from ppp_teacher_private.staff where user_id = c.teacher_id) then return null; end if;
  if coalesce((to_jsonb(c)->>'archived')::boolean, false) then return null; end if;
  return c;
end $$;
revoke all on function ppp_teacher_private.class_for_code(text) from public, anon, authenticated;

create function public.class_join_preview(p_code text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
  c := ppp_teacher_private.class_for_code(p_code);
  if c.id is null then return null; end if;
  return jsonb_build_object('name', c.name, 'subject_id', c.subject_id, 'joining_open', c.joining_open,
    'teacher_name', ppp_teacher_private.teacher_name(c.teacher_id),
    -- null unless the signed-in account is already in the class; then its sharing choice.
    'member_sharing', (select m.sharing from ppp_teacher_private.members m where m.class_id = c.id and m.student_id = auth.uid()));
end $$;
revoke all on function public.class_join_preview(text) from public;
grant execute on function public.class_join_preview(text) to anon, authenticated;

create or replace function public.teacher_join_class(p_code text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
 if auth.uid() is null then raise sqlstate 'PT403' using message = 'Not available'; end if;
 c := ppp_teacher_private.class_for_code(p_code);
 if c.id is null or c.teacher_id = auth.uid() then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
 if not c.joining_open and not exists (select 1 from ppp_teacher_private.members where class_id = c.id and student_id = auth.uid()) then
   raise sqlstate 'PT409' using message = 'This class isn’t taking new pupils'; end if;
 insert into ppp_teacher_private.members(class_id,student_id) values(c.id,auth.uid()) on conflict do nothing;
 return jsonb_build_object('id',c.id,'name',c.name,'sharing', (select sharing from ppp_teacher_private.members where class_id=c.id and student_id=auth.uid()));
end $$;

create or replace function public.teacher_my_classes() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(jsonb_build_object('id',c.id,'name',c.name,'sharing',m.sharing,'subject_id',c.subject_id,
   'teacher_name',ppp_teacher_private.teacher_name(c.teacher_id)) order by c.created_at,c.id),'[]'::jsonb)
 from ppp_teacher_private.members m join ppp_teacher_private.classes c on c.id=m.class_id
 where m.student_id=auth.uid()
$$;

-- Limits for accounts made from a class link: 60 a day per class (a big class twice over),
-- 150 an hour from one network (a whole school behind one address).
create function public.class_signup_check(p_code text, p_ip_hash text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
  c := ppp_teacher_private.class_for_code(p_code);
  if c.id is null then return jsonb_build_object('ok', false, 'code', 'no_class'); end if;
  if not c.joining_open then return jsonb_build_object('ok', false, 'code', 'joining_closed'); end if;
  if (select count(*) from ppp_teacher_private.class_signups where class_id = c.id and created_at > now() - interval '1 day') >= 60
    or (select count(*) from ppp_teacher_private.class_signups where ip_hash = p_ip_hash and created_at > now() - interval '1 hour') >= 150 then
    return jsonb_build_object('ok', false, 'code', 'too_many'); end if;
  return jsonb_build_object('ok', true, 'class_id', c.id, 'name', c.name);
end $$;

create function public.class_signup_complete(p_class_id uuid, p_user_id uuid, p_ip_hash text, p_sharing boolean, p_policy_version text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c ppp_teacher_private.classes%rowtype;
begin
  select * into c from ppp_teacher_private.classes where id = p_class_id;
  if not found then raise sqlstate 'PT404' using message = 'Class unavailable'; end if;
  insert into ppp_teacher_private.class_signups(user_id, class_id, ip_hash) values (p_user_id, p_class_id, p_ip_hash);
  insert into ppp_teacher_private.members(class_id, student_id, sharing) values (p_class_id, p_user_id, coalesce(p_sharing, false))
    on conflict (class_id, student_id) do update set sharing = excluded.sharing;
  insert into public.privacy_acceptances(user_id, policy_version, age_confirmed, method)
    values (p_user_id, p_policy_version, true, 'signup') on conflict do nothing;
  delete from ppp_teacher_private.class_signups where created_at < now() - interval '30 days';
  return jsonb_build_object('id', c.id, 'name', c.name, 'sharing', coalesce(p_sharing, false));
end $$;

revoke all on function public.class_signup_check(text, text), public.class_signup_complete(uuid, uuid, text, boolean, text) from public, anon, authenticated;
grant execute on function public.class_signup_check(text, text), public.class_signup_complete(uuid, uuid, text, boolean, text) to service_role;

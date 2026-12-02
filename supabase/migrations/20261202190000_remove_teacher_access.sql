-- Administrators (site owners) can see every teacher and take teacher access away (William, 2 Dec).
-- Removing access takes the account off ppp_teacher_private.staff. Their classes, pupils and
-- homework are kept but closed: no teacher feature works for them and new pupils can't join.
-- Co-teachers who are still staff keep using a shared class. If the person is approved again,
-- everything comes back. Administrators can't be removed here (take them off site_owners first).

create table ppp_teacher_private.removals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  removed_by uuid references auth.users(id) on delete set null,
  note text check (char_length(note) <= 300),
  removed_at timestamptz not null default now()
);
alter table ppp_teacher_private.removals enable row level security;
revoke all on ppp_teacher_private.removals from public, anon, authenticated;

-- The bell can tell someone their teacher access was removed.
alter table ppp_notify_private.notification drop constraint if exists notification_kind_check;
alter table ppp_notify_private.notification add constraint notification_kind_check check (kind in (
  'homework_set','due_soon','reminder','marked','ai_approved',
  'handed_in','teacher_due_soon','deadline_passed','ai_waiting',
  'teacher_request','teacher_approved','teacher_declined','teacher_removed'));

-- Every teacher, administrators first, plus removals from the last 30 days.
create function public.owner_teachers() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not ppp_teacher_private.is_admin() then raise sqlstate 'PT403' using message = 'Not available'; end if;
  return jsonb_build_object(
    'teachers', coalesce((select jsonb_agg(t order by (t->>'is_admin')::boolean desc, t->>'name') from (
      select jsonb_build_object('user_id', s.user_id,
        'name', coalesce(a.full_name, ppp_teacher_private.account_name(s.user_id)),
        'email', u.email,
        'school', (select name from ppp_teacher_private.partner_schools where id = a.school_id),
        'approved_at', a.decided_at,
        'classes', (select count(*) from ppp_teacher_private.class_teachers ct where ct.teacher_id = s.user_id),
        'is_admin', exists (select 1 from public.site_owners o where o.user_id = s.user_id),
        'is_me', s.user_id = auth.uid()) as t
      from ppp_teacher_private.staff s join auth.users u on u.id = s.user_id
      left join lateral (select * from ppp_teacher_private.applications x where x.user_id = s.user_id and x.status = 'approved'
        order by x.decided_at desc limit 1) a on true) q), '[]'::jsonb),
    'removed', coalesce((select jsonb_agg(jsonb_build_object('user_id', r.user_id,
        'name', ppp_teacher_private.account_name(r.user_id), 'note', r.note, 'removed_at', r.removed_at,
        'removed_by_name', case when r.removed_by is null then null else ppp_teacher_private.account_name(r.removed_by) end)
        order by r.removed_at desc)
      from ppp_teacher_private.removals r where r.removed_at > now() - interval '30 days'), '[]'::jsonb));
end $$;

create function public.owner_remove_teacher(p_user uuid, p_note text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_note text := nullif(left(btrim(coalesce(p_note, '')), 300), ''); v_id uuid;
begin
  if not ppp_teacher_private.is_admin() then raise sqlstate 'PT403' using message = 'Not available'; end if;
  if exists (select 1 from public.site_owners where user_id = p_user) then
    raise sqlstate 'PT400' using message = 'Administrators keep teacher access'; end if;
  delete from ppp_teacher_private.staff where user_id = p_user;
  if not found then raise sqlstate 'PT409' using message = 'That account is no longer a teacher'; end if;
  -- Their old request no longer counts, so the sign-up page lets them ask again.
  update ppp_teacher_private.applications set status = 'withdrawn' where user_id = p_user and status in ('approved', 'pending');
  insert into ppp_teacher_private.removals(user_id, removed_by, note) values (p_user, auth.uid(), v_note) returning id into v_id;
  perform ppp_teacher_private.notify(p_user, 'teacher_removed',
    case when v_note is null then '{}'::jsonb else jsonb_build_object('note', v_note) end, 'trem:' || v_id);
  return public.owner_teachers();
end $$;

revoke all on function public.owner_teachers(), public.owner_remove_teacher(uuid, text) from public, anon;
grant execute on function public.owner_teachers(), public.owner_remove_teacher(uuid, text) to authenticated;

-- Scheduled homework (visible_at in the future) must stay hidden from pupils until it
-- appears: no "New homework" notification, no badge count, no "due soon", no reminders.
-- Bug (William, 10 Dec 2026): pupils were told about homework set to appear later,
-- because teacher_create_homework_scheduled inserts the recipients (firing notify_set)
-- before it stores visible_at.

-- 1. "New homework" waits until the end of the transaction (after visible_at is stored)
--    and is skipped for homework that has not appeared yet. sync() sends it later.
create or replace function ppp_notify_private.on_recipient_insert() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_p boolean := tg_table_name = 'personalised_recipient'; v_info jsonb;
begin
 if exists (select 1 from ppp_homework_private.homework h where not v_p and h.id = new.homework_id and h.visible_at > now())
    or exists (select 1 from ppp_homework_private.personalised h where v_p and h.id = new.homework_id and h.visible_at > now()) then
  return null;
 end if;
 v_info := ppp_notify_private.homework_info(new.homework_id, v_p);
 if v_info is null then return null; end if;
 perform ppp_notify_private.push(new.student_id, 'homework_set', v_info,
   'set:' || case when v_p then 'p:' else 'h:' end || new.homework_id);
 return null;
end $$;
drop trigger notify_set on ppp_homework_private.recipient;
drop trigger notify_set on ppp_homework_private.personalised_recipient;
create constraint trigger notify_set after insert on ppp_homework_private.recipient
 deferrable initially deferred for each row execute function ppp_notify_private.on_recipient_insert();
create constraint trigger notify_set after insert on ppp_homework_private.personalised_recipient
 deferrable initially deferred for each row execute function ppp_notify_private.on_recipient_insert();

-- 2. The pupil's homework, for the badge and reminders: only homework that has appeared,
--    with the pupil's own (extended) deadline.
drop function ppp_notify_private.my_homework(uuid);
create function ppp_notify_private.my_homework(p_user uuid) returns table (homework_id uuid, personalised boolean, due_at timestamptz, started_at timestamptz, submitted_at timestamptz, visible_at timestamptz)
language sql stable security definer set search_path = '' as $$
 select r.homework_id, false, coalesce(r.due_at, h.due_at), r.started_at, r.submitted_at, h.visible_at
 from ppp_homework_private.recipient r join ppp_homework_private.homework h on h.id = r.homework_id
 where r.student_id = p_user and (h.visible_at is null or h.visible_at <= now())
   and exists (select 1 from ppp_teacher_private.members m where m.class_id = h.class_id and m.student_id = p_user)
 union all
 select r.homework_id, true, coalesce(r.due_at, h.due_at), r.started_at, r.submitted_at, h.visible_at
 from ppp_homework_private.personalised_recipient r join ppp_homework_private.personalised h on h.id = r.homework_id
 where r.student_id = p_user and (h.visible_at is null or h.visible_at <= now())
   and exists (select 1 from ppp_teacher_private.members m where m.class_id = h.class_id and m.student_id = p_user)
$$;
revoke all on function ppp_notify_private.my_homework(uuid) from public, anon, authenticated;

-- 3. sync(): remove notifications about homework that is (again) scheduled for later,
--    and send "New homework" once scheduled homework has appeared.
create or replace function ppp_notify_private.sync(p_user uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v record;
begin
 delete from ppp_notify_private.notification where user_id = p_user and created_at < now() - interval '60 days';
 delete from ppp_notify_private.notification n where n.user_id = p_user and n.kind in ('homework_set','due_soon','reminder')
  and n.data ? 'homework_id' and (
   (not coalesce((n.data->>'personalised')::boolean, false) and exists (select 1 from ppp_homework_private.homework h where h.id::text = n.data->>'homework_id' and h.visible_at > now()))
   or (coalesce((n.data->>'personalised')::boolean, false) and exists (select 1 from ppp_homework_private.personalised h where h.id::text = n.data->>'homework_id' and h.visible_at > now())));
 for v in select * from ppp_notify_private.my_homework(p_user) where visible_at is not null and visible_at > now() - interval '30 days'
   and submitted_at is null and due_at > now() loop
  perform ppp_notify_private.push(p_user, 'homework_set', ppp_notify_private.homework_info(v.homework_id, v.personalised),
    'set:' || case when v.personalised then 'p:' else 'h:' end || v.homework_id);
 end loop;
 for v in select * from ppp_notify_private.my_homework(p_user) where submitted_at is null and due_at > now() and due_at <= now() + interval '24 hours' loop
  perform ppp_notify_private.push(p_user, 'due_soon', ppp_notify_private.homework_info(v.homework_id, v.personalised)
    || jsonb_build_object('started', v.started_at is not null), 'due:' || case when v.personalised then 'p:' else 'h:' end || v.homework_id);
 end loop;
 if exists (select 1 from ppp_teacher_private.staff where user_id = p_user) then
  for v in select * from ppp_notify_private.teacher_homework(p_user) where due_at > now() and due_at <= now() + interval '24 hours' loop
   perform ppp_notify_private.push(p_user, 'teacher_due_soon', ppp_notify_private.homework_info(v.homework_id, v.personalised)
     || jsonb_build_object('total', v.total, 'handed_in', v.handed_in), 'tdue:' || case when v.personalised then 'p:' else 'h:' end || v.homework_id);
  end loop;
  for v in select * from ppp_notify_private.teacher_homework(p_user) where due_at <= now() and due_at > now() - interval '7 days' and handed_in < total loop
   perform ppp_notify_private.push(p_user, 'deadline_passed', ppp_notify_private.homework_info(v.homework_id, v.personalised)
     || jsonb_build_object('total', v.total, 'handed_in', v.handed_in), 'closed:' || case when v.personalised then 'p:' else 'h:' end || v.homework_id);
  end loop;
 end if;
end $$;
revoke all on function ppp_notify_private.sync(uuid), ppp_notify_private.on_recipient_insert() from public, anon, authenticated;

-- 4. Clear notifications already sent about homework that has not appeared yet.
delete from ppp_notify_private.notification n where n.kind in ('homework_set','due_soon','reminder') and n.data ? 'homework_id' and (
 (not coalesce((n.data->>'personalised')::boolean, false) and exists (select 1 from ppp_homework_private.homework h where h.id::text = n.data->>'homework_id' and h.visible_at > now()))
 or (coalesce((n.data->>'personalised')::boolean, false) and exists (select 1 from ppp_homework_private.personalised h where h.id::text = n.data->>'homework_id' and h.visible_at > now())));

-- 5. Teachers cannot remind pupils about homework that has not appeared yet.
create function ppp_notify_private.guard_reminder() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
 if exists (select 1 from ppp_homework_private.homework h where not new.personalised and h.id = new.homework_id and h.visible_at > now())
    or exists (select 1 from ppp_homework_private.personalised h where new.personalised and h.id = new.homework_id and h.visible_at > now()) then
  raise exception 'This homework has not appeared for pupils yet' using errcode = '22023';
 end if;
 return new;
end $$;
create trigger guard_scheduled before insert on ppp_notify_private.reminder for each row execute function ppp_notify_private.guard_reminder();
revoke all on function ppp_notify_private.guard_reminder() from public, anon, authenticated;

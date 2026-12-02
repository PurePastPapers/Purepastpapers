-- On-site notifications (the bell), teacher reminders for missing homework and the pupil
-- homework count badge. Nothing here sends email. Browser roles only reach the public RPCs.
create schema if not exists ppp_notify_private;
revoke all on schema ppp_notify_private from public, anon, authenticated;

-- Pupil kinds: homework_set, due_soon, reminder, marked, ai_approved.
-- Teacher kinds: handed_in, teacher_due_soon, deadline_passed, ai_waiting.
-- Teacher sign-up kinds: teacher_request (site owners), teacher_approved, teacher_declined (applicant).
-- Other features add a notification with ppp_notify_private.push(user_id, kind, data, dedupe_key).
create table ppp_notify_private.notification (
 id bigint generated always as identity primary key,
 user_id uuid not null references auth.users(id) on delete cascade,
 kind text not null check (kind in ('homework_set','due_soon','reminder','marked','ai_approved',
   'handed_in','teacher_due_soon','deadline_passed','ai_waiting',
   'teacher_request','teacher_approved','teacher_declined')),
 data jsonb not null default '{}'::jsonb check (octet_length(data::text) <= 4000),
 dedupe_key text check (length(dedupe_key) <= 300),
 created_at timestamptz not null default clock_timestamp(),
 read_at timestamptz,
 unique (user_id, dedupe_key)
);
create index notification_user_created on ppp_notify_private.notification (user_id, created_at desc, id desc);

-- A missing row means the switch is on.
create table ppp_notify_private.pref (
 user_id uuid not null references auth.users(id) on delete cascade,
 kind text not null check (kind in ('homework_set','due_soon','reminder','marked',
   'handed_in','teacher_due_soon','deadline_passed','ai_waiting','teacher_request')),
 enabled boolean not null,
 primary key (user_id, kind)
);

-- Every reminder a teacher sends, so the results page can say "last reminded" and
-- each pupil can be reminded at most once per day (UK date) per homework.
create table ppp_notify_private.reminder (
 homework_id uuid not null,
 personalised boolean not null,
 student_id uuid not null references auth.users(id) on delete cascade,
 teacher_id uuid not null references auth.users(id) on delete cascade,
 sent_at timestamptz not null default clock_timestamp()
);
create index reminder_lookup on ppp_notify_private.reminder (homework_id, personalised, student_id, sent_at desc);

alter table ppp_notify_private.notification enable row level security;
alter table ppp_notify_private.pref enable row level security;
alter table ppp_notify_private.reminder enable row level security;
revoke all on all tables in schema ppp_notify_private from public, anon, authenticated;

create function ppp_notify_private.display_name(p_user uuid) returns text
language sql stable security definer set search_path = '' as $$
 select coalesce((select coalesce(nullif(left(btrim(u.raw_user_meta_data->>'display_name'),100),''),
   nullif(left(btrim(u.raw_user_meta_data->>'name'),100),'')) from auth.users u where u.id = p_user), 'Someone')
$$;

-- Adds one notification unless the user switched that kind off or it already exists.
-- Returns 'sent', 'muted' or 'duplicate'. p_refresh moves an existing one back to the top as unread.
create function ppp_notify_private.push(p_user uuid, p_kind text, p_data jsonb, p_dedupe text default null, p_refresh boolean default false) returns text
language plpgsql security definer set search_path = '' as $$
declare v_pref text := case when p_kind = 'ai_approved' then 'marked' else p_kind end;
begin
 if p_user is null then return 'muted'; end if;
 if exists (select 1 from ppp_notify_private.pref where user_id = p_user and kind = v_pref and not enabled) then return 'muted'; end if;
 if p_refresh and p_dedupe is not null then
  insert into ppp_notify_private.notification(user_id, kind, data, dedupe_key) values (p_user, p_kind, coalesce(p_data,'{}'::jsonb), p_dedupe)
  on conflict (user_id, dedupe_key) do update set data = excluded.data, created_at = clock_timestamp(), read_at = null;
  return 'sent';
 end if;
 insert into ppp_notify_private.notification(user_id, kind, data, dedupe_key) values (p_user, p_kind, coalesce(p_data,'{}'::jsonb), p_dedupe)
 on conflict (user_id, dedupe_key) do nothing;
 return case when found then 'sent' else 'duplicate' end;
end $$;

-- The facts every homework notification carries, for either kind of homework.
create function ppp_notify_private.homework_info(p_homework_id uuid, p_personalised boolean) returns jsonb
language sql stable security definer set search_path = '' as $$
 select jsonb_build_object('homework_id', h.id, 'personalised', p_personalised, 'title', h.title, 'due_at', h.due_at,
   'class_id', c.id, 'class_name', c.name, 'teacher_id', h.teacher_id, 'teacher_name', ppp_notify_private.display_name(h.teacher_id))
 from (select id, class_id, teacher_id, title, due_at from ppp_homework_private.homework where not p_personalised and id = p_homework_id
       union all
       select id, class_id, teacher_id, title, due_at from ppp_homework_private.personalised where p_personalised and id = p_homework_id) h
 join ppp_teacher_private.classes c on c.id = h.class_id
$$;

-- Triggers: homework set (pupil), handed in (teacher), marked by the teacher (pupil).
create function ppp_notify_private.on_recipient_insert() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_p boolean := tg_table_name = 'personalised_recipient';
begin
 perform ppp_notify_private.push(new.student_id, 'homework_set', ppp_notify_private.homework_info(new.homework_id, v_p),
   'set:' || case when v_p then 'p:' else 'h:' end || new.homework_id);
 return null;
end $$;
create function ppp_notify_private.on_recipient_submit() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_p boolean := tg_table_name = 'personalised_recipient'; v_info jsonb;
begin
 if old.submitted_at is null and new.submitted_at is not null then
  v_info := ppp_notify_private.homework_info(new.homework_id, v_p);
  perform ppp_notify_private.push((v_info->>'teacher_id')::uuid, 'handed_in',
    v_info || jsonb_build_object('student_id', new.student_id, 'student_name', ppp_notify_private.display_name(new.student_id),
      'late_seconds', greatest(0, extract(epoch from new.submitted_at - (v_info->>'due_at')::timestamptz))::bigint),
    'in:' || case when v_p then 'p:' else 'h:' end || new.homework_id || ':' || new.student_id);
  -- A pupil who has handed in no longer needs an unread "due tomorrow" or reminder about it.
  update ppp_notify_private.notification set read_at = clock_timestamp()
   where user_id = new.student_id and read_at is null and kind in ('due_soon','reminder')
     and data->>'homework_id' = new.homework_id::text and (data->>'personalised')::boolean = v_p;
 end if;
 return null;
end $$;
create function ppp_notify_private.on_review_saved() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_p boolean := tg_table_name = 'personalised_review';
begin
 -- One notification per homework: further marks refresh it rather than adding more.
 perform ppp_notify_private.push(new.student_id, 'marked', ppp_notify_private.homework_info(new.homework_id, v_p),
   'marked:' || case when v_p then 'p:' else 'h:' end || new.homework_id, true);
 return null;
end $$;
create trigger notify_set after insert on ppp_homework_private.recipient for each row execute function ppp_notify_private.on_recipient_insert();
create trigger notify_set after insert on ppp_homework_private.personalised_recipient for each row execute function ppp_notify_private.on_recipient_insert();
create trigger notify_submit after update of submitted_at on ppp_homework_private.recipient for each row execute function ppp_notify_private.on_recipient_submit();
create trigger notify_submit after update of submitted_at on ppp_homework_private.personalised_recipient for each row execute function ppp_notify_private.on_recipient_submit();
create trigger notify_marked after insert or update on ppp_homework_private.review for each row execute function ppp_notify_private.on_review_saved();
create trigger notify_marked after insert or update on ppp_homework_private.personalised_review for each row execute function ppp_notify_private.on_review_saved();

-- All homework a user is a current recipient of, both kinds, for the badge and due reminders.
create function ppp_notify_private.my_homework(p_user uuid) returns table (homework_id uuid, personalised boolean, due_at timestamptz, started_at timestamptz, submitted_at timestamptz)
language sql stable security definer set search_path = '' as $$
 select r.homework_id, false, h.due_at, r.started_at, r.submitted_at
 from ppp_homework_private.recipient r join ppp_homework_private.homework h on h.id = r.homework_id
 where r.student_id = p_user and exists (select 1 from ppp_teacher_private.members m where m.class_id = h.class_id and m.student_id = p_user)
 union all
 select r.homework_id, true, h.due_at, r.started_at, r.submitted_at
 from ppp_homework_private.personalised_recipient r join ppp_homework_private.personalised h on h.id = r.homework_id
 where r.student_id = p_user and exists (select 1 from ppp_teacher_private.members m where m.class_id = h.class_id and m.student_id = p_user)
$$;

-- All homework a teacher set, with hand-in counts among current class members.
create function ppp_notify_private.teacher_homework(p_teacher uuid) returns table (homework_id uuid, personalised boolean, due_at timestamptz, total integer, handed_in integer)
language sql stable security definer set search_path = '' as $$
 select h.id, false, h.due_at, count(*)::integer, count(r.submitted_at)::integer
 from ppp_homework_private.homework h join ppp_homework_private.recipient r on r.homework_id = h.id
 join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
 where h.teacher_id = p_teacher group by h.id
 union all
 select h.id, true, h.due_at, count(*)::integer, count(r.submitted_at)::integer
 from ppp_homework_private.personalised h join ppp_homework_private.personalised_recipient r on r.homework_id = h.id
 join ppp_teacher_private.members m on m.class_id = h.class_id and m.student_id = r.student_id
 where h.teacher_id = p_teacher group by h.id
$$;

-- Time-based notifications are made when the user next opens the site (no scheduler needed).
create function ppp_notify_private.sync(p_user uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v record;
begin
 delete from ppp_notify_private.notification where user_id = p_user and created_at < now() - interval '60 days';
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
revoke all on all functions in schema ppp_notify_private from public, anon, authenticated;

-- Bell number + homework badge in one call. Also makes any due time-based notifications.
create function public.notifications_summary() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_user uuid := auth.uid();
begin
 if v_user is null then raise exception 'Authentication required' using errcode = '28000'; end if;
 perform ppp_notify_private.sync(v_user);
 return jsonb_build_object(
  'unread', (select count(*) from ppp_notify_private.notification where user_id = v_user and read_at is null),
  'homework_todo', (select count(*) from ppp_notify_private.my_homework(v_user) where submitted_at is null),
  'homework_late', (select count(*) from ppp_notify_private.my_homework(v_user) where submitted_at is null and due_at < now()));
end $$;

create function public.notifications_list(p_limit integer default 30, p_before_id bigint default null) returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(jsonb_build_object('id', n.id, 'kind', n.kind, 'data', n.data, 'created_at', n.created_at, 'read_at', n.read_at)
   order by n.created_at desc, n.id desc), '[]'::jsonb)
 from (select * from ppp_notify_private.notification
   where user_id = auth.uid() and (p_before_id is null or (created_at, id) < (select created_at, id from ppp_notify_private.notification where id = p_before_id and user_id = auth.uid()))
   order by created_at desc, id desc limit least(greatest(coalesce(p_limit, 30), 1), 100)) n
$$;

-- Null marks every notification read.
create function public.notifications_mark_read(p_ids bigint[] default null) returns void
language sql security definer set search_path = '' as $$
 update ppp_notify_private.notification set read_at = clock_timestamp()
 where user_id = auth.uid() and read_at is null and (p_ids is null or id = any(p_ids))
$$;

create function public.notification_prefs() returns jsonb
language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_object_agg(kind, enabled), '{}'::jsonb) from ppp_notify_private.pref where user_id = auth.uid()
$$;
create function public.notification_set_pref(p_kind text, p_enabled boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
 if auth.uid() is null or p_enabled is null or p_kind is null or p_kind not in ('homework_set','due_soon','reminder','marked','handed_in','teacher_due_soon','deadline_passed','ai_waiting','teacher_request')
 then raise exception 'Invalid setting' using errcode = '22023'; end if;
 insert into ppp_notify_private.pref(user_id, kind, enabled) values (auth.uid(), p_kind, p_enabled)
 on conflict (user_id, kind) do update set enabled = excluded.enabled;
end $$;

-- Pupils on a homework who have not handed in, with when they were last reminded.
create function public.teacher_homework_chase(p_homework_id uuid, p_personalised boolean default false) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_class uuid; v_today timestamptz := (date_trunc('day', now() at time zone 'Europe/London')) at time zone 'Europe/London';
begin
 p_personalised := coalesce(p_personalised, false);
 if p_personalised then select class_id into v_class from ppp_homework_private.personalised where id = p_homework_id;
 else select class_id into v_class from ppp_homework_private.homework where id = p_homework_id; end if;
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class), false) then raise exception 'Homework unavailable' using errcode = '42501'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object('student_id', r.student_id, 'started_at', r.started_at, 'last_reminded_at', l.sent_at,
   'can_remind', l.sent_at is null or l.sent_at < v_today) order by r.started_at nulls last, r.student_id)
  from (select student_id, started_at, submitted_at from ppp_homework_private.recipient where not p_personalised and homework_id = p_homework_id
        union all select student_id, started_at, submitted_at from ppp_homework_private.personalised_recipient where p_personalised and homework_id = p_homework_id) r
  join ppp_teacher_private.members m on m.class_id = v_class and m.student_id = r.student_id
  left join lateral (select max(sent_at) sent_at from ppp_notify_private.reminder x
    where x.homework_id = p_homework_id and x.personalised = p_personalised and x.student_id = r.student_id) l on true
  where r.submitted_at is null), '[]'::jsonb);
end $$;

-- Rings the bell of each pupil who has not handed in (null = all of them). Once a day each.
create function public.teacher_remind_homework(p_homework_id uuid, p_personalised boolean default false, p_student_ids uuid[] default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_class uuid; v_info jsonb; v record; v_sent uuid[] := '{}'; v_skipped uuid[] := '{}';
 v_today timestamptz := (date_trunc('day', now() at time zone 'Europe/London')) at time zone 'Europe/London';
begin
 p_personalised := coalesce(p_personalised, false);
 if p_personalised then select class_id into v_class from ppp_homework_private.personalised where id = p_homework_id;
 else select class_id into v_class from ppp_homework_private.homework where id = p_homework_id; end if;
 if v_class is null or not coalesce(ppp_teacher_private.is_teacher(v_class), false) then raise exception 'Homework unavailable' using errcode = '42501'; end if;
 if p_student_ids is not null and cardinality(p_student_ids) > 500 then raise exception 'Too many pupils' using errcode = '22023'; end if;
 v_info := ppp_notify_private.homework_info(p_homework_id, p_personalised);
 for v in select r.student_id, r.started_at
  from (select student_id, started_at, submitted_at from ppp_homework_private.recipient where not p_personalised and homework_id = p_homework_id
        union all select student_id, started_at, submitted_at from ppp_homework_private.personalised_recipient where p_personalised and homework_id = p_homework_id) r
  join ppp_teacher_private.members m on m.class_id = v_class and m.student_id = r.student_id
  where r.submitted_at is null and (p_student_ids is null or r.student_id = any(p_student_ids)) loop
  if exists (select 1 from ppp_notify_private.reminder where homework_id = p_homework_id and personalised = p_personalised
     and student_id = v.student_id and sent_at >= v_today) then
   v_skipped := v_skipped || v.student_id; continue;
  end if;
  insert into ppp_notify_private.reminder(homework_id, personalised, student_id, teacher_id) values (p_homework_id, p_personalised, v.student_id, auth.uid());
  perform ppp_notify_private.push(v.student_id, 'reminder', v_info || jsonb_build_object('started', v.started_at is not null),
    'remind:' || case when p_personalised then 'p:' else 'h:' end || p_homework_id || ':' || to_char(now() at time zone 'Europe/London', 'YYYY-MM-DD'));
  v_sent := v_sent || v.student_id;
 end loop;
 return jsonb_build_object('reminded', to_jsonb(v_sent), 'skipped', to_jsonb(v_skipped), 'sent_at', now());
end $$;

revoke all on function public.notifications_summary(), public.notifications_list(integer, bigint), public.notifications_mark_read(bigint[]),
 public.notification_prefs(), public.notification_set_pref(text, boolean), public.teacher_homework_chase(uuid, boolean),
 public.teacher_remind_homework(uuid, boolean, uuid[]) from public, anon;
grant execute on function public.notifications_summary(), public.notifications_list(integer, bigint), public.notifications_mark_read(bigint[]),
 public.notification_prefs(), public.notification_set_pref(text, boolean), public.teacher_homework_chase(uuid, boolean),
 public.teacher_remind_homework(uuid, boolean, uuid[]) to authenticated;

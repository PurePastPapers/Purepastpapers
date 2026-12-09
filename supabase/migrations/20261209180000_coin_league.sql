-- The coin league on the 100% page (js/ui/views/complete-league.js): a few friends race
-- each other, each as a "coin" whose price rises with the marks they earn. One league per
-- account, at most four members. An administrator adds members in the SQL editor (by email,
-- typed only there, never in the repository). Adding someone is only an invitation: nobody's
-- marks are shown to anyone until that person presses "Join" themselves, and "Leave" hides
-- them again at once.
--
-- What is shared, and only between joined members of the same league: a display name, the
-- coin's ticker and icon, and the total marks earned per day (Europe/London days, last 400
-- days). No questions, answers, subjects or emails.

create schema if not exists ppp_league_private;
revoke all on schema ppp_league_private from public, anon, authenticated;

create table ppp_league_private.league (
  id text primary key check (id ~ '^[a-z][a-z0-9_]{1,39}$'),
  name text not null check (length(btrim(name)) between 1 and 60),
  created_at timestamptz not null default now()
);

create table ppp_league_private.member (
  user_id uuid primary key references auth.users (id) on delete cascade, -- one league per account
  league_id text not null references ppp_league_private.league (id) on delete cascade,
  invited_at timestamptz not null default now(),
  joined_at timestamptz,
  ticker text check (ticker ~ '^[A-Z]{2,5}$'),
  icon text not null default 'bolt' check (icon in ('bolt', 'flame', 'star', 'diamond', 'crown', 'rocket')),
  unique (league_id, ticker)
);
create index member_league on ppp_league_private.member (league_id);

alter table ppp_league_private.league enable row level security;
alter table ppp_league_private.member enable row level security;
revoke all on table ppp_league_private.league, ppp_league_private.member from public, anon, authenticated, service_role;

-- At most four coins in a league, so the charts stay readable.
create function ppp_league_private.limit_members() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform 1 from ppp_league_private.league where id = new.league_id for update;
  if (select count(*) from ppp_league_private.member where league_id = new.league_id and user_id <> new.user_id) >= 4 then
    raise exception 'A coin league has at most four members' using errcode = 'check_violation';
  end if;
  return new;
end $$;
create trigger member_limit before insert or update of league_id on ppp_league_private.member
  for each row execute function ppp_league_private.limit_members();
revoke all on function ppp_league_private.limit_members() from public, anon, authenticated;

-- The signed-in account, if it is confirmed and not banned.
create function ppp_league_private.me() returns uuid
language sql stable security definer set search_path = '' as $$
  select u.id from auth.users u
  where u.id = auth.uid() and u.email_confirmed_at is not null
    and (u.banned_until is null or u.banned_until <= statement_timestamp())
$$;
revoke all on function ppp_league_private.me() from public, anon, authenticated;

-- Marks earned per London day from one account's own practice records: every marked attempt
-- counts, so a 20-mark answer is worth twenty 1-mark answers. Same validation as the Data Hub.
create function ppp_league_private.daily_marks(p_user uuid, p_from date) returns jsonb
language sql stable security definer set search_path = '' as $$
  with marks as (
    select (coalesce(
        case when e.entry->>'timestamp' ~ '^\d{4}-\d{2}-\d{2}T.*(Z|[+-]\d{2}:\d{2})$' and pg_input_is_valid(e.entry->>'timestamp', 'timestamp with time zone') then (e.entry->>'timestamp')::timestamptz end,
        case when e.entry->>'answered_at' ~ '^\d{4}-\d{2}-\d{2}T.*(Z|[+-]\d{2}:\d{2})$' and pg_input_is_valid(e.entry->>'answered_at', 'timestamp with time zone') then (e.entry->>'answered_at')::timestamptz end
      ) at time zone 'Europe/London')::date as day,
      (e.entry->>'marks_awarded')::integer as marks
    from public.user_progress u
    cross join lateral jsonb_array_elements(case when jsonb_typeof(u.progress->'question_attempts') = 'array' then u.progress->'question_attempts' else '[]'::jsonb end) as e(entry)
    where u.user_id = p_user
      and jsonb_typeof(e.entry->'marks_awarded') = 'number' and jsonb_typeof(e.entry->'max_marks') = 'number'
      and (e.entry->>'marks_awarded') ~ '^\d{1,4}$' and (e.entry->>'max_marks') ~ '^\d{1,4}$'
      and (e.entry->>'max_marks')::integer between 1 and 1000
      and (e.entry->>'marks_awarded')::integer <= (e.entry->>'max_marks')::integer
  )
  select coalesce(jsonb_agg(jsonb_build_object('day', day, 'marks', total, 'answers', answers) order by day), '[]'::jsonb)
  from (
    select day, sum(marks)::integer as total, count(*)::integer as answers from marks
    where day is not null and day >= p_from and day <= (statement_timestamp() at time zone 'Europe/London')::date
    group by day
  ) d
$$;
revoke all on function ppp_league_private.daily_marks(uuid, date) from public, anon, authenticated;

-- The league for the signed-in account: null if it has none. Until it has joined, only its
-- own coin comes back (so it can see what joining shares) and the names of who has joined.
create function public.coin_league() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_me uuid := ppp_league_private.me();
  v_member ppp_league_private.member%rowtype;
  v_from date := (statement_timestamp() at time zone 'Europe/London')::date - 400;
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if v_me is null then return null; end if;
  select * into v_member from ppp_league_private.member where user_id = v_me;
  if not found then return null; end if;
  return jsonb_build_object(
    'league', (select jsonb_build_object('name', l.name) from ppp_league_private.league l where l.id = v_member.league_id),
    'today', (statement_timestamp() at time zone 'Europe/London')::date,
    'joined', v_member.joined_at is not null,
    'members', coalesce((
      select jsonb_agg(jsonb_build_object(
          'slot', s.slot,
          'name', s.name,
          'ticker', s.ticker,
          'icon', s.icon,
          'me', s.user_id = v_me,
          'joined', s.joined_at is not null,
          'joined_at', s.joined_at,
          'days', case when s.user_id = v_me or v_member.joined_at is not null then ppp_league_private.daily_marks(s.user_id, v_from) else null end
        ) order by s.slot)
      from (
        select m.*, row_number() over (order by m.invited_at, m.user_id) as slot,
          coalesce(nullif(left(btrim(split_part(coalesce(nullif(btrim(u.raw_user_meta_data->>'display_name'), ''), nullif(btrim(u.raw_user_meta_data->>'name'), ''), ''), ' ', 1)), 40), ''), 'Player') as name
        from ppp_league_private.member m join auth.users u on u.id = m.user_id
        where m.league_id = v_member.league_id
      ) s
      where s.user_id = v_me or s.joined_at is not null
    ), '[]'::jsonb)
  );
end $$;
revoke all on function public.coin_league() from public, anon, authenticated;
grant execute on function public.coin_league() to authenticated;

-- Join (or change your coin): the account's own choice, with its ticker and icon.
create function public.coin_league_join(p_ticker text, p_icon text) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare v_me uuid := ppp_league_private.me(); v_ticker text := upper(btrim(coalesce(p_ticker, '')));
begin
  if v_me is null or not exists (select 1 from ppp_league_private.member where user_id = v_me) then
    raise sqlstate 'PT404' using message = 'No coin league invitation';
  end if;
  if v_ticker !~ '^[A-Z]{2,5}$' then raise sqlstate 'PT400' using message = 'Ticker must be 2 to 5 letters'; end if;
  if coalesce(p_icon, '') not in ('bolt', 'flame', 'star', 'diamond', 'crown', 'rocket') then raise sqlstate 'PT400' using message = 'Unknown coin icon'; end if;
  begin
    update ppp_league_private.member
    set ticker = v_ticker, icon = p_icon, joined_at = coalesce(joined_at, statement_timestamp())
    where user_id = v_me;
  exception when unique_violation then
    raise sqlstate 'PT409' using message = 'Someone in your league already has that ticker';
  end;
  return public.coin_league();
end $$;
revoke all on function public.coin_league_join(text, text) from public, anon, authenticated;
grant execute on function public.coin_league_join(text, text) to authenticated;

-- Leave: your marks stop being shown straight away. The invitation stays, so you can rejoin.
create function public.coin_league_leave() returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare v_me uuid := ppp_league_private.me();
begin
  if v_me is null then raise sqlstate 'PT404' using message = 'No coin league invitation'; end if;
  update ppp_league_private.member set joined_at = null where user_id = v_me;
  return public.coin_league();
end $$;
revoke all on function public.coin_league_leave() from public, anon, authenticated;
grant execute on function public.coin_league_leave() to authenticated;

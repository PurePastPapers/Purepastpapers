-- Feedback about the website from the "What do you think of the site?" card.
-- The browser cannot read or edit this table: it can only add a row through
-- public.submit_site_feedback(). Read it in the Supabase dashboard
-- (Table editor → site_feedback) or:
--   select created_at, kind, message, email, page from public.site_feedback order by created_at desc;

create table public.site_feedback (
  id bigint generated always as identity primary key,
  kind text not null default 'other' check (kind in ('idea', 'broken', 'like', 'other')),
  message text not null check (char_length(message) between 1 and 2000),
  email text not null default '' check (char_length(email) <= 254),
  page text not null default '' check (char_length(page) <= 40),
  user_id uuid,
  created_at timestamptz not null default now()
);

alter table public.site_feedback enable row level security;
revoke all on table public.site_feedback from public, anon, authenticated;

create or replace function public.submit_site_feedback(
  p_kind text,
  p_message text,
  p_email text default '',
  p_page text default ''
)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_kind text := coalesce(nullif(btrim(p_kind), ''), 'other');
  v_message text := btrim(coalesce(p_message, ''));
  v_email text := lower(btrim(coalesce(p_email, '')));
begin
  if v_kind not in ('idea', 'broken', 'like', 'other') then
    v_kind := 'other';
  end if;
  if char_length(v_message) not between 1 and 2000 then
    raise exception 'Write your feedback first.' using errcode = '22023';
  end if;
  if v_email <> '' and (v_email !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' or char_length(v_email) > 254) then
    raise exception 'Enter a valid email address.' using errcode = '22023';
  end if;

  insert into public.site_feedback (kind, message, email, page, user_id)
  values (v_kind, v_message, v_email, left(btrim(coalesce(p_page, '')), 40), auth.uid());
  return true;
end;
$$;

revoke all on function public.submit_site_feedback(text, text, text, text) from public;
grant execute on function public.submit_site_feedback(text, text, text, text) to anon, authenticated;

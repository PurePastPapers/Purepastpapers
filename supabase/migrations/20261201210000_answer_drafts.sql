-- Unfinished answers (typed text, handwriting references and homework drafts)
-- kept on the student's account so they carry across devices. One row per
-- draft key; the newest saved_at wins when two devices both wrote.
create table public.answer_drafts (
  user_id uuid not null references auth.users (id) on delete cascade,
  draft_key text not null check (length(draft_key) between 1 and 512),
  payload jsonb not null,
  saved_at timestamptz not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, draft_key),
  constraint answer_drafts_payload_shape check (
    jsonb_typeof(payload) = 'object'
    and octet_length(payload::text) <= 2000000
  )
);

create index answer_drafts_prefix on public.answer_drafts (user_id, draft_key text_pattern_ops);

alter table public.answer_drafts enable row level security;
revoke all on table public.answer_drafts from anon, authenticated;
grant select, insert, update, delete on table public.answer_drafts to authenticated;

create policy "Students read their own drafts"
  on public.answer_drafts for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "Students add their own drafts"
  on public.answer_drafts for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "Students change their own drafts"
  on public.answer_drafts for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy "Students remove their own drafts"
  on public.answer_drafts for delete to authenticated
  using ((select auth.uid()) = user_id);

-- An older write from a slow device never replaces a newer draft.
create or replace function public.save_answer_draft(p_draft_key text, p_payload jsonb, p_saved_at timestamptz)
returns boolean
language sql
security invoker
set search_path = public, pg_temp
as $$
  with written as (
    insert into public.answer_drafts as d (user_id, draft_key, payload, saved_at)
    values ((select auth.uid()), p_draft_key, p_payload, p_saved_at)
    on conflict (user_id, draft_key) do update
      set payload = excluded.payload, saved_at = excluded.saved_at, updated_at = now()
      where d.saved_at <= excluded.saved_at
    returning 1
  )
  select exists (select 1 from written);
$$;

revoke all on function public.save_answer_draft(text, jsonb, timestamptz) from public, anon;
grant execute on function public.save_answer_draft(text, jsonb, timestamptz) to authenticated;

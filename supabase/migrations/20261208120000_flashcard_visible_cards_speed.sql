-- Speed: flashcard_visible_cards joined flashcard_catalogue_content() and
-- flashcard_catalogue_subdeck_paths(), which each return EVERY published card the
-- caller is entitled to (48,000+ rows on 8 Dec 2026, growing with each new set) and
-- cannot be inlined (security definer). Every deck list, study queue and card manager
-- call paid for both scans, about 250 ms, before looking at the caller's own cards.
--
-- flashcard_my_catalogue_content() returns the same columns for the caller's own
-- catalogue cards only, looked up by card id. Visibility rules are unchanged: a
-- catalogue card shows only from a published catalogue's current version that the
-- caller is entitled to. Card ids are unique across current published versions, so
-- one join gives the same rows as the two joins it replaces.
-- Applied to the live database on 8 Dec 2026 (William approved in the project thread).

create index if not exists flashcard_catalogue_material_card
  on public.flashcard_catalogue_material (catalogue_card_id);
-- Lets the card-id lookup check catalogue and version from the index alone.
create index if not exists flashcard_catalogue_material_card_cover
  on public.flashcard_catalogue_material (catalogue_card_id) include (catalogue_id, version_id);

create or replace function public.flashcard_my_catalogue_content()
returns table(catalogue_card_id uuid, front text, back text, note_type text, variant text, tags text[], subdeck_path text)
language sql stable security definer set search_path = public, auth, pg_temp as $$
  with me as materialized (
    select auth.uid() as uid
  ), ent as materialized (
    select c.id, c.current_version
    from public.flashcard_catalogue c, me
    where c.status = 'published' and public.flashcard_has_entitlement(me.uid, c.id)
  ), mine as materialized (
    select distinct fc.catalogue_card_id
    from public.flashcard_cards fc, me
    where fc.user_id = me.uid and fc.catalogue_card_id is not null
  )
  select m.catalogue_card_id, m.front, m.back, m.note_type, m.variant, m.tags, m.subdeck_path
  from mine
  join public.flashcard_catalogue_material m on m.catalogue_card_id = mine.catalogue_card_id
  join ent on ent.id = m.catalogue_id and ent.current_version = m.version_id
$$;

revoke all on function public.flashcard_my_catalogue_content() from public, anon;
grant execute on function public.flashcard_my_catalogue_content() to authenticated;

create or replace view public.flashcard_visible_cards with (security_invoker = true) as
select c.id, c.user_id, c.note_id, c.deck_id, coalesce(m.variant, c.variant) as variant, c.suspended, c.source_key,
  coalesce(m.note_type, n.note_type) as type,
  coalesce(m.front, n.front) as front, coalesce(m.back, n.back) as back,
  coalesce(m.tags, n.tags) as tags, s.revision, s.state, c.created_at,
  (s.state->>'due')::timestamptz as due_at,
  m.subdeck_path
from public.flashcard_cards c
join public.flashcard_notes n on n.user_id = c.user_id and n.id = c.note_id
join public.flashcard_states s on s.user_id = c.user_id and s.card_id = c.id
left join public.flashcard_imports i on i.user_id = c.user_id and i.id = c.import_id
join public.flashcard_decks d on d.user_id = c.user_id and d.id = c.deck_id
left join public.flashcard_my_catalogue_content() m on m.catalogue_card_id = c.catalogue_card_id
where (c.import_id is null or i.status = 'complete')
  and (c.catalogue_card_id is null and d.catalogue_id is null
    or m.catalogue_card_id is not null and d.catalogue_active);

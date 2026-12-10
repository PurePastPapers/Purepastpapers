-- Match flashcard_study_queue: only first reviews on this UTC day consume the new-card quota.
create or replace function public.flashcard_list_decks() returns jsonb
language sql stable set search_path to 'public', 'pg_temp' as $function$
  with clock as (
    select statement_timestamp() as now_utc,
      date_trunc('day', statement_timestamp() at time zone 'UTC') at time zone 'UTC' as day_start
  ), daily_new as (
    select r.deck_id, count(*) as used
    from public.flashcard_reviews r cross join clock t
    where r.user_id = auth.uid() and r.revision = 1
      and r.reviewed_at >= t.day_start and r.reviewed_at <= t.now_utc
    group by r.deck_id
  ), counts as (
    select c.deck_id,
      count(*) as card_count,
      count(*) filter (where not c.suspended and c.revision = 0) as new_count,
      count(*) filter (where not c.suspended and c.due_at <= statement_timestamp()
        and c.state->>'state' in ('Learning', 'Relearning')) as learning_count,
      count(*) filter (where not c.suspended and c.due_at <= statement_timestamp()
        and c.state->>'state' = 'Review') as due_count,
      count(*) filter (where c.revision > 0) as studied_count,
      count(*) filter (where c.revision > 0 and c.state->>'state' = 'Review') as known_count
    from public.flashcard_visible_cards c group by c.deck_id
  )
  select coalesce(jsonb_agg(
    to_jsonb(d) || jsonb_build_object(
      'target_retention', d.retention,
      'card_count', coalesce(c.card_count, 0),
      'new_count', coalesce(c.new_count, 0),
      'new_today', coalesce(n.used, 0),
      'learning_count', coalesce(c.learning_count, 0),
      'due_count', coalesce(c.due_count, 0),
      'studied_count', coalesce(c.studied_count, 0),
      'known_count', coalesce(c.known_count, 0)
    ) order by lower(d.title), d.id
  ), '[]'::jsonb)
  from public.flashcard_decks d
  left join counts c on c.deck_id = d.id
  left join daily_new n on n.deck_id = d.id
  left join public.flashcard_imports i on i.user_id = d.user_id and i.id = d.import_id
  where d.user_id = auth.uid() and (d.import_id is null or i.status = 'complete')
    and (d.catalogue_id is null or (d.catalogue_active and public.flashcard_can_study_catalogue(d.catalogue_id)))
$function$;

-- Examki daily planner (docs/EXAMKI.md).
--
-- The browser plans each day from the student's own cards and recent reviews. The queue now
-- also returns each card's schedule state and enrolment time, plus that student's reviews
-- from the last 120 days (newest 2,000 at most), so the planner can:
--   * order a backlog of due reviews by how likely each one is to have been forgotten;
--   * count today's reviews on every device, not only the one they were done on;
--   * treat review marks as evidence about the specification points they cover.
--
-- Access is unchanged: the function still requires an enabled pilot member and reads only
-- auth.uid()'s own rows. CREATE OR REPLACE keeps the function's existing owner and grants.
-- Rollback: re-run the account_queue definition from 20261210230023_examki.sql; the browser
-- treats the extra fields as optional.

create index if not exists examki_reviews_by_time
  on ppp_examki_private.review_attempt (user_id, reviewed_at desc);

create or replace function ppp_examki_private.account_queue() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_user uuid := auth.uid();
begin
  perform set_config('response.headers', '[{"Cache-Control":"private, no-store"}]', true);
  if not ppp_examki_private.allowed(v_user) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  return jsonb_build_object(
    'retention', (select retention from ppp_examki_private.member where user_id = v_user),
    'as_of', statement_timestamp(),
    'cards', coalesce((
      select jsonb_agg(jsonb_build_object(
        'question_id', c.question_id, 'subject_id', c.subject_id, 'max_marks', c.max_marks,
        'revision', c.revision, 'due_at', c.due_at, 'enrolled_at', c.enrolled_at,
        'phase', c.state->>'state',
        'stability', case when jsonb_typeof(c.state->'stability') = 'number' then c.state->'stability' end,
        'reps', case when jsonb_typeof(c.state->'reps') = 'number' then c.state->'reps' end,
        'lapses', case when jsonb_typeof(c.state->'lapses') = 'number' then c.state->'lapses' end,
        'last_review', ppp_examki_private.mark_time(c.state->>'last_review')
      ) order by c.due_at, c.question_id)
      from ppp_examki_private.card c
      where c.user_id = v_user
    ), '[]'::jsonb),
    'reviews', coalesce((
      select jsonb_agg(jsonb_build_object(
        'question_id', r.question_id, 'marks', r.marks,
        'max_marks', r.result->'max_marks', 'rating', r.result->>'rating',
        'unaided', r.unaided, 'reviewed_at', r.reviewed_at
      ) order by r.reviewed_at, r.request_id)
      from (
        select a.question_id, a.marks, a.result, a.unaided, a.reviewed_at, a.request_id
        from ppp_examki_private.review_attempt a
        where a.user_id = v_user and a.reviewed_at >= statement_timestamp() - interval '120 days'
        order by a.reviewed_at desc
        limit 2000
      ) r
    ), '[]'::jsonb)
  );
end
$$;

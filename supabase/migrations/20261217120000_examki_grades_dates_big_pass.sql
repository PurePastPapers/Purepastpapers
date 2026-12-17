-- Examki: one definition of prepare_review and commit_review that has everything.
--
-- Three changes each redefined these two functions from the version before them:
--   20261214120000_examki_exam_dates.sql      added the pupil's exam dates (exams, and a limit in commit)
--   20261214170000_examki_graded_rating.sql   added the four-level rating and the p_easy argument
--   (this file)                               adds the 75% pass mark on big questions
-- Because the second dropped and recreated the functions without the first's exam dates, running
-- them in order lost the exam dates. This file is the last word: it is the four-level version plus
-- exam dates plus the big-question pass rule, so it is correct whichever of the earlier ones was
-- applied, and in whatever order. It drops every older signature first (including a stale
-- six-argument copy) and recreates the grants.
--
-- Pass rule, which must match js/examki/pass.js and js/examki/scheduler.js exactly:
--   pass  = max_marks >= 9 ? marks * 4 >= max_marks * 3 : marks = max_marks
--   Easy  = pass, unaided and "that felt easy"
--   Good  = pass and unaided
--   Hard  = half the marks or more, but not an unaided pass
--   Again = under half the marks
-- A caller that sends no p_easy (the Edge Function before the four-level change) still gets Good or
-- Again. Ratings already saved are not rewritten. Access is unchanged.
--
-- Deploy the examki-review Edge Function with this migration: the function and the database must
-- agree on the rule or reviews are refused as a mismatch.
-- Rollback: re-run prepare_review and commit_review from 20261214170000_examki_graded_rating.sql.

drop function if exists public.examki_prepare_review(uuid, text, uuid, integer, integer, boolean);
drop function if exists public.examki_commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb);
drop function if exists public.examki_prepare_review(uuid, text, uuid, integer, integer, boolean, boolean);
drop function if exists public.examki_commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean);
drop function if exists ppp_examki_private.prepare_review(uuid, text, uuid, integer, integer, boolean);
drop function if exists ppp_examki_private.commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb);
drop function if exists ppp_examki_private.commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean);
drop function if exists ppp_examki_private.prepare_review(uuid, text, uuid, integer, integer, boolean, boolean);

create function ppp_examki_private.prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_easy boolean default null
) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_card ppp_examki_private.card%rowtype;
  v_attempt ppp_examki_private.review_attempt%rowtype;
  v_reviewed_at timestamptz := date_trunc('milliseconds', statement_timestamp());
  v_pass boolean;
begin
  if not ppp_examki_private.allowed(p_user_id) then
    raise sqlstate 'PT404' using message = 'Examki unavailable';
  end if;
  if p_request_id is null or p_marks is null or p_marks < 0 or p_unaided is null
    or p_expected_revision is null or p_expected_revision < 0 then
    raise sqlstate 'PT400' using message = 'Invalid review';
  end if;
  select * into v_attempt from ppp_examki_private.review_attempt
    where user_id = p_user_id and request_id = p_request_id;
  if found then
    if (v_attempt.question_id, v_attempt.previous_revision, v_attempt.marks, v_attempt.unaided, v_attempt.easy)
      is distinct from (p_question_id, p_expected_revision, p_marks, p_unaided, p_easy) then
      raise sqlstate 'PT409' using message = 'Review request already used';
    end if;
    return v_attempt.result;
  end if;

  select * into v_card from ppp_examki_private.card
    where user_id = p_user_id and question_id = p_question_id;
  if not found then raise sqlstate 'PT404' using message = 'Question unavailable'; end if;
  if p_marks > v_card.max_marks then raise sqlstate 'PT400' using message = 'Mark exceeds the available marks'; end if;
  -- big question pass rule: 75% from 9 marks up, full marks below
  v_pass := case when v_card.max_marks >= 9 then p_marks * 4 >= v_card.max_marks * 3
    else p_marks = v_card.max_marks end;
  -- "That felt easy" only counts with a pass and no help.
  if p_easy is true and not (v_pass and p_unaided) then
    raise sqlstate 'PT400' using message = 'Easy needs a pass without help';
  end if;
  if v_card.revision <> p_expected_revision then return jsonb_build_object('status', 'conflict'); end if;
  if v_card.due_at > statement_timestamp() then
    return jsonb_build_object('status', 'not_due', 'due_at', v_card.due_at);
  end if;

  return jsonb_build_object(
    'status', 'ready',
    'reviewed_at', v_reviewed_at,
    'retention', (select retention from ppp_examki_private.member where user_id = p_user_id),
    'rating', case
      when v_pass and p_unaided then case when p_easy then 'Easy' else 'Good' end
      -- Callers that predate the four-level rating send no p_easy and keep Good or Again.
      when p_easy is null then 'Again'
      when p_marks * 2 >= v_card.max_marks then 'Hard'
      else 'Again'
    end,
    'max_marks', v_card.max_marks,
    'state', v_card.state,
    -- exam dates: this subject's dates, soonest first, as [{exam_on, kind}]
    'exams', coalesce((select jsonb_agg(jsonb_build_object('exam_on', e.exam_on, 'kind', e.kind) order by e.exam_on)
      from ppp_examki_private.exam_date e
      where e.user_id = p_user_id and e.subject_id = v_card.subject_id), '[]'::jsonb)
  );
end
$$;

create function ppp_examki_private.commit_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_reviewed_at timestamptz, p_retention integer,
  p_scheduler text, p_state jsonb, p_easy boolean default null
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_prepared jsonb;
  v_due timestamptz;
  v_result jsonb;
  v_target date;
begin
  -- Serialize commits per pilot account, including two concurrent uses of a request ID
  -- across different questions, and hold the same retention until both writes commit.
  perform 1 from ppp_examki_private.member where user_id = p_user_id for no key update;
  v_prepared := ppp_examki_private.prepare_review(
    p_user_id, p_question_id, p_request_id, p_expected_revision, p_marks, p_unaided, p_easy
  );
  if v_prepared->>'status' <> 'ready' then return v_prepared; end if;
  if p_retention is distinct from (v_prepared->>'retention')::integer then
    return jsonb_build_object('status', 'conflict');
  end if;

  v_due := ppp_examki_private.mark_time(p_state->>'due');
  if p_reviewed_at is null or p_reviewed_at > statement_timestamp()
    or p_reviewed_at < statement_timestamp() - interval '5 minutes'
    or p_reviewed_at < (
      select date_trunc('milliseconds', c.due_at) from ppp_examki_private.card c
      where c.user_id = p_user_id and c.question_id = p_question_id
    )
    or p_scheduler is null or length(p_scheduler) not between 1 and 128
    or v_due is null or v_due <= p_reviewed_at
    or ppp_examki_private.mark_time(p_state->>'last_review') is distinct from p_reviewed_at
    or jsonb_typeof(p_state) is distinct from 'object'
    or coalesce(p_state->>'state', '') not in ('Learning', 'Review', 'Relearning') then
    raise sqlstate 'PT400' using message = 'Invalid review schedule';
  end if;

  -- exam dates: while a date counts for this review, nothing may be scheduled later than 12 hours
  -- before that day starts (UTC). The Edge Function already shapes the due time; this refuses a
  -- state that was not shaped.
  v_target := ppp_examki_private.exam_target(p_user_id,
    (select c.subject_id from ppp_examki_private.card c where c.user_id = p_user_id and c.question_id = p_question_id),
    p_reviewed_at);
  if v_target is not null
    and v_due > (v_target::timestamp at time zone 'UTC') - interval '12 hours' then
    raise sqlstate 'PT400' using message = 'Invalid review schedule';
  end if;

  update ppp_examki_private.card
    set state = p_state, due_at = v_due, revision = revision + 1
    where user_id = p_user_id and question_id = p_question_id and revision = p_expected_revision;
  if not found then return jsonb_build_object('status', 'conflict'); end if;

  v_result := jsonb_build_object(
    'status', 'saved', 'rating', v_prepared->>'rating', 'due_at', v_due,
    'revision', p_expected_revision + 1, 'marks', p_marks, 'max_marks', v_prepared->'max_marks'
  );
  insert into ppp_examki_private.review_attempt
    (user_id, request_id, question_id, marks, unaided, easy, previous_revision, reviewed_at, retention, scheduler, result)
  values (p_user_id, p_request_id, p_question_id, p_marks, p_unaided, p_easy, p_expected_revision,
    p_reviewed_at, p_retention, p_scheduler, v_result);
  return v_result;
end
$$;

create function public.examki_prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_easy boolean default null
) returns jsonb language sql stable set search_path = '' as $$
  select ppp_examki_private.prepare_review(p_user_id, p_question_id, p_request_id,
    p_expected_revision, p_marks, p_unaided, p_easy)
$$;

create function public.examki_commit_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_reviewed_at timestamptz, p_retention integer,
  p_scheduler text, p_state jsonb, p_easy boolean default null
) returns jsonb language sql set search_path = '' as $$
  select ppp_examki_private.commit_review(p_user_id, p_question_id, p_request_id,
    p_expected_revision, p_marks, p_unaided, p_reviewed_at, p_retention, p_scheduler, p_state, p_easy)
$$;

revoke all on function ppp_examki_private.prepare_review(uuid, text, uuid, integer, integer, boolean, boolean),
  ppp_examki_private.commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean),
  public.examki_prepare_review(uuid, text, uuid, integer, integer, boolean, boolean),
  public.examki_commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean)
from public, anon, authenticated, service_role;
grant execute on function ppp_examki_private.prepare_review(uuid, text, uuid, integer, integer, boolean, boolean),
  ppp_examki_private.commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean),
  public.examki_prepare_review(uuid, text, uuid, integer, integer, boolean, boolean),
  public.examki_commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb, boolean)
to service_role;

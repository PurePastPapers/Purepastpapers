-- Examki: four-level review rating (Again, Hard, Good, Easy) instead of Good or Again.
--
-- The rating is derived here from the mark and two attestations, and the Edge Function refuses
-- a review whose scheduler grade differs (js/examki/scheduler.js gradeFromMarks):
--   Easy   full marks, unaided, and the pupil ticked "that felt easy"
--   Good   full marks, unaided
--   Hard   half the marks or more, or full marks with help
--   Again  under half the marks
--
-- Additive for deployment: p_easy defaults to null, and a caller that sends no p_easy (the
-- Edge Function deployed before this change) still gets Good or Again, which matches its own
-- scheduler. Apply this migration first, then deploy the examki-review Edge Function, then the
-- site. Reviews already saved keep their Good or Again rating and are never re-rated.

alter table ppp_examki_private.review_attempt add column if not exists easy boolean;

drop function if exists public.examki_prepare_review(uuid, text, uuid, integer, integer, boolean);
drop function if exists public.examki_commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb);
drop function if exists ppp_examki_private.prepare_review(uuid, text, uuid, integer, integer, boolean);
drop function if exists ppp_examki_private.commit_review(uuid, text, uuid, integer, integer, boolean, timestamptz, integer, text, jsonb);

-- Only the Edge function can prepare or commit a review under a verified identity.
create function ppp_examki_private.prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean, p_easy boolean default null
) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  v_card ppp_examki_private.card%rowtype;
  v_attempt ppp_examki_private.review_attempt%rowtype;
  v_reviewed_at timestamptz := date_trunc('milliseconds', statement_timestamp());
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
  -- "That felt easy" only counts with full marks and no help.
  if p_easy is true and not (p_marks = v_card.max_marks and p_unaided) then
    raise sqlstate 'PT400' using message = 'Easy needs full marks without help';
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
      when p_marks = v_card.max_marks and p_unaided then case when p_easy then 'Easy' else 'Good' end
      -- Callers that predate the four-level rating send no p_easy and keep Good or Again.
      when p_easy is null then 'Again'
      when p_marks * 2 >= v_card.max_marks then 'Hard'
      else 'Again'
    end,
    'max_marks', v_card.max_marks,
    'state', v_card.state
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

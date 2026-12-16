-- Examki: a question worth 9 marks or more passes at 75%, not only at full marks.
--
-- Nobody gets 20/20 on an extended answer, so under the old rule a big question came back every
-- day and never passed. The rating is derived here (and recomputed by the Edge Function, which
-- refuses a mismatch), so this must match js/examki/pass.js exactly:
--   max_marks >= 9:  marks * 4 >= max_marks * 3
--   otherwise:       marks = max_marks
-- and, as before, the pupil must also attest the answer was unaided.
--
-- This is prepare_review from 20261214120000_examki_exam_dates.sql with only the rating line
-- changed. Ratings already stored are not rewritten. Access is unchanged. Deploy the
-- `examki-review` Edge Function with this migration: the two must agree on the rule.
-- Rollback: re-run prepare_review from 20261214120000_examki_exam_dates.sql.

create or replace function ppp_examki_private.prepare_review(
  p_user_id uuid, p_question_id text, p_request_id uuid, p_expected_revision integer,
  p_marks integer, p_unaided boolean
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
    if (v_attempt.question_id, v_attempt.previous_revision, v_attempt.marks, v_attempt.unaided)
      is distinct from (p_question_id, p_expected_revision, p_marks, p_unaided) then
      raise sqlstate 'PT409' using message = 'Review request already used';
    end if;
    return v_attempt.result;
  end if;

  select * into v_card from ppp_examki_private.card
    where user_id = p_user_id and question_id = p_question_id;
  if not found then raise sqlstate 'PT404' using message = 'Question unavailable'; end if;
  if p_marks > v_card.max_marks then raise sqlstate 'PT400' using message = 'Mark exceeds the available marks'; end if;
  if v_card.revision <> p_expected_revision then return jsonb_build_object('status', 'conflict'); end if;
  if v_card.due_at > statement_timestamp() then
    return jsonb_build_object('status', 'not_due', 'due_at', v_card.due_at);
  end if;

  return jsonb_build_object(
    'status', 'ready',
    'reviewed_at', v_reviewed_at,
    'retention', (select retention from ppp_examki_private.member where user_id = p_user_id),
    -- big question pass rule: 75% from 9 marks up, full marks below
    'rating', case when p_unaided and (
        case when v_card.max_marks >= 9 then p_marks * 4 >= v_card.max_marks * 3
          else p_marks = v_card.max_marks end
      ) then 'Good' else 'Again' end,
    'max_marks', v_card.max_marks,
    'state', v_card.state,
    'exams', coalesce((select jsonb_agg(jsonb_build_object('exam_on', e.exam_on, 'kind', e.kind) order by e.exam_on)
      from ppp_examki_private.exam_date e
      where e.user_id = p_user_id and e.subject_id = v_card.subject_id), '[]'::jsonb)
  );
end
$$;

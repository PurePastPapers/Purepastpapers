-- Rollback-only production smoke test for the lockdown migration.
-- Uses synthetic .invalid users and fixture rows only; run through an admin connection.
BEGIN;

INSERT INTO auth.users (id,aud,role,email,encrypted_password,email_confirmed_at,raw_app_meta_data,raw_user_meta_data,created_at,updated_at)
VALUES
 ('00000000-0000-4000-8000-000000000901','authenticated','authenticated','trigger-qa-a@example.invalid','',now(),'{}','{}',now(),now()),
 ('00000000-0000-4000-8000-000000000902','authenticated','authenticated','trigger-qa-b@example.invalid','',now(),'{}','{}',now(),now());

INSERT INTO public.user_progress (user_id,progress) VALUES
 ('00000000-0000-4000-8000-000000000901','{"owner":"qa-a"}'),
 ('00000000-0000-4000-8000-000000000902','{"owner":"qa-b"}');

INSERT INTO public.flashcard_catalogue (id,title,subject_id,exam_board,qualification,topic,deck_type,status,card_count)
VALUES ('QA_LOCKDOWN_20261128','Synthetic QA','QA','QA','QA','QA','atomic','coming_soon',0);
INSERT INTO public.flashcard_catalogue_versions (id,catalogue_id,version)
VALUES ('40000000-0000-4000-8000-000000000901','QA_LOCKDOWN_20261128','qa-v1');
INSERT INTO public.flashcard_catalogue_items (id,catalogue_id,stable_key)
VALUES ('50000000-0000-4000-8000-000000000901','QA_LOCKDOWN_20261128','qa-item');
INSERT INTO public.flashcard_catalogue_material (version_id,catalogue_id,catalogue_card_id,front,back,note_type,variant,subdeck_path)
VALUES ('40000000-0000-4000-8000-000000000901','QA_LOCKDOWN_20261128','50000000-0000-4000-8000-000000000901','Synthetic QA front','Synthetic QA back','basic','forward','QA');
UPDATE public.flashcard_catalogue_versions SET published_at=now() WHERE id='40000000-0000-4000-8000-000000000901';

DO $$
BEGIN
  BEGIN
    UPDATE public.flashcard_catalogue_material SET front='blocked' WHERE version_id='40000000-0000-4000-8000-000000000901';
    RAISE EXCEPTION 'QA_FAIL: published material update unexpectedly succeeded';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    UPDATE public.flashcard_catalogue_versions SET version='qa-v2' WHERE id='40000000-0000-4000-8000-000000000901';
    RAISE EXCEPTION 'QA_FAIL: published version update unexpectedly succeeded';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    UPDATE public.flashcard_catalogue_items SET stable_key='changed' WHERE id='50000000-0000-4000-8000-000000000901';
    RAISE EXCEPTION 'QA_FAIL: published item update unexpectedly succeeded';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub','00000000-0000-4000-8000-000000000901',true);
INSERT INTO public.flashcard_decks (id,user_id,title,new_limit)
VALUES ('10000000-0000-4000-8000-000000000901','00000000-0000-4000-8000-000000000901','Synthetic QA deck',1);
INSERT INTO public.flashcard_notes (id,user_id,note_type,front,back)
VALUES ('20000000-0000-4000-8000-000000000901','00000000-0000-4000-8000-000000000901','basic','Synthetic QA front','Synthetic QA back');
INSERT INTO public.flashcard_cards (id,user_id,note_id,deck_id,variant)
VALUES ('30000000-0000-4000-8000-000000000901','00000000-0000-4000-8000-000000000901','20000000-0000-4000-8000-000000000901','10000000-0000-4000-8000-000000000901','forward');

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM public.flashcard_states WHERE user_id='00000000-0000-4000-8000-000000000901' AND card_id='30000000-0000-4000-8000-000000000901') THEN
    RAISE EXCEPTION 'QA_FAIL: card state trigger did not run after EXECUTE revoke';
  END IF;
  IF (SELECT count(*) FROM public.user_progress) <> 1 THEN
    RAISE EXCEPTION 'QA_FAIL: user_progress isolation returned unexpected row count';
  END IF;
  UPDATE public.user_progress SET progress='{"owner":"mutated"}' WHERE user_id='00000000-0000-4000-8000-000000000902';
  IF FOUND THEN RAISE EXCEPTION 'QA_FAIL: user_progress cross-owner update succeeded'; END IF;
END $$;

RESET ROLE;
ROLLBACK;
SELECT 'PASS: rollback-only trigger, immutability, and user_progress isolation checks' AS result;

-- Internal import staging only. Preserve rows and server-side access.
-- Reviewed on production spjlnvjdstxdajcsljvq: no app, routine or view callers.
ALTER TABLE public._ppp_pol_map ENABLE ROW LEVEL SECURITY;
ALTER TABLE public._ppp_pol_keyed ENABLE ROW LEVEL SECURITY;
ALTER TABLE public._ppp_pol_stage ENABLE ROW LEVEL SECURITY;
REVOKE ALL PRIVILEGES ON TABLE public._ppp_pol_map, public._ppp_pol_keyed,
  public._ppp_pol_stage FROM PUBLIC, anon, authenticated;

-- Trigger execution remains available; these helpers are not browser RPCs.
REVOKE EXECUTE ON FUNCTION public.flashcard_create_state(),
  public.flashcard_catalogue_immutable_material(),
  public.flashcard_catalogue_immutable_version(),
  public.flashcard_catalogue_immutable_item() FROM PUBLIC, anon, authenticated;
-- Intentionally retain join_exam_board_waitlist(text,text,text,text,text).

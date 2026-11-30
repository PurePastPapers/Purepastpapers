-- Email alert for each new site_feedback row and exam_board_waitlist request.
-- Posts the row to a Google Apps Script web app that emails it from the owner's Gmail
-- (no Resend). The web app URL (with its token) is kept in Supabase Vault as
-- 'feedback_alert_url', never in the repo. With no secret set, nothing is sent.
-- Script: /mnt/project-files/feedback-alerts/gmail-alert-script.gs (project files).

create extension if not exists pg_net with schema extensions;

create or replace function public.notify_feedback_alert()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_url text;
  v_body jsonb;
begin
  select decrypted_secret into v_url from vault.decrypted_secrets where name = 'feedback_alert_url' limit 1;
  if v_url is null or v_url = '' then
    return new;
  end if;
  v_body := to_jsonb(new) || jsonb_build_object('type', case when tg_table_name = 'site_feedback' then 'feedback' else 'board' end);
  perform net.http_post(url := v_url, body := v_body, headers := '{"Content-Type": "application/json"}'::jsonb, timeout_milliseconds := 5000);
  return new;
exception when others then
  -- An alert failing must never stop the feedback or request being saved.
  return new;
end;
$$;

revoke all on function public.notify_feedback_alert() from public, anon, authenticated;

create trigger site_feedback_email_alert
  after insert on public.site_feedback
  for each row execute function public.notify_feedback_alert();

create trigger exam_board_waitlist_email_alert
  after insert on public.exam_board_waitlist
  for each row execute function public.notify_feedback_alert();

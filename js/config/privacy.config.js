// The privacy policy every account must agree to (/privacy/). Agreements are stored in
// public.privacy_acceptances (supabase/migrations/20261130101425_privacy_acceptances.sql).
//
// To publish a new version: update privacy/index.html (including its version date), then
// change PRIVACY_POLICY_VERSION. Everyone is asked to agree again at their next sign-in or
// the next time they open the site while signed in.
export const PRIVACY_POLICY_VERSION = '2026-12-03';
// Shown to people who agreed to an earlier version. Update it with the version.
export const PRIVACY_WHATS_CHANGED = 'What’s new: if you’re in a class at a school, the school’s senior leaders can see your marks in every subject. Never your answers.';
export const PRIVACY_POLICY_URL = '/privacy/';
export const PRIVACY_CONTACT_EMAIL = 'purepastpapershelp@gmail.com';

// Accounts that existed before online agreement started had agreed on paper. If one of those
// declines a policy, it is signed out and kept. An account made after this moment that has
// never agreed to any version was never allowed to exist, so declining deletes it.
export const PRIVACY_REQUIRED_FROM = '2026-11-30T10:30:00Z';

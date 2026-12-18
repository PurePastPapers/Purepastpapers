// Keep Examki requests scoped to the session that opened the view.
import { SUPABASE_PUBLISHABLE_KEY, SUPABASE_URL } from '../config/supabase.config.js';
import { cloudAccountId } from './api.js';
import { getClient } from './adapters/supabase-adapter.js';

async function request(path, body = {}, owner = cloudAccountId()) {
  if (!owner) throw new Error('Sign in to use Examki.');
  const client = await getClient();
  const { data } = await client.auth.getSession();
  const session = data?.session;
  if (session?.user?.id !== owner || cloudAccountId() !== owner) throw new Error('Your account changed.');
  const response = await fetch(new URL(path, SUPABASE_URL), {
    method: 'POST', cache: 'no-store',
    headers: {
      apikey: SUPABASE_PUBLISHABLE_KEY,
      Authorization: `Bearer ${session.access_token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  });
  const payload = await response.json().catch(() => null);
  if (cloudAccountId() !== owner) throw new Error('Your account changed.');
  if (!response.ok && !['conflict', 'not_due'].includes(payload?.status)) throw new Error('Examki request failed.');
  return payload;
}

const rpc = (name, args, owner) => request(`/rest/v1/rpc/examki_${name}`, args, owner);
let pendingAccess;

export function examkiAccess() {
  const owner = cloudAccountId();
  if (!owner) return Promise.resolve(false);
  if (pendingAccess?.owner === owner) return pendingAccess.promise;
  const promise = rpc('status', {}, owner).then((status) => status?.enabled === true)
    .catch(() => false)
    .finally(() => { if (pendingAccess?.promise === promise) pendingAccess = null; });
  pendingAccess = { owner, promise };
  return promise;
}

export const getQueue = (owner) => rpc('queue', {}, owner);
export const setRetention = (retention, owner) => rpc('set_retention', { p_retention: retention }, owner);
export const setExamDates = (subjectId, dates, owner) => rpc('set_exam_dates', { p_subject_id: subjectId, p_dates: dates }, owner);
export const review = (card, { marksAwarded, unaided, easy = false, requestId }, owner) => request('/functions/v1/examki-review', {
  questionId: card.question_id,
  revision: card.revision,
  marks: marksAwarded,
  unaided,
  easy: easy === true,
  requestId,
}, owner);

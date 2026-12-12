import { rateExamkiCard, SCHEDULER_VERSION } from '../../../js/examki/scheduler.js';
import { reviewAvailabilityBucket } from '../../../js/examki/review-availability.js';

const origins = new Set([
  'https://purepastpapers.com',
  'https://www.purepastpapers.com',
  'http://localhost:5173',
  'http://127.0.0.1:5173',
]);
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const maxBodyBytes = 2048;

type ReviewRequest = {
  questionId: string;
  requestId: string;
  revision: number;
  marks: number;
  unaided: boolean;
};

class ReviewFailure extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

function configuredKey(getEnv: (name: string) => string | undefined, legacyVariable: string, newVariable: string) {
  return getEnv(legacyVariable) || JSON.parse(getEnv(newVariable) || '{}').default;
}

async function readReview(request: Request): Promise<ReviewRequest> {
  const reader = request.body?.getReader();
  if (!reader) throw new ReviewFailure(400, 'Enter a mark to save the review.');
  const decoder = new TextDecoder();
  let text = '';
  let bytes = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    bytes += value.byteLength;
    if (bytes > maxBodyBytes) {
      await reader.cancel();
      throw new ReviewFailure(413, 'Review request is too large.');
    }
    text += decoder.decode(value, { stream: true });
  }

  let review: ReviewRequest;
  try {
    review = JSON.parse(text + decoder.decode());
  } catch {
    throw new ReviewFailure(400, 'Enter a mark to save the review.');
  }
  if (typeof review?.questionId !== 'string' || !review.questionId.trim() || review.questionId.length > 256
    || typeof review.requestId !== 'string' || !uuid.test(review.requestId)
    || !Number.isInteger(review.revision) || review.revision < 0 || review.revision > 2_147_483_646
    || !Number.isInteger(review.marks) || review.marks < 0 || review.marks > 1000
    || typeof review.unaided !== 'boolean') {
    throw new ReviewFailure(400, 'Check the mark and try again.');
  }
  return review;
}

export async function handleExamkiReview(
  request: Request,
  getEnv = (name: string) => Deno.env.get(name),
  fetchRequest: typeof fetch = fetch,
): Promise<Response> {
  const origin = request.headers.get('Origin') || '';
  const headers = new Headers({
    'Cache-Control': 'private, no-store',
    'Content-Type': 'application/json',
    Vary: 'Origin',
  });
  const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers });
  if (origin && !origins.has(origin)) return reply({ error: 'Origin not allowed.' }, 403);
  if (origin) headers.set('Access-Control-Allow-Origin', origin);
  headers.set('Access-Control-Allow-Headers', 'authorization, x-client-info, apikey, content-type');
  headers.set('Access-Control-Allow-Methods', 'POST, OPTIONS');
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });
  if (request.method !== 'POST') return reply({ error: 'Method not allowed.' }, 405);

  const authorization = request.headers.get('Authorization');
  if (!authorization?.startsWith('Bearer ')) return reply({ error: 'Sign in again to save this review.' }, 401);

  try {
    const action = await readReview(request);
    const url = getEnv('SUPABASE_URL');
    const publicKey = configuredKey(getEnv, 'SUPABASE_ANON_KEY', 'SUPABASE_PUBLISHABLE_KEYS');
    const serviceKey = configuredKey(getEnv, 'SUPABASE_SERVICE_ROLE_KEY', 'SUPABASE_SECRET_KEYS');
    if (!url || !publicKey || !serviceKey) throw new Error('Missing database configuration');

    const auth = await fetchRequest(`${url}/auth/v1/user`, { headers: { authorization, apikey: publicKey } });
    if (auth.status === 401 || auth.status === 403) {
      throw new ReviewFailure(401, 'Sign in again to save this review.');
    }
    if (!auth.ok) throw new Error('Could not verify the signed-in account');
    const { id: userId } = await auth.json();
    if (typeof userId !== 'string' || !uuid.test(userId)) {
      throw new ReviewFailure(401, 'Sign in again to save this review.');
    }

    const serviceHeaders = new Headers({ apikey: serviceKey, 'Content-Type': 'application/json' });
    if (!serviceKey.startsWith('sb_secret_')) serviceHeaders.set('Authorization', `Bearer ${serviceKey}`);

    async function rpc(name: string, parameters: Record<string, unknown>) {
      const response = await fetchRequest(`${url}/rest/v1/rpc/${name}`, {
        method: 'POST',
        headers: serviceHeaders,
        body: JSON.stringify(parameters),
      });
      if (response.ok) return response.json();
      const failure = await response.json().catch(() => null);
      if (failure?.code === 'PT400') throw new ReviewFailure(400, 'Check the mark and try again.');
      if (failure?.code === 'PT404') throw new ReviewFailure(404, 'Examki review unavailable.');
      if (failure?.code === 'PT409') throw new ReviewFailure(409, 'Reload this question before saving another mark.');
      throw new Error('Database operation failed');
    }

    const attempt = {
      p_user_id: userId,
      p_question_id: action.questionId,
      p_request_id: action.requestId,
      p_expected_revision: action.revision,
      p_marks: action.marks,
      p_unaided: action.unaided,
    };
    const prepared = await rpc('examki_prepare_review', attempt);
    // Keep a completed request idempotent, even if its source was later withdrawn.
    if (prepared.status !== 'ready') return reply(prepared);

    const bucket = reviewAvailabilityBucket(action.questionId);
    const source = await fetchRequest(`https://purepastpapers.com/data/examki-review/${bucket}.json`, {
      cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(5000),
    });
    if (!source.ok) throw new Error('Review availability could not be checked');
    const { version, complete, marks } = await source.json();
    if (version !== 1 || typeof complete !== 'boolean' || !marks || typeof marks !== 'object' || Array.isArray(marks)) {
      throw new Error('Invalid review availability');
    }
    if (!Object.hasOwn(marks, action.questionId) && !complete) {
      throw new Error('Review availability is incomplete for this question');
    }
    if (!Object.hasOwn(marks, action.questionId) || marks[action.questionId] !== prepared.max_marks) {
      return reply({ status: 'unavailable' }, 409);
    }
    const { card, log } = rateExamkiCard({
      state: prepared.state,
      marksAwarded: action.marks,
      maxMarks: prepared.max_marks,
      unaided: action.unaided,
      reviewedAt: prepared.reviewed_at,
      retention: prepared.retention,
    });
    if (log.rating !== prepared.rating) throw new Error('Scheduler grade differs from the prepared attempt');
    const saved = await rpc('examki_commit_review', {
      ...attempt,
      p_reviewed_at: prepared.reviewed_at,
      p_retention: prepared.retention,
      p_scheduler: SCHEDULER_VERSION,
      p_state: card,
    });
    return reply(saved);
  } catch (error) {
    if (error instanceof ReviewFailure) return reply({ error: error.message }, error.status);
    return reply({ error: 'The review could not be confirmed. Retry to check whether it was saved.' }, 503);
  }
}

if (import.meta.main) Deno.serve(request => handleExamkiReview(request));

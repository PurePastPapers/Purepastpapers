// Explicit, authenticated requests to the server-side AI marking function.
// Only capability checks run without a student's explicit marking action.
import { aiMarkingCandidate, aiMarkingEvidenceGap } from './ai-marking-evidence.js?v=20261215-part-schemes';
export { aiMarkingCandidate };
import { getClient } from './adapters/supabase-adapter.js';

const FUNCTION_NAME = 'ai-marking';
const STEM_ANSWER_CHARS = 6000;
const MAX_ANSWER_CHARS = 12000;
const MAX_IMAGE_BYTES = 1024 * 1024;
const MAX_IMAGE_PIXELS = 4_000_000;

function validateRequest(payload) {
  if (!payload || typeof payload !== 'object') throw new TypeError('Invalid marking request.');
  if (payload.action === 'catalogue') return { action: 'catalogue' };
  if (!['capability', 'score'].includes(payload.action)) throw new TypeError('Invalid marking action.');
  if (typeof payload.questionId !== 'string' || !payload.questionId) throw new TypeError('Question is unavailable.');
  if (payload.action !== 'capability') {
    if (typeof payload.attemptId !== 'string' || !payload.attemptId || typeof payload.revision !== 'string'
      || !/^[\x20-\x7e]{1,200}$/.test(payload.revision)) {
      throw new TypeError('This answer is not ready to mark.');
    }
    if (payload.answerText != null && (typeof payload.answerText !== 'string' || payload.answerText.length > MAX_ANSWER_CHARS)) {
      throw new TypeError('The answer is too long to mark.');
    }
    if (payload.image) {
      const { dataUrl, width, height } = payload.image;
      if (typeof dataUrl !== 'string' || !dataUrl.startsWith('data:image/jpeg;base64,')
        || !Number.isFinite(width) || !Number.isFinite(height) || width < 1 || height < 1
        || width * height > MAX_IMAGE_PIXELS || dataUrl.length > MAX_IMAGE_BYTES * 1.38 + 64) {
        throw new TypeError('The handwriting image is too large or invalid.');
      }
    }
  }
  return payload;
}

export async function requestAiMarking(payload, { owner = null } = {}) {
  const body = validateRequest(payload);
  const client = await getClient();
  let headers;
  if (owner) {
    const { data } = await client.auth.getSession();
    if (data?.session?.user?.id !== owner) throw new Error('Your account changed.');
    headers = { Authorization: 'Bearer ' + data.session.access_token };
  }
  const { data, error } = await client.functions.invoke(FUNCTION_NAME, { body, headers });
  // The server returns logical states as JSON, even when the HTTP status is an error.
  if (data && typeof data === 'object' && typeof data.status === 'string') return data;
  if (body.action === 'catalogue' && error?.context?.status >= 500) {
    throw new Error('Could not check AI marking availability.');
  }
  if (typeof error?.context?.json === 'function') {
    const result = await error.context.json().catch(() => null);
    if (typeof result?.status === 'string') return result;
  }
  if (error) throw new Error(error.message || 'AI marking is unavailable right now.');
  throw new Error('AI marking is unavailable right now.');
}

export async function requestAiMarkingCatalogue(options) {
  const result = await requestAiMarking({ action: 'catalogue' }, options);
  if (result.status === 'failed') throw new Error('Could not check AI marking availability.');
  return {
    entitled: result.status === 'available',
    privacyUrl: result.privacyUrl || '',
    routes: result.status === 'available' && Array.isArray(result.routes) ? new Set(result.routes) : null,
    qualifications: new Set(result.status === 'available' && Array.isArray(result.qualifications) ? result.qualifications : []),
    questions: new Map(result.status === 'available' && Array.isArray(result.questions)
      ? result.questions.map(({ id, requiresAnswerImage }) => [id, { requiresAnswerImage }]) : []),
  };
}

export function aiMarkingAnswerLimit(question) {
  return question?.subject_category?.startsWith('STEM') ? STEM_ANSWER_CHARS : MAX_ANSWER_CHARS;
}

/** Availability advertised by the server. It independently resolves the official evidence on submission. */
export function aiMarkingCoverage(catalogue, question) {
  if (!catalogue) return null;
  const specific = catalogue.questions.get(question.question_id);
  if (specific) return specific;
  const route = JSON.stringify([question.subject_id, question.level, question.qualification_code]);
  const supported = catalogue.routes ? catalogue.routes.has(route) : catalogue.qualifications?.has(question.qualification_code);
  return supported && aiMarkingCandidate(question) ? { requiresAnswerImage: false } : null;
}

export function aiMarkingUnavailableReason(question) {
  const gap = aiMarkingEvidenceGap(question);
  if (gap === 'non-written evidence or automatic credit') return 'AI marking does not support this type of question.';
  if (gap === 'required stimulus unavailable' || gap === 'additional source or scheme resource needed') {
    return 'AI marking needs more of the official source material for this question.';
  }
  return gap ? 'AI marking needs a verified question and matching mark scheme.'
    : 'AI marking is not yet available for this qualification.';
}

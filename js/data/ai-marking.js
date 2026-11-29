// Explicit, authenticated requests to the server-side AI marking function.
// This module deliberately has no automatic marking behavior; callers invoke it only
// after a student chooses an AI action in a review surface.
import { getClient } from './adapters/supabase-adapter.js';

const FUNCTION_NAME = 'ai-marking';
const MAX_ANSWER_CHARS = 6000;
const MAX_IMAGE_BYTES = 1024 * 1024;
const MAX_IMAGE_PIXELS = 4_000_000;

function validateRequest(payload) {
  if (!payload || typeof payload !== 'object') throw new TypeError('Invalid marking request.');
  if (!['capability', 'transcribe', 'score'].includes(payload.action)) throw new TypeError('Invalid marking action.');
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

export async function requestAiMarking(payload) {
  const body = validateRequest(payload);
  const client = await getClient();
  const { data, error } = await client.functions.invoke(FUNCTION_NAME, { body });
  // The server returns logical states as JSON, even when the HTTP status is an error.
  // Supabase may surface those responses as both `data` and `error`; preserve the state.
  if (data && typeof data === 'object' && typeof data.status === 'string') return data;
  if (error) throw new Error(error.message || 'AI marking is unavailable right now.');
  throw new Error('AI marking is unavailable right now.');
}

export const aiMarkingLimits = Object.freeze({ maxAnswerChars: MAX_ANSWER_CHARS, maxImageBytes: MAX_IMAGE_BYTES, maxImagePixels: MAX_IMAGE_PIXELS });

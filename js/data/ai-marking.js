// Explicit, authenticated requests to the server-side AI marking function.
// Only capability checks run without a student's explicit marking action.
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

export async function requestAiMarking(payload) {
  const body = validateRequest(payload);
  const client = await getClient();
  const { data, error } = await client.functions.invoke(FUNCTION_NAME, { body });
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

export async function requestAiMarkingCatalogue() {
  const result = await requestAiMarking({ action: 'catalogue' });
  if (result.status === 'failed') throw new Error('Could not check AI marking availability.');
  return {
    privacyUrl: result.privacyUrl || '',
    qualifications: new Set(result.status === 'available' && Array.isArray(result.qualifications) ? result.qualifications : []),
    questions: new Map(result.status === 'available' && Array.isArray(result.questions)
      ? result.questions.map(({ id, requiresAnswerImage }) => [id, { requiresAnswerImage }]) : []),
  };
}

const STEM_MARKING_CODES = new Set([
  '9MA0', '8MA0', '9FM0', '8FM0', '9BN0', '8BN0',
  '9PH0', '8PH0', 'H432', 'H032', 'H446', 'H046',
]);

// These board-specific packs contain A-level units only.
const A_LEVEL_STEM_SUBJECTS = new Map([
  ['7357', 'AQA_ALEVEL_MATH_7357'], ['7402', 'AQA_ALEVEL_BIO_7402'],
  ['7405', 'AQA_ALEVEL_CHEM_7405'], ['7408', 'AQA_ALEVEL_PHYS_7408'],
  ['7517', 'AQA_ALEVEL_CS_7517'], ['H420', 'OCR_ALEVEL_BIO_H420'],
  ['H556', 'OCR_ALEVEL_PHYS_H556'], ['H645', 'OCR_ALEVEL_FMATH_H645'],
]);

const HUMANITIES_MARKING_CODES = new Set([
  '9HI0', '7182', '7181', '7192', '7191', '7152',
  '7037', '7036',
]);

const appliedBusiness = question => question?.subject_id === 'OCR_L3_BUS_CTEC'
  && question.level === 'Level 3' && question.qualification_code === 'Cambridge Technical';

export function aiMarkingAnswerLimit(question) {
  return HUMANITIES_MARKING_CODES.has(question?.qualification_code) || appliedBusiness(question)
    ? MAX_ANSWER_CHARS : STEM_ANSWER_CHARS;
}

// Only ask availability for approved official past-paper banks.
export function aiMarkingCandidate(question) {
  const advanced = (question.level === 'AS' || question.level === 'A-Level')
    && (STEM_MARKING_CODES.has(question.qualification_code) || HUMANITIES_MARKING_CODES.has(question.qualification_code));
  const boardSubject = A_LEVEL_STEM_SUBJECTS.get(question.qualification_code);
  const boardSpecific = boardSubject && question.level === 'A-Level' && question.subject_id === boardSubject;
  return Boolean(advanced || boardSpecific || appliedBusiness(question))
    && question.source_type === 'real_past_paper'
    && question.provenance?.review_status === 'model_reviewed'
    && question.response_type !== 'external_execution_evidence' && question.response_type !== 'automatic_credit'
    && !question.context?.required_stimulus_unavailable
    && Boolean(question.content?.question_image_url && question.content?.mark_scheme_image_url);
}

/** Availability advertised by the server. It independently resolves the official evidence on submission. */
export function aiMarkingCoverage(catalogue, question) {
  if (!catalogue) return null;
  const specific = catalogue.questions.get(question.question_id);
  if (specific) return specific;
  return catalogue.qualifications?.has(question.qualification_code) && aiMarkingCandidate(question)
    ? { requiresAnswerImage: false } : null;
}

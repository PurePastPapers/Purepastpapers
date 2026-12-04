// AI suggestions for "AI marked, you check" homework. The teacher asks for them on the
// marking screens; each typed answer is sent with its question and mark scheme, and the
// suggestion prefills the teacher's mark. Nothing reaches the pupil until the teacher saves:
// then the "Good" / "Next time" points are stored with the review (unless the teacher unticks them).
import { html } from '../core/dom.js';
import { cleanAiFeedback } from '../data/api.js';
import { aiMarkingAnswerLimit, aiMarkingCoverage, requestAiMarking, requestAiMarkingCatalogue } from '../data/ai-marking.js?v=ai-marking-controls-1';
import { aiFeedbackPanels } from '../ui/ai-feedback.js?v=ai-feedback-saved-1';

let catalogue = null;
/** The AI marking catalogue, fetched once per page load. Resolves null when unavailable. */
export function aiCatalogue() {
  catalogue ||= requestAiMarkingCatalogue().catch(() => null);
  return catalogue;
}

/** Why a typed answer cannot be sent, or '' when it can. */
export function aiBlocker(cat, question, answer) {
  if (!cat || !question) return 'AI marking is not available for this question.';
  if (!aiMarkingCoverage(cat, question)) return 'AI marking is not available for this question.';
  const text = String(answer?.typed_answer || '').trim();
  if (!text) return answer?.ink ? 'Handwritten answer. Mark this one yourself.' : 'No answer written.';
  if (text.length > aiMarkingAnswerLimit(question)) return 'This answer is too long to mark with AI.';
  return '';
}

const revisionOf = async (value) => {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(value));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, '0')).join('');
};

const FAILURES = {
  abstained: 'The AI could not mark this answer reliably. Mark it yourself.',
  unavailable: 'AI marking is not available for this question or account.',
  quota: 'AI marking is unavailable right now.',
  busy: 'A request is already running. Try again in a moment.',
  failed: 'Could not create a suggestion. Try again or mark it yourself.',
};

/** One suggestion for one pupil's typed answer: { marks, maxMarks, band, earned, missing } or throws. */
export async function suggestHomeworkMark({ homeworkId, studentId, question, answerText }) {
  const text = String(answerText || '').trim();
  const result = await requestAiMarking({ action: 'score', questionId: question.question_id,
    attemptId: `hw:${homeworkId}:${studentId}`, revision: await revisionOf(text), answerText: text });
  const maxMarks = result?.maxMarks ?? result?.max_marks;
  if (result?.status !== 'marked') throw new Error(FAILURES[result?.status] || FAILURES.failed);
  if (!Number.isInteger(result.marks) || result.marks < 0 || result.marks > question.marks || maxMarks !== question.marks || !Array.isArray(result.points)) {
    throw new Error('The suggestion could not be checked. Mark it yourself.');
  }
  return {
    marks: result.marks, maxMarks, band: result.band,
    earned: result.points.filter((point) => Number(point.awarded) > 0 && point.feedback).map((point) => point.feedback),
    missing: result.points.filter((point) => Number(point.awarded) === 0 && point.feedback).map((point) => point.feedback),
  };
}

/** The stored form of a suggestion, for teacher_save_homework_review. */
export const reviewAiFeedback = (suggestion, maxMarks) => (suggestion ? cleanAiFeedback(suggestion, suggestion.marks, maxMarks) : null);

/** The AI panel inside one pupil's answer card on a teacher marking screen. */
export function teacherAiPanel(state, { id }) {
  if (!state) return '';
  if (state.phase === 'pending') return html`<div class="hw-ai hw-ai--pending" role="status"><span class="hw-ai__spark" aria-hidden="true">✦</span> AI is marking this answer…</div>`;
  if (state.phase === 'blocked' || state.phase === 'error') return html`<p class="small muted hw-ai__note">✦ ${state.message}</p>`;
  if (state.phase !== 'done' || !state.suggestion) return '';
  const s = state.suggestion;
  return html`<div class="hw-ai">
    <p class="hw-ai__mark"><span class="hw-ai__spark" aria-hidden="true">✦</span> AI suggests <b>${s.marks} / ${s.maxMarks}</b>${s.band ? html` <span class="small muted">· ${s.band.label} (${s.band.min}–${s.band.max})</span>` : ''}</p>
    ${aiFeedbackPanels(s)}
    <label class="hw-ai__share small"><input type="checkbox" name="share_ai" ${state.share === false ? '' : 'checked'} data-ai-share="${id}"> Show this AI feedback to the pupil with your mark</label>
  </div>`;
}

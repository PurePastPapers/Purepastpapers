// Shared look for AI marking suggestions (approved design "D1", 30 Nov 2026):
// a plain "Suggested mark: X out of Y" line, a green "Good:" panel, a yellow "Next time:" panel,
// and a "Use X/Y" button that keeps the suggested mark rather than inviting the student to adjust it.
import { html, isSafeUrl } from '../core/dom.js';

export const aiMarkingHeading = () => html`<div class="ai-marking__head"><h3 class="ai-marking__title">AI marking</h3><span class="tag ai-marking__beta">BETA</span></div>`;

export const aiMarkingIntro = (privacyUrl, { batch = false } = {}) => html`<p class="small ai-marking__intro">${batch
  ? 'Choosing to mark the test sends the eligible typed and Pencil answers to OpenAI, with each question and its mark scheme. Any suggested marks are yours to review before saving.'
  : 'OpenAI receives your selected typed answer or handwriting image with the question and mark scheme.'}
  <a href="${isSafeUrl(privacyUrl) ? privacyUrl : '/privacy/ai-marking/'}" target="_blank" rel="noopener">AI marking privacy notice</a></p>`;

export const aiMarkingLookupError = () => html`
  <p class="small muted ai-marking__status" role="status">Could not check AI marking availability.</p>
  <button type="button" class="btn btn--sm" data-ai-catalogue-retry>Retry availability check</button>`;

// What is kept with an accepted attempt: marks, band label and the short feedback lines only.
// Bounded so one attempt can never grow the progress document by more than a few KB.
const KEPT_LINES = 12, KEPT_LINE_CHARS = 320;
const keptLines = lines => (Array.isArray(lines) ? lines : []).filter(line => typeof line === 'string' && line.trim())
  .slice(0, KEPT_LINES).map(line => line.trim().slice(0, KEPT_LINE_CHARS));
export function aiFeedbackRecord(suggestion) {
  if (!suggestion || !Number.isInteger(suggestion.marks) || !Number.isInteger(suggestion.maxMarks)) return null;
  const earned = keptLines(suggestion.earned), missing = keptLines(suggestion.missing);
  if (!earned.length && !missing.length) return null;
  const band = suggestion.band && typeof suggestion.band.label === 'string'
    ? { label: suggestion.band.label.slice(0, 80), min: Number(suggestion.band.min), max: Number(suggestion.band.max) } : null;
  return { marks: suggestion.marks, max_marks: suggestion.maxMarks, ...(band ? { band } : {}), earned, missing, saved_at: new Date().toISOString() };
}

/** Saved AI feedback inside the Data Hub attempts dialog. Says so if the mark was changed afterwards. */
export function savedAiFeedback(attempt, { open = false } = {}) {
  const record = attempt?.ai_feedback;
  if (!record || (!record.earned?.length && !record.missing?.length)) return '';
  const suggestion = { marks: record.marks, maxMarks: record.max_marks, band: record.band, earned: record.earned, missing: record.missing };
  const changed = attempt.marks_awarded !== record.marks;
  return html`<details class="ai-saved" ${open ? 'open' : ''}><summary class="small">AI feedback · suggested ${markText(suggestion)}${changed ? ` · you changed it to ${attempt.marks_awarded}/${attempt.max_marks}` : ''}</summary>${aiFeedbackPanels(suggestion)}</details>`;
}

const markText = suggestion => `${suggestion.marks} out of ${suggestion.maxMarks}`;
const bandText = band => band ? ` · ${band.label} (${band.min}–${band.max} marks)` : '';

export function aiFeedbackPanels(suggestion) {
  return html`${suggestion.earned?.length ? html`<div class="ai-fb ai-fb--good"><h4 class="ai-fb__title">Good:</h4><ul>${suggestion.earned.map(item => html`<li>${item}</li>`)}</ul></div>` : ''}
    ${suggestion.missing?.length ? html`<div class="ai-fb ai-fb--next"><h4 class="ai-fb__title">Next time:</h4><ul>${suggestion.missing.map(item => html`<li>${item}</li>`)}</ul></div>` : ''}`;
}

/**
 * The suggestion block for one answer.
 * attrs: { accept, dismiss } data-attribute names, key: their value.
 */
export function aiSuggestionBlock({ suggestion, phase, key, attrs, pending = false, saveRetry = false }) {
  const short = `${suggestion.marks}/${suggestion.maxMarks}`;
  if (phase === 'accepted') {
    return html`<div class="ai-marking__result" data-ai-result tabindex="-1">
      <p class="ai-marking__mark" role="status"><span class="ai-marking__saved">✓ Saved</span> ${markText(suggestion)}<span class="ai-marking__band">${bandText(suggestion.band)} · AI suggested</span></p>
      ${suggestion.earned?.length || suggestion.missing?.length ? html`<details class="ai-marking__again"><summary class="small">Read the feedback</summary>${aiFeedbackPanels(suggestion)}</details>` : ''}
    </div>`;
  }
  return html`<div class="ai-marking__result" data-ai-result tabindex="-1">
    <p class="ai-marking__mark">Suggested mark: ${markText(suggestion)}<span class="ai-marking__band">${bandText(suggestion.band)}</span></p>
    ${aiFeedbackPanels(suggestion)}
    <div class="row row--tight ai-marking__choose">
      <button type="button" class="btn btn--primary" ${attrs.accept}="${key}" ${pending ? 'disabled' : ''}>${saveRetry ? 'Retry saving this mark' : `Use ${short}`}</button>
      <button type="button" class="btn btn--ghost ai-marking__self" ${attrs.dismiss}="${key}" ${pending ? 'disabled' : ''}>Discard feedback and mark it myself</button>
    </div>
    <p class="small muted">Nothing is saved yet. Use ${short} keeps this mark and its feedback so you can read it again in your Data Hub. Discarding deletes this feedback for good and leaves your mark unchanged.</p>
  </div>`;
}

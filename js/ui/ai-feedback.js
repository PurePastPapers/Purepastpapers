// Shared look for AI marking suggestions (approved design "D1", 30 Nov 2026):
// a plain "Suggested mark: X out of Y" line, a green "Good:" panel, a yellow "Next time:" panel,
// and a "Use X/Y" button that keeps the suggested mark rather than inviting the student to adjust it.
import { html, isSafeUrl } from '../core/dom.js';

export const aiMarkingHeading = () => html`<div class="ai-marking__head"><h3 class="ai-marking__title">AI marking</h3><span class="tag ai-marking__beta">BETA</span></div>`;

export const aiMarkingIntro = (privacyUrl, { batch = false } = {}) => html`<p class="small ai-marking__intro">${batch
  ? 'OpenAI receives the typed answers you choose to mark, one at a time, with the relevant questions and mark schemes.'
  : 'OpenAI receives your selected typed answer or handwriting image with the question and mark scheme.'}
  <a href="${isSafeUrl(privacyUrl) ? privacyUrl : '/privacy/ai-marking/'}" target="_blank" rel="noopener">AI marking privacy notice</a></p>`;

export const aiMarkingLookupError = () => html`
  <p class="small muted ai-marking__status" role="status">Could not check AI marking availability.</p>
  <button type="button" class="btn btn--sm" data-ai-catalogue-retry>Retry availability check</button>`;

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
const dayText = iso => {
  const date = iso ? new Date(iso) : null;
  return date && !Number.isNaN(date.getTime()) ? date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : '';
};

/**
 * Saved AI feedback for one attempt (attempt.ai_feedback), folded away under one line.
 * Used wherever an earlier attempt is shown again: Data Hub attempts, the "done before" list, homework.
 */
export function savedAiFeedback(feedback, { open = false, label = 'AI feedback', showMark = true } = {}) {
  if (!feedback || !(feedback.earned?.length || feedback.missing?.length)) return '';
  const suggestion = { earned: feedback.earned, missing: feedback.missing };
  const day = dayText(feedback.at);
  return html`<details class="ai-saved" ${open ? 'open' : ''}><summary class="small"><span class="ai-saved__icon" aria-hidden="true">✦</span> ${label}${showMark && feedback.marks != null ? ` · suggested ${feedback.marks}/${feedback.max_marks ?? feedback.maxMarks}` : ''}${day ? html` <span class="muted">· ${day}</span>` : ''}</summary>
    <div class="ai-saved__body">${aiFeedbackPanels(suggestion)}</div></details>`;
}

export function aiSuggestionBlock({ suggestion, phase, key, attrs, pending = false, saveRetry = false, restored = false }) {
  const short = `${suggestion.marks}/${suggestion.maxMarks}`;
  if (phase === 'accepted') {
    const day = restored ? dayText(suggestion.at) : '';
    return html`<div class="ai-marking__result" data-ai-result tabindex="-1">
      <p class="ai-marking__mark" role="status"><span class="ai-marking__saved">✓ Saved</span> ${markText(suggestion)}<span class="ai-marking__band">${bandText(suggestion.band)} · AI suggested${day ? ` · ${day}` : ''}</span></p>
      ${suggestion.earned?.length || suggestion.missing?.length ? html`<details class="ai-marking__again"><summary class="small">Read the feedback</summary>${aiFeedbackPanels(suggestion)}</details>` : ''}
    </div>`;
  }
  return html`<div class="ai-marking__result" data-ai-result tabindex="-1">
    <p class="ai-marking__mark">Suggested mark: ${markText(suggestion)}<span class="ai-marking__band">${bandText(suggestion.band)}</span></p>
    ${aiFeedbackPanels(suggestion)}
    <div class="row row--tight ai-marking__choose">
      <button type="button" class="btn btn--primary" ${attrs.accept}="${key}" ${pending ? 'disabled' : ''}>${saveRetry ? 'Retry saving this mark' : `Use ${short}`}</button>
      <button type="button" class="btn btn--ghost ai-marking__self" ${attrs.dismiss}="${key}" ${pending ? 'disabled' : ''}>Mark it myself</button>
    </div>
    <p class="small muted">Your mark only changes if you press Use ${short}.</p>
  </div>`;
}

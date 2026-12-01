// Shared look for AI marking suggestions (approved design "D1", 30 Nov 2026):
// a plain "Suggested mark: X out of Y" line, a green "Good:" panel, a yellow "Next time:" panel,
// and a "Use X/Y" button that keeps the suggested mark rather than inviting the student to adjust it.
import { html, isSafeUrl } from '../core/dom.js';

export const aiMarkingHeading = () => html`<div class="ai-marking__head"><h3 class="ai-marking__title">AI marking</h3><span class="tag ai-marking__beta">BETA</span></div>`;

export const aiMarkingIntro = (privacyUrl, { batch = false } = {}) => html`<p class="small ai-marking__intro">${batch
  ? 'OpenAI receives the typed answers you choose to mark, one at a time, with the relevant questions and mark schemes.'
  : 'OpenAI receives your selected typed answer or handwriting image with the question and mark scheme.'}
  Leave personal information out of your answers.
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
      <button type="button" class="btn btn--ghost ai-marking__self" ${attrs.dismiss}="${key}" ${pending ? 'disabled' : ''}>Mark it myself</button>
    </div>
    <p class="small muted">Your mark only changes if you press Use ${short}.</p>
  </div>`;
}

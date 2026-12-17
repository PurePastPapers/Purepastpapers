// Optional marking assistance on the current Examki review. This module never saves a review.
import { $, html, on, setHtml } from '../core/dom.js';
import { aiMarkingAnswerLimit, aiMarkingCoverage, aiMarkingUnavailableReason, requestAiMarking, requestAiMarkingCatalogue } from '../data/ai-marking.js?v=examki-review-account-1';
import { aiFeedbackPanels, aiMarkingHeading, aiMarkingIntro } from './ai-feedback.js?v=ai-marking-saved-3';

const failureMessage = {
  abstained: 'AI could not suggest a mark for this answer. Use the official scheme to self-mark.',
  unavailable: 'AI marking is unavailable for this question or account.',
  quota: 'You reached your daily AI marking limit. You can still self-mark.',
  busy: 'A marking request is already running. Try again in a moment.',
};

const catalogueLifetime = 60_000;

// The catalogue only describes availability. The score endpoint independently
// checks the current account and coverage for every submitted answer.
export function createExamkiAiCatalogue(owner) {
  let cached;
  let expiresAt = 0;
  let pending;
  return function getCatalogue() {
    if (cached && performance.now() < expiresAt) return Promise.resolve(cached);
    pending ??= requestAiMarkingCatalogue({ owner }).then(result => {
      cached = result;
      expiresAt = performance.now() + catalogueLifetime;
      return result;
    }).finally(() => { pending = null; });
    return pending;
  };
}

async function hashAnswer(answer) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(answer));
  return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

export function bindExamkiAi(element, { parts, draft, ink, owner, active, getCatalogue }) {
  const partById = new Map(parts.map(part => [part.question_id, part]));
  const states = new Map(parts.map(part => [part.question_id, {}]));
  let catalogue;
  let availability = 'loading';
  const panel = id => $('[data-examki-ai="' + CSS.escape(id) + '"]', element);
  const sourcesFor = (id, coverage) => [
    ...(coverage.requiresAnswerImage || !draft.answers[id]?.trim() ? [] : ['typed']),
    ...(ink.hasInk(id) ? ['ink'] : []),
  ];

  function panelBody(id) {
    if (availability === 'loading') return '';
    if (availability === 'failed') return html`<button type="button" class="btn btn--sm" data-examki-ai-retry>Retry AI marking availability check</button>`;
    if (!catalogue?.entitled) return '';
    const part = partById.get(id);
    const coverage = aiMarkingCoverage(catalogue, part);
    if (!coverage) return html`<p class="small muted">${aiMarkingUnavailableReason(part)}</p>`;
    const sources = sourcesFor(id, coverage);
    const state = states.get(id);
    const mark = state.suggestion;
    return html`<section class="ai-marking" aria-label="Suggested AI mark">
      ${aiMarkingHeading()}
      ${!mark ? aiMarkingIntro(catalogue.privacyUrl) : ''}
      ${state.message ? html`<p role="status" class="small">${state.message}</p>` : ''}
      ${state.pending ? html`<p role="status" class="small">Preparing your suggestion…</p>` : ''}
      ${state.snapshot && !state.pending && !mark ? html`<div class="ai-marking__image-review">
        <img class="ai-marking__preview" src="${state.snapshot.image.dataUrl}" alt="Preview of the handwriting selected for marking" />
        <button type="button" class="btn btn--sm btn--primary" data-examki-ai-confirm="${id}">Mark handwriting</button>
        <button type="button" class="btn btn--sm" data-examki-ai-dismiss="${id}">Cancel</button>
      </div>` : ''}
      ${mark && !state.pending ? html`<div class="ai-marking__result">
        <p class="ai-marking__mark">Suggested mark: ${mark.marks} out of ${mark.maxMarks}</p>
        ${aiFeedbackPanels(mark)}
        <div class="row row--tight">
          <button type="button" class="btn btn--primary" data-examki-ai-use="${id}">Use ${mark.marks}/${mark.maxMarks}</button>
          <button type="button" class="btn btn--ghost" data-examki-ai-dismiss="${id}">Discard suggestion</button>
        </div>
        <p class="small muted">Use the suggestion to fill the mark picker. Select Save review when you’ve finished marking.</p>
      </div>` : ''}
      ${!mark && !state.snapshot && !state.pending ? html`
        ${sources.length ? html`<div class="row row--tight row--wrap">${sources.map(source => html`
          <button type="button" class="btn btn--sm" data-examki-ai-request="${source}" data-examki-ai-part="${id}">${source === 'ink' ? 'Preview handwriting for AI' : 'Mark typed answer with AI'}</button>`)}</div>`
          : html`<p class="small muted">${coverage.requiresAnswerImage ? 'AI marking needs a handwritten answer for this question.' : 'Add an answer before requesting an AI mark.'}</p>`}` : ''}
    </section>`;
  }

  function refresh(id, focus = null) {
    const target = panel(id);
    if (!target || !active()) return;
    setHtml(target, panelBody(id));
    if (focus) $(focus, target)?.focus({ preventScroll: true });
  }

  async function load() {
    availability = 'loading';
    for (const id of partById.keys()) refresh(id);
    try {
      catalogue = await getCatalogue();
      availability = 'ready';
    } catch {
      availability = 'failed';
    }
    for (const id of partById.keys()) refresh(id);
  }

  async function score(id, state, { revision, answerText, image }, attemptId) {
    const stillActive = () => active() && states.get(id) === state;
    const relevant = async () => state.snapshot ? await ink.isCurrent(state.snapshot) : draft.answers[id] === answerText;
    if (!stillActive() || !await relevant() || !stillActive()) throw new Error('The answer changed. Request a new suggestion.');
    const result = await requestAiMarking({ action: 'score', questionId: id, attemptId, revision, answerText, image }, { owner });
    if (!stillActive()) return;
    if (!await relevant() || !stillActive()) throw new Error('The answer changed. Request a new suggestion.');
    if (result.status !== 'marked') throw new Error(failureMessage[result.status] || 'AI marking could not create a suggestion. You can retry or self-mark.');
    const maxMarks = result.maxMarks ?? result.max_marks;
    if (!Number.isInteger(result.marks) || result.marks < 0 || result.marks > maxMarks
      || maxMarks !== partById.get(id).marks || !Array.isArray(result.points)) {
      throw new Error('The suggestion could not be verified. Use the official scheme to self-mark.');
    }
    state.suggestion = {
      marks: result.marks, maxMarks, band: result.band,
      earned: result.points.filter(point => Number(point?.awarded) > 0 && typeof point?.feedback === 'string').map(point => point.feedback),
      missing: result.points.filter(point => Number(point?.awarded) === 0 && typeof point?.feedback === 'string').map(point => point.feedback),
    };
  }

  async function run(id, action, source) {
    const part = partById.get(id);
    const state = states.get(id);
    const coverage = catalogue?.entitled && part && aiMarkingCoverage(catalogue, part);
    if (!active() || !coverage || !state || state.pending || !sourcesFor(id, coverage).includes(source)) return;
    state.pending = true;
    state.message = '';
    refresh(id);
    try {
      if (action === 'confirm') {
        const snapshot = state.snapshot;
        if (!snapshot) return;
        await score(id, state, { revision: 'ink:' + snapshot.revision, image: snapshot.image }, snapshot.attemptId);
      } else if (source === 'ink') {
        state.snapshot = await ink.snapshot(id);
      } else {
        const answerText = draft.answers[id] || '';
        if (answerText.length > aiMarkingAnswerLimit(part)) throw new Error('This answer is too long to mark with AI.');
        state.answerText = answerText;
        await score(id, state, { revision: 'typed:' + await hashAnswer(answerText), answerText }, draft.attempt_ids[id]);
      }
    } catch (error) {
      state.snapshot = null;
      state.message = error.message || 'AI marking could not create a suggestion. You can retry or self-mark.';
    } finally {
      state.pending = false;
      if (states.get(id) === state) refresh(id, state.suggestion ? '[data-examki-ai-use]'
        : state.snapshot ? '[data-examki-ai-confirm]' : '[data-examki-ai-request]');
    }
  }

  const off = [
    on(element, 'click', '[data-examki-ai-retry]', load),
    on(element, 'click', '[data-examki-ai-request]', (_, button) => run(button.dataset.examkiAiPart, 'request', button.dataset.examkiAiRequest)),
    on(element, 'click', '[data-examki-ai-confirm]', (_, button) => run(button.dataset.examkiAiConfirm, 'confirm', 'ink')),
    on(element, 'click', '[data-examki-ai-dismiss]', (_, button) => {
      const id = button.dataset.examkiAiDismiss;
      states.set(id, {});
      refresh(id, '[data-examki-ai-request]');
    }),
    on(element, 'click', '[data-examki-ai-use]', async (_, button) => {
      const id = button.dataset.examkiAiUse;
      const state = states.get(id);
      if (!active() || state?.pending || !state?.suggestion) return;
      state.pending = true;
      const valid = state.snapshot ? await ink.isCurrent(state.snapshot) : draft.answers[id] === state.answerText;
      if (!active() || states.get(id) !== state) return;
      if (!valid) {
        states.set(id, { message: 'The answer changed. Request a new suggestion.' });
        refresh(id, '[data-examki-ai-request]');
        return;
      }
      const picker = panel(id)?.closest('.examki__part')?.querySelector('[data-markpick]');
      const value = state.suggestion.marks;
      const choice = picker?.querySelector('[data-pick="' + value + '"]');
      const range = picker?.querySelector('[data-pick-range]');
      if (choice) {
        choice.click();
        choice.focus();
      } else if (range) {
        range.value = String(value);
        range.dispatchEvent(new Event('input', { bubbles: true }));
        range.focus();
      }
      states.set(id, { message: 'Suggested mark selected.' });
      refresh(id);
    }),
  ];
  void load();
  return () => off.forEach(remove => remove());
}

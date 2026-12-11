// Examki reviews are private to the signed-in pupil and use the official question renderers.
import { isEnabled } from '../../config/phases.js';
import { $, $$, html, isSafeUrl, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import { cloudAccountId, previewFeature } from '../../data/api.js';
import { getBundle, getSubject, specIndex } from '../../data/content-repository.js';
import * as examki from '../../data/examki.js';
import { evidenceHolds } from '../../data/ai-marking-evidence.js';
import { orderExamkiQueue, resolveExamkiQuestion } from '../../examki/queue.js';
import { partRange } from '../../engine/linked-parts.js';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { linkedIntro, linkedPartBody, linkedPartLabel, linkedRef, markSchemeBody, marksPill, questionBody, questionRef } from '../question-view.js';
import { banner, emptyState, loadingBlock, pageHead } from '../ui.js';
import { zoomButton } from '../zoom.js';

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

function dueMessage(value) {
  if (!value) return '';
  const when = new Date(value);
  if (!Number.isFinite(+when)) return '';
  const minutes = Math.ceil((when - Date.now()) / 60_000);
  const label = minutes <= 0 ? 'Due now' : minutes < 60 ? `In ${minutes} ${minutes === 1 ? 'minute' : 'minutes'}` : dateFormat.format(when);
  return html`<time datetime="${when.toISOString()}">${label}</time>`;
}

async function loadQuestion(card) {
  if (!await getSubject(card.subject_id)) return null;
  const bundle = await getBundle(card.subject_id);
  const selection = resolveExamkiQuestion(card.question_id, bundle);
  if (!selection || selection.target.marks !== card.max_marks || bundle.subject.has_written_exam === false) return null;
  const { target, parts } = selection;
  if (parts.some(part => evidenceHolds.has(part.question_id) || part.provenance?.scheme_fallback
    || part.provenance?.scheme_document_kind || part.provenance?.part_scheme_tariff_discrepancy
    || (!part.content?.question_html && !isSafeUrl(part.content?.question_image_url)))) return null;
  const linked = parts.length > 1
    ? { ...target, parts, part_label: partRange(parts, false), linked_group: { contiguous: false } }
    : null;
  return {
    card, target, parts, linked,
    reference: linked ? linkedRef(linked, bundle.papersById) : questionRef(target, bundle.papersById),
    tags: [...new Set([...(target.primary_spec_points || []), ...(target.crossover_spec_points || [])])]
      .map((id) => specIndex.get(id)).filter(Boolean)
      .map(({ code, title }) => [code, title].filter(Boolean).join(' ')),
  };
}

export async function mount(element, context) {
  const owner = cloudAccountId();
  const current = () => element.isConnected && Boolean(owner) && cloudAccountId() === owner;
  const [allowed, completionAllowed] = await Promise.all([
    examki.examkiAccess(),
    isEnabled('completion') || previewFeature('completion'),
  ]);
  if (!allowed) {
    if (!element.isConnected) return;
    context.setTitle('Page not found');
    setHtml(element, html`${pageHead({ title: 'Page not found' })}
      <p><a class="btn" href="${links.complete()}">Back to 100%</a></p>`);
    return;
  }
  if (!current()) return;

  context.setTitle('Examki');
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = new URL('../../../css/examki.css?v=examki-1', import.meta.url).href;
  document.head.append(stylesheet);
  const answers = new Map();
  const skipped = new Set();
  let queue;
  let question;
  let result;
  let submission;
  let stage = 'loading';
  let settingBusy = false;
  let wakeTimer;
  let nextDue;
  let notice = '';

  function retention() {
    if (!queue) return '';
    const percent = queue.retention;
    return html`<details class="examki__settings card">
      <summary><strong>Review settings</strong><span class="muted" data-retention-label>${percent}% target retention</span></summary>
      <form data-retention-form class="stack stack--sm">
        <label class="field" for="examki-retention">
          <span class="field__label">Target retention <output for="examki-retention" data-retention-output>${percent}%</output></span>
          <input id="examki-retention" data-retention type="range" min="60" max="90" step="1" value="${percent}" aria-describedby="examki-retention-help" />
        </label>
        <p id="examki-retention-help" class="small muted">A higher target brings questions back sooner. This setting is for Examki.</p>
        <div class="examki__range-labels small muted" aria-hidden="true"><span>60%</span><span>90%</span></div>
        <div class="row"><button type="submit" class="btn btn--sm" disabled>Save setting</button><span class="small" role="status" data-retention-status></span></div>
      </form>
    </details>`;
  }

  function partBlock(part, index) {
    const label = question.linked ? `Part ${linkedPartLabel(part, question.linked)}` : 'Question';
    const answerLabel = question.linked ? `Your answer for ${label.toLowerCase()} (optional)` : 'Your answer (optional)';
    return html`<section class="examki__part qsplit" aria-label="${label}">
      <div class="qsplit__main stack stack--sm">
        <div data-zoom-src="${label}" class="stack stack--sm">
          <div class="row row--between"><h3 class="card__title">${label}</h3>${zoomButton(label)}</div>
          <div data-zoom-body>${question.linked ? linkedPartBody(part, question.linked) : questionBody(part)}</div>
        </div>
        ${stage === 'answer' ? '' : html`<div class="examki__scheme stack stack--sm" data-zoom-src="Mark scheme">
          <div class="row row--between"><h3 class="card__title">Official mark scheme</h3>${zoomButton('mark scheme')}</div>
          <div data-zoom-body>${markSchemeBody(part, { wholeQuestion: false })}</div>
        </div>`}
      </div>
      <div class="qsplit__side stack stack--sm">
        ${stage === 'answer' ? html`<label class="field">
          <span class="field__label">${answerLabel}</span>
          <textarea class="textarea" rows="5" data-answer="${index}" spellcheck="false" placeholder="Type here or work on paper">${answers.get(index)}</textarea>
        </label>` : html`${answers.get(index)?.trim() ? html`<div><span class="field__label">${answerLabel}</span><p class="examki__answer">${answers.get(index)}</p></div>` : ''}
          ${stage === 'result' ? html`<p><strong>${submission.marks[index]}/${part.marks}</strong> marks awarded</p>` : markPicker({
            id: `examki-mark-${index}`, attr: 'examki-mark', max: part.marks, value: submission?.marks[index],
          })}`}
      </div>
    </section>`;
  }

  function questionBodyForStage() {
    const due = dueMessage(result?.due_at);
    const again = result?.rating === 'Again';
    return html`<section class="card examki__review" aria-labelledby="examki-step">
      <header class="examki__question-head">
        <div><p class="small muted">${question.reference}</p>
          <h2 id="examki-step" tabindex="-1">${{ answer: 'Answer the question', mark: 'Mark your answer', result: again ? 'Again' : 'Good' }[stage]}</h2>
        </div>
        ${stage === 'result'
          ? html`<div class="examki__next-due" role="status"><strong>Next review</strong>${due}</div>`
          : marksPill(question.parts.reduce((total, part) => total + part.marks, 0))}
      </header>
      <form data-review-form class="examki__review-main stack">
        ${stage === 'answer' ? html`<p class="muted">Work through each step, even if the question looks familiar. Finish before opening the mark scheme.</p>` : ''}
        ${stage === 'mark' ? html`<p class="muted">Use the official scheme to award each mark. Full marks earned without help count as Good. Anything else counts as Again.</p>` : ''}
        ${question.linked ? html`<div class="stack stack--sm"><p class="small muted">Answer the linked parts in order. Later parts use your earlier work.</p>${linkedIntro(question.linked)}</div>` : ''}
        ${question.parts.map(partBlock)}
        ${stage === 'result' && question.tags.length ? html`<details class="question-context">
          <summary>Specification points</summary><ul>${question.tags.map((tag) => html`<li>${tag}</li>`)}</ul>
        </details>` : ''}
        ${stage === 'mark' ? html`<label class="examki__check">
          <input type="checkbox" data-unaided ${submission?.unaided ? 'checked' : ''} />
          <span>I worked out my answer without help and can explain the steps that earn the marks.</span>
        </label>` : ''}
        <div role="alert" data-mark-error></div>
        <div class="examki__actions row row--wrap">
          ${stage === 'result' ? html`<button type="button" class="btn btn--primary" data-next>Next question</button>`
            : html`<button type="submit" class="btn btn--primary">${stage === 'answer' ? 'Show mark scheme' : 'Save review'}</button>`}
        </div>
      </form>
    </section>`;
  }

  function draw(focus = false) {
    if (!current()) return;
    const due = dueMessage(nextDue);
    const content = stage === 'loading' ? loadingBlock('Loading your reviews…')
      : stage === 'error' ? banner(html`Examki could not load your reviews. <button type="button" class="btn btn--sm" data-next>Try again</button>`, { type: 'error' })
      : question ? questionBodyForStage()
      : html`<section class="card examki__empty" tabindex="-1" data-empty>${emptyState({
        iconName: 'clock',
        title: skipped.size ? 'No more questions available right now' : 'You’re caught up',
        text: skipped.size ? 'Some questions could not be opened and are still in your deck.'
          : due ? html`Next review ${due}.` : 'Questions appear here after you drop marks in an eligible past-paper attempt.',
        action: html`<button type="button" class="btn" data-next>Check for reviews</button>`,
      })}</section>`;
    setHtml(element, html`${pageHead({
      title: 'Examki', sub: 'Rework past-paper questions where you dropped marks.',
      crumbs: [{ label: 'Home', href: links.home() }, { label: '100%', href: completionAllowed ? links.complete() : undefined }, { label: 'Examki' }],
    })}
      <div class="examki stack">
        ${retention()}
        ${notice ? banner(notice, { type: 'warn' }) : ''}
        ${content}
      </div>`);
    if (focus) ($('#examki-step, [data-empty]', element) || $('h1', element))?.focus();
  }

  async function next(focus = true) {
    if (!current()) return;
    if (settingBusy) {
      wakeTimer = setTimeout(() => next(focus), 250);
      return;
    }
    clearTimeout(wakeTimer);
    question = result = submission = nextDue = null;
    notice = '';
    answers.clear();
    stage = 'loading';
    draw();
    try {
      queue = await examki.getQueue(owner);
      if (!current()) return;
      const cards = orderExamkiQueue(queue.cards, { now: queue.as_of });
      for (const card of cards) {
        if (skipped.has(card.question_id)) continue;
        question = await loadQuestion(card).catch(() => null);
        if (!current()) return;
        if (question) break;
        skipped.add(card.question_id);
      }
      stage = question ? 'answer' : 'empty';
      if (question && skipped.size) notice = 'Some questions could not be opened and are still in your deck.';
      nextDue = queue.cards.find((card) => Date.parse(card.due_at) > Date.parse(queue.as_of))?.due_at;
      if (!question && nextDue) {
        const wait = Date.parse(nextDue) - Date.parse(queue.as_of);
        if (wait > 0 && wait <= 5 * 60_000) wakeTimer = setTimeout(() => next(false), wait + 250);
      }
    } catch {
      stage = 'error';
    }
    draw(focus);
  }

  const off = [
    bindMarkPickers(element),
    on(element, 'click', '[data-next]', () => { if (stage !== 'result') skipped.clear(); next(); }),
    on(element, 'input', '[data-answer]', (_, input) => answers.set(Number(input.dataset.answer), input.value)),
    on(element, 'input', '[data-retention]', (_, input) => {
      $('[data-retention-output]', element).textContent = `${input.value}%`;
      $('[data-retention-form] button', element).disabled = Number(input.value) === queue.retention;
    }),
    on(element, 'submit', '[data-retention-form]', async (event, form) => {
      event.preventDefault();
      if (settingBusy || !current()) return;
      const input = $('[data-retention]', form);
      const percent = Number(input.value);
      if (!Number.isInteger(percent) || percent < 60 || percent > 90) return;
      const button = $('button', form);
      settingBusy = button.disabled = input.disabled = true;
      try {
        await examki.setRetention(percent, owner);
        if (!current()) return;
        queue.retention = percent;
        $('[data-retention-label]', element).textContent = `${percent}% target retention`;
        if (form.isConnected) {
          $('[data-retention-status]', form).textContent = 'Saved';
          input.focus({ preventScroll: true });
        }
      } catch {
        if (current() && form.isConnected) {
          $('[data-retention-status]', form).textContent = 'Could not save. Try again.';
          button.disabled = false;
        }
      } finally {
        settingBusy = input.disabled = false;
      }
    }),
    on(element, 'submit', '[data-review-form]', async (event, form) => {
      event.preventDefault();
      if (!question || !current() || stage === 'result') return;
      if (stage === 'answer') {
        stage = 'mark';
        draw(true);
        return;
      }
      const button = $('button[type="submit"]', form);
      if (button.disabled) return;
      const picks = $$('[data-examki-mark]', form);
      const error = $('[data-mark-error]', form);
      const missing = picks.find((input) => input.value === '');
      if (missing) {
        error.textContent = 'Award marks for every part, including zero if needed.';
        $('button, input[type="range"]', missing.closest('[data-markpick]'))?.focus();
        return;
      }
      const marks = picks.map((input) => Number(input.value));
      const targetIndex = question.parts.indexOf(question.target);
      const unaided = $('[data-unaided]', form).checked && question.parts.every((part, index) => marks[index] === part.marks);
      if (!submission || submission.unaided !== unaided || submission.marks.some((mark, index) => mark !== marks[index])) {
        submission = { marks, unaided, requestId: crypto.randomUUID() };
      }
      error.textContent = '';
      button.disabled = true;
      button.textContent = 'Saving…';
      try {
        result = await examki.review(question.card, { marksAwarded: marks[targetIndex], unaided, requestId: submission.requestId }, owner);
        if (!current()) return;
        if (['conflict', 'not_due'].includes(result?.status)) {
          setHtml(error, html`This question’s schedule changed. <button type="button" class="btn btn--sm" data-next>Reload reviews</button>`);
          $('[data-next]', error)?.focus();
          button.textContent = 'Save review';
          return;
        }
        if (result?.status !== 'saved') throw new Error('Review did not save.');
        stage = 'result';
        draw(true);
      } catch {
        if (!current()) return;
        error.textContent = 'Could not save this review. Try again.';
        button.disabled = false;
        button.textContent = 'Save review';
        button.focus({ preventScroll: true });
      }
    }),
  ];
  await next(false);
  return () => {
    clearTimeout(wakeTimer);
    stylesheet.remove();
    off.forEach((remove) => remove());
  };
}

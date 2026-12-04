// A teacher can review only submitted homework returned by the review RPC.
import { $, html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getBundle } from '../../data/content-repository.js';
import { questionBody, markSchemeBody } from '../question-view.js';
import { renderInkPreview } from '../ink-editor.js';
import { aiBlocker, aiCatalogue, reviewAiFeedback, suggestHomeworkMark, teacherAiPanel } from '../../teacher/homework-ai.js?v=ai-feedback-saved-1';
import { savedAiFeedback } from '../ai-feedback.js?v=ai-feedback-saved-1';
import { teacherPaperAnswers } from '../../data/paper-answers.js?v=paper-answers-1';
import { hydratePaperImages, openPaperViewer, paperPanel } from '../paper-answer.js?v=paper-answers-1';

// Shared with the pupil homework view. Text and feedback are always escaped by html.
export function reviewFeedback(review) {
  if (!review) return html`<p class="small muted">Teacher review pending.</p>`;
  return html`<div class="stack"><p><strong>Teacher mark: ${review.mark} / ${review.max_marks}</strong></p>
    ${review.feedback ? html`<p style="white-space:pre-wrap;overflow-wrap:anywhere">${review.feedback}</p>` : ''}</div>`;
}

export async function mount(element, context) {
  context.setTitle('Review homework');
  const { homeworkId, studentId } = context.params;
  let data;
  try { data = await api.teacherReviewHomework(homeworkId, studentId); }
  catch (error) { setHtml(element, html`<p role="alert">${error.message || 'This submission is unavailable.'}</p>`); return; }
  if (!data?.submitted_at) { setHtml(element, html`<p role="alert">This submission is unavailable.</p>`); return; }
  let bundle = null;
  try { bundle = await getBundle(data.snapshot.subjectId); } catch { /* Show saved answers even if the bank is unavailable. */ }
  const answers = new Map((data.answers || []).map(answer => [answer.question_id, answer]));
  let paper = new Map();
  try { paper = new Map((await teacherPaperAnswers(homeworkId, studentId)).map(row => [row.question_id, row])); } catch { /* typed and handwritten answers still show */ }
  const parts = (data.snapshot?.groups || []).flatMap(group => group.parts || []);
  // "AI marked, you check": the teacher asks for suggestions; pupils see nothing until a mark is saved.
  const aiCat = data.marking === 'ai' ? await aiCatalogue() : null;
  const ai = new Map();
  const canSuggest = index => {
    const part = parts[index];
    return aiCat && !answers.get(part.id)?.review && !ai.has(index) && !aiBlocker(aiCat, bundle?.questionsById.get(part.id), answers.get(part.id));
  };
  const aiSlot = index => {
    const part = parts[index], answer = answers.get(part.id) || {}, question = bundle?.questionsById.get(part.id);
    if (data.marking !== 'ai') return '';
    if (ai.has(index)) return teacherAiPanel(ai.get(index), { id: index });
    if (answer.review?.ai_feedback) return savedAiFeedback(answer.review.ai_feedback, { label: 'AI feedback shared with the pupil' });
    const blocker = aiBlocker(aiCat, question, answer);
    return blocker ? html`<p class="small muted hw-ai__note">✦ ${blocker}</p>` : answer.review ? ''
      : html`<button type="button" class="btn btn--sm" data-ai-one="${index}"><span aria-hidden="true">✦</span> Suggest a mark with AI</button>`;
  };
  const suggestable = () => parts.map((_, index) => index).filter(canSuggest);
  setHtml(element, html`<div class="stack"><header><h1>Review homework</h1><p>${data.title}</p>
    <p class="small muted">Submitted ${new Date(data.submitted_at).toLocaleString('en-GB')}</p></header>
    ${data.marking === 'ai' && suggestable().length > 1 ? html`<div class="card hw-ai-bar" data-ai-bar><div><p class="hw-ai-bar__title"><span class="hw-ai__spark" aria-hidden="true">✦</span> AI marked, you check</p>
      <p class="small muted">AI can suggest a mark and feedback for ${suggestable().length} typed answers. The pupil sees nothing until you save your mark.</p></div>
      <button type="button" class="btn btn--primary" data-ai-all>Suggest marks with AI</button></div>` : ''}
    ${parts.map((part, index) => {
      const answer = answers.get(part.id) || {};
      const question = bundle?.questionsById.get(part.id);
      const review = answer.review;
      return html`<section class="card stack" data-review-part="${index}" style="min-width:0;overflow-wrap:anywhere">
        <h2>Question ${index + 1}${part.label ? ` · ${part.label}` : ''}</h2><p class="small muted">${part.reference || ''} · ${part.maxMarks} marks</p>
        ${question ? questionBody(question) : html`<p class="muted">Question content is unavailable. The submitted answer is shown below.</p>`}
        <details><summary>Mark scheme</summary>${question ? markSchemeBody(question) : html`<p>Mark scheme unavailable.</p>`}</details>
        <div><h3>Typed answer</h3><p style="white-space:pre-wrap">${answer.typed_answer || 'No typed answer.'}</p></div>
        ${(Array.isArray(answer.ink) ? answer.ink : answer.ink?.sections)?.length ? html`<div><h3>Handwritten answer</h3><div data-ink="${index}"></div></div>` : ''}
        ${paper.get(part.id)?.pages?.length ? html`<div data-paper-part="${part.id}">${paperPanel(paper.get(part.id), { title: 'Paper answer', big: true })}</div>` : ''}
        <p>${answer.mark == null ? 'Self mark: not marked' : `Self mark: ${answer.mark} / ${part.maxMarks}`}</p>
        <div data-ai-slot="${index}">${aiSlot(index)}</div>
        <form class="stack" data-review-form="${index}">
          <label class="field"><span class="field__label">Teacher mark (out of ${part.maxMarks})</span><input class="input" type="number" name="mark" min="0" max="${part.maxMarks}" step="1" required value="${review?.mark ?? ''}"></label>
          <label class="field"><span class="field__label">Short feedback</span><textarea class="input" name="feedback" maxlength="1000" rows="3">${review?.feedback || ''}</textarea></label>
          <button class="btn btn--primary" type="submit">Save teacher review</button><p role="status" data-status></p>
        </form></section>`;
    })}</div>`);
  for (const node of element.querySelectorAll('[data-ink]')) {
    const part = parts[Number(node.dataset.ink)];
    try {
      const ink = answers.get(part.id).ink;
      renderInkPreview(node, Array.isArray(ink) ? { sections: ink } : ink);
    }
    catch { node.textContent = 'Handwriting could not be displayed.'; }
  }
  const drawAi = index => {
    const slot = element.querySelector(`[data-ai-slot="${index}"]`);
    if (slot) setHtml(slot, aiSlot(index));
    const state = ai.get(index), input = element.querySelector(`[data-review-form="${index}"]`)?.elements.mark;
    if (state?.phase === 'done' && input && input.value === '') input.value = String(state.suggestion.marks);
  };
  async function suggest(index) {
    const part = parts[index], question = bundle?.questionsById.get(part.id);
    if (!canSuggest(index)) return;
    ai.set(index, { phase: 'pending' }); drawAi(index);
    try {
      const suggestion = await suggestHomeworkMark({ homeworkId, studentId, question, answerText: answers.get(part.id)?.typed_answer });
      ai.set(index, { phase: 'done', suggestion, share: true });
    } catch (error) { ai.set(index, { phase: 'error', message: error?.message || 'Could not create a suggestion. Mark it yourself.' }); }
    drawAi(index);
  }
  const offAi = [
    on(element, 'click', '[data-ai-one]', (event, button) => { void suggest(Number(button.dataset.aiOne)); }),
    on(element, 'click', '[data-ai-all]', async (event, button) => {
      button.disabled = true; button.textContent = 'Marking…';
      const queue = suggestable();
      const worker = async () => { for (let i = queue.shift(); i != null; i = queue.shift()) await suggest(i); };
      await Promise.all([worker(), worker(), worker()]);
      element.querySelector('[data-ai-bar]')?.remove();
    }),
    on(element, 'change', '[data-ai-share]', (event, input) => { const state = ai.get(Number(input.dataset.aiShare)); if (state) state.share = input.checked; }),
  ];
  hydratePaperImages(element);
  const offView = on(element, 'click', '[data-paper-view]', (event, button) => {
    const record = paper.get(button.closest('[data-paper-part]')?.dataset.paperPart);
    if (record) void openPaperViewer(record, { start: Number(button.dataset.paperView) || 0, title: 'Paper answer' });
  });
  const off = on(element, 'submit', '[data-review-form]', async (event, form) => {
    event.preventDefault();
    const part = parts[Number(form.dataset.reviewForm)];
    const input = form.elements.mark;
    const mark = Number(input.value);
    const status = $('[data-status]', form);
    if (!input.value || !Number.isInteger(mark) || mark < 0 || mark > part.maxMarks) { status.textContent = `Enter a whole number from 0 to ${part.maxMarks}.`; return; }
    const button = form.querySelector('button');
    button.disabled = true; status.textContent = 'Saving…';
    try {
      const index = Number(form.dataset.reviewForm), state = ai.get(index), answer = answers.get(part.id) || { question_id: part.id };
      const aiFeedback = state?.phase === 'done' ? (state.share === false ? null : reviewAiFeedback(state.suggestion, part.maxMarks)) : answer.review?.ai_feedback || null;
      await api.teacherSaveHomeworkReview(homeworkId, studentId, part.id, mark, form.elements.feedback.value, aiFeedback);
      answers.set(part.id, { ...answer, review: { mark, feedback: form.elements.feedback.value, ai_feedback: aiFeedback } });
      status.textContent = aiFeedback ? 'Teacher review saved. The pupil can see it with the AI feedback.' : 'Teacher review saved. The pupil can see it.';
    } catch (error) { status.textContent = error.message || 'Could not save the review. Please try again.'; }
    finally { button.disabled = false; }
  });
  return () => { off(); offView(); offAi.forEach(fn => fn()); };
}

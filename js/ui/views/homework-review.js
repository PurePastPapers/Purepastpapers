// A teacher can review only submitted homework returned by the review RPC.
import { $, html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getBundle } from '../../data/content-repository.js';
import { questionBody, markSchemeBody } from '../question-view.js';
import { renderInkPreview } from '../ink-editor.js';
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
  setHtml(element, html`<div class="stack"><header><h1>Review homework</h1><p>${data.title}</p>
    <p class="small muted">Submitted ${new Date(data.submitted_at).toLocaleString('en-GB')}</p></header>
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
      await api.teacherSaveHomeworkReview(homeworkId, studentId, part.id, mark, form.elements.feedback.value);
      status.textContent = 'Teacher review saved. The pupil can see it.';
    } catch (error) { status.textContent = error.message || 'Could not save the review. Please try again.'; }
    finally { button.disabled = false; }
  });
  return () => { off(); offView(); };
}

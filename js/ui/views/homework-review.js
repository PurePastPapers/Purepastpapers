// A teacher can review only submitted homework returned by the review RPC.
import { $, html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getBundle, getSubjects } from '../../data/content-repository.js';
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

const listOf = value => Array.isArray(value) ? value : [];

/**
 * Everyone who handed in this homework, in marking order (still to mark first, then by name),
 * with how many of their answers have no mark yet. Uses the results the results page reads.
 */
async function markingQueue(homeworkId, personalised) {
  const result = personalised
    ? await api.teacherPersonalisedResults({ p_homework_id: homeworkId })
    : await api.teacherHomeworkResults({ p_homework_id: homeworkId });
  const grades = await api.teacherHomeworkReviewGrades({ p_homework_id: homeworkId }).catch(() => []);
  const marked = new Set(listOf(grades).map(g => `${g.student_id}|${g.question_id}`));
  const klass = await api.teacherClass({ class_id: result.class_id }).catch(() => null);
  const names = new Map(listOf(klass?.members).map(m => [m.student_id, m.display_name]));
  const rows = listOf(result.students || result.recipients).filter(r => r.submitted_at).map(r => ({
    student_id: r.student_id, name: names.get(r.student_id) || 'Pupil',
    left: listOf(r.answers).filter(a => a.mark == null && !marked.has(`${r.student_id}|${a.question_id}`)).length,
  })).sort((a, b) => (b.left > 0) - (a.left > 0) || a.name.localeCompare(b.name));
  return { result, klass, rows };
}

export async function mount(element, context) {
  context.setTitle('Mark homework');
  const { homeworkId, studentId } = context.params;
  const personalised = context.query?.get?.('p') === '1' || context.query?.p === '1';
  let data;
  try { data = await api.teacherReviewHomework(homeworkId, studentId); }
  catch (error) { setHtml(element, html`<p role="alert">${error.message || 'This submission is unavailable.'}</p>`); return; }
  if (!data?.submitted_at) { setHtml(element, html`<p role="alert">This submission is unavailable.</p>`); return; }
  let queue = { rows: [], klass: null, result: null };
  try { queue = await markingQueue(homeworkId, personalised); } catch { /* marking still works without the pupil list */ }
  let bundle = null;
  try { bundle = await getBundle(data.snapshot.subjectId); } catch { /* Show saved answers even if the bank is unavailable. */ }
  const answers = new Map((data.answers || []).map(answer => [answer.question_id, answer]));
  let paper = new Map();
  try { paper = new Map((await teacherPaperAnswers(homeworkId, studentId)).map(row => [row.question_id, row])); } catch { /* typed and handwritten answers still show */ }
  const parts = (data.snapshot?.groups || []).flatMap(group => group.parts || []);
  const suffix = personalised ? '?p=1' : '';
  const hrefFor = id => `#/teacher/review/${encodeURIComponent(homeworkId)}/${encodeURIComponent(id)}${suffix}`;
  const resultsHref = `#/teacher/${personalised ? 'personalised' : 'results'}/${encodeURIComponent(homeworkId)}`;
  const index = queue.rows.findIndex(r => r.student_id === studentId);
  const me = queue.rows[index];
  const prev = index > 0 ? queue.rows[index - 1] : null;
  // "Next" is the next pupil still to mark, wrapping round; otherwise simply the next pupil.
  const others = [...queue.rows.slice(index + 1), ...queue.rows.slice(0, Math.max(index, 0))];
  const next = others.find(r => r.left > 0) || queue.rows[index + 1] || null;
  const pupilsLeft = queue.rows.filter(r => r.left > 0).length;
  const answersLeft = queue.rows.reduce((n, r) => n + r.left, 0);
  const leftText = () => answersLeft ? `${answersLeft} ${answersLeft === 1 ? 'answer' : 'answers'} left to mark across ${pupilsLeft} ${pupilsLeft === 1 ? 'pupil' : 'pupils'}` : 'Everything handed in is marked';
  const subject = queue.klass?.subject_id ? (await getSubjects().catch(() => [])).find(x => x.subject_id === queue.klass.subject_id) || null : null;
  const { coverHeader } = await import('./terminal-book.js');
  setHtml(element, html`<div class="stack stack--lg hm-mark">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="#/teacher">Teacher terminal</a>${queue.klass ? html`<span aria-hidden="true">/</span><a href="#/teacher/class/${encodeURIComponent(queue.klass.id)}">${queue.klass.name}</a>` : ''}<span aria-hidden="true">/</span><a href="${resultsHref}">${data.title}</a><span aria-hidden="true">/</span><span>Marking</span></nav>
    ${queue.klass ? coverHeader(queue.klass, subject) : ''}
    <section class="card ruled hm-mark__bar"><i class="tape tape--c" aria-hidden="true"></i>
      <div class="hm-mark__who"><span class="small muted">Marking ${data.title}</span>
        <h1>${me?.name || 'Pupil'}</h1>
        <span class="small">Handed in ${new Date(data.submitted_at).toLocaleString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}${queue.rows.length ? ` · pupil ${index + 1} of ${queue.rows.length} who handed in` : ''}</span></div>
      <div class="hm-mark__nav">
        <span class="hm-mark__left" data-left>${leftText()}</span>
        <div class="row">${prev ? html`<a class="btn btn--sm" href="${hrefFor(prev.student_id)}">← ${prev.name}</a>` : ''}
          ${next ? html`<a class="btn btn--sm" href="${hrefFor(next.student_id)}">${next.name} →</a>` : html`<a class="btn btn--sm" href="${resultsHref}">Back to results</a>`}</div></div>
    </section>
    ${parts.map((part, index) => {
      const answer = answers.get(part.id) || {};
      const question = bundle?.questionsById.get(part.id);
      const review = answer.review;
      return html`<section class="card ruled stack hm-mark__q" data-review-part="${index}" style="min-width:0;overflow-wrap:anywhere">
        <div class="card__head"><h2 class="card__title">Question ${index + 1}${part.label ? ` · ${part.label}` : ''}</h2>
          <span class="tag ${review ? 'hm-mark__tag--done' : answer.mark != null ? '' : 'hm-mark__tag--todo'}" data-tag>${review ? `Marked ${review.mark} / ${part.maxMarks}` : answer.mark != null ? `Pupil gave ${answer.mark} / ${part.maxMarks}` : 'To mark'}</span></div>
        <p class="small muted">${part.reference || ''} · ${part.maxMarks} marks</p>
        ${question ? questionBody(question) : html`<p class="muted">Question content is unavailable. The submitted answer is shown below.</p>`}
        <div class="hm-mark__answer"><h3>${me?.name ? `${me.name}’s answer` : 'Answer'}</h3><p style="white-space:pre-wrap">${answer.typed_answer || 'No typed answer.'}</p>
        ${(Array.isArray(answer.ink) ? answer.ink : answer.ink?.sections)?.length ? html`<div><h3>Handwritten answer</h3><div data-ink="${index}"></div></div>` : ''}
        ${paper.get(part.id)?.pages?.length ? html`<div data-paper-part="${part.id}">${paperPanel(paper.get(part.id), { title: 'Paper answer', big: true })}</div>` : ''}
        ${answer.mark == null ? '' : html`<p class="small muted">Pupil’s own mark: ${answer.mark} / ${part.maxMarks}</p>`}</div>
        <details><summary>Mark scheme</summary>${question ? markSchemeBody(question) : html`<p>Mark scheme unavailable.</p>`}</details>
        <form class="hm-mark__form" data-review-form="${index}">
          <label class="field hm-mark__mark"><span class="field__label">Your mark</span><span class="hm-mark__of"><input class="input" type="number" name="mark" min="0" max="${part.maxMarks}" step="1" required value="${review?.mark ?? ''}"> / ${part.maxMarks}</span></label>
          <label class="field"><span class="field__label">Feedback for the pupil <span class="muted">(optional)</span></span><textarea class="input" name="feedback" maxlength="1000" rows="2">${review?.feedback || ''}</textarea></label>
          <div class="row"><button class="btn btn--primary" type="submit">Save mark</button><p role="status" class="small" data-status></p></div>
        </form></section>`;
    })}
    <div class="row hm-mark__end">
      ${next ? html`<button class="btn btn--primary" type="button" data-save-next>Save all and go to ${next.name} →</button>` : html`<button class="btn btn--primary" type="button" data-save-next>Save all and finish</button>`}
      <a class="btn" href="${resultsHref}">Back to results</a></div>
  </div>`);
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
  const save = async (form, all = false) => {
    const part = parts[Number(form.dataset.reviewForm)];
    const input = form.elements.mark;
    const mark = Number(input.value);
    const status = $('[data-status]', form);
    // "Save all" leaves answers the pupil already marked alone unless the teacher typed a mark.
    if (all && !input.value && answers.get(part.id)?.mark != null) return true;
    if (!input.value || !Number.isInteger(mark) || mark < 0 || mark > part.maxMarks) { status.textContent = `Enter a whole number from 0 to ${part.maxMarks}.`; input.focus(); return false; }
    const button = form.querySelector('button');
    button.disabled = true; status.textContent = 'Saving…';
    try {
      await api.teacherSaveHomeworkReview(homeworkId, studentId, part.id, mark, form.elements.feedback.value);
      status.textContent = 'Saved. The pupil can see it.';
      const tag = form.closest('[data-review-part]').querySelector('[data-tag]');
      tag.textContent = `Marked ${mark} / ${part.maxMarks}`; tag.className = 'tag hm-mark__tag--done';
      return true;
    } catch (error) { status.textContent = error.message || 'Could not save the mark. Please try again.'; return false; }
    finally { button.disabled = false; }
  };
  const off = on(element, 'submit', '[data-review-form]', (event, form) => { event.preventDefault(); void save(form); });
  const offNext = on(element, 'click', '[data-save-next]', async () => {
    for (const form of element.querySelectorAll('[data-review-form]')) if (!(await save(form, true))) return;
    location.hash = next ? hrefFor(next.student_id) : resultsHref;
  });
  return () => { off(); offView(); offNext(); };
}

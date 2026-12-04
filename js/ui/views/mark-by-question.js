// Mark one question across the whole class: the question and mark scheme stay on screen while the
// teacher works down every pupil's answer to it. Turned on per class in classroom settings
// (mark_by_question). Saves through the same teacher review RPC as the pupil-by-pupil page.
import { $, html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getBundle } from '../../data/content-repository.js';
import { questionBody, markSchemeBody } from '../question-view.js';
import { renderInkPreview } from '../ink-editor.js';
import { teacherPaperAnswers } from '../../data/paper-answers.js?v=paper-answers-1';
import { hydratePaperImages, openPaperViewer, paperPanel } from '../paper-answer.js?v=paper-answers-1';
import { markPicker, bindMarkPickers } from '../mark-picker.js';
import { pageHead } from '../ui.js';
import { aiBlocker, aiCatalogue, reviewAiFeedback, suggestHomeworkMark, teacherAiPanel } from '../../teacher/homework-ai.js?v=ai-feedback-saved-1';
import { savedAiFeedback } from '../ai-feedback.js?v=ai-feedback-saved-1';

const list = (value) => (Array.isArray(value) ? value : []);
const partsOf = (snapshot) => list(snapshot?.groups).flatMap((group) => list(group.parts));
const BLIND_KEY = 'ppp:mark-blind';
const inkOf = (ink) => (Array.isArray(ink) ? { sections: ink } : ink);
const wide = () => matchMedia('(min-width: 901px)').matches;
const hasInk = (ink) => Boolean(inkOf(ink)?.sections?.length);

export const markHref = (homeworkId, number = 1) => `#/teacher/mark/${encodeURIComponent(homeworkId)}/${number}`;

/** Teacher-marked count for each question, from every pupil's review. */
export function markedCounts(parts, submissions) {
  return parts.map((part) => submissions.filter((s) => s.answers.get(part.id)?.review).length);
}

/** Pupils still to mark first, then marked ones; each group in name order. */
export function markingOrder(submissions, partId) {
  const key = (s) => (s.answers.get(partId)?.review ? 1 : 0);
  return [...submissions].sort((a, b) => key(a) - key(b) || a.name.localeCompare(b.name));
}

export async function mount(element, context) {
  context.setTitle('Mark question by question');
  const { homeworkId } = context.params;
  let number = Math.max(1, Number(context.params.question) || 1);
  let result; let klass;
  try {
    result = await api.teacherHomeworkResults({ p_homework_id: homeworkId });
    klass = await api.teacherClass({ class_id: result.class_id });
  } catch (error) { setHtml(element, html`<p role="alert">${error?.message || 'This homework is unavailable.'}</p>`); return; }
  const names = new Map(list(klass.members).map((m) => [m.student_id, m.display_name || 'Pupil']));
  const parts = partsOf(result.snapshot);
  const submitted = list(result.students).filter((row) => row.submitted_at);
  const waiting = list(result.students).length - submitted.length;
  const reviews = await Promise.all(submitted.map((row) => api.teacherReviewHomework(homeworkId, row.student_id).catch(() => null)));
  const submissions = submitted.map((row, i) => ({ student_id: row.student_id, name: names.get(row.student_id) || 'Pupil',
    answers: new Map(list(reviews[i]?.answers).map((a) => [a.question_id, a])) }))
    .sort((a, b) => a.name.localeCompare(b.name));
  submissions.forEach((s, i) => { s.anon = `Answer ${i + 1}`; });
  const paper = new Map();
  try { for (const row of await teacherPaperAnswers(homeworkId)) paper.set(`${row.student_id}|${row.question_id}`, row); } catch { /* other answers still show */ }
  const paperOf = (s, partId) => paper.get(`${s.student_id}|${partId}`) || null;
  let bundle = null;
  try { bundle = await getBundle(result.snapshot.subjectId); } catch { /* Answers still show without the question bank. */ }
  let blind = localStorage.getItem(BLIND_KEY) === '1';
  // "AI marked, you check": suggestions per pupil and question, asked for by the teacher.
  const aiOn = (result.marking || reviews.find(Boolean)?.marking) === 'ai';
  const aiCat = aiOn ? await aiCatalogue() : null;
  const ai = new Map();
  const aiKey = (studentId, partId) => `${studentId}|${partId}`;
  let aiRunning = false;
  let offPickers = () => {};

  const render = () => {
    number = Math.min(Math.max(1, number), parts.length || 1);
    const part = parts[number - 1];
    if (!part) { setHtml(element, html`<p>This homework has no questions.</p>`); return; }
    const question = bundle?.questionsById.get(part.id);
    const counts = markedCounts(parts, submissions);
    const ordered = markingOrder(submissions, part.id);
    const who = (s) => (blind ? s.anon : s.name);
    // Keep feedback the teacher is typing when AI suggestions arrive and the list redraws.
    const typing = new Map([...element.querySelectorAll('[data-mark-form]')].map((form) => [form.dataset.markForm, form.elements.feedback?.value || '']));
    const focused = document.activeElement?.closest?.('[data-mark-form]')?.dataset.markForm;
    const toSuggest = aiOn ? ordered.filter((s) => !s.answers.get(part.id)?.review && !aiBlocker(aiCat, question, s.answers.get(part.id)) && !ai.has(aiKey(s.student_id, part.id))) : [];
    const suggested = aiOn ? ordered.filter((s) => ai.get(aiKey(s.student_id, part.id))?.phase === 'done').length : 0;
    const aiBar = !aiOn ? '' : !aiCoverage(question) ? html`<div class="card hw-ai-bar"><p class="small muted">✦ AI marking is not available for this question. Mark these answers yourself.</p></div>`
      : html`<div class="card hw-ai-bar">
        <div><p class="hw-ai-bar__title"><span class="hw-ai__spark" aria-hidden="true">✦</span> AI marked, you check</p>
        <p class="small muted">${aiRunning ? `Marking… ${suggested} of ${suggested + toSuggest.length} done.` : toSuggest.length ? `AI can suggest a mark and feedback for ${toSuggest.length} typed answer${toSuggest.length === 1 ? '' : 's'}. Pupils see nothing until you save your mark.` : suggested ? `${suggested} suggestion${suggested === 1 ? '' : 's'} ready. Check each one and save your mark.` : 'Every answer here has been marked or needs your own marking.'}</p></div>
        ${toSuggest.length ? html`<button type="button" class="btn btn--primary" data-ai-suggest ${aiRunning ? 'disabled' : ''}>${aiRunning ? 'Marking…' : 'Suggest marks with AI'}</button>` : ''}
      </div>`;
    setHtml(element, html`<div class="stack mbq">
      ${pageHead({ title: `Question ${number} of ${parts.length}`, sub: `${result.title} · mark one question across the class`,
        crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: klass.name, href: `#/teacher/class/${encodeURIComponent(result.class_id)}` }, { label: 'Results', href: `#/teacher/results/${encodeURIComponent(homeworkId)}` }] })}
      <nav class="mbq__steps" aria-label="Questions">${parts.map((p, i) => html`<a class="mbq__step ${i + 1 === number ? 'is-on' : ''} ${counts[i] === submissions.length && submissions.length ? 'is-done' : ''}" href="${markHref(homeworkId, i + 1)}" ${i + 1 === number ? 'aria-current="page"' : ''}>
        <b>Q${i + 1}</b><span>${counts[i]}/${submissions.length} marked</span></a>`)}</nav>
      <div class="mbq__bar">
        <label class="mbq__blind"><span class="switch"><input type="checkbox" role="switch" data-blind ${blind ? 'checked' : ''} /><span aria-hidden="true"></span></span> Hide names while marking</label>
        <span class="small muted">${submissions.length} handed in${waiting ? `, ${waiting} not yet` : ''}. Unmarked answers come first.</span>
      </div>
      ${aiBar}
      <div class="mbq__grid">
        <aside class="card mbq__question">
          <p class="small muted">${part.reference || ''} · ${part.maxMarks} mark${part.maxMarks === 1 ? '' : 's'}</p>
          ${question ? questionBody(question) : html`<p class="muted">Question content is unavailable.</p>`}
          <details class="mbq__scheme" ${wide() ? 'open' : ''}><summary>Mark scheme</summary>${question ? markSchemeBody(question) : html`<p>Mark scheme unavailable.</p>`}</details>
        </aside>
        <section class="stack mbq__answers" aria-label="Pupils' answers">
          ${ordered.length ? ordered.map((s) => {
            const a = s.answers.get(part.id) || {};
            const review = a.review;
            if (review && !s.editing) return html`<article class="card mbq__done" data-pupil="${s.student_id}">
              <span><b>${who(s)}</b> <span class="small muted">· self mark ${a.mark ?? '–'}${review.ai_feedback ? ' · AI feedback shared' : ''}</span></span>
              <span class="mbq__score">${review.mark} / ${part.maxMarks}</span>
              <button class="btn btn--sm" type="button" data-edit="${s.student_id}">Change</button></article>`;
            const aiState = ai.get(aiKey(s.student_id, part.id));
            const aiMark = aiState?.phase === 'done' ? aiState.suggestion.marks : a.ai_mark;
            return html`<article class="card stack mbq__answer" data-pupil="${s.student_id}">
              <header class="mbq__who"><h2>${who(s)}</h2><span class="small muted">${aiMark != null ? `AI mark: ${aiMark} / ${part.maxMarks}, check it` : a.mark == null ? 'Not self-marked' : `Self mark: ${a.mark} / ${part.maxMarks}`}</span></header>
              ${a.typed_answer ? html`<p class="mbq__typed">${a.typed_answer}</p>` : hasInk(a.ink) || paperOf(s, part.id) ? '' : html`<p class="muted">No answer written.</p>`}
              ${hasInk(a.ink) ? html`<div data-ink="${s.student_id}"></div>` : ''}
              ${paperOf(s, part.id) ? html`<div data-paper-student="${s.student_id}">${paperPanel(paperOf(s, part.id), { title: 'Paper answer', big: true })}</div>` : ''}
              ${aiOn ? (aiState ? teacherAiPanel(aiState, { id: s.student_id }) : aiCoverage(question) && aiBlocker(aiCat, question, a) ? html`<p class="small muted hw-ai__note">✦ ${aiBlocker(aiCat, question, a)}</p>` : review?.ai_feedback ? savedAiFeedback(review.ai_feedback, { label: 'AI feedback shared with the pupil' }) : '') : ''}
              <form class="stack" data-mark-form="${s.student_id}">
                ${markPicker({ id: s.student_id, max: part.maxMarks, value: review?.mark ?? aiMark ?? '', attr: 'teacher-mark', label: `Your mark out of ${part.maxMarks}` })}
                <label class="field"><span class="field__label">Short feedback (optional)</span><textarea class="input" name="feedback" maxlength="1000" rows="2">${review?.feedback || ''}</textarea></label>
                <div class="row"><button class="btn btn--primary" type="submit">Save and go to the next answer</button><p role="status" class="small" data-status></p></div>
              </form></article>`;
          }) : html`<p class="card">No pupil has handed this homework in yet.</p>`}
          <div class="row mbq__nav">
            ${number > 1 ? html`<a class="btn" href="${markHref(homeworkId, number - 1)}">Previous question</a>` : ''}
            ${number < parts.length ? html`<a class="btn btn--primary" href="${markHref(homeworkId, number + 1)}">Next question</a>` : html`<a class="btn btn--primary" href="#/teacher/results/${encodeURIComponent(homeworkId)}">Back to results</a>`}
          </div>
        </section>
      </div></div>`);
    for (const [id, text] of typing) {
      const box = element.querySelector(`[data-mark-form="${CSS.escape(id)}"] textarea[name="feedback"]`);
      if (box && text && !box.value) box.value = text;
      if (box && id === focused) box.focus({ preventScroll: true });
    }
    for (const node of element.querySelectorAll('[data-ink]')) {
      const s = submissions.find((x) => x.student_id === node.dataset.ink);
      try { renderInkPreview(node, inkOf(s.answers.get(part.id).ink)); } catch { node.textContent = 'Handwriting could not be displayed.'; }
    }
    hydratePaperImages(element);
    offPickers(); offPickers = bindMarkPickers(element);
  };

  function aiCoverage(question) { return Boolean(aiCat && question && aiBlocker(aiCat, question, { typed_answer: 'x' }) === ''); }
  async function suggestAll() {
    const part = parts[number - 1];
    const question = bundle?.questionsById.get(part.id);
    if (aiRunning || !question) return;
    const queue = markingOrder(submissions, part.id).filter((s) => !s.answers.get(part.id)?.review && !aiBlocker(aiCat, question, s.answers.get(part.id)) && !ai.has(aiKey(s.student_id, part.id)));
    aiRunning = true;
    queue.forEach((s) => ai.set(aiKey(s.student_id, part.id), { phase: 'pending' }));
    render();
    // A few at a time: quicker than one by one, without flooding the marking service.
    const worker = async () => {
      for (let s = queue.shift(); s; s = queue.shift()) {
        const key = aiKey(s.student_id, part.id);
        try {
          const suggestion = await suggestHomeworkMark({ homeworkId, studentId: s.student_id, question, answerText: s.answers.get(part.id)?.typed_answer });
          ai.set(key, { phase: 'done', suggestion, share: true });
        } catch (error) { ai.set(key, { phase: 'error', message: error?.message || 'Could not create a suggestion. Mark it yourself.' }); }
        if (parts[number - 1] === part) render();
      }
    };
    await Promise.all([worker(), worker(), worker()]);
    aiRunning = false;
    if (parts[number - 1] === part) render();
  }

  render();
  const offs = [
    on(element, 'click', '[data-ai-suggest]', () => { void suggestAll(); }),
    on(element, 'change', '[data-ai-share]', (event, input) => {
      const state = ai.get(aiKey(input.dataset.aiShare, parts[number - 1].id));
      if (state) state.share = input.checked;
    }),
    on(element, 'change', '[data-blind]', (event, input) => { blind = input.checked; localStorage.setItem(BLIND_KEY, blind ? '1' : '0'); render(); }),
    on(element, 'click', '[data-paper-view]', (event, button) => {
      const s = submissions.find((x) => x.student_id === button.closest('[data-paper-student]')?.dataset.paperStudent);
      const record = s && paperOf(s, parts[number - 1].id);
      if (record) void openPaperViewer(record, { start: Number(button.dataset.paperView) || 0, title: blind ? s.anon : `${s.name}: paper answer` });
    }),
    on(element, 'click', '[data-edit]', (event, button) => { submissions.find((s) => s.student_id === button.dataset.edit).editing = true; render(); }),
    on(element, 'submit', '[data-mark-form]', async (event, form) => {
      event.preventDefault();
      const part = parts[number - 1];
      const s = submissions.find((x) => x.student_id === form.dataset.markForm);
      const value = $('[data-teacher-mark]', form).value;
      const mark = Number(value);
      const status = $('[data-status]', form);
      if (value === '' || !Number.isInteger(mark) || mark < 0 || mark > part.maxMarks) { status.textContent = `Choose a mark from 0 to ${part.maxMarks}.`; return; }
      const button = form.querySelector('button[type=submit]');
      button.disabled = true; status.textContent = 'Saving…';
      try {
        const feedback = form.elements.feedback.value;
        const aiState = ai.get(aiKey(s.student_id, part.id));
        const answer = s.answers.get(part.id) || { question_id: part.id };
        const aiFeedback = aiState?.phase === 'done' ? (aiState.share === false ? null : reviewAiFeedback(aiState.suggestion, part.maxMarks))
          : answer.review?.ai_feedback || null;
        await api.teacherSaveHomeworkReview(homeworkId, s.student_id, part.id, mark, feedback, aiFeedback);
        s.answers.set(part.id, { ...answer, review: { mark, feedback, max_marks: part.maxMarks, ai_feedback: aiFeedback } });
        s.editing = false;
        render();
        element.querySelector('.mbq__answer')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      } catch (error) { status.textContent = error?.message || 'Could not save the mark. Please try again.'; button.disabled = false; }
    }),
  ];
  return () => { offPickers(); offs.forEach((off) => off()); };
}

// Teacher homework and the separate pupil runner. Homework is always self-marked.
import { html, setHtml, on } from '../../core/dom.js';
import * as api from '../../data/api.js';
import * as accountDrafts from '../../data/account-drafts.js';
import { getSubjects, getBundle, specIndex } from '../../data/content-repository.js';
import { createTestSnapshot, resolveTestSnapshot } from '../../engine/test-snapshot.js';
import { homeworkElapsedSeconds, homeworkStatus } from '../../engine/homework-status.js';
import { buildTest } from '../../engine/test-builder.js';
import { collapseLinked } from '../../engine/linked-parts.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../engine/paper-choice.js';
import { officialResourceUrl } from '../../engine/question-resources.js';
import { questionBody, markSchemeBody } from '../question-view.js';
import { createInkEditor } from '../ink-editor.js';
import { toast } from '../ui.js';
import { mountChaseList } from '../chase-list.js?v=bell-1';

const href = (path) => `#${path}`;
const errorText = (error) => error?.message || 'Please try again.';
const dateText = (date) => date ? new Date(date).toLocaleString() : 'No due date';
const partsOf = (snapshot) => (snapshot?.groups || []).flatMap(group => group.parts || []);
const listOf = (value) => Array.isArray(value) ? value : [];

/** Freeze the exact selected IDs and their reporting labels at assignment time. */
export function homeworkSnapshot(bundle, ids, title) {
  const snapshot = createTestSnapshot({ bundle, ids, title });
  // createTestSnapshot freezes its result: produce a new JSON value for reporting metadata.
  return { ...snapshot, groups: snapshot.groups.map(group => ({ ...group, parts: group.parts.map(part => {
    const q = bundle.questionsById.get(part.id);
    const specPoints = (q?.primary_spec_points || []).map(id => ({ id, label: specIndex.label(id) }));
    const topics = [...new Map((q?.primary_spec_points || []).map(id => specIndex.topicOf(id)).filter(Boolean).map(topic => [topic.id, { id: topic.id, label: topic.title }])).values()];
    return { ...part, topics, specPoints };
  }) })) };
}

export async function mountTeacherHomework(element, context) {
  context.setTitle('Set homework');
  let klass, subjects, bundle = null, snapshot = null;
  try {
    [klass, subjects] = await Promise.all([api.teacherClass({ class_id: context.params.classId }), getSubjects()]);
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); return; }
  const members = listOf(klass?.members), groups = listOf(klass?.groups);
  setHtml(element, html`<main class="stack"><a href="${href(`/teacher/class/${encodeURIComponent(context.params.classId)}`)}">Back to class</a><h1>Set homework</h1><p>Everyone assigned this homework receives the same questions. Marks are self-marked.</p>
    <form data-compose class="card stack">
      <label class="field"><span class="field__label">Title</span><input class="input" name="title" required maxlength="120"></label>
      <label class="field"><span class="field__label">Subject</span><select class="select" name="subject" required><option value="">Choose a subject</option>${subjects.map(s => html`<option value="${s.subject_id}">${s.level} ${s.subject}</option>`)}</select></label>
      <label class="field"><span class="field__label">Homework type</span><select class="select" name="kind"><option value="paper">Past paper</option><option value="test">Built test</option></select></label>
      <div data-selection></div>
      <label class="field"><span class="field__label">Assign to</span><select class="select" name="target"><option value="class:">Whole class</option>${groups.map(g => html`<option value="group:${g.group_id || g.id}">Group: ${g.name || g.title}</option>`)}${members.map(m => html`<option value="student:${m.student_id || m.user_id || m.id}">Pupil: ${m.display_name || m.name || m.email || 'Pupil'}</option>`)}</select></label>
      <label class="field"><span class="field__label">Due date and time</span><input class="input" type="datetime-local" name="due" required></label>
      <button class="btn btn--primary" type="submit">Set homework</button><p data-message role="status"></p>
    </form></main>`);
  const form = element.querySelector('form');
  const selection = element.querySelector('[data-selection]');
  function drawSelection() {
    snapshot = null;
    if (!bundle) { setHtml(selection, html`<p>Choose a subject to select questions.</p>`); return; }
    if (form.elements.kind.value === 'paper') {
      const papers = bundle.papers.filter(p => p.question_ids?.length && (paperChoiceGroups(p).length || (!p.choice_rule && paperSessionQuestionIds(p, p.question_ids, bundle.questionsById).length)));
      setHtml(selection, html`<label class="field"><span class="field__label">Paper</span><select class="select" name="paper" required><option value="">Choose a paper</option>${papers.map(p => html`<option value="${p.paper_id}">${p.title || p.paper_code || p.paper_id}</option>`)}</select></label><p class="small muted">Choose any optional sections after selecting the paper. Incomplete papers cannot be set.</p><div data-paper-choices></div>`);
    } else {
      const saved = api.getProgress().custom_tests.filter(test => !test.export_deleted && (test.snapshot?.subjectId === bundle.subject.subject_id && !test.snapshot.choices?.length || test.subject_id === bundle.subject.subject_id && test.question_ids?.length));
      setHtml(selection, html`${saved.length ? html`<label class="field"><span class="field__label">Saved built test</span><select class="select" name="savedTest"><option value="">Build a new test</option>${saved.map(test => html`<option value="${test.paper_id}">${test.snapshot?.title || test.title}</option>`)}</select></label>` : ''}<label class="field"><span class="field__label">Test length in minutes</span><input class="input" name="minutes" type="number" min="5" max="180" value="30" required></label><button type="button" class="btn" data-build>Build test</button><div data-built>Build a test to preview its fixed question selection.</div>`);
    }
  }
  on(form, 'change', '[name=subject]', async () => {
    bundle = null; drawSelection();
    const id = form.elements.subject.value;
    if (!id) return;
    try { const loaded = await getBundle(id); if (form.elements.subject.value === id) { bundle = loaded; drawSelection(); } }
    catch (e) { element.querySelector('[data-message]').textContent = errorText(e); }
  });
  on(form, 'change', '[name=kind]', drawSelection);
  on(form, 'change', '[name=paper]', (_event, input) => {
    const paper = bundle.papersById.get(input.value), groups = paper ? paperChoiceGroups(paper) : [];
    setHtml(selection.querySelector('[data-paper-choices]'), html`${officialResourceUrl(paper?.full_paper_pdf_url) ? html`<a href="${officialResourceUrl(paper.full_paper_pdf_url)}" target="_blank" rel="noopener">Open the original paper</a>` : ''}${paper?.choice_note ? html`<p>${paper.choice_note}</p>` : ''}${groups.map((group, index) => html`<fieldset class="stack"><legend>Choice ${index + 1}: choose ${group.count}</legend>${group.options.map((ids, optionIndex) => {
      const questions = ids.map(id => bundle.questionsById.get(id)).filter(Boolean);
      const label = questions.map(q => `Question ${q.question_number}${q.part_label || ''}${q.work?.title ? `, ${q.work.title} (${q.work.type})` : ''}`).join(', ') || `Option ${optionIndex + 1}`;
      return html`<label class="check"><input type="${group.count === 1 ? 'radio' : 'checkbox'}" name="choice-${index}" value="${optionIndex}"><span>${label}</span></label>`;
    })}</fieldset>`)}`);
  });

  on(form, 'click', '[data-build]', () => {
    try {
      const minutes = Number(form.elements.minutes.value);
      if (!Number.isFinite(minutes) || minutes < 5 || minutes > 180) throw new Error('Choose a test length from 5 to 180 minutes.');
      const result = buildTest(collapseLinked(bundle.questions, bundle.questionsById), { minutes, seed: Math.floor(Math.random() * 0xffffffff), preferUnseen: false });
      snapshot = homeworkSnapshot(bundle, result.question_ids, form.elements.title.value || 'Built test');
      setHtml(element.querySelector('[data-built]'), html`${partsOf(snapshot).length} question parts, ${snapshot.totalMarks} marks. Every pupil receives this selection.<ul>${partsOf(snapshot).map(part => html`<li>${part.reference} (${part.maxMarks} marks)</li>`)}</ul>`);
    } catch (e) { element.querySelector('[data-built]').textContent = errorText(e); }
  });
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = form.querySelector('[type=submit]');
    const message = element.querySelector('[data-message]');
    try {
      if (!bundle) throw new Error('Choose a subject first.');
      const title = form.elements.title.value.trim();
      if (!title) throw new Error('Enter a title.');
      if (form.elements.kind.value === 'paper') {
        const paper = bundle.papersById.get(form.elements.paper.value);
        if (!paper?.question_ids?.length) throw new Error('Choose a paper with questions.');
        const groups = paperChoiceGroups(paper);
        const selected = groups.map((group, index) => [...form.querySelectorAll(`[name=choice-${index}]:checked`)].map(input => Number(input.value)));
        const ids = paperQuestionSelection(paper, groups, selected, bundle.questionsById);
        if (!ids || !paperSessionQuestionIds(paper, ids, bundle.questionsById).length) throw new Error('Choose the required options. The selected paper must have all required questions and resources available.');
        snapshot = homeworkSnapshot(bundle, ids, title);
        if (partsOf(snapshot).some(part => !ids.includes(part.id))) throw new Error('The selected options need additional linked questions. Please choose another paper.');
      }
      if (form.elements.kind.value === 'test' && form.elements.savedTest?.value) {
        const saved = api.getCustomTest(form.elements.savedTest.value);
        if (!saved || saved.snapshot?.choices?.length) throw new Error('This saved test has changed or contains unsupported choices.');
        let ids = saved.question_ids;
        if (saved.snapshot) {
          const resolvedSaved = resolveTestSnapshot(saved.snapshot, bundle);
          if (partsOf(saved.snapshot).some(part => !resolvedSaved.has(part.id))) throw new Error('This saved test has changed or contains unavailable questions.');
          ids = partsOf(saved.snapshot).map(part => resolvedSaved.get(part.id).question.question_id);
        }
        if (!ids?.length || ids.some(id => !bundle.questionsById.has(id))) throw new Error('Some saved questions are unavailable.');
        snapshot = homeworkSnapshot(bundle, ids, title);
      }
      if (!snapshot) throw new Error('Build the test first or choose a saved test.');
      const [targetKind, targetId] = form.elements.target.value.split(':');
      const due = new Date(form.elements.due.value);
      if (!Number.isFinite(due.valueOf())) throw new Error('Choose a due date.');
      button.disabled = true;
      await api.teacherCreateHomework({ p_class_id: context.params.classId, p_title: title, p_kind: form.elements.kind.value, p_due_at: due.toISOString(), p_snapshot: { ...snapshot, title }, p_target_kind: targetKind, p_target_id: targetId || null });
      message.textContent = 'Homework set.';
      context.navigate(`/teacher/class/${encodeURIComponent(context.params.classId)}`);
    } catch (e) { message.textContent = errorText(e); button.disabled = false; }
  });
}

export async function mountStudentHomework(element, context) {
  context.setTitle('Homework');
  try {
    const rows = listOf(await api.studentListHomework());
    setHtml(element, html`<main class="stack"><a href="#/classes">Back to classes</a><h1>Homework</h1>${rows.length ? html`<div class="stack">${rows.map(row => html`<article class="card"><h2>${row.title}</h2><p>Due ${dateText(row.due_at)}</p><p>${homeworkStatus(row)}</p><a class="btn" href="${href(`${row.kind === 'topic' || row.kind === 'mistakes' ? '/homework/personalised/' : '/homework/'}${encodeURIComponent(row.homework_id)}`)}">${row.submitted_at ? 'View homework' : 'Open homework'}</a></article>`)}</div>` : html`<p>No homework assigned yet.</p>`}</main>`);
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); }
}

export async function mountHomeworkSession(element, context) {
  context.setTitle('Homework');
  const adapter = context.homeworkAdapter || { start: api.studentStartHomework, reveal: api.studentRevealHomeworkAnswer, submit: api.studentSubmitHomework };
  let state, bundle;
  try {
    state = await adapter.start({ p_homework_id: context.params.homeworkId });
    bundle = await getBundle(state.snapshot.subjectId);
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); return; }
  const parts = partsOf(state.snapshot);
  const resolved = resolveTestSnapshot(state.snapshot, bundle);
  if (!parts.length || parts.some(p => !resolved.has(p.id))) {
    setHtml(element, html`<p role="alert">Some homework questions have changed or are unavailable. Please ask your teacher for help.</p>`); return;
  }
  const answers = new Map(listOf(state.answers).map(a => [a.question_id, a]));
  let feedback = new Map();
  if (state.submitted_at && adapter.reviews) {
    try { feedback = new Map(listOf(await adapter.reviews({ p_homework_id: state.homework_id })).map(r => [r.question_id, r])); } catch { /* Homework remains accessible if feedback is unavailable. */ }
  }
  const owner = api.cloudAccountId();
  const storageId = `${context.homeworkAdapter?.draftPrefix || 'fixed'}:${state.homework_id}`;
  let savedDrafts = {};
  try { savedDrafts = await api.homeworkDraftLoad(storageId) || {}; } catch { /* Draft saving errors are reported when an edit is made. */ }
  // The account copy wins when another device saved more recently.
  const accountKey = `homework:${storageId}`;
  let pickedUpAt = null;
  try {
    const remote = (await accountDrafts.load(accountKey))[accountKey];
    if (remote?.payload && remote.savedAt > (savedDrafts.__saved_at || '')) {
      const differs = JSON.stringify({ ...remote.payload, __saved_at: 0 }) !== JSON.stringify({ ...savedDrafts, __saved_at: 0 });
      savedDrafts = remote.payload;
      if (differs) pickedUpAt = remote.savedAt;
    }
  } catch { /* the device copy is still used */ }
  const drafts = new Map(Object.entries(savedDrafts).filter(([id]) => parts.some(part => part.id === id)).map(([id, draft]) => [id, answers.has(id) ? { mark: draft?.mark } : draft])), editors = new Map();
  let busy = false, disposed = false, draftTimer = null, draftWrites = Promise.resolve(), lastTyped = null, draftStatus = { state: 'idle' };
  const draftStatusText = id => id === lastTyped ? accountDrafts.statusText(draftStatus) : '';
  function refreshDraftStatus() {
    for (const line of element.querySelectorAll('[data-draft-status]')) {
      const text = draftStatusText(line.dataset.draftStatus);
      line.textContent = text; line.hidden = !text;
      line.classList.toggle('draft-status--local', ['offline', 'error'].includes(draftStatus.state));
    }
  }
  const stopDraftStatus = accountDrafts.onStatus(next => { draftStatus = next; if (!disposed) refreshDraftStatus(); });
  function queueDraftSave() {
    clearTimeout(draftTimer);
    draftTimer = setTimeout(() => { void flushDrafts(); }, 350);
  }
  function flushDrafts() {
    clearTimeout(draftTimer);
    const savedAt = new Date().toISOString();
    const snapshot = { ...Object.fromEntries(drafts), __saved_at: savedAt };
    draftWrites = draftWrites.catch(() => {}).then(async () => {
      if (api.cloudAccountId() !== owner) throw new Error('Account changed; the draft was not saved.');
      await api.homeworkDraftSave(storageId, snapshot);
      if (!state.submitted_at) accountDrafts.save(accountKey, snapshot, savedAt);
    });
    draftWrites.catch(() => { const status = element.querySelector('[data-status]'); if (status && !disposed) status.textContent = 'Could not save this draft on this device. Keep this page open and try again.'; });
    return draftWrites;
  }
  function disposeEditors() { for (const editor of editors.values()) editor.destroy(); editors.clear(); }
  function draw() {
    disposeEditors();
    setHtml(element, html`<main class="stack"><a href="#/homework">Back to homework</a><h1>${state.title}</h1><p>Due ${dateText(state.due_at)}. This homework is self-marked.</p>
      <p>Opening a mark scheme saves and locks your typed and handwritten answer. Until then, unfinished answers are saved to your account, so you can carry on from any device.</p>
      ${pickedUpAt && !state.submitted_at ? html`<p class="draft-status">Carried on from another device · saved ${new Date(pickedUpAt).toLocaleString('en-GB', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}</p>` : ''}
      ${parts.map((part, i) => {
        const q = resolved.get(part.id).question, answer = answers.get(part.id), draft = drafts.get(part.id) || {};
        return html`<article class="card stack" style="min-width:0;overflow-wrap:anywhere" data-part="${part.id}"><h2>Question ${i + 1} <span class="small">${part.maxMarks} marks</span></h2>${questionBody(q)}
          <label class="field"><span class="field__label">Your answer</span><textarea class="textarea" rows="5" data-answer="${part.id}" ${answer ? 'readonly' : ''}>${answer?.typed_answer ?? draft.text ?? ''}</textarea></label>${answer ? '' : html`<p class="draft-status small" data-draft-status="${part.id}" aria-live="polite" hidden></p>`}
          <details><summary>Handwritten answer${answer?.ink || draft.ink ? ' (saved)' : ''}</summary><div data-ink="${part.id}"></div></details>
          ${answer ? html`<p class="small">Answer locked when the mark scheme was opened.</p><h3>Mark scheme</h3>${markSchemeBody(q, { wholeQuestion: false })}${feedback.has(part.id) ? html`<p><b>Teacher mark: ${feedback.get(part.id).mark} / ${part.maxMarks}</b></p><p>${feedback.get(part.id).feedback}</p>` : ''}<label class="field"><span class="field__label">Your self-mark out of ${part.maxMarks}</span><input class="input" type="number" min="0" max="${part.maxMarks}" step="1" data-mark="${part.id}" value="${answer.mark ?? draft.mark ?? ''}" ${state.submitted_at ? 'disabled' : ''}></label>` : html`<button type="button" class="btn" data-reveal="${part.id}">Save answer and open mark scheme</button>`}
        </article>`;
      })}
      ${state.submitted_at ? html`<p>Submitted ${dateText(state.submitted_at)}</p>` : html`<button type="button" class="btn btn--primary" data-submit>Submit homework</button>`}<p role="status" data-status></p></main>`);
    for (const details of element.querySelectorAll('details')) {
      if (details.open && details.querySelector('[data-ink]')) mountEditor(details);
    }
  }
  function mountEditor(details) {
    const target = details.querySelector('[data-ink]');
    if (!target || !details.open || editors.has(target.dataset.ink)) return;
    const id = target.dataset.ink, answer = answers.get(id), draft = drafts.get(id) || {};
    const editor = createInkEditor(target, { value: answer?.ink ?? draft.ink, readOnly: Boolean(answer), controlsBelow: true,
      onChange: value => { const previous = drafts.get(id) || {}; drafts.set(id, { ...previous, ink: value }); lastTyped = id; queueDraftSave(); } });
    editors.set(id, editor);
  }
  element.addEventListener('toggle', event => {
    if (event.target.matches?.('details') && !busy) mountEditor(event.target);
  }, true);
  draw();
  on(element, 'input', '[data-answer]', (_event, input) => {
    if (answers.has(input.dataset.answer) || busy) return;
    const draft = drafts.get(input.dataset.answer) || {};
    drafts.set(input.dataset.answer, { ...draft, text: input.value }); lastTyped = input.dataset.answer; queueDraftSave();
  });
  on(element, 'input', '[data-mark]', (_event, input) => {
    const draft = drafts.get(input.dataset.mark) || {};
    drafts.set(input.dataset.mark, { ...draft, mark: input.value }); queueDraftSave();
  });
  on(element, 'click', '[data-reveal]', async (_event, button) => {
    if (busy) return;
    const id = button.dataset.reveal;
    editors.get(id)?.finishStroke();
    const draft = drafts.get(id) || {};
    // Freeze the entire page while the server commits the answer. On failure, no scheme is rendered.
    busy = true; disposeEditors(); element.querySelectorAll('button, textarea, input').forEach(el => { el.disabled = true; });
    try {
      const answer = await adapter.reveal({ p_homework_id: state.homework_id, p_question_id: id, p_typed_answer: draft.text || '', p_ink: draft.ink || null });
      if (!answer?.opened_at || answer.question_id !== id) throw new Error('The saved answer could not be confirmed. Try again.');
      answers.set(id, answer); drafts.delete(id); void flushDrafts();
      if (!disposed) draw();
    } catch (e) { if (!disposed) { draw(); element.querySelector('[data-status]').textContent = errorText(e); } }
    finally { busy = false; }
  });
  on(element, 'click', '[data-submit]', async () => {
    if (busy) return;
    const marks = {};
    for (const part of parts) {
      const answer = answers.get(part.id), raw = drafts.get(part.id)?.mark ?? answer?.mark;
      if (!answer || raw === '' || raw == null || !Number.isInteger(Number(raw)) || Number(raw) < 0 || Number(raw) > part.maxMarks) {
        element.querySelector('[data-status]').textContent = 'Open each mark scheme and enter a self-mark for every part before submitting.'; return;
      }
      marks[part.id] = Number(raw);
    }
    busy = true; element.querySelector('[data-submit]').disabled = true;
    try {
      const result = await adapter.submit({ p_homework_id: state.homework_id, p_marks: marks });
      state.submitted_at = result.submitted_at;
      clearTimeout(draftTimer);
      await draftWrites.catch(() => {});
      if (api.cloudAccountId() === owner) await api.homeworkDraftClear(storageId).catch(() => {});
      accountDrafts.remove([accountKey]);
      for (const answer of listOf(result.answers)) answers.set(answer.question_id, { ...answers.get(answer.question_id), ...answer });
      if (!disposed) { draw(); toast('Homework submitted.'); }
    } catch (e) { if (!disposed) { element.querySelector('[data-status]').textContent = errorText(e); element.querySelector('[data-submit]').disabled = false; } }
    finally { busy = false; }
  });
  return () => { disposeEditors(); stopDraftStatus(); if (!state.submitted_at) void flushDrafts().then(() => accountDrafts.flush()).catch(() => {}); disposed = true; };
}

export async function mountHomeworkResults(element, context) {
  context.setTitle('Homework results');
  try {
    const result = await (context.homeworkAdapter?.results || api.teacherHomeworkResults)({ p_homework_id: context.params.homeworkId });
    const klass = await api.teacherClass({ class_id: result.class_id });
    const names = new Map(listOf(klass.members).map(member => [member.student_id, member.display_name]));
    const rows = listOf(result.students).map(row => ({
      ...row, elapsed_seconds: row.elapsed_seconds ?? homeworkElapsedSeconds(row),
    }));
    const partLabel = (row, id) => partsOf(row.snapshot || result.snapshot).find(part => part.id === id)?.reference || id;
    const lost = new Map();
    for (const row of rows.filter(row => row.submitted_at)) for (const answer of listOf(row.answers)) {
      for (const item of [...listOf(answer.topics).map(t => ({ ...t, kind: 'Topic' })), ...listOf(answer.spec_points).map(t => ({ ...t, kind: 'Specification point' }))]) {
        const key = `${item.kind}:${item.id}`;
        const entry = lost.get(key) || { ...item, marks: 0, teacher: 0, self: 0 };
        const amount = Number(answer.lost_marks) || 0;
        entry.marks += amount; entry[answer.source === 'teacher_marked' ? 'teacher' : 'self'] += amount; lost.set(key, entry);
      }
    }
    const losses = [...lost.values()].filter(item => item.marks > 0).sort((a, b) => b.marks - a.marks);
    setHtml(element, html`<main class="stack"><h1>${result.title}</h1><p>Due ${dateText(result.due_at)}. ${context.homeworkAdapter?.effectiveScores ? 'Scores show teacher marks where reviewed and self marks otherwise.' : 'Scores are self-marked by pupils.'}</p>
      <h2>Lost marks across submitted work</h2>${losses.length ? html`<ul>${losses.map(item => html`<li>${item.kind}: ${item.label || item.id}, ${item.marks} lost marks${context.homeworkAdapter?.effectiveScores ? ` (${item.teacher} teacher marked, ${item.self} self-marked)` : ''}</li>`)}</ul>` : html`<p>No lost marks to report yet.</p>`}
      <div data-chase></div>
      <h2>Pupils</h2>${rows.length ? rows.map(row => html`<article class="card"><h3>${names.get(row.student_id) || 'Pupil'}</h3><p>${homeworkStatus({ ...row, due_at: result.due_at })}${row.submitted_at ? ` ${dateText(row.submitted_at)}` : ''}</p>${row.submitted_at ? html`${row.elapsed_seconds != null ? html`<p>Elapsed time: ${Math.floor(row.elapsed_seconds / 60)} min ${Math.floor(row.elapsed_seconds % 60)} sec, including breaks.</p>` : ''}<p>${context.homeworkAdapter?.effectiveScores ? (listOf(row.answers).every(a => a.source === 'teacher_marked') ? 'Teacher marked total' : listOf(row.answers).every(a => a.source !== 'teacher_marked') ? 'Self-marked total' : 'Total (teacher and self marks)') : 'Self-marked'}: ${listOf(row.answers).reduce((sum, a) => sum + (Number(a.mark) || 0), 0)} / ${listOf(row.answers).reduce((sum, a) => sum + (Number(a.max_marks) || 0), 0)}</p><ul>${listOf(row.answers).map(a => html`<li>${partLabel(row, a.question_id)}: ${context.homeworkAdapter?.effectiveScores && a.source === 'teacher_marked' ? 'Teacher marked' : 'Self-marked'} ${a.mark} / ${a.max_marks}, ${a.lost_marks} lost</li>`)}</ul>${context.homeworkAdapter?.reviewHref ? html`<a class="btn" href="${context.homeworkAdapter.reviewHref(row, result)}">Review answers</a>` : ''}` : ''}</article>`) : html`<p>No pupils assigned.</p>`}</main>`);
    void mountChaseList(element.querySelector('[data-chase]'), { homeworkId: result.homework_id || context.params.homeworkId,
      personalised: String(context.path || '').startsWith('/teacher/personalised/'), names, dueAt: result.due_at });
  } catch (e) { setHtml(element, html`<p role="alert">${errorText(e)}</p>`); }
}

// Set homework from content a teacher already chose in Practice or Past papers. The
// "What should they do?" step is done, so the page asks which class, then Who and when.
import { html, setHtml, on } from '../../core/dom.js';
import { fmtMinutes, plural } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { getSubjects, getBundle } from '../../data/content-repository.js';
import { canAssignPaper, paperSittingOptions, paperQuestionSelection, paperSessionQuestionIds } from '../../engine/paper-choice.js';
import { expandLinkedIds } from '../../engine/linked-parts.js';
import { questionRef } from '../question-view.js';
import { emptyState, pageHead, toast } from '../ui.js';
import { homeworkDetails, wireHomeworkDetails, readHomeworkDetails, createFixedHomework, classUrl, homeworkSnapshot } from '../homework-setup.js?v=homework-manage-1';
import { readDraft, clearDraft } from '../teacher-homework-draft.js';

const errorText = error => error?.message || 'Please try again.';
const KIND_LABEL = { paper: 'Past paper', test: 'Built test', questions: 'Picked questions' };

export async function mount(element, context) {
  context.setTitle('Set homework');
  const draft = readDraft();
  const crumbs = [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'Set homework' }];
  if (!draft?.subjectId || !['paper', 'test', 'questions'].includes(draft.kind)) {
    setHtml(element, html`${pageHead({ title: 'Set homework', crumbs })}${emptyState({ iconName: 'file', title: 'Nothing chosen yet',
      text: 'Tick questions in Practice, build a test, or open a past paper, then press Set as homework.',
      action: html`<a class="btn btn--primary" href="#/practice">Go to Practice</a> <a class="btn" href="#/papers">Past papers</a>` })}`);
    return;
  }

  let bundle, subjects, classes;
  try { [bundle, subjects, classes] = await Promise.all([getBundle(draft.subjectId), getSubjects(), api.teacherClasses()]); }
  catch (error) { setHtml(element, html`<p role="alert">${errorText(error)}</p>`); return; }
  const subject = bundle.subject;
  const subjectName = id => { const s = subjects.find(x => x.subject_id === id); return s ? `${s.level} ${s.subject}` : 'another subject'; };
  const live = (classes || []).filter(c => !c.archived);
  const fits = c => !c.subject_id || c.subject_id === draft.subjectId;
  const matching = live.filter(fits), others = live.filter(c => !fits(c));

  const paper = draft.kind === 'paper' ? bundle.papersById.get(draft.paperId) : null;
  const groups = paper ? paperSittingOptions(paper, bundle.questionsById).groups : [];
  const fixedIds = draft.kind === 'paper' ? (paper?.question_ids || []) : expandLinkedIds(draft.questionIds || [], bundle.questionsById);
  const questions = fixedIds.map(id => bundle.questionsById.get(id)).filter(Boolean);
  const marks = paper?.total_marks || questions.reduce((total, q) => total + (Number(q.marks) || 0), 0);
  const minutes = paper?.duration_minutes || draft.minutes || null;
  if (!questions.length || (draft.kind === 'paper' && !canAssignPaper(paper, bundle.questionsById))) {
    setHtml(element, html`${pageHead({ title: 'Set homework', crumbs })}${emptyState({ iconName: 'file', title: 'These questions are no longer available', text: 'Go back and choose again.', action: draft.back ? html`<a class="btn btn--primary" href="${draft.back.href}">${draft.back.label}</a>` : '' })}`);
    return;
  }

  let classId = matching.length === 1 ? matching[0].id : null;
  let klass = null, disposeDetails = () => {}, busy = false, showOthers = false;

  const chosenCard = () => html`<section class="stack"><h2 class="hw-step hw-step--done"><span aria-hidden="true">✓</span> What they’ll do</h2>
    <div class="card ruled hw-chosen">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="hw-chosen__head">
        <div><p class="hw-chosen__kind">${KIND_LABEL[draft.kind]} · ${subject.level} ${subject.subject}</p>
          <h3 class="hw-chosen__title">${paper ? paper.title : draft.title}</h3>
          <p class="small hw-chosen__facts">${paper ? '' : html`${plural(questions.length, 'question')} · `}${marks} marks${minutes ? ` · ${fmtMinutes(minutes)}` : ''}</p></div>
        ${draft.back ? html`<a class="btn btn--sm btn--ghost" href="${draft.back.href}">Change</a>` : ''}
      </div>
      ${groups.length ? html`<div class="stack" data-choices>${paper.choice_note ? html`<p class="small">${paper.choice_note}</p>` : ''}${groups.map((group, index) => html`<fieldset class="stack"><legend>Choice ${index + 1}: choose ${group.count}</legend>${group.options.map((ids, optionIndex) => {
        if (!group.available.has(optionIndex)) return '';
        const label = ids.map(id => bundle.questionsById.get(id)).filter(Boolean).map(q => `Question ${q.question_number}${q.part_label || ''}${q.work?.title ? `, ${q.work.title} (${q.work.type})` : ''}`).join(', ') || `Option ${optionIndex + 1}`;
        return html`<label class="check"><input type="${group.count === 1 ? 'radio' : 'checkbox'}" name="choice-${index}" value="${optionIndex}"><span>${label}</span></label>`;
      })}</fieldset>`)}</div>` : ''}
      ${paper ? '' : html`<details class="hw-chosen__list"><summary>See the questions</summary><ol>${questions.map(q => html`<li>${questionRef(q, bundle.papersById)} · ${plural(q.marks, 'mark')}</li>`)}</ol></details>`}
    </div></section>`;

  const classButton = (c, off) => html`<button type="button" class="hw-class ${off ? 'is-off' : ''}" role="radio" aria-checked="${c.id === classId}" data-class="${c.id}" ${off ? 'disabled' : ''}>
      <b>${c.name}</b><span class="small">${off ? `For ${subjectName(c.subject_id)}` : c.subject_id ? subjectName(c.subject_id) : 'No subject set yet'}</span></button>`;
  const classStep = () => html`<section class="stack"><h2 class="hw-step"><span>2</span> Which class?</h2>
    ${live.length ? html`<div class="card stack">
        ${matching.length ? html`<div class="hw-classes" role="radiogroup" aria-label="Class">${matching.map(c => classButton(c, false))}</div>`
          : html`<p>None of your classes is for ${subject.level} ${subject.subject}. <a href="#/teacher">Make a class in the Teacher terminal</a>.</p>`}
        ${others.length ? html`<button type="button" class="linkbtn small hw-classes__more" data-others aria-expanded="${showOthers}">${showOthers ? 'Hide' : 'Show'} my classes for other subjects (${others.length})</button>
          ${showOthers ? html`<div class="hw-classes">${others.map(c => classButton(c, true))}</div><p class="small muted">Homework can only be set for a class in the same subject.</p>` : ''}` : ''}
      </div>`
      : emptyState({ iconName: 'cap', title: 'You have no classes yet', text: 'Make a class in the Teacher terminal, then come back.', action: html`<a class="btn btn--primary" href="#/teacher">Teacher terminal</a>` })}
    </section>`;

  const detailsStep = () => html`<section class="stack"><h2 class="hw-step"><span>3</span> Who and when</h2>
    ${klass ? html`<form class="card stack" data-set>${homeworkDetails({ klass, title: paper ? paper.title || '' : draft.title || '', minutes: draft.kind === 'test' ? minutes : null, timeLimit: true, limitMinutes: minutes })}
      <div class="row"><button type="submit" class="btn btn--primary btn--lg">Set homework</button><p role="status" class="small" data-status></p></div></form>`
      : classId ? html`<p>Loading the class…</p>` : html`<p class="hand hw-hint">choose the class first.</p>`}</section>`;

  function draw() {
    disposeDetails(); disposeDetails = () => {};
    const kept = [...element.querySelectorAll('[data-choices] input:checked')].map(input => `${input.name}:${input.value}`);
    setHtml(element, html`<div class="hw-page stack stack--lg">${pageHead({ title: 'Set homework', sub: html`<span class="hand">${klass ? `for ${klass.name}` : 'choose the class next'}</span>`, crumbs })}
      ${chosenCard()}${classStep()}${detailsStep()}</div>`);
    for (const value of kept) { const [name, v] = value.split(':'); const input = element.querySelector(`[data-choices] [name="${name}"][value="${v}"]`); if (input) input.checked = true; }
    if (element.querySelector('[data-hw-details]')) disposeDetails = wireHomeworkDetails(element);
  }

  async function chooseClass(id) {
    classId = id; klass = null; draw();
    try { const loaded = await api.teacherClass({ class_id: id }); if (classId === id) klass = loaded; }
    catch (error) { toast(errorText(error), { type: 'error' }); classId = null; }
    if (element.isConnected) draw();
  }

  const offs = [
    on(element, 'click', '[data-class]', (_event, button) => { if (!button.disabled && button.dataset.class !== classId) chooseClass(button.dataset.class); }),
    on(element, 'click', '[data-others]', () => { showOthers = !showOthers; draw(); }),
    on(element, 'submit', '[data-set]', async (event, form) => {
      event.preventDefault();
      if (busy || !klass) return;
      const status = form.querySelector('[data-status]'), button = form.querySelector('[type=submit]');
      try {
        const details = readHomeworkDetails(form);
        let ids = fixedIds;
        if (paper) {
          const selected = groups.map((_group, index) => [...element.querySelectorAll(`[name=choice-${index}]:checked`)].map(input => Number(input.value)));
          ids = paperQuestionSelection(paper, groups, selected, bundle.questionsById);
          if (!canAssignPaper(paper, bundle.questionsById) || !ids || !paperSessionQuestionIds(paper, ids, bundle.questionsById).length) throw new Error('Choose the paper’s options at the top first.');
        }
        busy = true; button.disabled = true; status.textContent = 'Setting homework…';
        const snapshot = homeworkSnapshot(bundle, ids, details.title);
        if (paper && snapshot.groups.flatMap(g => g.parts).some(part => !ids.includes(part.id))) throw new Error('The chosen options need extra linked questions. Please choose another paper.');
        await createFixedHomework(klass.id, draft.kind, snapshot, { ...details, minutes: paper ? paper.duration_minutes || null : details.minutes });
        clearDraft();
        toast(details.visibleAt ? 'Homework scheduled.' : 'Homework set.', { type: 'success' });
        context.navigate(classUrl(klass.id));
      } catch (error) { status.textContent = errorText(error); button.disabled = false; }
      finally { busy = false; }
    }),
  ];
  draw();
  if (classId) await chooseClass(classId);
  return () => { offs.forEach(off => off()); disposeDetails(); };
}

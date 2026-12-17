// One page for every kind of homework: a past paper, a built test, a set of picked
// questions, or personalised practice. Build a test and Pick questions open Practice in
// teacher mode, which sets the homework from its own "Set as homework" popup.
import { html, setHtml, on } from '../../core/dom.js';
import { links } from '../../core/links.js';
import * as api from '../../data/api.js';
import { getSubjects, getBundle, specIndex } from '../../data/content-repository.js';
import { canAssignPaper, paperSittingOptions, paperQuestionSelection, paperSessionQuestionIds } from '../../engine/paper-choice.js';
import { officialResourceUrl } from '../../engine/question-resources.js';
import { personalisedCandidates } from '../../engine/homework-personalised.js';
import { mountSpecTree } from '../spec-tree.js';
import { pageHead, toast } from '../ui.js';
import { homeworkDetails, wireHomeworkDetails, readHomeworkDetails, createFixedHomework, classUrl, homeworkSnapshot } from '../homework-setup.js?v=homework-manage-1';

const TYPES = [
  ['paper', 'Past paper', 'A real past paper, question for question. Everyone gets the same paper.', 'Choose it here'],
  ['test', 'Build a test', 'Use the test builder: pick a length, topics and difficulty. Everyone gets the same test.', 'Opens the test builder ↗'],
  ['pick', 'Pick questions', 'Browse the question bank, tick the questions you want and set them as a question set.', 'Opens the question bank ↗'],
  ['personal', 'Personalised practice', 'Choose spec points. Each pupil gets their own questions: new ones, or ones they lost marks on.', 'Choose it here'],
];
const errorText = error => error?.message || 'Please try again.';
const sum = (items, fn) => items.reduce((total, item) => total + (Number(fn(item)) || 0), 0);
const hours = minutes => minutes >= 60 ? `${Math.floor(minutes / 60)} h${minutes % 60 ? ` ${minutes % 60}` : ''}` : `${minutes} min`;

/** Practice teacher mode for a class and subject. */
export const teacherPracticeHref = (classId, subjectId, mode) => links.practice({ subject: subjectId, mode, homework: classId });

export async function mountSetHomework(element, context) {
  const { classId } = context.params;
  context.setTitle('Set homework');
  let klass, subjects;
  try { [klass, subjects] = await Promise.all([api.teacherClass({ class_id: classId }), getSubjects()]); }
  catch (error) { setHtml(element, html`<p role="alert">${errorText(error)}</p>`); return; }
  let subjectId = klass.subject_id || context.query.subject || null;
  let kind = context.query.type || (context.path.endsWith('/personalised') ? 'personal' : null);
  let bundle = null, tree = null, disposeDetails = () => {}, busy = false;
  const subjectName = id => { const s = subjects.find(x => x.subject_id === id); return s ? `${s.level} ${s.subject}` : ''; };

  async function draw() {
    disposeDetails();
    tree = null;
    const sub = subjectId && subjectName(subjectId).trim().toLowerCase() !== String(klass.name).trim().toLowerCase() ? `for ${klass.name} · ${subjectName(subjectId)}` : `for ${klass.name}`;
    const types = html`<section class="stack"><h2 class="hw-step"><span>1</span> What should they do?</h2>
      <div class="hw-types">${TYPES.map(([id, name, text, foot], i) => html`<button type="button" class="card hw-type tilt-${i + 1}" aria-pressed="${kind === id}" data-type="${id}" ${subjectId ? '' : 'disabled'}>
        <i class="tape tape--c" aria-hidden="true"></i><b class="hw-type__name">${name}</b><span class="hw-type__text">${text}</span><span class="hw-type__foot">${foot}</span></button>`)}</div></section>`;
    // Classes made before each class had a subject choose one here.
    const picker = klass.subject_id ? '' : html`<label class="field hw-subject"><span class="field__label">Subject</span><select class="select" data-subject><option value="">Choose a subject</option>${subjects.map(s => html`<option value="${s.subject_id}" ${s.subject_id === subjectId ? 'selected' : ''}>${s.level} ${s.subject}</option>`)}</select></label>`;
    let body = '';
    if (!subjectId) body = html`<p class="hand hw-hint">choose the subject first.</p>`;
    else if (!kind || kind === 'test' || kind === 'pick') body = html`<p class="hand hw-hint">pick one to carry on. Build a test and Pick questions open Practice in teacher mode, then set the homework from there.</p>`;
    else if (!bundle) body = html`<p>Loading questions…</p>`;
    else if (kind === 'paper') body = paperStep();
    else if (kind === 'personal') body = personalStep();
    setHtml(element, html`<div class="hw-page stack stack--lg">${pageHead({ title: 'Set homework', sub: html`<span class="hand">${sub}</span>`,
      crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: klass.name, href: `#${classUrl(classId)}` }, { label: 'Set homework' }] })}
      ${picker}${types}${body}</div>`);
    if (kind === 'personal' && bundle) {
      tree = mountSpecTree(element.querySelector('[data-tree]'), { spec: bundle.spec, selected: [], noun: 'chosen', filterLayout: true });
    }
    if (element.querySelector('[data-hw-details]')) disposeDetails = wireHomeworkDetails(element);
  }

  const papers = () => bundle.papers.filter(p => canAssignPaper(p, bundle.questionsById));
  function paperStep() {
    return html`<section class="stack"><h2 class="hw-step"><span>2</span> Choose the paper</h2><div class="card stack">
        <label class="field"><span class="field__label">Paper</span><select class="select" data-paper><option value="">Choose a paper</option>${papers().map(p => html`<option value="${p.paper_id}">${p.title || p.paper_code || p.paper_id}</option>`)}</select></label>
        <div data-paper-info><p class="small muted">Incomplete papers cannot be set. You choose any optional sections after picking the paper.</p></div></div></section>
      <section class="stack"><h2 class="hw-step"><span>3</span> Who and when</h2><form class="card stack" data-set="paper">${homeworkDetails({ klass, timeLimit: true, limitMinutes: 60 })}
        <div class="row"><button type="submit" class="btn btn--primary btn--lg">Set homework</button><p role="status" class="small" data-status></p></div></form></section>`;
  }
  function personalStep() {
    return html`<section class="stack"><h2 class="hw-step"><span>2</span> Choose spec points</h2><div class="card stack">
        <div class="field"><span class="field__label" id="hw-which">Which questions</span><div class="seg" role="radiogroup" aria-labelledby="hw-which">
          <button type="button" class="seg__opt" role="radio" aria-checked="true" data-personal="topic">New questions on these points</button>
          <button type="button" class="seg__opt" role="radio" aria-checked="false" data-personal="mistakes">Questions they lost marks on</button></div>
          <p class="small muted" data-personal-note>Each pupil gets questions on the points you tick that they have not done before.</p></div>
        <div data-tree class="hw-tree"></div>
        <label class="field hw-count"><span class="field__label">Questions for each pupil</span><input class="input" type="number" name="hw-count" min="1" max="30" value="10"></label>
        <p class="small muted">Linked parts count as one question. A pupil with fewer matching questions gets fewer.</p></div></section>
      <section class="stack"><h2 class="hw-step"><span>3</span> Who and when</h2><form class="card stack" data-set="personal">${homeworkDetails({ klass })}
        <div class="row"><button type="submit" class="btn btn--primary btn--lg">Set homework</button><p role="status" class="small" data-status></p></div></form></section>`;
  }

  async function loadBundle() {
    if (!subjectId || bundle?.subject.subject_id === subjectId) return;
    const wanted = subjectId;
    bundle = null;
    try { const loaded = await getBundle(wanted); if (wanted === subjectId) bundle = loaded; }
    catch (error) { toast(errorText(error), { type: 'error' }); }
  }

  const offs = [
    on(element, 'change', '[data-subject]', async (_event, select) => {
      subjectId = select.value || null; bundle = null;
      await draw(); await loadBundle(); if (element.isConnected) await draw();
    }),
    on(element, 'click', '[data-type]', async (_event, button) => {
      const type = button.dataset.type;
      if (type === 'test' || type === 'pick') {
        context.navigate(teacherPracticeHref(classId, subjectId, type === 'test' ? 'timed_test' : 'individual').slice(1));
        return;
      }
      kind = type; await draw(); await loadBundle(); if (element.isConnected) await draw();
      element.querySelector('.hw-types')?.nextElementSibling?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }),
    on(element, 'click', '[data-personal]', (_event, button) => {
      for (const b of element.querySelectorAll('[data-personal]')) b.setAttribute('aria-checked', String(b === button));
      element.querySelector('[data-personal-note]').textContent = button.dataset.personal === 'mistakes'
        ? 'Each pupil gets questions they lost marks on before, from the points you tick.'
        : 'Each pupil gets questions on the points you tick that they have not done before.';
    }),
    on(element, 'change', '[data-paper]', (_event, select) => {
      const paper = bundle.papersById.get(select.value), groups = paper ? paperSittingOptions(paper, bundle.questionsById).groups : [];
      const title = element.querySelector('[name="hw-title"]');
      if (paper && title && !title.value) title.value = paper.title || '';
      const parts = paper ? paper.question_ids.map(id => bundle.questionsById.get(id)).filter(Boolean) : [];
      const marks = paper?.total_marks || sum(parts, q => q.marks);
      setHtml(element.querySelector('[data-paper-info]'), paper ? html`<p class="small">${officialResourceUrl(paper.full_paper_pdf_url) ? html`<a href="${officialResourceUrl(paper.full_paper_pdf_url)}" target="_blank" rel="noopener">Open the original paper</a> · ` : ''}${marks} marks${paper.duration_minutes ? ` · ${hours(paper.duration_minutes)}` : ''}</p>
        ${paper.choice_note ? html`<p>${paper.choice_note}</p>` : ''}
        ${groups.map((group, index) => html`<fieldset class="stack"><legend>Choice ${index + 1}: choose ${group.count}</legend>${group.options.map((ids, optionIndex) => {
          if (!group.available.has(optionIndex)) return '';
          const questions = ids.map(id => bundle.questionsById.get(id)).filter(Boolean);
          const label = questions.map(q => `Question ${q.question_number}${q.part_label || ''}${q.work?.title ? `, ${q.work.title} (${q.work.type})` : ''}`).join(', ') || `Option ${optionIndex + 1}`;
          return html`<label class="check"><input type="${group.count === 1 ? 'radio' : 'checkbox'}" name="choice-${index}" value="${optionIndex}"><span>${label}</span></label>`;
        })}</fieldset>`)}` : html`<p class="small muted">Choose a paper.</p>`);
      const minutes = element.querySelector('[name="hw-minutes"]');
      if (minutes && paper?.duration_minutes) minutes.value = paper.duration_minutes;
      const limit = element.querySelector('[name="hw-limit"]');
      if (limit && paper?.duration_minutes) { limit.value = paper.duration_minutes; limit.dispatchEvent(new Event('input', { bubbles: true })); }
    }),
    on(element, 'submit', '[data-set]', async (event, form) => {
      event.preventDefault();
      if (busy) return;
      const status = form.querySelector('[data-status]');
      const button = form.querySelector('[type=submit]');
      try {
        const details = readHomeworkDetails(form);
        busy = true; button.disabled = true; status.textContent = 'Setting homework…';
        if (form.dataset.set === 'paper') {
          const paper = bundle.papersById.get(element.querySelector('[data-paper]').value);
          if (!paper?.question_ids?.length) throw new Error('Choose a paper.');
          const groups = paperSittingOptions(paper, bundle.questionsById).groups;
          const selected = groups.map((_group, index) => [...element.querySelectorAll(`[name=choice-${index}]:checked`)].map(input => Number(input.value)));
          const ids = paperQuestionSelection(paper, groups, selected, bundle.questionsById);
          if (!canAssignPaper(paper, bundle.questionsById) || !ids || !paperSessionQuestionIds(paper, ids, bundle.questionsById).length) throw new Error('Choose the required options. The paper must have all required questions and resources available.');
          const snapshot = homeworkSnapshot(bundle, ids, details.title);
          if (snapshot.groups.flatMap(g => g.parts).some(part => !ids.includes(part.id))) throw new Error('The selected options need additional linked questions. Please choose another paper.');
          await createFixedHomework(classId, 'paper', snapshot, { ...details, minutes: paper.duration_minutes || null });
        } else {
          const chosen = [...(tree?.getSelected() || [])];
          if (!chosen.length) throw new Error('Tick at least one spec point.');
          const count = Number(element.querySelector('[name="hw-count"]').value);
          if (!Number.isInteger(count) || count < 1 || count > 30) throw new Error('Choose from 1 to 30 questions for each pupil.');
          const entries = personalisedCandidates({ bundle, specIndex, specPoints: chosen });
          if (!entries.length) throw new Error('No questions match these spec points yet.');
          const candidates = entries.map(q => homeworkSnapshot(bundle, [q.question_id], details.title));
          const personal = element.querySelector('[data-personal][aria-checked="true"]')?.dataset.personal || 'topic';
          await api.teacherCreatePersonalisedHomeworkScheduled({ p_class_id: classId, p_title: details.title, p_kind: personal, p_subject_id: bundle.subject.subject_id,
            p_spec_points: chosen, p_count: count, p_due_at: details.due.toISOString(), p_whole_class: details.wholeClass, p_students: details.students,
            p_candidates: candidates, p_marking: details.marking, p_scheme_visibility: details.scheme, p_instructions: details.instructions,
            p_visible_at: details.visibleAt ? details.visibleAt.toISOString() : null, p_late_joiners: details.lateJoiners });
        }
        toast(details.visibleAt ? 'Homework scheduled.' : 'Homework set.');
        context.navigate(classUrl(classId));
      } catch (error) { status.textContent = errorText(error); button.disabled = false; }
      finally { busy = false; }
    }),
  ];
  await draw();
  if (kind) { await loadBundle(); if (element.isConnected) await draw(); }
  return () => { offs.forEach(off => off()); disposeDetails(); };
}

export const mount = mountSetHomework;

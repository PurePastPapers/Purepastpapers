// Personalised homework uses a teacher-frozen eligible pool and the pupil's own progress.
import { html, setHtml, on } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getSubjects, getBundle, specIndex } from '../../data/content-repository.js';
import { personalisedCandidates } from '../../engine/homework-personalised.js';
import { homeworkSnapshot, mountHomeworkSession, mountHomeworkResults } from './homework.js?v=teacher-2-status';

const list = value => Array.isArray(value) ? value : [];
const message = error => error?.message || 'Please try again.';

export async function mountTeacherPersonalisedHomework(element, context) {
  context.setTitle('Set personalised homework');
  let klass, subjects, bundle;
  try { [klass, subjects] = await Promise.all([api.teacherClass({ class_id: context.params.classId }), getSubjects()]); }
  catch (error) { setHtml(element, html`<p role="alert">${message(error)}</p>`); return; }
  const members = list(klass.members), groups = list(klass.groups);
  setHtml(element, html`<main class="wrap stack"><h1>Set personalised homework</h1>
    <p>Each pupil receives their own questions. Scores are self-marked.</p><form class="card stack" data-form>
    <label class="field"><span class="field__label">Title</span><input class="input" name="title" required maxlength="120"></label>
    <label class="field"><span class="field__label">Subject</span><select class="select" name="subject" required><option value="">Choose a subject</option>${subjects.map(s => html`<option value="${s.subject_id}">${s.level} ${s.subject}</option>`)}</select></label>
    <label class="field"><span class="field__label">Homework type</span><select class="select" name="kind"><option value="topic">New topic practice</option><option value="mistakes">Each pupil's mistakes</option></select></label>
    <div data-points><p>Choose a subject to select specification points.</p></div>
    <label class="field"><span class="field__label">Number of questions</span><input class="input" name="count" type="number" min="1" max="30" value="10" required></label>
    <p>Linked parts count as one question. Pupils may receive fewer questions if their eligible pool is smaller.</p>
    <label class="field"><span class="field__label">Assign to</span><select class="select" name="target"><option value="class:">Whole class</option>${groups.map(g => html`<option value="group:${g.id}">Group: ${g.name}</option>`)}${members.map(m => html`<option value="student:${m.student_id}">Pupil: ${m.display_name || 'Pupil'}</option>`)}</select></label>
    <label class="field"><span class="field__label">Due date and time</span><input class="input" name="due" type="datetime-local" required></label>
    <button class="btn btn--primary" type="submit">Set homework</button><p data-status role="status"></p></form></main>`);
  const form = element.querySelector('[data-form]'), points = element.querySelector('[data-points]');
  on(form, 'change', '[name=subject]', async () => {
    bundle = null;
    const id = form.elements.subject.value;
    setHtml(points, html`<p>Loading specification…</p>`);
    if (!id) { setHtml(points, html`<p>Choose a subject to select specification points.</p>`); return; }
    try {
      const loaded = await getBundle(id);
      if (form.elements.subject.value !== id) return;
      bundle = loaded;
      const leaves = specIndex.subjectNodes(id).filter(n => n.type === 'point' || (n.type === 'topic' && !n.children.length));
      setHtml(points, html`<fieldset><legend>Specification points</legend>${leaves.length ? leaves.map(n => html`<label class="field"><span><input type="checkbox" name="point" value="${n.id}"> ${specIndex.label(n.id)}</span></label>`) : html`<p>No specification points available.</p>`}</fieldset>`);
    } catch (error) { setHtml(points, html`<p role="alert">${message(error)}</p>`); }
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('[type=submit]'), status = form.querySelector('[data-status]');
    try {
      if (!bundle) throw new Error('Choose a subject first.');
      const chosen = [...form.querySelectorAll('[name=point]:checked')].map(input => input.value);
      if (!chosen.length) throw new Error('Choose at least one specification point.');
      const title = form.elements.title.value.trim(), count = Number(form.elements.count.value);
      const due = new Date(form.elements.due.value);
      if (!title || !Number.isInteger(count) || count < 1 || count > 30 || !Number.isFinite(due.valueOf())) throw new Error('Check the title, question count and due date.');
      const [target, id] = form.elements.target.value.split(':');
      const recipients = target === 'class' ? members.map(m => m.student_id) : target === 'group' ? list(groups.find(g => g.id === id)?.student_ids) : [id];
      if (!recipients.length) throw new Error('There are no pupils in that selection.');
      const entries = personalisedCandidates({ bundle, specIndex, specPoints: chosen });
      if (!entries.length) throw new Error('No available questions match these specification points.');
      // Each entry is a whole linked unit; freeze its fingerprints and reporting labels.
      const candidates = entries.map(q => homeworkSnapshot(bundle, [q.question_id], title));
      button.disabled = true;
      await api.teacherCreatePersonalisedHomework({ p_class_id: context.params.classId, p_title: title, p_kind: form.elements.kind.value,
        p_subject_id: bundle.subject.subject_id, p_spec_points: chosen, p_count: count, p_due_at: due.toISOString(), p_students: recipients, p_candidates: candidates });
      context.navigate(`/teacher/class/${encodeURIComponent(context.params.classId)}`);
    } catch (error) { status.textContent = message(error); button.disabled = false; }
  });
}

export async function mountStudentPersonalisedSession(element, context) {
  const adapter = {
    draftPrefix: 'personalised-homework',
    start: async args => {
      const state = await api.studentPinPersonalisedHomework(args);
      if (!state.snapshot) throw new Error('There are no matching questions for you in this homework. Please let your teacher know.');
      return state;
    },
    reveal: api.studentRevealPersonalisedAnswer,
    submit: api.studentSubmitPersonalisedHomework,
  };
  const configured = { ...context, homeworkAdapter: adapter };
  return mountHomeworkSession(element, context.decorateHomeworkContext ? context.decorateHomeworkContext(configured) : configured);
}

export function normalisePersonalisedResults(result) {
  return { ...result, students: list(result.recipients).map(row => {
    const parts = new Map(list(row.snapshot?.groups).flatMap(group => list(group.parts)).map(part => [part.id, part]));
    return { ...row, answers: list(row.answers).map(answer => {
      const part = parts.get(answer.question_id) || {};
      return { ...answer, max_marks: part.maxMarks, lost_marks: part.maxMarks - answer.mark,
        topics: list(part.topics), spec_points: list(part.specPoints) };
    }) };
  }) };
}

export async function mountTeacherPersonalisedResults(element, context) {
  const results = async args => normalisePersonalisedResults(await api.teacherPersonalisedResults(args));
  const configured = { ...context, homeworkAdapter: { results } };
  return mountHomeworkResults(element, context.decorateHomeworkContext ? context.decorateHomeworkContext(configured, results) : configured);
}

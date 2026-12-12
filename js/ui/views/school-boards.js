// Exam boards (#/teacher/school): each school's senior leaders (SLT) choose which board or spec
// pupils and classes use for each course that has more than one (schools step 3).
// Everyone at the school can see the choices; SLT and site owners can change them.
// Choices are stored by public.slt_set_course. Pupils' subject picker and class creation
// follow them from step 4; until then this page only records them.
import * as api from '../../data/api.js';
import { html, on, setHtml } from '../../core/dom.js';
import { pageHead, toast } from '../ui.js';
import { getSubjects } from '../../data/content-repository.js';
import { groupCourses } from '../../data/courses.js';
import { forgetSchoolBoards } from '../../data/school-boards.js';

// AQA lists English Literature A and B as separate subjects: name the variant so they can be told apart.
const specLabel = (s) => `${s.board} ${s.spec_code}${/\s[A-Z]$/.test(s.subject) ? ` (Literature ${s.subject.slice(-1)})` : ''}`;
const day = (iso) => new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });

function courseRow(course, allowed, editable) {
  const picked = course.options.filter((s) => allowed.has(s.subject_id));
  const note = (s) => s.spec_notes && /specimen|starts teaching|final assessment/i.test(s.spec_notes) ? html` <span class="small muted">· ${s.spec_notes}</span>` : '';
  return html`<li class="sb-course" data-course="${course.course}">
    <div class="sb-course__name"><b>${course.name}</b>
      <span class="small muted">${picked.length ? picked.map(specLabel).join(' and ') : 'Not set: pupils choose any board'}</span></div>
    ${editable ? html`<fieldset class="sb-course__options"><legend class="sr-only">Exam boards for ${course.name}</legend>
      ${course.options.map((s) => html`<label class="check"><input type="checkbox" data-spec="${s.subject_id}" ${allowed.has(s.subject_id) ? 'checked' : ''}>
        <span>${specLabel(s)}${note(s)}</span></label>`)}
    </fieldset>` : ''}
  </li>`;
}

function view(info, courses, schools) {
  const allowed = new Set(info.choices.map((c) => c.subject_id));
  const latest = info.choices.reduce((a, c) => (!a || c.set_at > a.set_at ? c : a), null);
  const editable = Boolean(info.can_edit);
  return html`${pageHead({ title: 'Exam boards', sub: info.school,
      crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'Exam boards' }] })}
    ${schools?.length > 1 ? html`<label class="field sb-school"><span class="field__label">School</span>
      <select class="input" data-school>${schools.map((s) => html`<option value="${s.id}" ${s.id === info.school_id ? 'selected' : ''}>${s.name}</option>`)}</select></label>` : ''}
    ${editable ? html`<p class="small"><a href="#/teacher/school/progress${schools ? `?school=${encodeURIComponent(info.school_id)}` : ""}">See whole-school progress</a></p>` : ''}
    <section class="card ruled stack">
      <p>${editable
        ? 'Tick the exam board your school uses for each course. Pupils at your school only see the boards you tick when they add subjects, and new classes must use one of them. Pupils already studying another board are asked to switch; their progress is kept. Tick more than one only when year groups are on different specs, for example during a change of specification.'
        : 'Your school’s senior leaders choose which exam board pupils and classes use for each course. Ask them if something here looks wrong.'}</p>
      <p class="small muted">Courses offered by only one board are not listed: there is nothing to choose.
        ${latest ? html`Last changed by ${latest.set_by_name || 'someone'} on ${day(latest.set_at)}.` : ''}</p>
      <ul class="sb-list">${courses.map((c) => courseRow(c, allowed, editable))}</ul>
    </section>`;
}

export async function mount(element, context) {
  context.setTitle('Exam boards');
  const me = typeof api.mySchool === 'function' ? await api.mySchool().catch(() => null) : null;
  let schoolId = me?.school_id || me?.schools?.[0]?.id || null;
  if (!schoolId) {
    setHtml(element, html`${pageHead({ title: 'Exam boards', crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'Exam boards' }] })}
      <p class="card ruled muted">Your account is not linked to a school yet, so there are no exam boards to show.</p>`);
    return;
  }
  if (typeof api.schoolCourses !== 'function') {
    setHtml(element, html`${pageHead({ title: 'Exam boards', crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: 'Exam boards' }] })}
      <p class="card ruled muted">This page has been updated. Please refresh the page and try again.</p>`);
    return;
  }
  const courses = groupCourses(await getSubjects(), { choicesOnly: true });
  let info = await api.schoolCourses(me.is_admin ? schoolId : null);
  const draw = () => setHtml(element, view(info, courses, me.is_admin ? me.schools : null));
  draw();
  on(element, 'change', '[data-school]', async (_, select) => {
    schoolId = select.value;
    info = await api.schoolCourses(schoolId);
    draw();
  });
  on(element, 'change', '[data-spec]', async (_, box) => {
    const row = box.closest('[data-course]');
    const ids = [...row.querySelectorAll('[data-spec]:checked')].map((b) => b.dataset.spec);
    row.querySelectorAll('[data-spec]').forEach((b) => { b.disabled = true; });
    try {
      if (typeof api.sltSetCourse !== 'function') throw new Error('Please refresh the page and try again.');
      info = await api.sltSetCourse(row.dataset.course, ids, me.is_admin ? schoolId : null);
      forgetSchoolBoards();
      toast('Saved.', { type: 'success', timeout: 1800 });
    } catch (error) {
      toast(error.message || 'Could not save. Try again.', { type: 'error' });
      info = await api.schoolCourses(me.is_admin ? schoolId : null).catch(() => info);
    }
    draw();
  });
}

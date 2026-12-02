// Class management is reachable by approved staff or through a pupil's class invitation.
import * as api from '../../data/api.js';
import { html, setHtml } from '../../core/dom.js';
import { pageHead } from '../ui.js';

const classUrl = id => '#/teacher/class/' + encodeURIComponent(id);
const dateLabel = value => value ? new Date(value).toLocaleDateString('en-GB') : 'No activity recorded';
const card = (title, body) => html`<section class="card ruled stack"><h2 class="card__title">${title}</h2>${body}</section>`;
const nameForm = (action, label, button) => html`<form class="stack" data-action="${action}">
  <label class="field"><span class="field__label">${label}</span>
  <input class="input" name="name" required maxlength="100" pattern=".*[^ ].*" /></label>
  <div><button class="btn btn--primary">${button}</button></div></form>`;

function teacherHome(classes) {
  return html`<div class="account-grid">
    ${card('Your classes', classes.length ? classes.map(c => html`<a class="btn" href="${classUrl(c.id)}">${c.name}</a>`) : html`<p>Create your first class to get its join code.</p>`)}
    ${card('New class', nameForm('create-class', 'Class name', 'Create class'))}
  </div>`;
}

const EXTRA_TIME = [0, 10, 25, 50, 100];
const extraTimeSelect = m => {
  const pct = Number(m.extra_time_pct) || 0;
  const choices = EXTRA_TIME.includes(pct) ? EXTRA_TIME : [...EXTRA_TIME, pct].sort((a, b) => a - b);
  return html`<label class="row row--tight small tt-extra ${pct ? 'is-set' : ''}">Extra time
    <select class="select select--sm" data-extra-time="${m.student_id}" aria-label="Extra time for ${m.display_name}">${choices.map(p => html`<option value="${p}" ${p === pct ? 'selected' : ''}>${p ? `${p}%` : 'None'}</option>`)}</select></label>`;
};

function roster(c) {
  const extra = c.members.filter(m => Number(m.extra_time_pct) > 0).length;
  return card('Class members', c.members.length ? html`<p class="small muted">Set extra time for pupils with exam access arrangements. It lengthens the clock on every timed homework you set this class.${extra ? ` ${extra === 1 ? '1 pupil has' : `${extra} pupils have`} extra time.` : ''}</p>
    ${c.members.map(m => html`<div class="stack stack--sm">
    <div class="row"><strong>${m.display_name}</strong><span class="small muted">${m.sharing ? 'Data Hub shared' : 'Data Hub private'}</span>${extraTimeSelect(m)}</div>
    <div class="row">
      ${m.sharing ? html`<button type="button" class="btn btn--sm" data-summary="${m.student_id}">View shared activity</button>` : ''}
      <button type="button" class="btn btn--sm btn--ghost" data-remove="${m.student_id}" aria-label="Remove ${m.display_name} from this class">Remove from class</button>
    </div></div>`)}` : html`<p>Students appear here after they join with your code.</p>`);
}

function classDetails(c, homework) {
  const invitation = new URL('#/join/' + encodeURIComponent(c.join_code), location.href).href;
  return html`<div class="account-grid"><div class="account-col">
    ${card('Invite students', html`<i class="tape tape--l" aria-hidden="true"></i><p>Class join code <strong data-join-code>${c.join_code}</strong></p>
      <label class="field"><span class="field__label">Join link</span><input class="input" readonly value="${invitation}" /></label>
      <p class="small muted">Homework AI marking is off.</p>`)}
    ${roster(c)}
    <div data-summary-panel aria-live="polite"></div>
  </div><div class="account-col">
    ${card('Homework', html`<div class="row"><a class="btn btn--primary" href="${classUrl(c.id)}/homework">Set homework</a></div>
      ${homework.map(h => html`<a href="#/teacher/${['topic', 'mistakes'].includes(h.kind) ? 'personalised' : 'results'}/${encodeURIComponent(h.homework_id)}">${h.title}</a>`)}`)}
  </div></div>`;
}

function pupilClasses(classes) {
  return html`<div class="stack">
    ${classes.map(c => card(c.name, html`<label><input type="checkbox" data-sharing="${c.id}" ${c.sharing ? 'checked' : ''} />
      Share my Data Hub with my teacher</label>
      <p class="small muted">Your teacher can see your revision activity and marks while this is on. You can turn it off at any time. Your submitted homework results are shared separately.</p>
      <div><button type="button" class="btn btn--sm btn--ghost" data-leave="${c.id}">Leave class</button></div>`))}
    <div class="row"><a class="btn" href="#/homework">My homework</a><a class="btn" href="#/join">Join a class</a></div></div>`;
}

function joinForm(code) {
  return card('Class invitation', html`<form class="stack" data-action="join">
    <label class="field"><span class="field__label">Class join code</span><input class="input" name="code" value="${code || ''}" maxlength="10" pattern="[a-fA-F0-9]{10}" autocapitalize="characters" spellcheck="false" required /></label>
    <p>Your teacher will see your name and submitted homework. Your wider revision activity stays private unless you switch on sharing.</p>
    <div><button class="btn btn--primary">Join class</button></div></form>`);
}

function summaryPanel(summary) {
  return card('Shared revision activity', html`<p>${summary.question_attempts} question attempts · ${summary.paper_attempts} paper attempts · ${summary.flashcard_reviews} flashcard reviews</p>
    <p>${summary.activity_last_7_days} activities in the last seven days. Last practised ${dateLabel(summary.last_practised)}.</p>
    ${summary.subjects.map(s => html`<div><strong>${s.subject_id}</strong><p>${s.activity_count} activities · Last practised ${dateLabel(s.last_practised)}</p>
      ${s.scores.map(score => html`<p>${score.provenance} · ${score.marks_awarded}/${score.max_marks} marks · ${score.marks_lost} lost</p>`)}</div>`)}
    <div><button type="button" class="btn btn--sm" data-close-summary>Close activity</button></div>`);
}

export async function mount(element, context) {
  const { classId, code } = context.params;
  const joining = context.path.startsWith('/join');
  const pupil = context.path === '/classes';
  const detail = classId ? await api.teacherClass({ class_id: classId }) : null;
  const title = detail?.name || (joining ? 'Join a class' : pupil ? 'My classes' : 'Teacher terminal');
  context.setTitle(title);
  let content;
  if (joining) content = joinForm(code);
  else if (pupil) content = pupilClasses(await api.myClasses());
  else if (detail) content = classDetails(detail, await api.teacherListHomework({ p_class_id: classId }));
  else content = teacherHome(await api.teacherClasses());
  setHtml(element, html`${pageHead({ title, crumbs: detail ? [{label:'Teacher terminal', href:'#/teacher'}, {label:title}] : [] })}
    <p role="alert" data-error></p>${content}`);

  const errorBox = element.querySelector('[data-error]');
  const panel = element.querySelector('[data-summary-panel]');
  let busy = false;
  const act = async (control, task, { refresh = true, undo } = {}) => {
    if (busy) { undo?.(); return; }
    busy = true;
    control.disabled = true;
    errorBox.textContent = '';
    try {
      await task();
      if (refresh && element.isConnected) await context.refresh();
    } catch (error) {
      undo?.();
      errorBox.textContent = error.message || 'Please try again.';
    } finally {
      busy = false;
      control.disabled = false;
    }
  };
  element.addEventListener('submit', event => {
    const form = event.target;
    event.preventDefault();
    const values = new FormData(form);
    const submit = event.submitter || form.querySelector('button');
    if (form.dataset.action === 'create-class') {
      act(submit, async () => {
        const c = await api.teacherCreateClass(values.get('name'));
        if (element.isConnected) context.navigate(classUrl(c.id).slice(1));
      }, { refresh:false });
    } else if (form.dataset.action === 'join') {
      act(submit, async () => {
        await api.joinClass(values.get('code').trim());
        if (element.isConnected) context.navigate('/classes');
      }, { refresh:false });
    }
  });
  element.addEventListener('change', event => {
    const el = event.target;
    const { sharing, extraTime } = el.dataset;
    if (extraTime) {
      const previous = [...el.options].find(option => option.defaultSelected)?.value || '0';
      const pct = Number(el.value);
      act(el, async () => {
        await api.teacherSetExtraTime(classId, extraTime, pct);
        for (const option of el.options) option.defaultSelected = option.value === el.value;
        el.closest('.tt-extra')?.classList.toggle('is-set', pct > 0);
      }, { refresh:false, undo:() => { el.value = previous; } });
      return;
    }
    if (!sharing) return;
    const enabled = el.checked;
    act(el, () => api.setClassSharing(sharing, enabled),
      { refresh:false, undo:() => { el.checked = !enabled; } });
  });
  element.addEventListener('click', event => {
    const el = event.target.closest('button');
    if (!el) return;
    const { remove, leave, summary } = el.dataset;
    if (remove && confirm('Remove this student from the class?')) act(el, () => api.removeClassMember(classId, remove));
    if (leave && confirm('Leave this class and revoke access to shared activity?')) act(el, async () => {
      await api.leaveClass(leave);
      if (element.isConnected) context.navigate('/join');
    }, { refresh:false });
    if (summary) act(el, async () => {
      panel.replaceChildren();
      const result = await api.sharedStudySummary(classId, summary);
      setHtml(panel, summaryPanel(result));
    }, { refresh:false });
    if (el.hasAttribute('data-close-summary')) panel.replaceChildren();
  });
}

// "Subjects I teach" on the Account page, for teachers only. The chosen subjects come
// first in the Teacher terminal's subject picker; classes keep their own subject.

import * as api from '../data/api.js';
import { $, html, on, setHtml } from '../core/dom.js';
import { getSubjects } from '../data/content-repository.js';
import { toast } from './ui.js';

export const LEVEL_ORDER = ['A-Level', 'Level 3', 'GCSE', 'Level 1/2'];
const levelRank = level => (LEVEL_ORDER.indexOf(level) + 99) % 99;
export const byLevel = subjects => [...new Set(subjects.map(s => s.level))].sort((a, b) => levelRank(a) - levelRank(b))
  .map(level => [level, subjects.filter(s => s.level === level).sort((x, y) => x.subject.localeCompare(y.subject) || x.board.localeCompare(y.board))]);

// The teacher request asked for subjects as free text per level. Pick the site subjects
// it names, but only where exactly one spec fits, so nothing is ticked on a guess.
const APPLIED_LEVEL = { GCSE: 'GCSE', 'A-level': 'A-Level', 'Level 3 vocational': 'Level 3' };
const ALIASES = { maths: 'mathematics', math: 'mathematics', 'further maths': 'further mathematics', pe: 'physical education',
  re: 'religious studies', rs: 'religious studies', cs: 'computer science', politics: 'government and politics', it: 'it: data analytics' };
const plain = text => String(text || '').toLowerCase().replace(/&/g, 'and').replace(/\s*\(.*?\)/g, '').trim();
export function suggestFromRequest(applied, subjects) {
  const picked = [];
  for (const entry of applied || []) {
    const level = APPLIED_LEVEL[entry.level];
    for (let item of String(entry.subjects || '').split(/[,;/+]|\band\b(?! politics)/i).map(plain).filter(Boolean)) {
      item = ALIASES[item] || item;
      if (item.length < 3) continue;
      const fits = subjects.filter(s => s.level === level && (plain(s.subject) === item || plain(s.subject).startsWith(item + ' ') || plain(s.subject).endsWith(' ' + item)));
      if (fits.length === 1) picked.push(fits[0].subject_id);
    }
  }
  return picked;
}

const specLine = s => `${s.board} ${s.spec_code}`;

function viewMode({ mine, subjects, applied }) {
  const chosen = subjects.filter(s => mine.includes(s.subject_id));
  const said = (applied || []).filter(t => t.subjects).map(t => `${t.level}: ${t.subjects}`).join(' · ');
  return html`${chosen.length
      ? html`<div class="stack" style="gap:10px;margin-top:12px">${byLevel(chosen).map(([level, list]) => html`<div>
          <p class="small muted" style="margin:0 0 6px">${level}</p>
          <ul class="chips ts-chips" role="list">${list.map(s => html`<li class="chip">${s.subject} <span class="chip__count">${specLine(s)}</span></li>`)}</ul></div>`)}</div>`
      : html`<p class="warn-note" style="margin:12px 0 0">You haven’t chosen your subjects yet.${said ? html` On your teacher request you wrote <b>${said}</b>.` : ''}</p>`}
    <div class="row" style="margin-top:14px;flex-wrap:wrap;gap:10px">
      <button type="button" class="btn btn--sm ${chosen.length ? '' : 'btn--primary'}" data-ts-edit>${chosen.length ? 'Change subjects' : 'Choose my subjects'}</button>
      <a class="btn btn--sm btn--ghost" href="#/teacher">Open Teacher terminal</a>
    </div>`;
}

function editMode({ ticked, subjects }) {
  return html`<form class="stack" data-ts-form style="margin-top:12px;gap:14px">
    ${byLevel(subjects).map(([level, list]) => html`<fieldset class="ts-level">
      <legend class="field__label">${level}</legend>
      <div class="ts-grid">${list.map(s => html`<label class="check small"><input type="checkbox" name="subject" value="${s.subject_id}" ${ticked.includes(s.subject_id) ? 'checked' : ''} />
        <span>${s.subject} <span class="muted">${specLine(s)}</span></span></label>`)}</div>
    </fieldset>`)}
    <p class="form-error" role="alert" data-ts-error hidden></p>
    <div class="row" style="gap:10px"><button type="submit" class="btn btn--primary btn--sm">Save subjects</button>
      <button type="button" class="btn btn--sm" data-ts-cancel>Cancel</button><span class="small muted" data-ts-count></span></div>
  </form>`;
}

/** Fills `section` with the card. Leaves it empty for accounts that are not teachers. */
export async function mountTeacherSubjects(section) {
  if (!section || !(await api.isTeacher().catch(() => false))) return;
  const [mineData, subjects, classes] = await Promise.all([
    api.teacherMySubjects().catch(() => null),
    getSubjects().catch(() => []),
    api.teacherClasses().catch(() => []),
  ]);
  if (!mineData) return; // the subjects functions are not on the database yet
  const state = { mine: mineData.subjects || [], applied: mineData.applied || [], subjects, editing: false, ticked: [] };
  const count = () => {
    const n = section.querySelectorAll('[name=subject]:checked').length;
    const line = $('[data-ts-count]', section);
    if (line) line.textContent = n === 1 ? '1 subject ticked' : `${n} subjects ticked`;
  };
  const draw = () => {
    setHtml(section, html`<i class="tape tape--l" aria-hidden="true"></i>
      <h2 class="card__title">Subjects I teach</h2>
      <p class="small muted" style="margin-top:6px">Your subjects come first when you make a new class in the Teacher terminal. Changing them doesn’t change classes you already have.</p>
      ${state.editing ? editMode(state) : viewMode(state)}`);
    if (state.editing) count();
  };
  draw();

  on(section, 'click', '[data-ts-edit]', () => {
    // First time: tick the subjects of their classes and the ones their teacher request names.
    state.ticked = state.mine.length ? [...state.mine]
      : [...new Set([...classes.map(c => c.subject_id).filter(Boolean), ...suggestFromRequest(state.applied, subjects)])];
    state.editing = true;
    draw();
    section.querySelector('[name=subject]')?.focus();
  });
  on(section, 'click', '[data-ts-cancel]', () => { state.editing = false; draw(); });
  on(section, 'change', '[name=subject]', count);
  on(section, 'submit', '[data-ts-form]', async (event, form) => {
    event.preventDefault();
    const ids = new FormData(form).getAll('subject').map(String);
    const button = $('[type=submit]', form);
    button.disabled = true;
    try {
      const saved = await api.teacherSetSubjects(ids);
      state.mine = saved.subjects || [];
      state.editing = false;
      draw();
      toast('Your subjects are saved.', { type: 'success' });
    } catch (error) {
      const line = $('[data-ts-error]', form);
      line.hidden = false; line.textContent = error.message || 'Please try again.';
      button.disabled = false;
    }
  });
}

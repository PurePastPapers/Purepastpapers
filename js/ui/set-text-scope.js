// Set-text choice UI for Drama and English Literature: the "Choose your set texts" step in
// the add/edit subject window, a standalone "Change texts" window, and the notice above
// Practice and the subject page. Choices live in preferences.setTexts[subjectId].

import { html } from '../core/dom.js';
import { countPracticeCards } from '../engine/linked-parts.js';
import * as api from '../data/api.js';
import { OTHER_TEXT, choiceNoun, chosenTitles, hasSetTexts, normaliseTexts, questionOptions, setTextConfig, slotPick, textsConfigured } from '../engine/set-texts.js';
import { banner, openModal } from './ui.js';
import { subjectColour } from './subject-colours.js';

const PREF = 'setTexts';

function safePreferences() {
  try {
    return api.getProgress().preferences;
  } catch {
    return null;
  }
}

/** The saved (cleaned) choice for a subject: { slotId: optionId | 'other' }. */
export const savedTextChoice = (subject) => normaliseTexts(subject, safePreferences()?.[PREF]?.[subject.subject_id]);

/** Saves a subject's set-text choice. Learned ticks and attempts are untouched. */
export async function saveTextChoice(subjectId, choice) {
  const current = { ...(safePreferences()?.[PREF] || {}) };
  if (choice && Object.keys(choice).length) current[subjectId] = choice;
  else delete current[subjectId];
  await api.setPreference(PREF, current);
}

/** Question counts per option id, from the subject's whole bank. */
export function textQuestionCounts(subject, questions = []) {
  const matches = new Map();
  for (const question of questions) {
    if (question.is_sample || question.include_in_custom_pool === false || question.context?.required_stimulus_unavailable) continue;
    for (const { option } of questionOptions(subject, question)) {
      if (!matches.has(option.id)) matches.set(option.id, []);
      matches.get(option.id).push(question);
    }
  }
  return new Map([...matches].map(([id, rows]) => [id, countPracticeCards(rows)]));
}

const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

/** The picker: one group of cards per slot. Values are read back with readTextFields. */
export function textFields(subject, choice, counts = null, colour = null) {
  const clean = normaliseTexts(subject, choice);
  const noun = choiceNoun(subject);
  const card = (slot, value, title, line, kind = 'text') => {
    const multi = slotPick(slot) > 1;
    const checked = multi ? (clean[slot.id] || []).includes(value) : (clean[slot.id] || '') === value;
    return html`<label class="text-pick text-pick--${kind}${multi ? ' text-pick--multi' : ''}"><input type="${multi ? 'checkbox' : 'radio'}" name="text-${slot.id}" value="${value}" ${checked ? 'checked' : ''} /><span class="text-pick__card">${kind === 'text' ? html`<span class="text-pick__spine" aria-hidden="true"></span>` : ''}<span class="text-pick__body"><b>${title}</b>${line ? html`<small>${line}</small>` : ''}</span><span class="text-pick__tick" aria-hidden="true"></span></span></label>`;
  };
  const count = (option) => (counts ? (counts.get(option.id) ? plural(counts.get(option.id), 'question') : 'No questions yet') : '');
  return html`<div class="text-fields" data-text-fields ${colour ? `style="--sc:${colour}"` : ''}>
    ${setTextConfig(subject).slots.map((slot) => {
      const groups = [...new Set(slot.options.map((option) => option.group || ''))];
      const multi = slotPick(slot) > 1;
      return html`<fieldset class="text-slot" data-text-slot="${slot.id}" data-pick="${slotPick(slot)}">
        <legend class="field__label">${slot.label}</legend>
        ${multi ? html`<p class="small muted text-slot__hint">Tick ${slot.pick_words || `up to ${slotPick(slot)}`}. Leave them all unticked to see every ${noun.one} here.</p>` : ''}
        ${groups.map((group) => html`${group ? html`<p class="text-slot__group small">${group}</p>` : ''}
          <div class="text-picks" role="${multi ? 'group' : 'radiogroup'}" aria-label="${slot.label}${group ? `, ${group}` : ''}">
            ${slot.options.filter((option) => (option.group || '') === group).map((option) => card(slot, option.id, option.title, count(option)))}
          </div>`)}
        ${multi ? '' : html`<div class="text-picks text-picks--other" role="radiogroup" aria-label="${slot.label}: other answers">
          ${card(slot, OTHER_TEXT, `A different ${noun.one}`, 'We have no questions on it yet', 'other')}
          ${card(slot, '', 'Not decided yet', `Shows every ${noun.one} here`, 'other')}
        </div>`}
        ${slot.elsewhere ? html`<p class="small muted text-slot__elsewhere">Not in our questions yet: ${slot.elsewhere}.</p>` : ''}
      </fieldset>`;
    })}
  </div>`;
}

/** Reads the current (cleaned) choice from text fields inside `root`. */
export function readTextFields(root, subject) {
  const raw = {};
  for (const slot of setTextConfig(subject)?.slots || []) {
    raw[slot.id] = slotPick(slot) > 1
      ? [...root.querySelectorAll(`input[name="text-${slot.id}"]:checked`)].map((input) => input.value)
      : root.querySelector(`input[name="text-${slot.id}"]:checked`)?.value || '';
  }
  return normaliseTexts(subject, raw);
}

/** Stops a pick-several slot going over its limit: further boxes are disabled. */
export function wireTextFields(root) {
  const update = () => {
    for (const slot of root.querySelectorAll('[data-text-slot]')) {
      const pick = Number(slot.dataset.pick) || 1;
      if (pick < 2) continue;
      const boxes = [...slot.querySelectorAll('input[type="checkbox"]')];
      const full = boxes.filter((box) => box.checked).length >= pick;
      for (const box of boxes) {
        box.disabled = full && !box.checked;
        box.closest('.text-pick')?.classList.toggle('is-disabled', box.disabled);
      }
    }
  };
  root.addEventListener('change', update);
  update();
}

/** Standalone "Change texts" window. Resolves to the new choice, or null on cancel. */
export function setTextDialog({ subject, choice, counts }) {
  const noun = choiceNoun(subject);
  return openModal({
    title: `${subject.subject}: your ${noun.plural}`,
    wide: true,
    body: html`<p class="muted">${setTextConfig(subject).intro || `Practice, tests and your topic list only show questions on the ${noun.plural} you choose. Questions that are not about one ${noun.one} always stay.`}</p>${textFields(subject, choice, counts, subjectColour(subject))}`,
    actions: [
      { label: 'Cancel', cancel: true },
      { label: `Save ${noun.plural}`, variant: 'primary', collect: (dialog) => readTextFields(dialog, subject) },
    ],
    onOpen: (dialog) => wireTextFields(dialog),
  });
}

/** The notice above Practice and the subject page. */
export function setTextBanner(bundle) {
  const subject = bundle?.subject;
  if (!hasSetTexts(subject) || !safePreferences()) return '';
  const choice = savedTextChoice(subject);
  const id = subject.subject_id;
  const noun = choiceNoun(subject);
  const short = noun.one === 'text' ? 'texts' : 'options';
  if (!Object.keys(choice).length) {
    return banner(html`<b>Choose your ${noun.plural}</b> to only see questions on the ${short} you study. Showing every ${noun.one} for now. <button type="button" class="linkbtn" data-set-texts="${id}">Choose ${short}</button>`, { type: 'warn' });
  }
  const titles = chosenTitles(subject, choice);
  const rest = textsConfigured(subject, choice) ? '' : ` Undecided sections show every ${noun.one}.`;
  return banner(html`<b>Your ${noun.plural}:</b> ${titles.join(' · ')}.${rest} <button type="button" class="linkbtn" data-set-texts="${id}">Change ${short}</button>`);
}

/** One delegated handler for the notice buttons; re-renders the current view after saving. */
export function installSetTextHandlers({ getSubject, getQuestions }) {
  document.addEventListener('click', async (event) => {
    const button = event.target.closest?.('[data-set-texts]');
    if (!button) return;
    event.preventDefault();
    const subject = await getSubject(button.dataset.setTexts);
    if (!subject) return;
    const counts = textQuestionCounts(subject, await getQuestions(subject.subject_id).catch(() => []));
    const next = await setTextDialog({ subject, choice: savedTextChoice(subject), counts });
    if (!next) return;
    await saveTextChoice(subject.subject_id, next);
    window.dispatchEvent(new HashChangeEvent('hashchange'));
  });
}

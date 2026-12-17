import { html } from '../core/dom.js';
import { zoomButton } from './zoom.js';

export const isChoiceQuestion = question => question.multiple_choice === true || question.question_type === 'multiple_choice';
export const isChoiceOnly = question => isChoiceQuestion(question) && question.marks <= 1;

export function writtenAnswer({ question, value, label = 'Your answer (optional)', accessibleLabel = label,
  placeholder = 'Type your answer here, or answer on paper', hidden = false }) {
  const size = question.marks >= 7 ? 'extended' : question.marks >= 3 ? 'standard' : 'short';
  return html`<label class="field qsplit__answerfield answer-editor" data-zoom-src="${accessibleLabel}" data-answer-size="${size}" ${hidden ? 'hidden' : ''}>
    <span class="field__label">${label} ${zoomButton('answer box')}</span>
    <textarea class="textarea qsplit__answer answer-editor__text" rows="8" data-answer="${question.question_id}" aria-label="${accessibleLabel}" placeholder="${placeholder}">${value || ''}</textarea>
  </label>`;
}

export function choiceOnlyAnswer(question, value, reference) {
  return html`<label class="field answer-choice">
    <span class="field__label">Your choice</span>
    <input class="input" type="text" maxlength="16" data-answer="${question.question_id}" aria-label="Your choice for ${reference}" placeholder="For example, B" value="${value || ''}" />
  </label>`;
}

// The initial sheet fits the expected amount of work at the editor's actual width.
// Saved sheets keep their coordinates and the pupil can always add more space.
export function initialInkHeight(marks, width) {
  if (!Number.isFinite(marks) || width <= 0) return undefined;
  const pixels = marks >= 7 ? 550 : marks >= 3 ? 390 : 300;
  return Math.round(Math.min(1500, Math.max(340, pixels * 1000 / width)));
}

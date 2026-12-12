import * as api from '../data/api.js';
import { html } from '../core/dom.js';

export async function loadStudentHomework(previous = {}) {
  const load = (request) => request().then(rows => Array.isArray(rows) ? rows : null, () => null);
  const [fixed, personalised] = await Promise.all([
    previous.fixed ?? load(() => api.studentListFixedHomework()),
    previous.personalised ?? load(() => api.studentListPersonalisedHomework()),
  ]);
  return {
    fixed,
    personalised,
    incomplete: fixed == null || personalised == null,
    rows: [...(fixed || []), ...(personalised || [])].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at)),
  };
}

export function homeworkUnavailable({ fixed, personalised }) {
  const message = fixed == null && personalised == null ? 'Homework is temporarily unavailable.'
    : fixed == null ? 'Standard homework is temporarily unavailable.'
    : 'Personalised homework is temporarily unavailable.';
  return html`<div class="row"><p class="small" role="status">${message}</p>
    <button type="button" class="btn btn--sm" data-retry-homework>Retry homework</button></div>`;
}

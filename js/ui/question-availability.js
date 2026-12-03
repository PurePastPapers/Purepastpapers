import { html } from '../core/dom.js';
import { links } from '../core/links.js';
import { officialResourceUrl } from '../engine/question-resources.js';
import { boardWaitlist } from './board-waitlist.js';

export function assessmentReferences(subject) {
  const references = (subject.assessment_references || []).flatMap(reference => {
    const url = officialResourceUrl(reference.url);
    return url && reference.label ? [{ label: reference.label, url }] : [];
  });
  return references.length ? html`<section class="card stack" aria-label="Official assessment resources">
    <h2 class="card__title">Official assessment resources</h2>
    <ul>${references.map(({ label, url }) => html`<li><a href="${url}" target="_blank" rel="noopener">${label}</a></li>`)}</ul>
  </section>` : '';
}

export function questionAvailabilityNotice(bundle, state, source = 'subject-questions') {
  const { subject } = bundle;
  const resources = html`<p class="row"><a class="btn" href="${links.papers(subject.subject_id)}">Papers and resources</a>${subject.official_url ? html`<a class="btn" href="${subject.official_url}" target="_blank" rel="noopener">${subject.board} assessment resources</a>` : ''}</p>`;
  if (state === 'no-written') return html`<section class="card"><h2>No written exam</h2><p>${subject.no_written_exam}</p>${resources}</section>${assessmentReferences(subject)}`;
  if (state === 'scope-empty') return html`<section class="card"><h2>No questions in this selection</h2><p>This bank has questions, but none are available for the selected tier or modules. Check your selection or use the official resources.</p>${resources}</section>`;
  return html`<section class="card"><h2>Questions coming soon</h2><p>Individual questions and Build a Test are not available for ${subject.subject} yet. You can still use the specification and assessment resources.</p>${resources}</section>${boardWaitlist({ source, board: subject.board, subject: subject.subject, level: subject.level, title: `Get notified about ${subject.subject} questions`, text: 'Leave your email and we’ll let you know when this question bank is available.' })}`;
}

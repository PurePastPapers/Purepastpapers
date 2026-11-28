import { html, isSafeUrl } from '../core/dom.js';
import { links } from '../core/links.js';
import { qualificationCode } from '../engine/paper-identity.js';
import { linkedRef, questionRef } from './question-view.js';

/** Public source identifiers only. Never accept a session, answer, mark or user record. */
export function questionReportDetails(subject, paper, question) {
  const paperId = paper?.paper_id || question.paper_id;
  return {
    kind: 'question',
    board: subject.board || '',
    qualification: qualificationCode(question, subject) || '',
    subject: subject.subject_id,
    paper: paper?.paper_id || question.paper_id || '',
    question: question.question_id,
    reference: question.is_linked_group ? linkedRef(question) : questionRef(question),
    url: `https://purepastpapers.com/${paperId ? links.paper(subject.subject_id, paperId) : links.practice({subject: subject.subject_id})}`,
  };
}

// Lane 2 supplies links.contact(params) only after its receiving route is verified.
export function reportProblemLink(subject, paper, question) {
  if (typeof links.contact !== 'function') return '';
  const href = links.contact(questionReportDetails(subject, paper, question));
  if (!isSafeUrl(href)) return '';
  return html`<a class="btn btn--sm report-problem" href="${href}">Report a problem</a>`;
}

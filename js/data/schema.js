// Validation of question and paper records against the PRD schemas (section 8).
// Pure functions, shared by the Content Studio in the browser and tools/validate-data.mjs.

import { DISTINCT_WORKS, paperWorkChoicesValid } from '../engine/paper-choice.js';
import { officialResourceUrl } from '../engine/question-resources.js';

export const SOURCE_TYPE_VALUES = ['real_past_paper', 'ai_past_paper', 'ai_spec_question', 'predicted_paper'];
export const PAPER_TYPE_VALUES = ['real_past_paper', 'ai_past_paper', 'predicted_paper', 'user_custom_test'];
export const DIFFICULTY_VALUES = ['easy', 'medium', 'hard', 'extra_hard'];

const issue = (level, id, message) => ({ level, id, message });

/**
 * @param {object} question
 * @param {{ specIndex: object, paperIds: Set<string>, subjectId: string }} context
 * @returns {{level: 'error'|'warning', id: string, message: string}[]}
 */
export function validateQuestion(question, { specIndex, paperIds, subjectId }) {
  const id = question.question_id || '(no question_id)';
  const issues = [];
  const error = (message) => issues.push(issue('error', id, message));
  const warning = (message) => issues.push(issue('warning', id, message));

  if (!question.question_id) error('question_id is missing.');
  if (question.subject_id !== subjectId) error(`subject_id should be "${subjectId}".`);
  if (!SOURCE_TYPE_VALUES.includes(question.source_type)) error(`source_type "${question.source_type}" is not one of ${SOURCE_TYPE_VALUES.join(', ')}.`);
  if (!DIFFICULTY_VALUES.includes(question.difficulty)) error(`difficulty "${question.difficulty}" is not one of ${DIFFICULTY_VALUES.join(', ')}.`);
  if (!Number.isInteger(question.marks) || question.marks <= 0) error('marks must be a positive whole number.');
  if (question.estimated_minutes != null && !(question.estimated_minutes > 0)) error('estimated_minutes must be positive.');
  if (typeof question.include_in_custom_pool !== 'boolean') warning('include_in_custom_pool should be true or false (treated as true).');

  if (!Array.isArray(question.primary_spec_points) || !question.primary_spec_points.length) {
    error('primary_spec_points needs at least one spec point.');
  }
  for (const point of question.primary_spec_points || []) {
    if (!specIndex.has(point)) error(`primary spec point "${point}" does not exist.`);
    else if (specIndex.subjectOf(point) !== subjectId) error(`primary spec point "${point}" belongs to another subject (use crossover_spec_points).`);
  }
  for (const point of question.crossover_spec_points || []) {
    if (!specIndex.has(point)) error(`crossover spec point "${point}" does not exist.`);
  }

  if (question.paper_id == null) {
    if (question.source_type !== 'ai_spec_question') warning('paper_id is empty: only standalone AI specification questions normally have no paper.');
  } else if (!paperIds.has(question.paper_id)) {
    error(`paper_id "${question.paper_id}" does not match a paper for this subject.`);
  }

  const content = question.content || {};
  const resources = question.context?.official_resources;
  const externalPrompt = Array.isArray(resources) && resources.some(resource =>
    resource?.kind === 'question_pdf' && officialResourceUrl(resource.url));
  if (!content.question_html && !content.question_image_url && !externalPrompt) error('content needs a question prompt or an official question PDF.');
  const externalScheme = officialResourceUrl(question.provenance?.scheme_source_url);
  if (!content.mark_scheme_html && !content.mark_scheme_image_url && !externalScheme) warning('no mark scheme (mark_scheme_html or mark_scheme_image_url).');
  if (question.context?.official_scheme_required && !externalScheme) error('A required official scheme URL is missing.');

  // A part is an independently marked leaf record. Its parent is a grouping id,
  // not necessarily another assessable question in the bank.
  for (const field of ['parent_question_id', 'part_label']) {
    if (question[field] !== undefined && (typeof question[field] !== 'string' || !question[field].trim())) {
      error(`${field} must be a non-empty string when supplied.`);
    }
  }
  if (question.parent_question_id !== undefined && question.parent_question_id === question.question_id) error('parent_question_id cannot be the question itself.');
  if (question.part_label && !question.parent_question_id) error('part_label needs a parent_question_id to group its original question.');

  if (question.context !== undefined) {
    if (!question.context || typeof question.context !== 'object' || Array.isArray(question.context)) {
      error('context must be an object when supplied.');
    } else {
      if (resources !== undefined && (!Array.isArray(resources) || resources.some(resource =>
        !resource || !officialResourceUrl(resource.url) || typeof resource.label !== 'string' || !resource.label.trim()))) {
        error('context.official_resources must contain labelled HTTPS sources.');
      }
      for (const field of ['shared_stem_html', 'stem_image_url', 'full_question_html', 'full_question_image_url', 'full_question_pdf_url', 'full_scheme_pdf_url']) {
        if (question.context[field] !== undefined && typeof question.context[field] !== 'string') error(`context.${field} must be a string.`);
      }
    }
  }
  if (question.depends_on_question_ids !== undefined) {
    const dependencies = question.depends_on_question_ids;
    if (!Array.isArray(dependencies)) {
      error('depends_on_question_ids must be an array.');
    } else {
      if (dependencies.some((dependency) => typeof dependency !== 'string' || !dependency.trim())) error('depends_on_question_ids must contain non-empty string ids.');
      if (new Set(dependencies).size !== dependencies.length) error('depends_on_question_ids contains duplicate ids.');
      if (dependencies.includes(question.question_id)) error('depends_on_question_ids cannot include the question itself.');
    }
  }
  return issues;
}

/**
 * @param {object} paper
 * @param {{ questionsById: Map<string, object>, subjectId: string }} context
 */
export function validatePaper(paper, { questionsById, subjectId }) {
  const id = paper.paper_id || '(no paper_id)';
  const issues = [];
  const error = (message) => issues.push(issue('error', id, message));
  const warning = (message) => issues.push(issue('warning', id, message));

  if (!paper.paper_id) error('paper_id is missing.');
  if (paper.subject_id !== subjectId) error(`subject_id should be "${subjectId}".`);
  if (!PAPER_TYPE_VALUES.includes(paper.paper_type)) error(`paper_type "${paper.paper_type}" is not one of ${PAPER_TYPE_VALUES.join(', ')}.`);
  if (!paper.title) error('title is missing.');
  if (!(paper.total_marks > 0)) error('total_marks must be positive.');
  if (!(paper.duration_minutes > 0)) error('duration_minutes must be positive.');

  const ids = paper.question_ids || [];
  let marks = 0;
  for (const questionId of ids) {
    const question = questionsById.get(questionId);
    if (!question) error(`question_ids lists "${questionId}", which does not exist.`);
    else marks += question.marks;
  }
  // Optional questions ("answer one of"): the paper total counts one question per choice group.
  // A member is one question id, or an array of unit ids forming one option (AQA Geography
  // options are whole multi-part questions): the total counts the largest option.
  // A paper may carry choice_choose, parallel to choice_groups, with how many options the candidate
  // answers in each group (default 1; AQA GCSE Geography Paper 1 Section C is "answer two of three").
  // The total then counts the best N options of the group.
  // Options may share questions (AQA GCSE Geography June 2022 Paper 2: "Section B, or Question 3 plus one
  // of Questions 4, 5, 6"), so the optional questions are counted once each, then replaced by the best options.
  const groups = Array.isArray(paper.choice_groups) ? paper.choice_groups : [];
  const choose = Array.isArray(paper.choice_choose) ? paper.choice_choose : [];
  if (paper.choice_rule === DISTINCT_WORKS) {
    const options = Array.isArray(groups[0]) ? groups[0] : [];
    if (groups.length !== 1 || choose[0] !== 2 || options.length !== ids.length
      || new Set(options).size !== ids.length || !ids.every(questionId => options.includes(questionId))) {
      error('A distinct-works paper must offer all essay IDs as individual options in one choose-two group.');
    }
    for (const questionId of ids) {
      const question = questionsById.get(questionId);
      const work = question?.work;
      if (!work?.id || !work.title || !['text', 'film'].includes(work.type) || question.marks * 2 !== paper.total_marks) {
        error(`Essay "${questionId}" must have a work ID, title, type and half the paper marks.`);
      }
    }
    if (!ids.some((first, index) => ids.slice(index + 1).some(second => paperWorkChoicesValid([first, second], questionsById)))) {
      error('A distinct-works paper must offer at least one valid pair of works.');
    }
  }
  groups.forEach((group, index) => {
    const members = group
      .map((member) => [...new Set(Array.isArray(member) ? member : [member])].filter((id) => questionsById.has(id)))
      .filter((ids) => ids.length);
    const count = Number.isInteger(choose[index]) && choose[index] > 0 ? Math.min(choose[index], members.length) : 1;
    if (members.length > 1) {
      const sum = (ids) => ids.reduce((total, id) => total + questionsById.get(id).marks, 0);
      const best = members.map(sum).sort((a, b) => b - a).slice(0, count).reduce((total, value) => total + value, 0);
      marks -= sum([...new Set(members.flat())].filter((id) => ids.includes(id))) - best;
    }
  });
  if (ids.length && marks !== paper.total_marks) {
    warning(`question marks add up to ${marks}, but total_marks is ${paper.total_marks} (fine while a paper is only partly extracted).`);
  }
  // A partly indexed paper must say so, or the full-paper gate (isCompletePaper) treats it as
  // complete and a full sitting would be graded against the printed total.
  if (ids.length && marks < paper.total_marks) {
    if (paper.coverage_status !== 'partial') error(`indexed marks (${marks}) are below total_marks: set coverage_status "partial" and available_marks.`);
    else if (paper.available_marks !== marks) error(`available_marks is ${paper.available_marks}, but the indexed questions give ${marks}.`);
  }
  if (paper.coverage_status === 'partial' && !paper.practice_coverage_note && !(paper.excluded_questions || []).length) {
    warning('partial paper has no practice_coverage_note or excluded_questions explaining what is missing.');
  }
  return issues;
}

/** Validates everything for one subject bundle ({ subject, papers, questions, questionsById }). */
export function validateBundle(bundle, specIndex) {
  const subjectId = bundle.subject.subject_id;
  const paperIds = new Set(bundle.papers.map((paper) => paper.paper_id));
  const issues = [];
  const seen = new Set();
  for (const question of bundle.questions) {
    if (seen.has(question.question_id)) issues.push(issue('error', question.question_id, 'duplicate question_id.'));
    seen.add(question.question_id);
    issues.push(...validateQuestion(question, { specIndex, paperIds, subjectId }));
  }
  const byId = new Map(bundle.questions.map((question) => [question.question_id, question]));
  const dependenciesOf = (question) => Array.isArray(question.depends_on_question_ids) ? question.depends_on_question_ids : [];
  for (const question of bundle.questions) {
    for (const dependencyId of dependenciesOf(question)) {
      const dependency = byId.get(dependencyId);
      if (!dependency) issues.push(issue('error', question.question_id, `Dependency "${dependencyId}" is not a question in this subject bundle.`));
      else if (dependency.paper_id !== question.paper_id) issues.push(issue('error', question.question_id, `Dependency "${dependencyId}" belongs to a different paper.`));
    }
  }
  // Mark actual cycle participants rather than every record which reaches a
  // cycle, so an editor gets the ids whose relationship needs correction.
  const state = new Map(); // 1 = on the active path, 2 = fully visited
  const cyclic = new Set();
  for (const id of byId.keys()) {
    if (state.has(id)) continue;
    // Iterative traversal also handles large imports without a recursive call
    // stack proportional to the length of the dependency chain.
    const path = [{ id, next: 0, dependencies: dependenciesOf(byId.get(id)) }];
    state.set(id, 1);
    while (path.length) {
      const frame = path[path.length - 1];
      if (frame.next === frame.dependencies.length) {
        state.set(frame.id, 2);
        path.pop();
        continue;
      }
      const dependencyId = frame.dependencies[frame.next++];
      if (!byId.has(dependencyId)) continue;
      if (state.get(dependencyId) === 1) {
        const start = path.findIndex((entry) => entry.id === dependencyId);
        for (const member of path.slice(start)) cyclic.add(member.id);
      } else if (!state.has(dependencyId)) {
        state.set(dependencyId, 1);
        path.push({ id: dependencyId, next: 0, dependencies: dependenciesOf(byId.get(dependencyId)) });
      }
    }
  }
  for (const id of cyclic) issues.push(issue('error', id, 'depends_on_question_ids contains a dependency cycle.'));
  for (const paper of bundle.papers) issues.push(...validatePaper(paper, { questionsById: bundle.questionsById, subjectId }));
  return issues;
}

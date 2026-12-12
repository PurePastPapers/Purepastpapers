// Adding a subject and editing its settings. Shared by My subjects and the subject page, so
// both open the same window, save the same preferences (`preferences.tiers[subject_id]` for a
// tiered GCSE) and tick learned topics for the tier the student chose. Subjects with module
// routes (Further Maths) also save `preferences.moduleRoutes[subject_id]` and tick only the
// chosen route's points.

import * as api from '../data/api.js';
import { getBundle, specIndex } from '../data/content-repository.js';
import { isTiered, tierLeaves } from '../engine/tiers.js';
import { coverageDialog } from './coverage-dialog.js';
import { saveModuleChoice } from './module-scope.js';
import { hasSetTexts } from '../engine/set-texts.js';
import { saveTextChoice } from './set-text-scope.js';
import { scopeBundle, tierLearningCounts } from './student.js';
import { saveSubjectSettings } from './subject-colours.js';
import { familyKey } from '../engine/subject-catalogue.js';
import { subjectDialog } from './subject-dialog.js';
import { getSubjects } from '../data/content-repository.js';
import { allowedSpecs, boardAllowed, schoolBoards } from '../data/school-boards.js';
import { toast } from './ui.js';

/**
 * Null when the pupil's school allows this subject; otherwise the sentence to show them, naming
 * the board(s) their school's senior leaders chose for the course (schools step 4).
 */
export async function schoolBoardRefusal(subject) {
  const rules = await schoolBoards();
  if (boardAllowed(rules, subject)) return null;
  const all = await getSubjects();
  const names = [...allowedSpecs(rules, subject)].map((id) => all.find((s) => s.subject_id === id))
    .filter(Boolean).map((s) => `${s.board} ${s.spec_code}`);
  return `${rules.school} uses ${names.join(' or ') || 'a different exam board'} for ${subject.level} ${subject.subject.replace(/\s+[A-Z]$/, '')}. Add that instead.`;
}

/**
 * The boards a pupil can pick between for this subject: every specification at the same level
 * with the same subject name, that their school allows and that they have not already added.
 * `keep` stays in the list even when enrolled (the subject being edited).
 */
export async function boardChoices(subject, { keep = null } = {}) {
  const [all, rules] = await Promise.all([getSubjects(), schoolBoards()]);
  const enrolled = new Set(api.getProgress().enrolled_subjects);
  const family = familyKey(subject);
  const choices = all.filter((other) => familyKey(other) === family
    && (other.subject_id === keep || (!enrolled.has(other.subject_id) && boardAllowed(rules, other))));
  return choices.length ? choices : [subject];
}

/** What the window needs for one board: counts, papers and questions from its bundle. */
async function addInfo(subject, initialTier = null) {
  const bundle = subject.has_written_exam ? await getBundle(subject.subject_id).catch(() => null) : null;
  const learned = api.learnedSet();
  const textbookMode = Boolean(bundle?.textbooks && api.getProgress().preferences[`coveredView:${subject.subject_id}`] !== 'official');
  const scoped = bundle ? scopeBundle(bundle) : null;
  const allLeaves = scoped ? scoped.scopeLeaves || specIndex.subjectLeaves(subject.subject_id) : [];
  const learningIds = textbookMode ? bundle.textbooks.ids : allLeaves;
  return {
    subject,
    bundle,
    textbookMode,
    learningIds,
    leaves: learningIds.length,
    learningUnit: textbookMode ? 'textbook sections' : 'spec points',
    coveredCount: learningIds.filter((id) => learned.has(id)).length,
    initialTier,
    papers: bundle?.papers || null,
    tierCounts: bundle && !textbookMode ? tierLearningCounts(subject, learned) : null,
    spec: bundle?.spec || null,
    questions: bundle?.questions || null,
  };
}

/** Saves a confirmed "Add" choice for one board: enrol, route/texts, settings, learned topics. */
async function saveNewBoard(info, choice) {
  const { subject, bundle, textbookMode, learningIds } = info;
  await api.setEnrolled(subject.subject_id, true);
  // Save the route or set texts first, so "covered everything" and the topic list use them.
  if (choice.modules) await saveModuleChoice(subject.subject_id, choice.modules);
  if (choice.texts) await saveTextChoice(subject.subject_id, choice.texts);
  const routed = (choice.modules || choice.texts) && bundle ? scopeBundle(bundle) : null;
  await saveSubjectSettings(subject.subject_id, { swatch: choice.swatch, target: choice.target, tier: choice.tier });
  const tier = isTiered(subject) ? choice.tier || null : null;
  if (choice.learned === 'all') {
    if (textbookMode) {
      await api.setTextbookLearned(learningIds, true);
      await api.setPreference(`coveredView:${subject.subject_id}`, 'textbook');
    } else await api.setLearned(routed?.scopeLeaves || tierLeaves(specIndex, subject.subject_id, tier), true);
  }
  if (choice.learned === 'tick' && bundle) {
    const selected = await coverageDialog({ bundle: routed || bundle, tier });
    if (selected) {
      if (selected.official.added.length) await api.setLearned(selected.official.added, true);
      if (selected.official.removed.length) await api.setLearned(selected.official.removed, false);
      if (selected.textbook.added.length) await api.setTextbookLearned(selected.textbook.added, true);
      if (selected.textbook.removed.length) await api.setTextbookLearned(selected.textbook.removed, false);
      await api.setPreference(`coveredView:${subject.subject_id}`, selected.organisation);
    }
  }
}

/**
 * Opens the "Add <subject>" window and, when confirmed, enrols the student and saves colour,
 * tier and target grade. "I've covered everything" ticks only the chosen tier's points.
 * When the subject is offered by several boards the window asks for the board first;
 * `board: false` leaves it unchosen (catalogue card), otherwise `subject`'s board is preselected.
 * `subjectIds` narrows the available boards to the catalogue's filtered specifications.
 * @returns {Promise<object|false>} the subject added (on the board picked), or false
 */
export async function addSubject(subject, { initialTier = null, board = true, subjectIds = null } = {}) {
  const available = await boardChoices(subject);
  const boards = subjectIds ? available.filter((choice) => subjectIds.has(choice.subject_id)) : available;
  if (!boards.length) return false;
  const preselect = board || boards.length === 1 ? (boards.find((s) => s.subject_id === subject.subject_id) || (boards.length === 1 ? boards[0] : null)) : null;
  if (boards.length === 1) {
    const refusal = await schoolBoardRefusal(boards[0]);
    if (refusal) { toast(refusal, { type: 'error', timeout: 7000 }); return false; }
  }
  const infos = new Map();
  const load = async (s, tier = null) => {
    if (!infos.has(s.subject_id)) infos.set(s.subject_id, await addInfo(s, tier));
    return infos.get(s.subject_id);
  };
  const first = preselect ? await load(preselect, initialTier) : { subject: null };
  const choice = await subjectDialog({ mode: 'add', boards, loadBoard: (s) => load(s, s.subject_id === subject.subject_id ? initialTier : null), ...first });
  if (!choice) return false;
  const info = await load(boards.find((s) => s.subject_id === choice.subjectId));
  await saveNewBoard(info, choice);
  return info.subject;
}

/**
 * Opens the "Edit <subject>" window and saves the result. Changing the tier never touches
 * learned ticks, attempts or history: the other tier's ticks are only hidden. Switching board
 * adds the other board's subject and removes this one; all progress on this board is kept.
 * @returns {Promise<object|false>} the subject now studied (the new board when switched), or false
 */
export async function editSubject(subject) {
  const editInfo = async () => {
    let papers = null;
    let tierCounts = null;
    let spec = null;
    if (subject.module_routes && subject.has_written_exam) spec = (await getBundle(subject.subject_id).catch(() => null))?.spec || null;
    if (isTiered(subject) && subject.has_written_exam) {
      const bundle = await getBundle(subject.subject_id).catch(() => null);
      papers = bundle?.papers || null;
      if (bundle && !bundle.textbooks) tierCounts = tierLearningCounts(subject);
    }
    const questions = hasSetTexts(subject) && subject.has_written_exam ? (await getBundle(subject.subject_id).catch(() => null))?.questions || null : null;
    return { subject, papers, tierCounts, spec, questions };
  };
  const boards = await boardChoices(subject, { keep: subject.subject_id });
  const infos = new Map([[subject.subject_id, await editInfo()]]);
  const load = async (s) => {
    if (!infos.has(s.subject_id)) infos.set(s.subject_id, await addInfo(s));
    return infos.get(s.subject_id);
  };
  const choice = await subjectDialog({ mode: 'edit', boards, loadBoard: load, ...infos.get(subject.subject_id) });
  if (!choice) return false;
  if (choice.subjectId !== subject.subject_id) {
    const refusal = await schoolBoardRefusal(boards.find((s) => s.subject_id === choice.subjectId));
    if (refusal) { toast(refusal, { type: 'error', timeout: 7000 }); return false; }
    const info = await load(boards.find((s) => s.subject_id === choice.subjectId));
    await saveNewBoard(info, choice);
    await api.setEnrolled(subject.subject_id, false);
    return info.subject;
  }
  if (choice.texts) await saveTextChoice(subject.subject_id, choice.texts);
  await saveSubjectSettings(subject.subject_id, { swatch: choice.swatch, target: choice.target, tier: choice.tier });
  // Changing route never touches learned ticks: other modules' ticks are only hidden.
  if (choice.modules) await saveModuleChoice(subject.subject_id, choice.modules);
  return subject;
}

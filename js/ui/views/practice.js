// Customisable Practice (PRD 4.1–4.3).
// The timed test builder and the individual-question browser share the subject's question bank.
// Everything here draws from the unified question pool through the filtering engine, so a
// student is never given a question that needs a topic they have not marked as learned.

import {
  APP, DEFAULT_TEST_MINUTES, DIFFICULTIES, LIMITS, MARK_BANDS, MIXED, PRACTICE_MODES, TEST_DURATIONS,
} from '../../config/app.config.js';
import { enabledSourceTypes, isEnabled } from '../../config/phases.js';
import { $, html, on, setHtml } from '../../core/dom.js';
import { debounce, fmtMinutes, fmtRelative, plural, sum, uid } from '../../core/utils.js';
import * as api from '../../data/api.js';
import * as accountDrafts from '../../data/account-drafts.js';
import { batteryChargeQuestionId, batteryEnergyQuestionId, batteryPrerequisite } from '../../data/ai-marking-follow-through.js';
import { aiMarkingAnswerLimit, aiMarkingCandidate, aiMarkingCoverage, aiMarkingUnavailableReason, requestAiMarking, requestAiMarkingCatalogue } from '../../data/ai-marking.js?v=synergy-review-1';
import { getCurriculum, specIndex } from '../../data/content-repository.js';
import { createSession } from '../../data/sessions.js';
import { createStudyFilters } from '../../engine/study-filters.js';
import { countByNode, filterQuestionCards, filterQuestions } from '../../engine/filter-engine.js';
import { latestByQuestion } from '../../engine/analytics.js';
import { resolvePracticeMode, testEntries, testPool } from '../../engine/practice-modes.js';
import { buildTest, findSwap, minutesOf, orderTest } from '../../engine/test-builder.js';
import { extraTimeOf, withExtraTime } from '../../engine/extra-time.js';
import { collapseLocked, expandLinkedIds, groupEntry, linkGroups, restoreBranchDrafts, restorePracticeSelection, retiredLinkedMembers } from '../../engine/linked-parts.js';
import { practiceFormulaeLinks, practiceReferencePanel } from '../assessment-resources.js';
import { questionAvailabilityNotice } from '../question-availability.js';
import { wireBoardWaitlist } from '../board-waitlist.js';
import { doodle } from '../doodles.js';
import { icon } from '../icons.js';
import { aiFeedbackRecord, aiMarkingHeading, aiMarkingIntro, aiMarkingLookupError, aiSuggestionBlock } from '../ai-feedback.js?v=ai-marking-saved-3';
import { linkedIntro, linkedNote, linkedPartBody, linkedReferences, linkedPartLabel, linkedRef, linkedSpagSource, linkedUses, markSchemeBody, marksPill, questionBody, questionMeta, questionRef, questionSnippet } from '../question-view.js';
import { mistakeSlot } from '../mistakes.js';
import { mountSpecTree } from '../spec-tree.js';
import { mountCurriculumSelector } from '../curriculum-selector.js';
import { topicOrganisationControl } from '../topic-organisation.js';
import { loadStudent, practiceModes, practicePool, startQuestionSet, subjectPills } from '../student.js';
import { saveSubjectSettings, scStyle, tintPage } from '../subject-colours.js';
import { questionsForScience, scienceLeaves, sciencesOf, specForScience, validScience } from '../../engine/sciences.js';
import { isTiered, questionsForTier, savedTier, searchTierIntent, specForTier, tierLeaves, tierRequired, validTier } from '../../engine/tiers.js';
import { zoomButton } from '../zoom.js';
import { hasExaminerReport, loadReportIndex, reportLabel, reportPanel, reportQuestionLabel, revealPanel } from '../../data/examiner-reports.js';
import { observeQuestionLayouts, tidyQuestionImages } from '../question-fit.js';
import { choiceOnlyAnswer, initialInkHeight, isChoiceOnly, writtenAnswer } from '../answer-editor.js?v=1';
import { bindMarkPickers, markPicker } from '../mark-picker.js';
import { banner, difficultyBadge, emptyState, openModal, pageHead, toast } from '../ui.js';
import { links, routeOf } from '../../core/links.js?v=exported-tests-1';
import { eligibleQualificationCodes, levelLabel } from '../../engine/paper-identity.js';
import { classUrl, homeworkSnapshot, openSetHomeworkDialog } from '../homework-setup.js?v=homework-manage-1';
import { moduleScopeBanner } from '../module-scope.js';
import { homeworkRole, setAsHomework, taughtSubjects } from '../teacher-homework-draft.js';
import { setTextBanner } from '../set-text-scope.js';
import { createTestSnapshot, resolveTestSnapshot } from '../../engine/test-snapshot.js?v=20261211-pdflines';
import { createInkEditor, inkStrokeCount, renderInkPreview, transferPencilStroke, whenInkIdle } from '../ink-editor.js?v=paper-ink-1-answer-editor-1';
import { createPracticeInkSnapshot } from '../ai-ink-snapshot.js?v=marking-ink-2';
import { MAX_PAGES, filesToPages, loadPaperAnswers, paperMarkingImage, practiceKey, savePaperAnswer } from '../../data/paper-answers.js?v=paper-answers-1';
import { attachButton, attachHint, createFilePicker, hydrateRecordImages, openPaperViewer, paperPanel } from '../paper-answer.js?v=paper-answers-1';

/** Question sources. The AI options unlock with AI practice papers (phases.js) for subjects that have AI questions. */
const SOURCE_CHOICES = [
  { id: 'official', label: 'Past-paper practice', types: ['real_past_paper'],
    hint: 'Original past-paper questions and official sample assessments.' },
  { id: 'ai', label: 'AI questions', types: ['ai_past_paper', 'ai_spec_question'], feature: 'aiPastPapers',
    hint: 'AI-written questions modelled on real past-paper questions, each with a full mark scheme. They are labelled AI-written and are not from the exam board.' },
  { id: 'both', label: 'Both', types: ['real_past_paper', 'ai_past_paper', 'ai_spec_question'], feature: 'aiPastPapers',
    hint: 'Official and AI-written questions together. AI-written questions are always labelled.' },
];

const SORTS = {
  newest: 'Newest first',
  oldest: 'Oldest first',
  spec: 'Specification order',
  marks_asc: 'Marks: low to high',
  marks_desc: 'Marks: high to low',
  difficulty: 'Difficulty',
};

const PROGRESS_FILTERS = { unmarked: 'Not tried yet', answered: 'Answered, not marked', marked: 'Marked', lost: 'Lost marks', full: 'Full marks' };

const TEST_MARKS = [20, 30, 50, 80, 100];
const TEST_ORDERS = { easy: 'Easiest first', hard: 'Hardest first', topic: 'By topic', paper: 'By paper', custom: 'My order' };

const defaults = () => ({
  mode: null,
  source: 'official',
  focus: null, // null = unrestricted; [] = no selected points
  textbookFocus: null,
  testFocus: null,
  testTextbookFocus: null,
  testFocusVersion: 0,
  topicOrganisation: null,
  difficulties: [],
  qualifications: [],
  bands: [],
  markMin: '',
  markMax: '',
  statuses: [],
  // null = automatic: on when the student has ticked topics in this view.
  learnedOnly: null,
  coveredDefaultVersion: 1,
  search: '',
  study: {},
  sort: 'newest',
  shuffled: false,
  markStatuses: [],
  selectionMode: 'crossover',
  focusMode: 'any',
  focusScope: 'primary',
  rangeFrom: '',
  rangeTo: '',
  year: '',
  years: [],
  series: '',
  tier: '',
  science: '',
  paper: '',
  sampleMode: 'all',
  page: 1,
  minutes: DEFAULT_TEST_MINUTES,
  difficulty: 'mixed',
  // Test builder edits (Dec 2026): fill to a time or a marks target, then change the test by hand.
  testTarget: 'minutes', // 'minutes' | 'marks'
  testMarks: 50,
  testOrder: 'easy', // 'easy' | 'hard' | 'topic' | 'paper' | 'custom'
  testPinned: [],
  testEdit: null, // { key, ids, timeLimit } while the hand edits belong to the current settings
  testTitle: '',
  preferUnseen: true,
  prioritiseWeak: false,
  seed: Math.floor(Math.random() * 1e9),
  selected: [],
  selectionVersion: 1,
  closedQuestions: [],
  schemeQuestions: [],
  reportQuestions: [],
  contextQuestions: [],
  referenceQuestions: [],
  drafts: {},
  stopwatch: false,
  showTree: true,
  curriculum: {},
});

const toggle = (list, value) => (list.includes(value) ? list.filter((item) => item !== value) : [...list, value]);

let pendingChoiceFocus;


// Questions whose official stimulus (e.g. a listening recording) is not public are kept out of
// practice. Say so, with the board's reason, so a near-empty bank is not a mystery.
function unavailableStimulusBanner(bundle, links) {
  const held = bundle.questions.filter((question) => question.context?.required_stimulus_unavailable);
  if (!held.length) return '';
  const reasons = [...new Set(held.map((question) => question.context.required_stimulus_unavailable))];
  const board = bundle.subject.board || 'the exam board';
  const reason = held.some((question) => /recording/i.test(question.context.required_stimulus_unavailable))
    ? `They need ${board}'s listening recordings, which are not public. Use the official papers with your teacher's copy of the recordings.`
    : reasons.length === 1 ? reasons[0] : 'The original materials they need could not be included.';
  return banner(html`${plural(held.length, 'question')} from this subject's papers ${held.length === 1 ? 'is' : 'are'} not in practice. ${reason} <a href="${links.papers(bundle.subject.subject_id, 'real_past_paper')}">See them in Past papers</a>.`, { type: 'warn' });
}

export async function mount(element, context) {
  const choiceFocus = pendingChoiceFocus;
  pendingChoiceFocus = undefined;
  context.setTitle('Practice');
  const user = api.currentUser();
  if (!user && context.query.starter === '1') {
    const starter = await import('./starter-question.js');
    return starter.mount(element, context.query.subject);
  }
  const requested = context.query.subject;
  // Teacher mode (?homework=<class id>): a staff account builds a test or picks questions
  // for a class. The teacher's own progress filters are hidden, and starting becomes
  // "Set as homework". Anyone else gets ordinary Practice.
  let teacherClass = null;
  if (context.query.homework && user && requested) {
    try { if (await api.isTeacher()) teacherClass = await api.teacherClass({ class_id: context.query.homework }); } catch { teacherClass = null; }
  }
  const teaching = Boolean(teacherClass);
  // Outside teacher mode, teacher accounts can also set what they choose as homework.
  // Teachers get Set as homework in place of starting; administrators get both. Pupils: neither.
  const hwRole = teaching || !user ? 'none' : await homeworkRole();
  const canSetHw = hwRole !== 'none';
  const canStart = hwRole !== 'teacher';
  // Answer boxes, marking and attempt tags are for pupils; teachers only browse and pick.
  const pupilTools = !teaching && canStart;
  // The teacher version lists the subjects the teacher teaches; pupils see the subjects they study.
  const taught = teaching || !user ? null : await taughtSubjects();
  const subjectIds = taught ?? api.getProgress().enrolled_subjects;
  const [student] = await Promise.all([
    loadStudent(requested ? [...subjectIds, requested] : subjectIds),
    loadReportIndex(),
  ]);
  const { progress, bundles, latest } = student;
  const availability = new Map([...bundles].map(([id, bundle]) => [id, practiceModes(bundle)]));
  const enrolled = subjectIds.filter(id => availability.get(id)?.modes.length).map(id => bundles.get(id));
  const explicit = bundles.get(requested);
  const bundle = explicit
    ? explicit
    : !user && requested
      ? null
      : enrolled.find((candidate) => candidate.subject.subject_id === progress.preferences.lastSubject) || enrolled[0];
  const teacherHref = (path = '') => `#/teacher/class/${encodeURIComponent(teacherClass.id)}${path}`;
  const head = (crumb) => teaching ? html`<div class="hw-banner" role="note"><div><b>Teacher mode:</b> setting homework for <b>${teacherClass.name}</b>.
      ${context.query.mode === 'timed_test' ? html`Build the test, then press <b>Set as homework</b>.` : html`Tick the questions you want, then press <b>Set as homework</b>.`} Open a mark scheme to see what a question rewards.</div>
      <a class="btn btn--sm" href="${teacherHref('/homework')}">Back to Set homework</a></div>
    ${pageHead({
      title: context.query.mode === 'timed_test' ? 'Build a test' : 'Pick questions',
      sub: html`<span class="hand">for ${teacherClass.name} homework</span>`,
      crumbs: [{ label: 'Teacher terminal', href: '#/teacher' }, { label: teacherClass.name, href: teacherHref() }, { label: 'Set homework', href: teacherHref('/homework') }],
    })}` : html`${pageHead({
      title: 'Find questions',
      sub: 'Browse questions or build a test',
      crumbs: [{ label: 'Home', href: links.home() }, { label: 'Practice', href: links.practice() }, ...(crumb ? [{ label: crumb }] : [])],
    })}`;

  if (!bundle) {
    if (!user && element.isConnected) {
      const browse = links.subjects({ browse: 1, mode: context.query.mode });
      return context.navigate(routeOf(browse), { replace: true });
    }
    setHtml(
      element,
      html`${head()}${taught ? emptyState({
        iconName: 'cap',
        title: 'Choose the subjects you teach',
        text: 'Build a test lists questions from the subjects you teach.',
        action: html`<a class="btn btn--primary" href="${links.account()}">Choose subjects</a>`,
      }) : emptyState({
        iconName: 'cap',
        title: 'Add a subject first',
        text: 'Practice is built from the subjects you study and the topics you have ticked as learned.',
        action: html`<a class="btn btn--primary" href="${links.subjects()}">Choose subjects</a>`,
      })}`,
    );
    return;
  }

  if (!availability.get(bundle.subject.subject_id)?.modes.length) {
    setHtml(element, html`${head(bundle.subject.subject)}${unavailableStimulusBanner(bundle, links)}${questionAvailabilityNotice(bundle, bundle.subject.has_written_exam === false ? 'no-written' : 'empty', 'practice-empty')}`);
    return wireBoardWaitlist(element);
  }

  const { subject, spec, textbooks } = bundle;
  // Paper choices name their level when the subject holds AS and A-Level papers.
  const paperOptionLabel = (paper) => {
    const level = levelLabel(paper, subject, bundle.papers);
    return level && !paper.title.split(/[\s·:]+/).includes(level) ? `${level} · ${paper.title}` : paper.title;
  };
  const subjectId = subject.subject_id;
  const { modes } = availability.get(subjectId);
  const mode = resolvePracticeMode(availability.get(subjectId), context.query.mode);
  const switchSubject = (id) => links.practice({ subject: id, mode: resolvePracticeMode(availability.get(id), mode) });
  const hasExports = () => api.exportedTests().some(test => test.subject_id === subjectId);
  const exportedTestsLink = () => html`<a class="btn btn--sm" href="${links.exportedTests({ subject: subjectId })}"
    data-exported-tests ${hasExports() ? '' : 'hidden'}>Exported tests</a>`;
  // Teachers browse their subjects without saving study settings (tier, last subject) to their account.
  const isEnrolled = !taught && subjectIds.includes(subjectId);
  const subjects = subjectIds.includes(subjectId) ? enrolled : [...enrolled, bundle];
  // Subjects whose scored units carry a reviewed introduced_year use it for the
  // Year 12 / Year 13-only filters, and treat Year 13 as cumulative.
  const unitContentYears = subject.content_year_source === 'introduced_year';
  const qualificationOptions = (subject.qualifications || []).filter(({ code }) => !bundle.scope || bundle.scope.levels.includes(code));
  const showTestQualifications = bundle.scope || bundle.papers.some(paper => paper.eligible_qualification_codes?.length > 1);
  const qualificationLabel = (code) => {
    const option = qualificationOptions.find((item) => item.code === code);
    return option ? `${option.label} papers` : `${code} papers`;
  };
  const curriculum = await getCurriculum(subjectId);
  let curriculumPoints = null;
  if (isEnrolled && progress.preferences.lastSubject !== subjectId) api.setPreference('lastSubject', subjectId);

  // ── tiers (owner request 2026-11-19) ──
  // A tiered GCSE starts on the student's saved tier. A science with no saved tier asks for one
  // before showing questions. The visible Tier control can switch to the other tier or both
  // tiers for this browser tab only; it never changes the saved tier.
  const tiered = isTiered(subject);
  const savedSubjectTier = savedTier(subject, progress);
  const linkedTier = !user || !isEnrolled ? validTier(subject, context.query.tier) : null;
  const linkedBothTiers = !user && context.query.tier === 'both';
  const tierPref = linkedBothTiers ? '' : linkedTier || savedSubjectTier || '';
  if (tiered && tierRequired(subject) && !tierPref && !linkedBothTiers) {
    tintPage(subject);
    setHtml(
      element,
      html`${head(subject.subject)}
        <div class="stack stack--lg" style="${scStyle(subject)}">
          ${subjectPills(subjects, subjectId, switchSubject, taught ? links.account() : undefined)}
          ${hasExports() ? html`<div class="row">${exportedTestsLink()}</div>` : ''}
          <section class="card ruled tier-prompt" data-tier-prompt>
            <h2 class="card__title">Choose Foundation or Higher for ${subject.subject}</h2>
            <p class="muted">Questions and tests are built from one tier’s papers. ${isEnrolled ? 'Choose yours to start. You can change it later in the subject’s settings.' : 'Choose a tier to browse this subject.'}</p>
            <div class="row row--tight">${subject.tiers.map((tier) => html`<button type="button" class="btn" data-save-tier="${tier}">${tier}</button>`)}</div>
          </section>
        </div>`,
    );
    on(element, 'click', '[data-save-tier]', async (event, button) => {
      const tier = validTier(subject, button.dataset.saveTier);
      if (!user || !isEnrolled) return context.navigate(routeOf(links.practice({ ...context.query, subject: subjectId, tier })), { replace: true });
      await saveSubjectSettings(subjectId, { tier });
      context.refresh();
    });
    return;
  }
  const tierOverrideKey = `${APP.storageNamespace}:practice-tier:${subjectId}`;
  const readTierOverride = () => {
    try {
      const saved = JSON.parse(sessionStorage.getItem(tierOverrideKey) || 'null');
      return saved && saved.pref === tierPref && (saved.tier === '' || validTier(subject, saved.tier)) ? saved.tier : null;
    } catch {
      return null;
    }
  };
  const writeTierOverride = (tier) => {
    try {
      if (tier === null) sessionStorage.removeItem(tierOverrideKey);
      else sessionStorage.setItem(tierOverrideKey, JSON.stringify({ pref: tierPref, tier }));
    } catch {
      /* not essential */
    }
  };

  // ── state (kept for the browser tab, so filters survive opening a question and coming back) ──
  const storageKey = `${APP.storageNamespace}:practice:${user?.user_id || 'guest'}:${subjectId}${teaching ? ':teacher' : ''}`;
  let state = { ...defaults(), mode };
  const storage = user ? localStorage : sessionStorage;
  try {
    const saved = JSON.parse(storage.getItem(storageKey) || '{}');
    // Covered topics became the default in Nov 2026. Filters saved before then
    // had it off by default, so those return to the automatic setting once.
    if (saved.coveredDefaultVersion !== 1) { delete saved.learnedOnly; delete saved.testFocusVersion; }
    state = { ...state, ...saved, mode, coveredDefaultVersion: 1, selectionVersion: saved.selectionVersion || 0 };
  } catch {
    /* start from defaults */
  }
  let moduleScopeChanged = false;
  if (bundle.scope) {
    const moduleScopeKey = JSON.stringify([...bundle.scope.modules].map(([level, modules]) => [level, [...modules].sort()]));
    moduleScopeChanged = state.moduleScopeKey !== moduleScopeKey;
    state.moduleScopeKey = moduleScopeKey;
    state.qualifications = state.qualifications.filter((code) => qualificationOptions.some((option) => option.code === code));
    if (state.paper && !bundle.papers.some((paper) => paper.paper_id === state.paper)) state.paper = '';
    if (moduleScopeChanged) {
      state.testFocusVersion = 0;
      state.page = 1;
    }
  }
  // Preserve a previously saved single-year selection.
  if (!Array.isArray(state.years)) state.years = [];
  if (state.year && !state.years.length) state.years = [String(state.year)];
  state.year = '';
  // A tiered GCSE starts on the tier chosen when the subject was added (subject settings):
  // every visit starts there unless this tab switched tier on purpose. Changing the saved tier
  // drops that switch, so the new tier is the default for every later visit and test.
  if (tiered) {
    const override = !user && (linkedTier || linkedBothTiers) ? null : readTierOverride();
    state.tier = override ?? tierPref;
    state.tierPref = tierPref;
  } else if ((state.tierPref ?? '') !== tierPref) { state.tier = tierPref; state.tierPref = tierPref; }
  // The tier whose spec points are shown (null = every point).
  const viewTier = tiered ? validTier(subject, state.tier) : null;
  // Combined Science: '' = all three sciences, or one science's section, questions and papers.
  const sciences = sciencesOf(subject);
  state.science = validScience(subject, state.science) || '';
  const viewScience = state.science || null;
  const tierSpec = specForScience(specForTier(spec, viewTier), viewScience);
  const save = () => {
    try {
      storage.setItem(storageKey, JSON.stringify(state));
    } catch {
      /* not essential */
    }
  };

  state.sort = ({ paper: 'paper_order', marks: 'marks_asc', 'marks-desc': 'marks_desc' })[state.sort] || state.sort;
  if (state.sort === 'shuffle') { state.shuffled = true; state.sort = 'newest'; }
  if (!SORTS[state.sort]) state.sort = 'newest';
  if (!['strict', 'crossover'].includes(state.selectionMode)) state.selectionMode = 'strict';
  // Bring forward the old single progress filter without changing saved attempts.
  if (!Array.isArray(state.markStatuses)) state.markStatuses = [];
  if (state.markStatus && PROGRESS_FILTERS[state.markStatus] && !state.markStatuses.length) state.markStatuses = [state.markStatus];
  state.markStatuses = [...new Set(state.markStatuses)].filter((id) => PROGRESS_FILTERS[id]);
  if (teaching) {
    // Homework is built from the whole bank, never from the teacher's own history.
    Object.assign(state, { markStatuses: [], learnedOnly: false, preferUnseen: false, prioritiseWeak: false, stopwatch: false });
  } else if (!pupilTools && user) {
    // Teachers get no Progress filter or covered-topics switch, so neither may narrow the list.
    Object.assign(state, { markStatuses: [], learnedOnly: false });
  }
  delete state.markStatus;
  if (!state.drafts || typeof state.drafts !== 'object') state.drafts = {};
  if (!state.inkOpen || typeof state.inkOpen !== 'object') state.inkOpen = {};
  const inkIdentityKey = `${APP.storageNamespace}:ink-attempts:${user?.user_id || 'guest'}`;
  if (!state.inkAttempts || typeof state.inkAttempts !== 'object') {
    try {
      const persistedInkIds = JSON.parse(localStorage.getItem(inkIdentityKey) || '{}');
      state.inkAttempts = persistedInkIds.attempts || persistedInkIds;
      state.inkGroups ||= persistedInkIds.groups || {};
    } catch { state.inkAttempts = {}; }
  }
  if (!state.inkGroups || typeof state.inkGroups !== 'object') state.inkGroups = {};
  // Which handwriting record belongs to which box is also kept on the account, so another
  // device opens the same handwriting instead of starting a blank page.
  const persistInkIds = () => {
    const ids = { attempts: state.inkAttempts, groups: state.inkGroups };
    localStorage.setItem(inkIdentityKey, JSON.stringify(ids));
    accountDrafts.save(`${draftPrefix}~ink`, ids);
  };
  if (!state.inkSaved || typeof state.inkSaved !== 'object') state.inkSaved = {};
  // Which go is open on each question is chosen fresh on each visit (the "done this before?" popup).
  state.goes = {};
  // A draft already saved into an attempt is dropped, so the box starts empty for a new go. A draft
  // typed after the newest attempt (not saved yet) is kept: leaving the page and coming back, for
  // example after opening the mark scheme PDF, must not lose it.
  const newestAttemptAt = (id) => api.attemptsFor(id.includes(':') ? id.slice(id.lastIndexOf(':') + 1) : id).reduce((latest, attempt) => {
    const times = [attempt.edited_at, attempt.updated_at, attempt.answered_at, attempt.timestamp].filter(Boolean);
    return times.reduce((most, time) => (time > most ? time : most), latest);
  }, '');
  // Unfinished typed answers also live on the account (signed-in cloud accounts), one row per box.
  const draftPrefix = `practice:${subjectId}:`;
  const accountDraftKey = (id) => `${draftPrefix}${id}`;
  const spentDrafts = [];
  if (user) for (const [id, draft] of Object.entries(state.drafts)) {
    const newest = newestAttemptAt(id);
    if (!newest) continue;
    if (!draft?.typed_at || draft.typed_at <= newest) { delete state.drafts[id]; spentDrafts.push([id, newest]); }
  }
  for (const [id, newest] of spentDrafts) accountDrafts.remove([accountDraftKey(id)], { olderThan: newest });
  // Boxes whose answer was carried over from another device on this visit.
  const pickedUp = new Map();
  let lastTyped = null;
  let draftStatus = { state: 'idle' };
  if (!state.branchDraftVersion) {
    restoreBranchDrafts(state.drafts, bundle.questionsById);
    state.branchDraftVersion = 1;
  }
  if (!Array.isArray(state.schemeQuestions)) state.schemeQuestions = state.showScheme && state.openQuestion ? [state.openQuestion] : [];
  if (!Array.isArray(state.closedQuestions)) state.closedQuestions = [];
  if (!Array.isArray(state.reportQuestions)) state.reportQuestions = [];
  delete state.openQuestions;
  delete state.openQuestion;
  if (!Array.isArray(state.contextQuestions)) state.contextQuestions = [];
  if (!Array.isArray(state.referenceQuestions)) state.referenceQuestions = [];
  if (state.textbookFocus !== null && !Array.isArray(state.textbookFocus)) state.textbookFocus = null;
  if (textbooks) { state.curriculum.bookId = ''; state.curriculum.chapterId = ''; }
  if (!['any', 'all'].includes(state.focusMode)) state.focusMode = 'any';
  if (!['primary', 'primary_and_crossover'].includes(state.focusScope)) state.focusScope = 'primary';
  state.sampleMode = 'all';
  state.page = Math.max(1, Math.floor(Number(state.page) || 1));
  if (!SOURCE_CHOICES.some((choice) => choice.id === state.source && (!choice.feature || isEnabled(choice.feature)))) state.source = 'official';

  const learned = api.learnedSet();
  // Module routes (Further Maths) scope the leaves first; tiered GCSEs use the viewed tier.
  const subjectLeaves = scienceLeaves(bundle.scopeLeaves || tierLeaves(specIndex, subjectId, viewTier), spec, viewScience, specIndex);
  if ((viewTier || viewScience || moduleScopeChanged) && Array.isArray(state.focus) && state.focus.length) {
    // Keep topic filters in the currently visible syllabus.
    const visible = new Set(subjectLeaves);
    state.focus = state.focus.filter((id) => specIndex.leavesOf(id).some((leaf) => visible.has(leaf)));
    if (!state.focus.length) state.focus = null;
  }
  if (!textbooks) state.topicOrganisation = 'official';
  else {
    const savedLearningView = progress.preferences[`coveredView:${subjectId}`];
    const hasTextbookLearning = textbooks.ids.some((id) => learned.has(id));
    const hasOfficialLearning = subjectLeaves.some((id) => learned.has(id));
    if (!['textbook', 'official'].includes(state.topicOrganisation)) {
      const useOfficial = savedLearningView === 'official' ||
        (!savedLearningView && (state.focus !== null || (!hasTextbookLearning && hasOfficialLearning)));
      state.topicOrganisation = useOfficial ? 'official' : 'textbook';
    } else if (state.testFocusVersion !== 1 && (
      savedLearningView === 'official' ||
      (!savedLearningView && state.topicOrganisation === 'textbook' && !hasTextbookLearning && hasOfficialLearning)
    )) {
      // Correct the old practice default once so official-only learners see
      // their checks when the test checklist is first seeded.
      state.topicOrganisation = 'official';
    }
  }
  // Whether "Only topics I've covered" is on for one topic view. Automatic means
  // on as soon as the student has ticked something in that view. Guests can tick topics too
  // (kept for the visit), so the switch works for them as well as for signed-in students.
  const hasLearning = (textbookView) => (textbookView ? textbooks.ids : subjectLeaves).some((id) => learned.has(id));
  const coveredFor = (textbookView) => (state.learnedOnly === null ? hasLearning(textbookView) : state.learnedOnly);
  // The test's topic list is a draft: covered topics when the switch is on, every topic when off.
  function seedTestFocus() {
    state.testFocus = coveredFor(false) ? subjectLeaves.filter((id) => learned.has(id)) : [...subjectLeaves];
    state.testTextbookFocus = textbooks ? coveredFor(true) ? textbooks.ids.filter((id) => learned.has(id)) : [...textbooks.ids] : null;
    state.testFocusVersion = 1;
  }
  const validTestFocus = state.testFocusVersion === 1 && Array.isArray(state.testFocus) && (!textbooks || Array.isArray(state.testTextbookFocus));
  if (!validTestFocus) {
    // The test's topic scope is a private draft, seeded once from the matching
    // learned namespace. It never writes to either saved learned-topic list.
    seedTestFocus();
    state.showTree = true;
  }
  if (context.query.topic) {
    // "Practise this topic" links arrive here with a topic or spec point id.
    const wantedLeaves = specIndex.leavesOf(context.query.topic).filter((id) => subjectLeaves.includes(id));
    if (wantedLeaves.length) { state.focus = wantedLeaves; state.learnedOnly = false; state.topicOrganisation = 'official'; }
  }
  // Links from the 100% page arrive with ?status=unmarked ("Not tried yet") or ?status=lost
  // ("Lost marks"), which becomes the progress filter, like ticking that box.
  if (PROGRESS_FILTERS[context.query.status]) state.markStatuses = [context.query.status];
  // Year 12 links from the 100% page arrive with ?year=12: choose the "Year 12 / AS content"
  // view, like picking it under Content year.
  if (context.query.year === '12' && unitContentYears) state.curriculum = { ...state.curriculum, year: '12', bookId: '', chapterId: '', year13Only: false };
  // Retire the second browser topic selector without leaving invisible saved
  // range constraints. Its inclusive points become the single topic selection.
  function migrateBrowserRange() {
    if (!state.rangeFrom && !state.rangeTo) return;
    const range = specIndex.range(subjectId, state.rangeFrom, state.rangeTo);
    state.focus = state.focus === null ? [...range] : [...specIndex.expand(state.focus)].filter(id => range.has(id));
    state.rangeFrom = '';
    state.rangeTo = '';
    state.topicOrganisation = 'official';
  }
  migrateBrowserRange();
  // A linked group is selected by its group id (engine/linked-parts.js).
  let resultIds = []; // ids of every question matching the filters, in list order
  const entryOf = (id) => bundle.questionsById.get(id) || (id.startsWith('LINKED_') ? groupEntry(id, bundle.questionsById) : null);
  const questionBank = testPool(practicePool(bundle, { includeAi: true }), bundle.papersById);
  const selected = Array.isArray(state.selected) ? state.selected.filter((id) => typeof id === 'string') : [];
  // Older selections stored groups that also included independent siblings. Keep all
  // of those selected questions under the current groups and individual question ids.
  const oldGroups = state.selectionVersion < 1 && selected.some((id) => id.startsWith('LINKED_'))
    ? linkGroups(bundle.questionsById, bundle.papersById, { includeSiblingParts: true })
    : new Map();
  state.selected = restorePracticeSelection(
    selected.flatMap(id => oldGroups.get(id) || retiredLinkedMembers(id, bundle.questionsById) || [id]),
    bundle.questionsById, questionBank);
  state.selectionVersion = 1;
  save();

  const pool = questionsForScience(questionBank, viewScience, spec, specIndex);
  // AI sources are offered only where this subject has AI questions.
  const hasAiQuestions = pool.some((question) => question.source_type !== 'real_past_paper');
  if (state.source !== 'official' && !hasAiQuestions) state.source = 'official';
  const emptyBank = () => emptyState({
    iconName: 'file',
    title: 'No practice questions available yet',
    text: bundle.papers.length ? 'You can still browse the full past papers for this subject.' : 'There are no past papers listed for this subject yet.',
    action: bundle.papers.length ? html`<a class="btn btn--primary" href="${links.papers(subjectId, 'real_past_paper', viewTier)}">Browse past papers</a>` : '',
  });
  const representedParents = new Set(pool.map((question) => question.parent_question_id).filter(Boolean));
  const suppressedParents = bundle.questions.filter((question) => !question.part_label && representedParents.has(question.question_id) && question.include_in_custom_pool !== false && enabledSourceTypes().includes(question.source_type)).length;
  // Answers saved to mark later (kept in the account, so they follow the student between devices).
  const waiting = user ? api.savedAnswers() : new Map();
  // ── goes (attempts) at a question ──
  // Every go is kept, with its answer. state.goes[cardId] is undefined until the student
  // chooses, 'new' for a new go, or the key of the earlier go being changed. A linked
  // question's go spans all of its parts (grouped by group_attempt_id, or by the minute
  // they were saved for older records).
  const partsOf = (cardId) => {
    const single = bundle.questionsById.get(cardId);
    return single ? [single] : groupEntry(cardId, bundle.questionsById)?.parts || [];
  };
  const whenOf = (attempt) => attempt.answered_at || attempt.timestamp;
  function goOptions(cardId) {
    if (!user) return [];
    const parts = partsOf(cardId);
    const linked = !bundle.questionsById.has(cardId);
    const options = new Map();
    for (const part of parts) {
      for (const attempt of api.attemptsFor(part.question_id)) {
        const key = linked ? attempt.group_attempt_id || `at:${String(whenOf(attempt)).slice(0, 16)}` : attempt.attempt_id;
        if (!options.has(key)) options.set(key, { key, when: whenOf(attempt), parts: new Map() });
        const option = options.get(key);
        if (!option.parts.has(part.question_id)) option.parts.set(part.question_id, attempt);
        if (whenOf(attempt) > option.when) option.when = whenOf(attempt);
      }
    }
    const targetId = linked ? groupEntry(cardId, bundle.questionsById)?.linked_group?.target_id : null;
    return [...options.values()].filter((option) => !targetId || option.parts.has(targetId)).map((option) => {
      const marked = [...option.parts.values()].filter((attempt) => !attempt.waiting);
      return {
        ...option,
        waiting: [...option.parts.values()].some((attempt) => attempt.waiting),
        markedCount: marked.length,
        complete: marked.length === parts.length,
        awarded: sum(marked, (attempt) => attempt.marks_awarded),
        max: sum(parts, (part) => part.marks),
      };
    }).sort((a, b) => (a.when < b.when ? 1 : -1));
  }
  const currentGo = (cardId) => {
    const key = state.goes[cardId];
    return key && key !== 'new' ? goOptions(cardId).find((option) => option.key === key) || null : null;
  };
  const needsChoice = (cardId) => Boolean(user) && goOptions(cardId).length > 0 &&
    (state.goes[cardId] === undefined || (state.goes[cardId] !== 'new' && !currentGo(cardId)));
  const partAttempt = (cardId, partId) => currentGo(cardId)?.parts.get(partId) || null;
  // Branches can both be visible. Keep their draft answers and marks separate.
  const partStateKey = (cardId, partId) => cardId?.startsWith('LINKED_BRANCH_') ? `${cardId}:${partId}` : partId;
  const answerOf = (cardId, partId = cardId) => state.drafts[partStateKey(cardId, partId)]?.answer ?? (partAttempt(cardId, partId)?.answer || '');
  const inkEditors = new Map();
  const pendingInkTargets = new WeakSet();
  const pencilTransfers = new Map();
  const inkValues = new Map();
  const inkSaveChains = new Map();
  const inkLocalFailures = new Set();
  const inkFeedback = new Map();
  const inkSyncRuns = new Map();
  const inkSyncRequests = new Map();
  const inkRevisions = new Map();
  const inkSyncTimers = new Map();
  const inkConflictPreviews = new Map();
  const practiceAi = new Map();
  const practiceAiAccepted = new Map();
  // Paper answers (PDF or photos), keyed like handwriting: practice|<attempt id>|<part id>.
  const paperRecords = new Map();
  const paperBusy = new Map();
  const paperLoading = new Set();
  let paperPicker = null;
  let practiceCatalogue;
  let practiceAiApplyingPart = null;
  const inkHasStrokes = record => Boolean(record?.sections.some(section => section.strokes.length));
  const inkConflictMessage = 'Another version is saved. Switch to keyboard and reopen writing to review both.';
  function showInkStatus(cardId, record, message, retry = false) {
    const valueKey = inkKey(record.responseId, record.partId);
    inkFeedback.set(valueKey, { message, retry });
    const editor = inkEditors.get(partStateKey(cardId, record.partId));
    if (editor?.valueKey === valueKey) {
      editor.setSaveState(message);
      editor.retry.hidden = !retry;
    }
  }

  function queueInkSync(cardId, record, groupAttemptId, delay = 1200) {
    if (!user) return;
    const { ownerId, responseId, partId } = record;
    const valueKey = inkKey(responseId, partId);
    clearTimeout(inkSyncTimers.get(valueKey));
    const cloud = api.cloudAccountId();
    const hasInk = inkHasStrokes(record);
    const local = hasInk ? 'Saved on this device' : 'Cleared on this device';
    const request = { cardId, record, groupAttemptId };
    const current = () => inkSyncRequests.get(valueKey) === request && inkValues.get(valueKey) === record &&
      api.inkRepository().ownerId === ownerId && cloud === api.cloudAccountId();
    inkSyncRequests.set(valueKey, request);
    inkSyncTimers.set(valueKey, setTimeout(() => {
      inkSyncTimers.delete(valueKey);
      const previous = inkSyncRuns.get(valueKey) || Promise.resolve();
      const run = previous.then(async () => {
        if (!current()) return;
        try {
          if (cloud) {
            showInkStatus(cardId, record, `${local} · Syncing…`);
            if (!await api.syncInk({ responseId, partId })) {
              if (!current()) return;
              const conflicts = navigator.onLine
                ? (await api.loadInkState(responseId, partId, { waitForCloudMs: 1200 })).conflicts
                : [];
              if (current()) {
                showInkStatus(cardId, record, conflicts?.length ? inkConflictMessage : `${local} · Sync pending`, !conflicts?.length);
                if (conflicts?.length) inkSyncRequests.delete(valueKey);
              }
              return;
            }
          }
          if (!current()) return;
          const attempt = api.attemptsFor(partId).find(item => item.attempt_id === responseId);
          if (Boolean(attempt?.has_ink) !== hasInk) {
            const answer = paperResponseId(cardId, partId) === responseId ? answerOf(cardId, partId) : attempt?.answer;
            await api.saveAnswerUnmarked(bundle.questionsById.get(partId), answer, {
              attemptId: responseId, groupAttemptId, hasInk,
            });
            if (!current()) return;
            refreshLatest();
          }
          if (cloud) showInkStatus(cardId, record, hasInk ? 'Saved and synced' : 'Cleared and synced');
          inkSyncRequests.delete(valueKey);
        } catch {
          if (current()) showInkStatus(cardId, record, `${local} · ${cloud ? 'Sync pending' : 'Could not update your attempts'}`, true);
        }
      });
      inkSyncRuns.set(valueKey, run);
      void run.finally(() => {
        if (inkSyncRuns.get(valueKey) === run) inkSyncRuns.delete(valueKey);
      });
    }, delay));
  }

  function retryInkSync() {
    for (const [key, { cardId, record, groupAttemptId }] of inkSyncRequests) {
      if (inkValues.get(key) === record) queueInkSync(cardId, record, groupAttemptId, 0);
    }
  }

  function persistPracticeInk(cardId, record, groupAttemptId) {
    const { responseId, partId } = record;
    const valueKey = inkKey(responseId, partId);
    clearTimeout(inkSyncTimers.get(valueKey));
    inkSyncRequests.delete(valueKey);
    inkValues.set(valueKey, record);
    showInkStatus(cardId, record, 'Saving on this device…');
    const repository = api.inkRepository();
    const previous = inkSaveChains.get(valueKey) || Promise.resolve();
    const pending = previous.catch(() => {}).then(async () => {
      const persisted = await repository.save({ ...record, revision: inkRevisions.get(valueKey) || record.revision });
      if (!persisted.conflict) {
        inkRevisions.set(valueKey, persisted.revision);
        state.inkSaved[valueKey] = inkHasStrokes(persisted);
        save();
        if (inkValues.get(valueKey) === record) inkValues.set(valueKey, persisted);
      }
      return persisted;
    });
    inkSaveChains.set(valueKey, pending);
    void pending.then(persisted => {
      if (inkSaveChains.get(valueKey) !== pending) return;
      inkLocalFailures.delete(valueKey);
      if (persisted.conflict) {
        inkValues.delete(valueKey);
        inkRevisions.delete(valueKey);
        showInkStatus(cardId, record, inkConflictMessage);
        return;
      }
      const hasInk = inkHasStrokes(persisted);
      showInkStatus(cardId, persisted, hasInk ? 'Saved on this device' : 'Cleared on this device');
      refreshPracticeAi(practiceAiKey(cardId, partId));
      queueInkSync(cardId, persisted, groupAttemptId, hasInk ? 1200 : 0);
    }, error => {
      if (inkSaveChains.get(valueKey) !== pending) return;
      inkLocalFailures.add(valueKey);
      const tooLong = String(error?.message || '').startsWith('This handwritten answer is too long');
      showInkStatus(cardId, record, tooLong ? error.message : 'Could not save handwriting on this device', !tooLong);
    });
  }

  const inkKey = (responseId, partId) => `${responseId}\u0000${partId}`;
  function ensureInkAttemptId(cardId, partId) {
    const existing = partAttempt(cardId, partId)?.attempt_id;
    if (existing) return existing;
    const byCard = (state.inkAttempts[cardId] ||= {});
    if (!byCard[partId]) {
      byCard[partId] = uid('att');
      save();
      try { persistInkIds(); } catch { /* local draft still saves */ }
    }
    return byCard[partId];
  }
  function groupAttemptIdFor(cardId) {
    const current = currentGo(cardId);
    if (current) return current.key.startsWith('at:') ? null : current.key;
    if (bundle.questionsById.has(cardId)) return null;
    const groupAttempts = state.inkGroups;
    if (!groupAttempts[cardId]) {
      groupAttempts[cardId] = uid('go');
      save();
      try { persistInkIds(); } catch { /* local draft still saves */ }
    }
    return groupAttempts[cardId];
  }
  const activeInkResponseId = (cardId, partId) => ensureInkAttemptId(cardId, partId);
  function disposeInkEditors() {
    for (const transfer of pencilTransfers.values()) transfer.cancel();
    pencilTransfers.clear();
    for (const editor of inkEditors.values()) editor.destroy();
    inkEditors.clear();
    for (const previews of inkConflictPreviews.values()) previews.forEach((preview) => preview.destroy());
    inkConflictPreviews.clear();
  }
  async function mountInkEditors(targets = element.querySelectorAll('[data-ink-target]')) {
    for (const target of targets) {
      const partId = target.dataset.inkTarget;
      const button = target.closest('.ink-answer')?.querySelector('[data-ink-toggle]');
      const cardId = button?.dataset.inkCard;
      const key = partStateKey(cardId, partId);
      if (!cardId || !state.inkOpen[key] || inkEditors.has(key) || pendingInkTargets.has(target)) continue;
      pendingInkTargets.add(target);
      const responseId = activeInkResponseId(cardId, partId);
      const valueKey = inkKey(responseId, partId);
      const knownSavedInk = partAttempt(cardId, partId)?.has_ink || state.inkSaved[valueKey];
      target.hidden = false;
      button?.setAttribute('aria-expanded', 'true');
      button.textContent = 'Use keyboard';
      let value = null;
      let conflicts = [];
      try {
        await inkSaveChains.get(valueKey)?.catch(() => {});
        const result = await api.loadInkState(responseId, partId, { waitForCloudMs: 1200 });
        value = result.record;
        conflicts = result.conflicts || [];
      } catch { /* the local editor remains available while storage recovers */ }
      pendingInkTargets.delete(target);
      if (!target.isConnected || target.hidden) continue;
      const localFailed = inkLocalFailures.has(valueKey);
      const cached = inkValues.get(valueKey);
      // Keep an in-flight save or sync attached to the same record when reopening the editor.
      if (cached && (localFailed || !value || (
        cached.revision === value.revision && cached.updatedAt === value.updatedAt && cached.status === value.status
      ))) value = cached;
      if (value && !localFailed) {
        inkValues.set(valueKey, value);
        inkRevisions.set(valueKey, value.revision);
        state.inkSaved[valueKey] = value.status === 'saved' && inkHasStrokes(value);
      }
      const retry = document.createElement('button');
      retry.type = 'button';
      retry.className = 'btn btn--sm ink-answer__save';
      retry.textContent = 'Retry handwriting save';
      retry.hidden = true;
      retry.addEventListener('click', () => {
        const record = inkValues.get(valueKey);
        if (!record) return;
        if (inkLocalFailures.has(valueKey)) persistPracticeInk(cardId, record, groupAttemptIdFor(cardId));
        else queueInkSync(cardId, record, groupAttemptIdFor(cardId), 0);
      });
      const editor = { ...createInkEditor(target, {
        value,
        controlsBelow: true,
        initialHeight: initialInkHeight(Number(target.dataset.answerMarks), target.clientWidth),
        historyKey: valueKey,
        onChange: (changed) => {
          invalidatePracticeAi(partId, 'Your handwriting changed. Request a new suggestion for the current answer.');
          const previous = inkValues.get(valueKey);
          if (!inkHasStrokes(changed) && !inkHasStrokes(previous) && !inkLocalFailures.has(valueKey)) return;
          state.goes[cardId] ||= 'new';
          persistPracticeInk(cardId, {
            ...previous,
            schemaVersion: 1,
            ownerId: api.inkRepository().ownerId,
            responseId,
            partId,
            revision: previous?.revision || 1,
            status: 'saved',
            sections: changed.sections,
          }, groupAttemptIdFor(cardId));
        },
      }), valueKey, retry };
      inkEditors.set(key, editor);
      target.append(retry);
      // Keep the answer's occupied space through the width measurement and mount.
      // WebKit can clamp the page's scroll position if the placeholder collapses first.
      target.style.minBlockSize = '';
      const feedback = inkFeedback.get(valueKey);
      editor.setSaveState(conflicts.length ? inkConflictMessage
        : feedback?.message || (inkHasStrokes(value) ? 'Saved on this device' : 'Ready to write'));
      retry.hidden = conflicts.length > 0 || !feedback?.retry;
      if (value && !localFailed && !conflicts.length) {
        if (value.status === 'draft' && inkHasStrokes(value)) {
          persistPracticeInk(cardId, { ...value, status: 'saved' }, groupAttemptIdFor(cardId));
        } else if (value.status === 'saved' && !feedback) {
          queueInkSync(cardId, value, groupAttemptIdFor(cardId));
        }
      }
      refreshPracticeAi(practiceAiKey(cardId, partId));
      pencilTransfers.get(target)?.attach(editor);
      if (!value && knownSavedInk && api.cloudAccountId() && navigator.onLine) {
        editor.setSaveState('Loading synced handwriting…');
        void api.loadInkState(responseId, partId, { waitForCloudMs: 8000 }).then(({ record }) => {
          if (!target.isConnected || inkEditors.get(key) !== editor || inkValues.has(valueKey)) return;
          if (!record) {
            editor.setSaveState('Could not load synced handwriting · Reopen to retry');
            return;
          }
          if (!editor.restoreValue(record)) return;
          inkValues.set(valueKey, record);
          inkRevisions.set(valueKey, record.revision);
          state.inkSaved[valueKey] = record.status === 'saved' && inkHasStrokes(record);
          if (record.status === 'draft' && inkHasStrokes(record)) {
            persistPracticeInk(cardId, { ...record, status: 'saved' }, groupAttemptIdFor(cardId));
          } else {
            editor.setSaveState('Loaded synced handwriting');
            queueInkSync(cardId, record, groupAttemptIdFor(cardId));
          }
          refreshPracticeAi(practiceAiKey(cardId, partId));
        }).catch(() => {});
      }
      if (!value && !conflicts.length) void api.listInkForPart(partId).then((drafts) => {
        if (!target.isConnected || inkEditors.get(key) !== editor) return;
        const knownAttempts = new Set(api.attemptsFor(partId).map(attempt => attempt.attempt_id));
        const otherDrafts = drafts.filter(record => record.responseId !== responseId && !knownAttempts.has(record.responseId));
        if (!otherDrafts.length) return;
        const section = document.createElement('details');
        section.className = 'ink-answer__drafts';
        const summary = document.createElement('summary');
        summary.textContent = `Resume another saved draft (${otherDrafts.length})`;
        section.append(summary);
        for (const draft of otherDrafts) {
          const row = document.createElement('div');
          row.className = 'ink-answer__draft';
          const label = document.createElement('span');
          label.textContent = draft.updatedAt ? `Saved ${new Date(draft.updatedAt).toLocaleString('en-GB')}` : 'Saved draft';
          const resume = document.createElement('button');
          resume.type = 'button';
          resume.className = 'btn btn--sm';
          resume.textContent = 'Resume synced draft';
          row.append(label, resume);
          section.append(row);
          resume.addEventListener('click', () => {
            const byCard = (state.inkAttempts[cardId] ||= {});
            byCard[partId] = draft.responseId;
            try { persistInkIds(); } catch { /* current session still has the chosen draft */ }
            save();
            update({ keepControls: true, keepPage: true });
          });
        }
        target.append(section);
      }).catch(() => {});
      if (conflicts.length) {
        const section = document.createElement('details');
        section.className = 'ink-answer__conflicts';
        const summary = document.createElement('summary');
        summary.textContent = `${conflicts.length} other saved version${conflicts.length === 1 ? '' : 's'} need review`;
        section.append(summary);
        const previews = [];
        for (const [index, conflict] of conflicts.entries()) {
          const panel = document.createElement('div');
          panel.className = 'ink-answer__conflict';
          const title = document.createElement('p');
          title.textContent = `Saved version ${index + 1}${conflict.updatedAt ? ` · ${new Date(conflict.updatedAt).toLocaleString('en-GB')}` : ''}`;
          const previewTarget = document.createElement('div');
          const actions = document.createElement('div');
          actions.className = 'row row--tight';
          const choose = document.createElement('button');
          choose.type = 'button';
          choose.className = 'btn btn--sm btn--primary';
          choose.textContent = 'Use this version';
          const keep = document.createElement('button');
          keep.type = 'button';
          keep.className = 'btn btn--sm';
          keep.textContent = 'Keep current version';
          actions.append(choose, keep);
          panel.append(title, previewTarget, actions);
          section.append(panel);
          previews.push(renderInkPreview(previewTarget, conflict));
          const resolve = async (useConflict) => {
            choose.disabled = true;
            keep.disabled = true;
            try {
              const result = await api.resolveInkConflict(responseId, partId, conflict, { useConflict });
              if (useConflict && result?.record) {
                inkValues.set(valueKey, result.record);
                inkRevisions.set(valueKey, result.record.revision || 1);
                state.inkSaved[valueKey] = result.record.status === 'saved';
              }
              const latest = await api.loadInkState(responseId, partId);
              if (latest.record) {
                inkValues.set(valueKey, latest.record);
                inkRevisions.set(valueKey, latest.record.revision || 1);
                state.inkSaved[valueKey] = latest.record.status === 'saved';
              }
              section.remove();
              previews.forEach((preview) => preview.destroy());
              editor.destroy();
              inkEditors.delete(key);
              inkConflictPreviews.delete(key);
              target.replaceChildren();
              state.inkOpen[key] = true;
              await mountInkEditors();
            } catch (error) {
              choose.disabled = false;
              keep.disabled = false;
              toast(error?.message || 'Could not resolve the saved handwriting versions.', { type: 'error' });
            }
          };
          choose.addEventListener('click', () => resolve(true));
          keep.addEventListener('click', () => resolve(false));
        }
        target.append(section);
        inkConflictPreviews.set(key, previews);
      }
    }
  }
  const paperResponseId = (cardId, partId) => partAttempt(cardId, partId)?.attempt_id || state.inkAttempts[cardId]?.[partId] || null;
  const paperKeyOf = (cardId, partId) => {
    const responseId = paperResponseId(cardId, partId);
    return responseId ? practiceKey(responseId, partId) : null;
  };
  const paperOf = (cardId, partId) => {
    const key = paperKeyOf(cardId, partId);
    return key ? paperRecords.get(key) || null : null;
  };
  // Before the pages have loaded, trust the attempt's flag so the typed box does not flicker.
  const hasPaper = (cardId, partId) => {
    const key = paperKeyOf(cardId, partId);
    if (!key) return false;
    return paperRecords.has(key) ? Boolean(paperRecords.get(key)?.pages?.length) : Boolean(partAttempt(cardId, partId)?.has_paper);
  };
  function paperBox(cardId, partId, open) {
    const record = paperOf(cardId, partId);
    const busy = paperBusy.get(partStateKey(cardId, partId)) || '';
    const attached = Boolean(record?.pages?.length);
    const flagged = !attached && hasPaper(cardId, partId);
    // Beside the mark scheme the pages show large and fixed, ready to mark against.
    const compare = attached && state.schemeQuestions.includes(cardId);
    return html`<div class="paper-attach__buttons">
        ${attached && !open ? '' : html`<button type="button" class="btn btn--sm" data-ink-toggle="${partId}" data-ink-card="${cardId}" data-ink-part="${partId}" aria-expanded="${open}">${open ? 'Use keyboard' : 'Write with Pencil'}</button>`}
        ${attached || busy || flagged ? '' : attachButton()}
      </div>
      ${attached || busy || flagged ? '' : attachHint()}
      ${flagged && !busy ? html`<p class="small muted">Loading your paper answer…</p>` : ''}
      ${paperPanel(record, { editable: !compare, big: compare, busy, ...(api.cloudAccountId() ? { status: 'Saved to your account' } : { note: 'Kept in this tab only. Sign in to an account to save it.' }) })}`;
  }
  function writingControls(cardId, partId, open, marks) {
    return html`<div class="ink-answer" data-paper-card="${cardId}" data-paper-part="${partId}"><div class="paper-attach" data-paper-box>${paperBox(cardId, partId, open)}</div><div data-ink-target="${partId}" data-answer-marks="${marks}" ${open ? '' : 'hidden'}></div></div>`;
  }
  function paperBoxOf(cardId, partId) {
    return [...element.querySelectorAll('.ink-answer[data-paper-card]')].find((box) => box.dataset.paperCard === cardId && box.dataset.paperPart === partId) || null;
  }
  function refreshPaper(cardId, partId) {
    const box = paperBoxOf(cardId, partId);
    if (!box) return;
    const open = Boolean(state.inkOpen[partStateKey(cardId, partId)]);
    setHtml(box.querySelector('[data-paper-box]'), paperBox(cardId, partId, open));
    hydrateRecordImages(box, paperOf(cardId, partId));
    const typed = box.closest('.qsplit__side')?.querySelector('.qsplit__answerfield');
    if (typed) typed.hidden = open || hasPaper(cardId, partId);
  }
  async function mountPaperPanels() {
    const boxes = [...element.querySelectorAll('.ink-answer[data-paper-card]')];
    const wanted = new Map();
    for (const box of boxes) {
      const { paperCard: cardId, paperPart: partId } = box.dataset;
      const key = paperKeyOf(cardId, partId);
      if (key && !paperRecords.has(key) && !paperLoading.has(key)) wanted.set(key, [cardId, partId]);
      else if (key && paperRecords.has(key)) hydrateRecordImages(box, paperRecords.get(key));
    }
    if (!wanted.size) return;
    const owner = api.cloudAccountId();
    for (const key of wanted.keys()) paperLoading.add(key);
    try {
      const found = await loadPaperAnswers([...wanted.keys()]);
      if (api.cloudAccountId() !== owner) return;
      for (const [key, [cardId, partId]] of wanted) {
        paperRecords.set(key, found.get(key) || null);
        refreshPaper(cardId, partId);
        refreshPracticeAi(practiceAiKey(cardId, partId));
      }
    } catch {
      /* the attach button still works; pages load next time */
    } finally {
      for (const key of wanted.keys()) paperLoading.delete(key);
    }
  }
  const practiceAiKey = (cardId, partId) => `${encodeURIComponent(cardId)}:${encodeURIComponent(partId)}`;
  const aiAttemptId = (cardId, partId) => partAttempt(cardId, partId)?.attempt_id || activeInkResponseId(cardId, partId);
  const aiHasPaper = (cardId, partId) => Boolean(paperOf(cardId, partId)?.pages?.length);
  const aiHasInk = (cardId, partId) => {
    const attempt = partAttempt(cardId, partId);
    const responseId = attempt?.attempt_id || state.inkAttempts[cardId]?.[partId];
    return Boolean(responseId && (state.inkSaved[inkKey(responseId, partId)] ?? attempt?.has_ink));
  };
  const practiceInkSnapshot = createPracticeInkSnapshot({
    getCurrent: ({ cardId, partId }) => {
      const responseId = activeInkResponseId(cardId, partId);
      return {
        cardId, partId, responseId,
        groupAttemptId: groupAttemptIdFor(cardId),
        goIdentity: state.goes[cardId] || currentGo(cardId)?.key || null,
        answerText: answerOf(cardId, partId),
        saved: aiHasInk(cardId, partId),
        editor: inkEditors.get(partStateKey(cardId, partId)),
      };
    },
    flush: async (selection) => {
      const valueKey = inkKey(selection.responseId, selection.partId);
      try { await inkSaveChains.get(valueKey); } catch { return false; }
      return aiHasInk(selection.cardId, selection.partId);
    },
  });
  const markOfPart = (cardId, partId = cardId) => {
    const attempt = partAttempt(cardId, partId);
    return state.drafts[partStateKey(cardId, partId)]?.mark ?? (attempt && !attempt.waiting ? String(attempt.marks_awarded) : '');
  };
  const practiceAiState = (key, question, cardId, partId) => {
    let value = practiceAi.get(key);
    if (!value) {
      const typed = Boolean(answerOf(cardId, partId).trim()), handwritten = aiHasInk(cardId, partId);
      value = { questionId: question.question_id, cardId, partId, source: typed && handwritten ? '' : handwritten ? 'ink' : typed ? 'typed' : '', capability: 'checking', phase: 'ready', token: 0 };
      practiceAi.set(key, value);
    }
    return value;
  };
  function aiControlsPractice(question, cardId, partId) {
    if (timed() || !api.cloudAccountId()) return '';
    const candidate = aiMarkingCandidate(question);
    if (!candidate && (question.source_type !== 'real_past_paper' || !(question.marks > 0))) return '';
    const key = practiceAiKey(cardId, partId);
    const value = practiceAiState(key, question, cardId, partId);
    if (practiceCatalogue?.failed) {
      return html`<section class="ai-marking" data-ai-practice="${key}" aria-label="Suggested AI mark">
        ${aiMarkingHeading()}${aiMarkingLookupError()}
      </section>`;
    }
    value.capability = !practiceCatalogue?.result ? 'checking'
      : aiMarkingCoverage(practiceCatalogue.result, question) ? 'available' : 'unavailable';
    if (value.capability === 'unavailable' || !candidate) {
      if (!practiceCatalogue?.result) return html`<div data-ai-practice="${key}" hidden></div>`;
      return practiceCatalogue.result.entitled
        ? html`<p class="small muted" data-ai-practice="${key}">${aiMarkingUnavailableReason(question)}</p>` : '';
    }
    const typed = Boolean(answerOf(cardId, partId).trim()), handwritten = aiHasInk(cardId, partId), paper = aiHasPaper(cardId, partId);
    const sources = [typed && 'typed', handwritten && 'ink', paper && 'paper'].filter(Boolean);
    const hasAnswer = sources.length > 0;
    const sourceLabels = { typed: 'Typed answer', ink: 'Handwriting', paper: 'Paper answer' };
    const imageKind = value.snapshot?.answerSource === 'paper' ? 'paper' : 'ink';
    const busy = value.pending || ['requesting', 'scoring'].includes(value.phase);
    const status = value.phase === 'error' || value.saveRetry ? value.message || 'AI marking is unavailable right now.'
      : !hasAnswer ? 'Add a typed or handwritten answer, or attach your paper answer, before requesting a suggestion.'
        : value.phase === 'confirm-image' ? (imageKind === 'paper' ? 'Check these are the pages you want to send for marking.' : 'Check this is the handwriting you want to send for marking.')
          : ['accepted', 'result'].includes(value.phase) ? ''
              : value.capability === 'checking' ? 'Checking availability…' : '';
    const labelText = busy ? 'Marking…' : value.phase === 'error' ? 'Retry AI marking'
      : value.capability === 'checking' ? 'Checking availability…' : 'Mark with AI';
    const showButton = value.phase !== 'confirm-image' && (!['result', 'accepted'].includes(value.phase) || !value.suggestion);
    return html`<section class="ai-marking" data-ai-practice="${key}" aria-label="Suggested AI mark">
      ${aiMarkingHeading()}
      ${value.capability === 'available' && (showButton || value.phase === 'confirm-image') ? aiMarkingIntro(practiceCatalogue.result.privacyUrl) : ''}
      ${showButton ? html`<div class="row row--tight ai-marking__action"><button type="button" class="btn btn--primary" data-ai-practice-mark="${key}" ${value.capability !== 'available' || !hasAnswer || sources.length > 1 && !sources.includes(value.source) || busy || ['confirm-image', 'result', 'accepted'].includes(value.phase) ? 'disabled' : ''}>${icon('sparkle', { size: 15 })} ${labelText}</button></div>` : ''}
      ${sources.length > 1 ? html`<fieldset class="ai-marking__sources"><legend class="small muted">Choose the answer to mark</legend>${sources.map((source) => html`<label><input type="radio" name="ai-practice-source-${key}" value="${source}" data-ai-practice-source="${key}" ${value.source === source ? 'checked' : ''}> ${sourceLabels[source]}</label>`)}</fieldset>` : ''}
      ${status ? html`<p class="small muted ai-marking__status" data-ai-status role="status" aria-live="polite" tabindex="-1">${status}</p>` : ''}
      ${value.phase === 'confirm-image' ? html`<div class="ai-marking__image-review"><img class="ai-marking__preview" src="${value.snapshot.image.dataUrl}" alt="${imageKind === 'paper' ? 'Preview of the paper answer pages selected for marking' : 'Preview of the handwriting selected for marking'}"><button type="button" class="btn btn--sm btn--primary" data-ai-practice-score="${key}">${imageKind === 'paper' ? 'Mark these pages' : 'Mark handwriting'}</button></div>` : ''}
      ${['result','accepted'].includes(value.phase) && value.suggestion ? aiSuggestionBlock({ suggestion: value.suggestion, phase: value.phase, key, attrs: { accept: 'data-ai-practice-accept', dismiss: 'data-ai-practice-dismiss' }, pending: value.pending, saveRetry: value.saveRetry }) : ''}
    </section>`;
  }

  function refreshPracticeAi(key) {
    const panel = element.querySelector(`[data-ai-practice="${CSS.escape(key)}"]`);
    const value = practiceAi.get(key);
    const question = value && bundle.questionsById.get(value.questionId);
    if (!panel || !question) return;
    const temporary = document.createElement('div');
    setHtml(temporary, aiControlsPractice(question, value.cardId, value.partId));
    const replacement = temporary.firstElementChild;
    if (!replacement) { panel.remove(); return; }
    const active = document.activeElement;
    const action = active?.closest('[data-ai-practice]') === panel ? active : null;
    const attr = action ? [...action.attributes].find(item => item.name.startsWith('data-ai-practice-') && item.value === key)?.name : null;
    const shouldFocusNext = panel.contains(active) || active === document.body;
    panel.replaceWith(replacement);
    const nextAction = {
      accepted: '[data-ai-result]',
      result: '[data-ai-practice-accept]',
      error: '[data-ai-practice-mark]',
      'confirm-image': '[data-ai-practice-score]',
    }[value.phase];
    const target = shouldFocusNext && nextAction ? replacement.querySelector(nextAction) : null;
    if (target) { target.focus(); target.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    else if (attr) replacement.querySelector(`[${attr}="${CSS.escape(key)}"]`)?.focus({ preventScroll: true });
  }

  function invalidatePracticeAi(partId, message = '') {
    for (const [key, value] of practiceAi) {
      if (value.partId !== partId) continue;
      const wasMarking = value.pending || value.suggestion || value.snapshot;
      value.token++;
      value.pending = false;
      value.suggestion = null;
      value.snapshot = null;
      value.capture = null;
      value.saveRetry = false;
      value.phase = message && wasMarking ? 'error' : 'ready';
      value.message = message && wasMarking ? message : '';
      refreshPracticeAi(key);
    }
  }

  async function refreshPracticeAiCapabilities(retry = false) {
    const accountId = api.cloudAccountId();
    if (!accountId || timed() || (practiceCatalogue && !(retry && practiceCatalogue.failed)) || !element.querySelector('[data-ai-practice]')) return;
    const catalogue = {};
    practiceCatalogue = catalogue;
    if (retry) for (const panel of element.querySelectorAll('[data-ai-practice]')) refreshPracticeAi(panel.dataset.aiPractice);
    try {
      catalogue.result = await requestAiMarkingCatalogue();
    } catch {
      catalogue.failed = true;
    }
    if (!element.isConnected || api.cloudAccountId() !== accountId) return;
    for (const panel of element.querySelectorAll('[data-ai-practice]')) refreshPracticeAi(panel.dataset.aiPractice);
  }
  const aiTextRevision = async (value) => {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(value));
    return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, '0')).join('');
  };
  const aiPracticeFailure = (status) => ({
    abstained: 'The answer or mark scheme needs review. Use the mark scheme to self-mark.',
    unavailable: 'AI marking is not available for this question or account. Use the mark scheme to self-mark.',
    quota: 'AI marking is unavailable right now. Use the mark scheme to self-mark.',
    busy: 'A request is already running. Try again in a moment.',
    failed: 'Could not create a suggestion. Your saved mark is unchanged. You can retry or self-mark.',
  })[status] || 'AI marking is unavailable right now. Your saved mark is unchanged. You can retry or self-mark.';
  function practicePrerequisite(question, cardId) {
    if (question?.question_id !== batteryChargeQuestionId) return null;
    const go = currentGo(cardId);
    const earlier = go?.parts.get(batteryEnergyQuestionId);
    if (!earlier?.group_attempt_id || earlier.group_attempt_id !== go.key) return null;
    return batteryPrerequisite(question, earlier.answer);
  }
  async function practiceAiCurrent(value, capture) {
    if (value.token !== capture.token || value.source !== capture.source || api.cloudAccountId() !== capture.accountId
      || value.cardId !== capture.cardId || value.partId !== capture.partId || aiAttemptId(capture.cardId, capture.partId) !== capture.attemptId) return false;
    if ((practicePrerequisite(bundle.questionsById.get(value.questionId), capture.cardId)?.joules ?? null)
        !== (capture.prerequisite?.joules ?? null)) return false;
    if (capture.source === 'typed') return answerOf(capture.cardId, capture.partId) === capture.answerText && await aiTextRevision(capture.answerText) === capture.revision;
    if (capture.source === 'paper') return Boolean(capture.snapshot) && paperRecords.get(capture.snapshot.key)?.revision === capture.snapshot.revision;
    return Boolean(capture.snapshot) && await practiceInkSnapshot.isCurrent(capture.snapshot);
  }
  function practiceAiSuggestion(result, question) {
    const maxMarks = result.maxMarks ?? result.max_marks;
    if (!Number.isInteger(result.marks) || result.marks < 0 || result.marks > question.marks || maxMarks !== question.marks || !Array.isArray(result.points)) return null;
    return {
      marks: result.marks, maxMarks, band: result.band,
      earned: result.points.filter(point => Number(point.awarded) > 0 && point.feedback).map(point => point.feedback),
      missing: result.points.filter(point => Number(point.awarded) === 0 && point.feedback).map(point => point.feedback),
    };
  }
  async function startPracticeAi(key) {
    const value = practiceAi.get(key);
    const question = value && bundle.questionsById.get(value.questionId);
    if (!value || !question || value.pending || value.capability !== 'available' || ['confirm-image', 'result', 'accepted'].includes(value.phase)) return;
    const typed = Boolean(answerOf(value.cardId, value.partId).trim()), handwritten = aiHasInk(value.cardId, value.partId), paper = aiHasPaper(value.cardId, value.partId);
    const sources = [typed && 'typed', handwritten && 'ink', paper && 'paper'].filter(Boolean);
    if (sources.length > 1 && !sources.includes(value.source)) return toast('Choose which answer to mark.', { type: 'info' });
    const source = sources.length > 1 ? value.source : sources[0] || '';
    if (!source) return toast('Add an answer before requesting a suggestion.', { type: 'error' });
    value.pending = true;
    const accountId = api.cloudAccountId();
    const token = ++value.token;
    value.accountId = accountId;
    value.source = source;
    value.phase = 'requesting';
    delete value.message;
    refreshPracticeAi(key);
    try {
      if (source === 'typed') {
        const answerText = answerOf(value.cardId, value.partId);
        if (!answerText.trim()) throw new Error('Type an answer before requesting a suggestion.');
        if (answerText.length > aiMarkingAnswerLimit(question)) throw new Error('This answer is too long to mark with AI.');
        const attemptId = aiAttemptId(value.cardId, value.partId);
        const revision = await aiTextRevision(answerText);
        if (!element.isConnected || value.token !== token || api.cloudAccountId() !== accountId) return;
        const prerequisite = practicePrerequisite(question, value.cardId);
        const capture = { token, source, accountId, cardId: value.cardId, partId: value.partId, attemptId, answerText, revision, prerequisite };
        const result = await requestAiMarking({
          action: 'score', questionId: question.question_id, attemptId, revision, answerText,
          ...(prerequisite ? { prerequisite } : {}),
        }, prerequisite ? { owner: accountId } : undefined);
        if (!await practiceAiCurrent(value, capture)) return invalidatePracticeAi(value.partId, 'Your answer, attempt or account changed. Request a new suggestion.');
        applyPracticeAiResult(value, question, result, capture);
      } else if (source === 'paper') {
        const paperKey = paperKeyOf(value.cardId, value.partId);
        const record = paperKey && paperRecords.get(paperKey);
        if (!record?.pages?.length) throw new Error('Attach your paper answer first.');
        const image = await paperMarkingImage(record);
        if (value.token !== token || api.cloudAccountId() !== accountId || paperRecords.get(paperKey)?.revision !== record.revision) return invalidatePracticeAi(value.partId, 'Your paper answer, attempt or account changed. Request a new preview.');
        value.snapshot = { answerSource: 'paper', key: paperKey, attemptId: paperResponseId(value.cardId, value.partId), revision: record.revision, image };
        value.phase = 'confirm-image';
        value.pending = false;
        refreshPracticeAi(key);
        return;
      } else {
        const snapshot = await practiceInkSnapshot.snapshot({ cardId: value.cardId, partId: value.partId });
        if (value.token !== token || api.cloudAccountId() !== accountId || !await practiceInkSnapshot.isCurrent(snapshot)) return invalidatePracticeAi(value.partId, 'Your handwriting, attempt or account changed. Request a new preview.');
        value.snapshot = snapshot;
        value.phase = 'confirm-image';
        value.pending = false;
        refreshPracticeAi(key);
        return;
      }
    } catch (error) {
      if (value.token !== token) return;
      value.phase = 'error';
      value.message = error?.message || 'Could not create a suggestion. Your saved mark is unchanged.';
    }
    value.pending = false;
    refreshPracticeAi(key);
  }
  function applyPracticeAiResult(value, question, result, capture) {
    if (result?.status !== 'marked') {
      value.phase = 'error';
      value.message = aiPracticeFailure(result?.status);
      return;
    }
    value.suggestion = practiceAiSuggestion(result, question);
    value.phase = value.suggestion ? 'result' : 'error';
    value.message = value.suggestion ? '' : 'The suggestion could not be checked. Your saved mark is unchanged.';
    value.capture = capture;
  }
  async function scorePracticeHandwriting(key) {
    const value = practiceAi.get(key);
    const question = value && bundle.questionsById.get(value.questionId);
    if (!value || !question || value.pending || value.phase !== 'confirm-image' || !value.snapshot) return;
    const snapshot = value.snapshot;
    const capture = {
      token: value.token, source: snapshot.answerSource === 'paper' ? 'paper' : 'ink', accountId: value.accountId, cardId: value.cardId,
      partId: value.partId, attemptId: snapshot.attemptId, snapshot, prerequisite: practicePrerequisite(question, value.cardId),
    };
    const isActive = () => element.isConnected && practiceAi.get(key) === value && value.token === capture.token;
    value.pending = true;
    value.phase = 'scoring';
    refreshPracticeAi(key);
    try {
      const ready = await practiceAiCurrent(value, capture);
      if (!isActive()) return;
      if (!ready) return invalidatePracticeAi(value.partId, 'Your answer, attempt or account changed. Request a new preview.');
      const result = await requestAiMarking({
        action: 'score', questionId: question.question_id, attemptId: capture.attemptId,
        revision: snapshot.answerSource === 'paper' ? `paper-${snapshot.revision}` : String(snapshot.revision), image: snapshot.image,
        ...(capture.prerequisite ? { prerequisite: capture.prerequisite } : {}),
      }, capture.prerequisite ? { owner: capture.accountId } : undefined);
      const current = await practiceAiCurrent(value, capture);
      if (!isActive()) return;
      if (!current) return invalidatePracticeAi(value.partId, 'Your answer, attempt or account changed. Request a new suggestion.');
      applyPracticeAiResult(value, question, result, capture);
    } catch (error) {
      if (!isActive()) return;
      value.phase = 'error';
      value.message = error?.message || aiPracticeFailure('failed');
    }
    value.pending = false;
    refreshPracticeAi(key);
  }
  function writePracticePicker(partId, score) {
    const picker = element.querySelector(`[data-mark="${CSS.escape(partId)}"]`)?.closest('[data-markpick]');
    if (!picker) return;
    const button = picker.querySelector(`[data-pick="${score}"]`);
    if (button) { button.click(); return; }
    const range = picker.querySelector('[data-pick-range]');
    if (range) { range.value = String(score); range.dispatchEvent(new Event('input', { bubbles: true })); }
  }
  async function acceptPracticeAi(key) {
    const value = practiceAi.get(key);
    const question = value && bundle.questionsById.get(value.questionId);
    if (!value || !question || value.pending || value.phase !== 'result' || !value.suggestion || !value.capture) return;
    value.pending = true;
    refreshPracticeAi(key);
    const capture = value.capture;
    if (!await practiceAiCurrent(value, capture)) return invalidatePracticeAi(value.partId, 'This suggestion is out of date. Request a new one for your current answer.');
    const previous = markOfPart(value.cardId, value.partId);
    const accepted = value.suggestion.marks;
    (state.drafts[partStateKey(value.cardId, value.partId)] ||= {}).mark = String(accepted);
    practiceAiApplyingPart = value.partId;
    writePracticePicker(value.partId, accepted);
    practiceAiApplyingPart = null;
    save();
    if (!api.isSignedIn()) {
      value.phase = 'accepted';
      value.pending = false;
      refreshPracticeAi(key);
      toast(`Suggested mark saved in this browser: ${accepted}/${question.marks}.`, { type: 'success' });
      return;
    }
    const attempt = partAttempt(value.cardId, value.partId);
    const attemptId = attempt?.attempt_id || activeInkResponseId(value.cardId, value.partId);
    const groupAttemptId = groupAttemptIdFor(value.cardId);
    try {
      if (api.cloudAccountId() !== capture.accountId) throw new Error('Your account changed. Choose the current attempt and try again.');
      const saved = await api.saveQuestionMark(question, accepted, {
        attemptId,
        reattempt: !attempt,
        answer: answerOf(value.cardId, value.partId),
        groupAttemptId,
        ...(capture.source === 'ink' ? { hasInk: true } : capture.source === 'paper' ? { hasPaper: true } : {}),
        markedBy: 'ai-suggested',
        aiFeedback: aiFeedbackRecord(value.suggestion),
      });
      if (api.cloudAccountId() !== capture.accountId) throw new Error('Your account changed. Refresh the question before continuing.');
      state.goes[value.cardId] = groupAttemptId || saved.attempt_id || attemptId;
      save();
      refreshLatest();
      showSaved(element.querySelector(`[data-card="${CSS.escape(value.cardId)}"], [data-group="${CSS.escape(value.cardId)}"]`), `Saved ${accepted}/${question.marks}`, true, !bundle.questionsById.has(value.cardId));
      value.phase = 'accepted';
      value.pending = false;
      value.saveRetry = false;
      refreshPracticeAi(key);
      toast(`Suggested mark saved: ${accepted}/${question.marks}.`, { type: 'success' });
    } catch (error) {
      value.pending = false;
      value.phase = 'result';
      value.saveRetry = true;
      value.message = error?.message || 'Could not save this mark. Your answer is still here; try again.';
      (state.drafts[partStateKey(value.cardId, value.partId)] ||= {}).mark = previous === '' ? '' : String(previous);
      practiceAiApplyingPart = value.partId;
      writePracticePicker(value.partId, previous === '' ? 0 : Number(previous));
      practiceAiApplyingPart = null;
      save();
      refreshPracticeAi(key);
      toast(value.message, { type: 'error' });
    }
  }
  const cardOf = (node) => node.closest('[data-group]')?.dataset.group || node.closest('[data-card]')?.dataset.card;
  const clock = (iso) => new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  const whenLabel = (iso) => `${fmtRelative(iso)} at ${clock(iso)}`;
  const goScore = (option) => (option.complete
    ? html`<span class="tag">${option.awarded}/${option.max}</span>`
    : option.markedCount ? html`<span class="tag">Partly marked</span>` : html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Not marked yet</span>`);
  const study = createStudyFilters(pool, bundle.papersById, specIndex, subject);
  if (!state.study || typeof state.study !== 'object' || Array.isArray(state.study)) state.study = {};
  // Discard retired filter choices when the course or student's options change.
  const savedStudy = state.study;
  state.study = {};
  for (const { key, options } of study.controls(savedStudy)) {
    if (options.some(item => item.value === savedStudy[key])) state.study[key] = savedStudy[key];
  }
  const engineContext = { study, specIndex, learned, latestAttempts: latest, savedAnswers: waiting, papersById: bundle.papersById };
  const PAGE_SIZE = 30;
  const timed = () => state.mode === 'timed_test';
  const sourceTypes = () => SOURCE_CHOICES.find((choice) => choice.id === state.source).types.filter((type) => enabledSourceTypes().includes(type));
  const scopedPool = () => pool.filter((question) => sourceTypes().includes(question.source_type));
  function changeSource(source) {
    state.source = source;
    // Each AI version has its own paper id. Keep an explicit sitting when
    // broadening the source, but never hold on to an unreachable sitting.
    if (state.paper && !scopedPool().some(q => q.paper_id === state.paper)) state.paper = '';
  }
  // Tiers in force: a search naming a tier or one of its paper codes ("higher", "1BH") is an
  // explicit choice of that tier; otherwise the Tier control (saved tier by default).
  const subjectPapers = [...bundle.papersById.values()].filter((paper) => paper.subject_id === subjectId);
  const searchIntent = () => (tiered && !timed() ? searchTierIntent(state.search, subjectPapers) : { tiers: [], search: state.search });
  const activeTiers = () => {
    const named = searchIntent().tiers;
    if (named.length) return named;
    return state.tier ? [state.tier] : null;
  };
  // The pool for counts and lists: the tiers in force only.
  const tierPool = () => {
    const tiers = activeTiers();
    return tiers ? scopedPool().filter((question) => tiers.includes(question.tier !== undefined ? question.tier : bundle.papersById.get(question.paper_id)?.tier)) : scopedPool();
  };
  // Hide empty practice branches. Keep crossover-only points selectable so
  // strict selection can still cover everything required by a linked task.
  function treeEnabled(questions) {
    const textbook = textbookMode();
    const relevant = new Set();
    for (const q of questions) {
      if (textbook) {
        for (const group of Object.values(q.textbook_requirements || {})) {
          for (const id of group.ids || []) relevant.add(id);
        }
      } else {
        for (const tag of [...(q.primary_spec_points || []), ...(q.crossover_spec_points || []), ...(q.dependency_spec_points || [])]) {
          for (const id of specIndex.leavesOf(tag)) relevant.add(id);
        }
      }
    }
    const visible = textbook ? textbooks.ids : subjectLeaves;
    return new Set(visible.filter(id => relevant.has(id) && (!coveredOnly() || learned.has(id))));
  }
  const setTexts = tierSpec.sections.flatMap((section) => section.topics.filter((topic) => topic.kind === 'set_text').flatMap((topic) => topic.points));
  const exactTariffs = !modes.includes('individual'); // essay subjects filter by exact mark tariff
  const bandOptions = exactTariffs
    ? [...new Set([...testEntries(pool, pool, bundle.questionsById).map(q => q.marks),
      ...pool.map(q => q.marks), ...state.bands.filter(id => /^=\d+$/.test(id)).map(id => Number(id.slice(1)))])]
      .sort((a, b) => a - b).map(marks => ({ id: `=${marks}`, label: plural(marks, 'mark'), min: marks, max: marks }))
    : MARK_BANDS;

  const textbookMode = () => Boolean(textbooks && state.topicOrganisation === 'textbook');
  const focusKey = () => timed()
    ? textbookMode() ? 'testTextbookFocus' : 'testFocus'
    : textbookMode() ? 'textbookFocus' : 'focus';
  const labelPoint = id => textbooks?.points.has(id) ? `${textbooks.points.get(id).book.short_title} · ${textbooks.points.get(id).code} ${textbooks.points.get(id).title}` : specIndex.label(id);
  const manualFocus = () => state[focusKey()];
  const coveredOnly = () => coveredFor(textbookMode());
  const chosenFocus = () => manualFocus();
  const activeFocus = () => textbookMode() ? null : chosenFocus();
  const activeTextbookFocus = () => textbookMode() ? chosenFocus() : null;

  const criteria = (extra = {}) => ({
    sourceTypes: sourceTypes(),
    focus: activeFocus(),
    focusMode: state.focusMode,
    focusScope: state.focusScope,
    selectionMode: state.selectionMode,
    textbookFocus: activeTextbookFocus(),
    learnedNamespace: textbookMode() ? 'textbook' : 'official',
    qualificationCodes: state.qualifications,
    curriculumPoints,
    contentYear: unitContentYears ? (state.curriculum.year === '12' ? 12 : state.curriculum.year === '13' && state.curriculum.year13Only ? 13 : null) : null,
    years: state.years.length ? state.years.map(Number) : null,
    series: state.series ? [state.series] : null,
    tiers: activeTiers(),
    paperIds: state.paper ? [state.paper] : null,
    sampleMode: state.sampleMode,
    study: state.study,
    learnedOnly: timed() ? true : coveredOnly(),
    testTopicSelectionOnly: timed(),
    sortBy: !timed() && state.shuffled ? 'shuffle' : state.sort,
    shuffleSeed: state.seed,
    ...extra,
  });

  function studyFields() {
    const allowed = tierPool().filter(question => {
      const paper = bundle.papersById.get(question.paper_id);
      return (!state.qualifications.length || eligibleQualificationCodes(question).some(code => state.qualifications.includes(code))) &&
        (!state.paper || question.paper_id === state.paper) &&
        (!state.years.length || state.years.includes(String(paper?.year))) &&
        (!state.series || state.series === paper?.series);
    });
    return study.controls(state.study, allowed);
  }

  function studyControls(fields = studyFields()) {
    if (!fields.length) return '';
    return html`<div class="study-filters">${fields.map(({ key, label, empty, options }) =>
      html`<label class="field" data-study-field="${key}">
        <span class="field__label">${label}</span>
        <select class="select select--sm" data-study="${key}">
          <option value="">${empty}</option>
          ${options.map(({ value, label: text }) => html`<option value="${value}" ${state.study[key] === value ? 'selected' : ''}>${text}</option>`)}
        </select>
      </label>`)}
      ${study.isFilm ? html`<p class="field__hint">Choose a film you studied. These questions allow it even if the task doesn’t name it. A second choice appears for valid combinations.</p>` : ''}
    </div>`;
  }

  function metadataControls(browser = false, otherFields = []) {
    const papers = [...new Set(tierPool().map((question) => question.paper_id))].map((id) => bundle.papersById.get(id)).filter(Boolean);
    const years = [...new Set(papers.map((paper) => paper.year).filter(Number.isInteger))].sort((a, b) => b - a);
    const series = [...new Set(papers.map((paper) => paper.series).filter(Boolean))];
    const tiers = [...new Set(scopedPool().map((question) => question.tier !== undefined ? question.tier : bundle.papersById.get(question.paper_id)?.tier).filter(Boolean))];
    const select = (key, label, values, all) => html`<label class="field"><span class="field__label">${label}</span><select class="select" data-filter="${key}"><option value="">${all}</option>${state[key] && !values.some((value) => String(value) === String(state[key])) ? html`<option value="${state[key]}" selected>Unavailable saved filter: ${state[key]}</option>` : ''}${values.map((value) => html`<option value="${value}" ${String(state[key]) === String(value) ? 'selected' : ''}>${value}</option>`)}</select></label>`;
    const hasYears = years.length > 1 || (years.length && papers.some(p => p.year == null)) || state.years.length;
    const hasTiers = !tiered && (tiers.length > 1 || state.tier);
    const hasPapers = hasYears || hasTiers || series.length > 1 || state.series || papers.length > 1 || state.paper;
    if (!hasPapers && !otherFields.length && !(qualificationOptions.length > 1 && (browser || showTestQualifications))) {
      return browser ? sourceControl() : '';
    }
    const papersAndYears = html`
      ${hasYears ? html`<fieldset class="field"><legend class="field__label">Exam years</legend><div class="chips">${[...new Set([...state.years, ...years.map(String)])].map((year) => html`<button type="button" class="chip" data-multi="years" data-value="${year}" aria-pressed="${state.years.includes(year)}">${year}${years.includes(Number(year)) ? '' : ' (unavailable)'}</button>`)}</div>${state.years.length ? html`<button type="button" class="linkbtn small" data-clear-group="years">Clear exam years</button>` : ''}</fieldset>` : ''}
      ${series.length > 1 || state.series ? select('series', 'Exam series', series, 'Any series') : ''}
      ${hasTiers ? select('tier', 'Tier', tiers, 'Any tier') : ''}
      ${papers.length > 1 || state.paper ? html`<label class="field"><span class="field__label">Exam sitting</span><select class="select" data-filter="paper"><option value="">Any paper</option>${state.paper && !papers.some((paper) => paper.paper_id === state.paper) ? html`<option value="${state.paper}" selected>Saved paper unavailable — clear this filter</option>` : ''}${papers.map((paper) => html`<option value="${paper.paper_id}" ${state.paper === paper.paper_id ? 'selected' : ''}>${paperOptionLabel(paper)}</option>`)}</select></label>` : ''}
    `;
    const qualifications = qualificationOptions.length > 1 ? html`<fieldset class="field"><legend class="field__label">Qualification</legend><div class="chips">${qualificationOptions.map(({code: value, label}) => html`<button type="button" class="chip" data-multi="qualifications" data-value="${value}" aria-pressed="${state.qualifications.includes(value)}">${label}</button>`)}</div><p class="field__hint">Both are included when neither is selected.</p></fieldset>` : '';
    return browser ? html`${qualifications}${studyControls(otherFields)}<div class="browser-paper-filters">${papersAndYears}
    </div>${sourceControl()}`
      : html`<details class="filter-details" ${state.years.length || state.series || state.tier || state.paper || (showTestQualifications && state.qualifications.length) ? 'open' : ''}><summary>Paper filters</summary><div class="stack">${showTestQualifications ? qualifications : ''}${papersAndYears}</div></details>`;
  }

  function focusSummary(browser = false) {
    const focus = manualFocus();
    if (focus === null) return browser ? 'Open a book or section to choose chapters and individual points.' : 'All topics are selected.';
    if (!focus.length) return 'No topics chosen.';
    return `${plural(focus.length, textbookMode() ? 'textbook subsection' : 'spec point')} selected.`;
  }

  function selectedPoints() {
    const focus = manualFocus();
    return focus?.length ? html`<details><summary>Review selected points</summary><div class="chips">${focus.map(id => html`<button type="button" class="chip" data-remove-focus="${id}" aria-label="Remove ${labelPoint(id)}">${labelPoint(id)} ×</button>`)}</div></details>` : '';
  }

  // The "Only topics I've covered" switch shown on the filter bar and the test builder.
  function coveredSwitch(builder) {
    if (!pupilTools) return '';
    const on = coveredOnly();
    const ticked = hasLearning(textbookMode());
    const hint = !ticked
      ? html`You haven’t ticked any topics for ${subject.subject} yet. <a href="${links.subject(subjectId)}">Tick covered topics</a>`
      : on
        ? html`${builder ? 'Your test only uses' : 'Only showing questions on'} topics you’ve ticked in My subjects. <a href="${links.subject(subjectId)}">Edit covered topics</a>`
        : html`${builder ? 'Your test can use' : 'Showing questions on'} every topic, including ones you haven’t covered yet.`;
    if (!builder) {
      return html`<label class="covered-pill ${on ? 'is-on' : ''}" title="${ticked ? 'Only show questions on topics you’ve ticked in My subjects' : `Tick topics for ${subject.subject} in My subjects first`}">
        <span class="switch"><input type="checkbox" role="switch" data-covered ${on ? 'checked' : ''} /><span aria-hidden="true"></span></span>
        <span class="covered-pill__text">Only topics I’ve covered</span>
      </label>`;
    }
    return html`<div class="covered-switch ${on ? 'is-on' : ''} covered-switch--builder">
      <label class="covered-switch__label">
        <span class="switch"><input type="checkbox" role="switch" data-covered ${on ? 'checked' : ''} /><span aria-hidden="true"></span></span>
        <span class="covered-switch__text">Only topics I’ve covered</span>
      </label>
      <p class="covered-switch__hint small">${hint}</p>
    </div>`;
  }

  function topicsControl(browser = false) {
    const learnedIds = textbookMode() ? textbooks.ids : subjectLeaves;
    const learnedCount = learnedIds.filter(id => learned.has(id)).length;
    return html`<fieldset class="field ${browser ? 'browser-topics' : ''}">
      <legend class="field__label">Topics</legend>
      ${topicOrganisationControl(state.topicOrganisation, {available: Boolean(textbooks)})}
      <p class="field__hint">${textbookMode() ? `Book numbers follow your supplied contents pages.${subject.textbook_example ? ` ${subject.textbook_example}` : ''}` : 'These are official exam-board references; textbook chapter numbers are separate.'}</p>
      ${curriculum.years.length ? html`<div data-curriculum></div>` : ''}
      ${browser && coveredOnly() ? html`<p class="field__hint">Showing the ${plural(learnedCount, textbookMode() ? 'textbook subsection' : 'spec point')} you’ve covered. Untick any you want to leave out. Turn off <b>Only topics I’ve covered</b> to see every topic. <a href="${links.subject(subjectId)}">Edit covered topics</a></p>` : ''}
      <div class="stack stack--sm" data-topic-picker>
        <p class="small muted" data-focus-summary>${focusSummary(browser)}</p>
        <div data-selected-points>${selectedPoints()}</div>
        ${!textbookMode() && setTexts.length ? html`<div class="chips" role="group" aria-label="Set texts">${setTexts.map(point => html`<button type="button" class="chip" data-text="${point.id}" aria-pressed="${state.focus?.includes(point.id) || false}">${point.title}</button>`)}</div>` : ''}
        ${browser ? '' : html`<button type="button" class="btn btn--sm" data-toggle-tree aria-expanded="${state.showTree}">${icon('list', {size: 15})} ${state.showTree ? 'Hide topic list' : 'Choose topics'}</button>`}
        <div class="focus-tree ${browser ? 'focus-tree--browser' : ''}" data-tree ${browser || state.showTree ? '' : 'hidden'}></div>
      </div>
      <fieldset class="field"><legend class="field__label">Question coverage</legend><div class="topic-choices">
        ${[['strict', 'Only these points'], ['crossover', 'Include crossover questions']].map(([id, label]) => html`<label class="check checkpoint"><input type="radio" name="question-coverage" data-topic-coverage="${id}" value="${id}" ${state.selectionMode === id ? 'checked' : ''} /><span>${label}</span></label>`)}
      </div><p class="field__hint">${state.selectionMode === 'strict' ? 'Every required topic must be in your selection.' : 'Questions may also need other topics; their references are shown on each question.'}</p></fieldset>
    </fieldset>`;
  }

  function sourceControl() {
    if (!hasAiQuestions || !isEnabled('aiPastPapers')) return '';
    return html`<fieldset class="field">
      <legend class="field__label">Question source</legend>
      <p class="field__hint">${SOURCE_CHOICES.find((choice) => choice.id === state.source)?.hint}</p>
      <div class="seg" role="radiogroup" aria-label="Question source">
        ${SOURCE_CHOICES.map((choice) => {
          const available = !choice.feature || (isEnabled(choice.feature) && hasAiQuestions);
          return html`<button type="button" class="seg__opt" role="radio" aria-checked="${state.source === choice.id}" data-source="${choice.id}" ${available ? '' : 'disabled'}>
            ${choice.label}
          </button>`;
        })}
      </div>
    </fieldset>`;
  }

  let tree = null;
  function mountTree() {
    const curriculumTarget = $('[data-curriculum]', element);
    if (curriculumTarget) {
      let mounting = true;
      mountCurriculumSelector(curriculumTarget, { curriculum: textbooks ? {...curriculum, books: []} : curriculum, specIndex, cumulativeYear13: unitContentYears, initial: state.curriculum, onChange: ({ visible, partial, state: next }) => {
        state.curriculum = next;
        curriculumPoints = unitContentYears && !next.bookId && !next.chapterId ? null : visible ? [...visible] : null;
        if (partial.size) {
          const note = document.createElement('p');
          note.className = 'small muted';
          note.textContent = 'Partially mapped points may contain questions beyond this chapter or year; check the specification tags.';
          curriculumTarget.append(note);
        }
        if (!mounting) { state.page = 1; save(); update({ keepControls: true }); }
      }});
      mounting = false;
    }
    const target = $('[data-tree]', element);
    if (!target || (timed() && !state.showTree)) {
      tree = null;
      return;
    }
    const scoped = tierPool();
    const enabledSet = treeEnabled(scoped);
    const all = [...enabledSet];
    const available = filterQuestions(scoped, criteria({ focus: null, textbookFocus: null,
      learnedOnly: coveredOnly(), testTopicSelectionOnly: false, sortBy: 'paper_order' }), engineContext).matches;
    const counts = textbookMode() ? textbooks.counts(available) : countByNode(available, specIndex);
    tree = mountSpecTree(target, {
      spec: textbookMode() ? textbooks.tree : tierSpec,
      filterLayout: !timed(),
      selected: manualFocus() === null ? all : manualFocus().filter((id) => !enabledSet || enabledSet.has(id)),
      enabled: enabledSet,
      hideDisabled: Boolean(enabledSet),
      noun: 'chosen',
      disabledHint: 'Not ticked as learned yet',
      topicMeta: (topic, { selected }) => {
        const count = counts.get(topic.id) || 0;
        return html`<span>${count} ${count === 1 ? 'question' : 'questions'}</span><span>${selected} chosen</span>`;
      },
      onChange: (selected) => {
        state[focusKey()] = timed() ? [...selected] : selected.size === all.length ? null : [...selected];
        state.page = 1;
        save();
        update({ keepControls: true }); // leave the tree as the student has it open
      },
    });
  }

  // ───────────────────────────────── timed test ─────────────────────────────────

  let currentTest = null;
  let addOpen = false;
  let addSearch = '';
  let addAll = false;
  let previewEntries = []; // entries matching the current settings, for Swap and Add
  const undoStack = [];
  const byMarks = () => state.testTarget === 'marks';
  const topicKey = (question) => specIndex.topicOf(question.primary_spec_points?.[0])?.id || '';
  const topicTitle = (question) => specIndex.topicOf(question.primary_spec_points?.[0])?.title || 'Question';
  const paperKey = (question) => {
    const paper = bundle.papersById.get(question.paper_id || question.parts?.[0]?.paper_id);
    return paper ? `${paper.year || ''} ${paper.series || ''} ${paper.title || ''}` : '';
  };
  const refOf = (question) => (question.is_linked_group ? linkedRef(question, bundle.papersById) : questionRef(question, bundle.papersById));
  const partsOfEntry = (question) => question.part_ids || [question.question_id];
  // Every test entry in the bank, so a saved test or an added question resolves whatever the filters say.
  let allEntriesCache = null;
  let allEntriesSource = null;
  const allEntries = () => {
    if (!allEntriesCache || allEntriesSource !== state.source) {
      allEntriesSource = state.source;
      allEntriesCache = new Map(testEntries(scopedPool(), pool, bundle.questionsById).map((question) => [question.question_id, question]));
    }
    return allEntriesCache;
  };
  const entryById = (id) => allEntries().get(id) || previewEntries.find((question) => question.question_id === id) || null;
  const defaultTestTitle = (minutes) => byMarks() && currentTest ? `${currentTest.total_marks}-mark test · ${subject.subject}` : `Custom ${fmtMinutes(minutes)} test · ${subject.subject}`;
  const testTitle = () => state.testTitle.trim() || defaultTestTitle(currentTest?.time_limit_minutes || state.minutes);
  /** A short fingerprint of everything that feeds the automatic pick. Hand edits last while it stays the same. */
  function buildKey(entries) {
    const text = JSON.stringify([state.testTarget, state.minutes, state.testMarks, state.difficulty, state.seed, state.preferUnseen, state.prioritiseWeak])
      + entries.map((question) => question.question_id).join(',');
    let hash = 2166136261;
    for (let index = 0; index < text.length; index++) hash = Math.imul(hash ^ text.charCodeAt(index), 16777619);
    return (hash >>> 0).toString(36);
  }
  const savedTests = () => (api.getProgress()?.preferences?.savedTests?.[subjectId] || []);
  async function writeSavedTests(list) {
    const all = { ...(api.getProgress()?.preferences?.savedTests || {}) };
    if (list.length) all[subjectId] = list; else delete all[subjectId];
    await api.setPreference('savedTests', all);
  }
  /** Change the test by hand: remember the step for Undo, then redraw the preview. */
  function editTest(mutate) {
    undoStack.push(JSON.stringify({ testEdit: state.testEdit, testPinned: state.testPinned, testOrder: state.testOrder, testTitle: state.testTitle, seed: state.seed }));
    if (undoStack.length > 30) undoStack.shift();
    const edit = state.testEdit || (state.testEdit = { key: currentTest.key, ids: null, timeLimit: null });
    if (!edit.ids) edit.ids = currentTest.questions.map((question) => question.question_id);
    mutate(edit);
    change(() => {}, { keepControls: true });
  }

  function builderControls(matches) {
    const perLevel = (id) => matches.filter((question) => question.difficulty === id).length;
    const mixedCount = matches.filter((question) => question.difficulty !== 'extra_hard').length;
    const levels = [...DIFFICULTIES.filter((d) => !d.beyondSpec || subject.extra_hard || perLevel(d.id) > 0), MIXED];
    return html`<div class="builder">
      <fieldset class="card ruled builder__card tilt-3">
        <i class="tape tape--c" aria-hidden="true"></i>
        <legend class="builder__title">Length</legend>
        <div class="seg seg--sm testtarget" role="radiogroup" aria-label="Fill the test by">
          <button type="button" class="seg__opt" role="radio" aria-checked="${!byMarks()}" data-test-target="minutes">${icon('clock', { size: 14 })} Time</button>
          <button type="button" class="seg__opt" role="radio" aria-checked="${byMarks()}" data-test-target="marks">${icon('target', { size: 14 })} Marks</button>
        </div>
        ${byMarks() ? html`<p class="hand builder__note">how many marks the test is out of</p>
        <div class="chips">
          ${TEST_MARKS.map((marks) => html`<button type="button" class="chip" data-test-marks="${marks}" aria-pressed="${state.testMarks === marks}">${marks} marks</button>`)}
          <label class="row row--tight row--nowrap small">
            <span class="muted">Custom</span>
            <input class="input input--sm input--num" type="number" min="5" max="300" step="1" value="${state.testMarks}" data-test-marks-input aria-label="Custom total marks, 5 to 300" />
          </label>
        </div>
        <p class="field__hint">The time limit is set from how long the questions take. You can change it on the test.</p>` : html`
        <p class="hand builder__note">${!pupilTools ? 'roughly how long pupils have' : 'roughly how long you have'}</p>
        <div class="chips">
          ${TEST_DURATIONS.map((minutes) => html`<button type="button" class="chip" data-minutes="${minutes}" aria-pressed="${state.minutes === minutes}">${fmtMinutes(minutes)}</button>`)}
          <label class="row row--tight row--nowrap small">
            <span class="muted">Custom</span>
            <input class="input input--sm input--num" type="number" min="5" max="240" step="5" value="${state.minutes}" data-minutes-input aria-label="Custom length in minutes, 5 to 240" aria-describedby="minutes-error" />
          </label>
        </div>
        <p class="small field__error" id="minutes-error" data-minutes-error role="alert" hidden>Choose a length from 5 to 240 minutes.</p>`}
      </fieldset>
      <fieldset class="card ruled builder__card tilt-2">
        <i class="tape tape--c" aria-hidden="true"></i>
        <legend class="builder__title">Difficulty</legend>
        <p class="hand builder__note">numbers show how many questions match</p>
        <div class="chips" role="radiogroup" aria-label="Difficulty">
          ${levels.map((level) => {
            const count = level.id === 'mixed' ? mixedCount : perLevel(level.id);
            return html`<button type="button" class="chip chip--difficulty chip--difficulty-${level.id}" role="radio" aria-checked="${state.difficulty === level.id}" data-difficulty="${level.id}" title="${level.description}">
              ${level.label}<span class="chip__count">${count}</span>
            </button>`;
          })}
        </div>
        <p class="field__hint">${(DIFFICULTIES.find((d) => d.id === state.difficulty) || MIXED).description}</p>
      </fieldset>
      <div class="card ruled builder__card builder__card--wide tilt-3">
        <i class="tape tape--l" aria-hidden="true"></i>
        <h2 class="builder__title">Topics</h2>
        <button type="button" class="btn btn--sm filter-reset" data-reset-filters>Reset filters</button>
        ${coveredSwitch(true)}
        <p class="hand builder__note">${!pupilTools ? 'Starts with every topic. Add or remove topics below.' : coveredOnly() ? 'Starts with the topics you’ve covered. Add or remove topics below for this test only; your saved topics won’t change.' : 'Starts with every topic. Add or remove topics below for this test only.'}</p>
        <div class="stack">${studyControls()}${topicsControl()} ${metadataControls()} ${sourceControl()}</div>
      </div>
      ${teaching ? '' : html`<fieldset class="card ruled builder__card tilt-1">
        <i class="tape tape--c" aria-hidden="true"></i>
        <legend class="builder__title">Question choice</legend>
        <label class="check"><input type="checkbox" data-flag="preferUnseen" ${state.preferUnseen ? 'checked' : ''} /><span>Prefer questions I haven’t done yet</span></label>
        <label class="check"><input type="checkbox" data-flag="prioritiseWeak" ${state.prioritiseWeak ? 'checked' : ''} /><span>Bring back questions I scored below 70% on</span></label>
      </fieldset>`}
    </div>`;
  }

  function testPreview(unitMatches, lockedCount) {
    // A linked group goes into a test whole or not at all, and counts as one question.
    const matches = testEntries(unitMatches, pool, bundle.questionsById);
    previewEntries = matches;
    const key = buildKey(matches);
    state.testPinned = state.testPinned.filter((id) => entryById(id));
    const pinned = state.testPinned.map(entryById).filter(Boolean);
    const built = buildTest(matches, {
      minutes: state.minutes,
      marks: byMarks() ? state.testMarks : null,
      difficulty: state.difficulty,
      seed: state.seed,
      latestAttempts: latest,
      preferUnseen: state.preferUnseen,
      prioritiseWeak: state.prioritiseWeak,
      topicOf: topicKey,
      pinned,
    });
    // New settings or a shuffle start a fresh pick; only pinned questions carry over.
    if (state.testEdit && state.testEdit.key !== key) state.testEdit = null;
    const edit = state.testEdit;
    const picked = edit?.ids ? edit.ids.map(entryById).filter(Boolean) : built.questions;
    const questions = state.testOrder === 'custom' ? picked : orderTest(picked, state.testOrder, { topicOf: topicTitle, paperOf: paperKey });
    const totalMinutes = Math.round(sum(questions, minutesOf) * 10) / 10;
    const suggested = edit?.ids
      ? (byMarks() ? Math.max(5, Math.ceil(totalMinutes / 5) * 5) : Math.max(state.minutes, Math.ceil(totalMinutes)))
      : built.time_limit_minutes;
    const mix = {};
    for (const question of questions) mix[question.difficulty] = (mix[question.difficulty] || 0) + 1;
    currentTest = {
      ...built,
      key,
      edited: Boolean(edit?.ids),
      questions,
      question_ids: expandLinkedIds(questions.map((question) => question.question_id), bundle.questionsById),
      total_minutes: totalMinutes,
      total_marks: sum(questions, (question) => question.marks),
      suggested_minutes: suggested,
      time_limit_minutes: edit?.timeLimit || suggested,
      short: edit?.ids ? false : built.short,
      mix,
      topics: [...new Set(questions.map(topicTitle))],
    };
    currentTest.title = testTitle();
    const test = currentTest;
    if (!test.questions.length) {
      return html`<div class="card">
        ${emptyState({
          iconName: 'filter',
          title: 'No questions match yet',
          text: !manualFocus()?.length
            ? 'Choose one or more topics in the list to build this test. Your saved learned topics will stay unchanged.'
            : lockedCount
              ? `${plural(lockedCount, 'question')} need topics you haven’t learned or selected for this test. Add those topics to this test or widen your selection.`
              : 'Try another difficulty, widen your topics, or check the current paper, tier and module filters.',
          action: html`<button type="button" class="btn" data-reset-filters>Reset filters</button>`,
        })}
      </div>`;
    }
    const testPapers = test.question_ids.map(id => bundle.papersById.get(bundle.questionsById.get(id)?.paper_id));
    return html`<div class="card testpreview tilt-2">
      ${doodle('paperclip', 'testpreview__clip')}
      <header class="testpreview__band"><h2>${teaching ? 'This homework' : !pupilTools ? 'This test' : 'Your test'}</h2><span class="hand">${!pupilTools ? 'same test for every pupil' : 'ready when you are'}</span></header>
      <div class="testpreview__body stack">
        ${practiceFormulaeLinks(testPapers)}
        ${practiceReferencePanel(testPapers)}
        <label class="field testname"><span class="field__label">Test name</span>
          <input class="input" type="text" maxlength="80" value="${state.testTitle}" placeholder="${defaultTestTitle(test.time_limit_minutes)}" data-test-title /></label>
        ${testTotals(test)}
        ${pupilTools && extraTimeOf(api.getProgress().preferences)
          ? html`<p class="small muted">${icon('clock', { size: 14 })} With your ${extraTimeOf(api.getProgress().preferences)}% extra time, the clock gives you <strong class="nowrap">${fmtMinutes(withExtraTime(test.time_limit_minutes, extraTimeOf(api.getProgress().preferences)))}</strong>. <a href="${links.account()}">Change</a></p>`
          : ''}
        ${!test.edited && !byMarks() && test.time_limit_minutes > test.target_minutes
          ? banner(html`The shortest question that matches needs about ${fmtMinutes(test.total_minutes)}. That’s how much time this test will give ${pupilTools ? 'you' : 'pupils'}.`)
          : ''}
        ${test.short
          ? banner(
              html`Only <strong>${fmtMinutes(test.available_minutes)}</strong> of questions match these settings, so this test is shorter than ${state.minutes} minutes. Widen
                the topics or difficulty for a full-length test.`,
              { type: 'warn' },
            )
          : ''}
        <div class="testtools">
          <label class="testtools__order"><span class="small muted">Order</span>
            <select class="select select--sm" data-test-order aria-label="Question order">
              ${Object.entries(TEST_ORDERS).map(([id, label]) => html`<option value="${id}" ${state.testOrder === id ? 'selected' : ''} ${id === 'custom' && state.testOrder !== 'custom' ? 'disabled' : ''}>${label}</option>`)}
            </select></label>
          <button type="button" class="btn btn--sm" data-test-undo ${undoStack.length ? '' : 'disabled'}>${icon('refresh', { size: 14 })} Undo</button>
        </div>
        <ol class="testlist testlist--edit" data-test-list>
          ${test.questions.map((question, index) => {
            const isPinned = state.testPinned.includes(question.question_id);
            return html`<li class="testrow ${isPinned ? 'is-pinned' : ''}" draggable="true" data-test-row="${question.question_id}">
                <span class="testrow__grip" aria-hidden="true" title="Drag to move">${icon('grip', { size: 16 })}</span>
                <details data-test-preview="${index}">
                  <summary class="testrow__summary">
                    <span class="testlist__num">${index + 1}</span>
                    <span class="testlist__topic">${topicTitle(question)}${question.is_linked_group ? html` <span class="small muted">· ${question.parts.length} linked parts</span>` : ''}</span>
                  </summary>
                  <div class="stack stack--sm" data-test-preview-body></div>
                </details>
                <span class="testrow__meta small" title="about ${fmtMinutes(Math.max(1, Math.round(minutesOf(question))))}">${difficultyBadge(question.difficulty)}<span class="muted nowrap">${plural(question.marks, 'mark')}</span></span>
                <span class="testrow__tools">
                  <button type="button" class="iconbtn iconbtn--up" data-test-move="up" data-id="${question.question_id}" aria-label="Move question ${index + 1} up" ${index ? '' : 'disabled'}>${icon('chevronDown', { size: 15 })}</button>
                  <button type="button" class="iconbtn" data-test-move="down" data-id="${question.question_id}" aria-label="Move question ${index + 1} down" ${index < test.questions.length - 1 ? '' : 'disabled'}>${icon('chevronDown', { size: 15 })}</button>
                  <button type="button" class="iconbtn ${isPinned ? 'is-on' : ''}" data-test-pin="${question.question_id}" aria-pressed="${isPinned}" aria-label="${isPinned ? 'Unpin' : 'Pin'} question ${index + 1}" title="${isPinned ? 'Pinned: stays when you shuffle' : 'Pin: keep this question when you shuffle'}">${icon(isPinned ? 'lock' : 'unlock', { size: 15 })}</button>
                  <button type="button" class="iconbtn" data-test-swap="${question.question_id}" aria-label="Swap question ${index + 1} for a similar one" title="Swap for a similar question">${icon('shuffle', { size: 15 })}</button>
                  <button type="button" class="iconbtn" data-test-remove="${question.question_id}" aria-label="Remove question ${index + 1}" title="Remove">${icon('x', { size: 15 })}</button>
                </span>
              </li>`;
          })}
        </ol>
        ${addQuestionPanel()}
        ${timeLimitControl(test)}
        <div class="testpreview__actions">
          <button type="button" class="btn btn--lg" data-shuffle title="${state.testPinned.length ? 'Pinned questions stay' : ''}">${icon('shuffle', { size: 16 })} ${state.testPinned.length ? `Shuffle the rest` : 'Shuffle'}</button>
          <button type="button" class="btn btn--lg" data-export-test="built">Export PDF</button>
          <button type="button" class="btn btn--lg" data-save-test>${icon('download', { size: 16 })} Save test</button>
          ${teaching ? html`<button type="button" class="btn btn--primary btn--lg" data-set-homework="test">Set as homework</button>` : html`${canSetHw ? html`<button type="button" class="btn ${canStart ? '' : 'btn--primary'} btn--lg" data-hw-draft="test">${icon('cap', { size: 16 })} Set as homework</button>` : ''}${canStart ? html`<button type="button" class="btn btn--primary btn--lg" data-start-test>Start test</button>` : ''}`}
        </div>
        ${teaching || !canStart ? '' : html`<p class="hand testpreview__luck">good luck! you’ve got this</p>
        <p class="hand testpreview__note">the clock starts when you press start</p>`}
        <p class="small muted">
          ${teaching ? `Every pupil gets these exact questions, with ${test.total_minutes} minutes as the suggested time.` : !pupilTools ? `Set it as homework and every pupil gets these exact questions, with ${test.total_minutes} minutes as the suggested time.` : user ? 'At the end you mark your answers against the mark scheme, and the result is saved to your Data Hub.' : 'At the end you mark your answers against the mark scheme. Create a free account to save your result across your devices.'}
          ${lockedCount ? html`${plural(lockedCount, 'question')} left out because ${lockedCount === 1 ? 'it needs' : 'they need'} topics you have not ticked.` : ''}
        </p>
        ${savedTestsPanel()}
      </div>
    </div>`;
  }

  /** Questions, marks and minutes against the target, the difficulty mix and the topics covered. Redrawn on every edit. */
  function testTotals(test) {
    const target = byMarks()
      ? html`<div class="${test.total_marks > test.target_marks ? 'is-over' : ''}"><b>${test.total_marks}</b><span>of ${test.target_marks} marks</span></div>`
      : html`<div><b>${test.total_marks}</b><span>marks</span></div>`;
    const minutes = byMarks()
      ? html`<div><b>${test.total_minutes}</b><span>minutes</span></div>`
      : html`<div class="${test.total_minutes > state.minutes + 1 ? 'is-over' : ''}"><b>${test.total_minutes}</b><span>of ${state.minutes} minutes</span></div>`;
    const levels = DIFFICULTIES.filter((d) => test.mix[d.id]);
    const count = test.questions.length || 1;
    return html`<div class="glance glance--3" data-test-totals>
        <div><b>${test.questions.length}</b><span>questions</span></div>
        ${target}${minutes}
      </div>
      <div class="testmix">
        <div class="testmix__bar" role="img" aria-label="${levels.map((d) => `${test.mix[d.id]} ${d.label.toLowerCase()}`).join(', ')}">
          ${levels.map((d) => html`<span class="testmix__seg testmix__seg--${d.id}" style="flex:${test.mix[d.id] / count}" title="${test.mix[d.id]} ${d.label}"></span>`)}
        </div>
        <p class="small muted testmix__legend">${levels.map((d) => html`<span class="nowrap"><i class="testmix__dot testmix__seg--${d.id}"></i>${test.mix[d.id]} ${d.label.toLowerCase()}</span> `)}</p>
        <details class="testmix__topics"><summary class="small">Covers ${plural(test.topics.length, 'topic')}</summary>
          <ul class="small">${test.topics.map((title) => html`<li>${title}</li>`)}</ul></details>
      </div>`;
  }

  function timeLimitControl(test) {
    const own = Boolean(state.testEdit?.timeLimit);
    return html`<div class="testlimit">
      <label class="row row--tight row--nowrap"><span class="field__label">Time limit</span>
        <input class="input input--sm input--num" type="number" min="1" max="300" step="1" value="${test.time_limit_minutes}" data-test-limit aria-label="Time limit in minutes" />
        <span class="small muted">min</span></label>
      <span class="small muted">${own ? html`suggested ${fmtMinutes(test.suggested_minutes)} · <button type="button" class="linkbtn small" data-test-limit-reset>Use suggested</button>` : 'set from your length and the questions'}</span>
    </div>`;
  }

  function addQuestionPanel() {
    return html`<details class="testadd" data-test-add ${addOpen ? 'open' : ''}>
      <summary class="btn btn--sm">${icon('plus', { size: 14 })} Add a question</summary>
      <div class="testadd__panel stack stack--sm">
        <div class="row row--tight">
          <label class="searchbox testadd__search">${icon('search', { size: 16 })}<input class="input input--sm" type="search" placeholder="Search topic, spec code, paper or words" value="${addSearch}" data-test-add-search aria-label="Search questions to add" /></label>
          <label class="check small"><input type="checkbox" data-test-add-all ${addAll ? 'checked' : ''} /><span>All topics and difficulties</span></label>
        </div>
        <ul class="testadd__results" data-test-add-results>${addResults()}</ul>
      </div>
    </details>`;
  }

  function addResults() {
    const inTest = new Set((currentTest?.questions || []).flatMap(partsOfEntry));
    const source = addAll ? [...allEntries().values()] : previewEntries;
    const words = addSearch.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const found = [];
    for (const question of source) {
      if (partsOfEntry(question).some((id) => inTest.has(id))) continue;
      if (words.length) {
        const text = `${topicTitle(question)} ${(question.primary_spec_points || []).join(' ')} ${String(refOf(question)).replace(/<[^>]+>/g, ' ')} ${question.preview_text || ''}`.toLowerCase();
        if (!words.every((word) => text.includes(word))) continue;
      }
      found.push(question);
      if (found.length >= 8) break;
    }
    if (!found.length) return html`<li class="small muted">No other questions match${words.length ? ' that search' : ''}.${addAll ? '' : ' Tick “All topics and difficulties” to look wider.'}</li>`;
    return found.map((question) => html`<li class="testadd__item">
      <b class="testadd__title">${topicTitle(question)}</b>
      <button type="button" class="btn btn--sm testadd__btn" data-test-add-id="${question.question_id}" aria-label="Add ${topicTitle(question)}, ${plural(question.marks, 'mark')}">${icon('plus', { size: 14 })} Add</button>
      <span class="testadd__ref small muted">${refOf(question)}</span>
      <span class="testrow__meta testadd__meta small">${difficultyBadge(question.difficulty)}<span class="muted nowrap">${plural(question.marks, 'mark')} · ${fmtMinutes(Math.max(1, Math.round(minutesOf(question))))}</span></span>
      ${question.preview_text ? html`<span class="testadd__snip small">${question.preview_text.slice(0, 140)}${question.preview_text.length > 140 ? '…' : ''}</span>` : ''}
    </li>`);
  }

  function savedTestsPanel() {
    const list = savedTests();
    if (!list.length) return '';
    return html`<details class="testsaved"><summary class="small"><b>Saved tests (${list.length})</b></summary>
      <ul class="testsaved__list">${list.map((saved) => html`<li>
        <span><b>${saved.title}</b> <span class="small muted">· ${plural(saved.ids.length, 'question')} · saved ${fmtRelative(saved.saved_at).toLowerCase()}</span></span>
        <span class="row row--tight"><button type="button" class="btn btn--sm" data-open-saved-test="${saved.id}">Open</button>
        <button type="button" class="linkbtn small" data-delete-saved-test="${saved.id}">Delete</button></span>
      </li>`)}</ul></details>`;
  }

  // ───────────────────────────────── question browser / picker ─────────────────────────────────

  function browserFilters(base) {
    const count = (predicate) => base.filter(predicate).length;
    const focus = manualFocus();
    const topicsValue = focus === null ? (coveredOnly() ? 'Covered' : 'All') : !focus.length ? 'None' : `${focus.length} chosen`;
    const pick = (values, labelOf) => (values.length ? (values.length > 2 ? `${values.length} chosen` : values.map(labelOf).join(', ')) : 'Any');
    const difficultyValue = pick(state.difficulties, (id) => DIFFICULTIES.find((d) => d.id === id)?.label || id);
    const marksValue = state.markMin !== '' || state.markMax !== '' ? `${state.markMin || 0}–${state.markMax || 'any'}` : pick(state.bands, (id) => bandOptions.find((b) => b.id === id)?.label || id);
    const progressValue = pick(state.markStatuses, (id) => PROGRESS_FILTERS[id]);
    const studyOptions = studyFields();
    const mainFields = study.isFilm || study.isEnglish ? studyOptions
      : studyOptions.filter(field => !['material', 'section', 'eligibility'].includes(field.key)).slice(0, 2);
    const otherFields = studyOptions.filter(field => !mainFields.includes(field));
    const more = metadataControls(true, otherFields);
    const moreCount = otherFields.filter(f => state.study[f.key]).length + state.years.length + state.qualifications.length +
      [state.series, tiered ? '' : state.tier, state.paper, state.source !== 'official'].filter(Boolean).length;
    const pop = (key, label, value, body, wide = false) => html`<details class="fpop" data-section="fpop-${key}">
        <summary class="fpop__btn"><span class="fpop__label">${label}</span><span class="fpop__value ${['Any', 'All', 'Year, paper'].includes(value) ? '' : 'is-set'}">${value}</span>${icon('chevronDown', { size: 14 })}</summary>
        <div class="fpop__panel ${wide ? 'fpop__panel--wide' : ''}">${body}</div>
      </details>`;
    const searchControls = html`
        <label class="fbar__search searchbox">${icon('search', { size: 16 })}<input class="input input--sm" type="search" placeholder="${study.isEnglish ? 'Try P1 Q2 or language analysis' : study.isFilm ? 'Try a film pair or essay term' : 'Search text, P1 Q2 or spec code'}" value="${state.search}" data-search aria-label="Search text or spec code" /></label>
        <button type="button" class="linkbtn small fbar__reset" data-reset-filters>Reset</button>`;
    return html`<div class="card question-filters fbar" aria-labelledby="question-filters-title">
      <i class="tape tape--c" aria-hidden="true"></i>
      <h2 class="sr-only" id="question-filters-title">Filter questions</h2>
      ${mainFields.length ? html`<div class="fbar__quick">
        ${studyControls(mainFields)}
        ${searchControls}
      </div>` : ''}
      <div class="fbar__row">
        ${coveredSwitch(false)}
        ${pop('topics', 'Topics', topicsValue, topicsControl(true), true)}
        ${state.difficulties.length || new Set(base.map(q => q.difficulty)).size > 1 ? pop('difficulty', 'Difficulty', difficultyValue, html`<fieldset class="field"><legend class="field__label">Difficulty</legend><div class="chips">
          ${DIFFICULTIES.map((d) => html`<button type="button" class="chip chip--difficulty chip--difficulty-${d.id}" data-multi="difficulties" data-value="${d.id}" aria-pressed="${state.difficulties.includes(d.id)}" title="${d.description}">${d.label}<span class="chip__count">${count((q) => q.difficulty === d.id)}</span></button>`)}
        </div>${state.difficulties.length ? html`<button type="button" class="linkbtn small" data-clear-group="difficulties">Clear difficulty</button>` : ''}</fieldset>`) : ''}
        ${pop('marks', 'Marks', marksValue, html`<fieldset class="field"><legend class="field__label">${exactTariffs ? 'Marks (essay length)' : 'Marks'}</legend><div class="chips">
          ${bandOptions.map((band) => html`<button type="button" class="chip" data-multi="bands" data-value="${band.id}" ${state.bands.includes(band.id) || base.some(q => q.marks >= band.min && q.marks <= band.max) ? '' : 'hidden'} aria-pressed="${state.bands.includes(band.id)}">${band.label}<span class="chip__count">${count((q) => q.marks >= band.min && q.marks <= band.max)}</span></button>`)}
        </div>${state.bands.length ? html`<button type="button" class="linkbtn small" data-clear-group="bands">Clear marks</button>` : ''}
          <p class="field__hint">Or use an exact range:</p>
          <div class="filter-grid filter-grid--two">${[['markMin', 'Minimum'], ['markMax', 'Maximum']].map(([key, label]) => html`<label class="field"><span class="field__label">${label}</span><input type="number" class="input" min="0" step="1" value="${state[key]}" data-filter="${key}" /></label>`)}</div>
          ${state.markMin !== '' && state.markMax !== '' && Number(state.markMin) > Number(state.markMax) ? html`<p class="form-error" role="status">Minimum must not exceed maximum. No questions match this range.</p>` : ''}
        </fieldset>`)}
        ${!pupilTools ? '' : pop('progress', 'Progress', progressValue, html`<fieldset class="field"><legend class="field__label">My progress</legend><div class="progress-checkpoints">
          ${Object.entries(PROGRESS_FILTERS).map(([value, label]) => html`<label class="check checkpoint"><input type="checkbox" data-progress="${value}" ${state.markStatuses.includes(value) ? 'checked' : ''} /><span>${label}</span></label>`)}
        </div><p class="field__hint">Leave all unticked to see every question.</p></fieldset>`)}
        ${more ? pop('more', 'More', moreCount ? `${moreCount} set` : 'Year, paper', html`<div class="stack">${more}</div>`, true) : ''}
        <label class="fbar__sort"><span class="sr-only">Sort</span><select class="select select--sm" data-sort aria-label="Sort questions">
          <option value="" disabled ${state.shuffled ? 'selected' : ''}>Sort</option>
          ${Object.entries(SORTS).map(([id, label]) => html`<option value="${id}" ${!state.shuffled && state.sort === id ? 'selected' : ''}>${label}</option>`)}
        </select></label>
        ${mainFields.length ? '' : searchControls}
      </div>
    </div>`;
  }

  /** Which go is open: a new one, or an earlier one being changed. */
  function goLine(cardId) {
    const options = goOptions(cardId);
    if (!options.length) return '';
    const go = currentGo(cardId);
    const text = needsChoice(cardId)
      ? html`You have done this ${options.length === 1 ? 'once' : `${options.length} times`} before.`
      : go ? html`<b>Changing your attempt from ${whenLabel(go.when)}</b> ${goScore(go)}` : html`<b>New attempt</b> <span class="muted">· your ${options.length === 1 ? 'earlier attempt is' : `${options.length} earlier attempts are`} kept</span>`;
    return html`<p class="goline small">${icon('refresh', { size: 14 })}<span>${text}</span><button type="button" class="linkbtn small" data-choose-go="${cardId}">${needsChoice(cardId) ? 'Choose an attempt' : 'Switch'}</button></p>`;
  }

  /** Under the slider: what happened to the mark (saved in place, no button), an undo, and a nudge for guests. */
  function markFoot(cardId, { saved = '', canUndo = false, group = false } = {}) {
    return html`<div class="markfoot small">
      <span class="markfoot__saved" role="status" data-mark-confirmation ${saved ? '' : 'hidden'}>${saved}</span>
      ${group
        ? html`<button type="button" class="linkbtn small" data-undo-group="${cardId}" ${canUndo ? '' : 'hidden'}>Undo last save</button>`
        : html`<button type="button" class="linkbtn small" data-undo="${cardId}" ${canUndo ? '' : 'hidden'}>Undo last save</button>`}
      ${user ? '' : html`<span class="muted">Marks are not kept yet. <button type="button" class="linkbtn small" data-signup>Create a free account</button> to save your scores.</span>`}
    </div>
    <p class="small form-error" role="alert" data-mark-error hidden></p>`;
  }

  /** The examiner's report toggle. It opens a panel under the question or mark scheme, whichever is showing. */
  function reportButton(id, paper) {
    if (!hasExaminerReport(paper)) return '';
    const open = state.reportQuestions.includes(id);
    const title = reportLabel(paper);
    return html`<button type="button" class="btn btn--sm ${open ? 'is-on' : ''}" data-report="${id}" aria-expanded="${open}">${icon('book', { size: 15 })} ${open ? `Hide ${title.toLowerCase()}` : title}</button>`;
  }

  function questionCard(question, { locked = null, partsMissing = null } = {}) {
    if (question.is_linked_group) return linkedCard(question, { locked, partsMissing });
    const attempt = latest.get(question.question_id);
    const selected = state.selected.includes(question.question_id);
    if (locked) {
      return html`<article class="qcard is-locked">
        <span class="qcard__select muted">${icon('lock', { size: 16, label: 'Locked' })}</span>
        <div style="min-width:0">
          <p class="qcard__ref">${questionRef(question, bundle.papersById)}</p>
          <p class="small">Needs: ${locked.slice(0, 4).map((id) => specIndex.label(id)).join(' · ')}${locked.length > 4 ? ` and ${locked.length - 4} more` : ''}</p>
        </div>
        <div class="qcard__side">${marksPill(question.marks)}</div>
      </article>`;
    }
    const open = !state.closedQuestions.includes(question.question_id);
    const schemeOpen = state.schemeQuestions.includes(question.question_id);
    const qid = question.question_id;
    const value = markOfPart(qid);
    const current = partAttempt(qid, qid);
    const changing = Boolean(current && !current.waiting);
    const canUndo = changing && Boolean(current.inline || current.mark_edits?.length);
    const goes = goOptions(qid).length;
    const paper = bundle.papersById.get(question.paper_id);
    const reportOpen = hasExaminerReport(paper) && state.reportQuestions.includes(qid);
    return html`<article class="qcard ${selected ? 'is-selected' : ''}" data-card="${qid}">
      <span class="qcard__select">
        <input type="checkbox" class="tree__check" data-select="${question.question_id}" ${selected ? 'checked' : ''} aria-label="Add ${questionRef(question, bundle.papersById)} to set" />
      </span>
      <div style="min-width:0">
        <p class="qcard__ref">${questionRef(question, bundle.papersById)} ${!pupilTools ? '' : html`${attempt ? html`<span class="tag">Saved ${attempt.marks_awarded}/${attempt.max_marks}</span>` : ''}${waiting.has(qid) ? html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Answered, not marked</span>` : attempt ? '' : html`<span class="tag">Not tried yet</span>`}${goes > 1 ? html`<span class="tag">${goes} attempts</span>` : ''}`}</p>
        <p class="small muted">${subject.board} · ${subject.subject} · ${question.level || subject.level}${Number.isInteger(paper?.year) ? ` · ${paper.year}` : ''}${paper?.series && paper.series !== 'Demo' ? ` · ${paper.series}` : ''}</p>
        ${questionMeta(question, { specIndex, level: levelLabel(question, subject, bundle.papers), organisation: state.topicOrganisation, referencesOpen: state.referenceQuestions.includes(question.question_id) })}
        ${!open ? html`<p class="qcard__text">${questionSnippet(question)}</p>` : ''}
        ${open ? html`${practiceFormulaeLinks([paper])}${practiceReferencePanel([paper], { questions: [question] })}<div class="qsplit" data-qlayout="below">
          <div class="qsplit__main ${schemeOpen ? 'is-scheme is-compare' : ''}">
            <div class="qcompare__question" data-zoom-src="Question · ${questionRef(question, bundle.papersById)}">
              <div class="qsplit__head"><span class="field__label">Question</span>${zoomButton('question')}</div>
              ${questionBody(question, { contextOpen: state.contextQuestions.includes(question.question_id) })}
              ${mistakeSlot(question)}
            </div>
            ${schemeOpen ? html`<div class="qcompare__scheme" data-zoom-src="Mark scheme · ${questionRef(question, bundle.papersById)}">
              <div class="qsplit__head" tabindex="-1"><span class="field__label">${icon('eye', { size: 14 })} Mark scheme</span>${zoomButton('mark scheme')}</div>
              ${markSchemeBody(question)}
            </div>` : ''}
            ${reportOpen ? reportPanel({ key: qid, units: [question], paper, view: schemeOpen ? 'scheme' : 'question', label: reportQuestionLabel(question), closeAttr: html`data-report="${qid}"` }) : ''}
          </div>
          <div class="qsplit__side stack stack--sm">
            ${pupilTools ? html`${goLine(qid)}
            ${isChoiceOnly(question) ? choiceOnlyAnswer(question, answerOf(qid), questionRef(question, bundle.papersById)) : html`
              ${writingControls(qid, qid, Boolean(state.inkOpen[qid]), question.marks)}
              ${writtenAnswer({ question, value: answerOf(qid), accessibleLabel: `Your answer to ${questionRef(question, bundle.papersById)}`,
                hidden: Boolean(state.inkOpen[qid] || hasPaper(qid, qid)) })}`}
            ${draftStatusLine(qid)}
            ${aiControlsPractice(question, qid, question.question_id)}
            ${schemeOpen ? html`<section class="markbox stack stack--sm">
              ${markPicker({ id: question.question_id, automaticCredit: question.response_type === 'automatic_credit', max: question.marks, value, attr: 'mark' })}
              ${markFoot(qid, { saved: changing && current && !current.waiting ? `Saved ${current.marks_awarded}/${question.marks}` : '', canUndo })}
            </section>` : ''}` : ''}
            <div class="row row--tight">
              <button type="button" class="btn btn--sm ${schemeOpen ? '' : 'btn--primary'}" data-scheme="${question.question_id}" aria-expanded="${schemeOpen}">${schemeOpen ? html`${icon('chevronLeft', { size: 15 })} Back to question` : html`${icon('eye', { size: 15 })} Show mark scheme`}</button>
              ${reportButton(qid, paper)}
              ${pupilTools ? html`<button type="button" class="btn btn--sm ${schemeOpen ? 'btn--primary' : ''}" data-next="${qid}">Next question ${icon('chevronRight', { size: 15 })}</button>` : ''}
              ${paper ? html`<a class="btn btn--sm" href="${links.paper(subjectId, question.paper_id)}">View full paper</a>` : ''}
            </div>
          </div>
        </div>` : ''}
      </div>
      <div class="qcard__side">${marksPill(question.marks)}<button type="button" class="btn btn--sm" data-open="${question.question_id}" aria-expanded="${open}">${open ? 'Hide question' : 'Show question'}</button></div>
    </article>`;
  }

  /**
   * A linked group (engine/linked-parts.js): the question's introduction once, then every
   * part with its own crop and answer box. The mark scheme view gives each part its own
   * scheme and marks; one button saves them all, as an attempt on each part.
   */
  function linkedCard(entry, { locked = null, partsMissing = null } = {}) {
    const id = entry.question_id;
    const ref = linkedRef(entry, bundle.papersById);
    const label = (part) => linkedPartLabel(part, entry);
    if (locked) {
      return html`<article class="qcard is-locked qgroup">
        <span class="qcard__select muted">${icon('lock', { size: 16, label: 'Locked' })}</span>
        <div style="min-width:0">
          <p class="qcard__ref">${ref} <span class="tag">${entry.parts.length} linked parts</span></p>
          <p class="small">Shown as one question, so every part has to be on a topic you have learned.</p>
          <div class="qgroup__lockparts">${entry.parts.map((part) => {
            const missing = partsMissing?.get(part.question_id) || [];
            const own = missing.filter((point) => specIndex.expand([...(part.primary_spec_points || []), ...(part.crossover_spec_points || [])]).has(point));
            return own.length
              ? html`<span class="is-missing">${label(part)} needs: ${own.slice(0, 2).map((point) => specIndex.label(point)).join(' · ')}${own.length > 2 ? ` and ${own.length - 2} more` : ''}</span>`
              : html`<span class="is-ok">${label(part)} learned</span>`;
          })}</div>
        </div>
        <div class="qcard__side">${marksPill(entry.marks)}</div>
      </article>`;
    }
    const selected = state.selected.includes(id);
    const open = !state.closedQuestions.includes(id);
    const schemeOpen = state.schemeQuestions.includes(id);
    const reportOpen = hasExaminerReport(bundle.papersById.get(entry.paper_id)) && state.reportQuestions.includes(id);
    const attempts = entry.parts.map((part) => latest.get(part.question_id));
    const saved = attempts.every(Boolean);
    const paper = bundle.papersById.get(entry.paper_id);
    const markOf = (part) => markOfPart(id, part.question_id);
    const total = entry.parts.reduce((sum, part) => sum + (markOf(part) === '' ? 0 : Number(markOf(part))), 0);
    const go = currentGo(id);
    const changing = Boolean(go?.complete);
    const canUndo = entry.parts.some((part) => { const attempt = go?.parts.get(part.question_id); return attempt && !attempt.waiting && (attempt.inline || attempt.mark_edits?.length); });
    const goes = goOptions(id).length;
    return html`<article data-question-flow class="qcard qgroup ${selected ? 'is-selected' : ''}" data-group="${id}">
      <span class="qcard__select">
        <input type="checkbox" class="tree__check" data-select="${id}" ${selected ? 'checked' : ''} aria-label="Add ${ref} to set" />
      </span>
      <div style="min-width:0">
        <p class="qcard__ref">${ref} ${!pupilTools ? '' : html`${saved
          ? html`<span class="tag">Saved ${attempts.reduce((sum, attempt) => sum + attempt.marks_awarded, 0)}/${entry.marks}</span>`
          : attempts.some(Boolean) ? html`<span class="tag">Partly marked</span>` : entry.parts.some((part) => waiting.has(part.question_id)) ? '' : html`<span class="tag">Not tried yet</span>`}${entry.parts.some((part) => waiting.has(part.question_id)) ? html`<span class="tag tag--waiting">${icon('clock', { size: 13 })} Answered, not marked</span>` : ''}${goes > 1 ? html`<span class="tag">${goes} attempts</span>` : ''}`}</p>
        <p class="small muted">${subject.board} · ${subject.subject} · ${entry.level || subject.level}${Number.isInteger(paper?.year) ? ` · ${paper.year}` : ''}${paper?.series && paper.series !== 'Demo' ? ` · ${paper.series}` : ''}</p>
        ${questionMeta(entry, { specIndex, level: levelLabel(entry, subject, bundle.papers), organisation: state.topicOrganisation, referencesOpen: state.referenceQuestions.includes(id) })}
        ${!open ? html`<p class="qcard__text">${entry.parts.length} linked parts: ${entry.parts.map((part) => questionSnippet(part, 60)).join(' · ')}</p>` : ''}
        ${open ? html`${practiceFormulaeLinks([paper])}
          ${practiceReferencePanel([paper], { questions: entry.parts })}
          ${linkedNote(entry)}
          ${pupilTools ? goLine(id) : ''}
          <div class="qgroup__intro">${linkedIntro(entry, { openContexts: state.contextQuestions })}</div>
          ${entry.parts.map((part) => {
            const uses = linkedUses(part, entry);
            const partId = part.question_id;
            const key = partStateKey(id, partId);
            const spag = linkedSpagSource(part, entry);
            return html`<section class="qgroup__part" aria-label="Part ${label(part)}" ${spag ? html`data-shared-answer="${partId}"` : ''}>
              <div class="qsplit" data-qlayout="below">
                <div class="qsplit__main ${schemeOpen ? 'is-scheme is-compare' : ''}">
                  <div class="qcompare__question" data-zoom-src="Part ${label(part)} · ${ref}">
                    <div class="qsplit__head"><span class="field__label qgroup__partlabel"><b>Part ${label(part)}</b><span class="small muted">${plural(part.marks, 'mark')}</span>${uses.length ? html`<span class="qgroup__uses">${icon('chevronLeft', { size: 12 })} uses ${pupilTools ? 'your answer to' : 'the answer to'} ${uses.join(' and ')}</span>` : ''}</span>${zoomButton('question')}</div>
                    ${linkedPartBody(part, entry)}
                  </div>
                  ${schemeOpen ? html`<div class="qcompare__scheme" data-zoom-src="Mark scheme ${label(part)} · ${ref}">
                    <div class="qsplit__head" tabindex="-1"><span class="field__label qgroup__partlabel"><b>${icon('eye', { size: 14 })} Mark scheme ${label(part)}</b></span>${zoomButton('mark scheme')}</div>
                    ${markSchemeBody(part, { wholeQuestion: false })}
                  </div>` : ''}
                </div>
                ${pupilTools ? html`<div class="qsplit__side stack stack--sm">
                  ${spag ? '' : html`${isChoiceOnly(part) ? choiceOnlyAnswer(part, answerOf(id, partId), `${label(part)} of ${ref}`) : html`
                    ${writingControls(id, partId, Boolean(state.inkOpen[key]), part.marks)}
                    ${writtenAnswer({ question: part, value: answerOf(id, partId), label: `Your answer to ${label(part)}`,
                      accessibleLabel: `Your answer to ${label(part)} of ${ref}`, hidden: Boolean(state.inkOpen[key] || hasPaper(id, partId)) })}`}
                  ${draftStatusLine(key)}
                  ${aiControlsPractice(part, id, partId)}`}
                  ${schemeOpen ? html`<section class="markbox">${markPicker({ id: partId, automaticCredit: part.response_type === 'automatic_credit', max: part.marks, value: markOf(part), attr: 'mark', labelId: `mp-${key}`, label: `Marks for ${label(part)}, out of ${part.marks}` })}</section>` : ''}
                </div>` : ''}
              </div>
            </section>`;
          })}
          ${linkedReferences(entry, { openContexts: state.contextQuestions })}
          ${reportOpen ? reportPanel({ key: id, units: entry.parts, paper, view: schemeOpen ? 'scheme' : 'question', label: `${entry.parts.length} parts`, group: true, closeAttr: html`data-report="${id}"` }) : ''}
          <div class="qgroup__foot">
            ${schemeOpen
              ? html`${pupilTools ? html`<p class="qgroup__total" data-group-total>Total <b>${total}</b> / ${entry.marks}</p>` : ''}
                ${pupilTools ? markFoot(id, { saved: changing ? `Saved ${go.awarded}/${entry.marks}` : '', canUndo, group: true }) : ''}
                <div class="row row--tight">
                  <button type="button" class="btn btn--sm" data-scheme="${id}" aria-expanded="true">${icon('chevronLeft', { size: 15 })} Back to question</button>
                  ${reportButton(id, paper)}
                  ${pupilTools ? html`<button type="button" class="btn btn--sm btn--primary" data-next="${id}">Next question ${icon('chevronRight', { size: 15 })}</button>` : ''}
                </div>`
              : html`${pupilTools ? html`<p class="small muted">Answer all ${entry.parts.length} parts, then check them together.</p>` : ''}
                <div class="row row--tight">
                  <button type="button" class="btn btn--primary btn--sm" data-scheme="${id}" aria-expanded="false">${icon('eye', { size: 15 })} Show mark scheme for all parts</button>
                  ${reportButton(id, paper)}
                  ${pupilTools ? html`<button type="button" class="btn btn--sm" data-next="${id}">Next question ${icon('chevronRight', { size: 15 })}</button>` : ''}
                  ${paper ? html`<a class="btn btn--sm" href="${links.paper(subjectId, entry.paper_id)}">View full paper</a>` : ''}
                </div>`}
          </div>` : ''}
      </div>
      <div class="qcard__side">${marksPill(entry.marks)}<button type="button" class="btn btn--sm" data-open="${id}" aria-expanded="${open}">${open ? 'Hide question' : 'Show question'}</button></div>
    </article>`;
  }

  function browserResults() {
    const customMarks = state.markMin !== '' || state.markMax !== '';
    const min = state.markMin === '' ? 0 : Number(state.markMin);
    const max = state.markMax === '' ? Infinity : Number(state.markMax);
    const valid = Number.isInteger(min) && min >= 0 && (max === Infinity || Number.isInteger(max)) && max >= min;
    const bands = customMarks ? [{ min: valid ? min : Infinity, max: valid ? max : -Infinity }]
      : bandOptions.filter((band) => state.bands.includes(band.id));
    const { matches, locked } = filterQuestionCards(
      scopedPool(),
      criteria({ difficulties: state.difficulties, markBands: bands, markStatuses: state.markStatuses, search: searchIntent().search }),
      engineContext,
      bundle.questionsById,
    );
    const sorted = matches;
    resultIds = sorted.map((question) => question.question_id);
    const pageCount = Math.max(1, Math.ceil(sorted.length / PAGE_SIZE));
    state.page = Math.min(pageCount, state.page);
    const matchIds = new Set(matches.map((question) => question.question_id));
    save();
    const visible = sorted.slice((state.page - 1) * PAGE_SIZE, state.page * PAGE_SIZE);
    const chosen = state.selected.map(entryOf).filter(Boolean);
    const picker = state.mode === 'picker';
    const active = [
      ...studyFields().filter(({ key }) => state.study[key]).map(({ key, options, label }) => ({
        key: 'study', value: key, label: label + ' · ' + (options.find(o => o.value === state.study[key])?.label || state.study[key]),
      })),
      ...(activeFocus() !== null ? [{key: 'focus', label: `${activeFocus().length} spec points selected`}] : []),
      ...(activeTextbookFocus() !== null ? [{key: 'textbookFocus', label: `${activeTextbookFocus().length} textbook subsections selected`}] : []),
      ...(coveredOnly() ? [{key: 'learnedOnly', label: 'Topics I’ve covered'}] : []),
      ...(state.source !== 'official' ? [{key: 'source', label: state.source === 'both' ? 'Official and AI questions' : 'AI questions'}] : []),
      ...state.qualifications.map(value => ({key: 'qualifications', value, label: qualificationLabel(value)})),
      ...state.markStatuses.map((value) => ({key: 'markStatuses', value, label: PROGRESS_FILTERS[value]})),
      ...(state.sampleMode !== 'all' ? [{key: 'sampleMode', label: state.sampleMode === 'hide' ? 'Hide demo content' : 'Demo content only'}] : []),
      ...state.difficulties.map((value) => ({key: 'difficulties', value, label: value.replaceAll('_', ' ')})),
      ...(customMarks ? [{key: 'markRange', label: `Marks: ${state.markMin || '0'}–${state.markMax || 'any'}`}] : []),
      ...state.bands.map((value) => ({key: 'bands', value, label: bandOptions.find((b) => b.id === value)?.label || value})),
      ...state.years.map((value) => ({key: 'years', value, label: `Year: ${value}`})),
      ...['series', ...(tiered ? [] : ['tier'])].filter(key => state[key]).map(key => ({key, label: `${key}: ${state[key]}`})),
      ...(state.paper ? [{key: 'paper', label: bundle.papersById.has(state.paper) ? paperOptionLabel(bundle.papersById.get(state.paper)) : 'Unavailable sitting'}] : []),
      ...(state.search ? [{key: 'search', label: `Search: ${state.search}`}] : []),
    ];
    const namedTiers = searchIntent().tiers;
    const searchTierNote = namedTiers.length && namedTiers.join() !== (state.tier || '')
      ? html`<p class="small muted tier-search-note" role="status">Your search names ${namedTiers.join(' and ')}, so ${namedTiers.join(' and ')} questions are shown.</p>` : '';
    return html`${searchTierNote}${active.length ? html`<div class="chips" aria-label="Active filters">${active.map((chip) => html`<button type="button" class="chip" data-clear-chip="${chip.key}" data-chip-value="${chip.value || ''}" aria-label="Remove filter ${chip.label}">${chip.label} ×</button>`)}</div>` : ''}<div class="row row--between browser-results-heading">
        <p role="status" aria-live="polite"><strong>${plural(sorted.length, 'question')}</strong> <span class="muted">match</span></p>
        <div class="row row--tight">
        ${sorted.length ? html`<label class="select-count small"><input class="input input--sm select-count__input" type="number" min="1" max="${Math.min(LIMITS.questionSetMax, sorted.length)}" value="${state.selectCount || Math.min(10, sorted.length)}" data-select-count aria-label="How many questions to tick" /></label><button class="btn btn--sm" type="button" data-select-n>Select</button>
        <button class="btn btn--sm" type="button" data-select-all title="${sorted.length > LIMITS.questionSetMax ? `A set holds up to ${LIMITS.questionSetMax} questions, so this ticks the first ${LIMITS.questionSetMax}` : 'Tick every question in this list'}">${icon('check', { size: 16 })} Select all</button>
        ${sorted.some((question) => state.selected.includes(question.question_id)) ? html`<button class="btn btn--sm btn--ghost" type="button" data-deselect-all>Deselect all</button>` : ''}` : ''}
        <button class="btn btn--primary btn--sm" type="button" data-shuffle-questions>${icon('shuffle', { size: 16 })} ${state.shuffled ? 'Shuffle again' : 'Shuffle questions'}</button>
        </div>
      </div>
      ${state.shuffled ? html`<p class="small muted" role="status">Questions shuffled. Choose a sort order above to return to a fixed order.</p>` : ''}
      ${chosen.length
        ? html`<div class="selectbar">
            <p>
              <strong>${plural(chosen.length, 'question')} chosen</strong>
              <span class="muted"> · ${sum(chosen, (q) => q.marks)} marks · about ${fmtMinutes(sum(chosen, minutesOf))} · ${chosen.filter((q) => !matchIds.has(q.question_id)).length} outside current filters</span>
            </p>
            <details><summary>Review selected questions</summary><ul>${chosen.map((q) => html`<li>${q.is_linked_group ? linkedRef(q, bundle.papersById) : questionRef(q, bundle.papersById)} · ${q.marks} marks <button type="button" class="linkbtn small" data-remove-selected="${q.question_id}">Remove</button></li>`)}</ul></details>
            <div class="row row--tight">
              ${teaching || !canStart ? '' : html`<label class="check small"><input type="checkbox" data-flag="stopwatch" ${state.stopwatch ? 'checked' : ''} /><span>Run a stopwatch</span></label>`}
              <button type="button" class="btn btn--sm btn--ghost" data-clear-selection>Clear</button>
              <button type="button" class="btn btn--sm" data-export-test="selection">Export PDF</button>
              ${teaching
                ? html`<button type="button" class="btn btn--sm btn--primary" data-set-homework="pick">Set as homework</button>`
                : html`${canSetHw ? html`<button type="button" class="btn btn--sm ${canStart ? '' : 'btn--primary'}" data-hw-draft="pick">${icon('cap', { size: 15 })} Set as homework</button>` : ''}${canStart ? html`<button type="button" class="btn btn--sm btn--primary" data-start-set>${icon('play', { size: 15 })} Start ${chosen.length === 1 ? 'question' : 'these'}</button>` : ''}`}
            </div>
          </div>`
        : sorted.length
          ? html`<p class="small muted">
              ${teaching || hwRole === 'teacher' ? 'Tick the questions you want to set, then choose Set as homework.' : hwRole === 'admin' ? 'Tick questions, then start them yourself or set them as homework.' : picker ? 'Tick the questions you want, then start. There is no time limit.' : 'Answer a question, then show its mark scheme to check your work. Tick questions to add them to a set.'}
            </p>`
          : ''}
      ${sorted.length
        ? html`<div class="qlist" data-next-page-first="${sorted[state.page * PAGE_SIZE]?.question_id || ''}">${visible.map((question) => questionCard(question))}</div>`
        : questionBank.length ? emptyState({
            iconName: 'filter',
            title: 'No questions match',
            text: !hasLearning(textbookMode()) && coveredOnly()
              ? 'Tick the topics you have learned and questions will appear here.'
              : 'Change the filters to see more questions.',
            action: !hasLearning(textbookMode()) && coveredOnly() ? html`<a class="btn btn--primary" href="${links.subject(subjectId)}">Tick learned topics</a>` : null,
          }) : emptyBank()}
      ${sorted.length > PAGE_SIZE ? html`<nav class="row row--between filter-pagination" aria-label="Question results pages"><button type="button" class="btn btn--sm" data-page="${state.page - 1}" ${state.page <= 1 ? 'disabled' : ''}>Previous</button><span class="small muted" role="status">Page ${state.page} of ${pageCount} · ${(state.page - 1) * PAGE_SIZE + 1}–${Math.min(state.page * PAGE_SIZE, sorted.length)} of ${sorted.length}</span><button type="button" class="btn btn--sm" data-page="${state.page + 1}" ${state.page >= pageCount ? 'disabled' : ''}>Next</button></nav>` : ''}
      ${locked.length
        ? html`<details class="locked">
            <summary>${icon('lock', { size: 16 })} ${plural(locked.length, 'more question')} ${locked.length === 1 ? 'needs' : 'need'} topics you have not ticked as learned</summary>
            <div class="qlist" style="margin-top:12px">${locked.slice(0, 40).map((entry) => questionCard(entry.question, { locked: entry.missing, partsMissing: entry.partsMissing }))}</div>
            <p class="small" style="margin-top:10px"><a href="${links.subject(subjectId)}">Update your covered topics</a>, or turn off the covered-content filter to browse them.</p>
          </details>`
        : ''}`;
  }

  // ───────────────────────────────── drawing ─────────────────────────────────

  // Preserve disclosure/search/scroll state when filter controls are rebuilt.
  // These are view preferences, not curriculum coverage or search criteria.
  function controlSnapshot() {
    const root = $('[data-controls]', element);
    if (!root) return null;
    return {
      details: new Map([...root.querySelectorAll('details')].map((node) => [node.dataset.topic || node.dataset.section || node.querySelector(':scope > summary')?.textContent.trim(), node.open])),
      treeSearch: root.querySelector('[data-tree-search]')?.value || '',
      treeScroll: root.querySelector('[data-tree]')?.scrollTop || 0,
    };
  }

  function restoreControls(snapshot) {
    if (!snapshot) return;
    const root = $('[data-controls]', element);
    root.querySelectorAll('details').forEach((node) => {
      const key = node.dataset.topic || node.dataset.section || node.querySelector(':scope > summary')?.textContent.trim();
      if (snapshot.details.has(key)) node.open = snapshot.details.get(key);
    });
    const search = root.querySelector('[data-tree-search]');
    if (search && snapshot.treeSearch) {
      search.value = snapshot.treeSearch;
      search.dispatchEvent(new Event('input', { bubbles: true }));
    }
    const tree = root.querySelector('[data-tree]');
    if (tree) tree.scrollTop = snapshot.treeScroll;
  }

  let layoutObserver;
  function fitOpenQuestions() {
    layoutObserver?.disconnect();
    // Leave printed question geometry in place while touch users move between answers.
    if (window.matchMedia('(any-pointer: coarse)').matches) return;
    const strokes = inkStrokeCount();
    layoutObserver = observeQuestionLayouts(element.querySelectorAll('.qcompare__question'), body =>
      tidyQuestionImages(body, { whenIdle: whenInkIdle, wrote: () => inkStrokeCount() !== strokes }));
  }

  function draw() {
    disposeInkEditors();
    if (timed()) {
      const { matches, locked } = filterQuestions(scopedPool(), criteria(), engineContext);
      setHtml(
        $('[data-body]', element),
        html`<div class="split split--wide-aside">
          <div data-controls>${builderControls(testEntries(matches, pool, bundle.questionsById))}</div>
          <aside class="sticky" data-output>${testPreview(matches, collapseLocked(locked, bundle.questionsById).length)}</aside>
        </div>`,
      );
    } else {
      const base = filterQuestionCards(scopedPool(), criteria(), engineContext, bundle.questionsById).matches;
      setHtml(
        $('[data-body]', element),
        html`<div class="browser">
          <section data-controls aria-label="Question filters">${browserFilters(base)}</section>
          <section class="stack" data-output aria-label="Question results">${browserResults()}</section>
        </div>`,
      );
    }
    mountTree();
    // The selector resolves saved year/chapter mappings on mount; apply them to the
    // result list immediately, without remounting the controls.
    if (timed()) {
      const { matches, locked } = filterQuestions(scopedPool(), criteria(), engineContext);
      setHtml($('[data-output]', element), testPreview(matches, collapseLocked(locked, bundle.questionsById).length));
    } else {
      setHtml($('[data-output]', element), browserResults());
    }
    void mountInkEditors();
    void mountPaperPanels();
    void refreshPracticeAiCapabilities();
  }

  const cardSelector = (id) => `[data-card="${CSS.escape(id)}"], [data-group="${CSS.escape(id)}"]`;
  /** Re-renders after a filter change. The topic tree keeps its own state, so only the rest redraws. */
  function update({ keepControls = false, resetControls = false } = {}) {
    disposeInkEditors();
    const controls = resetControls ? null : controlSnapshot();
    const scroll = window.scrollY;
    const active = document.activeElement;
    const focusKeys = ['open', 'scheme', 'report', 'saveMark', 'reattempt', 'undo', 'select', 'removeSelected', 'filter', 'study', 'flag', 'topicOrganisation', 'topicCoverage', 'multi', 'progress', 'sort', 'resetFilters', 'clearGroup', 'removeFocus', 'toggleTree', 'shuffleQuestions'];
    const key = focusKeys.find((name) => active?.dataset?.[name] !== undefined);
    const value = key ? active.dataset[key] : null;
    const restore = () => {
      if (key) {
        const attribute = key.replace(/[A-Z]/g, (letter) => `-${letter.toLowerCase()}`);
        element.querySelector(`[data-${attribute}="${CSS.escape(value)}"]${key === 'multi' ? `[data-value="${CSS.escape(active.dataset.value)}"]` : ''}`)?.focus({ preventScroll: true });
      }
      window.scrollTo(0, scroll);
    };
    if (keepControls) {
      if (timed()) {
        const { matches, locked } = filterQuestions(scopedPool(), criteria(), engineContext);
        setHtml($('[data-output]', element), testPreview(matches, collapseLocked(locked, bundle.questionsById).length));
      } else {
        setHtml($('[data-output]', element), browserResults());
      }
      const summary = $('[data-focus-summary]', element);
      if (summary) summary.textContent = focusSummary(!timed());
      const points = $('[data-selected-points]', element);
      if (points) setHtml(points, selectedPoints());
      const focusReset = $('[data-focus-reset]', element);
      if (focusReset) focusReset.hidden = state.focus === null;
      if (!timed()) {
        const order = $('[data-sort]', element);
        if (order) order.value = state.shuffled ? '' : state.sort;
        const base = filterQuestionCards(scopedPool(), criteria(), engineContext, bundle.questionsById).matches;
        for (const button of element.querySelectorAll('[data-multi="difficulties"], [data-multi="bands"]')) {
          const band = bandOptions.find((item) => item.id === button.dataset.value);
          const count = base.filter((question) => button.dataset.multi === 'difficulties'
            ? question.difficulty === button.dataset.value : question.marks >= band.min && question.marks <= band.max).length;
          $('.chip__count', button).textContent = count;
          if (band) button.hidden = !count && !state.bands.includes(band.id);
        }
      }
      restoreControls(controls);
      restore();
      fitOpenQuestions();
      void mountInkEditors();
      void mountPaperPanels();
      void refreshPracticeAiCapabilities();
      return;
    }
    draw();
    restoreControls(controls);
    restore();
    fitOpenQuestions();
    void mountInkEditors();
    void mountPaperPanels();
    void refreshPracticeAiCapabilities();
  }

  // The Tier control: saved tier by default, the other tier or both tiers on purpose.
  function tierBar() {
    const options = [...subject.tiers.map((tier) => [tier, tier]), ['', 'Both tiers']];
    return html`<div class="tier-switch" data-tier-bar>
      <span class="tier-switch__label" id="practice-tier-label">Tier</span>
      <div class="seg" role="radiogroup" aria-labelledby="practice-tier-label">
        ${options.map(([value, label]) => html`<button type="button" class="seg__opt" role="radio" aria-checked="${(state.tier || '') === value}" tabindex="${(state.tier || '') === value ? 0 : -1}" data-practice-tier="${value}">${label}</button>`)}
      </div>
      <span class="small muted tier-switch__note">${!user
        ? (state.tier ? `Showing ${state.tier} papers.` : 'Showing both tiers.')
        : savedSubjectTier ? (state.tier || '') === savedSubjectTier ? `Your saved tier. Questions and tests use ${savedSubjectTier} papers.` : `Your saved tier is ${savedSubjectTier}. This switch lasts for this tab.`
          : 'No tier saved. Choose one in the subject’s settings to start on it.'}</span>
    </div>`;
  }

  // The Science control (Combined Science): all three sciences, or one of them.
  function scienceBar() {
    const options = [['', 'All three'], ...sciences.map((name) => [name, name])];
    return html`<div class="tier-switch science-switch" data-science-bar>
      <span class="tier-switch__label" id="practice-science-label">Science</span>
      <div class="seg" role="radiogroup" aria-labelledby="practice-science-label">
        ${options.map(([value, label]) => html`<button type="button" class="seg__opt" role="radio" aria-checked="${state.science === value}" tabindex="${state.science === value ? 0 : -1}" data-practice-science="${value}">${label}</button>`)}
      </div>
      <span class="small muted tier-switch__note">${state.science
        ? `Only ${state.science} topics, questions and papers.`
        : 'Biology, chemistry and physics questions together.'}</span>
    </div>`;
  }

  tintPage(subject);
  setHtml(
    element,
    html`${head(subject.subject)}
      ${!user ? html`<p><a class="btn btn--sm" href="${links.subjects({ browse: 1, subject: subjectId, mode, tier: state.tier || (linkedBothTiers ? 'both' : null) })}">Choose another subject</a></p>` : ''}
      ${!user ? banner(html`Browsing and filters are free. Guest typed answers and marks last until you refresh or close this page. Handwriting is stored in this browser on this device and will not sync across devices. <a href="${links.signup('/practice')}">Create a free account</a> to save your progress.`) : ''}
      ${unavailableStimulusBanner(bundle, links)}
      ${suppressedParents ? banner(html`${plural(suppressedParents, 'full question')} ${suppressedParents === 1 ? 'is represented by its' : 'are represented by their'} available parts to avoid counting the same content twice.`) : ''}
      <div class="stack stack--lg" style="${scStyle(subject)}">
        ${teaching ? '' : subjectPills(subjects, subjectId, switchSubject, taught ? links.account() : undefined)}
        ${tiered ? tierBar() : ''}
        ${sciences.length ? scienceBar() : ''}
        ${moduleScopeBanner(bundle)}${teaching ? '' : setTextBanner(bundle)}
        <div class="row" data-practice-modes>
          ${modes.length > 1
            ? html`<div class="seg mode-switch" role="tablist" aria-label="Practice mode">
                ${[...modes].sort((a, b) => (a === 'timed_test') - (b === 'timed_test')).map(
                  (mode) =>
                    html`<button type="button" role="tab" class="seg__opt" aria-selected="${state.mode === mode}" tabindex="${state.mode === mode ? 0 : -1}" id="practice-mode-${mode}" aria-controls="practice-mode-panel" data-mode="${mode}" title="${PRACTICE_MODES[mode].blurb}">
                      ${mode === 'timed_test' ? 'Build a test' : 'Individual questions'}
                    </button>`,
                )}
              </div>`
            : html`<p class="muted"><strong>${PRACTICE_MODES[modes[0]].label}.</strong> ${PRACTICE_MODES[modes[0]].blurb}</p>`}
          ${exportedTestsLink()}
        </div>
        <div data-body id="practice-mode-panel" ${modes.length > 1 ? html`role="tabpanel" aria-labelledby="practice-mode-${state.mode}"` : ''}></div>
      </div>`,
  );
  draw();
  if (choiceFocus?.subjectId === subjectId) $(choiceFocus.selector, element)?.focus({ preventScroll: true });
  if (context.query.filters === 'topics') {
    const topics = $('[data-section="fpop-topics"]', element);
    if (topics) {
      topics.open = true;
      requestAnimationFrame(() => topics.scrollIntoView({ block: 'nearest' }));
    }
  }
  fitOpenQuestions();
  const onResize = debounce(() => { if (element.isConnected) fitOpenQuestions(); else window.removeEventListener('resize', onResize); }, 250);
  window.addEventListener('resize', onResize);
  window.addEventListener('online', retryInkSync);

  // ───────────────────────────────── events ─────────────────────────────────

  const change = (mutate, options) => {
    mutate();
    if (!options?.keepPage) state.page = 1;
    save();
    update(options);
  };

  // Filter bar: one dropdown open at a time; a click outside or Escape closes it.
  element.addEventListener('toggle', (event) => {
    const opened = event.target;
    if (opened.matches?.('[data-test-preview][open]')) {
      const question = currentTest?.questions[Number(opened.dataset.testPreview)];
      const body = $('[data-test-preview-body]', opened);
      if (question && !body.hasChildNodes()) {
        setHtml(body, html`<p class="small muted">${question.is_linked_group ? linkedRef(question, bundle.papersById) : questionRef(question, bundle.papersById)}</p>
          ${question.is_linked_group
            ? html`<div class="stack" data-question-flow>${linkedIntro(question)}${question.parts.map(part => linkedPartBody(part, question))}${linkedReferences(question)}</div>`
            : questionBody(question)}`);
      }
    }
    if (!opened.matches?.('.fpop') || !opened.open) return;
    for (const other of element.querySelectorAll('.fpop[open]')) if (other !== opened) other.open = false;
  }, true);
  on(element, 'click', '.fpop__btn', (event, summary) => {
    for (const other of element.querySelectorAll('.fpop[open]')) if (other !== summary.parentElement) other.open = false;
  });
  const closePops = (event) => {
    if (!element.isConnected) { document.removeEventListener('click', closePops); document.removeEventListener('keydown', closePops); return; }
    if (event.type === 'keydown' && event.key !== 'Escape') return;
    if (event.type === 'click' && event.target.closest?.('.fbar')) return;
    for (const pop of element.querySelectorAll('.fpop[open]')) pop.open = false;
  };
  document.addEventListener('click', closePops);
  document.addEventListener('keydown', closePops);

  const choiceButtons = '[data-practice-tier], [data-practice-science], [data-mode]';
  on(element, 'keydown', choiceButtons, (event, button) => {
    const choices = [...button.parentElement.querySelectorAll(choiceButtons)];
    const current = choices.indexOf(button);
    const radio = button.getAttribute('role') === 'radio';
    let next;
    if (event.key === 'Home') next = choices[0];
    else if (event.key === 'End') next = choices.at(-1);
    else if (event.key === 'ArrowRight' || (radio && event.key === 'ArrowDown')) next = choices[(current + 1) % choices.length];
    else if (event.key === 'ArrowLeft' || (radio && event.key === 'ArrowUp')) next = choices[(current - 1 + choices.length) % choices.length];
    if (!next) return;
    event.preventDefault();
    if (next === button) return;
    next.focus();
    next.click();
  });
  const keepChoiceFocus = (event, attribute, value) => {
    if (event.detail === 0) pendingChoiceFocus = { subjectId, selector: `[data-${attribute}="${CSS.escape(value)}"]` };
  };

  on(element, 'click', '[data-practice-tier]', (event, button) => {
    const tier = button.dataset.practiceTier === '' ? '' : validTier(subject, button.dataset.practiceTier);
    if (tier === null || tier === (state.tier || '')) return;
    keepChoiceFocus(event, 'practice-tier', tier);
    // A tab-only switch: the saved tier is unchanged. A test already running keeps its questions.
    if (user) writeTierOverride(tier === tierPref ? null : tier);
    state.tier = tier;
    state.page = 1;
    state.paper = '';
    state.testFocusVersion = 0; // the topic list is seeded again for the new tier
    save();
    if (!user) return context.navigate(routeOf(links.practice({ ...context.query, subject: subjectId, mode: state.mode, tier: tier || 'both' })), { replace: true });
    context.refresh();
  });
  on(element, 'click', '[data-practice-science]', (event, button) => {
    const science = validScience(subject, button.dataset.practiceScience) || '';
    if (science === state.science) return;
    keepChoiceFocus(event, 'practice-science', science);
    state.science = science;
    state.page = 1;
    state.paper = '';
    state.testFocusVersion = 0; // the test's topic list is seeded again for the new science
    save();
    context.refresh();
  });
  on(element, 'click', '[data-mode]', (event, button) => {
    const mode = button.dataset.mode;
    if (mode === state.mode) return;
    keepChoiceFocus(event, 'mode', mode);
    save();
    context.navigate(routeOf(links.practice({ ...context.query, subject: subjectId, mode, topic: null, filters: null })), { replace: true });
  });
  on(element, 'change', '[data-study]', (event, select) => change(() => {
    state.study = study.change(state.study, select.dataset.study, select.value);
  }));
  on(element, 'change', '[data-filter]', (event, select) => change(() => {
    state[select.dataset.filter] = select.value;
    if (['markMin', 'markMax'].includes(select.dataset.filter)) state.bands = [];
  }));
  on(element, 'click', '[data-range-reset]', () => change(() => { state.rangeFrom = ''; state.rangeTo = ''; }));
  on(element, 'click', '[data-reset-filters]', () => change(() => {
    const kept = {
      mode: state.mode, science: state.science, topicOrganisation: state.topicOrganisation,
      selected: state.selected, drafts: state.drafts, branchDraftVersion: state.branchDraftVersion, goes: state.goes,
      closedQuestions: state.closedQuestions, schemeQuestions: state.schemeQuestions,
      reportQuestions: state.reportQuestions, contextQuestions: state.contextQuestions,
      referenceQuestions: state.referenceQuestions,
      inkOpen: state.inkOpen, inkAttempts: state.inkAttempts,
      inkGroups: state.inkGroups, inkSaved: state.inkSaved,
    };
    state = { ...defaults(), ...kept, tier: tierPref, tierPref };
    if (tiered && (readTierOverride() ?? tierPref) !== tierPref) {
      // Reset returns to the saved tier; its spec points need the page drawn again.
      writeTierOverride(null);
      seedTestFocus();
      save();
      context.refresh();
      return;
    }
    seedTestFocus();
  }, { resetControls: true }));
  on(element, 'click', '[data-clear-chip]', (event, button) => change(() => {
    const key = button.dataset.clearChip;
    if (key === 'study') state.study = study.change(state.study, button.dataset.chipValue, '');
    else if (key === 'markRange') { state.markMin = ''; state.markMax = ''; }
    else if (key === 'focus') state.focus = null;
    else if (key === 'textbookFocus') state.textbookFocus = null;
    else if (key === 'range') { state.rangeFrom = ''; state.rangeTo = ''; }
    else if (key === 'learnedOnly') state.learnedOnly = false;
    else if (key === 'source') changeSource('official');
    else if (key === 'sampleMode') state[key] = 'all';
    else if (key === 'difficulties' || key === 'bands' || key === 'years' || key === 'markStatuses' || key === 'qualifications') state[key] = state[key].filter((value) => value !== button.dataset.chipValue);
    else state[key] = '';
  }));
  on(element, 'click', '[data-page]', (event, button) => {
    state.page = Math.max(1, Number(button.dataset.page));
    save();
    update({ keepControls: true });
    $('[data-output]', element)?.scrollIntoView({ block: 'start' });
  });
  on(element, 'click', '[data-minutes]', (event, button) => change(() => (state.minutes = Number(button.dataset.minutes))));
  const updateCustomLength = debounce(() => {
    const input = $('[data-minutes-input]', element);
    if (!element.isConnected || !input || !minutesInputValid()) return;
    const minutes = Math.round(Number(input.value));
    if (minutes !== state.minutes) change(() => { state.minutes = minutes; }, { keepControls: true });
  }, 350);
  on(element, 'input', '[data-minutes-input]', () => {
    minutesInputValid();
    updateCustomLength();
  });
  on(element, 'click', '[data-difficulty]', (event, button) => change(() => (state.difficulty = button.dataset.difficulty)));
  on(element, 'click', '[data-source]', (event, button) => change(() => changeSource(button.dataset.source)));
  on(element, 'click', '[data-clear-group]', (event, button) => change(() => (state[button.dataset.clearGroup] = [])));
  on(element, 'click', '[data-remove-focus]', (event, button) => change(() => (state[focusKey()] = manualFocus().filter(id => id !== button.dataset.removeFocus))));
  on(element, 'change', '[data-topic-organisation]', (event, input) => change(() => { state.topicOrganisation = input.value; }));
  on(element, 'change', '[data-topic-coverage]', (event, input) => change(() => { state.selectionMode = input.value; }));
  on(element, 'click', '[data-multi]', (event, button) => change(() => {
    state[button.dataset.multi] = toggle(state[button.dataset.multi], button.dataset.value);
    if (button.dataset.multi === 'bands') { state.markMin = ''; state.markMax = ''; }
  }));
  on(element, 'change', '[data-progress]', (event, box) => change(() => {
    state.markStatuses = toggle(state.markStatuses, box.dataset.progress);
  }));
  on(element, 'change', '[data-covered]', (event, box) => change(() => {
    state.learnedOnly = box.checked;
    if (timed()) seedTestFocus();
    else { state.focus = null; state.textbookFocus = null; }
  }));
  on(element, 'change', '[data-flag]', (event, box) =>
    change(() => (state[box.dataset.flag] = box.checked), { keepControls: box.dataset.flag === 'stopwatch' || box.dataset.flag === 'preferUnseen' || box.dataset.flag === 'prioritiseWeak', keepPage: box.dataset.flag === 'stopwatch' }),
  );
  on(element, 'click', '[data-shuffle]', () => editTest(() => {
    state.seed = Math.floor(Math.random() * 1e9);
    state.testEdit = null; // pinned questions stay, the rest is picked again
  }));
  // ── hand edits to a built test ──
  on(element, 'click', '[data-test-target]', (event, button) => change(() => { state.testTarget = button.dataset.testTarget; }));
  on(element, 'click', '[data-test-marks]', (event, button) => change(() => { state.testMarks = Number(button.dataset.testMarks); }));
  const updateMarksTarget = debounce(() => {
    const input = $('[data-test-marks-input]', element);
    const marks = Math.round(Number(input?.value));
    if (!element.isConnected || !input || !(marks >= 5 && marks <= 300) || marks === state.testMarks) return;
    change(() => { state.testMarks = marks; }, { keepControls: true });
    for (const chip of element.querySelectorAll('[data-test-marks]')) chip.setAttribute('aria-pressed', String(Number(chip.dataset.testMarks) === marks));
  }, 350);
  on(element, 'input', '[data-test-marks-input]', () => updateMarksTarget());
  const moveTo = (id, index) => editTest((edit) => {
    edit.ids = currentTest.questions.map((question) => question.question_id);
    const from = edit.ids.indexOf(id);
    if (from < 0) return;
    edit.ids.splice(from, 1);
    edit.ids.splice(Math.max(0, Math.min(index, edit.ids.length)), 0, id);
    state.testOrder = 'custom';
  });
  on(element, 'click', '[data-test-move]', (event, button) => {
    const id = button.dataset.id;
    const index = currentTest.questions.findIndex((question) => question.question_id === id);
    moveTo(id, index + (button.dataset.testMove === 'up' ? -1 : 1));
    $(`[data-test-move="${button.dataset.testMove}"][data-id="${CSS.escape(id)}"]`, element)?.focus({ preventScroll: true });
  });
  on(element, 'click', '[data-test-remove]', (event, button) => editTest((edit) => {
    edit.ids = edit.ids.filter((id) => id !== button.dataset.testRemove);
    state.testPinned = state.testPinned.filter((id) => id !== button.dataset.testRemove);
  }));
  on(element, 'click', '[data-test-pin]', (event, button) => editTest(() => {
    const id = button.dataset.testPin;
    state.testPinned = state.testPinned.includes(id) ? state.testPinned.filter((other) => other !== id) : [...state.testPinned, id];
  }));
  on(element, 'click', '[data-test-swap]', (event, button) => {
    const id = button.dataset.testSwap;
    const question = entryById(id);
    if (!question) return;
    const allowed = state.difficulty === 'mixed' ? previewEntries : previewEntries.filter((other) => other.difficulty === state.difficulty);
    const next = findSwap(allowed, question, { inTest: currentTest.questions, topicOf: topicKey });
    if (!next) return toast('No other question matches these settings to swap in. Widen the topics to get more.', { type: 'info' });
    editTest((edit) => {
      edit.ids = edit.ids.map((other) => (other === id ? next.question_id : other));
      if (state.testPinned.includes(id)) state.testPinned = state.testPinned.map((other) => (other === id ? next.question_id : other));
    });
    toast(`Swapped for ${topicTitle(next)} · ${plural(next.marks, 'mark')}.`, { type: 'success' });
  });
  on(element, 'change', '[data-test-order]', (event, select) => editTest(() => { state.testOrder = select.value; }));
  on(element, 'click', '[data-test-undo]', () => {
    const last = undoStack.pop();
    if (!last) return;
    change(() => Object.assign(state, JSON.parse(last)), { keepControls: true });
  });
  on(element, 'change', '[data-test-limit]', (event, input) => {
    const minutes = Math.round(Number(input.value));
    if (minutes === currentTest?.time_limit_minutes) return; // the redraw's own blur
    if (!(minutes >= 1 && minutes <= 300)) { input.value = currentTest.time_limit_minutes; return toast('Choose a time limit from 1 to 300 minutes.', { type: 'error' }); }
    editTest((edit) => { edit.timeLimit = minutes === currentTest.suggested_minutes ? null : minutes; });
  });
  on(element, 'click', '[data-test-limit-reset]', () => editTest((edit) => { edit.timeLimit = null; }));
  on(element, 'input', '[data-test-title]', debounce(() => {
    const input = $('[data-test-title]', element);
    if (!input || !element.isConnected) return;
    state.testTitle = input.value;
    if (currentTest) currentTest.title = testTitle();
    save();
  }, 250));
  element.addEventListener('toggle', (event) => { if (event.target.matches?.('[data-test-add]')) addOpen = event.target.open; }, true);
  const refreshAdd = () => { const list = $('[data-test-add-results]', element); if (list) setHtml(list, addResults()); };
  on(element, 'input', '[data-test-add-search]', debounce(() => { addSearch = $('[data-test-add-search]', element)?.value || ''; refreshAdd(); }, 150));
  on(element, 'change', '[data-test-add-all]', (event, box) => { addAll = box.checked; refreshAdd(); });
  on(element, 'click', '[data-test-add-id]', (event, button) => {
    editTest((edit) => { edit.ids = [...edit.ids, button.dataset.testAddId]; });
    toast('Question added to the end of the test.', { type: 'success' });
    $('[data-test-add-search]', element)?.focus({ preventScroll: true });
  });
  // Drag a row to move it (the arrow buttons do the same from the keyboard).
  let dragId = null;
  on(element, 'dragstart', '[data-test-row]', (event, row) => {
    if (event.target.closest('button, summary, input')) return;
    dragId = row.dataset.testRow;
    row.classList.add('is-dragging');
    event.dataTransfer.effectAllowed = 'move';
    event.dataTransfer.setData('text/plain', dragId);
  });
  on(element, 'dragover', '[data-test-row]', (event, row) => {
    if (!dragId) return;
    event.preventDefault();
    for (const other of element.querySelectorAll('.testrow.is-drop')) if (other !== row) other.classList.remove('is-drop');
    row.classList.add('is-drop');
  });
  on(element, 'drop', '[data-test-row]', (event, row) => {
    if (!dragId) return;
    event.preventDefault();
    const target = currentTest.questions.findIndex((question) => question.question_id === row.dataset.testRow);
    const id = dragId;
    dragId = null;
    if (id !== row.dataset.testRow) moveTo(id, target);
  });
  element.addEventListener('dragend', () => {
    dragId = null;
    for (const row of element.querySelectorAll('.testrow.is-dragging, .testrow.is-drop')) row.classList.remove('is-dragging', 'is-drop');
  });
  // ── saved tests (kept in account preferences, so they follow the student or teacher) ──
  on(element, 'click', '[data-save-test]', async (event, button) => {
    if (!currentTest?.questions.length) return;
    const list = savedTests();
    const saved = {
      id: uid('TEST'), title: testTitle(), saved_at: new Date().toISOString(),
      ids: currentTest.questions.map((question) => question.question_id), pinned: [...state.testPinned],
      time_limit: state.testEdit?.timeLimit || null, order: state.testOrder,
    };
    button.disabled = true;
    try {
      await writeSavedTests([saved, ...list.filter((other) => other.title !== saved.title)].slice(0, 30));
      toast(`Saved “${saved.title}”. Open it again from Saved tests below.`, { type: 'success' });
      update({ keepControls: true });
    } catch (error) {
      toast(error?.message || 'Could not save this test.', { type: 'error' });
    } finally { button.disabled = false; }
  });
  on(element, 'click', '[data-open-saved-test]', (event, button) => {
    const saved = savedTests().find((other) => other.id === button.dataset.openSavedTest);
    if (!saved) return;
    const ids = saved.ids.filter((id) => entryById(id));
    if (ids.length < saved.ids.length) toast(`${plural(saved.ids.length - ids.length, 'question')} from this test ${saved.ids.length - ids.length === 1 ? 'is' : 'are'} no longer available.`, { type: 'info' });
    editTest((edit) => {
      edit.ids = ids;
      edit.timeLimit = saved.time_limit || null;
      state.testPinned = (saved.pinned || []).filter((id) => ids.includes(id));
      state.testOrder = saved.order || 'custom';
      state.testTitle = saved.title;
    });
  });
  on(element, 'click', '[data-delete-saved-test]', async (event, button) => {
    await writeSavedTests(savedTests().filter((other) => other.id !== button.dataset.deleteSavedTest));
    update({ keepControls: true });
  });
  on(element, 'click', '[data-toggle-tree]', () => change(() => (state.showTree = !state.showTree)));
  on(element, 'click', '[data-focus-reset]', () => change(() => (state[focusKey()] = null)));
  on(element, 'click', '[data-focus-clear]', () => change(() => { state[focusKey()] = []; state.showTree = true; }));
  on(element, 'click', '[data-text]', (event, button) =>
    change(() => {
      const next = toggle(state.focus || [], button.dataset.text);
      state.focus = next.length ? next : null;
    }),
  );
  on(element, 'change', '[data-sort]', (event, select) => change(() => { state.sort = select.value; state.shuffled = false; }, { keepControls: true }));
  on(
    element,
    'input',
    '[data-search]',
    debounce((event, input) => {
      state.search = input.value;
      state.page = 1;
      save();
      update({ keepControls: true });
      // Only results redraw, so the search input keeps its caret and focus.
    }, 300),
  );
  // A full parent and one of its parts must not both contribute marks, and a linked
  // group and one of its own parts must not both be in the set.
  const overlaps = (question, id) => {
    const existing = entryOf(id);
    if (!existing) return false;
    const existingParts = new Set(existing.part_ids || [id]);
    if ((question.part_ids || [question.question_id]).some((partId) => existingParts.has(partId))) return true;
    return existing.question_id === question.parent_question_id || existing.parent_question_id === question.question_id;
  };
  // "Select all" ticks every question that matches the filters, in list order, up to the
  // set limit; "Select [n]" ticks the next n. Chosen questions stay; overlapping parts are skipped.
  const tickMatches = (wanted) => {
    const picked = [...state.selected];
    let skipped = 0;
    let added = 0;
    for (const id of resultIds) {
      if (added >= wanted || picked.length >= LIMITS.questionSetMax) break;
      if (picked.includes(id)) continue;
      const question = entryOf(id);
      if (!question) continue;
      if (picked.some((existing) => overlaps(question, existing))) { skipped += 1; continue; }
      picked.push(id);
      added += 1;
    }
    state.selected = picked;
    const full = picked.length >= LIMITS.questionSetMax && added < wanted && resultIds.some((id) => !picked.includes(id));
    if (full) toast(`Ticked ${plural(added, 'question')}. A set can hold up to ${LIMITS.questionSetMax} questions.`, { type: added ? 'success' : 'error' });
    else if (skipped) toast(`Ticked ${plural(added, 'question')}. Skipped ${plural(skipped, 'part')} already covered by a whole question.`, { type: 'success' });
  };
  on(element, 'click', '[data-select-all]', () => change(() => tickMatches(Infinity), { keepControls: true, keepPage: true }));
  on(element, 'click', '[data-select-n]', () => change(() => {
    const value = Math.floor(Number($('[data-select-count]', element)?.value));
    if (!(value > 0)) { toast('Enter how many questions to tick.', { type: 'error' }); return; }
    state.selectCount = value;
    tickMatches(value);
  }, { keepControls: true, keepPage: true }));
  on(element, 'keydown', '[data-select-count]', (event) => { if (event.key === 'Enter') { event.preventDefault(); $('[data-select-n]', element)?.click(); } });
  on(element, 'click', '[data-deselect-all]', () => change(() => {
    const shown = new Set(resultIds);
    state.selected = state.selected.filter((id) => !shown.has(id));
  }, { keepControls: true, keepPage: true }));
  on(element, 'change', '[data-select]', (event, box) => change(() => {
    const question = entryOf(box.dataset.select);
    if (!box.checked) { state.selected = state.selected.filter((id) => id !== question.question_id); return; }
    const conflicts = state.selected.filter((id) => overlaps(question, id));
    const retained = state.selected.filter((id) => !conflicts.includes(id) && id !== question.question_id);
    if (retained.length >= LIMITS.questionSetMax) {
      toast(`A set can contain up to ${LIMITS.questionSetMax} questions. Remove one before adding another.`, { type: 'error' });
      return;
    }
    state.selected = [...retained, question.question_id];
    if (conflicts.length) toast('Removed the overlapping question from the set.', { type: 'success' });
  }, { keepControls: true, keepPage: true }));
  on(element, 'click', '[data-remove-selected]', (event, button) => change(() => (state.selected = state.selected.filter((id) => id !== button.dataset.removeSelected)), { keepControls: true, keepPage: true }));
  on(element, 'click', '[data-clear-selection]', () => change(() => (state.selected = []), { keepControls: true, keepPage: true }));
  on(element, 'click', '[data-open]', (event, button) => change(() => {
    state.closedQuestions = toggle(state.closedQuestions, button.dataset.open);
  }, { keepControls: true, keepPage: true }));
  on(element, 'click', '[data-scheme]', (event, button) => {
    const id = button.dataset.scheme;
    const card = button.closest('.qcard');
    const entry = entryOf(id);
    const opening = !state.schemeQuestions.includes(id);
    state.schemeQuestions = toggle(state.schemeQuestions, id);
    save();

    // Update only comparison controls. Keep the question images, typed fields and live
    // Pencil editors connected, including the ones in the rest of the question list.
    const fresh = setHtml(document.createElement('div'), questionCard(entry)).firstElementChild;
    const replaceBlock = (parent, next, selector, before = null) => {
      const current = parent.querySelector(`:scope > ${selector}`);
      const incoming = next.querySelector(`:scope > ${selector}`);
      if (current) {
        if (incoming) current.replaceWith(incoming);
        else current.remove();
      } else if (incoming) parent.insertBefore(incoming, before);
    };
    const mains = card.querySelectorAll('.qsplit__main');
    const nextMains = fresh.querySelectorAll('.qsplit__main');
    mains.forEach((main, index) => {
      main.classList.toggle('is-scheme', opening);
      main.classList.toggle('is-compare', opening);
      replaceBlock(main, nextMains[index], '.qcompare__scheme', main.querySelector(':scope > .erpanel'));
      replaceBlock(main, nextMains[index], '.erpanel');
    });
    const sides = card.querySelectorAll('.qsplit__side');
    const nextSides = fresh.querySelectorAll('.qsplit__side');
    sides.forEach((side, index) => {
      replaceBlock(side, nextSides[index], '.markbox', side.querySelector(':scope > .row'));
    });
    const prevFoot = card.querySelector('.qgroup__foot');
    if (prevFoot) {
      replaceBlock(prevFoot.parentElement, fresh.querySelector('.qgroup__foot').parentElement, '.erpanel', prevFoot);
      prevFoot.replaceWith(fresh.querySelector('.qgroup__foot'));
    } else {
      const replacement = fresh.querySelector('[data-scheme]');
      button.className = replacement.className;
      button.setAttribute('aria-expanded', String(opening));
      button.replaceChildren(...replacement.childNodes);
      card.querySelector('[data-next]')?.classList.toggle('btn--primary', opening);
    }
    for (const { dataset: { paperCard, paperPart } } of card.querySelectorAll('[data-paper-card]')) {
      if (paperOf(paperCard, paperPart)?.pages?.length) refreshPaper(paperCard, paperPart);
    }
    const keyboard = event.detail === 0;
    const writingArea = !keyboard && card.querySelector('[data-ink-target]:not([hidden]) .ink-editor__canvas');
    const destination = opening
      ? card.querySelector('.qcompare__scheme .qsplit__head')
      : writingArea || card.querySelector('[data-scheme]');
    // Make room to read the comparison when its heading starts near the bottom of a desktop viewport.
    const needsRoom = opening && !window.matchMedia('(any-pointer: coarse)').matches
      && destination?.getBoundingClientRect().top > window.innerHeight * 0.55;
    destination?.scrollIntoView({ block: needsRoom ? 'center' : 'nearest', behavior: 'instant' });
    if (keyboard) destination?.focus({ preventScroll: true });
  });
  // The report is independent of the mark scheme: it stays open under whichever is showing.
  on(element, 'click', '[data-report]', (event, button) => {
    const id = button.dataset.report;
    const opening = !state.reportQuestions.includes(id);
    change(() => (state.reportQuestions = toggle(state.reportQuestions, id)), { keepControls: true, keepPage: true });
    if (opening) revealPanel(element, id);
  });
  element.addEventListener('toggle', (event) => {
    const id = event.target?.dataset?.questionContext || event.target?.dataset?.questionReferences;
    if (!id) return;
    const key = event.target.dataset.questionReferences ? 'referenceQuestions' : 'contextQuestions';
    const selected = new Set(state[key]);
    if (event.target.open) selected.add(id); else selected.delete(id);
    state[key] = [...selected];
    save();
  }, true);
  on(element, 'click', '[data-shuffle-questions]', () => change(() => {
    state.shuffled = true;
    state.seed = Math.floor(Math.random() * 1e9);
  }, { keepControls: true }));
  on(element, 'input', '[data-answer]', (event, input) => {
    const draft = (state.drafts[partStateKey(cardOf(input), input.dataset.answer)] ||= {});
    draft.answer = input.value;
    draft.typed_at = new Date().toISOString();
    invalidatePracticeAi(input.dataset.answer, 'Your answer changed. Request a new suggestion for the current answer.');
    save();
    const key = partStateKey(cardOf(input), input.dataset.answer);
    pickedUp.delete(key);
    lastTyped = key;
    accountDrafts.save(accountDraftKey(key), { answer: draft.answer, typed_at: draft.typed_at }, draft.typed_at);
  });
  on(element, 'click', '[data-ai-catalogue-retry]', () => { void refreshPracticeAiCapabilities(true); });
  on(element, 'click', '[data-ai-practice-mark]', (event, button) => { void startPracticeAi(button.dataset.aiPracticeMark); });
  on(element, 'click', '[data-ai-practice-score]', (event, button) => { void scorePracticeHandwriting(button.dataset.aiPracticeScore); });
  on(element, 'click', '[data-ai-practice-accept]', (event, button) => { void acceptPracticeAi(button.dataset.aiPracticeAccept); });
  on(element, 'click', '[data-ai-practice-dismiss]', (event, button) => {
    const key = button.dataset.aiPracticeDismiss;
    const value = practiceAi.get(key);
    if (!value || value.pending || value.phase !== 'result') return;
    value.token++;
    value.suggestion = null;
    value.snapshot = null;
    value.capture = null;
    value.saveRetry = false;
    value.phase = 'ready';
    value.message = '';
    refreshPracticeAi(key);
    toast('AI feedback discarded. Nothing was saved.', { type: 'info' });
  });
  on(element, 'change', '[data-ai-practice-source]', (event, input) => {
    const value = practiceAi.get(input.dataset.aiPracticeSource);
    if (!value) return;
    value.source = input.value;
    invalidatePracticeAi(value.partId);
  });
  function unmountWriting(key, target) {
    pencilTransfers.get(target)?.cancel();
    pencilTransfers.delete(target);
    inkEditors.get(key)?.destroy();
    inkEditors.delete(key);
    inkConflictPreviews.get(key)?.forEach(preview => preview.destroy());
    inkConflictPreviews.delete(key);
  }

  function setWritingMode(button, open, pencil = null) {
    const partId = button.dataset.inkPart;
    const cardId = button.dataset.inkCard;
    const key = partStateKey(cardId, partId);
    const target = button.closest('.ink-answer').querySelector('[data-ink-target]');
    const typedField = button.closest('.qsplit__side').querySelector('.qsplit__answerfield');
    target.style.minBlockSize = open ? `${typedField.offsetHeight}px` : '';
    state.inkOpen[key] = open;
    typedField.hidden = open;
    target.hidden = !open;
    button.setAttribute('aria-expanded', String(open));
    button.textContent = open ? 'Use keyboard' : 'Write with Pencil';
    if (open) {
      if (needsChoice(cardId) && !state.inkAttempts[cardId]?.[partId]) {
        const waitingInk = goOptions(cardId).find(option => {
          const attempt = option.parts.get(partId);
          return attempt?.waiting && attempt.has_ink;
        });
        if (waitingInk) state.goes[cardId] = waitingInk.key;
        else autoGo(cardId);
      }
      if (pencil) pencilTransfers.set(target, pencil);
      target.textContent = 'Opening handwriting…';
      void mountInkEditors([target]);
    } else {
      unmountWriting(key, target);
      target.replaceChildren();
    }
    if (hasPaper(cardId, partId)) refreshPaper(cardId, partId);
    save();
  }
  on(element, 'click', '[data-ink-toggle]', (event, button) => {
    const key = partStateKey(button.dataset.inkCard, button.dataset.inkPart);
    setWritingMode(button, !state.inkOpen[key]);
  });
  // Paper answers: attach a PDF or photos, add/remove pages, view full size.
  const paperTarget = (button) => {
    const box = button.closest('.ink-answer[data-paper-card]');
    return box ? { cardId: box.dataset.paperCard, partId: box.dataset.paperPart } : null;
  };
  async function changePaper(cardId, partId, makePages, busyText) {
    const question = bundle.questionsById.get(partId);
    const stateKey = partStateKey(cardId, partId);
    if (!question || paperBusy.has(stateKey)) return;
    if (needsChoice(cardId) && !paperResponseId(cardId, partId)) autoGo(cardId);
    const responseId = activeInkResponseId(cardId, partId);
    const key = practiceKey(responseId, partId);
    const owner = api.cloudAccountId();
    const previous = paperRecords.get(key) || null;
    let pages;
    try {
      pages = await makePages(previous);
    } catch (error) {
      toast(error?.message || 'Could not read that file.', { type: 'error' });
      return;
    }
    if (!pages) return;
    paperBusy.set(stateKey, busyText);
    refreshPaper(cardId, partId);
    try {
      const saved = await savePaperAnswer(key, pages, previous);
      if (api.cloudAccountId() !== owner) return;
      paperRecords.set(key, saved);
      invalidatePracticeAi(partId, 'Your paper answer changed. Request a new suggestion.');
      paperBusy.delete(stateKey);
      refreshPaper(cardId, partId);
      refreshPracticeAi(practiceAiKey(cardId, partId));
      if (api.isSignedIn()) {
        void api.saveAnswerUnmarked(question, answerOf(cardId, partId), {
          attemptId: responseId, groupAttemptId: groupAttemptIdFor(cardId), hasPaper: Boolean(saved),
        }).catch(() => {});
      }
      toast(saved ? (previous ? 'Paper answer updated.' : 'Paper answer attached.') : 'Paper answer removed.', { type: 'success' });
    } catch (error) {
      toast(error?.message || 'Could not save your paper answer.', { type: 'error' });
    } finally {
      paperBusy.delete(stateKey);
      refreshPaper(cardId, partId);
    }
  }
  const pickPaperFiles = () => (paperPicker ||= createFilePicker(element)).pick();
  const readingText = (files) => files.some((file) => /pdf/i.test(file.type) || /\.pdf$/i.test(file.name)) ? 'Reading your PDF and uploading…' : 'Preparing and uploading…';
  on(element, 'click', '[data-paper-attach], [data-paper-add], [data-paper-replace]', async (event, button) => {
    const target = paperTarget(button);
    if (!target) return;
    const replace = button.matches('[data-paper-replace]');
    const files = await pickPaperFiles();
    if (!files.length) return;
    void changePaper(target.cardId, target.partId, async (previous) => {
      const kept = replace ? [] : previous?.pages || [];
      const added = await filesToPages(files, MAX_PAGES - kept.length);
      return added.length ? [...kept, ...added] : null;
    }, readingText(files));
  });
  on(element, 'click', '[data-paper-remove]', (event, button) => {
    const target = paperTarget(button);
    if (!target) return;
    const index = Number(button.dataset.paperRemove);
    void changePaper(target.cardId, target.partId, async (previous) => (previous?.pages || []).filter((_page, i) => i !== index), 'Removing the page…');
  });
  on(element, 'click', '[data-paper-clear]', async (event, button) => {
    const target = paperTarget(button);
    if (!target) return;
    const ok = await openModal({
      title: 'Remove your paper answer?',
      body: html`<p>The pages you attached for this question will be deleted.</p>`,
      actions: [{ label: 'Keep it', cancel: true }, { label: 'Remove', variant: 'primary', collect: () => true }],
    });
    if (ok) void changePaper(target.cardId, target.partId, async () => [], 'Removing…');
  });
  on(element, 'click', '[data-paper-view]', (event, button) => {
    const target = paperTarget(button);
    const record = target && paperOf(target.cardId, target.partId);
    if (record) void openPaperViewer(record, { start: Number(button.dataset.paperView) || 0 });
  });
  on(element, 'pointerdown', 'textarea[data-answer]', (event, input) => {
    if (event.pointerType !== 'pen' || event.button !== 0) return;
    const button = input.closest('.qsplit__side')?.querySelector('[data-ink-toggle]');
    if (button) setWritingMode(button, true, transferPencilStroke(event, element));
  });
  bindMarkPickers(element);
  on(element, 'input', '[data-mark]', (event, input) => {
    (state.drafts[partStateKey(cardOf(input), input.dataset.mark)] ||= {}).mark = input.value;
    if (practiceAiApplyingPart !== input.dataset.mark) invalidatePracticeAi(input.dataset.mark, 'Your mark changed. Request a new suggestion if you want to compare again.');
    save();
  });
  const refreshLatest = () => {
    latest.clear();
    for (const [id, attempt] of latestByQuestion(api.getProgress().question_attempts)) latest.set(id, attempt);
    waiting.clear();
    if (user) for (const [id, entry] of api.savedAnswers()) waiting.set(id, entry);
  };
  const pendingMarks = new Set();
  const redraw = () => { save(); refreshLatest(); update({ keepControls: true, keepPage: true }); };

  /** "You've done this question before": change an earlier go, or start a new one. */
  let choosing = false;
  async function chooseGo(cardId) {
    if (choosing) return false;
    choosing = true;
    try {
      const options = goOptions(cardId);
      const parts = partsOf(cardId);
      const answerText = (option) => {
        const texts = parts.map((part) => option.parts.get(part.question_id)?.answer || '').filter((text) => text.trim());
        const joined = texts.join(' · ');
        return joined ? (joined.length > 140 ? `${joined.slice(0, 140)}…` : joined) : 'No typed answer (done on paper)';
      };
      const choice = await openModal({
        title: 'You’ve done this question before',
        body: html`<p>Do you want to change one of your answers, or start a new attempt? Every attempt is kept.</p>
          <div class="golist" role="radiogroup" aria-label="Your attempts">
            ${options.map((option, index) => html`<label class="golist__item">
              <input type="radio" name="go" value="${option.key}" ${index === 0 ? 'checked' : ''} />
              <span class="golist__body"><span class="golist__head"><b>${whenLabel(option.when)}</b> ${goScore(option)}</span>
              <span class="golist__answer small muted">${answerText(option)}</span></span>
            </label>`)}
          </div>`,
        actions: [
          { label: 'Change this answer', collect: (dialog) => dialog.querySelector('input[name="go"]:checked')?.value || null },
          { label: 'Start a new attempt', value: 'new', variant: 'primary' },
        ],
      });
      if (!choice) return false;
      state.goes[cardId] = choice;
      if (choice === 'new') {
        delete state.inkAttempts[cardId];
        delete state.inkGroups[cardId];
        try { persistInkIds(); } catch { /* session state still has the new go */ }
      }
      const go = choice === 'new' ? null : options.find((option) => option.key === choice);
      for (const part of parts) {
        const draft = (state.drafts[partStateKey(cardId, part.question_id)] ||= {});
        const attempt = go?.parts.get(part.question_id);
        draft.answer = attempt?.answer || (go ? '' : draft.answer || '');
        if (attempt && !attempt.waiting) draft.mark = String(attempt.marks_awarded);
        else delete draft.mark;
      }
      return true;
    } finally {
      choosing = false;
    }
  }
  // Re-trying a question done before starts a new attempt without asking; "Switch" on the goline
  // still lets the student change an earlier one instead. Every attempt is kept.
  const autoGo = (cardId) => {
    if (!needsChoice(cardId)) return;
    state.goes[cardId] = 'new';
    delete state.inkAttempts[cardId];
    delete state.inkGroups[cardId];
    try { persistInkIds(); } catch { /* current session still has the new go */ }
  };
  on(element, 'focusin', '[data-answer]', (event, input) => {
    const cardId = cardOf(input);
    if (cardId) autoGo(cardId);
  });
  on(element, 'click', '[data-choose-go]', async (event, button) => {
    if (await chooseGo(button.dataset.chooseGo)) redraw();
  });
  /** Before saving, a question done before must have its go chosen. Returns true to carry on. */
  const goChosen = async (cardId) => {
    autoGo(cardId);
    return true;
  };
  /** The id a linked question's new go shares across its parts (kept once the go exists). */
  const groupGoId = (cardId) => {
    const go = currentGo(cardId);
    if (go) return go.key.startsWith('at:') ? null : go.key;
    return (state.goes[cardId] = state.inkGroups[cardId] || uid('go'));
  };
  const goToSignup = () => {
    save();
    return context.navigate(routeOf(links.signup(routeOf(links.practice({ subject: subjectId })))));
  };

  /** Shows the result in place (no redraw), so the slider's colour and animation are not interrupted. */
  const showSaved = (card, text, canUndo, group = false) => {
    const confirmation = card?.querySelector('[data-mark-confirmation]');
    if (confirmation) { confirmation.hidden = false; confirmation.textContent = text; }
    const undo = card?.querySelector(group ? '[data-undo-group]' : '[data-undo]');
    if (undo) undo.hidden = !canUndo;
    const error = card?.querySelector('[data-mark-error]');
    if (error) error.hidden = true;
  };
  const showError = (card, message) => {
    const error = card?.querySelector('[data-mark-error]');
    if (error) { error.hidden = false; error.textContent = message; }
  };

  // A mark saves as soon as the slider settles: one attempt per question (later moves update it).
  const saveMark = async (id) => {
    const question = bundle.questionsById.get(id);
    const input = element.querySelector(`[data-mark="${CSS.escape(id)}"]`);
    const card = input?.closest('article');
    const value = input?.value ?? state.drafts[id]?.mark;
    if (!question || value == null || value === '') return;
    (state.drafts[id] ||= {}).mark = value;
    if (!Number.isInteger(Number(value)) || Number(value) < 0 || Number(value) > question.marks) return;
    if (!user) { save(); return; }   // guests keep the mark in their draft; the card says how to keep it
    if (pendingMarks.has(id)) { markAgain.add(id); return; }
    autoGo(id);
    pendingMarks.add(id);
    try {
      const attempt = partAttempt(id, id);
      const saved = await api.saveQuestionMark(question, Number(value), { attemptId: attempt?.attempt_id || state.inkAttempts[id]?.[id], reattempt: !attempt, answer: answerOf(id) });
      state.goes[id] = saved.attempt_id;
      save();
      refreshLatest();
      showSaved(card, `Saved ${value}/${question.marks}`, true);
    } catch (failure) {
      showError(card, failure.message);
    } finally {
      pendingMarks.delete(id);
      if (markAgain.delete(id) && element.isConnected) saveMark(id);
    }
  };
  const markAgain = new Set();
  const markTimers = new Map();
  const queueSave = (key, task) => {
    clearTimeout(markTimers.get(key));
    markTimers.set(key, setTimeout(() => { markTimers.delete(key); if (element.isConnected) task(); }, 350));
  };
  on(element, 'change', '[data-mark]', (event, input) => {
    if (practiceAiApplyingPart === input.dataset.mark) return;
    invalidatePracticeAi(input.dataset.mark, 'Your mark changed. Request a new suggestion if you want to compare again.');
    const groupId = input.closest('[data-group]')?.dataset.group;
    if (groupId) queueSave(groupId, () => saveGroup(groupId));
    else queueSave(input.dataset.mark, () => saveMark(input.dataset.mark));
  });
  on(element, 'click', '[data-signup]', () => goToSignup());

  // A linked group saves one attempt per part as soon as every part has a mark.
  const saveGroup = async (groupId) => {
    const entry = groupEntry(groupId, bundle.questionsById);
    const card = element.querySelector(`[data-group="${CSS.escape(groupId)}"]`);
    if (!entry || !card) return;
    const values = entry.parts.map((part) => {
      const key = partStateKey(groupId, part.question_id);
      const value = card.querySelector(`[data-mark="${CSS.escape(part.question_id)}"]`)?.value ?? state.drafts[key]?.mark;
      (state.drafts[key] ||= {}).mark = value;
      return value;
    });
    const complete = entry.parts.every((part, index) => {
      const value = values[index];
      return value != null && value !== '' && Number.isInteger(Number(value)) && Number(value) >= 0 && Number(value) <= part.marks;
    });
    if (!complete) return;   // saves once every part has a mark; the running total shows meanwhile
    if (!user) { save(); return; }
    if (pendingMarks.has(groupId)) { markAgain.add(groupId); return; }
    autoGo(groupId);
    pendingMarks.add(groupId);
    try {
      const go = currentGo(groupId);
      const shared = groupGoId(groupId);
      for (const [index, part] of entry.parts.entries()) {
        const attempt = go?.parts.get(part.question_id);
        await api.saveQuestionMark(part, Number(values[index]), { attemptId: attempt?.attempt_id || state.inkAttempts[groupId]?.[part.question_id], reattempt: !attempt, answer: answerOf(groupId, part.question_id), groupAttemptId: shared });
      }
      state.goes[groupId] = shared || go.key;
      const total = values.reduce((sum, value) => sum + Number(value), 0);
      save();
      refreshLatest();
      showSaved(card, `Saved ${total}/${entry.marks}`, true, true);
    } catch (failure) {
      showError(card, failure.message);
    } finally {
      pendingMarks.delete(groupId);
      if (markAgain.delete(groupId) && element.isConnected) saveGroup(groupId);
    }
  };
  on(element, 'click', '[data-undo-group]', async (event, button) => {
    const groupId = button.dataset.undoGroup;
    const go = currentGo(groupId);
    for (const part of partsOf(groupId)) {
      const attempt = go?.parts.get(part.question_id);
      if (!attempt || attempt.waiting || (!attempt.inline && !attempt.mark_edits?.length)) continue;
      await api.undoQuestionMark(part.question_id, { attemptId: attempt.attempt_id });
      delete state.drafts[partStateKey(groupId, part.question_id)]?.mark;
    }
    redraw();
    toast('Last mark save undone.', { type: 'success' });
  });
  // The running total follows the mark buttons.
  on(element, 'input', '[data-group] [data-mark]', (event, input) => {
    const card = input.closest('[data-group]');
    const totalEl = card?.querySelector('[data-group-total] b');
    if (!totalEl) return;
    totalEl.textContent = [...card.querySelectorAll('[data-mark]')].reduce((sum, field) => sum + (field.value === '' ? 0 : Number(field.value)), 0);
  });
  on(element, 'click', '[data-undo]', async (event, button) => {
    const id = button.dataset.undo;
    await api.undoQuestionMark(id, { attemptId: partAttempt(id, id)?.attempt_id });
    delete state.drafts[id]?.mark;
    redraw();
    toast('Last mark save undone.', { type: 'success' });
  });

  // Next question: close this card and open the one below it. Never asks anything, and a typed
  // answer stays in the draft (state.drafts) whether or not it was marked.
  on(element, 'click', '[data-next]', (event, button) => {
    const here = button.closest('article');
    const next = here.nextElementSibling;
    const id = button.dataset.next;
    const nextId = next?.dataset.card || next?.dataset.group || here.parentElement.dataset.nextPageFirst;
    const nextWasClosed = state.closedQuestions.includes(nextId);
    const navigate = () => {
      if (!next && nextId) state.page += 1;
      if (!state.closedQuestions.includes(id)) state.closedQuestions.push(id);
      state.schemeQuestions = state.schemeQuestions.filter((item) => item !== id);
      if (nextId) state.closedQuestions = state.closedQuestions.filter((item) => item !== nextId);
    };
    if (!next && nextId) {
      change(navigate, { keepControls: true, keepPage: true });
    } else {
      navigate();
      save();
      // Only the question being closed loses its editor. Keep the next question's already
      // loaded images and answer controls connected when navigating within a results page.
      for (const box of here.querySelectorAll('[data-paper-card]')) {
        const target = box.querySelector('[data-ink-target]');
        const key = partStateKey(box.dataset.paperCard, box.dataset.paperPart);
        inkEditors.get(key)?.finishStroke();
        unmountWriting(key, target);
      }
      here.replaceWith(setHtml(document.createElement('div'), questionCard(entryOf(id))).firstElementChild);
      if (next && nextWasClosed) {
        const opened = setHtml(document.createElement('div'), questionCard(entryOf(nextId))).firstElementChild;
        next.replaceWith(opened);
        fitOpenQuestions();
        void mountInkEditors(opened.querySelectorAll('[data-ink-target]'));
        void mountPaperPanels();
        void refreshPracticeAiCapabilities();
      }
    }
    if (nextId) requestAnimationFrame(() => {
      const card = element.querySelector(cardSelector(nextId));
      if (event.detail === 0) card?.querySelector('[data-open]')?.focus({ preventScroll: true });
      const instant = window.matchMedia('(any-pointer: coarse), (prefers-reduced-motion: reduce)').matches;
      card?.scrollIntoView({ block: 'start', behavior: instant ? 'instant' : 'smooth' });
    });
    else toast('That was the last question in this list.', { type: 'info' });
  });

  /** False (and the error shown) when the custom length box holds a value outside 5 to 240 minutes. */
  function minutesInputValid() {
    const input = $('[data-minutes-input]', element);
    if (!input) return true;
    const minutes = Math.round(Number(input.value));
    const valid = input.value.trim() !== '' && Number.isFinite(minutes) && minutes >= 5 && minutes <= 240;
    input.setAttribute('aria-invalid', String(!valid));
    const error = $('[data-minutes-error]', element);
    if (error) error.hidden = valid;
    return valid;
  }
  const refuseLength = () => {
    toast('Choose a test length from 5 to 240 minutes first.', { type: 'error' });
    $('[data-minutes-input]', element)?.focus();
  };

  on(element, 'click', '[data-export-test]', async (event, button) => {
    const built = button.dataset.exportTest === 'built';
    if (built) {
      if (!minutesInputValid()) return refuseLength();
      updateCustomLength.flush();
      button = $('[data-export-test="built"]', element);
    }
    const ids = built ? currentTest?.question_ids : state.selected;
    if (!ids?.length) return;
    const title = built ? currentTest.title : `Question set · ${subject.subject}`;
    button.disabled = true;
    try {
      const snapshot = createTestSnapshot({ bundle, ids, title });
      const { offerTestPdf } = await import('../test-pdf.js?v=20261211-pdflines');
      await offerTestPdf({
        snapshot, questions: resolveTestSnapshot(snapshot, bundle), existing: Boolean(api.getCustomTest(snapshot.id)),
        minutes: built ? currentTest.time_limit_minutes : null,
        extraTimePct: pupilTools ? extraTimeOf(api.getProgress().preferences) : 0,
      });
    } catch (error) {
      toast(error.message, { type: 'error' });
    } finally {
      button.disabled = false;
      const exportedTests = $('[data-exported-tests]', element);
      if (exportedTests && element.isConnected) {
        exportedTests.hidden = !hasExports();
      }
    }
  });

  on(element, 'click', '[data-set-homework]', async (event, button) => {
    if (!teaching) return;
    const built = button.dataset.setHomework === 'test';
    if (built) {
      if (!minutesInputValid()) return refuseLength();
      updateCustomLength.flush();
    }
    const ids = built
      ? currentTest?.question_ids
      : expandLinkedIds(state.selected.flatMap((id) => entryOf(id)?.part_ids || (entryOf(id) ? [id] : [])), bundle.questionsById);
    if (!ids?.length) return;
    const marks = sum(ids.map((id) => bundle.questionsById.get(id)).filter(Boolean), (q) => q.marks);
    const minutes = built ? currentTest.time_limit_minutes : null;
    const summary = built
      ? `A ${fmtMinutes(minutes)} test: ${plural(ids.length, 'question')}, ${marks} marks.`
      : `${plural(ids.length, 'question')}, ${marks} marks.`;
    try {
      const saved = await openSetHomeworkDialog({
        klass: teacherClass, summary, kind: built ? 'test' : 'questions', minutes,
        title: built ? (state.testTitle.trim() || `${fmtMinutes(minutes)} test · ${subject.subject}`) : `Questions · ${subject.subject}`,
        build: (title) => homeworkSnapshot(bundle, ids, title),
      });
      if (!saved) return;
      if (!built) { state.selected = []; save(); }
      toast('Homework set.', { type: 'success' });
      context.navigate(classUrl(teacherClass.id));
    } catch (error) {
      toast(error?.message || 'Could not set this homework.', { type: 'error' });
    }
  });

  // Teacher accounts outside teacher mode: hand the choice to the set-homework page,
  // which skips "What should they do?" and asks for the class next.
  on(element, 'click', '[data-hw-draft]', (event, button) => {
    if (!canSetHw) return;
    const built = button.dataset.hwDraft === 'test';
    if (built) {
      if (!minutesInputValid()) return refuseLength();
      updateCustomLength.flush();
    }
    const ids = built
      ? currentTest?.question_ids
      : expandLinkedIds(state.selected.flatMap((id) => entryOf(id)?.part_ids || (entryOf(id) ? [id] : [])), bundle.questionsById);
    if (!ids?.length) return;
    const minutes = built ? currentTest.time_limit_minutes : null;
    setAsHomework({
      subjectId, kind: built ? 'test' : 'questions', questionIds: ids, minutes,
      title: built ? (state.testTitle.trim() || `${fmtMinutes(minutes)} test · ${subject.subject}`) : `Questions · ${subject.subject}`,
      back: { href: `#${context.path}${location.hash.includes('?') ? `?${location.hash.split('?')[1]}` : ''}`, label: built ? 'Back to the test builder' : 'Back to Practice' },
    }, context.navigate);
  });

  on(element, 'click', '[data-start-set]', async () => {
    // A linked group starts as all of its parts, together and in printed order.
    const questions = expandLinkedIds(state.selected.flatMap((id) => entryOf(id)?.part_ids || (entryOf(id) ? [id] : [])), bundle.questionsById)
      .map((id) => bundle.questionsById.get(id)).filter(Boolean);
    if (!questions.length) return;
    const stopwatch = state.stopwatch;
    state.selected = [];
    save();
    await startQuestionSet({ subject, questions, stopwatch }, context.navigate);
  });

  on(element, 'click', '[data-start-test]', async (event, button) => {
    if (!minutesInputValid()) return refuseLength();
    updateCustomLength.flush();
    const test = currentTest;
    if (!test?.questions.length) return;
    button = $('[data-start-test]', element);
    button.disabled = true;
    const minutes = test.time_limit_minutes;
    const paper = {
      paper_id: uid('CUSTOM'),
      paper_type: 'user_custom_test',
      subject_id: subjectId,
      board: subject.board,
      level: subject.level,
      subject: subject.subject,
      title: test.title,
      total_marks: test.total_marks,
      duration_minutes: minutes,
      question_ids: test.question_ids,
      full_paper_pdf_url: null,
      full_mark_scheme_pdf_url: null,
      created_at: new Date().toISOString(),
      settings: { difficulty: state.difficulty, source: state.source, focus: activeFocus(), filters: criteria(), seed: test.seed, target_marks: test.target_marks, order: state.testOrder, edited: test.edited },
    };
    await api.saveCustomTest(paper);
    const session = createSession({
      kind: 'custom_test',
      subject_id: subjectId,
      title: paper.title,
      question_ids: paper.question_ids,
      paper_id: paper.paper_id,
      paper_type: 'user_custom_test',
      time_limit_minutes: minutes,
      timer: 'countdown',
      extra_time_pct: extraTimeOf(api.getProgress().preferences),
      mark_mode: 'end',
      total_marks: paper.total_marks,
    });
    await api.saveSession(session, { silent: true });
    state.seed = Math.floor(Math.random() * 1e9); // a fresh test next time
    Object.assign(state, { testEdit: null, testPinned: [], testTitle: '' });
    save();
    context.navigate(routeOf(links.session(session.session_id)));
  });

  // ── unfinished answers on the account ──
  function draftStatusText(key) {
    const picked = pickedUp.get(key);
    if (picked) return `Carried on from another device · typed ${new Date(picked).toLocaleString('en-GB', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}`;
    if (key === lastTyped) return accountDrafts.statusText(draftStatus);
    return '';
  }
  function draftStatusLine(key) {
    if (!accountDrafts.enabled()) return '';
    const text = draftStatusText(key);
    return html`<p class="draft-status small${draftStatus.state === 'offline' || draftStatus.state === 'error' ? ' draft-status--local' : ''}" data-draft-status="${key}" aria-live="polite" ${text ? '' : 'hidden'}>${text}</p>`;
  }
  function refreshDraftStatus() {
    for (const line of element.querySelectorAll('[data-draft-status]')) {
      const text = draftStatusText(line.dataset.draftStatus);
      line.textContent = text;
      line.hidden = !text;
      line.classList.toggle('draft-status--local', !pickedUp.has(line.dataset.draftStatus) && ['offline', 'error'].includes(draftStatus.state));
    }
  }
  const stopDraftStatus = accountDrafts.onStatus((next) => { draftStatus = next; refreshDraftStatus(); });
  // Bring in answers typed on another device. The newest copy of each box wins; a copy older than
  // the newest attempt was already used, so it is tidied away.
  async function mergeAccountDrafts() {
    if (!accountDrafts.enabled()) return;
    const remote = await accountDrafts.load(draftPrefix);
    if (!element.isConnected) return;
    let changed = false;
    for (const [key, { payload }] of Object.entries(remote)) {
      const id = key.slice(draftPrefix.length);
      if (id === '~ink') {
        for (const [cardId, parts] of Object.entries(payload?.attempts || {})) {
          const mine = (state.inkAttempts[cardId] ||= {});
          for (const [partId, responseId] of Object.entries(parts || {})) if (!mine[partId]) { mine[partId] = responseId; changed = true; }
        }
        for (const [cardId, goId] of Object.entries(payload?.groups || {})) if (!state.inkGroups[cardId]) { state.inkGroups[cardId] = goId; changed = true; }
        continue;
      }
      const typedAt = payload?.typed_at;
      if (typeof payload?.answer !== 'string' || !typedAt) continue;
      const newest = newestAttemptAt(id);
      if (newest && typedAt <= newest) { accountDrafts.remove([key], { olderThan: newest }); continue; }
      const local = state.drafts[id];
      if (local?.typed_at && local.typed_at >= typedAt) continue;
      state.drafts[id] = { ...(local || {}), answer: payload.answer, typed_at: typedAt };
      if ((local?.answer || '') !== payload.answer) pickedUp.set(id, typedAt);
      changed = true;
    }
    if (!changed) return;
    save();
    try { localStorage.setItem(inkIdentityKey, JSON.stringify({ attempts: state.inkAttempts, groups: state.inkGroups })); } catch { /* not essential */ }
    for (const area of element.querySelectorAll('[data-answer]')) {
      const id = partStateKey(cardOf(area), area.dataset.answer);
      if (pickedUp.has(id) && document.activeElement !== area) area.value = state.drafts[id].answer;
    }
    refreshDraftStatus();
  }
  void mergeAccountDrafts();

  return () => {
    stopDraftStatus();
    void accountDrafts.flush();
    window.removeEventListener('resize', onResize);
    window.removeEventListener('online', retryInkSync);
    layoutObserver?.disconnect();
    disposeInkEditors();
  };
}

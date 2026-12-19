// The four-phase roadmap (PRD section 1) and the feature flags that gate each phase.
//
// To switch a later phase on:
//   1. add its content to /data (see README → "Preparing for later phases"),
//   2. set `enabled: true` on the matching feature below.
// Navigation, the question-source selector, the papers views and the Data Hub all read
// these flags, so nothing else needs to change to reveal a section.

export const PHASES = [
  {
    id: 1,
    status: 'live',
    title: 'Core platform',
    summary: 'Official past papers, topic and crossover filtering, difficulty selection, customisable practice, accounts and the Data Hub.',
  },
  {
    id: 2,
    // 'partial': AI practice papers are live (Edexcel GCSE and A-level Maths), and AI specification
    // questions are live for A-level History, Politics, Psychology and Sociology; other subjects come next.
    status: 'partial',
    title: 'AI questions and AI past papers',
    summary: 'AI practice papers modelled on real papers, with full mark schemes: live for Edexcel GCSE and A-level Maths. AI questions by specification point: live for Edexcel A-level History, AQA A-level Politics, AQA A-level Psychology and AQA A-level Sociology, with more subjects next.',
  },
  {
    id: 3,
    status: 'coming_soon',
    title: 'AI predicted papers',
    summary: 'Predicted papers for upcoming exam series, built from topic frequency, overdue specification points and multi-year examiner trends.',
  },
  {
    id: 4,
    status: 'pilot',
    title: 'AI marking',
    summary: 'Suggested marks for typed and handwritten answers on supported questions. The pilot is available to accounts at selected schools, site administrators and approved Teacher Terminal staff.',
  },
];

export const FEATURES = {
  teacherTerminal: { phase: 1, enabled: false },
  // The 100% page (js/ui/views/complete.js): progress towards every past paper question.
  // Off: only accounts on the early-access list (ppp_preview_private.member, feature
  // 'completion') see it. On: every signed-in student gets the tab.
  completion: { phase: 1, enabled: false },
  officialPastPapers: { phase: 1, enabled: true },
  customPractice: { phase: 1, enabled: true },
  dataHub: { phase: 1, enabled: true },
  // AI practice papers (ExamKI shadow questions, data/packs/examki-ai): three AI versions of each
  // published Edexcel 1MA1 Higher and 9MA0 paper, question by question, with mark schemes.
  aiPastPapers: {
    phase: 2,
    enabled: true,
    title: 'AI practice papers',
    route: '/ai-papers',
    lead: 'Full practice papers written by AI, each modelled question by question on a real past paper.',
    points: [
      'Every paper is generated in advance and stored in the question bank. Nothing is generated while you wait.',
      'Each question mirrors one on the real paper: the same skill, marks and command word, with new numbers and contexts.',
      'Answers are recomputed in code and solved independently before a question is published, and every question has a full mark scheme.',
      'Questions carry the same topic, crossover and difficulty tags, so the learned-topics filter works on them too.',
      'Always labelled AI-written and kept apart from official papers. In Practice they appear only when you choose AI questions.',
    ],
  },
  // Standalone AI-written questions tagged to spec points (source_type ai_spec_question,
  // data/packs/history-ai, data/packs/politics-ai, data/packs/psychology-ai, data/packs/sociology-ai).
  // So far: Edexcel A-level History 9HI0 Route H, AQA A-level Politics 7152, AQA A-level Psychology 7182
  // and AQA A-level Sociology 7192.
  aiQuestionPool: {
    phase: 2,
    enabled: true,
    title: 'AI specification questions',
    lead: 'Standalone AI-written questions for specification points, including ones that have not come up on real papers yet.',
    points: [
      'Available for Edexcel A-level History (Route H), AQA A-level Politics, AQA A-level Psychology and AQA A-level Sociology so far, with more subjects to follow.',
      'Every question has a full mark scheme and is tagged to the specification, so topic filters work on it.',
      'Checked against the specification and past papers, and fact-checked by a separate review, before it is published.',
      'Always labelled AI-written and kept apart from official papers. In Practice they appear only when you choose AI questions.',
    ],
  },
  predictedPapers: {
    phase: 3,
    enabled: false,
    title: 'AI predicted papers',
    route: '/predicted',
    lead: 'Predicted papers for the next exam series, with mark schemes.',
    points: [
      'Built from topic-by-topic frequency analysis of previous papers.',
      'Weights specification points that have never been examined or are overdue.',
      'Follows multi-year trends in question phrasing, assessment objectives and crossover topics.',
      'Matches the timing, mark total and section layout of the real paper.',
    ],
  },
  aiMarking: {
    phase: 4,
    enabled: false,
    title: 'AI marking',
    route: '/ai-marking',
    lead: 'Get suggested marks for typed answers and saved handwriting on supported questions.',
    points: [
      'Type your answer or write it using the on-screen handwriting tools.',
      'Method and working marks for STEM; level-of-response and assessment objective marks for essays.',
      'Review your feedback and choose whether to save the suggested mark to your progress.',
      'Preview handwritten answers before sending the image for marking.',
    ],
  },
};

export const isEnabled = (feature) => FEATURES[feature]?.enabled === true;
export const phaseOf = (feature) => PHASES.find((phase) => phase.id === FEATURES[feature]?.phase) || null;

/** Question source types a student may currently draw from in custom practice. */
export function enabledSourceTypes() {
  const types = ['real_past_paper'];
  if (isEnabled('aiPastPapers')) types.push('ai_past_paper');
  if (isEnabled('aiQuestionPool')) types.push('ai_spec_question');
  if (isEnabled('predictedPapers')) types.push('predicted_paper');
  return types;
}

/** Sections that belong to later phases. `page: false` = a capability with no page of its own once live. */
const PHASED_NAV = [
  { path: '/ai-papers', label: 'AI practice papers', icon: 'sparkle', feature: 'aiPastPapers' },
  { path: '/predicted', label: 'AI predicted papers', icon: 'target', feature: 'predictedPapers' },
  { path: '/ai-marking', label: 'AI marking pilot', icon: 'checkCircle', feature: 'aiMarking', page: false, pilot: true },
];

/**
 * Top navigation, built from the feature flags. `main` is the row of tabs across the top
 * in the header. `more` sits in the account menu: My subjects, plus each AI section,
 * which shows a "Soon" badge for features still in development.
 */
export function navGroups() {
  const live = PHASED_NAV.filter((item) => isEnabled(item.feature) && item.page !== false);
  return {
    main: [
      { path: '/', label: 'Home', icon: 'home' },
      { path: '/papers', label: 'Past papers', icon: 'file', match: ['/paper', ...live.map((item) => item.path)] },
      { path: '/practice', label: 'Practice', icon: 'sliders' },
      { path: '/flashcards', label: 'Flashcards', icon: 'flashcards' },
      { path: '/hub', label: 'Data Hub', icon: 'chart' },
    ],
    more: [{ path: '/subjects', label: 'My subjects', icon: 'cap', match: ['/subject'] }, ...PHASED_NAV],
  };
}

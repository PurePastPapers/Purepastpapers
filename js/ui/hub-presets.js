// Data Hub presets. The page is built from small modules, and a preset is just the set
// of modules it turns on. Light, Default and Advanced are the three built-in presets;
// a user-made preset later is another entry in the same shape (a list of module ids).

/** Every module the Data Hub can show, grouped by where it appears. */
export const HUB_MODULES = [
  // Page
  { id: 'tabs', area: 'Page', label: 'Tabs (Overview, Questions, Breakdown, Papers and tests, Flashcards)' },
  { id: 'study-summary-link', area: 'Page', label: '"My study summary" button' },
  { id: 'wrong-test', area: 'Page', label: '"Test me on what I got wrong" button' },
  // Overview
  { id: 'stat.answered', area: 'Overview', label: 'Questions answered' },
  { id: 'stat.average', area: 'Overview', label: 'Average score' },
  { id: 'stat.marks', area: 'Overview', label: 'Marks earned' },
  { id: 'stat.papers', area: 'Overview', label: 'Papers and tests count' },
  { id: 'stat.streak', area: 'Overview', label: 'Day streak' },
  { id: 'overview.focus', area: 'Overview', label: 'Topics to work on and your strongest topics' },
  { id: 'overview.recent-papers', area: 'Overview', label: 'Latest paper and test scores' },
  { id: 'overview.weekly', area: 'Overview', label: 'Questions answered each week (chart)' },
  { id: 'overview.difficulty', area: 'Overview', label: 'Accuracy by difficulty' },
  { id: 'overview.by-subject', area: 'Overview', label: 'By subject table' },
  { id: 'overview.recent', area: 'Overview', label: 'Recent activity' },
  { id: 'overview.flashcards-link', area: 'Overview', label: 'Link to your flashcard progress' },
  // Questions
  { id: 'tab.questions', area: 'Questions', label: 'Questions tab: every question you have answered' },
  { id: 'questions.retry-weak', area: 'Questions', label: '"Retry below 70%" button' },
  { id: 'questions.difficulty-filter', area: 'Questions', label: 'Filter by difficulty' },
  { id: 'questions.difficulty-col', area: 'Questions', label: 'Difficulty column' },
  { id: 'questions.tries-col', area: 'Questions', label: 'Tries column' },
  // Breakdown
  { id: 'tab.breakdown', area: 'Breakdown', label: 'Breakdown tab' },
  { id: 'breakdown.topics', area: 'Breakdown', label: 'By topic' },
  { id: 'breakdown.papers', area: 'Breakdown', label: 'By paper' },
  { id: 'breakdown.spec', area: 'Breakdown', label: 'By spec point' },
  { id: 'breakdown.picker', area: 'Breakdown', label: 'Choose which breakdown to see (or all)' },
  // Papers and tests
  { id: 'tab.papers', area: 'Papers and tests', label: 'Papers and tests tab' },
  { id: 'papers.trend', area: 'Papers and tests', label: 'Scores over time (chart)' },
  { id: 'papers.type-filter', area: 'Papers and tests', label: 'Filter by type' },
  { id: 'papers.time-col', area: 'Papers and tests', label: 'Time taken column' },
  // Flashcards
  { id: 'tab.flashcards', area: 'Flashcards', label: 'Flashcards tab' },
];

export const HUB_PRESETS = {
  light: {
    label: 'Light',
    blurb: 'The basics on one page',
    modules: ['wrong-test', 'stat.answered', 'stat.average', 'stat.streak', 'overview.focus', 'overview.recent-papers', 'overview.recent', 'overview.flashcards-link'],
    recentCount: 5,
  },
  default: {
    label: 'Default',
    blurb: 'The main numbers, with less on each tab',
    modules: [
      'tabs', 'study-summary-link', 'wrong-test',
      'stat.answered', 'stat.average', 'stat.streak', 'overview.focus', 'overview.weekly', 'overview.by-subject', 'overview.recent',
      'tab.questions', 'questions.retry-weak',
      'tab.breakdown', 'breakdown.topics', 'breakdown.papers', 'breakdown.spec', 'breakdown.picker',
      'tab.papers', 'papers.trend',
      'tab.flashcards',
    ],
    recentCount: 5,
    breakdownView: 'topics',
  },
  advanced: {
    label: 'Advanced',
    blurb: 'Everything',
    modules: [
      'tabs', 'study-summary-link', 'wrong-test',
      'stat.answered', 'stat.average', 'stat.marks', 'stat.papers', 'stat.streak', 'overview.weekly', 'overview.difficulty', 'overview.by-subject', 'overview.recent',
      'tab.questions', 'questions.retry-weak', 'questions.difficulty-filter', 'questions.difficulty-col', 'questions.tries-col',
      'tab.breakdown', 'breakdown.topics', 'breakdown.papers', 'breakdown.spec', 'breakdown.picker',
      'tab.papers', 'papers.trend', 'papers.type-filter', 'papers.time-col',
      'tab.flashcards',
    ],
    recentCount: 8,
    breakdownView: 'all',
  },
};

export const DEFAULT_PRESET = 'default';

/** The preset saved in the student's preferences, or Default. */
export function presetId(preferences) {
  const saved = preferences?.hubMode;
  return Object.hasOwn(HUB_PRESETS, saved) ? saved : DEFAULT_PRESET;
}

/** `has(id)` tells a render function whether its module is on in this preset. */
export function presetModules(id) {
  const preset = HUB_PRESETS[id] || HUB_PRESETS[DEFAULT_PRESET];
  const on = new Set(preset.modules);
  return { ...preset, id, has: (moduleId) => on.has(moduleId) };
}

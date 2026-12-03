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
  { id: 'overview.marks', area: 'Overview', label: 'Accuracy by question marks' },
  { id: 'overview.by-subject', area: 'Overview', label: 'By subject table' },
  { id: 'overview.recent', area: 'Overview', label: 'Recent activity' },
  { id: 'overview.flashcards-link', area: 'Overview', label: 'Link to your flashcard progress' },
  // Questions
  { id: 'tab.questions', area: 'Questions', label: 'Questions tab: every question you have answered' },
  { id: 'questions.retry-weak', area: 'Questions', label: '"Retry below 70%" button' },
  { id: 'questions.marks-filter', area: 'Questions', label: 'Filter by question marks' },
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
  { id: 'fc.studied', area: 'Flashcards', label: 'Cards studied' },
  { id: 'fc.reviews', area: 'Flashcards', label: 'Reviews' },
  { id: 'fc.remembered', area: 'Flashcards', label: 'Remembered' },
  { id: 'fc.due', area: 'Flashcards', label: 'Due now' },
  { id: 'fc.streak', area: 'Flashcards', label: 'Flashcard streak' },
  { id: 'fc.heatmap', area: 'Flashcards', label: 'Days you studied flashcards' },
  { id: 'fc.ratings', area: 'Flashcards', label: 'How you rate your answers' },
  { id: 'fc.by-set', area: 'Flashcards', label: 'By set table' },
];

/** Every part of the Flashcards tab. Presets made before it had parts show all of them. */
export const FLASHCARD_MODULES = ['fc.studied', 'fc.reviews', 'fc.remembered', 'fc.due', 'fc.streak', 'fc.heatmap', 'fc.ratings', 'fc.by-set'];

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
      'tab.flashcards', ...FLASHCARD_MODULES,
    ],
    recentCount: 5,
    breakdownView: 'topics',
  },
  advanced: {
    label: 'Advanced',
    blurb: 'Everything',
    modules: [
      'tabs', 'study-summary-link', 'wrong-test',
      'stat.answered', 'stat.average', 'stat.marks', 'stat.papers', 'stat.streak', 'overview.weekly', 'overview.marks', 'overview.by-subject', 'overview.recent',
      'tab.questions', 'questions.retry-weak', 'questions.marks-filter', 'questions.tries-col',
      'tab.breakdown', 'breakdown.topics', 'breakdown.papers', 'breakdown.spec', 'breakdown.picker',
      'tab.papers', 'papers.trend', 'papers.type-filter', 'papers.time-col',
      'tab.flashcards', ...FLASHCARD_MODULES,
    ],
    recentCount: 8,
    breakdownView: 'all',
  },
};

export const DEFAULT_PRESET = 'default';

/** The preset saved in the student's preferences, or Default. */
export function presetId(preferences) {
  const saved = preferences?.hubMode;
  if (Object.hasOwn(HUB_PRESETS, saved)) return saved;
  return customPresets(preferences).some((item) => item.id === saved) ? saved : DEFAULT_PRESET;
}

/** `has(id)` tells a render function whether its module is on in this preset. */
export function presetModules(id, preferences, override) {
  const mine = customPresets(preferences).find((item) => item.id === id);
  const preset = override || (mine && { ...mine, label: mine.name, custom: true }) || HUB_PRESETS[id] || HUB_PRESETS[DEFAULT_PRESET];
  const on = new Set(preset.modules);
  if (on.has('tab.flashcards') && !FLASHCARD_MODULES.some((id) => on.has(id))) FLASHCARD_MODULES.forEach((id) => on.add(id));
  return { ...preset, id, has: (moduleId) => on.has(moduleId) };
}

// ───────────────────────────── user-made presets ─────────────────────────────
// Saved in preferences.hubPresets as [{ id, name, modules, recentCount, breakdownView }].
// Their ids start with "my-" so they never clash with the built-in ones.

export const MAX_CUSTOM_PRESETS = 3;

export function customPresets(preferences) {
  const list = Array.isArray(preferences?.hubPresets) ? preferences.hubPresets : [];
  return list.filter((item) => item && typeof item.id === 'string' && item.id.startsWith('my-') && Array.isArray(item.modules)).slice(0, MAX_CUSTOM_PRESETS);
}

/** Built-in presets first, then the student's own, as [id, preset] pairs. */
export function allPresets(preferences) {
  return [...Object.entries(HUB_PRESETS), ...customPresets(preferences).map((item) => [item.id, { ...item, label: item.name, blurb: 'Your own preset', custom: true }])];
}

/** The page decides its tabs from these. Any tab after Overview turns the tab bar on. */
export const TAB_MODULES = ['tab.questions', 'tab.breakdown', 'tab.papers', 'tab.flashcards'];

/** Tidy a module list from the builder: known ids only, and "tabs" on when any tab is. */
export function normaliseModules(modules) {
  const known = new Set(HUB_MODULES.map((item) => item.id));
  const on = new Set(modules.filter((id) => known.has(id) && id !== 'tabs'));
  if (TAB_MODULES.some((id) => on.has(id))) on.add('tabs');
  return HUB_MODULES.map((item) => item.id).filter((id) => on.has(id));
}

/**
 * The builder's layout. Each group is a tab (or the top of the page); `tab` is the
 * module that switches the whole tab on, and `options` are what shows inside it.
 */
export const BUILDER_GROUPS = [
  { id: 'page', title: 'Top of the page', note: 'Shown above every tab.', options: ['wrong-test', 'study-summary-link'] },
  {
    id: 'overview', title: 'Overview', note: 'Always the first thing you see. With no other tabs ticked, this is the whole Data Hub on one page.',
    sections: [
      { title: 'Numbers at the top', sort: 'stats' },
      { title: 'Cards', sort: 'cards' },
    ],
  },
  { id: 'questions', title: 'Questions', tab: 'tab.questions', note: 'Every question you have answered, with your latest score.', options: ['questions.retry-weak', 'questions.marks-filter', 'questions.tries-col'] },
  { id: 'breakdown', title: 'Breakdown', tab: 'tab.breakdown', note: 'How you do by topic, by paper type and by spec point.', sort: 'breakdown', after: ['breakdown.picker'] },
  { id: 'papers', title: 'Papers and tests', tab: 'tab.papers', note: 'Every paper and test you have sat, with grades.', sort: 'papers', children: { 'papers.history': ['papers.type-filter', 'papers.time-col'] } },
  {
    id: 'flashcards', title: 'Flashcards', tab: 'tab.flashcards', note: 'Your flashcard progress: days studied, how you rate your answers, and each set.',
    sections: [
      { title: 'Numbers at the top', sort: 'fcstats' },
      { title: 'Cards', sort: 'fccards' },
    ],
  },
];

/** Short, plain labels for the builder (HUB_MODULES labels are written for the README). */
export const BUILDER_LABELS = {
  'wrong-test': '"Test me on what I got wrong" button',
  'study-summary-link': '"My study summary" button',
  'stat.answered': 'Questions answered',
  'stat.average': 'Average score',
  'stat.marks': 'Marks earned',
  'stat.papers': 'Papers and tests sat',
  'stat.streak': 'Day streak',
  'overview.focus': 'Your topics (weakest and strongest)',
  'overview.recent-papers': 'Latest paper and test scores',
  'overview.weekly': 'Questions answered each week (chart)',
  'overview.marks': 'Accuracy by question marks',
  'overview.by-subject': 'By subject table',
  'overview.recent': 'Recent activity',
  'overview.flashcards-link': 'Link to your flashcards',
  'questions.retry-weak': '"Retry below 70%" button',
  'questions.marks-filter': 'Filter by question marks',
  'questions.tries-col': 'Tries column',
  'breakdown.topics': 'By topic',
  'breakdown.papers': 'By paper type',
  'breakdown.spec': 'By spec point',
  'breakdown.picker': 'Let me switch between them, or see all at once',
  'papers.trend': 'Scores over time (chart)',
  'papers.history': 'History table',
  'fc.studied': 'Cards studied',
  'fc.reviews': 'Reviews',
  'fc.remembered': 'Remembered (rated Good or Easy)',
  'fc.due': 'Due now',
  'fc.streak': 'Flashcard streak',
  'fc.heatmap': 'Days you studied flashcards (calendar)',
  'fc.ratings': 'How you rate your answers',
  'fc.by-set': 'By set table',
  'papers.type-filter': 'Filter by type',
  'papers.time-col': 'Time taken column',
};

/** A preset passed to the preview frame in the URL: "m1,m2|recentCount|breakdownView". */
export function encodePreview(preset) {
  return [normaliseModules(preset.modules).join(','), preset.recentCount || 5, preset.breakdownView || '', encodeOrder(preset.order)].join('|');
}
export function decodePreview(text) {
  const [modules = '', recent, view, order] = String(text || '').split('|');
  return { label: 'Preview', modules: normaliseModules(modules.split(',').filter(Boolean)), recentCount: Number(recent) || 5, breakdownView: view || undefined, order: decodeOrder(order) };
}

// ───────────────────────────── order ─────────────────────────────
// A user preset may also say what order things go in: preset.order[list] is a list of ids.
// Lists: tabs, stats, cards (Overview cards), breakdown, papers.
export const ORDER_DEFAULTS = {
  tabs: ['tab.questions', 'tab.breakdown', 'tab.papers', 'tab.flashcards'],
  stats: ['stat.answered', 'stat.average', 'stat.marks', 'stat.papers', 'stat.streak'],
  cards: ['overview.focus', 'overview.weekly', 'overview.marks', 'overview.recent-papers', 'overview.by-subject', 'overview.recent', 'overview.flashcards-link'],
  breakdown: ['breakdown.topics', 'breakdown.papers', 'breakdown.spec'],
  papers: ['papers.trend', 'papers.history'],
  fcstats: ['fc.studied', 'fc.reviews', 'fc.remembered', 'fc.due', 'fc.streak'],
  fccards: ['fc.heatmap', 'fc.ratings', 'fc.by-set'],
};

/** The ids of one list in the preset's order; anything it doesn't mention keeps its usual place at the end. */
export function orderOf(preset, list) {
  const base = ORDER_DEFAULTS[list];
  const saved = (preset?.order?.[list] || []).filter((id) => base.includes(id));
  return [...new Set([...saved, ...base])];
}

/** Keep only known lists and ids, so a saved order can't carry junk. */
export function normaliseOrder(order) {
  const out = {};
  for (const list of Object.keys(ORDER_DEFAULTS)) {
    const ids = orderOf({ order }, list);
    if (ids.join() !== ORDER_DEFAULTS[list].join()) out[list] = ids;
  }
  return out;
}

// The preview carries the order as "list:id;id/list:id;id" after the other fields.
function encodeOrder(order = {}) {
  return Object.entries(normaliseOrder(order)).map(([list, ids]) => `${list}:${ids.join(';')}`).join('/');
}
function decodeOrder(text = '') {
  const order = {};
  for (const part of text.split('/').filter(Boolean)) {
    const [list, ids = ''] = part.split(':');
    if (ORDER_DEFAULTS[list]) order[list] = ids.split(';');
  }
  return normaliseOrder(order);
}

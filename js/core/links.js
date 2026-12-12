// One place that builds every in-app link, so hrefs are consistent and IDs are always encoded.
// Each builder returns a hash href ("#/…"). Use `routeOf(href)` for context.navigate targets.

const enc = encodeURIComponent;

function query(params = {}) {
  const entries = Object.entries(params).filter(([, value]) => value != null && value !== '' && value !== false);
  return entries.length ? `?${new URLSearchParams(entries.map(([key, value]) => [key, String(value)]))}` : '';
}

const PAPER_LISTS = { real_past_paper: '/papers', ai_past_paper: '/ai-papers', predicted_paper: '/predicted' };

export const links = {
  /** `section` scrolls the signed-out home page to one of its sections. */
  home: (section = null) => `#/${query({ section })}`,
  subjects: (params) => `#/subjects${query(params)}`,
  /** `params.tier` opens a tiered GCSE on one tier before it is added. */
  subject: (subjectId, params) => `#/subject/${enc(subjectId)}${query(params)}`,
  /** A paper list (official by default), optionally opened on one subject and tier. */
  papers: (subjectId = null, paperType = 'real_past_paper', tier = null) => `#${PAPER_LISTS[paperType] || '/papers'}${query({ subject: subjectId, tier })}`,
  paper: (subjectId, paperId) => `#/paper/${enc(subjectId)}/${enc(paperId)}`,
  practice: (params) => `#/practice${query(params)}`,
  exportedTests: (params) => `#/practice/exported${query(params)}`,
  exportedTest: (paperId, params) => `#/practice/exported/${enc(paperId)}${query(params)}`,
  session: (sessionId) => `#/session/${enc(sessionId)}`,
  flashcards: (params) => `#/flashcards${query(params)}`,
  studySummary: () => '/study-summary/',
  hub: (params) => `#/hub${query(params)}`,
  /** The 100% page: progress towards every past paper question. */
  complete: (params) => `#/complete${query(params)}`,
  examki: (subjectId) => (subjectId ? `#/complete/examki?subject=${encodeURIComponent(subjectId)}` : '#/complete/examki'),
  examkiStudy: (subjectId) => (subjectId ? `#/complete/examki/study?subject=${encodeURIComponent(subjectId)}` : '#/complete/examki/study'),
  aiPapers: () => '#/ai-papers',
  predicted: () => '#/predicted',
  aiMarking: () => '#/ai-marking',
  account: () => '#/account',
  studio: () => '#/studio',
  /** `next` is a route ("/hub"), not an href. */
  /** `email` pre-fills the form; `newcode` explains how to get a new confirmation code. */
  login: (next = null, { email = null, newcode = false } = {}) => `#/login${query({ next, email, newcode: newcode ? 1 : null })}`,
  signup: (next = null) => `#/signup${query({ next })}`,
  forgotPassword: (email = null) => `#/forgot-password${query({ email })}`,
};

/** "#/paper/x/y" → "/paper/x/y" (for context.navigate). */
export const routeOf = (href) => href.replace(/^#/, '');

/** A short "Back to …" label for a route, so back buttons name where they go. */
export function backLabel(route) {
  const path = route.split('?')[0];
  if (path === '/' || path === '') return 'Back to home';
  if (path.startsWith('/paper/')) return 'Back to the paper';
  if (path === '/papers') return 'Back to past papers';
  if (path === '/ai-papers') return 'Back to AI papers';
  if (path === '/predicted') return 'Back to predicted papers';
  if (path === '/practice') return 'Back to practice';
  if (path === '/flashcards') return 'Back to Flashcards';
  if (path === '/hub') return 'Back to the Data Hub';
  if (path.startsWith('/subject/')) return 'Back to the subject';
  if (path === '/subjects') return 'Back to my subjects';
  if (path === '/account') return 'Back to your account';
  return 'Back';
}

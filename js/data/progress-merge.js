// Merge a local edit against the snapshot it was based on and the latest server copy.
// Missing entries are meaningful deletions; unchanged stale entries never resurrect them.
// JSONB does not preserve object property order. Array order remains meaningful.
const equal = (a, b) => {
  if (Object.is(a, b)) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object') return false;
  if (Array.isArray(a) || Array.isArray(b)) {
    return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((value, i) => equal(value, b[i]));
  }
  const left = Object.keys(a), right = Object.keys(b);
  return left.length === right.length && left.every(key => Object.hasOwn(b, key) && equal(a[key], b[key]));
};
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const clone = value => value === undefined ? undefined : structuredClone(value);
const canonical = value => JSON.stringify(value, (_key, item) => isObject(item)
  ? Object.fromEntries(Object.keys(item).sort().map(key => [key, item[key]])) : item);
export const paperAttemptKey = entry => entry.attempt_id
  || (entry.session_id && `session:${entry.session_id}`)
  || (entry.paper_id && entry.timestamp && `legacy-paper:${JSON.stringify([entry.paper_id, entry.timestamp])}`)
  || `legacy:${canonical(entry)}`;
const keys = {
  question_attempts: e => e.attempt_id || `att_${e.question_id}_${e.timestamp}`,
  saved_answers: e => e.attempt_id || `att_${e.question_id}_${e.timestamp}`,
  paper_attempts: paperAttemptKey,
  sessions: e => e.session_id,
  custom_tests: e => e.paper_id,
  mistakes: e => e.mistake_id,
};
const sets = new Set(['enrolled_subjects', 'learned_spec_points', 'learned_textbook_sections']);

export function mergeProgressDocuments(base = {}, local = {}, remote = {}) {
  base ||= {}; local ||= {}; remote ||= {};
  // Validate even unchanged arrays: Map construction must never silently drop
  // distinct legacy records sharing a generated ID, or records with no key.
  for (const doc of [base, local, remote]) {
    for (const [field, keyOf] of Object.entries(keys)) {
      const seen = new Map();
      for (const entry of doc[field] || []) {
        const id = keyOf(entry);
        if (id == null || id === '') throw new Error('Some saved progress has no stable ID. Export your data before resolving it.');
        if (seen.has(id) && !equal(seen.get(id), entry)) throw new Error('Some saved progress has duplicate IDs. Export your data before resolving it.');
        seen.set(id, entry);
      }
    }
  }
  function merge(b, l, r, path) {
    if (equal(l, b)) return clone(r);
    if (equal(r, b) || equal(l, r)) return clone(l);
    if (sets.has(path)) {
      const before = new Set(b || []), left = new Set(l || []), right = new Set(r || []);
      return [...new Set([...right, ...left])].filter(x => left.has(x) !== before.has(x) ? left.has(x) : right.has(x));
    }
    if (keys[path]) {
      const index = entries => new Map((entries || []).map(entry => [keys[path](entry), entry]));
      const before = index(b), left = index(l), right = index(r);
      const out = [];
      for (const id of new Set([...right.keys(), ...left.keys(), ...before.keys()])) {
        const value = merge(before.get(id), left.get(id), right.get(id), `${path}[${id}]`);
        if (value !== undefined) out.push(value);
      }
      return out;
    }
    // A single attempt or session is an atomic edit: don't silently choose between
    // competing changes. Preferences can merge independently by key.
    if (path === '' || (path === 'preferences' || path.startsWith('preferences.'))
      && [b, l, r].every(value => value === undefined || isObject(value))) {
      const out = {};
      for (const key of new Set([...Object.keys(b || {}), ...Object.keys(l || {}), ...Object.keys(r || {})])) {
        const value = merge(b?.[key], l?.[key], r?.[key], path ? `${path}.${key}` : key);
        if (value !== undefined) out[key] = value;
      }
      return out;
    }
    throw new Error('This progress changed on another device. Refresh before editing it again.');
  }
  const result = merge(base, local, remote, '');
  // Marking moves an attempt between collections. Concurrent changes to its
  // waiting version must not leave a duplicate or silently discard either edit.
  const marked = new Set((result.question_attempts || []).map(keys.question_attempts));
  if ((result.saved_answers || []).some(entry => marked.has(keys.saved_answers(entry)))) {
    throw new Error('This progress changed on another device. Refresh before editing it again.');
  }
  return result;
}

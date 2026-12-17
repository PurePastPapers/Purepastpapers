// Run the same choice and mark checks used to start a sitting, including shared options.
import { writeFileSync, renameSync } from 'node:fs';
import { hash, privateDirectory, revision, useLocalFiles } from './local-bank.mjs';
import { getBundle, getSubjects, invalidateContent } from '../../js/data/content-repository.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds, paperSittingOptions, canAssignPaper } from '../../js/engine/paper-choice.js';
import { isCompletePaper } from '../../js/engine/analytics.js';
import { expandLinkedIds } from '../../js/engine/linked-parts.js';
import { scopeBundle } from '../../js/ui/student.js';

useLocalFiles();
const out = privateDirectory(process.argv[2]);
const limit = 5000;
const stamp = revision();
const counts = new Map();

function combinations(n, k) {
  if (k < 0 || k > n || !Number.isInteger(k)) return [];
  const rows = [];
  function add(start, row) {
    if (rows.length >= limit) return;
    if (row.length === k) rows.push(row);
    else for (let i = start; i <= n - k + row.length && rows.length < limit; i++) add(i + 1, [...row, i]);
  }
  add(0, []);
  // A capped prefix can omit an option entirely. Cover every option in a valid-size set.
  if (rows.length === limit) {
    for (let i = 0; i < n; i++) rows.push(Array.from({ length: k }, (_, j) => (i + j) % n));
  }
  return rows;
}

function selections(groups) {
  const cases = groups.map(g => combinations(g.options.length, g.count));
  if (cases.some(c => !c.length)) return { tests: [], exhaustive: false };
  const exhaustive = cases.reduce((n, c) => n * c.length, 1) <= limit;
  const tests = [];
  if (exhaustive) {
    function next(row) {
      if (row.length === groups.length) tests.push(row);
      else for (const item of cases[row.length]) next([...row, item]);
    }
    next([]);
  } else {
    for (let j = 0; j < Math.max(...cases.map(c => c.length)); j++) tests.push(cases.map(c => c[j % c.length]));
  }
  return { tests, exhaustive };
}

function check(paper, map) {
  const groups = paperChoiceGroups(paper);
  const rawIds = paper.question_ids || [];
  const available = rawIds.filter(id => map.has(id));
  const marks = ids => ids.reduce((sum, id) => sum + (map.get(id)?.marks || 0), 0);
  const status = !available.length ? 'resources' : !isCompletePaper(paper) ? 'partial' : 'selectable';
  const row = {
    pid: paper.paper_id, status, target: paper.total_marks, raw: marks(available), options: groups.length,
    absent: rawIds.length - available.length, checked: 0, rejected: 0, accepted: 0, blocked: 0, invalid: 0, examples: [],
  };
  const sitting = paperSittingOptions(paper, map);
  const legal = groups.map(() => new Set());
  row.interactive = sitting.interactive;
  row.assignable = canAssignPaper(paper, map);
  row.choiceMismatch = false;
  if (!available.length) {
    row.choiceMismatch = row.interactive || row.assignable;
    return row;
  }
  const { tests, exhaustive } = selections(groups);
  row.exhaustive = exhaustive;
  const signatures = new Set();
  const bounds = new Set();
  const missing = new Set();
  const duplicate = new Set();
  const used = new Set();
  for (const input of tests) {
    row.checked++;
    const ids = paperQuestionSelection(paper, groups, input, map);
    if (!ids) { row.rejected++; continue; }
    const selected = new Set(ids);
    const score = marks(ids);
    bounds.add(score);
    ids.forEach(id => used.add(id));
    const session = paperSessionQuestionIds(paper, ids, map);
    const extra = expandLinkedIds(ids, map).filter(id => !selected.has(id));
    const unavailable = ids.some(id => map.get(id)?.context?.required_stimulus_unavailable);
    if (unavailable) { row.blocked++; continue; }
    if (session.length && score === paper.total_marks && !extra.length && ids.length === selected.size) {
      row.accepted++;
      input.forEach((indices, i) => indices.forEach(j => legal[i].add(j)));
      const signature = hash(JSON.stringify(ids));
      if (signatures.has(signature)) duplicate.add(signature);
      signatures.add(signature);
    } else {
      row.invalid++;
      if (row.examples.length < 2) row.examples.push({ input, score, extra, length: session.length });
    }
  }
  for (const group of groups) for (const option of group.options) for (const id of option) {
    if (!map.has(id) || !rawIds.includes(id)) missing.add(id);
  }
  row.missing = [...missing];
  row.unused = exhaustive ? available.filter(id => !used.has(id)) : [];
  row.duplicate = duplicate.size;
  row.totals = [...bounds].sort((a, b) => a - b);
  const expected = status === 'selectable' && !paper.historical_only && !paper.resources_only && row.accepted > 0;
  row.choiceMismatch = exhaustive && (row.interactive !== expected || row.assignable !== expected ||
    sitting.groups.some(({ options, available }, i) => options.some((_, j) => available.has(j) !== (expected && legal[i].has(j)))));
  row.restrictedOptions = sitting.groups.map(g => g.options.map((_,j) => j).filter(j => !g.available.has(j)));
  row.disposition = status === 'partial' ? 'partial' : row.blocked && !row.invalid ? 'restricted stimulus'
    : !row.accepted && !groups.length ? 'official paper only'
    : row.invalid || !row.accepted || missing.size || row.unused.length || row.duplicate ? 'review' : 'reconciled';
  return row;
}

for (const subject of await getSubjects()) {
  const sid = subject.subject_id;
  const bundle = scopeBundle(await getBundle(sid), { preferences: { moduleRoutes: { [sid]: { showAll: true } } } });
  const results = [];
  for (const paper of bundle.papers.filter(p => !p.is_sample)) {
    const row = check(paper, bundle.questionsById);
    if (row.choiceMismatch) { console.error('Option mismatch', row.pid); process.exitCode = 1; }
    const k = row.disposition || row.status;
    counts.set(k, (counts.get(k) || 0) + 1);
    results.push(row);
  }
  const path = out + '/' + sid + '.json';
  writeFileSync(path + '.tmp', JSON.stringify({ stamp, sid, results }));
  renameSync(path + '.tmp', path);
  invalidateContent();
}
console.log(Object.fromEntries(counts));

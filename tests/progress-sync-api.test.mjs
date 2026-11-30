import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as api from '../js/data/api.js';
import { localAdapter } from '../js/data/adapters/local-adapter.js?v=exported-tests-2';

const copy = x => x == null ? x : structuredClone(x);
const storage = () => { const m = new Map(); return { getItem: k => m.get(k) ?? null, setItem: (k,v) => m.set(k,String(v)), removeItem: k => m.delete(k), key: i => [...m.keys()][i], get length() { return m.size; } }; };

test('account progress queues, rebases remote changes, retries failures and isolates accounts', async () => {
  globalThis.localStorage = storage(); globalThis.sessionStorage = storage();
  let owner = 'one', rows = new Map(), fail = false, gate = null;
  const old = { currentUser: localAdapter.currentUser, loadProgress: localAdapter.loadProgress, updateProgress: localAdapter.updateProgress, saveProgress: localAdapter.saveProgress };
  localAdapter.currentUser = async () => ({ user_id: owner });
  localAdapter.loadProgress = async id => copy(rows.get(id) ?? null);
  localAdapter.updateProgress = async (id, fn) => {
    if (gate) { const wait = gate; gate = null; await wait; }
    if (fail) { fail = false; throw Error('offline'); }
    const next = fn(copy(rows.get(id) ?? null)); rows.set(id, copy(next)); return copy(next);
  };
  try {
    await api.init();
    // A first save inserts an initially absent row.
    await api.setPreference('first', true);
    assert.equal(rows.get(owner).preferences.first, true);
    // Independent remote edit.
    const remote = copy(api.getProgress());
    remote.question_attempts.push({ attempt_id:'remote', question_id:'q', timestamp:'t', marks_awarded:1, max_marks:2 });
    rows.set(owner, remote);
    await api.setPreference('theme', 'dark');
    assert.equal(api.getProgress().question_attempts.length, 1);
    rows.get(owner).question_attempts = [];
    await api.setPreference('timer', true);
    assert.deepEqual(rows.get(owner).question_attempts, [], 'a later unrelated save must not resurrect a remote deletion');
    fail = true;
    await assert.rejects(api.setPreference('offline', 1), /offline/);
    await api.setPreference('retry', 2);
    assert.equal(rows.get(owner).preferences.offline, 1);
    fail = true;
    await assert.rejects(api.setPreference('failedBeforeRestore', 1), /offline/);
    await api.importData({ question_attempts: [], learned_spec_points: [], preferences: { restored: true } });
    assert.deepEqual(rows.get(owner).preferences, { restored: true });
    let release; gate = new Promise(resolve => { release = resolve; });
    const a = api.setPreference('a', 1), b = api.setPreference('b', 2);
    release(); await Promise.all([a, b]);
    assert.equal(rows.get(owner).preferences.a, 1); assert.equal(rows.get(owner).preferences.b, 2);
    // UI callbacks may retain an earlier object after another save rebases arrays.
    const paper = {paper_id:'p', timestamp:'2026-11-28', marks_awarded:10, max_marks:20};
    fail = true;
    await assert.rejects(api.addPaperAttempt(paper), /offline/);
    await api.addPaperAttempt(paper);
    assert.equal(api.getProgress().paper_attempts.length, 1);
    assert.equal(rows.get(owner).paper_attempts.length, 1);
    await api.setPreference('afterPaper', true);
    await api.deletePaperAttempt(paper);
    assert.deepEqual(rows.get(owner).paper_attempts, []);
    // A legacy entry has the same stable key after a JSONB property-order change.
    rows.get(owner).paper_attempts = [{paper_id:'legacy',timestamp:'t',marks_awarded:1,max_marks:2}];
    await api.setPreference('adoptLegacy', true);
    const legacy = {max_marks:2,marks_awarded:1,timestamp:'t',paper_id:'legacy'};
    await api.deletePaperAttempt(legacy);
    assert.deepEqual(rows.get(owner).paper_attempts, []);
    // A remote question adopted by a completed save can be deliberately removed.
    rows.get(owner).question_attempts.push({ attempt_id:'adopted', question_id:'q', timestamp:'t', marks_awarded:1, max_marks:2 });
    await api.setPreference('adoptQuestion', true);
    await api.removeAttempt('adopted');
    assert.deepEqual(rows.get(owner).question_attempts, []);
    // A is pending, B is submitted, A adopts a remote paper, then C deletes
    // that paper while B remains in flight. C must preserve this intent.
    rows.get(owner).paper_attempts.push({paper_id:'queued-legacy', timestamp:'t', marks_awarded:1, max_marks:2});
    const realUpdate = localAdapter.updateProgress;
    let releaseA, releaseB, enteredA, enteredB, calls = 0;
    const gateA = new Promise(resolve => { releaseA = resolve; });
    const gateB = new Promise(resolve => { releaseB = resolve; });
    const startedA = new Promise(resolve => { enteredA = resolve; });
    const startedB = new Promise(resolve => { enteredB = resolve; });
    localAdapter.updateProgress = async (...args) => {
      calls++;
      if (calls === 1) { enteredA(); await gateA; }
      else if (calls === 2) { enteredB(); await gateB; }
      return realUpdate(...args);
    };
    const queuedA = api.setPreference('chain', 1);
    await startedA;
    const queuedB = api.setPreference('chain', 2);
    releaseA(); await queuedA; await startedB;
    assert.equal(api.getProgress().paper_attempts.length, 1);
    const queuedC = api.deletePaperAttempt({max_marks:2, marks_awarded:1, timestamp:'t', paper_id:'queued-legacy'});
    releaseB(); await Promise.all([queuedB, queuedC]);
    assert.deepEqual(rows.get(owner).paper_attempts, []);
    assert.equal(rows.get(owner).preferences.chain, 2);
    localAdapter.updateProgress = realUpdate;
    // A remote edit conflicts with a queued local edit. The successful unrelated
    // save must not advance the baseline past the unresolved conflict.
    const q = {question_id:'conflict-q', subject_id:'s', marks:5};
    const mark = await api.saveQuestionMark(q, 1, {reattempt:true});
    rows.get(owner).question_attempts.find(x => x.attempt_id === mark.attempt_id).marks_awarded = 3;
    let releaseConflict, signalConflict;
    const conflictGate = new Promise(resolve => { releaseConflict = resolve; });
    const conflictStarted = new Promise(resolve => { signalConflict = resolve; });
    const previousUpdate = localAdapter.updateProgress;
    let firstConflictRead = true;
    localAdapter.updateProgress = async (...args) => {
      if (firstConflictRead) { firstConflictRead = false; signalConflict(); await conflictGate; }
      return previousUpdate(...args);
    };
    const unrelated = api.setPreference('unrelatedBeforeConflict', true);
    await conflictStarted;
    const competing = api.changeQuestionMark(mark.attempt_id, 2);
    const competingResult = assert.rejects(competing, /another device/);
    releaseConflict(); await unrelated; await competingResult;
    await assert.rejects(api.setPreference('unrelatedAfterConflict', true), /another device/);
    assert.equal(rows.get(owner).question_attempts.find(x => x.attempt_id === mark.attempt_id).marks_awarded, 3);
    localAdapter.updateProgress = previousUpdate;
    await api.init(); // Refresh is the explicit choice to discard the unresolved local edit.
    assert.equal(api.getProgress().question_attempts.find(x => x.attempt_id === mark.attempt_id).marks_awarded, 3);
    // The exported-test CAS path also adopts unrelated remote state in its baseline.
    rows.get(owner).preferences.remote = 'yes';
    await api.saveExportedTest({ id:'export', subjectId:'s', title:'T', totalMarks:0, groups:[] });
    delete rows.get(owner).preferences.remote;
    await api.setPreference('later', true);
    assert.equal(rows.get(owner).preferences.remote, undefined);
    // A restore waits in the same queue. An edit made while it is in flight
    // must reject before touching the replacement in storage.
    let allowRestore, signalStarted;
    const started = new Promise(resolve => { signalStarted = resolve; });
    const restoreGate = new Promise(resolve => { allowRestore = resolve; });
    localAdapter.saveProgress = async function (...args) {
      signalStarted(); await restoreGate;
      return old.saveProgress.apply(this, args);
    };
    const restore = api.importData({ question_attempts: [], learned_spec_points: [], preferences: { backup: true } });
    await started;
    const staleEdit = api.setPreference('stale', true);
    allowRestore(); await restore;
    await assert.rejects(staleEdit, /account changed/i);
    assert.deepEqual(rows.get(owner).preferences, { backup: true });
    localAdapter.saveProgress = old.saveProgress;
    let releaseSwitch; gate = new Promise(resolve => { releaseSwitch = resolve; });
    const pending = api.setPreference('beforeSwitch', 1);
    await Promise.resolve(); owner = 'two'; await api.init(); releaseSwitch();
    await assert.rejects(pending, /account changed/i);
    assert.equal(api.getProgress().user_id, 'two');
    assert.equal(api.getProgress().preferences.beforeSwitch, undefined);
  } finally { Object.assign(localAdapter, old); }
});

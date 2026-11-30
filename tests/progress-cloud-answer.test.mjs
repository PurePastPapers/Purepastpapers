import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';

test('ink answer save adopts a concurrent mark and the full remote baseline', async () => {
  globalThis.window = {};
  const storage = () => { const m = new Map(); return { getItem:k => m.get(k) ?? null, setItem:(k,v) => m.set(k,String(v)), removeItem:k => m.delete(k), key:i => [...m.keys()][i], get length() { return m.size; } }; };
  globalThis.localStorage = storage(); globalThis.sessionStorage = storage();
  const { supabaseAdapter } = await import('../js/data/adapters/supabase-adapter.js');
  let remote = null;
  supabaseAdapter.currentUser = async () => ({user_id:'u'});
  supabaseAdapter.privacyAgreements = async () => [PRIVACY_POLICY_VERSION];
  supabaseAdapter.loadProgress = async () => structuredClone(remote);
  supabaseAdapter.updateProgress = async (_, fn) => { remote = fn(structuredClone(remote)); return structuredClone(remote); };
  const api = await import('../js/data/api.js');
  await api.init();
  remote = structuredClone(api.getProgress());
  remote.question_attempts.push({attempt_id:'a', question_id:'q', subject_id:'s', timestamp:'t', marks_awarded:1, max_marks:2});
  remote.preferences.other = true;
  const result = await api.saveAnswerUnmarked({question_id:'q', subject_id:'s'}, 'answer', {attemptId:'a', hasInk:true});
  assert.equal(result.waiting, false);
  assert.equal(remote.question_attempts[0].answer, 'answer');
  assert.equal(api.getProgress().preferences.other, true);
  delete remote.preferences.other;
  await api.setPreference('local', true);
  assert.equal(remote.preferences.other, undefined);
});

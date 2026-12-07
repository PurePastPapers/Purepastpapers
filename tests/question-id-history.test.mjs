import assert from 'node:assert/strict';
import { test } from 'node:test';
import { droppedIds, questionRecords, resolvableIds, resolveBase } from '../tools/question-id-history.mjs';

test('question records are read from packs and from data/questions arrays only', () => {
  assert.deepEqual(questionRecords({ papers: [{ paper_id: 'P', question_ids: ['A'] }], questions: [{ question_id: 'A' }] })
    .map(q => q.question_id), ['A']);
  assert.deepEqual(questionRecords([{ question_id: 'B' }, { paper_id: 'P' }]).map(q => q.question_id), ['B']);
  assert.deepEqual(questionRecords({ packs: [{ file: 'x.json' }] }), []);
});

test('a shipped ID is kept by its own record, retired or not, or by a legacy_ids alias', () => {
  const base = new Set(['P_Q01', 'P_Q02_P03', 'P_Q02_P04', 'P_Q03_P05', 'P_Q04']);
  const current = [
    { question_id: 'P_Q01' },
    { question_id: 'P_Q02' },
    { question_id: 'P_Q02_P03', historical_only: true, include_in_custom_pool: false },
    { question_id: 'P_Q03', legacy_ids: ['P_Q03_P05'] },
  ];
  assert.deepEqual([...resolvableIds(current)].sort(), ['P_Q01', 'P_Q02', 'P_Q02_P03', 'P_Q03', 'P_Q03_P05']);
  // A whole-question rebuild that deletes split parts outright is what the check exists to catch.
  assert.deepEqual(droppedIds(base, current), ['P_Q02_P04', 'P_Q04']);
});

test('an IDs base that was set but does not exist is an error, not a skipped check', () => {
  assert.throws(() => resolveBase({ PPP_QUESTION_ID_BASE: 'no-such-revision-9f3a' }), /not a commit/);
});

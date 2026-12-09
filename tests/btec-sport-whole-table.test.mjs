import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { getBundle } from '../js/data/content-repository.js';
import { paperPracticeEntries } from '../js/engine/paper-choice.js';

const dataRoot = new URL('../data/', import.meta.url);
globalThis.fetch = async (url) => {
  assert.ok(url.href.startsWith(dataRoot.href));
  return new Response(await readFile(url));
};

// June 2018 Unit 1 Q2 asks for a two-column table. The split (a)/(b) crops stopped above
// the table, so the question is offered once as a whole 4-mark unit that includes it.
test('BTEC Sport June 2018 Q2 is one whole-table question and keeps its old part IDs for history', async () => {
  const bundle = await getBundle('BTEC_L3_SPORT');
  const paperId = 'BTEC_SPORT_2018_JUNE_U1';
  const paper = bundle.papersById.get(paperId);
  const visible = new Set(bundle.questions.map(q => q.question_id));
  const whole = bundle.questionsById.get(`${paperId}_Q02`);

  assert.ok(whole && visible.has(whole.question_id) && whole.include_in_custom_pool);
  assert.equal(whole.marks, 4);
  assert.match(whole.content.question_image_url, /Q02_W\.webp$/);
  assert.match(whole.content.mark_scheme_image_url, /Q02_W_scheme\.webp$/);

  const entries = paperPracticeEntries(paper.question_ids.map(id => bundle.questionsById.get(id)), bundle.questionsById);
  assert.deepEqual(entries.filter(entry => entry.question_number === '2').map(entry => entry.question_id), [whole.question_id]);
  assert.equal(paper.question_ids.reduce((sum, id) => sum + bundle.questionsById.get(id).marks, 0), paper.total_marks);

  for (const oldId of [`${paperId}_Q02_P03`, `${paperId}_Q02_P04`]) {
    const old = bundle.questionsById.get(oldId);
    assert.ok(old && old.historical_only && !old.include_in_custom_pool, oldId);
    assert.ok(!visible.has(oldId) && !paper.question_ids.includes(oldId), oldId);
  }
});

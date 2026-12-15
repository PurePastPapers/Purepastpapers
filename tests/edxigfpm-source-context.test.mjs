import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { linkedPartBody, questionBody } from '../js/ui/question-view.js';

const pack = JSON.parse(readFileSync(new URL('../data/packs/edxigfpm/EDX_4PM1_2021_NOVEMBER_02.json', import.meta.url)));
const part = pack.questions.find(q => q.question_id === 'EDX_4PM1_2021_NOVEMBER_02_Q09_U04');
test('the pyramid height part provides the printed length in standalone and linked views', t => {
  globalThis.document = { createElement: () => ({ innerHTML: '', content: { childNodes: [] } }) };
  t.after(() => { delete globalThis.document; });
  assert.equal(part.marks, 2);
  assert.deepEqual(part.depends_on_question_ids || [], []);
  assert.match(String(questionBody(part)), /Given that BD = 6 cm/);
  const previous = pack.questions.find(q => q.question_id === 'EDX_4PM1_2021_NOVEMBER_02_Q09_U03');
  assert.match(String(linkedPartBody(part, { parts: [previous, part] })), /Given that BD = 6 cm/);
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { isChoiceQuestion, isChoiceOnly } from '../js/ui/answer-editor.js';
const read = file => JSON.parse(readFileSync('data/packs/' + file, 'utf8'));
const index = read('index.json').packs;

for (const bank of ['gcsemaths', 'edxigmaths', 'physics']) {
  test(bank + ' only asks pupils to type a letter on printed multiple-choice items', () => {
    let written = 0, choices = 0;
    for (const row of index.filter(r => r.file.startsWith(bank + '/') && r.enabled !== false)) {
      const pack = read(row.file);
      for (const q of pack.questions.filter(q => !q.historical_only)) {
        // The two physics specifications use different lengths of Section A.
        const expected = bank === 'physics' && ['01', '02'].includes(q.component) &&
          Number(q.question_number) <= (q.qualification_code === '8PH0' ? 8 : 10);
        assert.equal(isChoiceQuestion(q), expected, q.question_id);
        assert.equal(isChoiceOnly(q), expected, q.question_id);
        if (expected) choices++;
        else written++;
      }
    }
    assert.ok(written > 100);
    if (bank === 'physics') assert.ok(choices >= 376);
  });
}

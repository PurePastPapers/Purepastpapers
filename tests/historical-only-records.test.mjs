import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { test } from 'node:test';

// Records kept only so saved tests and attempts that used an old question ID still open
// (tools/parts/restore-removed-ids.py). They must never be offered as new practice.
test('historical-only question records stay out of papers and custom tests', async () => {
  const root = new URL('../data/packs/', import.meta.url);
  let seen = 0;
  for (const entry of await readdir(root, { withFileTypes: true })) {
    const packUrls = [];
    if (entry.isDirectory()) {
      for (const file of await readdir(new URL(`${entry.name}/`, root))) {
        if (file.endsWith('.json')) packUrls.push(new URL(`${entry.name}/${file}`, root));
      }
    } else if (entry.name.endsWith('.json') && entry.name !== 'index.json') {
      packUrls.push(new URL(entry.name, root));
    }
    for (const packUrl of packUrls) {
      const pack = JSON.parse(await readFile(packUrl, 'utf8'));
      const listed = new Set((pack.papers || []).flatMap(paper => paper.question_ids || []));
      for (const question of pack.questions || []) {
        if (!question.historical_only) continue;
        seen += 1;
        assert.equal(question.include_in_custom_pool, false, question.question_id);
        assert.ok(!listed.has(question.question_id), `${question.question_id} is still listed on its paper`);
      }
    }
  }
  assert.ok(seen > 0);
});

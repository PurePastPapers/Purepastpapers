import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

test('9BI0 2023 paper 2 keeps credited photographs on hold', () => {
  const id = 'EDX_9BI0_2023_JUNE_02';
  const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
  const pack = read('packs/edxalbioa/' + id + '.json');
  const assets = read('edxalbioa-assets/' + id + '.json').assets;
  for (const [number, page] of [[3, 9], [4, 12]]) {
    const q = pack.questions.find(q => q.question_id === id + '_Q0' + number + '_U01');
    assert.ok(q);
    assert.equal(q.include_in_custom_pool, false);
    assert.ok(q.context.required_stimulus_unavailable);
    assert.equal(q.content.question_image_url, undefined);
    assert.equal(assets['Q0' + number + '_full.webp'], undefined);
    assert.ok(assets['Q0' + number + '_scheme.webp']);
    assert.ok(q.context.official_resources.some(r => r.url.endsWith('#page=' + page)));
  }
});

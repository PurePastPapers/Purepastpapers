import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';

const root = new URL('../data/', import.meta.url);
test('all OCR GCSE PE questions have intact inline schemes and official sources', () => {
  const files = readdirSync(new URL('packs/jpe/', root)).filter(x => x.endsWith('.json'));
  assert.equal(files.length, 18);
  let count = 0;
  for (const file of files) {
    const pack = JSON.parse(readFileSync(new URL(`packs/jpe/${file}`, root)));
    const catalogue = JSON.parse(readFileSync(new URL(`jpescheme-assets/${file}`, root)));
    for (const q of pack.questions) {
      assert.ok(q.provenance.scheme_source_url, q.question_id);
      if (q.content.mark_scheme_html) { count++; continue; }
      const url = q.content.mark_scheme_image_url;
      assert.ok(url?.startsWith(`assets/jpescheme/${pack.papers[0].paper_id}/`), q.question_id);
      const item = catalogue.assets[url.split('/').at(-1)];
      assert.ok(item && item.width > 0 && item.height > 0, q.question_id);
      const bytes = Buffer.from(item.base64, 'base64');
      assert.equal(bytes.subarray(0, 4).toString(), 'RIFF');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(createHash('sha256').update(bytes).digest('hex'), item.sha256, q.question_id);
      count++;
    }
  }
  assert.equal(count, 414);
});

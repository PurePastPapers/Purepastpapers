import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

for (const code of ['2F', '2H', '3F', '3H', '4F', '4H']) {
  test(`${code}: every question has its sourced scheme image`, () => {
    const paper = `EDX_1SP1_SAMPLE_1_${code}`;
    const pack = JSON.parse(readFileSync(new URL(`../../data/packs/spanish/${paper}.json`, import.meta.url)));
    const catalogue = JSON.parse(readFileSync(new URL(`../../data/gcsespanish-assets/${paper}.json`, import.meta.url)));
    for (const q of pack.questions) {
      assert.match(q.content.mark_scheme_image_url, new RegExp(`^assets/gcsespanish/${paper}/Q\\d+_scheme\\.webp$`));
      const item = catalogue.assets[q.content.mark_scheme_image_url.split('/').at(-1)];
      assert.ok(item && item.width > 0 && item.height > 0, q.question_id);
      const bytes = Buffer.from(item.base64, 'base64');
      assert.equal(bytes.subarray(0, 4).toString(), 'RIFF');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(createHash('sha256').update(bytes).digest('hex'), item.sha256);
      assert.ok(q.provenance.inline_scheme_pdf_pages?.length > 0);
      assert.ok(q.provenance.scheme_source_url.startsWith('https://qualifications.pearson.com/'));
    }
  });
}

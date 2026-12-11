import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const reviews = read('tools/boards/edexcel/alevel_scheme_region_reviews.json');
const verifiedPages = {
  EDX_9BI0_2019_JUNE_01: { 4: [10, 11, 12, 13], 5: [14, 15], 6: [16, 17, 18], 7: [19, 20, 21] },
  EDX_9BI0_2023_JUNE_01: { 5: [12, 13, 14], 6: [15, 16, 17, 18] },
};

for (const [paper, questions] of Object.entries(verifiedPages)) {
  test(`${paper} publishes the reviewed mark-scheme boundaries and asset hashes`, () => {
    const pack = read(`data/packs/edxalbioa/${paper}.json`);
    const { assets } = read(`data/edxalbioa-assets/${paper}.json`);
    for (const [number, pages] of Object.entries(questions)) {
      const unit = pack.questions.find(question => question.question_number === number);
      assert.equal(unit.scheme_scope, 'full_question');
      assert.deepEqual(unit.provenance.scheme_regions, reviews[paper].questions[number]);
      assert.deepEqual(unit.provenance.scheme_regions.map(region => region.page), pages);
      const filename = unit.content.mark_scheme_image_url.split('/').at(-1);
      const asset = assets[filename];
      const bytes = Buffer.from(asset.base64, 'base64');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
    }
  });
}

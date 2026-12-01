import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
for (const slug of ['drama', 'gcsedrama']) {
  test(`${slug} question images resolve and source links are distinct`, () => {
    for (const file of readdirSync(`data/packs/${slug}`).filter(name => name.endsWith('.json'))) {
      const pack = JSON.parse(readFileSync(`data/packs/${slug}/${file}`));
      const catalogue = JSON.parse(readFileSync(`data/${slug}-assets/${pack.papers[0].paper_id}.json`));
      for (const q of pack.questions) {
        const url = q.content?.question_image_url;
        assert.ok(url, q.question_id);
        const asset = catalogue.assets[url.split('/').at(-1)];
        assert.ok(asset, url);
        assert.equal(createHash('sha256').update(Buffer.from(asset.base64, 'base64')).digest('hex'), asset.sha256, url);
        const resources = q.context?.official_resources || [];
        const keys = resources.map(r => `${r.kind}|${r.url}`);
        assert.equal(keys.length, new Set(keys).size, q.question_id);
      }
    }
  });
}

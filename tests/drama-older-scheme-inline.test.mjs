import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';

test('older Drama scheme pages are labelled and resolve to verified catalogue bytes', () => {
  let count = 0;
  for (const subject of ['drama', 'gcsedrama']) {
    for (const name of readdirSync(`data/packs/${subject}`).filter(f => f.endsWith('.json'))) {
      const pack = JSON.parse(readFileSync(`data/packs/${subject}/${name}`));
      if (pack.papers[0].year === 2025 && pack.papers[0].series === 'June') continue;
      const pid = pack.papers[0].paper_id + '_SCHEMES';
      const bundle = JSON.parse(readFileSync(`data/${subject}-assets/${pid}.json`));
      const seen = new Set();
      for (const q of pack.questions) {
        const markup = q.content.mark_scheme_html;
        assert.match(markup, /Some pages are shared with neighbouring options/, q.question_id);
        assert.ok(q.provenance.inline_scheme_pages.length, q.question_id);
        for (const page of q.provenance.inline_scheme_pages) {
          const asset = `page_${String(page).padStart(2, '0')}.webp`;
          assert.ok(markup.includes(`assets/${subject}/${pid}/${asset}`), q.question_id);
          assert.ok(bundle.assets[asset], `${q.question_id} ${asset}`);
          if (!seen.has(asset)) {
            const item = bundle.assets[asset];
            assert.ok(item.width > 800 && item.height > 1000, asset);
            assert.equal(createHash('sha256').update(Buffer.from(item.base64, 'base64')).digest('hex'), item.sha256, asset);
            seen.add(asset);
          }
        }
        count++;
      }
    }
  }
  assert.ok(count >= 190);
});

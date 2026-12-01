import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
const json = p => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
test('all J587 units have an inline prompt and valid linked crop', () => {
  const files = readdirSync(new URL('../data/packs/jpe/', import.meta.url)).filter(f => f.endsWith('.json'));
  assert.equal(files.length, 18);
  let units = 0, marks = 0;
  for (const file of files) {
    const pack = json(`data/packs/jpe/${file}`), paper = pack.papers[0];
    const catalog = json(`data/jpe-assets/${paper.paper_id}.json`);
    assert.equal(pack.questions.length, 23);
    assert.equal(pack.questions.reduce((n, q) => n + q.marks, 0), 60);
    for (const q of pack.questions) {
      units++; marks += q.marks;
      const content = q.content || {};
      assert(content.question_html || content.question_image_url, q.question_id);
      if (content.question_image_url) {
        const asset = catalog.assets[content.question_image_url.split('/').at(-1)];
        assert(asset, q.question_id);
        assert.equal(createHash('sha256').update(Buffer.from(asset.base64, 'base64')).digest('hex'), asset.sha256, q.question_id);
      } else {
        assert.match(content.question_html, /<p>/, q.question_id);
        assert(q.context?.official_resources?.some(r => r.kind === 'question_pdf'), q.question_id);
      }
      assert(q.provenance.scheme_source_url, q.question_id);
    }
  }
  assert.equal(units, 414); assert.equal(marks, 1080);
});

test('inline J587 scheme crops match their catalogues and linked source pages', () => {
  const files = readdirSync(new URL('../data/packs/jpe/', import.meta.url)).filter(f => f.endsWith('.json'));
  let count = 0;
  for (const file of files) {
    const pack = json(`data/packs/jpe/${file}`);
    const catalog = json(`data/jpescheme-assets/${pack.papers[0].paper_id}.json`);
    for (const question of pack.questions) {
      const url = question.content.mark_scheme_image_url;
      if (!url?.startsWith('assets/jpescheme/')) continue;
      const asset = catalog.assets[url.split('/').at(-1)];
      assert.ok(asset, question.question_id);
      assert.equal(createHash('sha256').update(Buffer.from(asset.base64, 'base64')).digest('hex'), asset.sha256);
      assert.equal(Number(question.provenance.scheme_source_url.split('#page=')[1]), question.provenance.inline_scheme_source_page ?? question.provenance.inline_scheme_source_pages?.[0]);
      count++;
    }
  }
  assert.ok(count >= 200);
});

test('page-spanning PE scheme keeps all continuation pages available', () => {
  const pack = json('data/packs/jpe/OCR_J587_2025_JUNE_P1.json');
  const question = pack.questions.find(q => q.question_number === '23');
  assert.deepEqual(question.provenance.inline_scheme_source_pages, [19, 20, 21]);
  assert.deepEqual(question.context.mark_scheme_resources.map(r => Number(r.url.split('#page=')[1])), [20, 21]);
});

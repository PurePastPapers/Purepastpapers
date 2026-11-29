import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = p => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const spec = read('data/specs/OCR_GCSE_PE_J587.json');
const validPoints = new Set(spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => p.id))));
for (const component of ['P1', 'P2']) {
  test(`Autumn 2020 J587 ${component} preserves numbered questions and OCR sources`, () => {
    const id = `OCR_J587_2020_AUTUMN_${component}`;
    const pack = read(`data/packs/jpe/${id}.json`);
    const [paper] = pack.papers;
    assert.equal(pack.questions.length, 23);
    assert.equal(pack.questions.reduce((sum, q) => sum + q.marks, 0), 60);
    assert.deepEqual(paper.question_ids, pack.questions.map(q => q.question_id));
    for (const [i, q] of pack.questions.entries()) {
      assert.equal(q.question_number, String(i + 1));
      assert.equal(q.marks, q.provenance.printed_tariffs.reduce((a, b) => a + b, 0));
      assert(q.primary_spec_points.length && q.primary_spec_points.every(p => validPoints.has(p)));
      const source = new URL(q.context.official_resources[0].url);
      const scheme = new URL(q.provenance.scheme_source_url);
      assert(['cdn.savemyexams.com', 'revisionworld.com'].includes(source.hostname));
      assert(['cdn.savemyexams.com', 'revisionworld.com'].includes(scheme.hostname));
      assert.match(source.hash, /^#page=\d+$/);
      assert.match(scheme.hash, /^#page=\d+$/);
      assert.match(q.provenance.question_source_sha256, /^[a-f0-9]{64}$/);
      assert.match(q.provenance.scheme_source_sha256, /^[a-f0-9]{64}$/);
    }
  });
}

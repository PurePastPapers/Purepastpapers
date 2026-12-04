// Review only. Run from the draft checkout using Node 24.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

import { loadOfficialImages, officialRoutes, resolvePackQuestion } from '../../../supabase/functions/ai-marking/official.ts';

const reviewRoot = new URL('../../../data/imports/aqa-stem-first-pilot/', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, reviewRoot), 'utf8'));
const candidates = [
  { code: '8461', slug: 'aqagcsebio', paper: 'AQA_8461_2025_JUNE_1F', count: 8, subject: 'AQA_GCSE_BIOL_8461' },
  { code: '8525', slug: 'aqagcsecs', paper: 'AQA_8525_2025_JUNE_1B', count: 6, subject: 'AQA_GCSE_CS_8525' },
];
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const rows = [];

for (const { code, slug, paper, count, subject } of candidates) {
  assert(!officialRoutes.includes(JSON.stringify([subject, 'GCSE', code])), `${code} unexpectedly has an active server route`);
  const { questions } = read(`${code}/data/packs/${slug}/${paper}.json`);
  const bundle = read(`${code}/data/${slug}-assets/${paper}.json`);
  assert.equal(questions.length, count);
  for (const unit of questions) {
    const resolved = resolvePackQuestion(unit, questions, slug, false);
    assert(resolved, unit.question_id);
    assert.equal(resolved.maxMarks, unit.marks);
    const provenance = unit.provenance;
    assert.equal(new URL(provenance.question_source_url).hash, `#page=${provenance.source_regions[0].page}`);
    assert.equal(new URL(provenance.scheme_source_url).hash, `#page=${provenance.scheme_regions[0].page}`);
    const pin = reference => {
      const { base64, sha256: expected } = bundle.assets[reference.name];
      assert.equal(sha256(Buffer.from(base64, 'base64')), expected, `${unit.question_id}: ${reference.name}`);
      return { ...reference, sha256: expected };
    };
    const references = resolved.references.map(pin);
    const approvedLocalBundleUrl = `https://purepastpapers.com/data/${slug}-assets/${paper}.json`;
    const localOnly = async input => {
      assert.equal(String(input), approvedLocalBundleUrl);
      return new Response(JSON.stringify(bundle), { headers: { 'content-type': 'application/json' } });
    };
    const evidence = { ...resolved, references };
    const images = await loadOfficialImages(evidence, localOnly);
    assert.equal(images?.length, references.length, 'Pinned offline evidence should be accepted');
    const stale = { ...evidence, references: [{ ...references[0], sha256: '0'.repeat(64) }, ...references.slice(1)] };
    assert.equal(await loadOfficialImages(stale, localOnly), null, 'An incorrect pin must reject the bundle');
    rows.push({
      question_id: unit.question_id, part_id: resolved.partId, paper_id: paper, marks: resolved.maxMarks,
      question_source_url: provenance.question_source_url, scheme_source_url: provenance.scheme_source_url,
      revision: resolved.revision, references,
    });
  }
}

const snapshot = { status: 'review_only_calibration_pending', routes_enabled: 0, units: rows };
if (process.argv.includes('--check')) {
  assert.deepEqual(read('marking-evidence-review.json'), snapshot);
  console.log(`${rows.length} exact marking candidates passed offline digest and stale-pin rejection checks. Live routes remain absent.`);
} else {
  console.log(JSON.stringify(snapshot, null, 2));
}

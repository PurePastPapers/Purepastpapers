import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';

test('older Drama parts link to named source-specific marking guidance', () => {
  let parts = 0;
  for (const dir of ['drama', 'gcsedrama']) for (const name of readdirSync(`data/packs/${dir}`).filter(f => f.endsWith('.json'))) {
    const pack = JSON.parse(readFileSync(`data/packs/${dir}/${name}`));
    const paper = pack.papers[0];
    if ((paper.year === 2025 && paper.series === 'June')) continue;
    for (const q of pack.questions) {
      const links = q.context.mark_scheme_resources;
      assert.ok(links?.length, q.question_id);
      for (const link of links) {
        assert.match(link.label, /PDF page \d+/, q.question_id);
        assert.match(link.url, /^https:\/\/[^#]+#page=\d+$/, q.question_id);
      }
      assert.match(q.provenance.scheme_source_sha256, /^[a-f0-9]{64}$/, q.question_id);
      if (dir === 'gcsedrama' && q.question_number.includes('–')) {
        const count = q.question_number.includes('(a)') ? 4 : Number(q.question_number.at(-1));
        assert.ok(links.length >= count, q.question_id);
      }
      parts++;
    }
  }
  assert.ok(parts >= 190);
});

test('Drama sample and exemplar links open at the matching item', () => {
  const sample = JSON.parse(readFileSync('data/packs/gcsedrama/EDUQAS_C690QS_SAM_C3.json'));
  assert.match(sample.questions.at(-1).provenance.scheme_source_url, /#page=64$/);
  const exemplar = JSON.parse(readFileSync('data/packs/drama/EDUQAS_A690QS_2027_AEMS_C3.json'));
  assert.match(exemplar.questions.find(q => q.question_number === '8').provenance.scheme_source_url, /#page=78$/);
});

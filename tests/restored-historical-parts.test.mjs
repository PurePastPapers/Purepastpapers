import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { getBundle } from '../js/data/content-repository.js';
import { createTestSnapshot, resolveTestSnapshot } from '../js/engine/test-snapshot.js';

const dataRoot = new URL('../data/', import.meta.url);
globalThis.fetch = async (url) => {
  assert.ok(url.href.startsWith(dataRoot.href));
  return new Response(await readFile(url));
};
const catalogues = new Map();
const catalogue = async (slug, paper) => {
  const key = `${slug}/${paper}`;
  if (!catalogues.has(key)) catalogues.set(key, JSON.parse(await readFile(new URL(`${slug}-assets/${paper}.json`, dataRoot), 'utf8')).assets);
  return catalogues.get(key);
};

// 8ba76589 (#312) and d09ef75b deleted 134 IDs that were live on main on 6 December 2026 (BTEC
// split parts for about seven hours, WJEC whole questions for about eight minutes). They are back
// as historical records so saved tests and attempts that used them still resolve.
const restored = {
  BTEC_L3_APPSCI: { count: 87, examples: ['BTEC_APPSCI_2018_JUNE_U5B_Q02_P06'] },
  BTEC_L3_SPORT: { count: 45, examples: [] },
  WJEC_L3_CRIM: { count: 2, examples: ['WJEC_CRIM_2017_SUMMER_U4_Q02', 'WJEC_CRIM_2017_SUMMER_U4_Q03'] },
};

for (const [subjectId, { count, examples }] of Object.entries(restored)) {
  test(`${subjectId}: retired parts stay out of Practice and papers, keep their crops and resolve in saved tests`, async () => {
    const bundle = await getBundle(subjectId);
    const visible = new Set(bundle.questions.map(q => q.question_id));
    const listed = new Set([...bundle.papersById.values()].flatMap(paper => paper.question_ids));
    const historical = [...bundle.questionsById.values()].filter(q => q.historical_only);
    assert.ok(historical.length >= count, `${historical.length} historical records`);
    for (const id of examples) assert.ok(bundle.questionsById.get(id)?.historical_only, id);

    for (const question of historical) {
      const id = question.question_id;
      assert.equal(question.include_in_custom_pool, false, id);
      assert.ok(!visible.has(id) && !listed.has(id), id);
      for (const url of new Set(JSON.stringify(question).match(/assets\/[a-z]+\/[A-Z0-9_]+\/[A-Za-z0-9_-]+\.webp/g) || [])) {
        const [, slug, paper, name] = url.split('/');
        assert.ok((await catalogue(slug, paper))[name], `${id}: ${url}`);
      }
      const snapshot = createTestSnapshot({ bundle, ids: [id], title: 'saved before the rebuild' });
      assert.equal(resolveTestSnapshot(snapshot, bundle).get(id)?.question, question, id);
    }
  });
}

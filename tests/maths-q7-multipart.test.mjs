import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';
import { collapseLinked, linkGroups, runnerItems } from '../js/engine/linked-parts.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';

const paperId = 'EDX_9MA0_2021_NOVEMBER_02';
const base = paperId + '_Q07_U0';
const ids = [2, 3, 4].map(suffix => base + suffix);
const retiredId = base + '1';
const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url), 'utf8'));
const pack = read('packs/maths/' + paperId + '.json');
const assets = read('maths-assets/' + paperId + '.json').assets;
const [paper] = pack.papers;
const subject = { subject_id: paper.subject_id };
const byId = new Map(pack.questions.map(q => [q.question_id, q]));
const papersById = new Map([[paperId, paper]]);
const checksums = async urls => new Map(urls.map(url => [url, assets[url.split('/').at(-1)]?.sha256]));

test('November 2021 Maths Paper 2 Q7 uses three separate source-backed scoring units', () => {
  const questionsById = new Map(byId);
  linkGroups(questionsById, papersById);
  const questions = pack.questions.filter(q => !q.historical_only).map(q => questionsById.get(q.question_id));
  const group = collapseLinked(questions, questionsById).find(q => q.question_id === 'LINKED_' + ids[0]);
  assert.deepEqual(group.part_ids, ids);
  assert.deepEqual(group.parts.map(q => q.part_label), ['(a)', '(b)', '(c)']);
  assert.deepEqual(group.parts.map(q => q.marks), [4, 1, 4]);
  assert.deepEqual(group.parts.map(q => q.depends_on_question_ids || []), [[], [ids[0]], [ids[0], ids[1]]]);
  assert.deepEqual(group.parts.map(q => q.scheme_scope), ['part', 'part', 'part']);
  assert.deepEqual(group.parts.map(aiMarkingEvidenceGap), [null, null, null]);
  assert.equal(new Set(group.parts.map(q => q.context.stem_image_url)).size, 1);
  assert.equal(new Set(group.parts.map(q => q.content.mark_scheme_image_url)).size, 3);
  assert.equal(group.marks, 9);
  assert.equal(runnerItems(group.parts).length, 1);
  const snapshot = createTestSnapshot({ bundle: { subject, questionsById, papersById }, ids: [ids[2]], title: 'Live multipart' });
  assert.deepEqual(snapshot.groups[0].parts.map(p => [p.id, p.maxMarks]), [[ids[0], 4], [ids[1], 1], [ids[2], 4]]);
  assert.equal(snapshot.totalMarks, 9);
});

test('a frozen Q7 span retains its original identity, crops and nine-mark cap', async () => {
  assert.ok(!paper.question_ids.includes(retiredId));
  const archived = byId.get(retiredId);
  assert.equal(archived.historical_only, true);
  assert.equal(archived.include_in_custom_pool, false);
  const original = { ...archived, include_in_custom_pool: true };
  delete original.historical_only;
  const originalBundle = { subject, questionsById: new Map([[retiredId, original]]), papersById };
  const frozen = createTestSnapshot({ bundle: originalBundle, ids: [retiredId], title: 'Original Q7' });
  const pinned = await pinTestCrops(frozen, resolveTestSnapshot(frozen, originalBundle), { checksums });
  const resolved = resolveTestSnapshot(pinned, { subject, questionsById: byId, papersById });
  assert.equal(resolved.get(retiredId).compatibleRevision, undefined);
  const state = (await verifyTestCrops(pinned, resolved, { checksums })).get(retiredId);
  assert.equal(state.promptRevised, false);
  assert.equal(state.schemeRevised, false);
  assert.equal(scoreTestSnapshot(pinned, { mode: 'parts', marks: { [retiredId]: 9 } }, resolved).awarded, 9);
  assert.throws(() => scoreTestSnapshot(pinned, { mode: 'parts', marks: { [retiredId]: 10 } }, resolved), /Invalid mark/);
  for (const name of ['Q07_full.webp', 'Q07_scheme.webp']) {
    const image = assets[name];
    assert.equal(createHash('sha256').update(Buffer.from(image.base64, 'base64')).digest('hex'), image.sha256);
  }
});

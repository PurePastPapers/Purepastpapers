import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { sourceAuditSnapshotRevisions as sourceRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { resolveTestSnapshot, verifyTestCrops, scoreTestSnapshot } from '../js/engine/test-snapshot.js';
import { linkGroups } from '../js/engine/linked-parts.js';

test('reviewed snapshot keys cannot mask older approvals', () => {
  for (const name of ['source-audit-snapshot-revisions', 'test-snapshot-revisions']) {
    const source = readFileSync(new URL('../js/engine/' + name + '.js', import.meta.url), 'utf8');
    const seen = new Set();
    for (const [, id] of source.matchAll(/^  ['"]?([A-Z0-9_-]+)['"]?:\s*[[{]/gm)) {
      assert.ok(!seen.has(id), 'Duplicate revision key ' + id);
      seen.add(id);
    }
    assert.ok(seen.size > 1);
  }
});

test('Biology 8461 June 2023 1F Q02.6 reopens both saved versions with exactly one mark', async () => {
  const paperId = 'AQA_8461_2023_JUNE_1F';
  const id = paperId + '_Q02_6';
  const read = folder => JSON.parse(readFileSync(new URL('../data/' + folder + '/' + paperId + '.json', import.meta.url)));
  const { papers, questions } = read('packs/aqagcsebio');
  const papersById = new Map(papers.map(p => [p.paper_id, p]));
  const questionsById = new Map(questions.map(q => [q.question_id, q]));
  linkGroups(questionsById, papersById);
  const { assets } = read('aqagcsebio-assets');
  const checksums = async paths => new Map(paths.map(path => [path, assets[path.split('/').at(-1)].sha256]));
  // Actual snapshots from the parents of 9bf1c1ff and 88cd4386. Their schemes and cropped bytes agree.
  const part = { id, paperId, maxMarks: 1,
    promptCrops: '3c45fe6bfd4b292e653d1b8870531fe5969222fee33d7e47deff71a61e8bc603',
    schemeCrops: 'f940583f91b30c07eeb85f2126424b1529b2dc6b9b62efa6d8df6358b25717f7' };
  const reopen = async changes => {
    const saved = { version: 1, cropVersion: 2, subjectId: papers[0].subject_id, totalMarks: 1,
      groups: [{ parts: [{ ...part, ...changes }] }], choices: [] };
    const resolved = resolveTestSnapshot(saved, { questionsById, papersById }, { sourceRevisions });
    return { saved, verified: await verifyTestCrops(saved, resolved, { checksums }) };
  };
  for (const fingerprint of ['b147f4e7941197b4ede7e305d6787fd37923e33e26cd97a0ed40755ed927dfd4',
    '74e7981b27377733167b3c0c5ae82711563b75ca3bb7ce1d9df9560e0c3aae51']) {
    const { verified, saved } = await reopen({ fingerprint });
    assert.equal(verified.get(id)?.promptRevised, false);
    assert.equal(verified.get(id).schemeRevised, false);
    assert.equal(scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: 1 } }, verified).awarded, 1);
    assert.throws(() => scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: 2 } }, verified), /Invalid mark/);
    assert.equal((await reopen({ fingerprint, promptCrops: 'unreviewed' })).verified.get(id).promptRevised, true);
    assert.equal((await reopen({ fingerprint, maxMarks: 2 })).verified.size, 0);
  }
  assert.equal((await reopen({ fingerprint: 'unreviewed' })).verified.size, 0);
});

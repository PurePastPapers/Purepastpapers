import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { sourceAuditSnapshotRevisions as sourceRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, verifyTestCrops, scoreTestSnapshot } from '../js/engine/test-snapshot.js';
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

async function assertUsableSavedParts({ folder, paperId, references, slug = folder }) {
  const load = dir => JSON.parse(readFileSync(new URL(`../data/${dir}/${paperId}.json`, import.meta.url)));
  const { papers, questions } = load('packs/' + folder);
  const papersById = new Map(papers.map(p => [p.paper_id, p]));
  const questionsById = new Map(questions.map(q => [q.question_id, q]));
  linkGroups(questionsById, papersById);
  const { assets } = load(slug + '-assets');
  const checksums = async paths => new Map(paths.map(path => [path, assets[path.split('/').pop()].sha256]));
  let checked = 0;
  for (const part of await references(questions, papers, checksums)) {
    const { id, maxMarks } = part;
    const saved = { version: 1, cropVersion: 2, subjectId: papers[0].subject_id, totalMarks: maxMarks,
      groups: [{ parts: [{ ...part, paperId }] }], choices: [] };
    const resolved = resolveTestSnapshot(saved, { papersById, questionsById }, { sourceRevisions });
    const verified = await verifyTestCrops(saved, resolved, { checksums });
    assert.equal(verified.get(id)?.promptRevised, false, id);
    assert.equal(verified.get(id).schemeRevised, false, id);
    assert.equal(scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: maxMarks } }, verified).awarded, maxMarks);
    assert.throws(() => scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: maxMarks + 1 } }, verified));
    const changed = { ...saved, groups: [{ parts: [{ ...part, paperId, schemeCrops: 'unknown' }] }] };
    assert.equal((await verifyTestCrops(changed, resolved, { checksums })).get(id).schemeRevised, true);
    checked++;
  }
  return checked;
}

test('Physics June 2017 Q8(b)(ii) reopens the first crop after two separate source fixes', async () => {
  await assertUsableSavedParts({
    folder: 'physics', paperId: 'EDX_9PH0_2017_JUNE_03',
    references: () => [{
      id: 'EDX_9PH0_2017_JUNE_03_Q08_U03', maxMarks: 4,
      fingerprint: '669951adee0e95767e8d19e45b11d98ada152d91202a8abbe33c203dc8452fd4',
      promptCrops: '4bcebc3ec13b37369a4931fa34704d806b4bf06bae799c843b376aa9c9dd4616',
      schemeCrops: '3d77bb4e87af11b35393ab1ab065005888c4610461914612ff6fdaadd0be407e',
    }],
  });
});

test('Spanish 1SP1 reopens every specimen from before inline schemes and before theme tagging', async () => {
  let checked = 0;
  for (const component of ['2F', '2H', '3F', '3H', '4F', '4H']) {
    const paperId = 'EDX_1SP1_SAMPLE_1_' + component;
    checked += await assertUsableSavedParts({
      folder: 'spanish', slug: 'gcsespanish', paperId,
      references: async (questions, papers, checksums) => {
        const saved = [];
        for (const withScheme of [false, true]) {
          const previous = structuredClone(questions);
          for (const q of previous) {
            delete q.provenance.theme_basis;
            if (!withScheme) {
              delete q.provenance.inline_scheme_pdf_pages;
              q.content.mark_scheme_image_url = null;
            }
          }
          const bundle = { subject: { subject_id: papers[0].subject_id },
            papersById: new Map([[paperId, papers[0]]]), questionsById: new Map(previous.map(q => [q.question_id, q])) };
          const ids = [...bundle.questionsById.keys()];
          const snapshot = createTestSnapshot({ bundle, ids, title: 'Saved Spanish' });
          const pinned = await pinTestCrops(snapshot, resolveTestSnapshot(snapshot, bundle), { checksums });
          saved.push(...pinned.groups.flatMap(group => group.parts));
        }
        return saved;
      },
    });
  }
  // All 52 parts, including the ten whose metadata did not change.
  assert.equal(checked, 104);
});

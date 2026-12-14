import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { sourceAuditSnapshotRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';

// Synthetic crop-version 2 pins generated from main before the catalogue compaction.
// A prompt signature includes its required source images.
const cases = [
  {
    bank: 'aqahist', paper: 'AQA_7042_SAMPLE_2_2E',
    id: 'AQA_7042_SAMPLE_2_2E_Q01_U01', maxMarks: 30,
    exportId: 'pdf_e9d7a9067fbc431cb166355e6a1ebc17',
    fingerprint: '38e25d544ff8e929698924af67190c212fecab607fc5a4d8abd0b7312ec94c58',
    promptCrops: '55707c81313900f5c4bc8bf337014d8062b375c0c6c6cf5a0e6bdc3841a0c104',
    schemeCrops: '507685ecb2f0be717ee6b6f374150d63763fa18a19669b5c61e93e5704cc95a4',
    compactedPromptCrops: '7f47c2e6894728a2c19e8e8233dde8dbcb753a5763670ec588a6f775d8d7ce49',
    compactedSchemeCrops: 'f5bf86eb55c3caf0618d4fccee06e571e3680d49ef43dc11cd94fc8dfe407a67',
    aiEvidenceGap: 'source review, provenance or tariff incomplete',
  },
  {
    bank: 'ocrsociology', paper: 'OCR_H580_2025_JUNE_01',
    id: 'OCR_H580_2025_JUNE_01_Q02', maxMarks: 12,
    exportId: 'pdf_3e048bde2a040b7d569c301133d1b1ee',
    fingerprint: '245065d8dd2b42e190e0cb1a9e8d339acdab090a4545f86e383c97d740b904ef',
    promptCrops: '803d62e182ef93f2980e3dd7b77975d0a86643936f60d1b8b5dc3d4f77424520',
    schemeCrops: 'f90822130403a48610e6f6320b0be31c05deeb15c3eefcd14ef24e9530656d9e',
    compactedPromptCrops: '230ce9246398d050a900409b36d76b822e288d91ab4fe78dfeb6615e433bbad8',
    compactedSchemeCrops: '74b9a9cf78cffd6ddb46886caef64ae0159ff2e0213d2b2350b72ea885cbbe9e',
    aiEvidenceGap: null,
  },
  {
    bank: 'aqaalphil', paper: 'AQA_7172_2022_JUNE_01',
    id: 'AQA_7172_2022_JUNE_01_Q01', maxMarks: 3,
    exportId: 'pdf_c7d4b67b6343e3d7f48835a4146ca00b',
    fingerprint: '065a7181db978a5ee06f667882345e205f3fc6539616deb6d1e9c999ac1792c8',
    promptCrops: '41ec39ae32bb0aa1493f3641e5c11f7563af172fbc20f4b2761e80987ef12465',
    schemeCrops: 'ee07d25ce37c4e030b56d531b35166f785a8593d199e3a503aaa823b5419422e',
    compactedPromptCrops: '41ec39ae32bb0aa1493f3641e5c11f7563af172fbc20f4b2761e80987ef12465',
    compactedSchemeCrops: '4e8dc030afe6a1fb1e9f8cdf91d7420070f34d52d32234d451681c25aab956cc',
    aiEvidenceGap: 'source review, provenance or tariff incomplete',
  },
];
const read = path => JSON.parse(readFileSync(new URL('../data/' + path + '.json', import.meta.url)));

for (const fixture of cases) {
  test(`keeps saved and new crop exports usable for ${fixture.id}`, async () => {
    const { bank, paper, id, maxMarks, exportId, fingerprint, promptCrops, schemeCrops, aiEvidenceGap } = fixture;
    const pack = read(`packs/${bank}/${paper}`);
    const subjectId = pack.papers[0].subject_id;
    const cataloguePaper = read(`papers/${subjectId}`).find(entry => entry.paper_id === paper);
    const papersById = new Map([[paper, { ...cataloguePaper, ...pack.papers[0] }]]);
    const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
    linkGroups(questionsById, papersById);
    const bundle = { subject: { subject_id: subjectId }, questionsById, papersById };
    const assets = read(`${bank}-assets/${paper}`).assets;
    const checksums = async paths => new Map(paths.map(path => {
      assert.ok(path.startsWith(`assets/${bank}/${paper}/`), path);
      const asset = assets[path.split('/').at(-1)];
      assert.ok(asset, path);
      const digest = createHash('sha256').update(Buffer.from(asset.base64, 'base64')).digest('hex');
      assert.equal(digest, asset.sha256, path);
      return [path, digest];
    }));

    const title = 'Synthetic pre-compaction export check';
    const draft = createTestSnapshot({ bundle, ids: [id], title });
    assert.equal(draft.groups.length, 1);
    const [group] = draft.groups;
    assert.equal(group.parts.length, 1);
    const [part] = group.parts;
    const oldExport = {
      ...draft, id: exportId, cropVersion: 2, totalMarks: maxMarks,
      groups: [{ ...group, parts: [{ ...part, maxMarks, fingerprint, promptCrops, schemeCrops }] }],
    };
    const resolve = snapshot => resolveTestSnapshot(snapshot, bundle, { sourceRevisions: sourceAuditSnapshotRevisions });
    const currentExport = await pinTestCrops(draft, resolve(draft), { checksums });
    assert.equal(currentExport.totalMarks, maxMarks);
    const { compactedPromptCrops, compactedSchemeCrops } = fixture;
    const incidentSnapshot = {
      ...oldExport,
      groups: [{ ...group, parts: [{ ...oldExport.groups[0].parts[0],
        promptCrops: compactedPromptCrops, schemeCrops: compactedSchemeCrops }] }],
    };
    const imageBytes = async path => ({ data: Buffer.from(assets[path.split('/').at(-1)].base64, 'base64') });
    for (const snapshot of [oldExport, currentExport, incidentSnapshot]) {
      const verified = await verifyTestCrops(snapshot, resolve(snapshot), { checksums, imageBytes });
      const matchedPart = verified.get(id);
      assert.equal(matchedPart?.promptRevised, false, 'saved question and required context remain available');
      assert.equal(matchedPart.schemeRevised, false, 'saved scheme remains available');
      assert.equal(aiMarkingEvidenceGap(matchedPart.question), aiEvidenceGap);
      const mark = scoreTestSnapshot(snapshot, { mode: 'parts', marks: { [id]: 1 } }, verified);
      assert.deepEqual([mark.awarded, mark.maxMarks], [1, maxMarks]);
      assert.throws(() => scoreTestSnapshot(snapshot, { mode: 'parts', marks: { [id]: maxMarks + 1 } }, verified),
        /Invalid mark/);
    }

    // Even a genuine incident prompt cannot authorize an unknown scheme or mixed revision.
    const spoofed = {
      ...incidentSnapshot,
      groups: [{ ...group, parts: [{ ...incidentSnapshot.groups[0].parts[0], schemeCrops: '0'.repeat(64) }] }],
    };
    const mixed = await verifyTestCrops(spoofed, resolve(spoofed), { checksums, imageBytes });
    assert.equal(mixed.get(id).schemeRevised, true);
    assert.equal(mixed.get(id).promptRevised, compactedPromptCrops !== promptCrops);

    const seeded = await verifyTestCrops(incidentSnapshot, resolve(incidentSnapshot), {
      checksums, imageBytes: async () => ({ data: new Uint8Array([1, 2, 3]) }),
    });
    assert.equal(seeded.get(id).schemeRevised, compactedSchemeCrops !== schemeCrops);
    assert.equal(seeded.get(id).promptRevised, compactedPromptCrops !== promptCrops);

    const unresolved = { ...incidentSnapshot, groups: [{ ...group, parts: [{
      ...incidentSnapshot.groups[0].parts[0], maxMarks: maxMarks + 1,
    }] }] };
    assert.equal(resolve(unresolved).has(id), false);
  });
}

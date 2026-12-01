import test from 'node:test';
import assert from 'node:assert/strict';
import { sourceImage, sourceImageBytes, sourceImageChecksums } from '../js/data/source-images.js';

test('hyphenated source crop filenames use the booklet asset bundle', async (t) => {
  const path = 'assets/gcsefood/EDUQAS_C560P1_2018_JUNE_C1/q2-graphs.webp';
  const sha256 = 'a'.repeat(64);
  const data = new Uint8Array([82, 73, 70, 70]);
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async (url) => {
    assert.equal(url, 'data/gcsefood-assets/EDUQAS_C560P1_2018_JUNE_C1.json');
    return Response.json({assets: {'q2-graphs.webp': { base64: Buffer.from(data).toString('base64'), sha256 }}});
  };
  assert.match(String(sourceImage(path, 'Graphs of nutritional values')), /data-math-image=/);
  assert.deepEqual(await sourceImageBytes(path), { data, mimeType: 'image/webp' });
  assert.equal((await sourceImageChecksums([path])).get(path), sha256);
});

test('new PDFs pin hyphenated crops while legacy snapshots keep their original crop checks', async () => {
  const { pinTestCrops, verifyTestCrops } = await import('../js/engine/test-snapshot.js');
  const path = 'assets/gcsefood/EDUQAS_C560P1_2018_JUNE_C1/q2-graphs.webp';
  const id = 'EDUQAS_C560P1_2018_JUNE_C1_Q2A';
  const snapshot = { id: 'old', choices: [], groups: [{parts: [{ id }]}] };
  const questions = new Map([[id, {question: {context: {stem_image_url: path}}}]]);
  const checksums = async (paths) => new Map(paths.map(path => [path, 'a'.repeat(64)]));
  const pinned = await pinTestCrops(snapshot, questions, { checksums });
  assert.ok(pinned.groups[0].parts[0].promptCrops);
  const revised = await verifyTestCrops(pinned, questions, { checksums: async () => new Map() });
  assert.equal(revised.get(id).promptRevised, true);
  const legacy = { ...snapshot, cropVersion: 1, groups: [{parts: [{id, promptCrops: null, schemeCrops: null}]}] };
  assert.equal((await verifyTestCrops(legacy, questions, { checksums })).get(id).promptRevised, false);
});

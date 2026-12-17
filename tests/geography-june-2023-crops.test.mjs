import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';

const root = new URL('../', import.meta.url);
const read = (file) => JSON.parse(readFileSync(new URL(file, root), 'utf8'));
const paperId = 'AQA_7037_2023_JUNE_02';
const pack = read(`data/packs/geography/${paperId}.json`);
const cropReview = read('data/imports/geography/figure-crops.json')[paperId];
const catalogue = read(`data/geography-assets/${paperId}.json`).assets;
const questions = new Map(pack.questions.map((q) => [q.question_id, q]));

function webpSize(base64) {
  const bytes = Buffer.from(base64.slice(0, 64), 'base64');
  const chunk = bytes.toString('ascii', 12, 16);
  if (chunk === 'VP8L') {
    const bits = bytes.readUInt32LE(21);
    return {width: (bits & 0x3fff) + 1, height: ((bits >> 14) & 0x3fff) + 1};
  }
  if (chunk === 'VP8X') return {width: bytes.readUIntLE(24, 3) + 1, height: bytes.readUIntLE(27, 3) + 1};
  if (chunk === 'VP8 ') return {width: bytes.readUInt16LE(26) & 0x3fff, height: bytes.readUInt16LE(28) & 0x3fff};
  throw new Error(`not a WebP: ${chunk}`);
}

function checkAsset(name, expected) {
  const asset = catalogue[name];
  assert.ok(asset, `missing asset ${name}`);
  const data = Buffer.from(asset.base64, 'base64');
  const hash = createHash('sha256').update(data).digest('hex');
  assert.equal(hash, asset.sha256, `${name} catalogue checksum`);
  assert.equal(hash, expected.sha256, `${name} crop checksum`);
  assert.deepEqual(webpSize(asset.base64), expected.size, `${name} pixel dimensions`);
  assert.equal(expected.size.width * expected.size.height, expected.area, `${name} pixel area`);
}

const promptCrops = [
  {
    id: `${paperId}_Q03_P02`, part: '3.2', filename: 'Q03_P02.webp', page: 17, marks: 6,
    bbox: [0.033601, 0.074558, 0.906, 0.194987],
    size: {width: 831, height: 162}, area: 134622,
    sha256: '54a427404523aa1d7b471c65bfc4c116af4bea3fb8b467f1061c2ce49673d165',
  },
  {
    id: `${paperId}_Q03_P03`, part: '3.3', filename: 'Q03_P03.webp', page: 18, marks: 9,
    bbox: [0.033601, 0.074558, 0.906, 0.226815],
    size: {width: 831, height: 205}, area: 170355,
    sha256: '5e39014a67a311111b4a8606f4ea5b7ee13fc7c759bdf106b37f9168b6c747b2',
  },
  {
    id: `${paperId}_Q05_P02`, part: '5.2', filename: 'Q05_P02.webp', page: 33, marks: 6,
    bbox: [0.033601, 0.074558, 0.906, 0.242968],
    size: {width: 831, height: 227}, area: 188637,
    sha256: '1e2e9220f9e974832e0b0cedfa11ce9e047f7998eeffec6f26f38c234e7b68ad',
  },
];

const resourceCrops = [
  {
    id: `${paperId}_Q03_P03`, label: 'Figure 6b', filename: 'INS_FIG6b.webp', page: 7,
    bbox: [0.033598, 0.504856, 0.966402, 0.9445],
    size: {width: 889, height: 592}, area: 526288,
    sha256: '84fd428dd082c0ae0bd69b1e54a7ce06b39781f1bdd3a3ff99f5a82f5f9792aa',
  },
  {
    id: `${paperId}_Q05_P02`, label: 'Figure 9b', filename: 'INS_FIG9b.webp', page: 9,
    bbox: [0.033598, 0.457144, 0.966402, 0.868],
    size: {width: 889, height: 554}, area: 492506,
    sha256: '3424d75b453287607beeb6e533f2dce99f098487700bf20b5f3f46d593a1c32a',
  },
];

test('June 2023 prompt crops end at the box edge and retain the official source records', () => {
  assert.equal(cropReview.question_source_sha256, 'e339f43952b65e297cf4c516a459ef8b63282c706248e631b5476d4e8022ff2a');
  assert.equal(cropReview.insert_source_sha256, 'a89cf0ac725582c17495b9b90676e5179a4a298eb8112c4960db725fd8f52ea6');
  for (const crop of promptCrops) {
    const q = questions.get(crop.id);
    assert.ok(q, `missing question ${crop.id}`);
    assert.equal(q.marks, crop.marks, crop.id);
    assert.equal(q.provenance.question_source_sha256, cropReview.question_source_sha256);
    assert.equal(q.provenance.insert_source_sha256, cropReview.insert_source_sha256);
    assert.deepEqual(q.provenance.source_regions, [{page: crop.page, bbox: crop.bbox}], crop.id);
    assert.deepEqual(cropReview.source_regions[crop.part], q.provenance.source_regions, crop.id);
    assert.equal(q.content.question_image_url.split('/').at(-1), crop.filename, crop.id);
    checkAsset(crop.filename, crop);
  }
});

test('June 2023 Figure 6b and 9b crops stop at the full resource panel', () => {
  for (const crop of resourceCrops) {
    const q = questions.get(crop.id);
    assert.ok(q, `missing question ${crop.id}`);
    assert.equal(q.provenance.insert_source_sha256, cropReview.insert_source_sha256);
    const [figure] = q.context.figures.filter((item) => item.label === crop.label);
    assert.ok(figure, `missing ${crop.label} for ${crop.id}`);
    assert.equal(figure.image_url.split('/').at(-1), crop.filename, crop.label);
    assert.deepEqual(cropReview.insert_regions[crop.label], [{page: crop.page, bbox: crop.bbox}], crop.label);
    checkAsset(crop.filename, crop);
    const sharedRefs = pack.questions.flatMap((unit) => (unit.context.figures || [])
      .filter((item) => item.image_url.split('/').at(-1) === crop.filename)
      .map(() => unit.question_id));
    assert.deepEqual(sharedRefs, [crop.id], `${crop.filename} shared references`);
  }
});

test('the geography builder replays checksum-checked insert crop overrides', () => {
  const builder = readFileSync(new URL('tools/geography/build.py', root), 'utf8');
  assert.match(builder, /insert_regions = figure_review\.get\('insert_regions', \{\}\)/);
  assert.match(builder, /sha\(insert_path\) != reviewed_insert_sha/);
  assert.match(builder, /idx\['figures'\]\[figure\]\['regions'\] = regions/);
});

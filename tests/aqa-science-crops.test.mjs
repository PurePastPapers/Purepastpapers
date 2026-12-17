import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const read = name => JSON.parse(readFileSync(name + '.json'));
const review = read('tools/boards/aqa/science-crops');
const pack = (bank, id) => read('data/packs/' + bank + '/' + id);
const get = (bank, id, key) => pack(bank, id).questions.find(q => q.question_id === id + '_' + key);

test('a printed part stops before a second tick list or a separately marked calculation', () => {
  for (const [bank, id, from, to] of [
    ['aqagcsebio', 'AQA_8461_SAMPLE_1F', 'Q02_1', 'Q02_2'],
    ['aqagcsechem', 'AQA_8462_SAMPLE_1F', 'Q08_1', 'Q08_2'],
    ['aqasynergy', 'AQA_8465_2024_JUNE_3F', 'Q08_5', 'Q08_6'],
    ['aqasynergy', 'AQA_8465_SAMPLE_3H', 'Q01_5', 'Q01_6'],
  ]) {
    const end = get(bank, id, from).provenance.source_regions.at(-1);
    const start = get(bank, id, to).provenance.source_regions[0];
    assert.equal(end.page, start.page);
    assert.ok(end.bbox[3] < start.bbox[1], id);
  }
});

test('shared stems supply the named figure without unrelated response options', () => {
  const pages = q => q.provenance.context_regions.map(r => r.page);
  assert.deepEqual(pages(get('aqasynergy', 'AQA_8465_2025_JUNE_1F', 'Q10_1')), [40]);
  assert.deepEqual(pages(get('aqagcsephysics', 'AQA_8463_SAMPLE_2F', 'Q12_5')), [30]);
  assert.deepEqual(pages(get('aqagcsechem', 'AQA_8462_2018_JUNE_1H', 'Q06_5')), [16, 18]);
  assert.deepEqual(pages(get('aqatrilogy', 'AQA_8464_2022_JUNE_C1F', 'Q03_4')), [9, 10]);
  assert.deepEqual(pages(get('aqaphysics', 'AQA_7408_2023_JUNE_01', 'Q04_4')), [13, 14]);
});

test('science crop reviews preserve both source pins, task marks and corresponding image hashes', () => {
  for (const [pid, paper] of Object.entries(review)) {
    const rows = new Map(pack(paper.bank, pid).questions.map(q => [q.question_id, q]));
    const images = read('data/' + paper.bank + '-assets/' + pid).assets;
    for (const [key, entry] of Object.entries(paper.units)) {
      const id = pid + '_' + key;
      const q = rows.get(id);
      assert.equal(q.marks, entry.marks, id);
      assert.equal(q.provenance.question_source_sha256, paper.qp, id);
      assert.equal(q.provenance.scheme_source_sha256, paper.ms, id);
      for (const [role, field, url] of [['q','source_regions',q.content.question_image_url],
        ['c','context_regions',q.context.stem_image_url]]) {
        if (!entry[role]) continue;
        assert.deepEqual(q.provenance[field], entry[role], id);
        if (!entry[role].length) {
          assert.equal(url, undefined, id);
          continue;
        }
        assert.ok(url.startsWith('assets/' + paper.bank + '/' + pid + '/'), id);
        const img = images[url.split('/').at(-1)];
        assert.equal(createHash('sha256').update(Buffer.from(img.base64, 'base64')).digest('hex'), img.sha256, id);
      }
    }
  }
});

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { linkedPartBody, questionBody } from '../js/ui/question-view.js';

const pack = JSON.parse(readFileSync(new URL('../data/packs/edxigfpm/EDX_4PM1_2021_NOVEMBER_02.json', import.meta.url)));
function questions(paper, number) {
  const path = '../data/packs/edxigfpm/EDX_4PM1_' + paper + '.json';
  return JSON.parse(readFileSync(new URL(path, import.meta.url))).questions.filter(q => q.question_number === number);
}

test('a shared tariff covers both roman numerals, including the earlier task in the scored crop', () => {
  const [asymptotes, , sketch, , tangent] = questions('2025_JUNE_02', '10');
  assert.equal(asymptotes.part_label, '(a)(i)–(ii)');
  assert.equal(asymptotes.marks, 2);
  const [region] = asymptotes.provenance.source_regions;
  assert.ok(region.bbox[1] < .18 && region.bbox[3] > .24);
  assert.ok(asymptotes.provenance.context_regions.at(-1).bbox[3] <= region.bbox[1]);
  assert.deepEqual(sketch.provenance.source_regions.map(r => r.page), [26, 27]);
  assert.deepEqual(tangent.provenance.source_regions.map(r => r.page), [26]);
  const curve = questions('2020_NOVEMBER_02', '9').at(-1);
  assert.equal(curve.part_label, '(d)(i)–(iii)');
  assert.equal(curve.marks, 5);
});

test('the facing grid and its negative tick remain with the plot needed for the next estimate', () => {
  const [, plot, estimate] = questions('2025_JUNE_01R', '7');
  const grid = plot.provenance.source_regions.at(-1);
  assert.equal(grid.page, 15);
  assert.ok(grid.bbox[3] > .86);
  assert.deepEqual(estimate.depends_on_question_ids, [plot.question_id]);
  const [table, first, second] = questions('2022_JUNE_01', '6');
  assert.deepEqual(first.depends_on_question_ids, [table.question_id]);
  assert.deepEqual(second.depends_on_question_ids, [table.question_id]);
});
const part = pack.questions.find(q => q.question_id === 'EDX_4PM1_2021_NOVEMBER_02_Q09_U04');
test('the pyramid height part provides the printed length in standalone and linked views', t => {
  globalThis.document = { createElement: () => ({ innerHTML: '', content: { childNodes: [] } }) };
  t.after(() => { delete globalThis.document; });
  assert.equal(part.marks, 2);
  assert.deepEqual(part.depends_on_question_ids || [], []);
  assert.match(String(questionBody(part)), /Given that BD = 6 cm/);
  const previous = pack.questions.find(q => q.question_id === 'EDX_4PM1_2021_NOVEMBER_02_Q09_U03');
  assert.match(String(linkedPartBody(part, { parts: [previous, part] })), /Given that BD = 6 cm/);
});

test('4PM1 uses the PDF CropBox for the revised prompt and facing graph, preserving earlier MediaBox reviews', () => {
  const imgWidth = q => {
    const [,,paper,key] = q.content.question_image_url.split('/');
    const path = '../data/edxigfpm-assets/' + paper + '.json';
    const file = JSON.parse(readFileSync(new URL(path, import.meta.url))).assets[key];
    const bytes = Buffer.from(file.base64,'base64');
    assert.equal(bytes.toString('ascii',12,16), 'VP8L');
    return 1 + (bytes.readUInt32LE(21) & 0x3fff);
  };
  // At scale 1.6, the visible page is 953 pixels wide. The surrounding
  // printer margins of the 1044px media page are outside this review.
  const [plot] = questions('2022_JANUARY_01R','9');
  assert.equal(imgWidth(plot),873);
  assert.equal(plot.provenance.question_region_box,'CropBox');
  const [previous] = questions('2025_JUNE_01','4');
  assert.equal(imgWidth(previous),777);
});

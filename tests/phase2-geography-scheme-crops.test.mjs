import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const load = path => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url)));

function checkSchemes(bank, paper, expected) {
  const { questions } = load(`packs/${bank}/${paper}.json`);
  const { assets } = load(`${bank}-assets/${paper}.json`);
  for (const [suffix, marks, pages] of expected) {
    const id = `${paper}_${suffix}`;
    const question = questions.find(item => item.question_id === id);
    assert.equal(question.marks, marks, id);
    assert.deepEqual(question.provenance.scheme_regions.map(region => region.page), pages, id);
    const name = question.content.mark_scheme_image_url.split('/').at(-1);
    assert.equal(name, suffix + '_scheme.webp', id);
    const { sha256, base64 } = assets[name];
    assert.equal(createHash('sha256').update(Buffer.from(base64, 'base64')).digest('hex'), sha256, id);
  }
}

test('OCR extended responses include continuation levels and the separate SPaG table', () => {
  checkSchemes('ocrgcsegeoga', 'OCR_J383_2021_NOVEMBER_03', [['Q05', 11, [14, 15, 16]]]);
  checkSchemes('ocrgcsegeogb', 'OCR_J384_2022_JUNE_03', [['Q04', 15, [17, 18, 19, 20]]]);
});

test('Eduqas Geography B selects the right scheme rows and separates content from SPaG', () => {
  checkSchemes('eqgeogb', 'EDUQAS_C112QS_2018_SUMMER_3', [
    ['Q03_P16', 4, [12]], ['Q03_P17', 1, [12]], ['Q03_P18', 2, [13]],
    ['Q03_P19', 2, [13]], ['Q03_P20', 1, [13]], ['Q03_P21', 6, [14]],
    ['Q03_P22', 3, [14]], ['Q03_P23', 12, [15]], ['Q03_P24', 4, [16]],
  ]);
});

test('Eduqas Geography A does not include the following rubric or unrelated SPaG grid in a scored part', () => {
  checkSchemes('eqgeoga', 'EDUQAS_C111QS_2019_SUMMER_3', [
    ['Q01_P07', 6, [7]], ['Q02_P14', 6, [10]], ['Q03_P23', 12, [13, 14]], ['Q03_P24', 4, [14]],
  ]);
});

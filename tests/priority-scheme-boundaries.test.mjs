import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const load = file => JSON.parse(readFileSync(new URL('../data/' + file, import.meta.url)));

function checkPaper(bank, paper, file, expectations) {
  const { questions } = load('packs/' + bank + '/' + paper + '.json');
  const { assets } = load(bank + '-assets/' + paper + '.json');
  const reviews = load('imports/' + bank + '/' + file);
  for (const [suffix, marks, field, expectedPages] of expectations) {
    const id = paper + '_' + suffix;
    const question = questions.find(item => item.question_id === id);
    const review = reviews[id];
    assert.ok(review, id);
    assert.equal(question.marks, marks, id);
    assert.equal(question.provenance.scheme_source_sha256, review.scheme_source_sha256, id);
    const regions = field === 'full_scheme_regions' ? 'scheme_regions' : 'part_scheme_regions';
    assert.deepEqual(question.provenance[regions], review[field], id);
    assert.deepEqual(review[field].map(region => region.page), expectedPages, id);
    const url = field === 'full_scheme_regions'
      ? question.context?.full_scheme_image_url || question.content.mark_scheme_image_url
      : question.content.mark_scheme_image_url;
    const name = url.split('/').at(-1);
    const { sha256, base64 } = assets[name];
    assert.equal(createHash('sha256').update(Buffer.from(base64, 'base64')).digest('hex'), sha256, id);
  }
}

test('Physics 4(a)(i–ii) keep their own rows and exclude the following rubric', () => {
  checkPaper('gcsephys', 'EDX_1PH0_2023_JUNE_2F', 'scheme-display-overrides.json', [
    ['Q04_U01', 2, 'scheme_regions', [12]],
    ['Q04_U02', 1, 'scheme_regions', [12]],
  ]);
});

test('Further Maths schemes retain the missing awards and exclude adjacent parts', () => {
  checkPaper('fmaths', 'EDX_8FM0_2018_JUNE_23', 'part-display-overrides.json', [
    ['Q03_U01', 1, 'scheme_regions', [7, 8]],
    ['Q03_U02', 5, 'scheme_regions', [7, 7, 8]],
    ['Q03_U03', 6, 'scheme_regions', [7, 7, 8]],
  ]);
  checkPaper('fmaths', 'EDX_8FM0_2022_JUNE_28', 'part-display-overrides.json', [
    ['Q01_U01', 1, 'scheme_regions', [6, 7]],
    ['Q01_U02', 6, 'scheme_regions', [6, 6, 7, 7]],
  ]);
});

test('Further Pure Q6 and A-level Maths Q3 stop before the next heading or rubric', () => {
  checkPaper('edxigfpm', 'EDX_4PM1_2023_JUNE_02', 'part-display-overrides.json', [
    ['Q06_U02', 5, 'scheme_regions', [17, 17, 17]],
    ['Q06_U02', 5, 'full_scheme_regions', [17]],
  ]);
  checkPaper('maths', 'EDX_9MA0_2019_JUNE_01', 'part-display-overrides.json', [
    ['Q03_U01', 5, 'full_scheme_regions', [8, 9]],
  ]);
});

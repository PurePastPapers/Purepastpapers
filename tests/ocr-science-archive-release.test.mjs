import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { isCompletePaper } from '../js/engine/analytics.js';
import { sectionsFor } from '../js/engine/examiner-report.js';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const archives = [
  ['ocrbiology', 'OCR_H420_2017_JUNE_01', 49, 100, true],
  ['ocrbiology', 'OCR_H420_2018_JUNE_01', 46, 97, false],
  ['ocrbiology', 'OCR_H420_2020_NOVEMBER_03', 37, 70, true],
  ['ocrphysics', 'OCR_H556_2018_JUNE_03', 28, 70, true],
  ['ocrphysics', 'OCR_H556_2019_JUNE_03', 29, 70, true],
  ['ocrphysics', 'OCR_H556_2020_NOVEMBER_03', 27, 70, true],
];

test('OCR archive packs retain verified paper links, stable scoring and reviewed dependency targets', () => {
  for (const [slug, id, count, marks, timed] of archives) {
    const { papers: [paper], questions } = read(`packs/${slug}/${id}.json`);
    const { sections } = read(`reports/${slug}/${id}.json`);
    const { assets } = read(`${slug}-assets/${id}.json`);
    assert.equal(questions.length, count, id);
    assert.equal(questions.reduce((sum, q) => sum + q.marks, 0), marks, id);
    assert.equal(isCompletePaper(paper), timed, id);
    assert.match(paper.full_paper_pdf_url, /^https:\/\/www\.ocr\.org\.uk\/Images\//);
    const seen = new Set();
    for (const q of questions) {
      assert.ok(q.include_in_custom_pool && q.provenance.review_status === 'model_reviewed', q.question_id);
      assert.ok((q.depends_on_question_ids || []).every(prerequisite => seen.has(prerequisite)), q.question_id);
      assert.ok(assets[q.content.question_image_url.split('/').at(-1)] && assets[q.content.mark_scheme_image_url.split('/').at(-1)]);
      seen.add(q.question_id);
    }
    assert.deepEqual([...seen], paper.question_ids);
    assert.equal(new Set(sections.map(section => section.id)).size, sections.length);
  }
});

test('the withheld insert does not ship and its three self-contained siblings stay available', () => {
  const id = 'OCR_H420_2018_JUNE_01';
  const { questions } = read(`packs/ocrbiology/${id}.json`);
  const { assets } = read(`ocrbiology-assets/${id}.json`);
  assert.deepEqual(questions.filter(q => q.question_number === '23').map(q => q.part_label), ['(b)', '(c)(i)', '(c)(ii)']);
  assert.equal(Object.keys(assets).some(name => name.startsWith('INSERT_')), false);
});

test('an explicit dependent calculation gets the graph and the earlier answer at its own tariff', () => {
  const id = 'OCR_H556_2020_NOVEMBER_03';
  const pack = read(`packs/ocrphysics/${id}.json`);
  const lookup = label => pack.questions.find(q => q.scheme_question_number === label);
  const previous = lookup('2(b)(ii)');
  const advanced = lookup('2(b)(iii)');
  assert.equal(advanced.marks, 4);
  assert.deepEqual(advanced.depends_on_question_ids, [previous.question_id]);
  assert.match(advanced.context.official_resources[0].url, /#page=6$/);
  assert.deepEqual(lookup('4(c)').depends_on_question_ids, undefined);
  const report = read(`reports/ocrphysics/${id}.json`);
  assert.deepEqual(sectionsFor(advanced, report).matches.flatMap(({ section }) => section.pages), [4]);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { groupSections, sectionsFor } from '../js/engine/examiner-report.js';
import { linkGroups, retiredLinkedMembers } from '../js/engine/linked-parts.js';
import { testEntries, testPool } from '../js/engine/practice-modes.js';

const read = (path) => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url), 'utf8'));
const pack = (slug, id) => read(`packs/${slug}/${id}.json`);
const asset = (slug, id, name) => read(`${slug}-assets/${id}.json`).assets[name];
const sha256 = (content) => createHash('sha256').update(content).digest('hex');

function entriesFor(slug, id) {
  const { papers, questions } = pack(slug, id);
  const papersById = new Map(papers.map(paper => [paper.paper_id, paper]));
  const byId = new Map(questions.map(question => [question.question_id, question]));
  linkGroups(byId, papersById);
  const pool = testPool([...byId.values()], papersById);
  return testEntries(pool, pool, byId);
}

test('AQA Maths Q9(b)(iii) shows the stated formula and assesses only (b)(ii) and (b)(iii)', () => {
  const id = 'AQA_7357_2025_JUNE_01';
  const entry = entriesFor('aqamaths', id).find(q => q.question_id === `LINKED_${id}_Q09_U03`);
  assert.deepEqual(entry.parts.map(q => q.part_label), ['(b)(ii)', '(b)(iii)']);
  assert.equal(entry.marks, 4);
  const target = entry.parts.at(-1);
  const [formula] = target.context.figures;
  assert.equal(formula.label, 'Formula given in part (b)(i)');
  assert.equal(target.provenance.context_regions.at(-1).page, 8);
  const bytes = asset('aqamaths', id, formula.image_url.split('/').at(-1));
  assert.equal(sha256(Buffer.from(bytes.base64, 'base64')), bytes.sha256);
  assert.ok(target.context.full_question_image_url);
});

test('Physics uses Q01.2 in Q01.3 and Biology Q01.2 stays independent', () => {
  const physics = 'AQA_7408_2018_JUNE_3BA';
  const entries = entriesFor('aqaphysics', physics);
  const linked = entries.find(q => q.question_id === `LINKED_${physics}_Q01_2`);
  assert.deepEqual(linked.parts.map(q => q.part_label), ['01.2', '01.3']);
  assert.equal(linked.marks, 6);
  assert.ok(entries.some(q => q.question_id === `${physics}_Q01_1` && q.marks === 2));
  const biology = 'AQA_7402_2025_JUNE_03';
  const independent = entriesFor('aqabiology', biology).find(q => q.question_id === `${biology}_Q01_2`);
  assert.equal(independent.marks, 2);
  assert.deepEqual(independent.provenance.source_regions.map(region => region.page), [4, 5]);
  assert.equal(independent.linked_group, undefined);
});

test('the retired AQA Biology pick restores both original scored parts', () => {
  const paper = 'AQA_7402_2025_JUNE_03';
  const saved = `LINKED_${paper}_Q01_1`;
  const ids = [1, 2].map(part => `${paper}_Q01_${part}`);
  const entries = entriesFor('aqabiology', paper);
  const byId = new Map(entries.map(unit => [unit.question_id, unit]));
  assert.deepEqual(retiredLinkedMembers(saved, byId), ids);
  assert.deepEqual(ids.map(id => byId.get(id).marks), [3, 2]);
  assert.ok(ids.every(id => !byId.get(id).linked_group));
});

test('the Autumn 2020 OCR Biology index agrees with the published scoped report', () => {
  const id = 'OCR_H420_2020_NOVEMBER_02';
  const row = read('reports/index.json').papers[id];
  const report = read(`reports/${row.file}`);
  assert.equal(row.source_url, report.source_url);
  assert.equal(row.sections, 3);
  assert.equal(row.sections, report.sections.length);
});

test('AQA Chemistry scheme crops stop on the official page of each reviewed row', () => {
  for (const [id, part, marks, page] of [
    ['AQA_7405_2019_JUNE_02', '02.3', 1, 13],
    ['AQA_7405_2020_NOVEMBER_02', '02.3', 3, 14],
    ['AQA_7405_2023_JUNE_03', '01.3', 4, 12],
  ]) {
    const target = pack('aqachem', id).questions.find(q => q.part_label === part);
    assert.equal(target.marks, marks);
    assert.equal(target.scheme_scope, 'part');
    assert.deepEqual(target.provenance.scheme_regions.map(region => region.page), [page]);
    assert.equal(target.provenance.scheme_source_url.split('#')[1], `page=${page}`);
  }
});

test('OCR Y436 sketch prompts carry the official answer preparation pages and original tariff', () => {
  const id = 'OCR_H645_2025_JUNE_Y436';
  const { questions, papers } = pack('ocrfmaths', id);
  const booklet = papers[0].assessment_resources.find(resource => resource.kind === 'answer_booklet');
  const sketches = questions.filter(q => q.provenance.answer_booklet_regions);
  assert.deepEqual(sketches.map(q => [q.question_number + q.part_label, q.marks, q.provenance.answer_booklet_regions[0].page]),
    [['1(a)(i)', 3, 2], ['1(f)', 1, 6], ['3(a)(iii)', 2, 12], ['3(b)', 2, 12]]);
  assert.ok(sketches.every(q => q.provenance.answer_booklet_source_url === booklet.url));
  assert.equal(questions.reduce((marks, q) => marks + q.marks, 0), 60);
});

test('OCR MEI report entries preserve distinct part feedback in a linked Practice card', () => {
  const directory = new URL('../data/reports/ocrfmaths/', import.meta.url);
  const reports = readdirSync(directory).filter(file => file.endsWith('.json')).map(file => read('reports/ocrfmaths/' + file));
  for (const report of reports) {
    assert.ok(report.sections.every(section => section.id), report.paper_id);
    assert.equal(new Set(report.sections.map(section => section.id)).size, report.sections.length, report.paper_id);
  }

  const id = 'OCR_H645_2025_JUNE_Y435';
  const report = reports.find(report => report.paper_id === id);
  const units = pack('ocrfmaths', id).questions.filter(q => q.question_number === '1');
  const grouped = groupSections(units, report);
  for (const q of units) {
    const { matches } = grouped.perPart.get(q.question_id);
    assert.equal(matches.length, 1, q.question_id);
    assert.equal(matches[0].firstShownWith, null, q.question_id);
  }
});

test('OCR Biology archived report supplies only its evidenced part-page scopes', () => {
  const id = 'OCR_H420_2020_NOVEMBER_02';
  const report = read(`reports/ocrbiology/${id}.json`);
  const { papers, questions } = pack('ocrbiology', id);
  const targets = questions.map(q => [q.scheme_question_number,
    sectionsFor(q, report).matches.flatMap(match => match.section.pages)]);
  assert.deepEqual(targets, [['4', [4]], ['17(b)(ii)', [5]], ['22(c)(i)', []], ['22(c)(ii)', [10, 11]]]);
  assert.equal(report.source_url, papers[0].examiner_report_url);
  assert.deepEqual(report.general.pages, [3]);
});

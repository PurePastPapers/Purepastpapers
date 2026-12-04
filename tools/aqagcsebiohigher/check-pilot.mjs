import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const root = new URL('../../data/imports/aqa-biology-8461-june-2025-1h/data/', import.meta.url);
const read = (name) => JSON.parse(readFileSync(new URL(name, root), 'utf8'));
const slug = 'aqagcsebio';
const pid = 'AQA_8461_2025_JUNE_1H';
const fragment = 'imports/' + slug;
const subject = read(fragment + '/catalogue-fragment.json')[0];
const { subject_id } = subject;
const index = createSpecIndex();
index.add(read(`specs/${subject_id}.json`));
const packIndex = read(fragment + '/pack-index-fragment.json');
assert.deepEqual(packIndex.packs, [{ file: `${slug}/${pid}.json`, subject_id }]);
const pack = read(`packs/${slug}/${pid}.json`);
const basePapers = read(`papers/${subject_id}.json`);
const [paper] = pack.papers;
const { questions } = pack;
const papers = [...basePapers, paper];
const questionsById = new Map(questions.map((question) => [question.question_id, question]));
const issues = validateBundle({ subject, papers, questions, questionsById }, index);
assert.deepEqual(issues.filter((issue) => issue.level === 'error'), []);
assert.equal(issues.filter((issue) => issue.level === 'warning').length, 1);
assert.equal(new Set(papers.map((entry) => entry.paper_id)).size, 4);
assert.equal(basePapers.length, 3);
assert(basePapers.every((entry) => entry.resources_only && entry.available_marks === 0));
assert.equal(paper.coverage_status, 'partial');
assert.equal(paper.total_marks, 100);
assert.equal(paper.available_marks, 32);
assert.equal(questions.length, 16);
assert.equal(questions.reduce((sum, part) => sum + part.marks, 0), 32);
assert.deepEqual(paper.question_ids, questions.map((part) => part.question_id));
for (const part of questions) {
  assert.equal(part.tier, 'Higher');
  assert.equal(part.component, '1H');
  assert.equal(part.qualification_code, '8461');
  assert.match(part.part_label, /^0[45]\.[1-8]$/);
  assert.deepEqual(part.depends_on_question_ids, []);
  assert.equal(part.provenance.part_scheme_check, 'printed_label_and_tariff_reconciled');
}
const report = read(`reports/${slug}/${pid}.json`);
assert.equal(report.coverage_status, 'page_only');
assert.equal(report.source_url, paper.examiner_report_url);
assert.equal(report.sections.length, 18);
assert(!report.general.paras.length);
const pages = new Map();
for (const section of report.sections) {
  assert(!section.paras.length && !section.img);
  for (const target of section.targets) {
    assert.match(target.q, /^[45]$/);
    if (target.part) pages.set(target.part, section.pages[0]);
  }
}
const expectedPages = [8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 11, 11, 11, 11, 11];
assert.equal(pages.size, questions.length);
assert.deepEqual(questions.map((part) => pages.get(part.part_label)), expectedPages);
const coverage = read(fragment + '/coverage.json');
const form = coverage.papers.find((entry) => entry.paper === pid);
assert.equal(form.scoredMarks, 32);
assert.deepEqual(form.thirdPartyQuestions, { '06': [8] });
assert.equal(form.parts.filter((part) => part.status === 'third_party_figure').reduce((sum, part) => sum + part.marks, 0), 9);
assert.equal(form.parts.filter((part) => part.status === 'visual_review_pending').reduce((sum, part) => sum + part.marks, 0), 59);
for (const part of form.parts.filter((part) => part.status === 'reviewed')) {
  assert.deepEqual(part.reportAnchor, { scope: 'part', label: part.part, pages: [pages.get(part.part)] });
}
assert(coverage.papers.every((entry) => entry.parts.every((part) => part.schemeVerified)));
assert.equal(coverage.papers.reduce((sum, entry) => sum + entry.parts.length, 0), 199);
console.log('8461/1H preflight: 16 Higher parts, 32/100, 16 exact report anchors, Q06 held, no schema errors');

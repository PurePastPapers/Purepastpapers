import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const root = new URL('../../data/imports/aqa-biology-8461-june-2025-series-review/data/', import.meta.url);
const read = (name) => JSON.parse(readFileSync(new URL(name, root), 'utf8'));
const slug = 'aqagcsebio';
const fragment = 'imports/' + slug;
const [subject] = read(fragment + '/catalogue-fragment.json');
const index = createSpecIndex();
index.add(read(`specs/${subject.subject_id}.json`));
const packs = read(fragment + '/pack-index-fragment.json').packs.map((entry) => read('packs/' + entry.file));
const papers = packs.flatMap((pack) => pack.papers);
const questions = packs.flatMap((pack) => pack.questions);
const questionsById = new Map(questions.map((question) => [question.question_id, question]));
const issues = validateBundle({ subject, papers, questions, questionsById }, index);
assert.deepEqual(issues.filter((issue) => issue.level === 'error'), []);
assert.equal(issues.filter((issue) => issue.level === 'warning').length, 4);
assert.equal(questions.length, 108);
assert.equal(questionsById.size, 108);
const coverage = read(fragment + '/coverage.json');
const material = {
  '1F': { parts: 45, marks: 84, dark: { third_party_figure: 16 }, fallback: '04.5' },
  '1H': { parts: 42, marks: 85, dark: { third_party_figure: 9, content_review_hold: 6 }, fallback: '07.7' },
  '2F': { parts: 13, marks: 20, dark: { third_party_figure: 38, visual_review_pending: 42 } },
  '2H': { parts: 8, marks: 22, dark: { third_party_figure: 48, visual_review_pending: 30 } },
};
assert.equal(papers.length, Object.keys(material).length);
assert.deepEqual(read(`papers/${subject.subject_id}.json`), []);
const paperReports = read(fragment + '/report-index-fragment.json').papers;
for (const { papers: [paper], questions: units } of packs) {
  const pid = paper.paper_id;
  const summary = coverage.papers.find((entry) => entry.paper === pid);
  const expectation = material[paper.paper_code];
  assert.equal(paper.coverage_status, 'partial');
  assert.equal(paper.resources_only, false);
  assert.equal(paper.total_marks, 100);
  assert.equal(paper.available_marks, expectation.marks);
  assert.equal(units.length, expectation.parts);
  assert.equal(units.reduce((sum, unit) => sum + unit.marks, 0), expectation.marks);
  assert.deepEqual(paper.question_ids, units.map((unit) => unit.question_id));
  assert(units.every((unit) => unit.tier === paper.tier && unit.component === paper.paper_code));
  assert(summary.parts.every((part) => part.schemeVerified));
  assert.equal(summary.parts.reduce((sum, unit) => sum + unit.marks, 0), 100);
  const active = new Set(units.map((unit) => unit.part_label));
  const dark = {};
  for (const part of summary.parts) {
    assert.equal(active.has(part.part), part.status === 'reviewed', part.part);
    if (!active.has(part.part)) dark[part.status] = (dark[part.status] || 0) + part.marks;
  }
  assert.deepEqual(dark, expectation.dark);
  const report = read('reports/' + paperReports[pid].file);
  assert.equal(report.source_url, paper.examiner_report_url);
  assert.equal(report.coverage_status, 'page_only');
  assert(!report.general.paras.length);
  const parents = new Set(units.map((unit) => unit.question_number));
  const anchors = new Map();
  for (const section of report.sections) {
    assert(!section.paras.length && !section.img);
    for (const target of section.targets) {
      assert(target.part ? active.has(target.part) : parents.has(target.q));
      anchors.set(target.part || target.q, section.pages);
    }
  }
  for (const part of summary.parts.filter((entry) => entry.status === 'reviewed')) {
    const whole = part.part === expectation.fallback;
    assert.equal(part.reportAnchor.scope, whole ? 'whole_question' : 'part');
    const key = whole ? String(Number(part.part.split('.')[0])) : part.part;
    assert.deepEqual(part.reportAnchor.pages, anchors.get(key));
  }
}
assert.equal(coverage.papers.reduce((sum, entry) => sum + entry.parts.length, 0), 199);
const dependency = questionsById.get('AQA_8461_2025_JUNE_2H_Q03_4');
assert.deepEqual(dependency.depends_on_question_ids, ['AQA_8461_2025_JUNE_2H_Q03_3']);
assert.equal(questions.filter((unit) => unit.depends_on_question_ids.length).length, 1);
console.log('8461 June 2025: 108 scored parts, correct partial caps on four forms, 106 exact report anchors and 2 whole-question links');

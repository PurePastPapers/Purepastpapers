import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const root = new URL('../../data/imports/aqa-trilogy-8464-june-2025-biology/data/', import.meta.url);
const read = (name) => JSON.parse(readFileSync(new URL(name, root), 'utf8'));
const fragment = 'imports/aqatrilogy';
const [subject] = read(fragment + '/catalogue-fragment.json');
const spec = createSpecIndex();
spec.add(read(`specs/${subject.subject_id}.json`));
const packs = read(fragment + '/pack-index-fragment.json').packs.map(({ file }) => read('packs/' + file));
const papers = packs.flatMap((pack) => pack.papers);
const questions = packs.flatMap((pack) => pack.questions);
const questionsById = new Map(questions.map((part) => [part.question_id, part]));
const issues = validateBundle({ subject, papers, questions, questionsById }, spec);
assert.deepEqual(issues.filter((issue) => issue.level === 'error'), []);
assert.equal(issues.filter((issue) => issue.level === 'warning').length, 4);
assert.equal(questions.length, 96);
assert.equal(questionsById.size, 96);
assert.equal(papers.length, 4);

const targets = {
  B1F: { count: 31, marks: 57, holds: { copyright_hold: 13 }, fallback: ['03.6', '03.7', '04.6'] },
  B1H: { count: 19, marks: 41, holds: { copyright_hold: 29 }, fallback: [] },
  B2F: { count: 23, marks: 42, holds: { copyright_hold: 28 }, fallback: [] },
  B2H: { count: 23, marks: 55, holds: { copyright_hold: 11, content_hold: 4 }, fallback: [] },
};
const coverage = read(fragment + '/biology-coverage.json').papers;
const reportIndex = read(fragment + '/report-index-fragment.json').papers;
for (const { papers: [paper], questions: units } of packs) {
  const pid = paper.paper_id;
  const expected = targets[paper.paper_code];
  assert.equal(paper.official_paper_code, `8464/B/${paper.paper_code.slice(1)}`);
  assert.equal(paper.duration_minutes, 75);
  assert.equal(paper.total_marks, 70);
  assert.equal(paper.available_marks, expected.marks);
  assert.equal(paper.coverage_status, 'partial');
  assert.equal(units.length, expected.count);
  assert.equal(units.reduce((sum, part) => sum + part.marks, 0), expected.marks);
  assert.deepEqual(paper.question_ids, units.map((part) => part.question_id));
  assert(units.every((part) => part.tier === paper.tier && part.component === paper.paper_code));
  const active = new Set(units.map((part) => part.part_label));
  const parents = new Set(units.map((part) => part.question_number));
  const manifest = coverage.find((entry) => entry.paper === pid);
  assert.equal(manifest.parts.reduce((sum, part) => sum + part.marks, 0), 70);
  const holds = {};
  for (const part of manifest.parts) {
    assert.equal(active.has(part.part), part.status === 'reviewed');
    if (!active.has(part.part)) holds[part.status] = (holds[part.status] || 0) + part.marks;
  }
  assert.deepEqual(holds, expected.holds);
  const report = read('reports/' + reportIndex[pid].file);
  assert.equal(report.source_url, paper.examiner_report_url);
  assert.equal(report.coverage_status, 'page_only');
  assert(!report.general.paras.length);
  const anchors = new Map();
  for (const section of report.sections) {
    assert(!section.paras.length && !section.img);
    for (const target of section.targets) {
      assert(target.part ? active.has(target.part) : parents.has(target.q));
      anchors.set(target.part || target.q.padStart(2, '0'), section.pages);
    }
  }
  for (const part of manifest.parts.filter((part) => part.status === 'reviewed')) {
    const whole = expected.fallback.includes(part.part);
    assert.equal(part.reportAnchor.scope, whole ? 'whole_question' : 'part');
    assert.deepEqual(part.reportAnchor.pages, anchors.get(whole ? part.part.split('.')[0] : part.part));
  }
}
assert.equal(coverage.reduce((sum, entry) => sum + entry.parts.length, 0), 140);
const prerequisites = questions.filter((part) => part.depends_on_question_ids.length);
assert.deepEqual(prerequisites.map((part) => part.question_id), ['AQA_8464_2025_JUNE_B2F_Q03_6']);
assert.deepEqual(prerequisites[0].depends_on_question_ids, ['AQA_8464_2025_JUNE_B2F_Q03_5']);
console.log('Trilogy Biology: 96 parts, exact partial caps, 93 part report links, 3 group links and the only scored dependency verified');

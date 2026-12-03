// Validate the private stage without exposing it through the production indexes.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

import { validateBundle } from '../../js/data/schema.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';
import { linkGroups } from '../../js/engine/linked-parts.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const stage = process.argv[2];
if (!stage) throw new Error('Pass the private H567 staging directory.');
const root = new URL('../../', import.meta.url);
const read = file => JSON.parse(readFileSync(new URL(file, root), 'utf8'));
const stageFile = file => JSON.parse(readFileSync(resolve(stage, file), 'utf8'));
const subject = read('data/imports/ocrpsychology/subject.json');
const inventory = read('data/imports/ocrpsychology/inventory.json');
const privateIndex = 'h567-candidate-index.json';
const stagedIndex = 'data/imports/ocrpsychology/pack-index-fragment.json';
const localPrivate = existsSync(resolve(stage, privateIndex));
const index = stageFile(localPrivate ? privateIndex : stagedIndex);
if (!localPrivate) assert.ok(index.packs.every(pack => pack.enabled === false));
const fragments = [
  ['reviewed-practice-fragment.json', 'h567-reviewed-papers.json'],
  ['reviewed-practice-follow-on-fragment.json', 'h567-follow-on-papers.json'],
  ['reviewed-practice-specimen-fragment.json', 'h567-specimen-papers.json'],
];
const reviewed = { paper_units: {}, reports: {}, units: 0 };
for (const [fragment, manifest] of fragments) {
  const path = `data/imports/ocrpsychology/${fragment}`;
  if (!existsSync(resolve(stage, path))) continue;
  const release = stageFile(path);
  const expected = read(`tools/ocrhum/${manifest}`);
  assert.deepEqual(release.paper_units, expected);
  assert.deepEqual(release.practice_modes, ['picker', 'timed_test']);
  assert.equal(release.subject_id, subject.subject_id);
  assert.deepEqual(new Set(release.packs.map(entry => entry.file)),
    new Set(Object.keys(expected).map(id => `ocrpsychology/${id}.json`)));
  assert.ok(release.packs.every(entry => entry.enabled !== false && entry.subject_id === subject.subject_id));
  const withReport = inventory.papers.filter(source => expected[source.paper_id] &&
    source.documents.examiner_report?.sha256).map(source => source.paper_id);
  assert.deepEqual(new Set(Object.keys(release.reports)), new Set(withReport));
  assert.equal(release.units, Object.values(expected).reduce((sum, n) => sum + n, 0));
  assert.ok(Object.keys(expected).every(id => !(id in reviewed.paper_units)));
  Object.assign(reviewed.paper_units, expected);
  Object.assign(reviewed.reports, release.reports);
  reviewed.units += release.units;
}
const specIndex = createSpecIndex();
specIndex.add(stageFile(`data/specs/${subject.subject_id}.json`));
assert.equal(index.requires_source_review, true);
assert.equal(index.units, 466);
assert.equal(index.packs.length, 18);

const papers = [];
const questions = [];
for (const entry of index.packs) {
  const { papers: [paper], questions: paperQuestions } = stageFile(`data/packs/${entry.file}`);
  const source = inventory.papers.find(row => row.paper_id === paper.paper_id);
  const byId = new Map(paperQuestions.map(q => [q.question_id, q]));
  const groups = paperChoiceGroups(paper);
  if (groups.length) {
    const [group] = groups;
    assert.equal(group.count, 2);
    assert.equal(group.options.length, 4);
    for (let a = 0; a < group.options.length; a++) {
      for (let b = a + 1; b < group.options.length; b++) {
        const chosen = paperQuestionSelection(paper, groups, [[a, b]], byId);
        assert.deepEqual(paperSessionQuestionIds(paper, chosen, byId), chosen);
        assert.equal(chosen.reduce((sum, id) => sum + byId.get(id).marks, 0), 105);
      }
    }
  } else {
    assert.equal(paperQuestions.reduce((sum, q) => sum + q.marks, 0), paper.available_marks ?? paper.total_marks);
  }
  if (reviewed.paper_units[paper.paper_id]) {
    assert.equal(paperQuestions.length, reviewed.paper_units[paper.paper_id]);
    assert.equal(paper.total_marks, source.max_marks);
    if (paper.coverage_status === 'partial') {
      assert.equal(paper.available_marks, 70);
      assert.ok(paperQuestions.every(question => question.section !== 'C'));
      assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, byId), []);
    } else {
      assert.equal(paper.coverage_status, 'complete');
    }
  }
  const indexEntry = reviewed.reports[paper.paper_id];
  if (indexEntry) {
    const report = stageFile(`data/reports/${indexEntry.file}`);
    assert.equal(report.paper_id, paper.paper_id);
    assert.equal(report.subject_id, subject.subject_id);
    assert.equal(report.source_url, source.documents.examiner_report.url);
    assert.equal(report.source_sha256, source.documents.examiner_report.sha256);
    assert.equal(report.review_status, 'model_reviewed');
    assert.equal(report.coverage_status, 'integrated');
    assert.equal(report.sections.length, indexEntry.sections);
    assert.equal(new Set(report.sections.map(section => section.id)).size, report.sections.length);
    for (const section of report.sections) {
      assert.ok(section.paras.length);
      const matched = paperQuestions.filter(question =>
        sectionsFor(question, report).matches.some(match => match.section.id === section.id));
      assert.ok(matched.length);
      for (const target of section.targets) {
        if (target.section) {
          assert.ok(matched.every(question => question.section === target.section));
          if (target.route) assert.ok(matched.every(question => question.route === target.route));
        }
      }
    }
  }
  const catalog = stageFile(`data/ocrpsychology-assets/${paper.paper_id}.json`);
  for (const question of paperQuestions) {
    assert.equal(question.provenance.review_status, reviewed.paper_units[paper.paper_id]
      ? 'model_reviewed' : 'needs_review');
    assert.equal(question.scheme_question_number, `${question.question_number}${question.part_label || ''}`);
    assert.equal(question.provenance.question_source_sha256, source.documents.question_paper.sha256);
    assert.equal(question.provenance.scheme_source_sha256, source.documents.mark_scheme.sha256);
    if (question.route) assert.ok(question.provenance.shared_rubric_regions.length);
    for (const assetName of [
      question.content.question_image_url, question.content.mark_scheme_image_url,
      question.context.full_question_image_url, ...(question.context.figures || []).map(figure => figure.image_url),
    ].filter(Boolean)) {
      const asset = catalog.assets[assetName.split('/').pop()];
      const bytes = Buffer.from(asset.base64, 'base64');
      assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
      assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
    }
  }
  papers.push(paper);
  questions.push(...paperQuestions);
}
const byId = new Map(questions.map(q => [q.question_id, q]));
const issues = validateBundle({ subject, papers, questions, questionsById: byId }, specIndex);
assert.equal(issues.some(issue => issue.level === 'error'), false, JSON.stringify(issues));
assert.equal(papers.filter(paper => paper.coverage_status === 'partial').length, 2);
linkGroups(byId, new Map(papers.map(paper => [paper.paper_id, paper])));
const chart = byId.get('OCR_H567_2021_NOVEMBER_01_Q03_b_U01');
assert.match(chart.context.figures[0].label, /Scatter diagram/);
assert.equal(chart.linked_group, undefined);
const corrections = byId.get('OCR_H567_2021_NOVEMBER_02_Q07_e_U01');
assert.equal(corrections.linked_group.question_ids.length, 2);
assert.equal(corrections.context.official_resources[0].kind, 'erratum');
if (reviewed.units) {
  for (const [suffix, question, labels] of [
    ['2023_JUNE_02', '7', ['e', 'f']],
    ['2024_JUNE_03', '3', ['a', 'b']],
    ['2025_JUNE_01', '26', ['a', 'b']],
  ]) {
    if (!reviewed.paper_units[`OCR_H567_${suffix}`]) continue;
    const prefix = `OCR_H567_${suffix}_Q${question.padStart(2, '0')}`;
    const ids = labels.map(label => `${prefix}_${label}_U01`);
    assert.deepEqual(byId.get(ids[1]).depends_on_question_ids, [ids[0]]);
    assert.deepEqual(byId.get(ids[1]).linked_group.question_ids, ids);
    assert.ok(questions.filter(unit => unit.question_id.startsWith(prefix) && !ids.includes(unit.question_id))
      .every(unit => !byId.get(unit.question_id).linked_group));
  }
  console.log(`H567 reviewed releases: ${reviewed.units} scored parts, ${Object.keys(reviewed.reports).length} integrated reports`);
}
const reportIndex = stageFile('data/imports/ocrpsychology/report-index-fragment.json');
assert.equal(Object.keys(reportIndex.papers).length, 12);
assert.equal(Object.values(reportIndex.papers).reduce((sum, report) => sum + report.sections, 0), 293);
if (!localPrivate) assert.equal(reportIndex.requires_source_review, true);
console.log(`H567: ${questions.length} staged candidates, 18 sources, all choose-two routes and 12 withheld parts reconciled`);

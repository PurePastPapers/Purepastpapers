// Validate the private stage without exposing it through the production indexes.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

import { validateBundle } from '../../js/data/schema.js';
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
  const catalog = stageFile(`data/ocrpsychology-assets/${paper.paper_id}.json`);
  for (const question of paperQuestions) {
    assert.equal(question.provenance.review_status, 'needs_review');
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
const reportIndex = stageFile('data/imports/ocrpsychology/report-index-fragment.json');
assert.equal(Object.keys(reportIndex.papers).length, 12);
assert.equal(Object.values(reportIndex.papers).reduce((sum, report) => sum + report.sections, 0), 293);
if (!localPrivate) assert.equal(reportIndex.requires_source_review, true);
console.log(`H567: ${questions.length} staged candidates, 18 sources, all choose-two routes and 12 withheld parts reconciled`);

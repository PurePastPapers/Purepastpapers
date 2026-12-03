import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {validateBundle} from '../js/data/schema.js';
import {buildTest} from '../js/engine/test-builder.js';
import {paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds} from '../js/engine/paper-choice.js';
import {createSpecIndex} from '../js/engine/spec-index.js';
import {sectionsFor} from '../js/engine/examiner-report.js';

const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url), 'utf8'));
const fragments = 'imports/aqaenglit/';
const {packs} = read(fragments + 'pack-index-fragment.json');
const {papers: reports} = read(fragments + 'report-index-fragment.json');
const subjects = read(fragments + 'catalogue-fragment.json');

function* selections(groups, previous = []) {
  if (previous.length === groups.length) {
    yield previous;
    return;
  }
  for (const [index] of groups[previous.length].options.entries()) {
    yield* selections(groups, [...previous, [index]]);
  }
}

test('AQA Literature A and B preserve scope, assets and every valid paper choice', () => {
  for (const subject of subjects) {
    const id = subject.subject_id;
    const spec = createSpecIndex();
    spec.add(read(`specs/${id}.json`));
    const records = packs.filter(pack => pack.subject_id === id).map(pack => read('packs/' + pack.file));
    const papers = records.flatMap(record => record.papers);
    const questions = records.flatMap(record => record.questions);
    const questionsById = new Map(questions.map(q => [q.question_id, q]));
    assert.equal(questionsById.size, questions.length);
    assert.ok(records.length >= 21);
    assert.deepEqual(validateBundle({subject, papers, questions, questionsById}, spec), []);
    for (const paper of papers) {
      const {paper_id: paperId} = paper;
      const assets = read(`aqaenglit-assets/${paperId}.json`).assets;
      const report = reports[paperId] && read('reports/' + reports[paperId].file);
      if (report) assert.equal(report.source_url, paper.examiner_report_url);
      for (const asset of Object.values(assets)) {
        const bytes = Buffer.from(asset.base64, 'base64');
        assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
        assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
      }
      for (const questionId of paper.question_ids) {
        const question = questionsById.get(questionId);
        assert.equal(question.qualification_code, paper.qualification_code);
        assert.equal(question.marks, 25);
        assert.equal(question.provenance.original_tariff_indices.length, 1);
        assert.ok(assets[question.content.question_image_url.split('/').at(-1)]);
        assert.ok(assets[question.content.mark_scheme_image_url.split('/').at(-1)]);
        assert.ok(question.scheme_pdf_pages.grid < question.scheme_pdf_pages.indicative);
        assert.ok(question.scheme_pdf_pages.indicative <= question.scheme_pdf_pages.end);
        assert.equal(question.scheme_question_number, question.question_number);
        if (question.context.required_stimulus_unavailable) assert.equal(question.include_in_custom_pool, false);
        if (report) for (const match of sectionsFor(question, report).matches) {
          assert.ok(match.section.targets.some(target => target.q === question.question_number));
          assert.ok(match.section.pages.every(page => page <= report.source_pages));
        }
      }
      const groups = paperChoiceGroups(paper);
      for (const choice of selections(groups)) {
        const selected = paperQuestionSelection(paper, groups, choice, questionsById);
        assert.equal(selected.length, 3);
        assert.equal(selected.reduce((marks, id) => marks + questionsById.get(id).marks, 0), 75);
        if (paper.qualification_code === '7712' && /\/2[AB]$/.test(paper.paper_code)) {
          assert.equal(new Set(selected.map(id => Math.floor((Number(questionsById.get(id).question_number) - 1) / 6))).size, 1);
        }
        assert.deepEqual(paperSessionQuestionIds(paper, selected, questionsById), paper.resources_only ? [] : selected);
      }
    }
    const pool = questions.filter(q => q.include_in_custom_pool);
    const custom = buildTest(pool, {minutes: 50, seed: 7712});
    assert.equal(custom.questions.length, 1);
    assert.equal(custom.total_marks, 25);
    assert.equal(custom.questions[0].subject_id, id);
  }
});

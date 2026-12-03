import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import { validateBundle } from '../js/data/schema.js';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { practiceAvailability, testPool } from '../js/engine/practice-modes.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const directory = '../data/imports/edexcelpolitics/';
const subject = read(directory + 'catalogue-fragment.json');
const packIndex = read(directory + 'pack-index-fragment.json').packs;
const reportIndex = read(directory + 'reports-index-fragment.json').papers;
const inventory = read(directory + 'source-inventory.json');
const assetHash = (bytes) => createHash('sha256').update(bytes).digest('hex');
const spec = createSpecIndex();
spec.add(read('../data/specs/' + subject.subject_id + '.json'));
const packs = packIndex.map(({ file }) => read('../data/packs/' + file));
const papers = packs.map(pack => pack.papers[0]);
const questions = packs.flatMap(pack => pack.questions);
const questionsById = new Map(questions.map(question => [question.question_id, question]));

function choices(options, count, offset = 0) {
  if (!count) return [[]];
  return options.slice(offset).flatMap((_, index) => {
    const value = index + offset;
    return choices(options, count - 1, value + 1).map(rest => [value, ...rest]);
  });
}

test('released 9PL0 papers and samples have complete schemed, selectable options', () => {
  assert.equal(papers.filter(paper => !paper.is_official_sample).length, 28);
  assert.equal(papers.filter(paper => paper.is_official_sample).length, 4);
  assert.equal(questions.length, 256);
  assert.equal(questionsById.size, 256);
  assert.deepEqual(validateBundle({ subject, papers, questions, questionsById }, spec), []);
  assert.deepEqual(practiceAvailability(subject, questions).modes, ['picker', 'timed_test']);
  assert.equal(testPool(questions, new Map(papers.map(paper => [paper.paper_id, paper]))).length, 256);
  for (const paper of papers) {
    const groups = paperChoiceGroups(paper);
    const combinations = groups.reduce((sets, { options, count }) =>
      sets.flatMap(set => choices(options, count).map(choice => [...set, choice])), [[]]);
    assert.equal(combinations.length, { '01': 8, '02': 40, '3A': 6, '3B': 6 }[paper.paper_code]);
    for (const selections of combinations) {
      const selected = paperQuestionSelection(paper, groups, selections, questionsById);
      assert.deepEqual(paperSessionQuestionIds(paper, selected, questionsById), selected);
      assert.equal(selected.reduce((sum, id) => sum + questionsById.get(id).marks, 0), 84);
    }
  }
});

test('booklet crops, split sample PDFs, report scopes and provenance resolve', () => {
  for (const pack of packs) {
    const [paper] = pack.papers;
    const { documents } = inventory.papers.find(row => row.paper_id === paper.paper_id);
    const images = read('../data/edexcelpolitics-assets/' + paper.paper_id + '.json').assets;
    assert.equal(Object.keys(images).length, pack.questions.length * 2);
    for (const question of pack.questions) {
      const { content, provenance } = question;
      assert.equal(provenance.question_source_sha256, documents.question_paper.sha256);
      assert.equal(provenance.scheme_source_sha256, documents.mark_scheme.sha256);
      for (const [url, checksum] of [[content.question_image_url, provenance.question_image_sha256],
                                     [content.mark_scheme_image_url, provenance.scheme_image_sha256]]) {
        const image = images[url.split('/').at(-1)];
        assert.equal(assetHash(Buffer.from(image.base64, 'base64')), checksum);
        assert.equal(image.sha256, checksum);
      }
      assert.equal(provenance.assessment_objective_marks.reduce((sum, mark) => sum + mark, 0), question.marks);
      assert.ok(provenance.scheme_indicative_regions.length);
      if (paper.resource_booklet_pdf_url && question.question_number === '1') {
        assert.ok(provenance.source_booklet_regions.length);
      }
    }
    if (paper.is_official_sample) {
      for (const pdf of [paper.full_paper_pdf_url, paper.full_mark_scheme_pdf_url, paper.resource_booklet_pdf_url].filter(Boolean)) {
        assert.equal(readFileSync(new URL('../' + pdf, import.meta.url)).subarray(0, 5).toString(), '%PDF-');
      }
    }
    const indexed = reportIndex[paper.paper_id];
    if (paper.is_official_sample) {
      assert.equal(indexed, undefined);
      continue;
    }
    assert.ok(indexed, paper.paper_id);
    assert.equal(paper.grade_boundaries.length, 6);
    for (const boundary of paper.grade_boundaries) {
      assert.equal(Math.ceil(boundary.min_percentage / 100 * 84), boundary.min_marks);
    }
    const report = read('../data/reports/' + indexed.file);
    assert.equal(report.source_url, paper.examiner_report_url);
    assert.equal(report.source_sha256, documents.examiner_report.sha256);
    for (const question of pack.questions) {
      const { matches } = sectionsFor(question, report);
      assert.ok(matches.length, question.question_id);
      for (const match of matches) {
        assert.ok(match.section.targets.some(target => target.q === question.question_number &&
          (!target.part || target.part === question.part_label)));
      }
    }
  }
});

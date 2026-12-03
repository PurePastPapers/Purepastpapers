import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import { validateBundle } from '../js/data/schema.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const read = filename => JSON.parse(readFileSync(new URL(`../${filename}`, import.meta.url), 'utf8'));
const slug = 'ocrpsychologynew';
const dir = `data/imports/${slug}`;

test('H569 remains a separate specimen qualification with exact choices and marked dependencies', () => {
  const incoming = read(`${dir}/inventory.json`);
  const subject = read(`${dir}/subject.json`);
  const index = read(`${dir}/pack-index-fragment.json`);
  const specIndex = createSpecIndex();
  specIndex.add(read(`data/specs/${subject.subject_id}.json`));
  assert.equal(subject.grade_policy, 'raw_marks_only');
  assert.equal(index.packs.length, 3);

  const papers = [];
  const questions = [];
  const counts = [];
  for (const { file } of index.packs) {
    const pack = read(`data/packs/${file}`);
    const [paper] = pack.papers;
    const source = incoming.papers.find(row => row.paper_id === paper.paper_id);
    assert.equal(paper.is_official_sample, true);
    assert.equal(paper.year, null);
    assert.equal(paper.qualification_code, 'H569');
    assert.equal(paper.total_marks, 80);
    const report = source.documents.examiner_report;
    assert.equal(report, undefined);

    const groups = paperChoiceGroups(paper);
    const byId = new Map(pack.questions.map(question => [question.question_id, question]));
    for (let option = 0; option < (groups[0]?.options.length || 1); option++) {
      const scored = paperQuestionSelection(paper, groups, groups.length ? [[option]] : [], byId);
      assert.deepEqual(paperSessionQuestionIds(paper, scored, byId), scored);
      assert.equal(scored.reduce((sum, id) => sum + byId.get(id).marks, 0), 80);
    }

    const catalogue = read(`data/${slug}-assets/${paper.paper_id}.json`);
    for (const q of pack.questions) {
      assert.equal(q.provenance.question_source_sha256, source.documents.question_paper.sha256);
      assert.equal(q.provenance.scheme_source_sha256, source.documents.mark_scheme.sha256);
      assert.equal(q.scheme_question_number, `${q.question_number}${q.part_label || ''}`);
      const images = [
        q.content.question_image_url, q.content.mark_scheme_image_url, q.context.full_question_image_url,
        ...(q.context.figures || []).map(figure => figure.image_url),
      ].filter(Boolean);
      for (const sourcePath of images) {
        const asset = catalogue.assets[sourcePath.split('/').pop()];
        const bytes = Buffer.from(asset.base64, 'base64');
        assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
        assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
      }
    }
    counts.push(pack.questions.length);
    questions.push(...pack.questions);
    papers.push(paper);
  }

  assert.deepEqual(counts, [34, 19, 23]);
  const questionsById = new Map(questions.map(q => [q.question_id, q]));
  assert.deepEqual(validateBundle({ subject, papers, questions, questionsById }, specIndex), []);
  linkGroups(questionsById, new Map(papers.map(paper => [paper.paper_id, paper])));
  const parts = ['a', 'b', 'c'].map(label => questionsById.get(`OCR_H569_SAMPLE_01_Q26_${label}_U01`));
  assert.equal(parts[0].linked_group, undefined);
  assert.deepEqual(parts[1].linked_group.question_ids, parts.slice(1).map(part => part.question_id));
  assert.equal(parts[2].linked_group.question_ids.length, 2);
  assert.ok(parts.every(part => part.context.full_question_image_url));
  assert.equal(parts[1].marks + parts[2].marks, 6);
  const independent = ['i', 'ii'].map(label => questionsById.get(`OCR_H569_SAMPLE_03_Q06_b_${label}_U01`));
  assert.ok(independent.every(part => !part.linked_group));
});

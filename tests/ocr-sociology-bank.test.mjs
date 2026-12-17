import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import test from 'node:test';

import { validateBundle } from '../js/data/schema.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const repo = new URL('../', import.meta.url);
const dataRoot = process.env.OCR_PREVIEW ? path.resolve(process.env.OCR_PREVIEW) : null;
const read = (file, preview = true) => JSON.parse(readFileSync(
  preview && dataRoot ? path.join(dataRoot, file) : new URL(file, repo), 'utf8',
));

for (const [slug, code, papersExpected, questionsExpected] of [
  ['ocrsociology', 'H580', 18, 180], ['ocrsociologynew', 'H583', 3, 30],
]) {
  test(`OCR Sociology ${code} publisher marks, scoped crops and option totals`, () => {
    const dir = `data/imports/${slug}`;
    const inventory = read(`${dir}/inventory.json`, false);
    const subject = read(`${dir}/subject.json`, false);
    const specIndex = createSpecIndex();
    specIndex.add(read(`data/specs/${subject.subject_id}.json`));
    const index = read(`${dir}/pack-index-fragment.json`);
    const reportIndex = read(`${dir}/report-index-fragment.json`);
    assert.equal(index.packs.length, papersExpected);
    assert.equal(Object.keys(reportIndex.papers).length, code === 'H580' ? 12 : 0);
    const papers = [];
    const questions = [];
    for (const entry of index.packs) {
      const pack = read(`data/packs/${entry.file}`);
      const [paper] = pack.papers;
      const source = inventory.papers.find(row => row.paper_id === paper.paper_id);
      assert.equal(paper.qualification_code, code);
      assert.equal(paper.is_official_sample, source.is_sample);
      assert.equal(paper.resources_only, false);
      const questionsById = new Map(pack.questions.map(q => [q.question_id, q]));
      const groups = paperChoiceGroups(paper);
      assert.equal(groups.length, ['01', '03'].includes(paper.paper_code) ? 1 : 0);
      for (let option = 0; option < (groups[0]?.options.length || 1); option++) {
        const ids = paperQuestionSelection(paper, groups, groups.length ? [[option]] : [], questionsById);
        const unavailable = new Set(['OCR_H580_2024_JUNE_01_Q02', 'OCR_H580_2024_JUNE_02_Q02', 'OCR_H580_2024_JUNE_02_Q04']);
        const blocked = ids.filter(id => unavailable.has(id));
        assert.deepEqual(ids.filter(id => questionsById.get(id).context?.required_stimulus_unavailable), blocked);
        const playable = paperSessionQuestionIds(paper, ids, questionsById);
        assert.equal(playable.length, blocked.length ? 0 : ids.length, paper.paper_id);
        assert.equal(ids.reduce((sum, id) => sum + questionsById.get(id).marks, 0), paper.total_marks);
        assert.equal(new Set(ids.map(id => questionsById.get(id).route).filter(Boolean)).size, groups.length);
      }
      const catalogue = read(`data/${slug}-assets/${paper.paper_id}.json`);
      for (const question of pack.questions) {
        const { provenance, context } = question;
        assert.equal(provenance.question_source_sha256, source.documents.question_paper.sha256);
        assert.equal(provenance.scheme_source_sha256, source.documents.mark_scheme.sha256);
        assert.equal(question.scheme_question_number, question.question_number);
        for (const region of [...provenance.source_regions, ...provenance.scheme_regions]) {
          const [left, top, right, bottom] = region.bbox;
          assert.ok(0 <= left && left < right && right <= 1);
          assert.ok(0 <= top && top < bottom && bottom <= 1);
        }
        if (code === 'H580' && question.route) assert.ok(provenance.shared_rubric_regions.length);
        const images = [question.content.question_image_url, question.content.mark_scheme_image_url,
          ...(context.figures || []).map(figure => figure.image_url)];
        for (const image of images) {
          const asset = catalogue.assets[image.split('/').pop()];
          const bytes = Buffer.from(asset.base64, 'base64');
          assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
          assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
        }
      }
      if (reportIndex.papers[paper.paper_id]) {
        const report = read(`data/reports/${reportIndex.papers[paper.paper_id].file}`);
        const numbers = new Set(pack.questions.map(q => q.question_number));
        assert.equal(report.source_sha256, source.documents.examiner_report.sha256);
        assert.ok(report.sections.length > 0);
        for (const section of report.sections) {
          assert.ok(section.pages.every(page => Number.isInteger(page) && page >= 1 && page <= report.source_pages));
          for (const target of section.targets) {
            for (const number of target.questions ?? [target.q]) assert.ok(numbers.has(number));
          }
        }
      }
      papers.push(paper);
      questions.push(...pack.questions);
    }
    assert.equal(questions.length, questionsExpected);
    const questionsById = new Map(questions.map(q => [q.question_id, q]));
    assert.deepEqual(validateBundle({ subject, papers, questions, questionsById }, specIndex), []);
  });
}

test('OCR combined sociology specimens follow their own current paper and scheme covers', () => {
  for (const [slug, code, component, pages, cover, starts] of [
    ['ocrsociologynew', 'H583', '01', 55, 7, [17, 18, 21, 26, 27, 30, 35, 36, 39, 44, 45, 48]],
    ['ocrsociology', 'H580', '03', 44, 8, [13, 15, 18, 21, 22, 23, 25, 26, 28, 30, 31, 32]],
  ]) {
    const id = 'OCR_' + code + '_SAMPLE_' + component;
    const inv = read('data/imports/' + slug + '/inventory.json');
    const { question_paper: qp, mark_scheme: ms } = inv.papers.find(p => p.paper_id === id).documents;
    assert.equal(qp.sha256, ms.sha256);
    assert.equal(qp.pages, pages);
    assert.equal(ms.cover_page, cover);
    const pack = read('data/packs/' + slug + '/' + id + '.json');
    const archive = read('data/imports/' + slug + '/archive-fragment.json').find(p => p.paper_id === id);
    const catalogue = read('data/papers/' + inv.subject_id + '.json', false).find(p => p.paper_id === id);
    for (const paper of [pack.papers[0], archive, catalogue]) {
      assert.equal(paper.full_mark_scheme_pdf_url, ms.url + '#page=' + cover);
    }
    assert.deepEqual(pack.questions.map(q => q.provenance.scheme_regions[0].page), starts);
  }
});

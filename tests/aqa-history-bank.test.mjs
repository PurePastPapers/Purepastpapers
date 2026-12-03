import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { scopeOf, scopeSpec, paperInScope } from '../js/engine/module-routes.js';
import { canSitPaper, paperChoiceGroups, paperQuestionSelection } from '../js/engine/paper-choice.js';
import { validateBundle } from '../js/data/schema.js';

const read = path => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url)));
const slug = 'aqahist';
const subject = read(`imports/${slug}/subject-registry-fragment.json`);
const spec = read(`specs/${subject.subject_id}.json`);
const inventory = read(`imports/${slug}/assessment-inventory.json`);
const index = read(`imports/${slug}/pack-index-fragment.json`);
const reports = read(`imports/${slug}/report-index-fragment.json`);

test('7042 route choices keep the two selected official options and enforce AQA pairing rules', () => {
  const modules = subject.module_routes.modules;
  const routes = subject.module_routes.routes['7042'];
  assert.equal(modules.length, 30);
  assert.equal(routes.length, 99);
  const britishOptions = new Set('1C 1D 1F 1G 1J 2A 2B 2D 2E 2M 2S'.split(' '));
  assert.equal(new Set(routes.map(route => route.code)).size, routes.length);
  for (const { modules: options } of routes) {
    assert.match(options[0], /^1[A-L]$/);
    assert.match(options[1], /^2[A-T]$/);
    assert.equal(options.filter(option => britishOptions.has(option)).length, 1);
  }
  assert.ok(!routes.some(route => ['1C+2C', '1D+2F'].includes(route.code)));
  assert.equal(spec.sections.flatMap(section => section.topics.flatMap(topic => topic.points)).length, 720);
  const scope = scopeOf(subject, { levels: ['7042'], routes: { 7042: '1A+2A' } });
  assert.deepEqual(scopeSpec(spec, scope).sections.map(section => section.code), ['1A', '2A']);
  assert.ok(paperInScope({ qualification_code: '7042', module_ids: ['1A'] }, scope));
  assert.ok(!paperInScope({ qualification_code: '7042', module_ids: ['1C'] }, scope));
  assert.equal(inventory.non_exam_assessment.written_exam, false);
  assert.equal(inventory.non_exam_assessment.marks, 40);
});

test('every verified 7042 paper preserves tariffs, selectable essays, scope, assets and feedback identity', () => {
  const specIndex = createSpecIndex();
  specIndex.add(spec);
  const archived = new Map(inventory.papers.map(paper => [paper.paper_id, paper]));
  const papers = [];
  const questions = [];
  let partial = 0;
  for (const { file } of index.packs) {
    const pack = read(`packs/${file}`);
    const [paper] = pack.papers;
    const source = archived.get(paper.paper_id);
    const { assets } = read(`${slug}-assets/${paper.paper_id}.json`);
    const byId = new Map(pack.questions.map(unit => [unit.question_id, unit]));
    assert.equal(source.status, 'verified');
    assert.equal(paper.full_paper_pdf_url, source.question_paper.url);
    assert.equal(paper.full_mark_scheme_pdf_url, source.mark_scheme.url);
    assert.ok(!paper.is_sample && !paper.is_as);
    assert.equal(paper.total_marks, 80);
    assert.equal(paper.duration_minutes, 150);
    assert.equal(paper.is_official_sample, !source.year);
    assert.deepEqual(pack.questions.map(q => q.marks), source.excluded_questions.length ? [25, 25, 25] : [30, 25, 25, 25]);
    assert.equal(new Set(pack.questions.map(question => question.parent_question_id)).size, pack.questions.length);
    const groups = paperChoiceGroups(paper);
    assert.equal(groups.length, 1);
    assert.equal(groups[0].options.length, 3);
    assert.equal(groups[0].count, 2);
    assert.equal(paperQuestionSelection(paper, groups, [[0]], byId), null);
    for (const selected of [[0, 1], [0, 2], [1, 2]]) {
      const ids = paperQuestionSelection(paper, groups, [selected], byId);
      assert.equal(ids.reduce((marks, id) => marks + byId.get(id).marks, 0), source.available_marks);
    }
    if (source.excluded_questions.length) {
      assert.equal(paper.available_marks, 50);
      assert.ok(!canSitPaper(paper, { hasPaperPdf: true, hasQuestions: true }));
      partial++;
    } else {
      assert.ok(canSitPaper(paper, { hasPaperPdf: true, hasQuestions: true }));
    }
    const counted = new Set();
    for (const unit of pack.questions) {
      assert.equal(unit.module_id, source.option);
      assert.equal(unit.provenance.question_source_sha256, source.question_paper.sha256);
      assert.equal(unit.provenance.scheme_source_sha256, source.mark_scheme.sha256);
      assert.ok(unit.primary_spec_points.every(id => specIndex.lineage(id).at(-1)?.code === source.option));
      assert.ok(unit.provenance.scheme_levels_regions.length && unit.provenance.scheme_indicative_regions.length);
      assert.equal(Boolean(unit.context.stem_image_url), unit.question_number === '01');
      for (const path of [unit.context.stem_image_url, unit.content.question_image_url, unit.content.mark_scheme_image_url]) {
        if (!path) continue;
        const name = path.split('/').at(-1);
        const asset = assets[name];
        const raw = Buffer.from(asset.base64, 'base64');
        assert.equal(raw.subarray(8, 12).toString(), 'WEBP');
        assert.equal(createHash('sha256').update(raw).digest('hex'), asset.sha256);
        counted.add(name);
      }
    }
    assert.equal(counted.size, Object.keys(assets).length);
    if (reports.papers[paper.paper_id]) {
      const report = read(`reports/${reports.papers[paper.paper_id].file}`);
      assert.equal(report.source_sha256, source.examiner_report.sha256);
      assert.equal(report.source_url, paper.examiner_report_url);
      assert.ok(report.sections.every(section => section.targets.every(({ q }) => pack.questions.some(unit => Number(unit.question_number) === Number(q)))));
      assert.ok(report.sections.every(section => section.pages.every(page => page > 1 && page <= report.source_pages)));
    }
    papers.push(paper);
    questions.push(...pack.questions);
  }
  assert.equal(archived.size, 231);
  assert.equal(papers.length, archived.size);
  assert.equal(questions.length, 827);
  assert.equal(partial, 97);
  assert.equal(papers.find(paper => paper.paper_id === 'AQA_7042_2025_JUNE_1LR').official_paper_code, '7042/1LR');
  assert.deepEqual(validateBundle({ subject, papers, questions, questionsById: new Map(questions.map(q => [q.question_id, q])) }, specIndex).filter(issue => issue.level === 'error'), []);
});

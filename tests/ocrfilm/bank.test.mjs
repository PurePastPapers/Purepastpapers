import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { validatePaper, validateQuestion } from '../../js/data/schema.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
import { practiceAvailability, testPool } from '../../js/engine/practice-modes.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';

const read = path => JSON.parse(readFileSync(new URL(`../../data/${path}`, import.meta.url)));
const sid = 'OCR_ALEVEL_FILM_H410';
const art = 'OCR_ALEVEL_ART_H601';
const inventory = read('imports/ocrfilm/inventory.json');
const packIndex = read('imports/ocrfilm/pack-index-fragment.json');
const reportIndex = read('imports/ocrfilm/report-index-fragment.json');
const [subject] = read('imports/ocrfilm/catalogue-fragment.json');
const spec = createSpecIndex();
spec.add(read(`specs/${sid}.json`));
const packs = packIndex.map(({ file }) => read(`packs/${file}`));
const papersById = new Map(packs.flatMap(pack => pack.papers).map(paper => [paper.paper_id, paper]));
const questions = packs.flatMap(pack => pack.questions);
const digest = data => createHash('sha256').update(data).digest('hex');
const choicesOf = ([group, ...rest]) => group
  ? group.options.flatMap((_, index) => choicesOf(rest).map(choices => [[index], ...choices]))
  : [[]];

test('the ten verified written components and three samples are available without demo records', () => {
  assert.equal(packs.length, 13);
  assert.equal(packs.filter(pack => pack.papers[0].is_official_sample).length, 3);
  assert.deepEqual([...papersById.keys()], inventory.papers.map(paper => paper.paper_id));
  assert.equal(questions.filter(q => !q.is_official_sample).length, 85);
  assert.equal(questions.filter(q => q.is_official_sample).length, 27);
  assert.equal(new Set(questions.map(q => q.question_id)).size, 112);
  assert.equal(testPool(questions, papersById).length, questions.length);
  assert.deepEqual(practiceAvailability(subject, questions).modes, ['individual', 'timed_test']);
  assert.deepEqual(read(`papers/${sid}.json`), []);
  assert.deepEqual(read(`questions/${sid}.json`), []);
});

test('all printed Film choice routes total 105 marks and required media is packaged', () => {
  for (const { papers: [paper], questions: units } of packs) {
    const byId = new Map(units.map(q => [q.question_id, q]));
    const groups = paperChoiceGroups(paper);
    const history = paper.paper_code === '01';
    assert.equal(paper.duration_minutes, 120);
    assert.equal(paper.total_marks, 105);
    assert.equal(paper.spec_code, 'H410');
    assert.equal(paper.level, 'A-Level');
    assert.deepEqual(validatePaper(paper, { questionsById: byId, subjectId: sid }), []);
    const routes = choicesOf(groups);
    assert.equal(routes.length, history ? 4 : 24);
    for (const route of routes) {
      const selected = paperQuestionSelection(paper, groups, route, byId);
      assert.equal(selected.length, history ? 5 : 3);
      assert.equal(selected.reduce((marks, id) => marks + byId.get(id).marks, 0), 105);
      assert.deepEqual(paperSessionQuestionIds(paper, selected, byId), selected);
    }
    const { assets } = read(`ocrfilm-assets/${paper.paper_id}.json`);
    const used = new Set();
    for (const [i, question] of units.entries()) {
      assert.deepEqual(validateQuestion(question, { specIndex: spec, paperIds: new Set([paper.paper_id]), subjectId: sid }), []);
      assert.equal(question.question_number, String(i + 1));
      assert.equal(question.part_label, undefined);
      assert.equal(question.depends_on_question_ids, undefined);
      assert.match(question.context.full_question_pdf_url, /^https:\/\/www\.ocr\.org\.uk\/Images\/[\w-]+\.pdf#page=\d+$/);
      assert.equal(question.context.official_resources[0].kind, 'set_film_pdf');
      const { provenance: source, context, content } = question;
      const indicative = source.scheme_indicative_regions;
      const grid = source.scheme_grid_regions;
      assert.ok(indicative.length && grid.length);
      assert.equal(context.mark_scheme_resources[0].url, source.scheme_source_url);
      assert.match(context.mark_scheme_resources[1].url, new RegExp(`#page=${grid[0].page}$`));
      const last = indicative.at(-1);
      const next = units[i + 1]?.provenance.scheme_indicative_regions[0];
      if (next) assert(last.page < next.page || last.page === next.page && last.bbox[3] <= next.bbox[1], question.question_id);
      for (const url of [content.question_image_url, content.mark_scheme_image_url, context.stem_image_url]) {
        assert.ok(url.startsWith(`assets/ocrfilm/${paper.paper_id}/`));
        const name = url.split('/').at(-1);
        if (used.has(name)) continue;
        used.add(name);
        const asset = assets[name];
        const data = Buffer.from(asset.base64, 'base64');
        assert.equal(data.toString('ascii', 8, 12), 'WEBP', url);
        assert.equal(digest(data), asset.sha256, url);
        assert.ok(asset.width > 450 && asset.height > 15, url);
      }
    }
    assert.deepEqual([...used].sort(), Object.keys(assets).sort());
  }
});

test('earlier and revised set-film scopes use their own original sources and paper choices', () => {
  const get = id => packs.find(pack => pack.papers[0].paper_id === `OCR_H410_${id}`);
  const earlier = get('SAM_TO2027_02');
  const revised = get('SAM_FROM2028_02');
  assert.equal(earlier.papers[0].source_scope, 'sample_assessed_through_2027');
  assert.equal(revised.papers[0].source_scope, 'sample_first_assessed_2028');
  for (const index of [0, 4, 6, 8]) {
    const digestFor = ({ papers: [paper], questions: units }) => {
      const name = units[index].context.stem_image_url.split('/').at(-1);
      return read(`ocrfilm-assets/${paper.paper_id}.json`).assets[name].sha256;
    };
    assert.notEqual(digestFor(earlier), digestFor(revised));
  }
  assert.equal(get('2022_JUNE_01').papers[0].source_scope, 'historical_silent_era_list');
  assert.equal(get('2023_JUNE_01').papers[0].source_scope, 'wings_silent_era_list');
});

test('examiner headings reach only the printed questions and report scope is honest', () => {
  assert.equal(Object.keys(reportIndex).length, 8);
  let mapped = 0;
  for (const [paperId, entry] of Object.entries(reportIndex)) {
    const report = read(`reports/${entry.file}`);
    const paper = papersById.get(paperId);
    assert.equal(report.source_url, paper.examiner_report_url);
    assert.equal(entry.sections, report.sections.length);
    assert.equal(entry.source_kind, report.source_kind);
    assert.equal(new Set(report.sections.map(section => section.id)).size, report.sections.length);
    for (const q of questions.filter(unit => unit.paper_id === paperId)) {
      const { matches } = sectionsFor(q, report);
      const specific = matches.filter(({ relation }) => relation === 'whole');
      assert.equal(specific.length, 1);
      assert.equal(specific[0].section.targets[0].q, q.question_number);
      assert.ok(specific[0].section.paras.length);
      assert.doesNotMatch(specific[0].section.paras.map(p => p.t).join(' '), /Supporting you|^Need to get in touch|© Cambridge OCR/);
      mapped++;
    }
  }
  assert.equal(mapped, 68);
  for (const paper of papersById.values()) {
    if (paper.is_official_sample || paper.year === 2021) assert.equal(paper.examiner_report_url, undefined);
  }
});

test('Fine Art uses only its official non-exam components and released resources', () => {
  const [catalogue] = read('imports/ocrfineart/catalogue-fragment.json');
  const assessment = read('imports/ocrfineart/assessment-resources.json');
  assert.equal(catalogue.has_written_exam, false);
  assert.equal(assessment.written_paper_count, 0);
  assert.equal(assessment.scored_question_count, 0);
  assert.deepEqual(assessment.components.map(c => [c.code, c.weight_percent]), [['H601/01', 60], ['H601/02', 40]]);
  assert.equal(assessment.components[1].supervised_hours, 15);
  assert.deepEqual(catalogue.assessment_references, assessment.resources.map(({ label, url }) => ({ label, url })));
  assert.equal(new Set(assessment.resources.map(r => r.url)).size, 13);
  assert.ok(assessment.resources.every(r => r.url.startsWith('https://www.ocr.org.uk/Images/')));
  assert.deepEqual(practiceAvailability(catalogue, []).modes, []);
  assert.deepEqual(read(`questions/${art}.json`), []);
  assert.deepEqual(read(`papers/${art}.json`), []);
});

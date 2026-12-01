import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

const read = path => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const audit = read('data/imports/reports/aqa-gap-source-audit.json');
const packs = read('data/packs/index.json').packs;
const samplePaper = 'AQA_8700_SPEC2026_P1';

function fixtures(slug, paperId) {
  const file = `${slug}/${paperId}.json`;
  return {
    report: read(`data/reports/${file}`),
    questions: read(`data/packs/${file}`).questions,
  };
}

function pagesFor(question, report) {
  return [...new Set(sectionsFor(question, report).matches.flatMap(({ section }) => section.pages))].sort((a, b) => a - b);
}

test('verified AQA links match the active booklet and carry page bounds and source provenance', () => {
  for (const { file } of packs) {
    const paperId = file.split('/').at(-1).replace('.json', '');
    const source = audit.papers[paperId];
    if (source?.status !== 'verified_published') continue;

    const { papers, questions } = read(`data/packs/${file}`);
    const paper = papers.find(entry => entry.paper_id === paperId);
    const report = read(`data/reports/${file}`);
    assert.equal(report.paper_id, paperId);
    assert.equal(report.subject_id, paper.subject_id);
    assert.equal(report.source_url, source.source_url);
    assert.equal(report.source_sha256, source.source_sha256);
    assert.equal(report.coverage_status, 'page_only');
    assert.ok(report.sections.length > 0, paperId);
    assert.equal(report.general.paras.length, 0);
    for (const section of report.sections) {
      assert.equal(section.paras.length, 0);
      assert.ok(section.pages.length > 0);
      const responsePages = (section.figures || []).flatMap(figure => figure.pages);
      assert.ok([...section.pages, ...responsePages].every(page => Number.isInteger(page) && page > 0 && page <= report.source_pages), `${paperId} ${section.id}`);
      assert.ok(questions.some(question => sectionsFor(question, { ...report, sections: [section] }).matches.length), `${paperId} ${section.id}`);
    }
  }
});

test('the geography November 2021 report misprint follows the city-growth prompt', () => {
  const { report, questions } = fixtures('gcsegeog', 'AQA_8035_2021_NOVEMBER_02');
  const byPart = part => questions.find(question => question.part_label === part);

  assert.deepEqual(pagesFor(byPart('1.11'), report), [4]);
  assert.deepEqual(pagesFor(byPart('1.10'), report), []);
  const related = sectionsFor(byPart('4.5'), report).matches.find(({ section }) => section.targets.length === 3);
  assert.deepEqual(related.section.targets.map(target => target.part), ['4.5', '5.5', '6.5']);
  assert.ok(!sectionsFor(byPart('4.4'), report).matches.some(({ section }) => section.id === related.section.id));
});

test('Psychology links stay within the route and booklet variant', () => {
  const paperId = 'AQA_7182_2024_JUNE_03';
  const { report, questions } = fixtures('psychology', paperId);
  const question = questions.find(unit => unit.route && pagesFor(unit, report).length);
  assert.ok(question, 'optional topic question has an official page link');
  assert.deepEqual(pagesFor({ ...question, route: 'unrelated route' }, report), []);
  assert.deepEqual(pagesFor({ ...question, paper_id: 'AQA_7182_2020_NOVEMBER_03' }, report), []);
  assert.equal(audit.papers.AQA_7182_2020_NOVEMBER_03.official_component, '7182/3R');
});

test('GCSE Psychology decimal pairs keep the distinct printed question links', () => {
  const { report, questions } = fixtures('gcsepsych', 'AQA_8182_2025_JUNE_P1');
  const paired = questions.find(question => question.question_number === '9.2–9.3');
  const exact = sectionsFor(paired, report).matches.find(({ section }) => section.id === 'q-9.2');
  assert.equal(exact.relation, 'own');
  assert.deepEqual(exact.section.targets.map(target => target.part), ['9.2']);
  assert.deepEqual(exact.section.pages, [6]);
  const first = questions.find(question => question.question_number === '9.1');
  assert.deepEqual(pagesFor(first, report), [4]);
  assert.ok(!sectionsFor(first, report).matches.some(({ section }) => section.id === 'q-9.2'));
});

test('AQA English specimen keeps sample answer commentary distinct from an exam report', () => {
  const { report, questions } = fixtures('gcseenglang', samplePaper);
  const byNumber = number => questions.find(question => question.question_number === number);
  assert.equal(report.source_kind, 'sample_commentary');
  assert.deepEqual(pagesFor(byNumber('3'), report), [8]);
  assert.deepEqual(pagesFor(byNumber('2'), report), []);
  assert.deepEqual(report.verified_undiscussed_question_ids, [byNumber('2').question_id]);
});

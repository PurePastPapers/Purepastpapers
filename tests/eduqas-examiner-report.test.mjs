import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import test from 'node:test';
import { groupSections, pageLink, sectionsFor } from '../js/engine/examiner-report.js';

const load = (file) => JSON.parse(readFileSync(new URL(`../${file}`, import.meta.url)));
const audit = load('data/imports/reports/eduqas-source-audit.json');
const reportAndPack = (paperId) => {
  const { bank } = audit.papers[paperId];
  return {
    report: load(`data/reports/${bank}/${paperId}.json`),
    questions: load(`data/packs/${bank}/${paperId}.json`).questions,
  };
};
const find = (questions, questionNumber, label) => questions.find(
  (question) => question.question_number === questionNumber && (!label || question.part_label === label),
);

test('Eduqas reviewed page links match their active scored units and original PDF page ranges', () => {
  for (const [paperId, source] of Object.entries(audit.papers)) {
    const pack = load(`data/packs/${source.bank}/${paperId}.json`);
    assert.equal(pack.questions.length, source.scored_units, paperId);
    if (source.status !== 'verified_published') continue;
    const { report, questions } = reportAndPack(paperId);
    assert.equal(report.coverage_status, 'page_only', paperId);
    assert.equal(report.source_url, source.source_url, paperId);
    assert.equal(report.source_sha256, source.source_sha256, paperId);
    for (const section of report.sections) {
      assert.ok(section.pages.every((page) => page >= source.component_pages[0] && page <= source.component_pages[1]));
      assert.deepEqual(section.paras, [], `${paperId} ${section.heading}`);
      assert.ok(questions.some((question) => sectionsFor(question, report).matches.some(
        (match) => match.section === section,
      )), `${paperId} ${section.heading}`);
    }
  }
});

test('Film questions distinguish shared section feedback and matching decimal labels across components', () => {
  const first = reportAndPack('EDUQAS_A670QS_2020_AUTUMN_C1');
  const second = reportAndPack('EDUQAS_A670QS_2020_AUTUMN_C2');
  const q31 = find(first.questions, '3.1');
  const q32 = find(first.questions, '3.2');
  assert.equal(sectionsFor(q31, first.report).scope, 'full_question');
  assert.equal(sectionsFor(q32, first.report).scope, 'section');
  const exact = sectionsFor(find(second.questions, '1.2'), second.report).matches;
  assert.equal(pageLink(second.report.source_url, exact.at(-1).section.pages[0]), `${second.report.source_url}#page=6`);
  assert.equal(sectionsFor(q31, second.report).scope, 'none');
});

test('Drama routes only share their own slot, live theatre section or A-level part feedback', () => {
  const { report, questions } = reportAndPack('EDUQAS_C690QS_2025_JUNE_C3');
  const macbeth = sectionsFor(find(questions, '1.1–1.5'), report);
  const design = sectionsFor(find(questions, '8.1'), report);
  assert.equal(macbeth.scope, 'part');
  assert.equal(macbeth.matches.length, 5);
  assert.equal(design.matches.at(-1).section.pages[0], 15);
  assert.ok(design.matches.every(({ section }) => !section.heading.startsWith('Section A')));
  assert.ok(macbeth.matches.every(({ section }) => !section.heading.startsWith('Section B')));
  const level = reportAndPack('EDUQAS_A690QS_2025_JUNE_C3');
  const savedA = find(level.questions, '1(a)');
  const savedB = find(level.questions, '1(b)');
  const racingA = find(level.questions, '3(a)');
  const oneA = sectionsFor(savedA, level.report).matches.at(-1).section;
  const oneB = sectionsFor(savedB, level.report).matches.at(-1).section;
  assert.equal(oneA.pages[0], 16);
  assert.equal(oneB.pages[0], 17);
  assert.equal(sectionsFor(racingA, level.report).matches.at(-1).section, oneA);
});

test('2022 English Literature split booklets select the published route and preserve section boundaries', () => {
  const prose = reportAndPack('EDUQAS_C720QS_2022_SUMMER_C1B');
  const poetry = reportAndPack('EDUQAS_C720QS_2022_SUMMER_C2C');
  assert.equal(sectionsFor(find(prose.questions, '8'), prose.report).matches[0].section.pages[0], 18);
  assert.equal(sectionsFor(find(poetry.questions, '3.2'), poetry.report).matches[0].section.pages[0], 32);
  assert.equal(sectionsFor(find(prose.questions, '8'), poetry.report).scope, 'none');
  assert.equal(sectionsFor({ ...find(prose.questions, '8'), route: 'C19' }, prose.report).scope, 'none');
});

test('Food linked letter parts retain their own nested report pages', () => {
  const { report, questions } = reportAndPack('EDUQAS_C560P1_2023_JUNE_C1');
  const first = find(questions, '1', '(b)');
  const second = find(questions, '1', '(c)');
  const matches = groupSections([first, second], report);
  assert.deepEqual(matches.perPart.get(first.question_id).matches.map(({ section }) => section.pages[0]), [3]);
  assert.deepEqual(matches.perPart.get(second.question_id).matches.map(({ section }) => section.pages[0]), [3, 3, 4]);
});

test('2025 Film component 2 keeps question continuations with their own option', () => {
  const { report, questions } = reportAndPack('EDUQAS_A670QS_2025_JUNE_C2');
  for (const [label, pages] of [
    ['2.1', [19, 20, 21]], ['2.2', [21, 22]], ['3.1', [22, 23]], ['3.2', [23, 24]],
    ['4.1', [24, 25]], ['4.2', [26]],
  ]) {
    const result = sectionsFor(find(questions, label), report);
    assert.deepEqual(result.matches.map(({ section }) => section.pages), [pages], label);
  }
});

test('2025 Literature keeps the unseen comparison continuation on its own question', () => {
  const { report, questions } = reportAndPack('EDUQAS_C720QS_2025_SUMMER_C2');
  assert.deepEqual(sectionsFor(find(questions, '3.1'), report).matches[0].section.pages, [30]);
  assert.deepEqual(sectionsFor(find(questions, '3.2'), report).matches[0].section.pages, [30, 31]);
});

test('2024 Food preserves individually discussed Roman-numeral tasks within the linked card', () => {
  const { report, questions } = reportAndPack('EDUQAS_C560P1_2024_JUNE_C1');
  const { matches } = sectionsFor(find(questions, '6', '(a)'), report);
  assert.deepEqual(matches.map(({ section }) => section.heading), [
    'Question 6(a)(i)', 'Question 6(a)(ii)(I)', 'Question 6(a)(ii)(II)', 'Question 6(a)(iii)', 'Question 6(a)(iv)',
  ]);
});

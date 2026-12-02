import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor } from '../js/engine/examiner-report.js';

const read = (path) => JSON.parse(readFileSync(new URL(`../data/${path}`, import.meta.url), 'utf8'));

function paper(bank, paperId) {
  const report = read(`reports/${bank}/${paperId}.json`);
  const { questions } = read(`packs/${bank}/${paperId}.json`);
  const unit = (suffix) => {
    const question = questions.find(({ question_id: id }) => id === `${paperId}_${suffix}`);
    assert.ok(question, `${paperId}_${suffix}`);
    return question;
  };
  return { report, unit, feedback: (suffix) => sectionsFor(unit(suffix), report) };
}

test('GCSE Geography assigns misprinted candidate examples to the booklet parts', () => {
  const { feedback } = paper('gcsegeog', 'AQA_8035_2024_JUNE_01');
  for (const [question, longerPage] of [['04', 13], ['05', 15]]) {
    const { section: shorter } = feedback(`Q${question}_P04`).matches.find(({ relation }) => relation === 'own');
    assert.deepEqual(shorter.pages, [11]);
    assert.deepEqual(shorter.figures, [{ kind: 'candidate_response', pages: [11] }]);
    const { section: longer } = feedback(`Q${question}_P05`).matches.find(({ relation }) => relation === 'own');
    assert.deepEqual(longer.pages, [longerPage]);
  }
});

test('GCSE Geography identifies shared parts, sections and unrelated options', () => {
  const autumn = paper('gcsegeog', 'AQA_8035_2021_NOVEMBER_02');
  const group = autumn.feedback('Q04_P02').matches[0].section;
  assert.deepEqual(group.pages, [4]);
  assert.equal(group, autumn.feedback('Q05_P02').matches[0].section);
  assert.equal(group, autumn.feedback('Q06_P02').matches[0].section);
  assert.equal(autumn.feedback('Q04_P03').scope, 'none');

  const summer = paper('gcsegeog', 'AQA_8035_2024_JUNE_03');
  assert.equal(summer.feedback('Q01_P01').scope, 'section');
  assert.deepEqual(summer.feedback('Q01_P01').matches[0].section.pages, [3]);
  assert.equal(summer.feedback('Q04_P11').matches[0].section.id, 'section-b');
  assert.equal(sectionsFor(summer.unit('Q01_P01'), autumn.report).scope, 'none');
});

test('AQA Psychology confirms the first schizophrenia item and limits no-comment status to verified IDs', () => {
  const aLevel = paper('psychology', 'AQA_7182_2022_JUNE_03');
  assert.deepEqual(aLevel.feedback('Q13_P00').matches[0].section.pages, [4]);

  const gcse = paper('gcsepsych', 'AQA_8182_2025_JUNE_P1');
  const missing = gcse.unit('Q4_2');
  assert.ok(gcse.report.verified_undiscussed_question_ids.includes(missing.question_id));
  assert.equal(gcse.feedback('Q4_2').scope, 'none');
  assert.ok(gcse.feedback('Q4_3').matches.length);
  assert.equal(gcse.report.verified_undiscussed_question_ids.includes(gcse.unit('Q4_3').question_id), false);
});

test('GCSE Geography distinguishes recovered narrative and named section feedback from verified omissions', () => {
  const autumn = paper('gcsegeog', 'AQA_8035_2021_NOVEMBER_02');
  assert.deepEqual(autumn.feedback('Q02_P01').matches[0].section.pages, [3]);
  assert.ok(autumn.report.verified_undiscussed_question_ids.includes(autumn.unit('Q02_P04').question_id));
  assert.ok(!autumn.report.verified_undiscussed_question_ids.includes(autumn.unit('Q01_P09').question_id));

  const summer = paper('gcsegeog', 'AQA_8035_2025_JUNE_01');
  assert.equal(summer.feedback('Q05_P02').scope, 'section');
  assert.equal(summer.feedback('Q05_P02').matches[0].section.id, 'section-c');
  assert.ok(summer.report.verified_undiscussed_question_ids.includes(summer.unit('Q02_P07').question_id));
});

test('archived GCSE Psychology reports keep all reviewed June 2019 question scopes', () => {
  const index = read('reports/index.json');
  const published = [
    ['P1', 10, { Q01: 4, Q02: 4, Q03: 4, Q04_P1: 4, Q04_P2: 4, Q05: 5, Q06: 5, Q07: 5, Q08: 5, Q09: 5, Q10: 5 }, []],
    ['P2', 9, { Q02_P1: 4, Q02_P2: 4, Q03: 4, Q04: 4, Q05_P1: 4, Q05_P2: 5, Q05_P3: 5, Q07: 5 },
      ['Q01_P1', 'Q01_P2', 'Q01_P3', 'Q06']],
  ];
  for (const [component, pageCount, expectedPages, omitted] of published) {
    const paperId = `AQA_8182_2019_JUNE_${component}`;
    const { report, unit, feedback } = paper('gcsepsych', paperId);
    assert.equal(report.source_pages, pageCount);
    assert.equal(report.source_host, 'public_archive');
    assert.equal(index.papers[paperId].source_host, 'public_archive');
    assert.equal(index.papers[paperId].source_url, report.source_url);
    assert.ok(report.sections.every(section => !section.paras.length && !section.figures.length));
    assert.deepEqual(report.general.pages, [3]);
    for (const [id, page] of Object.entries(expectedPages)) {
      const { matches } = feedback(id);
      assert.equal(matches.length, 1);
      assert.equal(matches[0].section.heading, `Question ${unit(id).question_number}`);
      assert.equal(matches[0].relation, 'whole');
      assert.deepEqual(matches[0].section.pages, [page]);
    }
    assert.deepEqual(report.verified_undiscussed_question_ids || [], omitted.map(id => `${paperId}_${id}`));
    for (const id of omitted) assert.equal(feedback(id).scope, 'none');
  }
});

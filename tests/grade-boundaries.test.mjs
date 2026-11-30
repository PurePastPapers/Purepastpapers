// Board-backed grades from exact raw thresholds (audit lane 4).
import test from 'node:test';
import assert from 'node:assert/strict';

import { boundaryMarks, paperGrade, GRADE_BASIS } from '../js/engine/analytics.js';
import { boundaryIssues } from '../js/engine/grades.js';
import { validatePaper } from '../js/data/schema.js';

const source = (extra) => ({ kind: 'component', board: 'Pearson Edexcel', series: 'June 2024', max_marks: 75, url: 'https://example.org/gb.pdf', document: 'June 2024 boundaries', page: 1, ...extra });

// Fixture IDs handed to lane 3 (student views) for integration tests.
export const FIXTURES = {
  ALEVEL_75: {
    paper_id: 'FIXTURE_ALEVEL_75', board: 'Edexcel', total_marks: 75, year: 2024, series: 'June', qualification_code: '9FM0', official_paper_code: '9FM0/01',
    grade_boundaries: [{ grade: 'A*', raw_mark: 61 }, { grade: 'A', raw_mark: 51 }, { grade: 'B', raw_mark: 42 }, { grade: 'C', raw_mark: 33 }, { grade: 'D', raw_mark: 25 }, { grade: 'E', raw_mark: 17 }],
    grade_boundary_source: source({ qualification_code: '9FM0', component_code: '9FM0/01', grades: ['A*', 'A', 'B', 'C', 'D', 'E'] }),
  },
  GCSE_90_HIGHER: {
    paper_id: 'FIXTURE_GCSE_90_H', board: 'AQA', total_marks: 90, tier: 'Higher', year: 2024, series: 'June', spec_code: '8300', official_paper_code: '8300/1H',
    grade_boundaries: [{ grade: '9', raw_mark: 79 }, { grade: '8', raw_mark: 70 }, { grade: '7', raw_mark: 61 }, { grade: '6', raw_mark: 49 }, { grade: '5', raw_mark: 37 }, { grade: '4', raw_mark: 26 }, { grade: '3', raw_mark: 20 }],
    grade_boundary_source: source({ kind: 'notional_component', board: 'AQA', qualification_code: '8300', component_code: '8300/1H', tier: 'Higher', max_marks: 90, grades: ['9', '8', '7', '6', '5', '4', '3'] }),
  },
  COMBINED_70: {
    paper_id: 'FIXTURE_COMBINED_70', board: 'AQA', total_marks: 70, year: 2024, series: 'June', spec_code: '8464', official_paper_code: '8464/B/1H', option_code: 'B', tier: 'Higher',
    grade_boundaries: [{ grade: '9-9', raw_mark: 60 }, { grade: '9-8', raw_mark: 57 }, { grade: '8-8', raw_mark: 54 }, { grade: '4-4', raw_mark: 22 }, { grade: '1-1', raw_mark: 3 }],
    grade_boundary_source: source({ kind: 'notional_component', board: 'AQA', qualification_code: '8464', component_code: '8464/B/1H', option: 'B', tier: 'Higher', max_marks: 70, grades: ['9-9', '9-8', '8-8', '4-4', '1-1'] }),
  },
  LEGACY_80: { paper_id: 'FIXTURE_LEGACY_80', total_marks: 80, grade_boundaries: [{ grade: 'A*', min_percentage: 80 }, { grade: 'A', min_percentage: 66.67 }] },
};

const alevel = { grade_scheme: 'alevel' };
const gcse = { grade_scheme: 'gcse' };

test('exact raw thresholds: at the threshold earns the grade, one mark below does not', () => {
  const paper = FIXTURES.ALEVEL_75;
  for (const [index, { grade, raw_mark }] of paper.grade_boundaries.entries()) {
    assert.equal(paperGrade({ paper, subject: alevel, awarded: raw_mark, max: 75, fullPaper: true }).grade, grade);
    const below = paperGrade({ paper, subject: alevel, awarded: raw_mark - 1, max: 75, fullPaper: true });
    assert.equal(below.grade, paper.grade_boundaries[index + 1]?.grade || 'U');
    assert.equal(below.basis, GRADE_BASIS.board);
  }
  assert.equal(paperGrade({ paper, subject: alevel, awarded: 0, max: 75, fullPaper: true }).grade, 'U');
  assert.equal(paperGrade({ paper, subject: alevel, awarded: 75, max: 75, fullPaper: true }).grade, 'A*');
});

test('90-mark tiered notional row is flagged as notional and keeps the board grade set', () => {
  const paper = FIXTURES.GCSE_90_HIGHER;
  const result = paperGrade({ paper, subject: gcse, awarded: 26, max: 90, fullPaper: true });
  assert.deepEqual([result.grade, result.basis, result.notional], ['4', GRADE_BASIS.board_notional, true]);
  // Below the lowest published Higher grade the board allows a 3 down to 20, then U — never 2 or 1.
  assert.equal(paperGrade({ paper, subject: gcse, awarded: 20, max: 90, fullPaper: true }).grade, '3');
  assert.equal(paperGrade({ paper, subject: gcse, awarded: 19, max: 90, fullPaper: true }).grade, 'U');
  for (const { grade, raw_mark } of paper.grade_boundaries) {
    assert.equal(paperGrade({ paper, subject: gcse, awarded: raw_mark, max: 90, fullPaper: true }).grade, grade);
  }
});

test('double award thresholds', () => {
  const paper = FIXTURES.COMBINED_70;
  const subject = { grade_scheme: 'gcse_combined' };
  assert.equal(paperGrade({ paper, subject, awarded: 57, max: 70, fullPaper: true }).grade, '9-8');
  assert.equal(paperGrade({ paper, subject, awarded: 56, max: 70, fullPaper: true }).grade, '8-8');
  assert.equal(paperGrade({ paper, subject, awarded: 2, max: 70, fullPaper: true }).grade, 'U');
});

test('board grades only for a full sitting with a matching maximum', () => {
  const paper = FIXTURES.ALEVEL_75;
  const partial = paperGrade({ paper, subject: alevel, awarded: 40, max: 50, fullPaper: false });
  assert.equal(partial.basis, GRADE_BASIS.indicative);
  const wrongMax = paperGrade({ paper, subject: alevel, awarded: 61, max: 80, fullPaper: true });
  assert.equal(wrongMax.basis, GRADE_BASIS.indicative);
  const notFull = paperGrade({ paper, subject: alevel, awarded: 61, max: 75, fullPaper: false });
  assert.notEqual(notFull.basis, GRADE_BASIS.board);
  // raw_marks_only subjects get no grade without a board table
  assert.equal(paperGrade({ paper: { total_marks: 60 }, subject: { grade_scheme: 'level3', grade_policy: 'raw_marks_only' }, awarded: 50, max: 60, fullPaper: true }).grade, null);
  // ...but do with one
  assert.equal(paperGrade({ paper, subject: { grade_scheme: 'alevel', grade_policy: 'raw_marks_only' }, awarded: 61, max: 75, fullPaper: true }).basis, GRADE_BASIS.board);
});

test('legacy percentages compare with exact arithmetic (no round-trip drift)', () => {
  const paper = FIXTURES.LEGACY_80;
  // 66.67% of 80 = 53.336 → threshold 54. 53/80 = 66.25% must not be an A.
  assert.equal(paperGrade({ paper, subject: alevel, awarded: 54, max: 80, fullPaper: true }).grade, 'A');
  assert.equal(paperGrade({ paper, subject: alevel, awarded: 53, max: 80, fullPaper: true }).grade, 'U');
  assert.deepEqual(boundaryMarks(paper, alevel).rows.map((row) => row.raw_mark), [64, 54]);
  // Indicative bands: the displayed threshold always earns the grade and one below never does.
  const plain = { total_marks: 75 };
  for (const { grade, raw_mark } of boundaryMarks(plain, alevel).rows) {
    assert.equal(paperGrade({ paper: plain, subject: alevel, awarded: raw_mark, max: 75, fullPaper: true }).grade, grade);
    assert.notEqual(paperGrade({ paper: plain, subject: alevel, awarded: raw_mark - 1, max: 75, fullPaper: true }).grade, grade);
  }
});

test('boundaryMarks shows official raw rows verbatim', () => {
  const view = boundaryMarks(FIXTURES.ALEVEL_75, alevel);
  assert.equal(view.basis, GRADE_BASIS.board);
  assert.deepEqual(view.rows.map((row) => row.raw_mark), [61, 51, 42, 33, 25, 17]);
});

test('validator rejects bad boundary data and accepts good and legacy data', () => {
  assert.deepEqual(boundaryIssues(FIXTURES.ALEVEL_75), []);
  assert.deepEqual(boundaryIssues(FIXTURES.LEGACY_80), []);
  const broken = (patch) => boundaryIssues({ ...FIXTURES.ALEVEL_75, ...patch }).filter((item) => item.level === 'error').map((item) => item.message);
  assert.match(broken({ total_marks: 80 }).join(), /does not match total_marks/);
  assert.match(broken({ grade_boundaries: [{ grade: 'A', raw_mark: 50 }, { grade: 'A', raw_mark: 40 }] }).join(), /duplicate/);
  assert.match(broken({ grade_boundaries: [{ grade: 'A', raw_mark: 40 }, { grade: 'B', raw_mark: 50 }] }).join(), /best grade first/);
  assert.match(broken({ grade_boundaries: [{ grade: 'A', raw_mark: 90 }] }).join(), /between 0 and 75/);
  assert.match(broken({ grade_boundary_source: undefined }).join(), /need a grade_boundary_source/);
  assert.match(broken({ grade_boundaries: [{ grade: 'A', raw_mark: 50 }, { grade: 'B', min_percentage: 40 }] }).join(), /all be raw_mark/);
  assert.match(broken({ grade_boundary_source: { ...FIXTURES.ALEVEL_75.grade_boundary_source, board: 'AQA' } }).join(), /does not match paper board/);
  const paper = { paper_id: 'P', subject_id: 'S', paper_type: 'real_past_paper', title: 'T', total_marks: 75, duration_minutes: 90, ...FIXTURES.ALEVEL_75, paper_id: 'P', board: 'Pearson Edexcel' };
  assert.equal(validatePaper(paper, { questionsById: new Map(), subjectId: 'S' }).filter((item) => item.level === 'error').length, 0);
});


test('a raw table needs provenance for the same paper in validation and at runtime', () => {
  const paper = FIXTURES.COMBINED_70;
  const invalidSources = [
    { board: undefined }, { grades: undefined }, { document: '' }, { page: 0 },
    { qualification_code: '8465' }, { component_code: '8464/B/2H' },
    { tier: 'Foundation' }, { option: 'C' }, { series: 'June 2023' },
  ];
  for (const patch of invalidSources) {
    const invalid = { ...paper, grade_boundary_source: { ...paper.grade_boundary_source, ...patch } };
    assert.ok(boundaryIssues(invalid).some(({ level }) => level === 'error'), JSON.stringify(patch));
    assert.equal(boundaryMarks(invalid, { grade_policy: 'raw_marks_only' }).basis, null);
    assert.equal(paperGrade({ paper: invalid, subject: gcse, awarded: 60, max: 70, fullPaper: true }).basis, GRADE_BASIS.indicative);
  }
  const invalidRows = { ...paper, grade_boundaries: [{ grade: '9-9', raw_mark: 71 }] };
  assert.equal(boundaryMarks(invalidRows, { grade_policy: 'raw_marks_only' }).basis, null);
  const autumn = { ...paper, series: 'Autumn', grade_boundary_source: { ...paper.grade_boundary_source, series: 'October 2024' } };
  assert.ok(boundaryIssues(autumn).some(({ level }) => level === 'error'));
  assert.deepEqual(boundaryIssues({ ...autumn, exam_series: 'October 2024' }), []);
  assert.ok(boundaryIssues({ ...autumn, exam_series: 'November 2024' }).some(({ level }) => level === 'error'));
});

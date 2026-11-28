// Board-backed paper grades (audit lane 4, 2026-11-28).
//
// A paper may carry official boundaries in one of two shapes:
//
//   Raw thresholds (preferred, board-published):
//     grade_boundaries: [{ grade: 'A*', raw_mark: 72 }, { grade: 'A', raw_mark: 63 }, ...]   best grade first
//     grade_boundary_source: {
//       kind: 'component' | 'notional_component' | 'unit',
//       board, series: 'June 2024', component_code: '9FM0/01', tier: null, option: null,
//       max_marks: 75,                    // must equal the paper's total_marks
//       url, document, page,              // where the table row was read
//       grades: ['A*','A','B','C','D','E'] // the board's exact grade set for this row
//     }
//
//   Legacy percentages (older records, still honoured):
//     grade_boundaries: [{ grade, min_percentage }]
//
// A raw table is used only when the result is a full sitting of that exact paper
// (same paper, same raw maximum, every mark known). Anything else — a test-builder mix,
// a partial paper, a different denominator — never gets a board-backed grade and falls
// back to the subject's indicative scheme (or no grade under `raw_marks_only`).
//
// All comparisons use integer raw marks: awarded >= threshold. Percentages are never
// rounded before comparison, which removes the round1(percentage) / ceil(pct × max)
// round-trip hazard of the old path.

import { GRADE_SCHEMES } from '../config/app.config.js';

export const BOUNDARY_KINDS = ['component', 'notional_component', 'unit'];

/** How a grade was arrived at. Stored with new results so history stays distinguishable. */
export const GRADE_BASIS = {
  board: 'board',                       // board-published raw thresholds for this exact paper
  board_notional: 'board_notional',     // board-published notional component thresholds
  legacy_percentage: 'legacy_percentage', // older per-paper percentage boundaries
  indicative: 'indicative',             // the subject's generic scheme
};

const isInt = (value) => Number.isInteger(value);

/**
 * The paper's official raw table, or null when it has none (or only legacy percentages).
 * Returns { kind, max, rows: [{ grade, raw_mark }], source, notional }.
 */
export function rawBoundaryTable(paper) {
  const rows = paper?.grade_boundaries;
  const source = paper?.grade_boundary_source;
  if (!Array.isArray(rows) || !rows.length || !source) return null;
  if (!rows.every((row) => row && typeof row.grade === 'string' && isInt(row.raw_mark))) return null;
  if (!BOUNDARY_KINDS.includes(source.kind) || !isInt(source.max_marks)) return null;
  const ordered = [...rows].sort((a, b) => b.raw_mark - a.raw_mark);
  return { kind: source.kind, max: source.max_marks, rows: ordered, source, notional: source.kind === 'notional_component' };
}

/** Legacy [{grade, min_percentage}] rows, best first, or null. */
export function legacyPercentageBands(paper) {
  const rows = paper?.grade_boundaries;
  if (!Array.isArray(rows) || !rows.length) return null;
  if (!rows.every((row) => row && typeof row.grade === 'string' && Number.isFinite(row.min_percentage))) return null;
  return [...rows].sort((a, b) => b.min_percentage - a.min_percentage).map((row) => [row.grade, row.min_percentage]);
}

/** Grade from percentage bands using exact arithmetic on raw marks: awarded/max >= min%. */
function gradeFromPercentBands(bands, awarded, max, fail) {
  for (const [grade, minimum] of bands) if (awarded * 100 >= minimum * max) return grade;
  return fail;
}

/**
 * The grade for one result on one paper.
 *
 * @param {object} args
 * @param {object} args.paper       the paper record (with any boundary overlay merged in)
 * @param {object} args.subject     { grade_scheme, grade_policy }
 * @param {number} args.awarded     raw marks awarded (integer)
 * @param {number} args.max         raw maximum of what was sat
 * @param {boolean} args.fullPaper  true only for a full sitting of this paper with every mark known
 *                                  (a completed full-paper session, or a verified full-paper manual log)
 * @returns {{ grade: string|null, basis: string|null, notional: boolean, source: object|null }}
 */
export function paperGrade({ paper, subject, awarded, max, fullPaper }) {
  const none = { grade: null, basis: null, notional: false, source: null };
  if (!Number.isFinite(awarded) || !Number.isFinite(max) || max <= 0 || awarded < 0 || awarded > max) return none;
  const scheme = GRADE_SCHEMES[subject?.grade_scheme];
  const fail = scheme?.fail || 'U';
  const exact = Boolean(fullPaper) && paper && max === paper.total_marks;

  const table = exact ? rawBoundaryTable(paper) : null;
  if (table && table.max === max) {
    const hit = table.rows.find((row) => awarded >= row.raw_mark);
    return {
      grade: hit ? hit.grade : fail,
      basis: table.notional ? GRADE_BASIS.board_notional : GRADE_BASIS.board,
      notional: table.notional,
      source: table.source,
    };
  }

  const legacy = exact ? legacyPercentageBands(paper) : null;
  if (legacy) return { grade: gradeFromPercentBands(legacy, awarded, max, fail), basis: GRADE_BASIS.legacy_percentage, notional: false, source: null };

  if (subject?.grade_policy === 'raw_marks_only' || !scheme) return none;
  return { grade: gradeFromPercentBands(scheme.bands, awarded, max, fail), basis: GRADE_BASIS.indicative, notional: false, source: null };
}

/**
 * Boundary marks to display for a paper: [{ grade, raw_mark }], best first, plus how they were
 * obtained. Official raw tables are shown verbatim; percentage bands are converted with exact
 * integer arithmetic (the smallest mark m with m/max >= min%).
 */
export function boundaryMarks(paper, subject) {
  const max = paper?.total_marks;
  if (!isInt(max) || max <= 0) return { rows: [], basis: null, notional: false, source: null };
  const table = rawBoundaryTable(paper);
  if (table && table.max === max) {
    return { rows: table.rows.map(({ grade, raw_mark }) => ({ grade, raw_mark })), basis: table.notional ? GRADE_BASIS.board_notional : GRADE_BASIS.board, notional: table.notional, source: table.source };
  }
  const toRows = (bands) => bands.map(([grade, minimum]) => ({ grade, raw_mark: Math.ceil((minimum * max) / 100 - 1e-9) }));
  const legacy = legacyPercentageBands(paper);
  if (legacy) return { rows: toRows(legacy), basis: GRADE_BASIS.legacy_percentage, notional: false, source: null };
  const scheme = GRADE_SCHEMES[subject?.grade_scheme];
  if (subject?.grade_policy === 'raw_marks_only' || !scheme) return { rows: [], basis: null, notional: false, source: null };
  return { rows: toRows(scheme.bands), basis: GRADE_BASIS.indicative, notional: false, source: null };
}

/**
 * Problems with a paper's boundary data, for the validator. Each is { level, message }.
 * Legacy percentage rows pass unchanged.
 */
export function boundaryIssues(paper) {
  const issues = [];
  const error = (message) => issues.push({ level: 'error', message });
  const warning = (message) => issues.push({ level: 'warning', message });
  const rows = paper.grade_boundaries;
  const source = paper.grade_boundary_source;
  if (rows == null) {
    if (source != null) error('grade_boundary_source is set but there are no grade_boundaries.');
    return issues;
  }
  if (!Array.isArray(rows)) return error('grade_boundaries must be an array.'), issues;
  if (!rows.length) return issues;
  const raw = rows.every((row) => row && 'raw_mark' in row);
  const legacy = rows.every((row) => row && 'min_percentage' in row && !('raw_mark' in row));
  if (!raw && !legacy) return error('grade_boundaries must all be raw_mark rows or all be legacy min_percentage rows.'), issues;
  const grades = rows.map((row) => row.grade);
  if (grades.some((grade) => typeof grade !== 'string' || !grade)) error('every boundary row needs a grade.');
  if (new Set(grades).size !== grades.length) error('duplicate grade rows in grade_boundaries.');
  if (legacy) {
    for (const row of rows) if (!(row.min_percentage >= 0 && row.min_percentage <= 100)) error(`min_percentage for ${row.grade} must be between 0 and 100.`);
    return issues;
  }
  if (!source || typeof source !== 'object') return error('raw grade_boundaries need a grade_boundary_source.'), issues;
  if (!BOUNDARY_KINDS.includes(source.kind)) error(`grade_boundary_source.kind must be one of ${BOUNDARY_KINDS.join(', ')}.`);
  if (source.max_marks !== paper.total_marks) error(`boundary maximum ${source.max_marks} does not match total_marks ${paper.total_marks}.`);
  if (!/^https:\/\//.test(source.url || '')) error('grade_boundary_source.url must be an https link to the board table.');
  if (!source.series) error('grade_boundary_source.series is missing.');
  if (!source.component_code) error('grade_boundary_source.component_code is missing.');
  if (source.board && paper.board && source.board !== paper.board) error(`boundary board ${source.board} does not match paper board ${paper.board}.`);
  if (Array.isArray(source.grades) && source.grades.join('|') !== grades.join('|')) error('grade rows do not match the board grade set in grade_boundary_source.grades.');
  for (const row of rows) {
    if (!isInt(row.raw_mark) || row.raw_mark < 0 || row.raw_mark > paper.total_marks) error(`raw_mark for ${row.grade} must be an integer between 0 and ${paper.total_marks}.`);
  }
  for (let index = 1; index < rows.length; index += 1) {
    if (rows[index].raw_mark > rows[index - 1].raw_mark) error(`boundary for ${rows[index].grade} is above ${rows[index - 1].grade}: rows must be listed best grade first.`);
    else if (rows[index].raw_mark === rows[index - 1].raw_mark) warning(`${rows[index].grade} and ${rows[index - 1].grade} share a threshold of ${rows[index].raw_mark}; check against the board table.`);
  }
  return issues;
}

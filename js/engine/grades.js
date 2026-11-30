// Board-backed paper grades (audit lane 4, 2026-11-28).
//
// A paper may carry official boundaries in one of two shapes:
//
//   Raw thresholds (preferred, board-published):
//     grade_boundaries: [{ grade: 'A*', raw_mark: 72 }, { grade: 'A', raw_mark: 63 }, ...]   best grade first
//     grade_boundary_source: {
//       kind: 'component' | 'notional_component' | 'unit',
//       board, series: 'June 2024', qualification_code: '9FM0',
//       component_code: '9FM0/01', tier: null, option: null,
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
import { qualificationCode } from './paper-identity.js';
import { officialResourceUrl } from './question-resources.js';

export const BOUNDARY_KINDS = ['component', 'notional_component', 'unit'];

/** How a grade was arrived at. Stored with new results so history stays distinguishable. */
export const GRADE_BASIS = {
  board: 'board',                       // board-published raw thresholds for this exact paper
  board_notional: 'board_notional',     // board-published notional component thresholds
  legacy_percentage: 'legacy_percentage', // older per-paper percentage boundaries
  indicative: 'indicative',             // the subject's generic scheme
};

const isInt = (value) => Number.isInteger(value);
const clean = (value) => typeof value === 'string' ? value.trim().replace(/\s+/g, ' ').toLowerCase() : '';
const code = (value) => clean(value).replaceAll(' ', '');
const boardName = (value) => {
  const name = clean(value);
  return name === 'pearson edexcel' ? 'edexcel' : name;
};
const examSeries = (value) => {
  const name = clean(value);
  return /^(january|february|march|april|may|june|july|august|september|october|november|december) \d{4}$/.test(name) ? name : '';
};

function sourceIdentityIssues(paper, source) {
  const issues = [];
  const qualification = code(qualificationCode(paper));
  const component = code(paper.official_paper_code || paper.paper_code);
  // Legacy "Autumn" labels are ambiguous. Importers can supply the verified
  // month and year in exam_series without changing the label shown to pupils.
  const series = examSeries(paper.exam_series || `${paper.series} ${paper.year}`);
  if (!boardName(source.board) || boardName(source.board) !== boardName(paper.board)) issues.push('boundary source board does not match paper board.');
  if (!qualification || code(source.qualification_code) !== qualification) issues.push('boundary source qualification_code does not match the paper qualification.');
  if (!component || code(source.component_code) !== component) issues.push('boundary source component_code does not match the paper component.');
  if (!series || examSeries(source.series) !== series) issues.push('boundary source series does not match the verified paper month and year.');
  if (clean(source.tier) !== clean(paper.tier)) issues.push('boundary source tier does not match the paper tier.');
  if (code(source.option) !== code(paper.option_code ?? paper.option)) issues.push('boundary source option does not match the paper option.');
  return issues;
}

/**
 * The paper's official raw table, or null when it has none (or only legacy percentages).
 * Returns { kind, max, rows: [{ grade, raw_mark }], source, notional }.
 */
export function rawBoundaryTable(paper) {
  const rows = paper?.grade_boundaries;
  const source = paper?.grade_boundary_source;
  if (!source || !Array.isArray(rows) || !rows.length || !rows.every((row) => isInt(row?.raw_mark))) return null;
  if (boundaryIssues(paper).some(({ level }) => level === 'error')) return null;
  return { kind: source.kind, max: source.max_marks, rows, source, notional: source.kind === 'notional_component' };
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
export function paperGrade({ paper, subject, awarded, max, fullPaper, boardOnly = false }) {
  const none = { grade: null, basis: null, notional: false, source: null };
  if (!Number.isFinite(awarded) || !Number.isFinite(max) || max <= 0 || awarded < 0 || awarded > max) return none;
  const scheme = GRADE_SCHEMES[subject?.grade_scheme];
  const fail = scheme?.fail || 'U';
  const exact = Boolean(fullPaper) && paper && max === paper.total_marks;

  const table = exact && paper.coverage_status !== 'partial' && isInt(awarded) ? rawBoundaryTable(paper) : null;
  if (table && table.max === max) {
    const hit = table.rows.find((row) => awarded >= row.raw_mark);
    return {
      grade: hit ? hit.grade : fail,
      basis: table.notional ? GRADE_BASIS.board_notional : GRADE_BASIS.board,
      notional: table.notional,
      source: table.source,
    };
  }

  if (boardOnly) return none;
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
export function boundaryMarks(paper, subject, { boardOnly = false } = {}) {
  const max = paper?.total_marks;
  if (!isInt(max) || max <= 0) return { rows: [], basis: null, notional: false, source: null };
  const table = rawBoundaryTable(paper);
  if (table && table.max === max) {
    return { rows: table.rows.map(({ grade, raw_mark }) => ({ grade, raw_mark })), basis: table.notional ? GRADE_BASIS.board_notional : GRADE_BASIS.board, notional: table.notional, source: table.source };
  }
  if (boardOnly) return { rows: [], basis: null, notional: false, source: null };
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
  if (!rows.length) {
    if (source != null) error('grade_boundary_source is set but there are no grade_boundaries.');
    return issues;
  }
  const hasField = (row, field) => row && typeof row === 'object' && Object.hasOwn(row, field);
  const raw = rows.every((row) => hasField(row, 'raw_mark') && !hasField(row, 'min_percentage'));
  const legacy = rows.every((row) => hasField(row, 'min_percentage') && !hasField(row, 'raw_mark'));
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
  if (!isInt(source.max_marks) || source.max_marks <= 0 || source.max_marks !== paper.total_marks) error(`boundary maximum ${source.max_marks} does not match total_marks ${paper.total_marks}.`);
  if (!officialResourceUrl(source.url)) error('grade_boundary_source.url must be an https link to the board table.');
  if (!clean(source.document)) error('grade_boundary_source.document must identify the board publication.');
  if (!isInt(source.page) || source.page <= 0) error('grade_boundary_source.page must be a positive integer.');
  for (const message of sourceIdentityIssues(paper, source)) error(message);
  if (!Array.isArray(source.grades) || source.grades.length !== grades.length || source.grades.some((grade, index) => grade !== grades[index])) {
    error('grade rows do not match the board grade set in grade_boundary_source.grades.');
  }
  for (const row of rows) {
    if (!isInt(row.raw_mark) || row.raw_mark < 0 || row.raw_mark > paper.total_marks) error(`raw_mark for ${row.grade} must be an integer between 0 and ${paper.total_marks}.`);
  }
  for (let index = 1; index < rows.length; index += 1) {
    if (rows[index].raw_mark > rows[index - 1].raw_mark) error(`boundary for ${rows[index].grade} is above ${rows[index - 1].grade}: rows must be listed best grade first.`);
    else if (rows[index].raw_mark === rows[index - 1].raw_mark) warning(`${rows[index].grade} and ${rows[index - 1].grade} share a threshold of ${rows[index].raw_mark}; check against the board table.`);
  }
  return issues;
}

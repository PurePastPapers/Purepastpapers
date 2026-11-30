// Content-coverage ledger (audit lane 4). Read-only: merges base catalogues and packs exactly as
// the app and validator do, then counts, per subject, what a student can actually use.
//   node tools/coverage-ledger.mjs            → prints a table
//   node tools/coverage-ledger.mjs --json     → machine-readable ledger on stdout
//   node tools/coverage-ledger.mjs --markdown → report on stdout
//
// Buckets (each paper lands in exactly one):
//   demo            site-written demo content (never real)
//   resources_only  official assessment resource with no written bank (NEA, speaking, portfolio)
//   catalogue_only  real paper listed with no indexed questions yet
//   sample_full / sample_partial   official sample/specimen papers with questions
//   live_full / live_partial       live series papers with questions; partial = indexed marks < printed total
// "scored units" = questions on non-demo papers. Board boundaries = papers with a raw boundary table.

import { readFile } from 'node:fs/promises';
import { validateBundle } from '../js/data/schema.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const DATA = new URL('../data/', import.meta.url);
const load = async (path, fallback) => {
  try { return JSON.parse(await readFile(new URL(path, DATA), 'utf8')); } catch (error) {
    if (fallback !== undefined && error.code === 'ENOENT') return fallback;
    throw error;
  }
};

const isDemo = (paper) => /_DEMO(_|$)/.test(paper.paper_id) || (paper.is_sample && /^Demo/i.test(paper.sample_note || paper.series || ''));
const isOfficialSample = (paper) => !isDemo(paper) && Boolean(paper.is_official_sample || paper.is_sample || /_(SAM|SAMPLE|SPECIMEN)(_|$)/.test(paper.paper_id) || /sample|specimen/i.test(paper.series || ''));

const subjects = await load('subjects.json');
const specIndex = createSpecIndex();
for (const subject of subjects) specIndex.add(await load(`specs/${subject.subject_id}.json`));
const packs = [];
for (const entry of (await load('packs/index.json', { packs: [] })).packs || []) if (entry.enabled !== false) packs.push({ entry, pack: await load(`packs/${entry.file}`) });

const ledger = [];
for (const subject of subjects) {
  const id = subject.subject_id;
  const papersById = new Map((await load(`papers/${id}.json`, [])).map((paper) => [paper.paper_id, { ...paper }]));
  const questionsById = new Map((await load(`questions/${id}.json`, [])).map((question) => [question.question_id, question]));
  for (const { entry, pack } of packs) {
    if (entry.subject_id && entry.subject_id !== id) continue;
    for (const paper of pack.papers || []) if (paper.subject_id === id) papersById.set(paper.paper_id, { ...papersById.get(paper.paper_id), ...paper });
    for (const question of pack.questions || []) if (question.subject_id === id) questionsById.set(question.question_id, question);
  }
  for (const question of questionsById.values()) {
    const paper = papersById.get(question.paper_id);
    if (paper && !(paper.question_ids || []).includes(question.question_id)) paper.question_ids = [...(paper.question_ids || []), question.question_id];
  }
  const papers = [...papersById.values()];
  const bundle = { subject, papers, questions: [...questionsById.values()], questionsById };
  const partialIds = new Set(validateBundle(bundle, specIndex)
    .filter((item) => /question marks add up to/.test(item.message)).map((item) => item.id));

  const buckets = { demo: [], resources_only: [], catalogue_only: [], sample_full: [], sample_partial: [], live_full: [], live_partial: [] };
  let units = 0;
  let boundaries = 0;
  for (const paper of papers) {
    const ids = (paper.question_ids || []).filter((qid) => questionsById.has(qid));
    const partial = paper.coverage_status === 'partial' || partialIds.has(paper.paper_id);
    let bucket;
    if (isDemo(paper)) bucket = 'demo';
    else if (paper.resources_only) bucket = 'resources_only';
    else if (!ids.length) bucket = 'catalogue_only';
    else bucket = `${isOfficialSample(paper) ? 'sample' : 'live'}_${partial ? 'partial' : 'full'}`;
    buckets[bucket].push(paper.paper_id);
    if (!['demo', 'resources_only'].includes(bucket)) units += ids.length;
    if (Array.isArray(paper.grade_boundaries) && paper.grade_boundaries.length && paper.grade_boundaries.every((row) => Number.isInteger(row?.raw_mark))) boundaries += 1;
  }
  const count = Object.fromEntries(Object.entries(buckets).map(([key, list]) => [key, list.length]));
  const withQuestions = count.sample_full + count.sample_partial + count.live_full + count.live_partial;
  const status = subject.has_written_exam === false ? 'no_written_exam'
    : withQuestions === 0 ? (count.catalogue_only ? 'pending' : 'empty')
    : count.live_full + count.live_partial === 0 ? 'samples_only' : 'live';
  ledger.push({
    subject_id: id, board: subject.board, level: subject.level, subject: subject.subject, spec_code: subject.spec_code,
    status, ...count, papers_with_questions: withQuestions, scored_units: units, board_boundary_papers: boundaries,
    partial_paper_ids: [...buckets.sample_partial, ...buckets.live_partial],
  });
}

const totals = ledger.reduce((sum, row) => {
  for (const key of ['demo', 'resources_only', 'catalogue_only', 'sample_full', 'sample_partial', 'live_full', 'live_partial', 'papers_with_questions', 'scored_units', 'board_boundary_papers']) sum[key] = (sum[key] || 0) + row[key];
  sum.status[row.status] = (sum.status[row.status] || 0) + 1;
  return sum;
}, { status: {} });

if (process.argv.includes('--json')) {
  console.log(JSON.stringify({ subjects: ledger.length, totals, ledger }, null, 2));
} else if (process.argv.includes('--markdown')) {
  const fmt = (number) => new Intl.NumberFormat('en-GB').format(number);
  const columns = ['status', 'catalogue_only', 'live_full', 'live_partial', 'sample_full', 'sample_partial', 'resources_only', 'scored_units'];
  console.log('# Content coverage ledger');
  console.log('');
  console.log('The counts use the published catalogue and enabled packs. Regenerate this report with `node tools/coverage-ledger.mjs --markdown` and the companion JSON with `node tools/coverage-ledger.mjs --json`.');
  console.log('');
  console.log(`**${ledger.length} subjects, ${fmt(totals.papers_with_questions)} papers with questions and ${fmt(totals.scored_units)} scored units.** The published packs contain ${totals.board_boundary_papers} papers with raw grade boundaries.`);
  console.log('');
  console.log('Partial papers have fewer indexed marks than the printed total after accounting for choices, or carry an explicit partial-coverage flag. The paper IDs are in `coverage-ledger.json`. Catalogue-only papers have no indexed questions. Resources-only components include speaking, coursework and portfolio assessments. Site-written demos are excluded from the headline counts.');
  console.log('');
  console.log('| Subject | Status | Catalogue-only | Live full | Live partial | Sample full | Sample partial | Resources-only | Scored units |');
  console.log('| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |');
  for (const row of ledger) {
    const label = `${row.level} ${row.subject} (${row.board} ${row.spec_code})`;
    const values = columns.map((key) => typeof row[key] === 'number' ? fmt(row[key]) : row[key].replaceAll('_', ' '));
    console.log(`| ${[label, ...values].join(' | ')} |`);
  }
} else {
  const cols = ['status', 'catalogue_only', 'sample_full', 'sample_partial', 'live_full', 'live_partial', 'resources_only', 'scored_units', 'board_boundary_papers'];
  console.log(['subject_id', ...cols].join('\t'));
  for (const row of ledger) console.log([row.subject_id, ...cols.map((col) => row[col])].join('\t'));
  console.log(`\n${ledger.length} subjects · ${JSON.stringify(totals.status)}`);
  console.log(`papers with questions ${totals.papers_with_questions} (live full ${totals.live_full}, live partial ${totals.live_partial}, sample full ${totals.sample_full}, sample partial ${totals.sample_partial})`);
  console.log(`catalogue-only ${totals.catalogue_only} · resources-only ${totals.resources_only} · demo ${totals.demo} · scored units ${totals.scored_units} · papers with board boundaries ${totals.board_boundary_papers}`);
}

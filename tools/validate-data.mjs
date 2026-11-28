// Checks every file in /data (and every content pack) against the PRD schemas.
//   node tools/validate-data.mjs        (or: npm run validate)
// Exits with code 1 if any errors are found, so it can gate a deploy.

import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

import { validateBundle } from '../js/data/schema.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { createCurriculumMap } from '../js/engine/curriculum-map.js';

const DATA = new URL('../data/', import.meta.url);
const load = async (path, fallback) => {
  try {
    return JSON.parse(await readFile(new URL(path, DATA), 'utf8'));
  } catch (error) {
    if (fallback !== undefined && error.code === 'ENOENT') return fallback;
    throw new Error(`${fileURLToPath(new URL(path, DATA))}: ${error.message}`);
  }
};

const subjects = await load('subjects.json');
const specIndex = createSpecIndex();
for (const subject of subjects) specIndex.add(await load(`specs/${subject.subject_id}.json`));

let errors = 0;
let warnings = 0;
const packs = [];
for (const entry of (await load('packs/index.json', { packs: [] })).packs || []) {
  if (entry.enabled === false) continue;
  const pack = await load(`packs/${entry.file}`);
  const owners = new Set([...(pack.papers || []), ...(pack.questions || [])].map(record => record.subject_id));
  if (entry.subject_id ? owners.size !== 1 || !owners.has(entry.subject_id) : owners.size === 1) {
    console.log(`  ERROR  pack ${entry.file}: its index subject_id must match its sole subject, if any`);
    errors += 1;
  }
  pack.file = entry.file;
  packs.push(pack);
}

// Grade-boundary overlays (data/packs/grade-boundaries/*.json, pack_kind "grade_boundaries") may only
// attach boundary fields to papers that already exist; they never create or rename a paper.
const BOUNDARY_OVERLAY_KEYS = new Set(['paper_id', 'subject_id', 'grade_boundaries', 'grade_boundary_source']);
const knownPaperIds = new Set(packs.filter((pack) => pack.pack_kind !== 'grade_boundaries').flatMap((pack) => (pack.papers || []).map((paper) => paper.paper_id)));
for (const subject of subjects) for (const paper of await load(`papers/${subject.subject_id}.json`, [])) knownPaperIds.add(paper.paper_id);
for (const pack of packs.filter((candidate) => candidate.pack_kind === 'grade_boundaries')) {
  const ids = new Set();
  for (const paper of pack.papers || []) {
    const base = knownPaperIds.has(paper.paper_id);
    const extra = Object.keys(paper).filter((key) => !BOUNDARY_OVERLAY_KEYS.has(key));
    const problem = !base ? 'names a paper that is not in the catalogue'
      : extra.length ? `may only set boundary fields, not ${extra.join(', ')}`
      : ids.has(paper.paper_id) ? 'lists the same paper twice' : (pack.questions || []).length ? 'must not contain questions' : '';
    ids.add(paper.paper_id);
    if (problem) {
      console.log(`  ERROR  boundary overlay ${pack.file} ${paper.paper_id}: ${problem}`);
      errors += 1;
    }
  }
}

const curriculum = await load('curriculum/index.json');
if (!Array.isArray(curriculum.mappings)) {
  console.log('  ERROR  curriculum: mappings must be an array');
  errors += 1;
} else {
  for (const mapping of curriculum.mappings) {
    if (!specIndex.hasSubject(mapping.subject_id) || !['verified', 'provisional'].includes(mapping.status)) {
      console.log(`  ERROR  curriculum: unknown subject or review status for ${mapping.subject_id || '(missing subject)'}`);
      errors += 1;
    }
  }
  for (const subject of subjects) {
    try {
      createCurriculumMap({ subject_id: subject.subject_id, mappings: curriculum.mappings.filter((item) => item.subject_id === subject.subject_id) }, specIndex);
    } catch (error) {
      console.log(`  ERROR  curriculum ${subject.subject_id}: ${error.message}`);
      errors += 1;
    }
  }
}
let questionTotal = 0;
let paperTotal = 0;
for (const subject of subjects) {
  const id = subject.subject_id;
  const papersById = new Map((await load(`papers/${id}.json`)).map((paper) => [paper.paper_id, { ...paper }]));
  const questionsById = new Map((await load(`questions/${id}.json`)).map((question) => [question.question_id, question]));
  for (const pack of packs) {
    for (const paper of pack.papers || []) if (paper.subject_id === id) papersById.set(paper.paper_id, { ...papersById.get(paper.paper_id), ...paper });
    for (const question of pack.questions || []) if (question.subject_id === id) questionsById.set(question.question_id, question);
  }
  const bundle = { subject, papers: [...papersById.values()], questions: [...questionsById.values()], questionsById };
  questionTotal += bundle.questions.length;
  paperTotal += bundle.papers.length;
  const issues = validateBundle(bundle, specIndex);
  if (!issues.length) continue;
  console.log(`\n${subject.level} ${subject.subject} (${id})`);
  for (const { level, id: recordId, message } of issues) {
    console.log(`  ${level === 'error' ? 'ERROR  ' : 'warning'}  ${recordId}: ${message}`);
    if (level === 'error') errors += 1;
    else warnings += 1;
  }
}

console.log(`\nChecked ${subjects.length} subjects, ${paperTotal} papers and ${questionTotal} questions: ${errors} error(s), ${warnings} warning(s).`);
process.exit(errors ? 1 : 0);

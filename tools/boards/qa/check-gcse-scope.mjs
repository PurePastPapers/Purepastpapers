// Inspect existing and newly registered GCSEs through the application's bundle and eligibility rules.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { getBundle, getSubjects } from '../../../js/data/content-repository.js';
import { isCompletePaper } from '../../../js/engine/analytics.js';
import { testEntries, testPool } from '../../../js/engine/practice-modes.js';
import { practiceModes, practicePool } from '../../../js/ui/student.js';
import { isOfficialSample } from '../../reports/coverage.mjs';

const root = new URL('../../../', import.meta.url);
const read = async url => JSON.parse(await readFile(url, 'utf8'));
const plan = await read(new URL('docs/audits/gcse-board-expansion/targets.json', root));
const baseline = process.argv[2] || plan.baseline;
const original = JSON.parse(execFileSync('git', ['show', `${baseline}:data/subjects.json`], {
  cwd: fileURLToPath(root), encoding: 'utf8',
}));
const originalById = new Map(original.map(row => [row.subject_id, row]));
const isGcse = subject => subject.level === 'GCSE' && subject.grade_scheme !== 'cnat';
const scopedIds = new Set(plan.subjects.map(row => row.existingSubjectId));
assert.deepEqual(scopedIds, new Set(original.filter(isGcse).map(row => row.subject_id)));
assert.deepEqual(new Set(plan.excludedExistingSpecs),
  new Set(original.filter(row => row.level === 'GCSE' && row.grade_scheme === 'cnat').map(row => row.spec_code)));

globalThis.fetch = async url => new Response(await readFile(url));
const registry = await getSubjects();
const registered = new Map(registry.map(row => [row.subject_id, row]));
assert.equal(registered.size, registry.length, 'Duplicate subject ID');
for (const previous of original) {
  assert.deepEqual(registered.get(previous.subject_id), previous, `Existing registration changed: ${previous.subject_id}`);
}

async function coverage(subject) {
  const bundle = await getBundle(subject.subject_id);
  const pool = testPool(practicePool(bundle), bundle.papersById);
  const units = new Set(testEntries(pool, pool, bundle.questionsById)
    .flatMap(card => card.part_ids || [card.question_id]));
  const eligible = paper => paper.question_ids.some(id => units.has(id));
  const official = bundle.papers.filter(paper => paper.paper_type === 'real_past_paper' && !paper.is_sample);
  const exams = official.filter(paper => !isOfficialSample(paper));
  const included = exams.filter(eligible);
  const samples = official.filter(paper => isOfficialSample(paper) && eligible(paper));
  const complete = included.filter(paper => isCompletePaper(paper) && paper.question_ids.every(id => units.has(id)));
  const modes = practiceModes(bundle).modes;
  const state = subject.has_written_exam === false ? 'assessment_resources'
    : included.length ? 'administered_practice'
    : samples.length ? 'specimen_practice'
    : exams.length ? 'catalogue_only' : 'no_eligible_papers';
  return {
    subjectId: subject.subject_id, state, modes, tiers: subject.tiers || [],
    administeredPapers: exams.length,
    administeredPapersInPractice: included.length,
    completeAdministeredPapers: complete.length,
    officialSamplesInPractice: samples.length,
    scoredUnits: units.size,
    administeredSeries: [...new Set(included.map(paper => `${paper.year} ${paper.series}`))].sort(),
  };
}

const subjects = [];
for (const item of plan.subjects) {
  const byBoard = new Set();
  const existing = originalById.get(item.existingSubjectId);
  const checks = [];
  for (const target of item.targets) {
    const matches = registry.filter(row => isGcse(row) && row.board === target.board &&
      (row.spec_code === target.code || row.qualifications?.some(q => q.code === target.code)));
    assert.ok(matches.length <= 1, `Multiple registrations for ${target.code}`);
    const [subject] = matches;
    if (subject && target.kind === 'assessment_resources') {
      assert.equal(subject.has_written_exam, false, `${target.code} is practical assessment`);
      const result = await coverage(subject);
      assert.equal(result.scoredUnits + result.administeredPapers + result.modes.length, 0);
      assert.ok(subject.assessment_references?.length, `${target.code} requires assessment resources`);
      checks.push({ ...target, ...result });
    } else {
      checks.push(subject ? { ...target, ...await coverage(subject) } : { ...target, state: 'unregistered' });
    }
    if (!target.kind) byBoard.add(target.board);
  }
  subjects.push({ subject: existing.subject, existingBoard: existing.board, existingSpec: existing.spec_code,
    existing: await coverage(registered.get(existing.subject_id)), writtenBoardTargets: byBoard.size, targets: checks });
}
assert.equal(subjects.length, 18);
assert.equal(subjects.filter(row => row.existing.state !== 'assessment_resources').length, 17);
assert.equal(subjects.reduce((sum, row) => sum + row.writtenBoardTargets, 0), 18);
console.log(JSON.stringify({ baseline, subjects, excludedExistingSpecs: plan.excludedExistingSpecs }, null, 2));

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { courseKey, groupCourses } from '../js/data/courses.js';

const subjects = JSON.parse(readFileSync(new URL('../data/subjects.json', import.meta.url), 'utf8'));
const migrations = new URL('../supabase/migrations/', import.meta.url);

// Rows the migrations put in ppp_teacher_private.course_subjects, later files winning.
function databaseCourses() {
  const rows = new Map();
  for (const name of readdirSync(migrations).filter((n) => n.endsWith('.sql')).sort()) {
    const sql = readFileSync(new URL(name, migrations), 'utf8');
    for (const block of sql.matchAll(/insert into ppp_teacher_private\.course_subjects[\s\S]*?;/g)) {
      for (const [, id, course] of block[0].matchAll(/\('([A-Z0-9_]+)', '([a-z0-9-]+)'\)/g)) rows.set(id, course);
    }
  }
  return rows;
}

test('every subject has the same course in the database as on the site', () => {
  const rows = databaseCourses();
  const missing = subjects.filter((s) => rows.get(s.subject_id) !== courseKey(s)).map((s) => s.subject_id);
  assert.deepEqual(missing, [], `Course map out of date for ${missing.join(', ')}. Run:\n  node tools/schools/course-subjects.mjs > supabase/migrations/<timestamp>_course_subjects_sync.sql`);
});

test('courses group boards and specs of the same qualification', () => {
  const byKey = new Map(groupCourses(subjects).map((c) => [c.course, c.options.map((s) => s.subject_id)]));
  assert.deepEqual(byKey.get('a-level-physics').sort(), ['AQA_ALEVEL_PHYS_7408', 'EDX_ALEVEL_PHYS_9PH0', 'OCR_ALEVEL_PHYS_H556', 'OCR_ALEVEL_PHYS_H557']);
  // AQA lists English Literature A and B separately; they are one course with Edexcel's.
  assert.deepEqual(byKey.get('a-level-english-literature').sort(), ['AQA_ALEVEL_ENGLIT_7712', 'AQA_ALEVEL_ENGLIT_7717', 'EDUQAS_ALEVEL_ENGLIT_A720QS', 'EDX_ALEVEL_ENGLIT_9ET0', 'OCR_ALEVEL_ENGLIT_H472']);
  // GCSE Physics and A-level Physics stay separate.
  assert.notEqual(courseKey({ level: 'GCSE', subject: 'Physics' }), courseKey({ level: 'A-Level', subject: 'Physics' }));
  const choices = groupCourses(subjects, { choicesOnly: true });
  assert.ok(choices.every((c) => c.options.length > 1));
  assert.ok(choices.every((c, i) => i === 0 || choices[i - 1].level !== 'GCSE' || c.level === 'GCSE'), 'A-level courses come before GCSE');
});

test('course keys are safe for the database check', () => {
  for (const s of subjects) assert.match(courseKey(s), /^[a-z0-9-]{2,80}$/, s.subject_id);
});

test('school board rules: open courses, ticked specs and changeover years', async () => {
  const { allowedSpecs, boardAllowed } = await import('../js/data/school-boards.js');
  const byId = (id) => subjects.find((s) => s.subject_id === id);
  const rules = { school: 'Test School', byCourse: new Map([
    ['a-level-physics', new Set(['AQA_ALEVEL_PHYS_7408'])],
    ['a-level-psychology', new Set(['OCR_ALEVEL_PSYCH_H567', 'OCR_ALEVEL_PSYCH_H569'])]]) };
  assert.ok(boardAllowed(rules, byId('AQA_ALEVEL_PHYS_7408')));
  assert.ok(!boardAllowed(rules, byId('EDX_ALEVEL_PHYS_9PH0')));
  assert.ok(boardAllowed(rules, byId('OCR_ALEVEL_PSYCH_H569')) && boardAllowed(rules, byId('OCR_ALEVEL_PSYCH_H567')));
  assert.ok(!boardAllowed(rules, byId('AQA_ALEVEL_PSYCH_7182')));
  // A course the school has not set, and no school at all, are open.
  assert.ok(boardAllowed(rules, byId('EDX_ALEVEL_BIOL_9BN0')));
  assert.equal(allowedSpecs(rules, byId('EDX_ALEVEL_BIOL_9BN0')), null);
  assert.ok(boardAllowed(null, byId('EDX_ALEVEL_PHYS_9PH0')));
});

import assert from 'node:assert/strict';
import { test } from 'node:test';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';
import { describeScope, scopeOf } from '../js/engine/module-routes.js';
import * as api from '../js/data/api.js';
import { aiMarkingAnswerLimit, aiMarkingCandidate, aiMarkingCoverage } from '../js/data/ai-marking.js';
import { subjectChoiceLabel } from '../js/ui/ui.js';
import { officialQualifications, resolveOfficialQuestion } from '../supabase/functions/ai-marking/official.ts';

const banks = [
  ['AQA_ALEVEL_MATH_7357', 'aqamaths'], ['AQA_ALEVEL_BIO_7402', 'aqabiology'],
  ['AQA_ALEVEL_CHEM_7405', 'aqachem'], ['AQA_ALEVEL_PHYS_7408', 'aqaphysics'],
  ['AQA_ALEVEL_CS_7517', 'aqacs'], ['OCR_ALEVEL_BIO_H420', 'ocrbiology'],
  ['OCR_ALEVEL_PHYS_H556', 'ocrphysics'], ['OCR_ALEVEL_FMATH_H645', 'ocrfmaths'],
];

test('staged qualification specs, packs, questions and evidence are excluded from deployment', () => {
  const paths = banks.flatMap(([subject, slug]) => {
    const [board, , , code] = subject.split('_');
    const paper = board + '_' + code + '_2024_JUNE_01.json';
    return [
      'data/imports/' + slug + '/subject.json', 'data/specs/' + subject + '.json',
      'data/papers/' + subject + '.json', 'data/questions/' + subject + '.json',
      'data/packs/' + slug + '/' + paper, 'data/' + slug + '-assets/' + paper,
      'data/reports/' + slug + '/' + paper,
    ];
  });
  const excluded = execFileSync('git', [
    '-c', 'core.excludesFile=.assetsignore', 'check-ignore', '--no-index', '--stdin',
  ], { cwd: fileURLToPath(new URL('..', import.meta.url)), input: paths.join('\n'), encoding: 'utf8' });
  assert.deepEqual(new Set(excluded.trim().split('\n')), new Set(paths));
});

test('the OCR Further Maths module picker names each allowed route and its applicable rules', () => {
  const subject = JSON.parse(readFileSync(new URL('../data/imports/ocrfmaths/subject.json', import.meta.url)));
  const code = subject.spec_code;
  assert.match(subject.module_routes.rules[code], /minor/i);
  for (const route of subject.module_routes.routes[code]) {
    assert.ok(route.label, route.code);
    const scope = scopeOf(subject, { levels: [code], routes: { [code]: route.code } });
    assert.ok(describeScope(subject, scope).includes(route.label));
    assert.deepEqual(scope.modules.get(code), new Set(['Y420', ...route.modules]));
  }
});

test('new board qualifications resolve the same scored unit and marking evidence in browser and edge', async () => {
  const staged = banks.map(([subject]) => subject.split('_').at(-1));
  assert.ok(staged.every(code => !officialQualifications.includes(code)));
  const catalogue = { qualifications: new Set(staged), questions: new Map() };
  for (const [subject_id, slug] of banks) {
    const [board, , , code] = subject_id.split('_');
    const paper = `${board}_${code}_2023_JUNE_01`;
    const id = paper + '_Q03_b';
    const unit = {
      question_id: id, paper_id: paper, subject_id, level: 'A-Level', qualification_code: code,
      question_number: '3', part_label: '(b)', marks: 4, source_type: 'real_past_paper',
      content: { question_image_url: `assets/${slug}/${paper}/Q03_b.webp`,
        mark_scheme_image_url: `assets/${slug}/${paper}/MS03_b.webp` },
      provenance: { review_status: 'model_reviewed', question_source_sha256: 'a'.repeat(64), scheme_source_sha256: 'b'.repeat(64) },
    };
    const fetchPack = async url => {
      assert.equal(url, `https://purepastpapers.com/data/packs/${slug}/${paper}.json`);
      return Response.json({ questions: [unit] });
    };
    assert.deepEqual(aiMarkingCoverage(catalogue, unit), { requiresAnswerImage: false });
    assert.equal(aiMarkingAnswerLimit(unit), 6000);
    assert.equal(await resolveOfficialQuestion(id, '(b)', fetchPack), null);
    const resolved = await resolveOfficialQuestion(id, '(b)', fetchPack, staged);
    assert.equal(resolved.partId, '(b)');
    assert.equal(resolved.maxMarks, unit.marks);
    assert.deepEqual(resolved.references.map(({name}) => name), ['Q03_b.webp', 'MS03_b.webp']);
    assert.equal(resolved.bundleUrl, `https://purepastpapers.com/data/${slug}-assets/${paper}.json`);
    assert.equal(await resolveOfficialQuestion(id, '(a)', fetchPack, staged), null);
    for (const patch of [{ level: 'AS' }, { subject_id: 'EDX_ALEVEL_MATH_9MA0' }, { source_type: 'predicted_paper' }, { response_type: 'external_execution_evidence' }, { response_type: 'automatic_credit' }]) {
      assert.equal(aiMarkingCandidate({ ...unit, ...patch }), false);
      assert.equal(await resolveOfficialQuestion(id, '(b)', async () => Response.json({ questions: [{ ...unit, ...patch }] }), staged), null);
    }
  }
});

test('returning board enrolment, attempts, learned points, saved tests and answers survive switching, sync and restore', async () => {
  const memory = new Map();
  globalThis.localStorage = {
    getItem: key => memory.get(key) ?? null, setItem: (key, value) => memory.set(key, value),
    removeItem: key => memory.delete(key),
  };
  const original = 'EDX_ALEVEL_MATH_9MA0', alternative = 'AQA_ALEVEL_MATH_7357';
  const oldQuestion = 'EDX_9MA0_2023_JUNE_01_Q01_U01', newQuestion = 'AQA_7357_2023_JUNE_01_Q01_U01';
  await api.init();
  await api.signUp({ email: 'boards@example.test', password: 'local-only-test' });
  const backup = {
    enrolled_subjects: [original], learned_spec_points: ['EDX_MATH_POLY_3'],
    question_attempts: [{ attempt_id: 'old', question_id: oldQuestion, subject_id: original, marks_awarded: 2, max_marks: 3 }],
    paper_attempts: [{ paper_id: 'EDX_9MA0_2023_JUNE_01', subject_id: original, marks_awarded: 63, max_marks: 100 }],
    saved_answers: [{ attempt_id: 'draft', question_id: oldQuestion, subject_id: original, answer: '2x' }],
    custom_tests: [{ paper_id: 'old-test', subject_id: original, question_ids: [oldQuestion] }],
    sessions: [{ session_id: 'old-set', subject_id: original, question_ids: [oldQuestion] }],
    preferences: { lastSubject: original, targetGrades: { [original]: 'B' } },
  };
  await api.importData(backup);
  await api.init();
  assert.deepEqual(api.getProgress().enrolled_subjects, [original]);
  await api.setEnrolled(alternative, true);
  await api.setEnrolled(alternative, true);
  assert.deepEqual(api.getProgress().enrolled_subjects, [original, alternative]);
  await api.saveQuestionMark({ subject_id: alternative, question_id: newQuestion, marks: 2 }, 1);
  await api.setEnrolled(original, false);
  await api.init();
  assert.deepEqual(api.getProgress().enrolled_subjects, [alternative]);
  assert.equal(api.getProgress().question_attempts.find(q => q.question_id === oldQuestion).subject_id, original);
  assert.equal(api.getProgress().question_attempts.find(q => q.question_id === newQuestion).subject_id, alternative);
  for (const key of ['learned_spec_points', 'paper_attempts', 'saved_answers', 'custom_tests', 'sessions', 'preferences']) {
    assert.deepEqual(api.getProgress()[key], backup[key], key);
  }
  const exportAfterSwitch = api.exportData();
  await api.resetProgress();
  await api.importData(exportAfterSwitch);
  await api.init();
  assert.deepEqual(api.exportData().progress, exportAfterSwitch.progress);
});

test('the board and spec distinguish otherwise identical subject choices', () => {
  const choices = [
    { subject_id: 'EDX_ALEVEL_MATH_9MA0', level: 'A-Level', subject: 'Mathematics', board: 'Edexcel', spec_code: '9MA0' },
    { subject_id: 'AQA_ALEVEL_MATH_7357', level: 'A-Level', subject: 'Mathematics', board: 'AQA', spec_code: '7357' },
  ];
  assert.deepEqual(choices.map(subject => subjectChoiceLabel(subject, choices)), ['Mathematics · Edexcel 9MA0', 'Mathematics · AQA 7357']);
});

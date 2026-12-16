import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { linkGroups } from '../js/engine/linked-parts.js';
import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';
import { calibrationFixtures, evidenceFixtures, resolveEvidence } from '../supabase/functions/ai-marking/evidence.ts';

const expectedQualificationIds = new Map([
  ['EDX_9MA0_2018_JUNE_01_Q06_U01', '9MA0'],
  ['EDX_9MA0_2025_JUNE_01_Q01_U01', '9MA0'],
  ['EDX_9MA0_2025_JUNE_32_Q01_U01', '9MA0'],
  ['EDX_9MA0_2025_JUNE_32_Q04_U01', '9MA0'],
  ['EDX_9FM0_2025_JUNE_P1_Q01_U01', '9FM0'],
  ['EDX_9BN0_2025_JUNE_01_Q01_U01', '9BN0'],
  ['EDX_9PH0_2025_JUNE_01_Q11_U01', '9PH0'],
  ['OCR_H432_2025_JUNE_01_Q01_W', 'H432'],
  ['OCR_H446_2025_JUNE_01_Q01_a', 'H446'],
]);

test('evidence catalogue contains only reviewed A-level parts', () => {
  assert.equal(evidenceFixtures.length, expectedQualificationIds.size);
  for (const evidence of evidenceFixtures) {
    assert.equal(evidence.qualification.match(/\(([^)]+)\)$/)?.[1], expectedQualificationIds.get(evidence.questionId));
    assert.equal(evidence.board.length > 0, true);
    assert.ok(evidence.paper.includes(evidence.series));
    assert.equal(evidence.points.reduce((sum, point) => sum + point.marks, 0), evidence.maxMarks);
    assert.equal(new Set(evidence.points.map((point) => point.id)).size, evidence.points.length);
    assert.match(evidence.source.questionPdfUrl, /^https:\/\//);
    assert.match(evidence.source.markSchemePdfUrl, /^https:\/\//);
    assert.match(evidence.source.questionSourceSha256, /^[a-f0-9]{64}$/);
    assert.match(evidence.source.schemeSourceSha256, /^[a-f0-9]{64}$/);
    assert.match(evidence.source.questionAssetSha256, /^[a-f0-9]{64}$/);
    assert.match(evidence.source.schemeAssetSha256, /^[a-f0-9]{64}$/);
    assert.equal(evidence.source.schemeScope, 'part');
  }
});

test('source image crops match the pinned catalogue checksums', async () => {
  for (const evidence of evidenceFixtures) {
    for (const [assetPath, expectedHash] of [
      [evidence.source.questionAsset, evidence.source.questionAssetSha256],
      [evidence.source.schemeAsset, evidence.source.schemeAssetSha256],
      ...(evidence.source.contextAsset ? [[evidence.source.contextAsset, evidence.source.contextAssetSha256]] : []),
    ]) {
      const [, subjectFolder, paperId, fileName] = assetPath.split('/');
      const cataloguePath = new URL(`../data/${subjectFolder}-assets/${paperId}.json`, import.meta.url);
      const catalogue = JSON.parse(await readFile(cataloguePath, 'utf8'));
      const encoded = catalogue.assets[fileName].base64;
      const actualHash = createHash('sha256').update(Buffer.from(encoded, 'base64')).digest('hex');
      assert.equal(actualHash, expectedHash, `${evidence.questionId} ${fileName}`);
    }
  }
});

test('the additional Maths seed is an actual member of a canonical linked group', async () => {
  const evidence = resolveEvidence('EDX_9MA0_2018_JUNE_01_Q06_U01', '(a)');
  assert.ok(evidence);
  assert.equal(evidence.linkedGroupId, 'LINKED_EDX_9MA0_2018_JUNE_01_Q06_U01');
  const pack = JSON.parse(await readFile(new URL('../data/packs/maths/EDX_9MA0_2018_JUNE_01.json', import.meta.url), 'utf8'));
  const selected = new Set([
    evidence.questionId,
    'EDX_9MA0_2018_JUNE_01_Q06_U02',
  ]);
  const questions = new Map(pack.questions.filter((question) => selected.has(question.question_id))
    .map((question) => [question.question_id, question]));
  const papers = new Map(pack.papers.map((paper) => [paper.paper_id, paper]));
  const groups = linkGroups(questions, papers);
  assert.deepEqual(groups.get(evidence.linkedGroupId), [
    'EDX_9MA0_2018_JUNE_01_Q06_U01',
    'EDX_9MA0_2018_JUNE_01_Q06_U02',
  ]);
  assert.deepEqual(questions.get(evidence.questionId).depends_on_question_ids, undefined);
  assert.deepEqual(questions.get('EDX_9MA0_2018_JUNE_01_Q06_U02').depends_on_question_ids, [evidence.questionId]);
});

test('resolver requires an exact canonical question ID and matching part when supplied', () => {
  for (const evidence of evidenceFixtures) {
    assert.deepEqual(resolveEvidence(evidence.questionId, null), evidence);
    assert.deepEqual(resolveEvidence(evidence.questionId, evidence.partId), evidence);
    assert.equal(resolveEvidence(evidence.questionId, ' (a)'), null);
  }
  assert.equal(resolveEvidence('EDX_9MA0_2025_JUNE_01_Q01_U02', '(a)'), null);
  assert.equal(resolveEvidence('EDX_9MA0_2025_JUNE_01_Q01_U01', '(b)'), null);
  assert.equal(resolveEvidence('OCR_H432_2025_JUNE_01_Q01_W', '(a)'), null);
  assert.equal(resolveEvidence('', null), null);
  assert.equal(resolveEvidence('EDX_9MA0_2025_JUNE_01_Q01_U01', undefined), null);
});

test('calibration fixtures cover each canonical scheme with bounded independently checked marks', () => {
  assert.equal(calibrationFixtures.length, evidenceFixtures.length);
  const fixtureIds = new Set(calibrationFixtures.map((fixture) => fixture.questionId));
  assert.deepEqual(fixtureIds, new Set(evidenceFixtures.map((entry) => entry.questionId)));
  for (const fixture of calibrationFixtures) {
    const evidence = resolveEvidence(fixture.questionId, null);
    assert.ok(evidence);
    const caseIds = new Set();
    for (const calibration of fixture.cases) {
      assert.equal(caseIds.has(calibration.id), false);
      caseIds.add(calibration.id);
      assert.ok(Number.isInteger(calibration.expectedMarks));
      assert.ok(calibration.expectedMarks >= 0 && calibration.expectedMarks <= evidence.maxMarks);
      const maximumAward = calibration.awardedPointIds.reduce((sum, pointId) => {
        const point = evidence.points.find((candidate) => candidate.id === pointId);
        assert.ok(point, `Unknown rubric reference ${pointId} in ${fixture.questionId}`);
        return sum + point.marks;
      }, 0);
      assert.ok(maximumAward <= evidence.maxMarks);
      assert.equal(calibration.expectedMarks, maximumAward);
      if (evidence.requiresAnswerImage) assert.ok(calibration.answerImageDescription);
      else assert.ok(calibration.answer);
    }
    assert.ok(caseIds.has('correct'));
    assert.ok(caseIds.has('incorrect'));
  }
});

test('image-dependent physics evidence is explicitly gated on the answer image', () => {
  const evidence = resolveEvidence('EDX_9PH0_2025_JUNE_01_Q11_U01', '(a)');
  assert.equal(evidence.requiresAnswerImage, true);
  assert.equal(resolveEvidence('EDX_9MA0_2025_JUNE_01_Q01_U01', '(a)').requiresAnswerImage, false);
});


test('Edexcel 2019 Q12 has a complete ten-mark scheme for its four combined parts', async () => {
  const paper = 'EDX_9MA0_2019_JUNE_01';
  const { questions } = JSON.parse(await readFile(new URL(`../data/packs/maths/${paper}.json`, import.meta.url), 'utf8'));
  const question = questions.find(q => q.question_id === `${paper}_Q12_U01`);
  assert.equal(aiMarkingEvidenceGap(question), null);
  const evidence = resolvePackQuestion(question, questions, 'maths', false);
  assert.equal(evidence.maxMarks, 10);
  assert.deepEqual(evidence.references.map(reference => reference.name), ['Q12_full.webp', 'Q12_scheme.webp']);
  const bundle = await readFile(new URL(`../data/maths-assets/${paper}.json`, import.meta.url));
  const images = await loadOfficialImages(evidence, async url => {
    assert.equal(new URL(url).pathname, `/data/maths-assets/${paper}.json`);
    return new Response(bundle);
  });
  assert.equal(images.length, 2);

  const partial = { ...question, part_label: '(a)–(b)' };
  assert.equal(aiMarkingEvidenceGap(partial), 'scheme scope does not establish the selected part');
  const sibling = { ...question, question_id: `${paper}_Q12_U02` };
  assert.equal(resolvePackQuestion(question, [...questions, sibling], 'maths', false), null);
});

test('9BN0/03 June 2018 restored part rows keep the previous provider eligibility', async () => {
  const paper = 'EDX_9BN0_2018_JUNE_03';
  const pack = JSON.parse(await readFile(new URL('../data/packs/biology/' + paper + '.json', import.meta.url)));
  for (const part of ['Q07_U10', 'Q07_U11', 'Q07_U12']) {
    const q = pack.questions.find(question => question.question_id === paper + '_' + part);
    assert.equal(q.scheme_scope, 'part');
    assert.equal(q.include_in_custom_pool, true);
    assert.equal(aiMarkingEvidenceGap(q), 'selected scheme reviewed for self-marking only');
    assert.equal(resolvePackQuestion(q, pack.questions, 'biology', false), null);
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { sourceAuditSnapshotRevisions } from '../js/engine/source-audit-snapshot-revisions.js';

function fixture() {
  const subject = { subject_id: 'maths' };
  const paper = {
    paper_id: '9MA0-01-JUN23',
    board: 'Edexcel',
    spec_code: '9MA0',
    title: 'June 2023 Paper 1',
    level: 'A-Level',
    year: 2023,
    series: 'June',
    full_paper_pdf_url: 'https://example.test/9MA0-01.pdf',
    full_mark_scheme_pdf_url: 'https://example.test/9MA0-01-ms.pdf',
  };
  const makeQuestion = (id, number, label, marks, extra = {}) => ({
    question_id: id,
    subject_id: 'maths',
    paper_id: paper.paper_id,
    source_type: 'real_past_paper',
    qualification_code: '9MA0',
    level: 'A-Level',
    question_number: number,
    part_label: label,
    marks,
    difficulty: 'medium',
    content: { question_html: `<p>${id} prompt</p>`, question_image_url: `asset://${id}` },
    context: {},
    ...extra,
  });
  const questions = [
    makeQuestion('q3a', '3', '(a)', 1),
    makeQuestion('q3b', '3', '(b)', 2, { depends_on_question_ids: ['q3a'] }),
    makeQuestion('q4b', '4', '(b)', 2),
    makeQuestion('q5c', '5', '(c)', 3),
    makeQuestion('q6b', '6', '(b)', 2),
    makeQuestion('q6c', '6', '(c)', 2, { depends_on_question_ids: ['q6b'], context: { stem_text: 'Use your answer to (b).' } }),
    makeQuestion('choice-a', '7', '(a)', 2),
    makeQuestion('choice-b', '8', '(a)', 2),
    makeQuestion('ordinary', '9', '', 4),
  ];
  const questionsById = new Map(questions.map(question => [question.question_id, question]));
  const papersById = new Map([[paper.paper_id, paper]]);
  const groups = new Map([
    ['LINKED_q3a', ['q3a', 'q3b']],
    ['LINKED_q6b', ['q6b', 'q6c']],
  ]);
  for (const [id, ids] of groups) {
    ids.forEach((questionId, position) => {
      const question = questionsById.get(questionId);
      questionsById.set(questionId, {
        ...question,
        linked_group: { id, question_ids: ids, position, contiguous: true },
      });
    });
  }
  return { subject, questionsById, papersById };
}

const makeSnapshot = (bundle, ids, choices) => createTestSnapshot({ bundle, ids, title: 'Selected practice', choices });

test('freezes June 2023 Edexcel Q3(a)–(b) as one runner item in printed order', () => {
  const bundle = fixture();
  const snapshot = makeSnapshot(bundle, ['q3b'], []);
  assert.equal(snapshot.totalMarks, 3);
  assert.equal(snapshot.groups.length, 1);
  assert.equal(snapshot.groups[0].number, 1);
  assert.deepEqual(snapshot.groups[0].parts.map(part => [part.id, part.label, part.maxMarks]), [
    ['q3a', '(a)', 1],
    ['q3b', '(b)', 2],
  ]);
  assert.match(snapshot.groups[0].parts[0].reference, /Edexcel · 9MA0 · June 2023 Paper 1 · Q3\(a\)/);
  assert.equal(Object.isFrozen(snapshot), true);
  assert.equal(Object.isFrozen(snapshot.groups[0].parts[0]), true);
});

test('keeps standalone Q4(b) and Q5(c) selections free of unselected siblings', () => {
  const bundle = fixture();
  const snapshot = makeSnapshot(bundle, ['q4b', 'q5c'], []);
  assert.deepEqual(snapshot.groups.map(group => group.parts.map(part => part.id)), [['q4b'], ['q5c']]);
  assert.deepEqual(snapshot.groups.map(group => group.parts[0].reference.match(/Q\d+\([a-z]\)/)?.[0]), ['Q4(b)', 'Q5(c)']);
});

test('expands dependent Q6(c) with Q6(b) but keeps independent selected questions ordered', () => {
  const bundle = fixture();
  const snapshot = makeSnapshot(bundle, ['ordinary', 'q6c'], []);
  assert.deepEqual(snapshot.groups.map(group => group.parts.map(part => part.id)), [['ordinary'], ['q6b', 'q6c']]);
  assert.equal(snapshot.groups[1].number, 2);
  assert.equal(snapshot.groups[1].parts[0].maxMarks, 2);
  assert.equal(snapshot.groups[1].parts[1].maxMarks, 2);
});

test('freezes permitted alternatives and requires exactly the configured number in detailed marking', () => {
  const bundle = fixture();
  const choices = [{ count: 1, options: [['choice-a'], ['choice-b']] }];
  const snapshot = makeSnapshot(bundle, ['choice-a', 'choice-b', 'ordinary'], choices);
  assert.equal(snapshot.totalMarks, 6);
  const resolved = resolveTestSnapshot(snapshot, bundle);
  assert.throws(() => scoreTestSnapshot(snapshot, { mode: 'parts', marks: { 'choice-a': 0 }, chosenOptions: [], total: null }, resolved), /Select which options/);
  const score = scoreTestSnapshot(snapshot, {
    mode: 'parts', marks: { 'choice-a': 0, ordinary: 3 }, chosenOptions: [[0]], total: null,
  }, resolved);
  assert.equal(score.awarded, 3);
  assert.equal(score.maxMarks, 6);
  assert.equal(score.unmarked, 0);
  assert.equal(score.percentage, 50);
  assert.throws(() => scoreTestSnapshot(snapshot, {
    mode: 'parts', marks: { 'choice-a': 2, 'choice-b': 2 }, chosenOptions: [[0]], total: null,
  }, resolved), /Invalid mark/);
});

test('accepts zero, keeps unmarked parts unknown and validates an overall-only score against frozen marks', () => {
  const bundle = fixture();
  const snapshot = makeSnapshot(bundle, ['q3a', 'q3b'], []);
  const resolved = resolveTestSnapshot(snapshot, bundle);
  const partial = scoreTestSnapshot(snapshot, { mode: 'parts', marks: { q3a: 0 }, chosenOptions: [], total: null }, resolved);
  assert.equal(partial.awarded, 0);
  assert.equal(partial.maxMarks, 3);
  assert.equal(partial.percentage, null);
  assert.equal(partial.unmarked, 1);
  assert.deepEqual(partial.marks, { q3a: 0 });
  assert.equal(scoreTestSnapshot(snapshot, { mode: 'overall', total: 0 }, resolved).percentage, 0);
  assert.throws(() => scoreTestSnapshot(snapshot, { mode: 'overall', total: 4 }, resolved), /0 to 3/);
});

test('resolves exact unchanged questions, compatible legacy IDs and reports unavailable or revised content', () => {
  const original = fixture();
  const snapshot = makeSnapshot(original, ['q4b', 'q5c'], []);
  const revised = fixture();
  const changed = revised.questionsById.get('q4b');
  const oldQ5c = revised.questionsById.get('q5c');
  revised.questionsById.set('q4b', { ...changed, content: { question_html: '<p>Changed</p>' } });
  revised.questionsById.delete('q5c');
  const legacyId = { ...oldQ5c, question_id: 'q5c-v2', legacy_ids: ['q5c'] };
  revised.questionsById.set('q5c-v2', legacyId);
  const resolved = resolveTestSnapshot(snapshot, revised);
  assert.equal(resolved.has('q4b'), false);
  assert.equal(resolved.get('q5c')?.question.question_id, 'q5c-v2');
  assert.equal(snapshot.totalMarks, 5);
  const edited = makeSnapshot(revised, ['q4b'], []);
  assert.notEqual(edited.id, snapshot.id);
});

test('detects a revised scheme or prompt crop at the same path without changing the frozen test', async () => {
  const bundle = fixture();
  const prompt = 'assets/maths/PAPER/Q4B.webp';
  const scheme = 'assets/maths/PAPER/MS4B.webp';
  const context = 'assets/maths/PAPER/INTRO4.webp';
  const question = bundle.questionsById.get('q4b');
  question.content = { question_image_url: prompt, mark_scheme_image_url: scheme };
  question.context = { figures: [{ image_url: context }] };
  const initial = makeSnapshot(bundle, ['q4b'], []);
  const resolved = resolveTestSnapshot(initial, bundle);
  const versions = new Map([[prompt, 'prompt-original'], [scheme, 'scheme-original'], [context, 'intro-original']]);
  const checksums = async (paths) => new Map(paths.map(path => [path, versions.get(path)]));
  const pinned = await pinTestCrops(initial, resolved, { checksums });
  assert.notEqual(pinned.id, initial.id);
  assert.equal(pinned.totalMarks, 2);
  assert.equal(pinned.id, (await pinTestCrops(initial, resolved, { checksums })).id);
  versions.set(scheme, 'scheme-revised');
  const current = (await verifyTestCrops(pinned, resolved, { checksums })).get('q4b');
  assert.equal(current.promptRevised, false);
  assert.equal(current.schemeRevised, true);
  versions.set(context, 'intro-revised');
  assert.equal((await verifyTestCrops(pinned, resolved, { checksums })).get('q4b').promptRevised, true);
  assert.equal(await verifyTestCrops(initial, resolved, { checksums }), resolved);
});

test('re-exports a verified printed tariff crop while preserving the pinned OCR scheme', async () => {
  const paperId = 'OCR_F200_SAMPLE';
  const id = `${paperId}_Q02_a`;
  const read = (name) => JSON.parse(readFileSync(new URL(`../data/${name}.json`, import.meta.url)));
  const pack = read(`packs/itbank/${paperId}`);
  const paper = pack.papers[0];
  const cataloguePaper = read(`papers/${paper.subject_id}`).find((entry) => entry.paper_id === paperId);
  const bundle = {
    subject: { subject_id: paper.subject_id },
    questionsById: new Map(pack.questions.map((question) => [question.question_id, question])),
    papersById: new Map([[paperId, { ...cataloguePaper, ...paper }]]),
  };
  const current = makeSnapshot(bundle, [id], []);
  const assets = read(`itbank-assets/${paperId}`).assets;
  const checksums = async (paths) => new Map(paths.map((path) => [path, assets[path.split('/').at(-1)]?.sha256]));
  const pinned = await pinTestCrops(current, resolveTestSnapshot(current, bundle), { checksums });
  const [group] = pinned.groups;
  const [part] = group.parts;
  const [review] = sourceAuditSnapshotRevisions[id];
  assert.equal(part.promptCrops, review.compatibleCrops[1]);
  const original = {
    ...pinned,
    groups: [{ ...group, parts: [{ ...part, fingerprint: review.before, promptCrops: review.compatibleCrops[0] }] }],
  };
  const resolved = resolveTestSnapshot(original, bundle, { sourceRevisions: sourceAuditSnapshotRevisions });
  const verified = await verifyTestCrops(original, resolved, { checksums });
  assert.equal(verified.get(id).promptRevised, false);
  assert.equal(verified.get(id).schemeRevised, false);
  assert.equal(verified.get(id).question.marks, part.maxMarks);

  const prompt = bundle.questionsById.get(id).content.question_image_url.split('/').at(-1);
  assets[prompt].sha256 = 'another source revision';
  assert.equal((await verifyTestCrops(original, resolved, { checksums })).get(id).promptRevised, true);
});

test('the verified Film scoring part resolves both previously published versions', () => {
  const paperId = 'EDUQAS_A670QS_2019_JUNE_C1';
  const id = `${paperId}_Q11`;
  const read = (name) => JSON.parse(readFileSync(new URL(`../data/${name}.json`, import.meta.url)));
  const pack = read(`packs/film/${paperId}`);
  const paper = pack.papers[0];
  const cataloguePaper = read(`papers/${paper.subject_id}`).find((entry) => entry.paper_id === paperId);
  const bundle = {
    subject: { subject_id: paper.subject_id },
    questionsById: new Map(pack.questions.map((question) => [question.question_id, question])),
    papersById: new Map([[paperId, { ...cataloguePaper, ...paper }]]),
  };
  const revision = sourceAuditSnapshotRevisions[id];
  assert.equal(revision.length, 2);
  const current = makeSnapshot(bundle, [id], []);
  assert.equal(current.totalMarks, 40);
  const [group] = current.groups;
  const [part] = group.parts;
  for (const { before } of revision) {
    const original = { ...current, groups: [{ ...group, parts: [{ ...part, fingerprint: before }] }] };
    const resolved = resolveTestSnapshot(original, bundle, { sourceRevisions: sourceAuditSnapshotRevisions });
    assert.equal(resolved.get(id)?.question.question_id, id);
    assert.match(resolved.get(id)?.question.content.mark_scheme_html, /indicative|assessment/i);
    assert.equal(resolved.get(id)?.promptRevised, false);
  }
});

test('real Edexcel 9MA0/01 June 2023 Q3(a)–(b) and standalone Q4(b) retain exact scoring parts', () => {
  const pack = JSON.parse(readFileSync(new URL('../data/packs/maths/EDX_9MA0_2023_JUNE_01.json', import.meta.url)));
  const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
  const papersById = new Map(pack.papers.map(paper => [paper.paper_id, paper]));
  linkGroups(questionsById, papersById);
  const bundle = { subject: { subject_id: pack.papers[0].subject_id }, questionsById, papersById };
  const q3b = 'EDX_9MA0_2023_JUNE_01_Q03_U02';
  const linked = makeSnapshot(bundle, [q3b], []);
  assert.deepEqual(linked.groups.map(group => group.parts.map(part => part.id)), [[
    'EDX_9MA0_2023_JUNE_01_Q03_U01', q3b,
  ]]);
  assert.deepEqual(linked.groups[0].parts.map(part => part.maxMarks), [1, 2]);
  assert.match(linked.groups[0].reference, /9MA0 · June 2023 · A-Level Pure Mathematics 01 · Q3/);

  const q4b = 'EDX_9MA0_2023_JUNE_01_Q04_U02';
  const standalone = makeSnapshot(bundle, [q4b], []);
  assert.deepEqual(standalone.groups.map(group => group.parts.map(part => part.id)), [[q4b]]);
  assert.equal(standalone.totalMarks, 2);
});

test('real AQA Politics choice groups preserve their two allowed alternatives and single-answer rule', () => {
  const pack = JSON.parse(readFileSync(new URL('../data/packs/politics/AQA_7152_2020_NOVEMBER_01.json', import.meta.url)));
  const paper = pack.papers[0];
  const options = paper.choice_groups[0].map(option => Array.isArray(option) ? option : [option]);
  const ids = options.flat();
  const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
  const papersById = new Map([[paper.paper_id, paper]]);
  linkGroups(questionsById, papersById);
  const bundle = { subject: { subject_id: paper.subject_id }, questionsById, papersById };
  const snapshot = makeSnapshot(bundle, ids, [{ count: 1, options }]);
  assert.equal(snapshot.choices[0].count, 1);
  assert.deepEqual(snapshot.choices[0].options.map(option => option.partIds), options);
  assert.equal(snapshot.choices[0].options[0].maxMarks, 25);
  assert.equal(snapshot.choices[0].options[1].maxMarks, 25);
  assert.equal(snapshot.totalMarks, 25);
});

for (const { subjectSlug, paperId, unit, label, marks, prerequisite } of [
  { subjectSlug: 'edxigmaths', paperId: 'EDX_4MA1_2021_JUNE_2H', unit: 'Q22_U01', label: /Q22$/, marks: 4 },
  { subjectSlug: 'edxigfpm', paperId: 'EDX_4PM1_2022_JANUARY_02', unit: 'Q10_U05', label: /Q10\(e\)\(i\)–\(ii\)$/, marks: 3, prerequisite: 'Q10_U04' },
]) {
  test(`preserves the original and intermediate saved tests for ${paperId} ${unit}`, async () => {
    const id = `${paperId}_${unit}`;
    const read = (path) => JSON.parse(readFileSync(new URL(`../data/${path}.json`, import.meta.url)));
    const pack = read(`packs/${subjectSlug}/${paperId}`);
    const paper = pack.papers[0];
    const catalogue = read(`papers/${paper.subject_id}`).find(entry => entry.paper_id === paperId);
    const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
    const papersById = new Map([[paperId, { ...catalogue, ...paper }]]);
    linkGroups(questionsById, papersById);
    const bundle = { subject: { subject_id: paper.subject_id }, questionsById, papersById };
    const assets = read(`${subjectSlug}-assets/${paperId}`).assets;
    const checksums = async paths => new Map(paths.map(path => [path, assets[path.split('/').at(-1)]?.sha256]));
    const snapshot = makeSnapshot(bundle, [id], []);
    const pinned = await pinTestCrops(snapshot, resolveTestSnapshot(snapshot, bundle), { checksums });
    const [group] = pinned.groups;
    const part = group.parts.at(-1);
    assert.deepEqual(group.parts.map(p => p.id), prerequisite ? [paperId + '_' + prerequisite, id] : [id]);
    assert.equal(pinned.totalMarks, prerequisite ? 11 : marks);
    assert.equal(part.maxMarks, marks);
    assert.match(part.reference, label);

    const revisions = sourceAuditSnapshotRevisions[id];
    const [firstPublishedRepair] = revisions;
    const precedingVersions = [
      [firstPublishedRepair.before, firstPublishedRepair.compatibleCrops[0]],
      [firstPublishedRepair.after, firstPublishedRepair.compatibleCrops[1]],
    ];
    for (const [fingerprint, promptCrops] of precedingVersions) {
      // These versions were saved as standalone questions, before linking (e) to (d).
      const savedPart = { ...part, label: '', fingerprint, promptCrops };
      const saved = { ...pinned, totalMarks: marks, groups: [{ ...group, reference: part.reference, parts: [savedPart] }] };
      const resolved = resolveTestSnapshot(saved, bundle, { sourceRevisions: sourceAuditSnapshotRevisions });
      const verified = await verifyTestCrops(saved, resolved, { checksums });
      assert.equal(verified.get(id)?.compatibleRevision, true);
      assert.deepEqual(verified.get(id).question.depends_on_question_ids ?? [], []);
      assert.equal(verified.get(id).promptRevised, false);
      assert.equal(verified.get(id).schemeRevised, false);
      assert.equal(scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: marks } }, verified).awarded, marks);
      assert.throws(() => scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: marks + 1 } }, verified), /Invalid mark/);
    }
  });
}

test('export references keep the printed number exactly once and preserve decimal and nested parts', () => {
  for (const [number, label, expected] of [
    ['4','4(a)','Q4(a)'], ['4','4(a)(ii)','Q4(a)(ii)'], ['4','(a)(ii)','Q4(a)(ii)'],
    ['4','4.2','Q4.2'], ['04','04.2','Q04.2'], ['4(a)','(a)','Q4(a)'],
    ['4','4','Q4'], ['4','a(ii)','Q4(a)(ii)'], ['4','04','Q04'],
  ]) {
    const bundle = fixture();
    Object.assign(bundle.questionsById.get('q4b'), {question_number:number, part_label:label});
    const [part] = makeSnapshot(bundle, ['q4b']).groups[0].parts;
    assert.equal(part.reference.split(' · ').at(-1), expected);
  }
});

test('a linked export crossing question numbers keeps each complete subpart label', () => {
  const bundle = fixture();
  bundle.questionsById.get('q3a').part_label = '3(a)';
  Object.assign(bundle.questionsById.get('q3b'), {question_number:'4', part_label:'4.2'});
  const [group] = makeSnapshot(bundle, ['q3b']).groups;
  assert.deepEqual(group.parts.map(p => p.label), ['Q3(a)','Q4.2']);
});

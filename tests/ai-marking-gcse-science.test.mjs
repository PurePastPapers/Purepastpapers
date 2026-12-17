import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-gcse-science-review.js';
import archiveReview from '../js/data/ai-marking-gcse-science-archive-review.js';
import synergyReview from '../js/data/ai-marking-synergy-review.js';
import { aiMarkingCandidate, evidenceHolds } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const banks = { 8461: 'aqagcsebio', 8462: 'aqagcsechem', 8464: 'aqatrilogy', 8465: 'aqasynergy' };
const bankFor = paper => banks[paper.split('_')[1]];
const packPath = paper => `/data/packs/${bankFor(paper)}/${paper}.json`;
const bundlePath = paper => `/data/${bankFor(paper)}-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));

test('AQA GCSE science admits exactly the pinned scoring units and tariffs', async () => {
  assert.ok(Object.keys(archiveReview).length > 0);
  for (const paper of Object.keys(archiveReview)) {
    assert.equal(Object.hasOwn(review, paper) || Object.hasOwn(synergyReview, paper), false, paper);
  }
  for (const [paper, { parts }] of Object.entries({ ...review, ...archiveReview })) {
    const pack = await read(packPath(paper));
    const fetcher = async url => {
      const { origin, pathname } = new URL(url);
      assert.equal(origin, 'https://purepastpapers.com');
      assert.equal(pathname, packPath(paper));
      return Response.json(pack);
    };
    const eligible = pack.questions.filter(aiMarkingCandidate).map(q => q.question_id);
    assert.deepEqual(eligible.sort(), Object.keys(parts).sort(), paper);
    for (const [id, part] of Object.entries(parts)) {
      assert.equal(evidenceHolds.has(id), false, id);
      const official = await resolveOfficialQuestion(id, part.label, fetcher);
      assert.equal(official?.maxMarks, part.marks, id);
      assert.deepEqual(Object.fromEntries(official.references.map(ref => [ref.name, ref.sha256])), part.assets, id);
    }
  }
});

test('a reviewed part loses eligibility when evidence identity or context changes', async () => {
  const paper = 'AQA_8462_2024_JUNE_1F';
  const {questions} = await read(packPath(paper));
  const q = questions.find(item => item.question_id === paper + '_Q03_6');
  assert.equal(aiMarkingCandidate(q), true);
  const changed = [
    { ...q, subject_id: 'AQA_GCSE_COMBSCI_8464' },
    { ...q, provenance: { ...q.provenance, printed_tariffs: [1] } },
    { ...q, scheme_question_number: '03.5' },
    { ...q, depends_on_question_ids: [paper + '_Q03_5'] },
    { ...q, context: { ...q.context, official_resources: [{kind: 'insert'}] } },
    { ...q, provenance: { ...q.provenance, scheme_source_sha256: 'a'.repeat(64) } },
    { ...q, content: { ...q.content, mark_scheme_image_url: q.content.question_image_url } },
  ];
  for (const item of changed) {
    assert.equal(aiMarkingCandidate(item), false);
    assert.equal(resolvePackQuestion(item, questions, bankFor(paper), false), null);
  }
});

test('exact published crop passes and changed scheme bytes are held', async () => {
  const paper = 'AQA_8462_2024_JUNE_1F';
  const {questions} = await read(packPath(paper));
  const q = questions.find(item => item.question_id === paper + '_Q03_6');
  const official = resolvePackQuestion(q, questions, bankFor(paper), false);
  const bundle = await read(bundlePath(paper));
  assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
  const scheme = official.references.find(ref => ref.role === 'Official marking scheme');
  const prompt = official.references.find(ref => ref.role.startsWith('Selected question'));
  bundle.assets[scheme.name] = bundle.assets[prompt.name];
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
});


test('2021 Trilogy holds missing apparatus and uses the exact repaired allele key and table', async () => {
  const prefix = 'AQA_8464_2021_NOVEMBER_';
  for (const [form, labels] of [['B1F', ['05_3', '05_4', '05_5']], ['B1H', ['01_3', '01_4', '01_5']]]) {
    const paper = prefix + form;
    const { questions } = await read(packPath(paper));
    for (const label of labels) {
      const q = questions.find(item => item.question_id === paper + '_Q' + label);
      assert.ok(q);
      assert.equal(resolvePackQuestion(q, questions, 'aqatrilogy', false), null);
    }
  }

  for (const [form, labels, stem] of [['B2F', ['01_5'], 'CTX_18b7d897a9df9c5c.webp'],
    ['B2H', ['05_3', '05_4'], 'CTX_c0548edc28851070.webp']]) {
    const paper = prefix + form;
    const { questions } = await read(packPath(paper));
    const bundle = await read(bundlePath(paper));
    for (const label of labels) {
      const q = questions.find(item => item.question_id === paper + '_Q' + label);
      const official = resolvePackQuestion(q, questions, 'aqatrilogy', false);
      assert.equal(official?.maxMarks, 1);
      assert.ok(official.references.some(ref => ref.name === stem));
      assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
      const substitute = structuredClone(bundle);
      substitute.assets[stem] = bundle.assets[`Q${label}_scheme.webp`];
      assert.equal(await loadOfficialImages(official, async () => Response.json(substitute)), null);
    }
  }
});

test('2020 Trilogy uses the restored leaf table and exact replacement prompt', async () => {
  const prefix = 'AQA_8464_2020_NOVEMBER_';
  const cases = [
    ['B1F', '03_4', 'CTX_d95936604e552fe5.webp', 2, '01_6'],
    ['B2H', '06_1', 'Q06_1_official_prompt.webp', 1, '06_3'],
  ];
  for (const [form, label, asset, marks, held] of cases) {
    const paper = prefix + form;
    const { questions } = await read(packPath(paper));
    const question = suffix => questions.find(item => item.question_id === paper + '_Q' + suffix);
    const official = resolvePackQuestion(question(label), questions, 'aqatrilogy', false);
    assert.equal(official?.maxMarks, marks);
    assert.ok(official.references.some(ref => ref.name === asset));
    const bundle = await read(bundlePath(paper));
    assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
    bundle.assets[asset] = bundle.assets[`Q${label}_scheme.webp`];
    assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
    assert.equal(resolvePackQuestion(question(held), questions, 'aqatrilogy', false), null);
  }
});

test('2021 Trilogy Chemistry requires the restored official data and exact part rubric', async () => {
  const prefix = 'AQA_8464_2021_NOVEMBER_';
  const cases = [
    ['C2F', '02_4', 'CTX_17f97e08ca70de99.webp', '02_1'],
    ['C2H', '06_2', 'Q06_2_official_prompt.webp', '04_3'],
  ];
  for (const [form, label, asset, held] of cases) {
    const paper = prefix + form;
    const { questions } = await read(packPath(paper));
    const find = suffix => questions.find(q => q.question_id === paper + '_Q' + suffix);
    const q = find(label);
    const official = resolvePackQuestion(q, questions, 'aqatrilogy', false);
    assert.equal(official?.maxMarks, 2);
    assert.ok(official.references.some(ref => ref.name === asset));
    const bundle = await read(bundlePath(paper));
    assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
    bundle.assets[asset] = bundle.assets[`Q${label}_scheme.webp`];
    assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
    assert.equal(resolvePackQuestion(find(held), questions, 'aqatrilogy', false), null);
  }
});

test('the 2023 Trilogy calculation requiring a separately issued equations sheet stays held', async () => {
  const paper = 'AQA_8464_2023_JUNE_P1F';
  const { questions } = await read(packPath(paper));
  const q = questions.find(item => item.question_id === paper + '_Q03_9');
  assert.ok(q);
  assert.equal(aiMarkingCandidate(q), false);
  assert.equal(resolvePackQuestion(q, questions, bankFor(paper), false), null);
});


test('archive parts with cropped prompts, adjacent response areas, or practical evidence stay held', async () => {
  const cases = [
    ['AQA_8465_2022_JUNE_3F', '01_1'],
    ['AQA_8465_2023_JUNE_1F', '07_3'],
    ['AQA_8461_2023_JUNE_1F', '03_2'],
    ['AQA_8461_2023_JUNE_2F', '05_3'],
    ['AQA_8461_2023_JUNE_1H', '03_4'],
    ['AQA_8462_2022_JUNE_1F', '07_3'],
  ];
  for (const [paper, label] of cases) {
    const { questions } = await read(packPath(paper));
    const id = paper + '_Q' + label;
    const question = questions.find(item => item.question_id === id);
    assert.ok(question, id);
    assert.equal(aiMarkingCandidate(question), false, id);
    assert.equal(resolvePackQuestion(question, questions, bankFor(paper), false), null, id);
  }
});

test('an archive one-box part resolves with its exact one-mark scheme and full question image', async () => {
  const paper = 'AQA_8461_2023_JUNE_1F';
  const { questions } = await read(packPath(paper));
  const id = paper + '_Q01_8';
  const question = questions.find(item => item.question_id === id);
  assert.equal(aiMarkingCandidate(question), true);
  const official = resolvePackQuestion(question, questions, bankFor(paper), false);
  assert.equal(official.maxMarks, 1);
  const bundle = await read(bundlePath(paper));
  const images = await loadOfficialImages(official, async () => Response.json(bundle));
  assert.equal(images?.length, 3);
  assert.equal(official.references.find(ref => ref.role === 'Official marking scheme').name, 'Q01_8_scheme.webp');
});

test('repaired Biology options and investigation context require their newly pinned image bytes', async () => {
  const paper = 'AQA_8461_2023_JUNE_1F';
  const { questions } = await read(packPath(paper));
  const bundle = await read(bundlePath(paper));
  for (const suffix of ['01_1', '01_9']) {
    const id = paper + '_Q' + suffix;
    const question = questions.find(item => item.question_id === id);
    const official = resolvePackQuestion(question, questions, bankFor(paper), false);
    assert.equal(official?.maxMarks, 1);
    assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
  }
  const question = questions.find(item => item.question_id === paper + '_Q01_9');
  const official = resolvePackQuestion(question, questions, bankFor(paper), false);
  const stem = official.references.find(ref => ref.name.startsWith('CTX_'));
  const staleStem = questions.find(item => item.question_id === paper + '_Q01_1').context.stem_image_url.split('/').at(-1);
  assert.notEqual(stem.name, staleStem);
  bundle.assets[stem.name] = bundle.assets[staleStem];
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
});

test('a shared stem correction admits only individually verified Biology parts', async () => {
  const paper = 'AQA_8461_2023_JUNE_1F';
  const { questions } = await read(packPath(paper));
  const group = questions.filter(question => question.question_number === '2');
  assert.equal(group.length, 9);
  assert.ok(group.every(question => question.provenance.context_regions.every(region => region.page >= 6)));
  const verified = group.filter(aiMarkingCandidate);
  assert.deepEqual(verified.map(question => question.part_label), ['02.1', '02.7', '02.8']);
  assert.equal(verified[1].context.stem_image_url, verified[2].context.stem_image_url);
  const remaining = group.filter(question => !aiMarkingCandidate(question));
  for (const question of remaining) {
    assert.equal(resolvePackQuestion(question, questions, bankFor(paper), false), null);
  }
});

test('Synergy Q03 uses only the exact repaired written context and retains each printed cap', async () => {
  const paper = 'AQA_8465_2024_JUNE_3F';
  const { questions } = await read(packPath(paper));
  const group = questions.filter(question => question.question_number === '3');
  const bundle = await read(bundlePath(paper));
  assert.deepEqual(group.map(question => question.part_label), ['03.1', '03.2', '03.3', '03.4', '03.5', '03.6']);
  assert.ok(group.slice(0, 4).every(question => question.context.stem_image_url === group[0].context.stem_image_url));
  assert.equal(group[4].context.stem_image_url, group[5].context.stem_image_url);
  assert.notEqual(group[0].context.stem_image_url, group[4].context.stem_image_url);
  const expected = [1, 1, 2, 2, 2, 2];
  for (const [index, question] of group.entries()) {
    const official = resolvePackQuestion(question, questions, bankFor(paper), false);
    assert.equal(official?.maxMarks, expected[index]);
    assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
  }
  const held = questions.filter(q => ['09.1', '09.2', '09.4'].includes(q.part_label));
  assert.equal(held.length, 3);
  assert.ok(held.every(q => !aiMarkingCandidate(q) && resolvePackQuestion(q, questions, bankFor(paper), false) === null));
});

test('Synergy Paper 1F admits just the five independently approved parts', async () => {
  const paper = 'AQA_8465_2024_JUNE_1F';
  const { questions } = await read(packPath(paper));
  const eligible = questions.filter(aiMarkingCandidate);
  assert.deepEqual(eligible.map(q => q.part_label), ['05.2', '05.6', '05.7', '08.1', '08.2']);
  const bundle = await read(bundlePath(paper));
  for (const question of eligible) {
    const result = resolvePackQuestion(question, questions, bankFor(paper), false);
    assert.equal(result?.maxMarks, question.marks);
    assert.equal((await loadOfficialImages(result, async () => Response.json(bundle)))?.length, 3);
  }
  const held = questions.filter(q => ['05.4', '05.5', '08.4', '08.5', '08.7', '08.8'].includes(q.part_label));
  assert.equal(held.length, 6);
  assert.ok(held.every(q => resolvePackQuestion(q, questions, bankFor(paper), false) === null));
});

test('2022 Trilogy marks only checked parts across the seven reviewed papers', async () => {
  const counts = { B1F: 20, B1H: 10, B2F: 5, B2H: 2, C1F: 18, C1H: 14, C2H: 10 };
  let scored = 0;
  let recovered = 0;
  for (const [component, count] of Object.entries(counts)) {
    const paper = 'AQA_8464_2022_JUNE_' + component;
    const { questions } = await read(packPath(paper));
    scored += questions.filter(q => Number.isSafeInteger(q.marks) && q.marks > 0).length;
    const restored = questions.filter(q => q.provenance.extraction_version === 'aqa-gcse-source-recovery-v1');
    recovered += restored.length;
    for (const q of restored) {
      assert.ok(!aiMarkingCandidate(q), q.question_id);
      assert.equal(resolvePackQuestion(q, questions, bankFor(paper), false), null, q.question_id);
    }
    assert.equal(questions.filter(aiMarkingCandidate).length, count, paper);
    const bundle = await read(bundlePath(paper));
    for (const q of questions.filter(aiMarkingCandidate)) {
      const official = resolvePackQuestion(q, questions, bankFor(paper), false);
      assert.ok(official, q.question_id);
      assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length,
        q.context.stem_image_url ? 3 : 2, q.question_id);
    }
  }
  assert.equal(scored - recovered, 239);
  assert.equal(recovered, 13);
  for (const [component, suffix] of [['B1H', '03_3'], ['B1F', '02_8'], ['B2F', '03_5'], ['B2H', '06_3'], ['C2H', '06_5'], ['C2H', '04_1']]) {
    const paper = 'AQA_8464_2022_JUNE_' + component;
    const { questions } = await read(packPath(paper));
    const denied = questions.find(q => q.question_id === paper + '_Q' + suffix);
    assert.ok(denied, paper + suffix);
    assert.equal(resolvePackQuestion(denied, questions, bankFor(paper), false), null, denied.question_id);
  }
});

test('repaired Trilogy context and equation or rubric bytes are individually pinned', async () => {
  const paper = 'AQA_8464_2022_JUNE_C1F';
  const { questions } = await read(packPath(paper));
  const bundle = await read(bundlePath(paper));
  for (const [label, asset, legacy] of [
    ['02.2', 'Q02_2_complete_equation.webp', 'Q02_2.webp'],
    ['02.3', 'Q02_3_official_scheme.webp', 'Q02_3_scheme.webp'],
  ]) {
    const q = questions.find(item => item.part_label === label);
    const official = resolvePackQuestion(q, questions, bankFor(paper), false);
    assert.ok(official.references.some(ref => ref.name === asset));
    assert.equal(official.references.some(ref => ref.name === legacy), false);
    const changed = structuredClone(bundle);
    changed.assets[asset] = bundle.assets[legacy];
    assert.equal(await loadOfficialImages(official, async () => Response.json(changed)), null);
  }
  const q = questions.find(item => item.part_label === '02.2');
  const wrongStem = { ...q, context: { ...q.context,
    stem_image_url: questions.find(item => item.part_label === '01.1').context.stem_image_url } };
  assert.equal(resolvePackQuestion(wrongStem, questions, bankFor(paper), false), null);
});

test('written responses can use pinned printed figures while missing or graphical responses stay held', async () => {
  const papers = [
    ['AQA_8464_2022_JUNE_B2F', '02.9', '03.5', 1],
    ['AQA_8464_2023_JUNE_C1F', '03.7', '03.4', 3],
    ['AQA_8464_2023_JUNE_B1F', '06.6', null, 2],
  ];
  for (const [paper, label, held, cap] of papers) {
    const { questions } = await read(packPath(paper));
    const q = questions.find(item => item.part_label === label);
    const official = resolvePackQuestion(q, questions, bankFor(paper), false);
    assert.equal(official?.maxMarks, cap);
    const bundle = await read(bundlePath(paper));
    assert.equal((await loadOfficialImages(official, async () => Response.json(bundle)))?.length, 3);
    const contextAsset = q.context.stem_image_url.split('/').at(-1);
    delete bundle.assets[contextAsset];
    assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
    if (held) {
      const unavailable = questions.find(item => item.part_label === held);
      assert.ok(unavailable);
      assert.equal(resolvePackQuestion(unavailable, questions, bankFor(paper), false), null);
    }
  }
});

test('reviewed response diagrams and units retain their approved question and exact marking evidence', async () => {
  for (const [pid, part] of [
    ['AQA_8462_2022_JUNE_2F', '04_1'],
    ['AQA_8462_2023_JUNE_2H', '08_2'],
    ['AQA_8464_2021_NOVEMBER_C2F', '02_4'],
    ['AQA_8464_2022_JUNE_C2H', '02_3'],
  ]) {
    const { questions } = await read(packPath(pid));
    const q = questions.find(row => row.question_id === pid + '_Q' + part);
    const official = resolvePackQuestion(q, questions, bankFor(pid), false);
    assert.equal(official?.maxMarks, q.marks, q.question_id);
    const bundle = await read(bundlePath(pid));
    assert.ok(await loadOfficialImages(official, async () => Response.json(bundle)), q.question_id);
    bundle.assets['Q' + part + '.webp'] = bundle.assets['Q' + part + '_scheme.webp'];
    assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
  }
});

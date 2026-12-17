import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-aqa-environmental-science-review.js';
import { aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';
import {
  loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion,
} from '../supabase/functions/ai-marking/official.ts';

const bank = 'aqaalenvsci';
const subject = 'AQA_ALEVEL_ENVSCI_7447';
const repairedPaper = 'AQA_7447_2021_NOVEMBER_01';
const choiceId = repairedPaper + '_Q03_3';
const packPath = paper => `/data/packs/${bank}/${paper}.json`;
const bundlePath = paper => `/data/${bank}-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));

test('Environmental Science serves only the replayed parts with exact source images and marks', async () => {
  const index = await read('/data/packs/index.json');
  const entries = index.packs.filter(entry => entry.subject_id === subject && entry.enabled !== false);
  assert.equal(entries.length, 9);
  let scored = 0;
  let eligible = 0;
  for (const entry of entries) {
    const pack = await read('/data/packs/' + entry.file);
    const paper = pack.papers[0].paper_id;
    const parts = review[paper]?.parts || {};
    scored += pack.questions.filter(q => !q.historical_only && Number.isSafeInteger(q.marks) && q.marks > 0).length;
    const actual = pack.questions.filter(aiMarkingCandidate).map(q => q.question_id).sort();
    eligible += actual.length;
    assert.deepEqual(actual, Object.keys(parts).sort(), paper);
    if (!review[paper]) continue;

    const bundle = await read(bundlePath(paper));
    const fetcher = async url => {
      const { origin, pathname } = new URL(url);
      assert.equal(origin, 'https://purepastpapers.com');
      if (pathname === packPath(paper)) return Response.json(pack);
      assert.equal(pathname, bundlePath(paper));
      return Response.json(bundle);
    };
    for (const [id, part] of Object.entries(parts)) {
      const official = await resolveOfficialQuestion(id, part.label.includes('.') ? part.label : id, fetcher);
      assert.equal(official?.maxMarks, part.marks, id);
      assert.deepEqual(Object.fromEntries(official.references.map(ref => [ref.name, ref.sha256])), part.assets, id);
      assert.equal((await loadOfficialImages(official, fetcher))?.length, part.stem ? 3 : 2, id);
    }
  }
  assert.equal(scored, 323);
  assert.equal(eligible, 101);
});

test('repaired choices, research setup and selected scheme are all checked before grading', async () => {
  const { questions } = await read(packPath(repairedPaper));
  const q = questions.find(item => item.question_id === choiceId);
  const official = resolvePackQuestion(q, questions, bank, false);
  assert.equal(official.maxMarks, 1);
  assert.equal(official.partId, '03.3');
  assert.equal(official.references.length, 3);
  assert.ok(official.references[0].name.startsWith('CTX_'));
  assert.deepEqual(official.references.slice(1).map(ref => ref.name), ['Q03_3.webp', 'Q03_3_scheme.webp']);
  const bundle = await read(bundlePath(repairedPaper));
  assert.ok(await loadOfficialImages(official, async () => Response.json(bundle)));
  const stem = official.references[0].name;
  bundle.assets[stem] = bundle.assets['Q03_2.webp'];
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);

  const changes = [
    { marks: 2 },
    { part_label: '03.4' },
    { depends_on_question_ids: [repairedPaper + '_Q03_2'] },
    { content: { ...q.content, mark_scheme_image_url: q.content.question_image_url } },
    { context: { ...q.context, stem_image_url: undefined } },
    { provenance: { ...q.provenance, question_source_url: q.provenance.question_source_url.replace('#page=7', '#page=8') } },
  ];
  for (const changed of changes) {
    assert.equal(resolvePackQuestion({ ...q, ...changed }, questions, bank, false), null);
  }

  const held = questions.find(item => item.scheme_question_number === '11.1');
  assert.ok(held);
  assert.equal(aiMarkingCandidate({ ...held, provenance: { ...held.provenance, review_status: 'model_reviewed' } }), false);
});

test('figure repairs use the correct independent prompt or exact reduced shared crop', async () => {
  const paper2021 = 'AQA_7447_2021_NOVEMBER_02';
  const paper2022 = 'AQA_7447_2022_JUNE_01';
  const paper2024 = 'AQA_7447_2024_JUNE_01';
  for (const [paper, served, held] of [
    [paper2021, [['07_3', 1, false], ['08_2', 2, true], ['10_6', 4, true]], ['07_1', '09_3', '10_4']],
    [paper2022, [['05_2', 2, true], ['05_4', 4, false], ['07_1', 3, true], ['08_2', 1, true]], ['02_2', '07_3', '08_3']],
    [paper2024, [['03_2', 2, true], ['04_2', 2, true], ['04_3', 2, false], ['04_5', 1, true]], ['04_1', '06_1', '08_4']],
  ]) {
    const { questions } = await read(packPath(paper));
    const row = part => questions.find(q => q.question_id === `${paper}_Q${part}`);
    const bundle = await read(bundlePath(paper));
    for (const [label, marks, hasContext] of served) {
      const question = row(label);
      const official = resolvePackQuestion(question, questions, bank, false);
      assert.equal(official?.maxMarks, marks, question.question_id);
      assert.equal(official.references.length, hasContext ? 3 : 2);
      if (!hasContext) continue;

      const missing = { ...question, context: { ...question.context, stem_image_url: undefined } };
      assert.equal(resolvePackQuestion(missing, questions, bank, false), null);
      const unrelated = {
        ...question,
        context: { ...question.context, stem_image_url: row(held[0]).context.stem_image_url },
      };
      assert.equal(resolvePackQuestion(unrelated, questions, bank, false), null);
      const [stem, prompt] = official.references;
      const substitute = { assets: { ...bundle.assets, [stem.name]: bundle.assets[prompt.name] } };
      assert.equal(await loadOfficialImages(official, async () => Response.json(substitute)), null);
    }
    for (const label of held) {
      const question = row(label);
      assert.ok(question);
      assert.equal(aiMarkingCandidate(question), false, question.question_id);
    }
  }
});

test('inherited-stem fixes pin only the correct question context and keep the old archive asset', async () => {
  for (const [paper, rows] of [
    ['AQA_7447_2023_JUNE_01', [['Q05_2', 5, 12, 'CTX_bbb54591a9ad.webp'], ['Q05_3', 1, 12, 'CTX_bbb54591a9ad.webp']]],
    ['AQA_7447_2025_JUNE_02', [
      ['Q04_1', 3, 8, 'CTX_7b7091236466.webp'], ['Q04_2', 1, 8, 'CTX_7b7091236466.webp'],
      ['Q04_3', 1, 8, 'CTX_7b7091236466.webp'], ['Q10_1', 3, 29, 'CTX_fe23ea02c78d.webp'],
    ]],
  ]) {
    const { questions } = await read(packPath(paper));
    const bundle = await read(bundlePath(paper));
    for (const [suffix, marks, page, archived] of rows) {
      const q = questions.find(item => item.question_id === paper + '_' + suffix);
      assert.deepEqual(q.provenance.context_regions.map(region => region.page), [page]);
      const official = resolvePackQuestion(q, questions, bank, false);
      assert.equal(official?.maxMarks, marks);
      const [stem, prompt, scheme] = official.references.map(ref => ref.name);
      assert.notEqual(stem, archived);
      assert.equal(prompt, suffix + '.webp');
      assert.equal(scheme, suffix + '_scheme.webp');
      assert.ok(bundle.assets[archived]);
      const wrongStem = { ...q, context: { ...q.context, stem_image_url: 'assets/' + bank + '/' + paper + '/' + archived } };
      assert.equal(resolvePackQuestion(wrongStem, questions, bank, false), null);
      const substitute = { assets: { ...bundle.assets, [stem]: bundle.assets[archived] } };
      assert.equal(await loadOfficialImages(official, async () => Response.json(substitute)), null);
    }
  }
});

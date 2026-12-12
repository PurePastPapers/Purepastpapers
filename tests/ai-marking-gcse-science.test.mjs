import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-gcse-science-review.js';
import { aiMarkingCandidate, evidenceHolds } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const bankFor = paper => paper.startsWith('AQA_8462_') ? 'aqagcsechem' : 'aqatrilogy';
const packPath = paper => `/data/packs/${bankFor(paper)}/${paper}.json`;
const bundlePath = paper => `/data/${bankFor(paper)}-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));

test('AQA GCSE science admits exactly the pinned scoring units and tariffs', async () => {
  assert.ok(Object.keys(review).length > 0);
  for (const [paper, {parts}] of Object.entries(review)) {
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


test('the 2023 Trilogy calculation requiring a separately issued equations sheet stays held', async () => {
  const paper = 'AQA_8464_2023_JUNE_P1F';
  const { questions } = await read(packPath(paper));
  const q = questions.find(item => item.question_id === paper + '_Q03_9');
  assert.ok(q);
  assert.equal(aiMarkingCandidate(q), false);
  assert.equal(resolvePackQuestion(q, questions, bankFor(paper), false), null);
});

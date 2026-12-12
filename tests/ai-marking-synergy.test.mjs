import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-synergy-review.js';
import { aiMarkingCandidate, evidenceHolds } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const packPath = paper => `/data/packs/aqasynergy/${paper}.json`;
const bundlePath = paper => `/data/aqasynergy-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));
const papers = Object.keys(review);
const firstProof = paper => Object.entries(review[paper].parts)[0];

test('Synergy enables exactly the reviewed parts and serves all pinned official images', async () => {
  assert.ok(papers.length > 1);
  for (const paper of papers) {
    const pack = await read(packPath(paper));
    const bundle = await read(bundlePath(paper));
    const fetcher = async url => {
      const { origin, pathname } = new URL(url);
      assert.equal(origin, 'https://purepastpapers.com');
      assert.ok([packPath(paper), bundlePath(paper)].includes(pathname));
      return Response.json(pathname === packPath(paper) ? pack : bundle);
    };
    assert.deepEqual(pack.questions.filter(aiMarkingCandidate).map(q => q.question_id).sort(),
      Object.keys(review[paper].parts).sort());
    for (const [id, proof] of Object.entries(review[paper].parts)) {
      const resolved = await resolveOfficialQuestion(id, proof.label, fetcher);
      assert.equal(resolved?.maxMarks, proof.marks, id);
      assert.deepEqual(Object.fromEntries(resolved.references.map(({ name, sha256 }) => [name, sha256])), proof.assets);
      assert.equal((await loadOfficialImages(resolved, fetcher))?.length, Object.keys(proof.assets).length, id);
    }
  }
});

test('changed scheme scope, tariff, source, role or context leaves the part held', async () => {
  const paper = papers[0];
  const [id] = firstProof(paper);
  const { questions } = await read(packPath(paper));
  const q = questions.find(item => item.question_id === id);
  const changed = [
    { ...q, marks: q.marks + 1 },
    { ...q, qualification_code: '8464' },
    { ...q, scheme_scope: 'whole_question' },
    { ...q, scheme_question_number: '99.1' },
    { ...q, provenance: { ...q.provenance, scheme_source_sha256: 'a'.repeat(64) } },
    { ...q, content: { question_image_url: q.content.mark_scheme_image_url, mark_scheme_image_url: q.content.question_image_url } },
    { ...q, context: { ...q.context, stem_image_url: null } },
  ];
  for (const unit of changed) {
    assert.equal(aiMarkingCandidate(unit), false);
    assert.equal(resolvePackQuestion(unit, questions, 'aqasynergy', false), null);
  }
});

test('a replaced scheme image cannot be sent to the model', async () => {
  const paper = papers[0];
  const [id] = firstProof(paper);
  const { questions } = await read(packPath(paper));
  const q = questions.find(item => item.question_id === id);
  const official = resolvePackQuestion(q, questions, 'aqasynergy', false);
  const bundle = await read(bundlePath(paper));
  const scheme = official.references.find(ref => ref.role === 'Official marking scheme');
  const prompt = official.references.find(ref => ref.role.startsWith('Selected question'));
  bundle.assets[scheme.name] = bundle.assets[prompt.name];
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
});

test('known incomplete Synergy evidence and previous exact holds remain unavailable', async () => {
  const held = [
    ['AQA_8465_2025_JUNE_1F', '05.4'],
    ['AQA_8465_2025_JUNE_1F', '06.3'],
    ['AQA_8465_2025_JUNE_1F', '07.2'],
    ['AQA_8465_2025_JUNE_1H', '05.3'],
    ['AQA_8465_2025_JUNE_1H', '05.4'],
    ['AQA_8465_2025_JUNE_2F', '01.1'],
    ['AQA_8465_2025_JUNE_2H', '04.5'],
    ['AQA_8465_2025_JUNE_2H', '04.7'],
    ['AQA_8465_2025_JUNE_3F', '04.5'],
    ['AQA_8465_2025_JUNE_3F', '04.7'],
  ];
  for (const [paper, label] of held) {
    const { questions } = await read(packPath(paper));
    const q = questions.find(item => item.part_label === label);
    assert.ok(q, label);
    assert.equal(aiMarkingCandidate(q), false, q.question_id);
  }
  for (const id of ['AQA_7405_2019_JUNE_02_Q02_3', 'AQA_7405_2020_NOVEMBER_02_Q02_3',
    'AQA_7405_2023_JUNE_03_Q01_3', 'AQA_7357_2025_JUNE_01_Q09_U04',
    'AQA_7408_2018_JUNE_3BA_Q01_3', 'OCR_H645_2025_JUNE_Y436_Q01_U01']) {
    assert.ok(evidenceHolds.has(id), id);
  }
});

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
    scored += pack.questions.filter(q => Number.isSafeInteger(q.marks) && q.marks > 0).length;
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
  assert.equal(scored, 322);
  assert.equal(eligible, 77);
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

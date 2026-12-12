import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-aqa-further-maths-review.js';
import { aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const bank = 'aqaalfmath';
const vectorPaper = 'AQA_7367_2024_JUNE_02';
const vectorId = vectorPaper + '_Q08_U01';
const packPath = paper => `/data/packs/${bank}/${paper}.json`;
const bundlePath = paper => `/data/${bank}-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));

test('AQA Further Maths resolves only the reviewed 7367 items and loads exact official images for all scoped parts', async () => {
  const expected = [11, 15, 15, 13, 16, 17, 15];
  assert.deepEqual(Object.values(review).map(paper => Object.keys(paper.parts).length), expected);
  const index = await read('/data/packs/index.json');
  const entries = index.packs.filter(entry => entry.subject_id === 'AQA_ALEVEL_FMATH_7367' && entry.enabled !== false);
  assert.equal(entries.length, 29);
  let scored = 0;
  let reviewedFirstParts = 0;
  for (const entry of entries) {
    const pack = await read('/data/packs/' + entry.file);
    const paper = pack.papers[0].paper_id;
    scored += pack.questions.filter(q => Number.isSafeInteger(q.marks) && q.marks > 0).length;
    const parts = review[paper]?.parts || {};
    assert.deepEqual(pack.questions.filter(aiMarkingCandidate).map(q => q.question_id).sort(), Object.keys(parts).sort(), paper);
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
      const official = await resolveOfficialQuestion(id, part.partLabel || id, fetcher);
      if (part.partLabel) reviewedFirstParts++;
      assert.equal(official?.maxMarks, part.marks, id);
      assert.equal(official?.scope, part.partLabel ? 'part ' + part.partLabel : 'full_question', id);
      assert.ok(official.references.every(ref => !ref.name.endsWith('_full.webp')), id);
      assert.deepEqual(Object.fromEntries(official.references.map(ref => [ref.name, ref.sha256])), part.assets, id);
      assert.equal((await loadOfficialImages(official, fetcher))?.length, part.stem ? 3 : 2, id);
    }
  }
  assert.equal(scored, 681);
  assert.equal(reviewedFirstParts, 46);
});

test('changed tariff, rubric, source, or missing vector evidence holds the marking request', async () => {
  const { questions } = await read(packPath(vectorPaper));
  const q = questions.find(item => item.question_id === vectorId);
  assert.equal(q.marks, 4);
  const bundle = await read(bundlePath(vectorPaper));
  const official = resolvePackQuestion(q, questions, bank, false);
  assert.equal(official?.maxMarks, 4);
  assert.ok(await loadOfficialImages(official, async () => Response.json(bundle)));
  bundle.assets['Q08_U01.webp'] = bundle.assets['Q07_U01.webp'];
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);

  const otherUrl = 'https://cdn.sanity.io/files/p28bar15/green/wrong.pdf';
  const changes = [
    { marks: 5 },
    { scheme_part: '(a)' },
    { depends_on_question_ids: [vectorPaper + '_Q07_U01'] },
    { context: { ...q.context, booklet_image_url: q.content.question_image_url } },
    { context: { ...q.context, full_scheme_pdf_url: otherUrl }, provenance: { ...q.provenance, scheme_source_url: otherUrl } },
    { provenance: { ...q.provenance, scheme_source_sha256: 'a'.repeat(64) } },
    { content: { ...q.content, mark_scheme_image_url: q.content.question_image_url } },
  ];
  for (const changed of changes) {
    assert.equal(resolvePackQuestion({ ...q, ...changed }, questions, bank, false), null);
  }
  const fetcher = async () => Response.json({ questions });
  assert.equal(await resolveOfficialQuestion(vectorId, '(a)', fetcher), null);
  const booklet = questions.find(item => item.question_id === vectorPaper + '_Q18_U01');
  assert.ok(booklet);
  assert.equal(aiMarkingCandidate({ ...booklet, provenance: { ...booklet.provenance, review_status: 'model_reviewed' } }), false);
});

test('the first scored part uses its unscored stem and leaves follow-through and sketches gated', async () => {
  const paper = 'AQA_7367_2025_JUNE_01';
  const { questions } = await read(packPath(paper));
  const first = questions.find(q => q.question_id === paper + '_Q10_U01');
  const next = questions.find(q => q.question_id === paper + '_Q10_U02');
  assert.ok(first.context.full_question_image_url);
  assert.ok(next);
  const official = resolvePackQuestion(first, questions, bank, false);
  assert.equal(official.maxMarks, 1);
  assert.equal(official.partId, '(a)(i)');
  assert.deepEqual(official.references.map(ref => ref.name), [
    'Q10_U01_context.webp', 'Q10_U01.webp', 'Q10_U01_scheme.webp',
  ]);
  const missingStem = { ...first, context: { ...first.context, stem_image_url: undefined } };
  const unscoredSibling = { ...first, context: { ...first.context,
    stem_image_url: next.content.question_image_url } };
  const changedLabel = { ...first, part_label: '(a)(ii)', scheme_part: '(a)(ii)' };
  for (const changed of [missingStem, unscoredSibling, changedLabel]) {
    assert.equal(resolvePackQuestion(changed, questions, bank, false), null);
  }
  assert.equal(resolvePackQuestion(next, questions, bank, false), null);
  const graphPaper = 'AQA_7367_2025_JUNE_02';
  const graphPack = await read(packPath(graphPaper));
  const sketch = graphPack.questions.find(q => q.question_id === graphPaper + '_Q08_U01');
  assert.ok(sketch);
  assert.equal(resolvePackQuestion(sketch, graphPack.questions, bank, false), null);
});

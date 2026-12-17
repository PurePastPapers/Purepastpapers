import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import review from '../js/data/ai-marking-aqa-level2-further-maths-review.js';
import { sourceAuditSnapshotRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';

const bank = 'aqagcsefmath';
const subject = 'AQA_GCSE_FMATH_8365';
const cuboid = 'AQA_8365_2023_JUNE_02_Q09_P11';
const matricesA = 'AQA_8365_2023_JUNE_01_Q03_P04';
const matricesB = 'AQA_8365_2023_JUNE_01_Q03_P05';
const expansion = 'AQA_8365_2024_JUNE_02_Q13_P16';
const packPath = paper => `/data/packs/${bank}/${paper}.json`;
const bundlePath = paper => `/data/${bank}-assets/${paper}.json`;
const read = async path => JSON.parse(await readFile(new URL('..' + path, import.meta.url), 'utf8'));

test('AQA 8365 admits exactly the source-replayed parts with matching caps, sources and crop bytes', async () => {
  assert.deepEqual(Object.values(review).map(paper => Object.keys(paper.parts).length), [9, 14, 13, 7, 16, 11, 14, 11]);
  const { packs } = await read('/data/packs/index.json');
  const scope = packs.filter(entry => entry.subject_id === subject && entry.enabled !== false);
  assert.equal(scope.length, 12);
  let scored = 0;
  for (const entry of scope) {
    const pack = await read('/data/packs/' + entry.file);
    const paper = pack.papers[0].paper_id;
    const reviewed = review[paper];
    const parts = reviewed?.parts || {};
    scored += pack.questions.filter(q => !q.historical_only && Number.isSafeInteger(q.marks) && q.marks > 0).length;
    assert.deepEqual(pack.questions.filter(aiMarkingCandidate).map(q => q.question_id), Object.keys(parts), paper);
    if (!reviewed) continue;
    const bundle = await read(bundlePath(paper));
    const fetcher = async url => {
      const { origin, pathname } = new URL(url);
      assert.equal(origin, 'https://purepastpapers.com');
      if (pathname === packPath(paper)) return Response.json(pack);
      assert.equal(pathname, bundlePath(paper));
      return Response.json(bundle);
    };
    for (const [id, part] of Object.entries(parts)) {
      const item = await resolveOfficialQuestion(id, part.label, fetcher);
      assert.equal(item?.maxMarks, part.marks, id);
      assert.equal(item?.partId, part.label, id);
      assert.equal(item?.revision, reviewed.questionSource + ':' + reviewed.schemeSource, id);
      assert.deepEqual(Object.fromEntries(item.references.map(ref => [ref.name, ref.sha256])), part.assets, id);
      assert.equal((await loadOfficialImages(item, fetcher))?.length, 2, id);
    }
  }
  assert.equal(scored, 322);
});

test('assumed inserts, scope changes, incorrect bytes and unresolved graphics fail closed', async () => {
  const paper = 'AQA_8365_2024_JUNE_02';
  const { questions } = await read(packPath(paper));
  const q = questions.find(item => item.part_label === '3');
  const official = resolvePackQuestion(q, questions, bank, false);
  const bundle = await read(bundlePath(paper));
  const scheme = official.references[1].name;
  assert.equal(official.maxMarks, 3);
  bundle.assets[scheme] = { ...bundle.assets[scheme], base64: bundle.assets[official.references[0].name].base64 };
  assert.equal(await loadOfficialImages(official, async () => Response.json(bundle)), null);
  const changes = [
    { marks: 4 },
    { part_label: '3(a)' },
    { scheme_part: '3(b)' },
    { scheme_scope: 'full_question' },
    { depends_on_question_ids: [paper + '_Q02_P02'] },
    { provenance: { ...q.provenance, mark_scheme_sha256: '0'.repeat(64) } },
    { context: {} },
    { context: { official_resources: [null] } },
    { context: { official_resources: [{ label: 'Insert', url: 'https://example.test/insert.pdf' }] } },
    { context: { ...q.context, stem_image_url: q.content.question_image_url } },
    { content: { ...q.content, mark_scheme_image_url: q.content.question_image_url } },
  ];
  for (const change of changes) assert.equal(resolvePackQuestion({ ...q, ...change }, questions, bank, false), null);
  assert.equal(await resolveOfficialQuestion(q.question_id, '2', async () => Response.json({ questions })), null);
  for (const id of [expansion, paper + '_Q01_P01', paper + '_Q12_P15']) {
    const held = questions.find(item => item.question_id === id);
    assert.ok(held, id);
    assert.equal(resolvePackQuestion(held, questions, bank, false), null, id);
  }
});

test('exact prompt and rubric repairs preserve saved assessments and caps', async () => {
  // The matrices were originally saved before the next table's headings
  // were removed. Recreate their old scheme pins as well as their prompts.
  const oldSchemes = new Map([
    [matricesA, {
      regions: [{ page: 7, bbox: [0.0252, 0.12657, 0.9748, 0.29117] }],
      hash: '472e0a52bd7d1e42de9189b993bf54263ca8bc7deb7558aa78189f77a64684b5',
    }],
    [matricesB, {
      regions: [
        { page: 7, bbox: [0.0252, 0.28901, 0.9748, 0.64815] },
        { page: 8, bbox: [0.0252, 0.10144, 0.9748, 0.12874] },
      ],
      hash: 'aebe1af5308f49db8bcf539629746c8cc5aaf6057b032674fa2947d393a84d9b',
    }],
  ]);
  const repairs = [
    [cuboid, 2, 'mark_scheme_image_url', '_complete_scheme.webp', '_scheme.webp', 'scheme_regions', [
      {page: 16, bbox: [0.0252, 0.10134, 0.9748, 0.68005]},
      {page: 17, bbox: [0.0252, 0.10617, 0.9748, 0.13347]},
    ]],
    [expansion, 3, 'mark_scheme_image_url', '_reviewed_scheme.webp', '_scheme.webp', 'scheme_regions', [
      {page: 18, bbox: [0.0252, 0.09792, 0.9748, 0.86918]},
      {page: 19, bbox: [0.0252, 0.1007, 0.9748, 0.12806]},
    ]],
    [matricesA, 1, 'question_image_url', '_complete_options.webp', '.webp', 'question_regions', [
      {page: 3, bbox: [0.0252, 0.35705, 0.9748, 0.39945]},
    ]],
    [matricesB, 2, 'question_image_url', '_isolated.webp', '.webp', 'question_regions', [
      {page: 3, bbox: [0.0252, 0.42092, 0.9748, 0.6657]},
    ]],
  ];
  for (const [qid, maxMarks, imageKey, suffix, legacySuffix, regionKey, previousRegions] of repairs) {
    const paper = qid.slice(0, qid.lastIndexOf('_Q'));
    const pack = await read(packPath(paper));
    const { assets } = await read(bundlePath(paper));
    const current = pack.questions.find(item => item.question_id === qid);
    const oldPath = current.content[imageKey].replace(suffix, legacySuffix);
    assert.notEqual(oldPath, current.content[imageKey]);
    const prior = { ...current,
      content: { ...current.content, [imageKey]: oldPath },
      provenance: { ...current.provenance, [regionKey]: previousRegions },
    };
    const oldScheme = oldSchemes.get(qid);
    if (oldScheme) prior.provenance.scheme_regions = oldScheme.regions;
    assert.equal(aiMarkingCandidate(prior), false, qid);
    assert.equal(aiMarkingCandidate(current), qid !== expansion, qid);
    const bundle = q => ({
      subject: { subject_id: subject },
      papersById: new Map(pack.papers.map(item => [item.paper_id, item])),
      questionsById: new Map([[qid, q]]),
    });
    const previous = bundle(prior);
    const snapshot = createTestSnapshot({ bundle: previous, ids: [qid], title: 'Synthetic archive' });
    const checksums = async paths => new Map(paths.map(path => [path, assets[path.split('/').at(-1)].sha256]));
    const saved = await pinTestCrops(snapshot, resolveTestSnapshot(snapshot, previous), {
      checksums: async paths => {
        const values = await checksums(paths);
        const path = prior.content.mark_scheme_image_url;
        if (oldScheme && values.has(path)) values.set(path, oldScheme.hash);
        return values;
      },
    });
    const resolved = resolveTestSnapshot(saved, bundle(current), { sourceRevisions: sourceAuditSnapshotRevisions });
    const checked = (await verifyTestCrops(saved, resolved, { checksums })).get(qid);
    assert.ok(checked, qid);
    assert.equal(checked.promptRevised, false, qid);
    assert.equal(checked.schemeRevised, false, qid);
    assert.equal(scoreTestSnapshot(saved, { mode: 'parts', marks: { [qid]: maxMarks } }, resolved).awarded, maxMarks);
    assert.throws(() => scoreTestSnapshot(saved, { mode: 'parts', marks: { [qid]: maxMarks + 1 } }, resolved), /Invalid mark/);
  }
});

test('the 2022 expansion rotates its exact prompt pin and keeps the same official three-mark rubric', async () => {
  const paper = 'AQA_8365_2022_JUNE_02';
  const id = paper + '_Q19_P22';
  const pack = await read(packPath(paper));
  const q = pack.questions.find(item => item.question_id === id);
  const old = { ...q, content: { ...q.content,
    question_image_url: 'assets/aqagcsefmath/' + paper + '/Q19_P22.webp',
  } };
  const resolved = resolvePackQuestion(q, pack.questions, bank, false);
  assert.equal(resolved.maxMarks, 3);
  assert.deepEqual(resolved.references.map(ref => ref.name), ['Q19_P22_isolated_prompt.webp', 'Q19_P22_scheme.webp']);
  assert.equal(resolvePackQuestion(old, pack.questions, bank, false), null);
  const bundle = await read(bundlePath(paper));
  assert.ok(bundle.assets['Q19_P22.webp']);
  assert.notEqual(bundle.assets['Q19_P22.webp'].sha256, bundle.assets['Q19_P22_isolated_prompt.webp'].sha256);
  bundle.assets['Q19_P22_isolated_prompt.webp'] = bundle.assets['Q19_P22.webp'];
  assert.equal(await loadOfficialImages(resolved, async () => Response.json(bundle)), null);
});

test('complete factor-theorem schemes retain their separate scores and earlier-work hold', async () => {
  const paper = 'AQA_8365_2022_JUNE_02';
  const { questions } = await read(packPath(paper));
  const a = questions.find(q => q.question_id === paper + '_Q20_P23');
  const b = questions.find(q => q.question_id === paper + '_Q20_P24');
  assert.deepEqual(a.provenance.scheme_regions.map(region => region.page), [36, 37]);
  assert.deepEqual(b.provenance.scheme_regions.map(region => region.page), [38, 39, 40, 41, 42]);
  assert.equal(resolvePackQuestion(a, questions, bank, false).maxMarks, 2);
  assert.equal(b.marks, 4);
  assert.equal(b.context.intros.length, 1);
  assert.equal(resolvePackQuestion(b, questions, bank, false), null);
});

test('exact scheme repairs preserve earlier-work and specimen eligibility decisions', async () => {
  for (const [paper, suffix, max, pages] of [
    ['AQA_8365_2025_JUNE_01', 'Q04_P07', 2, [10]],
    ['AQA_8365_2025_JUNE_01', 'Q18_P22', 4, [24]],
    ['AQA_8365_SAMPLE_02', 'Q12_P18', 3, [9]],
    ['AQA_8365_SAMPLE_02', 'Q13_P19', 2, [9]],
  ]) {
    const { questions } = await read(packPath(paper));
    const q = questions.find(item => item.question_id === paper + '_' + suffix);
    assert.equal(q.marks, max);
    assert.deepEqual(q.provenance.scheme_regions.map(region => region.page), pages);
    assert.ok(q.content.mark_scheme_image_url.endsWith(suffix + '_official_scheme.webp'));
    assert.equal(resolvePackQuestion(q, questions, bank, false), null);
    assert.equal(aiMarkingCandidate(q), false);
  }
});

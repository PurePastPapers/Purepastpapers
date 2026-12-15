import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportScopeReviewedFor, sectionsFor } from '../js/engine/examiner-report.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';
import { sourceAuditSnapshotRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const read = file => JSON.parse(readFileSync(new URL('../data/' + file, import.meta.url)));
// These rows are available in saved tests but were never eligible for provider marking.
const selfMarkCaps = new Map([
  ['EDX_9BN0_2018_JUNE_03_Q07_U10', 2],
  ['EDX_9BN0_2018_JUNE_03_Q07_U11', 3],
  ['EDX_9BN0_2018_JUNE_03_Q07_U12', 1],
]);

function fixture(slug, paper, suffix) {
  const id = paper + '_' + suffix;
  const pack = read('packs/' + slug + '/' + paper + '.json');
  const { assets } = read(slug + '-assets/' + paper + '.json');
  const questionsById = new Map(pack.questions.map(q => [q.question_id, q]));
  const question = questionsById.get(id);
  const bundle = {
    subject: { subject_id: question.subject_id }, questionsById,
    papersById: new Map(pack.papers.map(p => [p.paper_id, p])),
  };
  const official = resolvePackQuestion(question, pack.questions, slug, slug === 'history');
  const verifyAsset = name => {
    assert.ok(assets[name], name);
    assert.equal(createHash('sha256').update(Buffer.from(assets[name].base64, 'base64')).digest('hex'), assets[name].sha256);
  };
  if (selfMarkCaps.has(id)) {
    assert.equal(official, null);
    assert.equal(question.marks, selfMarkCaps.get(id));
    assert.equal(question.include_in_custom_pool, true);
    const root = 'assets/' + slug + '/' + paper + '/';
    for (const path of [question.content.question_image_url, question.content.mark_scheme_image_url,
      question.context.stem_image_url, question.context.full_question_image_url, question.context.full_scheme_image_url]) {
      assert.ok(path.startsWith(root), path);
      verifyAsset(path.slice(root.length));
    }
  } else {
    assert.equal(official.maxMarks, question.marks);
    for (const { name, bundleUrl } of official.references) {
      assert.equal(new URL(bundleUrl).pathname, '/data/' + slug + '-assets/' + paper + '.json');
      verifyAsset(name);
    }
  }
  return { id, bundle, question, assets, official };
}

test('9BN0/02 June 2017 distinguishes the Q3 printed total discrepancy from the five original awards', () => {
  const paper = 'EDX_9BN0_2017_JUNE_02';
  const pack = read('packs/biology/' + paper + '.json');
  const group = pack.questions.filter(q => q.question_number === '3');
  assert.deepEqual(group.map(q => q.marks), [3, 1, 1, 1, 3]);
  assert.deepEqual(group.map(q => q.part_label), ['(a)', '(b)(i)', '(b)(ii)', '(b)(iii)', '(b)(iv)']);
  for (const question of group) {
    assert.equal(question.provenance.scheme_source_sha256, 'cbb70bb565f155e0bf9aff9077c5b10c0bc0393dfd2ad7c4a3b59af64887ebfe');
    assert.match(question.scheme_source_note, /8 marks for Question 3.*page 10.*total 9 marks/);
    assert.equal(question.scheme_scope, 'part');
    const { official } = fixture('biology', paper, question.question_id.slice(paper.length + 1));
    assert.equal(official.maxMarks, question.marks);
  }
  assert.ok(pack.questions.filter(q => q.question_number !== '3').every(q => !q.scheme_source_note));
});

test('AS Biology 6(a) includes the four column headings on scheme page 16', () => {
  const { question, assets } = fixture('biology', 'EDX_8BN0_2019_JUNE_02', 'Q06_U01');
  assert.deepEqual(question.provenance.part_scheme_regions, [{ page: 16, bbox: [0.017821, 0.095, 0.982179, 0.441757] }]);
  assert.equal(assets['Q06_U01_scheme.webp'].sha256, '6231f1aae2b95d09c647225e23f67ede99bb3d701ecf798ac241dadc33df11ae');
});

test('AS Biology 6(c) has the page 16 treatment table and graphs without adding a scored prerequisite', () => {
  const paper = 'EDX_8BN0_2019_JUNE_02';
  const { question, bundle, assets, official } = fixture('biology', paper, 'Q06_U03');
  assert.equal(question.marks, 6);
  assert.equal(question.depends_on_question_ids?.length || 0, 0);
  assert.deepEqual(question.provenance.context_regions.map(r => r.page), [15, 16]);
  assert.deepEqual(question.provenance.context_regions[1], bundle.questionsById.get(paper + '_Q06_U02').provenance.source_regions[0]);
  const name = 'Q06_U03_required_study.webp';
  assert.equal(question.context.figures[0].image_url, 'assets/biology/' + paper + '/' + name);
  assert.equal(assets[name].sha256, '968b61a5097c90223d89f235405fa988e44327ed5aff3250ffe258c2ea7ce765');
  assert.deepEqual(official.references.slice(-3).map(r => r.name), [name, 'Q06_U03.webp', 'Q06_U03_scheme.webp']);
  assert.match(official.references.at(-3).role, /unscored/);
});

test('October 2020 9MA0 11(a) retains the diagram for the alternative OAX method', () => {
  const { question, assets, official } = fixture('maths', 'EDX_9MA0_2020_OCTOBER_01', 'Q11_U01');
  assert.equal(question.marks, 4);
  const last = question.provenance.part_scheme_regions.at(-1);
  assert.deepEqual(last, { page: 18, bbox: [0, 0.578, 1, 0.915579] });
  assert.equal(official.references.at(-1).name, 'Q11_U01_scheme.webp');
  assert.equal(assets['Q11_U01_scheme.webp'].sha256, '29a523fdbe28f080deef1aea35c5c53fdf8d590d27b51f71864b4a838fa46d88');
});

test('8BN0/02 June 2019 keeps the Q8(a) and Q8(b)(i) awards in their own page 22 tables', () => {
  const paper = 'EDX_8BN0_2019_JUNE_02';
  const a = fixture('biology', paper, 'Q08_U01');
  const b = fixture('biology', paper, 'Q08_U02');
  assert.deepEqual(a.question.provenance.source_regions, [{ page: 22, bbox: [0.065485, 0.138332, 0.934483, 0.207] }]);
  assert.equal(a.assets['Q08_U01.webp'].sha256, 'f69b5bcac09987ae4d9ca04389cd00c320689945fdc154d74077ab299f8eb978');
  assert.deepEqual(a.question.provenance.part_scheme_regions, [{ page: 22, bbox: [0.017821, 0.117, 0.982179, 0.458081] }]);
  assert.deepEqual(b.question.provenance.part_scheme_regions, [{ page: 22, bbox: [0.017821, 0.463, 0.982179, 0.783] }]);
  assert.equal(a.assets['Q08_U01_scheme.webp'].sha256, '87e7b83392fd5d9f95e63f3565261a0bc418f8086ed3155f500a07c63dba5d62');
  assert.equal(b.assets['Q08_U02_scheme.webp'].sha256, '3d98e2a80604ce23796be05c17e2a734ef723f455a87c7c0ea2483f628ade0e7');
});


test('4MA1/2H June 2019 keeps the (a) denominator and A1 with the 6(b) follow-through', () => {
  const paper = 'EDX_4MA1_2019_JUNE_2H';
  const a = fixture('edxigmaths', paper, 'Q06_U01');
  const b = fixture('edxigmaths', paper, 'Q06_U02');
  assert.deepEqual(a.question.provenance.part_scheme_regions, [{ page: 10, bbox: [0.023762, 0.142667, 0.976238, 0.248404] }]);
  assert.deepEqual(b.question.provenance.part_scheme_regions, [{ page: 10, bbox: [0.023762, 0.247716, 0.976238, 0.3851] }]);
  assert.equal(a.assets['Q06_U01_scheme.webp'].sha256, '0a851c526d4906179c984c4bc700501c7602a8b326f97a708f95752051bfd6a1');
  assert.equal(b.assets['Q06_U02_scheme.webp'].sha256, '356cdb0a4d594087d14917cfcde39a28bebfcd71e10ae8f6fad4ad55925acd12');
});

const historyContinuations = [
  ['EDX_9HI0_2018_JUNE_1H', [8, 9]],
  ['EDX_9HI0_2019_JUNE_1H', [10, 11]],
  ['EDX_9HI0_2020_OCTOBER_1H', [12, 13]],
  ['EDX_9HI0_2021_OCTOBER_1H', [12, 13]],
  ['EDX_9HI0_2022_JUNE_1H', [14, 15]],
  ['EDX_9HI0_2023_JUNE_1H', [11, 12]],
  ['EDX_9HI0_2024_JUNE_1H', [10, 11]],
  ['EDX_9HI0_2025_JUNE_1H', [10, 11]],
];

test('9HI0/1H Section C keeps level descriptors and both pages of the final indicative table', () => {
  for (const [paper, pages] of historyContinuations) {
    const { question, official } = fixture('history', paper, 'Q05_U01');
    const { scheme_regions: all, scheme_levels_regions: levels, scheme_indicative_regions: indicative } = question.provenance;
    assert.ok(levels.length);
    assert.deepEqual(indicative.map(r => r.page), pages, paper);
    assert.deepEqual(all, [...levels, ...indicative], paper);
    assert.equal(official.references.at(-1).name, 'Q05_scheme.webp');
  }
});

test('9MA0/31 June 2024 shows the page 6 scatter diagram before the improved model in 2(d)', () => {
  const { question, assets } = fixture('maths', 'EDX_9MA0_2024_JUNE_31', 'Q02_U04');
  assert.equal(question.part_label, '(d)');
  const regions = question.provenance.context_regions;
  assert.deepEqual(regions.map(r => r.page), [6, 6, 6]);
  assert.deepEqual(regions[1].bbox, [0.068, 0.364, 0.868, 0.73]);
  assert.ok(regions[0].bbox[3] < regions[1].bbox[1] && regions[1].bbox[3] < regions[2].bbox[1]);
  assert.equal(assets['Q02_U04_context.webp'].sha256, 'e8f632d1890492f03dc7074666c7ca9bb55c8d3da3eb9f77da53a529bcd6b629');
});

test('9MA0/31 June 2024 keeps the row and marking note for 6(f) without the 11-mark total and footer page', () => {
  const { question, assets } = fixture('maths', 'EDX_9MA0_2024_JUNE_31', 'Q06_U03');
  assert.equal(question.part_label, '(f)');
  assert.deepEqual(question.provenance.part_scheme_regions, [
    { page: 11, bbox: [0.041986, 0.45825, 0.958014, 0.5057] },
    { page: 11, bbox: [0.041986, 0.919076, 0.958014, 0.947591] },
  ]);
  assert.equal(assets['Q06_U03_scheme.webp'].sha256, '6af77251791ec7a6ae747403ccabbc12d6d99f79996aadb5252583798dd1307b');
});

const footerOnly = [
  ['EDX_8MA0_2018_JUNE_02', 'Q09_U02', 1, 21],
  ['EDX_8MA0_2019_JUNE_01', 'Q16_U02', 4, 33],
  ['EDX_8MA0_2020_OCTOBER_22', 'Q03_U02', 5, 11],
  ['EDX_8MA0_2023_JUNE_21', 'Q05_U02', 3, 11],
  ['EDX_8MA0_2023_JUNE_22', 'Q04_U03', 1, 10],
  ['EDX_8MA0_2024_JUNE_21', 'Q05_U02', 7, 11],
  ['EDX_8MA0_2025_JUNE_01', 'Q15_U02', 2, 41],
  ['EDX_9MA0_2019_JUNE_01', 'Q14_U02', 3, 32],
  ['EDX_9MA0_2023_JUNE_31', 'Q06_U07', 1, 14],
  ['EDX_9MA0_2023_JUNE_32', 'Q06_U04', 1, 19],
  ['EDX_9MA0_2025_JUNE_02_MODIFIED', 'Q16_U02', 6, 28],
];
for (const [paper, part, marks, page] of footerOnly) {
  test(paper + ' ' + part + ' part scheme excludes the publisher-only final page', () => {
    const { question, official } = fixture('maths', paper, part);
    const regions = question.provenance.part_scheme_regions;
    assert.ok(regions.length && regions.every(r => r.page < page));
    assert.equal(question.scheme_scope, 'part');
    assert.equal(official.maxMarks, marks);
    assert.equal(official.references.at(-1).name, part + '_scheme.webp');
    assert.match(question.context.full_scheme_image_url, /_scheme\.webp$/);
  });
}

// The continuation and stray-header repairs overlap on six saved essays.
const historyBorders = [
  ['EDX_9HI0_2017_JUNE_1H', [2, 4]],
  ['EDX_9HI0_2017_JUNE_2H', [2, 5, 6]],
  ['EDX_9HI0_2017_JUNE_33', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2018_JUNE_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2018_JUNE_2H', [2, 5, 6]],
  ['EDX_9HI0_2018_JUNE_33', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2019_JUNE_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2019_JUNE_2H', [2, 5, 6]],
  ['EDX_9HI0_2019_JUNE_33', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2021_OCTOBER_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2021_OCTOBER_2H', [2, 5, 6]],
  ['EDX_9HI0_2023_JUNE_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2023_JUNE_2H', [2, 5, 6]],
  ['EDX_9HI0_2024_JUNE_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2024_JUNE_2H', [2, 6]],
  ['EDX_9HI0_2025_JUNE_1H', [1, 2, 3, 4, 5]],
  ['EDX_9HI0_2025_JUNE_2H', [2, 6]],
];
const historyPins = historyBorders.flatMap(([paper, numbers]) => numbers.map(number =>
  ['history', paper, 'Q' + String(number).padStart(2, '0') + '_U01', 20,
    number === 5 && historyContinuations.some(([id]) => id === paper) ? 2 : 1]));
assert.equal(historyPins.length, 66);

for (const [bank, paper, part, maxMarks, versions] of [
  ['maths', 'EDX_9MA0_2024_JUNE_31', 'Q02_U04', 1, 1],
  ['maths', 'EDX_9MA0_2024_JUNE_31', 'Q06_U03', 1, 1],
  ...footerOnly.map(([paper, part, marks]) => ['maths', paper, part, marks, 1]),
  ['maths', 'EDX_9MA0_2024_JUNE_32', 'Q01_U01', 3, 1],
  ['maths', 'EDX_9MA0_2024_JUNE_32', 'Q05_U02', 1, 1],
  ['maths', 'EDX_9MA0_2024_JUNE_32', 'Q05_U03', 1, 1],
  ['biology', 'EDX_9BN0_2022_JUNE_03', 'Q06_U03', 2, 2],
  ['biology', 'EDX_9BN0_2022_JUNE_03', 'Q07_U01', 9, 1],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q01_U01', 3, 2],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q05_U01', 3, 2],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q07_U01', 2, 1],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q07_U10', 2, 1],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q07_U11', 3, 1],
  ['biology', 'EDX_9BN0_2018_JUNE_03', 'Q07_U12', 1, 1],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q02_P02', 6, 1],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q05_P01', 4, 2],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q05_P04', 9, 2],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q05_P05', 20, 2],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q06_P01', 4, 2],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q06_P02', 6, 2],
  ['geography', 'AQA_7037_2021_NOVEMBER_01', 'Q06_P05', 20, 2],
  ...historyPins,
  ...historyContinuations.filter(([paper]) => !historyPins.some(([, id, part]) => id === paper && part === 'Q05_U01'))
    .map(([paper]) => ['history', paper, 'Q05_U01', 20, 1]),
  ...[['Q03_P02', 6], ['Q03_P03', 9], ['Q05_P02', 6], ['Q05_P05', 20]].map(([part, marks]) =>
    ['geography', 'AQA_7037_2023_JUNE_02', part, marks, 1]),
  ['biology', 'EDX_8BN0_2019_JUNE_02', 'Q06_U01', 3, 3],
  ['biology', 'EDX_8BN0_2019_JUNE_02', 'Q06_U03', 6, 3],
  ['biology', 'EDX_8BN0_2019_JUNE_02', 'Q08_U01', 3, 2],
  ['biology', 'EDX_8BN0_2019_JUNE_02', 'Q08_U02', 2, 2],
  ['edxigmaths', 'EDX_4MA1_2019_JUNE_2H', 'Q06_U01', 2, 1],
  ['edxigmaths', 'EDX_4MA1_2019_JUNE_2H', 'Q06_U02', 2, 1],
  ['maths', 'EDX_9MA0_2020_OCTOBER_01', 'Q11_U01', 4, 2],
]) {
  test(paper + ' ' + part + ' preserves previously pinned questions, schemes and mark caps', async () => {
    const { id, bundle, assets } = fixture(bank, paper, part);
    const checksums = async paths => new Map(paths.map(path => [path, assets[path.split('/').at(-1)].sha256]));
    const snapshot = createTestSnapshot({ bundle, ids: [id], title: 'Saved practice' });
    const pinned = await pinTestCrops(snapshot, resolveTestSnapshot(snapshot, bundle), { checksums });
    const revisions = sourceAuditSnapshotRevisions[id];
    assert.equal(revisions.length, versions);
    for (const revision of revisions) {
      const saved = structuredClone(pinned);
      const item = saved.groups[0].parts[0];
      assert.equal(item.fingerprint, revision.after);
      item.fingerprint = revision.before;
      if (revision.compatibleCrops) item.promptCrops = revision.compatibleCrops[0];
      if (revision.compatibleSchemeCrops) item.schemeCrops = revision.compatibleSchemeCrops[0];
      const resolve = () => resolveTestSnapshot(saved, bundle, { sourceRevisions: sourceAuditSnapshotRevisions });
      const verified = await verifyTestCrops(saved, resolve(), { checksums });
      assert.equal(verified.get(id).promptRevised, false);
      assert.equal(verified.get(id).schemeRevised, false);
      const score = marks => scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: marks } }, verified);
      assert.equal(score(maxMarks).awarded, maxMarks);
      assert.throws(() => score(maxMarks + 1), /Invalid mark/);
      item.fingerprint = '0'.repeat(64);
      assert.equal(resolve().has(id), false);
    }
  });
}

test('8BN0/02 June 2019 maps all 26 printed comments and leaves eight parts without individual feedback', () => {
  const paper = 'EDX_8BN0_2019_JUNE_02';
  const report = read('reports/biology/' + paper + '.json');
  const pack = read('packs/biology/' + paper + '.json');
  assert.equal(report.source_sha256, 'e6e8c046176243fda974a66dc3b58112627824ab5061bfc6ca703ce71c4ff972');
  assert.equal(report.sections.length, 26);
  assert.equal(pack.questions.length, 34);
  const omitted = new Set(['1(a)(i)', '1(a)(ii)', '1(c)', '2(a)', '2(b)(i)', '2(c)(i)', '3(b)(i)', '4(a)']);
  const seen = new Set();
  for (const q of pack.questions) {
    const label = q.question_number + q.part_label;
    const { scope, matches } = sectionsFor(q, report);
    if (omitted.has(label)) {
      assert.equal(scope, 'none', label);
      assert.equal(matches.length, 0);
      assert.ok(reportScopeReviewedFor(q, report));
      continue;
    }
    assert.equal(scope, 'part', label);
    assert.equal(matches.length, 1, label);
    const { relation, section } = matches[0];
    assert.equal(relation, 'own');
    assert.equal(section.heading, label === '8(b)(i)' ? '8b(i)' : label);
    assert.deepEqual(section.figures, []);
    assert.ok(section.paras[0].t.length);
    if (label === '6(c)') assert.deepEqual(section.pages, [4, 5]);
    seen.add(section.id);
  }
  assert.equal(seen.size, 26);
});

test('9BN0/03 October 2020 preserves each exact part and the correct example response pages', () => {
  const paper = 'EDX_9BN0_2020_OCTOBER_03';
  const report = read('reports/biology/' + paper + '.json');
  const pack = read('packs/biology/' + paper + '.json');
  assert.equal(report.source_sha256, '7843853eaeef6feb59c56d58cc33ba7fe645f2d77fbff5c134a440a10739b03f');
  assert.equal(pack.questions.length, 37);
  assert.equal(report.sections.length, 45);
  let images = 0;
  for (const q of pack.questions) {
    const label = q.question_number + q.part_label;
    const { scope, matches } = sectionsFor(q, report);
    assert.equal(scope, 'part', label);
    const own = matches.filter(m => m.relation === 'own').map(m => m.section);
    assert.deepEqual(own.map(s => s.heading), [label]);
    const shared = matches.filter(m => m.relation !== 'own');
    assert.ok(shared.some(m => m.section.heading === 'Question ' + q.question_number));
    assert.ok(shared.every(m => m.section.figures.length === 0));
    const section = own[0];
    images += section.figures.reduce((n, f) => n + f.count, 0);
    if (label === '6(a)') assert.deepEqual(section.pages, [19, 20]);
    if (label === '6(b)') assert.deepEqual(section.figures.map(f => f.page), [20, 21, 22]);
    if (label === '7(d)') assert.deepEqual(section.figures, [{ page: 25, count: 1 }]);
    if (label === '2(b)') assert.equal(section.paras[0].img[0].src, 'biology/img/' + paper + '_s2_1.webp');
  }
  assert.equal(images, 40);
});

test('Biology report alt text keeps allele labels, subscripts and powers with the right words', () => {
  const excerpt = (paper, label) => read('reports/biology/' + paper + '.json').sections
    .find(s => s.heading === label).paras.filter(p => p.img).map(p => p.t).join(' ');
  const paper = 'EDX_9BN0_2020_OCTOBER_03';
  assert.match(excerpt(paper, '2(b)'), /C\^Y was recessive to C\^B or \/ and C\^P\..*C\^B was dominant to C\^P\..*C\^B and C\^P\./);
  assert.match(excerpt(paper, '3(a)(ii)'), /NADPH₂ was accepted for reduced NADP.*ATP and NADH₂ used/);
  assert.match(excerpt(paper, '5(a)(ii)'), /p² \(5 x 10⁻³\).*p² e.g. p² = 0.005/);
  assert.match(excerpt('EDX_8BN0_2019_JUNE_02', '7(b)(ii)'), /25°C/);
});

test('9MA0/32 June 2024 distinguishes weight, equilibrium and friction in the grouped 3-mark question', () => {
  const paper = 'EDX_9MA0_2024_JUNE_32';
  const { question } = fixture('maths', paper, 'Q01_U01');
  const reviewed = read('imports/maths/reviews/' + paper + '.json').questions[0].units[0];
  assert.deepEqual(question.primary_spec_points, ['8.3', '8.4', '8.6'].map(n => 'EDX_MATH_MECH_FORCES_' + n));
  assert.deepEqual(question.primary_spec_points, reviewed.primary_spec_points);
  const links = read('imports/maths/textbook-question-links.json').questions[question.question_id];
  assert.deepEqual(links.requirements['EDX_MATH_MECH_FORCES_8.3'].ids, ['TB_MATH_A1_10.3']);
});

test('9MA0/32 June 2024 p.12 gives the H and K definitions before (d) and the refined model before (e)', () => {
  for (const [part, tops, digest] of [
    ['Q05_U02', [.088, .627, .712], '4cdd003d5607dc2f4635250ff045fe36dfae0c71e8721f410a37ef4388b091e6'],
    ['Q05_U03', [.088, .712], '6bec4612940162703fb60fac8669d044816a86225c825dd0de698312dd2ac53c'],
  ]) {
    const { question, assets } = fixture('maths', 'EDX_9MA0_2024_JUNE_32', part);
    assert.equal(question.marks, 1);
    assert.equal(question.depends_on_question_ids?.length || 0, 0);
    const regions = question.provenance.context_regions;
    assert.ok(regions.every(r => r.page === 12));
    assert.deepEqual(regions.map(r => r.bbox[1]), tops);
    assert.equal(assets[question.context.stem_image_url.split('/').at(-1)].sha256, digest);
  }
});

test('9BN0/03 June 2022 Q7 stops after the complete level grid, before Q8 begins', () => {
  const { question, assets } = fixture('biology', 'EDX_9BN0_2022_JUNE_03', 'Q07_U01');
  assert.equal(question.marks, 9);
  assert.deepEqual(question.provenance.scheme_regions.map(r => r.page), [19, 20]);
  assert.deepEqual(question.provenance.scheme_regions[1].bbox, [0.017821, 0.025191, 0.982179, 0.83027]);
  assert.equal(assets['Q07_scheme.webp'].sha256, 'adbb9eec6b8dd9c4b812ba883672f4a78535c4f80db64ae5b9250b665ba6015b');
});

test('9BN0/03 June 2018 part schemes retain column titles without opening other parts', () => {
  const paper = 'EDX_9BN0_2018_JUNE_03';
  const rows = [
    ['Q01_U01', '1(a)(i)', 5, 0.099935, 3],
    ['Q05_U01', '5(a)', 17, 0.122305, 3],
    ['Q07_U01', '7(a)', 22, 0.099935, 2],
    ['Q07_U10', '7(j)', 26, 0.41146, 2],
    ['Q07_U11', '7(k)', 27, 0.097407, 3],
    ['Q07_U12', '7(l)', 27, 0.592839, 1],
  ];
  for (const [part, reference, page, top, marks] of rows) {
    const { question, assets } = fixture('biology', paper, part);
    const region = question.provenance.part_scheme_regions[0];
    assert.equal(question.scheme_scope, 'part');
    assert.equal(question.scheme_question_number, reference);
    assert.equal(question.marks, marks);
    assert.equal(region.page, page);
    assert.equal(region.bbox[1], top);
    const root = 'assets/biology/' + paper + '/';
    const file = part + '_scheme.webp';
    assert.equal(question.content.mark_scheme_image_url, root + file);
    assert.ok(assets[file]);
    assert.equal(question.context.full_scheme_image_url, root + part.slice(0, 3) + '_scheme.webp');
  }
});


test('June 2022 Biology 6(c)(i) removes blank answer rows and keeps the graph and two-mark crop', () => {
  const paper = 'EDX_9BN0_2022_JUNE_03';
  const { question, assets } = fixture('biology', paper, 'Q06_U03');
  const { papers } = read('imports/biology/answer-space/june-2022-paper-3-q6ci.json');
  const [review] = papers[paper];
  assert.equal(question.marks, 2);
  assert.equal(question.provenance.question_source_sha256, review.source_sha256);
  assert.equal(question.provenance.source_regions[0].page, 19);
  assert.ok(question.context.stem_image_url);
  const original = question.provenance.display_response_space_omissions[0];
  assert.equal(original.asset, 'Q06_U03.webp');
  assert.equal(original.original_sha256, review.before);
  assert.deepEqual(original.removed_rows, [[80, 394]]);
  const crop = assets[review.asset];
  assert.equal(crop.sha256, review.after);
  const bytes = Buffer.from(crop.base64, 'base64');
  assert.equal(bytes.toString('ascii', 12, 16), 'VP8L');
  const dimensions = bytes.readUInt32LE(21);
  assert.equal((dimensions & 0x3fff) + 1, 828);
  assert.equal(((dimensions >> 14) & 0x3fff) + 1, 80);
});

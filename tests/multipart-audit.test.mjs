import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { posix } from 'node:path';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { filterQuestionCards } from '../js/engine/filter-engine.js';
import { expandLinkedIds, linkGroups, restoreBranchDrafts, restorePracticeSelection, retiredLinkedMembers, runnerItems } from '../js/engine/linked-parts.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';
import { sourceAuditSnapshotRevisions as sourceRevisions } from '../js/engine/source-audit-snapshot-revisions.js';
import { testSnapshotRevisions } from '../js/engine/test-snapshot-revisions.js';

const json = (path) => JSON.parse(readFileSync(new URL(`../data/${path}.json`, import.meta.url)));
const bank = (slug, paperId) => {
  const { papers, questions } = json(`packs/${slug}/${paperId}`);
  const questionsById = new Map(questions.map((q) => [q.question_id, q]));
  const papersById = new Map(papers.map((paper) => [paper.paper_id, paper]));
  linkGroups(questionsById, papersById);
  return { questionsById, papersById };
};

test('October 2020 Maths Q11(b) shows the given angle and its own report without requiring Q11(a)', () => {
  const paperId = 'EDX_9MA0_2020_OCTOBER_01';
  const { questionsById } = bank('maths', paperId);
  const a = questionsById.get(`${paperId}_Q11_U01`);
  const b = questionsById.get(`${paperId}_Q11_U02`);
  assert.deepEqual(expandLinkedIds([b.question_id], questionsById), [b.question_id]);
  assert.equal(b.marks, 4);
  assert.match(b.context.shared_stem_html, /0\.635 radians/);
  assert.deepEqual(b.provenance.context_regions[0], a.provenance.context_regions[0]);
  assert.equal(b.provenance.context_regions.length, 2);
  const report = json(`reports/maths/${paperId}`);
  for (const [part, own, sibling] of [[a, 's12a', 's12b'], [b, 's12b', 's12a']]) {
    const { scope, matches } = sectionsFor(part, report);
    assert.equal(scope, 'part');
    assert.deepEqual(matches.find(({ section }) => section.id === own)?.section.pages, [6, 7]);
    assert(!matches.some(({ section }) => section.id === sibling));
  }
});

test('both June 2025 AS Maths transformations show the closing instruction as shared context', () => {
  const paperId = 'EDX_8MA0_2025_JUNE_01';
  const { questionsById } = bank('maths', paperId);
  for (const part of ['U01', 'U02']) {
    const question = questionsById.get(`${paperId}_Q01_${part}`);
    assert.equal(question.marks, 3);
    assert.equal(question.linked_group, undefined);
    assert.deepEqual(question.provenance.context_regions[1], {
      page: 2,
      bbox: [0.038345, 0.6099, 0.961655, 0.647],
    });
  }
});

test('June 2022 Maths Mechanics provides printed results independently of earlier proofs', () => {
  const paperId = 'EDX_9MA0_2022_JUNE_32';
  const { questionsById } = bank('maths', paperId);
  const ids = [2, 3, 4].map((part) => `${paperId}_Q04_U0${part}`);
  const [, c, d] = ids.map((id) => questionsById.get(id));
  assert.deepEqual(expandLinkedIds([c.question_id], questionsById), [c.question_id]);
  assert.deepEqual(expandLinkedIds([d.question_id], questionsById), [d.question_id]);
  assert.match(c.context.shared_stem_html, /2Mg cos θ/);
  assert.match(d.context.shared_stem_html, /57Mg\/25/);
  assert.deepEqual(retiredLinkedMembers(`LINKED_${ids[0]}`, questionsById), ids);
});

test('June 2022 Further Maths Decision 1 Q3(c) uses the printed final distance matrix', () => {
  const paperId = 'EDX_9FM0_2022_JUNE_P3D';
  const { questionsById } = bank('fmaths', paperId);
  const c = questionsById.get(`${paperId}_Q03_U03`);
  assert.deepEqual(expandLinkedIds([c.question_id], questionsById), [c.question_id]);
  assert.deepEqual(c.provenance.reviewed_dependencies, []);
  assert.equal(c.provenance.source_lead_in_regions[0].page, 5);
  assert.match(c.provenance.context_bridge_text, /Table 3/);
  assert.equal(c.marks, 4, 'the nested prompts share one tariff');
});

test('June 2023 Further Maths Decision 2 Q8(c) states which options to use', () => {
  const paperId = 'EDX_9FM0_2023_JUNE_P4D';
  const { questionsById } = bank('fmaths', paperId);
  const c = questionsById.get(`${paperId}_Q08_U03`);
  assert.deepEqual(expandLinkedIds([c.question_id], questionsById), [c.question_id]);
  assert.match(c.provenance.context_bridge_text, /options Q, R and S/);
  assert.equal(c.marks, 7, 'the nested prompts share one tariff');
});

test('June 2025 AS Further Maths Decision 1 Q2 groups the pupil-drawn network and completion time', () => {
  const paperId = 'EDX_8FM0_2025_JUNE_27';
  const { questionsById, papersById } = bank('fmaths', paperId);
  const [a, b, c, d] = ['U01', 'U02', 'U03', 'U04'].map((part) => questionsById.get(`${paperId}_Q02_${part}`));
  assert.deepEqual(expandLinkedIds([c.question_id, b.question_id, a.question_id], questionsById),
    [b.question_id, c.question_id, a.question_id]);
  assert.deepEqual(expandLinkedIds([c.question_id, d.question_id], questionsById), [b.question_id, c.question_id, d.question_id]);
  assert.deepEqual(runnerItems([a, b, c, d]).map(({ questions }) => questions.map((q) => q.question_id)),
    [[a.question_id], [b.question_id, c.question_id, d.question_id]]);
  assert.deepEqual(runnerItems([a, b, c]).map(({ questions }) => questions.map((q) => q.question_id)),
    [[a.question_id], [b.question_id, c.question_id]]);
  const criteria = { markBands: [{ min: 6, max: 6 }] };
  const filter = (learned) => filterQuestionCards([a, b, c, d], criteria,
    { learned: new Set(learned), specIndex: createSpecIndex(), papersById }, questionsById);
  const covered = [...b.primary_spec_points, ...c.primary_spec_points];
  const locked = filter(c.primary_spec_points);
  assert.deepEqual(locked.matches, []);
  assert.deepEqual(locked.locked[0].missing, b.primary_spec_points);
  const unlocked = filter(covered);
  assert.equal(unlocked.matches[0].marks, 6);
  assert.deepEqual(unlocked.matches[0].part_ids, [b.question_id, c.question_id]);
  assert.deepEqual(unlocked.locked[0].question.part_ids, [b.question_id, d.question_id]);

  const cKey = `LINKED_BRANCH_${c.question_id}:${b.question_id}`;
  const dKey = `LINKED_BRANCH_${d.question_id}:${b.question_id}`;
  const drafts = { [b.question_id]: { answer: 'Original network' }, [dKey]: { answer: 'New branch answer' } };
  restoreBranchDrafts(drafts, questionsById);
  assert.equal(drafts[cKey].answer, 'Original network');
  assert.equal(drafts[dKey].answer, 'New branch answer');
});

test('linked practice cards match and sort by their displayed total tariff and difficulty', () => {
  const paperId = 'EDX_9FM0_2023_JUNE_P2';
  const { questionsById, papersById } = bank('fmaths', paperId);
  const group = ['U01', 'U02'].map((part) => questionsById.get(`${paperId}_Q07_${part}`));
  const context = { specIndex: createSpecIndex(), papersById };
  const filter = (questions, criteria) => filterQuestionCards(questions,
    { learnedOnly: false, ...criteria }, context, questionsById);
  assert.notEqual(group[0].difficulty, group[1].difficulty);
  assert.deepEqual(filter(group, { difficulties: [group[1].difficulty] }).matches, []);
  assert.deepEqual(filter(group, { markBands: [{ min: 6, max: 6 }] }).matches, []);
  const { matches } = filter(group, { difficulties: [group[0].difficulty], markBands: [{ min: 8, max: 8 }] });
  assert.deepEqual(matches.map((q) => [q.question_id, q.marks]), [[`LINKED_${group[0].question_id}`, 8]]);
  const independent = { ...group[0], linked_group: undefined, question_id: 'OTHER', marks: 7 };
  assert.deepEqual(filter([...group, independent], { sortBy: 'marks_asc' }).matches.map((q) => q.marks), [7, 8]);
});

test('pre-audit picker selections retain both parts of retired groups', () => {
  for (const [slug, paperId, anchor, dependent] of [
    ['maths', 'EDX_9MA0_2020_OCTOBER_01', 'Q11_U01', 'Q11_U02'],
    ['fmaths', 'EDX_9FM0_2022_JUNE_P3D', 'Q03_U02', 'Q03_U03'],
    ['fmaths', 'EDX_9FM0_2023_JUNE_P4D', 'Q08_U02', 'Q08_U03'],
  ]) {
    const { questionsById } = bank(slug, paperId);
    const ids = [`${paperId}_${anchor}`, `${paperId}_${dependent}`];
    assert.deepEqual(retiredLinkedMembers(`LINKED_${ids[0]}`, questionsById), ids);
    assert.deepEqual(expandLinkedIds(ids, questionsById), ids);
  }
});

test('reviewed Physics context is supplied through one displayed crop', () => {
  for (const [paperId, part] of [
    ['EDX_8PH0_2019_JUNE_01', 'Q16_U04'],
    ['EDX_9PH0_2019_JUNE_01', 'Q13_U05'],
  ]) {
    const { questionsById } = bank('physics', paperId);
    const { context } = questionsById.get(`${paperId}_${part}`);
    assert.match(context.stem_image_url, new RegExp(`${part}_context\\.webp$`));
    assert.equal(context.shared_stem_html, undefined);
  }
});

test('frozen multipart test records keep marking against the same verified schemes', async () => {
  const packByPaper = new Map(json('packs/index').packs
    .filter(({ enabled }) => enabled !== false)
    .map(({ file }) => [posix.basename(file, '.json'), posix.dirname(file)]));
  for (const [id, review] of Object.entries(testSnapshotRevisions)) {
    const paperId = id.split(/_Q\d+_/)[0];
    const legacyStandalone = /^(?:OCR_CTECSPORT_|OCR_J203_)/.test(paperId);
    const slug = packByPaper.get(paperId);
    assert.ok(slug, 'No published pack for ' + paperId);
    const promptRevised = review.promptRevised ?? false;
    const { questionsById, papersById } = bank(slug, paperId);
    const paper = papersById.get(paperId);
    const subject = { subject_id: paper.subject_id };
    const catalogue = json(`papers/${paper.subject_id}`).find((p) => p.paper_id === paperId);
    papersById.set(paperId, { ...catalogue, ...paper });
    const bundle = { subject, questionsById, papersById };
    const current = createTestSnapshot({ bundle, ids: [id], title: 'Paper test' });
    const original = {
      ...current,
      groups: current.groups.map((group) => ({
        ...group,
        // Earlier Sport and J203 exports could contain a dependent part by itself.
        parts: group.parts.filter((part) => !legacyStandalone || part.id === id)
          .map((part) => part.id === id ? { ...part, fingerprint: review.before } : part),
      })).filter((group) => group.parts.length),
      ...(legacyStandalone ? { totalMarks: questionsById.get(id).marks } : {}),
    };
    const resolved = resolveTestSnapshot(original, bundle, { sourceRevisions });
    const question = questionsById.get(id);
    assert.equal(resolved.get(id)?.question, question, id);
    assert.equal(resolved.get(id)?.promptRevised, promptRevised, id);
    const checksums = async (paths) => new Map(paths.map((path) => [path, path]));
    const pinned = await pinTestCrops(original, resolved, { checksums });
    const verified = await verifyTestCrops(pinned, resolved, { checksums });
    assert.equal(verified.get(id)?.schemeRevised, false, id);
    assert.equal(verified.get(id)?.promptRevised, promptRevised, id);
    const score = scoreTestSnapshot(original, { mode: 'parts', marks: { [id]: question.marks }, chosenOptions: [] }, verified);
    assert.equal(score.awarded, question.marks, id);

    questionsById.set(id, { ...question, content: { ...question.content, mark_scheme_html: 'unreviewed change' } });
    assert.equal(resolveTestSnapshot(original, bundle, { sourceRevisions }).has(id), false, id);
  }
});

for (const [slug, paper, path, marks] of [
  ['aqamaths','AQA_7357_2019_JUNE_02',['Q08_U01','Q08_U02','Q08_U03','Q08_U04'],[2,4,3,2]],
  ['edxstats','EDX_1ST0_2020_NOVEMBER_2F',['Q09_P29','Q09_P30'],[2,2]],
  ['aqagcsedt','AQA_8552_2020_NOVEMBER_W',['Q22_P28','Q22_P29'],[1,3]],
]) {
  test(paper + ' requires the earlier values in print order with their own mark limits', () => {
    const {questionsById} = bank(slug, paper);
    const ids = path.map(k => paper + '_' + k);
    const part = questionsById.get(ids.at(-1));
    assert.deepEqual(part.depends_on_question_ids, [ids.at(-2)]);
    assert.deepEqual(expandLinkedIds([part.question_id], questionsById), ids);
    assert.deepEqual(ids.map(id => questionsById.get(id).marks), marks);
    assert.equal(runnerItems(ids.map(id => questionsById.get(id))).length, 1);
  });
}

test('Further Statistics carries the residual plot through the calculation, removal and comparison', () => {
  const pid = 'EDX_8FM0_2018_JUNE_24';
  const {questionsById} = bank('fmaths', pid);
  const [a,b,c,d,e,f] = Array.from({length:6}, (_,i) => questionsById.get(pid + '_Q01_U0' + (i+1)));
  for (const q of [d,e,f]) {
    assert.equal(q.context.figures[0].image_url,c.context.lead_in_image_url);
    assert.equal(q.context.figures[0].label,'Figure 1 · Residual plot');
  }
  assert.equal(f.context.figures[1].image_url,e.context.lead_in_image_url);
  assert.deepEqual(expandLinkedIds([d.question_id],questionsById),[b.question_id,d.question_id]);
  for (const q of [a,c,e,f]) assert.ok(!q.depends_on_question_ids?.length);
});

test('A qualitative model comparison can use the printed premise independently', () => {
  const pid = 'EDX_8FM0_2023_JUNE_25';
  const {questionsById} = bank('fmaths', pid);
  const b = questionsById.get(pid + '_Q03_U02');
  assert.match(b.context.shared_stem_html, /projection speed/);
  assert.deepEqual(expandLinkedIds([b.question_id],questionsById),[b.question_id]);
});

test('Old practice selections survive retired groups and the OCR cord graph correction', () => {
  for (const [slug, pid, names] of [
    ['edxigfpm', 'EDX_4PM1_2023_JUNE_02', ['Q07_U02', 'Q07_U04']],
    ['edxigmaths', 'EDX_4MA1_2025_JUNE_2H', ['Q13_U02', 'Q13_U03', 'Q13_U04']],
    ['edxstats', 'EDX_1ST0_2023_JUNE_1H', ['Q06_P22', 'Q06_P23']],
    ['ocrchemb', 'OCR_H433_2021_NOVEMBER_01', ['Q34_d', 'Q34_e_i']],
    ['ocrphysb', 'OCR_H557_2024_JUNE_03', ['Q01_b_ii', 'Q01_b_iii', 'Q01_c_ii']],
  ]) {
    const {questionsById} = bank(slug, pid);
    const ids = names.map(name => pid + '_' + name);
    assert.deepEqual(retiredLinkedMembers('LINKED_' + ids[0], questionsById), ids);
  }
  const pid = 'OCR_H556_2024_JUNE_01';
  const {questionsById} = bank('ocrphysics', pid);
  const prefix = pid + '_Q18_a_', first = prefix + 'i', branch = 'LINKED_BRANCH_' + prefix;
  assert.deepEqual(retiredLinkedMembers(branch + 'ii', questionsById), [first, prefix + 'ii']);
  const pool = [...questionsById.values()].filter(q => q.include_in_custom_pool !== false);
  assert.deepEqual(restorePracticeSelection([first, prefix + 'ii'], questionsById, pool), [prefix + 'ii']);
  for (const part of ['iii', 'iv_1', 'iv_2']) {
    assert.deepEqual(restorePracticeSelection([branch + part], questionsById, pool), [branch + part]);
    assert.ok(!expandLinkedIds([branch + part], questionsById).includes(first));
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { attachEarlierPrompts, earlierPromptGroups } from '../js/engine/earlier-prompts.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';
import { linkedIntro } from '../js/ui/question-view.js';

function example(file = 'ocrgcsebioa/OCR_J247_2023_JUNE_04') {
  const { papers: [paper], questions } = JSON.parse(readFileSync(new URL('../data/packs/' + file + '.json', import.meta.url)));
  const map = new Map(questions.map(q => [q.question_id, q]));
  const attach = () => attachEarlierPrompts(new Map([[paper.paper_id, paper]]), map);
  const get = label => [...map.values()].find(q => q.part_label === label);
  return { paper, map, get, attach };
}

test('only earlier OCR prompts appear as context, without altering saved test identity or scoring', () => {
  const { paper, map, get, attach } = example();
  const fingerprints = () => createTestSnapshot({
    bundle: { subject: {subject_id: paper.subject_id}, papersById: new Map([[paper.paper_id, paper]]), questionsById: map },
    ids: [...map.keys()], title: 'Contexts',
  }).groups.map(group => group.parts.map(part => part.fingerprint));
  const before = fingerprints();
  attach();
  assert.deepEqual(before, fingerprints());
  const first = get('19(a)(i)'), second = get('19(a)(ii)'), later = get('19(b)');
  assert.deepEqual(earlierPromptGroups([first]), []);
  const [group] = earlierPromptGroups([later]);
  assert.deepEqual(group.items.map(item => item.label), [first.part_label, second.part_label]);
  assert.equal(group.source, paper.full_paper_pdf_url + '#page=' + first.provenance.question_regions[0].page);
  assert.deepEqual(earlierPromptGroups([first, second, later]), []);
  assert.deepEqual(earlierPromptGroups([second, later])[0].items.map(item => item.label), [first.part_label]);
  const html = String(linkedIntro({parts:[second, later]}, {openContexts: [second.question_id]}));
  assert.match(html, /Earlier parts and diagrams/);
  assert.match(html, /[Uu]nscored/);
  assert.match(html, / open/);
  assert.ok(html.includes(first.content.question_image_url));
  assert.ok(!html.includes(second.content.question_image_url));
  assert.doesNotMatch(html, /_scheme\.webp/);
});

test('AQA Design and Technology supplies the earlier drawing without charging for naming its technique', () => {
  const {get, attach} = example('aqagcsedt/AQA_8552_2023_JUNE_W');
  attach();
  const naming = get('26.1');
  const completing = get('26.2');
  assert.deepEqual(completing.depends_on_question_ids || [], []);
  const [group] = earlierPromptGroups([completing]);
  assert.deepEqual(group.items.map(item => item.url), [naming.content.question_image_url]);
  assert.match(group.source, /^https:\/\/cdn\.sanity\.io\/files\/p28bar15\/green\/[a-f0-9]+\.pdf#page=22$/);
  assert.deepEqual(earlierPromptGroups([naming, completing]), []);
  assert.deepEqual(earlierPromptGroups([get('27')]), []);
});

test('contexts cannot cross paper, source digest, historical records or options', () => {
  for (const change of [
    p => { p.paper.choice_groups = [['a', 'b']]; },
    p => { p.get('19(a)(i)').historical_only = true; },
    p => { p.get('19(a)(i)').provenance.question_paper_sha256 = '0'.repeat(64); },
    p => { p.get('19(a)(i)').paper_id = 'different'; },
    p => { p.get('19(a)(i)').parent_question_id = 'different'; },
    p => { p.get('19(a)(i)').provenance.extractor = 'different'; },
  ]) {
    const p = example();
    change(p);
    p.attach();
    assert.deepEqual(earlierPromptGroups([p.get('19(a)(ii)')]), []);
  }
});

test('the withdrawn Chemistry download has no route back through earlier parts', () => {
  const { map, attach } = example('ocrgcsechema/OCR_J248_2023_JUNE_02');
  attach();
  const [group] = earlierPromptGroups([[...map.values()].at(-1)]);
  assert.ok(group.items.length);
  assert.equal(group.source, null);
  assert.doesNotMatch(JSON.stringify(group), /704951-|scheme\.webp/);
});

test('PDF context is separately pinned and an older test keeps its selected prompt and mark cap', async () => {
  const { createTestSnapshot, resolveTestSnapshot, pinTestCrops, verifyTestCrops } = await import('../js/engine/test-snapshot.js');
  const { paper, map, attach, get } = example();
  attach();
  const q = get('19(b)');
  const bundle = { subject: {subject_id: paper.subject_id}, papersById: new Map([[paper.paper_id, paper]]), questionsById: map };
  const snapshot = createTestSnapshot({ bundle, ids: [q.question_id], title: 'Science' });
  const resolved = resolveTestSnapshot(snapshot, bundle);
  const sums = new Map();
  const checksums = async paths => new Map(paths.map(url => [url, sums.get(url) || 'a'.repeat(64)]));
  const pinned = await pinTestCrops(snapshot, resolved, {checksums});
  const check = async t => (await verifyTestCrops(t, resolved, {checksums})).get(q.question_id);
  assert.ok((await check(pinned)).earlierVerified);
  sums.set(get('19(a)(i)').content.question_image_url, 'b'.repeat(64));
  const changed = await check(pinned);
  assert.equal(changed.earlierVerified, false);
  assert.equal(changed.promptRevised, false);
  assert.equal(changed.schemeRevised, false);
  const old = structuredClone(pinned);
  for (const part of old.groups.flatMap(g => g.parts)) delete part.earlierCrops;
  const legacy = await check(old);
  assert.ok(!legacy.earlierVerified);
  assert.equal(legacy.question.marks, q.marks);
});

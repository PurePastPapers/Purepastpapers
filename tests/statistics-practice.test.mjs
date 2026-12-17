import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { linkGroups, expandLinkedIds, collapseLinked, runnerItems } from '../js/engine/linked-parts.js';
import { paperSessionQuestionIds } from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync(path));
function bank(suffix) {
  const id = 'AQA_8382_' + suffix;
  const { papers: [paper], questions } = read('data/packs/aqagcsestats/' + id + '.json');
  const byId = new Map(questions.map(q => [q.question_id, q]));
  const assets = read('data/aqagcsestats-assets/' + id + '.json').assets;
  linkGroups(byId, new Map([[id, paper]]));
  const part = label => [...byId.values()].find(q => q.part_label === label);
  const path = label => expandLinkedIds([part(label).question_id], byId).map(key => byId.get(key).part_label);
  const asset = url => {
    const item = assets[url.split('/').at(-1)];
    assert.equal(createHash('sha256').update(Buffer.from(item.base64, 'base64')).digest('hex'), item.sha256);
  };
  const chain = (label, expected) => {
    assert.deepEqual(path(label), expected, id + ' ' + label);
    const [card] = collapseLinked([part(label)], byId);
    assert.equal(card.marks, expected.reduce((sum, key) => sum + part(key).marks, 0));
    assert.deepEqual(runnerItems(expected.map(part)).flatMap(x => x.questions.map(q => q.part_label)), expected);
  };
  return { paper, part, byId, asset, chain };
}

test('8382 sample 1H gives the learner the coefficient task, not its answer', () => {
  const { chain, part, asset } = bank('SAMPLE_1H');
  chain('9(b)(ii)', ['9(b)(i)', '9(b)(ii)']);
  assert.equal(part('9(b)(i)').marks, 4);
  assert.equal(part('9(b)(ii)').marks, 1);
  asset(part('9(b)(i)').context.intros[0].image_url);
  chain('9(a)', ['9(a)']);
  chain('9(c)(i)', ['9(c)(i)']);
});

test('data booklet SDB and both histograms are available in sample 1H', () => {
  const { paper, part, chain, byId, asset } = bank('SAMPLE_1H');
  const url = 'https://cdn.sanity.io/files/p28bar15/green/da90138ff9331b0e07354413c1e6e7e8cacf9a33.pdf';
  const catalogue = read('data/papers/AQA_GCSE_STATS_8382.json').find(p => p.paper_id === paper.paper_id);
  for (const record of [paper, catalogue]) assert.ok(record.assessment_resources?.some(r => r.kind === 'insert' && r.url === url));
  const draw = part('14(d)');
  assert.ok(draw.context.official_resources.some(r => r.url === url + '#page=5'));
  assert.ok(draw.provenance.question_regions.some(r => r.page === 19 && r.bbox[3] > .91));
  asset(draw.content.question_image_url);
  asset(draw.context.intros.find(i => /2012/.test(i.label)).image_url);
  asset(part('14(e)').context.intros.find(i => /2008/.test(i.label)).image_url);
  chain('14(e)', ['14(a)', '14(d)', '14(e)']);
  for (const name of ['14(b)', '14(c)']) chain(name, [name]);
  // The separate missing spreadsheet in Q5 prevents a full sitting.
  assert.match(part('5(b)').context.required_stimulus_unavailable, /spreadsheet/);
  assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, byId), []);
  const complete = new Map([...byId].map(([id, q]) =>
    [id, { ...q, context: { ...q.context, required_stimulus_unavailable: undefined } }]));
  assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, complete), paper.question_ids);
  assert.equal(paper.total_marks, 80);
  assert.ok(!part('6(a)').context.official_resources?.some(r => r.url.includes('da90138')));
});

test('later choices and fitted lines stay with their own branches', () => {
  const { chain } = bank('2020_NOVEMBER_1F');
  chain('9(f)(ii)', ['9(f)(i)', '9(f)(ii)']);
  chain('9(f)(iv)', ['9(f)(i)', '9(f)(iii)', '9(f)(iv)']);
  const sample = bank('SAMPLE_2F');
  for (const end of ['9(f)', '9(g)']) sample.chain(end, ['9(a)', '9(d)', '9(e)', end]);
  const autumn = bank('2021_NOVEMBER_1H');
  autumn.chain('9(e)', ['9(a)', '9(b)', '9(c)', '9(e)']);
  assert.ok(autumn.part('9(c)').provenance.question_regions[0].bbox[3] > .34);
  assert.ok(autumn.part('9(d)').provenance.question_regions[0].bbox[1] > .34);
  const summer = bank('2025_JUNE_1F');
  summer.chain('11(c)', ['11(b)(i)', '11(c)']);
  assert.ok(summer.part('11(c)').provenance.question_regions[0].bbox[3] > .8);
});

test('supplied information and optional follow-through do not force an unrelated answer', () => {
  for (const [sitting, labels] of [
    ['2020_NOVEMBER_1F', ['14(c)', '14(d)']],
    ['2023_JUNE_2F', ['4(c)', '4(d)', '8(b)(i)', '8(b)(ii)']],
    ['SAMPLE_1H', ['6(b)', '7(b)']],
    ['SAMPLE_2H', ['11(b)', '11(c)(i)', '11(c)(ii)', '11(c)(iii)']],
  ]) {
    const { part, asset, chain } = bank(sitting);
    for (const label of labels) {
      chain(label, [label]);
      assert.ok(part(label).context.intros?.length, sitting + ' ' + label);
      for (const intro of part(label).context.intros) asset(intro.image_url);
    }
  }
});

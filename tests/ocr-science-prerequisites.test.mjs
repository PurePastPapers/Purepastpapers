import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { linkGroups } from '../js/engine/linked-parts.js';
import { createTestSnapshot, resolveTestSnapshot } from '../js/engine/test-snapshot.js';

function paper(bank, id) {
  const {papers: [p], questions} = JSON.parse(readFileSync(new URL('../data/packs/ocrgcse' + bank + '/OCR_' + id + '.json', import.meta.url)));
  const bundle = {
    subject: {subject_id: p.subject_id}, papersById: new Map([[p.paper_id, p]]),
    questionsById: new Map(questions.map(q => [q.question_id, q])),
  };
  const get = label => [...bundle.questionsById.values()].find(q => q.part_label === label);
  linkGroups(bundle.questionsById, bundle.papersById);
  const selection = label => createTestSnapshot({ bundle, ids: [get(label).question_id], title: 'Earlier working' });
  return {get, selection, bundle};
}

for (const [bank, code, names] of [
  ['bioa','J247_2023_JUNE_04',['19(a)(i)','19(a)(ii)','19(b)']],
  ['physa','J249_2021_NOVEMBER_03',['18(a)(i)','18(a)(ii)','18(a)(iii)']],
  ['physa','J249_2022_JUNE_01',['17(c)(i)','17(c)(ii)','17(c)(iii)']],
  ['combb','J260_2022_JUNE_07',['10(a)','10(b)','10(c)']],
  ['combb','J260_2025_JUNE_03',['4(c)(i)','4(c)(ii)']],
  ['comba','J250_2019_JUNE_11',['12(b)(i)','12(b)(ii)']],
  ['comba','J250_2021_NOVEMBER_02',['13(a)(i)','13(a)(ii)']],
  ['chema','J248_2022_JUNE_02',['22(b)','22(c)']],
  ['chema','J248_2022_JUNE_04',['16(b)','16(c)']],
  ['physb','J259_2018_JUNE_02',['6(b)(ii)','6(c)']],
  ['physb','J259_2018_JUNE_04',['5(b)(ii)','5(c)']],
]) {
  test(code + ' ' + names.at(-1) + ' includes earlier work in printed order and keeps individual marks', () => {
    const {get, selection} = paper(bank, code);
    const snapshot = selection(names.at(-1));
    const actual = snapshot.groups.flatMap(g => g.parts);
    assert.deepEqual(actual.map(p => p.id), names.map(name => get(name).question_id));
    assert.deepEqual(actual.map(p => p.maxMarks), names.map(name => get(name).marks));
    assert.equal(snapshot.totalMarks, actual.reduce((sum, p) => sum + p.maxMarks, 0));
    if (code === 'J249_2022_JUNE_01') {
      assert.match(get('17(c)(iii)').content.question_html, /17\(c\)\(ii\)/);
      assert.doesNotMatch(get('17(c)(iii)').content.question_html, /14 W|1680/);
    }
  });
}

test('an alternative graph method and a new experiment do not require preparing a prior answer', () => {
  for (const [bank, id, name] of [
    ['combb', 'J260_2022_JUNE_07', '9(d)(ii)'],
    ['bioa', 'J247_2019_JUNE_03', '18(c)(iii)'],
    ['comba', 'J250_2025_JUNE_12', '12(b)(i)'],
  ]) {
    const {get} = paper(bank, id);
    assert.deepEqual(get(name).depends_on_question_ids || [], []);
  }
});

test('previously exported science parts remain standalone only for an exact pre-link match', () => {
  const {get, bundle} = paper('bioa','J247_2023_JUNE_04');
  const q = get('19(b)');
  assert.equal(q.depends_on_question_ids.length, 2);
  const old = {...q, depends_on_question_ids: []};
  delete old.linked_group;
  const previous = {...bundle, questionsById: new Map([[old.question_id, old]])};
  const saved = createTestSnapshot({bundle: previous, ids: [old.question_id], title: 'Older test'});
  const resolved = resolveTestSnapshot(saved, bundle);
  assert.equal(saved.totalMarks, old.marks);
  assert.deepEqual(resolved.get(q.question_id).question.depends_on_question_ids, []);
  bundle.questionsById.set(q.question_id, {...q, content: {...q.content, question_html: 'Another prompt'}});
  assert.equal(resolveTestSnapshot(saved, bundle).size, 0);
});

test('all reviewed science paths use printed order, distinct tasks and separate caps after a save', () => {
  const reviews = JSON.parse(readFileSync(new URL('../tools/boards/ocr/reviewed-science-prerequisites.json', import.meta.url)));
  const names = { J247:'bioa', J248:'chema', J249:'physa', J250:'comba', J257:'biob', J258:'chemb', J259:'physb', J260:'combb' };
  let targets = 0, edges = 0;
  for (const [pid, review] of Object.entries(reviews)) {
    const {get, selection, bundle} = paper(names[pid.split('_')[1]], pid.slice(4));
    const order = bundle.papersById.get(pid).question_ids;
    for (const [target, required] of Object.entries(review.requires)) {
      const q = get(target);
      const inputs = required.map(name => get(name).question_id);
      assert.deepEqual(q.depends_on_question_ids, inputs);
      const test = selection(target);
      const ids = test.groups.flatMap(g => g.parts.map(p => p.id));
      assert.deepEqual(ids, order.filter(id => ids.includes(id)));
      assert.ok([...inputs, q.question_id].every(id => ids.includes(id)));
      const resolved = resolveTestSnapshot(test, bundle);
      assert.equal(resolved.size, ids.length);
      assert.equal(test.totalMarks, ids.reduce((sum, id) => sum + resolved.get(id).question.marks, 0));
      targets++;
      edges += inputs.length;
    }
  }
  assert.equal(targets, 320);
  assert.equal(edges, 332);
});

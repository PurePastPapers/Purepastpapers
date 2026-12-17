import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { createSpecIndex } from '../js/engine/spec-index.js';

const read = name => JSON.parse(readFileSync('data/' + name + '.json'));

test('all published topics are distinct from their scored leaves across courses', () => {
  const index = createSpecIndex();
  for (const {subject_id} of read('subjects')) {
    const spec = read('specs/' + subject_id);
    index.add(spec);
    const ids = index.subjectNodes(subject_id);
    for (const node of ids) assert.equal(index.get(node.id) === node, true, subject_id + ' reused ' + node.id);
  }
  for (const {subject_id} of read('subjects')) {
    for (const node of index.subjectNodes(subject_id)) {
      assert.equal(index.get(node.id), node);
      if (node.type === 'point') {
        const chain = index.lineage(node.id);
        assert.deepEqual(chain.map(n => n.type), ['point', 'topic', 'section']);
        assert.ok(chain.every(n => n.subject_id === subject_id && n.leaves.includes(node.id)));
      }
    }
  }
  // These two IDs were also assigned to the 'Theory and methods' and 'Families' parents.
  const [methods, theory, sociology] = index.lineage('AQA_8192_SOC_T2');
  assert.match(methods.title, /Research methods/);
  assert.equal(theory.title, 'Theory and methods');
  assert.deepEqual([...index.expand([theory.id])], ['AQA_8192_SOC_T1', 'AQA_8192_SOC_T2']);
  assert.ok(sociology.children.some(id => index.topicOf(id).title === 'Families and households'));
});

test('a malformed tree cannot create an unbounded parent walk or partially register', () => {
  const index = createSpecIndex();
  const invalid = { subject_id: 'broken', sections: [{ id: 's', topics: [{ id: 't', points: [{ id: 't' }] }] }] };
  assert.throws(() => index.add(invalid), /duplicate.*t/i);
  assert.equal(index.has('s'), false);
  assert.equal(index.hasSubject('broken'), false);
});

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { masteryByNode, totals } from '../js/engine/analytics.js';
import { attemptsByNode } from '../js/engine/hub-breakdown.js';
import { linkGroups, expandLinkedIds, retiredLinkedMembers } from '../js/engine/linked-parts.js';
import { markPicker } from '../js/ui/mark-picker.js';
import { questionSchemePdfLinks } from '../js/engine/question-resources.js';

const read = file => JSON.parse(readFileSync(file));
const review = read('tools/boards/common/official-awards.json');

test('publisher credits retain printed totals and are excluded from practice and topic scores', () => {
  let count = 0;
  for (const [pid, spec] of Object.entries(review)) {
    const { questions } = read('data/packs/' + spec.bank + '/' + pid + '.json');
    const byId = new Map(questions.map(q => [q.question_id, q]));
    for (const [key, [label, marks]] of Object.entries(spec.units)) {
      const id = pid + '_' + key;
      const q = byId.get(id);
      assert.equal(q.marks, marks, id);
      assert.equal(q.scheme_question_number || q.part_label, label, id);
      assert.equal(q.response_type, 'automatic_credit', id);
      assert.equal(q.include_in_custom_pool, false, id);
      assert.equal(q.official_credit.sha256, spec.decision);
      assert.ok(q.official_credit.url.endsWith('#page=' + spec.page));
      assert.equal(questionSchemePdfLinks(q)[0]?.url, q.official_credit.url, id);
      assert.match(q.content.question_html, /full credit/);
      assert.doesNotMatch(q.content.mark_scheme_html, /Correct answer/);
      const attempt = {question_id:id, max_marks:marks, marks_awarded:marks};
      const latest = new Map([[id,attempt]]);
      const index = {lineage: id => [{id}]};
      assert.equal(totals([attempt]).awarded, marks);
      assert.equal(masteryByNode(latest, byId, index).size, 0);
      assert.equal(attemptsByNode(latest, byId, index).size, 0);
      count++;
    }
  }
  assert.ok(count >= 26);
});

test('credit is a deliberate full-score action while previous marks remain intact', () => {
  const picker = String(markPicker({id:'Q', max:3, value:1, automaticCredit:true}));
  assert.match(picker, /data-mark="Q" value="1"/);
  assert.match(picker, /data-pick="3"/);
  assert.doesNotMatch(picker, /data-pick="0"|type="range"/);
  assert.match(picker, /Record 3 marks/);
  const ordinary = String(markPicker({id:'Q', max:3}));
  assert.deepEqual([...ordinary.matchAll(/data-pick="(\d+)"/g)].map(match => +match[1]), [0, 1, 2, 3]);
  assert.doesNotMatch(ordinary, /Record 3 marks/);
  assert.match(String(markPicker({id:'Q', max:11})), /type="range"/);
});

test('the cord graph keeps its erratum and supplied table value without charging an automatic mark', () => {
  const pid = 'OCR_H556_2024_JUNE_01';
  const {questions, papers} = read('data/packs/ocrphysics/' + pid + '.json');
  const byId = new Map(questions.map(q => [q.question_id,q]));
  linkGroups(byId, new Map([[pid,papers[0]]]));
  const prefix = pid + '_Q18_a_';
  const q = byId.get(prefix+'ii');
  assert.match(q.content.question_html, /0\.99 m/);
  assert.ok(q.context.intros.some(x => /correction notice/.test(x.label)));
  assert.deepEqual(q.depends_on_question_ids, []);
  assert.ok(!expandLinkedIds([prefix+'iii'],byId).includes(prefix+'i'));
  assert.ok(expandLinkedIds([prefix+'iii'],byId).includes(prefix+'ii'));
  assert.deepEqual(retiredLinkedMembers('LINKED_'+prefix+'i',byId),
    ['i','ii','iii','iv_1','iv_2'].map(k => prefix+k));
});

test('a report used in place of a scheme is labelled with the actual decision page', () => {
  const { questions } = read('data/packs/aqachem/AQA_7405_2017_JUNE_01.json');
  const task = questions.find(q => q.part_label === '10.3');
  assert.equal(task.response_type, 'automatic_credit');
  assert.equal(task.provenance.scheme_document_kind, 'examiner_report');
  assert.deepEqual(questionSchemePdfLinks(task), [{
    url: task.provenance.scheme_source_url, label: 'Official full-credit decision in the examiner report (PDF page 6)',
  }]);
  assert.deepEqual(questionSchemePdfLinks({...task, response_type: 'written'}), []);
});

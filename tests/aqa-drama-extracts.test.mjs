import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {questionBody} from '../js/ui/question-view.js';

const read = name => JSON.parse(readFileSync(new URL('../'+name,import.meta.url)));
const pack = pid => read('data/packs/aqagcsedrama/'+pid+'.json');

test('standalone Drama parts include the current play, its own answer and its grid', t => {
  globalThis.document = { createElement: () => ({ innerHTML: '', content: { childNodes: [] } }) };
  t.after(() => { delete globalThis.document; });
  const {questions} = pack('AQA_8261_2024_JUNE_W');
  const [first, second, third] = questions.slice(4,7);
  assert.deepEqual(first.provenance.question_regions.map(r=>r.page),[7]);
  assert.deepEqual(third.provenance.context_regions.map(r=>r.page),[6]);
  assert.equal(first.context.stem_image_url,third.context.stem_image_url);
  assert.ok(String(questionBody(third)).includes(third.context.stem_image_url));
  assert.deepEqual(second.provenance.scheme_regions.map(r=>r.page),[7,11]);
  assert.deepEqual(third.provenance.scheme_regions.map(r=>r.page),[8,12]);
  const live = questions.at(-1);
  assert.equal(live.provenance.context_regions[0].page,24);
  assert.deepEqual(live.provenance.scheme_regions.map(r=>r.page),[78,79,82,83]);
});

test('a multi-page specimen extract keeps its second page and the printed numbering error is explained', () => {
  const {questions} = pack('AQA_8261_SAMPLE_W');
  assert.deepEqual(questions.find(q=>q.part_label==='13.3').provenance.context_regions.map(r=>r.page),[22,23]);
  assert.match(questions.find(q=>q.part_label==='11.1').scheme_source_note,/8\.1/);
});

test('rights exclusions, IDs and distinct 4, 8, 12, 20 and 32 mark grids survive each replay', () => {
  let n=0, withheld=0;
  for (const [pid,review] of Object.entries(read('tools/boards/aqa/drama-rows.json'))) {
    const {questions} = pack(pid);
    for (const q of questions.slice(4)) {
      const pv=q.provenance;
      const unit=review.units[q.question_id.slice(pid.length+1)];
      assert.equal(unit.marks,q.marks);
      assert.equal(pv.question_paper_sha256,review.qp);
      assert.equal(pv.mark_scheme_sha256,review.ms);
      assert.deepEqual(pv.context_regions,review.stems[unit.stem]);
      assert.deepEqual(pv.scheme_regions,unit.s);
      if (q.marks!==32) {
        assert.equal(pv.scheme_regions[0].page,({4:6,8:7,12:8,20:9})[q.marks]);
      }
      if(q.context.required_stimulus_unavailable) {
        assert.equal(q.include_in_custom_pool,false);
        withheld++;
      }
      n++;
    }
  }
  assert.equal(n,286);
  assert.equal(withheld,10);
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import * as parts from '../js/engine/linked-parts.js';
import { testEntries, testPool } from '../js/engine/practice-modes.js';
import { filterQuestionCards } from '../js/engine/filter-engine.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { practicePool } from '../js/ui/student.js';
import { textQuestionCounts } from '../js/ui/set-text-scope.js';

test('choosing a set text counts linked tasks once and skips unavailable material', () => {
  const subject = { set_texts:{slots:[{id:'book',options:[{id:'a',route_titles:['A']}]}]} };
  const part = (id,deps=[]) => [id, {question_id:id, question_number:'1', route_title:'A', marks:2,
    paper_id:'p', depends_on_question_ids:deps}];
  const questions = new Map([part('one'), part('two',['one']), part('missing')]);
  questions.get('missing').context = { required_stimulus_unavailable:true };
  parts.linkGroups(questions);
  assert.equal(textQuestionCounts(subject, [...questions.values()]).get('a'), 1);
});

const data = name => JSON.parse(readFileSync('data/packs/' + name + '.json'));
test('standalone source-code tasks never acquire the external execution mark from a full paper', () => {
  let checked = 0;
  for (const entry of data('index').packs.filter(r => r.file.startsWith('aqacs/') && r.enabled !== false)) {
    const pack = data(entry.file.slice(0,-5));
    const papersById = new Map(pack.papers.map(p=>[p.paper_id,p]));
    const qs = new Map(pack.questions.map(q=>[q.question_id,q]));
    parts.linkGroups(qs,papersById);
    const pool = testPool(practicePool({questions:[...qs.values()]}),papersById);
    const test = testEntries(pool,pool,qs);
    const practice = filterQuestionCards(pool,{learnedOnly:false},{specIndex:createSpecIndex(),papersById},qs).matches;
    for (const evidence of qs.values()) {
      if (evidence.response_type !== 'external_execution_evidence' || evidence.include_in_custom_pool) continue;
      const [id] = evidence.depends_on_question_ids;
      const program = qs.get(id);
      if (!program.include_in_custom_pool) continue;
      checked++;
      assert.equal(program.response_type,'source_code');
      assert.deepEqual(parts.expandLinkedIds([id],qs),[id]);
      const previous = 'LINKED_' + id;
      const both = [id,evidence.question_id];
      assert.deepEqual(parts.expandLinkedIds([previous],qs),both);
      assert.deepEqual(parts.expandLinkedIds(both,qs),both);
      assert.equal(parts.runnerItems(both.map(i=>qs.get(i))).length,1);
      for (const list of [test,practice]) {
        assert.equal(list.find(q=>q.question_id===id)?.marks,program.marks);
        assert.ok(!list.some(q=>(q.part_ids || [q.question_id]).includes(evidence.question_id)));
      }
      assert.deepEqual(parts.restorePracticeSelection([previous],qs,pool),[id]);
    }
  }
  assert.equal(checked,18);
});

test('reopening a chosen branch or a standalone prerequisite does not add sibling branches', () => {
  const part = (id,deps) => [id,{question_id:id, question_number:'1', marks:2, paper_id:'x', depends_on_question_ids:deps}];
  const rows = new Map([part('a',[]),part('b',['a']),part('c',['a'])]);
  parts.linkGroups(rows);
  const pool = [...rows.values()];
  assert.deepEqual(parts.restorePracticeSelection(['a'],rows,pool),['a']);
  assert.deepEqual(parts.restorePracticeSelection(['b'],rows,pool),['LINKED_BRANCH_b']);
  assert.deepEqual(parts.restorePracticeSelection(['LINKED_BRANCH_c'],rows,pool),['LINKED_BRANCH_c']);
  assert.deepEqual(parts.restorePracticeSelection(['LINKED_a'],rows,pool),['LINKED_a']);
  assert.deepEqual(parts.expandLinkedIds(['LINKED_a'],rows),['a','b','c']);
  assert.deepEqual(parts.restorePracticeSelection(['LINKED_BRANCH_c'],rows,pool.slice(0,2)),[]);
});

test('a restricted earlier part cannot be pulled back from the full bank by a later task', () => {
  const part = {paper_id:'X', source_type:'real_past_paper',marks:2,content:{question_html:'Prompt',mark_scheme_html:'Grid'}};
  const map = new Map([['a',{...part,question_id:'a',context:{required_stimulus_unavailable:'Source removed'}}],
    ['b',{...part,question_id:'b',depends_on_question_ids:['a']}],['c',{...part,question_id:'c'}]]);
  const papers = new Map([['X',{paper_type:'real_past_paper'}]]);
  parts.linkGroups(map,papers);
  assert.deepEqual(testPool([...map.values()],papers).map(q=>q.question_id),['c']);
});

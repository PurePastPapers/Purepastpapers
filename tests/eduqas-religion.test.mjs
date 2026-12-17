import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { createAssessmentFilters } from '../js/engine/assessment-filters.js';
import { expandLinkedIds, linkGroups } from '../js/engine/linked-parts.js';
import { canSitPaper } from '../js/engine/paper-choice.js';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';

const read = path => JSON.parse(readFileSync('data/' + path));
const packs = read('packs/index.json').packs.filter(p => p.file.startsWith('eduqasgcsers/'))
  .map(p => read('packs/' + p.file));
const papers = new Map(packs.map(p => [p.papers[0].paper_id, p.papers[0]]));
const rows = packs.flatMap(pack => pack.questions.filter(q => !q.historical_only));

test('full-course Eduqas papers include each printed tariff, the right grid and one writing score where assessed', () => {
  assert.equal(papers.size,71);
  let writing = 0, split = 0;
  for (const {papers:[p], questions} of packs) {
    const qs = new Map(questions.map(q => [q.question_id,q]));
    linkGroups(qs,papers);
    const {paper_id:id, paper_code:unit} = p;
    const active = questions.filter(q => !q.historical_only);
    assert.ok(canSitPaper(p,{hasQuestions:true}),id);
    assert.deepEqual(p.question_ids,active.map(q => q.question_id));
    const bundle = {subject:{subject_id:p.subject_id},questionsById:qs,papersById:papers};
    const full = createTestSnapshot({bundle,ids:p.question_ids,title:'Full course'});
    assert.equal(full.totalMarks,p.total_marks,id);
    assert.equal(full.totalMarks,({ U10:126, U20:66, U80:96, U90:96 })[unit] || 60);
    for (const [i,q] of active.entries()) {
      const uid = q.question_id;
      const {source_regions:prompt, scheme_regions:scheme} = q.provenance;
      if (q.context.spag_for_question_id) {
        writing++;
        const essay = active[i-1];
        assert.equal(essay.question_id,id + (unit === 'U90' ? '_Q01D_I' : '_Q01D'));
        assert.equal(q.context.spag_for_question_id,essay.question_id);
        assert.equal(q.marks,6);
        assert.deepEqual(expandLinkedIds([uid],qs),[essay.question_id,uid]);
        const pair = createTestSnapshot({bundle,ids:[essay.question_id],title:'Discussion'});
        assert.deepEqual(pair.groups.flatMap(g => g.parts.map(x => x.maxMarks)),[15,6]);
        continue;
      }
      const part = q.part_label[1];
      assert.equal(q.marks,({a:2,b:5,c:8,d:15})[part],uid);
      assert.equal(prompt.length,1,uid);
      assert.ok(prompt[0].bbox[2] < 0.911,uid);
      if (part !== 'a') {
        const special = part === 'd' && ['U10','U80'].includes(unit) && q.question_number === '02';
        assert.equal(scheme.at(-1).page,special ? 8 : ({b:5,c:6,d:7})[part],uid);
        assert.ok(scheme.length >= 2,uid);
      }
    }
    for (const q of questions.filter(q => q.historical_only)) {
      split++;
      assert.equal(q.include_in_custom_pool,false);
      const children = ['I','II'].map(s => qs.get(q.question_id + '_' + s));
      assert.equal(children[0].marks + children[1].marks,q.marks);
      assert.deepEqual(expandLinkedIds([children[1].question_id],qs),[children[1].question_id]);
    }
  }
  assert.equal(writing,32);
  assert.equal(split,56);
  assert.equal(rows.length,728);
});

test('both routes include Judaism, topics follow printed headings and question types work across years', () => {
  const f = createAssessmentFilters(rows,papers);
  const search = values => rows.filter(f.compile(values,'').matches);
  const a = search({route:'Route A'}), b = search({route:'Route B'});
  assert.deepEqual(a.filter(q => b.includes(q)).map(q => q.question_id),rows.filter(q => q.component === 'U60').map(q => q.question_id));
  assert.ok(b.every(q => ['U60','U80','U90'].includes(q.component)));
  const tasks = search({route:'Route B',section:'Origins and Meaning',task:'(b) Describe'});
  assert.equal(tasks.length,16);
  assert.ok(tasks.every(q => q.primary_spec_points[0] === 'EDUQAS_C120QS_U80_ORIGINS'));
  const practice = search({section:'Practices',task:'(c) Explain'});
  assert.equal(practice.length,47);
  assert.ok(practice.every(q => q.question_number === '02' && q.marks === 8));
  const hindu = rows.find(q => q.question_id === 'EDUQAS_C120QS_2022_SUMMER_U40_Q01A');
  assert.match(hindu.preview_text,/trimurti/i);
  assert.ok(hindu.primary_spec_points[0].endsWith('_GOD'));
  assert.equal(hindu.provenance.scheme_regions.length,2);
});

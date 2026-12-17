import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { createTestSnapshot } from '../js/engine/test-snapshot.js';
import { linkGroups, expandLinkedIds } from '../js/engine/linked-parts.js';
import { canSitPaper, paperChoiceGroups } from '../js/engine/paper-choice.js';

const read = file => JSON.parse(readFileSync(file + '.json'));
const prefix = /^edxgcse(?:geog[ab]|hist)\//;
const all = read('data/packs/index').packs.filter(p => prefix.test(p.file))
  .map(p => JSON.parse(readFileSync('data/packs/' + p.file)));

test('each Pearson History and Geography route counts the marks printed on its cover', () => {
  const reviewed = read('tools/boards/written/pearson-tasks');
  const recovered = new Set();
  let grids = 0;
  for (const { papers: [paper], questions } of all) {
    const pid = paper.paper_id;
    const map = new Map(questions.map(q => [q.question_id, q]));
    const active = questions.filter(q => !q.historical_only);
    assert.deepEqual(paper.question_ids, active.map(q => q.question_id), pid);
    const papersById = new Map([[pid,paper]]);
    linkGroups(map,papersById);
    const bundle = { subject: { subject_id: paper.subject_id }, questionsById: map, papersById };
    const full = createTestSnapshot({ bundle, ids: paper.question_ids, choices: paperChoiceGroups(paper), title: 'Printed paper' });
    assert.equal(full.totalMarks,paper.total_marks,pid);
    assert.ok(canSitPaper(paper,{hasQuestions:true}),pid);
    for (const [key,spec] of Object.entries(reviewed[pid]?.add || {})) {
      const id = pid + '_' + key;
      const q = map.get(id);
      assert.equal(q?.marks,spec.marks,id);
      assert.deepEqual(q.provenance.scheme_regions,spec.s);
      assert.deepEqual(q.provenance.source_regions,spec.q);
      recovered.add(id);
    }
    for (const [i, row] of active.entries()) {
      if (!row.context?.spag_for_question_id) continue;
      const essay = active[i-1];
      const pair = [essay.question_id,row.question_id];
      assert.equal(row.marks,4,pid);
      assert.equal(row.context.spag_for_question_id,essay.question_id);
      assert.deepEqual(row.depends_on_question_ids,[essay.question_id]);
      assert.ok(row.primary_spec_points[0].endsWith('_SKILL_SPAG'));
      for (const id of pair) assert.deepEqual(expandLinkedIds([id],map),pair);
      const saved = createTestSnapshot({bundle,ids:[row.question_id],title:'Essay and SPaG'});
      assert.equal(saved.totalMarks,essay.marks + 4);
      assert.deepEqual(saved.groups.flatMap(g => g.parts.map(p => p.maxMarks)),[essay.marks,4]);
      grids++;
    }
  }
  assert.equal(grids,122);
  assert.equal(recovered.size,59);
  assert.equal(all.length,166);
});

test('2025 History and 2022 Geography B offer one of the printed alternatives', () => {
  const ids = Object.fromEntries(all.map(({papers:[p]}) => [p.paper_id,p]));
  for (const code of [30,31,32,33]) {
    const pid = 'EDX_1HI0_2025_JUNE_' + code;
    assert.deepEqual(paperChoiceGroups(ids[pid]),[
      {count:1,options:[[pid+'_Q02A'],[pid+'_Q02B']]},
    ]);
  }
  const [group] = paperChoiceGroups(ids.EDX_1GB0_2022_JUNE_01);
  assert.equal(group.count,1);
  assert.deepEqual(group.options.map(option => [...new Set(option.map(x => x.split('_Q')[1].slice(0,2)))]),[['02'],['03']]);
  assert.deepEqual(ids.EDX_1GB0_2022_JUNE_02.choice_choose,[1,1]);
  const split = ids.EDX_1GB0_2018_JUNE_02;
  assert.equal(split.question_ids.filter(id => id.includes('_Q02A_')).length,3);
  assert.ok(!split.question_ids.includes(split.paper_id+'_Q02A'));
});

test('History booklet pacing uses the shared exam time only for the two-booklet sittings', async () => {
  const { paperPracticeMinutes, questionPracticeMinutes, optionPracticeNote } =
    await import('../js/engine/paper-choice.js');
  const counts = new Map();
  for (const {papers:[paper],questions} of all) {
    if (paper.spec_code !== '1HI0' || !/^[PB]/.test(paper.paper_code)) continue;
    const joint = [2019,2020,2023,2024,2025].includes(paper.year);
    const expected = joint && paper.year !== 2025 ? 53 : 55;
    assert.equal(paperPracticeMinutes(paper),expected,paper.paper_id);
    if (joint) {
      assert.match(optionPracticeNote(paper),/both booklets/);
      assert.match(optionPracticeNote(paper),new RegExp(expected + ' minutes'));
      for (const q of questions) assert.equal(questionPracticeMinutes(q,paper),q.marks * expected / 32);
    } else {
      assert.equal(optionPracticeNote(paper),null);
      assert.equal(questionPracticeMinutes(questions[0],paper),questions[0].estimated_minutes);
    }
    counts.set(paper.duration_minutes,(counts.get(paper.duration_minutes) || 0) + 1);
  }
  assert.deepEqual([...counts].sort(),[[105,36],[110,9],[55,10]]);
});

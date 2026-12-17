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
  assert.equal(recovered.size,63);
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

test('the right History sources accompany independent analysis without copying the previous answer', () => {
  let tagged = 0;
  for (const {papers:[p],questions} of all) {
    if (p.spec_code!=='1HI0') continue;
    const sources = p.paper_code.startsWith('1'), interpretations = p.paper_code.startsWith('3');
    if (!sources && !interpretations) continue;
    for (const q of questions) {
      const id = q.question_id.slice(p.paper_id.length + 1);
      let labels = [];
      if (sources && ['Q02A','Q02A_U01'].includes(id)) labels = ['Source A','Source B'];
      if (sources && id==='Q02B') labels = [q.preview_text.match(/Study (Source [AB])/)[1]];
      if (interpretations) {
        if (id==='Q01' && p.paper_id!=='EDX_1HI0_2019_JUNE_33') labels = ['Source A'];
        if (id==='Q03A') labels = ['Source B','Source C'];
        if (['Q03B','Q03C','Q03D'].includes(id)) labels = ['Interpretation 1','Interpretation 2'];
        if (id==='Q03C') labels.push('Source B (optional)','Source C (optional)');
      }
      assert.deepEqual((q.context.figures || []).map(v => v.label),labels,q.question_id);
      if (labels.length) {
        assert.equal(q.provenance.context_regions.length,labels.length);
        for (const [i, fig] of q.context.figures.entries()) {
          assert.equal(fig.official_url,p.full_paper_pdf_url.split('#')[0] + '#page=' + q.provenance.context_regions[i].page);
        }
        assert.ok(!q.depends_on_question_ids?.length);
        tagged++;
      }
    }
  }
  assert.equal(tagged,192);
});

test('embedded resource booklets stay discoverable beside the top-of-file paper link', async () => {
  const {practiceReferencePanel} = await import('../js/ui/assessment-resources.js');
  let count = 0;
  for (const {papers:[paper],questions} of all) {
    if (paper.spec_code!=='1GA0' && !(paper.spec_code==='1GB0' && paper.paper_code==='03')) continue;
    const [resource] = paper.assessment_resources || [];
    assert.equal(resource?.kind,'resource_booklet',paper.paper_id);
    assert.ok(resource.url.startsWith(paper.full_paper_pdf_url + '#page='));
    const shown = String(practiceReferencePanel([paper],{questions:[questions[0]]}));
    assert.ok(shown.includes(resource.url));
    assert.ok(String(practiceReferencePanel([paper])).includes(resource.url));
    count++;
  }
  assert.equal(count,31);
});

test('two merged rows retain their saved scores and offer independent printed tasks', () => {
  for (const [pid,old,second,cap] of [
    ['EDX_1HI0_2019_JUNE_10','Q02A','Q02B',4],
    ['EDX_1GB0_2021_NOVEMBER_01','Q02D','Q02E',8],
  ]) {
    const {papers:[p],questions} = all.find(row => row.papers[0].paper_id===pid);
    const byKey = key => questions.find(q => q.question_id===pid+'_'+key);
    const parent = byKey(old), first = byKey(old+'_U01'), last = byKey(second);
    assert.equal(parent.historical_only,true);
    assert.equal(parent.include_in_custom_pool,false);
    assert.ok(!p.question_ids.includes(parent.question_id));
    assert.equal(parent.marks,8+cap);
    assert.equal(first.marks,8);
    assert.equal(last.marks,cap);
    assert.equal(p.question_ids.indexOf(last.question_id),p.question_ids.indexOf(first.question_id)+1);
    assert.ok(!last.depends_on_question_ids?.length);
    assert.ok(first.provenance.source_regions.at(-1).page < last.provenance.source_regions[0].page);
    assert.ok(first.provenance.scheme_regions.at(-1).page < last.provenance.scheme_regions[0].page);
    if (cap===4) assert.deepEqual(last.context.figures.map(f=>f.label),['Source A']);
    else assert.equal(byKey('Q02E_SPAG').context.spag_for_question_id,last.question_id);
  }
});

test('the June 2018 equivalent King John options stay on B2 and the 2025 UK employment task ends at (b)', () => {
  for (const {papers:[p],questions} of all) {
    const q5 = key => questions.find(q=>q.question_id===p.paper_id+'_Q05'+key);
    if (/^EDX_1HI0_2018_JUNE_2[02468]$/.test(p.paper_id))
      assert.deepEqual(q5('C').primary_spec_points,['EDX_1HI0_B2_KT2','EDX_1HI0_B2_KT3']);
    if (p.paper_id==='EDX_1GB0_2025_JUNE_02') {
      assert.ok(q5('B').provenance.source_regions.at(-1).bbox[3] < q5('C').provenance.source_regions[0].bbox[1]);
      assert.deepEqual(q5('B').primary_spec_points,['EDX_1GB0_HUM_D2']);
    }
  }
});

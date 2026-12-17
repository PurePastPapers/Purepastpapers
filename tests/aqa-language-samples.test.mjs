import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createStudyFilters} from '../js/engine/study-filters.js';
import {createSpecIndex} from '../js/engine/spec-index.js';
import {printedQuestionReference} from '../js/engine/paper-identity.js';
import {filterQuestions} from '../js/engine/filter-engine.js';

const read = path => JSON.parse(readFileSync('data/' + path + '.json'));
for (const [slug, code] of [['fren','8652'],['germ','8662'],['span','8692']]) {
  const sid = 'AQA_GCSE_' + slug.toUpperCase() + '_' + code;
  const subject = read('subjects').find(s => s.subject_id === sid);
  const packs = ['LF','LH','RF','RH','WF','WH'].map(component =>
    read('packs/aqagcse' + slug + '/AQA_' + code + '_SAMPLE_' + component));
  const papers = new Map(packs.map(p => [p.papers[0].paper_id, p.papers[0]]));
  const qs = packs.flatMap(p => p.questions);
  const spec = read('specs/' + sid);
  const specIndex = createSpecIndex();
  specIndex.add(spec);
  const study = createStudyFilters(qs,papers,specIndex,subject);

  test(code + ' dictation, translation and grammar are distinct practice tasks at the right tier', () => {
    for (const [task, tier, count] of [['Dictation','Higher',1],['Translate into English','Foundation',5],
      ['Grammar','Foundation',5],['Write about 90 words','Higher',2],['Describe a photo','Foundation',5]]) {
      const result = filterQuestions(qs, {learnedOnly:false, study:{task}, tiers:[tier]}, {specIndex,papersById:papers,study});
      assert.equal(result.matches.length,count,task);
      assert.ok(result.matches.every(q => q.assessment_section === task && papers.get(q.paper_id).tier === tier));
    }
    assert.ok(!study.controls().some(c => c.key === 'section'));
    assert.match(spec.sections[0].topics[0].title,/People and lifestyle/);
    assert.match(spec.sections[0].topics[2].title,/Communication and the world around us/);
    for (const q of qs) {
      assert.equal(q.provenance.tag_review,'source_reviewed',q.question_id);
      assert.equal(q.primary_spec_points.length,1);
      assert.ok(q.primary_spec_points.every(id => spec.point_order.includes(id)));
    }
  });

  test(code + ' printed prompts retain their own tables, response spaces and marking rows', () => {
    for (const {questions: units, papers:[paper]} of packs) {
      const refs = units.map(printedQuestionReference);
      assert.ok(!refs.some(r => r.includes('#')),paper.paper_id);
      assert.equal(new Set(refs).size, units.length);
      const component = paper.paper_code;
      for (const q of units) {
        if (/^L/.test(component)) {
          assert.ok(q.context.official_resources.some(r => r.kind === 'audio' && r.url.endsWith('.mp3')));
        }
        if (/^[LR]/.test(component) && q.section === 'Section A' ||
            /^R/.test(component) || component === 'WF' && ['1','3'].includes(q.question_number)) {
          assert.ok(q.context.figures?.length && q.provenance.context_regions?.length,q.question_id);
        }
        if (q.context.figures) {
          for (const box of q.provenance.context_regions) {
            assert.ok(!q.provenance.question_regions.some(part =>
              part.page === box.page && part.bbox[1] < box.bbox[3] - .002 && part.bbox[3] > box.bbox[1] + .002));
          }
        }
      }
      if (/^L/.test(component)) {
        const last = units.at(-1);
        assert.equal(refs.at(-1),'Section B · Dictation');
        assert.notEqual(last.parent_question_id,units.at(-2).parent_question_id);
        assert.ok(last.provenance.question_regions[0].bbox[3] > .7);
        assert.equal(last.provenance.question_regions.length,component === 'LH' ? 2 : 1);
        assert.equal(last.marks,component === 'LF' ? 8 : 10);
      } else if (/^R/.test(component)) {
        const tail = units.slice(-5);
        assert.deepEqual(refs.slice(-5),tail.map((q,i) => 'Q' + q.question_number + ' · Sentence ' + (i+1)));
        assert.ok(tail.every(q => q.marks === 2 && q.scheme_scope === 'part'));
        assert.equal(new Set(tail.map(q => JSON.stringify(q.provenance.scheme_regions))).size,5);
      } else if (component === 'WF') {
        assert.equal(new Set(units.slice(0,5).map(q => q.context.figures[0].image_url)).size,1);
        assert.ok(units[0].provenance.scheme_regions.some(r => r.page === 4));
        assert.equal(new Set(units.slice(6,11).map(q => JSON.stringify(q.provenance.scheme_regions))).size,5);
      }
    }
  });
}

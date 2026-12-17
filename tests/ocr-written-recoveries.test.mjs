import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {paperSittingOptions} from '../js/engine/paper-choice.js';
import {linkGroups} from '../js/engine/linked-parts.js';

const read = path => JSON.parse(readFileSync(path));
const reviews = read('tools/boards/ocr/written_recoveries.json');
const byPaper = new Map(read('data/packs/index.json').packs.map(x => [x.file.split('/').at(-1).slice(0,-5),x.file]));
function load(pid) {
  return read('data/packs/' + byPaper.get(pid));
}

test('restored OCR table rows agree with the source edition, printed tariffs and neighbouring answers', () => {
  let count=0, marks=0;
  for (const [pid, review] of Object.entries(reviews)) {
    const {papers:[paper],questions} = load(pid);
    const spec = read('data/specs/' + paper.subject_id + '.json');
    const valid = new Set(spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => p.id))));
    const byId = new Map(questions.map(q=>[q.question_id,q]));
    assert.deepEqual(paper.question_ids, [...byId.keys()], pid);
    for (const [label, row] of Object.entries(review.rows)) {
      const id = pid + '_' + row.id;
      const q = byId.get(id);
      assert.ok(q, id);
      assert.equal(q.question_number + (q.part_label || ''),row.combined ? '17' : label, id);
      assert.equal(q.marks,row.marks, id);
      assert.equal(q.provenance.question_source_sha256,review.qp);
      assert.equal(q.provenance.scheme_source_sha256,review.ms);
      if (row.scheme.key) assert.ok(q.content.mark_scheme_html.includes('>' + row.scheme.key + '<'));
      else assert.deepEqual(q.provenance.scheme_regions,row.scheme, id);
      if (row.note) assert.equal(q.scheme_source_note,row.note);
      if (row.restore) {
        assert.ok(q.include_in_custom_pool && q.provenance.source_regions.length,id);
        assert.ok(q.primary_spec_points.length && q.primary_spec_points.every(p => valid.has(p)),id);
        assert.equal(q.provenance.tag_review,'source_reviewed');
        count++;
        marks+=q.marks;
      }
    }
    const available = questions.filter(q => !q.context.required_stimulus_unavailable);
    const total = available.reduce((n,q)=>n+q.marks,0);
    assert.equal(paper.available_marks,total, pid);
    assert.equal(total === paper.total_marks,!pid.startsWith('OCR_J204'), pid);
    linkGroups(byId,new Map([[pid,paper]]));
    assert.equal(paperSittingOptions(paper,byId).interactive,total === paper.total_marks, pid);
  }
  assert.equal(count,36);
  assert.equal(marks,84);
});

test('the passcode needs the HCF, but the hacker’s mistake can be answered separately', () => {
  const pid = 'OCR_J560_2024_NOVEMBER_06';
  const qs = load(pid).questions.filter(q => q.question_number === '8');
  assert.deepEqual(qs.map(q => q.part_label), ['(a)','(b)(i)','(b)(ii)']);
  assert.deepEqual(qs[2].depends_on_question_ids,[qs[0].question_id]);
  assert.ok(!qs[1].depends_on_question_ids?.length);
  const chart = load('OCR_J560_2018_JUNE_04').questions.filter(q => q.question_number === '17');
  assert.equal(chart.length,1);
  assert.equal(chart[0].marks,3);
  assert.equal(chart[0].part_label,undefined);
  assert.deepEqual(chart[0].provenance.source_regions.map(r => r.page),[17]);
});

test('OCR Business retains general questions alongside unavailable cases', () => {
  for (const [component,num,count] of [['01','17',5],['02','18',4]]) {
    const {papers:[paper],questions} = load('OCR_J204_2025_JUNE_' + component);
    const section = questions.filter(q => q.question_number === num);
    assert.ok(section[0].include_in_custom_pool && section[0].part_label === '(a)');
    assert.equal(section.filter(q => !q.include_in_custom_pool && q.context.required_stimulus_unavailable).length,count);
    assert.match(paper.practice_coverage_note,/case stud/);
  }
});

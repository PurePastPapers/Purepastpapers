import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = file => JSON.parse(readFileSync('data/' + file + '.json'));
const points = subject => read('specs/' + subject).sections.flatMap(s => s.topics.flatMap(t => t.points));

test('GCSE Science points cover the printed gas volumes and electricity references', () => {
  const chemistry = points('AQA_GCSE_CHEM_8462');
  const physics = points('AQA_GCSE_PHYS_8463');
  assert.equal(chemistry.find(p => p.code === '4.3.5')?.tier, 'Higher');
  assert.equal(physics.find(p => p.code === '4.2.4.3')?.title, 'The National Grid');
  assert.equal(physics.find(p => p.code === '4.2.5.1')?.title, 'Static charge');
  assert.equal(physics.find(p => p.code === '4.3.3.3')?.tier, 'Higher');
});

test('the withdrawn AQA Biology question stays out while the independent six-mark response is restored', () => {
  const {questions, papers:[paper]} = read('packs/aqagcsebio/AQA_8461_2018_JUNE_1H');
  assert.equal(paper.coverage_status,'partial');
  assert.equal(paper.available_marks,82);
  assert.match(paper.practice_coverage_note,/withdr(?:aw|ew)/i);
  assert.equal(questions.find(q => q.scheme_question_number === '07.2')?.marks,6);
  assert.ok(!questions.some(q => Number(q.question_number) === 6));
});

test('recovered science rows retain their printed order, bounds, mark limits and earlier work', () => {
  const manifest = JSON.parse(readFileSync('tools/boards/aqa/gcse-recovery.json'));
  const files = new Map(read('packs/index').packs.map(entry => [entry.file.split('/')[1]?.split('.')[0],entry.file]));
  let count = 0;
  for (const [pid,review] of Object.entries(manifest)) {
    const {papers:[paper], questions} = JSON.parse(readFileSync('data/packs/' + files.get(pid)));
    const active = questions.filter(q => !q.historical_only);
    const ids = new Map(active.map((q,i) => [q.part_label,i]));
    const position = label => label.split('.').reduce((n,x,i) => n + Number(x) * (i ? 1 : 100),0);
    const order = active.map(q => position(q.part_label));
    assert.deepEqual(order,order.slice().sort((a,b) => a-b),pid);
    assert.deepEqual(paper.question_ids,active.map(q => q.question_id));
    assert.equal(paper.available_marks,active.reduce((a,q) => a+q.marks,0));
    assert.equal(paper.coverage_status === 'complete',paper.available_marks === paper.total_marks);
    for (const [label, spec] of Object.entries(review.parts)) {
      count++;
      const q = active[ids.get(label)];
      assert.equal(q?.marks,spec.marks,pid+' '+label);
      assert.equal(q.provenance.question_source_sha256,review.qp);
      assert.equal(q.provenance.scheme_source_sha256,review.ms);
      assert.deepEqual(q.provenance.source_regions,spec.q);
      assert.deepEqual(q.provenance.scheme_regions,spec.s);
      assert.deepEqual(q.provenance.context_regions,spec.c || []);
      assert.ok(q.primary_spec_points.length);
      for (const dep of spec.depends || []) {
        assert.ok(ids.get(dep)<ids.get(label),q.question_id);
        assert.ok(q.depends_on_question_ids.includes(active[ids.get(dep)].question_id));
      }
    }
  }
  assert.ok(count>=518);
});

test('the June 2025 Biology supplement skips reserved images and links exact report headings', () => {
  const pilot = JSON.parse(readFileSync('tools/aqagcsebiojune25/pilot.json'));
  const index = read('reports/index').papers;
  for (const [form, available] of [['2F', 62], ['2H', 52]]) {
    const pid = 'AQA_8461_2025_JUNE_' + form;
    const { papers: [paper], questions } = read('packs/aqagcsebio/' + pid);
    const report = read('reports/aqagcsebio/' + pid);
    const limits = pilot.forms[form];
    assert.equal(report.sections.length, index[pid].sections);
    assert.equal(report.coverage_status, 'page_only');
    assert.equal(paper.available_marks, available);
    for (const q of questions) {
      const {source_regions, context_regions} = q.provenance;
      assert.ok(![...source_regions, ...context_regions].some(r => limits.third_party_pages.includes(r.page)));
      assert.ok(!(q.part_label.split('.')[0] in limits.third_party_questions));
      const section = report.sections.find(s => s.id === 'q-' + q.part_label);
      assert.ok(section?.pages.length && section.pages.every(n => n >= 3 && n <= report.source_pages), q.question_id);
      assert.deepEqual(section.targets, [{q: q.question_number, part: q.part_label}]);
    }
  }
});

test('current spec references reach the actual Physics and gas volume cards', () => {
  const grid = read('packs/aqagcsephysics/AQA_8463_SAMPLE_1F').questions.find(q => q.part_label === '01.3');
  assert.deepEqual(grid.primary_spec_points, ['AQA_GCSE_PHYS_4.2.4.3']);
  assert.equal(grid.preview_text, 'The National Grid');
  const gas = read('packs/aqagcsechem/AQA_8462_2024_JUNE_2H').questions.find(q => q.part_label === '05.4');
  assert.ok(gas.primary_spec_points.some(id => id.endsWith('_4.3.5')));
  assert.ok(gas.primary_spec_points.some(id => id.endsWith('_4.9.1.1')));
});

test('split label glyphs do not lose parts, reuse answer areas or link an independent formula', () => {
  const {papers:[paper],questions} = read('packs/aqagcsephysics/AQA_8463_SAMPLE_2F');
  assert.equal(paper.available_marks, 100);
  const get = label => questions.find(q => q.part_label === label);
  const has = (label, page, position) => get(label).provenance.context_regions.some(r =>
    r.page === page && r.bbox[1] < position && r.bbox[3] > position);
  assert.ok(has('12.3', 31, .26) && has('12.3', 32, .31));
  assert.deepEqual(get('12.4').depends_on_question_ids,[get('12.3').question_id]);
  assert.deepEqual(get('09.6').depends_on_question_ids, []);
  assert.ok(has('09.6', 23, .108) && has('09.6',23,.49));
  assert.ok(get('09.2').provenance.source_regions[0].bbox[3] > .89);
  for (const label of ['10.5','10.6']) {
    assert.deepEqual(get(label).depends_on_question_ids, [get('10.3').question_id]);
    assert.ok(has(label, 25, .09));
  }
});

test('June 2018 Chemistry 2F is selectable with the printed 58-part, 100-mark sequence', () => {
  const pid = 'AQA_8462_2018_JUNE_2F';
  const [entry] = read('papers/AQA_GCSE_CHEM_8462').filter(p => p.paper_id === pid);
  assert.ok(entry && !entry.resources_only);
  const {papers:[paper], questions} = read('packs/aqagcsechem/' + pid);
  assert.equal(paper.available_marks, 100);
  assert.equal(paper.tier, 'Foundation');
  assert.equal(questions.length, 58);
  assert.equal(questions.reduce((n, q) => n + q.marks, 0), 100);
  const by = label => questions.find(q => q.part_label === label);
  assert.deepEqual(by('07.4').depends_on_question_ids, [by('07.3').question_id]);
  assert.equal(by('07.4').provenance.source_regions[0].page, 25);
  assert.equal(by('07.4').provenance.context_regions.at(-1).page, 24);
  const [grid] = by('06.4').provenance.scheme_regions;
  assert.equal(grid.page, 12);
  assert.ok(grid.bbox[3] > .758 && grid.bbox[3] < .765, 'include all guidance and stop before the parent total');
  assert.equal(by('10.4').marks, 6);
});

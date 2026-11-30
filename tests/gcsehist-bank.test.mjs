import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {createSpecIndex} from '../js/engine/spec-index.js';
import {validateBundle} from '../js/data/schema.js';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const coverage = read('data/imports/gcsehist/coverage.json');
const files = readdirSync(new URL('../data/packs/gcsehist/', import.meta.url)).filter(f => f.endsWith('.json'));
const packs = files.map(f => read('data/packs/gcsehist/' + f));
const inventory = read('data/imports/gcsehist/inventory/j411-inventory.json');
const spec = read('data/specs/OCR_GCSE_HIST_J411.json');
const STUDIES = {'14': ['CRIME', 'NORMAN'], '21': ['HAU'], '33': ['VIKING', 'NAZI'], '41': ['NORMAN'], '52': ['CRIME'],
  '61': ['HAU'], '71': ['VIKING'], '83': ['NAZI']};

test('every public J411 booklet on the route is built and live', () => {
  const ids = inventory.papers.map(p => p.paper_id).sort();
  assert.equal(ids.length, 22);
  assert.deepEqual(packs.map(p => p.papers[0].paper_id).sort(), ids);
  assert.deepEqual(coverage.queued_public_booklets, []);
  assert.equal(coverage.totals.scored_units, 153);
  assert.equal(coverage.totals.excluded_units, 3);
  assert.equal(coverage.totals.marks_available, 1260);
  const live = read('data/packs/index.json').packs.map(p => p.file).filter(f => f.startsWith('gcsehist/'));
  assert.equal(live.length, coverage.published ? 22 : 0);
});

test('each booklet reconciles to its cover total, counting the best options of each choice group', () => {
  for (const pack of packs) {
    const [paper] = pack.papers;
    const units = new Map(pack.questions.map(q => [q.question_id, q]));
    const sum = ids => ids.reduce((n, id) => n + units.get(id).marks, 0);
    let marks = sum([...units.keys()]);
    paper.choice_groups.forEach((group, i) => {
      const options = group.map(o => Array.isArray(o) ? o : [o]);
      const k = paper.choice_choose?.[i] ?? 1;
      marks -= sum(options.flat()) - options.map(sum).sort((a, b) => b - a).slice(0, k).reduce((a, b) => a + b, 0);
    });
    const excluded = (paper.excluded_questions || []).reduce((n, q) => n + q.marks, 0);
    assert.equal(marks + excluded, paper.total_marks, paper.paper_id);
    if (['21', '61'].includes(paper.paper_code)) assert.deepEqual(paper.choice_choose, [2], paper.paper_id);
  }
});

test('copyright-removed interpretations and sources are excluded and listed', () => {
  const listed = packs.flatMap(p => (p.papers[0].excluded_questions || []).map(q => `${p.papers[0].paper_id} ${q.question_number}`)).sort();
  assert.deepEqual(listed, ['OCR_J411_2024_JUNE_33 7', 'OCR_J411_2025_JUNE_33 6', 'OCR_J411_2025_JUNE_33 7']);
});

test('parts have their own crops, questions that name interpretations or sources carry them, SPaG is counted', () => {
  for (const pack of packs) for (const q of pack.questions) {
    assert.match(q.content.question_image_url, /^assets\/gcsehist\/OCR_J411_[A-Z0-9_]+\/Q\d{2}(_P\d{2})?\.webp$/);
    if (q.context.figures) for (const f of q.context.figures) assert.match(f.label, /^(Interpretation|Source) [A-F]$/);
    if (q.part_label) assert.match(q.part_label, /^\d\([a-c]\)$/);
    if (q.spag_marks) assert.equal(q.spag_marks, 5, q.question_id);
    assert(['part', 'full_question'].includes(q.scheme_scope));
    if (q.part_label && q.marks > 1) assert.equal(q.scheme_scope, 'part', q.question_id);
  }
});

test('units are model-reviewed and tagged to sections of their own studies', () => {
  const index = createSpecIndex(); index.add(spec);
  for (const pack of packs) for (const q of pack.questions) {
    assert.equal(q.provenance.reviewer_type, 'model');
    assert(['easy', 'medium', 'hard'].includes(q.difficulty));
    const tags = [...q.primary_spec_points, ...q.crossover_spec_points];
    assert(q.primary_spec_points.length && tags.every(id => index.get(id)?.type === 'point'), q.question_id);
    assert(tags.every(id => STUDIES[q.component].some(s => id.startsWith(`OCR_GCSE_HIST_${s}_`))), q.question_id);
  }
});

test('J411 packs validate against the schema with no errors or warnings', () => {
  const subject = read('data/subjects.json').find(s => s.subject_id === 'OCR_GCSE_HIST_J411');
  const index = createSpecIndex(); index.add(spec);
  const questions = packs.flatMap(p => p.questions);
  const issues = validateBundle({subject, papers: packs.flatMap(p => p.papers), questions, questionsById: new Map(questions.map(q => [q.question_id, q]))}, index);
  // Papers with copyright-removed questions fall short of their cover total by exactly those marks.
  const short = new Set(packs.filter(p => p.papers[0].excluded_questions).map(p => p.papers[0].paper_id));
  assert.deepEqual(issues.filter(i => !(i.level === 'warning' && short.has(i.id))), []);
  assert.equal(Object.keys(read('data/imports/gcsehist/identities.json').units).length, 153);
});

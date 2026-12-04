import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const read = path => JSON.parse(readFileSync(new URL('../../data/imports/aqa-biology-8461-june-2025-1f/' + path, import.meta.url), 'utf8'));
const slug = 'aqagcsebio';
const fragment = 'data/imports/' + slug;
const subject = read(fragment + '/catalogue-fragment.json')[0];
const subjectId = subject.subject_id;
const index = createSpecIndex();
index.add(read('data/specs/' + subjectId + '.json'));
const basePapers = read('data/papers/' + subjectId + '.json');
const packs = read(fragment + '/pack-index-fragment.json').packs.map(entry => read('data/packs/' + entry.file));
const papers = [...basePapers, ...packs.flatMap(pack => pack.papers)];
const questions = packs.flatMap(pack => pack.questions);
const questionsById = new Map(questions.map(question => [question.question_id, question]));
const issues = validateBundle({ subject, papers, questions, questionsById }, index);

assert.deepEqual(issues.filter(issue => issue.level === 'error'), []);
assert.equal(issues.filter(issue => issue.level === 'warning').length, 1);
assert.equal(questions.length, 45);
assert.equal(questions.reduce((total, part) => total + part.marks, 0), 84);
assert.equal(new Set(papers.map(paper => paper.paper_id)).size, 4);
assert.equal(basePapers.length, 3);
for (const base of basePapers) assert(base.resources_only && base.available_marks === 0);

let checkedAssets = 0;
for (const pack of packs) {
  const paper = pack.papers[0];
  assert.equal(paper.coverage_status, 'partial');
  assert.equal(paper.total_marks, 100);
  assert.equal(paper.available_marks, 84);
  const images = read('data/' + slug + '-assets/' + paper.paper_id + '.json').assets;
  const sources = new Set();
  for (const part of pack.questions) {
    assert.equal(part.tier, 'Foundation');
    assert.equal(part.provenance.qualification_code, '8461');
    assert.deepEqual(part.depends_on_question_ids, []);
    assert.notEqual(part.question_number, '5');
    const urls = [part.content.question_image_url, part.content.mark_scheme_image_url, part.context.stem_image_url];
    for (const url of urls.filter(Boolean)) {
      assert(url.startsWith('assets/' + slug + '/' + paper.paper_id + '/'));
      sources.add(url.split('/').at(-1));
    }
  }
  assert.deepEqual(Object.keys(images).sort(), [...sources].sort());
  for (const [name, asset] of Object.entries(images)) {
    const bytes = Buffer.from(asset.base64, 'base64');
    assert.equal(bytes.toString('ascii', 8, 12), 'WEBP', name);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256, name);
    checkedAssets++;
  }
  const report = read('data/reports/' + slug + '/' + paper.paper_id + '.json');
  const activeParts = new Set(pack.questions.map(part => part.part_label));
  const activeQuestions = new Set(pack.questions.map(part => part.question_number));
  for (const section of report.sections) {
    assert(!section.paras.length && !section.img);
    for (const target of section.targets) {
      assert(target.part ? activeParts.has(target.part) : activeQuestions.has(target.q), section.id);
    }
  }
  assert.equal(report.sections.length, 51);
  const exactTargets = new Map(report.sections.flatMap(section => section.targets
    .filter(target => target.part).map(target => [target.part, section.pages])));
  const missed = [];
  for (const part of pack.questions) {
    const exact = exactTargets.get(part.part_label);
    if (!exact) missed.push(part.part_label);
    if (part.question_number === '1') {
      assert.deepEqual(exact, [Number(part.part_label.split('.')[1]) <= 5 ? 4 : 5], part.part_label);
    }
    if (exact) assert(exact.every(page => page >= 3 && page <= report.source_pages), part.part_label);
  }
  assert.deepEqual(missed, ['04.5']);
  assert.equal(report.coverage_status, 'page_only');
  assert(!report.general.paras.length);
  assert.equal(report.source_url, paper.examiner_report_url);
}

let checkedParts = 0;
for (const form of read(fragment + '/coverage.json').papers) {
  assert.equal(form.parts.reduce((sum, part) => sum + part.marks, 0), 100, form.paper);
  assert(form.parts.every(part => part.schemeVerified));
  assert.equal(form.parts.filter(part => part.status === 'reviewed').reduce((sum, part) => sum + part.marks, 0), form.scoredMarks);
  assert.equal(form.remainingSchemeIssues.length, 0);
  if (form.paper.endsWith('_1F')) {
    assert.equal(form.parts.filter(part => part.reportAnchor?.scope === 'part').length, 44);
    assert.deepEqual(form.parts.find(part => part.part === '04.5').reportAnchor, { scope: 'whole_question', label: '04', pages: [7] });
    assert.equal(form.parts.filter(part => part.status === 'third_party_figure').reduce((sum, part) => sum + part.marks, 0), 16);
  }
  checkedParts += form.parts.length;
}
assert.equal(checkedParts, 199);
assert.equal(checkedAssets, 108);
console.log('8461 preflight: 45 parts, 84/100 marks, 108 WebP crops, 44 exact report targets, 199 official scheme caps');

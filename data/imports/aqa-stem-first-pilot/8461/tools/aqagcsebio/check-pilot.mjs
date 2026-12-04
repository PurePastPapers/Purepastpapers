import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';

const read = path => JSON.parse(readFileSync(new URL('../../' + path, import.meta.url), 'utf8'));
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
assert.equal(questions.length, 8);
assert.equal(questions.reduce((total, part) => total + part.marks, 0), 12);
assert.equal(new Set(papers.map(paper => paper.paper_id)).size, 4);
assert.equal(basePapers.length, 3);
for (const base of basePapers) assert(base.resources_only && base.available_marks === 0);

let checkedAssets = 0;
for (const pack of packs) {
  const paper = pack.papers[0];
  assert.equal(paper.coverage_status, 'partial');
  assert.equal(paper.total_marks, 100);
  assert.equal(paper.available_marks, 12);
  const images = read('data/' + slug + '-assets/' + paper.paper_id + '.json').assets;
  const sources = new Set();
  for (const part of pack.questions) {
    assert.equal(part.tier, 'Foundation');
    assert.equal(part.provenance.qualification_code, '8461');
    assert.deepEqual(part.depends_on_question_ids, []);
    for (const url of [part.content.question_image_url, part.content.mark_scheme_image_url, part.context.stem_image_url]) {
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
  for (const section of report.sections) assert(!section.paras.length && !section.img);
  for (const part of pack.questions) {
    const exact = report.sections.find(section => section.targets.some(target => target.part === part.part_label));
    assert.deepEqual(exact.pages, [Number(part.part_label.split('.')[1]) <= 5 ? 4 : 5], part.part_label);
  }
}

let checkedParts = 0;
for (const form of read(fragment + '/coverage.json').papers) {
  assert.equal(form.parts.reduce((sum, part) => sum + part.marks, 0), 100, form.paper);
  assert(form.parts.every(part => part.schemeVerified));
  assert.equal(form.parts.filter(part => part.status === 'reviewed').reduce((sum, part) => sum + part.marks, 0), form.scoredMarks);
  assert.equal(form.remainingSchemeIssues.length, 0);
  checkedParts += form.parts.length;
}
assert.equal(checkedParts, 199);
console.log('8461 preflight: 0 schema errors, 1 expected partial warning, 17 lossless crops, 8 exact report targets and 199 official scheme caps');
assert.equal(checkedAssets, 17);

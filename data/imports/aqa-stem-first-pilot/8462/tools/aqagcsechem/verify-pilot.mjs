import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { questionsForTier } from '../../js/engine/tiers.js';
import { isCompletePaper } from '../../js/engine/analytics.js';
import { testPool } from '../../js/engine/practice-modes.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';

const read = path => JSON.parse(readFileSync(new URL(`../../data/${path}`, import.meta.url)));
const fragments = read('imports/aqagcsechem/integration-fragments.json');
const spec = createSpecIndex();
spec.add(read(`specs/${fragments.subject.subject_id}.json`));
const papers = [], questions = [];
let assets = 0, reportPartLinks = 0;
for (const entry of fragments.packs) {
  const pack = read(`packs/${entry.file}`);
  const [paper] = pack.papers;
  assert(!isCompletePaper(paper));
  assert.equal(paper.question_ids.length, pack.questions.length);
  assert.equal(paper.available_marks, pack.questions.reduce((sum, question) => sum + question.marks, 0));
  papers.push(paper);
  questions.push(...pack.questions);
  const catalogue = read(`aqagcsechem-assets/${paper.paper_id}.json`);
  const report = read(`reports/${fragments.report_entries[paper.paper_id].file}`);
  assert.equal(report.source_url, paper.examiner_report_url);
  assert(report.sections.every(section => section.paras.length === 0));
  for (const question of pack.questions) {
    const URLs = [...Object.values(question.content), ...Object.values(question.context)];
    for (const url of URLs.filter(value => typeof value === 'string' && value.startsWith('assets/'))) {
      const asset = catalogue.assets[url.split('/').at(-1)];
      assert(asset);
      const raw = Buffer.from(asset.base64, 'base64');
      assert.equal(raw.toString('ascii', 8, 12), 'WEBP');
      assert.equal(createHash('sha256').update(raw).digest('hex'), asset.sha256);
    }
    assert.equal(question.context.official_resources[0].url, paper.insert_pdf_url);
    assert.equal(question.tier, paper.tier);
    assert.equal(question.depends_on_question_ids.length, 0);
    assert(sectionsFor(question, report).matches.some(match => match.relation === 'own'));
    reportPartLinks++;
  }
  assets += Object.keys(catalogue.assets).length;
}
const questionsById = new Map(questions.map(question => [question.question_id, question]));
const papersById = new Map(papers.map(paper => [paper.paper_id, paper]));
const warnings = validateBundle({ subject: fragments.subject, papers, questions, questionsById }, spec);
assert.equal(warnings.length, 4);
assert(warnings.every(warning => warning.level === 'warning' && warning.message.includes('partly extracted')));
assert.equal(questionsForTier(questions, 'Foundation', papersById).length, 11);
assert.equal(questionsForTier(questions, 'Higher', papersById).length, 13);
assert.equal(testPool(questions, papersById).length, 24);
assert.equal(questions.reduce((sum, question) => sum + question.marks, 0), 37);
console.log(JSON.stringify({ papers: papers.length, parts: questions.length, marks: 37, assets, reportPartLinks,
  expectedPartialCoverageWarnings: warnings.length, schemaErrors: 0 }));

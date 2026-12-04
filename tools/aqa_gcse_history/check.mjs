import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { isCompletePaper } from '../../js/engine/analytics.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';
import { scopeOf, paperInScope } from '../../js/engine/module-routes.js';
import { aiMarkingEvidenceGap } from '../../js/data/ai-marking-evidence.js';

const read = path => JSON.parse(readFileSync(new URL('../../data/' + path, import.meta.url)));
const fragment = path => read('imports/aqagcsehistory/' + path + '.json');
const subject = fragment('subject-registry-fragment');
const sid = subject.subject_id;
const specIndex = createSpecIndex();
specIndex.add(read('specs/' + sid + '.json'));
const papers = read('papers/' + sid + '.json');
const questions = read('questions/' + sid + '.json');
const index = fragment('pack-index-fragment');
const reports = fragment('report-index-fragment');
const sources = new Map(fragment('source-inventory').series.map(row => [row.sitting + '/' + row.option, row]));
const sourceDependent = { '1A': [1, 2, 3], '1B': [1, 2], '2A': [1], '2B': [1] };
let reportLinks = 0;

assert.equal(index.length, new Set(index.map(entry => entry.file)).size);
assert.equal(subject.module_routes.routes['8145'].length, 240);
for (const route of subject.module_routes.routes['8145']) {
  assert.deepEqual(route.modules.map(option => option.slice(0, 2)), ['1A', '1B', '2A', '2B']);
}
const selected = '1AB+1BA+2AA+2BC';
const scope = scopeOf(subject, { levels: ['8145'], routes: { '8145': selected } });
for (const entry of index) {
  const pack = read('packs/' + entry.file);
  const [paper] = pack.papers;
  const catalogue = read('aqagcsehistory-assets/' + paper.paper_id + '.json');
  const option = paper.paper_code;
  const group = option.slice(0, 2);
  const month = paper.series === 'June' ? 'JUN' : 'NOV';
  const source = sources.get(month + String(paper.year).slice(-2) + '/' + option);
  assert.equal(paper.full_paper_pdf_url, source.question_paper.url);
  assert.equal(paper.full_mark_scheme_pdf_url, source.mark_scheme.url);
  assert.equal(paper.resource_booklet_pdf_url, source.insert?.url);
  assert.equal(paperInScope(paper, scope), selected.split('+').includes(option));
  assert.equal(isCompletePaper(paper), false);
  assert.equal(paper.available_marks, pack.questions.reduce((sum, question) => sum + question.marks, 0));
  assert.equal(paper.available_marks + paper.excluded_questions.reduce((sum, item) => sum + item.marks, 0), paper.total_marks);
  assert.deepEqual(paper.question_ids, pack.questions.map(question => question.question_id));
  assert.equal(Object.keys(catalogue.assets).length, pack.questions.length * 2);
  const reportEntry = reports[paper.paper_id];
  const report = reportEntry && read('reports/' + reportEntry.file);
  for (const q of pack.questions) {
    assert.equal(q.option, option);
    assert.equal(sourceDependent[group].includes(Number(q.question_number)), false);
    assert.equal(q.marks, q.provenance.base_marks + q.provenance.spag_marks);
    assert.equal(q.scheme_scope, 'full_question');
    assert.equal(q.scheme_question_number, q.question_number);
    assert.equal(q.provenance.question_source_url, source.question_paper.url);
    assert.equal(q.provenance.scheme_source_url, source.mark_scheme.url);
    assert.equal(aiMarkingEvidenceGap(q), 'source review, provenance or tariff incomplete');
    for (const crop of ['question_image_url', 'mark_scheme_image_url']) {
      const name = q.content[crop].split('/').at(-1);
      const image = catalogue.assets[name];
      const bytes = Buffer.from(image.base64, 'base64');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(image.sha256, createHash('sha256').update(bytes).digest('hex'));
    }
    if (!report) continue;
    assert.equal(report.source_url, paper.examiner_report_url);
    assert.equal(report.general.paras.length, 0);
    for (const { section } of sectionsFor(q, report).matches) {
      assert.equal(section.paras.length, 0);
      assert.equal(section.targets[0].option, option);
      assert.equal(Number(section.targets[0].q), Number(q.question_number));
      assert.ok(section.pages[0] >= 2);
      reportLinks++;
    }
  }
  papers.push(paper);
  questions.push(...pack.questions);
}
const questionsById = new Map(questions.map(question => [question.question_id, question]));
assert.equal(questionsById.size, questions.length);
const issues = validateBundle({ subject, papers, questions, questionsById }, specIndex);
assert.deepEqual(issues.filter(issue => issue.level === 'error'), []);
console.log(JSON.stringify({ packs: index.length, resourceOnly: papers.length - index.length, questions: questions.length,
  questionReportLinks: reportLinks, errors: 0, warnings: issues.length, aiEnabled: 0 }));
